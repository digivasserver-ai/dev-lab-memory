# Control centre — extracting app capabilities into one surface

Recorded 2026-10-04 from the user, verbatim intent: *"at some point we are going to take
out bits and pies from the apps and add them into out own controllsenter"*.

Not a build order yet. This file exists so the idea survives the session it was said in.

## What "bits and pieces from the apps" can already mean concretely

The capability sources are not hypothetical — most already exist in this lab, just in
separate surfaces:

| source | what it already does | where |
|---|---|---|
| `android_ctl.sh` | shell drive of the phone: `info focus shot url app text key tap swipe notif grant revoke get put putf shade home back stop burst start`. Targets `$ADB` = the SM-S721B by default | `/root/android_ctl.sh` |
| `playbook_run.sh` + `/root/playbooks/` | YAML/JSON playbook executor → `android_ctl.sh`; list/validate/run/--dry-run. Same `$ADB` targeting | `/root/playbook_run.sh` |
| `shell-gui.html` | **already a control panel** — web UI with rem units, light/dark, whitelisted tool routes | served at `http://127.0.0.1:8399/gui` by `endpoint_sync.py` |
| `apksrc` launcher | already renders live lab state as cards (5s poll), tap→Termux, long-press→Settings | `/root/apksrc/` |
| UniHub `dev.digivas.unihub` | unified messaging inbox, NotificationListener-based, per-row channel badges | `/root/unihub/` |
| `hc_ping.sh` | real-state heartbeat: mapper/receiver/autoconnect/adb/scan-age (adb check pins the SM-S721B via `/root/adb_main.sh --target`, since bare `adb get-state` also passes on the TV) | `/root/hc_ping.sh` |
| `screen_buffer.sh` / `screen_record.sh` | constant timestamped captures, 5 GB ring, pull on demand | `/root/` |
| `wiki/APK-DICTIONARY.md` | 20 on-disk APKs already parsed to package/version/intents/components | via `/root/axml.py` |

**The honest read:** this is less "extract new capabilities" and more "unify surfaces that
already exist". Three of them are already control centres in embryo — the HTML GUI, the
card launcher, and UniHub. The real question is which surface wins.

## DECISION (user, 2026-10-04, second message)

> *"so itntead of have multiple apps open we will have 1 with the functions needed running"*

So: **one app**, holding the functions that are currently spread across several. This
collapses the three shapes below — the canonical surface is a single app, and the other
surfaces become either its transport or its history.

Refined reading of the original note: the point is not "add features", it is **"stop
needing N apps open at once to see and drive the lab"**. Consolidation, not accumulation.

## What that implies

- The HTML GUI (`shell-gui.html`) is no longer a competing front end. Either it becomes the
  app's transport, or it is retired once the app covers its routes. Do not maintain both as
  peers.
- `apksrc` (the card launcher) is the closest thing to the right shape already: a
  home-screen app whose only job is live lab state. It is a **seed to grow**, not a rival.
- UniHub is the worked precedent for the hard part — an APK with a real service, built with
  no Gradle. Its `HubListener`/`HubStore` split is the pattern to copy for anything that
  needs to keep running while the UI is closed.

## Existing prior art (added 2026-10-06): aShellYou

`wiki/ASHELLYOU.md` inventories the **aShellYou** ADB client (DP-Hridayan), assessed from its
own wiki only. It matters here for one specific reason: it is a working, public, non-root app
that drives a real ADB channel as **its own uid** — which is precisely the constraint below that
this plan was designing against. It also ships a **target-device switch** (host device vs own
device), and this lab already has that split by hand via `adb_main.sh` / `adb_tv.sh`.
So the transport problem is not unsolved in the world; it is unsolved *in our code*.
Nothing has been adopted or forked — assessment only, source not read.

## The one hard constraint, stated plainly

The consolidated app is still **its own uid**. It cannot read `/root`, and it cannot reach
`android_ctl.sh`, the playbooks, or the mapper without one of:

1. **rish / Shizuku** — runs as uid 2000(shell). Verified working (see the relink note in
   `REINIT.md` §5.11). Cost: needs Termux + Shizuku alive + a relink recovery step.
2. **`endpoint_sync.py` on `:8399`** — the proot serves state and takes commands over HTTP.
   The app is a client. This is the cleanest route and needs no root, but it dies if the
   proot is not running. **Update 2026-10-05: the cleartext-HTTP worry is partly answered —
   `http://100.76.192.70:8399/` returned HTTP 200 in ~10ms from the proot over Tailscale.**
   The remaining untested part is an *app on the phone* fetching that URL; if the app
   blocks cleartext it will need HTTPS.

Every capability absorbed into the app inherits this. It is the thing to design against, and
it is why "one app" is a routing decision before it is a UI decision.

## The three shapes it could take (superseded — kept for the reasoning)

1. **HTML GUI wins** — keep `shell-gui.html`, extend its whitelist. Zero APK work, already
   served, already parses playbooks. Weakness: needs a browser on the phone, no presence
   integration, no background reachability.
2. **APK wins** — one launcher-shaped app owning cards + tool routes + playbook runs,
   built with the no-Gradle pipeline (`build_apk.sh` / `unihub/build.sh`). Reuses the
   probe-as-subprocess pattern from `apksrc`. Weakness: honest limit already documented —
   as its own uid it cannot read `/root`, so each probe is a subprocess with a timeout and
   only output crosses the boundary.
3. **Both, one contract** — the APK is the surface, `endpoint_sync.py:8399` stays the
   transport, and every capability is a whitelisted route instead of a duplicated
   implementation. Avoids re-implementing `android_ctl.sh` in Kotlin.

## Open questions for the user (do not assume)

- Which surface is canonical — the web GUI, the APK, or the split?
- Is the goal *this lab's* control centre, or a general phone control centre?
- Does it need to work with the proot dead? (Shape 2's subprocess probes say no without Termux.)

## Relationship to the standing SOLE FOCUS

`MEMORY.md` names one agenda: MCP-audit revenue → first invoice (`GO-TO-MARKET-MCP-AUDIT.md`).
Worth recording plainly: **M3 has no AI-doable work left.** Its remaining items — pricing
sign-off, Partner Center verification, sending outreach, Marketplace publisher enrollment —
are all gates the AI never performs on the user's behalf. The assets M2 needed are built and
published. So this direction competes for time the AI does not currently have queued, not for
time it is spending on M3.

That is an observation, not a licence. The SOLE FOCUS directive still stands until the user
changes it, and this note does not change it.

## Build notes

Nothing built yet. If this starts, the constraint that will bite first is the same one that
bit UniHub and `apksrc`: **a non-Termux uid cannot read `/root`**, so every card is a
subprocess with a timeout, not a file read.
