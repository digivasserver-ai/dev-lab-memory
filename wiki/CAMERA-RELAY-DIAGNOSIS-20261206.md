# FIXED — the camview relay now takes its camera host at runtime (2026-12-06)

The camera came back the same evening: **`eth0 UP 10.19.19.105/24`**, and
`/proc/net/arp` showing `10.19.19.179  b0:c5:54:02:f8:f0  dev=eth0`. It had moved
`wlan0 (192.168.1.73)` -> gone -> `eth0 (10.19.19.179)` inside one day. That is exactly the
instability that had quietly broken the relay twice already.

## What was wrong

The camera's address was pinned in **two** places, neither of which can follow a DHCP lease:

1. a hardcoded default in `server.py` — which I had removed, and then read the running
   process's *environment* to decide it was "aimed at nothing" (§CORRECTION above: the default
   lived in code, and the running process kept it);
2. a start-time environment variable — which requires a restart to change, and a restart is
   exactly what nobody does when a feed goes black.

Both failure modes were **silent**: the relay kept serving `200` on its page while every stream
and snapshot failed underneath.

## The fix

- `camera_host()` reads `config.json` first, then `$CAM_HOST`, and **missing is an error the
  caller reports** — no empty host, no silent mis-aim.
- `GET /config` shows the current host; `POST /config {"host": "..."}` changes it **at runtime**.
- The page has a **camera field with a "set & reload" button**, so a moved camera is a
  five-second edit in the browser, not a restart of anything.
- A camera that is down now answers `502` with the host named in the message, instead of
  producing an opaque traceback or a hang.
- The default placeholder on the page is `10.19.19.179`, and the panel text says plainly that
  the camera moved eth0 -> wlan0 -> eth0 in one day.

## Verified after the change (each line is a live call)

```
GET  /                                  200, 9 653 B  (the patched page, served per-request)
GET  /config                            {"ok": true, "host": "10.19.19.179", "configured": true}
POST /config {"host":"192.168.1.73"}    {"ok": true, "host": "192.168.1.73"}   <- followed
POST /config {"host":"10.19.19.179"}    {"ok": true, "host": "10.19.19.179"}   <- and back
GET  /stream                            200 multipart/x-mixed-replace, 1 441 792 B in 12 s
POST /snap                              200, 12 826 B, sha 899541d2bfb8e565
/stream with a deliberately dead host   502, host named in the message
```

The stream surviving a host switch-and-switch-back is the part that matters: it proves the
address really is runtime state now, not a value frozen at start.

## Still open

- **Not supervised.** The relay is a plain `nohup` process (pid 22438); nothing restarts it if
  the proot dies. Adding it to `loop_watchdog.sh` needs a daemon restart, and a running daemon
  keeps its old in-memory `SVC_TABLE` — the trap that once cost 30 minutes.
- **The camera's own address is still DHCP.** The relay now follows it, but nothing pins it. A
  DHCP reservation on whatever serves the lease would remove the whole class of problem.
- `recordings/` still has no retention policy.

## Evidence tags

- **VERIFIED** (2026-12-06, live): `eth0 UP 10.19.19.105/24`; ARP `10.19.19.179 b0:c5:54
  dev=eth0`; camera `/image.jpg` 200/6 239 B and `/mjpeg.cgi` 200/1 317 055 B in 20 s; every
  line of the endpoint table above; the 502-on-dead-host behaviour; `ast.parse` on the patched
  server and the page; one relay process.
- **CLOSED**: the silent-mis-aim defect.
- **DEFECT found and fixed while patching**: my first patch left the startup `print()`
  referencing the removed `CAM_HOST` name, so the server would not start at all — caught by
  running it, not by reading it.
