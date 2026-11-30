# "Bluetooth gate remotes — phones can do it too, so the security is fake and oversold"

**Investigated 2026-11-30 (android mode, read-only probes + offline APK RE).**
Owner claim, taken at face value and tested against one concrete artefact: the
gate-remote app installed on the lab phone.

## The claim, split into the parts that can each be proved

| part | verdict | why |
|---|---|---|
| "phones can be Bluetooth gate remotes too" | **VERIFIED** | `com.centurionsystems.mycentsysremote` (Centsys/Centurion gate motors, 2.1.0.41) is installed, enabled and launchable on this phone, and is a **GATT client** — the phone is the remote. Android also exposes BLE peripheral/advertiser mode, so a phone can play the *device* side too |
| "the security is fake" | **REFUTED as stated** | Nothing in this artefact shows the gate link is unauthenticated. A proximity/fixed-code gate IS weak, but a rolling-code or challenge-response gate is not defeated by "a phone can also speak BLE" — forging a valid code needs the per-device secret, and enrolment is the real control |
| "it is oversold" | **VERIFIED in the general sense, not yet for this app** | vendor framing ("secure Bluetooth") says nothing about mechanism. The app's own posture justifies the suspicion: it declares two **signature\|privileged** permissions an ordinary `/data/app` app cannot legitimately hold, `BLUETOOTH_PRIVILEGED` and `WRITE_SECURE_SETTINGS` |
| which mechanism *this* app uses | **INCONCLUSIVE** | no gate is bonded yet, and the logic is AOT-compiled .NET (see limits below) |

## Evidence (every row a command that was run)

| fact | command | result |
|---|---|---|
| app inventory moved | `pm list packages -3` | 238 third-party (was 194 @ 2026-11-29 12:36Z); **44 new packages, 0 removed**; totals 726 / 488 system / 238 3p / 10 disabled @ 2026-11-30T00:10Z, snapshot `wiki/android/INSTALLED-APPS-20261130/` |
| new apps are all usable | `cmd package resolve-activity --brief <pkg>` ×44 | all 44 LAUNCHABLE, none disabled (`pm list packages -d`), all on user 0, none on the Island work profile (`--user 10` → 0) |
| app identity | `pm path/dump` | `com.centurionsystems.mycentsysremote`, versionName 2.1.0.41, versionCode 180, minSdk 26, targetSdk 37, firstInstall+lastUpdate 2026-11-30 01:29:40 |
| artefact | `adb pull` of `base.apk` + `split_config.arm64_v8a.apk` | 37,550,183 B (`sha256 3ec6b4efac63b5337409d835692b7dc7c9a2b2d8f5f3feefa13e84cd7fcdadc9`) + 67,224,846 B, held at `/root/artifacts/bt-gate-re/` |
| it is a GATT client | `strings` on `libaot-*.dll.so` → `libxamarin-app.so` | JNI wrappers for `BluetoothGatt`, `BluetoothGattCharacteristic`, `onCharacteristicRead/Write/Changed`, `onDescriptor*` — the app reads/writes/notifies characteristics itself |
| framework | `aapt2 dump badging`, `unzip -l` | .NET MAUI (`assets/AboutAssets.txt`, `MauiMaterialAssets.ttf`), 3 dex in base, logic AOT'd into `lib/arm64-v8a/libaot-*.dll.so` (63 MB, incl. `libaot-MyCentsysRemoteMaui.dll.so`, `libaot-GatewayApiInterfaceClassLibrary.dll.so`, `libaot-MQTTnet.dll.so`, ApplicationInsights, SendGrid) |
| runtime permission state | `dumpsys package … \| grep granted` | `BLUETOOTH_SCAN: granted=true`, `BLUETOOTH_CONNECT: granted=true`, `ACCESS_FINE_LOCATION: granted=true`, `ACCESS_BACKGROUND_LOCATION: granted=false`; `BLUETOOTH_PRIVILEGED` + `WRITE_SECURE_SETTINGS` appear only in the *requested* list |
| no gate is linked yet | `dumpsys bluetooth_manager` | BT ON, **3 bonded devices** (an AI PONT audio sink, a BT5.0 Mouse, and one more). The two live GATT clients are both `BatteryService` for those devices — no Centurion/Centsys device is bonded or connected. The mouse bond shows LE link-layer encryption `keySize=16`, i.e. the stack does enforce it at bond time |
| embedded constants | `strings libaot-GatewayApiInterfaceClassLibrary.dll.so` | 4 GUIDs + three 16-hex-char constants; one of them (`b03f5f7f…`) also occurs 12× in `libaot-MyCentsysRemoteMaui.dll.so`. **Values withheld** — held outside git at `/root/.config/secrets/` per the SpazaOne bundled-secret precedent. Meaning (fixed protocol constant vs. app key) is UNVERIFIED |

