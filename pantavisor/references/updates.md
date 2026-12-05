# Add or update components from the installed state

Inputs: trusted component export(s), exact **current** private `state.json`,
`objects/` and `device-state.json`, a distinct target revision, pinned SSH.
For BSP updates also retain original `installation/`, generation from
`/proc/cmdline`, system/ESP UUID and ARM64 GRUB modules.

| Change | System CLI | Activation |
| --- | --- | --- |
| New simple LXC app | `component-revision --installed-state OLD --component EXPORT --revision locals/new --output CHANGE` | `revision-stage --package CHANGE/update` over pinned SSH, then `pvcontrol cmd run locals/new` |
| Rootfs-only Core/k0s/app replacement | Same, add `--previous-component EXACT_OLD_EXPORT` | Same; a runtime/template mismatch is a migration, not a tag change |
| First k0s on factory base | `add-k0s --installed-state OLD --bundle TARGET_K0S_BUNDLE --device DEVICE --installation INSTALL --expected-generation GEN --revision locals/cluster --grub-modules MODS --output CHANGE` | `generation-update --package CHANGE/update … --output RECEIPT`, then a separate `pvcontrol cmd reboot` |
| Other generation update | `generation-update-package` with expected revision, full state and generation | Same v2 delivery; never run it on a v1 BSP lacking the updater |

1. Compare live state and revision to baseline before staging. Application deltas
   must leave `bsp/*`, existing config, roles and volumes unchanged except for
   the specified component. `objects put` followed by `steps put` records the
   revision; it is **not** enough for direct cold boot. Native `cmd run` installs
   app trials. A generation publisher must materialize trail JSON as compact
   bytes (no trailing newline) and hard-link object files before selection.
2. For k0s, prepare an **existing empty ext4 NVMe partition** or verify a known
   provisioned one. `app-storage-init --device DEVICE --partition /dev/nvme…p…
   …` in rescue checks UUID, PARTUUID, controller serial and contents. `--apply`
   initializes the marker and `perm/k0s/{data,workloads,access,log}`. It never
   formats a disk. Do not substitute eMMC on mount failure. Keep the same Core
   export/settings, operator keys and board input, adding only storage identity.
   If the BSP, kernel or initramfs differs from the factory snapshot, review and
   carry forward local changes before `--replace-bsp`; keep the live updater.
3. Ensure native Kubernetes readiness capability, synchronized time, delegated
   cgroup v2, network/mount propagation, modules and adequate RAM. Core gets
   a read-only access bind; k0s uses `nobody`, **never `mgmt`**, even though Linux
   privileges for nested containers are extensive. Do not mount an extra socket.
4. For generation trials, keep active/previous EFIs and RAM rescue, check space
   on ESP and ext4. Publisher shares the native lock, fsyncs and checkpoints
   ext4 because GRUB cannot replay its journal. Budgets are consumed before
   chainload. Publication timeout means “inspect”, not “try another reboot”.
   Do not relabel staged, selected, running, confirmed and published as the same.
5. After activation verify revision and generation, stability (≥145 s in lab),
   fresh management/app health, Core data, cluster Service/PVC and node identity.
   Only then adopt `CHANGE/state` and its producer exports as the new baseline.
   For rollback tests observe `ERROR` or trial exhaustion and independent return
   to the earlier healthy state. Record any manual reset as an intervention.
   A/B never undoes a database schema upgrade on shared storage.
