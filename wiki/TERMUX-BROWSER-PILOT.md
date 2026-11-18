# Termux Browser Pilot + Device Data Bridge (VERIFIED 2026-11-18)

## Termux Browser Pilot (tbp)
- **Repo**: `salviz/termux-browser-pilot` (cloned to `/root/termux-browser-pilot`)
- **Version**: 0.17.1 / 0.1.0a1
- **Installed**: `/root/bin/tbp` (symlink to venv), `/root/bin/tbp-mcp` (wrapper script)
- **Venv**: `/root/venvs/tbp` (Python 3.10, `mcp<2`, `websockets>=12.0`)
- **Purpose**: Real browser automation on Android (Firefox/Chromium on Xvfb). Passes Cloudflare, persistent daemon, AI-friendly (`--json` on all commands).
- **Commands**: `tbp start`, `tbp goto <url>`, `tbp screenshot <out.png>`, `tbp text`, `tbp eval <js>`, `tbp click <selector>`, etc. (80+ commands)
- **MCP**: `tbp-mcp` wraps `src.mcp_server` (FastMCP v1 API, needs `mcp<2`). Registered as MCP server for Claude Code/OpenCode.
- **Note**: `tbp-mcp` requires `PYTHONPATH=/root/termux-browser-pilot` and venv python (fixed 2026-11-18).

## Device Data Bridge (termux_data_collect + device_data.sh)
- **Problem**: `termux-api` commands need Android app_process IPC, which proot blocks ("Operation not permitted").
- **Solution**: Two-sided bridge:
  - **Termux side** (outside proot): `/data/data/com.termux/files/home/termux_data_collect.sh` — runs termux-api endpoints (battery, wifi, signal, location, volume, clipboard, notifications, sensors, camera, telephony) and writes atomic JSON to `~/.devlab_device_data.json`.
  - **Proot side**: `/root/device_data.sh` — reads the JSON snapshot and presents human-readable summaries.
- **Usage**: Run collector from Termux (`sh ~/termux_data_collect.sh` or `--daemon` for 5-min loop), then read from proot (`/root/device_data.sh [section]`).
- **Commands**: `device_data.sh` (full summary), `device_data.sh battery`, `device_data.sh wifi`, `device_data.sh signal`, `device_data.sh location`, `device_data.sh notifications`, `device_data.sh clipboard`, `device_data.sh volume`, `device_data.sh sensors`, `device_data.sh json` (raw), `device_data.sh freshness` (OK/STALE/MISSING).
- **Limitation**: Collector must run inside Termux (not via adb shell — permission denied on Termux home/bin). User must trigger from Termux app or set up a Termux:Boot script.

## Installed paths
- `/root/bin/tbp` → venv console script (works)
- `/root/bin/tbp-mcp` → wrapper script (venv python + PYTHONPATH)
- `/root/device_data.sh` → proot reader
- `/data/data/com.termux/files/home/termux_data_collect.sh` → Termux collector
- `/root/termux-browser-pilot/` → cloned repo
- `/root/venvs/tbp/` → venv with mcp<2, websockets>=12.0