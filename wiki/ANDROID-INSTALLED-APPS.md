# Android installed apps — live inventory (revision 2)

**Status: VERIFIED 2026-10-09 14:16Z** — reproduced live; counts below are from this
refresh (`/root/list_apps.sh`). This is **revision 2b**: original capture was 13:09Z the
same day, and revision 2b exists because **10 packages were uninstalled** in between (see
below). Counts drift by the hour here, so always re-run the command rather than trusting a
number in any doc.

This is **revision 2** of the app inventory. Revision 1 is `../PACKAGE-INVENTORY.md`: it
was rebuilt from a 415 KB `dumpsys package` the user pasted on 2026-10-03, and it
**overcounts**, because `dumpsys` keeps stanzas for apps that were uninstalled but still
hold data. This revision comes from `pm list packages`, i.e. the PackageManager itself,
which is the authoritative answer to "what is installed".

## The numbers

| | count | revision 1 (2026-10-03) | delta |
|---|---|---|---|
| total, user 0 | **654** (664 before the 2026-10-09 removals) | — | — |
| system (`-s`) | **479** | — | — |
| third-party (`-3`) | **175** | 246 from dumpsys / 162 live then | 185 on 2026-10-09 13:09Z, **−10** after the same-day removals |
| disabled (`-d`) | **29** | — | — |

**2026-10-09 14:16Z — revision 2b.** Ten packages were uninstalled after the 13:09Z capture
(`alsultan.shell` + nine approved on risk evidence), taking third-party 185 → 175, disabled
30 → 29, total 664 → 654. See `wiki/android/APP-REGISTRY.md` for the per-package record and
the function gaps the removals opened.

Third-party carries a `versionCode`; system, user-installed-but-disabled, and the
third-party/system split are all in the committed snapshot.

## Where the data is

- Refreshable snapshot (committed): `wiki/android/INSTALLED-APPS-20261009/` —
  `installed_apps_all.txt`, `installed_apps_3p.txt` (with versionCode),
  `installed_apps_system.txt`, `installed_apps_disabled.txt`, `installed_apps_summary.txt`
- Live copies (regenerated, gitignored): `/root/devspace/tmp/installed_apps_*.txt`
- Generator: `/root/list_apps.sh [--snapshot DIR]` — `trap '' 36` first, all three
  `pm` queries in **one** `adb shell` session (fewer forks = fewer signal-36 targets),
  atomic publish via `os.open` + `rename`. Tested rc=0 on 2026-10-09.

## Reproduction

```
/root/adb_main.sh shell 'pm list packages --user 0 | wc -l'      # 664
/root/adb_main.sh shell 'pm list packages -3 | wc -l'            # 185
/root/list_apps.sh --snapshot /root/dev-lab-memory/wiki/android  # full refresh
```

## Device defaults (VERIFIED 2026-10-09)

Useful because several automations assume "the browser" or "the launcher" without
resolving them — the resolver output below is the value to assume.

| role | resolved |
|---|---|
| HOME / launcher | `com.microsoft.launcher/.Launcher` |
| IME | `com.google.android.inputmethod.latin/...LatinIME` |
| browser (VIEW + http) | `com.microsoft.emmx/com.google.android.apps.chrome.IntentDispatcher` |
| dialer | `com.samsung.android.dialer/.DialtactsActivity` |

Note the launcher changed since revision 1 (then `com.katoaapps.openminilaunch`) — see
`../PACKAGE-INVENTORY.md`, whose "default HOME" line is stale.

## Known variable — what AI may assume

Treat this as a **known variable with a known refresh cost**, not a constant:

1. **Counts drift.** +23 third-party in 6 days. Any doc quoting a bare number must carry
   its capture date, and the number to trust is the live one from `/root/list_apps.sh`.
2. **Package names are reliable, labels are not available.** `pm` has no label API;
   human names would need APK badging (pulling APKs is blocked by
   `../SCOPE-AND-EVIDENCE-GATES.md`). Map names by knowledge of the app, never guess.
3. **`--show-versionname` does not exist** on this Android 16 build — only
   `--show-versioncode`. Do not "fix" a failing call by adding the name flag.
