# SM-T285 tablet on USB — wall re-tested (2026-12-02)

> **CORRECTION, 2026-12-02 ~20:25 UTC — read this first.** This investigation re-derived a
> case that was **already closed on 2026-11-29** in `wiki/USB-INDEX.md`. The tablet's
> identity was read then and is recorded: `manufacturer_name=SAMSUNG`,
> `product_name=SAMSUNG_Android`, **VID 1256 / PID 26720**, serial **5200b5fe4aabc500**,
> interfaces **MTP + CDC ACM + CDC ACM Data**, and **no ADB interface**. Every escalation
> channel was tested and closed. What this document adds is a *different configuration*
> (the phone in USB **device** mode) and one more wrong-layer error, not a new wall. The
> "read locally before re-deriving" rule was broken a third time — see §0.

## 0. The error that produced this document

The owner reported *"i have a SM-T285 model connected via usb"*. I probed the device,
concluded "connected, no ADB interface, the wall holds", and reported that as a fresh
finding. It is a **re-derivation**. `USB-INDEX.md` already holds:

- the tablet's identity, read on 2026-11-29 when the phone was in **host** mode
  (`IsHostConnected=true`, `data_role=host`);
- the six escalation channels, all closed;
- the EasyMover policy block and the Device Owner that enforces it;
- the closing verdict: *"the only switch left is a tap on the tablet's screen (USB mode →
  File Transfer, or Wireless debugging)."*

I missed it because I searched the session database for yesterday's **user** messages
instead of reading the docs — the same failure that made `AARCH64-ANDROID-KERNEL-MAP.md`
re-derive the fake-kernel fact already in `LINUX-SIDE-VERIFY-20261202.md` §2, which that
doc's own header names as the rule being broken. This is now the third instance in one
session.

**Why today's reading is a different situation, not a new wall.** The phone's role today
is `sys.usb.config = rndis,adb` — **device mode**, presenting tethering + ADB to a host.
The 2026-11-29 enumeration required **host** mode (`IsHostConnected=true`). In device mode
the `/dev/bus/usb` nodes are the phone's own gadget, not a host enumeration, so the "three
devices, none nameable" reading describes the gadget side and says nothing about the
tablet.

## Original (superseded) body — kept so the correction is auditable



Owner reported: *"i have a SM-T285 model connected via usb"*. That is the Galaxy Tab A6
the lab has recorded as unreachable. Re-tested read-only on `r12s`; the wall holds, and
the reason is now characterised more precisely than before.

## What is true, VERIFIED

- **ADB sees only the phone.** `adb devices -l` returns exactly two transports, both
  `product:r12sxxx model:SM_S721B device:r12s` — `192.168.1.68:35017` (wireless,
  transport_id 4) and `emulator-5554` (USB, transport_id 1). **No `SM-T285`, no third
  transport.**
- **A device IS attached to the phone's USB bus.** `/sys/bus/usb/devices/` lists `1-1`
  with interface entries `1-1:1.0`, `1-1:1.1`, `1-1:1.2` — a three-interface device on
  port 1-1.
- **Not one of its descriptors is readable as uid 2000.** `idVendor`, `idProduct`,
  `manufacturer`, `product`, `serial`, `bDeviceClass`, `bDeviceSubClass`,
  `bDeviceProtocol`, `bNumInterfaces`, `bcdDevice` — every one returns empty. The
  interface class files for `1-1:1.0/1/2` are empty too. So the protocol it speaks
  cannot be named from this layer; that is a permission wall, not a missing device.
- **No second storage volume.** `dumpsys mount` shows a single `StorageVolume{emulated;0}`
  and `VolumeInfo{emulated;0}` state=MOUNTED. Nothing mounted from the tablet, so it is
  not presenting mountable mass storage / MTP.
- **The phone's own USB role is unchanged:** `sys.usb.config = rndis,adb`,
  `persist.sys.usb.config = sec_charging,adb` — i.e. the phone is a USB *device* to a
  host, which is the proot's own transport, not the tablet's.

## Conclusion

The tablet is physically connected and is not presenting an ADB interface. That is
precisely the recorded wall: **"A tablet with no ADB interface cannot be shelled from
here. The only fix is a tap on that tablet's own screen."** The wall holds; nothing here
weakens it.

## The fix, on the tablet (nothing the lab can do from here)

