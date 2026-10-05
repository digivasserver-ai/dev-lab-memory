# Reinit — rebuild this lab from nothing

Written 2026-10-04 so a wiped phone, a recreated proot, or a fresh session can reach the
same working state without rediscovering anything the hard way. Every path here was
verified on this device.

## What this lab is

An openSUSE Tumbleweed **proot** on Android (Termux), holding a dev environment with a
memory layer mirrored to GitHub and GitLab. It drives the phone over wireless adb, runs
Shizuku for shell-uid app automation, and builds JVM/Android artefacts from a **local
Maven repository** so builds work without depending on upstream.

**Two devices are on ADB here, and telling them apart is a standing hazard.** The
**main device** is the SM-S721B (`product:r12s`, serial R5CY63RDARF) — it hosts the
proot and is the default target for every tool. The **AI PONT TV** (`product:DVB99OB`,
serial G99GLO0CHOD00138042, fixed `192.168.1.12:5555`) is a secondary lab device for
sideload/display testing. See invariants 11–14; in short, never pick a target by bare
serial or by "any device present".

## 0. Preconditions on the phone

| need | how it was satisfied |
|---|---|
| Termux + Termux:Boot | installed |
| Wireless debugging | Settings → Developer options; the port changes every time it is toggled, so read it from the top of that screen |
| adb over Tailscale (preferred) | `adb connect <tailscale-ip>:<port>` — survives LAN changes; `100.76.192.70:36503` worked |
| Shizuku | started by `/root/shizuku_up.sh`, **not** the app's one-shot script |
| rish | `/data/data/com.termux/files/usr/bin/rish`, `RISH_APPLICATION_ID=com.termux`, dex mode `400` |

Keep at most one adb transport *per device*. Two entries for the same phone make
every `adb shell` fail with `more than one device/emulator`. Note that the lab also
has a second, unrelated device on ADB (AI PONT TV, `product:DVB99OB`) which is
legitimate and stays connected — so transport count alone is not a health signal.
Use `/root/adb_main.sh` (phone, `product:r12s`) and `/root/adb_tv.sh` (TV).

## 1. JVM toolchain

Lives in **Termux home**, never the proot's `/root`:

```
/data/data/com.termux/files/home/toolchain/
  kotlinc/              2.4.20
  gradle-8.14.5/        default Gradle
  gradle-9.8.0/         kept, unusable with the Kotlin plugin
  apache-maven-3.10.0/
  android-platforms/android.jar   from platform-36-ext19_r01.zip
  dl/                  archives + published checksums + fetch.log
```

Rebuild:

```sh
/root/fetch_toolchain.sh      # kotlinc, maven, gradle 9.8.0 - checksum gated
/root/fetch_gradle.sh 8.14.5  # checksum gated
```

The JDK is **not** installed in the proot — Termux's `openjdk-17` is used, reachable from
the proot. That is deliberate: it makes the toolchain immune to `zypper` activity.
Environment: `source /root/tc_env.sh`.

## 2. Local Maven repository

```
/data/data/com.termux/files/home/m2repo   79 MB, 160 jars, 317 poms
                                           + inventory.sha256 over every jar
```

Seed and verify:

```sh
. /root/tc_env.sh
cd /root/m2seed
mvn -B -s settings-seed.xml dependency:go-offline      # pins in pom.xml
mvn -B -s settings-seed.xml dependency:get -Dartifact=org.jetbrains.kotlin:kotlin-gradle-plugin:2.4.20
cd /data/data/com.termux/files/home/m2repo
find . -name '*.jar' -not -name '*sources*' -not -name '*javadoc*' | sort | xargs sha256sum > inventory.sha256
```

Offline use: `settings-offline.xml` mirrors central to `file://…/m2repo` and sets
`<offline>true</offline>`.

Full write-up and the proven checks: **wiki/LOCAL-MAVEN-REPO.md**.

## 3. Android APK builds without Gradle

