# Release publication and maintenance

## Establish policy

For consumers, `release.yaml` runs `release-prepare` on main without inputs.
Use git-cliff and the repository's rules, stage version files and changelogs,
create `chore(release): version X.Y.Z` with a reason body when files change,
then atomically push the commit and annotated tag with the scoped App. Check
main and tag absence again before pushing. No bump is a successful no-op.
Do not qualify products during manual preparation. `development.yaml` handles
branch and tag pushes only. Reconcile missing packages automatically on a tag.
`maintenance.yaml` is independent. No PR trigger by default.

## Independent component versions

For consumers delivering an application, an OCI image and a Helm chart, keep
three independent SemVer histories. One parameterless `release-prepare`, one
global Git tag and one GitHub Release can describe a mix of component versions.
The global bump is the highest selected impact, not the highest version number.
Never use the global tag as a fallback component version.

| Component | Own version | Dependency selection |
| --- | --- | --- |
| `src` | Native manifest such as `Cargo.toml` | Publish an identifiable binary and checksum |
| `container` | Latest released heading of `container/CHANGELOG.md` in Git | Explicit app version and verified binary checksum; record them in provenance |
| `chart` | `Chart.yaml` → `version` | `values.yaml` selects the image version and digest; quoted `appVersion` describes the app inside that selected image |

Keep one git-cliff configuration and one changelog per component, for example
`src/cliff.toml`, `container/cliff.toml`, `chart/cliff.toml` and their sibling
`CHANGELOG.md` files. Use the root `cliff.toml` for repository-only impact
and aggregate notes. Take the maximum of repository and component impacts
once per release. A root-only `fix(ci)` can advance the catalog with only
its changelog staged. Never move a failed tag. Reconcile missing packages
from their original version sources, traversing catalog-only tags as needed.
Use actual component names and the repository's existing layout.

Require `type(component): description` or `type(component)!: description`.
For each component, select commits since the previous stable global tag by
owned paths and require the matching scope in git-cliff's parsed context.
Reject missing, unknown or mismatched scopes. Split independent edits; only
allow a shared scope for deliberately coupled changes where defined by policy.
Paths identify affected components, the scope confirms ownership, and the type
or breaking marker determines impact.
Run git-cliff separately per component, applying the highest impact once to
that component's previous SemVer, not to the previous global tag number.

No separate `container/VERSION`, hard-coded `VERSION` or `ARG VERSION` in a
Containerfile is required. Read the first released `## X.Y.Z - YYYY-MM-DD`
heading below `## Unreleased` from the previous tagged image changelog. Write
the new heading in the preparation commit only if its version advances.
On the tag run read the recorded version and inject it as the image tag and
`org.opencontainers.image.version` build label. Fail on malformed or missing
prior state for an existing component. Do not query `latest` to infer a version.
An app dependency pin is a separate input, not the image's own version.

Separate **testing compatibility** from **adopting a dependency**. An upstream change may trigger integration
tests without selecting new downstream releases.

Keep downstream dependencies pinned until explicitly advanced in versioned
inputs. For an intentional coordinated upgrade, resolve the requested versions
in dependency order. A changed embedded binary or packaged image reference
requires a new version of its owner (at least patch unless a larger impact
applies). Never inherit the upstream bump level automatically. If only a base
image changes, reuse the pinned binary. For a chart-only change reuse the
selected image by digest. Reject missing or conflicting dependencies rather
than silently taking the latest. Never overwrite an existing version.

Example, starting at catalog `4.0.0`, app `1.2.0`, image `3.4.0`, chart `2.1.0`:

| Successive release | Catalog | App | Image | Chart | Chart `appVersion` |
| --- | --- | --- | --- | --- | --- |
| Add app feature only | 4.1.0 | 1.3.0 | 3.4.0 | 2.1.0 | 1.2.0 |
| Image adopts the new binary | 4.1.1 | 1.3.0 | 3.4.1 | 2.1.0 | 1.2.0 |
| Chart adopts the new image | 4.1.2 | 1.3.0 | 3.4.1 | 2.1.1 | 1.3.0 |

Every GitHub Release must show what changed and the complete associated version
set. Compare the tagged snapshot with the previous stable Git tag rather than
the last successful upload. Include added, updated, unchanged and removed rows;
show the old and new version, the actual dependencies and immutable artifact
references where applicable. A backfill alone is not a version change.
For example, the `4.1.1` release above would report:

