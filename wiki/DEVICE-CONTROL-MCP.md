# Device Control MCP — ADB-backed JSON-RPC device automation (VERIFIED 2026-11-18)

**Built**: 2026-11-18 · **Location**: `/root/device_control_mcp.py` · **Status**: verified (self-test + HTTP + Unix socket + OpenCode MCP integration)

## Purpose
Lightweight device-control service replicating the termux-ai `McpSocketServer` pattern (JSON-RPC 2.0 over Unix domain socket) but wrapping ADB (`adb_main.sh`) instead of an in-APK AccessibilityService. No app install, no permission grant, no root.

## Tools (observe-safe by default)
| Tool | Description | Act-gated? |
|---|---|---|
| `accessibility_status` | Report device reachability via ADB | No |
| `ui_snapshot` | Dump + parse active-window UI tree (uiautomator), return interactable nodes with stable refs (8s TTL, max 500) | No |
| `tap` | Tap element by node_ref (center of bounds) | Yes |
| `type` | Set text on an editable element | Yes |
| `wake` | Turn screen on, dismiss keyguard (best-effort) | Yes |
| `launch_app` | Bring app to foreground by package name | Yes |

## Act-mode gating
Acting tools return `POLICY_DENIED` unless flag file exists: `touch /root/.local/share/device-control-mcp/act-enabled`. Remove to disable. Observe-only by default (safe).

## Audit
Every tool call logged to `/root/.local/share/device-control-mcp/audit.log` (timestamp, tool, result snippet).

## Integration (completed 2026-11-18)
1. **OpenCode MCP**: registered in `/root/.config/opencode/opencode.jsonc` as `device-control` (local, stdio mode `--stdio`). Tools available to agents: `accessibility_status`, `ui_snapshot`, `tap`, `type`, `wake`, `launch_app`.
2. **Supervision**: added to `loop_watchdog.sh` SVC_TABLE as "device-control MCP" (pattern `/root/device_control_mcp.py --http`, command `python3 /root/device_control_mcp.py --http 8790`, interval 60s). Watchdog restarted; service running as supervised daemon (HTTP on 8790, Unix socket at `/root/.local/share/device-control-mcp/mcp.sock`).
3. **Verified end-to-end**: `accessibility_status` → enabled, `ui_snapshot` → 21 interactable nodes from Samsung Browser.

## Usage
```bash
# Self-test (no daemon)
python3 /root/device_control_mcp.py --test

# Daemon (socket + HTTP)
python3 /root/device_control_mcp.py --http 8790

# stdio mode (for OpenCode MCP)
python3 /root/device_control_mcp.py --stdio

# Enable act mode
touch /root/.local/share/device-control-mcp/act-enabled
# Disable act mode
rm -f /root/.local/share/device-control-mcp/act-enabled
```

## Source of inspiration
Replicates patterns from `DioNanos/termux-ai` (cloned to `/root/termux-ai`):
- McpSocketServer (JSON-RPC 2.0 over Unix socket, token auth, observe/act gating)
- AndroidControlService (accessibility tree, tap/type/wake/launch, no root)
- Audit logging, TTL-bound node refs, max 500 nodes

Differences: uses ADB (`uiautomator dump` + `input tap/text`) instead of in-APK AccessibilityService; no app install needed; no root required. `socat` not installed — use Python socket client instead of the termux-ai-mcp shim.

## Related
- `wiki/TERMUX-AI-RE.md` — full RE of termux-ai patterns
- `/root/termux-ai/` — cloned source
- `/root/artifacts/termux-ai/assets/` — extracted assets
- `/root/android_ctl.sh` — underlying ADB command toolkit
- `/root/adb_main.sh` — device resolver