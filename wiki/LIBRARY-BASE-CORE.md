# LIBRARY BASE — the core contract (opencode-native)

**Built and verified 2026-12-01.** This is the base the owner asked for: one place to gather the
library, browse the web, and refer back to *what was on a page* from inside an OpenCode session.

It is deliberately boring: stdlib only, loopback only, read-only except one bounded write route, no
subprocess spawns, no supervision (on-demand, like `screen_buffer.sh`).

---

## 1. Surfaces

| surface | address / path | what it is |
|---|---|---|
| HTTP | `http://127.0.0.1:8794` | tabs: **search · shelves · web · catalog** — open it in the phone's Chrome |
| control | `/root/bin/library-base start\|stop\|status\|restart` | one command, pidfile, no daemon |
| CLI clip | `/root/bin/clip-web <url> [<url>…]` | fetch + keep a page from a shell |
| MCP | `mcp.library` in `opencode.jsonc` | hot-loaded, no restart needed |
| MCP tools | `lib_search` · `lib_read` · `lib_shelves` · `lib_web` · `lib_clip` | this is how a session cites the base |

### Why loopback and not a LAN port
The proot shares the **phone's** loopback, so Chrome on the phone reaches `127.0.0.1:8794` directly.
Binding `0.0.0.0` would expose the library to the wifi and buy nothing.

## 2. What it searches

| source | where | count | how |
|---|---|---|---|
| gathered library | `/root/artifacts/library/` (16 shelves) | **4 078 files** | `manifest.json` + `CATALOG.md` |
| FTS corpus | `/root/leba-corpus/leba.db` | **84 080 chunks** | SQLite FTS5 `bm25()` |
| authored docs not yet indexed | `wiki/*.md` + dev-lab-memory root `.md` | live | `recent_fallback()` |
| saved web pages | `/root/artifacts/library/web/*.md` | grows | `web.db` FTS5 |

`lib_search` **prepends** saved web clips, then merged corpus + recency hits. That ordering is the
point: a page read five minutes ago must out-rank an old session that merely uses the same words.

## 3. The three traps this design exists to avoid

**(a) A stale index answering "0 hits" reads as "this work does not exist."** `leba.db` was built
2026-11-29 and is stale by design between rebuilds. A "fallback only when bm25 returns zero" trigger was
**tested and REFUTED** — old sessions reuse the same words, so bm25 stays non-empty and masks today's
docs. Recency hits are therefore **always** appended when the index is stale, labelled
`kind=recent-unindexed`. The `/api/health` note says so in words.

**(b) `web_db` vs `web.db`.** The health key is the JSON field `web_db`; the file is `web.db`.

**(c) A search box that answers "no results" when the engine is actually blocked.** Measured
2026-12-01: DuckDuckGo served real hits, then started returning **HTTP 202 + a captcha page** minutes
later; Mojeek = captcha; Ecosia = 403; Brave = 429; `searx.be` = nothing parseable; Wikipedia API = 429.
The lab's own `websearch` tool returns **HTTP 402 (no credits)**. So `/api/find` uses **Bing** first and
reports a blocked engine *as blocked*, never as an empty result set. Bing **pads** nonsense queries with
"related" hits and its empty-state marker is unreliable across A/B pages — therefore a result count is
never evidence that something exists.

**(d) `nohup` is not enough to keep a server up here — DEFECT, found and fixed 2026-12-01.**
The first two launches used `nohup python3 server.py &`. Both died **silently** — no traceback, no
shutdown line, log ending mid-life at `clipboard ingested -> …`. Cause is not signal 36 (`trap '' 36` is
inherited across `fork`+`exec`, so the interpreter was already immune): it is that a **shell tool call
kills its whole process group on exit**, and `nohup` only guards `SIGHUP`.

Fix, verified: launch under **`setsid`** and let the server write its own pidfile.

```
server pgrp=14894 session=14894   PPid=1
this shell pgrp=14856 session=29943
```

A different session means no ancestor's group-kill can reach it. The pidfile moved from `echo $!`
in the wrapper (which records `setsid`/`nohup`, not necessarily the interpreter) to
`os.getpid()` written by `server.py` itself. **A stale pidfile is the same failure class as a stale
index: it makes `status` lie.**

