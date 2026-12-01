# LIBRARY BASE + BRIDGING THE PHONE'S BUILT-IN AI SURFACES

**Built/probed 2026-12-01 18:2xZ.** Owner ask: a Notion-like place to gather the library and browse
the web, easy to refer back into the session, plus whether Samsung AI Select / Gemini hold-home can
be integrated into this OpenCode/Termux/proot lab.

Two answers, and the second one is the honest one:

1. **The base is real and now browsable** — the lab already held the data (4 078 archived files,
   84 080 searchable chunks); what was missing was a surface. `/root/bin/library-base` provides it.
2. **"Can you see the screen?" — not right now, and the reason is the ADB transport, not a missing
   capability.** `adb devices -l` returns **zero** transports. That is INCONCLUSIVE, never "zero
   abilities". Details in §3.

---

## 1. What was already there (VERIFIED before building anything)

| asset | measurement |
|---|---|
| archived library | `/root/artifacts/library` — **32 MB**, `manifest.json` = **4 078 rows** (`src`, `dst`, `shelf`, `bytes`, `sha256`) |
| catalogue | `CATALOG.md` — **4 151 lines / 448 KB** |
| searchable corpus | `/root/leba-corpus/leba.db` — **196 MB**, FTS5 table `fts` over `chunks` = **84 080 rows** |
| CLI search | `/root/bin/leba-ask` present |
| Notion-style app on the phone | **not installed** (notion/obsidian/joplin/logseq/siyuan/trilium/anytype) |

So the "gathering" the owner wants was already done on 2026-11-29 by the text-library builder and the
LEBA corpus. Nothing needed re-collecting. What did not exist was a way to **browse** it.

## 2. The base that was built — VERIFIED

`/root/library-base/server.py` + `/root/bin/library-base`

```
/root/bin/library-base start|stop|status|restart     # -> http://127.0.0.1:8794
```

Open `http://127.0.0.1:8794` in Chrome **on the phone** — the proot shares the phone's loopback, so no
port forwarding is needed. Three tabs: **search**, **shelves**, **catalog**.

Design rules (deliberate, not incidental):
- **stdlib only** — no pip in this proot; one file, no dependency drift.
- **loopback only** (`127.0.0.1`) — nothing is exposed to the LAN or Tailscale.
- **read-only by construction** — there is no write route in the code at all.
- **no subprocesses** — signal-36 exposure is spawn *count*, so one Python process serves everything.
- **on-demand, unsupervised** — like `screen_buffer.sh`, a supervisor would keep a browser surface
  open forever. Start it when you want it.

### Verified behaviour

| check | result |
|---|---|
| `/api/health` | `{"ok": true, "manifest": true, "db": true, "catalog": true}` |
| `/api/search?q=adb transport` | 3 hits, bm25-ranked, `<b>`-highlighted snippets, real paths |
| `/api/tree` | 4 078 files across **16 shelves** (`00-core` 7, `01-wiki` 182, `02-sessions` 3 297, `04-refrepos/…`) |
| `/api/file` on a manifest entry | `00-core/DEV-PAPERS.md` → 64 225 chars served |
| session-hit open-file | `/root/leba-corpus/sessions/…` → 52 339 / 306 387 chars |
| **escape `/etc/passwd`** | `403 path outside allow-list` |
| **escape `/root/.profile`** | `403 path outside allow-list` |
| escape `manifest.json` (outside shelves) | `403` |

Every reference you find can be cited into the session as a path, e.g.
`/root/dev-lab-memory/wiki/REINIT.md` — that is the "easy to refer to this session" part.

### Two things that bit during the build (recorded, not hidden)
- **Port 8791 was already taken.** `/proc/net/tcp` is denied in this proot, so the table could not be
  read — a *bind* test found the real state. 8790/8791/8792/8793 are the **device-control / kazang /
  social / meta-business MCP** servers (`loop_watchdog.sh:127-130`). The base uses **8794**.
- **"open file" was 403 on every session hit**, because search cites `/root/leba-corpus/...` which was
  outside the allow-list. Fixed by adding it to `ALLOW_ROOTS`; escapes re-tested and still refused.

## 3. "Can you see it?" — the transport is down, so the answer is INCONCLUSIVE

```
adb devices -l   ->  List of devices attached        (empty)
adb_main.sh      ->  no r12s (R5CY63RDARF) transport found within 8s
```

Consequences, and they must not be misread:
- `pm list packages` for the AI surfaces → **empty because there is no transport**, not because the
  packages are absent. `screencap` wrote a **0-byte** PNG for the same reason.
