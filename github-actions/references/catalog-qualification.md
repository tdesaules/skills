# Artifact-first action catalog exception

Only for the catalog publishing its own digest-pinned Docker steps and portable
composite archives. Keep preparation artifact-first for the native images.

## Explicit component graph

1. Discover each `steps/<family>/<name>/action.yml` and each public
   `composites/<path>/action.yml`. Ignore compatibility aliases as additional
   owners. Require independent `cliff.toml` and `CHANGELOG.md`. Take versions
   from released changelog headings, not a custom action metadata property.
2. `development.yaml` handles branch and tag pushes. Use `check → lint` then
   an explicit job per product. The step job `step-lint-lychee`, for example,
   calls `composites/catalog/oci` with a two-row AMD64/ARM64 matrix by default.
   Keep build, native tests, receipt checks, SPDX/CycloneDX, advisory Grype
   and artifact upload in the same architecture job. Do not count the global
   execution plan as a GitHub matrix. Respect the 256-row limit on every actual
   matrix, including publication fan-out.
3. Each `composite-*` job uses `composites/catalog/artifact` once on AMD64.
   Validate literal dependency pins, required inputs and metadata. Archive only
   tracked component files from the original version revision and verify their
   paths, modes, checksums and bytes. A new upstream release does not change
   a composite's version or pin. Run independent jobs in parallel unless a
   candidate is an actual prerequisite.
4. `release.yaml` runs manually on main. Qualify and publish the exact image
   digests before `release-prepare` updates versions, notes and both canonical
   and legacy action references. Atomically push one annotated global tag and
   a scoped commit with a rationale. Use no manual version or recovery input.
5. On the tag, verify native references without rebuilding. `publish` promotes
   versioned step indexes and publishes composites with ORAS. `release` checks
   the full inventory and records both product families in the release evidence.
   Never authorize writes when a required selected job was skipped.
6. `maintenance.yaml` remains independent. When Cosign verifies earlier images,
   match the exact issuer, repository, signing workflow and main ref. Fulcio
   can identify the called `image.yml`, not the caller. Continue after a failed
   digest, report every outcome and keep verification advisory.

For rollout, first publish the new controllers with the working graph. Rehearse
in a disposable clone via `uv run scripts/test-catalog-topology.py` in the
catalog. Follow its `docs/component-topology.md`: from the verified release
run `uv run scripts/catalog_topology.py controls`, commit the reviewed job
composites separately, then run `uv run scripts/catalog_topology.py callers`
and commit the workflow pins. Preserve the referenced SHAs.
Do not activate the new graph against old images or infer hosted success from
the local rehearsal.

## Signed preparation evidence

For `tdesaules/github-actions` only, cap publication fan-out at 20. This is
a ceiling, not a reservation. Keep full selection on missing history. On
non-main development branches only, `ENABLE_ARM64=false` permits AMD64 alone
unless the diff names ARM64 or AArch64 paths. Unset means both platforms.
Never use a branch run or a single-platform result as release evidence.

After activating the published controllers, a tag may reuse the signed
qualification from its direct parent’s manual preparation on `main`. A new
preparation may reuse the previous annotated release’s preparation for
unchanged inputs only. Recompute the diff including build context, shared
dependencies, fixtures and test harness. Keep tag-specific tests fresh.

Check the GitHub OIDC issuer, exact repository and `release.yaml` identity,
successful run and attempt, source, tag lineage, component version, index
and native digests, and checksums of the actual passing reports. Allow a
skipped job only for its own verified pair. Retain provenance and original
diagnostics. Missing, expired, corrupt or untrusted evidence means fresh
qualification, not a failed security gate. Keep registry integrity checks
and full publication inventory blocking. Before controller activation,
keep the full native qualification path.

## Component-owned native suites

The job ID identifies the **product**. A `step-*` job calls one pinned
`composites/catalog/oci`; a `composite-*` job calls `composites/catalog/artifact`.
Only the catalog's native harness resolves local actions from the exact checkout.
These internal suites are neither public ORAS products nor consumer CI helpers.

1. Keep common build, runtime, security, final integrity and receipt gates in
   the native job. Put product-specific runner scenarios in
   `steps/<family>/<operation>/tests/action.yml`. Exercise the real candidate
   via a literal path under `./.candidate-actions/` after binding the tested
   archive or published digest. Follow the planner's `candidate` field: legacy
   aliases use `<family>/<operation>`, new owners without an alias retain
   `steps/<family>/<operation>`. Keep fixtures and negative assertions
   in the same suite as their step IDs. Assert expected failures and absent
   outputs before issuing a successful receipt. Forward only needed inputs
   (`row`, `port`, `candidate-image`, `rust-source-sha`).
2. For suite additions, removals or input changes run
   `uv run scripts/catalog_topology.py native` in the catalog. Review and commit
   the generated family routes under `workflow/catalog-native/tests/`. Match
   the planner's image ID, including legacy names such as `check-test-links`
   for `steps/lint/lychee`. Never interpolate `uses:` or generate YAML on the runner.
