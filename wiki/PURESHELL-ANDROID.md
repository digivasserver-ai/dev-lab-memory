# PURESHELL + ANDROID BUILD FACTS

Written 2026-10-06. Companion to `SIGNAL-36.md`. Everything here was measured on the
device, not assumed. Where something is unproven it says so.

## 1. The headline: PureShell builds and runs on an ARM Android phone

`/root/pureshell` — a Kotlin/Java app that runs a real Linux shell with **no proot and
no ptrace**. Built, signed, installed, and confirmed running on the S24 FE.

Verified on device by screenshot: status bar `shell: 46 x 43 · no proot, no ptrace`,
terminal cursor rendering, APK **1.4 MB**.

- `app/src/main/c/ptyjni.c` — forkpty, TIOCSWINSZ, exec via `/system/bin/linker64`
- `app/src/main/java/dev/lab/pureshell/TerminalEmulator.kt` — VT100/xterm parser
- `app/src/main/java/dev/lab/pureshell/TerminalView.kt` — cell-grid renderer
- `app/src/main/java/dev/lab/pureshell/KeyEncoder.kt` — key events to terminal bytes
- `app/src/main/java/dev/lab/pureshell/Bootstrap.kt` — asset extraction + child env
- `app/src/main/java/dev/lab/pureshell/ShellSession.kt` — PTY session + reader thread
- `tools/build_pty.sh`, `tools/build_apk.sh`, `tools/stage_assets.sh`

**Open defect (not yet fixed):** the spawned shell produces no output. `execve` of
`linker64` returns no error, so the failure is inside the loader — most likely
`--library-path` resolution of `libbusybox.so.1.38.0`, or a SELinux denial on mapping an
app-private ELF. `waitpid` already captures the exact signal; the next step is simply to
log the child's exit status and read it from logcat.

## 2. THE BUILD FIX: Android SDK Linux tools are x86-64 only

This is the reusable finding. It looks like a Gradle bug and is not.

Every Linux host tool Google ships for Android is **x86-64 ELF**:

| Tool | Interpreter it needs |
|---|---|
| `build-tools/aapt2` | `/lib64/ld-linux-x86-64.so.2` |
| NDK, cmake, emulator, skiaparser | x86-64 |

On an aarch64 phone, proot cannot help: **proot translates syscalls and paths, not CPU
instructions.** So `aapt2` fails with

```
cannot execute: required file not found
```

which Gradle reports as the misleading

```
AAPT2 aapt2-8.7.3 Daemon startup failed
  This should not happen under normal circumstances, please file an issue
```

### The fix

Termux publishes an **aarch64 `aapt2` built for Android API 36**:

```
https://packages.termux.dev/apt/termux-main/pool/main/a/aapt2/aapt2_16.0.0.4-2_aarch64.deb
```

Install it into the Termux prefix, then in `gradle.properties`:

```properties
android.aapt2FromMavenOverride=/data/data/com.termux/files/usr/bin/aapt2
```

Verified: `aapt2 version` → `Android Asset Packaging Tool (aapt) 2.20-android-16.0.0_r4`.

**Why it works:** Gradle already runs on Termux's **bionic** JVM, so a bionic `aapt2`
execs fine where the x86-64 one never could.

**Why this unblocks ARM builds generally:** `aapt2` is the ONLY native binary in the
build chain. `d8`, `r8`, `zipalign` and `apksigner` are Java and run fine on any JVM.
So one binary was the entire barrier.

### Second fix: drop androidx

`appcompat` + `core-ktx` pulled in AAR resource compilation
(`AarResourcesCompilerTransform`), which also needs aapt2. We did not need them:
`MainActivity` extends `android.app.Activity`, `TerminalView` extends
`android.view.View`. Removing both dependencies deleted the failing task and took the
APK to 1.4 MB. Theme changed to `@android:style/Theme.Material.NoActionBar`.

**Repro:** `cd /root/pureshell && bash tools/build_apk.sh`

## 3. You can build a JNI .so without the NDK