- **The capability itself is not in doubt.** `/root/device_control_mcp.py` has previously returned real
  UI trees (21 nodes from Samsung Browser), and screencap/scrcpy capture is documented working.
- The outage is the link, not the lab: `/root/adb_endpoint.txt` is **empty**, the `endpoint receiver`
  (pid 12869) and `adb autoconnect` (pid 13832) are both **up but catching nothing**, and direct
  attempts to `127.0.0.1:5555` / `localhost:5555` / `100.76.192.70:5555` all refuse.

**What would restore it** (all need a human tap or a cable, by design — no root, no self-enable):
1. Phone → Developer options → **Wireless debugging → ON** (the port then rotates and the endpoint
   receiver catches it), or
2. plug in USB and confirm the RSA prompt.
Nothing in the proot can flip that switch: `adb_wireless*` live in secure settings, written by `shell`
(uid 2000), and this agent is not `shell` — ADB *is* the route to uid 2000.

## 4. The built-in AI surfaces — what they actually are, and what bridging can/cannot mean

### Gemini hold-home — RECORDED (from an earlier static RE, not re-tested today)
`com.google.android.apps.bard` is a **5 MB shell** that just opens `bard.google.com/android`. The real
overlay lives in **Velvet** (`com.google.android.googlequicksearchbox`, privapp, uid 10285), which owns
`android.app.role.ASSISTANT`. The overlay is Robin's `FloatyActivity` (a *transparent*
`BASE_APPLICATION` window), and the **hold-home slot handler is Launcher3's `MinusOneActivity`**.
Detail: `wiki/GEMINI-OVERLAY-AND-OPENCLAW-RE.md`.

That matters for the ask: **the freeze-frame interaction you like is a window inside Google's app.**
It is not an API. You cannot "integrate" it into OpenCode — but you can reproduce its *effect*, which
is what §5 describes.

### Samsung AI Select — UNVERIFIED today
Cannot be probed while the transport is down. What it is, structurally: a Smart Select/Smart Capture
lineage component that crops a region and hands it to a model. Bridging it means **catching its
output**, not calling it.

### The honest integration model — three separate bridges

| bridge | what it gives | needs | state |
|---|---|---|---|
| **pixel** `screencap` / scrcpy → JPEG | I literally read the frame | ADB transport | plumbing exists (`gemini_live/` does scrcpy→ffmpeg→JPEG @1fps) — **blocked on link** |
| **semantic** accessibility tree | text of what is on screen, tappable nodes | ADB/Shizuku | `device_control_mcp.py` `ui_snapshot`, **blocked on link** |
| **action** `input tap/type`, launch | drive the UI | ADB + act gate | `request-router` (act gate OFF by design) |

`gemini_live` already implements the closest thing to the owner's "live screen interaction": scrcpy
H.264 → ffmpeg → JPEG frames + mic PCM16 over `BidiGenerateContent`, with auto-reconnect. It is
**built but blocked on a Gemini API key**, and it is one-directional (I see/describe; taps are a
separate bridge).

**What is NOT possible, and I will not pretend otherwise:** freezing another app's live session,
injecting into Google's overlay, or "screen sharing" the phone into a chat UI. There is no root, the
overlay is another app's window, and `screencap` is periodic frames — not a compositor hook.

### Web browsing from the session
- `webfetch` — **VERIFIED working** earlier this session (GitLab docs fetched and grepped).
- `websearch` — **DEFECT: HTTP 402** (no credits on the search integration). Use `webfetch` on a
  known URL instead, or the base's `/api/search` for local material.
- `tbp` (Termux Browser Pilot, real Firefox/Chromium on Xvfb) is installed — `wiki/TERMUX-BROWSER-PILOT.md`.

## 4b. The MCP face — added after the owner said "maybe mcp"

The owner's instinct was right, and it is the difference between a page a human browses and a library an
agent can cite. The lab already speaks MCP in four places (`device-control`, `kazang`, `social`,
`meta-business`), so the library was given the same face.

**`/root/library-base/library_mcp.py`** — newline-delimited JSON-RPC 2.0 on stdio,
`protocolVersion 2024-11-05`, framing copied exactly from `device_control_mcp.py` (a *nearly*
compatible server is worse than none).

| tool | what it does |
|---|---|
| `lib_search` {query, limit} | bm25 over the 84 080 chunks → path + title + highlighted snippet |
| `lib_read` {path, max_bytes} | read one allow-listed text file (default cap 400 000 B) |
| `lib_shelves` {} | the 16 shelves with file counts |

