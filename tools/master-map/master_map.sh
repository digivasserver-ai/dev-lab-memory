#!/bin/bash

# signal 36 = BIONIC_SIGNAL_PROFILER (traced_perf); SIG_IGN cannot be reset by children
trap '' 36
# Master-map: one live page describing the whole dev-lab system.
# -> /root/MASTER_MAP.md + /root/dev-lab-memory/MASTER_MAP.md
# Run: /root/master_map.sh   (map_storage_loop.sh calls it after each scan)
set -u
OUT="/root/MASTER_MAP.md"
CFG="/root/.config/opencode/opencode.jsonc"
MEMDIR="/root/dev-lab-memory"
MEM="$MEMDIR/MASTER_MAP.md"
PY="/root/.local/share/uv/python/cpython-3.14-linux-aarch64-gnu/bin/python3.14"
[ -x "$PY" ] || PY="python3"
DB="/root/storage_map.db"
MEMREPO="/root/dev-lab-memory"

# git_retry is RETIRED as of 2026-10-06. Every git probe it served (remote url, branch,
# upstream, rev count, tags, pending files/commits) is now collected by
# master_map_probe.py, which retries each git call in-process. Kept only so this file's
# history stays readable - the function is no longer called by anything below.
#
# Why it existed, and why that history matters: a killed `git remote get-url` returned
# empty with a non-zero rc, the `|| echo 'no remote'` fallback fired, and MASTER_MAP.md
# asserted "GitHub | versioned mirror | no remote" while the mirror was live and in sync.
# That is our own "an EMPTY result is INCONCLUSIVE, never a match" rule being broken by
# the very generator that documents it: a flaky probe wrote a confident falsehood into
# the page. The rule stands; the probe just moved somewhere it can be retried safely.
git_retry() {
  local _op="$1" _shift="${2:-}" _out="" _i
  for _i in 1 2 3; do
    case "$_op" in
      remote_get_url) _out=$(git -C "$MEMREPO" remote get-url "$_shift" 2>/dev/null) ;;
      branch)         _out=$(git -C "$MEMREPO" branch --show-current 2>/dev/null) ;;
      upstream)       _out=$(git -C "$MEMREPO" rev-parse --abbrev-ref '@{u}' 2>/dev/null) ;;
      rev_count)      _out=$(git -C "$MEMREPO" rev-list --count HEAD 2>/dev/null) ;;
      *) return 1 ;;
    esac
    [ -n "$_out" ] && { printf '%s' "$_out"; return 0; }
    sleep 2
  done
  printf '%s' "INCONCLUSIVE (probe killed 3x - do not read as absent)"
  return 1
}


RULES="map_storage_loop.sh map_mega.py master_map.sh github_sync.sh"

# Signal 36 kills ~10-15% of processes living >~20ms, FLAT with duration. This
# script used to spawn ~60 processes per run (13 scripts x stat+cut, 5 x tbl, ~10 git,
# ~6 config probes, df/uname/date/tail/tr/wc) => P(>=1 killed) = 1-0.88^60 = 99.97%,
# a guaranteed failure every run. Exposure scales with the NUMBER of spawns, not their
# length, so the fix is fewer processes. master_map_probe.py does all of it in ONE python
# process and retries its git children internally. Measured data: wiki/SIGNAL-36.md.
#
# The prober is itself killable (verified: attempt 1 died rc=164), so the call below is
# still retried here in the PARENT shell, never in a command substitution (a retry run by
# a subshell dies with the thing it retries - MEMORY.md invariant 10). This is 1 spawn,
# not 60. Rendering then reads $V[] from an assoc array, so the render pass forks nothing.
PROBE="/root/master_map_probe.py"
declare -A V=()
_probe_ok=0
_probe_rc=0
for _try in 1 2 3; do
  "$PROBE" >/tmp/master_map.probe.out 2>/tmp/master_map.probe.err && { _probe_ok=1; _probe_rc=0; break; }
  _probe_rc=$?
  echo "master_map: probe failed rc=$_probe_rc (try $_try/3), retrying in 5s" >&2
  [ "$_try" -lt 3 ] && sleep 5
done
if [ "$_probe_ok" -eq 1 ]; then
  while IFS=$'\t' read -r _k _v; do [ -n "$_k" ] && V[$_k]="${_v:-n/a}"; done < /tmp/master_map.probe.out