## 4. The single write route

`POST /api/clip {"url": …}` → `clip.clip()` → `/root/artifacts/library/web/<utc>__<host>__<title>.md`
with `url` / `final_url` / `fetched_at` / `sha256` front-matter, indexed into `web.db`.

**It can write nowhere else.** Everything else is `GET`, and `/api/file` resolves only inside an explicit
allow-list (`library/staging`, `dev-lab-memory`, `leba-corpus`, `library/web`). Verified refusals after
widening the list: `/etc/passwd`, `/root/.profile`, `manifest.json` → **403 path outside allow-list**.

### The SSRF guard is not optional
This server sits on the phone's loopback next to four MCP servers — `device-control` 8790, `kazang` 8791,
`social` 8792, `meta-business` 8793. "Fetch this URL" must never become "reach 127.0.0.1:8790".

| target | verdict |
|---|---|
| `http://127.0.0.1:8790/` | **REFUSED** → HTTP 403 |
| `http://localhost:8791/`, `http://[::1]/` | REFUSED |
| `http://169.254.169.254/latest/meta-data/` | REFUSED (link-local / cloud metadata) |
| `http://10.0.0.1/`, `http://192.168.1.1/` | REFUSED (private) |
| `file://`, `gopher://`, `ftp://` | REFUSED (scheme) |
| `https://example.com/` | allowed → saved, sha `0a080719…` |

`search_web()` runs every candidate result through the same `check_url()` before offering it, so a
search hit can never hand back a loopback target for `/api/clip` to trip over.

## 5. Samsung AI Select → the base, without ADB

```
AI Select (or any app's copy / share)
  → clipboard
  → ~/termux_data_collect.sh --watch        Termux side (termux-clipboard-get works there)
  → $HOME/.devlab_device_data.json          atomic write (tmp + mv), newlines escaped as '|'
  → server's _clipboard_watch() thread      5 s os.stat only; reads nothing unless mtime/size moved
  → /root/artifacts/library/web/clipboard__*.md
  → lib_search / the web tab
```

Verified 2026-12-01: a simulated AI Select capture produced `clipboard__…md` and became the **top
`lib_search` hit**, ahead of three old session chunks; re-touching the snapshot with identical text
added **no** file (sha256 dedupe).

**Why the collector cannot run in the proot** — tested, not assumed:
`termux-clipboard-get` *is* visible at `/data/data/com.termux/files/usr/bin/termux-clipboard-get`
(478-byte `sh` script) and the proot can start it, but it dies immediately:

```
/data/data/com.termux/files/usr/bin/am: 30: exec: /system/bin/app_process: Operation not permitted
```

Same for `termux-battery-status`. The binary being reachable proves nothing; the App Process bridge is
denied to an app uid.

## 6. What this cannot do — stated plainly

| asked for | verdict |
|---|---|
| "what's on this web page" | **SOLVED** — `/api/clip` or `lib_clip`, then `lib_search` |
| browse the web from the base | **SOLVED** — `/api/find` (Bing) → keep whichever result matters |
| Samsung AI Select text into the base | **SOLVED, one Termux command to start the collector** |
| live screen / live screen-share *into* Google's or Samsung's app | **NOT POSSIBLE here** — needs a `MediaProjection` grant or a transport; the proot has neither |
| screen-freeze inside Gemini's overlay | **NOT POSSIBLE** — that is a window `FloatyActivity` / Velvet owns, not an API |
| injecting UI into another app's window | **NOT POSSIBLE** — no root, and another app's window is not ours to draw in |

The Gemini hold-home overlay was resolved by RE: it is Robin's `FloatyActivity` in Velvet
(`com.google.android.googlequicksearchbox`, uid 10285, privapp, owns the ASSISTANT role), not the
5 MB `com.google.android.apps.bard` stub. See `wiki/GEMINI-OVERLAY-AND-OPENCLAW-RE.md`.

## 7. Verify it in one pass

```sh
/root/bin/library-base status
curl -sS http://127.0.0.1:8794/api/health
curl -sS 'http://127.0.0.1:8794/api/find?q=sqlite+fts5&n=3'
curl -sS 'http://127.0.0.1:8794/api/search?q=<term>&n=5'
curl -sS -o /dev/null -w '%{http_code}\n' -X POST \
  -H 'Content-Type: application/json' -d '{"url":"http://127.0.0.1:8790/"}' \
  http://127.0.0.1:8794/api/clip        # must print 403
```

