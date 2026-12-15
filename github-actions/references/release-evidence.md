# Release evidence v1

Publish durable assets from the successful **tag** qualification. An Actions
artifact with a retention period is a transport, not a release attachment.
Keep OCI products in their native registries. Verify the GitHub Release via
the API, including its uploaded bytes, before claiming the rollout works.

## Required files

Validate the generated manifest against the [JSON schema](release-evidence.schema.json).

- `release-evidence.json`: `schema_version: 1`, `repository`, `tag`,
  `source_sha` (preparation input), `target_sha` (tagged revision), `workflow`,
  `run` (URL), `components` and `assets`. Use full object IDs. For each
  component record `name`, `reference`, `digest`, `reused`, applicable
  `platform`, `version`, original `source` and `archive_sha256`. Record the
  immutable index reference and platform digest separately for OCI images.
  `assets` maps filenames to lowercase SHA-256 hex strings, excluding this
  manifest, `SHA256SUMS` and its signature to prevent cycles.
- `release-notes.md`: the current version's changelog section. Link the
  component inventory and qualification run from the release.
- `test-report.json` and `test-report.junit.xml`: actual functional checks
  with subject identities. Distinguish test cases from job or suite counts.
  Never invent passing tests for reused objects. Attach `test-reports.tar.gz`
  for available raw public results. Missing required receipts, failed tests
  and mismatched archive bytes are blocking.
- `security-report.json`: one entry per subject. Distinguish findings,
  clean, tool error, not applicable, not run and unavailable. Never convert
  missing diagnostics to zero vulnerabilities.
- `provenance.intoto.jsonl`: in-toto Statement v1 with SHA-256 subjects and a
  named release-qualification predicate. Describe exactly what was verified.
  This statement alone is neither a signed build attestation nor a SLSA level.
- `SHA256SUMS`: one `hex`, two spaces and the exact filename per distributed
  asset, sorted by name. Include the evidence manifest. Exclude the checksum
  file, signature bundle and GitHub-generated source archives.

## Advisory production, verified transfer

Generate both `sbom.cdx.json` and `sbom.spdx.json` with Syft against the
qualified input. Group by component and platform in `sbom.tar.gz`; group
available Grype reports, database and review metadata in
`security-reports.tar.gz`. Keep raw credentials, fixtures and private logs out.
Sign `SHA256SUMS` with Cosign using job-scoped OIDC and attach the resulting
`SHA256SUMS.sigstore.json` if available. Bind verification to the expected
workflow identity and issuer. Never manufacture a signature or claim a clean
result because an advisory step used `continue-on-error`.

Only publish after validating the exact tag, selected components and original
sources. Match the size and SHA-256 of every attached file; download and hash
when the API omits a digest. On retry reuse identical bytes, resume incomplete
sets and reject conflicts. Do not silently overwrite assets, move the tag or
rebuild existing products just to collect evidence. A failed transfer of a
selected asset is blocking even though scanner/signing failures are advisory.

## Rollout

Keep the catalog's artifact-first exception. Publish the evidence and signing
images on both architectures first. Pin their digest-bearing step revisions,
then the shared composite commit, then the consumer. Rehearse zero, one and
multiple receipt downloads, partial retries and unavailable reports. A tag
created before a fix still uses the original pinned workflow on rerun.
