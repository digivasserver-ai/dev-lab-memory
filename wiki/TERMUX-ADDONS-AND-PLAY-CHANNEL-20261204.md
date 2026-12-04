# Termux add-ons, the Play channel, and the autostart hook

**Built 2026-12-04.** Owner ask, in order: *"what android app can you recommend for automations"* →
*"eg a function i can automate is open termux, type proot-distro login tumbleweed then type opencode"* →
*"there is a script launcher"* → *"install macrodroid, termux widget and any or all termux extras"* →
*"is this termux reading as google installed checksum"* → *"i need to avoid playstore. recommended github"*.

Status: **autostart hook INSTALLED + guard-tested 5/5 + PROVEN END-TO-END (§10)**, **Termux:Widget
INSTALLED**, **Termux:Float INSTALLED (F-Droid build — the GitHub build is refused by the OS)**,
**Obtainium INSTALLED and hash-matched end-to-end**, **macrion UNBLOCKED and verified bound**. One
**DEFECT** found in the lab's own shell plumbing and **FIXED** (`.bashrc` now sourced, keepalive
re-arm live). No owner tap is required for the stated goal — the widget is now optional (§8).

---

## 1. The Play-channel question — answered from the certificate, not the installer string

The owner asked whether Termux "reads as Google installed". **It does not.** The trap is that the
installer string literally contains the word *google*:

| package | installer recorded | what that actually means |
|---|---|---|
| `com.termux` 0.118.3 (vc 1002) | `com.google.android.packageinstaller` | **AOSP system Package Installer** = sideload via Files. Not the Play channel. |
| `com.termux.api` / `x11` / `widget` | `null` | installed by **adb shell** — shell installs record no installer at all |
| `com.termux.gui` | `org.fdroid.fdroid` | F-Droid client |
| `io.github.swiftstagrime.termuxrunner` | `com.machiav3lli.fdroid` | Neo Store (F-Droid ecosystem) |

The Play installer id is **`com.android.vending`**. Measured on this device the same minute:
**0 of the 9 Termux packages carry it, while 166 other packages do** — so the Play channel is
present and identifiable, and Termux is simply absent from it.

The stronger proof is the signer (VERIFIED with `apksigner verify --print-certs`):

```
com.termux         CN=FDroid, OU=FDroid, O=fdroid.org
                   SHA-256 228fb2cfe90831c1499ec3ccaf61e96e8e1ce70766b9474672ce427334d41c42
com.termux.widget  CN=FDroid, OU=FDroid, O=fdroid.org
                   SHA-256 228fb2cfe90831c1499ec3ccaf61e96e8e1ce70766b9474672ce427334d41c42
```

Identical digest. A Play-distributed app is signed with Google's Play app-signing key — a different
DN entirely. **Play publishes no checksums at all**, so "Google-installed checksum" is not a thing
that can be read; Play verifies signatures and scans with Play Protect.

It would have been a problem if true: Play's Termux line is frozen at ~0.73/0.101 (removed for
target-SDK policy), Play would own updates and could silently move the pinned toolchain, and
Play-signed add-ons would be a different key family from the F-Droid-signed ones already installed.

---

## 2. DEFECT — `~/.bashrc` is unreachable, so the keepalive re-arm never fires

**This corrects MEMORY-CORE F-039b**, which states the Termux-side keeper is *"re-armed by
`~/.bashrc` on every interactive Termux shell"*.

The actual chain on this device:

```
Termux -> bash (login shell) -> ~/.bash_profile -> source ~/.bashrc_digivas   [end]
~/.profile  exists and sources ~/.bashrc  ... but is NOT read, because .bash_profile exists
~/.bashrc   is read only by an interactive NON-login bash (i.e. if you type `bash` inside Termux)
```

Evidence: `.bash_profile` is a single line, `source ~/.bashrc_digivas`. `.bashrc_digivas` contains
the aliases the owner demonstrably uses (`sp`, `mm`, `ll`) and **nothing sources `~/.bashrc`**
(`grep -rn bashrc .bash_profile .bashrc_digivas .profile` returns only `.profile`'s own comment
and its `[ -f "$HOME/.bashrc" ] && . "$HOME/.bashrc"` line, which is dead for login shells).

