# Termux AI — RE & reusable patterns (VERIFIED 2026-11-18)

Cloned repo: `DioNanos/termux-ai` (Termux Classic fork optimized for AI CLI workflows). Location: `/root/termux-ai`. Latest commit: `17da618a`. Release v0.118.0-ai.21 (arm64 APK 45MB, SHA256 `7bb4aa…f24d5745`) downloaded to `/tmp/opencode/termux-ai-arm64.apk`.

## Why it matters for the dev lab
Termux AI ships an **in-APK MCP server** that exposes Android UI control (accessibility tree, tap, type, wake, launch_app) over a Unix domain socket, plus an **OpenAI-compatible HTTP endpoint** (`termux-ai-serve`) and an **AI CLI installer**. These patterns are directly reusable for device automation from the proot.

## Key reusable patterns

### 1. MCP over Unix domain socket (McpSocketServer.java + McpDispatch.java)
- **Socket**: `/data/data/com.termux/files/apps/com.termux/termux-ai/mcp.sock` (filesystem namespace, app sandbox, mode 0600).
- **Protocol**: newline-delimited JSON-RPC 2.0 (`initialize`, `tools/list`, `tools/call`).
- **Auth**: random 24-byte token written to `mcp.token` (mode 0600); client presents it in `initialize` via `auth` param. On the private socket, same-uid peers are trusted (token reserved for future HTTP/SSE transport).
- **Tools**: `accessibility_status`, `ui_snapshot` (TTL-bound node refs), `tap`, `type`, `wake`, `launch_app`.
- **Act-mode gating**: observe-only by default. Acting tools (tap/type/launch_app/wake) return `POLICY_DENIED` unless flag file `mcp-act-enabled` exists. Safe default.
- **Audit**: all tool calls logged to `mcp-audit.log` (timestamp, tool name, result snippet).
- **Reusability**: replicate this pattern in the proot to expose ADB-based device control to AI agents via JSON-RPC over a Unix socket or HTTP.

### 2. AccessibilityService (AndroidControlService.java)
- Reads the active-window accessibility tree, returns interactable nodes with stable refs (TTL 8 s, max 500 nodes).
- Tap: tries `ACTION_CLICK` first, falls back to gesture tap at node centre (API 24+).
- Type: `ACTION_SET_TEXT` on editable nodes.
- Launch app: resolves launcher activity by package name.
- Wake: starts `WakeActivity` to turn screen on / dismiss keyguard.
- **No root, no ADB** — uses Android's AccessibilityService API.
- **Reusability**: more reliable than `input tap`/`input text` via ADB. Could be adapted for a standalone accessibility app.

### 3. termux-ai-mcp shim (719 bytes, stdio bridge)
```sh
SOCK="/data/data/com.termux/files/apps/com.termux/termux-ai/mcp.sock"
exec socat - "UNIX-CONNECT:$SOCK"
```
Point any MCP client (Claude, Codex, OpenCode) at this as a stdio MCP server. Requires `socat` installed in Termux.

### 4. termux-ai-serve (32 KB Python, OpenAI-compatible endpoint)
- Binds `127.0.0.1:8888` by design (local only).
- Translates `/v1/models` and `/v1/chat/completions` to the app's socket commands.
- Backend routing by model name prefix: `nano*` → AICore, `gemma*` → LiteRT.
- Full tool-calling support (pass/strip/refuse modes), message history, max_tokens.
- **Reusability**: pattern for wrapping a local socket service as an OpenAI-compatible HTTP endpoint.

### 5. AI CLI installer (TermuxAiCliInstaller.java)
- Installs helper scripts (`termux-ai`, `termux-api`, `termux-clipboard-get`, etc.) from APK assets into `$PREFIX/bin`.
- Installs `termux-ai-mcp` shim and `termux-ai-serve` as assets.
- Writes a manifest JSON to `$PREFIX/var/lib/termux-ai/api-tools.json`.
- Cleans up old helper names on upgrade.

### 6. Multi-user workspaces
- Multiple `$HOME` directories sharing one `$PREFIX` (native, no proot).
- Managed via UI drawer (create/switch/delete).
- `default` is the existing home; new workspaces get their own home.

## Installation status
- **APK downloaded**: `/tmp/opencode/termux-ai-arm64.apk` (45MB, SHA256 `7bb4aa…f24d5745`).
- **Cannot install**: version code 143 < installed Termux 1002 (downgrade blocked by Android). Even `pm install -d` fails.
- **Assets extracted** to `/root/artifacts/termux-ai/assets/` (`termux-ai`, `termux-ai-mcp`, `termux-ai-serve`).
- **Source cloned** to `/root/termux-ai` for study.

## Practical value for the dev lab
1. **Replicate the MCP-over-Unix-socket pattern** in the proot to expose ADB-based device control (tap, type, snapshot, wake, launch) to AI agents via JSON-RPC — more structured than `android_ctl.sh`.
2. **Accessibility-based UI control** is more reliable than ADB input injection (`input tap`/`input text`) for complex UI automation.
3. **Observe/act mode gating** is a proven safety pattern (observe by default, act only with explicit flag).
4. **Audit logging** of all device-control tool calls is a good practice.
5. The `termux-ai-serve` pattern (OpenAI-compatible wrapper around a local socket service) could be adapted for wrapping the in-house relay or other local services.

## Socket path (for reference if app is ever installed)
- Socket: `/data/data/com.termux/files/apps/com.termux/termux-ai/mcp.sock`
- Token: `/data/data/com.termux/files/apps/com.termux/termux-ai/mcp.token`
- Act flag: `/data/data/com.termux/files/apps/com.termux/termux-ai/mcp-act-enabled`
- Audit log: `/data/data/com.termux/files/apps/com.termux/termux-ai/mcp-audit.log`