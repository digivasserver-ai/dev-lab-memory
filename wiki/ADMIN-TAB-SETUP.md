# Admin tab — automation on socials + Google Workspace link

**Built**: 2026-11-19 | **Owner ask**: "setup admin tab with automation level on socials and linked to google workspace"
**Status**: social automation **VERIFIED ON**; Google Workspace **DONE** (account `jp.vds321@gmail.com`, Drive verified live 2026-11-19); all core APIs enabled in project `direct-volt-515215-g7` on 2026-11-19 20:36Z — Gmail, Drive, Calendar, Docs, Sheets, Slides, Tasks, People, Chat, Forms, Apps Script — and the MCP verified with 43 tools. Adding the `digivas.server@gmail.com` account remains an optional console step (Personal-mode app).

---

## 1. MCP verification matrix (VERIFIED 2026-11-19, live tool calls)

Every row is a real call through the MCP surface, not a config read.

| MCP | Call made | Result |
|---|---|---|
| `social` | `social_status()` | `ok:true`, tbp PID alive, browser chromium, **`act_enabled: true`** |
| `meta-business` | `meta_status()` | `ok:true`, all 7 apps installed (ads_manager, business_suite, pages_manager, facebook, app_manager, services, system), `act_enabled: false` |
| `device-control` | `accessibility_status()` | `enabled: true` |
| `kazang` | `kazang_session_status()` | **`ok:false` — `SESSION_EXPIRED`, response_code 8** |
| `google-workspace` | `search_drive_files(user_google_email=…)` | 43 tools registered; call answered `ACTION REQUIRED: Google Authentication Needed` (expected — no token yet) |
| `stack-mcp-server` | `mcp-remote` → `initialize` over stdio | **BLOCKED — Cloudflare challenge.** Config entry is valid and `mcp-remote` runs (Node v24.22.3, npm reachable), but both a raw MCP handshake (HTTP 403, `text/html`) and `mcp-remote` itself (`SdkHttpError … Just a moment…`) get Stack Overflow's Cloudflare JS challenge. Registered in `opencode.jsonc` with `enabled: false` on purpose — do not enable until the endpoint is reachable from a different egress. Verified 2026-11-21. |

### Kazang finding (DEFECT)
The Kazang session expired again (it was valid at 12:58 with balance R0.01). Re-auth cannot run
autonomously: `/root/kazang_reauth.sh` requires `/root/.config/kazang/creds.env`, and that file
**does not exist** (`ls /root/.config/kazang/` shows only `session.json`, 185 B, 12:58). Credentials
are a human gate — they must be written to the file, never pasted into chat (they would land in
`opencode.db`/`opencode.log`).

---

## 2. Social automation — ON

| Item | Value |
|---|---|
| Act gate | `/root/.local/share/social-mcp/act-enabled` (present, 0 bytes) |
| Effect | `social_post_facebook` / `social_post_twitter` / `social_post_tiktok` are allowed to act |
| Browser | tbp + Chromium under Xvfb inside the proot (no X display on the phone) |
| Verified | `social_status()` → `act_enabled: true` (2026-11-19) |

**Discipline encoded into the admin agent prompt** (not just the flag):
one post per platform per cycle; brand-pillar content only; generic product names (Rule 13);
no prices unless verified against the live catalog the same day; no customer data or lab
internals; no gambling creative without an 18+ line; screenshot proof after every publish.

**Kill switch**: `rm /root/.local/share/social-mcp/act-enabled` → observe-only, no restart needed.

---

## 3. Google Workspace MCP — installed and wired

| Item | Value |
|---|---|
| Package | `workspace-mcp` 2.1.0 (editable install at `/root/google-workspace-mcp`) |
| Venv | `/root/google-workspace-mcp-venv` |
| Command | `workspace-mcp --single-user --tool-tier core` (stdio) |
| OAuth client | Desktop ("installed") client `direct-volt-515215-g7` / `612256346819-sf7q1a…`, `/root/.secrets/gdrive_client.json` |
| Credential store | `/root/.google_workspace_mcp/credentials` → `jp.vds321@gmail.com.json` |
| Account | `jp.vds321@gmail.com` — **VERIFIED 2026-11-19**: the only account that can authorize this client. `Digivas.server@gmail.com` is refused (`client_user_mismatch` on personal-mode clients, `org_internal` on the Tumbleweed internal client). |
| Tools | 43 (drive, docs, sheets, slides, gmail, calendar, tasks, chat, contacts, forms, apps script) |
| Registration | `opencode.jsonc` → `mcp.google-workspace`, `enabled: true` |

### Why the obvious callback fails (the useful finding)
The server's default redirect is `http://localhost:8000/oauth2callback`. Two traps:

1. **`adb reverse` is the wrong tool here.** The proot shares the phone's network namespace, so
   `127.0.0.1` inside the proot **is** the phone's loopback. A phone browser opening
   `http://localhost:<port>` already reaches a proot listener — no reverse needed. Worse,
   `adb reverse tcp:<p> tcp:<p>` binds the same loopback, which then blocks the proot listener
   from binding it (observed: `Address already in use` for 8000 and, after a reverse, 8123).
