# Shizuku+ SU Bridge — `/data/local/tmp/su` (VERIFIED 2026-11-22)

Provenance: files created 2026-11-22 21:43 device time (SAST) = 19:43 UTC; creator not
verified in-session (owner-typed path; likely same-day work from another tab).

## What it is (VERIFIED by live probe `adb_main.sh shell cat/ls/sha1sum`)
- `/data/local/tmp/su` — 2014-byte `#!/system/bin/sh` **script**, sha1
  `c99307ee5aa399b26e110f915af7f62f136777e6`, mode 0755 shell:shell. NOT a su binary.
- Companion `/data/local/tmp/rish` — 2329-byte script (also `#!`), same timestamp.
- Header comment: "Shizuku+ SU Bridge (su wrapper) — Allows legacy root apps to function
  via Shizuku+ privileges. Drop-in replacement for /system/bin/su for apps that support
  custom paths."

## What it does (VERIFIED by execution)
- Parses su-style args: `-c "cmd"` (everything after -c), positional user specifiers
  ignored, Magisk flags (`-mm`, `-s`, ...) skipped, no-command → interactive rish shell.
- **Version spoof**: `su -v` → `26.4:MAGISKSU`, `su -V` → `26400`, so apps that
  version-check Magisk accept the bridge.
- Forwards to `rish`, which authenticates through **Shizuku** (Device Owner, see
  DEVICE-OWNER-AND-NEW-APPS.md). rish must derive the *calling* app's package from the
  process tree — the script explicitly warns NOT to hardcode the Shizuku+ app id.
- Live test `sh /data/local/tmp/su -c id` → "Waiting for Shizuku authorization..." then
  `uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),... context=u:r:shell:s0`.

## Implications
- The bridge WORKS, but grants **shell (uid 2000) privilege only — not root**. Any
  "root app" pointed at this custom-su path believes it has root (spoofed Magisk
  version) but runs at ADB/shell level.
- Consistent with F-044: all three managers installed (com.topjohnwu.magisk,
  me.weishu.kernelsu, me.bmax.apatch) yet `su` absent from PATH, `magisk` not
  executable by shell, `/data/adb` Permission denied → presence ≠ active root.
- Security: world-writable `/data/local/tmp` holds an executable named `su`; anyone
  with shell can edit the wrapper. Keep it as a detection-satisfier, never treat its
  success as root.

## Halted root-gated projects re-audited THROUGH the bridge (VERIFIED 2026-11-22)

**Verdict: nothing revives.** The bridge = uid 2000 shell = identical privilege to the
existing `adb_main.sh` path, so every documented root-gated halt stays halted:

| halted item | bridge result |
|---|---|
| zram `mem_limit` cap (F-054) | Permission denied (side-effect file capture) |
| CPU cap lift (tuning) | write silently no-ops, caps unchanged; caps are DYNAMIC (1959/2592/2900 MHz vs earlier 2304000 sample — correction appended to SM-S721B-TUNING.md) |
| `/data/adb` (Magisk/KSU/APatch dirs) | Permission denied |
| `/proc/1/environ` | Permission denied |
| USB SSD raw dev `/dev/block/sdg` | node absent at probe time (USB-DRIVE.md halt stands) |
| NET_RAW / wifi monitor mode | structurally out — shell CapBnd lacks NET_RAW (captured id confirms same shell creds) |
| KVM / real kernel | SELinux-denied (PLAYBOOK 2026-10-06) — unchanged |

What it DOES change: legacy root **apps** that accept a custom su path now pass
detection (spoofed Magisk version) and run at shell level; and `plus` CLI su/storage
effects became observable via side-effect files (PLAYBOOK row resolved). The `plus` CLI
binary itself was not found on disk in /root/bin, /root/salesbot, /root/webhook-runner,
/root/devspace (maxdepth 2) — location INCONCLUSIVE, resolution independent of it.

**Probe trap:** rish swallows stderr and interleaves its "Waiting for Shizuku
authorization" banner — never read absence of output as absence of effect or permission.
Verify by side-effect files: `su -c "cmd > /data/local/tmp/f.txt 2>&1"`, then read f.txt
with plain adb.
