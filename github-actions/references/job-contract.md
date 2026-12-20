# Consumer job contract

## Routing

| Event | Workflow | Required work |
| --- | --- | --- |
| Push to main | `development.yaml` | Full source checks, shared tests and lint; affected components only; no publication |
| Other branch push | `development.yaml` | `check`, selected `lint` and explicit component jobs; no publication |
| Manual on main, no inputs | `release.yaml` | `release-prepare` only; no lint, artifact builds, tests or publishing |
| Stable annotated tag push | `development.yaml` | Validate and qualify the release set, distribute and create the release |
| Schedule or manual on main | `maintenance.yaml` | `maintenance` only |

Reject other manual refs explicitly. Prevent duplicate branch qualification
only for the App-generated release commit on main, never by adding a skip-CI
marker to the tagged commit. A skipped branch run can remain visible.
Set the same top-level `run-name` in every entry workflow:

```yaml
run-name: '(${{ github.ref_type }}/${{ github.ref_name }}): ${{ github.workflow }}'
```

Examples: `(branch/main): release`, `(branch/main): maintenance` and
`(tag/1.2.3): development`. GitHub evaluates the title before jobs. Keep it
independent of commit messages, scope validation and release routing.
Disable cancellation for publications, serialize writes, and guard against main advancing.

## Planning

`check` owns repository prerequisites (commit subjects and scopes, text files,
conflicts, symlinks, valid workflow wiring), target resolution and selection.
Require `type(scope): description` or `type(scope)!: description` for ordinary
commits in this user's repositories. Validate each incoming non-merge commit
against its own changed paths, not the combined push. Use the `conventionalcommits`
companion for message semantics. Treat generated tag subjects separately.
Identify actual components from source; compare exact names with the static
jobs and their downstream gates. Reject orphan, missing and miswired jobs.
Use NUL-delimited paths, both sides of renames, deleted paths, full before/after
history and a merge base for first branch pushes. Missing history is an error.
Use Git operations compatible with the repository object format: support full
SHA-1 and SHA-256 IDs and their corresponding all-zero sentinels. Do not confuse
object IDs with archive SHA-256 checksums. Verify checkout support separately.

Expose a pinned target commit, version/tag, per-component source and version,
JSON selection flags, literal linter file lists, verified reused digests and any
publication matrix. Prefer a named plan artifact for large inputs. Job outputs
are strings; compare explicitly or parse JSON. Plan both dependencies and steps:
a changed application may require its container and then its Helm chart; a
chart-only change need not rebuild the application. Use only actual dependencies.

### Skills consumer interface

Read `action.yml` at the caller's pinned SHA. In `tdesaules/skills`,
`composites/skills/check` exposes these outputs through the `check` job:

| Key | Meaning |
| --- | --- |
| `target`, `tag` | Full checkout commit; global version on tag pushes only |
| `versions`, `sources` | JSON maps of individual versions and original Git commits by skill |
| `components` | JSON map of booleans for **all** declared component IDs |
| `lint`, `has-lint` | Literal path arrays by linter and a string selection flag |
| `reused` | Previously resolved immutable references to recheck before release |
| `matrix`, `publish` | Independent publication rows and a string flag for a nonempty matrix |

Require the component set to match the job graph. Do not mix these keys with
catalog-specific `has_images` or `test_matrix` flags. A skill name like
`github-actions` is accessed via `fromJSON(needs.check.outputs.components)['github-actions']`.
The planner's internal `test-suite` signal selects the validator, repository
and isolated integration tests **once** in `check`, on the target checkout.
Regression tests may exercise a temporary release but must not publish. Report
discovered and selected counts separately from per-job validation counts.

## Qualification

Each job calls one central composite. Keep one named Docker step per operation.
Gate lint by relevant files and each linter by its actual inputs. For an explicit
component job use the matching plan key, name, revision and version. Package
once, test the exact payload, preserve modes, run applicable unit, integration,
coverage and runtime checks and attempt advisory SBOM/Grype reporting. Bind
qualification to the source, component, version, architecture when relevant,
run and SHA-256. Transfer artifacts by unique names. Never promote scan-only
results or assume separate jobs share files. See [composites](composite-actions.md).

For example, `src` → `container` → `chart` requires explicit `needs`. If a job
uses a native matrix, dependants wait for the full matrix. Use separate job IDs
when the downstream phases require per-architecture edges. Do not dynamically
select a `uses` path or expect `max-parallel: 1` to enforce dependency order.

## Delivery gates

Use `!cancelled()` and inspect each dependency directly. Require successful
`check`; a selected job must succeed and an unselected job must be skipped.
Reject missing flags and skipped required work. Example fragment for Helm:

```yaml
needs: [check, lint]
if: >-
  ${{ !cancelled() && needs.check.result == 'success' &&
      ((needs.check.outputs.has-lint == 'true' && needs.lint.result == 'success') ||
       (needs.check.outputs.has-lint == 'false' && needs.lint.result == 'skipped')) &&
      fromJSON(needs.check.outputs.components)['helm'] == true }}
```

Gate `publish` and `release` independently by push event, tag ref type,
validated version equal to `github.ref_name`, successful prerequisites and each
expected component result. An empty publication matrix must skip before
expansion; allow a release with verified reused artifacts where applicable.
Use per-component receipts, not colliding matrix outputs. Missing, duplicate,
expired or mismatched evidence blocks publication. Only dedicated security
steps may continue on error; keep real outcomes and diagnostic uploads.

## Recovery and maintenance

Reject unannotated, moved, malformed, non-main or inconsistent tags. Pin the
checkout by event SHA with full history to preserve annotated tag objects.
Keep `development` push-only. Retry a transient failure on the original tag run.
The next versioned tag automatically reconciles the required set without a manual
recovery input. A Git tag does not prove registry availability. Backfill missing
versions from their original release sources. Only an authenticated registry
manifest 404 indicates absence. Authentication failures,
conflicting bytes and registry outages are not evidence of absence. Recheck
all references before recording the GitHub Release. Never move a tag.

Schedule maintenance independently. Authentication and Renovate failures
fail the job. Continue independent checks after failures: use an explicit
status function such as `!cancelled() && steps.sbom.outcome == 'success'`
for Grype so GitHub's implicit `success()` cannot skip it after another error.

Validate local links offline as a required source check. Run external HTTP(S)
checks only in maintenance. Use `steps/maintenance/check-links` once per
document set so Lychee shares its host limits. Allow a repository TOML override
through `link-config` when required. Report 404/410 first; flag 403, 429,
timeouts and 5xx without treating them as proof of dead links. Keep external
findings and tool failures advisory. Upload `external-links.json` even on
failure and distinguish `clean`, `findings`, `tool_error` and a skipped step.

## Catalog-specific exception

Only when a catalog pins its own published Docker image digests before Git tagging,
use the [artifact-first image contract](catalog-qualification.md). Do not apply
its image-specific matrix, pre-tag qualification or tag build skip to consumers.

## Acceptance cases

Exercise empty, docs-only, component-only, shared dependency, rename, delete,
addition, missing job, wrong manual ref, no bump, successful and failed tags,
failed/cancelled tests, missing publication, conflict and retry, and independent
maintenance. Verify syntax, local execution, hosted runs and publication separately.
