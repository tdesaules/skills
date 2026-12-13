# Change selection and dynamic matrices

Declare every application component as a literal job in `development.yaml`.
Select with plan flags, not a component matrix. Only independent variants or
publication fan-out justify a matrix. Explicit jobs let `container` depend on
`src` and `chart` depend on `container`; a matrix row cannot be a `needs` target.

## Consumer selection

Keep three decisions separate:

| Decision | Evidence | Result |
| --- | --- | --- |
| Commit validation | Each incoming non-merge commit's declared scope and its own paths | Accept or fail `check`, even if a later commit undoes the change |
| Branch execution | Net push diff, relevant configuration, affected dependants and prerequisites | Select explicit jobs and individual steps |
| Versioning | Validated component history since the previous stable tag, type and breaking markers | Apply the highest applicable bump per component |

For example, `fix(helm)` followed by `docs(readme)` still selects Helm if its
files differ at the end of the push. If an intervening commit fully restored
Helm, validate all three messages but do not build Helm solely because its
scope appeared. A `docs(helm)` edit to a shipped reference can require archive
qualification without a version bump. A shared validator edit can require
testing every skill without changing every version.

Explain each selection with the changed input or dependency that requires it.
Report declared scopes separately from the computed plan. Never intersect
the affected component set with the list of scopes. If dependency resolution
is uncertain, select conservatively and explain why.

Use the [consumer contract](job-contract.md) for event and output names.
For a branch push compute the net file diff from `before` to `after`; validate
all incoming non-merge commit subjects independently of that net diff. A
root README change needs documentation checks, not all packages. Files under
`helm/` in the skills repository belong to the `helm` skill, even Markdown
shipped in its archive. Changes to a shared validator or workflow can select
the entire collection. Test-only changes run shared suites without forcing
unrelated archive builds. Emit the reason and the exact selected names.

On each tag verify the entire intended inventory, not just the tag push diff.
Qualify changed versions and missing deliveries using their original sources;
verify reused immutable identities. A change to an upstream component may
select compatibility checks without changing downstream package versions.
Do not confuse build, test, rescan, backfill and version-bump eligibility.

A false step condition prevents execution, but the runner can still download
or build nested actions when preparing a selected job. Keep expensive shared
tests in `check` once, inspect setup costs and prefer published digests.

## Action catalog selection only

The image-specific examples below apply to the artifact-first Docker action
catalog, not the consumer tag flow. See [catalog qualification](catalog-qualification.md).
`has_images` means nonempty build_matrix in the example contract; separate
has_lint/has_tests flags gate lint_matrix/test_matrix. Catalog tag validation
selects published-image tests, never builds.

## Discover components from source

Derive stable component names, source directories, image ownership and platforms
from actual action metadata and Containerfiles. Do not introduce a central catalog
manifest/lockfile or catalog-level catalog/config/security trees. Keep necessary
tool configuration at the root. Derive dependencies from COPY/ADD,
shared source imports and action references. Reject duplicate owners and
missing source relationships; incidental Containerfiles are not automatically
publishable actions. State any conservative fallback for unresolved dependencies.

Parse local COPY/ADD sources, including JSON/quoted paths, spaces, wildcards and
directories, and RUN bind mounts sourced from the build context. Distinguish these
from remote ADD downloads and COPY/mount sources referring to another stage or
image. Apply the builder's ignore-file precedence and negation semantics. Include
deleted source paths and both sides of renames without requiring the old file to
exist. Select conservatively when variable sources cannot be resolved; do not
silently omit dependencies. Test root files such as LICENSE as well as shared code.

Use the same current selector implementation in matrix generation, publication
planning and artifact-reuse validation. A planner carrying a stale embedded selector
can disagree with the workflow even when both validate successfully in isolation.

For a branch push, seed the plan with operations affected by changed inputs,
then include their required prerequisites transitively. Record the changed path
or the selected operation that needs each prerequisite. `needs` orders jobs;
it does not itself justify selecting them. Gate each Docker `uses:` with the
plan, either through an already selective matrix/job or an explicit step `if:`
when a job contains multiple independent actions. For example, a ShellCheck
step must not run just because a Markdown check selected the same lint job.

Selection policy:

| Change/event | Selection |
| --- | --- |
| Image recipe/dependency | That image, its tests and action integration |
| Action metadata only | Native tests against the published digest, without rebuilding |
| Tool configuration | Its relevant checks/tests |
| Vulnerability policy/review | Affected published-image scans, without rebuilding unless build inputs also changed |
| Shared helper/base | Source-derived dependants |
| Docs only | Text/Markdown checks, no image build |
| Removed component | Removal/reference validation, no missing-directory build |
| Release preparation | Changed components since previous release, plus catalog-wide coherence |
| Release tag | Validate all release references, regardless of tag push diff |
| Schedule | Maintenance set, no push-diff selection |

For branch pushes compare event `before` and `after`, including multi-commit
pushes and merge, squash or rebase integration of a PR. A related change in an
earlier pushed commit still counts if present in the net diff; do not inspect
only the head commit or the last commit's file list. Handle the zero SHA on new
branches explicitly. For new branches, fetch the default branch and use a defined
merge-base policy. Fetch required objects/history instead of silently falling back
to `HEAD~1`. For release preparation use the previous release range. Parse Git's
NUL-delimited output, include both sides of renames, and handle deleted files without
trying to lint nonexistent paths. Filter actual text files, including extensionless
scripts; do not recursively scan ignored Yocto checkouts/build products.

## Outputs and job conditions

Emit build_matrix as a JSON object such as:

