# Desktop home-screen layers — workspace / "My Computer" storage map / app list: the Android logic, pulled live from r12s

**Built 2026-12-18 (owner concept, admin agent).** Owner ask, verbatim: *"Home screen like desktop homescreen one open mycomputer its a map to storage and utility There is a apps list layer - pull logic from android regarding this layer"*.

The concept: a desktop-style home screen where one entry ("My Computer") opens a map of storage and utilities, plus a separate **apps list layer**. This doc pulls the logic for those layers out of Android itself — live probes on the lab phone (SM-S721B, r12s, Android 17/SDK 37, patch 2026-11-05 build `S721BXXSGEZK1`) plus the two APKs that implement them, pulled and class-mapped. Everything device-read is **VERIFIED 2026-12-18** with its repro command; platform-internal mechanics that could not be observed are tagged **RECORDED** (AOSP knowledge, not re-derived here).

Artifacts (SHA-256 in `SHA256SUMS` beside them): `/root/artifacts/desktop-layer-20261218/` — `TouchWizHome_2017.apk` (62,503,052 B), `myfiles.apk` (59,203,456 B), `launcher_acts.txt` (204 lines).

---

## 0. The three layers, and how Android wires them

A desktop-shaped home screen is not one Android feature; it is **three layers with three different contracts**, and the desktop metaphor is the launcher composing them:

| layer | desktop analogue | Android implementation | contract / entry point |
|---|---|---|---|
| **Workspace** | the desktop itself (pages, icons, dock, folders, widgets) | the HOME-role app (here: One UI Home, pkg `com.sec.android.app.launcher`) | `Intent(ACTION_MAIN)` + `CATEGORY_HOME`, or the `android.app.role.HOME` role |
| **"My Computer"** | file explorer = map to storage + utilities | My Files (user face) over SAF + StorageManager; DocumentsUI (system SAF browser) | `StorageManager` volumes → `DocumentsProvider` roots → directories; settings panels via intents |
| **Apps list** | start menu / all-programs list | the drawer — a **state of the same launcher process**, fed by PackageManager resolution | `Intent(ACTION_MAIN)` + `CATEGORY_LAUNCHER`, `queryIntentActivities` per user |

The key structural fact: **the apps list is not a separate app**. It is the launcher's own second surface (swipe-up state), built from PackageManager intent resolution and kept live by package-change callbacks. That is the logic the owner asked for, so §2 goes deepest on it.

---

## 1. The contracts, verified live on r12s

### 1.1 HOME role (workspace layer entry) — VERIFIED 2026-12-18

```
cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME
cmd package query-activities --components -a android.intent.action.MAIN -c android.intent.category.HOME
```

