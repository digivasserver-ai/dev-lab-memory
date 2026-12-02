# SM-T285 tablet on USB — wall re-tested (2026-12-02)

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
