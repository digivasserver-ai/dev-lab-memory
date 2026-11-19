# ADB Automation Handbook — Proot → Android Commands

**Created:** 2026-10-09 | **Device:** SM-S721B (Galaxy S24 FE, Android 16 at creation; now Android 17 / SDK 37, VERIFIED 2026-11-18) | **Proot:** openSUSE Tumbleweed aarch64

---

## Quick Reference: Core Wrapper Scripts

| Script | Purpose | Key Feature |
|--------|---------|-------------|
| `/root/adb_main.sh` | Connect to main phone (SM-S721B) | Resolves by `product:r12s`; wireless IP:port auto-discovers |
| `/root/adb_tv.sh` | Connect to lab TV (32-bit) | Separate device, never mix with phone |
| `/root/android_ctl.sh` | Unified command toolkit | All shell commands via ADB; devscope-gated |
| `/root/playbook_run.sh` | YAML playbook executor | `list`, `validate`, `run`, `--dry-run` |
| `/root/shell_caps.sh` | Capability audit | Read-only, re-runnable ground truth |

**Critical:** Never use bare `adb` — always use the wrapper scripts. Two devices share the ADB bus.

---

## 1. App Launch & Navigation

### 1.1 Launch by Package (Preferred)
```bash
# Via android_ctl.sh (handles devscope gate)
/root/android_ctl.sh app com.google.android.gm

# Direct am start (when you need specific activity)
/root/adb_main.sh shell am start -n com.google.android.gm/com.google.android.gm.ConversationListActivityGmail
```

### 1.2 Common App Packages (Verified on SM-S721B)

| App | Package | Main Activity |
|-----|---------|---------------|
| Gmail | `com.google.android.gm` | `com.google.android.gm.ConversationListActivityGmail` |
| Chrome | `com.android.chrome` | `com.google.android.apps.chrome.Main` |
| Messages | `com.google.android.apps.messaging` | `com.google.android.apps.messaging.ui.ConversationListActivity` |
| Phone | `com.google.android.dialer` | `com.google.android.dialer.extensions.GoogleDialtactsActivity` |
| Camera | `com.sec.android.app.camera` | `com.sec.android.app.camera.Camera` |
| Settings | `com.android.settings` | `com.android.settings.Settings` |
| Play Store | `com.android.vending` | `com.android.vending.AssetBrowserActivity` |
| Files (Google) | `com.google.android.apps.nbu.files` | `com.google.android.apps.nbu.files.MainActivity` |
| Calculator | `com.sec.android.app.popupcalculator` | `com.sec.android.app.popupcalculator.Calculator` |
| Clock | `com.sec.android.app.clockpackage` | `com.sec.android.app.clockpackage.ClockPackage` |
| Gallery | `com.sec.android.gallery3d` | `com.sec.android.gallery3d.app.Gallery` |
| Samsung Internet | `com.sec.android.app.sbrowser` | `com.sec.android.app.sbrowser.SBrowserMainActivity` |

### 1.3 Open URL / Deeplink
```bash
# Generic URL
/root/android_ctl.sh url "https://example.com"

# Specific browser
/root/adb_main.sh shell am start -a android.intent.action.VIEW -d "https://example.com" -n com.android.chrome/com.google.android.apps.chrome.Main

# Custom scheme (app must handle it)
/root/adb_main.sh shell am start -a android.intent.action.VIEW -d "myapp://action?param=value"
```

### 1.4 Open App Settings
```bash
# Generic (opens App Info screen)
/root/adb_main.sh shell am start -a android.settings.APPLICATION_DETAILS_SETTINGS -d "package:com.google.android.gm"

# Specific settings screens
/root/adb_main.sh shell am start -a android.settings.WIFI_SETTINGS
/root/adb_main.sh shell am start -a android.settings.BLUETOOTH_SETTINGS
/root/adb_main.sh shell am start -a android.settings.NOTIFICATION_SETTINGS
/root/adb_main.sh shell am start -a android.settings.MANAGE_ALL_APPLICATIONS_SETTINGS
```

---

## 2. Communication & Messaging

### 2.1 Gmail — Open Inbox
```bash
# Main inbox
/root/adb_main.sh shell am start -n com.google.android.gm/com.google.android.gm.ConversationListActivityGmail

# Search within Gmail
/root/adb_main.sh shell am start -a com.google.android.gms.actions.SEARCH_ACTION -e query "search term" -n com.google.android.gm/com.google.android.gm.ConversationListActivityGmail

# Compose new email
/root/adb_main.sh shell am start -a android.intent.action.SENDTO -d "mailto:user@example.com" --es android.intent.extra.SUBJECT "Subject" --es android.intent.extra.TEXT "Body"
```

