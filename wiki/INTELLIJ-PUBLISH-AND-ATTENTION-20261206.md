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

## Open

- The site's `index.html` still carries `article:published_time`-style dates and an X handle
  `@DIGIvasCoNNeCt`; nothing verifies that handle is the owner's live account.
- No analytics on the site, so "did it get attention" cannot be measured yet — a counter or a
  Pages request log would be the next honest step.
- `PROXY-JOURNAL` homepage points at `github.com/digivasserver-ai/PROXY-JOURNAL` (itself)
  rather than the site; left alone deliberately, it is a different audience.

## Tags

- **VERIFIED**: both pushes (API head + fetched tree), article HTTP 200 live (3rd retry),
  repo HTTP 200 unauthenticated, profile bullet in `origin/main`, homepage + topics read back,
  zero X credentials, publisher gates and queue state, XML/HTML parse, 0 broken internal links.
- **RECORDED**: the project's measurements as the README states them — I checked the text
  published, not each number re-measured today.
- **UNVERIFIED**: whether the X handle is live; whether any attention results.