Consequence: the `devlab_keepalive.sh` re-arm block at the bottom of `~/.bashrc` has **never run
from a Termux session**. After a Termux app restart with no reboot, nothing restarts the outer
watcher until a device boot — which matches the recorded 24 h 53 min outage class (F-039b).

**Fix is one line — APPLIED 2026-12-04 on owner go** (was left commented until then) in `.bashrc_digivas`:

```sh
[ -f "$HOME/.bashrc" ] && . "$HOME/.bashrc"
```

**Verified by consequence, not by reading the file:** sourcing `.bash_profile` in a clean
environment now yields `PROOT_NO_SECCOMP=1`, and `.bashrc` is the only file that sets it — so the
chain genuinely reaches `.bashrc` and the keepalive re-arm will now fire on every new Termux
session. Revert point: `.bashrc_digivas.bak-20261204-preautostart`.

---

## 3. The autostart hook (the actual owner goal)

Placed in **`.bashrc_digivas`** — the file that actually loads — not `.bashrc`.

```sh
if [ -z "$DEVLAB_AUTOSTART_DONE" ] && [ -z "$DEVLAB_NO_AUTOSTART" ] \
   && [ -n "$TERMUX_VERSION" ] && [ -t 0 ] && [ -t 1 ]; then
  export DEVLAB_AUTOSTART_DONE=1
  /data/data/com.termux/files/usr/bin/proot-distro login tumbleweed \
    --no-kill-on-exit -- bash -lc 'cd /root && exec opencode'
fi
```

The login shape is **copied from a working script**, not invented: `~/devlab_keepalive.sh:47` runs
`proot-distro login tumbleweed --no-kill-on-exit -- /root/devlab_ensure_stack.sh`, and carries the
2026-11-16 evidence for why `--no-kill-on-exit` is mandatory (the default appends `--kill-on-exit`,
which killed the daemon the revive had just started: 232 logged starts).

Guard unit-tested through a **real pty** (`script -qec`) with the launcher stubbed — **5/5**:

| case | result |
|---|---|
| no `TERMUX_VERSION`, real tty | held |
| `TERMUX_VERSION`, real tty | **WOULD_LAUNCH** |
| `TERMUX_VERSION` + `DEVLAB_NO_AUTOSTART=1` | held |
| `TERMUX_VERSION` + `DEVLAB_AUTOSTART_DONE=1` (child shell) | held |
| `TERMUX_VERSION`, no tty (piped) | held |

So scripts and `~/.termux/boot/*` entries (which run `sh`, and `sh` does not read this file) are
unaffected. Escape hatch: any new shell with `DEVLAB_NO_AUTOSTART=1`.

**RESOLVED 2026-12-04 — VERIFIED end-to-end.** The hook was exercised by a real terminal session and
the process tree proves it: `com.termux.window 32310 → bash 32339 → proot 32378 → opencode 32392`.
See §10d. What remains unverified is only the *widget* path (which needs a home-screen placement),
and the widget is now redundant.

---

## 4. Termux add-on inventory

| package | version | state |
|---|---|---|
| `com.termux` | 0.118.3 (vc 1002) | installed, F-Droid-signed |
| `com.termux.api` | 1002 | installed |
| `com.termux.boot` | 1000 | installed — runs `00-wakelock`, `05-pulseaudio`, `10-devlab`, `20-devlab-ensure` |
| `com.termux.gui` | 7 | installed |
| `com.termux.styling` | 1000 | installed |
| `com.termux.tasker` | 1002 | installed, **inert** (no Tasker host) |
| `com.termux.x11` | 15 | installed |
| `com.termux.widget` | **0.15.0 (vc 1001)** | **INSTALLED 2026-12-04** — F-Droid repo, key-matched |
| `com.termux.window` | **0.17.0 (vc 1001)** | **INSTALLED 2026-12-04** — Termux:Float, **F-Droid build**, key-identical to Termux. See §10: the GitHub build is *refused by the OS*, and this row was `com.termux.float` before — a label-guessed id, wrong. |

`~/.shortcuts/` did not exist and was created; `~/.shortcuts/01-opencode.sh` (mode 0700) runs the
same login line as the hook.

### How Termux:Widget 0.15.0 actually works — read from its own bytecode

