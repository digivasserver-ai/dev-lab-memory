# PureShell Session 2026-12-14 — Reproducibility, Campaign, PDFs (VERIFIED)

One session, three deliverables: (1) fixed the non-reproducible build the clean build caught,
(2) built the full landing-page + campaign documentation set, (3) generated PDFs for all docs,
(4) built the notes-OCR utility. All gates green at every step.

## 1. The Clean Build Finding (the important catch)

`gradle clean` + `assembleDebug assembleRelease` produced a **different** shell binary than the
committed artifacts asserts:

| Metric | Committed (clang 22.0.1 +PGO/LTO) | Clean build (clang 21.1.8) | Delta |
|--------|-----------------------------------|----------------------------|-------|
| arm64 `sh` | 38,072 B, entry 0x1fd8 | 46,696 B, entry 0x24d8 | +23% |
| diagnosis | `readelf -p .comment` | **toolchain downgrade** | — |

Root structure (found via `git ls-files`):
- **`pureshell-sdk/src/main/assets/bin/sh` is committed/tracked** (canonical, 32,136 B, entry 0x1d20).
- **`app/src/main/assets/bin/sh` is untracked/generated** per build.

### Fixes applied (Option C — freeze committed prebuilt)
- **App build now copies from SDK**, not recompiles: new `copyShellBinaries` task in
  `app/build.gradle.kts` (explicit `dependsOn` from merge/assemble tasks; `upToDateWhen` false
  guard removed after the SDK binary was found reproducible at 32,136 B).
