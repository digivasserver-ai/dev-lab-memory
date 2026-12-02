# Notification access + battery-charging notification (2026-12-02)

Owner tokens (RECORDED, ambiguous): *"a system notification user acsess"* and
*"batery charge notificatiom"*. Two notification surfaces were probed live on
`r12s` (uid 2000). Read-only; nothing changed on the device.

The token reads as two gates Android treats separately: apps that can
**read** your notifications (listeners), and apps the **user granted**
`POST_NOTIFICATIONS` to (posting). Plus the system's own charging notification.

---

## 1. Notification **listeners** — read access. It SHRANK.

`settings get secure enabled_notification_listeners` (user 0) holds **5**, not the 7
recorded in F-043 on 2026-11-30:

```
com.termux.api/...NotificationListAPI$NotificationService
com.edgepro.controlcenter/...music.NotificationListener
com.sysreadout.app/...monitor.NotifListener
com.sec.android.app.launcher/...launcher3.NotificationListener
com.samsung.android.smartmirroring/...controller.NotificationService
```

**Two dropped: `ai.openclaw.app` (DeviceNotificationListenerService) and
`dev.digivas.unihub` (HubListener).** Both packages are **still installed and still
hold the service** — they appear in `pm list packages -d`:

```
package:dev.digivas.unihub       package:ai.openclaw.app
```

`ai.openclaw.app` dumps `flags=0x0` — no `DISABLED` flag at the package level, yet it
appears in the disabled list. So the listener was revoked while the package remained
installed. That is a **different mechanism from an uninstall**, and it is the kind of
change that only shows up by diffing a live key against a dated record.

**DEFECT-62 (doc drift):** F-043 is stale. Refresh it; do not quote 7.

## 2. The work profile is GONE

`pm list users` and `cmd user list` both return **only**:

```
Users:
	UserInfo{0:Digivas.server:4c13} running
am get-current-user: 0
```

`settings --user 10 get secure enabled_notification_listeners` → **`Invalid user: 10`**.

`wiki/USB-ADB-AND-WORK-PROFILE.md` and `wiki/ONE-UI-CONTAINERS-AND-USER-LIMITS.md` both
record Island owning **user 10** with 5 browsers installed there. That is gone today.

**Whether user 10 was removed or merely quiet-mode'd is UNVERIFIED** — the two probes
above are the authoritative bulk view and both say "no such user", but no log evidence
exists to date the removal. `ONE-UI-CONTAINERS` recorded that quiet mode is **not**
scriptable (`am stop-user 10` → `Switch failed: -4`), so nothing in this lab deleted it.

## 3. `POST_NOTIFICATIONS` — the user-access gate

`cmd appops query-op android:POST_NOTIFICATIONS allow` fails with
*"Unknown operation string"* — the op string differs on this build, so the per-app
query route is INCONCLUSIVE here. The fallback,
`dumpsys package | grep -c "POST_NOTIFICATIONS: granted"`, returns **377** — that is a
raw line count including permission *declarations* and *grants*, so it is a signal that
the surface exists, not a count of granted apps. Two Samsung apps are
**pre-granted** in `global` regardless of any prompt:

```
bixby_pregranted_permissions           = ...;android.permission.POST_NOTIFICATIONS;...
link_to_windows_pregranted_permissions = ...;android.permission.POST_NOTIFICATIONS;...
```

**A pre-granted runtime permission is a grant the user never made.** Worth flagging:
Bixby and Link-to-Windows hold `POST_NOTIFICATIONS` by build policy, not by consent.
Not a device defect — a design fact, and a reason "did I approve this?" can answer no
while the manifest says granted.

Lock-screen posture (secure): `lock_screen_show_notifications=1`,
`lock_screen_allow_private_notifications=1`,
`lock_screen_allow_private_notifications_when_unsecure=1` — private content is visible
on the lockscreen, including when the device is unsecured.

## 4. The battery **charging** notification

The live charging notification, captured structurally (no content):

