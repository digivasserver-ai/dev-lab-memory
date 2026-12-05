# IntelliJ IDEA on the aarch64 proot

Built 2026-12-05. Question answered: **"IntelliJ IDEA - can we install it here?"**
→ **Yes.** Installed and rendering its Welcome screen on a VNC-served X display
(TigerVNC `Xvnc`, Xvfb fallback) inside this proot, on the system OpenJDK 21. It does
**not** start on its own bundled JBR 21 here (see the DEFECT below), and the launcher
now defaults to the system JDK so it works without any environment fiddling. The
screen is reachable from a VNC viewer on the phone or through an SSH tunnel.

## Verdict (evidence-tagged)

- **VERIFIED** — IntelliJ IDEA 2025.3 (`IU-253.28294.334`, unified distribution, free tier)
  installs from JetBrains' official `linuxARM64` tarball and renders a real GUI
  (`Welcome to IntelliJ IDEA (ROOT)`) on the `:99` display in this proot.
  Evidence: `/root/artifacts/intellij/welcome.png`, `final-launch.png` (OCR reads the
  Welcome screen), and `RFB 003.008` on `127.0.0.1:5900`.
- **VERIFIED** — the bundled JBR 21.0.8 **cannot** initialise the GTK LaF in this proot:
  `java.lang.InternalError: Unable to load native GTK libraries`.
  Reproduced outside IntelliJ with a 20-line Swing test (`/tmp/opencode/gtk-test/GtkLafTest.java`),
  so it is a JBR/proot issue, not an IntelliJ issue.
- **VERIFIED** — the same GTK LaF works on the system JDKs: openSUSE **JDK 17.0.21.1**
  and **JDK 21.0.13.1** both print `GTK3 library loaded.` / `GTK_LAF_OK` on the same
  `DISPLAY=:99`. GTK itself is healthy (`gtk_init_check() == 1` from C).
- **VERIFIED** — IDEA 2025.3 runs on the system OpenJDK 21 via `IDEA_JDK`:
  the Welcome screen renders, process RSS ≈ 475 MB, no fatal errors.
- **DEFECT (cosmetic, open)** — the IDE shows two advisory banners: "launched with a
  script launcher (`bin/idea.sh`) … consider switching to the native launcher" and
  "consider switching to the bundled Java runtime". Both are ignored deliberately:
  the bundled runtime is exactly what does not work here.
- **DEFECT (root cause not fixed, worked around)** — JBR 21's GTK binding reports
  `Failed to load GTK library.` even though the loader maps `libgtk-3.so.0` and runs
  its ELF init, and even when `libgtk-3.so.0` is pre-loaded globally with `LD_PRELOAD`.
  Root cause not identified; the OpenJDK-21 route is the fix in practice.

## Install

| item | value |
|---|---|
| build | IntelliJ IDEA 2025.3, `IU-253.28294.334` (unified, free tier) |
| URL | `https://download.jetbrains.com/idea/idea-2025.3-aarch64.tar.gz` |
| size | 1,511,136,846 bytes |
| SHA-256 | `07c83a9d219fa8945b6accb7f3284658553e5c812053a97621b8f84bc031e57c` (verified, `OK`) |
| install path | `/root/idea` (archive top dir `idea-IU-253.28294.334/`) |
| installed size | 4.1 GB |
| tarball | `/tmp/opencode/intellij/idea-2025.3-aarch64.tar.gz` (safe to delete: +1.4 GB) |

Steps used (reproducible):

```bash
# 1. download + verify
curl -L -o /tmp/opencode/intellij/idea-2025.3-aarch64.tar.gz \
  https://download.jetbrains.com/idea/idea-2025.3-aarch64.tar.gz
sha256sum /tmp/opencode/intellij/idea-2025.3-aarch64.tar.gz   # must equal the hash above

# 2. extract (fail-closed on an unexpected top dir)
mkdir -p /root/idea
tar -xzf /tmp/opencode/intellij/idea-2025.3-aarch64.tar.gz -C /root/idea --strip-components=1
```

