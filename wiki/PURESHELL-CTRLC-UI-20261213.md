# PureShell Ctrl-C patch + personal UI (2026-12-13)

## Ctrl-C bug (root cause, VERIFIED in source)
`shell.c` sets `signal(SIGINT, SIG_IGN)` in the shell; `launch_process()` child
never reset it before `execvp()`. Ignored dispositions survive exec, so every
external command inherited SIGINT-ignore and could not be interrupted via the
PTY line discipline — regardless of delivery route.

Fix (`d280677`): child resets `SIGINT`/`SIGQUIT` to `SIG_DFL` before exec;
`KeyEncoder.encodeCtrlLetter()` shared by hardware chords and soft-keyboard
Ctrl latch; on-screen **Ctrl** latch + **Ctrl-C** buttons in `MainActivity`
(soft keyboards otherwise cannot send Ctrl-C at all).

Device test (VERIFIED): typed `sleep 30` via real input path → child sleep
PID present under shell PID; tapped CTRL-C → child gone, shell+app alive.
Rotation resize VERIFIED via size callback (`43×43 → 18×65` status change).
Ctrl-D and UTF-8 wide chars remain untested.

Measurements after patch: `shell.c` 201 lines / 4,841 bytes;
`assets/bin/sh` 10,256 bytes (gitignored prebuilt, rebuilt from tracked
source; present in APK). rc3 tag still points at pre-patch state.

## Personal UI from downloaded references (VERIFIED render)
Reference images (dark terminal app, green cat mascot — AI-generated mockups,
sample data only) filed at `pureshell/docs/assets/ui-reference/`
(SHA-256 recorded in commit) and `/root/artifacts/pureshell-ui-ref/`.

`DashboardActivity` rebuilt to the reference language, mapped to real
features only — lab GitHub/Memory sync cards removed from the home face
(backend SyncService/API unchanged):
- Terminal home: header, green-dot API status, pill command bar,
  Quick access (Terminal/Snippets/Connections/Settings), personal task
  cards (`df -h`, `id`, `pwd`, `ls`) opening terminal with preset command
  (`preset_command` intent extra handled in `MainActivity`).
- Snippets: saved personal commands (df, meminfo, ps, ip addr, uname),
  tap ▶ opens terminal running it.
- Connections: real API 127.0.0.1:8795 / ADB endpoint / Shizuku / savepoint.
- Bubbly pass: 22dp card radii, pill buttons, floating rounded bottom nav
  lifted 30dp clear of the gesture-nav zone (taps there were stolen as
  swipe-up-to-home — found on device).

Verified on device via uiautomator dumps: home renders as designed;
Snippets tab switch works. Connections-tab *tap* test INCONCLUSIVE
(tap automation routed by power-save pauses/gesture to other apps);
same `showTab()` mechanism as Snippets.

Commits: ctrlc patch `d280677`, UI `207ac20` (pureshell main, pushed).
APK refreshed at `/root/artifacts/pureshell/app-debug.apk`.

## Still gated
Patent: no public launch post until counsel answers the SA disclosure
question on the hashed `0bbca94` snapshot (`PATENT-COUNSEL-PACKET-20261213.md`).
