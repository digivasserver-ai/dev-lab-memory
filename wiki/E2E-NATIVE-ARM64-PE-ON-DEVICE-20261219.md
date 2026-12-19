# PureShell native ARM64 PE loader — end-to-end demo on device (2026-12-19, VERIFIED)

Device: r12s (SM-S721B, Android 17, aarch64); transport via `/root/adb_main.sh --target`.

Steps actually run:
1. Fixture PE: `/root/ps-pe-poc/hello.exe` — PE32+ ARM64 (machine 0xAA64, entry `mov w0,#42; ret`), built by
   NDK clang 21 `--target=aarch64-windows-msvc -c hello.c` + `lld-link /entry:entry /subsystem:console /nodefaultlib`.
2. Build PureShell pieces for Android: `aarch64-linux-android24-clang -O1 -o pe_test_android
   /root/pureshell/conformance/pe/host_test.c /root/pureshell/app/src/main/c/pe_loader.c` → 9,312 B ELF.
3. Push: `adb push pe_test_android` + `hello.exe` → `/data/local/tmp/ps_pe/`.
4. On device: `adb shell 'cd /data/local/tmp/ps_pe && chmod +x pe_test_android && ./pe_test_android hello.exe'`
   → **`pe_run=0 exit=42 err=` / `PASS` / `rc=0`**.

So: PureShell's own `pureshell_pe_run_file()` parsed an ARM64 PE and called its native aarch64 entry
on the phone (adb shell domain, `/data/local/tmp`), **no emulation, no Wine, no root**.
Host test: `/root/pureshell/conformance/pe/run.sh` (PASS); commit `08b87a3` on `digivasserver-ai/pureshell` main.
Not yet: inside the Android app process (JNI/execmem SELinux) and PE import tables.