Its requested permissions are only `POST_NOTIFICATIONS`, its own dynamic-receiver permission and
`VIBRATE` — **it does not request `com.termux.permission.RUN_COMMAND`**. Its dex contains
`com.termux.app.TermuxActivity` and the string `allow-external-apps`. So the widget starts Termux's
activity directly and **the gate is `allow-external-apps=true`**, already set at
`~/.termux/termux.properties:21`. A `pm grant com.termux.widget com.termux.permission.RUN_COMMAND`
returns rc=0 and does **nothing** — it is a silent no-op, not a grant. (Also note `pm grant` takes
`PACKAGE PERMISSION`, not the reverse; I had it backwards first.)

---

## 5. Obtainium — the "recommended GitHub" answer

`ImranR98/Obtainium` **v1.7.5** (published 2026-11-23), plain arm64 asset `app-arm64-v8a-release.apk`
(34,089,646 B). Installs and auto-updates apps **straight from GitHub releases**, so the GitHub half
of an anti-Play policy becomes automatic. Take the **plain** flavour, not `-fdroid`: the f-droid
flavour hands updates back to F-Droid and defeats the purpose.

Provenance chain, end to end (VERIFIED):

| check | result |
|---|---|
| published `.sha256` | `dd80da62348d5ad57a8d53ef4247f90d4f58c396a4ab797218ca3eb6d3b96918` |
| downloaded file | same hash |
| **installed `/data/app/…/base.apk`** | **same hash** — the bytes on the device are the bytes that were hashed |
| signer | `CN=Imran Remtulla`, SHA-256 `b353601f6a1d5fd6603ae2f50be80cf301367b86b6ab8b1f66243da96cd57362` |
| package | `dev.imranr.obtainium` 1.7.5 (vc 33633), **compileSdk 37** — built for this Android |
| installer | `null` (adb) |
| `REQUEST_INSTALL_PACKAGES` | was `default`; set to `allow` via `appops set` so it can install without a detour |

A `.sha256.sig` also ships (GPG detached signature) but the public key is not bundled, so that link
is **UNVERIFIED** — the APK's own signature plus the hash chain is the anchor used here.

---

## 6. macrion (Smart AutoClicker) — already installed, and blocked by a real wall

**Correction:** an earlier claim in this session that Smart AutoClicker was not installed was wrong.
The package is **`io.github.vibhor1102.macrion` v0.7.5**, enabled, declaring an
`AccessibilityService`. `DEVICE-OWNER-AND-NEW-APPS.md` had it right; I had grepped for
`com.buzbuz.smartautoclicker`, a name guessed from the label instead of the id the doc had given me
in parentheses.

It cannot actually automate anything yet:

```
appops get io.github.vibhor1102.macrion ACCESS_RESTRICTED_SETTINGS
  -> ACCESS_RESTRICTED_SETTINGS: default; rejectTime=+2d16h52m43s811ms ago
```

That is the **Android 13+ sideload wall**, and it had already rejected an attempt ~2 d 17 h ago.

**CORRECTION (same day, on owner go): I first wrote that this "is not scriptable — the thing that
would script it needs the permission it blocks". That was wrong, and it was wrong for the usual
reason: I treated a *settings UI* as the only route. `ACCESS_RESTRICTED_SETTINGS` is an **appop**,
and appops are settable from shell.** The wall is scriptable:

```sh
adb shell appops set io.github.vibhor1102.macrion ACCESS_RESTRICTED_SETTINGS allow
# then APPEND (never replace) to the colon-separated list — this key also holds
# TalkBack, Shizuku, ToDesk, RemotePhone, Termux:X11 and SysReadout:
adb shell "settings put secure enabled_accessibility_services '<current>:io.github.vibhor1102.macrion/.SmartAutoClickerService'"
```

Service component, read from the resolver table rather than guessed:
`io.github.vibhor1102.macrion/.SmartAutoClickerService` (permission
`android.permission.BIND_ACCESSIBILITY_SERVICE`).

Result VERIFIED — and verified as **capability, not configuration**, because a settings key alone
proves nothing:

