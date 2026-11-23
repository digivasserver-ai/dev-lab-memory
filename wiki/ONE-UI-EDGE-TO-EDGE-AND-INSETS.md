# One UI edge-to-edge: the real inset map on the SM-S721B, and what the lab can actually remove

Owner ask (2026-11-23): *"the idea is to have the whole screen with no borders using whole edge"*.
Follow-on to the cutout question ("can you set my cutout to not exist") and to
`wiki/ONE-UI-CONTAINERS-AND-USER-LIMITS.md`. Device `r12s` = Samsung SM-S721B (Galaxy S24 FE),
Android 17 / SDK 37, One UI, non-root, driven over wireless ADB via `/root/adb_main.sh`.

**Headline: the top of this phone is already borderless, the sides lose nothing to curvature, and
the only real border is a 135 px band at the bottom that a settings write cannot remove.** The
decisive lever is app-side, not system-side, because the framework already hands apps all
1080x2340 rows.

## 1. Panel geometry (VERIFIED 2026-11-23, `dumpsys display` + `getprop`)

| quantity | pixels | physical | how |
|---|---|---|---|
| panel | 1080 x 2340 | **71.0 x 154.0 mm** | `386.366 x 385.948 dpi` in `dumpsys display` |
| diagonal | 2577 px | **169.6 mm = 6.68 in** | computed |
| density | `ro.sf.lcd_density=450` -> scale 2.8125 -> 384 x 832 dp | 1 dp = 0.185 mm | `getprop`, config `sw384dp w384dp h832dp 450dpi` |
| pixel pitch | 1 px | **0.0658 mm** | 25.4 / 385.8 ppi |
| effective ppi | — | **386** | measured, not the rounded marketing figure |
| corner radius | 113 px | **7.43 mm** | `RoundedCorners (113,113)(967,113)(967,2227)(113,2227)` |
| resolution choices | — | **none** | `supportedModes` lists only 1080x2340 @ 120.00001 Hz and @ 60 Hz — no WQHD mode exists to lose |

`modeId 1` = 120 Hz, `modeId 2` = 60 Hz. See the trap in section 6.

## 2. Front camera hole (VERIFIED 2026-11-23, `dumpsys window | grep Cutout`)

```
insets       = Rect(0, 92 - 0, 0)          -> top band 92 px = 32.7 dp = 6.05 mm
boundingRect = Rect(506, 24 - 574, 92)     -> 68 x 68 px
cutoutSpec   = M 0,0 M 0,8.5333 a 12.0889,12.0889 ... Z @dp   (a circle, r = 12.0889 dp)
mDisplayCutoutTouchableRegionSize = 34     (px)
```

| | px | mm from glass |
|---|---|---|
| hole diameter | 68 | **4.47** |
| centre, x | 540 | **35.53 = dead centre** (half of 71.0) |
| centre, y | 58 | **3.82** |
| top of hole | 24 | 1.58 |
| bottom of hole | 92 | 6.05 |

A 4.5 mm circle, perfectly centred, inside the 6.05 mm status band. Because it is centred and not
off to a side, **x 506-574 / y 24-92 is physically covered** — that is exactly where a centred
toolbar title or back chevron would land. Rule: paint there, never put a tap target there.
The module is the 10 MP f/2.2 front unit (RECORDED, spec sheet).

## 3. The inset map — the literal answer to "no borders" (VERIFIED 2026-11-23)

Sampled from `dumpsys window | grep -E 'InsetsSource id=.*type=(statusBars|navigationBars)'`
**with Termux in the foreground**, which matters: it proves the state for that app, not device-wide.

| edge | measured | verdict |
|---|---|---|
| top | `statusBars frame=[0,0][1080,92] visible=false` | **hidden in that app** — no status icons in the capture |
| app area | `mAppBounds=Rect(0,0-1080,2340)` | app receives the **full panel**, all 2340 rows |
| bottom | `navigationBars frame=[0,2205][1080,2340] visible=true` | **135 px = 48 dp = 8.88 mm**, a 71.0 x 8.9 mm strip, **5.77% of panel height** — the only true border |
| left / right | `waterfall=Insets{left=0,top=0,right=0,bottom=0}` | panel is **flat**; no curved-edge dead zone, nothing lost |
| corners | radius 113 px | masking only; an edge-to-edge app draws straight through them |

