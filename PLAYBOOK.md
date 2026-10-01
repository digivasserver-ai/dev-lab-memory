# PLAYBOOK — saved outcomes: implementations, limitations, opportunities

Additive record. It does **not** replace any doc; it answers three questions about the work the other docs describe:

1. **Implementations** — what was actually built, and where the evidence is.
2. **Limitations** — what is capped, why, and what would lift the cap.
3. **Opportunities / gaps** — new software, new seams, and unexplored ground the work exposed.

## Evidence rule

Every row carries a status:

- `VERIFIED <date>` — I ran the command in this session and it produced the stated result.
- `RECORDED` — the claim comes from an existing doc (`SUSE.md`, `LEAKS.md`, `MEMORY.md`). Not re-run by me. Treat as second-hand until reproduced.
- `DEFECT` — a contradiction found between a doc and live state on `<date>`.

Anything `RECORDED` becomes `VERIFIED` only when someone re-runs its reproduction command. This is the never-bluff rule applied to a document.

---

## 1. Implementations

### Memory layer
| what | evidence | status |
|---|---|---|
| 5 always-on instructions + 9 on-demand references wired into opencode | `/root/.config/opencode/opencode.jsonc` | VERIFIED 2026-10-01 (paths exist per `MASTER_MAP.md` §6b, confirmed by `memory_sync.sh`) |
| `MEMORY.md` carries the never-bluff directive as its first AI rule | `MEMORY.md:41`, commit `9b3b096` | VERIFIED 2026-10-01 |
| Two private versioned mirrors (GitHub `origin`, GitLab `gitlab`) | remotes present, 141 commits | VERIFIED 2026-10-01 |

### Storage + mapping
| what | evidence | status |
|---|---|---|
| SQLite map: `scans`, `disks`, `files`, `sessions`, `mega_files` | counts at scan time: scans 48, disks 432, files 3675, sessions 48, mega_files 269778 | VERIFIED 2026-10-01 |
| 30-min mapper loop running | pid 8843, log `/tmp/map_storage.log` (106 lines, scans 3→50) | VERIFIED 2026-10-01 |
| Secret redaction before git in generated snapshots | `map_storage.sh` `redact_secrets()` | RECORDED (`MEMORY.md`, `LEAKS.md`) |

### Cloud
| what | evidence | status |
|---|---|---|
| Mega as primary byte store, 7494 entries mapped | `mega mapped: 7494 entries` in loop log | VERIFIED 2026-10-01 |
| Nutstore parked | auth 401 + no X display | RECORDED |

