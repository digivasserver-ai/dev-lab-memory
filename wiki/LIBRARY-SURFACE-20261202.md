# The library surfaces, live (2026-12-02)

Owner token: *"wordlibray"* (RECORDED, ambiguous — read as "word library"). Rather than
ask a third time, all three surfaces the phrase could mean were probed read-only, plus a
start of the one that was down. Companion to `LIBRARY-BASE-CORE.md` (F-080/F-081),
`DIGIVAS-TEXT-LIBRARY.md`, `LEBA-CORPUS-AND-LOCAL-LLM.md`.

## VERIFIED

### 1. `/root/artifacts/library` — the archived text library

4,084 files on disk; `manifest.json` 1,240,791 bytes; `CATALOG.md`, the
`digivas-text-library-20261129_143534.tar.gz` tarball, `staging/`, `web/`. Matches
`DIGIVAS-TEXT-LIBRARY.md`'s 4,078-row manifest (the file count is higher because
`staging/` holds duplicates). Intact.

### 2. `/root/leba-corpus/leba.db` — the searchable corpus

`pragma page_count x page_size` = **196,177,920 bytes**. `chunks` = **84,080 rows**.
`dbstat` shows `chunks` 141.0 MB + `fts_data` 44.9 MB + `fts_docsize` 1.1 MB.

**RETRACTION 2026-12-02 21:10 UTC — this DEFECT was false and I wrote it.** I claimed
above that `LEBA-CORPUS-AND-LOCAL-LLM.md` records "5,570 chunks, 12.8 MB". It does not.
Re-read: the doc says *"Measured totals at 18:37Z: **74 593 chunks, 173 MB index**"* — a
timestamped measurement that grew to **84 080 chunks / 196 MB** by today, which is normal
ingest growth, and `MEMORY-CORE` F-081's 84 080 matches the live table exactly. Both docs
are correct and consistent. The "5,570 / 12.8 MB" figure appeared **only in my own
write-ups** — I did not read the doc before filing the defect. Same failure class as the
SM-T285 re-derivation: asserting a claim about a record without opening it.

### 3. The library base `127.0.0.1:8794` — was DOWN

`curl` returned **HTTP 000**; `/root/bin/library-base status` reported *not running*.
Because every `mcp.library` tool (`lib_search` / `lib_read` / `lib_shelves` / `lib_web` /
`lib_clip`) is served by this base, **all five were unavailable**. This also explains the
2026-12-01 GitHub audit's note that the library base was down when the external claims
were checked.

Per F-080 the base is **deliberately unsupervised and on-demand**, so starting it is the
designed behaviour, not an override. Started, then pid 14915, then **HTTP 200 on the
first retry**, verified serving rather than merely rc=0 (the F-039 rule: never test
liveness by a start command's exit code).

Real routes, from `/root/library-base/server.py` (not guessed):

```
/api/clip   /api/file   /api/find   /api/health   /api/search   /api/tree   /api/web
```

`/api/search?q=signal+36` returns genuine hits — e.g.
`/root/artifacts/library/web/20261201T192400__sqlite.org__sqlite-fts5-extension.md`,
with `snippet()` and `bm25()` ranking. `/api/find` is the web route (Bing first, per
F-083). `/api/tree` and `/api/file` are the browse surface.

`/api/shelves` returns `{"error": "no route"}` — that name was my guess, and the browser
UI calls the function `shelves()` while fetching `/api/tree`, so the route was never
named that. A probe error, not a base fault.

### What `/api/search` actually indexes — one correction to my own claim

I first wrote that "the library base's index **is** the LEBA DB", then doubted it because
the returned hit's path was an artifacts-library file. Both needed checking, and the
source is unambiguous. `server.py:31` sets `DB = "/root/leba-corpus/leba.db"`, and
`do_search` (server.py:265) opens it read-only and runs:

```sql
SELECT c.title, c.path, c.seq, c.kind,
       snippet(fts,0,'<b>','</b>','…',14) AS snip,
       bm25(fts) AS score
FROM fts JOIN chunks c ON c.id = fts.rowid
WHERE fts MATCH ? ORDER BY score LIMIT ?
```

So `/api/search` queries **only** the LEBA FTS5 DB. The library-looking path in a hit is
correct: the `chunks.path` column resolves into `/root/artifacts/library/...` for the
web-clip-derived chunks, which is what the comment at server.py:38 is about. Three
sources, then:

- **searchable:** the LEBA DB (84,080 chunks);
- **browseable, not searched:** the artifacts library, via `/api/tree` and `/api/file`;
- **a third source, not in the DB:** saved web clips, which `recent_fallback` appends when
  the index is stale (server.py:284-289).

**DEFECT (minor, header vs code):** `server.py`'s own docstring says
*"READ ONLY: no write route exists at all"*, but `/api/clip` exists and is the documented
single write route (F-081: `POST /api/clip` to `/root/artifacts/library/web/`). The
header is stale; the code is right.

## UNVERIFIED

- whether the base survives another idle period. It is unsupervised **by design**, and it
  was found down again today. If it drops between uses that is a design consequence, not
  a bug — but whether "down" is the normal idle state is unknown.
- whether `recent_fallback` can return paths absent from the DB (line 289 implies it can;
  not exercised).

## Evidence tags

- **VERIFIED** (2026-12-02): 4,084 files; manifest 1,240,791 B; leba.db 196,177,920 B;
  84,080 chunk rows; dbstat object sizes; HTTP 000 then start, then pid 14915, then HTTP
  200; the seven routes read from source; a real `/api/search` hit; `do_search` querying
  `/root/leba-corpus/leba.db` only.
- **RETRACTED (was false):** the LEBA "12.8 MB / 5,570 chunks" defect — the figure was mine, not the doc's. server.py's "no write
  route exists at all" beside `/api/clip`.
- **NOT CHECKED:** what `index_stamp()` considers stale; whether the `/sdcard/Download`
  files matter to the corpus.