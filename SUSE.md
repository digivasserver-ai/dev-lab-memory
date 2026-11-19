# SUSE Linux MCP server (AI reference)

Local MCP server that exposes the openSUSE/SUSE ecosystem to the AI over stdio: zypper, OBS, package files, the openSUSE Wiki, repo health, system info.

## What is installed
- Source: `chrisjohntapp/suse-mcp` (community, GPL-3.0-or-MIT, 1 star, last push 2026-03) — the only viable SUSE MCP for a single box. Not published on PyPI, so it is run from the clone at `/root/mcp/suse-mcp`.
- Package/entry point: `suse-ops-server` (`suse_ops_server:main_sync`), needs Python >= 3.11; run with uv + CPython 3.14.
- Launch (exactly what opencode runs):
  `/root/.local/bin/uv run --quiet --python 3.14 --project /root/mcp/suse-mcp suse-ops-server`
- opencode config key: `mcp.suse-linux`, type local, enabled true, PATH forced to include `/usr/local/bin`.

## Verified working here (22 tools exposed)
`get_system_info`, `analyze_storage`, `check_updates_dry_run`, `check_database_freshness`, `run_system_health_check`, `fetch_news`, `manage_patterns`, `search_opensuse_wiki`, `search_obs`, `get_official_package_info`, `query_file_ownership`, `verify_package_integrity`, `query_package_history`, `manage_install_reason`, `analyze_rpm_macros`, `analyze_zypper_conf`.

Sample data pulled from this terminal: kernel + arch + memory + uptime, `/` = 225G/53G, 15 zypper databases ~13h old, `needs_sync: false`, 102 installable patterns.

## Tumbleweed path bugs found and fixed locally (upstream is Fedora-shaped)
Upstream hard-coded Fedora paths, which is why two tools returned NotFound on a real openSUSE box:

| tool | upstream expectation | Tumbleweed reality |
|---|---|---|
| `analyze_zypper_conf` | `/etc/zypper/zypper.conf` | `/etc/zypp/zypper.conf` (owned by the `zypper` package; `rpm -ql zypper` proves it) |
| `analyze_rpm_macros` | `/etc/rpm/macros` read as one file | `/etc/rpm/macros` is an **empty dir**; real macros are `/usr/lib/rpm/macros` (file), `/usr/lib/rpm/macros.d/` (12 files) and `/usr/lib/rpm/platform/aarch64-linux/macros` |

Fix in `/root/mcp/suse-mcp/src/suse_ops_server/config.py` (patch saved at `/root/mcp/suse-mcp-tumbleweed.patch`):
1. `ZYPPER_CONF` default is now the real SUSE path, with `/etc/zypper/zypper.conf` as a fallback **only when the constant is not overridden** — upstream tests that patch the constant keep working.
2. `analyze_rpm_macros` merges `/etc/rpm/macros(.d)`, `/usr/lib/rpm/macros`, `/usr/lib/rpm/macros.d` and the host's platform macros in rpm's own precedence order; an explicit `RPM_MACROS` override is still honoured exactly.
3. Host arch is resolved with `rpm --eval %{_arch}` (short name `aarch64`) and matched against canonical triplet dirs (`aarch64-linux`) — scanning every platform dir would have reported `build_arch: x86_64` on this box.

Verified after the fix: `analyze_zypper_conf` -> `/etc/zypp/zypper.conf` (7809 bytes parsed); `analyze_rpm_macros` -> 3 sources, 14 files, 355 macros, `build_arch: aarch64`. Upstream test suite: 230 passed, 1 failed — that failure (`test_analyze_storage_cache_stats`) is pre-existing and reproduces on pristine upstream code.

## Fixes applied to make it work here
- Installed the `hostname` package (the server shells out to `hostname`).
- Added `/usr/local/bin/uptime` shim (this procps ships no `/bin/uptime`); it derives real values from `/proc/uptime`, so the uptime the MCP reports is genuine.
- Missing `systemctl`/`journalctl` are systemd-only and irrelevant in a proot.

## Caution
The toolset includes write operations: `install_obs_package`, `remove_packages`, `manage_orphans`, `optimize_mirrors`. Treat them as opt-in — ask before letting the AI install or remove packages in this container.

## Rejected alternative
Official **SUSE Multi-Linux Manager MCP** (`registry.suse.com/suse/agentic/mcp/multi-linux-manager`, tech preview v0.5) is containerised and needs podman plus a running MLM server managing a fleet. Neither exists here, so it does not apply to a single proot terminal. Re-evaluate only if this lab ever grows into a managed multi-host estate.

## Upstream contribution (2026-09-30)
- Fork: `digivasserver-ai/suse-mcp`, branch `fix/suse-paths-and-macro-layout`, PR: https://github.com/chrisjohntapp/suse-mcp/pull/1 (open).
- Patch contents: SUSE zypper.conf path + Fedora fallback, merged RPM macro sources, host-arch detection via `rpm --eval %{_arch}`, plus a new `TestSuseLayoutFallbacks` class (4 tests) written red-first per the repo's AGENTS.md TDD rule.
- Local clone `/root/mcp/suse-mcp` now also carries a `fork` remote, so `git push fork fix/suse-paths-and-macro-layout` refreshes the PR (token via GIT_ASKPASS, same helper pattern as the memory mirrors).
- Upstream suite with the fix: 234 passed, 1 pre-existing failure. No CI runs configured on that fork (0 workflow runs).

