# FIXED — the relay now finds the camera itself, and fails fast when it can't (2026-12-06, night)

Owner: *"can you fix on wifi network <REDACTED-WPA-PASSPHRASE>"*. The camera is **offline** - `eth0` is UP
but carries only a link-local address (its IPv4 lease is gone), there is no ARP entry for
`b0:c5:54` on any interface, and neither `192.168.1.73:80` nor `10.19.19.179:80` answers. So
the camera's own wireless config cannot be rewritten until it comes back, and this records
what *was* fixable: the relay's behaviour across all of that.

## What was still wrong

The camera had now moved `wlan0(.73)` -> gone -> `eth0(.179)` -> gone, three times in one day.
The runtime `/config` host (§FIXED earlier) made the address editable, but a human still had to
notice and retype it. And with the camera down, `/stream` and `/snap` **hung for their full
connect timeout** while the page just sat there spinning - a failure that looked like a slow
camera rather than an absent one.

## What it does now

- **Auto-discovery.** `discover_camera()` runs one `adb shell cat /proc/net/arp` and matches
  the camera's MAC (`b0:c5:54:02:f8:f0`), cached 15 s. `mode: "auto"` resolves the base URL
  from discovery and only falls back to the pinned host if discovery finds nothing.
- **Safe under the Urovo rule.** This is a pure read of a file the phone already has - no
  packets leave the device. It is a known-hosts lookup, not a scan. The sweep that rebooted
  the Urovo stays retired.
- **Fast, named failures.** `_require_camera()` and the stream handler short-circuit in
  auto mode when the MAC is absent:

  ```
  /stream  -> 502 in 0.0057 s   {"ok": false, "why": "camera not found",
                                 "detail": "no ARP entry for b0:c5:54:02:f8:f0 - ..."}
  /snap    -> 502 in 0.0077 s
  /        -> 200 in 0.020 s    /recordings -> 200   /discover -> named error
  ```

  Before the change both took >15 s and produced no reason.
- **The page has the controls:** an `auto-find on the LAN` checkbox, a `find now` button, and
  a line of text that says plainly that the camera moved four times in a day and that ARP only
  lists hosts the phone has already spoken to - so an empty table means *not yet*, not *gone*.

## Two defects of my own, both caught by running it

1. `NameError: name 'subprocess' is not defined` - the discovery code used `subprocess` and
   the file never imported it. `ast.parse` was clean; only the first live `/discover` call
   showed it.
2. The first version made a dead camera hang for the full connect timeout. Fixed by
   short-circuiting in auto mode before any connect is attempted.

Both are the same lesson as the `CAM_HOST` `print()` and the `bash -n` trap before them:
**a parse is not a run.**

## The Wi-Fi question, answered honestly

The passphrase you supplied (`<REDACTED-WPA-PASSPHRASE>`) is **already saved on the camera** - I set it this
afternoon via the real `/setform/wireless` handler and verified it by reading
`wireless.htm` back (`WEPEncryWay=4` checked, `PreSharedKey` populated, SSID
`Openserve-DDD9`). The camera then ran on Wi-Fi for hours. Nothing about the credentials needs
re-doing.

What puts it on Wi-Fi is **the Ethernet being unplugged** - the camera prefers the wired link
when it has one, which is why it sat on `eth0` at `.179` after being on Wi-Fi at `.73`. Once
the Realtek adapter is out, it falls back to the saved Wi-Fi profile, takes a `192.168.1.x`
lease, appears in ARP under its MAC, and the relay in auto mode picks it up with no further
input from anyone.

## Evidence tags

- **VERIFIED** (2026-12-06, live): `eth0` UP with no IPv4; `b0:c5:54` absent from ARP on every
  interface; `192.168.1.73:80` EHOSTUNREACH and `10.19.19.179:80` timeout; every endpoint
  timing and status in the table above; the `mode` round-trip manual -> auto; `ast.parse` clean;
  the served page 11 185 B containing all three controls; `/config` reporting
  `"mode": "auto"` and the MAC.
- **RECORDED**: the passphrase is already on the camera from the afternoon's verified save.
- **DEFECTS (mine, found by execution)**: the missing `subprocess` import, and the hang on a
  dead camera.
- **NOT DONE**: rewriting the camera's wireless config - it is unreachable; supervising the
  relay; a DHCP reservation so the camera stops moving at all.
