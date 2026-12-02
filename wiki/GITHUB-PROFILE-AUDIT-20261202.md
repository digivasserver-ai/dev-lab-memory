# GitHub personal index audit (2026-12-02)

**Target:** the profile README at `digivasserver-ai/digivasserver-ai` (the index
that renders at `github.com/digivasserver-ai`), plus the personal site
`digivasserver-ai.github.io`. Read-only check — **nothing was edited or pushed**.

Account: `digivasserver-ai` ("Digivas (Digivasconnect PTY)"), 32 public repos,
created 2026-05-22.

---

## What is right — and it is most of it

The page's central claim is *"Evidence over claims. Every line in my docs is
tagged VERIFIED, RECORDED, or DEFECT."* That discipline is actually practised on
the hardest-to-fake statements. Four upstream PR claims, all exactly correct:

| README says | live state (gh api) | verdict |
|---|---|---|
| memanto — "merged upstream change protecting browser-cookie memory…" | `moorcheh-ai/memanto#1911` → **closed, merged=true** | **CORRECT** |
| microG — "The upstream PR closed unmerged; an on-device Play Integrity verdict was **not** verified" | `microg/GmsCore#3750` → **closed, merged=false** | **CORRECT, and the negative is stated honestly** |
| UpgradeAll — "The build-guide PR is open" | `DUpdateSystem/UpgradeAll#529` → **open** | **CORRECT** |
| suse-mcp — "Open, not merged" | 3 PRs by author → **#1, #2, #3 all open** | **CORRECT** |

Every repo linked from "Start here" and the AI/Kotlin sections resolves:

| repo | license | last push |
|---|---|---|
| PROXY-JOURNAL | MIT | 2026-09-04 |
| durable-sh | MIT | 2026-11-23 |
| mcp-audit-toolkit | MIT | 2026-10-25 |
| puter-lab | MIT | 2026-10-03 |
| demo-emulator | MIT | 2026-10-03 |

The `MIT/Apache-2.0` claim holds across all five spot-checked repos.

The `Android 16` error below is the **only** factual inaccuracy found.

---

## Defect 1 — "Android 16" is wrong (public, 4 places)

> "My daily test environment is **Android 16** with an aarch64 openSUSE
> Tumbleweed proot terminal, ADB and Shizuku."

Live device:

```
$ adb_main.sh shell 'getprop ro.build.version.release; getprop ro.build.version.sdk; getprop ro.product.device'
17
37
r12s
```

The device is **Android 17 / SDK 37** (VERIFIED; also re-verified 2026-11-30 in
`wiki/DEVICE-STATE-VERIFY-20261130.md`). The error has propagated to four public
surfaces:

| surface | occurrences of "Android 16" |
|---|---|
| profile `README.md` | 1 |
| `index.html` | 1 |
| `arm64.html` | 1 |
| `signal-36.html` | 1 |

Severity: low but not zero. It is the single sentence a reader uses to judge
whether the author is current, and it is off by a major version. On a page whose
whole thesis is evidence discipline, a stale platform version is the cheapest
possible own-goal.

## Defect 2 — "being prepared for a public release" is not the current state

> "…the code lives in my lab and is being **prepared for a public release**."

The release gate (MEMORY-CORE F-037) is: publish only when `corrections.jsonl`
has real entries. Live check:

```
/root/corrections.jsonl            : absent
/root/ai_memory_v3/corrections.jsonl : absent
/root/ai_memory_layer/corrections.jsonl : absent
```

`ai_memory_layer_v2.py:33` defines `CORRECTIONS_FILE` under the memory repo; no
such file exists anywhere. **Zero corrections recorded, so the gate has never
been met** — the code is parked, not in preparation.

This is the one claim a reader could later fairly call misleading, because it
describes motion that is not happening. Honest alternatives that are also
stronger: *"the code is held back until the evaluation produces real corrections
— here is the gate"*, or simply *"write-up published, code on request"*.

## Observation 3 — the index is 23 days stale

Profile README last pushed **2026-11-09**; today is 2026-12-02. Meanwhile the
lab has produced `MIRROR-PARITY.md`, `MEMORY-SNOOP-CLAIM-AUDIT-20261202.md`,
`DECIPHERING-PACKED-SETTINGS.md` and the `settings_decipher` tool. Not an error
— a drift worth one refresh.

## Observation 4 — "Prototyping" section reads defensively, correctly

The checkout / NFC / wallet simulators are explicitly framed as *"test harnesses
only, they never touch a live gateway or bypass any authorization."* That framing
is the right one and matches the lab record (`wiki/NFC-APPROVAL-FLOW-BOUNDARIES.md`
documents four refusals). No change recommended.

---

## Suggested minimal fix (NOT applied)

Three one-word edits, one PR:

1. `README.md`: `Android 16` → `Android 17`
2. `index.html`, `arm64.html`, `signal-36.html`: same substitution
3. `README.md`: replace "being prepared for a public release" with the gate
   sentence above

Then push the profile repo and the site repo, and let Pages rebuild.

---

## Evidence tags

- **VERIFIED** (2026-12-02): device `17` / SDK `37` / `r12s`; 4 PR states via
  `gh api`; 5 repo existence + license via `gh api`; `corrections.jsonl` absent
  in all three candidate paths; "Android 16" count on 4 live URLs; site returns
  HTTP 200 / 9158 bytes.