| Component | Status | Previous | Current | Actual dependency |
| --- | --- | --- | --- | --- |
| Application | Unchanged | 1.3.0 | 1.3.0 | — |
| Image | Updated | 3.4.0 | 3.4.1 | Embeds application 1.3.0 |
| Chart | Unchanged | 2.1.0 | 2.1.0 | Deploys image 3.4.0 with application 1.2.0 |

Derive dependencies from verified package contents and provenance. Do not
substitute the newest available versions for the ones actually selected.

## Releasing an application, image and chart

For one product, prefer one release decision and one GitHub Release per global
tag. `release-prepare` records the affected component versions, Cargo or other
manifests, chart `version` and `appVersion` as applicable, and notes before
tagging. Do not equate an independent chart version with its app version.

- `src` builds, tests and packages a binary. Transfer its exact tested bytes to
  `container` only when selected by the image and, for direct downloads, to the final `release` job. Only add
  `src-publish` for a distinct distribution target such as a package registry.
- `container` builds from the qualified binary, tests native variants and records
  their identities. `container-publish` promotes that exact OCI set and returns
  the verified registry index digest, not a local image ID.
- If `chart` pins the final registry digest, it needs `container-publish` or a
  verified reusable digest. Render, validate, package and test the chart with
  that digest before `chart-publish` pushes the exact `.tgz` via Helm OCI.
  Never mutate a tested package. On branches use an isolated candidate or
  render fixture and do not require a production push.
- If the chart is independent of the final registry digest, qualify it in
  parallel where possible. One `publish` job can group independent transfers
  with the same permissions. Use separate jobs for different gates or credentials.
- `release` verifies all selected publications and reused references, then
  creates or updates the single matching GitHub Release with notes, asset links,
  binary downloads, checksums and available SBOMs. Reconcile partial deliveries
  by immutable identity before retrying. Never rebuild inside a publisher.

For independently versioned skills use per-directory git-cliff configuration,
paths since the last global stable tag, and the maximum component bump for one
catalog version. New skills first ship at 1.0.0 (minor catalog addition), removal
is major. Keep existing versions unchanged without a releasable commit. Publish
individual generic OCI archives via ORAS with immutable digest references in one
GitHub Release, not an additional aggregate OCI package. Never assume a previous
tag means its publications succeeded. See [job routing](job-contract.md).

The Docker action catalog itself must publish and qualify its images before
pinning digests in the tagged commit. The no-v Git version identifies the
whole catalog. Each step index is distributed under
`ghcr.io/tdesaules/github-actions/steps/<family>/<name>:<component-version>`.
Each portable composite uses `ghcr.io/tdesaules/github-actions/composites/<path>:<component-version>`
and type `application/vnd.tdesaules.github-action.composite.v1`. Verify the
ORAS round trip, reject conflicting bytes and record the immutable digest.
Consumers execute the Git SHA. Keep upstream tool versions distinct.

## Versioning and release notes

Use the companion `conventionalcommits` skill for commit semantics and `commit`
for Git mutations; load/read them when performing that work. This skill owns the
release policy, not those companions. Apply these explicit git-cliff bump rules:

- `feat` → minor; `fix` or `perf` → patch. The `perf` mapping is a user convention,
  not a requirement of Conventional Commits.
- `!` or a `BREAKING CHANGE` footer takes precedence for every commit type:
  major at/after 1.0.0, minor before 1.0.0. Highest applicable bump wins.
- Other types alone do not trigger a release. Never filter out breaking commits
  merely because their type is normally hidden from the changelog.
- During initial repository/application development, keep the project version at
  0.1.0 without automatically creating releases. Make the first official release
  an explicit transition to 1.0.0. Never republish or move an existing 0.1.0 tag.
  If a project explicitly opts into published 0.x releases before that transition,
  apply the pre-1.0 breaking-change rule above.

Configure the repository's pinned git-cliff version explicitly for these rules;
do not assume its defaults implement `perf` or pre-1.0 behavior. Verify version
calculation using fixtures for feat, fix, perf, breaking changes of any type,
mixed commits, no bump, initial development and the explicit 1.0.0 transition.
Keep bump detection separate from release-note filtering.

Generate Markdown notes with git-cliff following **Keep a Changelog**: dated
version headings (`YYYY-MM-DD`), nonempty `Added`, `Changed`, `Deprecated`,
`Removed`, `Fixed`, and `Security` sections, and comparison links. Use `Added`
for features, `Fixed` for fixes, and `Changed` for performance improvements;
classify deprecations, removals and security fixes by actual impact. Notes are
user-facing summaries, not raw commit logs. Hide routine internal changes unless
they affect users; explicitly highlight breaking changes and migration steps.
Maintain an `Unreleased` section when keeping a repository CHANGELOG.md.

