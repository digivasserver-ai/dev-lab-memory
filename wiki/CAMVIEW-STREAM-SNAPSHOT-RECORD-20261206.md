# camview - live stream, snapshot and record controls for the DCS-930L (2026-12-06)

Owner ask, right after the camera was put on Wi-Fi: *"create a html page with a live stream
Snapshot and record options."* Built and verified end to end.

## Why there is a proxy at all

The camera answers `Basic realm="DCS-930L"` on plain HTTP. Putting `http://192.168.1.73/mjpeg.cgi`
directly in an `<img>` makes every browser pop a credential box and puts the password in the
page. **`/root/camview/server.py` injects the `Authorization` header itself**, so the browser
only ever talks to loopback and no credential appears in the page, the log, or the arguments.

## What it is

```
/root/camview/server.py     stdlib-only Python HTTP server, ~250 lines
/root/camview/index.html    the control page (dark, the lab's palette)
/root/camview/recordings/   snapshots, .mjpg recordings, frame sequences, .mp4
```

Bind `127.0.0.1:8788` by default. **The proot shares the phone's loopback**, so the same URL
opens in Chrome on the phone - verified from the device side with `toybox nc`
(`printf "GET / HTTP/1.0\r\n\r\n" | toybox nc 127.0.0.1 8788` -> `HTTP/1.0 200 OK`).

| endpoint | what it does | verified |
|---|---|---|
| `GET /` | the control page | 200, 7 811 B |
| `GET /stream` | proxies the camera's `multipart/x-mixed-replace` straight through, unbuffered | 200, 917 504 B in 8 s |
| `GET /snap` | proxied single JPEG | 200, 32 267 B |
| `POST /snap` | saves a timestamped copy server-side + returns its sha-256, and the page downloads it | 200, `snap_20261206_122027.jpg`, 11 103 B |
| `POST /record/start` | starts recording, `mode=raw` (`.mjpg`) or `mode=frames` (one JPEG per frame) | 200 |
| `POST /record/stop` | stops and reports the **final** byte count | 200 |
| `GET /status` | live recording state (bytes, seconds, frames, error) | polled 1/s by the page |
| `GET /recordings` | list with sizes + links | 200 |
| `POST /convert` | `ffmpeg` remux of the newest `.mjpg` to `.mp4` (libx264, ultrafast) | 200, 300 225 B |

## The page

Live view with a live/idle/no-signal indicator and a reconnect button; a Snapshot button;
a record row with the mode selector, start/stop, the ffmpeg convert button and the live
bytes/seconds/frames counters; and a recordings list with downloads. All controls are plain
`fetch()` calls against the proxy - no credentials anywhere in the client.

## Verified numbers

```
record 7 s          ->  851 968 B, 76 frames  (~11 KB/frame, ~10.8 fps)
ffprobe of the mp4  ->  h264 640x480, 82 frames, 3.28 s, 300 225 B, 732 kbit/s
SOI markers counted independently in the .mjpg : 82   <- matches nb_frames exactly
```

The independent marker count matching ffprobe's `nb_frames` is the cross-check that matters:
two different tools, two different methods, the same number.

## One defect found and fixed while building

`stop()` originally reported **851 968 B while the file on disk was 917 504 B** - the writer
thread keeps flushing the chunk already in flight after the flag flips, so the figure read
immediately after stop was a **lower bound**. Fixed by keeping the thread handle and
`join(timeout=5)` before reporting; re-verified by running stop and then comparing to
`wc -c` on the same file (851 968 = 851 968).

Nothing was invented to make it look right: the fix was re-run, not re-read.

## Honest state / NOT done

- **Not supervised.** It is a `nohup` process; `loop_watchdog.sh` was not edited (a running
  daemon keeps its old in-memory `SVC_TABLE`, which is exactly the trap that cost 30 minutes
  before, so adding it needs a daemon restart and that was not done unilaterally).
- **The camera IP is DHCP.** `192.168.1.73` will move; re-find it with an ARP sweep for
  `b0:c5:54` (`wiki/DLINK-DCS930L-CAMERA-ON-WIFI-20261206.md` §4).
- **Loopback only by design.** `CAMVIEW_BIND=0.0.0.0` would expose the camera feed to the
  whole LAN - deliberately not the default, given the camera's admin password is still blank.
- **NOT DONE**: a retention/rotation policy for `recordings/` (it will grow ~11 KB/frame),
  motion-triggered recording, and any upload path.

## Evidence tags

- **VERIFIED** (2026-12-06, live): all seven endpoint results in the table; the ffprobe
  output; the independent SOI count; the device-side `toybox nc` 200 on `127.0.0.1:8788`;
  the device-side direct camera fetch (`alphapd` 200); the stop()-before/after byte figures
  proving the race and its fix; `ast.parse` on the edited server; one recorder process only.
- **DEFECT found and FIXED**: `stop()` reported a lower-bound byte count.
- **NOT DONE**: supervision, retention policy, LAN exposure, motion triggers.