So the ask is already half-satisfied by the OS, and the remaining border is one bar.

## 4. Levers tried, and what each is actually worth

| lever | command | outcome | verdict |
|---|---|---|---|
| gesture navigation (kills the 135 px bar) | `settings put secure navigation_mode 2` + `navigation_bar_gesture_hint 0` | both wrote and read back `2` / `0`, **inset unchanged**, buttons still rendered in the capture | **DEFECT-55 — inert.** One UI rebuilds the nav window only from its own Settings screen |
| AOSP global immersive | `global policy_control=immersive.status=*` | the key is **already present** on this device; not honoured device-wide | do not rely on it |
| hide bars per app | app-side `WindowInsetsControllerCompat.hide(systemBars())` | works without root | **the real lever** (section 5) |
| draw into the cutout band | app-side `LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS` | works without root, per app | **the real lever** |
| remove the cutout system-wide | needs an RRO on `config_mainBuiltInDisplayCutout` / root | refused | impossible here (see containers doc) |
| remove corner radius | `config_roundCornerRadius` is overlay-protected | refused | impossible here |
| Extra dim | `secure reduce_bright_colors_activated 1 -> 0` | applied, read back 0 | done, and it mattered for clarity |
| `dim_screen` | lives in **system** (`system|dim_screen=1`), not secure/global | = the "Dim screen" quick-settings tile latch; `global auto_dim_screen=1` is Samsung's battery auto-dim | semantics **resolved**; benign, but if brightness drops unprompted these are the two keys |
| Developer-options mutations | `simulate_color_space`, `force_msaa`, `disable_overlays`, `app_process_limit` | **all null** | no colour hazard active. `settings_change_history` shows those rows were touched in a 41 s window today, then left unset |

Animation scales from the same window are inconsistent but harmless to clarity:
`animator_duration_scale=1.5`, `transition_animation_scale=0.0`, `window_animation_scale=0.5`.

## 5. App-side edge-to-edge — the decisive part

`mAppBounds` already equals the full panel, so the bars are overlays, not walls. This is the
difference between "the bar is hidden" and "my pixels reach the edge":

```kotlin
enableEdgeToEdge()
window.attributes.layoutInDisplayCutoutMode =
    WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS
```

```kotlin
Scaffold(contentWindowInsets = WindowInsets(0))
Modifier.windowInsetsPadding(WindowInsets.displayCutout)               // dodge the 68 px hole
Modifier.windowInsetsPadding(WindowInsets.mandatorySystemGestures)     // keep back-swipe live
```

```html
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
padding: env(safe-area-inset-top) env(safe-area-inset-right)
         env(safe-area-inset-bottom) env(safe-area-inset-left);
```

```kotlin
WindowInsetsControllerCompat(window, view).apply {
    hide(WindowInsetsCompat.Type.systemBars())
    systemBarsBehavior = BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
}
```

Two limits that are physical, not software: content under the camera hole is unviewable in
x 506-574 / y 24-92, and the bottom 135 rows stay **gesture-owned**
(`back_gesture_inset_scale_left/right=1.0`, full width) — edge-to-edge there is paint-only.

## 6. Font and clarity profile applied the same day (VERIFIED 2026-11-23)

`/root/display_clarity.sh --apply` (snapshot `/root/display_clarity.state`, `--revert` restores,
`--status` is read-only):

| key | table | was | now | why |
|---|---|---|---|---|
| `font_weight_adjustment` | secure | **300** | 0 | Android 15+ weight boost (0/75/150/225/300) — was at maximum, filling glyph counters |
| `bold_text` | global | 1 | 0 | One UI bold on top of the boost = double-bold |
| `reduce_bright_colors_activated` | secure | 1 (level 47) | 0 | Extra dim crushes the contrast that makes thin strokes readable |
| `screen_brightness` | system | 66 (26%) | 110 (43%) | 26% on AMOLED starves glyph edges |
| `refresh_rate_mode` | secure | 0 | 1 | Standard -> Adaptive |