```json
{"include":[{"component":"lint-example","directory":"steps/lint/example","arch":"amd64","runner":"ubuntu-26.04"},{"component":"lint-example","directory":"steps/lint/example","arch":"arm64","runner":"ubuntu-26.04-arm"}]}
```

Also emit `has_images=true` or `false` as an explicit string output. Guard the
build job with it; place runtime_test/scan flags in the separate test_matrix.
Guard the test job with has_tests, not has_images. Each
matrix entry is an independent job instance, not a parallel
step. Use `max-parallel` to bound runner/disk pressure and `fail-fast: false` when
all independent results are useful. Available runners and account concurrency
limits still cap actual parallelism. GitHub currently limits a matrix to 256 jobs;
check current platform limits before designing larger catalogs.

Be precise with `needs`: skipped dependencies can suppress downstream jobs even
when a file-change expression looks true. A job that allows lint to be skipped
but rejects failures/cancellation can use a condition shaped like:

```yaml
if: >-
  ${{ !cancelled() && needs.check.result == 'success' &&
      ((needs.check.outputs.has_lint == 'true' && needs.lint.result == 'success') ||
       (needs.check.outputs.has_lint == 'false' && needs.lint.result == 'skipped')) &&
      needs.check.outputs.has_images == 'true' }}
```

Include every required dependency in `needs`, and tighten release conditions to
require its necessary validations. Do not use `always()` alone for publication.
Workflow-level path filters cannot express all job/step dependencies and release
exceptions; avoid filtering out events needed to compute the selection.

## Separate construction and qualification

The catalog qualification chain owns its plan and artifacts. Never pass needs
across workflow runs. The following separate jobs are catalog-specific.
Derive selection before checks, pass outputs from check, and keep build/test as
separate jobs with bounded, non-fail-fast native AMD64/ARM64 matrices.

- `build`: construct selected images with the published Buildah action and emit
  OCI archives plus checksums/source-bound receipts with `tested: false`.
- `test`: download and verify those receipts, test the exact candidate runtime
  and native action interfaces, retain positive/negative/permission diagnostics,
  attempt advisory Syft SBOMs and Grype scans, recheck integrity, then emit
  `tested: true` after functional success, with separate security status.
- Do not rebuild catalog images in `test`. Synthetic builds are appropriate when
  testing Buildah itself. Metadata-only selection uses existing published images.
- `release`: require successful qualification for selected work. Handle empty
  selections, separately validated artifact reuse and tag verification explicitly.

Keep `scan` independent of `rebuild`; rebuilding selects advisory scans, but
a review-policy change need not rebuild. For scan-only work, retrieve the native
variant from the immutable published index and retain an archive for SBOM/review
and scanning. Verify platform and image ownership, preserve its digest, and refuse
to overwrite a build archive. Retain diagnostics even on scan failure. Do not emit
new `tested: true` publication metadata or qualified publication archives for
scan-only work. Keep security outcomes non-blocking for both build and scan-only
paths; report high/critical findings and unavailable evidence instead of failing CI.

Use an isolated job service to transfer candidates by digest. Keep external
publication TLS-verified and private HTTP limited to the documented fixture
transport. Do not request generalized socket mounts or alter the host daemon.

## Artifacts and aggregation

Jobs may land on different runners. Even on persistent self-hosted infrastructure,
do not assume a shared workspace or engine store. Transfer untested archives from
`build` to `test`, and qualified archives with SBOMs/reports/metadata to release.
Keep build receipts distinct from qualification markers. Use unique
names containing component, platform and relevant execution identity. Avoid local
tags shared by concurrent builds on the same host.

A matrix job output named `digest` is not a deterministic map of image digests:
instances overwrite the same output key and completion order is not guaranteed.
Upload one result file per component/platform, then aggregate in a non-matrix step
or job after all required instances finish. Reject missing/duplicate results and
verify they belong to the intended source commit/version before publication.

Never use colliding concurrent matrix outputs as the publication record.
Aggregate per-component qualification artifacts in the release job through a dedicated action.
Require the exact source revision and expected component/architecture
set; reject incomplete or duplicate results.

Test artifact listing beyond 100 entries: two build/test matrices can span several
API pages. Check the pinned downloader's pagination and checksum behavior. Make
public reports readable by the uploader despite differing container/runner UIDs.
Exclude ephemeral keys and private signing configuration from broad report globs.
On partial retries, preserve candidate identity and derive the complete expected
component/architecture set from the intended release source. Successful results
may come from different attempts of the same source run; selecting only the last
attempt can discard required results. Use stable per-component/platform/run names
with explicit overwrite semantics, or select the latest compatible legacy attempt
per key. Never fall back to an older success after a newer result failed validation.

Paginate listings and select immutable artifact IDs, not a broad download pattern.
Reject missing, expired or ambiguous results. Recheck source-run completion,
success, revision and attempt after selection to detect a concurrent rerun. Verify
downloaded archive hashes, qualification markers, exact revision, uniform candidate
version and expected set again before publication. IDs alone do not prove content
integrity, and results from incompatible runs must not be combined to pass validation.

For multi-platform images, preserve the platform manifests and publish an index;
do not accidentally release only the runner's native platform after an archive
round trip. Treat registry digests as authoritative after push.

## Regression cases

Test ordinary pushes, new branches, root commits/no prior release, renames,
deletions, spaces in filenames, action-only changes, config changes, shared
dependencies, empty selection and malformed action/image relationships. Test job routing
for success, skipped lint, failed lint, cancelled build and tag events. Unit tests
of a selector do not replace a real GitHub run of job/step conditions.

Official references:

- https://docs.github.com/en/actions/using-jobs/using-a-matrix-for-your-jobs
- https://docs.github.com/en/actions/using-jobs/defining-outputs-for-jobs
- https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions
