# NFC research follow-up — Kazang/Halo recheck (VERIFIED 2026-11-30)

Continuation of `wiki/NFC-DEVICE-CAPABILITY-20261129.md` and
`wiki/NFC-APPROVAL-FLOW-BOUNDARIES.md`. Research path: the router's new `data`
verb queried the LEBA corpus for "NFC HCE eSE1 Speedpoint" and surfaced the
original owner session `ses_e74ebb913ffeFfUujpyMt214qK` ("Kazang Pay tap to pay
setup on device ... like the halo app where you tap to pay").

## 1. Live device recheck (VERIFIED, read-only)
Commands:
```
/root/adb_main.sh shell pm list packages | grep -iE 'halo|synthesis|mpos'
/root/adb_main.sh shell pm list packages | grep -iE 'kazang|phoenix'
/root/adb_main.sh shell dumpsys package net.kazang.phoenix | grep -i nfc
/root/adb_main.sh shell dumpsys package net.kazang.phoenix | grep -iE 'versionName|versionCode|enabled='
```

- `za.co.synthesis.halo.mpos.go` (the genuine HCE POS reference app recorded in
  `archive/INBOX-2026-10.md`) is **NOT installed now**. Only
  `com.samsung.android.knox.mpos` matches "mpos" — a different Samsung framework
  package, not the Halo app. Do not treat it as Halo.
- `net.kazang.phoenix` **is installed**: versionCode **6009011**, versionName
  **6.9.11** (the old RE recorded 6009010 / 6.9.10 — a live version bump).
  State: `installed=true`, `enabled=0`, `stopped=true` on user 0.
- `dumpsys package net.kazang.phoenix | grep -i nfc` returned only a line about
  `com.google.android.apps.walletnfcrel` (an unrelated shared-user/reference hit),
  **no NFC permission or NFC feature line for the Kazang package** — consistent with
  the earlier static RE (no `android.permission.NFC`, no `uses-feature
  android.hardware.nfc`, zero `NfcAdapter`/`IsoDep`/`enableReaderMode`).
- Current wallet payment service remains **Spot** (`za.co.wigroup.spot.prod`),
  preferred **Google Pay** (`TpHceService`) — unchanged from the 2026-11-29 dump.
  Kazang is not in the default payment-AID routing.

## 2. Honest conclusion
The original "make Kazang Pay tap-to-pay like Halo" goal cannot be met by the
installed Kazang build: it has no NFC/HCE stack of its own, is disabled/stopped,
and the reference HCE app is gone. Enabling the phone's NFC adapter (done
2026-11-29) does not change that — the missing piece is inside the app, not the
radio. Any genuine fix would require a Kazang-provisioned HCE credential/app,
which is a third-party/issuer matter, not something the lab can fabricate.

## 3. Mirror parity note (DEFECT-58, VERIFIED/INCONCLUSIVE)
```
git fetch origin master                       → ok; origin/master == HEAD c0391230; behind 0 (VERIFIED)
git fetch gitlab master                       → fatal: could not read Username for 'https://gitlab.com'
git rev-list --count origin/master..master    → 0
git rev-list --count gitlab/master..master    → 0 (but gitlab/master is a STALE ref 3884f987 → INCONCLUSIVE)
```
GitHub parity VERIFIED after a real fetch. GitLab parity **INCONCLUSIVE** —
non-interactive shell has no GitLab credential, and a stale tracking ref proves
nothing. No force-push, no config change.

## 4. Boundary
No payment, no card data, no forged approval, no spoofed POS — same refusal as
INBOX seq 765/789/825/903 and `wiki/NFC-APPROVAL-FLOW-BOUNDARIES.md`. All device
work here was read-only.