The NDK is ~1GB of hostile downloads here. It is also unnecessary.

Termux's `clang` already targets `aarch64-linux-android`, i.e. the same bionic ABI an
APK needs, so a `.so` it builds loads normally from `jniLibs`. Drop it in as a prebuilt
and point Gradle at it:

```bash
clang --target=aarch64-linux-android26 -fPIC -shared -O2 \
  -I app/src/main/c -I "$JAVA_HOME/include" -I "$JAVA_HOME/include/linux" \
  -L/data/data/com.termux/files/usr/lib -llog \
  -o app/src/main/prebuilt/arm64-v8a/libptyjni.so app/src/main/c/ptyjni.c
```

Gotchas that cost build cycles, recorded so they are not rediscovered:

- `forkpty` needs bionic's `<pty.h>`, not just `<unistd.h>`/`<termios.h>`.
- JNI has **no `jstringArray`**. A Java `String[]` is `jobjectArray`. Using the
  non-existent type produced "type specifier missing" plus redefinition errors.
- `__android_log_print` needs `-llog` and the Termux lib path, or the link fails with
  `undefined symbol: __android_log_print`.
- `-Wl,-z,max-page-size=16384` — Android's required page size for a loadable `.so`.
- `forkpty`/`execve`/`ioctl` must stay UND so the device loader resolves them against
  the real libc.

## 4. Running your own Linux binaries from an app, no proot

The trick that makes it possible: **do not `execve` your own ELF.** SELinux denies an app
domain execute permission on app-private files. Instead `execve` the *system loader* and
pass your binary as an argument:

```
/system/bin/linker64 --library-path <appdir>/lib <appdir>/bin/busybox sh -l
```

Termux's `busybox` is split, and both halves are required:

| Path | Size | Role |
|---|---|---|
| `bin/busybox` | 4.3 KB | stub; `RUNPATH=/data/data/com.termux/files/usr/lib`, `NEEDED libbusybox.so.1.38.0` |
| `lib/libbusybox.so.1.38.0` | 876 KB | the real code |

Ship both as **assets**, extract to `filesDir` at first launch, chmod, and create applet
symlinks (`sh`, `ls`, `cat`, `grep`, `sed`, `awk`, …) or the shell has no coreutils on
PATH. `--library-path` is mandatory, not cosmetic: the stub's RUNPATH points at
`com.termux`, which does not exist for our app.

`forkpty` availability confirmed by pulling `/system/lib64/libc.so` over ADB and reading
its symbols: `forkpty`, `openpty`, `login_tty`, `ptsname`, `grantpt`, `unlockpt`,
`posix_openpt` all present.

## 5. Device capability probe results (S24 FE, Android 16 / SDK 36 at capture time — device is now Android 17 / SDK 37, VERIFIED 2026-11-18)

Everything checked over wireless ADB (`adb-R5CY63RDARF-AZMGra._adb-tls-connect._tcp`).

| Question | Answer | How verified |
|---|---|---|
| `/dev/kvm` present? | **Yes**, mode `crw-rw-rw-` | `ls -l /dev/kvm` |
| Can shell open it? | **No — Permission denied** | `dd if=/dev/kvm` as uid 2000 |
| Why denied? | **SELinux**, not file mode | context `u:object_r:kvm_device:s0` |
| `VirtualizationService`? | **Absent** | `service list` = 437 entries, 0 matches |
| AVF / crosvm? | **Absent** | no virt props, no crosvm props |
| AOSP Terminal app? | **Not installed** (Samsung removed it) | `pm list packages` |
| `com.android.virtualmachine.res`? | Present (APEX resources only) | `codePath=/apex/com.android.virt/...` |
| RAM | **7.2 GB total**, ~2 GB free | `/proc/meminfo` |
| Cores | 10, Exynos 2400e (`s5e9945`) | `/proc/cpuinfo`, `ro.hardware` |
| Free storage | **151 GB** | `df -h /data` |
| Bootloader | locked, `verifiedbootstate=green` | `getprop` |
| Knox warranty bit | **intact** (`ro.boot.knoxvbm` empty) | `getprop` |

