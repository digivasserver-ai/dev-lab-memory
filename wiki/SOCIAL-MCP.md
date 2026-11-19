# Social Media MCP Server — browser-based social posting

**Built**: 2026-11-19 | **Source**: `/root/social_mcp.py` (396 lines, wraps termux-browser-pilot)
**Purpose**: Expose social media operations (Facebook, Twitter/X, TikTok) as MCP tools using browser automation via tbp (Chromium on Xvfb).

## Tools (7)

| Tool | Platform | Purpose | Safety |
|------|----------|---------|--------|
| `social_status` | — | Check if tbp browser is running and ready | observe |
| `social_post_facebook` | Facebook | Navigate to Facebook for posting | **act-gated** |
| `social_post_twitter` | Twitter/X | Navigate to Twitter/X compose for posting | **act-gated** |
| `social_post_tiktok` | TikTok | Navigate to TikTok upload page | **act-gated** |
| `social_screenshot` | — | Take a screenshot of current browser page | observe |
| `social_navigate` | — | Navigate browser to a URL | observe |
| `social_text` | — | Get text content of current browser page | observe |

## Safety gates

- **Act mode**: All posting tools require `/root/.local/share/social-mcp/act-enabled` to exist.
- **Audit**: Every tool call logged to `/root/.local/share/social-mcp/audit.log`.
- **Browser**: Uses tbp (Chromium on Xvfb) — requires Xvfb installed (zypper: xorg-x11-server-Xvfb).

## Transport

- **Stdio**: `python3 /root/social_mcp.py --stdio` (OpenCode MCP integration)
- **Socket**: Unix domain socket at `/root/.local/share/social-mcp/mcp.sock`
- **HTTP**: `python3 /root/social_mcp.py --http 8792` (port 8792)

## OpenCode integration

Registered in `/root/.config/opencode/opencode.jsonc` as `social` (local, stdio, enabled).

## Watchdog supervision

Supervised by `loop_watchdog.sh` as "social MCP" (HTTP on 8792, 29 services total @ 2026-11-19 — verify with `loop_watchdog.sh --status`).

## Prerequisites

- Xvfb installed (`zypper in xorg-x11-server-Xvfb`)
- tbp installed (`/root/bin/tbp` + venv at `/root/venvs/tbp`)
- Chromium available (`/usr/bin/chromium`)
- User logged into social media platforms in the browser (manual step)

## How posting works

1. `social_post_facebook` navigates to facebook.com (requires act mode)
2. User must be logged into Facebook in the browser (manual login step)
3. The AI can then use `social_navigate`, `social_text`, `social_screenshot` to interact
4. Actual posting requires UI interaction via tbp commands (click, type, etc.)

## Related docs

- `BRAND-AWARENESS-AND-CONTENT.md` — content strategy and platforms
- `DIGIVAS-CONNECT-DESCRIPTIONS.md` — brand descriptions for social posts
- `TERMUX-BROWSER-PILOT.md` — tbp installation and usage