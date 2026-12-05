# Base-only factory path

For VENTUNO Q with the supported vendor GPT already installed. System provides
the BSP, early drivers, EFI generations, watchdog, storage and rescue. Core
provides SSH/DHCP/NTP and `pvcontrol`. A base contains Kubernetes **clients**
but no server, pre-existing cluster, model or NVMe state.

1. Work from System root with Python 3.11+, KAS exports or digest-pinned ORAS
   components. Factory build needs SquashFS, QEMU user, cpio, kmod, GRUB ARM64
   EFI tools/modules, e2fsprogs, dosfstools, mtools and OpenSSH signing. For
   physical installation use `docs/factory-install.md` in that checkout.
2. `assemble --profile base --bsp BSP --core CORE --override
   compositions/overrides/generations-v2.json --output BUNDLE`; verify the
   bundle. No k0s input. v1 is still the ordinary composition default. Factory
   needs both v2 and the built **live updater**, not just a label in metadata.
3. Personalize `devices/base.example.json`: real MAC/interface/RAM, a new UUID
   for system ext4, operator's public SSH key, **no appStorage**. Record the
   actual eMMC CID. Generate a fresh host identity per installation. Never
   publish client private keys, kubeconfig/PKI, disk snapshots or rescue EFI
   with private host keys.
4. `factory-image --bundle BUNDLE --device DEVICE --cid CID --grub-modules MODS
   --signing-key SIGNER --output OUT`. Expect `state/`, `installation/`, and
   `images/{system.img,esp.img,factory.json,factory.json.sig}`. Keep the first
   two privately for later updates. Use independently trusted `allowed_signers`
   entry `factory <publisher public key>` with namespace `pantavisor-factory-v1`.
   `factory-kit` signs the public base and matching `operator/` tools (namespace
   `pantavisor-factory-kit-v1`). `factory-verify` checks the personalized images
   locally. `factory-rescue-media` builds a separate private bootable USB disk
   file from the verified rescue EFI.
5. Verify independent RAM rescue access on the **expendable second board**
   (external EFI `recoveryaa64.efi` can be placed at `EFI/BOOT/BOOTAA64.EFI` on
   empty FAT media). Check Ethernet, pinned SSH, `/run/ventuno-recovery` and
   the vendor recovery path. This installer uses SSH to rescue, not USB EDL or
   a guessed Firehose loader. If firmware won't launch rescue, diagnose first.
6. `factory-flash --images OUT/images --allowed-signers TRUST --expect-cid CID
   --host root@HOST --port PORT --ssh-key KEY --known-hosts KH --output PLAN`.
   Plan is default. On an authorized disposable target repeat with `--apply`
   and a new receipt. Check both GPT identities, mounts and sizes; write system
   p71 then EFI p69 and read each back. No reboot, resize, re-partition, p70,
   NVMe or boot firmware writes.
7. Remove external media and cold boot. Prove eMMC ARM64 EFI entry works
   without `EFI/ubuntu`, identify Core via pinned SSH (default port 2222),
   check it is the **only** container and verify persistent `/data` after reboot.
   Test dedicated rescue without p71. Do not infer firmware acceptance from OVMF.
