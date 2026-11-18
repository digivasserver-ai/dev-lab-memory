# MASTER_MAP (auto)

Updated: 2026-11-18T20:16:42+0000 | host=aarch64 openSUSE Tumbleweed | root=184G/224G (82%)

## 1. Purpose
Continuous-AI dev lab on an Android-proot aarch64 openSUSE Tumbleweed terminal. Four stores, one memory repo:
- **Mega** = bulk cloud storage + backup tarballs
- **GitHub + GitLab** = two versioned mirrors of the memory repo (private, auto-pushed each scan)
- **local /root + /sdcard** = working state, SQLite map, tarballs

## 2. Data flow
```
map_storage_loop.sh (30min, pid 21617, pidfile /tmp/map_storage_loop.pid)
  |-- map_storage.sh   -> df/ps/who/history -> storage_map.db -> STORAGE_MAP.md + sessions/terminal_<scan>.md
  |-- map_mega.py      -> Mega tree        -> storage_map.db:mega_files
  |-- master_map.sh    -> this page
  `-> git commit (auto scan) -> github_sync.sh --push -> private GitHub repo
savepoint.sh (on "save point") = scan + mega map + commit + tag + tarball /sdcard + audit + github + gitlab sync
```

## 3. Components

| component | path | state |
|---|---|---|
| map_storage.sh | `/root/map_storage.sh` | 2026-11-18 12:59:56 |
| map_storage_loop.sh | `/root/map_storage_loop.sh` | 2026-11-17 15:38:31 |
| map_mega.py | `/root/map_mega.py` | 2026-10-10 23:32:37 |
| mega_cli.py | `/root/mega_cli.py` | 2026-09-30 20:16:37 |
| savepoint.sh | `/root/savepoint.sh` | 2026-11-17 15:40:15 |
| github_sync.sh | `/root/github_sync.sh` | 2026-11-17 17:05:10 |
| gitlab_sync.sh | `/root/gitlab_sync.sh` | 2026-11-17 17:06:10 |
| master_map.sh | `/root/master_map.sh` | 2026-11-18 09:10:34 |
| memory_sync.sh | `/root/memory_sync.sh` | 2026-11-17 17:03:33 |
| devlab_init.sh | `/root/devlab_init.sh` | 2026-10-11 15:07:55 |
| leak_scan.sh | `/root/leak_scan.sh` | 2026-10-01 01:04:02 |
| scrub_history.sh | `/root/scrub_history.sh` | 2026-10-24 21:24:35 |
| suse_mcp_check.sh | `/root/suse_mcp_check.sh` | 2026-09-30 23:08:03 |
| opensuse_setup.sh | `/root/opensuse_setup.sh` | 2026-10-01 01:43:17 |
| storage_map.db | `/root/storage_map.db` | 5640192 bytes |
| MASTER_MAP.md | `/root/MASTER_MAP.md` | this file |
| Nutstore client | `/root/.nutstore/dist` | parked (no X display; JRE/SWT cannot start) |

## 3b. Reference repos

| repo | path | state |
|---|---|---|
| Awesome-Android-Reverse-Engineering | `/root/Awesome-Android-Reverse-Engineering` | main @ 0ade43d, clean, tracking origin/main, 0 unpushed |
- docs-only android RE awesome-list (user1342); refresh with git pull origin main

## 4. Database

| table | rows |
|---|---|
| scans | 48 |
| disks | 432 |
| files | 22774 |
| sessions | 48 |
| mega_files | 14788 |

- last local scan: 1970 @ 2026-11-18T20:10:57+00:00
- last mega scan: 1969 @ 2026-11-18T20:07:06+00:00

## 5. Cloud + mirrors
| store | role | detail |
|---|---|---|
| Mega | primary bytes | Digivas.server@gmail.com, folder /Tumbleweed-Dev-Lab |
| GitHub | versioned mirror | https://github.com/digivasserver-ai/dev-lab-memory.git |
| GitLab | 2nd mirror, live | private digivas.server/dev-lab-memory, glab 1.120.0, auto-pushed each scan |
| Nutstore | parked | auth 401 + headless GUI impossible |

## 6. Memory repo (git)

- path: /root/dev-lab-memory
- branch: master -> gitlab/master
- commits: 5192, pending: 0 uncommitted file(s), 1 unpushed commit(s) vs gitlab/master
- docs: DEV-PAPERS.md (LLM entry point), MEMORY.md, STORAGE_MAP.md, MEGA.md, GITHUB.md, GITLAB.md, LEAKS.md, SUSE.md, CREDENTIALS.md, PLAYBOOK.md, SPIDER_MAP.md, MASTER_MAP.md, wiki/ (incl. wiki/ANDROID-RE-REFERENCES.md - the cloned reference repos), sessions/, audit.jsonl
- tags: savepoint-20261118_092416 savepoint-20261118_135547 snap-20260930_203248-clean

## 6b. Memory integration (what the AI loads)

- config: /root/.config/opencode/opencode.jsonc -> instructions: 5 always-on | 47 on-demand references
- always-on: MEMORY-CORE.md | MASTER_MAP.md | DEV-PAPERS.md | STORAGE_MAP.md | LATEST.md
- on-demand: admin-orientation, ai-memory-layer, android-ai-dev-wiki, android-installed-apps, android-re, android-re-references, android-skills, api-keys, app-registry, build-orientation-kazang, build-role-brief, cloudstream, consciousness, credentials, dev-papers, digivas-connect, gemini-overlay-openclaw-re, github, gitlab, installed-apps-snapshot, kazang-product-catalog, knollage, master-map, mega, memory, memory-full, metadata-tier, model-400, playbook, post-tumbleweed, prompt-header, python-android-gui, sales-followup, sales-rep-field-guide, session-index, session-registry, spazaone-re, streamit, suse-linux, teaching-app-pipeline, two-model-link, typesafe-ai, usb-c-hdmi-no-video, usb-drive, vnc-container, wasend-followup, whatsapp-cli
- integrity check: /root/memory_sync.sh (memory sync) - verifies every path exists, pushes both mirrors, logs an audit line

## 7. Secrets (never in git)

| secret | home |
|---|---|
| MEGA_*, GITHUB_*, GITLAB_TOKEN | /root/.profile, sourced by scripts (chmod NOT enforced in proot) |
| NUTSTORE_PASS | /root/.config/opencode/opencode.jsonc |

- map_storage.sh redacts token/password patterns from every generated snapshot; github_sync.sh re-scans before each commit and aborts on a hit.

## 8. One-word commands

| say | effect |
|---|---|
| "Dev-Lab-init" | /root/devlab_init.sh — memory check, ensure loop, fresh local+mega scan, env checks |
| "save point" | /root/savepoint.sh — scan, commit, tag, tarball, github + gitlab sync, audit |
| "master map" | /root/master_map.sh — regenerate this page |
| "memory sync" | /root/memory_sync.sh — verify + repair the memory layer, push both mirrors |
| "leak scan" | /root/leak_scan.sh — read-only hunt for every credential across git, DBs, logs, tarballs |
| "scrub history" | /root/scrub_history.sh — rewrite history from .profile values and force-push both mirrors |
| "suse check" | /root/suse_mcp_check.sh — probe the SUSE MCP server, 11 read-only calls |
| "opensuse setup" | /root/opensuse_setup.sh — print the openSUSE registration steps + paste-ready profile path |

## 9. Open issues

1. Nutstore unusable headless (no DISPLAY/Xvfb) and auth still 401 -> needs app password if ever revived.
2. Container has no system python; /root/bin/python3 -> uv CPython 3.10 shim is what scripts rely on.
3. chmod 600 is NOT enforced in this proot (nobody can read a 600 root file) — credentials are free/disposable by policy, so CREDENTIALS.md is a swap runbook, not a defence plan.
4. Anything pasted in chat is kept in opencode.db / opencode.log (not scrubbed while opencode runs). Acceptable for disposable keys.
5. Signal 36 (SIGRTMIN+2, exit 164) still kills ~10-15% of processes living >~20ms, plateauing past ~200ms; root cause UNVERIFIED. Exposure = spawn COUNT, not process length (measured: 60 spawns => 99.97% chance of a kill per run). Retry in the parent shell, write atomically, never read an empty probe as a match. Measurements: wiki/SIGNAL-36.md.
6. SUPERVISION: `loop_watchdog.sh` covers 172 long-lived services (storage mapper loop, relay watcher, healthchecks heartbeat, endpoint receiver, adb autoconnect, inbox watcher, apkvision mail watch, periodic init loop, token watchdog loop, whatsapp bridge, nested sales desk, whatsapp feed, whatsapp salesbot, tailscale VPN, nostr bus, openclaw gateway, ai memory layer v2, android settings sync, webhook runner, in-house relay, in-house feed, in-house alert, conn health, session registry loop, admin research loop, device-control MCP, for arg in "$@"; do,   case "$arg" in,       echo "Usage: loop_watchdog.sh [--daemon,       echo "  --daemon   Run as background daemon",       echo "  --status   Show current supervision status",       echo "  --health   Exit 0 only if the loop is advancing AND its recorded pid is alive",       echo "  --help     Show this help",     *) echo "Unknown argument: $arg" >&2; exit 1 ;;,   # evidence trail never degrades to a bare "[ ] ...".,   [ -n "$timestamp" ],   echo "[$timestamp] $1" >> "$WATCHDOG_LOG",   if [ "$DAEMON_MODE" -eq 0 ]; then,     echo "[$timestamp] $1", #   * fork() intermittently returns ENOSYS ("Function not implemented"),  so, WATCHDOG_PIPE="${TMPDIR:-/tmp}/loop_watchdog.pipe",   local want="$1" t0 t1,   if [ ! -p "$WATCHDOG_PIPE" ]; then,     rm -f "$WATCHDOG_PIPE" 2>/dev/null,     mkfifo "$WATCHDOG_PIPE" 2>/dev/null,   if [ -p "$WATCHDOG_PIPE" ]; then,     exec 9<>"$WATCHDOG_PIPE" 2>/dev/null,     read -r -t "$want" -u 9 _ 2>/dev/null,     sleep "$want" 2>/dev/null,   if [ -n "$t0" ] && [ -n "$t1" ] && [ $((t1 - t0)) -lt "$want" ]; then,     if [ -p "$WATCHDOG_PIPE" ]; then,       exec 9<>"$WATCHDOG_PIPE" 2>/dev/null,       read -r -t "$want" -u 9 _ 2>/dev/null,       sleep "$want" 2>/dev/null,   if [ "$DAEMON_MODE" -eq 1 ] && [ "$STATUS_MODE" -eq 0 ]; then,     if [ -f "$WATCHDOG_PIDFILE" ]; then,       old_pid=$(cat "$WATCHDOG_PIDFILE" 2>/dev/null),       if [ -n "$old_pid" ] && kill -0 "$old_pid" 2>/dev/null; then,         echo "loop_watchdog already running (pid $old_pid) - not starting a second copy",         log_message "pidfile pointed at dead pid $old_pid,  taking over",     echo $$ > "$WATCHDOG_PIDFILE",     trap 'rm -f "$WATCHDOG_PIDFILE"' EXIT INT TERM,   if [ -f "$WATCHDOG_PIDFILE" ]; then,     pid=$(cat "$WATCHDOG_PIDFILE" 2>/dev/null),     if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then,       echo "loop_watchdog: RUNNING pid=$pid",       echo "loop_watchdog: pidfile present but pid ${pid:-?} is DEAD",     echo "loop_watchdog: not running (no $WATCHDOG_PIDFILE)",   echo "--- supervised services (pattern check,  never pidfile) ---",   for entry in "${SVC_TABLE[@]}"; do,     IFS=',     pid="",     if service_running "$pat"; then,       pid=$(pgrep -f -- "$pat" 2>/dev/null,         kill -0 "$c" 2>/dev/null,         cmd=$(tr '\0' ' ' < "/proc/$c/cmdline" 2>/dev/null),         case "$cmd" in *'bash -c '*,         echo "$c"; break,     if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then,       state="up (pid $pid)",       n=$(service_match_count "$pat" "$cmd"),       [ "${n:-0}" -gt 1 ] && state="$state  DUPLICATE x$n",       state="DOWN",     printf '  %-24s %s\n' "$label" "$state",   printf '  %s/%s up,  supervision gap: %s\n' "$((${#SVC_TABLE[@]} - down))" "${#SVC_TABLE[@]}" \, $([ "$down" -eq 0 ] && echo none,   hb=$(cat "$HEARTBEAT" 2>/dev/null),   case "$hbepoch" in,     '',       if [ "$hbage" -le "$HEARTBEAT_MAX_AGE" ]; then,         echo "--- loop heartbeat: ${hbage}s ago (OK,  max ${HEARTBEAT_MAX_AGE}s) ---",         echo "--- loop heartbeat: ${hbage}s ago = STALE (max ${HEARTBEAT_MAX_AGE}s) - the loop is not advancing ---",   echo "--- last 5 log lines ---",   tail -5 "$WATCHDOG_LOG" 2>/dev/null,   local pid="$1",   [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null, # The watchdog's own cmdline is "/bin/bash /root/loop_watchdog.sh --daemon", ,   # pgrep -f matches those,  yielding a false "up" on a dead pid (the in-house,   local pat="$1" cand cmd fallback="" pid="",   for cand in $(pgrep -f -- "$pat" 2>/dev/null); do,     is_process_running "$cand",     cmd=$(tr '\0' ' ' < "/proc/$cand/cmdline" 2>/dev/null),     case "$cmd" in,       *'bash -c '*,     pid="$cand",   [ -z "$pid" ] && pid="$fallback",   [ -n "$pid" ],   is_process_running "$pid",   local pat="$1" launch="$2" out p n=0,   out=$(pgrep -f -- "$pat" 2>/dev/null),     [ -n "$p" ],     is_process_running "$p",     mapfile -d '' -t argv < "/proc/$p/cmdline" 2>/dev/null,     case "${argv[*]}" in, $launch"*) n=$((n + 1)) ;;,   echo "$n",   local label="$1" pat="$2" launch="$3" n,   n=$(service_match_count "$pat" "$launch"),   if [ "${n:-0}" -gt 1 ]; then,     log_message "$label DUPLICATE: $n live processes match '$pat': $(pgrep -f -- "$pat" 2>/dev/null,   local label="$1" pat="$2" cmd="$3" logname="$4" gap="$5",   if service_running "$pat"; then,     warn_duplicates "$label" "$pat" "$cmd"   # log-only: surface double-injection risk,   # with ENOSYS ("Function not implemented") in this proot: `now` then comes,   if [ -n "$now" ] && [ "$now" -eq "$now" ] 2>/dev/null &&,      [ -n "$last" ] && [ "$last" -eq "$last" ] 2>/dev/null; then,     [ $((now - last)) -lt "$gap" ] && return 0,   pf="/tmp/${logname}.pid",   if [ -f "$pf" ]; then,     old=$(cat "$pf" 2>/dev/null),     if ! is_process_running "$old"; then,       log_message "$label: stale $pf names dead pid ${old:-?} - removing",       rm -f "$pf",   log_message "$label DOWN (no process matching '$pat') - restarting",   if service_running "$pat"; then,     log_message "$label restarted OK (pid $(pgrep -f -- "$pat",     log_message "$label START FAILED - see /tmp/${logname}.out,  backing off ${gap}s",   log_message "loop_watchdog started pid=$BASHPID interval=${CHECK_INTERVAL}s supervising ${#SVC_TABLE[@]} services",     for entry in "${SVC_TABLE[@]}"; do,       IFS=',       ensure_service "$label" "$pat" "$cmd" "$logname" "$gap",     wd_wait "$CHECK_INTERVAL",   local tmp="${HEARTBEAT}.tmp.$$",   printf '%s %s\n' "${EPOCHSECONDS:-$(date +%s)}" "${BASHPID:-$$}" >"$tmp" 2>/dev/null,   mv -f "$tmp" "$HEARTBEAT" 2>/dev/null,   if [ ! -f "$HEARTBEAT" ]; then,     echo "watchdog HEALTH: UNKNOWN - no heartbeat file at $HEARTBEAT",     echo "  (a heartbeat appears after the first pass; absence is not proof of death)",   hb=$(cat "$HEARTBEAT" 2>/dev/null),   case "$epoch" in '',   if [ "$age" -le "$HEARTBEAT_MAX_AGE" ]; then,     # "OK" and repaired nothing. Observed live at 07:26:54Z: pidfile pid 10296,     # devlab_ensure_stack.sh exited "healthy". The heartbeat records,     # "<epoch> <pid>" precisely so liveness is testable without the pidfile.,     pid="",     [ "$hb" != "$epoch" ] && pid=${hb#* },     case "$pid" in,         echo "watchdog HEALTH: OK - loop advanced ${age}s ago (max ${HEARTBEAT_MAX_AGE}s; heartbeat carries no writer pid)",         echo "watchdog HEALTH: OK - loop advanced ${age}s ago (max ${HEARTBEAT_MAX_AGE}s; unparsable writer pid '$pid' not checked)",     if ! kill -0 "$pid" 2>/dev/null; then,       echo "watchdog HEALTH: DEAD - heartbeat ${age}s old but its writer pid $pid is gone",       echo "  a fresh stamp only proves the last pass ran,  not that the loop is still running; restart required",     echo "watchdog HEALTH: OK - loop advanced ${age}s ago (max ${HEARTBEAT_MAX_AGE}s,  writer pid $pid alive)",   echo "watchdog HEALTH: STALE - loop has not advanced for ${age}s (max ${HEARTBEAT_MAX_AGE}s)",   echo "  the process may still exist and still match pgrep -f; that is exactly the failure this checks for",   if [ "$HEALTH_MODE" -eq 1 ]; then,   if [ "$STATUS_MODE" -eq 1 ]; then,   elif [ "$DAEMON_MODE" -eq 1 ]; then,     # the child stayed alive. Consequences: --status reported "not running",     # the "pointed at dead pid,  taking over" branch.,     echo "$child" > "$WATCHDOG_PIDFILE", main "$@"), counted live from its own SVC_TABLE (2026-11-07: was hard-coded as 10 and had drifted — the salesbot, tailscale, nostr bus and openclaw gateway were added without updating this line), detected by PATTERN (`pgrep -f` on the launch path) with per-service backoff so a dead-on-arrival service cannot storm. Extended 2026-10-07 under PLAYBOOK DEFECT-15/16, after six were found dead. **The watchdog itself is supervised since 2026-10-11 from OUTSIDE proot:** Termux-side `~/devlab_keepalive.sh` (started by `~/.termux/boot/10-devlab` at OS boot, re-armed by `~/.bashrc` on every interactive Termux shell) checks every `${DEVLAB_KEEPALIVE_INTERVAL:-60}s` by pattern and re-enters proot via `/root/devlab_ensure_stack.sh` to restart the watchdog, which restores all 172 services; it also re-arms the wake lock each cycle (`termux-wake-lock` fails from inside proot, rc=126). As of 2026-11-18 a Termux-side guard `~/devlab_keeper_guard.sh` also watches the keeper itself (previously unwatched). `boot_tasks.sh` now ensures the watchdog at boot instead of only the mapper. Residual gap: if the whole Termux app is killed, only an OS boot, opening Termux, or a manual start recovers; device-side mitigation (phantom-process/battery settings via adb) is pending since the adb transport was down 2026-10-11. Check the stack with `loop_watchdog.sh --status`, which lists every service's state in one pass. Liveness must never be tested with `[ -s pidfile ]` — a stale pidfile is non-empty while its process is dead, and DEFECT-16 showed a pidfile can be deleted while its process lives on. Use `kill -0 $(cat pidfile)` or the watchdog's pattern check. `screen_buffer.sh` is an on-demand capture tool and must stay UNSUPERVISED — supervising it would start permanent device-side screencaps.
7. `glab api --jq` intermittently returns an empty body plus a bare ERROR string, and `gh api git/ref/heads/master` 404s on a private repo. Per the empty-result rule both are INCONCLUSIVE, not DRIFT: use `glab api ... | head -c` and `gh api repos/OWNER/REPO/branches/master --jq .commit.sha`.
