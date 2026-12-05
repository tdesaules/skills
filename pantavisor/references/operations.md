# Observe before acting

From Core via pinned SSH:

```sh
cat /proc/cmdline /proc/sys/kernel/random/boot_id /proc/uptime
cat /pantavisor/device-meta/pantavisor.revision
pvcontrol steps ls
pvcontrol steps get current
pvcontrol containers ls
cat /trial-status/health.status /trial-status/guard.status /boot-state/boot-budget
cat /run/platform/time-ready
```

Save private state locally with restricted permissions. An initial provision
may have no update progress record. Check management `ready`, separate
`applications_ready`, freshness of response timestamps (boot time), clock epoch,
stable guard interval and history. Observe boot IDs in the same namespace;
Core's ID need not match a host logfile name. `/boot-state` is only `state/`.

For k0s: `export KUBECONFIG=/k0s-access/admin.conf`, `kubectl get --raw=/readyz`,
`kubectl get nodes -o wide`, `kubectl get pods,svc,pvc,endpointslices -A`. Record
the node UID. Create/use an explicitly owned test fixture, write a unique token
on its PVC, then fetch the token by DNS through a Service from a *different*
pod. Repeat after reboot. Clean only the fixture.

If a Service points to a stale Pod IP, compare EndpointSlice with live server
IP, read the token directly, check DNS and controller-manager/scheduler logs.
Non-root controllers must be able to traverse `/etc` and resolve `localhost`.
Do not rebuild the cluster or rotate its CA to repair a directory mode.

On this v2 port request rescue from stable Core with `printf 'recovery\n' >
/run/platform/next && pvcontrol cmd reboot`. Check `/run/ventuno-recovery`;
mount verified system ext4 read-only (`ro,noload`) to inspect logs and selectors,
not the NVMe by default. A request timing out over SSH may already have rebooted.
No blind retry. Compare `ab-selector.env`, generation-bound trial budget,
`ab-control.env` and `state/grubenv`. Never write these 1024-byte records as
plain lines. For a known healthy confirmed selection with no pending trial,
mount the identified system at `/mnt/pv-system` rw, use `ventuno-bootctl stable`
and `ventuno-bootctl arm`, sync, unmount and reboot once. Otherwise use the
installation-specific reversion procedure, not generic editing.

Offline backup: from rescue with the source filesystems quiescent/unmounted,
record GPTs, boot media identities, EFI, ext4 system and ext4 app storage. Hash
and verify off-board. Restore into new regular files (FAT check; ext4 `e2fsck
-fn`); verify selected payloads, private revision and unique Core/PVC tokens.
Keep the only working card intact. A physical clone duplicates host keys and
cluster identity: qualify boot on a spare isolated board before retiring the
fallback. If evidence stops before firmware reset, keep the claim bounded.
