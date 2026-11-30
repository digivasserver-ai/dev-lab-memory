# Device state verification — 2026-11-30

**Kind:** read-only ADB verification snapshot of the connected lab phone.  
**Device:** `emulator-5554` (USB transport name; identity is `r12s`, per F-003).  
**When:** 2026-11-30 ~12:xxZ (session).

## VERIFIED

| Field | Value | Command |
|---|---|---|
| manufacturer | samsung | `adb -s emulator-5554 shell getprop ro.product.manufacturer` |
| model | SM-S721B | `getprop ro.product.model` |
| device | r12s | `getprop ro.product.device` |
| product | r12sxxx | `getprop ro.product.name` |
| fingerprint | `samsung/r12sxxx/r12s:17/CP2A.260605.016/S721BXXUFEZJ6:user/release-keys` | `getprop ro.build.fingerprint` |
| Android / SDK | 17 / 37 | `getprop ro.build.version.release` / `ro.build.version.sdk` |
| security patch | 2026-10-05 | `getprop ro.build.version.security_patch` |
| build display | `CP2A.260605.016.S721BXXUFEZJ6` | `getprop ro.build.display.id` |
| platform / hw | erd9945 / s5e9945 | `getprop ro.board.platform` / `ro.hardware` |
| boot storage | `ro.boot.boot_devices=17100000.ufs` (UFS, not SDHCI) | `getprop ro.boot.boot_devices` |
| verified boot | green, `flash.locked=1`, `vbmeta.device_state=locked`, `warranty_bit=0` | `getprop ro.boot.verifiedbootstate` / `ro.boot.flash.locked` / `ro.boot.vbmeta.device_state` / `ro.boot.warranty_bit` |
| adb identity | `uid=2000(shell)`, not root; `service.adb.root` empty | `id`; `getprop service.adb.root` |
| /data | 224G total, 173G used, 51G avail (78%) | `df -h /data` |
| battery (snapshot) | 51%, status 2 (charging), health 2 (overheat flag), 44.8°C | `dumpsys battery` |

## Notes

- Confirms the USB-connected device is the Samsung lab phone (r12s), not a Qualcomm `7824900.sdhci` / Urovo 9100. The earlier `7824900`/Urovo 9100 references were user context for another target, not this device's identity.
- Battery `health=2` (overheat flag) at 44.8°C was reported by `dumpsys battery` at capture time; treat as a point-in-time signal, not a diagnosis.
- No state changed on device; read-only probes only.

## Reproduce

```bash
trap '' 36
D=emulator-5554  # resolve via adb devices -l; identity is ro.product.device=r12s
adb -s $D shell 'getprop ro.product.manufacturer; getprop ro.product.model; getprop ro.product.device; getprop ro.build.fingerprint; getprop ro.boot.boot_devices; getprop ro.boot.verifiedbootstate; getprop ro.boot.flash.locked; id; df -h /data; dumpsys battery'
```