The bundle's own runtime is JBR 21.0.8 aarch64 and does run
(`openjdk version "21.0.8" … JBR-21.0.8+9-1163.69-jcef`) — it is only its GTK
look-and-feel that fails here.

## Launch

```bash
/root/bin/idea            # wrapper: starts/reuses the display, sets IDEA_JDK, caps heap
/root/bin/idea --status   # display / X server / IDE + RSS / VNC endpoint
/root/bin/idea --stop     # stop the IDE and the X server on that display
```

- **The display is served over VNC, not a blind Xvfb** (second pass, 2026-12-05): a
  headless Xvfb screen cannot be looked at, so the wrapper prefers TigerVNC's `Xvnc`
  — display + VNC in one process — on `:99` (1280x900x24), serving `127.0.0.1:5900`
  with `-localhost -SecurityTypes VncAuth`. It generates `~/.secrets/idea-vnc.pass` on
  first run (mode 600) and prints the password once. Xvfb remains the fallback when
  tigervnc is absent. **x11vnc 0.9.17 does not work here** (see the DEFECT below).
- **Viewing it — VERIFIED both ways**:
  - *on the phone*: any VNC viewer app. The proot shares the phone's loopback, so
    `127.0.0.1:5900` reaches the container directly — proved from the Android shell:
    `adb shell 'nc -w 3 127.0.0.1 5900'` → `RFB 003.008`. No viewer app is installed on
    this phone; bVNC/AVnc from F-Droid is the obvious pick.
  - *from a computer*: `ssh -N -L 5900:127.0.0.1:5900 -p 2222 root@<phone>`, then point
    the viewer at `localhost:5900`. sshd on 2222 answers `SSH-2.0-OpenSSH_10.6`
    (VERIFIED). Tailscale IP re-read 2026-12-05 = `100.68.120.2` (the recorded
    `100.76.192.70` is stale — [V] fact).
- Runtime: wrapper exports `IDEA_JDK=/usr/lib64/jvm/java-21-openjdk-21` unless you set
  `IDEA_JDK` yourself. This is the line that makes it work — see the DEFECT above.
- Heap: `-Xmx1024m -XX:ReservedCodeCacheSize=256m -XX:MaxMetaspaceSize=512m` in
  `/root/idea/bin/idea64.vmoptions` (backup: `idea64.vmoptions.bak-20261205-intellij`).
  Defaults (2048m heap) are too big for this phone, which shares RAM with the whole lab.
- Screenshots: `DISPLAY=:99 import -screen -window root shot.png`.
  **Use `-screen`** — plain `import -window root` captures only the root window and
  comes out black because every IDE window is a child window.
- `xdotool` can click the UI (`xdotool mousemove X Y click 1`); coordinates are screen
  pixels, matching the 1280x900 screenshot 1:1.

## The GTK defect in detail

Symptom on first run with the bundled JBR:

```
**Start Failed**
Internal error
java.lang.InternalError: Unable to load native GTK libraries
    at java.desktop/com.sun.java.swing.plaf.gtk.GTKLookAndFeel.initialize(GTKLookAndFeel.java:1434)
    at com.intellij.ide.ui.laf.LookAndFeelThemeAdapterKt.createBaseLaF(LookAndFeelThemeAdapter.kt:313)
```

What was ruled out, in order (each is a command that can be re-run):

1. **Missing GTK** — no. `libgtk-3.so.0` is present (`3.24.52+git59…`), all deps resolve,
   and a C probe `dlopen`s it and calls `gtk_init_check()` → **1** (`DISPLAY WORKS`).
2. **Missing GTK2** — irrelevant; pinning `-Djdk.gtk.version=2/3` changes nothing.
3. **Bad display** — no; system JDK 17 and 21 both succeed on the same `:99`.
4. **The JNI library not exporting GTK symbols** — no; `libawt_xawt.so` exports the 20
   `GTKEngine` JNI entry points plus `getGdkScale` / `check_gtk`.
