# camview — camera relay source mirror

Live location: `/root/camview/` · service: watchdog SVC_TABLE line 194 `camview relay`
`/root/bin/python3 /root/camview/server.py` · loopback `127.0.0.1:8788` (the proot shares the
phone's loopback, so Chrome **and VLC** on the phone reach it).

Copies here are for reproducibility; the running service uses `/root/camview/`.

## Routes (as of 2026-12-12)

| route | purpose |
|---|---|
| `GET /` | control page (read fresh per request — editing `index.html` is live, no restart) |
| `GET /stream` | proxied camera multipart, verbatim — used by the page's `<img>` |
| `GET /mjpeg` | **clean per-part multipart** (SOI/EOI split, `Content-Length`, boundary `frameboundary`) — for VLC/mpv/ffmpeg |
| `GET /snap` | single JPEG |
| `GET /status` | recorder state (`active, mode, file, bytes, seconds, frames, error`) |
| `GET /config` | host + mode + mac + resolved URL |
| `GET /discover` | ARP lookup by MAC (pure read, no packets) |
| `GET /recordings`, `/r/<name>` | saved recordings |
| `POST /record/start` `{mode: raw\|frames}` · `/record/stop` · `/convert` | recorder |

## Why `/mjpeg` exists

The camera (DCS-930L, firmware 1.12) sends
`Content-Type: multipart/x-mixed-replace;boundary=--video boundary--` — an **unquoted boundary
containing spaces**. Browsers scan JPEG SOI markers, so `/stream` renders fine in `<img>`, but a
demuxer parses the boundary parameter only to the first space and then reports
`Invalid data found` (VERIFIED: `ffprobe -f mpjpeg` against the camera directly, and against
`/stream`). `/mjpeg` re-emits each frame with a per-part `Content-Length` and a boundary without
spaces, which is what players expect:

```
ffprobe -f mpjpeg http://127.0.0.1:8788/mjpeg
  codec_name=mjpeg  width=320  height=240  pix_fmt=yuvj422p
```

## Configuration

`/root/camview/config.json` → `{"mode": "auto", "host": "<ip>", "mac": "<camera mac>"}`
`CAM_USER` / `CAM_PASS` env (default `admin` / blank on this camera — a security flag, not
changed). Runtime host change: `POST /config` (never restart-pinned values).

## Defects fixed here (all VERIFIED by running)

`wiki/DEFECT-69-CAMVIEW-COLD-CACHE-AND-MISSING-STATUS-20261212.md`
cold-ARP read as absence · documented `/status` route missing · duplicate `camera_base_url()` ·
unparseable camera boundary (this README).