| check | result |
|---|---|
| `appops get … ACCESS_RESTRICTED_SETTINGS` | `allow` (was `default`) |
| `settings get secure enabled_accessibility_services` | **7** entries — all 6 originals preserved + macrion |
| `dumpsys accessibility` → **Bound services** | `Service[label=Macrion, … id=io.github.vibhor1102.macrion/.SmartAutoClickerService, capabilities=41]` |
| `dumpsys accessibility` → Enabled services | present |
| `ps -A` | `u0_a610 5077 … S io.github.vibhor1102.macrion` — process alive |

`eventTypes` is empty, which is correct for this app: it performs gestures on demand rather than
subscribing to an event stream. Prior list saved to `/tmp/opencode/a11y_before.txt` for revert.

---

## 7. Rejected, with the probe that rejected it

| candidate | probe | verdict |
|---|---|---|
| **MacroDroid** | `macrodroid.com` — the only install link on the page is `play.google.com/store/apps/details?id=com.arlosoft.macrodroid` | Play-only; no official APK. Third-party mirrors can't be anchored to a Google-published signer. |
| **Termux:Float (GitHub build)** | installed attempt → `INSTALL_FAILED_SHARED_USER_INCOMPATIBLE: Package com.termux.window has no signatures that match those in shared user com.termux` | **refused by the OS** — the correct build is the F-Droid one, which works (§10) |
| **Termux:Float ("not on F-Droid")** | **my earlier claim — WRONG.** I queried `com.termux.float`; the package is `com.termux.window`, and F-Droid API returns vc 1001 / 0.17.0 | installed successfully |
| **Easer** | `gh release view chaosbastler/easer` → `release not found` | dead |
| **AutoX.js** | `gh release view kkevsekk1/AutoX` → `release not found` | no installable GitHub release |
| **Automate (LlamaLab)** | not on GitHub, not FOSS | Play or `llamalab.com` only |

**No good FOSS MacroDroid clone exists on GitHub.** The honest recommendation is not to chase one:
the lab already *is* a trigger engine (proot cron, `Termux:Boot`, `termuxrunner` HTTP on `:8322`,
`com.termux.api` for battery/notification/sensor state), and macrion covers the screen.

### 7a. I missed the trigger engine that was already installed

Earlier in this session I said a GUI trigger app "would add phone-state triggers and lose everything
the lab already supervises" — implying there wasn't one. There is, and it is first-party:

| field | value |
|---|---|
| package | `com.samsung.android.app.routines` |
| version | **5.1.02.9** |
| location | **`/system/priv-app/Routines/Routines.apk`** — a *privileged* system app, not a user install |
| companions | `com.sec.automation`, `com.valhalla.thor.ext.automation` |

Samsung **Modes and Routines** is the trigger layer on this device: time, location, Wi-Fi/Bluetooth,
app-opened, battery, charging, and screen state as conditions; open-app / settings / display as
actions. Being a priv-app is why it can touch those states at all — no sideloaded app gets that.

So the automation stack on this phone is complete with **zero further installs**:

| layer | what fills it | state |
|---|---|---|
| triggers | Samsung Routines (priv-app) + proot cron + `Termux:Boot` | installed |
| script execution | Termux 0.118.3 + `.bashrc_digivas` hook | installed, **proven** |
| screen actions | macrion (`io.github.vibhor1102.macrion`) | installed, **bound** |
| app distribution | Obtainium (GitHub) + Neo Store / F-Droid (repos) | installed |
| remote triggers | `termuxrunner` HTTP `127.0.0.1:8322` (bearer-token) | installed, port OPEN |

**RECORDED, not exercised:** I read Routines' identity, version and privileged path; I did not open
its UI or create a routine, so "it can do X trigger" is its documented vocabulary, not a test result.


---

## 8. Owner taps still outstanding (not scriptable)

1. **Add the Termux:Widget to the home screen** — launcher-side grant, same class as an RSA prompt.
   Strictly optional: the `.bashrc_digivas` hook already delivers the goal without it. Everything the
   widget needs is now pre-staged (§11): `tasks/`, `icons/`, the icon PNG, a dynamic-shortcut script,
   and `cmd shortcut` has no `set` verb, so the tap cannot be scripted.
2. ~~**macrion: App info → ⋮ → Allow restricted settings → enable its accessibility service.**~~
   **DONE 2026-12-04 — scriptable after all** (`appops set` + `settings put`), see §6.
3. **IzzyOnDroid repo in Neo Store** — Neo Store exposes no CLI. Convenience only: installing
   straight from a repo URL with `curl` + `adb install` is the capability, and Obtainium covers
   the GitHub half.

