# Repository CI

This collection pilots a tag-first release pipeline. Its event routing overrides
that of the Docker action catalog described in the `github-actions` skill.

| Workflow | Event | Work |
| --- | --- | --- |
| `development` | Branch push, including a merge on `main` | Check, lint and qualify affected skills; no publication |
| `release` | Manual dispatch on `main`, no inputs | Prepare one version commit and one annotated tag, or report no changes |
| `development` | Tag push | Qualify the tagged checkout, publish changed or missing archives, then publish the GitHub Release |
| `maintenance` | Monday 03:00 UTC or manual on `main` | Source SBOM/Grype scan, Renovate and external link checks |

There is no pull request trigger. The release App's generated branch commit
is excluded from qualification by actor type, author and subject; a skipped
branch run may still be visible. The tag is qualified independently. Portable
archives need only one AMD64 run per phase. On branch pushes, `publish` and
`release` appear as skipped jobs. Only `publish` uses a matrix, one job per
changed or missing skill on a release tag.

## Release procedure

1. Install the shared GitHub App on this repository. Configure `BOT_APP_ID`
   (variable) and `BOT_APP_PRIVATE_KEY` (secret). Allow the App to write contents,
   including `main` and version tags. Allow the tag workflow to write GitHub
   Packages and Releases. For Renovate, enable its repository and PR permissions
   and disable any duplicate hosted Renovate installation.
2. Push the workflows and changes to `main` and check the branch run. Run
   **Actions → release → Run workflow** on `main`. The first dispatch creates
   `1.0.0` for the catalog and every current skill. This is a real release.
3. Inspect the new `development` run on the tag. Confirm the GitHub Release contains
   the previous and current versions, change status and immutable references
   for all active skills, plus any removals, relative to the previous stable
   Git tag. A backfilled archive is not a new version. GHCR visibility is independent of repository
   visibility; configure package access for the intended consumers.
4. For a transient failure, rerun the tag run. This uses the original workflow.
   If a workflow fix is required, the next versioned tag automatically backfills
   missing packages still required by that version. It does not create historical
   GitHub Releases. Never move an existing tag. `development` is push-only.

`check` verifies the annotated tag, its preparation commit and ancestry on
`main`. It pins the target SHA and checks GHCR for every version in the catalog.
Only a missing manifest (HTTP 404) schedules a backfill. Access errors and outages
fail the run. Unchanged skills are recovered from the tag that introduced their
version, so later documentation edits do not change the original payload.
Existing digests are pinned for the run. For versions changed by the selected
tag, a retry verifies the published bytes against the original build inputs
instead of pushing over them. The GitHub Release uses the tagged changelog and
requires all expected OCI references.

For each new skill initialize `metadata.version` to `"0.1.0"`, copy
[the template](../skill/references/collection-cliff.toml) to its `cliff.toml`
and add `CHANGELOG.md` with `# Changelog` and `## Unreleased`. Do not bump
versions manually. Each skill's git-cliff configuration selects changes in its
directory since the previous global tag. Preparation checks each selected
commit's scope against the directory, rejecting missing or mismatched scopes.
The shared `skills` scope applies to the directories touched by a coupled change.

| Highest change | Skill | Catalog |
| --- | --- | --- |
| `fix` or `perf` | Patch | Patch |
| `feat` | Minor | Minor |
| Breaking change of any type | Major | Major |
| New skill | 1.0.0 | Minor |
| Removed skill | Removed | Major |
| Other changes alone | No bump | No bump |

Apply the same impact rules to repository-only scopes using the root
`cliff.toml`. The catalog takes the maximum of that impact and the skill
changes. For example, `fix(ci)` alone creates a patch with only the root
changelog staged; `ci(actions)` alone creates no tag. After a failed tag,
keep it immutable and release the fix normally. Recover missing packages
from the tags that introduced their versions, even across catalog-only tags.

The highest level wins once per skill and once across the catalog. Changes
without a bump ship with the next version of that skill. The root `cliff.toml`
renders the aggregate notes. Preparation records versions and notes in one commit
and atomically pushes it and its tag. Build and publication read that snapshot.