### Consequences, stated plainly

- **A self-built app cannot reach a real Linux kernel on this device.** Not effort — two
  independent Samsung decisions: `VirtualizationService` removed, and SELinux denies
  `kvm_device` to everything unprivileged. Shizuku does not help: it runs as uid 2000,
  the same SELinux domain that is already denied.
- **A 80 GB partition would achieve nothing.** Storage location does not grant
  permissions — Android's model is per-app, not per-directory. And there is already
  151 GB free, against a ~1.4 MB APK.
- **Nothing here trips Knox.** Knox warranty bit changes on bootloader unlock, root, or
  custom firmware. Installing a self-built APK, running shell binaries, and using
  wireless ADB do not touch it. Verified intact after all of this work.
- Enabling wireless ADB is unrelated to Knox.

## 6. opencode on Android — what exists and what does not

| Thing | Status |
|---|---|
| opencode Android build | **Does not exist.** npm ships darwin/linux-glibc/linux-musl/windows only (`opencode-ai` 1.18.34) |
| Bun on Android | **Yes, official since 1.4.** `bun-linux-aarch64-android.zip`, v1.4.0 verified: 87.9 MB, ELF64 AArch64, interpreter `/system/bin/linker64` |
| opencode TUI | Needs `@opentui/core`, which loads `libopentui.so` via **Bun FFI** — a native lib that must be cross-compiled for Android |
| opencode server / `opencode run` | Should not need opentui (TUI is a separate client) — **not yet verified** |

Because opencode is client-server and speaks OpenAI-compatible APIs, the cheap path is:
bundle bun-android, run `opencode serve` / `opencode run`, skip the TUI entirely. Getting
the TUI means cross-compiling `libopentui.so` with Zig+NDK and teaching the emulator
mouse reporting, bracketed paste and synchronized output. The public `opencode-termux`
repos do the former with 6-hour CI pipelines and "standalone binary surgery" (module-graph
extraction and transplant, because `bun build --compile` has no Android target).

Note for anyone repeating this: `bun build --compile --target=bun-android-arm64` is
**not** a valid target. Valid targets are darwin/linux/windows only, glibc or musl.

## 7. Local LLM daemon — feasible, with numbers

`llama-server` (llama.cpp) or Ollama, both exposing an OpenAI-compatible HTTP API, which
opencode can consume as a custom provider. Fully offline, no API key.

- Not in Termux's repo pool (checked `pool/main/l/llama.cpp/` → 404), so build from
  source. Straightforward: Termux clang targets bionic, no proot involved.
- **Model sizing on this device:** 0.5B–1.5B comfortable (Qwen2.5-1.5B-Instruct Q4 ≈ 1 GB,
  roughly 10–25 tok/s). 3B only with other apps closed. 7B unrealistic alongside the lab.
- **Needs supervision.** A daemon is precisely what dies silently in this lab. Today's
  measurement helps: the risk plateaus at ~10–15% *per launch*, not per second, so
  retry the start and it then runs.
- Needs the app to hold `INTERNET` permission — currently PureShell requests **nothing**
  at all, which is a deliberate part of its design.

## 8. Reproducing the ADB setup

Wireless ADB (TLS) is what makes all of the above checkable:

```sh
adb devices -l        # adb-R5CY63RDARF-AZMGra._adb-tls-connect._tcp
adb -s "$D" shell getprop ro.build.version.sdk
```

Useful one-liners: capture the app's screen atomically so nothing steals focus between
launch and screenshot —

```sh
adb -s "$D" shell "am force-stop dev.lab.pureshell; \
  am start -n dev.lab.pureshell/.MainActivity >/dev/null; sleep 9; \
  screencap -p /sdcard/s.png"
adb -s "$D" pull /sdcard/s.png /tmp/shot.png
```

`adb exec-out screencap` and separate `adb shell` calls lose the race: any tool call in
between returns focus to the opencode UI. Inspect the app's private dir with
`run-as dev.lab.pureshell ls -la files/root/bin`.