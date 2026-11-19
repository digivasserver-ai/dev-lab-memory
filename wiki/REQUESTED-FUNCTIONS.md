# REQUESTED FUNCTIONS — durable request register

WHY: a relay or owner request can land in a session that gets interrupted
mid-turn (the 2026-11-19 build session died right after "My Project 75570 has
api on digivas"). This file is the durable home for such requests so any tab
can pick them up. One entry per request; move to DONE with evidence when closed.

---

## RF-001 — Authorize `digivas.server@gmail.com` on the Google Workspace MCP

- **Recorded:** 2026-11-19 (relay picked up from build session `ses_e11f60ab2ffeLSE9bTWVAtWW8b`)
- **Raw request:** "My Project 75570 has api on digivas" / "google workspace" / "digivas.server" / "to add account to mcp"
- **Interpretation:** add the owner account `digivas.server@gmail.com` to the existing `google-workspace` MCP server.
- **Status:** PARTIAL — MCP fully operational on `jp.vds321@gmail.com` with all core APIs enabled (VERIFIED 2026-11-19 20:40Z). Adding `digivas.server@gmail.com` still needs a Personal-mode app created in the console while signed in as that account (owner step).

### What already exists (VERIFIED 2026-11-19)

- MCP server: `google-workspace` in `/root/.config/opencode/opencode.jsonc:432`
  — local stdio, `workspace-mcp` 2.1.0 (editable install at `/root/google-workspace-mcp`,
  venv `/root/google-workspace-mcp-venv`), launched as
  `workspace-mcp --single-user --tool-tier core`, `enabled: true`.
- OAuth client in use: `/root/.secrets/gdrive_client.json` — Desktop client
  `612256346819-sf7q1arhoul6d5van...`, GCP project `direct-volt-515215-g7`.
- Accounts already authorized in `/root/.google_workspace_mcp/credentials/`:
  - `jp.vds321@gmail.com.json` (42 scopes, cached 2026-11-19 17:11) — the ONLY account.
- Account requested: `digivas.server@gmail.com` — no credential file exists.
- Callback used by the server: `http://localhost:8000/oauth2callback`
  (`auth/oauth_callback_server.py`, port 8000).

### Open question (blocks client choice)

"My Project 75570" is not the id of any OAuth client on disk. Client configs seen
today: `direct-volt-515215-g7` (current), `proven-center-515215-g1`,
`clever-circlet-506613-s4`. Confirm which GCP project "My Project 75570" maps to
and whether its APIs are the ones enabled for the wanted services.

### Next steps

1. Confirm the target GCP project / OAuth client (see open question).
2. Trigger OAuth with `login_hint=digivas.server@gmail.com` so Google preselects
   the owner account; complete the consent in a browser on the phone.
3. Verify a new `digivas.server@gmail.com.json` appears in the credentials dir.
4. Prove it with a read-only tool call (e.g. Gmail search) and record the result here.

### Constraints

- No client secret is copied into this repo (AGENTS: never commit secrets).
- Single-user mode reads "any credentials from the credentials directory": with
  two account files present, confirm which one a tool call binds to before
  relying on it.

### Update 2026-11-19 18:26 — new OAuth client downloaded

- New client secret found in `/sdcard/Download/` and staged (chmod 600, original
  `gdrive_client.json` untouched) at:
  `/root/.secrets/client_secret_19567723801-bm8sh3ab8jvb8f9qedclkrivs48a366b.apps.googleusercontent.com.json`
- Client: `19567723801-bm8sh3ab8jvb8f9qedclkrivs48a366b...`, **Desktop app**,
  redirect `http://localhost`, project **`clever-circlet-506613-s4`**.
- Owner mentioned "Google+ Domains API" alongside the download. That API is
  retired (Google+ consumer shut down 2019) and does NOT grant Gmail/Drive/
  Calendar access. The Workspace MCP needs the Gmail, Drive, Docs, Sheets,
  Slides, Calendar APIs enabled in this project, plus the matching scopes on
  the OAuth consent screen.
- Assumption to confirm: "My Project 75570" == `clever-circlet-506613-s4`.
- Do NOT overwrite `/root/.secrets/gdrive_client.json`: the working
  `jp.vds321@gmail.com` token is bound to client `612256346819...` (project
  `direct-volt-515215-g7`). Switching the MCP client path is a separate,
  reversible change once the project mapping is confirmed.

### Update 2026-11-19 18:4x — target account corrected; blocked by org_internal

- Correct target account: **digivas.server@gmail.com** (the earlier jp.vds321 hint was wrong).
- Confirmed hierarchy: org **digivas-server-org** > project **"My Project 75570"** (`clever-circlet-506613-s4`).
- First consent attempt failed for two reasons:
  1. Browser reused the `jp.vds321@gmail.com` session (login_hint is only a hint).
  2. The app "Tumbleweed" consent screen is **Internal** -> Google returned
     `403: org_internal` (blocks every @gmail.com account regardless of session).
- Required console fix in "My Project 75570":
  - Google Auth Platform -> Audience -> **Make external**.
  - Audience -> Test users -> add `digivas.server@gmail.com`.
  - Ensure Gmail/Drive/Calendar/Docs/Sheets/Slides APIs + scopes are enabled
    (Google+ Domains API is retired and does not cover these).
- Retry in an incognito tab so the stale Google session is not picked up.
- Config note: `opencode.jsonc` remains on the working `/root/.secrets/gdrive_client.json`
  (jp.vds321 client); switch to the `19567723801-...` client after digivas auth succeeds.

### Update 2026-11-19 20:36–20:40 — all Workspace APIs enabled; MCP DONE on jp.vds321

The remaining blocker was API enablement, not the MCP itself: gmail/drive/calendar were
enabled, while docs/sheets/slides/tasks/people/chat/forms/script were **disabled** in
project `direct-volt-515215-g7` (612256346819).

- One extra consent on the working Personal-mode client, requesting `cloud-platform`,
  let `/root/gws_enable_apis.py` enable all eight via the Service Usage API.
  That token is stored separately at `/root/.secrets/cloud_platform_token.json`
  (mode 600, outside git); the MCP's own credential file was not modified.
- VERIFIED with the MCP token (2026-11-19 20:38Z): docs/sheets/slides/forms answer
  404 on a fabricated id (= enabled), tasks/people/chat answer 200, script answers 400
  on a fabricated id (= enabled), gmail/drive/calendar answer 200.
- VERIFIED over the MCP stdio surface (2026-11-19 20:40Z): `initialize` OK, **43 tools**
  listed, and `search_drive_files(user_google_email=jp.vds321@gmail.com, query=x)`
  returned the real file "Fiat Panda 2005 Owner's Manual.pdf".
- Caveat: Service Usage `state:ENABLED` listing lagged immediately after the enable
  calls (reported "not enabled" at 20:36:11Z). Direct API probes are authoritative.
- Still open for RF-001's original ask: `digivas.server@gmail.com` requires a
  **Personal-mode** app created while signed in as that account
  (<https://console.cloud.google.com/auth/overview/personal>), then
  `/root/bin/gws_use_client.sh`. No headless substitute exists.

### Update 2026-11-19 — interim gateway for future use (VERIFIED)

- **Decision (owner):** use `jp.vds321@gmail.com` (currently authorized on MCP, `direct-volt-515215-g7`) for now and use a shared Drive folder as the handoff/gateway for Digivas content, instead of adding `digivas.server@gmail.com` credentials to the MCP at this time.
- **Gateway folder:** `Digivas MAi\` (ID `1vYvG_jrnpJN9A0fA38OkNS_Ub18Aj_2t`, link https://drive.google.com/drive/folders/1vYvG_jrnpJN9A0fA38OkNS_Ub18Aj_2t).
  - Shared with `jp.vds321@gmail.com` (writer access); last edited by `digivas.server@gmail.com` (VERIFIED via `search_drive_files`, 2026-11-19).
  - Contents checked 2026-11-19: empty at time of check (not evidence of future state).
- **Operating rule:** `digivas.server@gmail.com` places/copies files into `Digivas MAi\`; the lab works on them via the `jp.vds321@gmail.com` MCP identity. Access is limited to items in that shared folder (and anything else shared with `jp.vds321@gmail.com`), not to `digivas.server@gmail.com`’s private Drive.
- **To revisit direct MCP auth for `digivas.server@gmail.com`:** follow RF-001 (console/audience/API fixes for project 75570 / `clever-circlet-506613-s4` as applicable, Personal-mode client owned by that account, then `gws_use_client.sh` and consent). Keep current `direct-volt`/`jp.vds321` setup intact unless deliberately switched.
