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

## Environment gaps found (server is fine, box is stripped)
| tool | symptom | note |
|---|---|---|
| `analyze_zypper_conf` | `zypper.conf not found at /etc/zypper/zypper.conf` | file absent in this proot, not a bug |
| `analyze_rpm_macros` | `RPM macros not found at /etc/rpm/macros` | same |

## Fixes applied to make it work here
- Installed the `hostname` package (the server shells out to `hostname`).
- Added `/usr/local/bin/uptime` shim (this procps ships no `/bin/uptime`); it derives real values from `/proc/uptime`, so the uptime the MCP reports is genuine.
- Missing `systemctl`/`journalctl` are systemd-only and irrelevant in a proot.

## Caution
The toolset includes write operations: `install_obs_package`, `remove_packages`, `manage_orphans`, `optimize_mirrors`. Treat them as opt-in — ask before letting the AI install or remove packages in this container.

## Rejected alternative
Official **SUSE Multi-Linux Manager MCP** (`registry.suse.com/suse/agentic/mcp/multi-linux-manager`, tech preview v0.5) is containerised and needs podman plus a running MLM server managing a fleet. Neither exists here, so it does not apply to a single proot terminal. Re-evaluate only if this lab ever grows into a managed multi-host estate.
