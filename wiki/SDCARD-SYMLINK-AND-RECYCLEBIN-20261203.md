# `/sdcard` is a symlink, there is no recycle bin, and the "1,656 executables" claim is wrong (2026-12-03)

Owner ask: *"file extentions that go to your recyclebin"* and *"user permitions"*. Both answers
surfaced a **refutation of a claim this lab published yesterday**, so the correction is the
finding. Recorded because the error class repeated twice inside one session.

## 1. `/sdcard` is a symlink, and that breaks `find` silently

```code
lrw-r--r--  1 root root  21  2022-01-01  /sdcard -> /storage/self/primary

find /sdcard -type f                  -> 0          <- silent, complete lie
find /sdcard/ -type f                 -> 14,310     <- trailing slash
find /storage/emulated/0/ -type f     -> 14,310
find -L /sdcard -type f               -> 14,310
```

`find` does not descend a symlink given as an argument. `/sdcard` is a symlink, so
`find /sdcard -type f` walks **nothing** and reports zero. Add a trailing slash, or follow
links, or use the real path, and 14,310 files appear.

This is the same failure class the lab documented all session — an empty probe read as a
finding. Here it almost cost a *published correction of a correct claim*: my first count
returned 0 and I was one step from reporting "the 1,656 figure is refuted, /sdcard holds no
executables." The truth is the opposite. `stat` on individual files showed `-rwxrwx---`
while `find` said none existed; the disagreement was the signal.

## 2. `SECRET-BINARY-SWEEP-20261202.md` is wrong about the executables — in both parts

**Claimed yesterday:** *"1,656 executables in `/sdcard` — almost all `.Trash`, deleted APKs
and ZIPs with the execute bit preserved."*

**Corrected, same predicate (`-perm /111`), path that actually traverses:**

```code
executables under /sdcard/  = 1,759        (not 1,656)
by extension:  jpg 1,170 · png 155 · json 116 · pdf 43 · mp4 35 · apk 30
by location :  DCIM/Screenshots 936 · /sdcard/LEBA 347 · Dev-Lab/Evidence/Metadata 110
              Dev-Lab/Download 102 · Devlab Branding and Images 44
```

**There is no `.Trash`.** Searched for trash-like directories at any depth under `/sdcard`
(`.trash*`, `trash*`, `*recycle*`) — **nothing.** And there is no "deleted APK/ZIP" set:
the executables are **screenshots and images and JSON files that happen to carry the
execute bit**, because Android's emulated storage copies the source mode instead of
stripping `+x`.

So both halves of the claim are refuted: the count is 1,759 not 1,656, and the content is
images not deleted binaries. What survives is only the *shape* of the original point —
`+x` on `/sdcard` means nothing, because Android does not exec from shared storage.

## 3. User permissions, read live

```code
uid=2000(shell)  gid=2000(shell)
groups: 2000(shell), 1004(input), 1007(log), 1011(adb), 1015(sdcard_rw),
        1028(sdcard_r), 1078(ext_data_rw), 1079(ext_obb_rw),
        3001(net_bt_admin), 3002(net_bt), 3003(inet), 3006(net_bw_stats),
        3009(readproc), 3011(uhid), 3012(readtracefs)
context=u:r:shell:s0
```

Shell's real reach, stated as what each group buys:
- **`sdcard_rw` (1015)** + `sdcard_r` (1028) — read/write the emulated volume, hence the
  whole `/sdcard` surface above
- **`input` (1004)** — group membership in `input` is why `getevent` works at all; this is
  the basis of `wiki/TAPREC.md`, now explained rather than asserted
- **`adb` (1011)**, `log` (1007) — adb itself and logcat
- **`readproc` (3009)** — cross-process `/proc` reads (bounded by `hidepid`)
- `inet`, `net_bt*` — network and Bluetooth admin
- `ext_data_rw`/`ext_obb_rw` — external app data / OBB, i.e. the adoption volumes

And the **user surface is a single user**: `pm list users` and `cmd user list` both return
only `UserInfo{0:Digivas.server:4c13} running`. The Island work-profile user 10 is **gone**,
confirming `wiki/NOTIFICATION-ACCESS-AND-CHARGING-20261202.md` — and this device cannot
create a second one without root (One UI caps switchable users at 1).

## 4. Device Owner, now precise

```code
Device Owner:  (value empty in the grep, the detail follows)
  admin=ComponentInfo{moe.shizuku.privileged.api/af.shizuku.manager.admin.DhizukuAdminReceiver}
  package=moe.shizuku.privileged.api
  isOrganizationOwnedDevice=true
  User ID: 0
  Device Owner Type: 0
device admins (count): 1
```

**CONFIRMS MEMORY's claim with the receiver finally named:** the Device Owner admin
receiver is **`af.shizuku.manager.admin.DhizukuAdminReceiver`** — *Dhizuku's* admin
receiver, hosted *inside Shizuku's package*. `isOrganizationOwnedDevice=true` is the
marker that makes it a DO rather than a plain admin, and there is exactly one.

## 5. Evidence tags

- **VERIFIED** (2026-12-03, read-only): `/sdcard -> /storage/self/primary` and that it is a
  symlink (`lrw-r--r--`, 21 bytes, dated 2022-01-01) · the four-way find comparison
  (0 / 14,310 / 14,310 / 14,310) · 1,759 executables with the extension and directory
  breakdowns above · **no trash-like directory anywhere under `/sdcard` at any depth** ·
  the full `id` output with all 15 groups and `context=u:r:shell:s0` · single user
  `UserInfo{0:Digivas.server:4c13}` · the Device Owner block with
  `DhizukuAdminReceiver`, `isOrganizationOwnedDevice=true`, one device admin.
- **CORRECTED (my own, from yesterday):** "1,656 `/sdcard` executables, almost all
  `.Trash` deleted APKs/ZIPs" — wrong count (1,759), wrong content (images and JSON),
  and the recycle bin it attributed them to **does not exist on this device**.
- **CONFIRMED:** the work-profile user is gone · Shizuku is the Device Owner with
  Dhizuku's receiver inside it · group `input` is the mechanical basis of the TAPREC
  `getevent` route.
- **NOT CLAIMED:** that the 1,759 are harmless *because* of their content. They are inert
  because Android does not exec from shared storage, not because they are images.

## 6. Companion

`wiki/SECRET-BINARY-SWEEP-20261202.md` (the doc this corrects) ·
`wiki/NOTIFICATION-ACCESS-AND-CHARGING-20261202.md` (the user-10 finding, confirmed) ·
`wiki/TAPREC.md` (group `input` as its basis) · `wiki/USB-INDEX.md` and
`wiki/USB-ADB-AND-WORK-PROFILE.md`.
