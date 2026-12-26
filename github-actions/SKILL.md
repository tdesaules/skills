---
name: github-actions
description: >-
  Use when creating, reviewing, or debugging GitHub Actions workflows or action.yml:
  explicit component jobs, central composites and Docker steps, changed-file selection,
  native matrices, git-cliff releases, GHCR/ORAS delivery, maintenance or run audits.
  Apply the user's catalog and Pantavisor CI conventions. Not for standalone
  Containerfiles, generic Git operations or GitLab CI.
license: GPL-3.0-or-later
compatibility: Local validation requires actionlint; hosted execution and publication require GitHub access and appropriate runners/credentials.
metadata:
  version: "1.6.0"
---

# GitHub Actions

## Scope

Design workflow orchestration and action interfaces using the user's repository
conventions below. They are deliberate project policy, not GitHub or Agent Skills
requirements. Apply them to the shared catalog (`tdesaules/github-actions`) and
its consumers, including Pantavisor projects, unless the user or repository instructions
explicitly override them. Do not generalize away these conventions for portability.

When selecting, building, or reviewing container images, consult the companion
`container` skill when available for the collection's base-image allowlist and
build/runtime procedure. Cover Docker actions, job/service containers, and images
launched by steps. Prebuilt application/tool images require recipe/provenance
checks, not substitution with a bare base. If the companion is unavailable,
preserve existing references and report the policy check as unresolved; workflow
routing and syntax checks remain independently usable.

Start by identifying the target: a **consumer** ships a product; the **action
catalog** publishes the Docker tools used by those consumers. A consumer that
publishes its own application image or generic OCI archive is still a consumer.
Read the [consumer job contract](references/job-contract.md) for workflow edits
and the [catalog exception](references/catalog-qualification.md) only for the
catalog's own image qualification. Check the target repository's instructions.

For migrations, old `main.yml` pipelines or questions about why a rule changed,
read the [decision history and migration guide](references/evolution.md).
Use the current contract below for new consumers.

## Consumer workflows: explicit graph, dynamic selection

- Use three visible entrypoints: `development.yaml` (`development`) for branch
  and tag pushes only (no manual inputs); `release.yaml` (`release`) for
  parameterless manual preparation on `main`; `maintenance.yaml` (`maintenance`)
  for schedules and manual maintenance on `main`. No PR event unless requested.
  A merge into `main` already generates a push. Allow direct pushes; protect
  against force-pushes in repository settings. Check hosted visibility separately.
  Use `run-name: '(${{ github.ref_type }}/${{ github.ref_name }}): ${{ github.workflow }}'`
  on every entrypoint, including manual and scheduled runs. Titles are display
  only; never use them for authorization.
- Declare one **explicit job ID per component**, even for identical components.
  Use `<domain>-<operation>` for compound job IDs and corresponding composites
  (e.g. `release-prepare`, `chart-package`); preserve canonical component IDs.
  Each job has exactly one step calling a pinned catalog composite, even when
  the composite has only one Docker step. Keep runners, permissions, timeouts,
  event guards and `needs` local. Read [composite contracts](references/composite-actions.md).
- Only `tdesaules/github-actions` owns custom actions. Put job contents under
  `composites/` and fixed-operation Docker actions under `steps/`. No local CI
  scripts, consumer actions, host commands or dynamic action dispatch by default.
  Product scripts and tests remain with the product.
- Use `ubuntu-26.04` by default, `ubuntu-26.04-arm` for native ARM64 work.
  Never duplicate portable validation by architecture. Reserve matrices for
  justified variants or publication fan-out, not component identities.
- Validate each commit's scope against its own paths. On branches, select jobs
  and Docker steps from the net `before` → `after` diff and actual dependencies.
  Never use the scope, type or run title alone to skip required work. A scope
  mismatch fails `check`; it must not redirect the plan. Run the planner and
  global prerequisites unconditionally. On main and tags, check all tracked
  sources, run shared tests and lint all applicable files. Keep branch
  component qualification selective. See [selection](references/dynamic-matrices.md).
- Only manual preparation writes release refs. Only a validated tag push
  may distribute artifacts and write GitHub Releases. Scope credentials and
  write/OIDC permissions to the responsible job. Reconcile missing packages
  automatically on tag pushes; no manual recovery input on `development`.
