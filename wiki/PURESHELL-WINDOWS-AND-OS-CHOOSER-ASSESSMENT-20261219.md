# PureShell → Windows? + "interchangeable OS" chooser (2026-12-19, assessment, read-only)

Owner question: *"Think of the island app — is pureshell a candidate to build a
windows OS version and adapt a interchangeable os feature to choose to run it
instead?"* plus the remark that *Android is dull for the newer generation of tech*.

Short answer: **PureShell is a decent candidate for a Windows-native build of the shell
(not an OS), and no candidate for an interchangeable-OS swap on this phone.** Walls and
scope bounded below.

## What PureShell IS (VERIFIED — README + repo tree, 2026-12-19)

- README: **"Shell as a Capability for Android"** — an in-process shell you embed
  (`implementation "io.github.digivasserver-ai:pureshell:1.3.0-rc1"`); the demo app is
  only a demo (loopback HTTP surface not in SDK).
- Core: `app/src/main/c/shell.c` (~2,507 lines C, Apache-2.0) + `ptyjni.c` (PTY JNI) +
  Kotlin SDK (`pureshell-sdk`) + terminal UI.
- Repo grep for `windows|portable|win32|mingw|cygwin|multi-os`: **0 substantive hits**
  (only `setWindowSize` / `setWindowSize` ioctl hits). No OS-port plan exists.

## Three readings of "Windows OS version" — different feasibility

| reading | verdict | why |
|---|---|---|
| (a) Windows-native **port of the shell** (a shell program for Windows) | **PLAUSIBLE, real work** | the core is POSIX C; Windows has no `fork()` / POSIX pty → needs a platform backend: MSYS2/Cygwin target (fast path) or Win32 `CreateProcess` + ConPTY rewrite (native path). No Windows/mingw toolchain here: `x86_64-w64-mingw32-gcc`, `aarch64-w64-mingw32-gcc`, `wine`, `zig` ALL ABSENT. Cannot build or test it in this proot. |
| (b) a Windows-**style** desktop/session inside Android | **POSSIBLE as an app** | a HOME-role launcher/desktop (DeX desktopmode classes already ship inside the One UI Home APK — `DESKTOP-LAYER-AND-APPLIST-LOGIC-20261218.md`); it is an Android app, not Windows. |
| (c) actually **running Windows OS** on the SM-S721B | **NO — hard walls** | `ro.boot.verifiedbootstate=green`, `ro.boot.flash.locked=1`, `ro.boot.vbmeta.device_state=locked` (bootloader locked); CPU ABI **arm64-v8a only**; Exynos 2400 has no Windows-on-ARM platform path (that is Qualcomm + UEFI); `/dev/kvm` is `u:object_r:kvm_device:s0` and **open from shell = Permission denied** (SELinux); no root. Foreign-ISA emulation (QEMU TCG) already assessed and ruled out for Flex/Limbo (`CHROMEOS-FLEX-LIMBO-REQUIREMENTS.md`). |

## "Interchangeable OS to choose to run it instead"

- **Island** (`com.oasisfeng.island` v6.4.2, versionCode 64200, targetSdk 34) is
  installed and enabled — but it is a **work-profile sandbox**, not an OS host, and
  live there is **no work profile right now**: `pm list users` → only
  `UserInfo{0:Digivas.server:4c13}`. So Island cannot host a different OS; at best it
  isolates Android apps under the same kernel.
- Android gives no user-bootable second OS slot. The realistic "choose instead" is a
  **backend chooser inside PureShell** (in-process C shell vs another shell binary vs
  a proot Linux userspace) — userspace selection, not an OS. DeX/desktop mode is a
  shell/session skin on Android, not an OS swap.

## What would move the shell-port idea forward (owner gate)

1. Install a cross toolchain (e.g. `mingw-w64-gcc`) in the proot and try a compile —
   will fail at POSIX calls: that failure list IS the port plan.
2. Minimal Windows proof = shell.c + a ConPTY backend (`CreateProcess`/`CreatePseudoConsole`),
   tested on a Windows host; Wine absent here.
3. Nothing in the current Apache-2.0/no-GPL provenance is a blocker for the shell core
   — the work is the Windows platform layer and the test rig, not the shell logic.

## Recorded traps for this answer

- `pm dump` for Island: `versionName=6.4.2`, `versionCode=64200`, `minSdk=24`, `targetSdk=34`.
- `/dev/kvm` appears as `crw-rw-rw-` (0666) — the mode is a lie; **SELinux denies the open**.
- "Android is dull" — the interesting boundaries of this device are not UI: verified
  boot + SELinux + TTBR0/1 PAN + no root. Those are the walls any "OS swap" hits.

Update (2026-12-19, later): the owner's vision grew from this question ("mobile versions of
operating systems", "almost fully universal") — the vision as stated vs as evidence-scoped,
with the decomposition and the adopted scoped wording, is recorded in
`PURESHELL-VISION-EVIDENCE-SCOPE-20261219.md`. Short version: PureShell is the APPLICATION
layer (shell + PE loader + harness), not the OS layer; the boot path stays closed by the
walls above; the fork (stub-DLL vs Wine) is still open.
