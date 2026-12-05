# Samsung research — higher-relay and foreground-flap checks (2026-12-05)

**Status:** VERIFIED negative/bounded test results; companion to `SAMSUNG-PNW-POWER-SAVE-POC-20261205.md`. Nothing submitted or publicly disclosed.

## 1. Higher-privilege PendingIntent relay is closed

The high-value `SYSTEM_ACTION_TAKE_SCREENSHOT`, `SYSTEM_ACTION_LOCK_SCREEN`, `SYSTEM_ACTION_POWER_DIALOG` and `SYSTEM_ACTION_QUICK_SETTINGS` PendingIntent records exist in `dumpsys activity intents`. They do **not** provide a route for the zero-permission app:

- `SystemActions.smali:1158-1160` registers their receiver with `com.android.systemui.permission.SELF`.
- The current SystemUI manifest gives that permission `protectionLevel=2` (**signature**).
- Cross-referencing those four PendingIntent IDs against current `NotificationRecord` objects returned no matches, so none is currently exposed as a notification action to a listener.

This is the deliberate contrast with the proven PNW bug: `LowBatteryWarningInteractionRepository` is exported with null permission and no caller validation, while `SystemActions` enforces a signature permission. An ADB dump listing a PendingIntent is not itself an exposed capability; a listener only sees PendingIntents embedded in actual notifications.

**Verdict:** the higher-relay idea does not elevate the PNW finding. No screenshot, power dialog or lockscreen action was invoked.

## 2. Bounded foreground-flap experiment

Owner asked for a two-window test. Three bounded cycles alternated `com.termux/.app.TermuxActivity` and `com.sec.android.app.sbrowser/.SBrowserMainActivity`, with each top-activity read-back showing the requested target. Samsung Browser was restored afterward:

```text
CYCLE 1 -> TERMUX   topResumedActivity=... com.termux/.app.TermuxActivity
CYCLE 1 -> BROWSER  topResumedActivity=... com.sec.android.app.sbrowser/.SBrowserMainActivity
CYCLE 2 -> TERMUX   topResumedActivity=... com.termux/.app.TermuxActivity
CYCLE 2 -> BROWSER  topResumedActivity=... com.sec.android.app.sbrowser/.SBrowserMainActivity
CYCLE 3 -> TERMUX   topResumedActivity=... com.termux/.app.TermuxActivity
CYCLE 3 -> BROWSER  topResumedActivity=... com.sec.android.app.sbrowser/.SBrowserMainActivity
RESTORED_TOP=       topResumedActivity=... com.sec.android.app.sbrowser/.SBrowserMainActivity
```

No infinite loop was left running and no application crash or persistent unusable state was demonstrated. This is **temporary local DoS only**, which Samsung classifies as ineligible or below Low; it does not raise the PNW finding to High or Critical.

A valid use of this harness would be to demonstrate a *different* security outcome (sensitive content exposure, unauthorized activity/action, or a persistent rendering defect). No such outcome is claimed here.

## 3. Termux invisibility/foreground checks are not a Samsung vulnerability

The reported invisible terminal was a backgrounded Termux task, not a dead process: `visible=false` in Recents while `com.termux` remained alive. Bringing `TermuxActivity` forward restored it. Subsequent reads confirmed `mCurrentFocus=com.termux/...`, `isOnScreen=true`, `isVisible=true`, `mDrawState=HAS_DRAWN`, and a real UI tree from `ui_snapshot`.

Two initial samples three seconds apart showed no foreground flapping. A later ten-sample window showed only Samsung Browser. These are time-bounded observations, not proof that no flapping ever occurred, but they do not support a rendering vulnerability claim.

## 4. Carry-forward

- The working PNW finding remains **Moderate** (local user-interaction bypass), not High/Critical.
- Do not count a PendingIntent's existence in an ADB dump as proof of an accessible relay.
- Do not count temporary foreground thrashing as a security reward category.
- Preserve the PoC package at `/root/artifacts/secure-element-research/samsung-charging-poc.zip` unchanged; this note is separate and has no effect on its hashes.
