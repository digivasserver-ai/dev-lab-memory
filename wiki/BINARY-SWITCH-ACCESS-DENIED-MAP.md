# binary 1/0 · switch on/off · access denied · kernel · shell · storage · memory write

**Built 2026-11-30 from owner tokens** (`binary-1-0 switch on or off acsessdenied kurnal
shell storage ... storage memory write`, repeated three times). **RECORDED,
owner-supplied wording; interpretation below is mine, not a confirmed instruction.**
"storage memory write" was read as a **topic**, not as an instruction to write
anything — no target was supplied and no devscope gate was passed.

## Interpretation: a state/permission map
The tokens describe a **binary control surface (1/0, on/off)** sitting above
**denied access paths** at the kernel, shell and storage layers. The lab keeps
meeting the same pattern: a flag is easy to read, the underlying operation is gated.

| phrase | verified lab anchor |
|---|---|
| binary 1/0, switch on/off | Rampart's 23 packed boolean fields. Rule: live key exists and equals `1` ⇒ enforced; `ABSENT` ⇒ configured-but-not-enforced. `MTE` counterexample forces the one-directional form (`wiki/DECIPHERING-PACKED-SETTINGS.md`) |
| access denied | `/dev/pts/N` denied to both `u:r:untrusted_app_34` and `u:r:shell:s0` (devpts `mode=600`); `/proc/kmsg` denied to shell; `/mnt/media_rw/*` denied to uid 2000 (`wiki/PURESHELL-PROTOTYPE-20261129.md`, `wiki/PROC-KCORE-PROOT-ANDROID-PROBE.md`, `wiki/USB-DRIVE.md`) |
| kernel | `CONFIG_PROC_KCORE is not set`; `/dev/mem`, `/dev/kmem` absent; boot green / verity enforcing / locked — no kernel-memory read path (`wiki/PROC-KCORE-PROOT-ANDROID-PROBE.md`) |
| shell | adb shell = uid 2000, `u:r:shell:s0`, proc `hidepid=invisible`; no root, no per-uid network logs (`wiki/ADB-SHELL-CAPABILITIES.md`, `wiki/DEVICE-OWNER-AND-NEW-APPS.md`) |
| storage | USB Seagate mounted `ro,ntfs3` then unmounted; second SSD unreadable (`dd /dev/block/sdg` → Permission denied; size/format INCONCLUSIVE) (`wiki/USB-DRIVE.md`) |
| memory write | Only the skimatic sandbox simulates a memory-object open + delay/veto in userspace; it does NOT write kernel memory or grant capability (`/root/skimatic_sandbox/`, 9/9 PASS) |

## The through-line
A persisted `1` can exist while the live key is `ABSENT` — *configured* ≠
*enforced*. Likewise a storage device can be attached yet unreadable (`ro` /
Permission denied), and a kernel interface can be configured out entirely. The
switch layer and the access layer are separate facts; never infer one from the other.

## Boundary
No device probe, no write, no state change was performed on the strength of these
tokens. If "storage memory write" was meant literally, it needs an exact target
and must pass `/root/devscope/devscope.py` (deny-first, no `--force`).