Publish directly after validation: no draft or prerelease by default, and reject
prerelease tags under this policy. Mark the newest stable version as GitHub's
latest release explicitly; an older maintenance release must not replace it.

## Release assets and OCI distribution

Apply the [versioned evidence contract](release-evidence.md) on tag publication.
Require durable release evidence and checksums. Select product downloads by
format. Security generation is advisory; report missing outputs explicitly.

| Asset | Recommended publication |
| --- | --- |
| Source | GitHub's automatic ZIP/tar.gz archives; avoid duplicate uploads |
| Binaries/installers | Direct GitHub Release downloads per supported OS/architecture, with README/licenses; OCI copies optional |
| Container images | Native OCI images/indexes in GHCR using Buildah/Skopeo; link immutable digests in notes, no archive attachment by default |
| Helm charts | Helm's native OCI publication and media types; no generic ORAS rewrapping |
| Ecosystem packages | Preserve the ecosystem's native format, tooling and registry |
| SBOMs | Attempt CycloneDX and SPDX JSON per qualified subject and platform, bound to its digest/checksum; attach `sbom.tar.gz` when available |
| Checksums | SHA256SUMS covering distributed release files, excluding itself/signatures; OCI objects already have digests |
| Provenance | Source/workflow-bound attestations using the relevant native tooling and OCI association where supported |
| Security scans | `security-report.json` and available `security-reports.tar.gz`; retain internal diagnostics separately |
| Test reports | `test-report.json`, `test-report.junit.xml` and applicable `test-reports.tar.gz` |
| Evidence collection | Generated `release-evidence.json` with source/final commits, tag, platforms, digests, checksums and run identity |
| Signatures | Cosign for images; signed checksums for binaries when a signing identity is configured |

**OCI is the default distribution mechanism for published generic artifacts that
lack a suitable native publication mechanism.** Use ORAS to push/pull these artifacts
with explicit artifact/media types and immutable digest references. Preserve payload
formats (for example SPDX JSON); do not disguise arbitrary files as container images.
Keep native container, Helm and ecosystem tooling, and direct binary downloads as
the exceptions above. Use subject/referrer associations for supporting metadata
where the registry supports them; verify registry/client behavior before relying on
discovery. Preserve Cosign's signature/attestation conventions rather than inventing
generic ORAS wrappers for them.

Implement ORAS operations as dedicated Docker actions under the existing catalog
contract. This publication default does not require OCI transport for intermediate
job files or temporary CI reports. Generated evidence is not a committed catalog
manifest/lockfile. Document CI artifact retention for linked reports.

For selected assets, verify identity/integrity and publish the exact qualified bytes;
publication errors remain blocking. SBOM/scan/signature generation and verification
remain advisory: report missing outputs and real errors, never fabricate evidence
or block release solely for those security-tool failures.

## Publish exact qualified artifacts

For a catalog whose metadata pins prebuilt action images:

1. Capture the intended source commit and previous release. Derive a version using
   git-cliff/Conventional Commits and the policy above; distinguish initial development,
   the explicit first official release, and no-bump cases.
2. Build selected components and transfer source-bound archives/checksums to tests.
   Qualify exact AMD64/ARM64 artifacts through functional action tests and integrity
   checks; attempt Syft/Grype reporting as non-blocking steps. Do not rebuild in test.
3. Push those artifacts, capture registry digests, and attempt non-blocking signing
   and signature verification. Preserve the multi-platform index rather than publishing only the
   current runner's native platform.
4. Update action digest references in a single writer; preserve unchanged digests.
   Check that all referenced images are accessible to intended consumers.
5. Recheck main's captured revision and tag absence before committing digest/notes
   updates. Create `chore(release): version X.Y.Z` with a why-body for the actual
   digest/notes/version changes, then create an annotated `X.Y.Z` tag pointing to
   that final commit. Atomically push the final commit and new tag in the authorized release
   flow. Serialize finalization and reject races without moving an existing release tag.
6. On release, verify references and publish notes/assets. Do not rebuild solely
   because a tag event occurred.

Image source and final metadata-update commit can differ. Record both explicitly.
Git tags version action source; OCI digests identify executable images. Keep upstream
tool versions distinct. Document technical Cosign signature tags separately from
forbidden catalog-version/latest aliases.