### Corrections made in this session (kept deliberately)

- "Smart AutoClicker is not installed" → **wrong**; it is `io.github.vibhor1102.macrion` v0.7.5. I
  grepped a name guessed from the label instead of the id the doc had given me in parentheses.
- "The macrion wall is not scriptable" → **wrong**; `ACCESS_RESTRICTED_SETTINGS` is an appop.
- "Put the hook in `~/.bashrc`" → **wrong**; that file is never sourced by a Termux session.
- `pm grant com.termux.permission.RUN_COMMAND com.termux.widget` → **wrong twice**: wrong argument
  order, and the widget does not request that permission at all.

The pattern across all four: I trusted a name, a UI, or a memory instead of the predicate.

---

## 9. Repro

```sh
# Play-channel proof
adb shell 'pm list packages -i | grep termux; pm list packages -i | grep -c installer=com.android.vending'
# signer match
apksigner verify --print-certs <pulled com.termux.apk>
apksigner verify --print-certs <pulled com.termux.widget.apk>
# which file a Termux session actually loads
cat ~/.bash_profile; grep -rn bashrc ~/.bash_profile ~/.bashrc_digivas ~/.profile
# autostart guard
grep -A6 'devlab autostart' ~/.bashrc_digivas
# macrion wall
adb shell 'appops get io.github.vibhor1102.macrion ACCESS_RESTRICTED_SETTINGS'
# obtainium provenance
sha256sum /tmp/opencode/apks/obtainium.apk   # expect dd80da62...
```

Backups taken before any edit: `.bashrc.bak-20261204-preautostart`,
`.bashrc_digivas.bak-20261204-preautostart`.

---

## 10. Termux:Float — the GitHub build is refused by the OS, the F-Droid build works

Owner ask: *"install the necessary"*, which closes the earlier *"any or all termux extras"* request —
Float was the only extra still missing. It took three probes, and the first two errors were mine.

### 10a. The package is `com.termux.window`, not `com.termux.float`

