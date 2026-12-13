# River API: one release, three independent products

River API is a fictional Rust/Axum service exposing `GET /healthz`, `GET /version`
and `POST /v1/readings`. It ships Linux AMD64 and ARM64 binaries, a multi-platform
image and one portable Helm chart. The GitHub Release is the inventory of those
products. No second application is needed for this example.

## Workflow files

- [development.yaml](development.yaml): branch and tag pushes. Nine explicit jobs.
- [release.yaml](release.yaml): manual `release-prepare` on `main`, no inputs.
- [maintenance.yaml](maintenance.yaml): Mondays at 04:15 UTC or manual on `main`.

These are **design fixtures**, not active CI. `CATALOG_SHA` deliberately is not
an executable pin. The `rust-api/*`, `container/*` and `chart/*` composite
interfaces below are proposals. Verify existing interfaces such as `lint` at
the desired revision. Implement missing composites and Docker steps centrally,
qualify and publish them, then replace each marker with the full verified
commit before installing the files in `.github/workflows/`. Replace the example
App login and author with the identities used for your preparation push.
Never paste a fixture into a live deployment unchanged.

## Project and versions

```text
river-api/
├── .github/workflows/{development,release,maintenance}.yaml
├── src/
│   ├── Cargo.toml, Cargo.lock, src/main.rs, tests/http.rs
│   └── cliff.toml, CHANGELOG.md
├── container/
│   ├── Containerfile, app.toml
│   └── cliff.toml, CHANGELOG.md
├── chart/
│   ├── Chart.yaml, values.yaml, values.schema.json, templates/, tests/
│   └── cliff.toml, CHANGELOG.md
├── cliff.toml, CHANGELOG.md
└── renovate.json
```

Start at the global annotated tag `4.1.2`. The app is `1.3.0`, the image
`3.4.1`, and the chart `2.1.1`. The maintainer intentionally coordinates
three upgrades by committing changes to each component, then dispatching
**release** once:

| Commit | Changed input | Previous → current | Reason |
| --- | --- | --- | --- |
| `feat(src): support batch readings` | Rust handler and HTTP tests | 1.3.0 → 1.4.0 | New public feature |
| `fix(container): adopt the corrected request parser` | `container/app.toml` selects app `1.4.0` | 3.4.1 → 3.4.2 | Dependency update |
| `fix(chart): deploy the corrected image` | `chart/values.yaml` selects image `3.4.2` | 2.1.1 → 2.1.2 | Deployment update |
| Aggregate | Root changelog | 4.1.2 → 4.2.0 | Maximum of minor, patch, patch |

Each `cliff.toml` is independent. A minimal component configuration, copied
into each component and adapted to its policy, is:

```toml
[changelog]
body = """
{% for group, items in commits | group_by(attribute="group") %}
### {{ group }}
{% for item in items %}
- {% if item.breaking %}**Breaking:** {% endif %}{{ item.message }}
{% endfor %}
{% endfor %}
"""
[git]
conventional_commits = true
filter_unconventional = true
filter_commits = true
commit_parsers = [
  { field = "breaking", pattern = "true", group = "Changed" },
  { message = "(?i)^feat[(!:]", group = "Added" },
  { message = "(?i)^fix[(!:]", group = "Fixed" },
  { message = "(?i)^perf[(!:]", group = "Changed" },
]
```

For example, the preparation Docker step obtains the app context with
`git-cliff --config src/cliff.toml --include-path 'src/**' --context 4.1.2..HEAD`.
Repeat for the other two paths. Check every non-merge commit's scope against
its owned paths, including deletions. A missing/mismatched scope fails; a
breaking footer overrides the type. Apply the highest impact once per component
to its own prior version. Never use the global tag as the app's starting number.
The root `cliff.toml` renders the aggregate notes. No bump means no writes.

`release-prepare` updates `Cargo.toml` and the workspace lockfile, writes
`## 3.4.2 - YYYY-MM-DD` in the image changelog, updates the chart metadata and
records all notes. There is no `container/VERSION`. Validate the requested
pins against the planned versions or verified prior deliveries. The image
input and chart values in the commit select versions; future hashes are not
known yet. Recheck the captured main revision and tag absence, then use the
repository-scoped App token to push the version commit and annotated tag
atomically. The commit has a reason body:

