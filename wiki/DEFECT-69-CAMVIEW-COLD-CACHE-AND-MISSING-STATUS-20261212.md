# DEFECT-69 — camview: the cold-ARP false "camera is down", the missing `/status` route, and a shadowed duplicate

**Date:** 2026-12-12 · **Service:** camview relay, `127.0.0.1:8788` (watchdog SVC_TABLE line 194)
**Reported as:** owner — "camera is down"
**Verdict:** the camera was **up the whole time**; the relay was reporting a measurement it did not have, and its recorder panel was wired to a route that never existed.

---

## 0. What was actually true (VERIFIED first, before touching code)

| check | result |
|---|---|
| targeted TCP connect to last-known `192.168.1.73:80` | **OPEN, 0.168 s** |
| `GET /snap` (after ARP was primed) | **200**, 7 330 B, valid JPEG 320x240 |
| `GET /stream` 5 s cap | **200**, 655 360 B in 5.002 s |
| device-side `cat /proc/net/arp` (read-only) | camera MAC absent at first read, present after one connect |

So this was not a power, PSU, Wi-Fi-profile or DEFECT-67 recurrence. It was software.

---

## 1. The defect that produced the owner's symptom — a cold ARP cache read as absence

`_require_camera()` ran **before** any connect and raised whenever discovery found no ARP entry:

```python
ip, err = discover_camera()
if not ip:
    raise RuntimeError("camera not found ...")
```

`discover_camera()` reads `/proc/net/arp`, and **ARP only lists hosts this phone has already
spoken to since they came up**. A freshly restarted relay therefore has an empty result and
declared the camera missing while it was answering in 0.168 s. That is F-012 in a service:
*an empty probe is INCONCLUSIVE, and an empty result is never "absent"*.

The compounding factor: `camera_base_url()` **already had** a configured-host fallback, but the
guard fired first, so the fallback was unreachable. The relay restarted at 12:21:46 (watchdog
log: `12:21:43 DOWN → 12:21:46 restarted OK pid 25304`) and the very next `/stream` returned
`502 camera not found` in 0.025 s — a guaranteed false negative on **every** restart.

### Fix
`_probe_host(host)` — one targeted TCP connect to the configured host, 2.5 s cap. Safe under
the Urovo rule (no sweep; one known address), and a success **primes ARP** so the next
discovery pass finds the MAC by itself. `_require_camera()` is now:

1. discovery (ARP) → return if found;
2. else probe the configured host once → return if it answers;
3. else raise **named**: `camera not reachable (<arp reason>; configured host <h> did not answer on port 80)`;
4. with no configured host, the original named "not found".

Fail-fast is preserved: a genuinely dead camera still fails in ~1 s, not the 25 s connect
timeout the guard was built to avoid.

---

## 2. The recorder panel was wired to a route that did not exist

`GET /status` is **documented in the module docstring (line 15)** and **polled once a second**
by the page (`index.html` `tick()`), but `do_GET` had no branch for it — requests fell through
to the 404 `{"ok": false, "why": "not found"}`. Consequences in the page:

- `s.bytes` is `undefined` → `undefined.toLocaleString()` throws inside `tick()`;
- the stop-detection branch (`if(!s.active && polling)`) can never run, so the UI stays in
  "recording" state after a stop or a recorder failure, and `s.error` is never shown.

`Recorder.state()` already returned exactly the fields `tick()` reads, so the only missing
piece was the route.

### Fix
```python
if p == "/status":
    return self._json(dict(REC.state(), ok=True))
```

---

## 3. A dead duplicate definition

Two `def camera_base_url()` existed (lines 73 and 129). Python keeps the **second**, so the
first was unreachable code that would mislead the next reader into "fixing" the wrong one.
The dead first definition was removed; the live one is unchanged.

---

## 4. Verification (all by RUNNING, not by parsing)

| test | before | after |
|---|---|---|
| first `/snap` after a restart (cold cache) | `502 camera not found` in 0.019 s | **200**, 7 814 B, 0.366 s |
| first `/stream` after a restart | 502 in 0.025 s | **200**, 655 360 B in 5.003 s |
| `GET /status` | `404 {"ok": false, "why": "not found"}` | **200** `{"active": false, "mode": "raw", "file": "", "bytes": 0, "seconds": 0.0, "frames": 0, "error": "", "ok": true}` |
| negative instance (mode=auto, host `127.0.0.1`, fake MAC, port 8799) | — | **502 in 0.962 s**, named: `camera not reachable (no ARP entry for 00:11:22:33:44:55 …; configured host 127.0.0.1 did not answer on port 80)` |
| recorder round-trip, live relay | panel could not track state | start → status `bytes 589 824, seconds 4.1, frames 73, active true` → stop `655 360 B / 81 frames` → status `active false` → **file on disk exactly 655 360 B** |

The negative test used `127.0.0.1` deliberately: not one packet leaves the phone.
Both restarts were performed on the supervised service and the watchdog brought it back each
time (log lines quoted above).

---

## 5. What was NOT done

- **No write of any kind reached the camera** (DEFECT-67 stands). Traffic was `GET /image.jpg`
  and `GET /mjpeg.cgi` only. Diagnosis is still not repair authorisation.
- No sweep. ARP reads plus a single targeted connect.
- The camera is still DHCP and nothing pins it — auto-discovery by MAC remains the mechanism,
  and the new probe actively helps it converge.

## 6. Durable rules from this one

1. **A guard that runs before the fallback can convert a missing measurement into an outage.**
   Order matters: gather evidence, then fall back, then fail — named.
