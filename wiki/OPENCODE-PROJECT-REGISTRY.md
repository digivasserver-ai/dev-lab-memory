# OpenCode project registry (VERIFIED 2026-11-23)

OpenCode keys a **project by directory** — a session's directory *is* its project. This is why
the lab looked like it had "one project": 47 of the 48 indexed sessions ran in `/root`, because
the flat script layout put every tool under `/root`. The project list (Ctrl+O) showed 7 entries
and the portfolio's projects were invisible.

**Registration method (zero token cost, nothing moved):** `POST /api/session` accepts a
`location` object, so a project is registered by creating an *empty* session in its directory —
no prompt, no model call, no file moved.

```bash
opencode api post /api/session -d '{"title":"PROJECT: digivas-connect","location":{"directory":"/root/digivas-connect"}}'
opencode api get /api/project       # 16 entries
```

## The registry (directory order, as OpenCode lists them)

| # | directory | what it is | how it got there |
|---|---|---|---|
| 1 | `/root` | main lab workspace — the VAS control plane, device-control MCP scripts, AI memory layer and every flat `/root/*.py` tool still live **here**, because the lab's supervised services and MCP configs reference those absolute paths | original |
| 2 | `/root/aShellYou` | third-party ADB client, built on aarch64 proot with the five contributed patches | registered |
| 3 | `/root/cloudstream` | upstream Android streaming client (reference build) | registered |
| 4 | `/root/digivas-connect` | Digivas Connect — the branded fork | registered |
| 5 | `/root/gemini_live` | Gemini Live screen+mic pipeline | registered |
| 6 | `/root/devspace` | opencode workspace, 25 Google Android skills | registered |
| 7 | `/root/dev-lab-memory` | the knowledge repo (146 wiki docs, both mirrors) | original |
| 8 | `/root/relay_out` | in-house relay transport | original |
| 9 | `/root/sales-home/desk` | nested sales desk | original |
| 10 | `/root/salesbot` | WhatsApp sales assistant | registered |
| 11 | `/root/streamit` | upstream web streaming client (reference build) | registered |
| 12 | `/root/termux-browser-pilot` | real browser automation on Android | registered |
| 13 | `/root/termux-x11` | Termux X11 graphical apps | original |
| 14 | `/root/tools` | reverse-engineering station (jadx, apktool, APK triage) | registered |
| 15 | `/root/whatsapp-waba` | WhatsApp Business API webhook | registered |
| 16 | `/`, `/tmp/opencode` | filesystem root and the harness temp dir (system entries, not projects) | system |

## What is still under `/root` on purpose

The VAS control plane (`kazang_mcp.py`, `/root/bin/kazang_*`), the device-control MCP
(`device_control_mcp.py`) and the AI memory layer (`ai_memory_layer_v2.py`) are **flat scripts
with no project directory**. They stay in `/root` for now because `loop_watchdog.sh`'s SVC_TABLE
and the MCP configuration reference those absolute paths — moving them needs a coordinated
path-rewrite pass, which the owner has not approved. That is recorded as an open item, not
silently ignored.

## Re-verify

```bash
opencode api get /api/project | tr '}' '\n' | grep -oE '"(directory|canonical)":"[^"]*"' | wc -l   # 16
opencode api get /api/session | tr '}' '\n' | grep -oE '"directory":"[^"]*"' | sort | uniq -c          # per-project session counts
```