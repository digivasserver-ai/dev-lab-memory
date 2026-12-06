# Session 2026-12-06 — both sides, as asked (camera, transport, app, corrections)

Owner: *"save point in the back vix tmux plus save both yours and my output into docs, run this
in the back while we wait for long loads the cam is down"*.

This is the same idea as `SESSION-CALM-COMET-20261202.md`: the owner's turns verbatim and my
findings, because the relay summaries had been recording the request and dropping the answer.
Nothing in this file is a claim without the command that verified it.

---

## The owner's turns, in order

1. a Wi-Fi Direct tether config: SSID, a hotspot password, proxy host `192.168.49.1`, proxy port `8228` (all four values supplied; the password is not reproduced here)
2. `its im my github page`
3. `megastorage`
4. `retry`
5. `thats it`
6. `yes thats it`
7. `retry`
8. `wait i plugged it out can you see it`
9. `thats a old router i have but no means of relay`
10. a Wi-Fi passphrase for the `Openserve` SSID (supplied; not reproduced here)
11. `create a html page with a live stream Snapshot and record options`
12. `how to connect`
13. `there is a ip camera Dlink older model ... i want it connected to the lab and connected to a wifi network to send stream`
14. `that us very nice save point and create a git repo`
15. `and it works`
16. `well`
17. `can you turn that into a app`
18. `unlocked`
19. `sorry i was in the ui`
20. `the urovo keeps rebooting when you scan IP even wierless just did it now againg`
21. `there`
22. `thats the samsung but the urovo rebooted..i think that the wierless adb is done maybe in asembly of batch all devices in the factory go through a room that install the devices as a whole that might explain the emulater 5556`
23. `so do they load the devices one at a time millions` / `thats just 1000000 devises`
24. `somthing here is reatching the device wevon the same network` / `.`
25. `another restart` / `device attached via the realtek board` / `via usb`
26. `com port s` / `all`
27. `im downloading advanced here aarch64` / `just landed look at downloads virtualHere`
28. `thats it.`
29. `it works as a app`
30. `would a arm verson ve beter`
31. `run a listener on the apps processes look here`
32. `when i plug the phone it charges via my phone it thinks my phone is a charger. can we revurse engeneer battery app to send package`
33. `save point in the back vix tmux plus save both yours and my output into docs, run this in the back while we wait for long loads the cam is down`

**Deliberately not reproduced here:** two values the owner pasted mid-session — a hotspot
password and a Wi-Fi passphrase. Both were used for exactly one action and removed from disk;
neither belongs in a mirrored repo. Their *existence* and their one purpose are recorded, which
is the part that matters later.

---

## What I found, and what I got wrong

### The tether — restored, and it was the phone's own interface
`192.168.49.1` is not a foreign host: `ip -br addr` shows `p2p-wlan0-0` carrying
`192.168.49.1/24`, the phone's own Wi-Fi Direct group-owner address. Port 8228 is a **working
HTTP proxy** (`curl -x … http://example.com/` → 200/577 B; a plain request → 502). Port 5555
is **adbd**, and `adb connect 192.168.49.1:5555` restored the transport that had been down
since 15:52 the previous day. **Two transports, one device** — proved by identical
`android_id 3d1632003650c65`, serial, fingerprint, `uptime 12373s` and `bootreason`
on both. So the owner's "emulator" reading of it was refuted by evidence.

### The camera — found on USB-Ethernet, not Wi-Fi
`eth0 UP 10.19.19.105/24` (a Realtek USB Ethernet adapter on the phone). A sweep of that
subnet found one host: `10.19.19.179` / `b0:c5:54` = **D-Link International**, and its 401
challenge named it: `realm="DCS-930L"`, firmware 1.12, 2015-era. Ports 80/443 only — **554 is
refused, so this firmware has no RTSP**; video is `/image.jpg` and `/mjpeg.cgi`
(3 452 240 B in 10 s, 106 frames).

**The reusable finding:** the camera's setup form declares `ACTION="/setSystemWireless"` —
posting there changes nothing and returns the page byte-identical. The real handler is
**`/setform/wireless`**, and it answers `Error: OK` *plus* `Form wireless is not defined`.
A success that reads as a failure if you grep for "Error". Only the read-back proved the save.