### 2.2 Messages (SMS/RCS)
```bash
# Main conversation list
/root/adb_main.sh shell am start -n com.google.android.apps.messaging/.ui.ConversationListActivity

# New message to number
/root/adb_main.sh shell am start -a android.intent.action.SENDTO -d "sms:+15551234567" --es android.intent.extra.TEXT "Hello"

# New MMS with attachment (requires file URI)
/root/adb_main.sh shell am start -a android.intent.action.SEND -t "image/*" --eu android.intent.extra.STREAM "file:///path/to/image.jpg"
```

### 2.3 Phone / Dialer
```bash
# Open dialer
/root/adb_main.sh shell am start -n com.google.android.dialer/.extensions.GoogleDialtactsActivity

# Direct dial (requires CALL_PHONE permission)
/root/adb_main.sh shell am start -a android.intent.action.CALL -d "tel:+15551234567"

# Open call log
/root/adb_main.sh shell am start -a android.intent.action.VIEW -d "content://call_log/calls"
```

---

## 3. Media & Camera

### 3.1 Camera — Capture Photo/Video
```bash
# Launch camera app
/root/android_ctl.sh app com.sec.android.app.camera

# Capture still image (via media store intent)
/root/adb_main.sh shell am start -a android.media.action.IMAGE_CAPTURE

# Capture video
/root/adb_main.sh shell am start -a android.media.action.VIDEO_CAPTURE

# With specific output
/root/adb_main.sh shell am start -a android.media.action.IMAGE_CAPTURE --eu android.intent.extra.STREAM "file:///sdcard/DCIM/test.jpg"
```

### 3.2 Media Playback
```bash
# Play audio file
/root/adb_main.sh shell am start -a android.intent.action.VIEW -d "file:///sdcard/Music/song.mp3" -t "audio/*"

# Play video file
/root/adb_main.sh shell am start -a android.intent.action.VIEW -d "file:///sdcard/Movies/video.mp4" -t "video/*"
```

---

## 4. System Controls & Settings

### 4.1 Quick Settings & Notifications
```bash
# Expand notification shade
/root/android_ctl.sh shade

# Expand quick settings panel
/root/android_ctl.sh qs

# Post custom notification (great for automation feedback)
/root/android_ctl.sh notif "Automation" "Task completed successfully"
```

### 4.2 Device Settings (via settings put/get)
```bash
# Read a setting
/root/android_ctl.sh get global adb_enabled
/root/android_ctl.sh get secure location_mode
/root/android_ctl.sh get system screen_off_timeout

# Write global setting (no auth needed)
/root/android_ctl.sh put global stay_on_while_plugged_in 3

# Write secure setting (requires putf / WRITE_SECURE_SETTINGS)
/root/android_ctl.sh putf secure location_mode 3
```

### 4.3 Display & Power
```bash
# Screen size & density
/root/adb_main.sh shell wm size
/root/adb_main.sh shell wm density

# Keep screen on while charging
/root/android_ctl.sh put global stay_on_while_plugged_in 3

# Screen timeout (ms)
/root/android_ctl.sh put system screen_off_timeout 30000

# Brightness (0-255, requires WRITE_SETTINGS)
/root/adb_main.sh shell settings put system screen_brightness 200
/root/adb_main.sh shell settings put system screen_brightness_mode 0  # manual mode
```

### 4.4 Audio
```bash
# Volume levels (0-max, varies by stream)
/root/adb_main.sh shell media volume --stream 3 --set 10  # STREAM_MUSIC
/root/adb_main.sh shell media volume --stream 4 --set 5   # STREAM_ALARM
/root/adb_main.sh shell media volume --stream 5 --set 7   # STREAM_NOTIFICATION
/root/adb_main.sh shell media volume --stream 2 --set 8   # STREAM_RING

# Mute/unmute
/root/adb_main.sh shell media volume --stream 3 --set 0
```

---

## 5. Input Simulation

### 5.1 Text Input
```bash
# Type text (spaces become %s)
/root/android_ctl.sh text "Hello world"

# Type with special chars (escape carefully)
/root/adb_main.sh shell input text "Hello%sworld%21"
```

