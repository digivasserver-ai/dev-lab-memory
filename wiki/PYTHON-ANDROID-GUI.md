# Python on Android — GUI routes and packaging

**Status: RECORDED 2026-10-09 — second-hand research, NOT verified in this lab.**
Source: user-supplied web research summary ("Found 20 web pages", 2026-10-09) covering
Kivy, BeeWare/Toga, Buildozer, Briefcase and PySide-on-Android. Nothing below has been
executed in the dev-lab proot or on the S24 FE. Treat every line as a claim to test before
relying on it (the never-bluff rule: RECORDED != VERIFIED).

## The two main routes

| route | rendering | best for | packaging |
|---|---|---|---|
| **Kivy (+ KivyMD)** | OpenGL ES 2, custom-drawn | games, custom design language, full visual control; does **not** look like a stock Android app | Buildozer |
| **BeeWare / Toga** | wraps real Android widgets (native buttons, inputs) | business apps/utilities where a native feel matters | Briefcase |

Details as recorded:

- **Kivy**: mature, graphics-heavy-friendly; trade-off is non-native look.
- **KivyMD**: Material widget collection for Kivy — the practical "template" source.
  A working-template resource named in the research: the "KivyMD UI Examples" app on
  Google Play (copyable UI code, not verified here).
- **Toga**: maps Python widgets to Android's native widgets; component set still small
  (Button, Table, Tree, WebView). Ships official Python-for-Android binaries, so
  deployment is smoother than it used to be.
- **PySide (Qt)**: desktop-strong, but on Android you hand-cross-compile the wheels and
  QML has a steeper curve. Not a first recommendation for Android-first work.

## Packaging

- **Buildozer (Kivy)**: `buildozer init` → edit the `.spec` (requirements such as
  `python3,kivy,kivymd`) → `buildozer -v android debug`. First build ~20–60 min.
  Official advice is Linux/WSL2; Termux success reports exist but are environment-fragile.
- **Briefcase (BeeWare)**: `briefcase new` → `briefcase build android` →
  `briefcase package android`. Handles SDK/NDK bootstrap itself — the lower-friction path.

## Where this runs in *this* lab

Termux is already an inventoried app of the lab (see `wiki/android/APP-REGISTRY.md`,
LAB-A01). Relevant local facts, VERIFIED 2026-10-09 unless noted:

- The proot is **openSUSE Tumbleweed, not Termux** — GUI/packaging experiments for
  Android happen either (a) on the phone in Termux, or (b) in the proot with the ARM
  toolchain (`/root/arm-build-env.sh`).
- **S24 256 GB storage partition** (VERIFIED 2026-10-09 via `android_ctl.sh info`):
  userdata sits on `/dev/block/dm-63` — 224G total, 93G used, 131G free (42%), mounted at
  `/data/user/0`. That is the ~224G usable of the 256GB model after system overhead; it is
  the partition any on-device Python/packaging work has to live inside.
- `python3` in the proot is a uv CPython 3.10 shim (`/root/bin/python3`), not a system
  python (`AGENTS.md` toolchain quirks).
- JDKs present: system OpenJDK 17.0.20; Termux toolchain java-21 is what
  `arm-build-env.sh` points `JAVA_HOME` at.
- Android SDK platforms available: Termux SDK `android-35`, `android-36`; `/root/android-sdk`
  has `android-36` (build-tools 34.0.0/36.0.0). `platforms;android-37` is **not** served to
  the lab's sdkmanager (rejected while probing 2026-10-09; see `/root/digivas-connect/BRAND.md`).
- AGP in current use for the CloudStream fork: 9.1.1, Gradle wrapper 9.4.1
  (running via `./gradlew`, `GRADLE_OPTS=-Dorg.gradle.daemon=false`).
- Kivy's SDL2 dependency means `python main.py` inside Termux will not open a window —
  develop on a desktop, then Buildozer-package for the device. (RECORDED, untested here.)

## Open question for the lab (unverified)

None of Buildozer/Briefcase/Kivy/Toga has been exercised here. If a Python-GUI route is
ever wanted on the S24 FE, the first honest step is a probe, not a build: run
`briefcase --version` (or `pip show briefcase`) in Termux on the device and record the
result here before claiming any of the above works.

## Related

- `wiki/android/APP-REGISTRY.md` — Termux + add-ons inventory (LAB-A01)
- `../AGENTS.md` host notes — toolchain quirks (uv python shim, ARM build env, Gradle flags)
- `/root/digivas-connect/BRAND.md` — the Kotlin/Gradle route actually used in this lab
  (CloudStream fork build evidence)