else
  # Never render a page of half-truths: leave the existing MASTER_MAP.md untouched and
  # say so loudly. A stale but complete page beats a fresh page full of blanks.
  echo "master_map: FAILED - probe killed 3x (rc=$_probe_rc); MASTER_MAP.md left UNCHANGED" >&2
  exit 1
fi
SCRIPTS="${V[scripts]:-}"

{
echo "# MASTER_MAP (auto)"
echo
echo "Updated: ${V[ts]} | host=${V[arch]} ${V[osname]} | root=${V[rootfs]}"
echo
echo "## 1. Purpose"
echo "Continuous-AI dev lab on an Android-proot aarch64 openSUSE Tumbleweed terminal. Four stores, one memory repo:"
echo "- **Mega** = bulk cloud storage + backup tarballs"
echo "- **GitHub + GitLab** = two versioned mirrors of the memory repo (private, auto-pushed each scan)"
echo "- **local /root + /sdcard** = working state, SQLite map, tarballs"
echo
echo "## 2. Data flow"
echo '```'
echo "map_storage_loop.sh (30min, pid ${V[looppid]:-none}, pidfile /tmp/map_storage_loop.pid)"
echo "  |-- map_storage.sh   -> df/ps/who/history -> storage_map.db -> STORAGE_MAP.md + sessions/terminal_<scan>.md"
echo "  |-- map_mega.py      -> Mega tree        -> storage_map.db:mega_files"
echo "  |-- master_map.sh    -> this page"
echo "  \`-> git commit (auto scan) -> github_sync.sh --push -> private GitHub repo"
echo "savepoint.sh (on \"save point\") = scan + mega map + commit + tag + tarball /sdcard + audit + github + gitlab sync"
echo '```'
echo
echo "## 3. Components"
echo
echo "| component | path | state |"
echo "|---|---|---|"
for s in $SCRIPTS; do
  [ -n "${V[mtime_$s]:-}" ] || continue
  printf '| %s | `%s` | %s |\n' "$s" "/root/$s" "${V[mtime_$s]}"
done
printf '| storage_map.db | `%s` | %s bytes |\n' "$DB" "${V[dbsize]:-n/a}"
printf '| MASTER_MAP.md | `%s` | this file |\n' "$OUT"
printf '| Nutstore client | `/root/.nutstore/dist` | parked (no X display; JRE/SWT cannot start) |\n'
echo
# 3b. Reference repos. Driven by master_map_probe.py's REF_REPOS, so a repo that is
# deleted, left dirty or pushed past its upstream shows up here as such - which a
# hand-written line could not do. A killed git probe prints INCONCLUSIVE, never
# "clean".
echo "## 3b. Reference repos"
echo
echo "| repo | path | state |"
echo "|---|---|---|"
_refn="${V[refrepo_count]:-0}"
_refi=1
while [ "$_refi" -le "$_refn" ]; do
  [ -n "${V[refrepo_${_refi}_name]:-}" ] || { _refi=$((_refi + 1)); continue; }
  printf '| %s | `%s` | %s |\n' \
    "${V[refrepo_${_refi}_name]}" "${V[refrepo_${_refi}_path]}" "${V[refrepo_${_refi}_state]:-n/a}"
  _refi=$((_refi + 1))
done
[ -n "${V[refrepo_1_note]:-}" ] && echo "- ${V[refrepo_1_note]}"
[ "${V[refrepo_count]:-0}" -gt 1 ] && echo "- ${V[refrepo_count]} repos tracked, all under /root; none belong to the memory repo"
echo
echo "## 4. Database"
echo
echo "| table | rows |"
echo "|---|---|"
for t in scans disks files sessions mega_files; do printf '| %s | %s |\n' "$t" "${V[n_$t]:-n/a}"; done
echo
echo "- last local scan: ${V[lastscan]:-n/a}"
echo "- last mega scan: ${V[lastmega]:-n/a}"
echo
echo "## 5. Cloud + mirrors"
echo "| store | role | detail |"
echo "|---|---|---|"
echo "| Mega | primary bytes | Digivas.server@gmail.com, folder /Tumbleweed-Dev-Lab |"
echo "| GitHub | versioned mirror | ${V[remote]:-INCONCLUSIVE} |"
echo "| GitLab | 2nd mirror, live | private digivas.server/dev-lab-memory, glab 1.120.0, auto-pushed each scan |"
echo "| Nutstore | parked | auth 401 + headless GUI impossible |"
echo
echo "## 6. Memory repo (git)"
echo
echo "- path: $MEMDIR"
echo "- branch: ${V[branch]:-INCONCLUSIVE} -> ${V[upstream]:-INCONCLUSIVE}"
# Same DEFECT-2 shape as the sync scripts: pending counts unpushed COMMITS, not just
# uncommitted files, and an empty probe result is INCONCLUSIVE rather than 0. Both now
# come from the prober, which retries each git call in-process - so a killed `git
# status` cannot silently become "0 uncommitted files" here.
echo "- commits: ${V[revcount]:-INCONCLUSIVE}, pending: ${V[pendfiles]:-INCONCLUSIVE} uncommitted file(s), ${V[pendcommits]:-INCONCLUSIVE} unpushed commit(s) vs ${V[upstream]:-INCONCLUSIVE}"
echo "- docs: DEV-PAPERS.md (LLM entry point), MEMORY.md, STORAGE_MAP.md, MEGA.md, GITHUB.md, GITLAB.md, LEAKS.md, SUSE.md, CREDENTIALS.md, PLAYBOOK.md, SPIDER_MAP.md, MASTER_MAP.md, wiki/ (incl. wiki/ANDROID-RE-REFERENCES.md - the cloned reference repos), sessions/, audit.jsonl"
echo "- tags: ${V[tags]:-INCONCLUSIVE}"
echo
echo "## 6b. Memory integration (what the AI loads)"
echo
echo "- config: $CFG -> instructions: ${V[instr_n]:-n/a} | ${V[ref_n]:-n/a}"
echo "- always-on: ${V[always_on]:-n/a}"
echo "- on-demand: ${V[on_demand]:-n/a}"
echo "- integrity check: /root/memory_sync.sh ("memory sync") - verifies every path exists, pushes both mirrors, logs an audit line"
echo
echo "## 7. Secrets (never in git)"
echo
echo "| secret | home |"
echo "|---|---|"
echo "| MEGA_*, GITHUB_*, GITLAB_TOKEN | /root/.profile, sourced by scripts (chmod NOT enforced in proot) |"
echo "| NUTSTORE_PASS | /root/.config/opencode/opencode.jsonc |"
echo
echo "- map_storage.sh redacts token/password patterns from every generated snapshot; github_sync.sh re-scans before each commit and aborts on a hit."
echo
echo "## 8. One-word commands"
echo
echo "| say | effect |"
echo "|---|---|"
echo "| \"Dev-Lab-init\" | /root/devlab_init.sh — memory check, ensure loop, fresh local+mega scan, env checks |"
echo "| \"save point\" | /root/savepoint.sh — scan, commit, tag, tarball, github + gitlab sync, audit |"
echo "| \"master map\" | /root/master_map.sh — regenerate this page |"
echo "| \"memory sync\" | /root/memory_sync.sh — verify + repair the memory layer, push both mirrors |"
echo "| \"leak scan\" | /root/leak_scan.sh — read-only hunt for every credential across git, DBs, logs, tarballs |"
echo "| \"scrub history\" | /root/scrub_history.sh — rewrite history from .profile values and force-push both mirrors |"
echo "| \"suse check\" | /root/suse_mcp_check.sh — probe the SUSE MCP server, 11 read-only calls |"
echo "| \"opensuse setup\" | /root/opensuse_setup.sh — print the openSUSE registration steps + paste-ready profile path |"
echo
# Live service inventory for open issue 6 — derived, never hard-coded.
# The 2026-11-07 defect: this page claimed 10 services while SVC_TABLE held 14,
# so the OpenClaw agent (and any reader) was told the wrong number.
SVC_COUNT=$(sed -n '/^SVC_TABLE=(/,/^)/p' /root/loop_watchdog.sh | grep -c '"')
SVC_NAMES=$(sed -n '/^SVC_TABLE=(/,/^)/p' /root/loop_watchdog.sh | grep '"' | cut -d'|' -f1 | sed 's/^[[:space:]]*"//; s/[[:space:]]*$//' | paste -sd ',' - | sed 's/,/, /g')
echo "## 9. Open issues"
echo
echo "1. Nutstore unusable headless (no DISPLAY/Xvfb) and auth still 401 -> needs app password if ever revived."
echo "2. Container has no system python; /root/bin/python3 -> uv CPython 3.10 shim is what scripts rely on."
echo "3. chmod 600 is NOT enforced in this proot (nobody can read a 600 root file) — credentials are free/disposable by policy, so CREDENTIALS.md is a swap runbook, not a defence plan."
echo "4. Anything pasted in chat is kept in opencode.db / opencode.log (not scrubbed while opencode runs). Acceptable for disposable keys."
echo "5. Signal 36 (SIGRTMIN+2, exit 164) still kills ~10-15% of processes living >~20ms, plateauing past ~200ms; root cause UNVERIFIED. Exposure = spawn COUNT, not process length (measured: 60 spawns => 99.97% chance of a kill per run). Retry in the parent shell, write atomically, never read an empty probe as a match. Measurements: wiki/SIGNAL-36.md."
echo "6. SUPERVISION: \`loop_watchdog.sh\` covers ${SVC_COUNT} long-lived services (${SVC_NAMES}), counted live from its own SVC_TABLE (2026-11-07: was hard-coded as 10 and had drifted — the salesbot, tailscale, nostr bus and openclaw gateway were added without updating this line), detected by PATTERN (\`pgrep -f\` on the launch path) with per-service backoff so a dead-on-arrival service cannot storm. Extended 2026-10-07 under PLAYBOOK DEFECT-15/16, after six were found dead. **The watchdog itself is supervised since 2026-10-11 from OUTSIDE proot:** Termux-side \`~/devlab_keepalive.sh\` (started by \`~/.termux/boot/10-devlab\` at OS boot, re-armed by \`~/.bashrc\` on every interactive Termux shell) checks every \`\${DEVLAB_KEEPALIVE_INTERVAL:-60}s\` by pattern and re-enters proot via \`/root/devlab_ensure_stack.sh\` to restart the watchdog, which restores all ${SVC_COUNT} services; it also re-arms the wake lock each cycle (\`termux-wake-lock\` fails from inside proot, rc=126). As of 2026-11-18 a Termux-side guard \`~/devlab_keeper_guard.sh\` also watches the keeper itself (previously unwatched). \`boot_tasks.sh\` now ensures the watchdog at boot instead of only the mapper. Residual gap: if the whole Termux app is killed, only an OS boot, opening Termux, or a manual start recovers; device-side mitigation (phantom-process/battery settings via adb) is pending since the adb transport was down 2026-10-11. Check the stack with \`loop_watchdog.sh --status\`, which lists every service's state in one pass. Liveness must never be tested with \`[ -s pidfile ]\` — a stale pidfile is non-empty while its process is dead, and DEFECT-16 showed a pidfile can be deleted while its process lives on. Use \`kill -0 \$(cat pidfile)\` or the watchdog's pattern check. \`screen_buffer.sh\` is an on-demand capture tool and must stay UNSUPERVISED — supervising it would start permanent device-side screencaps."
echo "7. \`glab api --jq\` intermittently returns an empty body plus a bare ERROR string, and \`gh api git/ref/heads/master\` 404s on a private repo. Per the empty-result rule both are INCONCLUSIVE, not DRIFT: use \`glab api ... | head -c\` and \`gh api repos/OWNER/REPO/branches/master --jq .commit.sha\`."
} > "$OUT.tmp" && mv "$OUT.tmp" "$OUT"
# Atomic write matters here: signal 36 kills short-lived processes at ~15%, and a plain
# `> "$OUT"` leaves MASTER_MAP.md TRUNCATED mid-write when that happens - which is how the
# entry-point page once ended up as just its own title (21 bytes). tmp+mv on the same fs is
# atomic, so a kill can only lose the new page, never the old one.

mkdir -p "$MEMDIR" 2>/dev/null
if [ -d "$MEMDIR/.git" ]; then cp "$OUT" "$MEM" 2>/dev/null; fi
echo "master_map: wrote $OUT"