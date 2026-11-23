# App Island State (VERIFIED 2026-11-23)

## Installed

| component | details |
|---|---|
| Island app | `com.oasisfeng.island` (version unknown) |
| Device admin | `com.oasisfeng.island/.IslandDeviceAdminReceiver` → Managed Profile Owner for user 10 |
| primary user | user 0 — 175 third-party apps, no apps migrated to Island |
| isolated user | user 10 — only system apps migrated (Google network stack, Samsung SMT language pack) |

## What it enables (VERIFIED)

- **App cloning**: any app can be launched in user 10, getting its own sandbox, data directory, and separate instance of system services like Wi-Fi, Bluetooth, location.
- **Work profile-like UX**: switch by tapping Island → app, or use the quick-switch toggle in Island's UI.
- **Data separation**: no shared cookies between the primary and Island instances of Chrome/Custom Chrome Tabs.

## What it does NOT enable

- `pm install` from shell cannot install into user 10 — that's why `pm list packages -U | grep user:10` returns nothing for third-party apps.
- `run-as com.example.app` from user 0 never accesses user 10's data directory.
- `dumpsys package <pkg>` for a user-10 app shows different UID, different dataDir (`/data/user/10/<pkg>` vs `/data/user/0/<pkg>`).
- ADB commands need the owner's physical tap of "Allow through Island" once per app (one-time).

## Current state for this lab

- **No third-party apps are in Island.** The `digivas-connect` streaming app (com.digivas.connect.debug) runs in user 0.
- **Use case**: Clone the app into Island if you want separate extension sources, separate login states, or to sandbox untrusted external extensions from the primary browsing session.

## Re-verify commands

```bash
# Island device admin
dpm list-owners | grep -i island

# list apps per user (third-party only)
pm list packages -3 2>&1 | grep -E "user:10|com\."   # primary only shows "package:" with no user tag

# dumpsys for user 10 state
dumpsys package | sed -n '/User 10: ceDataInode/,/Package \[/p' | head -15
```