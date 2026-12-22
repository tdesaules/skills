# Agentic delivery

Only the two `tdesaules-agentic` consumers use this contract. Each has one
AMD64 product job between `lint` and `publish`. The catalog's Docker actions
still need both native platforms.

## Activate in dependency order

1. Qualify and publish the catalog tools. Verify the release tag, exact
   digests and native pairs, including the graph validator and KVM-aware
   planner. An older image behind newer metadata is insufficient.
2. From the clean catalog release run
   `python3 .github/scripts/activate-agentic.py --release TAG` and commit
   only the planner change in `composites/catalog/check/action.yml`. Run
   `--bundles` immediately afterwards. Review and commit each bundle, then
   register the publication and release jobs with both downstream gates.
3. If also activating catalog lint and maintenance, use
   `uv run scripts/catalog_topology.py controls --release TAG` after the
   Agentic commits, then `callers` after committing those controls. Preserve
   referenced SHAs. Check the actual branch run and published bundles.
4. From the validated catalog revision use `--consumer PATH` separately on
   each clean checkout. Use `--preview NEW_DIRECTORY` only for rehearsal.
   Verify the App credentials are available to each repository on main.
   Qualify both branches and exercise maintenance before manual preparation.
   Retire staging files only after both consumers use the published bundles.

## Verify the payload

Only `composites/agentic/build` may invoke the pinned
`steps/workflow/test-build-artifact/kvm` launcher. Use rootless Podman and
`/dev/kvm` on hosted Ubuntu AMD64, without a daemon socket, App credentials
or registry writes. Boot the candidate against the pinned companion and
rehash both archives. Retain the successful smoke and mission results.

Require push, validated tag, selected build and successful check, lint and
product for publication; release also requires successful publication.
Download the exact artifact ID from this run and attempt. Reject stale or
changed receipts. Rehash the OCI archive against the boot receipt and, for
Gondolin, independently verify `gondolin-linux-amd64.tar.zst` against its layer
digest. Publish the runtime manifest or the single guest ORAS layer, never
the guest transport. Verify the immutable registry identity and anonymous
pull, release checksums and test reports. Keep scanner and signing failures
advisory. A changed attempt needs fresh qualification.
