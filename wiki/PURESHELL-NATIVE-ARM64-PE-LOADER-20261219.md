# Native ARM64 PE loader PoC (2026-12-19, VERIFIED)

/root/ps-pe-poc/: hello.exe = PE32+ ARM64 (clang 21 `--target=aarch64-windows-msvc` + lld-link /entry:entry /nodefaultlib; entry `mov w0,#42; ret`).
ldr.c (native aarch64 gcc): PE parse, mmap MAP_FIXED @0x140000000, copy sections, clear_cache, call entry.
RESULT: `PE entry returned 42` rc=0 — ARM64 PE ran natively in-process, no qemu/wine.
Gotchas: COFF SizeOfOptionalHeader is at pe+20 (after PE sig), SizeOfImage at opt+56; icache clear needed.
Next: import shim + PureShell integration.