`font_scale` was already `1.0` and `font_size` already `2`: **size was never the problem**. At
386 ppi a 12sp label is a 33.8 px em. The rule for this panel is **tune weight, not size**.
If strokes now read too thin, `settings put secure font_weight_adjustment 75` is the next step —
do not re-enable `bold_text` alongside it.

**DEFECT-56 — the refresh-rate "proof" was a sampling artifact.** `modeId 2 -> 1` after the write
looked like a certificate for 120 Hz; re-read later it was `modeId 2` again. Under Adaptive the
panel **idles at 60 Hz and climbs to 120 Hz only during animation**, so a single `modeId` read
proves only which mode is *selected*, never the instantaneous rate. Sample during a scroll, or
drop the claim.

Subpixel caveat, honestly scoped: pixel geometry was measured, the emitter matrix was not.
Dynamic AMOLED 2X at FHD+ is an RGBG arrangement, so nominal 386 ppi overstates real colour
resolution and FreeType is limited to grayscale AA — no subpixel smoothing available. That is why
weight control matters more here than on an LCD.

## 7. Reproduction (signal-36 safe: one process, many checks)

`trap '' 36` first if you wrap this in a script. **Pin every `adb shell` to `</dev/null`** —
`adb shell` eats the `while read` loop's stdin and silently processes one key (see the same trap in
`/root/display_clarity.sh`).

```python
import subprocess
ADB="/root/adb_main.sh"
def sh(cmd):
    r=subprocess.run([ADB,"shell",cmd],stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=90)
    return r.stdout.replace("\r","") or "<EMPTY=INCONCLUSIVE>"
print(sh("dumpsys window | grep -E 'InsetsSource id=.*type=(statusBars|navigationBars)|mAppBounds'"))
print(sh("dumpsys display | grep -iE 'physical|supportedModes|modeId|Cutout'"))
print(sh("settings list secure | grep -iE 'navigation|cutout|dim'"))
```

```
/root/adb_main.sh shell "getprop ro.sf.lcd_density"            </dev/null
/root/display_clarity.sh --status
/root/display_clarity.sh --revert
```

## 8. Open items

- **`global font_style_index=1`** — a non-default font *style* is selected. Needs an owner look at
  Settings -> Display -> Font size and style -> Font style. Do **not** write this key blind: it
  indexes a list and a wrong value can blank the typeface.
- **High-contrast theme active** — `current_sec_active_themepackage=com.samsung.High_contrast_theme_II`
  with `.app`/`.home`/`.wallpaper` overlays `[x]`. It can help legibility, so it is the owner's call,
  but it is not the designed palette.
- `secure enhanced_comfort_font_value=0` — One UI's re-shaped readability face is off; optional A/B.
- The nav-bar border is **unsolved**: either the owner taps Navigation system -> Swipe gestures, or
  the lab drives that screen / restarts SystemUI (~2 s status-bar flicker) when the phone is free.
- `za.co.gotyme` still absent — **DEFECT-54**, unrelated to display but open on the same device.
- Scripts and state live **outside git**: `/root/display_clarity.sh`, `/root/display_clarity.state`,
  `/root/edge_to_edge.state`. A `save point` is what captures them.

## 9. Sources

- Galaxy S24 FE official specs (6.7" FHD+ Dynamic AMOLED 2X, 120 Hz, 10 MP f/2.2 front):
  https://www.samsung.com/africa_en/smartphones/galaxy-s/galaxy-s24-fe-graphite-128gb-sm-s721bzkbafb/
- Samsung Mobile Press spec sheet: https://www.samsungmobilepress.com/media-assets/galaxy-s24-fe?tab=specs
- Device guide (panel and camera detail): https://deviceguides.ee.co.uk/samsung/galaxy-s24-fe-android-14/specifications/
- Display cutout API and `LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS`:
  https://developer.android.com/develop/ui/views/layout/display-cutout
- Edge-to-edge and window insets: https://developer.android.com/develop/ui/views/layout/edge-to-edge
- `font_weight_adjustment` range and the 300 maximum in practice:
  https://www.reddit.com/r/tasker/comments/13c17yy/samsung_secure_settings_font_weight_adjustment/
- Text size / weight accessibility guidance: https://support.google.com/accessibility/android/answer/11183305?hl=en