```
pkg=com.android.systemui  id=2114586869  tag=charging_state
channel=CHR  groupKey=CHARGING  category=sys  vis=PUBLIC
flags=ONGOING_EVENT|ONLY_ALERT_ONCE
channel: mId='CHR' mName='Battery' mImportance=1
        mBlockableSystem=false  mImportanceLockedDefaultApp=true
        mSound=null  mAudioAttributes flags=FLAG_MUTE_HAPTIC
```

So: a **silent, ongoing, non-blockable, OEM-locked** system notification at importance 1.
It is the charging indicator; it is *not* user-disableable, which is why there is no
Settings entry for it. A second channel `status-channel-2` ("Battery status",
importance 2, real sound) also exists.

A **third-party** charge alarm is also present: `com.digibites.accubattery` owns
`charge-alarm-channel-4` ("Charge…", importance **4**, custom sound, a 5×1000 ms
vibration pattern) and `charge-alarm-dnd-channel-2`. AccuBattery is the only
non-Samsung notification in this surface.

## 5. Charging data + settings

| fact | live |
|---|---|
| level | **17 %** |
| AC powered | **true** (USB false, wireless false) |
| status | **2 (charging)** |
| health | **2 (good)** |
| temperature | **43.1 °C** |
| voltage | 3763 mV (last broadcast 3725) |
| charge counter | 408500 µAh |
| current now | 1067187 µA (positive ⇒ charging) |
| LED | Charging true, Low Battery true |

Charging settings (system): `adaptive_fast_charging=1`, `wireless_fast_charging=1`,
`aod_charging_mode=1`, `charging_info_always=1`, `display_battery_percentage=1`,
`tx_battery_limit=40` (wireless power-share cap), `super_fast_charging=0`,
`minimal_battery_use=0`.

`secure`: **`charging_sounds_enabled=0` and `charging_vibration_enabled=0`** — the
charge-started sound and vibration are off, even though
`global charging_started_sound=/system/media/audio/ui/ChargingStarted.ogg` and
`low_battery_sound=/system/media/audio/ui/LowBattery.ogg` are set. The mute is the
secure key, not a missing file.

Battery protection (global): `protect_battery=0` but **`prev_protect_battery=1`**,
`battery_protection_threshold=90`, `battery_protection_recharge_level=95`. So the 90 %
charge cap was previously enabled and is now off.

**Key-collision trap worth naming:** `super_fast_charging` exists in **two** namespaces
and they disagree — `system = 0`, `global = 1`. `settings get` alone is ambiguous; the
namespace must be named.

---

## Evidence tags

- **VERIFIED** (2026-12-02, live read-only): 5 listeners (and the two dropped +
  their packages disabled); `pm list users` → user 0 only; `settings --user 10` →
  `Invalid user: 10`; the full `charging_state` NotificationRecord and its `CHR` channel
  fields; AccuBattery's `charge-alarm-channel-4`; battery state block; the settings
  tables above including the `super_fast_charging` namespace conflict.
- **DEFECT:** F-043 is stale (7 → 5 listeners); work-profile docs predate removal.
- **UNVERIFIED:** when/why user 10 left and why the two listeners were revoked (no log
  evidence gathered); the 377 `POST_NOTIFICATIONS` count is unverified as a grant count;
  whether 43.1 °C is normal-for-charging or thermal pressure — earlier snapshots this
  session read 44.8 °C and 46–49 °C at a higher charge level, so the trend is
  improving-but-warm, and a 10-minute `dumpsys thermalservice` read would settle it.
- **NOT CHECKED:** which of the 5 listeners has actually read a notification (a
  listener *can* read ≠ *did* read — that needs `lib_read` or `OpRecords`, neither run).
- **INCONCLUSIVE:** what the owner meant precisely by either token. "a system
  notification user acsess" is read as the notification-access/consent surface; if a
  specific app or a specific notification was meant, name it and I'll probe that.

---

## 6. Reading 2 — "a system notification [about] user ACCESS" (2026-12-02, second pass)