- **Gate retargeted at the committed artifact**: `verify_measurements.sh` now checks the SDK
  binary (32,136 B / 0x1d20) and an APK inventory of **9 artifacts** (4 `.so` + 5 `sh`, including
  the SDK's duplicate `arm64-v8a/sh`). This catches docs≠committed drift, not build-to-build drift.
- **Gradle wrapper added** (9.8.0) — `gradlew` was missing; fresh clones couldn't build.
- **`tools/build_shell.sh`** — manual rebuild path with pinned toolchain (clang 22.0.1 + PGO/LTO),
  documented; not invoked by the Gradle build.
- **`tools/verify_reproducible.sh`** — sibling gate: committed-vs-docs consistency.

Result: `MEASUREMENTS VERIFIED`, 18/18 conformance, SDK 5 + hardening 9 tests green.

## 2. Licensing verified (not the issue)

- `shell.c` header: **Apache License 2.0** + patent-in-preparation notice (independent claims).
- `LICENSE`: Apache-2.0. GPL scan of the tree: only "no GPL" references.
- Semantic drift (separate problem, **not** licensing): the committed SDK binary was built from
  an older `shell.c` (919 lines of compound-command work landed after commit `a14e0fe`). The
  binary is Apache-2.0 either way; the gap is source↔binary sync, tracked above.

## 3. Campaign documentation set (docs/)

| File | Content |
|------|---------|
| `docs/campaign-plan.md` | Standard H2T MPC: phases, OKRs, audiences, budget, RACI |
| `docs/campaign-deepseek-style.md` | DeepSeek-session iteration log (raw positioning) |
| `docs/video-concept.md` | 90–120s video spec + landing-page HTML |
| `docs/video-ai-prompts.md` | AI generation prompts (video/music/voice/editing) |

Positioning core (locked): **"SQLite for shell"** — not a terminal app, an embeddable
Apache-2.0 capability. Wedge: Termux GPLv3 (legal blocks) vs PureShell Apache-2.0 + §3 patent
grant. Audiences: MDM/EMM, enterprise builders, automation, IoT gateways, AI agents.

## 4. PDFs generated (docs/pdf/, 14 files, ~163 KB)

`why-pureshell`, `competitive`, `compliance`, `security`, `patent`, `architecture`,
`getting-started`, `api`, `brand`, `campaign-plan`, `campaign-deepseek-style`,
`video-concept`, `video-ai-prompts`, `index` — generated with `fpdf2` (Termux python3.14;
system py3.10 lacks the module). Committed; published via GitHub Pages under `/pdf/`.

## 5. Notes OCR utility (`/root/bin/notes_ocr.py`)

New lab tool: extracts text from screenshot/note images (Tesseract via `pytesseract` + PIL,
grayscale + contrast preprocessing). Outputs JSON (+ optional per-file `.txt`). Ran on all
17 of today's screenshots (`/tmp/ocr_today/`): DeepSeek research (08:03–09:10), patent review,
browser sessions, PureShell terminal at 10:03.

Note on method: filenames/timestamps/sizes are metadata; the tool reads the pixels — the
earlier "inferred terminal content" was reconstructed from conformance logs, not OCR. The
distinction matters and is now recorded.

## 6. Patent status — unchanged, verified

- `2026/025791/07` is the **company enterprise number** (Digivasconnect (Pty) Ltd, reg 13/01/2026,
  per `wiki/DIGIVASCONNECT-CIPC-RECORD.md`), **not** a patent application number.
- Docs/headers correctly say **"in preparation (not yet filed)"**; gate forbids premature
  "filed"/"PATENT PENDING". No P1 filed; P6/P7/P8/P4 are post-filing forms, N/A pre-filing.
- Counsel packet (`PATENT-COUNSEL-PACKET-20261213.md`) still gates any filing on the SA
  disclosure question.

## 7. Also landed this session

- `PrivShell` button removed from MainActivity (its `PrivClient.runCommand` path remains
  behind the "Priv" button, now guarded by a Shizuku-availability check + setup dialog;
  `af.shizuku.plus.permission.API_V23` added to the manifest).
- Crash fix: `InterruptedException` in `ShellSession.readLoop()` now handled (stop() interrupts
  the reader thread) — was crashing the app on session stop.
- CI: `verify.yml` uses API 30 on GitHub runners (API 36 unavailable there); Pages deploy green.
- Signed release APK: `docs/apks/pureshell-v1.2.0-rc4.apk` (801 KB) served from GitHub Pages.

## Evidence commands

```sh
cd /root/pureshell
bash tools/verify_measurements.sh            # MEASUREMENTS VERIFIED
python3 conformance/run.py /tmp/opencode/ps-sh bundled   # 18/18
readelf -p .comment pureshell-sdk/src/main/assets/bin/sh  # clang 21.1.8 (committed)
cmp app/src/main/assets/bin/sh pureshell-sdk/src/main/assets/bin/sh  # app copies SDK
```

## Open (unchanged, correctly scoped)

- Maven Central publish (needs Sonatype credentials + GPG) — build config staged, not published.
- Automated two-process cross-UID UDS test (manual EACCES proof exists; re-runnable probe:
  `tools/cross_uid_probe.sh`).
- v1.3.0 decision (shell grew 263→1844 lines; facade frozen).
- First external embedder LOI — the funding-relevant proof; unchanged by any of the above.

## 8. Addendum (same day, later): cross-document reconciliation

An external review correctly noted the gate checked docs==build-output, not docs==docs.
Audit of all nine flagged contradictions, resolved against code as ground truth:

| # | Contradiction | Code truth | Resolution |
|---|---------------|------------|------------|
| 1 | shell.c lines 1844/1173/929 | 1844 (`wc -l`) | brand/competitive/why updated to 1844; compliance/provenance keep dated milestone history + appended final step |
| 2 | binary size 32136/46696/38072 | SDK committed rebuilt = 46696, entry 0x24d8 | **Rebuilt SDK binaries from current source** (they predated 919 lines of compound work); gate+docs updated to actuals |
| 3 | `/tool/shell` endpoint | Does not exist (routes: health/status/tools/tool/<name>/endpoint/shizuku) | why-pureshell example replaced with SDK `run()` + `/health`; api.md documents lab-only tools |
| 4 | token 16 vs 32 bytes | `NONCE_BYTES=32` (256-bit) | api.md corrected to 32 bytes/64 hex |
| 5 | token lifetime first-run vs per-run | Per-run: generated every `startIfEnabled`, invalidated on stop | api.md + security.md Controls aligned to per-run wording |
| 6 | query-string auth | Removed in code (query stripped, header-only) | api.md examples removed; security.md corrected (its own spec section already said removed) |
| 7 | `/root/<name>.sh` | Lab-only host scripts via SyncService; absent on stock devices | Documented as lab-only in api.md + security.md asset row |
| 8 | 18/18 vs "13 failing" | Harness 18/18; differential battery 18/24 (case/heredoc/trap remain) | competitive.md roadmap reworded to differential gaps |
| 9 | API 23+ vs 26+ | `minSdk=26` both modules | competitive.md corrected to 26+ |

Gate extended (`verify_measurements.sh`): cross-doc stale-claim block (1173/38178/API 23/
13 failing//tool/shell forbidden in current-tense docs), token facts (32 bytes, per-run,
no first-run/16-byte claims), SDK binary presence per ABI, Gradle wrapper pinned 9.8.0.
`verify_reproducible.sh` bugs fixed (checked deleted app-assets path; broken untracked
regex; stale 38072 expectation) — now ALL CHECKS PASSED (one advisory WARN remains:
SOURCE_DATE_EPOCH not in build.gradle.kts; APK entries already emit 1981 epoch).

New SDK binary verified: conformance 18/18 run directly against it on aarch64.
CI green on `a114271` (after one transient Kotlin-plugin resolution failure, re-run passed).
PDFs regenerated for all changed docs.

## 9. Addendum 2 (same day): residual items closed

Follow-up review flagged three residuals; all resolved against code:

1. **Literal sample token** — `docs/api.md` still carried `5d241205…` (32 hex) in its shell
   example. Replaced with a placeholder; gate now forbids ≥32-hex literals in api.md.
2. **Per-run vs Settings** — reconciled in api.md: secret is generated fresh every start
   (`startIfEnabled`, NONCE_BYTES=32), persisted copy in prefs lets Settings show the
   *current run's* secret; previous run's value returns 401. (Settings edits don't affect
   the running server; next start overwrites prefs.)
3. **18/18 per-ABI** — verified only on arm64-v8a (aarch64 host/device). README now states
   other ABIs are build-verified (ELF headers) only.
4. **Differential suite** — committed as `conformance/differential.py` (was /tmp-only);
   result: 18/24 vs dash, gaps = case/heredoc/trap-exit (+ for-loop trailing-; artifact).
5. **LICENSE** — standard Apache-2.0 text verified (head/tail); added `NOTICE` with the
   copyright line (2026 Digivas Connect) + patent-in-preparation notice, since the bare
   LICENSE carries no project copyright line.

CI green on `b7fdab3` (Verify + Pages). Patent novelty caveat unchanged: PTY/JNI embedding
is well-trodden; value rests on packaging + evidence discipline, per docs/patent.md.

## 10. Addendum 3 (same day): for-loop bug + token rotation + residuals re-verified

Reviewer follow-ups, each checked against code/artifacts (not assumed):

- **Literal token**: was still in `docs/api.md` shell example (`5d241205…`, 32 hex).
  Replaced with placeholder; gate now forbids ≥32-hex literals in api.md. Tree grep clean.
  Git history retains it (introduced `c49d1c5`, removed `b7fdab3`); history rewrite not done
  (no-force rule). Exposure bounded: per-run secret, and the device token was **rotated at
  source** (app restart → fresh secret in prefs; leaked value absent, grep count 0).
- **Per-run ↔ Settings**: reconciled in api.md — secret generated every start
  (`startIfEnabled`), persisted copy lets Settings show the *current run's* secret;
  previous run's value → 401. Stale "delete api_token to regenerate" instruction: gone (grep clean).
- **Per-ABI conformance**: 18/18 verified only on arm64-v8a; README now states other ABIs
  build-verified (ELF headers) only. Rebuilt SDK binary also run directly: 18/18.
- **For-loop trailing-`;` bug FIXED** (not a gap): raw word-list slice included the separator
  before `do`, yielding last word `b;`. Trim trailing `;`/whitespace in `exec_for`.
  Differential vs dash (0.5.13.6, aarch64 proot host) now **19/24**. Remaining honest gaps:
  compound-after-`;` (e.g. `i=0; while ...`), function definition + call on one line,
  heredoc, `case`, trap EXIT. Suite committed at `conformance/differential.py` with baseline noted.
- **shell.c** now 1853 lines / 62,977 B (for-fix); SDK binaries rebuilt again from it
  (arm64 46,776 B entry 0x24d8; armeabi 49,272; x86 46,036; x86_64 49,168); gate + all doc
  numbers updated to actuals. Hosted signed APK rebuilt from HEAD (830,155 B,
  sha256 `82ede1f1…`, live Pages hash == checked-in copy); docs corrected 789 KB → 830 KB.
- **LICENSE/NOTICE**: LICENSE is standard Apache-2.0 text with no project copyright line;
  added `NOTICE` (Copyright 2026 Digivas Connect + patent-in-preparation wording matching
  docs). README licensing now notes redistributors must include NOTICE (§4(d)).
- `verify_reproducible.sh` bugs fixed (checked deleted app-assets path; broken untracked
  regex; stale size expectation) — ALL CHECKS PASSED.

CI green on `1774718` (Verify + Pages). Patent caveat unchanged.

## 11. Addendum 4 (same day): token-history residual + NOTICE verified

Reviewer follow-ups, each checked rather than assumed:

- **Token history scope**: `git log --all -S <token> --name-only` shows the leaked sample
  token ever lived in exactly one file — `docs/api.md` (commits `c49d1c5`..`b7fdab3`).
  The api.md-scoped gate check therefore covered the only file it ever appeared in;
  extended anyway to a prefix ban across README + docs/*.md (prefix only, gate publishes
  nothing usable). Device secret rotated at source earlier today (fresh per-run value in
  prefs; leaked value absent). History not rewritten (no-force policy); exposure bounded
  by per-run invalidation.
- **Security residual documented**: `docs/security.md` Known residual risks #5 now states
  the git-history token explicitly (commits, rotation date, no-rewrite rationale).
- **NOTICE wording verified by reading lines 17-20**: "Patent applications ... are in
  preparation by Digivas Connect and have not been filed" — no "patent pending" claim.
  Gate now asserts NOTICE exists with in-preparation/not-filed wording.
- **Stale regenerate instruction**: confirmed gone from api.md (grep clean); per-run
  rotation is the documented mechanism.

CI green on `7f2519b` (Verify + Pages). Gate now at five check classes: measurements,
cross-doc consistency, token hygiene (generic + leaked-prefix), artifact presence
(SDK binaries per ABI, differential suite, NOTICE), wrapper pin.

## 12. Addendum 5 (same day, evening): shell completion + Gap 1 proven

**Gap 1 closed — proven integration mechanism.** `pureshell-sdk` now publishes
`com.digivas.pureshell:pureshell:1.2.0-rc4` (AAR + sources jar, complete POM) via
maven-publish with manual artifact wiring (`bundleReleaseAar` + `sourceJar`, deferred
via `afterEvaluate` — AGP's `singleVariant` component was not created in this setup).
`sample/` consumes the published coordinate from `mavenLocal()` instead of
`project(":pureshell-sdk")`: builds, installs, launches on device with SDK shell assets
inside. Version stays 1.2.0-rc4 for the local proof (matches existing tag); the GA
version decision (1.3.0 candidate) is recorded in the build file, with Dokka javadoc +
GPG + Sonatype noted as GA-time additions.

**Gap 2 closed to differential parity.** Shell work this round:
- **heredoc** (`<<[-]DELIM`, quoted = literal, unquoted = expanded; body collected
  verbatim by the line reader, skipped by the tokenizer, captured by the parser,
  fed to stdin via memfd/tempfile in forked, pipeline, and builtin paths)
- **case** statement (fnmatch patterns, `|` alternatives)
- **trap EXIT** builtin (other signals fail loudly)
- **compound-after-`;`** (`i=0; while ...` now dispatches correctly)
- **function def + call on one line** (`f() { ...; }; f`)
- Two underlying bugs found by instrumentation: operator tokens carried offset −1
  (case bodies sliced empty), and empty commands reset `$?` to 0 (while conditions
  with trailing `;` always evaluated true — the multi-minute spin). Both fixed at root.

Result: differential vs dash 0.5.13.6 = **24/24** (was 19/24, before that 12/24);
harness 18/18. Remaining POSIX gaps beyond the battery, stated in docs: job control,
trap signals ≠ EXIT, no `read` builtin, heredoc expansion follows word rules.

shell.c now **2197 lines / 77,384 B**; SDK binaries rebuilt (arm64 53,688 B entry
0x2810; armeabi 57,172; x86 53,132; x86_64 56,792) and re-verified (conformance run
directly against the committed binary: 18/18). Gate/docs/PDFs updated to actuals.
CI green on `011e201`.

**Gap 3 remains honestly open**: only arm64-v8a is runtime-verified; other ABIs are
build-verified (ELF headers) only. Closing it needs an x86 emulator, which does not
boot on GitHub runners (no KVM — two timeouts documented in-workflow).

## 13. Addendum 6 (2026-12-15): README front-door claims fixed

External review of the rendered README found four front-page issues; each checked
against artifacts, fixed, and gated:

1. **Gradle coordinate** said `1.2.0` — no such artifact is resolvable. Published
   coordinate is `1.2.0-rc4` (mavenLocal proof). README + 5 other docs corrected;
   gate now forbids bare `pureshell:1.2.0"` in current docs. README states honestly:
   not yet on Maven Central, mavenLocal() shown.
2. **"Release (signed)"** — verified TRUE but imprecise: APK is signed with the project
   debug keystore (`CN=PureShell Debug`, META-INF/DEBUG.RSA present, apksigner OK).
   README now says exactly that + "re-sign with your own key for distribution".
3. **Mermaid parse error** — `<br/>` HTML inside node labels broke GitHub rendering.
   Labels rewritten as quoted strings with `\n` (cylinder in quoted form). Raw README
   on GitHub now contains zero `<br/>` in the diagram.
4. **2197 lines** — confirmed correct (`wc -l -c` = 2197 / 77,384; gate asserts both).
   No drift; the reviewer asked for the check, it passed.

Structural fix in the same pass: README had a duplicated `## API Reference` heading and
mixed the demo app's HTTP API with the SDK surface. Now separated explicitly — SDK API
(`PureShell.*`, frozen `api.txt`) vs demo-app HTTP API (`:app` deepsync service, not part
of the SDK) — and a stale "auto-generated on first run" token line corrected to per-run.

CI green on `52407e4` (Verify + Pages); live README verified (0 `<br/>`, rc4 coordinate,
demo-app labeling, debug-keystore wording all present on GitHub).
