---
name: github-actions
description: >-
  Use when creating, reviewing, or debugging GitHub Actions workflows or action.yml:
  CI/release/maintenance orchestration, changed-file matrices, dedicated Docker actions with
  allowlisted runtime bases, GHCR publication, and release routing. Apply the user's catalog
  and Pantavisor CI conventions. Not for standalone Containerfiles, generic Git
  operations, or GitLab CI.
license: GPL-3.0-or-later
compatibility: Local validation requires actionlint; hosted execution and publication require GitHub access and appropriate runners/credentials.
metadata:
  version: "0.1.0"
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

## All repositories: visible workflow contract

- Default to exactly three files in `.github/workflows/`. Declare the named jobs
  directly in each file so opening it explains the graph shown in GitHub Actions:
  `main.yml` (name `main`) for branch pushes with
  `check`, `lint`, `build`, `test`; `release.yml` (name `release`) for tag pushes
  and manual preparation with `check`, `lint`, `build`, `test`, `release`;
  `maintenance.yml` (name `maintenance`) for schedules/manual maintenance with
  only `maintenance`. Detection and matrix outputs come from each chain's `check`;
  keep construction and qualification separate and release qualification self-contained.
- The Actions workflow list must show only `main`, `release`, `maintenance`.
  An additional workflow file requires explicit case-by-case approval and evidence
  that the hosted list still shows only those three. `workflow_call` alone does not
  prove invisibility. Check the Actions UI after rollout; distinguish historical
  entries from active files and report visibility as unverified until observed.
  Prefer sharing step actions over hiding a phase graph behind a `pipeline` job.
- Use `ubuntu-26.04` (AMD64) and `ubuntu-26.04-arm` (ARM64) for GitHub-hosted
  Linux jobs, including generated matrices and templates. These are host labels,
  independent of the container distribution.
- Only `release.yml` publishes release artifacts, pushes release refs or creates
  GitHub Releases. Grant publication credentials and write/OIDC permissions only
  to the release job that needs them, not to a shared caller or development jobs.
  A scoped Renovate App token for dependency changes is not a publication token.
- Require manual preparation and manual maintenance on `main` via their respective
  `workflow_dispatch` entrypoints. No `pull_request` trigger unless requested. Permit
  direct pushes to `main`; force-push protection belongs to repository settings.
- Development selects work from changes; release verifies the complete release
  set rather than only the push diff; schedules run maintenance only. Route manual
  maintenance separately so it cannot enter release preparation.
- On a branch push, `check` plans from the full `before` → `after` diff, including
  pushes integrating a PR. Invoke a Docker action only if files it handles or
  depends on changed, or if selected work requires its result. Apply this to
  each `uses:` step, not just its enclosing job. The planner itself must run to
  determine the selection. See [change selection](references/dynamic-matrices.md).
- Define and maintain all custom actions exclusively in `https://github.com/tdesaules/github-actions`,
  even if only one project uses them. Consumer workflows reference them with
  `uses: tdesaules/github-actions/<path>@<ref>`; never create or copy an action into a consumer repository.

## Catalog only: one Docker action, one task

- Keep each Docker action simple: give it one purpose, one input/output contract
  and one independently testable result. Validating inputs and checking the output
  are part of that task. Building an image, scanning it and publishing it are three
  tasks; connect them with named `uses:` steps, not a mode flag or all-in-one action.
- Publish dedicated images to `ghcr.io/tdesaules/github-actions/<image>`. The repository's
  `/actions` page is the execution UI, not the image registry.
- Give each specialized operation its own directory, `action.yml`, `Containerfile`,
  fixed-operation Go executable, README, and tests. Put linters under `lint/<linter>/`.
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
  references. Invoke operations with named, direct `uses:` steps; keep conditions,
  matrices, permissions and artifact transfer visible. Host Python, `docker run`,
  or composite host-script wrappers are not substitutes for these catalog actions.
- Qualify native AMD64/ARM64 images on hosted runners, then publish the exact
  tested archives/index without reconstruction. Distinguish implementation, image
  qualification/publication, workflow activation and observed hosted execution.