The token was probed a second time under the reading the words actually fit: not
*who holds notification access*, but **the system notification that fires when
something accesses your data**. The two readings are different features and both
were tested; this section records the second.

### The clipboard-access notification is OFF

`settings get secure clipboard_show_access_notifications` = **`0`**. On Android 13+
this is the control behind the warning shown when an app reads your clipboard. Samsung
ships a companion app for exactly this:

```
/system/priv-app/PrivacyDashboard/PrivacyDashboard.apk
  com.samsung.android.privacydashboard   versionName 18.0.00.13
/system/app/ClipboardEdge/ClipboardEdge.apk
  com.samsung.android.app.clipboardedge
```

The dashboard's own component is named
`com.samsung.android.privacydashboard/.provider.PermissionAccessInformationContentProvider`
— the store that records who accessed what. So: the access-notification switch reads
**0**, while the machinery that would fire it is **installed and active**.

### The access-history store is NOT readable — and now we know why

Naive `content query` at two guessed authorities failed with
`IllegalStateException: Could not find provider`. That is **not** the real answer; those
URIs were wrong. The authority is in the provider table:

```
dumpsys package providers | grep -i privacydashboard
  [com.samsung.android.privacydashboard.provider]:
```

Querying the correct URI returns a **`SecurityException` naming the reason directly**:

```
Error while accessing provider:com.samsung.android.privacydashboard.provider
java.lang.SecurityException: Permission Denial: opening provider
  com.samsung.android.privacydashboard.provider.PermissionAccessInformationContentProvider
  from (null) (pid=8865, uid=2000) that is not exported from UID 10114
    at ...ContentProviderHelper.checkAssociationAndPermissionLocked(...)
    at ...ActivityManagerService.getContentProviderExternal(...)
```

`uid=2000` (adb shell) refused, `not exported from UID 10114` (PrivacyDashboard's uid).
The store exists and almost certainly holds records — it is simply **not exported**, so
no shell can read it. Absence with an explanation, which is the standard this doc has
been applying to vendor claims all session; it applies to our own probes too.

Scale of the table, for context: `dumpsys package providers` counts **6835** providers
on this device, one of which refuses us for this reason.

### Nothing is currently firing

Structural only (no content read):

```
StatusBarNotification(pkg=android            id=62         tag=null
StatusBarNotification(pkg=com.android.systemui id=2114586869 tag=charging_state
```

Two notifications live, neither privacy-related. `notification_history_enabled` is
`null`. No `secure`/`global` settings key exists for camera/mic privacy indicators on
this build, and `settings get secure mic_privacy_indicator` → `null`.

`dumpsys clipboard` returns **0 bytes** — an empty read, which per the empty-probe
rule is INCONCLUSIVE: it may mean no active clip, or that shell is denied, and this
probe cannot distinguish them.

### Two probe errors in this section, both caught before they reached a claim

1. **`pm dump ... | grep enabled=` returns `0`, and `0` means DEFAULT, not DISABLED.**
   `PackageUserState` codes are 0=DEFAULT, 1=DISABLED, 2=DISABLED_USER. Both
   PrivacyDashboard and PermissionController print `enabled=0`; both are absent from
   `pm list packages -d`. Reporting either as "switched off" would have been a
   misread constant, and it would have been exactly the kind of claim the rest of this
   audit penalises.
2. **`dumpsys notification | grep -c` returning 58 was a line count, not 58
   notifications** — re-checked structurally and the true live total is 2.

Carry-forward: for "is this provider reachable?", read the authority from
`dumpsys package providers` first and treat any client-side refusal as a wrong URI or a
permission denial — the exception class tells you which.

### Verdict on the token

Two readings, both now tested:

| reading | what the device says |
|---|---|
| apps that can **read** your notifications | 5 listeners, down from 7; work profile gone |
| notification shown when your **data is accessed** | clipboard-access notification **off**; dashboard installed + active; access store **not exported** to shell |
