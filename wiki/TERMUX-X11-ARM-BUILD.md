# TERMUX-X11 — aarch64 build recipe (VERIFIED 2026-10-26)

**What:** building upstream `termux/termux-x11` (AGP 9.3.1, Gradle 9.8.x, NDK 29.0.14206865)
inside this aarch64 openSUSE proot, from a clean `master`.

**Result:** `BUILD SUCCESSFUL in 19m 55s`, 161 tasks, all four ABIs.
Artifact: `lorie-app/build/outputs/apk/standalone/debug/termux-x11-universal-debug.apk`
(14 720 886 bytes, md5 `859875af926756c82a191e2608fd320e`,
`com.termux.x11` versionCode 15, targetSdk 34, native-code arm64-v8a/armeabi-v7a/x86/x86_64,
signed with the repo's `testkey_untrusted.jks`, signer SHA-256
`b6da01480eefd5fbf2cd3771b8d1021ec791304bdd6c4bf41d3faabad48ee5e1`).

## Why it does not build out of the box

Google's Linux SDK and NDK are **host-x86_64 only**. In this aarch64 proot every native
executable dies as `Exec failed, error: 2 (No such file or directory)` — the kernel cannot
exec an x86-64 ELF. Four blockers, in the order the build hit them:

| # | blocker | fix |
|---|---|---|
| 1 | `/root/android-sdk/build-tools/*/aidl` is x86-64 | replace with lzhiyong `android-sdk-tools-static-aarch64` (v35.0.2) build-tools: `aidl`, `zipalign`, `aapt2`, `aapt` |
| 2 | NDK `toolchains/llvm/prebuilt/linux-x86_64/bin/*` is x86-64 | **NDK shim**: keep the NDK's data (sysroot, libs, clang resource dir, `build/cmake` scripts) and wrap only `bin/` with Termux's native clang 21 — `/root/x11_ndk_shim.sh` |
| 3 | SDK `cmake/3.22.1/bin/{cmake,ninja}` is x86-64 | symlink `/root/android-sdk/cmake/3.22.1/bin/{cmake,ninja}` → openSUSE natives (CMake 4.4.4, Ninja 1.13.2, both `zypper in`) |
| 4 | `find_package(BISON)` | `zypper -n in bison flex` (3.8.2 / 2.6.4) |

Two subtleties worth remembering:

- **Termux clang needs the NDK resource dir.** `libunwind.a` and `libclang_rt.*` live under
  `.../lib/clang/21/lib/linux/aarch64`, so the wrapper passes `-resource-dir=<ndk>/.../lib/clang/21`.
- **Termux's clang++ driver defaults to *shared* libc++**, so the NDK's `-static-libstdc++`
  turns into `-Bstatic -lc++_shared`, which cannot resolve (`ld.lld: error: unable to find
  library -lc++_shared`). The `clang++` wrapper strips that flag and links
  `-nostdlib++ -lc++_static -lc++abi` on link steps only.

## Reproduce

```bash
/root/x11_ndk_shim.sh                 # rebuild the NDK shim (idempotent)
cd /root/termux-x11 && ./x11_build.sh assembleDebug   # wrapper is /root/x11_build.sh
```

`/root/x11_build.sh` = Termux JDK 21 + `GRADLE_USER_HOME=~/toolchain/.gradle` cache +
`-Pandroid.aapt2FromMavenOverride=/data/data/com.termux/files/usr/bin/aapt2`
(aarch64 aapt2), `--no-daemon`, `trap '' 36` first line.

Build was driven with the installed **Gradle 9.8.0** (`toolchain/gradle-9.8.0/bin/gradle`),
not the wrapper, which would have downloaded 9.8.2 (~200 MB) — AGP 9.3.1 accepted 9.8.0.

## Cost

19m 55s wall for **4 ABIs** (arm64-v8a, armeabi-v7a, x86, x86_64). Peak memory stayed under
the phone's budget (~2.4 GB available, ninja ran 8-11 clang jobs). An arm64-only build would
be roughly a quarter of the native time.

## Caveats / open

- versionName came out `1.03.01--26.10.26` — the `git rev-parse --short HEAD` inside
  `lorie/version.gradle` returned empty, so the commit segment is missing (cosmetic).
- APK is **debug-signed with the repo's untrusted test key**; not a release build.
- Build only. Nothing was installed or run on the phone yet (`adb_main.sh` + `devscope`
  gate would be the next step).
- The shim lives at `/root/android-sdk/ndk/29.0.14206865`; the real Termux NDK is untouched.
  `/root/android-sdk` now holds `.x86_64.bak` copies of every replaced binary.
