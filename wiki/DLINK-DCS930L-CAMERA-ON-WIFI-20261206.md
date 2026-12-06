# The D-Link DCS-930L camera: found, joined to Wi-Fi, and streaming (2026-12-06)

Owner ask: *"there is a ip camera Dlink older model ... i want it connected to the lab and
connected to a wifi network to send stream."* Done, verified by reading state back at every
step. The passphrase was used for exactly one POST and is **not** recorded here.

## 1. Discovery - it was on the phone's USB-Ethernet adapter, not the Wi-Fi

`ip -br addr` on the device shows **`eth0 UP 10.19.19.105/24`** - a USB Ethernet adapter is
attached to the phone. A ping sweep of that subnet produced exactly one host:

```
10.19.19.179   b0:c5:54:02:f8:f0
```

The OUI `b0:c5:54` resolves to **D-Link International** (macvendors API), and the camera's
own 401 challenge names the model: `WWW-Authenticate: Basic realm="DCS-930L"`.

| fact | value |
|---|---|
| model | **D-Link DCS-930L** (WIRELESS INTERNET CAMERA) |
| firmware | **1.12**, assets dated `cidx=1.122015-02-03`, `Server: alphapd`, clock reads Jan 1 2015 |
| MAC / OUI | `b0:c5:54:02:f8:f0` = D-Link International |
| open ports | **80 and 443 only** (a full 1-1024 + common-high scan found nothing else) |
| login | **admin / (blank)** - the factory default, still set |

## 2. The stream endpoints (RTSP is NOT how this firmware serves video)

`rtsp://<ip>:554` is **refused** - the DCS-930L on firmware 1.12 has no RTSP server
running. The video is served over HTTP instead:

```
still        : http://<ip>/image.jpg          200 image/jpeg, 32 267 B (valid FFD8..FFD9)
live         : http://<ip>/mjpeg.cgi          200 multipart/x-mixed-replace
NOT FOUND    : /video.mjpg  /video.jpg  /cgi-bin/video.jpg  /snapshot.jpg  -> 404
```

Measured over Wi-Fi: **3 452 240 bytes in 10 s = ~345 KB/s, 106 frames (≈10.6 fps)** in
that 10-second capture.

## 3. The save endpoint - the form's ACTION is a decoy

This is the reusable finding. `wireless.htm` declares:

```html
<FORM ACTION="/setSystemWireless" METHOD="POST">
```

**Posting there changes nothing** - the page is returned byte-identical. The error only
appears once you probe further:

```
Error: File Not Found
getfile: Cannot open URL(/etc_ro/web/setform/setSystemWireless,No such file or directory)
```

The server maps `setSystem*` POST URLs into `/etc_ro/web/**setform**/`, and GET paths are
lower-cased before lookup. The handler that *works* is the page's own basename:

| endpoint | result |
|---|---|
| `/setform/wireless` | **`Error: OK`** - the real handler |
| `/setSystemWireless` (POST, as declared) | silent no-op, page returned byte-identical |
| `/cgi-bin/...`, `/setSystemWireless.cgi` | `Error: File Not Found` |

Note the success reply is itself a trap: **`Error: OK` + `Form wireless is not defined`**.
A script that grepped for "Error" would conclude failure. Only reading `wireless.htm` back
proved the save: `SSID` became `Openserve-DDD9`, `WEPEncryWay=4` (WPA-PSK/WPA2-PSK) selected,
and `PreSharedKey` populated.