### 5.2 Key Events
```bash
# Common keycodes
/root/android_ctl.sh key KEYCODE_HOME
/root/android_ctl.sh key KEYCODE_BACK
/root/android_ctl.sh key KEYCODE_APP_SWITCH      # Recent apps
/root/android_ctl.sh key KEYCODE_NOTIFICATION    # Open notifications
/root/android_ctl.sh key KEYCODE_SEARCH
/root/android_ctl.sh key KEYCODE_ENTER
/root/android_ctl.sh key KEYCODE_DEL             # Backspace
/root/android_ctl.sh key KEYCODE_DPAD_UP
/root/android_ctl.sh key KEYCODE_DPAD_DOWN
/root/android_ctl.sh key KEYCODE_DPAD_LEFT
/root/android_ctl.sh key KEYCODE_DPAD_RIGHT
/root/android_ctl.sh key KEYCODE_DPAD_CENTER
/root/android_ctl.sh key KEYCODE_VOLUME_UP
/root/android_ctl.sh key KEYCODE_VOLUME_DOWN
/root/android_ctl.sh key KEYCODE_POWER
/root/android_ctl.sh key KEYCODE_CAMERA
```

### 5.3 Touch & Gestures
```bash
# Tap (x, y in pixels)
/root/android_ctl.sh tap 540 1200

# Long press (hold)
/root/android_ctl.sh hold 540 1200 2000   # 2 second hold

# Swipe (x1, y1, x2, y2, duration_ms)
/root/android_ctl.sh swipe 540 2000 540 500 300   # Scroll up
/root/android_ctl.sh swipe 540 500 540 2000 300   # Scroll down
/root/android_ctl.sh swipe 100 1170 1000 1170 300 # Swipe left
/root/android_ctl.sh swipe 1000 1170 100 1170 300 # Swipe right
```

---

## 6. Permissions & Package Management

### 6.1 Runtime Permissions
```bash
# Grant
/root/android_ctl.sh grant com.example.app android.permission.CAMERA
/root/android_ctl.sh grant com.example.app android.permission.RECORD_AUDIO
/root/android_ctl.sh grant com.example.app android.permission.ACCESS_FINE_LOCATION

# Revoke
/root/android_ctl.sh revoke com.example.app android.permission.CAMERA

# List granted permissions for a package
/root/adb_main.sh shell dumpsys package com.example.app | grep -A 100 "runtime permissions:"
```

### 6.2 Special Permissions (via appops)
```bash
# Check appops mode
/root/adb_main.sh shell appops get com.example.app CAMERA
/root/adb_main.sh shell appops get com.example.app RECORD_AUDIO

# Set appops (allow/ignore/deny)
/root/adb_main.sh shell appops set com.example.app CAMERA allow
/root/adb_main.sh shell appops set com.example.app SYSTEM_ALERT_WINDOW allow
```

### 6.3 Package Operations
```bash
# List installed packages
/root/adb_main.sh shell pm list packages
/root/adb_main.sh shell pm list packages -3   # third-party only
/root/adb_main.sh shell pm list packages -d   # disabled only
/root/adb_main.sh shell pm list packages -e   # enabled only

# Package info
/root/adb_main.sh shell dumpsys package com.example.app | head -50
/root/adb_main.sh shell pm path com.example.app

# Enable/disable component
/root/adb_main.sh shell pm enable com.example.app/com.example.app.MainActivity
/root/adb_main.sh shell pm disable com.example.app/com.example.app.MainActivity

# Force stop
/root/android_ctl.sh stop com.example.app

# Clear app data
/root/adb_main.sh shell pm clear com.example.app
```

---

## 7. Screenshots & Screen Recording

### 7.1 Screenshots
```bash
# Via android_ctl.sh (pulls to /root/devspace/tmp/)
/root/android_ctl.sh shot myscreenshot

# Burst mode (multiple rapid captures)
/root/android_ctl.sh burst myshot 10
/root/android_ctl.sh burst myshot 5 com.example.app/com.example.app.MainActivity  # with app launch

# Direct screencap
/root/adb_main.sh shell screencap -p /data/local/tmp/shot.png
/root/adb_main.sh pull /data/local/tmp/shot.png /root/devspace/tmp/shot.png
```

### 7.2 Screen Recording
```bash
# Via android_ctl.sh (max 180s)
/root/android_ctl.sh record 60 myrecording

# Direct (more control)
/root/adb_main.sh shell screenrecord --time-limit 60 --bit-rate 8000000 /data/local/tmp/rec.mp4
/root/adb_main.sh pull /data/local/tmp/rec.mp4 /root/devspace/tmp/rec.mp4
```

---

## 8. File Transfer & Storage