## Second upstream PR: dispatcher argument mapping (2026-09-30)
Live MCP testing exposed a second, platform-independent bug cluster: six unified tools advertise input schemas their dispatcher never matched. Three raised `TypeError` on **every** call, on any OS:

```
query_file_ownership() takes 1 positional argument but 3 were given
optimize_mirrors() got an unexpected keyword argument 'country'
query_package_history() got an unexpected keyword argument 'query_type'
```

Three more bound arguments to the wrong parameters: `manage_orphans` (dry_run→packages, exclude→dry_run), `remove_packages` (so `force`/cascade was unreachable), `manage_install_reason` (action used as the package name, so `list` never reached `list_explicit_packages`).

- PR: https://github.com/chrisjohntapp/suse-mcp/pull/2 (branch `fix/dispatcher-argument-mapping`).
- Fix: mode dispatch for `query_file_ownership` (find_package_owner / list_package_files + filter / search_package_files, `InvalidMode` otherwise), `mirror_url`→`baseurl` for `optimize_mirrors` with `NotSupported` for country/limit/auto_test, keyword mapping for `manage_orphans` and `remove_packages`, `list`→`list_explicit_packages`, and query_type→(package_name, limit) mapping.
- Tests: `tests/test_server_dispatch.py`, 16 tests over `call_tool` with mocked backends asserting exact argument mapping. Suite now 250 passed / 1 pre-existing fail.
- Local checkout used by the MCP server lives on branch `local/tumbleweed-fixes` (merges both PR branches). Do not leave the clone on `main`, or the running server loses the fixes.
- Verified-safe tools after the fix: query_file_ownership, optimize_mirrors, manage_orphans, manage_install_reason, query_package_history. Write tools (install_obs_package, remove_packages with cascade) were **not** exercised live.

## Third upstream PR: command detection (2026-09-30)
Third live-test finding: `check_command_exists` in `utils.py` ran `os.system("which <cmd>")`. This proot has zypper at /bin/zypper but **no `which` binary at all**, so every guarded tool misreported `CommandNotFound` — e.g. `manage_orphans(action='list')` claimed "zypper is not installed or not in PATH". The helper is used in 9 places, so the blast radius is wider than one tool.
- PR: https://github.com/chrisjohntapp/suse-mcp/pull/3 (branch `fix/command-detection-without-which`).
- Fix: `shutil.which` (pure Python, no subprocess, same PATH semantics). Existing exception-path test repointed to `shutil.which`; new `tests/test_utils_command_detection.py` with 3 tests including the exact regression case (tool on PATH, no `which`).
- After the fix, `list_orphan_packages()` returns real data: `{"orphan_count": 0, "has_orphans": false}`.

## Health check (say "suse check")
`/root/suse_mcp_check.sh` starts the server exactly as opencode does, then makes 11 read-only calls and prints a healthy/degraded table. Read the result before trusting any tool: opencode loads the server once per session, so fixes on disk only take effect after a restart. Current state on `local/tumbleweed-fixes`: 22 tools exposed, 11/11 healthy (exit 0). It never calls install/remove tools.

Note: killing the MCP process mid-session does not make opencode respawn it — the tools simply disappear until restart. Restart first, then run this.

## MCP test summary (2026-09-30, live calls)
| tool | before | after (on local/tumbleweed-fixes) |
|---|---|---|
| get_system_info | ok | ok |
| analyze_storage / analyze_zypper_conf / analyze_rpm_macros | NotFound (Fedora paths) | ok (PR #1) |
| check_database_freshness | ok | ok |
| manage_patterns | ok | ok |
| query_file_ownership | TypeError every call | mode dispatch (PR #2) |
| optimize_mirrors | TypeError every call | mirror_url→baseurl (PR #2) |
| query_package_history | TypeError every call | query_type mapped (PR #2) |
| manage_orphans | wrong args + CommandNotFound | fixed (PR #2 + #3) |
| manage_install_reason list | wrong args | list→list_explicit_packages (PR #2) |
| remove_packages | force/cascade unreachable | mapped (PR #2), not exercised live (destructive) |

Local branch `local/tumbleweed-fixes` carries all three fixes: 253 passed, 1 pre-existing fail. Restart opencode to load the dispatcher and command-detection fixes into the running server.

## Repo refresh troubleshooting (added 2026-11-19)

`zypper ref` failing with `Error retrieving metadata for '<repo>': Cannot read input. Bad stream or
EOF.` is usually **not** a broken repository — it is an interactive GPG key-trust prompt with no
terminal attached. Read the lines above the error.

Key facts for this lab (VERIFIED 2026-11-19): `home_Herbster0815` serves **zero** installed
packages; its `media.1/media` 404s (normal for OBS `rpm-md`) while `repodata/repomd.xml` serves 200
and is valid. The refresh only needed the OBS key imported (`rpm --import` of
`repodata/repomd.xml.key`, fingerprint `29C7 F844 3514 9C42 EE43 8FF0 02BD 4948 C9EC 0F20`).
`zypper ref` then ends with `All repositories have been refreshed.`

Do not diagnose from `suse-ops-server`'s repo tooling alone — it reports configuration, not refresh
state. Full runbook and the second defect it was masking (`terminfo-ghostty` vendor mismatch):
`wiki/ZYPPER-REPO-REFRESH-FIX.md`, PLAYBOOK DEFECT-51.
