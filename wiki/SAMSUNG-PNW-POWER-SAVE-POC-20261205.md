# Candidate report — unprotected SystemUI power-warning receiver

**Status:** working local PoC, internal pre-submission draft; nothing has been submitted or publicly disclosed.  
**Date:** 2026-12-05  
**Device:** Samsung SM-S721B / Galaxy S24 FE / `r12s`  
**Current firmware:** `S721BXXSGEZK1` / `CP2A.260605.016.S721BXXSGEZK1`  
**Android / One UI / patch:** Android 17 (SDK 37) / One UI `90000` / 2026-11-05  
**Affected component:** `com.android.systemui` versionName 17, versionCode 37

## 1. Proven impact

A third-party Android application requesting **zero permissions** can make privileged SystemUI enable **Battery Saver** without user interaction. The trigger works while the keyguard is showing; it also succeeded with the screen off in a separate run. The app needs no root, ADB privilege, Developer Mode, account, or physical interaction after installation.

This is an unauthorized privileged state change through a SystemUI confused-deputy path, not a claim of root, code execution in SystemUI, data exfiltration, or a lockscreen bypass.

The most closely matching Samsung severity description is **Moderate: local bypass of user interaction requirements for accessing functionality or data**. Samsung alone determines eligibility and severity.

## 2. Live evidence

Final automated run on the build above:

```text
LOW_POWER_BEFORE=0
=== SCREEN-OFF / KEYGUARD STATE ===
    mAwake=true mScreenOnEarly=true mScreenOnFully=true
    isKeyguardShowing=true
  mScreenOn: true
=== TRIGGER FROM ZERO-PERMISSION APP ===
Broadcasting: Intent { act=dev.digivas.chargingpoc.TRIGGER flg=0x400000 cmp=dev.digivas.chargingpoc/.TriggerReceiver }
Broadcast completed: result=0
LOW_POWER_AFTER=1
POC_SUCCESS: zero-permission app enabled Battery Saver while keyguard was showing
LOW_POWER_RESTORED=0
PACKAGE_AFTER_CLEANUP=
POC_SCRIPT_RC=0
VERIFICATION_MARKER=POC_SUCCESS low_power=1
```

An earlier independent run measured `mAwake=false`, `mScreenOn: false`, `isKeyguardShowing=true`; the same zero-permission trigger changed `low_power` from 0 to 1. A separate unlocked run produced `Battery Saver is currently: ON`. Every test restored the original setting and removed the PoC package.

`aapt2 dump permissions poc.apk` prints only `package: dev.digivas.chargingpoc`; no permissions are requested.

The final PoC APK SHA-256 is:

```text
bb3098bb942f01dfc47636b180a586059f402693b8d9a9e8345ccf6509d27c07
```

## 3. Root-cause chain

1. `LowBatteryWarningInteractionRepository.start()` creates an `IntentFilter` containing `PNW.turnOnPsm`, `PNW.dismissedWarning`, `PNW.powerMode`, and the low-battery close action.
2. Its `BroadcastDispatcher.registerReceiverWithHandler$default` call uses mask `0x30`, selecting `UserHandle.ALL`, flags **2 = `RECEIVER_EXPORTED`**, and a **null permission**.
3. `userInteractionReceiver$1.onReceive()` checks only the action string and emits `_turnOnPsmClickEvent`; it performs no UID, package, signature, or caller-authorization check.
4. `LowBatteryWarningController` maps that event to `LowBatteryWarningCommandAction.TurnOnPsmRequested` as though the user had tapped the warning.
5. `LowBatteryWarningExecutor` calls `PowerModeDcApiHelper.turnOnPowerSavingBlocking()`.
6. That reaches `content://<current-user>@com.samsung.android.sm.dcapi` with method `from_powerui_turn_on_psm`, and the live device changes `settings global low_power` from 0 to 1.

The notification's own PendingIntent is created with flag `0x4000000` (immutable). That does not protect the receiver: an attacker does not need to mutate or steal the PendingIntent; it can send an identical explicit broadcast directly to SystemUI.

### Key local static references

Disassembly was produced from the current `/system/system_ext/priv-app/SystemUI/SystemUI.apk` (SHA-256 `483fa2e27846ea50c0fc5fc48179c4b768bed352df3ecd75ba5dbd64bdce375f`), pulled read-only. The Samsung APK itself is not included in this package.

- `LowBatteryWarningInteractionRepository.smali:116-150` — action filter and exported/null-permission registration.
- `BroadcastDispatcher.smali:196-229` — mask `0x10` selects flags 2 and `0x20` selects null permission.
- `LowBatteryWarningInteractionRepository$userInteractionReceiver$1.smali:50-74` — action-only check and event emission.
- `LowBatteryWarningController$userInteractionEvents$$inlined$map$2$2.smali:95-117` — `TurnOnPsmRequested` user command.
- `LowBatteryWarningExecutor$executeCommand$1.smali:94-108` — privileged power-saving call.
- `PowerModeDcApiHelper$callProviderAsync$2.smali:103-136` — Samsung DC API invocation.
- `PowerUtils.smali:15-44` — immutable PendingIntent construction.

The related `ChargingInfoInteractionRepository` uses the same exported/null-permission pattern for `PNW.batteryInfo` and `DELETED_CHARGING_NOTI`. That is related exposure to review, but this candidate deliberately uses only the stronger, already-proven `PNW.turnOnPsm` impact.

## 4. PoC mechanics

The app has no launcher activity and no permissions. A test-only explicit broadcast starts its exported `TriggerReceiver`, which executes the same call any local app can make:

```java
Intent powerWarning = new Intent("PNW.turnOnPsm");
powerWarning.setPackage("com.android.systemui");
context.sendBroadcast(powerWarning);
```

ADB is only the lab's installation/trigger harness; it is **not an attacker prerequisite**. The vulnerable operation is the third-party app's own `sendBroadcast()` call. The script places the device into a keyguard state, triggers the app, reads back `low_power`, writes a small success marker, restores the original power setting, and uninstalls the app.

## 5. Suggested remediation

Preferred minimal fix: register this receiver with `RECEIVER_NOT_EXPORTED` if only SystemUI's same-UID PendingIntents need to reach it.

Alternative defence in depth:

- require a Samsung signature/privileged permission for these power-warning actions;
- verify caller UID/package/signature before emitting any user-action event;
- repeat the review for `ChargingInfoInteractionRepository` and every action registered through the same helper;
- add a regression test where an unprivileged package's broadcast is rejected and `low_power` remains unchanged.

## 6. Scope and honest limits

- Proven: unauthorized Battery Saver state change from a zero-permission local app, including keyguard/screen-off conditions.
- Not proven: sensitive-data access, arbitrary code execution, persistent privilege escalation, remote triggering, bypass of the lock credential, or a broader power-setting family compromise.
- No real user/payment/account data was accessed. The only altered setting was Battery Saver, restored after every run.
- The device is in Samsung's monthly-update scope. Its current build has the November 2026 patch and Samsung's bulletin displayed SMR-NOV-2026 when researched. The exact latest PDA for CSC XFA could not be independently confirmed because Samsung's FOTA endpoint returned HTTP 403; close that check before submission if a newer package is available.
- Samsung's current bulletin contains no `PNW.turnOnPsm`, `LowBatteryWarningInteractionRepository`, or `DELETED_CHARGING_NOTI` match. GitHub API code/issue searches returned HTTP 404, grep.app returned 429, and Bing returned unrelated padded results. Public-duplicate status is therefore **INCONCLUSIVE**, not “no duplicates.”
- No patch has been applied to the device and no upstream/public disclosure has occurred.