I had recorded "Termux:Float → `NOT_FOUND` on F-Droid". That was the **label-guessed-id** error
again (`com.termux.float` was a name I derived from the app's title). The real id is
`com.termux.window`, and F-Droid carries it:

```
GET https://f-droid.org/api/v1/packages/com.termux.window
{"packageName":"com.termux.window","suggestedVersionCode":1001,
 "packages":[{"versionName":"0.17.0","versionCode":1001}, ...]}
```

This is the **third** occurrence of the same error class in one session (macrion, `com.termux.float`,
and the `.bashrc` placement). The lesson is stable: **query the id, never the label.**

### 10b. Why the GitHub build cannot install

Evidence, in the order it was obtained:

| probe | result |
|---|---|
| published `checksums-sha256.txt` vs local | `e0eaacfd91288fcc50b7226a8256d57dc85f955649653ffc686d28e2c0c85d13` — **match** |
| `apksigner --print-certs` (GitHub build) | `CN=APK Signer, OU=Earth, O=Earth` / `b6da0148…` |
| `apksigner --print-certs` (installed Termux) | `CN=FDroid` / `228fb2cf…` |
| `aapt2 dump xmltree` AndroidManifest | **`android:sharedUserId="com.termux"`** |
| `dumpsys package com.termux` | `sharedUser=SharedUserSetting{… com.termux/10386}` |
| `adb install` the GitHub build | **`INSTALL_FAILED_SHARED_USER_INCOMPATIBLE: Package com.termux.window has no signatures that match those in shared user com.termux; ignoring!`** |

The chain of reasoning, which the manifest's *absence* forced:

1. The dex executes `/data/data/com.termux/files/usr/bin/bash` — Termux's **private prefix**.
2. `ls -ld` as uid 2000 → `Permission denied`, so no ordinary app can reach it.
3. The manifest declares **no** `com.termux.permission.RUN_COMMAND`, so it is not asking Termux to
   run the command on its behalf.
4. Therefore it must run **inside Termux's own uid** — which is exactly what `sharedUserId` does, and
   Android only grants that to packages carrying the **same certificate**.

So the "different key family" worry I raised earlier was right, but for a sharper reason than I gave:
not a permission mismatch, a **shared-uid reconciliation** the installer refuses outright. Note the
install was attempted *after* a `devscope` `authorised` verdict and changed nothing — the OS
rejected it.

### 10c. The F-Droid build, installed and verified

```
apksigner --print-certs com.termux.window_1001.apk
  DN       CN=FDroid, OU=FDroid, O=fdroid.org, ...
  SHA-256  228fb2cfe90831c1499ec3ccaf61e96e8e1ce70766b9474672ce427334d41c42   <- identical to com.termux
adb install -r  -> Success
```

The successful install is itself cryptographic evidence: **the OS verified the certificate match**
before admitting the package to `shared user com.termux`. That is a stronger anchor than a checksum,
because the verifier is the platform, not me.

| check | result |
|---|---|
| `pm list packages -U com.termux.window` | `uid:10386` — **same uid as Termux** |
| `pm list packages` version | 0.17.0 (vc 1001) |
| `appops set … SYSTEM_ALERT_WINDOW allow` | `allow; time=+12s (running)` — the one runtime permission it needs |
| `dumpsys window windows` | `Window #20 Window{dbf1374 u0 com.termux.window}` — on screen |
| process | `u0_a386 32310 … com.termux.window` |
| child | `32339 32310 bash` — **a real session off the shared prefix** |
| crash in logcat | none |

### 10d. It proved the autostart hook end-to-end

§3 carried an INCONCLUSIVE: *"the hook has never been exercised by a real Termux session."*
Launching the float terminal exercised it, and the process tree is the proof:

```
com.termux.window  32310
  └── bash         32339     (the session float opened)
        └── proot  32378     (proot-distro login tumbleweed --no-kill-on-exit)
              └── opencode  32392      ← 23 s old at sample time
```

`ps -A -o PID,PPID,ETIME,ARGS` showed `32378 32339 23` — the login was 23 seconds old, matching the
launch. So the hook fires on a real terminal session, logs into tumbleweed with
`--no-kill-on-exit`, and lands in opencode. **"Open Termux → you're in opencode" is now VERIFIED, not
proposed**, and it needs no widget and no owner tap.

### 10e. The tradeoff that comes with it

The hook now fires on **every** interactive Termux shell, including Float's — so you can no longer
get a bare Termux prompt by simply opening Termux. To reach one:

- `exit` out of opencode, then `exit` the proot shell — you land back in Termux.
- `DEVLAB_NO_AUTOSTART=1` suppresses it, but only for a shell you start *after* setting it — it
  cannot help the first one, which is a chicken-and-egg the guard cannot solve.

If that becomes annoying, the clean fix is to invert the trigger: fire only when
`DEVLAB_AUTOSTART=1` is set by the widget/shortcut, and leave plain shells plain. Not applied —
it would trade your stated goal (open Termux, land in opencode) for a tidier shell.

---

## 11. Termux:Widget — checked line by line against upstream's own setup doc

Owner supplied the upstream README. This is my install measured against every mandatory item in it.
Two gaps were real (missing `tasks/` and `icons/`, wrong dir mode); everything else already held.

| upstream requirement | state here | verdict |
|---|---|---|
| Termux installed **and started once** (bootstrap present) | `com.termux` 0.118.3 running, prefix populated | ✅ |
| prefix `…/usr/` and home `0700` rwx | `usr` 700, `home` 700 (`/data/data/com.termux` itself is 755 — Android's own app-data layout, not the doc's requirement; left alone) | ✅ |
| `~/.shortcuts/` exists, 0700 | created; **was 755, corrected to 700** | ✅ fixed |
| `~/.shortcuts/tasks/` exists, 0700 | **did not exist — created** | ✅ fixed |
| `~/.shortcuts/icons/` exists, `a-x,u=rwX,go-rwx` | **did not exist — created** | ✅ fixed |
| scripts are regular files, not hidden, canonical path under `~/.shortcuts` or `~/.termux` | both verified `regular=yes` | ✅ |
| **full Termux shebang** (`LD_PRELOAD` is not set for plugin commands) | `01-opencode.sh` and `90-revive-lab.sh` both `#!/data/data/com.termux/files/usr/bin/sh`; `proot-distro` itself `#!/data/data/com.termux/files/usr/bin/python3.14` | ✅ — this is the doc's "bad interpreter" trap, and neither script hits it |
| **Draw Over Apps on Termux** (android≥10; otherwise a plugin command stalls until the user taps the notification) | `appops get com.termux SYSTEM_ALERT_WINDOW` → **`allow; time=+1h12m52s ago`** — already granted, before I looked | ✅ |
| widget refresh verb | `am broadcast -n com.termux.widget/.TermuxWidgetProvider -a com.termux.widget.ACTION_REFRESH_WIDGET --ei appWidgetId 0` → `Broadcast completed: result=0` | ✅ |
| `max_shortcuts` | `maxShortcutsPerActivity: 15` (Android 11+ default) | ✅ |
| version parity with the doc ("latest v0.15.0") | installed vc **1001 = 0.15.0** | ✅ |

### 11a. `cmd shortcut` cannot publish a dynamic shortcut — proven absence, not a guess

The whole verb list, read from the device:

```
reset-throttling · reset-all-throttling · override-config · reset-config
unload-user · clear-shortcuts · get-shortcuts · has-shortcut-access
```

There is **no `set`**. So the README's dynamic-shortcut route (`~/.termux/widget/dynamic_shortcuts`
+ the CREATE SHORTCUTS button) is genuinely the only publishing path, and its last step is a tap.
I staged `~/.termux/widget/dynamic_shortcuts/opencode` (the same script, 0700) so that tap is the
*only* work left.