### 8.1 Push / Pull
```bash
# Push file to device
/root/adb_main.sh push /root/local/file.txt /sdcard/Download/file.txt

# Pull file from device
/root/adb_main.sh pull /sdcard/Download/file.txt /root/devspace/tmp/file.txt

# Push directory (recursive)
/root/adb_main.sh push /root/local/dir/ /sdcard/Download/dir/

# Sync (only newer files)
/root/adb_main.sh sync /root/local/dir/ /sdcard/Download/dir/
```

### 8.2 File Operations on Device
```bash
# List files
/root/adb_main.sh shell ls -la /sdcard/Download/

# Create directory
/root/adb_main.sh shell mkdir -p /sdcard/Download/newdir

# Remove file
/root/adb_main.sh shell rm /sdcard/Download/file.txt

# Copy on device
/root/adb_main.sh shell cp /sdcard/Download/src.txt /sdcard/Download/dst.txt

# View file content
/root/adb_main.sh shell cat /sdcard/Download/file.txt
```

---

## 9. Debugging & Inspection

### 9.1 Process & System Info
```bash
# Device info (battery, memory, storage, etc.)
/root/android_ctl.sh info

# Current focus (window + activity)
/root/android_ctl.sh focus

# Running processes
/root/adb_main.sh shell ps -A | grep com.example

# Process details
/root/adb_main.sh shell dumpsys activity processes com.example.app

# Memory info for package
/root/adb_main.sh shell dumpsys meminfo com.example.app

# Battery stats
/root/adb_main.sh shell dumpsys batterystats
```

### 9.2 Logcat
```bash
# Follow logcat (filtered)
/root/adb_main.sh shell logcat -s "MyTag:*" "*:E"

# Dump recent logs
/root/adb_main.sh shell logcat -d -t 100 > /root/devspace/tmp/logcat.txt

# Clear logcat
/root/adb_main.sh shell logcat -c
```

### 9.3 Network
```bash
# IP addresses
/root/adb_main.sh shell ip addr show wlan0

# DNS
/root/adb_main.sh shell getprop net.dns1
/root/adb_main.sh shell getprop net.dns2

# Ping (if available)
/root/adb_main.sh shell ping -c 3 8.8.8.8

# Netstat
/root/adb_main.sh shell netstat -tuln
```

---

## 10. Intent Actions Reference

### 10.1 Common Intent Actions
| Action | Use Case | Example |
|--------|----------|---------|
| `android.intent.action.VIEW` | Open URL/file/content | `am start -a VIEW -d "https://..."` |
| `android.intent.action.SEND` | Share content | `am start -a SEND -t "text/plain" --es EXTRA_TEXT "hi"` |
| `android.intent.action.SENDTO` | Send to specific target | `am start -a SENDTO -d "mailto:..."` |
| `android.intent.action.MAIN` | Launch main entry | `am start -a MAIN -c LAUNCHER -n pkg/.Activity` |
| `android.media.action.IMAGE_CAPTURE` | Take photo | `am start -a IMAGE_CAPTURE` |
| `android.media.action.VIDEO_CAPTURE` | Record video | `am start -a VIDEO_CAPTURE` |
| `android.settings.*` | Open settings screen | `am start -a SETTINGS` |
| `com.google.android.gms.actions.SEARCH_ACTION` | Search in app | `am start -a SEARCH_ACTION -e query "term"` |

### 10.2 Common Intent Extras
| Extra Key | Type | Description |
|-----------|------|-------------|
| `android.intent.extra.TEXT` | String | Text content for SEND/VIEW |
| `android.intent.extra.SUBJECT` | String | Email subject |
| `android.intent.extra.STREAM` | Uri | File/media URI |
| `android.intent.extra.EMAIL` | String[] | Recipient emails |
| `android.intent.extra.PHONE_NUMBER` | String | Phone number for dialer |
| `query` | String | Search query (Google apps) |

---

## 11. Playbook Integration

### 11.1 Playbook Format (YAML)
```yaml
name: "Open Gmail and Search"
description: "Launch Gmail, search for term, screenshot result"
version: 1
tags: [gmail, search]

steps:
  - action: app
    package: "com.google.android.gm"
    description: "Launch Gmail"

  - action: wait
    ms: 2000

  - action: deeplink
    scheme: "com.google.android.gms.actions.SEARCH_ACTION"
    data: ""
    extras:
      query: "important email"
    description: "Search Gmail"

  - action: wait
    ms: 3000

  - action: shot
    name: "gmail-search-result"
```

