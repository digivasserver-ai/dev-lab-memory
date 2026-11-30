# Endpoint evidence map (2026-11-30)

Owner ask: "reading server storage pinpointing to endpoint" → clarified as
**map endpoint evidence from lab docs/storage, read-only**. No device writes,
no network probing beyond local loopback, no "hacks". All rows VERIFIED from
the cited wiki paths (evidence is documented, not re-derived).

## 1. Local loopback services (proot shares Android loopback)
| port | service | evidence path | notes |
|---|---|---|---|
| 8390 | In-house relay HTTP inbox | `wiki/INHOUSE-RELAY.md`, `wiki/DEVLAB-CONTACT-AND-STRUCTURE.md` | Bearer token `/root/inhouse/token`; `POST /message`, `GET /messages?after_rowid=N`, `GET /health`; producer `/root/inhouse-send` |
| 8787 | WhatsApp `whatsapp serve` bridge | `wiki/CONNECTION-HEALTH.md`, `wiki/BUSINESS-MODEL-RESEARCH.md` | Bearer token file; device `27641725210/1`; `/health` shows connected+logged_in |
| 8790 | device-control MCP HTTP | `wiki/DEVICE-CONTROL-MCP.md` | + Unix socket `/root/.local/share/device-control-mcp/mcp.sock`; stdio mode for OpenCode |
| 18789 | OpenClaw gateway (`ws://`) | `wiki/GEMINI-OVERLAY-AND-OPENCLAW-RE.md`, `wiki/DEVLAB-CONTACT-AND-STRUCTURE.md` | local only; gateway speaks first with connect.challenge; inference remote nvidia-api |
| 8399 | `endpoint_sync.py` / Control Center GUI | `wiki/ADB-LINK-VIA-SHELL.md`, `wiki/CONTROL-CENTER.md` | phone KeepADB posts rotating wireless-debug endpoint; GUI at `/gui` |
| 8322 | termuxrunner NanoHTTPD trigger | MEMORY-CORE F-052 (correction 2026-11-29) | `/trigger/script/{code}` etc., Bearer token app-private; uid 10490 — NOT an escalation path |
| 5951 | VNC container (Xtightvnc) | `wiki/VNC-CONTAINER.md` | Fedora 44 container, RFB 003.008; parked/unsupervised |
| 2222 | SSH into proot | `wiki/TMUX.md` | key auth, `root@100.76.192.70:2222` |
| 4713 | PulseAudio over shared loopback | `wiki/PROOT-SOUND.md` | Termux PulseAudio 17.0 + aaudio sink, `PULSE_SERVER=127.0.0.1` |
| 5951/others | request-router MCP | `wiki/REQUEST-ROUTER-MCP-INTEGRATION-RESEARCH.md` | stdio (no listener) — registered in `opencode.jsonc`, 9 verbs |

## 2. Remote endpoints (documented, not contacted here)
| host | role | evidence |
|---|---|---|
| `https://api.kazang.net/apimanager/api_rest/v1/` | primary VAS API (authClient/productMenu/executeProduct/Ozow) | `wiki/KAZANG-ENDPOINT-MAP.md` (single base literal in dex), `wiki/KAZANG-MCP.md` |
| pushy / loopback / proxy / cdn `.kazang.net`, api.smileidentity.com, kazang.freshdesk.com | push/MQTT, test, proxy, CDN, KYC, support | `wiki/BUILD-ORIENTATION-KAZANG.md:112` |
| `realtime.abc.co.zm` | Zambia Kazang Smart API (Apikey, Kwacha) — DIFFERENT system | `wiki/KAZANG-SMART-API-ZAMBIA.md` |
| `https://huggingface.co/mcp` | HF MCP server (Bearer HF_TOKEN) | `wiki/HF-INFERENCE.md` |
| `gitlab.com` / `github.com` | memory mirrors | `wiki/GITLAB.md`, `wiki/GITHUB.md` |

## 3. Boundary note
"Pinpointing to endpoint" = locating where endpoints are DOCUMENTED in storage.
It is NOT scanning for secrets, cloning cards, or contacting third parties. No
credential values are reproduced here. Endpoint attribution for sockets must go
through the device side (`pm list packages -U`) because `/proc/net/tcp` is denied
in the proot — `ss`/`lsof` return empty, not zero (`wiki/DECIPHERING-PACKED-SETTINGS.md`).

## 4. Repro
```
grep -rnE '127\.0\.0\.1:(8390|8787|8790|18789|8399|8322|2222)' /root/dev-lab-memory/wiki/*.md
grep -n 'api.kazang.net' /root/dev-lab-memory/wiki/KAZANG-ENDPOINT-MAP.md
```
