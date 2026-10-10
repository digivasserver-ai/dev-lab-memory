# SAMP-Mobile arm64 build on this aarch64 proot

Status: **build COMPLETE, install VERIFIED 2026-10-10, not playable** (blocked on
proprietary GTA:SA game data). Supersedes the earlier dead ends in
`AI-TEACHING-APP-PIPELINE.md` and `PYTHON-ANDROID-GUI.md` for this specific goal.

## Outcome

| item | value |
|---|---|
| package | `com.gta.game` (label "GTA 2.11"), versionName 1.0.0, versionCode 1 |
| ABI | `primaryCpuAbi=arm64-v8a` — VERIFIED on device |
| minSdk / targetSdk | 28 / 36 |
| APK | 42,983,355 B, sha256 `4f37a655d24709817c567ec4c2e46847313253e78f8b3293d67a0f3d482637d1` |
| variant | **debug only** — release never built (see "Not done") |
| source | `kuzia15/SAMP-Mobile` branch `GTA-2.11`, cloned to `/root/samp-mobile` |

## The key insight: do not let AGP build the native code

Every host executable Google ships in the NDK/cmake/ninja is **x86-64 ELF**. This
proot is aarch64 with no `/lib64/ld-linux-x86-64.so.2` and no `qemu-x86_64`, so AGP's
`externalNativeBuild` dies with `cannot execute: required file not found` before the
first source file. `proot` translates syscalls and paths, **not** CPU instructions.

Solution used here: point **Termux's aarch64 clang** at the NDK's *data* — sysroot
headers, `.so` stubs, compiler-rt, libunwind — via a hand-written toolchain file.

- Toolchain: `/root/sau/GTA-2.11-build/android-arm64-termux.cmake`
  (copy of the working `/tmp/samp-build/...`)
- NDK in use: **29.0.14206865**. The project pins 26.2.11394342, which is not
  installed and could not exec anyway.

## The three defects that blocked the link/compile

1. **Two case-only `#include` mismatches.** Upstream is developed on a
   case-insensitive filesystem.
   `samp/game/rgba.cpp`: `"RGBA.h"` -> `"rgba.h"`;
   `samp/gui/gui.h`: `samp_widgets/playerTabList.h` -> `playertablist.h`.
   Backups: same paths with `.bak-20261010`.

2. **`PAGE_SIZE` undeclared.** NDK r28+ removed the macro on aarch64 — see
   `sysroot/usr/include/bits/page_size.h:45`, which keeps it only for
   `__NDK_MAJOR__ <= 27` or the 32-bit ABIs. The project pins NDK 26 and uses
   `PAGE_SIZE` as a default argument in `samp/vendor/armhook/patch.h:71`.
   Fix: `-D__BIONIC_DEPRECATED_PAGE_SIZE_MACRO`, Android's documented opt-in.
   **Do not** paper over it with `-DPAGE_SIZE=4096`.

3. **`-unwindlib=none` breaks the link.** It produces
   `undefined symbol: _Unwind_SetIP / _Unwind_GetRegionStart`. The `c++_static`
   STL pulls `libc++abi.a` -> `cxa_personality.cpp`, which needs the unwinder.
   With `-resource-dir` pointed at the NDK, the driver finds
   `<ndk>/lib/clang/21/lib/linux/aarch64/libunwind.a` on its own, so the flag is
   both unnecessary and harmful. **Do not add it.**

   Trap worth remembering: a trivial test program linked fine *with* the flag,
   because `__gxx_personality_v0` resolved through the **shared** `libc++.so`.
   That was a false green — only the static STL exposes the problem.

## Packaging

`libsamp.so` is prebuilt into `app/src/main/jniLibs/arm64-v8a/`, and
`externalNativeBuild` + `ndkVersion` are commented out in `app/build.gradle.kts`
(with a comment explaining why). `debugSymbolLevel` was removed from the **debug**
buildType only. Two libs AGP would otherwise have auto-packaged had to be copied in
by hand, because `libsamp.so` lists them as `DT_NEEDED`:

- `libshadowhook.so` — extracted from the `shadowhook-1.0.10.aar` prefab package
- `libGlossHook.so` — vendored prebuilt at `samp/vendor/GlossHook/libs/ARM64/`

Also required: `android.aapt2FromMavenOverride=/data/data/com.termux/files/usr/bin/aapt2`
in `gradle.properties` (aapt2 is the only *native* binary in the packaging chain;
d8/r8/zipalign/apksigner are Java and run fine), plus `local.properties` pointing
`sdk.dir` at the Termux toolchain SDK (has `platforms/android-36`, `build-tools/36.0.0`).