### 11.2 Run Playbook
```bash
/root/playbook_run.sh list                    # List all playbooks
/root/playbook_run.sh validate open-gmail     # Validate syntax
/root/playbook_run.sh run open-gmail          # Execute
/root/playbook_run.sh run open-gmail --dry-run # Dry run (no device commands)
```

---

## 12. Automation Patterns & Best Practices

### 12.1 Wait Strategies
```bash
# Wait for app to come to foreground (via android_ctl.sh)
/root/android_ctl.sh waitfor com.google.android.gm 10

# Simple sleep
sleep 2

# Poll for condition
for i in {1..10}; do
  top=$(/root/adb_main.sh shell dumpsys activity activities | grep -m1 topResumedActivity)
  [[ "$top" == *"com.google.android.gm"* ]] && break
  sleep 1
done
```

### 12.2 Robust Coordinates (Resolution Independent)
```bash
# Get screen size, compute relative position
size=$(/root/adb_main.sh shell wm size | grep -oP '\d+x\d+')
w=${size%x*}; h=${size#*x}
x=$((w / 2))           # Center X
y=$((h * 80 / 100))    # 80% down
/root/android_ctl.sh tap $x $y
```

### 12.3 Error Handling Pattern
```bash
run_step() {
  local desc="$1"; shift
  echo "[$(date +%H:%M:%S)] $desc"
  if ! "$@"; then
    echo "FAILED: $desc" >&2
    /root/android_ctl.sh notif "Automation Failed" "$desc"
    return 1
  fi
  return 0
}

run_step "Launch Gmail" /root/android_ctl.sh app com.google.android.gm || exit 1
run_step "Wait for load" sleep 2
run_step "Search" /root/adb_main.sh shell am start -a com.google.android.gms.actions.SEARCH_ACTION -e query "test" -n com.google.android.gm/com.google.android.gm.ConversationListActivityGmail || exit 1
```

---

## 13. Device-Specific Notes (SM-S721B, Android 16)

### 13.1 Verified Working
- ✅ All `android_ctl.sh` actions
- ✅ Screenshots & screen recording
- ✅ `settings put global/secure/system`
- ✅ `pm grant/revoke` runtime permissions
- ✅ `am start` for all listed packages
- ✅ `input text/keyevent/tap/swipe`
- ✅ `cmd notification post`

### 13.2 Known Constraints
- **Greenify** runs as accessibility service — kills background apps mid-automation. Exclude target apps in Greenify or disable during runs.
- **Signal 36 (BIONIC_SIGNAL_PROFILER)** kills short-lived processes. All scripts must start with `trap '' 36`. Batch operations in single shell session.
- **Wireless ADB port rotates** on every debugging restart. Always use `/root/adb_main.sh` which re-resolves.
- **No root** — Tier 3 (Magisk/KernelSU) unavailable on Android 16/Exynos 2400. Everything here works at Tier 1 (adb shell) or Tier 2 (Shizuku/rish).

### 13.3 Useful Device Properties
```bash
/root/adb_main.sh shell getprop ro.product.device        # r12s (stable identity)
/root/adb_main.sh shell getprop ro.build.version.release # 16
/root/adb_main.sh shell getprop ro.build.version.sdk     # 36
/root/adb_main.sh shell getprop ro.hardware              # exynos2400
```

---

## 14. Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `devscope: DENIED` | Device not authorized for command class | Edit `/root/devscope/devices.md` to allow |
| `no adb device` | ADB disconnected | Run `/root/adb_main.sh` to reconnect |
| `Error type 3` on am start | Activity not found / not exported | Verify package/activity with `dumpsys package` |
| Permission denied on settings put | Secure setting without putf | Use `putf` or `android_ctl.sh putf` |
| Coordinates wrong | Hardcoded for different resolution | Use dynamic calculation (§12.2) |
| App killed mid-run | Greenify | Disable Greenify or whitelist app |
| Script exits 164 | Signal 36 kill | Add `trap '' 36` at script top; batch commands |

---

## 15. Related Files

| File | Description |
|------|-------------|
| `/root/android_ctl.sh` | Main command wrapper |
| `/root/adb_main.sh` | Phone ADB connection resolver |
| `/root/playbook_run.sh` | Playbook executor |
| `/root/playbooks/` | YAML playbook library |
| `/root/devscope/devices.md` | Device authorization scope |
| `/root/dev-lab-memory/wiki/ADB-SHELL-CAPABILITIES.md` | Full capability audit |
| `/root/dev-lab-memory/wiki/AUTOMATION-PLAYBOOK.md` | Playbook architecture |

---

*Handbook generated from live device verification. Re-run `/root/shell_caps.sh` to audit current capabilities.*