2. **An empty ARP table is a missing measurement.** Same class as an empty `pgrep`, an empty
   `ss`, an empty `adb devices`: never "absent".
3. **A documented route is not an implemented route.** `/status` had been in the docstring and
   in the page's `setInterval` since the first build; only executing it showed the 404.
4. **A second definition silently wins.** Duplicate function names are dead code that reads
   like live code.

---

## 7. Fourth defect, same service: the camera's boundary breaks every demuxer

Owner asked "can i open the feed with a live stream player". The answer needed a measurement,
and the measurement found a defect: the DCS-930L sends

```
Content-Type: multipart/x-mixed-replace;boundary=--video boundary--
```

an **unquoted boundary containing spaces**. A browser scans for JPEG SOI markers and renders it,
which is why the page always worked; a demuxer parses `boundary=` only up to the first space,
never matches the separator, and gives up.

**Causal proof on the camera itself, not just the relay:**

```
ffprobe -f mpjpeg http://admin:@192.168.1.73/mjpeg.cgi
  -> Invalid data found when processing input
```

`/stream` forwards that header verbatim, so it fails the same way. "The page works" was never
evidence that a player would.

### Fix
New `GET /mjpeg`: split the camera's byte stream on JPEG SOI/EOI (with chunk-edge carry-over),
re-emit each frame as

```
--frameboundary\r\nContent-Type: image/jpeg\r\nContent-Length: N\r\n\r\n<jpeg>\r\n
```

### Verified
| test | result |
|---|---|
| `ffprobe -f mpjpeg http://127.0.0.1:8788/mjpeg` | `codec_name=mjpeg width=320 height=240 pix_fmt=yuvj422p` |
| `ffmpeg -f mpjpeg -i …/mjpeg -frames:v 1` | decoded a real **baseline JPEG 320x240** |
| `/stream` regression (page path) | 200, 1 966 080 B in 6.007 s |
| device-side reachability (`toybox nc 127.0.0.1 8788`) | `HTTP/1.0 200 OK` + real headers |
| player present on phone | VLC **3.7.2** (`org.videolan.vlc`, targetSdk 36) |

**Player URL: `http://127.0.0.1:8788/mjpeg`** (also shown on the control page).

### 7a. VLC acceptance test — PASSED (owner's device, 2026-12-12)

The limit stated when `/mjpeg` shipped was that ffmpeg's demuxer was the only one measured, and
VLC ships its own. That gap is now closed on the real device:

```
am start -n org.videolan.vlc/.StartActivity -a android.intent.action.VIEW \
         -d 'http://127.0.0.1:8788/mjpeg'
```

VLC pulled the stream and displayed the picture (VideoPlayerActivity in SurfaceFlinger, camera
frame visible on screen), and kept pulling: **16 205 855 bytes** served to
`ua='VLC/3.0.25 LibVLC/3.0.25'` over the session, with `active=1` holding during playback.

**Two things this settles that a "does it work" answer would have missed:**

1. **The failure mode is silent.** VLC logged *no error in logcat* and the relay logged *nothing*
   (`log_message` is silenced to keep spawn count down). Before instrumenting, "VLC never reached
   the relay" and "VLC reached it and rejected the stream" were **indistinguishable** — an empty
   log is not evidence of absence (F-012). The relay now carries a `players` block in `/status`:
   `stream_reqs/mjpeg_reqs`, `*_active`, `*_bytes`, `last_ua`, `last_route`, `last_client`,
   `last_at`, `last_err`. Proven by one probe registering
   `mjpeg_reqs=1, last_ua='Lavf/62.12.103'` before VLC was launched at all.

2. **`video/x-motion-jpeg` does not resolve to VLC on this phone** — `cmd package resolve-activity`
   returns the generic `com.android.internal.app.ResolverActivity`, so a MIME handoff is not a
   reliable launch path. Starting the activity explicitly with `-d <url>` is.

`ConnectionResetError` / `BrokenPipeError` in `last_err` are **normal**, not faults: VLC closes and
reopens its connection per session, and the counters show it immediately reconnect
(`mjpeg_reqs` advances, `*_active` returns to 1, bytes keep climbing).

Fallback if a player refuses MJPEG: record in `raw` mode and `POST /convert` to MP4. The relay
stays loopback-only: `CAMVIEW_BIND=0.0.0.0` would expose an unauthenticated feed to the LAN while
the camera's admin password is blank — not done.

### 7b. `loop_watchdog.sh --status` "timing out" is a duration, not a fault

A 150 s `--status` pass returned **rc=124 after 35 of 43 services**, which reads as a broken
watchdog if the exit code is taken at face value. It is not: the pass spawns one `pgrep -f` per
service (~4 s each on this host), so a full pass needs roughly 3 minutes and any timeout shorter
than that truncates it. The camview entry sits at SVC_TABLE line 194, late in the table, which is
exactly why it was absent from the truncated output.

**The health question is answered by the heartbeat, not by `--status`** (F-039):
`/tmp/loop_watchdog.heartbeat` = `1797080751 30689`, `--health` rc=0, writer pid 30689 alive.
Service liveness was then confirmed by the same predicate the watchdog uses —
`pgrep -f 'camview/server.py'` → live pid — plus one LISTEN socket on 8788 and the relay's own
`/config` answering `mode=auto, resolved=http://192.168.1.73`.

**Trap worth keeping:** a `enumerate | grep x | head` chain guards `head`, not the timeout, so
`|| echo "INCONCLUSIVE"` on that pipeline can never fire. Capture the exit code of the command
that actually failed.

Source mirror: `tools/camview/`.
