# ReactOS live under QEMU TCG — boot test (2026-12-19, VERIFIED)

Setup: qemu-x86 11.1.3 (zypper), `-accel tcg -m 512 -smp 1 -display none -vga std`,
monitor `screendump` every 20 s + tesseract OCR. ISO: ReactOS 0.4.15 live x86
(300,941,312 B, sha256 ed048117…9a56e). Artifacts: `/root/artifacts/winlike-boot-20261219/`.

| run | machine | outcome |
|---|---|---|
| 1 | q35 | BSOD `0x101 INITIALIZATION_FAILED` at t=20 s |
| 2 | pc (i440fx) | loader text at t=40 s: "Installing ReactOS 0.4.15-x86 … NT 5.2 (Build 3790)" |
| 3 | pc, 600 s | t=123–600 s identical screen: language prompt "…your language… continue", **waiting for input**; no desktop |

Verdict: Windows-NT-compatible OS boots in x86 TCG on the phone to its first interactive
screen; stops at input, not crash. Not Windows-on-phone; demo only.
qemu-user gate: `qemu-linux-user` 11.1.3 + static x86_64 busybox → `x86_64`, rc=0.

## Windows 8.1 ISO assessment (2026-12-19, read-only probe)

Owner asked "could we run a windows 8.1 iso image". Measured ground truth:

- **Elf Wine: NO, by design.** It is a same-ISA (ARM64 PE) user-mode loader —
  no x86 CPU translation, no firmware, no block devices, no OS boot. An x86/x64
  image is outside its architecture, full stop.
- **QEMU route: the only candidate, and it is real but INCONCLUSIVE for 8.1.**
  `qemu-system-x86_64` 11.1.3 is installed in the proot (SeaBIOS
  `bios-256k.bin` present; **OVMF/UEFI firmware ABSENT** in `/usr/share/qemu`,
  `/usr/share/OVMF*` — a 64-bit UEFI-booted 8.1 ISO would need it sourced).
  `/dev/kvm` is Permission denied → TCG translation only, no KVM acceleration.
  Host: aarch64, 10 cores, MemTotal 7,397,720 kB.
- **No Windows 8.1 ISO on device**: bounded find (`/root`, `/sdcard/Download`,
  maxdepth 3) found only the ReactOS ISO above. Supplying a legal 8.1 ISO
  (~3–4 GB; 31 GB free) and a key are owner inputs, not probes.
- **Scale mismatch vs the ReactOS precedent:** ReactOS is 32-bit NT 5.2-class,
  ran in 512 MB, reached an interactive prompt in ~40–123 s. Windows 8.1
  (WinPE/setup.exe boot chain, ≥1–2 GB guest RAM, GUI installer, 16–20 GB
  disk) under single-digit-MIPS-class TCG on a thermally-throttling phone is
  plausibly hours to installer completion, if it boots at all. 32-bit 8.1 over
  BIOS/SeaBIOS is the least-bad variant; 64-bit wants OVMF we don't have.
- **Verdict:** booting Win8.1 setup under QEMU TCG is *conceivable* and worth
  exactly one bounded experiment IF the owner supplies an ISO — with a kill
  criterion (e.g. no installer screen in 30 min → stop). Running it as a
  usable OS on this phone: no. Elf Wine remains the native-ARM64-PE route;
  x86 PE generally needs Box64/FEX-class translation (absent, see
  `PURESHELL-WINE-ELF-PATH-20261219.md`).
