# Session findings — 2026-10-24/25 (tab A submission)

**Status:** written 2026-10-25 ~03:20Z. Consolidates what this session found, fixed, and tried.
Kept as a standalone file rather than folded into `PLAYBOOK.md` because tab B was editing that file
concurrently (the duplicate-DEFECT-17 collision in its history is exactly why).

## 1. Fixed and pushed

| finding | fix | evidence |
|---|---|---|
| Every commit in this session was **unattributed** — git author was `divivas.server@gmail.com`, not the account's verified `digivas.server@gmail.com` | corrected the identity in **6 scripts** (`github_sync.sh`, `gitlab_sync.sh`, `map_storage.sh`, `memory_sync.sh`, `savepoint.sh`, `scrub_history.sh`), backups `*.bak-20261024-email`; rewrote history in 5 public repos | `gh api user/emails` shows only `digivas.server@gmail.com`; before the fix `durable-sh` was 0/3 commits attributed, after 3/3 |
| `PLAYBOOK.md` had **two `DEFECT-17` entries** (relay symptom from two tabs editing at once); the newer one was renumbered `DEFECT-40`, the older left intact because `wiki/MODEL-400.md` and three `INBOX.md` entries cite it by number | memory_sync rc=0, 29 unique ids | duplicate detected by `memory_sync`'s own id check |
| `DEFECT-26` was marked **OPEN for 14 days after its fix landed** | status corrected to FIXED, with the reproduction | comments-only JSONC rule fails `Expecting property name… line 242`; comments+trailing-comma returns 5 instructions / 32 references, matching `memory_sync`; `master_map_probe.py:238-245` already had the fix |
| `mcp-audit-toolkit` was **private** while the profile README linked it twice — every "look at my work" click hit a 404 | made public; committed the pending doc correction first | anonymous `curl` → 200 (was 404) |
| `durable-sh` had **0 releases, 0 tags** and a placeholder install line | tagged `v0.1.0` (after verifying 18/18 tests), release published, real `curl` install line | `gh release view v0.1.0`; raw URL 200 / 11754 bytes |
| Community health was **42%** on every repo | account-wide `.github` repo: CONTRIBUTING, SECURITY, CODE_OF_CONDUCT, issue forms, PR template | all repos now **100%** |
| Public profile had no website and no writing | `digivasserver-ai.github.io` (3 pages) + profile `blog` field + rewritten README with *Start here* | all pages 200; 19 outbound links checked, 0 broken |
| `rish` freshly exported with `RISH_APPLICATION_ID="PKG"` | replaced with `com.termux`; dex md5 identical to the installed copy, so nothing else needed | verified on device |

## 2. Open — DEFECT-41 (the watchdog wedge), cause narrowed, no fix found

Four instances in one session, all launched the documented way, all failed identically:

| pid | started | state | log |
|---|---|---|---|
| 24202 | 22:18 | `R`, 0 children, 0 fds | silent 32 min |
| 30619 | 22:58 | `R`, 0 children | silent 3 min |
| 8415 | 23:05 | `S` healthy, 8/8 up, then killed by a restart | 23:06:58 |
| 11172 | 23:27 | `R`, 0 children, **508 CPU ticks in 5s** | silent |

**What the evidence establishes:**
- It is **not** a blocked `sleep`. `/proc/PID/syscall` reads `running`, and CPU *advances* while the log is frozen.
- The **last completed action is always a service restart**; after it the loop never advances.
- `/proc/PID/syscall` = `read(3, …)` with `wchan = pipe_read` — **fd 3, not the timer fd**. fd 3 is a pipe bash manages internally (here-string / command substitution), so the loop is stuck reading a pipe that never receives data.
- The failure is **invisible to pattern-based liveness**: `pgrep -f` still matches, `--status` prints `RUNNING pid=…`, and the Termux keepalive is also pattern-based, so nothing restarts it. This is the mirror of DEFECT-16 (pidfile said live, process dead) — here the *pattern* says live while the process is wedged.

