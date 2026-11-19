# Meta Business Suite MCP Server — Android interaction

**Built**: 2026-11-19 | **Source**: `/root/meta_business_mcp.py` (442 lines, modeled after social_mcp.py + device-control pattern)
**Purpose**: Expose Meta Business Suite & Ads Manager apps (com.facebook.katana, com.facebook.work, com.facebook.pages.app, com.facebook.adsmanager, etc.) as MCP tools using device-control via ADB.

## Tools (9)

| Tool | Purpose | Safety |
|------|---------|--------|
| `meta_status` | Check device + app availability | observe |
| `meta_open_ads_manager` | Launch Facebook Ads Manager | **act-gated** |
| `meta_open_business_suite` | Launch Meta Business Suite (com.facebook.work) | **act-gated** |
| `meta_open_pages` | Launch Facebook Pages Manager | **act-gated** |
| `meta_snapshot` | Dump + parse active app UI tree | observe |
| `meta_navigate` | Tap at bounds to navigate screens | **act-gated** |
| `meta_tap` | Tap button via node_ref from snapshot | **act-gated** |
| `meta_take_screenshot` | Screenshot via ADB | observe |
| `meta_set_act_mode` | Enable/disable act mode | observe |

## Apps (verified via pm list packages)

| Name | Package | Notes |
|------|---------|-------|
| ads_manager | com.facebook.adsmanager | Facebook Ads Manager |
| business_suite | com.facebook.work | Meta Business Suite |
| pages_manager | com.facebook.pages.app | Facebook Pages Manager |
| facebook | com.facebook.katana | Main Facebook app |
| app_manager | com.facebook.appmanager | Facebook App Manager |
| services | com.facebook.services | Meta services |
| system | com.facebook.system | Facebook System |

## Safety gates

- **Act mode**: `meta_open_ads_manager`, `meta_open_business_suite`, `meta_open_pages`, `meta_navigate`, `meta_tap` require act mode
- **Audit**: Every tool call logged to `/root/.local/share/meta-business-mcp/audit.log`
- **Device reachability**: Uses ADB, no extra permissions needed

## Transport

- **Stdio**: `python3 /root/meta_business_mcp.py --stdio` (OpenCode MCP integration)
- **Socket**: Unix socket at `/root/.local/share/meta-business-mcp/mcp.sock`
- **HTTP**: `python3 /root/meta_business_mcp.py --http 8793` (port 8793)

## OpenCode integration

Registered in `/root/.config/opencode/opencode.jsonc` as `meta-business` (local, stdio, enabled).

## Watchdog supervision

Supervised by `loop_watchdog.sh` as "meta-business MCP" (HTTP on 8793, 29 services total).

## How it works

1. Uses ADB (adb_main.sh) to interact with Android apps
2. `uiautomator dump` for UI tree parsing
3. `input tap` for navigation (bounds-based, or ref-based via snapshot)
4. `screencap` for screenshots
5. Act mode gates all mutations (open, navigate, tap)

## Prerequisites

- ADB configured (adb_main.sh works)
- Meta Business apps installed on device (verified)
- act mode enabled for posting: `touch /root/.local/share/meta-business-mcp/act-enabled`

## Related docs

- `WHATSAPP-CLI.md` — WhatsApp Business linked device (companion device)
- `WHATSAPP-SALES-PORTAL-ARCHITECTURE.md` — Full WABA migration plan
- `MARKETING-AND-BRAND-AWARENESS-PLAN.md` — Admin marketing responsibility