```text
chore(release): version 4.2.0

Bind the selected API, runtime and deployment versions to a reproducible snapshot.
```

## Execution graph and composite contracts

```text
check → lint → src (amd64, arm64) → container (amd64, arm64)
                  └───────────────────┴→ src-publish (ORAS)
                                             ↓
                                      container-publish (OCI index)
                                             ↓
                                       chart → chart-publish (Helm OCI)
                                                     ↓
                                                  release
```

The diagram shows the full tag path. Each job has one remote composite. The
YAML lists the complete gates, including dependencies that can be skipped.
A branch runs only `check`, applicable `lint` and selected product jobs.
A skipped publisher on a branch must not suppress a selected chart test.

### 1. Plan and lint

`rust-api/check` checks out the exact SHA with full history, verifies the event,
commit scopes, text hygiene and component graph, and uploads a source-bound
plan named `plan-<run-id>-<target-sha>`. Outputs are `plan` (artifact name),
`target`, `tag` (empty for branches), `lint` (JSON lists), `has-lint`, `src`,
`container`, `chart` (strings `true`/`false`) and `image-digest` (the validated
existing image selected by the chart, if any). Missing flags fail planning.

The plan records target SHA, tag, each version, original source, exact input
pins, selected actions, expected filenames/platforms and immutable reuse
references. Each composite downloads the named plan, validates target and run
identity and obtains the selected checkout. No shared runner disk is assumed.
On a tag a true product flag means the product requires qualification and
publication or exact verification on retry. For unchanged products resolve
existing references; backfill a confirmed absence using the original version's
sources. Do not equate 403 or transport failure with absence.

Lint only relevant YAML, TOML, Markdown and workflow files. `src` runs Rust
formatting and Clippy as dedicated steps before compilation. A changed root
README alone selects Markdown checks, not native builds.

### 2. `src` and `src-publish`: generic binary distribution

- Native Rust jobs build a locked, statically linked musl binary for each
  architecture. Check formatting, Clippy, unit and HTTP integration tests;
  verify HTTP 200 on `/healthz`, `1.4.0` on `/version`, invalid input rejection
  and batch schema compatibility. Fail below the project's 90% line coverage
  threshold. Exercise the unpacked executable, not just the Cargo test binary.
- Produce `river-api-1.4.0-linux-amd64.tar.gz` and the ARM64 equivalent with
  executable, license and README, deterministic metadata, SHA-256 and one
  `qualified-src-<arch>` receipt per platform. Record source, version, run,
  platform and tested bytes. Generate per-archive SPDX and advisory Grype reports.
- `src-publish` verifies both receipts, then publishes each archive via ORAS.
  The proposed artifact type is `application/vnd.example.river-api.binary.v1`;
  each layer is `application/gzip` with its exact filename. Use separate refs
  `ghcr.io/example/river-api/binary:1.4.0-linux-amd64` and
  `ghcr.io/example/river-api/binary:1.4.0-linux-arm64`. Resolve manifest digests,
  pull by digest and compare bytes. Upload the two immutable references and
  payload checksums as `published-src`. Do not wrap binaries as runnable images.

### 3. `container` and `container-publish`: executable image

`container/app.toml` specifies `version = "1.4.0"`. If that version matches
the qualified candidate, consume `qualified-src-<arch>` by checksum. Otherwise
pull the selected earlier ORAS digest from the plan and verify the checksum.
Never rebuild the binary or implicitly choose the latest application. The build
context contains the extracted, tested executable at `bin/river-api`.

```Dockerfile
FROM scratch AS final
COPY --chmod=0555 bin/river-api /river-api
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/river-api"]
```