Each package contains the tracked files in one skill folder, with deterministic
order, times, ownership and executable modes. Test compares every archive member
with Git and verifies the build receipt. ORAS publishes the
same bytes under `ghcr.io/tdesaules/skills/<name>:<skill-version>`. No catalog
OCI artifact or per-skill Git tag is created. For example, after publication:

```bash
oras pull ghcr.io/tdesaules/skills/helm:1.0.0
tar -xzf helm-1.0.0.tar.gz
```

Prefer the immutable digest from the GitHub Release for reproducible installs.

### Identify a skill in GHCR

ORAS is the client, not the artifact type. A runnable image and a skill can
both use an OCI image manifest. Inspect the declared type and payload instead
of relying on the registry UI or the manifest's top-level `mediaType`:

```bash
oras manifest fetch ghcr.io/tdesaules/skills/helm:1.0.0 |
  jq -e '.artifactType == "application/vnd.tdesaules.agent-skill.v1"
    and (.layers | length) == 1
    and .layers[0].mediaType == "application/gzip"
    and .layers[0].annotations["org.opencontainers.image.title"] == "helm-1.0.0.tar.gz"'
```

This checks the declared packaging convention, not authenticity. Compare the
downloaded archive's SHA-256 with the layer digest from the pinned manifest.

## Explicit component jobs

