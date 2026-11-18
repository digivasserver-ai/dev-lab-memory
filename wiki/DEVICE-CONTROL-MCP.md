# Device Control MCP — ADB-backed JSON-RPC device automation (VERIFIED 2026-11-18)

**Built**: 2026-11-18 · **Location**: `/root/device_control_mcp.py` · **Status**: verified (self-test + HTTP + Unix socket)

## Purpose
Lightweight device-control service replicating the termux-ai `McpSocketServer` pattern (JSON-RPC 2.0 over Unix domain socket) but wrapping ADB (`adb_main.sh`) instead of an in-APK AccessibilityService. No app install, no permission grant, no root.

## Tools (observe-safe by default)
| Tool | Description | Act-gated? |
|---|---|---|
| `accessibility_status` | Report device reachability via ADB | No |
| `ui_snapshot` | Dump + parse active-window UI tree (uiautomator), return interactable nodes with stable refs (8s TTL, max 500) | No |
| `tap` | Tap element by node_ref (center of bounds) | Yes |
| `type` | Set text on editable element | Yes |
| `wake` | Turn screen on, dismiss keyguard (best-effort) | Yes |
| `launch_app` | Bring app to foreground by package name | Yes |

## Act-mode gating
Acting tools return `POLICY_DENIED` unless flag file exists: `touch /root/.local/share/device-control-mcp/act-enabled`. Remove to disable. Observe-only by default (safe).

## Audit
Every tool call logged to `/root/.local/share/device-control-mcp/audit.log` (timestamp_ms, tool_name, result_snippet).

## Usage
```bash
# Self-test (no daemon)
python3 /root/device_control_mcp.py --test

# Daemon (socket + optional HTTP)
python3 /root/device_control_mcp.py                    # socket only
python3 /root/device_control_mcp.py --http 8790       # socket + HTTP on 8790

# Client (Python, since socat is not installed)
python3 -c "
import socket, json
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.connect('/root/.local/share/device-control-mcp/mcp.sock')
s.sendall(b'{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"tools/list\",\"params\":{}}\n')
print(s.recv(4096).decode().strip())
s.close()
"
```

## Verified (2026-11-18)
- Self-test: `accessibility_status` → enabled, `ui_snapshot` → 28 nodes (s1), act mode OFF.
- HTTP: health OK, initialize OK, tools/list (6 tools), ui_snapshot (28 nodes), tap in observe mode → POLICY_DENIED, tap in act mode → OK.
- Unix socket: JSON-RPC initialize + tools/list work via Python socket client.
- Audit log: all calls logged correctly.

## Source of inspiration
Replicates patterns from `DioNanos/termux-ai` (cloned to `/root/termux-ai`):
- McpSocketServer (JSON-RPC 2.0 over Unix socket, token auth, observe/act gating)
- AndroidControlService (accessibility tree, tap/type/wake/launch)
- Audit logging, TTL-bound node refs, max 500 nodes

Differences from termux-ai: uses ADB (`uiautomator dump` + `input tap/text`) instead of in-APK AccessibilityService; no app install needed; no root required.

## Related
- `wiki/TERMUX-AI-RE.md` — full RE of termux-ai patterns
- `/root/termux-ai/` — cloned source
- `/root/artifacts/termux-ai/assets/` — extracted assets (termux-ai, termux-ai-mcp, termux-ai-serve)
- `/root/android_ctl.sh` — underlying ADB command toolkit
- `/root/adb_main.sh` — device resolver