This is the **product** image, not a catalog action. Scratch is appropriate
only after verifying static linkage, no extra runtime assets and no outbound
TLS trust requirements; otherwise provide the required runtime. Supply image
version `3.4.2` and Git revision as OCI build labels and record the embedded
binary checksum in provenance. Buildah exports one native OCI archive. Test the
exact archive on each architecture: non-root startup, health and version,
read-only filesystem and graceful shutdown. Retain `qualified-container-<arch>`,
SBOM and advisory findings. `container-publish` promotes both exact manifests,
checks index membership and returns the registry's `sha256:…` **index** digest
as `digest`. Record it in `published-container` for `ghcr.io/example/river-api:3.4.2`.

### 4. `chart` and `chart-publish`: native Helm distribution

```yaml
# chart/Chart.yaml
apiVersion: v2
name: river-api
version: 2.1.2
appVersion: "1.4.0"
```

`chart/values.yaml` selects `ghcr.io/example/river-api` and tag `3.4.2`.
`chart/qualify` reads that selection, then chooses the matching registry index
from `candidate-digest` or `pinned-digest` according to the plan. **Do not**
substitute a newly released image when this chart still pins an older version.
Verify the embedded app version against `appVersion`. Render a working copy
with `image.digest` set before packaging. The Deployment template prefers
`repository@digest` to `repository:tag`. On a branch use a local candidate or
an isolated render fixture, never a production write or publication receipt.

Run `helm lint --strict`, JSON Schema checks, `helm template` with defaults and
sample overrides, strict Kubeconform and negative cases for invalid ports and
missing secrets. Package once as `river-api-2.1.2.tgz` and rerender that exact
archive. Check the image digest, probes and service ports. Run a smoke deployment
in an isolated test cluster when supported. Transfer `qualified-chart` with its
checksum, receipt and separate advisory reports. `chart-publish` runs native
`helm push` to `oci://ghcr.io/example/river-api/charts`, retrieves the chart
and verifies bytes. Publish the digest in `published-chart`. Do not repackage
with generic ORAS media types.

### 5. Global release and maintenance

The `release` composite reconciles the plan, qualification receipts, all
`published-*` evidence and reused versions. Verify digests remotely, attach
selected binaries, `SHA256SUMS` and available SBOMs, link reports, and create
or update only the GitHub Release for `4.2.0`. Attempt Cosign signing and
verification in each publisher. Record real results separately. Never let a
security-only error hide a functional failure or block a valid delivery.

Example notes (replace the reference descriptions with verified digests):

| Component | Status | Previous | Current | Associated artifact |
| --- | --- | --- | --- | --- |
| `src` | Updated | 1.3.0 | 1.4.0 | Two ORAS refs and archive checksums |
| `container` | Updated | 3.4.1 | 3.4.2 | OCI index, embeds API 1.4.0 |
| `chart` | Updated | 2.1.1 | 2.1.2 | Helm OCI digest, deploys image 3.4.2 |

On an independent `fix(chart)` next, publish only chart `2.1.3` and GitHub
Release `4.2.1`. List `src` **unchanged** at `1.4.0` and `container` **unchanged**
at `3.4.2` with their existing digests. Never bump them just because the
catalog moved. An application-only feature likewise does not change `appVersion`
until the chart adopts an image containing the new binary.

The maintenance composite validates `main`, creates its own App token, runs
Renovate, checks links, rescans verified published binary and image payloads
and reports Helm dependency updates. Keep tasks independent and aggregate
non-security failures. No release preparation or publishing on a schedule.

## Acceptance scenarios

| Event | Expected behavior |
| --- | --- |
| Branch: change chart only | Check, lint if selected, chart using pinned image; no writes |
| Branch: change all products | Two native builds per native product, one chart test, all publishers skipped |
| Manual release without a bump | Successful no-op, no commit or tag |
| Manual release outside main | Explicit failure before using the App key |
| Tag: image base patch only | Pull pinned binary by digest, qualify both images, publish index and release; no chart adoption |
| Tag: all products change | Follow the full graph above; only publishers and release receive delivery rights |
| Tag: ARM64 binary tests fail | No dependent image, publication or GitHub Release |
| Tag: chart fails after image promotion | No chart publication or GitHub Release; retry verifies existing digests without replacing bytes |
| Tag: chart-only release, GHCR returns 403 | Fail planning; do not rebuild or overwrite the image |