### SUSE / openSUSE MCP
| what | evidence | status |
|---|---|---|
| 22-tool local MCP server live | `SUSE.md` §"Verified working here" | RECORDED |
| 3 upstream PRs: SUSE paths + macro merge (#1), dispatcher mapping (#2), `shutil.which` (#3) | branches `fix/suse-paths-and-macro-layout` `cb57cf9`, `fix/dispatcher-argument-mapping` `59619cf`, `fix/command-detection-without-which` `bb2fe77`, all tracking `fork/` | VERIFIED 2026-10-01 (branches+commits exist) |
| Local merge branch carrying all three | `local/tumbleweed-fixes` @ `ed128e6` | VERIFIED 2026-10-01 |
| 253 passed / 1 pre-existing fail | `SUSE.md` §91 | RECORDED — not re-run by me |

### Leak forensics
| what | evidence | status |
|---|---|---|
| Value-first scanner (`leak_scan.sh`): fingerprints secrets from `/root/.profile`, never prints values | `LEAKS.md` §Method | RECORDED |
| History rewrite incl. tags, force-pushed to both mirrors | `scrub_history.sh`, both mirrors at `134d9ec` post-scrub | RECORDED — `134d9ec` is now stale, mirrors have moved since |
| Method upgrade after a miss: shape-grep → value-fingerprint | `LEAKS.md` §22 | RECORDED |

---

## 2. Limitations

| limitation | why | what would lift it | status |
|---|---|---|---|
| Mirrors are **not** actually auto-pushing | running loop executes a pre-edit version of the script; see DEFECT-3 | restart the loop so the on-disk script is the one running | VERIFIED 2026-10-01 |
| `--check` on both sync scripts reports false-green | "pending" counts only uncommitted files, not unpushed commits; see DEFECT-2 | count `git rev-list --count @{u}..HEAD` too | VERIFIED 2026-10-01 |
| `opencode.db` / `-wal` / `opencode.log` still hold pasted keys | live SQLite locks + open log fd while opencode runs | stop opencode, then rewrite; pointless under the disposable-key policy | RECORDED |
| Old `/sdcard` + Mega tarballs hold a retired GitLab PAT | deliberately left (disposable keys, 4.7G duplicates) | delete on request | RECORDED |
| Nutstore unusable | tray GUI needs X; no DISPLAY, no Xvfb | Xvfb, or an app password, or accept parked | RECORDED |
| Write-capable MCP tools unverified | `remove_packages`/`install_obs_package` are destructive | run in a disposable clone, not this container | RECORDED |
| Own tooling has **zero tests** | all 13 shell scripts are untested; only the third-party repo has a suite | a smoke-test script like `suse_mcp_check.sh` per script | VERIFIED 2026-10-01 |
| `chmod 600` is not a defence here | proot does not enforce modes; `nobody` read a 600 root file | never write secrets to disk; swap instead | RECORDED |
| Audit log is thin | 18 lines vs ~50 scans and 3 PRs of work | auto-log script invocations, not just savepoints | VERIFIED 2026-10-01 |

---

## 3. Opportunities and gaps discovered

| opportunity / gap | why it matters | status |
|---|---|---|
| openSUSE account + `User:` page | the only path to karma/vouching; needs the owner's own account | blocked on user (`/root/TOMORROW.md`) |
| openSUSE:Junior_jobs | low-hanging Build Service fruit once registered | not started |
| Upstream maintainer unresponsive surface | 3 open PRs on a 1-star repo, last push 2026-03; PRs may sit forever, so keep local patch | RECORDED |
| MCP servers are process-bound | fixes on disk need an opencode restart; killing the process does not respawn it | RECORDED |
| Audit completeness as a first-class gap | the audit trail cannot currently evidence the session's real work — this Playbook exists because of that | VERIFIED 2026-10-01 |
| Script-vs-running-process drift | the same "assumed instead of verified" class as the upstream `which` and `find` bugs; now seen in the lab's own code | VERIFIED 2026-10-01 |
| Public toolkit `mcp-audit-toolkit` | leak_scan.sh is already generalised (`--target/--profile/--env`); methodology doc is publishable | RECORDED |

---

## 4. Defects found 2026-10-01

Found while building this Playbook. All three are **reporting** bugs: they do not corrupt data, they make healthy state look healthy when it is not.

### DEFECT-1 — `master_map.sh` runs `git` against a file path
`master_map.sh:9` sets `MEM="$MEMDIR/MASTER_MAP.md"`, then uses `git -C "$MEM"` at lines 75, 82, 83. `git -C <file>` fails, `|| echo` swallows it, so the always-on `MASTER_MAP.md` reports:
- GitHub remote: `no remote` — origin exists
- branch: `master -> no upstream` — it tracks `gitlab/master`
- `pending: 0` — structurally always 0, so real uncommitted changes would be invisible

Reproduce: `bash /root/master_map.sh && sed -n '/## 5/,/## 6b/p' /root/MASTER_MAP.md`
Fix: use `$MEMDIR` for git, keep `$MEM` for the file being written.

### DEFECT-2 — `pending:` means uncommitted files, not unpushed commits
`gitlab_sync.sh:85` and its `github_sync.sh` twin compute `pending` as `git status --porcelain | wc -l`. With a clean tree and 13 unpushed commits both print `pending: 0 change(s)`.
Reproduce: `bash /root/gitlab_sync.sh --check` while `git -C /root/dev-lab-memory rev-list --left-right --count gitlab/master...HEAD` reports `0 13`.
Fix: also report `git rev-list --count @{u}..HEAD`.

### DEFECT-3 — the running loop predates the auto-push edit
`map_storage_loop.sh:10-11` calls both sync scripts with `--push`, but `/tmp/map_storage.log` contains **zero** lines matching `github|gitlab|push` across scans 3→50, and `master` is 13 commits ahead of both remotes. Cause: the loop process was started from a version of the script before the push lines were added (script mtime 2026-09-30 22:05:10). Bash parses a `while` loop body once at start, so editing the file afterwards does not change the running process.
Reproduce: `grep -c 'github\|gitlab\|push' /tmp/map_storage.log` → `0`; `ps -p $(cat /tmp/map_storage_loop.pid)` → alive.
Consequence: `MEMORY.md`'s "both auto-pushed every 30min by the loop" is **false in practice**, and 13 commits of memory work are sitting unpushed on disk only.

---

## Maintenance

Add a row when a task ends. Never rewrite a `VERIFIED` row into `RECORDED` to hide a regression — instead add a `DEFECT` row and fix it. `master map` does not generate this file; it is hand-maintained on purpose, since it is the one doc that is supposed to be able to disagree with the others.