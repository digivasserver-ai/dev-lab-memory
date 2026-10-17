# AI-assisted Android development & docs — tooling wiki

**Status: RECORDED 2026-10-09 — second-hand research, NOT verified in this lab.**
Source: user-supplied web research summary (47 pages) on AI coding assistants for
Termux, documentation/knowledge MCP servers, and on-device doc generation. Every
"available/installed/works" claim below is from that research — none of it has been run
here. The "In this lab" annotations are the only VERIFIED parts (measured 2026-10-09).

## 1. AI coding assistants (Termux, on-device)

| tool | character | notes from research |
|---|---|---|
| **Sheikh-CLI** | privacy-first, 100% local via llama.cpp | Termux setup script, 4GB+ RAM (8GB rec); natural-language file/git ops; `python src/run_agent.py prompt "..."` |
| **QuickVibeAI** | multi-provider terminal assistant | 27+ free models across OpenRouter/Groq/Gemini; `pkg install python rust` then pip; `/tree`, `/models`, `/clear`; project-aware context |

Termux install baseline (RECORDED): F-Droid Termux (not Play Store — outdated),
`pkg install python git`, `termux-setup-storage` before touching shared storage.

## 2. Knowledge & context (MCP servers)

**mobile-docs-mcp** — version-aware mobile docs (Android Jetpack/androidx/Compose +
Apple SwiftUI/UIKit) with since/deprecated/removed metadata. Anti-hallucination angle:
`verify_api_exists(symbol, version, platform)` answers *"can I use this on my target
version"*, not just *"does it exist"*. Tools: `search_mobile_docs`, `get_api_reference`,
`verify_api_exists`, `list_api_versions`. Runs over stdio; `uvx mobile-docs-mcp`.

**android-agentic-wiki** — Git-backed knowledge graph + MCP server: enforces local
architecture rules (AGP 9.2.0+, Compose BOM 2026.04.01, Material 3, edge-to-edge,
Clean/MVVM/MVI), ships sanitized blueprints, syncs official `android/skills` as **git
submodules**. Setup: `npx android-agentic-wiki@latest my-android-brain` or clone +
`git submodule update --init --recursive`.
**Research warning, recorded here verbatim in effect:** do NOT use GitHub's "Download
ZIP" — submodules arrive empty and the Google skills sync silently doesn't happen.

## 3. Doc generation on Termux

Sphinx + MkDocs build full HTML on-device; serve with Nginx (Termux config at
`$PREFIX/etc/nginx/nginx.conf`, default port 8080, `location`+`alias` per site); keep
builds/servers alive under tmux/screen. That is the whole on-device docs pipeline.

## 4. Android Studio (desktop/IDE) AI

Gemini in Android Studio: **Document Function** (right-click → draft docs), **Agent
Mode** (parallel conversations, deploy + screenshots + Logcat), in-IDE Android
knowledge base, MCP client support, **AGENTS.md support** (IDE-independent agent
preferences in Markdown).

**Android Skills** — official `android/skills` repo; the agent-skills open standard;
`android skills list` / `android skills add`; skills for Compose migration, AGP 9
upgrade, Navigation 3, edge-to-edge, R8 audits, wear/TV forms, etc.

## In this lab (VERIFIED 2026-10-09, everything else above is RECORDED)

- **Android skills: already here.** 25 Google `android/skills` installed under
  `/root/devspace/.opencode/` (see `devspace/.opencode/ANDROID-SKILLS.md`); the dev-space
  copy shadows the global root, and `android skills update --all` only manages the
  global one — same submodule-shadowing trap as the ZIP warning above, seen live.
- **AGENTS.md protocol: already here.** `/root/AGENTS.md` is the lab's instruction file;
  the Gemini AGENTS.md support above is the IDE-side equivalent of what opencode's
  `instructions` array does here.
- **MCP plumbing: already here.** agensi / gitlab / suse-linux / hf servers are wired in
  `.config/opencode/opencode.jsonc`; `mobile-docs-mcp` (stdio, `uvx`) would slot into the
  same pattern — **not done**, and see the hf-mcp-server precedent: an advertised tool is
  not a working tool until probed.
- **Toolchain reality gap:** research cites AGP 9.2.0+ / Compose BOM 2026.04.01; the
  Digivas Connect build here runs **AGP 9.1.1** and the lab SDK tops out at android-36
  (no `platforms;android-37` from this sdkmanager). Newer recipes will need probing first.
- **Not installed here:** Sheikh-CLI, QuickVibeAI, mobile-docs-mcp,
  android-agentic-wiki, Sphinx/MkDocs/nginx-in-Termux pipeline. python3 is the uv shim;
  Termux is a device-side app, not this proot.
- The lab's own long-term-memory layer (`dev-lab-memory`, SESSION_INDEX, audit.jsonl)
  already plays the "knowledge graph for the agent" role that android-agentic-wiki
  provides — don't run two memory systems without deciding which is canonical.

## Open questions (unverified)

1. Does `uvx mobile-docs-mcp` actually start in this proot (hf-mcp-server showed Remote
   MCP needs auth; stdio local servers may behave differently)?
2. Would Sheikh-CLI's llama.cpp local-LLM path run on the S24 FE (7.4GB RAM, aarch64) at
   usable speed — MODEL-400.md lists what actually works model-wise here.
3. Do any of the 25 installed skills conflict with `android-agentic-wiki`'s enforced
   rules (e.g. its AGP 9.2.0 strictness vs the lab's AGP 9.1.1 builds)?

## Related

- `PYTHON-ANDROID-GUI.md` — the other RECORDED research doc (Kivy/BeeWare/Buildozer)
- `devspace/.opencode/ANDROID-SKILLS.md` — 30 Google skills as of 2026-10-17 (auto-regenerated by `android_skills_sync.sh`; the project root also carries a non-Google `frantic` skill, and `/root/.agents/skills` holds the firebase set + the 5 newest android skills)
- `MODEL-400.md` — which models/endpoints actually work in this lab
- `SCOPE-AND-EVIDENCE-GATES.md` — the deny-first rules for claiming/verifying anything