3. Check suite and helper selection in both the Go planner and local Python
   tooling. Run `go test ./shared/catalog -run NativeQualification` and
   `uv run --with PyYAML==6.0.3 python scripts/validate-actions.py`.
   Verify both hosted architectures. Follow the workflow pin through `catalog/check`
   to the selector's actual published digest; changing source alone cannot activate it.
4. Audit nested action outcomes against `runtime-test`, `rebuild` and `scan`.
   A digest retest can legitimately omit the build, archive upload and scan.
   Expect the common runtime check even without a dedicated suite. On rebuild,
   verify the exact archive and functional receipts; on tag, check release
   evidence including CycloneDX. A successful outer `oci` step alone does not
   prove that the selected suite ran.

## Validate the actual planner first

The following fields describe logical interfaces. The deployed catalog may map
these to a parent `catalog.yml` and per-image `image.yml` workflow, for example
`image-matrix`, `has-images`, `build-matrix` and `has-build`. Check the pinned
inputs/outputs and their mappings rather than copying the example names.
The existing catalog is an explicit exception to the consumer graph. Never
migrate its own workflows merely to onboard another consumer.

Compare the **same revision, event and diff** with the hosted execution plan.
Count owners, not aliases or composites. Validate both legacy families and
`steps/<family>/<operation>` owners. A published selector embeds its discovery
code; updating Go source alone can leave a green hosted run with missing rows.
If the selector or embedded publication planner is stale, stop before a catalog
release. Consult the catalog's `steps/README.md` and the applicable bootstrap
procedure. Verify native control archives, source, attempt, platform, receipts
and remote digests before activating control pins. Verify that new owners are
then qualified on both platforms. Repin composites and consumers separately.

## Legacy plan mapping and qualification invariants

check is the sole source of selection for development/prepare/publish. Emit these
job outputs through action outputs mapped to `jobs.check.outputs`:

| Output | Type / meaning |
| --- | --- |
| `mode` | `development`, `prepare`, or `publish` |
| `source_sha` | Exact checked-out source commit; never a mutable branch name |
| `version` | Next catalog version for prepare, tag version for publish; empty for development/no bump |
| `has_lint` | String `true` iff lint_matrix has entries |
| `has_images` | String `true` iff build_matrix has entries; always false on tags |
| `has_tests` | String `true` iff test_matrix has entries |
| `has_release` | String `true` only for a nonempty-version prepare/publish plan |
| `lint_matrix` | JSON object with include entries: `id`, `action_path`, `runner`, `files` (array of literal paths) |
| `build_matrix` | JSON object with include entries: `component`, `directory`, `arch`, `runner` |
| `test_matrix` | JSON object with include entries: `component`, `arch`, `runner`, `source`, `digest`, `runtime_test`, `scan` |
| `plan_artifact` | Unique name of the uploaded plan artifact |

Use `source: candidate` for test entries consuming this run's build archives;
`digest` is then empty. Use `source: published` with a verified immutable digest
for unchanged, metadata-only, scan-only, and tag verification entries. The two
test flags are JSON booleans; at least one must be true. Every build entry must
have a matching candidate test entry with both flags true. Prepare/publish must
cover the complete expected component/platform set. Test and scan new candidates
and every published pair without valid signed preparation evidence.
A selected phase is never optional.

Empty matrices are `{"include":[]}`; gate the job before matrix expansion. Booleans
in job outputs are strings, so compare to `'true'` rather than testing truthiness.
Use JSON serialization for filenames (including spaces); never split on whitespace.
The lint entry's action_path identifies the expected implementation for plan
validation; it is not a dynamic uses expression. GitHub step uses references must
be literal. Declare each specialized action explicitly and select its step with
`if: matrix.id == '...'`; reject unknown IDs/paths rather than dispatching arbitrary tools.
For large file lists/matrices, partition within GitHub's limits or transport file
lists via the plan artifact with an explicit action input contract; do not truncate.

The plan artifact contains schema_version, mode, source_sha, version, comparison
range, selection reasons, expected components/platforms, verified published digests,
and planned archive/result names. It is generated evidence, **not** a committed
catalog manifest/lockfile. Reject duplicate keys, missing components, unresolved
ownership, or inconsistent flags/matrices. Use the same selector for reuse checks.

## check

- **Inputs:** event/ref, immutable checkout, required Git history, source/action
  definitions, tool configs, previous release and bump policy when applicable.
- **Work:** validate event/ref/version, identify actual languages and dependencies,
  detect changed paths including renames/deletions, compute selection and validate
  the plan. Verify action/image ownership and referenced metadata shape. Resolve
  existing published digests as needed; do not run linters, builds, or full scans.
- **Outputs:** the scalar/matrix outputs above and a source-bound plan artifact;
  a summary explains skipped phases and no-bump decisions.
- **Success:** complete, reproducible, internally consistent plan for the exact
  source. Missing Git history or an invalid release/tag is failure, not empty work.
- **Permissions:** source read and only required registry read; no publishing keys.

## lint

- **Inputs:** check plan and lint_matrix; `needs: [check]`. Run only after check
  succeeds and has_lint is true. Each matrix entry invokes a named specialized action.
