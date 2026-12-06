# Publishing the IntelliJ piece and the attention funnel (2026-12-06)

Owner ask: *"i have a X account.. i need you to try get my projects some attention or anywhere
you can post a artical"*.

Outcome: **an article was published and the funnel around it was repaired. X was not posted
to, and the reason is recorded below with its evidence rather than summarised as "can't".**

## What was published

| Surface | Artifact | Commit / state |
|---|---|---|
| Article | [intellij-on-proot.html](https://digivasserver-ai.github.io/intellij-on-proot.html) | site repo `dc65022` |
| Site wiring | card first in `#writing`, sitemap entry, Atom entry, `<updated>` bumped | same commit |
| Repo | [digivasserver-ai/intellij-on-proot](https://github.com/digivasserver-ai/intellij-on-proot) | `c63e3df..f18ef58` → `main` |
| Profile | bullet added to *Android, Termux, proot — what I actually maintain* | `c490240..d94a86d` → `main` |

## The gap that made the article worth writing

`grep -ci intellij-on-proot README.md` on the **profile** returned **0** while `durable-sh`,
`mcp-audit-toolkit`, `PROXY-JOURNAL`, `signal-36` and the site were all linked. The account's
strongest verified Android piece was invisible from its own front page, and the repo had
`homepage=null` while `durable-sh` already pointed at its article. A published article with no
inbound link is a draft, so the fix was the funnel, not just the page.

Three funnel repairs, all verified by reading back:

1. `intellij-on-proot` `homepage` → `https://digivasserver-ai.github.io/intellij-on-proot.html`
2. site repo — it had **no description and no topics at all**, now: description +
   `aarch64, ai-agents, android, github-pages, proot, static-site, technical-writing, termux`
3. profile bullet, quoting only the project README's own verified numbers

## The article's claims, and where each comes from

Every fact is the project README's, verified 2026-12-05 on SM-S721B / Android 17 / SDK 37 —
nothing was inferred from a how-to:

- IntelliJ IDEA 2025.3 `IU-253.28294.334`, native `linuxARM64`, proot-distro openSUSE
  Tumbleweed aarch64, no root, no desktop.
- Failure: bundled **JBR 21** → `java.lang.InternalError: Unable to load native GTK libraries`,
  on a display where system OpenJDK 17 **and** 21 load GTK fine. Six hypotheses refuted
  (`gtk_init_check()->1`, `-Djdk.gtk.version=2`, same `:99` display, `libawt_xawt` exports,
  `LD_DEBUG=files`, `LD_PRELOAD`); `-Djdk.gtk.verbose=true` decided it.
- Cost stated: **JCEF stays disabled** on a system JDK — the embedded browser goes, the editor
  does not.
- Numbers: 4.1 GB installed + 1.4 GB tarball · welcome at 27–33 s · RSS 65 MB first paint,
  ~830 MB loaded · heap capped `-Xmx1024m`.
- Two transferable traps: **a socket file is not a server** (stale `/tmp/.X11-unix/X99` →
  `XToolkit` `ExceptionInInitializerError`) and **`pgrep -f` matches its own caller**.

## X: why nothing was posted

Not a policy refusal — there is no route. Checked, not assumed:

- `grep` for `TWITTER|X_API|X_BEARER|MASTODON|DEVTO|MEDIUM|HASHNODE|REDDIT|LINKEDIN` across
  `/root/.profile`, `opencode.jsonc` and `/root/.secrets/*` → **zero credentials exist**.
- `social_mcp.py` only **queues** (`social_post_twitter` → "pending owner approval").
- `/root/marketing/publisher.py` posts via the `tbp` browser and enforces four hard gates; two
  are not met: `pgrep tbp|chromium|Xvfb` → **nothing running**, and
  `/tmp/marketing_kazang.state` = **`expired`** (the fulfilment gate).
- The existing queue is 10+ items, all `pending_approval`/`draft`, dated **2026-11-20/21** —
  and they are **sales** copy (airtime/spaza/township), not developer content. Putting project
  posts into that queue would mix two different audiences.

So attention has to come from surfaces the lab owns — the site, the repos, the profile — until
either an X bearer token exists or someone logs an X session into the tbp browser.

## Mechanics worth keeping

- `gh api -X PUT .../topics` wants `{"names": [...]}`; `{"topics": [...]}` returns
  **422 "names wasn't supplied"**, and `-f 'topics[]=x'` silently applies nothing (it read
  back empty). Use `--input -` with JSON.
- GitHub Pages serves **404 for ~40 s** after the push: the article returned 404, 404, then
  200 on the third attempt 40 s apart. A 404 immediately after a verified push is a build
  delay, not a failed deployment — retry before diagnosing.
- `gh api commits/<branch>` plus `git show origin/<branch>:<path>` are independent of the
  push's own output; the contents API is not (30 s+ stale reads).

## The push that was blocked, and the defect it caught — DEFECT-67

The first `--push-only` after the wiki commit **refused to push**:

```
4:HEAD:wiki/CAMERA-RELAY-DIAGNOSIS-20261206.md:3
5:HEAD:wiki/CAMERA-RELAY-DIAGNOSIS-20261206.md:53
push-only blocked (secret scan of HEAD)
```

A **live camera WPA passphrase** was sitting in plaintext in two tracked files:
`wiki/CAMERA-RELAY-DIAGNOSIS-20261206.md` (2 occurrences) and `DEV-PAPERS.md` (1, in the
always-loaded index). Introduced by local commit `fcc95229` *from the 22:59 auto-scan*, i.e.
**after** the mirror tip `bc42a92e`.

> **CORRECTION (same day, found by widening the scan).** The paragraph above first ended
> "so the leak was **local only and never published**". **That was wrong**, and the way it was
> wrong is the lesson: the check covered only `bc42a92e..HEAD` — the range being rewritten — which
> is not the question "was this ever published".
>
> `git log --all -S'<value>'` found an **earlier third occurrence**: commit `71baa0d62`
> ("savepoint 20261206_151257", **15:18Z**) carried it in
> `wiki/SESSION-CAM-AND-TRANSPORT-20261206.md:23`. That commit **is an ancestor of the mirror tip**
> (`git merge-base --is-ancestor 71baa0d62 bc42a92e` → true) and was therefore **pushed to both
> mirrors**. It was stripped 12 minutes later by `ea5258ebe` ("pasted credentials stripped"), which
> cleans the *tree* but never the *history*: `git show 71baa0d62` still prints it.
>
> **Consequence: the value is not recoverable-from-nothing — it is recoverable from the private
> mirror history.** Both repos are `private` (VERIFIED via API), so the audience is whoever has
> repo access, not the public. Hard rules forbid force-pushing a shared branch or rewriting
> published history, so the correct remediation is **rotation, not another rewrite.** That is now
> mandatory rather than "cheap insurance".

Because the *later* occurrences were genuinely unpublished, they could be removed rather than
merely noted:

1. Redacted both files atomically (`tmp` + `os.replace`, mode preserved) to
   `<REDACTED-WPA-PASSPHRASE>`.
2. Rewrote the 5 unpublished commits with `git filter-branch --tree-filter` over
   `bc42a92e..HEAD`, so the value never enters a pushed object.
3. Deleted `refs/original`, expired the reflog, `git gc --prune=now`.
4. Proved absence, not assumed it: iterating **every commit in the range** and grepping each
   tree returned **0** hits, and the tip tree is clean.

Two mechanics that cost time:

- `filter-branch` refuses a dirty tree, and this repo is *never* clean — the AI memory layer
  appends to `ai_state_v2.json`, `audit.jsonl`, `observations.jsonl`, `ai_reasoning.jsonl`
  continuously. They had to be committed first (which is what the loop does anyway).
- My first wrapper printed `filter rc=0` while the filter had **failed**, because it piped to
  `tail` — the exit status was tail's. `set -o pipefail` + `${PIPESTATUS[0]}` fixed it. This
  is the same "tail swallows the exit code" class already recorded in PLAYBOOK.

Note for the record: exposure in every **current tree** is now zero, but exposure in the **private
mirror history** is not — so **rotating the passphrase is required, not optional**, and it is an
owner action. It is also the WLAN the camera joins, so the same passphrase may cover more than the
camera; that is the owner's call to scope. Until it is rotated, treat the value as known to anyone
with access to either private mirror.

## Share cards: built, then deliberately NOT published

The site had **`og:image` on no page at all**, which means every share of any article on X,
WhatsApp, Slack or Discord renders an image-less link — a real cost for an "get attention"
ask. `robots.txt` is fine (`Allow: /`, sitemap listed) and no page sets a blocking `robots`
meta, so indexability was never the problem; the share card was.

Two 1200×630 cards were rendered **deterministically** from the site's own palette with
ImageMagick (not an image model): `#1e1e2e` background, `#ff79c6` accent bar, Noto Sans, the
kicker / title / domain / wordmark. They were wired in, then **reverted**, because:

```
EVIDENCE GATE FAILED - not committing (2 finding(s)):
  evidence-extension assets/og-default.png  (binary/evidence artifact)
  evidence-extension assets/og-intellij.png (binary/evidence artifact)
```

`check_evidence.sh` blocks images **by extension** (`.png|jpe?g|gif|bmp|webp|ico|…`) and
binaries by magic — so **no raster asset can enter a gated repo at all**, and it cannot tell a
designed card from a screenshot. The hard rule is that this gate is never bypassed, so the
correct action was not to route around it. A broken `og:image` (meta present, file 404) is
worse than none, so the meta was reverted and the tree returned **byte-identical** to the
published commit.

The cards are preserved outside git with hashes, ready to upload by hand:

```
/root/artifacts/site-cards/og-intellij.png  8ebfad12adc0e97a246d591ada0cb1dc8ef0dd6a3bc3a01b35756b3c36195066  69 848 B
/root/artifacts/site-cards/og-default.png   cc759ec95c5a7506eab248a7633e645a8c1962a30c50185bd2d7163086d471d6  76 812 B
```

**Owner decision needed**, one of three:
1. keep share cards off the site (status quo — nothing broken, no cards);
2. allow a narrow, explicit asset allowance for the site repo (e.g. `assets/*.png` declared
   in the gate as designed assets, not captures);
3. publish the cards by hand where no gate applies (X's own uploader when posting).

## Also fixed: a feed date in the future

The first push stamped the new entry `2026-12-06T23:30:00Z` — a time that had not happened
(commit time `23:00:19Z`). A feed date is a claim and it should not be in the future. Corrected
to `23:00:19Z` in `4b02d3c` and verified live: every `<published>`/`<updated>` in the served
feed is now in the past.

## Open

- **Share cards** — the decision above is the blocker, not the work.
- The site's `index.html` carries an X handle `@DIGIvasCoNNeCt`; nothing verifies that handle
  is the owner's live account.
- No analytics on the site, so "did it get attention" cannot be measured yet — a counter or a
  Pages request log would be the next honest step.
- `PROXY-JOURNAL` homepage points at `github.com/digivasserver-ai/PROXY-JOURNAL` (itself)
  rather than the site; left alone deliberately, it is a different audience.
- No JSON-LD structured data on any page (`application/ld+json` count = 0) — optional, and
  only worth adding once the share-card question is settled.

## Tags

- **VERIFIED**: both pushes (API head + fetched tree), article HTTP 200 live (3rd retry),
  repo HTTP 200 unauthenticated, profile bullet in `origin/main`, homepage + topics read back,
  zero X credentials, publisher gates and queue state, XML/HTML parse, 0 broken internal links,
  the secret absent from **every** commit in the rewritten range (grep per commit, 0 hits — but
  that is the range only, **not** the repo: see the CORRECTION above, it survives in `71baa0d62` in
  the private mirror history),
  live feed parses with 4 entries and no future dates, `robots.txt` allows crawling, and the
  gate refusing the PNGs (rc=1, 2 findings).
- **RECORDED**: the project's measurements as the README states them — I checked the text
  published, not each number re-measured today. Also recorded: the feed's old `23:30:00Z`
  was served live for ~2 minutes after the fix was pushed (Pages rebuild), then corrected.
- **UNVERIFIED**: whether the X handle is live; whether any attention results; whether
  swapping the camera passphrase matters operationally (camera is offline).
- **DELIBERATELY NOT PUBLISHED**: the two share-card PNGs (gate), and the X posts (no
  credential and no route — evidence above).