Required Termux packages — **the user must install these**, `pkg` refuses to run as root
from the proot:

```
pkg install aapt2 d8 apksigner openjdk-21
```

They are native aarch64 builds, which is why the Gradle route is unnecessary.

```sh
/root/build_apk.sh /root/apksrc
```

Pipeline: `kotlinc -jvm-target 17` → `d8 --release --min-api 26` → `aapt2 link` (with
`-I …/android.jar`) → inject dex → `apksigner`. It generates its own debug keystore and
verifies the signature afterwards.

App sources: `/root/apksrc/` (`MainActivity.kt`, `LabState.kt`, `AndroidManifest.xml`).

## 4. Lab services

| script | purpose |
|---|---|
| `/root/adb_main.sh` | resolve + run adb against the SM-S721B (main device). Handles the rotating port and the mDNS transport name. Also `--target` to print the transport |
| `/root/adb_tv.sh` | run adb against the AI PONT TV, a secondary lab device (sideload/display testing) |
| `/root/adb_env.sh` | sets `$ADB` (main) and `$ADB_TV`; sourced by `.bashrc` and `.config/profile.d/adb.sh` |
| `/root/shizuku_up.sh` | start Shizuku over adb **and hold the session** |
| `/root/endpoint_sync.py` | HTTP receiver on `:8399` for the phone's adb-endpoint webhook |
| `/root/autoconnect.sh` | 60s watcher: new endpoint → `adb connect` → `shizuku_up.sh` |
| `/root/hc_ping.sh` | real-state heartbeat to healthchecks.io. Its adb check is `adb_main.sh --target`, so the TV alone cannot make a missing phone look healthy |
| `/root/hc_loop.sh` | runs the heartbeat every 300s |
| `/root/map_storage_loop.sh` | the 30-minute scan + push to both mirrors |
| `/root/android_ctl.sh` | drive the phone from the shell (`info`, `shot`, `tap`, `notif`, …) |
| `/root/shell_caps.sh` | read-only audit of what uid 2000 can do |
| `/root/net_probe.sh` | which network destinations actually answer |
| `/root/lab_backup.sh` | verified backup with an emitted restore script |
| `/root/bg.sh` | run a long job detached, with `__BG_DONE__` markers |

Boot: `~/.termux/boot/00-wakelock` (Termux home, not the proot) and `10-devlab`, which
backgrounds `proot-distro login tumbleweed -- /root/boot_tasks.sh`.

## 5. Invariants — do not rediscover these

1. **A notification cannot be an interactive terminal.** Notifications have no input
   surface. Only output (`termux-notification`) and buttons (Termux:Tasker).
2. **Maven's default `repo1.maven.org` is unreachable here.** Every config must mirror
   central to `repo.maven.apache.org`, or to `file://…/m2repo` when offline.
3. **The Kotlin Gradle plugin 2.4.20 does not work** on Gradle 8.14.5 or 9.8.0 —
   `NoSuchMethodError … getIsolatedProjects()` at `ProjectIsolationStartParameterAccessorG76`
   (G76 = the Gradle 7.6 accessor). Resolution succeeds, execution fails. Untested
   workaround: Gradle 7.6. Bypass with `build_apk.sh`.
4. **adb's shell stream is lossy and variables go empty.** Verify every captured string
   device-side and retry. A classpath built from an empty variable fails as
   `NoClassDefFoundError`, not as a missing file.
5. **File existence is not file completion.** Always resume (`curl -C -`) and gate on
   checksums. An early version of `fetch_toolchain.sh` skipped the resume because a
   partial file existed, then failed verification.
6. **XML comments cannot contain `--`.** The first `settings-offline.xml` was unparseable
   because a comment contained the word "offline" written with two leading dashes.
7. **`signal 36` (RT signal 2) kills child processes system-wide** — git helpers, `tar`,
   RPM scriptlets, background scripts. It is not "the freeze being rude". Run long work
   detached with a log, and treat an empty log as *killed*, never as *no output*.
