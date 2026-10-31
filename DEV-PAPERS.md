# Dev-Papers (LLM entry point)

Read in this order:
1. MEMORY.md — long-term facts, credentials refs, decisions, rules
2. MASTER_MAP.md — live one-page system map (components, DB, cloud roles, open issues)
3. STORAGE_MAP.md — disks + /sdcard/Download (auto, 30min)
4. sessions/LATEST.md — latest terminal snapshot
5. MEGA.md (@mega) — Mega SDK, CLI, DB mapping
6. GITHUB.md / GITLAB.md — gh + glab CLIs, two private versioned mirrors
7. CREDENTIALS.md — disposable-key swap runbook (chmod is not enforced here)
8. SUSE.md (@suse-linux) — local SUSE/openSUSE MCP server: zypper, OBS, wiki, system info
8a. wiki/HF-INFERENCE.md (@hf-mcp-server) — HuggingFace in this lab: `hf-mcp-server` MCP **VERIFIED WORKING 2026-10-10** (4 tools, session-id reuse required), Inference Providers **BLOCKED (402 no credits)** so the function-calling guide is RECORDED not runnable, and why the same entry read `anonymous` in an already-running opencode session. Probe: `/root/hf_probe.sh`
9. LEAKS.md — leak hunt + history scrub: "leak scan", "scrub history"
10. PLAYBOOK.md — saved outcomes: implementations, limitations, opportunities/gaps, open defects
10a. ANDROID-SKILLS.md (@android-skills, /root/devspace/.opencode/) — the 25 Google android/skills installed in this lab, who manages them (`android skills update --all`), and the two-root shadowing caveat
11. GO-TO-MARKET-MCP-AUDIT.md — revenue plan (PAUSED 2026-10-04, resumable)
11a. COMMUNITY-FOCUS.md — **THIS WEEK'S AGENDA: community projects that benefit from our knowledge base; K1–K7 knowledge inventory, T1–T5 targets, user/AI split
12. wiki/POST-TUMBLEWEED.md — Tumbleweed data wiki + build study + extract study
13. wiki/ADB-SHELL-CAPABILITIES.md — uid 2000 capability audit
14. wiki/ADB-AUTOMATION-HANDBOOK.md — proot → Android command reference: app launch, messaging, media, settings, input, permissions, screenshots, file transfer, debugging, intents, playbooks
15. wiki/AUTOMATION-PLAYBOOK.md — playbook executor v1 + launcher contract
15c. wiki/PACKAGE-INVENTORY.md — 246 third-party packages from pasted dumpsys (live: 162) — **SUPERSEDED for counts by 15b**
15b. wiki/ANDROID-INSTALLED-APPS.md — **live inventory, revision 2 (VERIFIED 2026-10-09)**: 664 total / 479 system / 185 third-party / 30 disabled from `pm list packages` (PackageManager, not `dumpsys`, which overcounts), device defaults (HOME `com.microsoft.launcher`, IME Gboard, browser Edge, dialer Samsung), third-party grouped into 10 families, 44 uncategorised, committed snapshot in `wiki/android/INSTALLED-APPS-20261009/`, refresh with `/root/list_apps.sh --snapshot ...`. Rules for AI: every package count carries its capture date, names only (no label API), `--show-versionname` does not exist, disabled ≠ uninstalled, root-manager presence ≠ active root. This is the known-variable entry in MEMORY.md
16. wiki/APK-DICTIONARY.md — brail dictionary: 20 on-disk APKs → package/version/intents/components
16c. wiki/METADATA-TIER.md — **where a data call actually costs** (measured 60 samples): local read 0.37 ms vs adb `echo` 155 ms / `getprop` 176 ms / `pm list packages -3` 219 ms / `dumpsys package` 6.1 s + 12 MB. Rule: **read locally, never re-derive what is already parsed** — that is why the audit is committed as 148 KB JSON instead of re-derived. Also why the external USB ntfs3 volumes cannot be a tier (ro, Permission denied for uid 2000), and that `/` is f2fs `inline_data`, so the fast tier already exists
16b. wiki/android/APP-REGISTRY.md — **ID'd registry of the apps in the lab's scope** (LAB-A01..A33, X01 removed): Termux + 6 add-ons, aShellYou, Shizuku, Magisk/APatch/KernelSU, both F-Droid clients, editors, network/launcher/browser — with live versions and the two permission traps (root-manager presence ≠ active root; Greenify's accessibility service kills background apps). Paired with the device folder `/sdcard/DevLab-Apps/` id DEVLIB-APPS-01. Ends with an evidence-tagged removal proposal; nothing is uninstalled without approval
16a. wiki/ANDROID-RE-REFERENCES.md — **cloned reference repos** (`/root/Awesome-Android-Reverse-Engineering`), how MASTER_MAP.md `## 3b` is generated from `REF_REPOS` in master_map_probe.py, the corrected tool inventory for this proot (aapt2/apksigner/keytool/d8 PRESENT; **jadx 1.5.6 + apktool 3.0.3 PRESENT since 2026-10-08**, `/root/fetch_re_tools.sh --verify` rc=0; ghidra/frida still NOT), and the 2026-10-08 workflow test via `/root/re_apk.sh` on the lab's own APKs (step 7 is now dex→java, end-to-end)
17. wiki/REINIT.md — rebuild this lab from a wiped phone, incl. the invariants that cost the most time to learn
18. wiki/CONTROL-CENTER.md — planned single-app consolidation: one app with the functions now spread across several (not started)
18a. wiki/HEYPUTER-BUILDER.md — collaboration assessment of HeyPuter/builder: no CI + 65 tests, clean MCP client, strategic MCP-distribution angle
18b. wiki/ASHELLYOU.md — aShellYou ADB client assessed from its wiki: non-root own-uid app driving real ADB (4 transports), i.e. prior art for the CONTROL-CENTER transport constraint + a target-device switch we do by hand (assessment only, source not read)
18d. wiki/TV-LINK-FLOATING-CONTROLLER.md — **new concept (2026-10-08): a phone app that remotes the android TV — second screen + floating movable-icon overlay that expands on tap.** What the lab already has for it (screencap/burst, input injection, adb_tv.sh, aShellYou's own-uid ADB client), the transport reality (**Bluetooth is not an ADB transport** — Wi-Fi ADB is the channel; wireless pairing costs a notification listener), and the 3 decisions that decide whether it is easy or hard (stills vs live video, Shizuku vs own pairing, new app vs CONTROL-CENTER growth)
18e. wiki/WHATSAPP-CLI.md — **WhatsApp Business as an OpenCode skill (VERIFIED 2026-10-29)**: linked companion device 27641725210, built from source on aarch64 (upstream installer only ships linux-x64), three local patches (pairing-code login for a single-screen phone, web-version auto-refresh against 405 client-outdated, and `whatsapp serve` — a token-authenticated local HTTP bridge that owns the single connection and persists outbound sends), plus `/root/whatsapp_feed.py` which injects inbound messages into an OpenCode session as untrusted data; bridge + feed are supervised (10/10). Traps — one connection at a time or StreamReplaced, `auth status` logged_in race, `session.db` is a full credential
18f. wiki/WHATSAPP-SALESBOT.md — **new project (2026-10-30): fully autonomous WhatsApp sales bot — order taking + recording, riding the existing whatsapp-serve bridge.** Scope confirmed by the user in-session (core = take & record orders, autonomy = fully, customer-side confirm only; app links deferred). Design: /root/salesbot/ salesbot.py + salesbot.db (catalog/orders/order_items), polls /messages by rowid with its own cursor independent of the LLM feed, replies via POST /send; admin commands from an allow-list; watchdog service #11; pause-file kill switch. Open: admin number, initial catalog, MODEL-400 parser model. Progress: v0 log-only listener + watchdog service #11 wired and verified 2026-10-30 (11/11 up; cursor init at rowid 1339, no replay, no sends yet). Later same day: v1 flow engine live — numbered text menu, guided order flow (items/cart/fulfil/YES-confirm), catalog + order-status commands, admin allow-list cmds, groups ignored, chat-state persisted, outbound GUARD (replies_enabled=false → DRY log only, zero sends), --selftest PASS 12 assertions, service rotated to v1 under 11/11 supervision. Awaiting: admin JID(s), catalog seeding, owner go for first real send

18g. wiki/WHATSAPP-BOT-BENCHMARKS.md — **benchmark of real WhatsApp portals (RECORDED 2026-10-30, webfetch-verified anchors): SARS WhatsApp/USSD status channel (menu via `Hi`, in-chat ID collection, SMS receipt parity), KFC SA Chat Commerce (100% automated guided-prompt+NLP ordering, numbers/words/emoji, collect-only first), two-pot withdrawal portals (WhatsApp = education/initiation/status — actual withdrawal stays in the fund portal), Standard Bank ~3k WhatsApp insurance claims/mo, Absa ChatWallet.** Cross-cutting patterns table maps 8 of them onto the salesbot design (text menus not widgets, confirm-before-commit, narrow first release, money off-chat, status as first-class, incremental menu). Honest-differences section: they run official WhatsApp Business Platform; we ride a companion-device link

18h. wiki/USB-C-HDMI-NO-VIDEO.md — **diagnosis recorded 2026-10-31: a USB-C dock (hub + Realtek RTL8153) with an HDMI port produced no video on an Acer 21.5" monitor.** Verdict (VERIFIED by hotplug-watching, not snapshot probing): the phone is healthy and the cable is healthy, and the dock never negotiates DisplayPort Alt Mode — `port0.0` absent, `card1-DP-1` = unknown/disabled/Off with empty EDID, `mHdmiPlugged=false`, across three insert events. Fix = replace with a dongle boxed "Samsung DeX" / DP Alt Mode, or use SmartView wireless cast. Also carries the seven probing traps that cost time (ls -lR doesn't follow typec symlinks; mksh `*/` skips every symlink device; typec cat and dmesg are Permission denied for the shell uid; a virtual `overlay:` DeX-hosting display is not a sink; logcat "usb" matches keys and a thermal temperature; a probe aimed at the wrong device — here the lab TV — can look conclusive)
19. wiki/TERMUX-ADB-SAMSUNG.md — Termux/ADB on Samsung
19a. wiki/SIGNAL-36.md — signal-36 killer: lifetime-vs-rate measurements, repro scripts, and the 2026-10-06 evidence that it is NOT proot (single unreplicated observation — replicate before trusting)
19b. wiki/PURESHELL-ANDROID.md — Android build + PureShell: the ARM `aapt2` fix, no-NDK JNI, running Linux binaries without proot, device capability probes (KVM/AVF/Knox/storage), and the opencode/Bun-on-Android state
19c. wiki/android/AI-PONT-TV-DEVICE-PROFILE.md — secondary lab device (Changhong TV, product DVB99OB), NOT main. Main = SM-S721B: live profile /root/device_profile.md, target /root/adb_main.sh, TV target /root/adb_tv.sh
20. wiki/PUTER-BUILDER-COMPARISON.md — builder comparison
21. audit.jsonl — every tool call / savepoint, JSONL
21a. wiki/MODEL-400.md — **which LLM models actually WORK here** (catalog ≠ entitlement), the DEFECT-23 incident (relay inherited a moving CLI default: exo-free → claude-haiku-5.5 → gitlab/duo-chat-gpt-6-1-sol; 2113 failed calls), the verified-working model list, `/root/model_probe.sh` usage, and that tool's own two bugs (stdin-swallowed loop, broken provider filter). Partial inventory: models.json (11 rows, 9/11 usable; full 135-model sweep not run).
23. wiki/SCOPE-AND-EVIDENCE-GATES.md — **the two gates built from that assessment**: `/root/devscope/devscope.py` (deny-first device-action authorisation, wired into `/root/android_ctl.sh`) and `/root/check_evidence.sh` (blocks screenshots/dumpsys/keystores/APKs/temp-leftovers/IMEIs, wired into both sync scripts). Includes the mkstemp-leftover DEFECT it found on its first run, plus the two bugs its own tests caught in its own code
22. wiki/BUGBOUNTY-LAB101-ASSESSMENT.md — third-party repo rating (`DevCop95/bugbounty-lab101`: 8/10 as a repo, 4/10 runnable here): what is genuinely verified-good in it, why none of it runs on an aarch64 proot, and the two reusable patterns to steal (`scripts/scope_guard.py` deny-first authorisation, `scripts/check-sensitive-files.sh` evidence-leak gate)
24. wiki/AMBER-6.6.9-SECURITY-FIXES.md — **Nostr-signer security release studied from the URL 2026-10-16**: Amber 6.6.9 patched 3 GHSAs in one emergency release (High: revoked permissions kept authorizing — permission-cache race + trust-over-reject ordering; High: Android 10+ clipboard clear never ran from a backgrounded app; Moderate: "require unlocked device" key rotation could permanently destroy the nsec/seed). Reusable patterns: generation-counter cache invalidation, deny-before-trust policy order, alarm + salted-hash clipboard clearing, two-alias compare-and-set Keystore rotation. Same author's Citrine is already on the phone; Amber's live presence check is INCONCLUSIVE (adb transport down 2026-10-16)

## Systems
- Forensics: /root/leak_scan.sh (read-only) + /root/scrub_history.sh (rewrite+push), docs LEAKS.md
- Mapper: /root/map_storage.sh (local) + /root/map_mega.py (Mega 7494 entries) + /root/master_map.sh (MASTER_MAP.md) + /root/map_storage_loop.sh (30min, pidfile /tmp/map_storage_loop.pid, also pushes both mirrors)
- DB: /root/storage_map.db (scans, disks, files, sessions, mega_files)
- Savepoint: /root/savepoint.sh on user request "save point"
- Model probing: /root/model_probe.sh [--quick|--providers X,Y|--check|--json] → /root/dev-lab-memory/models.json + wiki/MODEL-400.md. Verifies by CALLING each model; the catalog's `status: active` is not entitlement (Copilot/GitLab models all fail). Relay model is pinned in relay_watch.sh ($RELAY_MODEL) AND opencode.jsonc "model" key.
- Backup: /root/backup + /sdcard/Download/terminal-backup-*.tar.gz + Mega /Tumbleweed-Dev-Lab/
- Mirrors: /root/github_sync.sh (remote origin) + /root/gitlab_sync.sh (remote gitlab) — both GIT_ASKPASS, both scan before commit.
- Memory wiring: /root/.config/opencode/opencode.jsonc instructions+references; /root/memory_sync.sh verifies and repairs it ("memory sync").
- Android skills: 25 Google skills in /root/.config/opencode/skills (global, `android skills update --all`) mirrored into /root/devspace/.opencode/skills (project, higher precedence); /root/devspace/scripts/android_skills_sync.sh [--check|--update] reports drift. CLI at /root/.local/bin/android.
- Secrets: NEVER in git. NUTSTORE_PASS in opencode.jsonc, GITLAB_TOKEN + GITHUB_* + MEGA_* in /root/.profile. Keys are disposable by policy; see CREDENTIALS.md.

## MCP servers
- suse-linux (local, enabled): suse-ops-server 22 tools over zypper/OBS/wiki. See SUSE.md.
- gitlab (remote, enabled): https://gitlab.com/api/v4/mcp, toolsets=all, Bearer env token.
- nutstore (local, disabled): parked — auth 401 and the client cannot start headless.
- hf-mcp-server (remote, enabled): https://huggingface.co/mcp with `Authorization: Bearer {env:HF_TOKEN}` — **VERIFIED WORKING 2026-10-10** (initialize 200, 4 tools: hf_whoami / hub_repo_search / hub_repo_details / hf_fs; live tool calls OK). Token `HF_TOKEN` lives in `/root/.profile`. caveats: the MCP transport is stateful (reuse `mcp-session-id`), and the same entry read `anonymous` in a session whose server predated the `.profile` edit. Inference Providers on the same account are **402 no credits**, so the function-calling guide is documented, not exercised. Detail in `wiki/HF-INFERENCE.md`; probe `/root/hf_probe.sh`.

## Status (2026-09-30 22:3xZ)
- SUSE MCP live: `hostname` package installed, `/usr/local/bin/uptime` shim added (procps ships none in this proot).
- Four surfaces live: Mega (bytes) + GitHub + GitLab (private mirrors) + local state. Both mirrors verified identical.
- Nutstore PARKED (401 auth + no X display). Terminal is aarch64 openSUSE Tumbleweed proot; .deb amd64 incompatible, native aarch64 core installed at /root/.nutstore/dist but cannot start headless.
- Origin post: wiki/POST-TUMBLEWEED.md — read its "Where this stands now" for the bridge from the 4.7G media dump to this lab.

## GitHub (added 2026-09-30)
- gh 2.102.0 at /root/bin/gh; sync script /root/github_sync.sh [--check|--init|--push|--tag NAME]; details in GITHUB.md.
- Mega = storage/bytes, GitHub = versioned memory mirror. Push needs GITHUB_USER + GITHUB_TOKEN in /root/.profile (GIT_ASKPASS, token never on disk).
- Secret leak fixed: live GitLab PAT was committed in sessions/terminal_8..13 (2026-09-30). History scrubbed with filter-branch + reflog expire + gc; repo is clean and has no remote, so nothing left GitLab-style. **Rotate that GitLab PAT** — it still exists in /sdcard + Mega tarballs.

## Master map (added 2026-09-30)
- MASTER_MAP.md is the one-page live system map (purpose, data flow, components, DB counts, cloud roles, git state, secrets, one-word commands, open issues).
- Generator: /root/master_map.sh — called by map_storage_loop.sh after every scan and by "master map".
- Entry-point order updated: MEMORY.md, MASTER_MAP.md, STORAGE_MAP.md, sessions/LATEST.md, MEGA.md, GITHUB.md, wiki/, audit.jsonl.
