# Screen share — live MJPEG (PNG) view of the lab phone (built + verified 2026-11-30)

Closes the live half of F-060: stills and recordings already worked, live mirroring did
not. There is **no scrcpy in this proot** and **no display**, but `adb exec-out
screencap -p` works, so the honest live equivalent is a multipart MJPEG server that any
browser can watch with nothing installed on the viewing device.

## What was built

`/root/screenshare/screenshare.py` — stdlib only, signal-36 trapped, bounded.

| endpoint | behaviour |
|---|---|
| `/stream` | `multipart/x-mixed-replace`, PNG frames at `--fps` |
| `/snapshot.png` | single current frame (also `--once` for a file, no server) |
| `/health` | `{"ok", "frames", "errors", "last_frame_age_s"}` |

## VERIFIED (each line a command that was run)

| check | result |
|---|---|
| capture primitive | `adb exec-out screencap -p` → valid **PNG**, 1080x2340 RGBA, ~312 KB |
| single frame | `--once` → 295,742-byte valid PNG |
| live server | pid 20028, `curl /health` → `{"frames": 51, "errors": 0, "last_frame_age_s": 0.3}` |
| stream framing | first bytes `--frame\r\nContent-Type: image/png\r\nContent-Length:` |
| snapshot over HTTP | 307,774-byte / 336,889-byte valid PNG |
| **LAN without token** | **http 403** — refused by code |
| LAN with token | valid PNG over `192.168.1.62` |

## Two bugs and two traps, recorded because each cost time

1. **`screencap -p` emits PNG, not JPEG.** My first frame check tested for JPEG magic
   (`\xff\xd8`) and rejected every capture as corrupt. Verified the real magic
   (`89 50 4e 47`) and switched the content type. The device is fine; my assumption was
   wrong.
2. **`pkill -f 'screenshare.py --port 8091'` killed the shell that ran it** — the
   documented self-match trap (exit 143 / SIGTERM). Process state was then confirmed by
   *connecting* to each port instead of by pattern, which is the reliable way here.
3. **Loopback is not private in this lab** (proved earlier tonight: the proot and the
   phone share one loopback), so `127.0.0.1` is not an exposure *of the LAN* — but it
   does mean any app on the phone with `INTERNET` can reach the stream. Hence the
   default is loopback and **`--lan` refuses to start without `--token`**, and every
   request then needs `Authorization: Bearer <token>` (403 otherwise).

## Usage

```
/root/bin/python3 /root/screenshare/screenshare.py                 # 127.0.0.1:8090, no LAN
/root/bin/python3 /root/screenshare/screenshare.py --lan --token T # LAN 0.0.0.0:8090, token-guarded
```

Watch at `http://127.0.0.1:8090/stream` from a phone browser (works because of the
shared loopback), or on the LAN with the token. A live instance was left running on
loopback; **the LAN form was tested and then stopped** — it is not left running, because
widening a phone screen to the LAN is the owner's call, not the tool's.

## The owner's framing, recorded as stated (2026-11-30)

"that state of android in http is vurtulisation from here off here" — i.e. **the Android
state exposed over HTTP is a virtualisation of this phone: it runs *from here*, off
*here*.** That is an accurate description of what now exists, and it is worth writing down
because it reframes the exposure list:

- the phone is no longer reachable only as a handset. Its screen, its file tree and its
  shell are all reachable as network objects (`/stream`, AnExplorer's web servers, SSH
  2222), so the device has an off-device *virtual* presence while the physical device
  never moves;
- that presence is **not symmetric in safety**: the lab's own services are loopback, the
  screen share is token-gated and measured 403 without the token, but three wildcard
  listeners (8080, 8770, 2222) are reachable from the LAN with no token at all. The
  virtualisation exists; the *gate* on it does not, for those three;
- practical consequence: the phone's effective attack surface is now the LAN's, not the
  desk's. Anyone on 192.168.1.x can enumerate the three open ports without any
  credential from the owner.

This framing was written to the shared card at `/sdcard/DevLab-State/ANDROID-STATE-20261130.md`
(48 lines, VERIFIED, deliberately containing no token value — that stays in the proot at
`/root/screenshare/token.txt`, mode 600, never in shared storage).