5. **`dlopen` never reaching GTK** — no; `LD_DEBUG=files` shows `libgtk-3.so.0`
   getting a link map and its ELF init running (`calling init: /lib64/libgtk-3.so.0`),
   and `LD_PRELOAD=/lib64/libgtk-3.so.0` does not change the outcome.
6. **Verbose switch** — `-Djdk.gtk.verbose=true` is decisive and cheap:
   - JBR 21 → `Looking for GTK3 library...` / `Failed to load GTK library.`
   - JDK 17/21 → `Looking for GTK3 library...` / `GTK3 library loaded.`

So JBR's `GTKEngine.loadGTK()` rejects the library *after* it is mapped. The failure
is inside JBR's GTK binding in this proot; it is not a packaging or dependency error
we can fix by installing a package.

**Workaround (adopted):** run IDEA on the system OpenJDK 21 (`IDEA_JDK`), where the
GTK LaF initialises normally. IntelliJ 2025.3 requires Java 21, and 21.0.13.1 is in
the OSS repo (`zypper install java-21-openjdk`, installed 2026-12-05).

## Resource envelope (measured 2026-12-05)

- Welcome screen, idle: RSS ≈ 475 MB at first paint, **~830 MB once fully loaded**
  (`/root/bin/idea --status` reads it live; the 2026-12-05 second-pass instance held
  830 MB after the Welcome screen finished).
- Host at the same moment: 7,224 MB total RAM, ~1.5 GB available, 4.5 GB in zram swap.
- Disk after install: 24 GB free of 225 GB (90% used) — deleting the tarball returns 1.4 GB.
- This is a *usable* IDE, not a fast one: cold start (no X server, no `DISPLAY`, no
  `IDEA_JDK`) → Welcome window at **27–33 s**; with the display already up it was ~12 s.
  The JVM is capped at 1 GB heap on purpose.
- **JCEF is unavailable on the system JDK** (VERIFIED from the log): the embedded
  Chromium's natives (`libcef.so`, `libjcef.so`, `cef_server`) ship with the bundled
  runtime, so the IDE logs `Can't find cef_server binary … (Use JBR bundled with the
  IDE)` and Markdown preview / other web views stay disabled. Editor, builds, debugger
  and terminal are unaffected. This is the price of the GTK workaround; the reverse
  trade (JBR → JCEF works, GTK LaF does not) is the defect above.

## Files

| path | what |
|---|---|
| `/root/idea/` | installation (`bin/idea.sh`, `bin/idea64.vmoptions`, `jbr/`) |
| `/root/bin/idea` | launcher wrapper (Xvnc/Xvfb display, `IDEA_JDK` default, `--status`, `--stop`, `trap '' 36`) |
| `/root/.secrets/idea-vnc.pass` | VNC password (mode 600, generated on first run) |
| `/root/idea/bin/idea64.vmoptions` | tuned heap; backup `.bak-20261205-intellij` |
| `/root/artifacts/intellij/` | screenshots: `first-launch.png` (GTK error), `welcome.png` (working) |
| `/tmp/opencode/gtk-test/` | GTK LaF reproduction (`GtkLafTest.java`, `dlprobe.c`, `dlspy.c`, logs) |
| `/tmp/opencode/intellij/` | tarball + launch logs (`run1.log` … `run3.log`) |

Evidence files (screenshots) stay in `/root/artifacts/` and are **not** committed —
`check_evidence.sh` would block them anyway.

## Published as a GitHub project (2026-12-05)

- **https://github.com/digivasserver-ai/intellij-on-proot** — PUBLIC, MIT, default branch `main`.
- Commits `e642f8f` (initial), `99444d8` (display liveness), `c7f51c6` (VNC display +
  `--status`/`--stop`); 8 files; the three scripts keep mode `100755`. Remote tree read
  back equals local (`67377e5` at `c7f51c6`).
- Contents: `README.md` (verdict, the ruled-out table, verbatim measured output),
  `bin/idea`, `scripts/install.sh` (SHA-256-pinned download), `scripts/gtk-laf-check/`
  (Swing reproducer + multi-JVM runner), `docs/gtk-laf-failure.md`.