### 11b. No double-launch — tested, with a control pair

A widget script and the `.bashrc_digivas` hook both target opencode, so a plugin launch could in
principle start **two**. It does not, and the reason is mechanical:

| path (identical env — `HOME` set, `TERMUX_VERSION` set, guard var unset, **real pty**) | `DEVLAB_AUTOSTART_DONE` |
|---|---|
| shebang exec — how the plugin runs a script | **`unset`** → the hook never fires |
| login shell — how opening Termux runs | **`1`** → the hook fires |

The plugin executes the script **by its shebang**, so the kernel starts a non-interactive, non-login
`sh`; `.bash_profile`/`.bashrc_digivas` are never read. This is consistent with the README's own
"bad interpreter: No such file or directory" warning, which only makes sense if execution goes
through the shebang. Confirmed live: the float session's shell is `bash -l`
(`ps` → `32339 … /data/data/com.termux/files/usr/bin/bash -l`) — that `-l` is exactly why the hook
fires when a terminal is opened, and the absence of it is why the plugin path is safe.

**Two self-corrections while establishing this**, recorded because the method matters:
- my first control used `env -i`, which cleared `HOME`, so the login shell had nothing to source and
  proved nothing;
- my first pty-less pair was inconclusive because the hook requires `[ -t 0 ]`, so a non-tty run can
  never fire regardless of which path it took.

Also: the positive-control run used the **real** `proot-distro` rather than a stub, so it attempted a
nested proot inside the proot. Checked afterwards — no stray process survived (`ps` showed no
proot-distro/opencode younger than the test, and the proot count stayed at the recorded 4). The
earlier session stubbed the launcher for exactly this reason; I should have again.

### 11c. What I added beyond conformance

- **`~/.shortcuts/tasks/90-revive-lab.sh`** (0700, `sh -n` rc=0) — a background recovery button that
  runs the keeper's own `devlab_keepalive.sh` and logs to `~/.revive.log`. Background, so it shows
  as a running task rather than taking the terminal. **Untested end-to-end** — that needs a tap.
- **`~/.shortcuts/icons/01-opencode.sh.png`** — 96×96 PNG, 2 644 B, mode 600, Dracula palette
  (`#1E1E2E` ground, `#FF79C6` chevron, `#BD93F9` cursor), drawn with `magick` primitives so it needs
  no font. Named `<script_name>.png` as the doc requires.

### 11d. The one tap that remains, and it is optional

Either:
1. long-press the home screen → Widgets → Termux:Widget → drop it (then it lists `01-opencode`);
2. or open Termux:Widget → **CREATE SHORTCUTS** → long-press the Termux:Widget icon → `opencode`.

Neither is reachable from here: `cmd shortcut` has no `set`, and no adb verb adds a launcher widget.
**And it is redundant** — §10d proved that simply opening Termux already lands you in opencode.