## 8. Completeness verdict (VERIFIED 2026-12-02)

The forkcheck self-check had an **open decision request** ("is the library-base build complete as
recorded, or is a named piece still missing?") escalated at `2026-12-01T21:26Z` and never answered.
Closed on `2026-12-02` as **option (a): complete as recorded**, on these probes:

| claim | probe | result |
|---|---|---|
| control script exists | `stat /root/bin/library-base` | PRESENT, 2 089 B |
| clip CLI exists | `stat /root/bin/clip-web` | PRESENT, 247 B |
| doc exists | `stat wiki/LIBRARY-BASE-CORE.md` | PRESENT, 8 563 B |
| MCP registered + enabled | `grep -A6 '"library"' opencode.jsonc` | `type: local`, `library_mcp.py`, `enabled: true` (line 552) |
| shelves intact | `lib_shelves` (MCP, live) | **4 078 files across 16 shelves** — matches the recorded count exactly |
| search works | `lib_search` (MCP, live) | ranked FTS5 hits returned with snippets |
| write route populated | `ls /root/artifacts/library/web/` | 2 clips (example.com, sqlite.org FTS5) |

Two facts worth keeping:

1. **The MCP face works while the HTTP server is stopped.** `/root/bin/library-base status` says
   `not running` and `curl http://127.0.0.1:8794/` returns rc=7 (connection refused — a real
   not-listening, not an empty probe), yet `lib_shelves`/`lib_search` answered live because the
   stdio server reads the FTS5 index directly. So "server down" is **not** "library unavailable" —
   and the server is unsupervised *by design* (F-080), so `not running` is the normal resting state.
2. **The argument is `query`, not `q`.** `lib_search({"q": ...})` fails with
   `Invalid arguments ... query: Missing key`. Use `lib_search({"query": "...", "limit": 3})`.

Closed with `forkcheck.py resolve "<evidence>"` (the designed path, not a hand-edit of
`inbox.jsonl`); state returned to `topic=fork-check, passes=0, escalated=False`.

## 9. Index freshness — measured 2026-12-02 (the real limit)

The base has **two** indexes, and only one of them is refreshed by anything:

| index | file | size | rows | last written |
|---|---|---|---|---|
| corpus (FTS5) | `/root/leba-corpus/leba.db` | 196 177 920 B | **84 080 chunks** in `fts` | **2026-11-29T22:57Z** |
| saved web clips | `/root/library-base/web.db` | 241 664 B | 2 pages | 2026-12-01T19:24Z |

`lib_shelves` walks the filesystem live (always current: 4 078 files / 16 shelves).
`lib_search` queries `leba.db`, so **anything written after 2026-11-29T22:57Z is not in the
index**. At the time of measuring, **18 files under `wiki/` were newer than the index**,
including both documents written that morning.

`lib_search` does say so — every result opens with
`NOTE: index built 2026-11-29T22:57Z (2.6 days old) — files written since then are readable but
NOT in the index; recent-file fallback is active` — and a recent-file fallback exists. But the
fallback is not indexing: a query for `6.1.162-android14-11 kernel` returned a **session
transcript** that happened to contain the string, and did **not** return the wiki page written
that same morning whose title is that string.

**Practical rule:** for anything from the last few days, `lib_search` alone is not sufficient —
also `rg` the wiki directly. Nothing rebuilds the corpus index on a schedule; the only builder is
`/root/leba-corpus/build_corpus.py`, run by hand. A scheduled re-index is the named missing piece.

## 10. Related
- `wiki/LIBRARY-BASE-AND-AI-SURFACE-BRIDGES.md` — the build log, §4b MCP face, §4c stale-index DEFECT
- `wiki/DIGIVAS-TEXT-LIBRARY.md` — how the 4 078-file library was gathered and hashed
- `wiki/GEMINI-OVERLAY-AND-OPENCLAW-RE.md` — why the Gemini/Samsung AI surfaces are not integrable
- `MEMORY-CORE.md` F-080..F-085 — the always-loaded summary of this document
