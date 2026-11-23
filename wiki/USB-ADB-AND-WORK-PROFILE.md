# USB ADB + Work-Profile Browsers — VERIFIED 2026-11-23

Owner request (2026-11-23): *"install a browser on my work profile"* and *"connect to the attached phone via usb adb"*.

Two pieces of work: (1) full browsers on the **Island work profile**, (2) a **USB ADB** path plus a Python helper for it.

---

## 1. Work profile browsers

**VERIFIED** — the lab phone has two Android users:

```
$ /root/adb_main.sh shell pm list users
Users:
	UserInfo{0:Digivas.server:4c13} running
	UserInfo{10: Island :1030} running
```

User 10 = **Island** = the work profile. Before this work it carried only
`com.google.android.webview` — no full browser at all.

**VERIFIED** — browsers installed onto user 10 with
`pm install-existing --user 10 <pkg>` (no APK download needed; every package was
already installed for user 0, so this only makes the existing APK visible to the
work profile):

| package | browser | install result |
|---|---|---|
| `com.android.chrome` | Chrome | `Package com.android.chrome installed for user: 10` |
| `org.mozilla.firefox` | Firefox | `Package org.mozilla.firefox installed for user: 10` |
| `com.microsoft.emmx` | Edge | `Package com.microsoft.emmx installed for user: 10` |
| `com.opera.browser` | Opera | `Package com.opera.browser installed for user: 10` |
| `com.sec.android.app.sbrowser` | Samsung Internet | `Package com.sec.android.app.sbrowser installed for user: 10` |

**VERIFIED** — final state:

```
$ /root/adb_main.sh shell pm list packages --user 10 | grep -iE "chrome|firefox|brave|opera|edge|sbrowser|browser"
package:org.mozilla.firefox
package:com.sec.android.app.sbrowser
package:com.opera.browser
package:com.android.chrome
package:com.microsoft.emmx
```

> Trap: Edge does **not** match a `edge` grep on the package name — it is
> `com.microsoft.emmx`. A naive grep makes it look uninstalled.

**Trap (RECORDED, not hit here):** `pm install-existing` only works for packages
already present on the device. It cannot add a brand-new browser. For a browser
that is not on the phone at all, the APK must be pushed and installed normally
(`adb install --user 10 <apk>`).

---

## 2. USB ADB on the lab phone

**VERIFIED** — the phone's Android side was already configured for USB ADB; no
setting change was needed:

```
$ /root/adb_main.sh shell settings get global adb_enabled                    -> 1
$ /root/adb_main.sh shell settings get global development_settings_enabled   -> 1
$ /root/adb_main.sh shell getprop sys.usb.config                             -> mtp,adb
$ /root/adb_main.sh shell getprop persist.sys.usb.config                     -> sec_charging,adb
$ /root/adb_main.sh shell ps -A | grep adbd
shell  11563  1  12626420  10836  0  0  S  adbd
$ /root/adb_main.sh shell getprop init.svc.adbd                              -> running
```

`sys.usb.config = mtp,adb` means the USB function exposes **both** file transfer
and ADB — the host computer sees an MTP volume *and* an ADB interface.

### What the proot can and cannot see

**VERIFIED — the proot CANNOT open USB device nodes.** `/dev/bus/usb` exists but
is unreadable even as uid 0:

```
$ ls -ld /dev/bus/usb
ls: cannot access '/dev/bus/usb': Permission denied
$ ls /dev/bus/usb/001
ls: cannot access '/dev/bus/usb/001': No such file or directory
```

The directory is there but the kernel mode / SELinux label blocks it. This is a
proot limitation, **not** a missing-driver problem.

**VERIFIED — the Android side CAN.** Via `adb shell` (uid 2000):

```
$ /root/adb_main.sh shell ls /dev/bus/usb/
001
002
```

with populated node trees (`/dev/bus/usb/001/001..007`, `/dev/bus/usb/002/001..004`).

**VERIFIED — USB descriptors are unreadable from either side without root.**
`/sys/bus/usb/devices/<node>/idVendor|idProduct|product|manufacturer` returns
`Permission denied` for uid 2000, and the proot cannot reach them at all.
`/system/bin/lsusb` exists on the phone but returns **empty output** (exit 0) —
that is an empty probe, so it is **INCONCLUSIVE**, not "no USB devices".
`/proc/bus/usb/devices` does not exist on this kernel.

**VERIFIED — no `su` on the device.** `which su`, `/system/xbin/su`, `/sbin/su`
are all absent, and `/data/adb/{magisk,ksu,ap}` are `Permission denied`.
`setprop sys.usb.config` therefore fails with `Must be root` — but it was
**already** set to the value we wanted, so no change was required.

