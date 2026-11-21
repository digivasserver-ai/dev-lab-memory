# SOCIAL-LISTENING — phone-assisted collection from Facebook, X and TikTok

Owner doc for `/root/social_listen/`. Collects public posts for keyword/brand
monitoring, competitor analysis, content research, lead-gen and
"what's trending in Johannesburg/Gauteng", then relays a daily digest to the
**sales** session.

## Pipeline

```
targets.json ─► loop.sh ─► collector.py ─┬─ tiktok_web.py   (lab Chromium via tbp)
                                         ├─ x_app.py        (X app over ADB)
                                         └─ fb_app.py       (FB app over ADB)
       └─► store.py (SQLite + raw JSONL) ─► analyze.py ─► reports/digest-*.md ─► inhouse-send ─► sales
```

Everything lives under `/root/artifacts/social-listening/` (db, raw runs,
reports, `state.json` hourly counters). **Nothing here enters
`dev-lab-memory`** — the evidence gate stays clean by design.

## Config — `/root/social_listen/targets.json`

| key | meaning |
|---|---|
| `window.start/end` | daylight window for web scraping (TikTok). Default 06:00–22:00 SAST |
| `app_window.start/end` | window for the **phone apps** (X, FB). Default 22:30–05:30 — overnight so the collectors do not fight the owner for the phone |
| `caps.<p>_per_hour` | hard hourly cap per platform (`x`, `tiktok`, `facebook`) |
| `caps.jitter_min_s/max_s` | pause between actions |
| `x.queries`, `tiktok.queries/hashtags` | search terms |
| `facebook.auto_discover` | read the account's own group list from the app |
| `retention_days` | posts/`raw` JSONL older than this are purged each run |
| `window.digest_at` | daily relay time (SAST) |

Config is human-edited; the collector never writes it.

## Run it

```
collector.py run [--platform all|tiktok|x|fb] [--dry] [--force-window]
collector.py health          # start/verify Chromium
collector.py stop-browser
analyze.py [--hours 24] [--relay]
webhook:  POST /trigger/script/listen      (no args = all platforms, window bypassed)
```

`--dry` prints normalized records and writes nothing. `--force-window` ignores
the windows (manual only).

## Stop conditions (self-stopping, no retry storm)

The collector aborts a platform and records a `detection_wall` event when the
URL or page text matches a login wall, `/checkpoint`, `/consent`,
`captcha`/"unusual activity"/"verify your identity"/authwall. Hourly caps and
the 4–9 s jitter are the primary mitigation; read-only browsing only.

On a wall: re-log-in manually in the relevant place, then
`collector.py run --platform <p> --force-window --dry` to confirm clean before
re-enabling the loop. A ban on a brand account is accepted risk (owner
decision 2026-11-21); a dedicated listening account is the documented
follow-up.

## Reading the digest

`/root/artifacts/social-listening/reports/digest-YYYYMMDD.md`:
- **Trending by velocity** — term count in window vs the previous equal window.
- **Hashtags** — top tags in window.
- **Facebook groups** — group posts seen and most-active authors.
- **Prospects** — handles with ≥2 posts/7d, scored on volume + engagement
  (public handle/profile URL only; no phone/email harvesting — POPIA).
  Phone numbers and e-mail addresses in captured post text are replaced with
  `[phone redacted]` / `[email redacted]` by `store.redact()` before the DB or
  raw JSONL is written.
- **Health** — walls/errors in the last 24 h. Phone-app collectors raise
  `WallError` (clickable login/checkpoint label) and the run is recorded as a
  `detection_wall`, so a session expiry cannot silently scrape an empty feed.

Relay text (≤1500 chars) goes to the **ACTIVE sales** session resolved from
`/root/inhouse/sessions.json`; the loop refuses to relay twice per day
(`.digest_sent`).

## Supervision

`loop_watchdog.sh` entry: `social listening|/root/social_listen/loop.sh|...|social_listen|300`.
Loop cadence 600 s: collect → refresh digest → relay once after `digest_at`.

## Verified against real dumps

VERIFIED 2026-11-21: `x_app.parse_tweets()` and `fb_app.parse_posts()` were run
offline against the phone dumps `/tmp/probes/x_search.xml` and
`/tmp/probes/fb_groups.xml` — X yields handle/text/time/likes/replies/reposts/
impressions; FB yields author from the combined marker
`"Name•39m•Shared with: Public group"`, body text, comments; ads (`Ad•…`) and
the ad header name are excluded. Numeric parsing handles SA decimal commas
(`6,3K` = 6300, `1,234` = 1234). Metric counts sit two nodes after their label
node (`Like`, spacer, `360`), which the parser accounts for.

## Known defects / gotchas

- **FIXED (2026-11-21 17:35Z) — every `tbp` call fell back to firefox.** The
  CLI attaches the same parent parser to every subparser, so a flag placed
  *before* the subcommand (`tbp --browser chromium eval ...`) is overwritten by
  the subparser default (`auto` → firefox). Callers now put the flag *after*
  the subcommand (`tbp eval --browser chromium ...`); `collector.py`,
  `marketing/publisher.py`, `marketing/metrics.py` and `social_mcp.py` were
  fixed. The old symptom was a spray of `src.daemon start --browser firefox`
  processes colliding with the Chromium session lock, leaving the collector
  restarting the browser forever (0 posts, empty digest).
- **Browser recovery is lock-aware.** `collector.ensure_browser()` pings the
  daemon over `~/.tbp/daemon.sock` directly (no CLI auto-start), treats
  `/root/.tbp_browser.lock` as authoritative, kills the daemon's session,
  clears sock/pid/lock, then starts `python -m src.daemon run --browser
  chromium`. Restarts are serialised by `/root/artifacts/admin/tbp-browser.lock`,
  so the loop, a webhook run and a manual `collector.py health` cannot kill
  each other's daemon.
- **VERIFIED 2026-11-21 — TikTok search works logged out; `/tag/` pages do
  not.** A dry run collected 35 cards: `spaza` 12, `amapiano` 12, `joburg` 11.
  `/tag/<name>` answered with `networkErrorText [5101] [500]` (0 cards), so a
  tag now falls back to `search?q=#tag`; an empty search is reloaded once (a
  cold browser can miss the first render). `_wait_results` waits 45 s.
- **X/FB app collectors are parser-verified offline only** (see "Verified
  against real dumps"); the first live run happens after 22:30 SAST when the
  app window opens. A wall there means re-login in the app, then confirm with
  `collector.py run --platform x --force-window --dry`.
- **VERIFIED 2026-11-21 — X session probe in `marketing/publisher.py`
  false-positives**: search redirects to `/i/jf/onboarding/web?...mode=login`,
  which the old check missed. Collector detection covers the URL; the
  publisher's `LOGIN["x"]` expression is still loose (do not trust a bare
  `verify` result for X).
- **RECORDED — accessibility scraping has no post IDs.** App-scraped posts get
  synthetic IDs (`x-<sha1>`, `fb-<sha1>` of author+text), so dedupe is
  best-effort; edited text can duplicate.
- The shared `fcntl` lock `/root/artifacts/admin/tbp.lock` is taken by
  `collector.TbpLock`, `publisher.tbp()` and therefore serialises publishing
  against collection on the single Chromium tab.