Each consumer job calls exactly one remote composite. All three workflows pin
the commit of [github-actions 1.19.1](https://github.com/tdesaules/github-actions/releases/tag/1.19.1).
The planner discovers
`*/SKILL.md` but the graph is static: add a matching job in `development.yaml`
when adding a skill. Set its literal name, source, version and condition, and
add its `needs` entry and selected-or-skipped gate to both `publish` and
`release`. Remove all of them when retiring a skill. `check` rejects missing,
extra and incorrectly wired jobs. A component cannot be called `check`, `lint`,
`publish` or `release`.

Branch pushes select affected skill directories. On `main` and tags, check
all tracked sources, run the shared suites and lint all applicable files.
Other branches select source checks and linter inputs from the diff. Changes
to the shared validator or workflows select all components. Test-only changes
run the shared suites without forcing eleven archive builds. `check` executes
the portable and repository unit suites, followed by isolated Git/git-cliff
integration tests, once on relevant pushes and on tags. Its summary reports
the revision, discovered and selected components, and publication count.
The named job packages one skill, tests it against its original Git revision,
and uploads a qualified archive and receipt. A failed selected job or missing
receipt blocks delivery.

## Release attachments

Pin `skills/check`, all `skills/qualify` jobs and `skills/release` together.
On tags, `check` transfers the shared test results. The release job verifies
the qualification receipts and registry references before attaching notes,
`release-evidence.json`, JSON and JUnit results, security reports, available
SPDX and CycloneDX inventories, in-toto qualification provenance and
`SHA256SUMS`. Reused packages retain their original source and digest.
Only newly qualified packages contribute fresh tests and inventories.

The tag release job uses `id-token: write` for advisory signing. After
downloading the assets together, run `sha256sum -c SHA256SUMS`. When the
bundle is present, substitute the actual tag in this verification command:

```bash
cosign verify-blob --bundle SHA256SUMS.sigstore.json \
  --certificate-identity "https://github.com/tdesaules/skills/.github/workflows/development.yaml@refs/tags/$tag" \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com SHA256SUMS
```

## Reading the security reports

`security-<name>` contains the raw Syft output, the enriched `sbom.spdx.json`
and `summary.json` when available. Syft receives the skill name and version.
The inventory step matches Git-qualified archive files to their SPDX checksums,
records the archive digest, Git revision and declared license, and adds exact
PEP 723 requirements as dependencies, not bundled packages.

`scan.status: not_applicable` means the file inventory succeeded but no software
dependency was identified. No `grype.json` is expected in that case. When
dependencies are present, Grype produces the advisory report. An incomplete
inventory or unsupported requirement is an error, never a clean scan.
GitHub may still pull images for conditional steps before evaluating their `if`.

## Rolling out published actions

Push `tdesaules/github-actions` first, preserving both the step and composite
commits. A remote action cannot resolve an unpublished local commit. Then push
`skills`. The integration tests exercise the real git-cliff configurations
in temporary repositories. Action implementation tests live in the catalog.
All seven composites use prebuilt GHCR actions. For an upgrade, verify the
AMD64 and ARM64 index digest at each nested step revision, then update the
composite pins in the three workflows. Hosted logs should show image pulls
instead of Dockerfile builds during job setup.

## Checks and limits

Branch `check` validates every new non-merge commit in `before..HEAD`, or
from the merge base with `origin/main` on a new branch. A squash commit is
checked like any other single-parent commit. A tag checks the release subject.
The [scope rules](../AGENTS.md#commit-and-release-impact) apply to bots too;
Renovate uses `deps` for repository dependencies. The checker requires a scoped
subject, a blank line and a nonempty explanatory paragraph before any trailers.
A reference, signature or breaking footer alone is insufficient. Reviewers
assess whether the paragraph explains why. Release subjects must match their
annotated tag. The 72-character subject guideline is a recommendation.

- Existing skill validator checks frontmatter and internal Markdown links.
- The repository validator checks release metadata, changelog headings and TOML. Each skill's `[git]` policy must match the release template;
  `[changelog]` formatting can vary independently.
- The catalog's `steps/skills/validate` checks eval IDs, required strings, boolean trigger
  labels, duplicate JSON keys, fixture paths, skill-name matching and orphan evals.
  It parses Markdown links/reference links/images across skills, docs, root Markdown
  and workflow documentation, checking local file/directory paths and repository escapes.
- Repository validation skips HTTP requests, HTML links and URL fragments.
  Maintenance checks external HTTP(S) links in one advisory Lychee run. Read
  the job summary and `external-links/external-links.json` artifact for
  `clean`, `findings` or `tool_error`. Inspect 404/410 first; a 429 indicates
  rate limiting. Grype still runs after a successful SBOM even if Renovate
  failed. Authentication and Renovate errors remain blocking.
  JSON checks cover syntax/schema, final newlines and trailing whitespace, without
  forcing a pretty-printing style on evaluation data.
- Ruff's root config checks syntax, imports/names and whitespace without an unrelated
  formatting rewrite. Markdownlint's root config checks a small explicit layout set;
  tutorial examples are not linted as actual application YAML or Containerfiles.
- Actionlint checks all three workflows. Its config lists the newer Ubuntu 26.04 labels.
- Python tests exercise valid/invalid inputs, escaping paths and broken links.
  Agent activation/quality evaluations remain manual with isolated contexts.
- No security audit or signature requirement blocks this CI. Any future security
  steps must follow the collection's non-blocking policy.

## Local reproduction

```bash
uv run skill/scripts/validate.py --collection .
uv run --with PyYAML==6.0.3 python tests/run.py
# With git-cliff 2.14.2 and Git on PATH (isolated temporary repositories):
uv run --with PyYAML==6.0.3 python -m unittest discover -s tests/integration
# Full repository check with a sibling tdesaules/github-actions checkout:
uv run ../github-actions/steps/skills/validate/validate.py .
```

The first two commands need Python 3.10+ and uv. The full check requires
Python 3.11+ and the validator revision pinned by the `skills/check` composite.
Do not push this repository automatically; the user controls Git pushes.

### Check local commits

Use the same published Docker action as `composites/skills/check` from the
root of a full `skills` checkout:

```bash
image=ghcr.io/tdesaules/github-actions/check-commit-messages@sha256:d1f3360d5f522d5589f07889e95933929c390b415c56c89a6425ed0ce7705039
podman run --rm --network none -v "$PWD:/github/workspace:ro,z" \
  -e BEFORE="$(git rev-parse origin/main)" "$image"
```

Update this digest when the nested `steps/check/commit-messages` image changes.

The scripts bundled under
`skill/scripts/` belong to the installable authoring skill and stay with that skill.
Action entrypoints, image recipes and validator unit tests live in the central catalog.