**Deliberately no write tool** — same rule as the HTTP face. All three route through
`server.safe_path()`, so the MCP surface inherits the same allow-list as the browser.

Registered in `opencode.jsonc` as `library` (copy of the `device-control` block shape):

```jsonc
"library": {
  "type": "local",
  "command": ["/root/bin/python3", "/root/library-base/library_mcp.py"],
  "enabled": true,
  "environment": { "PATH": "...", "HOME": "/root" }
}
```

Verified three ways:
1. **raw stdio** — `initialize` → `2024-11-05` / `library-base 1.0.0`; `tools/list` → the 3 names;
   `lib_search "mirror parity"` → 2 real hits; `lib_read /etc/passwd` → `REFUSED: path outside allow-list`.
2. **JSONC parses** after the edit (comments stripped, 16 MCP servers, `library` present and enabled).
   A timestamped backup was taken first — a broken `opencode.jsonc` would brick the running session.
3. **through this session's own tool path** (hot-loaded, no restart needed): `lib_shelves` returned
   *4078 files across 16 shelves* and `lib_search "github gitlab token expiry"` returned real bm25 hits
   citing `/root/leba-corpus/sessions/…` and `wiki/MIRROR-PARITY.md`.

That is the "easy to refer back to this session" half solved properly: I can now ground a claim in a
document by **searching it**, instead of asserting a path exists and hoping.

## 4c. DEFECT found by testing my own build: the index was 2 days stale

The MCP face worked immediately, which is exactly when a defect hides. Testing *whether it could find
the doc I had written an hour earlier* exposed a real one.

**Measured:**

| fact | value |
|---|---|
| `leba.db` mtime | **2026-11-29 22:57:50Z** — 1.8 days before this session |
| `max(id)` / count in `chunks` | 84080 / 84080 |
| chunks for `OPENCLAW-WORKS-BUT-SLOW-20261201.md` | **0** |
| chunks for `LIBRARY-BASE-AND-AI-SURFACE-BRIDGES.md` | **0** |
| newest path actually indexed | `/root/dev-lab-memory/archive/INBOX-2026-11.md` |
| lab-wiki paths indexed vs `.md` files on disk | 214 vs 197 (overlapping sets — archive too) |

**Why this is worse than "missing data":** a stale index answering *no hits* reads as **"this work does
not exist."** That is the failure mode the ABSENT≠0 rule exists to prevent, and I had just built a tool
that commits it.

**First fix attempt — REFUTED by test.** I made the fallback fire only when bm25 returned zero hits.
Searching `stopReason gateway prep stages` returned 4 hits — all from an **old session** that used the
same words — so the fallback never ran and today's doc stayed invisible. *"Falls back when empty" is the
wrong trigger; old text matching the same words is not emptiness.*

**Fix that holds:** when the index is stale, **always** append hits from authored docs modified after the
index was built, labelled `kind=recent-unindexed`. Scope is deliberately narrow — `/root/dev-lab-memory/wiki/*.md`
and `/root/dev-lab-memory/*.md` — so it never walks the thousands of generated session dumps and needs no
subprocess (signal-36 exposure is spawn *count*).

**Verified after the fix** (`openclaw slow gateway prep stages`, **358 ms**):

```
index: 2026-11-29T22:57Z | stale: true | recent appended: 6
  opencode-session  SysReadout-Launcher…            (bm25, old)
  recent-unindexed  MASTER_MAP.md
  recent-unindexed  LIBRARY-BASE-AND-AI-SURFACE-BRIDGES.md
  recent-unindexed  OPENCLAW-WORKS-BUT-SLOW-20261201.md
  recent-unindexed  INBOX.md · DEV-PAPERS.md · AUTO-FUNCTION-APP-AUDIT-20261130.md
```

Negative control still honest: a nonsense query returns **0 hits and no recent section** — the tool does
not manufacture a match. Path escapes `/etc/passwd` and `/root/.profile` still return
`403 path outside allow-list` after the change.

**Latent, not fixed:** a full refresh is available (`build_corpus.py` ends with
`INSERT INTO fts(fts) VALUES('rebuild')`) but was **not run** — 84 080 chunks is a long job and it would
race the running server. Until someone runs it, the recency section is the mitigation, not a cure.

## 4d. The ADB-free bridge: web pages and AI Select into the base

Two more pieces were needed before this actually answered the ask, because **the proot cannot read the
clipboard or the screen** and ADB was down the whole time.

### `clip.py` — browse the web, keep what is on the page
`/root/bin/clip-web <url>` or the **web** tab at `http://127.0.0.1:8794`.