- Version the catalog globally with Git tags/GitHub Releases such as `1.2.3`, no
  `v` prefix. Reserve catalog SemVer for Git, not image tags; do not publish catalog
  images under SemVer or `latest` aliases. Keep upstream tool versions intact and
  document technical signature tags separately. Reuse unchanged image digests.

## According to the delivered artifact

Apply native archive, index, GHCR digest and catalog-wide version rules to catalog
images. For a binary, package, bootable image or source-only project, qualify the
actual deliverable on its supported platforms and use its release format. Do not
invent an OCI image or a second architecture to fill an empty phase. In every
case promote the exact qualified artifact; see [publication](references/release-publishing.md).

## Shared tooling and maintenance

- Keep Buildah, Skopeo, Syft, Grype and Cosign containerized. Use **Grype, not Trivy**,
  with non-blocking security reporting; highlight high/critical findings without
  making them a CI/release gate. Schedule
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
  Node actions pinned by commit. Inspect `runs.using`; `uses:` alone proves nothing.
- Preserve the narrow qualified Buildah composite launcher: `vfs`, `chroot`, inner
  `--network=host`, scoped seccomp/AppArmor options. Do not extend it to arbitrary
  engine launchers, socket mounts, privileged mode, extra capabilities, or daemon changes.
- Use composites to assemble `uses:` calls only when that reuse is needed; do not
  hide individual checks in a dispatcher. Reusable workflows delegate whole jobs
  only under the approved three-visible-workflow exception above; preserve
  explicit outputs and release gates across that boundary. A job container requires
  a genuine whole-job environment.
- Outside this catalog contract, an explicitly chosen Podman/Python composite can
  be valid GitHub syntax. Distinguish that validity from compliance with this policy.
- If bootstrap requires temporary bridges, document their removal condition and
  finish activation after publication. A green transitional CI is not completion.

## Workflow execution contract

Read [the job contract](references/job-contract.md) when creating or changing
any of the three workflows, job conditions, outputs, or release routing. It defines the required
event matrix, needs graph, output names, artifacts, and success criteria.

| Job | Responsibility | needs |
| --- | --- | --- |
| `check` | Validate source/event policy and emit a deterministic execution plan | none |
| `lint` | Run selected static checks; no release builds or runtime qualification | `check` |
| `build` | Build selected native candidates; emit untested archives/receipts | `check`, `lint` |
| `test` | Test exact candidates or published digests, generate SBOMs and scans | `check`, `lint`, `build` |
| `release` | Prepare images/references/tag, or verify a tag and publish the GitHub Release | `check`, `lint`, `build`, `test` |
| `maintenance` | Scheduled/manual Renovate, rescans and link checks, independently | none |

The first four jobs belong to both main and release; `release` belongs only to
release.yml and `maintenance` only to maintenance.yml. `needs` stays within each
workflow; never use a successful development run as release qualification.

Require every selected dependency to succeed. A skipped dependency is acceptable
only when check explicitly declared that phase empty. Tags never rebuild images;
maintenance never enters release. Never treat skipped required tests as success.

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
   catalog-level `catalog/`, `config/`, `security/` trees. Keep tool config at the root.
   `build` emits archives/receipts with `tested: false`; `test` verifies and executes
   those artifacts, generates SBOMs/scans, rechecks integrity, then emits `tested: true`.
4. Validate source selection and skipped/failed/cancelled dependencies. Use
   [dynamic matrices](references/dynamic-matrices.md) for changed-file workflows.
5. For container actions, read [Docker action contracts](references/docker-actions.md).
   Verify runner support, inputs/outputs, workspace permissions, and the actual image.
6. For releases or maintenance, read [publication](references/release-publishing.md).
   Apply its git-cliff bump policy, Keep a Changelog notes, annotated release tags,
   optional recommended assets, and OCI/ORAS distribution defaults with native-format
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

Audit all jobs across the three workflows for business-operation `run:` steps and temporary bridges.
Inspect every action's actual runtime, dedicated multistage recipe, allowed bases and
native variants. Test artifact pagination and exclude private signing material.

Return `file:line → defect → consequence → correction` for reviews. For edits,
return changed paths, commands/results, evidence locations, and external setup
still needed. Do not publish merely to demonstrate a review finding.