- Verified after push by reading the remote ref, not the contents API:
  `git rev-parse HEAD^{tree}` == `origin/main^{tree}` = `0919f9c6`, every file readable
  from `origin/main`, `raw.githubusercontent.com/.../README.md` → HTTP 200,
  repo page → HTTP 200.
- No binaries, screenshots, credentials, IPs or lab-internal paths are published.

**Two defects the published scripts had, caught by running them before the push**
(recorded because "verify by executing, never by parsing" is the reusable part):

1. `scripts/install.sh` **aborted silently right after the SHA check** — `set -o pipefail`
   plus `tar -tzf "$TARBALL" | head -1` makes `head` close the pipe, tar dies of SIGPIPE
   (141), and `set -e` kills the script. It had already printed `… OK`, so it looked like
   a success while nothing was extracted. Fixed by scoping `set +o pipefail` around that
   one probe. Re-tested: full run `rc=0`, 4.1 GB extracted.
2. `scripts/gtk-laf-check/run.sh` compiled with JBR's `javac` 21 (class file 65) and then
   **failed on JDK 17** (`UnsupportedClassVersionError`, max 61). Fixed with
   `--release 17` and a plain-compile fallback. Re-tested: JBR → `GTK_LAF_FAIL`,
   OpenJDK 21 → `GTK_LAF_OK`, OpenJDK 17 → `GTK_LAF_OK`.
3. **The launcher tested the X socket's existence, not the display's liveness.** After the
   OpenCode server restart the old `Xvfb :99` died but left `/tmp/.X11-unix/X99` behind,
   so `bin/idea` reused a dead display and the JVM crashed with
   `ExceptionInInitializerError` at `sun.awt.X11.XToolkit.<clinit>`. This is the lab's own
   F-039 rule ("a stale pidfile is not a process") applied to X: **a socket file is not a
   server**. Fixed with a real probe (`xdotool getdisplaygeometry` → `xset q` →
   `xdpyinfo` → `python3` AF_UNIX connect), a stale-socket `rm`, and a wait loop that
   requires an *answer*, not a file. Re-verified cold (no `DISPLAY`, no `IDEA_JDK`, no
   Xvfb): Xvfb started, JDK 21 auto-selected, Welcome window at 39 s, RSS 166 MB.
4. **`--stop` ignored which display it was pointed at.** Found by unit-testing the
   launcher against a fake `IDEA_HOME` on `:97`: `IDEA_DISPLAY=:97 bin/idea --stop`
   killed the IDE serving `:99`, because the pid match only checked the installation
   path. Fixed by also reading `DISPLAY` from `/proc/<pid>/environ` and requiring a
   match; re-tested (the `:97` stop then left `:99` alone). Same class as the socket
   bug — a process attribute was assumed instead of read.

**And a wrong turn worth recording:** x11vnc 0.9.17 is installed and looks like the
obvious bridge, but it does not serve a usable connection here — it accepts TCP and then
fails a `webSocketsHandshake` (`unknown connection error`), exits when the HTTP path is
disabled, and one instance sat in `ptrace_stop`. TigerVNC's `Xvnc` worked on the first
try (`RFB 003.008`, clean disconnect). Use `Xvnc`, not `x11vnc`.

Also learned: openSUSE's `java-21-openjdk` is **JRE-only** (no `javac`); the devel package
is `java-21-openjdk-devel`. The runner therefore compiles once with any `javac` it finds
and only *runs* the probe on each JVM.

## Verify it still works

```bash
/root/bin/idea --status                            # display, X server, IDE + RSS, VNC
DISPLAY=:99 import -screen -window root /tmp/i.png && tesseract /tmp/i.png - | head -5
python3 -c 'import socket;s=socket.socket();s.settimeout(4);s.connect(("127.0.0.1",5900));print(s.recv(12))'
```

Expected OCR: `Welcome to IntelliJ IDEA`, `Create a new project to start from scratch.`
Expected VNC: `b'RFB 003.008\n'`. A dead display and a missing IDE are *different*
failures — `--status` reports them separately, so never infer one from the other.