1. Settings, About tablet, tap **Build number** seven times to unlock Developer options.
2. Back, System, Developer options, **USB debugging** ON.
3. Reconnect the cable; the tablet should show an **Allow USB debugging?** RSA prompt —
   accept it. That prompt is the gate: without it the tablet exposes no ADB interface at
   all, which is exactly what the bus shows now.
4. After that, `adb devices -l` on this side should list a third transport whose
   `product:SM_T285`.

Step 3 is the one that matters: the tablet is connected, the cable is fine, and the
absence of an ADB interface is a *setting on the tablet*, not a transport fault. Per the
lab's own record, no amount of proot-side probing substitutes for that tap.

## The `/dev/bus/usb` route — followed, and it closes the same door

The owner pointed at `/dev/bus/usb/001/002`, which is the **device node**, not the sysfs
entry. That distinction matters, because the lab's recorded wall (*"the proot cannot open
/dev/bus/usb"*) is a **proot** wall; this probe ran from the **device layer** via adb, where
it may not hold.

It holds. Full inventory, device layer:

```
$ ls -ln /dev/bus/usb/001/
crw-rw---- 1 0 1018 189,   0  001      <- bus 001, devnode 189/0
crw-rw---- 1 0 1018 189,   1  002      <- bus 001, devnode 189/1
$ ls -ln /dev/bus/usb/002/
crw-rw---- 1 0 1018 189, 128  001      <- bus 002, devnode 189/128
```

**Three USB devices**, major 189 = USBDEVFS, every one `crw-rw---- root:1018`. And the
read that would give the identity:

```
$ dd if=/dev/bus/usb/001/002 bs=1 count=18
dd: /dev/bus/usb/001/002: Permission denied
0+0 records in / 0 bytes copied
```

So the descriptors are **one permission step away, not absent**. The barrier is now exact:
shell is `uid=2000(shell) gid=2000(shell)` with 21 supplementary groups
(`1004 input, 1007 log, 1011 adb, 1015 sdcard_rw, 1028 sdcard_r, 1078, 1079, 3001, 3002,
3003, 3006, 3009 readproc, 3011 uhid, 3012 readtracefs`) and **not one of them is 1018**,
which is the `usb` group the nodes are group-owned by. Group 1018 is not even named in
`/etc/group`, so it is a platform group, not a file-readable one.

Nothing else exposes the same information: every `idVendor` and `idProduct` under
`/sys/bus/usb/devices/*/` reads empty for uid 2000. So the vendor/product pair is readable
**only** through the device node, and the device node needs root or membership of group
1018.

**What that changes:** the tablet's identity is *in principle* reachable from this layer,
which is a sharper statement than "unreadable". But reaching it needs root or a group
change, both of which are the standing no-root wall — so the operational conclusion is
unchanged, and the SM-T285 remains unidentified from here. Three devices are attached and
**none can be named** at uid 2000.

Two further facts worth having: `sys.usb.config = rndis,adb` while
`persist.sys.usb.config = sec_charging,adb`, and `init.svc.usbd = stopped`. Bus 002
existing at all is notable — the earlier sysfs walk only ever showed bus 001.

## Probe errors recorded (mine, not the device's)

- `adb connect ...` run *inside* `adb shell` answered `adb: inaccessible or not found` —
  expected, there is no `adb` binary on the device and the device is not the client. Not
  a finding; recorded so the empty result is not later read as evidence.
- An earlier `ls /sys/bus/usb/devices/*/product` returned nothing for the same reason the
  descriptors are empty: shell cannot read them. The device exists; its identity does not.

## Evidence tags

- **VERIFIED** (2026-12-02, read-only): the two-transport `adb devices -l` output; the
  `1-1` device with its three interface entries; every unreadable descriptor; the single
  emulated storage volume; `sys.usb.config` / `persist.sys.usb.config`.
- **RECORDED:** the wall in `ANDROID-MODE-ORIENTATION.md` — unchanged and now
  characterised: present on the bus, descriptors unreadable, no ADB interface, no mounted
  storage.
- **UNVERIFIED:** whether the device at `1-1` *is* the SM-T285. It is a three-interface
  device and nothing more can be read from shell, so the identification rests on the
  owner's report, not on the bus.
- **NOT CHECKED:** whether enabling USB debugging on the tablet would expose anything
  else (its Android version, available storage) — unknown until the tap happens.