- **Work:** check only existing applicable inputs: actionlint for workflows,
  action metadata validation separately, ShellCheck for shell, Hadolint for build
  recipes, and repository-defined formatting/static checks for Go/Python/Markdown/
  YAML/TOML as present. Do not install or run a language linter without its inputs.
  Distinguish extensionless scripts and domain-specific .conf files from generic formats.
- **Outputs:** uniquely named linter reports and exit results, retained on failure.
- **Success:** every selected check passes. Formatting fixes, unit/runtime tests,
  image builds and vulnerability scans belong elsewhere. Use read-only permissions.

## build

- **Inputs:** build_matrix/plan, source checkout; `needs: [check, lint]`. Require
  successful check and lint, or lint skipped only when has_lint is false.
- **Work:** use the dedicated Buildah action and the qualified launcher profile to
  build each selected component natively on AMD64/ARM64. Enforce the container
  allowlist on each delivered final runtime. In `tdesaules/github-actions`
  it also covers build-only stages and external donors.
  Prefer scratch where the runtime closure fits;
  otherwise use a compatible allowlisted runtime and document its requirements.
  Use bounded matrices with fail-fast false.
- **Outputs:** one OCI archive per component/platform and an untested receipt:
  schema_version, source_sha, component, arch, candidate/version identity,
  archive filename, SHA-256 checksum, workflow run/attempt, and `tested: false`.
- **Success:** complete expected archive set, checksums and valid receipts. No image
  qualification marker, production registry push, signing, tag, or GitHub Release.
  Candidate transport in an isolated test registry is not release publication.

## test

- **Inputs:** test_matrix/plan, exact build artifacts or pinned published images;
  `needs: [check, lint, build]`. Permit skipped build only when has_images is false.
  Lint's selected-or-empty rule still applies. No tests selected means skip the job.
- **Work:** verify source/component/platform and checksums before execution. Run
  relevant unit/contract tests and native action runtime tests for runtime_test
  entries: valid/invalid/missing inputs, exit codes, spaces, read-only inputs,
  writable output ownership and actual output interfaces. Build and test any
  test-only harness separately; never rebuild the candidate being qualified.
- **Scanning:** attempt Syft SBOMs and Grype reports for scan entries; report DB
  freshness, high/critical findings, advisory uncertainty and tool errors without
  failing the job. Use isolated non-blocking security steps and retain real outcomes.
  Recheck archive integrity after tests/scans; artifact mismatches remain blocking.
- **Outputs:** candidate entries produce qualified archives/receipts with
  `tested: true` after required functional tests and exact-artifact checks succeed,
  with separate advisory security status. Published-image entries
  produce digest-bound verification reports, not new candidate publication receipts.
  Scan-only work never claims runtime qualification. Use unique per-entry artifacts,
  not colliding matrix outputs.
- **Success:** all selected functional checks succeed with a complete, unambiguous
  qualification evidence set. Missing functional results, skipped required tests or
  stale/mismatched receipts block release; scan findings, missing SBOMs and security
  tool failures do not. A scan-only entry reports errors without claiming runtime
  qualification. Record hosted execution separately from container-only tests.

## release

- **Inputs:** plan and all required lint/qualification evidence;
  `needs: [check, lint, build, test]`. Run only for has_release=true in prepare or
  publish mode; never on a branch push or maintenance event.
- **Gate:** reject failed/cancelled dependencies and any skipped selected phase.
  Reconcile exact expected component/platform results, paginate artifact listings,
  validate checksums and compatible source/run attempts. Matrix success alone is
  insufficient. Allow skipped build on tags or metadata-only preparation; required
  tests must still succeed.
- **Prepare:** publish exact qualified new archives/index to the personal GHCR
  namespace, attempt non-blocking Cosign signing/verification of remote digests,
  preserve exact verified reused image digests,
  update action references/notes with one writer, recheck main and tag absence,
  then create a `chore(release): version X.Y.Z` commit with a why-body and an
  annotated no-v SemVer tag on that commit; atomically push both. Use the trigger
  credential flow documented by the release policy. Do not create the GitHub
  Release here; the tag run does that.
- **Publish (tag):** verify tag/version/source policy, all published image references
  and complete functional test evidence. Attempt advisory signature/attestation
  verification without gating publication on its result; create/update only
  the matching GitHub Release notes/assets idempotently, using Keep a Changelog
  notes and the [release evidence contract](release-evidence.md). Publish without draft or
  prerelease status; update latest only for the newest stable version. Never rebuild images,
  mint a new tag, move an existing tag, or republish replacement images.
- **Outputs:** release evidence with image source commits, final catalog commit,
  version/tag, verified registry digests, actual signing/verification outcomes, and observed release URL
  when created. Reused images retain their own proven source commit; the later
  reference-update commit must not be misrepresented as their build source.
- **Success:** published artifacts and references are verified, all writes match
  the captured source/version, and no incomplete set is promoted. Scope contents,
  packages and OIDC permissions to the operations used. Serialize release writes
  with cancel-in-progress false; still detect main advancing outside the workflow.