2. A stale/wedged adb server can also hold those ports; `adb kill-server` returned rc 0 while the
   fork-server stayed alive, and only `kill -9 <fork-server pid>` + `adb connect <cached endpoint>`
   cleared it.

### Auth helper (built this session)
`/root/gws_auth.py` — runs the project's own `create_oauth_flow()` + `handle_auth_callback()`, so
the saved credential is byte-for-byte what the MCP server expects. No PKCE, because the callback
handler re-creates the flow from `state` alone.

- `/root/bin/gws_auth_start.sh [port]` — starts it **detached** (`setsid nohup`), prints the URL.
- `/root/bin/gws_auth_stop.sh` — stops it. It uses a split pattern on purpose: `pkill -f gws_auth.py`
  typed inline matches the caller's own command line and SIGTERMs the shell (hit twice).

### ROOT CAUSE FOUND — `Error 403: org_internal` (VERIFIED 2026-11-19)

The password was never the real blocker. The OAuth client's project has a consent screen with
**user type Internal**, so Google refuses any account outside that project's Google Cloud
Organization *before* the password step.

Reported by the owner as:

```
Access blocked: Tumbleweed can only be used within its organisation
jp.vds321@gmail.com
Error 403: org_internal
```

What that means, per Google's own documentation
([Manage App Audience](https://support.google.com/cloud/answer/15549945)):

> Projects associated with a Google Cloud Organization can configure **Internal** users to limit
> authorization requests to members of the organization. … An `org_internal` authorization error is
> displayed when authorization is requested from users outside the Google Cloud project's parent.

"Our" client is in project **`clever-circlet-506613-s4`** (client id
`19567723801-tni6b301ijr4394mdgl1hp0e2hpgppoo`). `Tumbleweed` is the **app display name** on the
consent screen; the project ID is a separate field, so the two strings do not match by design.

Both Google accounts on the phone (`digivas.server@gmail.com`, `jp.vds321@gmail.com`) are consumer
`@gmail.com` addresses, and a Cloud Organization is tied to a Workspace/Cloud Identity domain — so
**neither account can ever satisfy an Internal consent screen**. The listener on 8123 never received
a callback (no `RESULT` line in `/tmp/gws_auth.log`), confirming Google refused before redirecting.

### The fix — new client in Personal mode (recommended)

Google's **Personal** user type fits a single-account headless lab exactly:

> Projects configured with a user type of **Personal** limit authorization requests exclusively to the
> single Google Account that created the application. … Personal mode apps do not require OAuth app
> verification, are not subject to the OAuth user cap or 7-day test user token expiration, and do not
> display the unverified app screen.

The **7-day expiry point is decisive**: an `External` + `Testing` app issues refresh tokens that
expire after 7 days, which would silently break this MCP every week. Personal mode has no such limit.

Owner steps (browser, ~2 min):

1. Sign in to the console **as the account the MCP should use** — `digivas.server@gmail.com`.
   Personal mode is bound to whoever creates it.
2. Open <https://console.cloud.google.com/auth/overview/personal> and create the Personal-mode app
   (one step also generates the OAuth client).
3. Download the client JSON (Desktop/`installed` type).
4. Install it from the lab:

```bash
/root/bin/gws_use_client.sh --check          # validate only, prints no secrets
/root/bin/gws_use_client.sh                  # auto-finds newest client_secret*.json
# or: /root/bin/gws_use_client.sh /path/to/client_secret_xxx.json
```

`gws_use_client.sh` validates the shape, keeps a timestamped rollback copy, installs the file mode
600, restarts the listener and prints the auth URL. It never echoes `client_secret`.

### Fallback, if Personal mode is unavailable

Switch the existing app's user type to **External** on
<https://console.developers.google.com/auth/audience>, then either add both Gmail addresses as test
users (max 100) or publish it. Two costs: a Testing app's refresh token **expires after 7 days**, and
production use of the restricted scopes this MCP requests (`gmail.modify`, `drive`) triggers OAuth
verification. Prefer Personal mode.

### Definition of done — MET 2026-11-19
`search_drive_files(user_google_email="jp.vds321@gmail.com", query="x")` returned a real file
(`Fiat Panda 2005 Owner's Manual.pdf`), and `/root/.google_workspace_mcp/credentials/jp.vds321@gmail.com.json`
exists. Setup took this path in the end:

1. `proven-center-515215-g1` (personal mode): owner is a third account — both phone accounts got `client_user_mismatch`.
2. `clever-circlet-506613-s4` (Tumbleweed, internal): org-restricted — both phone accounts refused.
3. `direct-volt-515215-g7` (personal mode, created by jp.vds321): **works**. Client `612256346819-sf7q1a…` installed.
4. Two helper bugs fixed in `/root/gws_auth.py`: the flow never registered its `state` in the
   session store (every callback failed "unknown/expired state"), and `prompt` now includes
   `select_account` so the browser does not silently reuse jp.vds321's session.

Also: `gws_auth_start.sh` does not refresh `/tmp/gws_url_live.txt` — always re-read
`AUTH_URL=` from `/tmp/gws_auth.log` after a restart, or a stale link gets reopened.

If the listener has died in the meantime (server restarts are frequent here), run
`/root/bin/gws_auth_start.sh 8123` and re-open the URL it prints — a failed attempt does not consume
the grant.

---

## 4. Admin agent definition

`/root/.config/opencode/opencode.jsonc` → `agents.admin`

| Field | Value |
|---|---|
| mode | `primary` |
| model | `nvidia/nemotron-3-ultra-550b-a55b` |
| steps | 200 |
| permissions | all allow (read/edit/shell/webfetch/websearch/subagent) |
| system prompt | 4169 chars (was 2143) — added `SOCIAL AUTOMATION` and `GOOGLE WORKSPACE` sections and rewrote loop 2 |

Loop 2 now reads: draft → **publish through the social MCP (act mode ENABLED)** → screenshot proof →
append to `audit.jsonl`, with the "never buy ads / never DM customers / 18+ gate" limits inline.

Backup of the previous config: `/root/.config/opencode/opencode.jsonc.bak-20261119-admin`.
The file was re-parsed after the edit (`json.loads` on a comment-stripped copy) — **VERIFIED** valid,
115/115 braces, 13/13 brackets, 3 agents, 12 MCP entries.

---

## 5. Reproduce the verification

```bash
# social automation state
curl -s -X POST http://127.0.0.1:8792/mcp ...            # or the social_status tool
ls -l /root/.local/share/social-mcp/act-enabled

# google workspace
/root/google-workspace-mcp-venv/bin/python -c "import importlib.metadata as m;print(m.version('workspace-mcp'))"
ls -l /root/.google_workspace_mcp/credentials
grep -E '^(AUTH_URL|LISTENING|RESULT)' /tmp/gws_auth.log

# kazang
grep -c '=' /root/.config/kazang/creds.env   # file absent => re-auth is a human gate

# config integrity
python3 -c "import json,re,pathlib;s=pathlib.Path('/root/.config/opencode/opencode.jsonc').read_text();print(len(s))"
```

---

## 6. Open items

1. **Google Workspace MCP** — **DONE 2026-11-19 20:36Z**: all core APIs enabled on
   `direct-volt-515215-g7` and the MCP verified (43 tools, live Drive call). See
   REQUESTED-FUNCTIONS.md RF-001 for the evidence. The `org_internal` root cause now applies
   only to the optional `digivas.server@gmail.com` account: it needs a **Personal-mode** app
   created in the console while signed in as that account, then `/root/bin/gws_use_client.sh`.
2. **Kazang** — `creds.env` absent; session expired; no vend until both are resolved.
3. **Meta Business MCP** — act mode still OFF (ads/pages actions gated). Enable with
   `touch /root/.local/share/meta-business-mcp/act-enabled` when the admin should run Meta surfaces.
4. **TikTok** — app not installed; `social_post_tiktok` can only use the web upload path.

## Hourly admin work check (added 2026-11-19)

The admin relay was one-way health PINGs only. It now asks the admin tab once an hour whether work is outstanding.

| piece | path / contract |
|---|---|
| hourly caller | `/root/admin_workcheck.sh` — called from `admin_loop.sh` `main()` (no new supervised service; the daemon re-runs the script each 300 s pass) |
| gate | `/root/artifacts/admin/last_work_check` (epoch, advanced only after a successful send); `FORCE_WORKCHECK=1` bypasses for a test |
| board + log | `/root/inhouse/admin_workboard.jsonl` (open tasks), `/root/inhouse/admin_worklog.jsonl` (collected replies), `admin_workcheck.cursor` — all atomically written, outside git |
| helper | `/root/bin/python3 /root/admin_workboard.py <add|collect|list|summary|next-task|prepare>`; `/root/bin/admin-task "<text>"` for any tab to queue a task |
| ask target | `ses_e0c74053affembtDhw1z6P3Ty8` (owner-designated current admin tab), source `ops`, channel `ops` |
| reply contract | admin replies `WORKCHECK: <status>` in `ops` to `ses_e11e0f579ffeKjJlX7xuydJyEY`; only messages whose `sender_session` has role `admin` in `sessions.json` are collected |
| safe task rotation | mirror parity, stale-doc sweep, social draft review, `kazang menu` liveness (read-only, **never** re-auth), watchdog health — no spend, no posting, no customer data |

**VERIFIED 2026-11-19:** offline collector test collected exactly the admin `WORKCHECK:` row and ignored a non-admin row; one forced live send produced relay rowid 510 targeted at the current admin session; the hourly gate suppressed an immediate second send. The running `admin_loop_daemon.sh` picks up the new `admin_loop.sh` on its next pass — no restart required.

Note: a `kazang menu` check is read-only; the session expired again at 13:42Z and re-auth stays owner-gated via `/root/kazang_reauth.sh`.