- Preserve the artifact-first exception for the action catalog itself: published
  digests must exist before committing action metadata. Do not silently migrate
  its own bootstrap pipeline or unrelated consumers while adding step interfaces.
  When migrating the catalog, use the [component rollout](references/catalog-qualification.md):
  one explicit `step-*` job with a native architecture matrix and one portable
  `composite-*` job per public composite. Publish the composite archive via ORAS.
  The catalog may opt out of ARM64 on development topics only. For preparation
  and tags require both platforms, freshly tested or covered by verified
  [signed preparation evidence](references/catalog-qualification.md#signed-preparation-evidence).
  For catalog-only hosted tests, follow [native suites](references/catalog-qualification.md#component-owned-native-suites).
  Keep scenarios beside their image owner and regenerate literal routes offline.

## Implementing central Docker steps

- Keep each Docker action simple: give it one purpose, one input/output contract
  and one independently testable result. Validating inputs and checking the output
  are part of that task. Building an image, scanning it and publishing it are three
  tasks; connect them with named `uses:` steps, not a mode flag or all-in-one action.
- Publish dedicated action images to `ghcr.io/tdesaules/github-actions/<image>`. The repository's
  `/actions` page is the execution UI, not the image registry.
- Give each specialized operation its own directory, `action.yml`, `Containerfile`,
  fixed-operation Go executable, README, and tests. Put linters under `steps/lint/<linter>/`.
  Do not introduce a generic runtime operation selector.
- Put repository-only CI helpers in **`.github/scripts/`**, separating workflow
  infrastructure from application code and distributable skill resources. Keep
  each action's entrypoint and image recipe beside its `action.yml`; scripts shipped
  with an Agent Skill stay under that skill's `scripts/`. Moving a helper does not
  authorize replacing a dedicated Docker action with a host-script workflow step.
- Build each action's own image in multiple stages. **Prefer `FROM scratch` when
  the executable and its complete runtime dependencies are suited to it**, especially
  for static tools. Otherwise choose a compatible runtime base from the `container`
  allowlist, including for actions needing interpreters, libraries, build tools or
  a complete distribution environment. Do not force manual reconstruction of that
  environment inside scratch. Explain the choice from actual runtime needs; this
  is the general selection rule, not a per-tool exception. The collection's general
  allowlist applies to the final runtime. **In `tdesaules/github-actions` only,
  also check builders and external donors**, including external `COPY --from`
  sources; report existing migration debt. Verify copied runtime dependencies
  and retain required configuration/licenses.
- Released actions use `runs.using: docker` and verified `docker://...@sha256:...`
  references. Invoke operations with named `uses:` steps inside composites; keep conditions,
  matrices, permissions and artifact transfer visible. Host Python, `docker run`,
  or composite host-script wrappers are not substitutes for these catalog actions.
- Qualify native AMD64/ARM64 images on hosted runners, then publish the exact
  tested archives/index without reconstruction. Distinguish implementation, image
  qualification/publication, workflow activation and observed hosted execution.
  Keep the root-context `Containerfile` as the sole recipe. Only pin consumer
  composites after verifying both platforms at the published digest. Check
  metadata aliases and consumer pins too; a new tag does not upgrade them.
- Use one annotated global no-v Git tag and a GitHub Release. Each public
  step and composite owns `cliff.toml` and `CHANGELOG.md`. Use its individual
  version for its OCI repository, never the global catalog version or `latest`.
  Preserve legacy digest references, upstream versions and technical signatures.
  Execute composites via `uses: ...@<full-commit>`, not an ORAS reference.

## According to the delivered artifact

Version the application, its OCI image and its Helm chart independently with
one `cliff.toml` per component and required Conventional Commit scopes.
Every GitHub Release must identify the changed components, list all versions,
and state which binary the image embeds and which image the chart deploys.
An upstream release does not itself select a downstream upgrade. See
[component versioning](references/release-publishing.md#independent-component-versions).

For a complete worked example, read [River API](examples/rust-api/README.md):
Rust binaries via ORAS, a multi-platform OCI image and a Helm chart pinned to
that image. Its proposed composite contracts are illustrative, not published pins.

Apply native archive, index, GHCR digest and catalog-wide version rules to catalog
images. For a binary, package, bootable image or source-only project, qualify the
actual deliverable on its supported platforms and use its release format. Do not
invent an OCI image or a second architecture to fill an empty phase. In every
case promote the exact qualified artifact; see [publication](references/release-publishing.md).

## Shared tooling and maintenance

- Keep local links blocking and offline in development and release validation.
  Only maintenance checks external HTTP(S) links. Use the catalog's advisory
  Lychee step with per-host limits; retain its JSON and summary even on errors.
  A third-party outage must not suppress Grype or mask a failed Renovate run.
  See [maintenance routing](references/job-contract.md#recovery-and-maintenance).
- Keep Buildah, Skopeo, ORAS, Syft, Grype and Cosign containerized. Use **Grype, not Trivy**,
  with non-blocking security reporting; highlight high/critical findings without
  making them a CI/release gate. For a portable skill, verify the SPDX file
  inventory before declaring a dependency scan `not_applicable`. Schedule
  containerized Renovate/rescans, with the shared bot GitHub App and no duplicate
  hosted Renovate App execution. Use `vars.BOT_APP_ID` and
  `secrets.BOT_APP_PRIVATE_KEY` for both release preparation and Renovate;
  each job generates its own repository-scoped installation token using the
  official App-token action pinned by commit. Do not use a personal access token
  or introduce `RELEASE_APP_*` / `RENOVATE_TOKEN` credentials for this flow.
- Prefer rootless Podman for local diagnostics. Use approved PowerShell verb–noun
  operation names and lowercase `taskfile.yml` for optional tooling; consumers must
  not need Task. Leave Pantavisor consumer repositories unchanged unless requested.

## Agreed exceptions and reuse

- Official checkout, artifact upload/download, and App-token actions may remain
  Node actions pinned by commit. Inspect `runs.using` at that SHA; prefer a
  supported runtime (Node 24 over Node 20). Verify inputs and compatibility
  before bumping and check the nested pins, not just the caller.
- Preserve the narrow qualified Buildah composite launcher: `vfs`, `chroot`, inner
  `--network=host`, scoped seccomp/AppArmor options. Do not extend it to arbitrary
  engine launchers, socket mounts, privileged mode, extra capabilities, or daemon changes.
- For `tdesaules-agentic/agentic-runtime` and `tdesaules-agentic/gondolin-image`
  only, follow [Agentic delivery](references/agentic-delivery.md) for the
  dedicated KVM launcher, joint controller activation and tag-only delivery.
- Use only declarative `uses:` steps inside job composites. Reusable workflows
  are an explicit exception for shared multi-job graphs, not a way to hide the
  consumer graph. Extra workflow files require approval and observed visibility.
- Outside this catalog contract, an explicitly chosen Podman/Python composite can
  be valid GitHub syntax. Distinguish that validity from compliance with this policy.
- If bootstrap requires temporary bridges, document their removal condition and
  finish activation after publication. A green transitional CI is not completion.

## Workflow execution contract

For consumers keep these responsibilities visible. Omit inapplicable deliveries;
use explicit `<component>-publish` jobs for ordered registry writes or distinct
credentials. Separate package creation from distribution and release notes.

| Job | Responsibility | Dependencies |
| --- | --- | --- |
| `check` | Validate refs, hygiene and component wiring, plan work and run applicable shared suites once | none |
| `lint` | Selected static checks | check |
| `<component>` | Build/package, test exact bytes, inventory, scan, transfer qualification | check, lint, actual upstream components |
| `publish` | Verify receipts and distribute artifacts | check, lint, relevant component jobs |
| `release` | Create or reconcile the GitHub Release | check, lint, components, publish when applicable |
| `release-prepare` | Calculate versions, update notes, commit and tag | none, manual release only |
| `maintenance` | Renovate, rescans and links | none, maintenance only |

Require every selected dependency to succeed. A skipped job is acceptable only
when the validated plan declared it empty. Never reuse a successful branch run
as tag qualification. Keep artifact integrity and required tests blocking.

Security checks are an explicit exception to failure propagation, not to reporting.
Read [the advisory security policy](references/security-policy.md) when implementing
SBOMs, scans, advisory reviews, signing, verification, or their status aggregation.
Findings and security-tool failures must not fail jobs or block publication.
Keep functional tests, build success, exact-artifact checks and publication errors
blocking. `tested: true` means functional qualification, not security approval.

## Workflow

1. Read instructions, existing workflows/actions, build tools, release configuration,
   and the affected source. Identify event, runner OS/architecture, container engine,
   credentials, and intended outputs. Distinguish review-only from implementation
   or actual publication requests.
2. Apply the repository contract and agreed exceptions. Inventory actual source
   languages and scripts, including extensionless files; do not prescribe checks
   for nonexistent inputs. Resolve consequential missing runner/credential inputs.
3. Implement the three-workflow execution contract, keeping routing, dependencies,
   conditions, matrices and permissions visible. Discover components from source, action metadata
   and build dependencies; do not add a central catalog manifest/lockfile or
   catalog-level `catalog/`, `config/`, `security/` trees. Root configuration
   covers shared policy; components own their git-cliff configs and changelogs.
   Build once and qualify the exact candidate. Emit `tested: true` only for
   functional success with verified integrity. Record advisory evidence separately.
4. Validate source selection and skipped/failed/cancelled dependencies. Use
   [dynamic matrices](references/dynamic-matrices.md) for changed-file workflows.
5. For container actions, read [Docker action contracts](references/docker-actions.md).
   Verify runner support, inputs/outputs, workspace permissions, and the actual image.
6. For releases or maintenance, read [publication](references/release-publishing.md).
   Apply its git-cliff bump policy, Keep a Changelog notes, annotated release tags,
   [release evidence contract](references/release-evidence.md), and OCI/ORAS distribution defaults with native-format
   and binary-download exceptions. Use the `conventionalcommits` and `commit`
   companions for message semantics and Git mutations respectively.
   Publish the tested artifact rather than rebuilding it; never invent a digest.
7. Run appropriate local checks and targeted fixtures; exercise remote paths only
   within the task's authorization and available access. Report evidence separately
   for syntax validation, image tests, hosted execution, and publication.

Use the same selector for matrices, publication plans and artifact-reuse validation.
Keep scan-only work distinct from rebuilding and from new publication qualification.
Before remote work, check the source-push identity's workflow permissions separately
from job, shared bot App, registry and signing credentials; do not expose tokens.

## Gotchas

- Test zero, one and several selected artifacts. `actions/download-artifact`
  v8.0.2 extracts one pattern match directly into `path` even when
  `merge-multiple: false`. For one `qualified-<name>` set the destination
  to `qualified/qualified-<name>` using the validated publication matrix.
  For several use `qualified/`; for zero skip download and verify all reused
  digests. Never weaken name, SHA, version, tested or checksum checks.

- A reusable workflow is called by `jobs.<id>.uses`; that job cannot also have steps.
- `uses:` does not imply a Docker action. Inspect `runs.using` and `runs.image`.
- Local nested `uses: ./...` resolves from the caller workspace, not automatically
  from a remote action's repository. Check out required sources explicitly.
- Separate jobs do not share a workspace or engine store. Transfer artifacts;
  aggregate matrix results from unique files rather than colliding output names.
- Skipped `needs` can suppress downstream jobs. Use explicit dependency results
  and status functions; never use `always()` alone to authorize publication.
- Inputs from events are untrusted: pass them via environment/arguments rather
  than interpolating expressions into shell source. Avoid executing untrusted PR
  code in privileged `pull_request_target` contexts. Scope tokens per job.
- Git tag filters are globs, not SemVer validators. A release tag must select
  qualified source/artifacts, not merely match a glob.
- A tag push made with ordinary `GITHUB_TOKEN` generally does not trigger another
  workflow. Choose a documented dispatch or scoped App-token flow when needed.

## Validation and output

Use the repository's actionlint version; if a Go-based one-off is needed, run a
verified pinned `go run github.com/rhysd/actionlint/cmd/actionlint@<version>`.
Resolve the version first, never execute placeholders. Actionlint checks workflow
syntax/expressions, not every action interface or hosted behavior.

Test relevant cases: empty matrices, missing history, renames/deletions, shared
dependencies, skipped and failed jobs, invalid inputs, filenames with spaces,
artifact ownership, partial retries, and release races. Keep reports on failures.

For an execution review, use the [hosted audit procedure](references/run-audit.md).
Trace all jobs through pinned composites to actual runtimes, including skipped
steps, build/pull overhead and bootstrap bridges. Inspect each image owner's
recipe, allowed bases and native variants. Paginate jobs, annotations and
artifacts; exclude credentials and private signing material.

Return `file:line → defect → consequence → correction` for reviews. For edits,
return changed paths, commands/results, evidence locations, and external setup
still needed. Do not publish merely to demonstrate a review finding.