## The device blocker (do not mistake this for a build bug)

`getprop ro.product.cpu.abilist` = **`arm64-v8a`** — 64-bit only, `ro.zygote=zygote64`,
no `armeabi-v7a`. This is what makes SanAndreasUnity (every release `armeabi-v7a`
only) permanently uninstallable here with `INSTALL_FAILED_NO_MATCHING_ABIS`.

Once installed, the client's own log — `/storage/emulated/0/GTA/logcat.txt` — proves the
native stack works: `InjectHooks`, `ApplyPatches_level0`, `Initializing RenderWare..`,
`NvUtilInit`, `Settings loaded.`, then:

```
NVFOpen hook | Error: file not found (/storage/emulated/0/GTA/text/american.gxt)
SIGSEGV -> OS_FileRead -> CText::Load -> psInitialize -> RsEventHandler -> OS_ApplicationStartup
```

Two traps live on that path:

- `samp/settings.cpp:21-23` calls **`std::terminate()` deliberately** when
  `/storage/emulated/0/GTA/SAMP/settings.ini` is absent (`INIReader::ParseError() < 0`
  == fopen failed). It surfaces as `SIGABRT / Abort message: 'terminating'`, which looks
  like a crash in *our* build. It is upstream's design. A valid INI clears it.
- The directory must **already exist**; `Log()` only ever appends, never `mkdir`.

`libGame.so` (upstream prebuilt) carries the original GTA:SA asset table
(`AMERICAN.GXT`, `DATA\*.DAT`, `AUDIO\CONFIG\*.DAT`) under `/storage/emulated/0/GTA/`.
Those are Rockstar's copyrighted files and are the remaining gap.

## Not done

- **`assembleRelease` never run.** Not one command away: the release block still has
  `ndk { debugSymbolLevel = "FULL" }` (invokes the x86-64 NDK strip) and
  `firebaseCrashlytics { nativeSymbolUploadEnabled = true, strippedNativeLibsDir = ... }`
  pointing at a directory that stripping never creates. Same two edits as debug.
- Installed APK is **debug-signed** (`Android Debug` cert) — a differently-signed build
  cannot update it in place.
- Native code *is* optimised: CMake `Release` (`-O3 -DNDEBUG`). Only the Java side is debug.

## Size: the "Unable to strip" warning is a red herring

AGP warns it could not strip the natives. It costs nothing. `libsamp.so` has **no
`.symtab` at all** (CMake `Release` has no `-g`); the 1806 exported FUNC symbols live in
`.dynsym`, which cannot be removed. `objcopy --strip-all` saved **8 bytes**. The 16.2 MB
of natives is dominated by upstream's own `libGame.so` (8.9 MB).

## Artifacts

| path | contents |
|---|---|
| `/root/sau/GTA-2.11-build/` | toolchain file, prefab shim, `libsamp.so`, `settings.ini`, configure+build logs |
| `/root/sau/GTA-2.11-record/` | the app's own `app-logcat.txt`, the working `settings.ini` |
| `/root/sau/GTA-2.11-re_apk.log` | `re_apk.sh` triage output |
| `/root/samp-mobile/app/build/outputs/apk/debug/GTA-2.11-debug.apk` | the APK |

Note: `/root/sau` and `/root/samp-mobile` are **not** in `savepoint.sh`'s tarball list,
so a savepoint does not carry these. MEGA remains the primary byte store if they need
to survive a wipe.

## Repro runbook

```sh
cd /tmp/samp-build
cmake -S /root/samp-mobile/app/src/main/cpp -B build \
  -DCMAKE_TOOLCHAIN_FILE=/tmp/samp-build/android-arm64-termux.cmake \
  -Dshadowhook_DIR=/tmp/samp-build/shadowhook-prefab \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-26 \
  -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DCMAKE_BUILD_TYPE=Release -G "Unix Makefiles"
cmake --build build -j "$(nproc)"
cp build/samp/libsamp.so /root/samp-mobile/app/src/main/jniLibs/arm64-v8a/
cd /root/samp-mobile && ./gradlew assembleDebug --no-daemon
/root/re_apk.sh app/build/outputs/apk/debug/GTA-2.11-debug.apk
/root/adb_main.sh install -r app/build/outputs/apk/debug/GTA-2.11-debug.apk
```

`CMAKE_*_FLAGS_INIT` only applies on a **fresh** cache — pass `-D` overrides on the
command line and they silently *replace* the toolchain's flags (that is how
`-resource-dir` got dropped once and the configure failed at the compiler test).
