# aShellYou build patches for this proot (2026-11-17)

Goal: build `aShellYou` (DP-Hridayan/aShellYou, GPL-3.0) on the aarch64
openSUSE Tumbleweed proot on the S24 FE. Upstream targets a normal Linux
x86-64 host; four environment mismatches had to be patched. Every original
is backed up with the suffix shown below.

Build driver: `/root/build_ashell.sh` (trap '' 36, background-safe, writes
rc to `/tmp/ashell_build.rc`, log `/tmp/ashell_build.log`).

## 1. Daemon JVM toolchain auto-provisioning -> SystemInfo crash
- Symptom: `NativeIntegrationUnavailableException: Service 'SystemInfo' is
  not available (os=Linux 6.17.0-PRoot-Distro aarch64, enabled=false)`.
- Cause: `gradle/gradle-daemon-jvm.properties` requests `toolchainVersion=21`
  from foojay, so Gradle tries to provision a JetBrains JDK and needs the
  native SystemInfo service, which is unavailable in proot. Local Java 21
  already satisfies it.
- Fix: moved the file aside to `/tmp/ashell-daemon-jvm.properties.held`;
  backup `gradle/gradle-daemon-jvm.properties.bak-20261117-proot`. Also pass
  `-Dorg.gradle.java.installations.auto-download=false`.

## 2. `gradlew` not executable
- Clone gave `-rw-r--r--`. `chmod +x gradlew`.

## 3. scrcpy submodule uninitialized
- Symptom: `:scrcpyserver:processReleaseMainManifest` — missing
  `third_party/scrcpy/server/src/main/AndroidManifest.xml`.
- Fix: `git submodule update --init --depth 1 third_party/scrcpy` (checked out
  2926c06c).

## 4. aidl is x86-64 (cannot execute in aarch64 proot)
- Symptom: `:core:shizuku:compileDebugAidl` —
  `A problem occurred starting process '.../build-tools/36.0.0/aidl'`.
- Cause: all build-tools binaries here are x86-64 (`/lib64/ld-linux-x86-64.so.2`).
  AGP 9.5.1 has NO `aidlFromMavenOverride` (only aapt2/lint/R8), so a shim is
  the only route.
- Fix: extracted Termux aarch64 `aidl` 16.0.0.4-4 plus its bionic deps
  (`googletest`, `fmt`) into `/root/tools/aidl-pkg/extracted/`. Replaced
  `build-tools/36.0.0/aidl` with a shell wrapper that sets `LD_LIBRARY_PATH`
  to those libs and execs the aarch64 binary. Original backed up as
  `aidl.bak-x86-20261117`. Wrapper verified: prints aidl usage, rc=0.

## 5. OOM / swap thrash (build stalled, not errored)
- Symptom: log froze for minutes, Gradle daemon at ~90% CPU,
  free RAM 137 MiB, 5.6/6.0 GiB swap used.
- Cause: `gradle.properties` set `org.gradle.jvmargs=-Xmx6g -XX:MaxMetaspaceSize=3g`
  and the Kotlin daemon inherited `-Xmx6g` — two 6 GiB heaps on a 7 GiB device.
- Fix: `gradle.properties` -> `-Xmx1536m -XX:MaxMetaspaceSize=768m`
  (backup `gradle.properties.bak-20261117-mem`); build driver passes
  `-Dkotlin.daemon.jvm.options=-Xmx1024m`. Free RAM recovered to ~1 GiB.

## Still needed for every build
- `source /root/arm-build-env.sh`
- `-Pandroid.aapt2FromMavenOverride=/data/data/com.termux/files/usr/bin/aapt2`
  (the aarch64 aapt2 fix from the lab recipe; aapt2 version
  `2.20-android-16.0.0_r4`).

## Notes
- `aapt2: No package ID 7f found for resource ID 0x7f...` lines during
  packaging are non-fatal warnings (build continued past them).
- `Unable to strip the following libraries...` is also benign.
- The whole proot restarted several times mid-build (Termux was also being
  upgraded independently), killing detached builds; Gradle config cache + task
  cache made each relaunch resume from where the previous died.

## Status — SUCCESS (2026-11-17T12:01Z)
`BUILD SUCCESSFUL in 12m 36s` (rc=0). APK:
`/root/aShellYou/app/build/outputs/apk/github/debug/app-github-debug.apk`
- 135 MB, zip integrity OK (`unzip -t`)
- aapt2 badging: `in.hridayan.ashell.debug`, versionCode 63,
  `v8.0.0-beta01-debug`, label "aShell You", compileSdk/targetSdk 37
- signature V2 VERIFIED (`CN=Android Debug`, SHA-256
  `719a579c268a7e99c6ef68d336ee2f7edd9f2b9f769737665dd491d27ffeb672`)
All five patches were required and held through several proot restarts.
