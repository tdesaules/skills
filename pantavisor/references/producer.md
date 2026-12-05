# Build an independent Pantavisor system image

Decide whether this is a Kubernetes workload, a simple Pantavisor LXC service,
or a component like k0s that needs host integration. Put service sources and
version in **its own producer**, board policy and private parameters in
**System**, management clients in **Core**. Do not fork the entire OS for an
application or impose its disk requirement on the base.

## Starting files for a simple service

The [sensor fixture](../assets/sensor/) contains the service, two Yocto recipes
and its runtime contract/template. Copy them into a **new producer**. Start from
the k0s producer's pinned layer inventory and `userspace-arm64.conf`. In
`conf/layer.conf` use the new collection name and define
`SENSOR_REPO_ROOT := "${LAYERDIR}/../.."`. In `kas/base.yml` select
`build/meta-sensor` and `pantavisor-sensor-image`. Set the service's actual
license and checksum before distributing it.

Adapt `build/component.json`: change `repository`, `image`, `upstream` and
`profiles.base.name` to this producer, add its own `VERSION`, and keep machine
`userspace-arm64`. In `build/build.sh` pass the matching
`pantavisor-sensor-image-userspace-arm64` prefix to `build/provenance.py`.
Adapt `build/package.py` and smoke fixtures to the **sensor** payload, including
absence of credentials, executable entrypoint and writable `/data`; do not
inherit k0s-specific assertions or generator-managed CI pretending this is k0s.
The fixture is source to adapt, not a prebuilt or published image.

## Contract, transport and evidence

1. Inspect `pantavisor-k0s/build/component.json`, `kas/base.yml`, image and
   service recipes under `build/meta-k0s/`, `services/k0s-init` and
   `services/k0s-ready`. For a new producer change names, machine/architecture
   constraints, entrypoint, dependency pins, licenses, checksums and shutdown
   behavior. Separate integration `VERSION` from upstream binary version.
   The build should not import Python from a sibling checkout.
2. Write `runtime/contract.json` and `runtime/lxc.conf.in`. A simple supported
   addition has `schema: 1`, `id: pantavisor-app-v1`, `architecture: arm64`,
   `requires: []`, explicit `provides`, no special configuration/readiness and
   `persistentTargets: []` or `["/data"]`. Template `${name}` resolves to the
   verified component name. Set `lxc.init.cmd`, overlay rootfs path under
   `/volumes/${name}`, explicit limits and minimal mounts/capabilities. Create
   mount points in the rootfs. System generates a dedicated group, `nobody`,
   boot overlay and optional permanent data volume. Test the service function;
   this simple ABI's `STARTED` is not `READY`.
3. For delegated devices, special configuration or mounts, native health or a
   nested runtime, design a dedicated ABI. State who provides each capability,
   signal, path, budget and persistent volume. Extend System compatibility,
   composition, render, postinstall and qualification together. Do not assign
   management privileges to fix signal attribution. k0s is a reference for the
   pattern, **not** a sensible privilege template for a small app.
4. Build via the producer's pinned KAS/Yocto configuration. Bind a source
   commit/tree and successful deploy outputs to `build-provenance.json`. Export
   verified `rootfs.squashfs`, `rootfs.tar.gz`, `runtime.json`, `lxc.conf.in`,
   `packages.manifest`, `sbom.spdx.tar.zst`, provenance and schema-2
   `component.json` (kind `rootfs`, name, architecture, integration version,
   runtime ABI, features, requires/provides, rootfs hash and file sizes/SHA-256).
   No private SSH keys, authorized_keys, PKI, disks or kubeconfigs. For a
   producer modeled on k0s use `task check`, `task build`, `task package` to a
   fresh directory and an ARM64 smoke test over the actual SquashFS. An OCI
   image for testing/distribution is a **separate** output.
5. From System run `verify` on the component (or `fetch-component` with
   `ghcr.io/…/component@sha256:…`). Review the LXC template as trusted code.
   Exercise app addition, native update, rollback, persistence and resource
   limits locally/VM, then hardware. Keep functional gates separate from
   advisory vulnerability reports. In this catalog consumer tags use `v<VERSION>`,
   catalog tags no `v`; publish the qualified artifacts without rebuilding.
   Never push sources without explicit authorization.