4. **Automation-relevant packages** (the ones the lab's scripts actually touch):
   `com.termux` + `com.termux.api` / `com.termux.gui` / `com.termux.nix` /
   `com.termux.tasker` / `com.termux.boot` / `com.termux.styling`, `alsultan.shell`,
   `in.hridayan.ashell`, `io.github.swiftstagrime.termuxrunner`, `dev.lab.pureshell`,
   `com.asdoi.quicktiles`, `de.hohnepeople.keepadb`, `net.kazang.phoenix`,
   `moe.shizuku.privileged.api`, `com.topjohnwu.magisk`, `me.bmax.apatch`,
   `com.rifsxd.ksunext`, `org.fdroid.fdroid`, `com.machiav3lli.fdroid`,
   `com.tailscale.ipn`, `com.doubleangels.nextdnsmanagement`,
   `org.kde.kdeconnect_tp`, `com.microsoft.launcher`, `com.microsoft.emmx`.
5. **Two root managers coexist** (Magisk + APatch + KernelSU-Next). Presence in the list
   says nothing about which one is *active* — that is a boot-state question, not a
   package question.
6. **Disabled ≠ uninstalled.** 30 packages are installed and disabled; a name appearing in
   `-d` explains "the app exists but nothing responds to it".

## Third-party inventory by group (185)

Grouped from the snapshot by keyword; membership is derived, not curated, so an app can sit
in the group where it is actually used rather than where its vendor put it.

| group | n | notable |
|---|---|---|
| Termux / shell / scripting | 21 | termux + 6 companions, aShellYou, aShell, pureshell, ACode, CodeBoard, LayoutEditor, GitNex, Material Files |
| Samsung first-party (updatable) | 27 | Notes, Calendar, Reminder, Email, Health, Voice Recorder, Watch Manager, OneConnect, Find, Kids Home, Samsung Pay |
| Google / Microsoft / social / cloud | 26 | Outlook, Word, Office Hub, RDC, Edge, YouTube (+Kids), Photos, Docs, Slack, Discord, WhatsApp, Twitter, Threads, Reddit, LinkedIn, Dropbox, MEGA, Nutstore, Spotify, GitHub, Clickworker |
| Root / kernel / Shizuku | 11 | Magisk, APatch, KernelSU-Next, kernel manager, Shizuku, Payload Dumper, Hex Viewer, EnigmaDroid, DeXTop Lite, Arcanum |
| Wallet / crypto / trading | 10 | MetaMask, Solflare, Binance Dev, CoinGecko, PayPal, Flash, A1Voucher, CrocApp, DuBox, ShareIt |
| Browsers / privacy / network | 15 | Firefox, Chrome, Opera (+MiniPay), Samsung Internet, Edge, Tailscale, NextDNS, 7 installed webAPKs |
| F-Droid / OSS clients | 15 | 2 F-Droid clients, Nextcloud, NextPush, Markor, KDE Connect, Element, Hacker News, Greenify, IceBox, QuickFreeze, Material Files, Tor, mupen64plus, Gadgetbridge, Rsupport |
| Authenticators / secrets | 5 | Google Authenticator, Azure, Oracle IDM, SMS, one privacy-oriented all-in-one |
| Lab / custom (digivas, dev.lab) | 7 | UniHub, Ember, Homelab, alsultan.networker, jarves MH, neion, zimux |
| Launchers / UI | 4 | MurineLauncher, TapBar, FluxLinux, IonLauncher |

44 remain uncategorised (finance/banking/flash-tooling/apps whose vendor name says
nothing) — read them from `installed_apps_3p.txt`.

## Limitations / open items

- **Only user 0 was listed.** A work profile or Secure Folder would add packages that
  `--user 0` cannot see; not probed (would need `pm list packages --user <id>`, and the
  user id itself has to be discovered). INCONCLUSIVE whether one exists — flag if an
  automation ever sees an unexpected disappearance.
- **`-3` vs `/data/app` codePath disagree slightly** in edge cases (stub/instant-app
  entries); counts here are `pm`-derived on purpose.
- **Not a security assessment.** No signature, permission, or component data is in this
  revision; that is what `/root/re_apk.sh` and `wiki/ANDROID-RE-REFERENCES.md` are for.