Implement planning, publication, signing, verification and finalization as explicit
uses steps backed by dedicated Docker actions. Keep official token/artifact actions
as exceptions. A host Python/gh publisher or engine shell block is not completion;
remove transitional bridges and exercise the activated path on GitHub.

On retry, reuse only complete artifacts bound to the intended revision/version.
Reject conflicting immutable identities and document partial-publication cleanup.
Paginate artifact listings and verify hashes, expected component/platform sets,
qualification markers, and compatible run attempts before promotion.

## Authentication and conditions

- Use one shared bot GitHub App for release preparation and Renovate (for example,
  `niri-tonic-bot` in the niri-tonic organization). Configure the Actions variable
  `BOT_APP_ID` with its App ID and the Actions secret `BOT_APP_PRIVATE_KEY` with
  the complete PEM private key. Organization-level values must authorize each
  consuming repository. These names replace `RELEASE_APP_ID` and
  `RELEASE_APP_PRIVATE_KEY`; no personal access token or `RENOVATE_TOKEN` is needed.
- Install the App on the selected repositories. Pass `app-id: ${{ vars.BOT_APP_ID }}`
  and `private-key: ${{ secrets.BOT_APP_PRIVATE_KEY }}` at the workflow boundary.
  The preparation and maintenance composites each call a verified full commit
  of `actions/create-github-app-token` with `app-id: ${{ inputs.app-id }}`,
  `private-key: ${{ inputs.private-key }}`,
  `owner: ${{ github.repository_owner }}`, and
  `repositories: ${{ github.event.repository.name }}`. Pass that step's temporary
  token directly to the consuming action; never persist it in artifacts or reuse
  a token across jobs. Preserve the token action's automatic revocation.
- For the shared release/Renovate App, configure repository **Contents, Pull
  requests, Issues and Workflows: read/write**, and **Actions: read**. Renovate's
  supported App setup also lists **Commit statuses and Checks: read/write**,
  **Administration and Dependabot alerts: read**, and organization **Members:
  read**. Grant merge-queue permissions only when using merge queues. Confirm the
  current Renovate platform requirements and approve changed installation
  permissions. Webhooks are unnecessary for an App used only by these workflows.
- Events created with normal `GITHUB_TOKEN` generally do not trigger new runs;
  workflow/repository dispatch are documented exceptions. Choose explicit dispatch
  or an appropriately scoped App token for chained release events.
- Source push, job token, registry publishing, signing, and dependency-update
  credentials serve different purposes. Verify their actual permissions separately.
- Use minimum job permissions. For keyless signing, grant `id-token: write` to the
  signing job and test token acquisition from its actual container/runtime.
- Check signature identity and issuer, not merely presence; report invalid, missing
  or unavailable signatures without blocking publication. Preserve actual outcomes.
- Scope concurrency so development cancellation cannot interrupt publication.
  A concurrency group does not prevent external pushes: recheck captured revisions.
- Publication requires successful functional and artifact validations, not clean
  scans or successful signing. A review request does not
  authorize pushing commits, tags, images, or release records.

## Maintenance

Use containerized Syft and Grype (not Trivy) as non-blocking security operations.
Highlight high/critical findings and document database freshness. Report absent,
ambiguous or altered advisory evidence as unresolved, not as a successful review
and not as a CI failure. Retain real exit codes/diagnostics while allowing the
job and release to continue, following the security policy linked from SKILL.md.
Rescan published digests without rebuilding when only vulnerability data or review policy changed.

Schedule containerized Renovate with the shared bot App's job-local installation
token described above; disable duplicate
hosted Renovate App execution before enabling it. Inspect manager/file coverage,
validate configuration, and run an authenticated dry-run when authorized.
Distinguish valid configuration, successful authentication, actual
dependency extraction, and observed PR creation. Keep caches, keys, and signing
configuration out of public report artifacts.

## Evidence

Report runner/platform coverage, actual digests, command results, and hosted run
links only when observed. Explicitly mark untested registry/signing/remote paths.

Sources:

- https://docs.renovatebot.com/modules/platform/github/#running-as-a-github-app
- https://docs.github.com/en/actions/using-workflows/events-that-trigger-workflows
- https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect
- https://docs.sigstore.dev/cosign/signing/signing_with_containers/
- https://keepachangelog.com/en/1.1.0/
- https://git-cliff.org/docs/configuration/bump/
- https://oras.land/docs/
