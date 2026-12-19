# Wine-as-ELF: the "push C back" path (2026-12-19, notes)

Owner direction: use the lab's systems knowledge to push C back on-path with Android;
Wine is a Linux ELF; an ELF translation of Windows is a more native shell.

- Wine = ELF user-space program implementing Win32/PE on Linux syscalls. No VM, no CPU
  translation for same-arch binaries: aarch64 Wine runs **ARM64 PE** natively; x86/x86_64
  PE still needs Box64/FEX under it.
- Android bottom is C (kernel + bionic); PureShell shell.c is C; Wine is C. The ELF+PE-loader
  layering (not TCG, not OS swap) is the native route.
- Local package reality (VERIFIED 2026-12-19):
  - openSUSE TW aarch64: **no wine package** (zypper se wine -> only mingw32/64-cross-wine,
    q4wine, python-twine). box64/box86/FEX absent (command -v).
  - Termux main repo (3,074 pkgs, packages.termux.dev Packages): **no wine/box64**; has
    qemu-user-aarch64 / qemu-user-i386 / qemu-user-x86-64 and qemu-system-* headless.
    termux-x11 Packages path returned no parse (0 pkgs) — INCONCLUSIVE on x11 repo.
  - qemu-linux-user exists in repo-oss (not installed).
- Next gates: (1) Wine aarch64 build or bundle + simplest ARM64 PE test; (2) x86 PE is a
  separate CPU-translator problem (Box64/FEX); (3) PureShell PTY/HTTP as spawn/log harness.
- TCG system-mode test remains a demo: ReactOS 0.4.15 live boots past kernel on -machine pc
  (text loader at 40 s, still loading at 246 s); q35 BSOD 0x101. Not Windows on the phone.
