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
