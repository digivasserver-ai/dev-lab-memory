# Kazang MCP Server — operator API as MCP tools

**Built**: 2026-11-19 | **Source**: `/root/kazang_mcp.py` (598 lines, modeled after `device_control_mcp.py`)
**Purpose**: Expose the Kazang/Lesaka Phoenix operator API as MCP tools so the AI can query product catalogs, check balances, vend products, and manage sessions — all through the standard MCP protocol.

## Tools (8)

| Tool | Kazang API | Purpose | Safety |
|------|-----------|---------|--------|
| `kazang_session_status` | `productMenu` (probe) | Check if session valid (rc 0 vs 8), return balance | observe |
| `kazang_session_reauth` | `authClient` | Re-auth using creds.env | observe |
| `kazang_auth` | `authClient` | Login with credentials (falls back to creds.env) | observe |
| `kazang_product_menu` | `productMenu` | Fetch full catalog, cache result | observe |
| `kazang_balance` | `productMenu` (probe) | Check wallet balance | observe |
| `kazang_buy` | `executeProduct` / `/{method}` | Vend a product | **act-gated** |
| `kazang_load_funds` | `requestPaymentURL` → `Confirm` | Ozow Instant EFT funding | **act-gated + owner-gated (step 2)** |
| `kazang_catalog_cached` | — (local cache) | Return last cached catalog (no API call) | observe |

## Safety gates

- **Act mode**: `kazang_buy` and `kazang_load_funds` require `/root/.local/share/kazang-mcp/act-enabled` to exist. Create with `touch` to enable.
- **Owner gate**: `kazang_load_funds` step 2 (SMS link trigger, real money) requires `/root/.local/share/kazang-mcp/owner-gate-enabled`. Create with `touch` to enable.
- **Gaming (18+)**: Additional confirmation recommended before vending gaming products.
- **Audit**: Every tool call logged to `/root/.local/share/kazang-mcp/audit.log`.

## Transport

- **Stdio**: `python3 /root/kazang_mcp.py --stdio` (OpenCode MCP integration)
- **Socket**: Unix domain socket at `/root/.local/share/kazang-mcp/mcp.sock`
- **HTTP**: `python3 /root/kazang_mcp.py --http 8791` (port 8791)

## OpenCode integration

Registered in `/root/.config/opencode/opencode.jsonc` as `kazang` (local, stdio, enabled).

## Watchdog supervision

Supervised by `loop_watchdog.sh` as "kazang MCP" (HTTP on 8791, 27 services total).

## Session management

- Session stored in `/root/.config/kazang/session.json` (session_uuid, operator, balance, logged_in_at)
- Credentials read from `/root/.config/kazang/creds.env` (USERNAME, OPERATOR, PASSWORD)
- Response codes: 0 = success, 7 = NoSession, 8 = InvalidSession/Expired, 4 = APINotClient, 3 = Unauthorized
- On rc 7/8: session expired → run `kazang_session_reauth` or `kazang_auth`

## Caching

- Last `productMenu` response cached in `/root/.local/share/kazang-mcp/catalog_cache.json`
- Cache TTL: 300 seconds (5 minutes)
- `kazang_catalog_cached` returns cache age + expiry status without an API call

## Evidence

- Self-test: `python3 /root/kazang_mcp.py --test` (VERIFIED 2026-11-19)
- Stdio mode: VERIFIED (initialize + tools/list working)
- HTTP mode: VERIFIED (health + session_status on port 8791)
- Socket mode: VERIFIED (Unix socket at mcp.sock)
- OpenCode integration: VERIFIED (tools.kazang.* callable)
- Base URL: `https://api.kazang.net/apimanager/api_rest/v1/`
- Session expired (rc 8) at build time — re-auth needed for live catalog

## Related docs

- `KAZANG-PHOENIX-RE.md` — static RE (endpoints, models, evidence)
- `KAZANG-PHOENIX-FUNCTION-MAP.md` — function inventory (jadx + dex)
- `VAS-APP-PRODUCT-MAP.md` — live product map (UI observation)
- `KAZANG-PRODUCT-CATALOG.md` — vendor taxonomy (9 how-to pages)
- `KAZANG-REAUTH.md` — re-auth runbook
- `BUILD-ORIENTATION-KAZANG.md` — Build Mode orientation
