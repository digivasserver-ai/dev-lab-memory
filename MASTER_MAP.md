# MASTER_MAP (auto)

Updated: 2026-12-19T06:18:32+0000 | host=aarch64 openSUSE Tumbleweed | root=191G/224G (85%)

## 1. Purpose
Continuous-AI dev lab on an Android-proot aarch64 openSUSE Tumbleweed terminal. Four stores, one memory repo:
- **Mega** = bulk cloud storage + backup tarballs
- **GitHub + GitLab** = two versioned mirrors of the memory repo (private, auto-pushed each scan)
- **local /root + /sdcard** = working state, SQLite map, tarballs

## 2. Data flow
```
map_storage_loop.sh (30min, pid 29798, pidfile /tmp/map_storage_loop.pid)
  |-- map_storage.sh   -> df/ps/who/history -> storage_map.db -> STORAGE_MAP.md + sessions/terminal_<scan>.md
  |-- map_mega.py      -> Mega tree        -> storage_map.db:mega_files
  |-- master_map.sh    -> this page
  `-> git commit (auto scan) -> github_sync.sh --push -> private GitHub repo
savepoint.sh (on "save point") = scan + mega map + commit + tag + tarball /sdcard + audit + github + gitlab sync
```

## 3. Components

| component | path | state |
|---|---|---|
| map_storage.sh | `/root/map_storage.sh` | 2026-12-13 03:30:11 |
| map_storage_loop.sh | `/root/map_storage_loop.sh` | 2026-11-17 15:38:31 |
| map_mega.py | `/root/map_mega.py` | 2026-10-10 23:32:37 |
| mega_cli.py | `/root/mega_cli.py` | 2026-09-30 20:16:37 |
| savepoint.sh | `/root/savepoint.sh` | 2026-12-07 01:46:13 |
| github_sync.sh | `/root/github_sync.sh` | 2026-12-07 01:24:34 |
| gitlab_sync.sh | `/root/gitlab_sync.sh` | 2026-12-07 01:24:34 |
| master_map.sh | `/root/master_map.sh` | 2026-11-27 01:22:20 |
| memory_sync.sh | `/root/memory_sync.sh` | 2026-11-17 17:03:33 |
| devlab_init.sh | `/root/devlab_init.sh` | 2026-11-23 19:40:51 |
| leak_scan.sh | `/root/leak_scan.sh` | 2026-12-07 08:46:29 |
| scrub_history.sh | `/root/scrub_history.sh` | 2026-10-24 21:24:35 |
| suse_mcp_check.sh | `/root/suse_mcp_check.sh` | 2026-09-30 23:08:03 |
| opensuse_setup.sh | `/root/opensuse_setup.sh` | 2026-10-01 01:43:17 |
| storage_map.db | `/root/storage_map.db` | 7229440 bytes |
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
| files | 37786 |
| sessions | 48 |
| mega_files | 15414 |

- last local scan: 5320 @ 2026-12-19T06:17:38+00:00
- last mega scan: 5318 @ 2026-12-19T05:58:18+00:00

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
- commits: 16407, pending: 20 uncommitted file(s), 0 unpushed commit(s) vs gitlab/master
- docs: DEV-PAPERS.md (LLM entry point), MEMORY.md, STORAGE_MAP.md, MEGA.md, GITHUB.md, GITLAB.md, LEAKS.md, SUSE.md, CREDENTIALS.md, PLAYBOOK.md, SPIDER_MAP.md, MASTER_MAP.md, wiki/ (incl. wiki/ANDROID-RE-REFERENCES.md - the cloned reference repos), sessions/, audit.jsonl
- tags: savepoint-20261218_123437 snap-20260930_203248-clean v1.2.0-rc1

## 6b. Memory integration (what the AI loads)

- config: /root/.config/opencode/opencode.jsonc -> instructions: 5 always-on | 83 on-demand references
- always-on: MEMORY-CORE.md | MASTER_MAP.md | DEV-PAPERS.md | STORAGE_MAP.md | LATEST.md
- on-demand: admin-orientation, admin-tab-setup, ai-memory-layer, ai-memory-v3, android-ai-dev-wiki, android-installed-apps, android-mode-orientation, android-re, android-re-references, android-skills, api-keys, app-registry, build-orientation-kazang, build-role-brief, cloudstream, consciousness, credentials, deciphering-packed-settings, desktop-layer-applist, dev-papers, device-owner-and-new-apps, digivas-connect, digivas-connect-identity, digivas-text-library, gemini-overlay-openclaw-re, github, github-gitlab-mode, gitlab, installed-apps-snapshot, kazang-function-map, kazang-product-catalog, kazang-smart-api-zambia, knollage, library-base-core, lora-trailcam-sentinel-path, master-map, mega, memory, memory-full, metadata-tier, minipay-onramp, model-400, money-movement-rails, playbook, post-tumbleweed, pr-manager-orientation, products-and-flows-end-to-end, prompt-header, proot-sound, proxy-mode, pybridge-workaround, python-android-gui, rishmcp-relay, sales-first-contact-dialog, sales-followup, sales-rep-blueprint-and-flow, sales-rep-contingency, sales-rep-field-guide, sales-service-flow, scrapy, sentinel-t10, session-index, session-registry, shizuwall-daemon-ladb, social-content-automation-recovery-20261216, spazaone-re, streamit, suse-linux, teaching-app-pipeline, termux-layer-focus-20261202, two-model-link, typesafe-ai, usb-adb-and-work-profile, usb-c-hdmi-no-video, usb-drive, usb-index, v3-bug-study, vas-app-product-map, vnc-container, waba-webhook-implementation, wasend-followup, whatsapp-cli, zypper-repo-refresh-fix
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
6. SUPERVISION: `loop_watchdog.sh` covers 44 long-lived services (storage mapper loop, relay watcher, healthchecks heartbeat, endpoint receiver, adb autoconnect, inbox watcher, apkvision mail watch, periodic init loop, token watchdog loop, whatsapp bridge, nested sales desk, whatsapp feed, whatsapp salesbot, tailscale VPN, nostr bus, openclaw gateway, ai memory layer v2, ai memory v3, sentinel t10 emitter, android settings sync, webhook runner, in-house relay, in-house feed, in-house alert, conn health, session registry loop, admin research loop, marketing loop, device-control MCP, kazang MCP, social MCP, meta-business MCP, social listening, termux keeper guard, speed link bridge, pulseaudio sound, ollama local llm, fork-check relay, intellij idea, device metrics recorder, camview relay, rish relay, device metrics watcher, thermal alarm relay), counted live from its own SVC_TABLE (2026-11-07: was hard-coded as 10 and had drifted — the salesbot, tailscale, nostr bus and openclaw gateway were added without updating this line), detected by PATTERN (`pgrep -f` on the launch path) with per-service backoff so a dead-on-arrival service cannot storm. Extended 2026-10-07 under PLAYBOOK DEFECT-15/16, after six were found dead. **The watchdog itself is supervised since 2026-10-11 from OUTSIDE proot:** Termux-side `~/devlab_keepalive.sh` (started by `~/.termux/boot/10-devlab` at OS boot, re-armed by `~/.bashrc` on every interactive Termux shell) checks every `${DEVLAB_KEEPALIVE_INTERVAL:-60}s` by pattern and re-enters proot via `/root/devlab_ensure_stack.sh` to restart the watchdog, which restores all 44 services; it also re-arms the wake lock each cycle (`termux-wake-lock` fails from inside proot, rc=126). As of 2026-11-18 a Termux-side guard `~/devlab_keeper_guard.sh` also watches the keeper itself (previously unwatched). `boot_tasks.sh` now ensures the watchdog at boot instead of only the mapper. Residual gap: if the whole Termux app is killed, only an OS boot, opening Termux, or a manual start recovers; device-side mitigation (phantom-process/battery settings via adb) is pending since the adb transport was down 2026-10-11. Check the stack with `loop_watchdog.sh --status`, which lists every service's state in one pass. Liveness must never be tested with `[ -s pidfile ]` — a stale pidfile is non-empty while its process is dead, and DEFECT-16 showed a pidfile can be deleted while its process lives on. Use `kill -0 $(cat pidfile)` or the watchdog's pattern check. `screen_buffer.sh` is an on-demand capture tool and must stay UNSUPERVISED — supervising it would start permanent device-side screencaps.
7. `glab api --jq` intermittently returns an empty body plus a bare ERROR string, and `gh api git/ref/heads/master` 404s on a private repo. Per the empty-result rule both are INCONCLUSIVE, not DRIFT: use `glab api ... | head -c` and `gh api repos/OWNER/REPO/branches/master --jq .commit.sha`.