The full POST body used: `WirelessDisable=0` (enable) `SSID` `ConnectionMode=0`
(infrastructure) `WEPEncryWay=4` (WPA-PSK/WPA2-PSK) `AuthenticationType=2` (both)
`PreSharedKey` `WirelessChannel=0` (auto - the channel select's last option is `value=0`)
`TxRateSel=0` `BeaconInterval=100` `Preamble=0` `ConfigSystemWireless=Save`, plus the form's
hidden defaults (`WEPEncryption=4`, `WEPKeyFormat=0`, `WEPKeyLen=1`, `TxKey=1`,
`TransmissionRate=0`).

## 4. The move to Wi-Fi

The camera had been configured for `D-Link-2.4G` - the owner's **old router, which has no
relay** (it is off/out of range; a phone-side scan sees only `Openserve-DDD9`). The ONT at
`192.168.1.254` exposes no web UI (ports closed, HTTP 000), so there was no WPS shortcut and
the SSID/password route was the only one.

After the save and the owner unplugging the Ethernet cable, a fresh ARP sweep of
`192.168.1.0/24` found it on **`192.168.1.73`** (same MAC, now via `wlan0`), `eth0` went
DOWN, and `10.19.19.179` stopped answering - the camera is wireless-only as intended.

## 5. Security findings (this is a security lab, so they matter)

1. **The default administrator password is still blank.** Anyone on `Openserve-DDD9` who
   reaches `192.168.1.73` can open the camera's setup pages and change its configuration,
   including where it points and who it streams to.
2. **Basic auth is plaintext over HTTP.** The 401 challenge is `Basic realm="DCS-930L"`;
   the credentials and the video traverse the LAN unencrypted.
3. **The camera's own network page still holds a static `192.168.0.20/255.255.255.0`** with
   DNS `100.100.100.100`, while `IPAddressMode=4` is checked. It is currently on DHCP at
   `.73`, but that static block is a future trap: if the mode flips, the camera moves to a
   different subnet and becomes unreachable from this LAN.
4. **2015 firmware, no updates.** `alphapd`, `cidx=1.122015-02-03`. Anything fixed in this
   camera since 2015 is absent.

None of these were changed - the owner asked for connectivity, and changing the admin
password is a state change with its own recovery risk (a forgotten password on a screenless
camera means a factory reset). Flagged, not done.

## 6. Honest state

- **The camera is connected to the lab** (reachable at `192.168.1.73` from this layer) and
  **connected to a Wi-Fi network** (`Openserve-DDD9`) and **it streams** (`/mjpeg.cgi`,
  verified 10 s / 106 frames, and `/image.jpg` for stills).
- **NOT DONE**: setting an admin password; TLS on the camera; any recording or
  motion-detection pipeline; a stable IP (DHCP will move it); removing the stale
  `192.168.0.20` static block.
- **The passphrase is deliberately absent** from this doc and from the repo. It was written
  to a mode-600 temp file, passed to `curl --data-urlencode PreSharedKey@file`, and the file
  was removed - so it never appeared on a command line or in the log.
- **INCONCLUSIVE**: whether the camera is reachable from the internet side (only the LAN was
  tested), and what `IPAddressMode=4` actually selects on this firmware.

## Evidence tags

- **VERIFIED** (2026-12-06, live): `eth0 UP 10.19.19.105/24`; the sweep's single host
  `10.19.19.179` with MAC `b0:c5:54:02:f8:f0`; `realm="DCS-930L"`; `Firmware version: 1.12`;
  ports 80/443 open and 554 refused across a full scan; `image.jpg` 200/32 267 B/valid JPEG;
  `mjpeg.cgi` 200/multipart, 3 452 240 B in 10 s, 106 frames; the byte-identical page proving
  the POST no-op; `Error: OK` from `/setform/wireless`; `SSID=Openserve-DDD9` and `PSK` set on
  read-back; the ARP entry `192.168.1.73 b0:c5:54:02:f8:f0 ... wlan0`; `eth0 DOWN` and
  `10.19.19.179` unreachable after the unplug.
- **RECORDED**: the owner-supplied SSID and the fact a passphrase was supplied; the old
  router's `D-Link-2.4G` SSID from `wireless.htm`.
- **DEFECT-class finding**: the `setSystemWireless` ACTION is a decoy; the working path is
  `/setform/<page>`.
- **NOT DONE / DEFECT (the camera's own)**: blank admin password, plaintext Basic auth, 2015
  firmware, stale static-IP block.
