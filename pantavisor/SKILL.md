---
name: pantavisor
description: >-
  Use when building, installing, operating or recovering a Pantavisor system,
  adding a Pantavisor/LXC rootfs component to an installed revision, developing
  an image producer like pantavisor-k0s, or qualifying Ventuno generation OTA.
  Distinguish the host BSP, management Core, optional k0s server and Kubernetes
  workloads. Not for an ordinary Docker image build, pod deployment or generic
  Linux disk installation without Pantavisor.
license: GPL-3.0-or-later
metadata:
  version: "1.0.0"
---

# Operate Pantavisor through the right layer

These are conventions of `tdesaules/pantavisor-system`, `pantavisor-core` and
`pantavisor-k0s` on Arduino VENTUNO Q, not universal partition or CLI rules.
Read the relevant checkout's `AGENTS.md`, `VERSION`, runtime contract and CLI
`--help` first. Work on `main` in these repositories; the owner pushes.
**Command notation:** references abbreviate System subcommands. In runnable
examples prefix each with `python3 -m tools.pvbuild` from the System root;
`assemble`, `factory-image` and `revision-stage` are not standalone executables.
Supply host, key and known-hosts arguments for SSH staging. `pvcontrol`, by
contrast, runs inside Core.

| Intent | Procedure |
| --- | --- |
| Clean eMMC installation, only management at first boot | System consumes BSP + Core exports. Read [factory installation](references/factory.md). |
| Operate, diagnose or recover a device | Core is the SSH endpoint, not host PID 1. Read [operations](references/operations.md). |
| Add a server after installation, update a rootfs or change the BSP | Compose a new revision from the installed snapshot. Read [updates](references/updates.md). |
| Design/package a new Pantavisor image | New producer owns userspace, entrypoint, ABI and provenance. Read [producer workflow](references/producer.md). |

1. Establish target identity and boot mode, install ID, generation, revision,
   state hash, public component descriptors and persistence. A release tag, registry
   digest, object digest and boot ID are not interchangeable. Pin the expected
   SSH key; never paste credentials into examples, evidence or a public release.
2. Select the least disruptive operation that changes the requested layer. An
   app need not replace a kernel. Mounting a new disk before PID 1 cannot be
   accomplished just by changing `k0s/run.json`. Do not reflash a store to add
   software. A pod inside an existing cluster normally needs no host revision.
3. Keep the active state and reversion path. Stop before writes when hardware
   identity, package ABI, free space or state disagrees with the intended target.
   Never substitute lab IPs, SSH keys, serials or a first board's image.
4. Prove the result at the right level. `pvcontrol steps put` is staging, not
   activation; `STARTED` is not application readiness. Check the actual revision
   and payload, host health and an application-specific persistent token after
   reboot. For k0s, also test the Kubernetes Service, not just the API.

Report commands/files, identities verified, what was written and the rollback
path. Separate build/export, offline verification, QEMU, physical operation
and publication. A manually restored board or a passing copy restore is not a
successful autonomous rollback or a booted physical restore. If an operator is
needed, give one explicit step and the observation that allows work to resume;
do not repeat an uncertain reboot.