8. **Tumbleweed is a rolling release.** Two identical audits on different days can differ
   because the packages changed underneath.
9. **Greenify** (`com.oasisfeng.greenify`) is enabled on the phone and kills background
   apps. Exclude any target an automation PoC depends on.
10. The proot's `/root` is inside the container rootfs and **dies on reinstall**. Anything
    worth keeping goes in Termux home.
11. **Re-linking wireless debugging leaves TWO adb transports, and every unpinned `adb`
    call then dies.** After a toggle/relink the old `adb-<serial>._adb-tls-connect._tcp`
    mDNS entry stays listed next to the fresh `IP:port`, so bare `adb shell` returns
    `adb: more than one device/emulator` — silently, if the output is piped. Fix:
    `adb disconnect adb-<serial>._adb-tls-connect._tcp`. Longer scripts should pin
    `adb -s "$endpoint"` from `/root/adb_endpoint.txt` rather than trust transport count.
    The relink **also kills the Shizuku hold session** (it lived on the old transport), so
    a relink means: disconnect stale transport → `shizuku_up.sh` → verify with a real
    `rish -c id`, never with `ps` (invariant 4 and the `service` caveat both apply).
12. **The wireless-debugging port ROTATES, and the serial does not resolve.** The same
    re-link that leaves two transports also hands out a new `IP:port` each time — observed
    `38593 → 44207 → 38459` within one session — so any pinned address from an earlier
    session is dead, and `/root/adb_endpoint.txt` goes stale with it. And
    `adb -s R5CY63RDARF` fails outright (`device not found`), because the phone is exposed
    under its **mDNS transport name**, not `ro.serialno`. So neither a remembered address
    nor the serial works. Pin by **product string** instead: `product:r12s` = SM-S721B
    (main), `product:DVB99OB` = AI PONT TV (secondary). `/root/adb_main.sh` does this —
    connected transport, then mDNS, then the posted endpoint — and is the default `$ADB`.
13. **With a second device on ADB, "any device" and "the serial" are both unsafe ways to
    pick a target.** This caused the 2026-10-05 mix-up: `$ADB` was set to the TV
    (`192.168.1.12:5555`), and because `android_ctl.sh` / `playbook_run.sh` read
    `${ADB:-adb}`, the entire toolchain silently drove the wrong device while the profile
    docs described the TV as "the device". Two rules: health checks must verify the main
    device explicitly (`/root/adb_main.sh --target`, **not** bare `adb get-state`, which
    passes on any device including the TV), and any second device needs its own named
    target (`/root/adb_tv.sh` here) that is never the default.
14. **The proot cannot run `tailscaled`.** Tailscale is carried by the phone's Termux
    (`tun0` = 100.76.192.70/32) and the proot merely uses that address. Starting
    tailscaled inside the proot fails at `tstun.New("tailscale0")` with permission denied,
    and `modprobe tun` reports the module is missing for kernel 6.17.0-PRoot-Distro —
    there is no TUN device to create. So `tailscale up` has to be done in a real Termux
    session. Verified reachable from the proot anyway: `http://100.76.192.70:8399/` → 200.

## 6. Order of operations after a full wipe

1. Termux: open once, install `aapt2 d8 apksigner openjdk-21`, run `termux-change-repo`.
2. `proot-distro install tumbleweed`; copy this repo and `/root/*.sh` across.
3. `source /root/tc_env.sh`, then `/root/fetch_toolchain.sh` and `/root/fetch_gradle.sh 8.14.5`.
4. Extract `android.jar` from `platform-36-ext19_r01.zip` — note the directory is
   `android-36-ext19/`, not `android-36/`.
5. Seed the local repo (§2), then confirm offline resolution works.
6. Wireless debugging on → `adb connect` → `/root/shizuku_up.sh`.
7. `sh /root/savepoint.sh` to tag and push both mirrors.