**What I tried and reverted:** replacing `sleep` with a fork-free `read -t` on a held FIFO.
- In isolation it works: `read -t 5` on a FIFO held open with `exec 9<>` waits exactly 5s with zero children.
- In the daemon it blocks forever. The `bash -x` trace stops at `+ read -r -t 30 -u 9 _` and never returns, so the watchdog stops supervising entirely — strictly worse than the original.
Reverted. Backup kept: `/root/loop_watchdog.sh.bak-20261025-defect41`.

**Tab B (the other terminal, model MiMo-V2.6-Flash) picked this up** and has since applied its own four-edit patch,
which is live now (`/root/loop_watchdog.sh`, 13076 bytes, mtime 00:44): `trap '' 36` after the shebang, a hardened
`wd_wait`, an `ensure_service` clock, and a `log_message` timestamp fallback. It also found a defect this session
missed — **`supervision_loop`'s `trap 'rm -f "$WATCHDOG_PIDFILE"' EXIT INT TERM` (line 160) overrides the pidfile
cleanup that `setup_watchdog_pidfile` relies on** — and notes the stale-pid takeover already covers it.
Ownership of the file currently sits with tab B; my earlier backup describes the pre-patch state.

## 3. ADB: authorisation can be *revoked*, not only rotated

Both existing "relink lesson" entries in `MEMORY.md` describe a **rotating** port. This failure was different:
`adb mdns services` still advertised `_adb-tls-connect` on the **same** port, `adb devices` was empty, and the
app side failed with `SSLV3_ALERT_CERTIFICATE_UNKNOWN`. The tell is the **absence** of an `unauthorized` entry —
we never reached the RSA-authorisation stage.

Recovery is re-pairing, not reconnecting: *Wireless debugging → Pair device with pairing code* (which advertises
`_adb-tls-pairing._tcp` only while the dialog is open, ~60s), then `adb pair <ip>:<pair-port> <code>`, then
`adb connect <ip>:<connect-port>`. The pairing port and the connect port are different numbers. Verified end to
end: paired → connected `192.168.1.23:37689` → `shizuku_up.sh` started `shizuku_server` → `rish -c id` returned
`uid=2000(shell)`.

Two traps recorded: `adb pair` answering `protocol fault (couldn't read status message): Success` is an
**ambiguous failure**, not success; and never accept "connected" from a human's word — `/root/adb_main.sh
devices -l` must print a `product:r12s` line.

## 4. Environment changes worth knowing

- A 92-package openSUSE upgrade landed mid-session (opencode 2.0.32, nodejs24, clang23, Mesa, ghostty, tailscale).
  `MEMORY-CORE` F-030 said "no system python" — now `/usr/bin/python3` is 3.13.16, though `PATH` still resolves
  `python3` to the uv 3.10.21 shim, so nothing breaks. F-030 updated.
- `tailscale` installed ≠ tailscale works: the proot has no TUN device, F-004 stands.

## 5. Measurements that answer the "where did the space go" question

`/` is 118 G used of 225 G (53%). From the lab's own index (`storage_map.db`, scan 750, 238 files):

- **`/sdcard/Download` = 10.42 GB**, of which `POST-TUMBLEWEED.tar` 4.97 GB, terminal-backups 3.03 GB
  (three from tonight alone: 65.6 + 67.0 + 67.3 MB), `android-studio` 1.57 GB, Antigravity 0.22 GB.
- The remaining **~107 GB is not measurable from inside this proot** — the Termux app uid cannot read other apps'
  `/data/data`. A full `du -x -d1 /` was killed by five separate server restarts and never completed; the honest
  answer to that part is INCONCLUSIVE, not zero.

## 6. Operational notes for whoever picks this up

- Do not launch a second `loop_watchdog.sh --daemon` by hand — the duplicate guard is bypassed and two ran at once.
- Do not use `pkill -f` or a plain `grep` for `loop_watchdog`/`wedgewatch`: both match the operator's own command
  line and SIGTERM the shell (DEFECT-13, hit twice).
- `glab api --jq` intermittently returns an empty body plus `ERROR`; pipe through `head -c` before concluding drift.
- Server restarts kill every proot process, including the watchdog; each one also interrupted `du`, `savepoint`,
  and `memory_sync` mid-run. A killed run is INCONCLUSIVE, never done — check for the `RC=` line.