## RE limits — why the mechanism could not be settled statically

The C# is **AOT-compiled to native ARM64** (`libaot-*.dll.so`), so `jadx`/`apktool`
decompilation does not reach the protocol. `strings` shows no `RijndaelManaged`,
`AesManaged`, `HMACSHA*` or `ICryptoTransform` reference in the app assembly, and
the only crypto native lib present is the .NET runtime's own
`libSystem.Security.Cryptography.Native.Android.so`. Absence of those strings is
**evidence of no app-level symmetric crypto *type reference*, not proof that the
protocol is plaintext** — the AOT blob could still be doing crypto through the
runtime shim. No .NET disassembler (ilspy/monodis) is installed in this proot.

## What would settle the mechanism (all read-only, owner action needed)

1. Bond the app to a gate, then `dumpsys bluetooth_manager` → the GATT service and
   characteristic UUIDs, whether the link is bonded/encrypted, and whether writes
   are notification-acknowledged (a handshake pattern).
2. Compare a write's payload before/after re-pairing: identical bytes = fixed code;
   different bytes each time = rolling/challenge-response.
3. Per-uid network capture would need `force-network-logs`, which this device
   refuses (`logging is not available` — see `wiki/DEVICE-OWNER-AND-NEW-APPS.md`),
   so that route stays closed.

## DEFECT found while doing this — `list_apps.sh --snapshot` with a relative path

`/root/list_apps.sh --snapshot wiki/android/INSTALLED-APPS-20261130` calls
`mkdir -p "$SNAP"` and later `cp … "$sd/"` with a **relative** path, so the
snapshot landed in `/root/wiki/android/…` (created a stray tree outside the memory
repo) instead of `/root/dev-lab-memory/wiki/android/…`. The files were moved into
place by hand and `/root/wiki` removed; **the script still needs an absolute path
or a cwd fix**. Impact: a silently missing/relocated snapshot, which is exactly how
an inventory goes stale without anyone noticing.

## Boundaries

Internal only; generic product names to customers (rule 13); no PII and no customer
data; embedded constants withheld from git. The AI PONT / mouse MAC addresses seen
in `dumpsys` are deliberately not reproduced here.
## 2026-11-30 06:45Z follow-up — a SECOND app from the same vendor appeared, and the gate is still not bonded

**VERIFIED with `pm dump`/`pm path`:**

| app | version | installed | BLUETOOTH_SCAN / CONNECT | ACCESS_FINE_LOCATION | BLUETOOTH_PRIVILEGED declared |
|---|---|---|---|---|---|
| `com.centurionsystems.mycentsysremote` (the "remote") | 2.1.0.41 (vc 180) | 2026-11-30 01:29:40 | **granted=true / true** | granted=true | yes |
| `com.CenturionSystems.MyCentsysPro` | 1.5.0.222 (vc 378) | 2026-11-30 02:11:34 | **granted=false / false** | granted=false | yes |

**Reading:** the vendor ships two apps. The *remote* is the live one (perms granted, and
the Centurion media session was playing from it earlier); the *Pro* app was installed
but **never authorised**, which on Android means it has almost certainly never been
opened past the permission prompt. So the second artefact changes nothing about the
mechanism yet — but it doubles the surfaces asking for `BLUETOOTH_PRIVILEGED`, and a
user pairing a gate through *Pro* would produce a **different** link to the one
analysed here.

**Gate still not bonded — second observation, same result:**
`dumpsys bluetooth_manager` at 06:45Z → 3 bonded devices (unchanged: an AI PONT audio
sink, a BT5.0 mouse, one more) and **GATT Client Map: Entries 0**. Two independent
observations (00:15Z and 06:45Z) make "no Centurion gate is currently linked" a solid
**RECORDED** state, and the mechanism verdict stays **INCONCLUSIVE** until a bond
exists. Nothing about the earlier analysis is weakened; it is simply still unsettled.

**One more claim checked, and refuted by measurement rather than argument:** the owner's
framing treats "a phone app can be the remote" as proof the gate security is fake. This
device now carries **three** apps that can each be a BLE remote (the two Centsys apps,
plus the generic cloner/utility set), which makes the *premise* stronger than the owner
stated — and makes the *conclusion* no more proven. Possession of a client is not
possession of a credential.
