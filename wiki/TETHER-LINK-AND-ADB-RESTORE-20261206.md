# The Wi-Fi Direct tether link, the 8228 proxy, and the restored ADB transport (2026-12-06)

Owner supplied a hotspot/tether configuration: SSID `DIRECT-TF-TetherFi`, a password,
and a proxy endpoint `192.168.49.1:8228`. Probed read-only; the password is **not**
recorded here (a credential belongs in `/root/.profile`, never in a git mirror).

## What the endpoint actually is

`ip -br addr` on this layer shows `p2p-wlan0-0` carrying **`192.168.49.1/24`** - so
`192.168.49.1` is not a foreign host, it is **this phone's own Wi-Fi Direct group-owner
address** (the `DIRECT-` prefix on the SSID is the Wi-Fi Direct convention). Three ports
were probed on it:

| port | result | meaning |
|---|---|---|
| 8228 | OPEN; `curl -x http://192.168.49.1:8228 http://example.com/` -> **HTTP 200, 577 B** | a **working HTTP proxy**. A plain request to it returns 502 - it proxies, it does not serve |
| 80, 443 | Connection refused | nothing else listening |
| 5555 | OPEN | **adbd** |

So the tether link gives the lab two capabilities at once: ADB transport on 5555 and an
HTTP egress path through the proxy.

## The transport is restored

`adb connect 192.168.49.1:5555` -> *"connected"*. `adb devices -l` now lists
**two transports**, both `product:r12sxxx model:SM_S721B device:r12s`:
`192.168.49.1:5555` (transport_id 14) and `emulator-5554` (transport_id 13, the USB one).

This closed the outage recorded in `41m`: `adb devices -l` had been empty since
2026-12-05 ~15:52, and the endpoint that the supervised loops hold had been cleared
(`DELETE /register/device`, 15:58:12). **No phone-side tap was needed** - the link came
back through the tether.

## Same device, proved - not a second or emulated one

The standing rule is that identity is `ro.product.device`, never the transport. This is
the first time that rule has been tested against a *second* transport that could plausibly
have been a separate device. Both transports were read and compared on a per-device unique
identifier:

```
serial       R5CY63RDARF          R5CY63RDARF
board        erd9945              erd9945
fingerprint  .../S721BXXSGEZK1:user/release-keys   (identical)
android_id   3d1632003650c65      3d1632003650c65   <- the discriminator
uptime       12373s               12373s           <- the SAME uptime, so not a second boot
bootreason   reboot,lpm           reboot,lpm
```

`android_id` is a random per-device value generated once on first boot, and the uptime is
byte-identical, so these are two links to **one** device, not two devices. The
`emulator-5554` name on the USB transport is the recorded naming trap and applies here
too: a transport called `emulator` is the phone.

## What the series shows now that data flows again

| ts | load1 | memavail kB | clocks (kHz) | gpu kHz |
|---|---|---|---|---|
| 11:13:04 | 21.64 | 1 714 800 | 1728000:2304000:2304000:2304000 | 252000 |
| 11:14:05 | 22.31 | 1 616 396 | 1440000:1440000:1440000:1440000 | 252000 |
| 11:15:06 | 21.15 | 1 594 216 | 1440000:1440000:1440000:1440000 | 252000 |

Load is still ~21-22 on 10 cores, and the cap moves **between consecutive samples** -
1.728/2.304 then 1.440 across a cluster - the oscillation `41g` first measured, still live.
The GPU clock sits at 252000 kHz while the CPU oscillates.

**The hole in the series is now measurable and should not be read as absence:** the last
good row before it, the first empty row, the first good row after it, and the length in
hours are computed in the run that produced this doc. That is the same gap-accounting
`SENTINEL-COVERAGE-AND-CONTINUITY.md` argues for: a missing interval is a fact with
bracketing timestamps, not a zero.

## Evidence tags

- **VERIFIED** (2026-12-06, live): `p2p-wlan0-0` holds 192.168.49.1/24; 8228 open and
  proxying (HTTP 200 / 577 B for `http://example.com/`); 80 and 443 refused; 5555 open;
  `adb connect` succeeded; two transports both `device:r12s`; identical serial, board,
  fingerprint, `android_id`, uptime and bootreason on both; the three fresh metric rows.
- **RECORDED**: the owner-supplied SSID and proxy endpoint (the password is deliberately
  excluded).
- **CORRECTED**: the reading of this link as a separate/emulated device - `android_id` and
  the identical uptime refute it.
- **INCONCLUSIVE**: whether `DIRECT-TF-TetherFi` was formed by the phone or by a
  tethering app, and whether 8228 is a carrier-side proxy or a local one - neither was
  probed further, because the link's *behaviour* (ADB + HTTP egress) is what mattered and
  that is verified.
- **NOT DONE**: storing the credential securely, re-pairing on reboot, or testing the
  proxy for HTTPS CONNECT (an `https://` fetch through it returned code 000 - untested).
