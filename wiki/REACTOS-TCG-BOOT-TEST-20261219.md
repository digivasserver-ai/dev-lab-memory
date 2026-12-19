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
