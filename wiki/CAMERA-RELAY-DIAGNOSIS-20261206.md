# DEBUG — why the camera will not link on Wi-Fi (2026-12-07, morning)

Owner: *"debug camera wireless connection to link"*. Root cause found; the automated fix is
blocked. Both are recorded with the probe that proves them.

## The camera is healthy — it just is not on Wi-Fi

```
http://10.19.19.179/image.jpg    200 image/jpeg, 42 221 B
relay /stream                   200 multipart, 4 718 592 B in 12 s   (~390 KB/s, best yet)
relay /discover                 {"ok": true, "ip": "10.19.19.179", "mac": "b0:c5:54:02:f8:f0"}
/proc/net/arp                   b0:c5:54 ... dev=eth0   ONLY - no wlan0 entry
```

So it is up, authenticated, streaming, and auto-discovered. It sits on the wired link because
it cannot get on the wireless one.

## Root cause: the security mode is Open, not WPA2

Read from the camera's own `wireless.htm`:

```
name="SSID"          value="Openserve-DDD9"    <- correct
name="PreSharedKey"  value="<the passphrase>"  <- present, and unused
WEPEncryWay value=0  checked                   <- OPEN SYSTEM / NO ENCRYPTION
name=WEPEncryption   value=0
```

The camera is configured to associate with **no encryption**, while `Openserve-DDD9` is
WPA2-PSK. An AP rejects an unencrypted association attempt, so the radio never links - which
is why the camera has stayed on Ethernet all along, and why it appeared on `wlan0` only during
the window yesterday when the mode happened to be `4`.

This also explains the "power issue" misreading: the camera was never off, it was simply
unreachable on both links whenever Ethernet was unplugged.

## Why I could not fix it from here

`POST /setform/wireless` with `WEPEncryWay=4` returns the **identical 85-byte reply** as
yesterday's working save (`Error: OK` + `Form wireless is not defined`) and **does not change
the value** - read back to `value=0 checked`, three attempts, including one that submitted the
page's own field values verbatim with only `WEPEncryWay` changed.

So that reply is **not evidence of success**, and yesterday's "verified" read-back was. The
only difference between the two days is the camera's state, not the request.

Routes tried and closed:

| attempt | result |
|---|---|
| `/setform/wireless`, `WEPEncryWay=4`, `WEPEncryption=4` | no change |
| same, but the page's own `WEPEncryption=0` and empty `Key1-4` | no change |
| `setform/{setwireless,wlan,security,wep,wpa}` | all "Form X is not defined" |
| `/status.htm`, `/wirelessstatus.htm`, `/wlanstatus.htm` | 404 - this firmware has no status page |
| `/setSystemReboot`, `/restart.htm`, `/apply.htm` | 404 |

The form's own `ACTION="/setSystemWireless"` remains the decoy it was yesterday; the working
handler is `/setform/wireless`, and today it accepts the request and discards it.

## What will fix it

The camera's **web UI in a browser** — open `http://10.19.19.179/`, log in (admin / blank),
Setup -> Wireless, select **WPA-PSK / WPA2-PSK**, and click *Save Settings*. The page's own
`ClickSubmit()` builds the same fields I am sending, so if the browser's submit takes, the
difference is something the page adds at submit time that I have not reproduced.

A factory reset would also clear it, at the cost of re-doing the whole setup.

## What got fixed along the way

- **`camview relay` is now supervised** — entry 195 of `loop_watchdog.sh`'s `SVC_TABLE`
  (42 -> 43 services), the daemon restarted so the new table is live, and
  `--status` reports `camview relay up (pid 3362)`. It had died silently overnight with a
  zero-byte log; that cannot happen unnoticed again.
- **The automated `DevLab alert` that fired during the restart was stale**, and I say so
  because it matters: it reported writer pid 16068 gone at 10:25:29, which was the pid I had
  deliberately killed as part of that restart. The successor (28701) passes the F-039 test -
  fresh stamp *and* the pid it names is alive, `--health` exit 0.
- One more self-match: my `/proc` scan for the daemon matched **my own command line** and I
  killed my own shell (exit 143). The second attempt used the exact pid.

## Evidence tags

- **VERIFIED** (2026-12-07, live): `/image.jpg` 200/42 221 B; relay `/stream` 200/4 718 592 B
  in 12 s; `/discover` returning `10.19.19.179`; the ARP entry `b0:c5:54 ... dev=eth0` with no
  `wlan0` counterpart; `WEPEncryWay value=0 checked`, `WEPEncryption value=0`, SSID and PSK
  correct; three POST attempts each followed by an unchanged read-back; every 404 in the table;
  `camview relay up (pid 3362)`; `--health` exit 0 with writer pid 28701 alive.
- **DEFECT (the camera's)**: wireless security set to Open against a WPA2-PSK AP.
- **DEFECT (this lab, now fixed)**: the relay was unsupervised and died silently overnight.
- **INCONCLUSIVE**: what `/setform/wireless` is rejecting - the reply is identical whether the
  save lands or not, so it cannot be used to tell the two apart.

---

## §2026-12-12 — the relay itself produced the next "camera is down"

Owner reported "camera is down" again. The camera was **up** (targeted connect
`192.168.1.73:80` OPEN in 0.168 s; `/snap` 200 / 7 330 B; `/stream` 200 / 655 360 B in 5 s).
The relay was declaring it missing on a **cold ARP cache**, because `_require_camera()` ran
before the configured-host fallback and ARP only lists hosts this phone has already spoken
to — so every restart guaranteed a false 502 until something primed ARP. Two further defects
in the same file: `/status` was documented and polled every second by the page but had **no
route** (404 → the recorder panel could never track state), and `camera_base_url()` was
defined **twice** with the first copy dead.

Fixed and verified by running: cold-cache restart first `/snap` 200 (was 502); negative
instance with a dead configured host returns a **named** 502 in 0.962 s; `/status` 200 with
the exact fields the page reads; recorder round-trip 589 824 B @ 4.1 s → 655 360 B with the
file on disk exactly 655 360 B. No write reached the camera (DEFECT-67 unchanged).

Detail: `wiki/DEFECT-69-CAMVIEW-COLD-CACHE-AND-MISSING-STATUS-20261212.md`.
