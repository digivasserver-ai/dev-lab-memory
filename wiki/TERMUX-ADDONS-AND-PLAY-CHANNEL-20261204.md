# Termux add-ons, the Play channel, and the autostart hook

**Built 2026-12-04.** Owner ask, in order: *"what android app can you recommend for automations"* →
*"eg a function i can automate is open termux, type proot-distro login tumbleweed then type opencode"* →
*"there is a script launcher"* → *"install macrodroid, termux widget and any or all termux extras"* →
*"is this termux reading as google installed checksum"* → *"i need to avoid playstore. recommended github"*.

Status: **autostart hook INSTALLED + guard-tested 5/5**, **Termux:Widget INSTALLED**, **Obtainium
INSTALLED and hash-matched end-to-end**, **macrion UNBLOCKED and verified bound**. One **DEFECT**
found in the lab's own shell plumbing and **FIXED** (`.bashrc` now sourced, keepalive re-arm live).
One owner tap remains and it is optional (§8).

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

**INCONCLUSIVE:** the hook has never been exercised by a real Termux session in this build — that
requires the owner opening Termux. Everything up to the launch is verified.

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
| `com.termux.float` | 0.17.0 on GitHub only | **NOT installed, deliberately** — `NOT_FOUND` on F-Droid; GitHub build is signed with a different key family |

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
| **Termux:Float** | F-Droid API `com.termux.float` → `{"error":"NOT_FOUND"}` | only the GitHub build exists, different key family from F-Droid Termux |
| **Easer** | `gh release view chaosbastler/easer` → `release not found` | dead |
| **AutoX.js** | `gh release view kkevsekk1/AutoX` → `release not found` | no installable GitHub release |
| **Automate (LlamaLab)** | not on GitHub, not FOSS | Play or `llamalab.com` only |

**No good FOSS MacroDroid clone exists on GitHub.** The honest recommendation is not to chase one:
the lab already *is* a trigger engine (proot cron, `Termux:Boot`, `termuxrunner` HTTP on `:8322`,
`com.termux.api` for battery/notification/sensor state), and macrion covers the screen.

---

## 8. Owner taps still outstanding (not scriptable)

1. **Add the Termux:Widget to the home screen** — launcher-side grant, same class as an RSA prompt.
   Strictly optional: the `.bashrc_digivas` hook already delivers the goal without it.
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
