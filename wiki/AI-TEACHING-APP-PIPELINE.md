# Teaching: the app-sourcing-to-build pipeline (for the next AI session)

**Status: RECORDED 2026-10-09 by the session that ran it.** Written as learning material:
what the pipeline is, which steps are verified working, and every mistake made today with
its fix. If you are an AI resuming this lab: read §1, then §5 (runbook), then skim §3
(mistakes) — that is the fastest path to not repeating them.

## 1. The pipeline at a glance

Six steps, each verified at least once today:

```
discover → clone → scope-wire → (brand)copy → build → verify/install
   ↑          ↑         ↑            ↑          ↑          ↑
 GitHub    git clone  opencode    repo copy  gradle/    adb +
 API/web   to /root/  .jsonc refs  + edits    npm        screenshot
```

1. **Discover** — GitHub API/repo page; confirm it is the thing the user wants
   (today: streamit = SvelteKit web app, NOT an APK — check `package.json`/manifest
   before promising a build type).
2. **Clone** — `/root/<name>` top-level, matching existing lab clones; shallow
   (`--depth 1`) for big repos.
3. **Scope-wire** — backup `opencode.jsonc` → add a `references` entry (path + one-line
   description) → re-parse the JSONC to confirm → append to `audit.jsonl`. This is how a
   new project becomes visible to every future session. Backup naming:
   `opencode.jsonc.bak-YYYYMMDD-<tag>`.
4. **Copy/brand** — `cp -r`, then surgical edits (name, package id, palette, icons).
5. **Build** — ARM: `source /root/arm-build-env.sh` + `./gradlew <task> --no-daemon`.
6. **Verify** — never claim success from a log line alone: install, launch, screenshot
   (`android_ctl.sh shot`), or `curl` the preview port.

## 2. What worked (VERIFIED 2026-10-09)

- One-word commands: `/root/devlab_init.sh`, `/root/memory_sync.sh` — both rc 0.
- Reference-wiring pattern above; missing-path check re-runs clean (31 refs).
- Brand grounding: pull the palette/identity from **assets that already exist**
  (`devcard-signature/signature.json`, `dist/*.html`) instead of inventing a brand;
  write the concept to `BRAND.md` in the copy before touching code.
- Recruiting an upstream feature for the brand: CloudStream already ships a "Dracula"
  theme, so making the *default* palette Dracula-signal left the theme switcher intact.
- Sphinx-free docs: the lab writes Markdown; atomic edits + audit line is the whole
  documentation pipeline.

## 3. Mistakes made today — and the lesson in each

| # | mistake | lesson |
|---|---|---|
| 1 | Read `/root/digivas-connect/...` while `cp -r` was still copying (parallel tool calls) → files "missing" | Never read a destination that a still-running command is writing. Dependent steps are **sequential**, full stop. |
| 2 | Python color swap keyed on quoted hex (`"#3d50fa"`) → **0 replaced** | Match on the *stable* key (XML attribute/name), not on a value whose formatting you guessed. |
| 3 | Wrote `org.gradle.java.installations.paths=/usr/lib64/jvm/java-17-openjdk` — that dir does not exist in the proot | `ls`/`-version` the path before trusting it. The JDKs here are Termux's: `/data/data/com.termux/files/usr/lib/jvm/` (17 and 21). |
| 4 | Rebuilt after fixing #3, same failure → **configuration cache replayed the stale failure** | After environment/toolchain changes, clear `<project>/.gradle/configuration-cache` or pass `--no-configuration-cache`. |
| 5 | Assumed `JAVA_HOME` (java-21, set by `arm-build-env.sh`) satisfies Gradle's `languageVersion=17` toolchain | Toolchain spec ≠ `JAVA_HOME`. Point `org.gradle.java.installations.paths` at a matching JDK (Termux java-17, `javac 17.0.20` verified). |
| 6 | Rendered the launcher glyph at ~40× the canvas (solid pink square) | Sanity-check renders against canvas bounds before showing them; scale bugs are silent in vector XML. |
| 7 | `pgrep -f "vite preview"` matched my own shell command | Already in `AGENTS.md`: use `ps -eo pid,comm`, not `cmd`/`-f`. |
| 8 | `sdkmanager "platforms;android-37"` → "Failed to find package" | Probe availability *before* pinning a compileSdk; this lab tops out at android-36, so `libs.versions.toml` was lowered 37→36 for the fork build. |
| 9 | `re_apk.sh` cert check timed out mid-run and produced no output | A killed probe is INCONCLUSIVE, never "clean" — rerun with a bigger timeout or drop the claim. |

## 4. The never-bluff rule, operationalised

- Every claim in a memory doc gets `VERIFIED <date>` (you re-ran it), `RECORDED`
  (second-hand), or `DEFECT`. Third-party research docs (`wiki/PYTHON-ANDROID-GUI.md`,
  `wiki/ANDROID-AI-DEV-WIKI.md`) are **RECORDED** until probed here.
- PLAYBOOK is for verified lab outcomes with a repro command — not for research dumps.
- Before building anything the user described from a web page, restate what the repo
  actually *is* (streamit was a web app when an APK was being discussed).

## 5. Runbook for the next call

```bash
# discover + clone + wire
git clone --depth 1 <url> /root/<name>
cp /root/.config/opencode/opencode.jsonc{,.bak-$(date +%Y%m%d)-<tag>}
#   (edit: add references["<name>"] = {path, description})

# ARM gradle build (CloudStream-family projects)
cd /root/<repo> && source /root/arm-build-env.sh
#   toolchain 17 lives at: /data/data/com.termux/files/usr/lib/jvm/java-17-openjdk
#   pin it: echo "org.gradle.java.installations.paths=<that path>" >> gradle.properties
#   after env changes: rm -rf .gradle/configuration-cache
./gradlew assembleDebug            # add --no-configuration-cache if behaving stale

# npm/vite web build (streamit-family)
npm install --no-audit --no-fund && npm run build

# verify on device (gate: /root/devscope/devices.md authorises r12s read/state/destructive)
/root/adb_main.sh install -r <apk>
/root/android_ctl.sh app com.lagradost.cloudstream3   # or the rebranded id
/root/android_ctl.sh shot digivas
```

## 6. State at time of writing (be honest when resuming)

- Branded fork `/root/digivas-connect` (Digivas Connect, `com.digivas.connect`,
  concept "Signal") was mid-build with the toolchain fix applied; outcome unknown here —
  **check `/tmp/digivas_build3.log` first**, do not assume success or failure.
- Stock CloudStream APK (`/root/apksrc/v4.8.0.apk`) was downloaded and triaged
  (`com.lagradost.cloudstream3` v4.8.0, arm64-v8a) but **not yet installed** on the phone.
- Repositories for CloudStream content were probed live (rentry list + repo.json URLs all
  HTTP 200 on 2026-10-09); none added in-app yet.