Fetches a public page, reduces it to text, writes
`/root/artifacts/library/web/<utc>__<host>__<title>.md` with `url` / `final_url` / `fetched_at` /
`sha256` front-matter, and indexes it in `web.db` (FTS5). `lib_search` **prepends** saved clips, so a
page you read five minutes ago out-ranks an old session using the same words.

**SSRF guard — the part that is not optional.** This server sits on the phone's loopback next to four
MCP servers (`device-control` 8790, `kazang` 8791, `social` 8792, `meta-business` 8793). "Fetch this
URL" must never become "reach 127.0.0.1:8790". Verified refusals:

| target | verdict |
|---|---|
| `http://127.0.0.1:8790/` | REFUSED — non-public |
| `http://localhost:8791/` | REFUSED — resolves `::1` |
| `http://[::1]/` | REFUSED |
| `http://169.254.169.254/latest/meta-data/` | REFUSED — link-local (cloud metadata) |
| `http://10.0.0.1/`, `http://192.168.1.1/` | REFUSED — private |
| `file://`, `gopher://`, `ftp://` | REFUSED — scheme |
| `https://example.com/` | **ALLOWED → saved** 156 B, sha `0a080719…` |

Through the real HTTP route, a hostile URL returns **403** with the reason, and the clip becomes
searchable immediately (`web_clips: 1`).

### `clipboard_ingest.py` + `termux_data_collect.sh` — Samsung AI Select, without ADB
The reader `/root/device_data.sh` existed; **the collector did not**. That gap is what made the
"AI Select" bridge impossible. The chain, now complete:

```
AI Select (or any copy)  →  clipboard
  → ~/termux_data_collect.sh --watch     Termux side; termux-clipboard-get works there, not in proot
  → $HOME/.devlab_device_data.json       atomic (tmp + mv), clipboard newlines as '|'
  → /root/library-base/clipboard_ingest.py   proot side; dedupes by sha256
  → /root/artifacts/library/web/clipboard__*.md  → lib_search / web tab
```

**Why this works when ADB does not:** the proot cannot call `termux-api` (app-private IPC) and cannot
read `/data/media/0` (denied), but it *can* read the shared Termux home. So the capture happens in the
one place that has permission and is handed over as a file.

**That "cannot call termux-api" line was tested, not assumed.** `termux-clipboard-get` *is* visible
from the proot at `/data/data/com.termux/files/usr/bin/termux-clipboard-get` (478-byte `sh` script), and
the proot can even start it — but it dies immediately:

```
/data/data/com.termux/files/usr/bin/am: 30: exec: /system/bin/app_process: Operation not permitted
```

Same for `termux-battery-status`. So the binary being reachable proves nothing: the App Process bridge
is denied to an app uid, and the collector genuinely must live in Termux. (`/system/bin/sh` and
`/apex/com.android.runtime/bin/linker64` both exist — the denial is the exec gate, not a missing file.)

Verified: no snapshot → exits 1 with the exact command to run; a synthetic AI Select capture ingested
(238 chars); **re-run deduped** ("clipboard unchanged"). `rish` was tested as an alternative route and
**refutes it** — the wrapper goes through `adb`, so it inherits the same dead transport.

### Still true, and not fixable from here
- **Live screen**, screen-freeze and "live screen sharing" need `screencap`/`MediaProjection`. Neither
  is reachable without a transport or an app holding the projection grant. The freezeframe is a window
  inside Google's app (Velvet/`FloatyActivity`) — not an API.
- The clipboard bridge is **pull**, not push: it sees what you copied, not what is rendered.

## 5. Recommended next step
Restore the ADB link (one tap), then the base becomes two-way: browse in Chrome *and* have me read the
same screen. Until then the base works fine standalone — it needs no device at all, which is why it
was the right thing to build first.

## 6. Related
- `wiki/DIGIVAS-TEXT-LIBRARY.md` — the 4 078-file manifest and builder.
- `wiki/LEBA-CORPUS-AND-LOCAL-LLM.md` — the 84 080-chunk FTS5 corpus and `leba-ask`.
- `wiki/DEVICE-CONTROL-MCP.md`, `wiki/GEMINI-LIVE.md`, `wiki/REQUEST-ROUTER-MCP-INTEGRATION-RESEARCH.md`
- `wiki/GEMINI-OVERLAY-AND-OPENCLAW-RE.md` — the overlay RE behind §4.
- `wiki/ADB-LINK-VIA-SHELL.md` — the restore runbook.
