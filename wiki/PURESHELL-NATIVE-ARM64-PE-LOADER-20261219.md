# Native ARM64 PE loader PoC (2026-12-19, VERIFIED)

/root/ps-pe-poc/: hello.exe = PE32+ ARM64 (clang 21 `--target=aarch64-windows-msvc` + lld-link /entry:entry /nodefaultlib; entry `mov w0,#42; ret`).
ldr.c (native aarch64 gcc): PE parse, mmap MAP_FIXED @0x140000000, copy sections, clear_cache, call entry.
RESULT: `PE entry returned 42` rc=0 — ARM64 PE ran natively in-process, no qemu/wine.
Gotchas: COFF SizeOfOptionalHeader is at pe+20 (after PE sig), SizeOfImage at opt+56; icache clear needed.
Next: import shim + PureShell integration.

## Integrated into PureShell (2026-12-19)

- `app/src/main/c/pe_loader.{c,h}`: `pureshell_pe_run_file(path,*out_rc,err,errlen)` — PE32+ ARM64,
  no-import only (returns error on import dir), mmap@ImageBase, clear_cache, calls entry.
- `conformance/pe/{hello.c,host_test.c,run.sh}`: builds `hello.exe` via clang
  `--target=aarch64-windows-msvc` + lld-link; runs host test → `pe_run=0 exit=42 err=`, PASS, rc=0.
- Commit `08b87a3` pushed to digivasserver-ai/pureshell main (414b0ea..08b87a3).
- UNTESTED on-device (Android app process execmem/SELinux); host aarch64 Linux only.