- Default HOME = `com.sec.android.app.launcher/.activities.LauncherActivity`, `isDefault=true`.
- **7 HOME-capable activities** coexist on this device (the role is a race, not a monopoly):
  1. `com.sec.android.app.launcher/.activities.LauncherActivity` (default, One UI Home)
  2. `com.devbay.launcher/.HomeAlias` (third-party)
  3. `dev.digivas.homelab/.MainActivity` (**the lab's own app already registers as a home candidate**)
  4. `neion.nlchr2/.MainActivity`
  5. `net.nhiroki.bluelineconsole/.applicationMain.HomeActivity`
  6. `uk.nktnet.webviewkiosk/.HomeActivity`
  7. `com.android.settings/.FallbackHome` (system fallback while the real launcher loads)
- `cmd role role-holders android.app.role.HOME` does **not exist** on this build ("Unknown command") — the role is queried through package queries, not that verb. RECORDED: the documented verbs are `cmd role get-role-holders` / `role-holders` variants that differ across builds; on this build use `query-activities` + `dumpsys`.
- Launcher APK identity quirk (VERIFIED): `pm path com.sec.android.app.launcher` → `/system/priv-app/TouchWizHome_2017/TouchWizHome_2017.apk`. The **file name is historical**; `versionName=18.0.07.53` is One UI Home. Do not read "TouchWizHome_2017" as "an old launcher is installed".

### 1.2 Apps-list input (LAUNCHER resolution) — VERIFIED 2026-12-18

```
cmd package query-activities --components -a android.intent.action.MAIN -c android.intent.category.LAUNCHER
```

- **204 activities / 203 unique packages** carry a MAIN+LAUNCHER filter (one package lists two entry activities). Full list: `/root/artifacts/desktop-layer-20261218/launcher_acts.txt`.
- This raw set is the drawer's *input*, not its output. The drawer then (RECORDED, AOSP): filters disabled components, applies per-user visibility, sorts by locale collator, and pages them. Live context on this device: 700 packages total / 212 third-party / **141 disabled** — disabled packages never reach the drawer (PackageManager enabled-state gate).
- The list itself never includes the launcher's own icon (One UI Home has no LAUNCHER activity — confirmed by absence in the 204).

### 1.3 Storage map (My Computer layer) — VERIFIED 2026-12-18

```
dumpsys mount | grep -E "StorageVolume|state="
content query --uri content://com.android.externalstorage.documents/root
grep -E "emulated|fuse" /proc/mounts
```

- **One volume**: `type=EMULATED`, `mountFlags=PRIMARY|VISIBLE_FOR_WRITE`, `mountUserId=0`, `state=MOUNTED`. No SD, no USB attached at probe time (the two lab USB disks are not currently mounted — see `wiki/USB-DRIVE.md`).
- Mount stack: `/storage/emulated` is **FUSE** (`/dev/fuse ... /storage/emulated fuse`), with a pass-through `dm-72` f2fs mount at `/mnt/pass_through/0/emulated` — i.e. the shared-storage "map" is a FUSE view over the same f2fs partition the OS root lives on.
- **SAF root query works from shell**: `root_id=primary`, `document_id=primary:`, title `Digivas.server's S24 FE`, `flags=1114139`, provider `com.android.externalstorage` (v17). This is the exact object a "My Computer" UI walks: root → children documents.
- The actual directory map at the top of shared storage (VERIFIED): `Alarms, Android, DCIM, Desktop, Dev-Lab, DevLab-Apps, DevLab-State, Documents, Download, LEBA, Movies, Music, Notifications, Pictures, Recordings, RetroArch, ...` (30+ entries incl. lab dirs).

---

## 2. The apps list layer — the logic the owner named

### 2.1 Platform mechanics (RECORDED — AOSP Launcher3/PackageManager, not re-derived on device)

1. **Source of truth**: `PackageManager.queryIntentActivities(new Intent(ACTION_MAIN).addCategory(CATEGORY_LAUNCHER), userId)` — the same call `cmd package query-activities` makes. Every app that wants to appear in the list declares that filter; there is no registration service to join.
2. **Filtering gates** (in order): component enabled state → app hidden for user (`pm hide-user` / LauncherApps) → per-profile visibility (work profile apps appear only for that user's handle) → TV variant uses `CATEGORY_LEANBACK_LAUNCHER` instead.
3. **Icon pipeline**: `ActivityInfo.loadIcon()` → for adaptive icons an `AdaptiveIconDrawable` composed of background + foreground + mask layers, plus a monochrome layer for themed icons. The launcher caches these (icon cache keyed by package + version).
4. **Label pipeline**: `ActivityInfo.loadLabel()` localized; the drawer sorts with a `java.text.Collator` for the current locale.
5. **Liveness**: the launcher registers `LauncherApps` callbacks (`onPackageAdded/Removed/Changed`, `onPackageUserAdded/Removed`) so the list updates without a restart — this is why installing an app makes it appear in the drawer instantly.
6. **Extra surfaces on top of the same list**: pinned/managed shortcuts (`ShortcutManager`), app suggestions, and per-icon badges — all derived from the same resolved set.

### 2.2 One UI Home's own implementation of the layer — VERIFIED 2026-12-18 from the pulled APK

Class map of `TouchWizHome_2017.apk` (5 dex, 339 classes under `com.sec.android.app.launcher`), the parts that implement the apps-list layer:

- **Drawer/app-list config surface** — `plugins/v2/HomePlugin$Property$*`: `AppsGrid`, `AppsCoverGrid`, `AppsSortType`, `AppsKeepScroll` (+`$Direction`), `AppsPageLooping`, `AppsFinderAccess`, `IconView$ShowLabelOnApps`, `IconView$UseCustomLabel`, `IconView$DefaultIconSize`, `IconView$IconScale`. The drawer's grid size, sort order, scroll retention and label visibility are **plugin properties**, i.e. data-driven settings, not hardcoded UI.
- **Edge-panel app list** — `plugins/v2/EdgePanelPlugin$Property$OpenAppsInAppsEdge`, `OpenAppsOnMainScreen`, `AppsEdgeMoreItems`, `AppsEdgeScrollRecent`: a second, edge-triggered entry into the same apps list.
- **App picker** — `apppicker/AppPickerActivity` (the picker surface used for choosing an app, e.g. defaults/share targets).
- **Overlay apps** — `overlayapps/OverlayAppsService`.
- **Search over the list** — `search/SearchActivity`, `search/SearchTileService` (a QS tile that searches apps).
- **Suggestions** — `appsuggestion/AppSuggestionSettingActivity`, `AppSuggestionBnrCompleteReceiver`.
- **Theming** — `plugins/monetize/Monetize` (+`$SortType`, `$PagedViewListener`): Material You icon theming applied over the list.

### 2.3 What "pulling the logic" means for our own build

A normal app (no root, no special permission) can reproduce all three of these layers:

- **Be the workspace layer**: declare `MAIN`+`HOME`, then `RoleManager.requestRole(ROLE_HOME)` (user confirms once). Precedent on this very device: 6 non-default HOME candidates already registered, including `dev.digivas.homelab`.
- **Be the apps list layer**: `queryIntentActivities(MAIN/LAUNCHER)` for the initial list + `LauncherApps` callbacks for liveness + `loadIcon/loadLabel` for rendering. No permission needed — reading the package list is public.
- **Be the "My Computer" layer**: `StorageManager.getStorageVolumes()` for the volume map; SAF for the tree (see §4's wall: a tree grant is mandatory for writes via ExternalStorageProvider — `wiki/PURESHELL-USB-COPY-20261215.md`, 4108).

---

## 3. The workspace layer — desktop pages, dock, folders, widgets

### 3.1 Architecture (RECORDED, AOSP Launcher3 lineage; One UI Home is Samsung's fork)

- **Workspace** = a `PagedView` of pages; each page is a `CellLayout` grid that places icons/widgets/folders into cells.
- **Hotseat** = a fixed, always-visible bottom row that does not page.
- **Folders** = a cell that expands to a grid of its apps; editable name/colors.
- **Widgets** = `AppWidgetHost`-based; the add-widget surface is `AddItemActivity`.
- **Gestures** = home/up/swipe gestures drive page transitions and the drawer open.

### 3.2 Live evidence from the APK (VERIFIED 2026-12-18)

The same plugin system exposes the workspace's configurable surface:

- `HomePlugin$Property$HomeGrid`, `HomeCoverGrid`, `HomePageLooping`, `HomeHidePageIndicator`, `HomeMode`, `HotseatMaxCount`, `HotseatShow` (+`$Background/$Blur`), `FreeGridEnabled` (+`$AlignGuideLine`, `$LaunchVi...`), `FolderGrid`, `FolderIconGridCols`, `LargeFolderStyle$*`, `PopupFolderStyle$*`, `Widget$CommonScale`, `Widget$CustomContentSizeEnabled`.
- `GesturePlugin$Property$*` — the full home-transition tuning set (durations, interpolators, damping/stiffness, icon scale/move tracking, wallpaper blur/scale): the desktop *feel* is data-driven too.
- `folder/FolderSettingActivity`, `AddItemActivity` (widgets/shortcuts), `globalgesture/TouchInteractionService` (gesture nav), `homepreview/HomePreviewProvider` (home-screen preview for backup/restore).
- **DeX ships inside the home APK**: 50 `com.sec.android.desktopmode/*` classes (connectivity activities/fragments, Hilt-injected) — Samsung's desktop-mode logic is bundled in `TouchWizHome_2017.apk`, relevant precedent if the concept ever targets a desktop-shaped UI.
- **Wall**: the user's actual layout (which icon on which page) lives in the launcher's app-private DB (`/data/data/com.sec.android.app.launcher/databases/`) — unreadable from shell uid, no root. Layout state is INCONCLUSIVE from here; the *logic* above is not affected.

---

## 4. The "My Computer" storage-map layer

### 4.1 The apps that implement it (VERIFIED 2026-12-18)

| package | version | role |
|---|---|---|
| `com.sec.android.app.myfiles` | 15.6.03.3 (updated 2026-10-13, 59.2 MB) | the user-facing "My Computer": categories, storage map, pickers |
| `com.google.android.documentsui` | 17 | system SAF browser (root/provider UI) |
| `com.android.storagemanager` | 17 | system storage usage UI |
| `com.android.externalstorage` | 17 | the SAF provider that exposes `primary:` (= `/storage/emulated/0`) |

My Files' activity map from its dex (VERIFIED): `MainActivity` (category home), `ManageStorageActivity` (the volume/storage map), `NetworkStorageManageActivity` (network storage — SMB etc.), `PickerActivity` + `CopyMovePathPickerActivity` (file pickers other apps can invoke), `DetailsActivity`, `PermissionActivity`, `SettingsActivity`, `SFinderExecutionActivity` (search), `PreviewCompressedActivity` (archive preview), `MultiInstanceLaunchActivity`, `BixbyActivity`.

Its category vocabulary is present in the dex strings (VERIFIED): `Internal storage` ×3, `SD card` ×4, `device_storage` ×1. **Honest limit**: My Files' own dex barely references `DocumentsContract`/`StorageManager`/`MediaStore` directly (0/0/6 refs) — the heavy provider wiring is in obfuscated or library-side code that this pass did not map. The category *vocabulary* is verified; the internal call graph is RECORDED-only.

### 4.2 The map's shape (what a "My Computer" screen walks)

```
StorageManager.getStorageVolumes()          → volumes (here: 1, EMULATED, MOUNTED)
  └─ DocumentsProvider roots                → root "primary" (document_id "primary:")
       └─ document tree                     → directories/files under /storage/emulated/0
            └─ MediaStore categories        → Images/Videos/Audio/Downloads/Documents views
```

Utilities hang off the same screen as intent shortcuts (RECORDED): `ACTION_MANAGE_STORAGE`, `ACTION_APPLICATION_DETAILS_SETTINGS`, the SAF picker (`ACTION_OPEN_DOCUMENT_TREE`) for granting another app a branch of the map.

### 4.3 The wall that defines the design space (VERIFIED, carried from 4108)

Writes through `ExternalStorageProvider` require a **URI permission from `ACTION_OPEN_DOCUMENT_TREE`** — `MANAGE_EXTERNAL_STORAGE` alone does not satisfy it (SecurityException without the grant). So our own "My Computer" layer must be built around the SAF grant flow, not around a storage permission toggle. And the lab's USB-volume history (`wiki/USB-DRIVE.md`, `wiki/USB-INDEX.md`) shows external volumes arrive as either ntfs3-ro or unreadable — the map must render them as *seen-but-limited*, never as writable.

---

## 5. Mapping to the build (CONTROL-CENTER concept, `wiki/CONTROL-CENTER.md`)

The owner's desktop-home concept lands cleanly on existing lab pieces:

1. **Workspace layer** → the home-screen app can BE the launcher (HOME role). `dev.digivas.homelab` already proves the registration works on this device. `apksrc` (card launcher) and the `shell-gui.html` panel are the existing embryos CONTROL-CENTER already names.
2. **Apps list layer** → `queryIntentActivities(MAIN/LAUNCHER)` + `LauncherApps` liveness. 204 entries is the realistic ceiling of what the list can show; the drawer logic (filter → sort → page → icon/label) is ~1 screen of code on top.
3. **"My Computer" layer** → volumes (1 here) → SAF root `primary:` → directory tree, with utility shortcuts. The FUSE-over-f2fs stack means the map is one partition deep on this device until a USB/SD volume appears.
4. **Precedent for the desktop shape**: DeX classes ship inside the home APK itself — Samsung treats "desktop-like" as a launcher feature, not a separate app, which matches the CONTROL-CENTER decision ("one app, functions folded in").

Nothing here is built yet; this is the logic extraction the concept asked for.

---

## 6. Evidence index

| claim | tag | repro |
|---|---|---|
| HOME default + 7 candidates | VERIFIED 2026-12-18 | `cmd package query-activities --components -a android.intent.action.MAIN -c android.intent.category.HOME` |
| 204 LAUNCHER activities / 203 pkgs | VERIFIED 2026-12-18 | same with `-c android.intent.category.LAUNCHER`; list in artifacts |
| Launcher pkg = TouchWizHome_2017.apk, v18.0.07.53 | VERIFIED 2026-12-18 | `pm path com.sec.android.app.launcher`; `dumpsys package` |
| 50 desktopmode (DeX) classes in home APK | VERIFIED 2026-12-18 | dex scan, artifacts `TouchWizHome_2017.apk` sha `0672adad…` |
| Drawer/edge/picker/search class surface | VERIFIED 2026-12-18 | dex scan (same APK) |
| 1 EMULATED volume, FUSE + dm-72 passthrough | VERIFIED 2026-12-18 | `dumpsys mount`; `/proc/mounts` |
| SAF root `primary:` queryable from shell | VERIFIED 2026-12-18 | `content query --uri content://com.android.externalstorage.documents/root` |
| My Files activity map + category strings | VERIFIED 2026-12-18 | dex scan, artifacts `myfiles.apk` sha `57a4844a…` |
| My Files internal provider wiring | RECORDED only | obfuscated; not mapped this pass |
| AOSP drawer mechanics (§2.1), workspace architecture (§3.1) | RECORDED | platform knowledge, not re-derived here |
| launcher layout DB | INCONCLUSIVE | app-private, no root |
| package counts 700/212/141 | VERIFIED 2026-12-18, volatile | `pm list packages [-3|-d] \| wc -l`; differs from F-040's 2026-11-30 snapshot (device OTA'd since) |

Companion docs: `wiki/CONTROL-CENTER.md` (the consolidation concept this feeds), `wiki/PURESHELL-USB-COPY-20261215.md` (the SAF-grant wall), `wiki/USB-DRIVE.md` + `wiki/USB-INDEX.md` (external-volume reality), `wiki/ANDROID-MODE-ORIENTATION.md` (device-work rules this probe followed).