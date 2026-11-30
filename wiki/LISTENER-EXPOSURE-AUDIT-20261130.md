# Listener exposure audit — every socket, attributed and LAN-tested (2026-11-30)

"Look at others" after the AnExplorer finding: enumerate every LISTEN socket on the
phone, attribute it to a package, then **test reachability from the LAN** rather than
inferring it from the socket table. All read-only.

## Method (and its two traps)

`socket table`: `adb shell cat /proc/net/tcp /proc/net/tcp6` → filter `st == 0A`
→ decode hex → uid → package. **Trap 1:** a shared uid maps to several packages; uid
`10386` is `com.termux` + `boot`/`gui`/`api`/`tasker`/`styling`, so an
uid→one-package table silently mislabels *every lab service* as `com.termux.tasker`.
**Trap 2:** `struct` was used unimported, the decode raised on every row, and the script
printed nothing — an empty output that would have read as "no listeners". Both are the
same family as DEFECT-58/59 and the autostart mis-join.
**Consequently the socket table is only a candidate list — the LAN connect test is the
evidence.** The gateway row proved it: `[::]:18789` looked wildcard, and the LAN connect
was **refused**, so that row is not an exposure.

## Measured from 192.168.1.62 (the phone's own WLAN address)

| port | owner (uid) | banner | verdict |
|---|---|---|---|
| **8080** | `dev.dworks.apps.anexplorer` (10456) | none | **EXPOSED** — the file manager's web server |
| **8770** | `dev.dworks.apps.anexplorer` (10456) | none | **EXPOSED** — a *second* listener from the same app, found only by the full sweep |
| **2222** | Termux family (10386) | `SSH-2.0-OpenSSH_10.6` | **EXPOSED** — the lab's own SSH, documented as `ssh -p 2222 root@100.76.192.70` (Tailscale) but actually bound wildcard, so the whole LAN can reach it. Key-auth, not open-door — but the reach is wider than documented |
| **8323** | Termux family (10386) | none | **EXPOSED, unidentified service** — accepts LAN connections, no banner; not in the endpoint map |
| 5555 | `com.android.shell` (2000) | none | EXPECTED — adbd wireless, the transport we already use |
| 18789 | openclaw-gateway (pid 16633) | — | **NOT exposed** — wildcard row exists, LAN connect refused (false alarm) |
| 61148 | Termux family | — | NOT exposed — refused |
| 8390, 8787, 8790-8793, 8399, 5037, 4870, 4713, 49374, 49375, 11434 | Termux family | — | LOOPBACK only — the documented lab services (relay, WhatsApp bridge, device MCP, endpoint receiver/sync, opencode) are correctly private |

## What this changes

1. **AnExplorer is a two-listener exposure, not one.** 8080 and 8770 are both open to
   the LAN. Nothing was stopped — that needs your go, and it is a devscope-gated action.
2. **The lab's own SSH (2222) is wider than its documentation.** It is reachable from
   the LAN, not just via Tailscale. If the lab's posture is "SSH only over Tailscale",
   the bind contradicts the record and should be narrowed to `127.0.0.1` or the
   Tailscale interface.
3. **One unidentified listener (8323) with no owner in the endpoint map** — recorded
   as a gap to identify, not assumed benign.
4. A wildcard row in `/proc/net/tcp6` is **not** proof of LAN exposure (18789), and a
   graceful banner is not required for a service to be exposed (8080/8770 answer with
   nothing on connect). Only the connect test decides.

## Recommended, in order (all need your say-so; none done)

1. stop the AnExplorer web server, or uninstall the app — two LAN-open ports on a file
   manager is the largest real exposure on this device right now;
2. rebind SSH 2222 to loopback/Tailscale only;
3. identify 8323, then decide.