- **RECORDED**: account metadata (32 repos, created 2026-05-22) from `gh api user`.
- **NOT CHECKED**: the other 27 repos' licenses (only the 5 linked ones were
  spot-checked); the `SECURITY.md` claim across repos; the `R360.00` checkout
  figure; `PROXY-JOURNAL`'s functional claims.
- **INCONCLUSIVE**: nothing material — this audit is closed except the fixes.

---

## 5. Site index page (`digivasserver-ai.github.io/index.html`) — full read

Earlier in this audit only string counts were taken on the site. This is the
proper read of the live page (HTTP 200, 9158 bytes) and every outbound link.

### Defect A — the flagship card links to a repo that does not exist (404)

The **first** "Current work" entry is *Digivas Connect*, linking to
`https://github.com/digivasserver-ai/digivas-connect`.

```
gh api repos/digivasserver-ai/digivas-connect  → 404 Not Found
gh repo list --limit 60                          → not present among the 32 repos
curl -o /dev/null -w %{http_code} <that URL>     → 404
```

Why: the local checkout at `/root/digivas-connect` is a **cloudstream fork whose
only remote is upstream** —

```
origin  https://github.com/recloudstream/cloudstream (fetch/push)
remotes pointing at digivasserver-ai: 0
```

— and the entire rebrand is **uncommitted working-tree changes**:

```
60 files changed, 200 insertions(+), 487 deletions(-)
1 commit total (4846fba, the upstream HEAD)
```

So the work is real but unpublished: no repo, no commit, no push. The top item
on the personal index leads to a dead page.

**Fix:** create the repo, commit the rebrand (60 files), push, then the existing
link starts working. Nothing on the site needs to change.

### Defect B — `compileSdk 36` is not what the repo says

| source | value |
|---|---|
| site index.html | `compileSdk 36` |
| `gradle/libs.versions.toml:68` | `compileSdk = "37"` |
| `app/build.gradle.kts:103` | `libs.versions.compileSdk.get().toInt()` → 37 |

Memory's digivas-connect reference records "compileSdk lowered 37→36 to the lab
SDK". The live catalog says 37, so either the lowering was reverted or the site
was written from the plan rather than the tree. **As it stands the site's 36 is
unsupported.**

### Defect C — "Android 16" in the About section (same as README Defect 1)

> "My daily test environment is **Android 16** on an aarch64 openSUSE Tumbleweed
> proot terminal with ADB and Shizuku"

Device: `ro.build.version.release` = **17**, SDK **37**. Confirmed in §Defect 1.

### Defect D — "pinned to 1.536 GHz" is wrong today (1.440 GHz)

> "all three Samsung clusters pinned to **1.536 GHz** vs kernel-advertised
> 1.96 / 2.59 / 2.90 GHz"

Live device:

| cluster | cpuinfo_max | scaling_max |
|---|---|---|
| cpu0 | 1959000 (1.96) | **1440000 (1.44)** |
| cpu4 | 2592000 (2.59) | **1440000 (1.44)** |
| cpu7 | 2900000 (2.90) | **1440000 (1.44)** |

- The **advertised maxima are correct** (1.96 / 2.59 / 2.90 ✓).
- The **pin figure is wrong**: live is 1.440, not 1.536.
- MEMORY-CORE F-054 / `SM-S721B-TUNING` says 1.44 — **memory is right, the site
  is stale.**

**Downstream consequence:** the queued draft
`/root/gh_contribute/drafts/proot-distro-567.md:15-17` also carries
`scaling_max=1536000`. That draft is *honest* — line 20 says "When I first
measured this device the figure was 1.44 GHz, so the ceiling moves: it is a
vendor performance policy, not a fixed clock." So it is not a false statement,
but **the numbers must be re-measured before posting**, and its percentages
(78% / 59% / 53%) are only correct for 1536 — at today's 1440 they are
73.5% / 55.6% / 49.7%.

### What checked out on the site

| claim | verdict |
|---|---|
| AGP `9.1.1` | **CORRECT** — `libs.versions.toml` |
| `applicationId com.digivas.connect` | **CORRECT** — `app/build.gradle.kts:106` |
| app label "Digivas Connect" across locales | **CORRECT** — `strings.xml:30` |
| GPL-3.0 for the CloudStream fork | **CORRECT** — fork of a GPL-3.0 project |
| durable-sh "18/18 tests" | **CORRECT** — matches memory record |
| all other outbound links | **200** — 12 of 13 resolve; only digivas-connect 404s |
| `feed.xml`, `style.css`, 3 writing pages | **200** |

### Severity order for fixing

1. **Defect A** (404 on the flagship item) — publish the repo, or relabel the card.
2. **Defect D** (1.536 vs 1.440) — one number; re-measure first, since the ceiling moves.
3. **Defect C** (Android 16 → 17) — four surfaces, one substitution.
4. **Defect B** (compileSdk 36 vs 37) — decide which is true, then align site and catalog.

### Evidence tags

- **VERIFIED** (2026-12-02): 404 via `gh api` + `curl`; repo absent from a
  60-item `gh repo list`; local remotes = upstream only; 60 files uncommitted;
  `compileSdk = "37"`; live cpufreq triple; 12/13 links 200; AGP/applicationId/
  app_name greps.
- **RECORDED:** the queued draft's self-caveat about the moving ceiling.
- **NOT CHECKED:** whether `digivas-connect` exists under a different account or
  name; the site's `sitemap.xml` accuracy; `PROXY-JOURNAL` functional claims.