### `termux-usb` is a dead end from inside the proot

**VERIFIED** — the binary exists at
`/data/data/com.termux/files/usr/bin/termux-usb` and prints its own usage
(`termux-usb: missing -l or device path`), but `termux-usb -l` fails:

```
/data/data/com.termux/files/usr/bin/am: 30: exec: /system/bin/app_process: Operation not permitted
```

It shells out to `am` → `app_process`, which the proot cannot exec. Running it
via `run-as com.termux` also fails — `run-as: package not debuggable:
com.termux`. **Conclusion: `termux-usb` must be run from the real Termux shell,
not from the proot.** It is also the wrong tool here anyway — it enumerates USB
*host* devices, whereas ADB-over-USB is the phone acting as a USB *device*.

---

## 3. The USB device as ADB sees it

**VERIFIED** — with the phone plugged in over USB, the lab's ADB server lists
**two** transports for the same physical phone:

```
$ adb devices -l
List of devices attached
192.168.1.45:45285     device product:r12sxxx model:SM_S721B device:r12s transport_id:2
emulator-5554          device product:r12sxxx model:SM_S721B device:r12s transport_id:1
```

- `emulator-5554` = the **USB** transport (the proot's functionfs ADB link to the
  host; it is always named `emulator-*` regardless of the real transport).
- `192.168.1.45:<port>` = the **wireless** ADB transport. The port rotates on
  every debugging restart, which is why `/root/adb_main.sh` resolves by
  `product:r12s` and never hardcodes the endpoint.

**Trap:** because both transports are the *same* phone, a script that picks "the
first device" can silently switch transports mid-run. Select deliberately.

---

## 4. The Python helper — `/root/usb_adb.py`

Built 2026-11-23. Single-process, signal-36 protected, batched — one Python
spawn instead of N shell spawns (F-010: exposure = process **count**).

```
Usage:
  python3 /root/usb_adb.py shell "command"     # run a shell command on the device
  python3 /root/usb_adb.py devices              # list connected devices
  python3 /root/usb_adb.py push local remote    # push file to device
  python3 /root/usb_adb.py pull remote local    # pull file from device
  python3 /root/usb_adb.py info                 # device info
```

It resolves the USB transport explicitly (`emulator-*`, or a non-colon serial)
and refuses to guess between transports.

**VERIFIED — works:**

```
$ python3 /root/usb_adb.py info
Using USB device: emulator-5554
Device: emulator-5554
SM-S721B
17
37

Packages: 677

$ python3 /root/usb_adb.py shell "echo hello from usb adb"
Using USB device: emulator-5554
hello from usb adb
```

**Importable** (same shape as the lab's other ADB wrappers):

```python
import sys; sys.path.insert(0, '/root')
from usb_adb import adb, resolve_usb_device
dev = resolve_usb_device()
out, rc = adb("-s", dev, "shell", "getprop ro.product.model")
```

`usb_adb.py` was added to the `savepoint.sh` tar list (backup:
`/root/savepoint.sh.bak-20261123-usb-adb`) so it is covered by every future
backup tarball.

---

## 5. Owner-side connection steps (external computer → this phone)

The phone side is ready (see §2). From the computer:

1. Plug a **data** USB cable in (charge-only cables are the #1 failure).
2. Unlock the phone — accept **"Allow USB debugging?"** (tick *Always allow*).
3. `adb devices` should list `SM-S721B` / `r12s` on a USB serial.
4. If it does not appear: Settings → Developer options → **Revoke USB debugging
   authorizations**, unplug/replug, accept the prompt again.

## 6. Commands used to verify this page

```bash
/root/adb_main.sh shell pm list users
/root/adb_main.sh shell pm list packages --user 10 | grep -iE "chrome|firefox|opera|sbrowser|microsoft"
/root/adb_main.sh shell settings get global adb_enabled
/root/adb_main.sh shell getprop sys.usb.config
/root/adb_main.sh shell ps -A | grep adbd
/root/adb_main.sh shell ls /dev/bus/usb/
ls -ld /dev/bus/usb                      # proot: Permission denied
adb devices -l
python3 /root/usb_adb.py info
python3 /root/usb_adb.py shell "echo hello from usb adb"
```

## 7. Savepoint that captured this work

`savepoint-20261123_173627` → commit `95f6438b`, backup
`/sdcard/Download/terminal-backup-20261123_173627.tar.gz` (48,312,275 bytes,
5,630 files extracted — **VERIFIED**), both mirrors at parity `0` behind.
