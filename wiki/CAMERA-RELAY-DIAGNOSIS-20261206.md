# The camera relay is healthy; the camera is unreachable, and EHOSTUNREACH says why (2026-12-06)

Owner: *"take a look into the camera relay"*. The relay is fine. The camera is not, and the
error names the mechanism exactly.

## What the relay is doing correctly

`camview` (pid 27881) has been up **4 h 31 m**, serves its page at `200`, and `/status`
reports the fault honestly instead of writing a fabricated row:

```json
{"active": false, "mode": "raw", "file": "cam_20261206_164531.mjpg",
 "bytes": 0, "seconds": 0.0, "frames": 0,
 "error": "URLError: <urlopen error [Errno 113] No route to host>"}
```

The `BrokenPipeError` in its log is a browser closing the stream mid-transfer — expected,
handled, not a defect.

## What is actually wrong

The phone's ARP entry for the camera:

```
$ cat /proc/net/arp | grep 192.168.1.73
192.168.1.73   0x1   0x0   b0:c5:54:02:f8:f0   *   wlan0
                      ^^^^
```

**Flags `0x0` = incomplete.** The MAC is still recorded, but ARP resolution has *failed*. The
kernel cannot deliver to an on-link address it cannot resolve, so every connect returns:

```
192.168.1.73:80  -> OSError, errno 113 EHOSTUNREACH
192.168.1.73:443 -> OSError, errno 113 EHOSTUNREACH
```

**`EHOSTUNREACH` is not "the camera refused".** It is "the phone could not find it on the
wire at all" — no ARP reply, so no MAC, so no frame to send. That is a strictly stronger
statement than a timeout, and it is the difference between *unresponsive* and *absent*.

The contrast confirms it is the camera and not the phone or the AP: **9 other hosts resolve
completely** on the same `wlan0` right now.

## Why the MAC is still there at all

The entry survives the camera's disappearance because the kernel keeps the last resolved MAC
and marks the state failed rather than deleting it. So the presence of `b0:c5:54` in the table
is evidence the camera *was* at `.73` — it is not evidence it is there now. **A stale ARP entry
is a memory, not a liveness signal.**

## It did not come back

A 60-second passive watch (ARP read only, no packets sent — the ping sweep that rebooted the
Urovo is retired) showed the entry unchanged at `0x0` throughout. So it is not a transient drop.

## What would bring it back

The camera is a DCS-930L on DHCP; `.73` was a lease it no longer holds or it is powered off.
The two ways back, both owner-side:

1. **Power-cycle the camera** — it will re-associate and take a (probably different) lease.
   I can then watch ARP passively and find the new address without sweeping.
2. **Check the router's lease table** — the ONT at `192.168.1.254` exposes no web UI, so this
   one needs whatever device is actually routing DHCP.

No sweep will be used, under the Urovo rule the owner supplied (*"its each time a new device
enters the network"*) — a 254-host sweep is exactly a mass new-device event.

## Evidence tags

- **VERIFIED** (2026-12-06, live): camview pid 27881, uptime 4 h 31 m, page 200; `/status`
  error `[Errno 113] No route to host`; ARP entry `192.168.1.73 0x1 0x0 b0:c5:54:02:f8:f0
  wlan0`; TCP 80 and 443 both `EHOSTUNREACH`; **9 complete ARP entries** on the same interface;
  the 60-second passive watch unchanged at `0x0`.
- **DEFECT (the camera's, not the lab's)**: not answering ARP — powered off, or moved off
  `.73`.
- **REFUTED**: any reading of the relay as the failing component, and any reading of the stale
  ARP entry as liveness.
- **INCONCLUSIVE**: whether the camera is off or has a new lease. What settles it: power-cycling
  it and watching ARP, or reading the DHCP lease table from whatever is actually serving DHCP.
