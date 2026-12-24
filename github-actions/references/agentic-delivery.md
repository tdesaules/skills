# Agentic delivery

Only the two `tdesaules-agentic` consumers use this contract. Each has one
AMD64 product job between `lint` and `publish`. The catalog's Docker actions
still need both native platforms.

## Activate in dependency order

1. Qualify and publish the catalog tools. Verify the release tag, exact
   digests and native pairs, including the graph validator and KVM-aware
   planner. An older image behind newer metadata is insufficient.
2. Since catalog 1.19.0, update the existing `composites/agentic/` bundles
   directly. The initial renderer was a one-time migration. Check the actual
   nested pins, commit each affected bundle separately, verify its catalog
   jobs and confirm publication before upgrading consumers.
3. Pin each consumer's three workflow files to the verified catalog commit.
   Keep the five explicit development jobs and the product-specific JSON
   inputs (`settings.json` for the runtime, `development.json` for the guest).
   Validate the graph against the published `check/workflow-components` step.
4. Verify App access on main and run maintenance in each repository. Require
   both branch KVM jobs to succeed before dispatching manual releases.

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
