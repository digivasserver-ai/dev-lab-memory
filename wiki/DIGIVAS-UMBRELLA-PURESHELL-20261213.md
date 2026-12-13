# PureShell under the Digivas Connect umbrella (research, 2026-12-13)

Owner intent (RECORDED 2026-12-13): *"digivas Umbrella has pureshell"* - PureShell is a product
of the umbrella, not a separate thing. This doc researches where it sits, what it is called, and
what that implies. Read together with `DIGIVAS-CONNECT-IDENTITY-20261212.md` (the umbrella shape)
and `PURESHELL-PTY-FIX-20261212.md` (what the shell actually does).

## 1. The three levels, applied

| level | name | what it is |
|---|---|---|
| umbrella | **Digivas Connect** | the practice and the brand; registered Digivasconnect PTY (LTD) |
| engineering arm | **Digivas Dev Project** | the lab that builds it - `/root/pureshell` lives here |
| product | **PureShell** | a terminal + shell for Android with no proot and no emulation |

Per the identity doc's naming rule: the umbrella name never names a product, and a product's
README/page says "a Digivas Connect product". PureShell follows that rule exactly.

## 2. What the product is, measured (VERIFIED)

- Runs a real busybox `sh` on a pty the app allocates itself: no proot, no ptrace, no emulation.
- Executes commands end to end: `input -d 7 text "id"` returned
  `uid=10624(u0_a624) ... context=u:r:untrusted_app_34:s0` (2026-12-13).
- ~2 716 lines of hand-written Kotlin + C (`wc -l`), plus a bundled busybox userland.
- Package `com.digivas.deepsync.pureshell`, versionName `1.0.2-deepsync`, versionCode 3.
- Runs as the app's own uid - **not root, not shell**. Shizuku/Dhizuku are separate optional
  bridges (see §5).

## 3. The identity problem on disk (VERIFIED 2026-12-13)

The same product answers to four names at once:

| where | name |
|---|---|
| launcher label (`res/values/strings.xml`) | `DeepSync PureShell` |
| package id | `com.digivas.deepsync.pureshell` |
| versionName | `1.0.2-deepsync` |
| project dir / artifact dir | `/root/pureshell`, `/root/artifacts/deepsync-pureshell` |
| older sibling package | `dev.lab.pureshell` |
| `deepsync` project README | "DeepSync - Android sync service/API experiments" |

This is the same failure the umbrella doc diagnosed at brand level: one product, several
identities. **DeepSync is not the product** - it is the internal sync/dashboard layer
(`SyncService`, `ApiServer`, widget). A user does not install "a DeepSync"; they install a
terminal.

## 4. Recommendation (proposal, reversible)

- Public product name: **PureShell**. Subtitle: "a Digivas Connect product".
- Internal components keep their own names: DeepSync = sync/dashboard service, PtyNative = pty
  bridge, no user-facing role.
- One-line product statement, consistent with the umbrella one-liner:
  > **PureShell - a Linux shell on Android with no proot and no emulation. A Digivas Connect product.**
- App label should read `PureShell` (today: `DeepSync PureShell`). Package id does not need to
  change for a label change; renaming the package would be a new install identity and should be
  a deliberate release decision, not a side effect.

## 5. Roadmap options, honestly ranked

1. **Release build + label unification** (small, do now): `assembleRelease`-class build, app label
   `PureShell`, README stating the one-liner.
2. **Shizuku shell bridge** (medium): gives uid 2000 commands through the Shizuku server
   (`shizuku_plus_server` runs as `shell`, VERIFIED). Still not root; adds a dependency - it ends
   the "nothing between the shell and the kernel" claim for those commands.
3. **Dhizuku admin integration** (medium): DPM calls (hide apps, grant permissions), no shell.
4. **Package manager / fuller userland** (large): what would move it toward Termux.

## 6. Precedent map (where the product sits in its market)

Termux = the mature same-family app (own uid, no root, full userland; we use its busybox and two
of its libs). UserLAnd/Andronix/AnLinux = Linux via proot (the layer PureShell avoids).
LADB/aShellYou/rish = shells with uid 2000 via ADB/Shizuku (more privilege, needs a bridge).
PureShell is the minimal, fully-owned member of the Termux family.

## 7. Evidence commands

```
wc -l app/src/main/**/*.kt app/src/main/c/ptyjni.c          # code size
aapt2 dump badging app/build/outputs/apk/debug/app-debug.apk # label + package
adb shell 'input -d 7 text "id"' + run-as cat files/pty_raw.log  # interactive proof
```