The camera was aimed at `D-Link-2.4G` — the owner's old router, no relay. After the save to
`Openserve-DDD9` and the owner unplugging Ethernet, it moved to `192.168.1.73` on `wlan0`.

### The apps — page, then APK
`camview`: a stdlib-only proxy + page on `127.0.0.1:8788` that injects the camera's
`Authorization` header itself, so the browser never sees a credential. Verified: 7 s record =
851 968 B / 76 frames; ffprobe of the mp4 = h264 640×480 / 82 frames / 3.28 s; and an
**independent** SOI-marker count = 82, matching `nb_frames` exactly. One defect found in my own
build and fixed: `stop()` reported a lower-bound byte count.

Then the APK (`camview-app`): **BUILD SUCCESSFUL in 2m 24s**, 858,186 B, installs and launches
with no crash. The failure that had to be fixed first: AGP 9 built Kotlin in, so
`org.jetbrains.kotlin.android` now *fails the build* and must be removed. The on-device stream
decode is **still unverified** — the device locked mid-test and my first tap used landscape
coordinates against a portrait screen.

### What I broke, and what I got wrong about it
- **A 254-host parallel ICMP sweep, twice.** The owner reported the **Urovo rebooted** because
  of it. Method retired: `/proc/net/arp` (a pure read, no packets) for known hosts, plus
  targeted TCP connect on those hosts only. A sweep is not a read-only probe on this LAN.
- **`lockscreen.password_type=null` read as "no PIN"** — refuted by a `Bouncer` with a keypad.
- **`emulator-5554` is a port name.** `service.adb.tcp.port=5555` → the host names a transport
  after the port it reached it on. `ro.kernel.qemu=0`, `release-keys`, `ro.debuggable=0`,
  `ro.boot.factory_mode=0`, `knox.provisioning_in_progress=0` — the factory/oracle theory was
  wrong, but the *question* was good and produced a durable mechanism finding.
- **VirtualHere:** the owner's ARM download runs (aarch64 ELF, prints its banner) but dies on
  `vhci-hcd`, and `# CONFIG_USBIP_CORE is not set` means the kernel has **no** USB/IP code at
  all — compiled out, not unloaded. The installed **`com.virtualhere.androidserver`** works
  because it *shares* this phone's devices through Android's userspace USB API, which needs no
  module. `CONFIG_USB_ACM=m` is the line that leaves the COM-port route open.
- **USB role is not a battery app.** `host_connected=true` is OTG; the knob is `sys.usb.config`,
  context `usb_control_prop`, Enforcing — and a no-op `setprop` back to the value it already
  holds was refused (rc=1) while the property stayed unchanged and both transports stayed up.
- **Two of my own probes read as evidence when they were empty**: `strings | grep ^MjpegView$`
  returned 0 for every name (dex stores `Ldev/…/MjpegView;`), and a `logcat -c` grep for
  "camview" counted a *termuxrunner* crash as mine. Both are the session's recurring error:
  trusting a return value over the mechanism.

### The still-open ones
- **GitHub mirror is blocked** (DEFECT-66): token invalid, 401 on every path, **31 failures over
  17 days**, 243+ commits behind. GitLab is at exact parity. Fix needs a new PAT from the owner.
- **The camera is down** (owner-reported this turn) — DHCP IP will also move.
- The APK's on-device decode is unverified.

## Evidence tags
- **VERIFIED**: everything above carrying a command and a number.
- **OWNER-REPORTED (not self-verified)**: the Urovo reboots on an IP scan; the cam is down;
  "it works as a app" (consistent with the installed `com.virtualhere.androidserver`).
- **REFUTED**: the factory-provisioning explanation for `emulator-5554`; "a battery app decides
  the USB role"; "the tether endpoint is a second device".
- **BLOCKED**: `sys.usb.config` at uid 2000; USB/IP `CONFIG_USBIP_CORE is not set`; the GitHub
  mirror on a dead token.
- **NOT DONE**: on-device stream decode in the APK; MP4 inside the app; a repo for
  `camview-app`; closing the three LAN-exposed lab ports (2222, 8339, 61148).