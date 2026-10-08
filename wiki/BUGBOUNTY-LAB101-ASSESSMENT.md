# DevCop95/bugbounty-lab101 — assessment

**Assessed 2026-10-08 by live clone into `/tmp/opencode/assess/` plus local test runs.**
Every figure below was produced by commands run in this session (listed in Verification
notes), not from memory. Nothing has been sent to the repo owner.

Verdict up front: **8/10 as a repository, 4/10 as something this lab can run.** It is a
genuinely well-engineered bug-bounty workspace whose *security discipline* is real, not
badge-deep — the scope guard is actually wired into every scanner, the CI gates on
gitleaks + shellcheck + its own evidence-leak check, and the README's claims all held up
when I tested them. But it is a **Kali/x86 pentest arsenal**: none of its scanners can run
on this aarch64 proot, and its real value to us is three reusable *patterns* plus its
AI/LLM-security docs. One honest blemish: an i18n claim that left a Spanish comment behind.

## The project, as measured

| fact | value | source |
|---|---|---|
| repo | `DevCop95/bugbounty-lab101` | GitHub API |
| created / last push | 2026-07-05 / **2026-10-06** | GitHub API |
| stars / forks / subscribers | **467 / 76 / 2** | GitHub API |
| open issues | **0** | GitHub API |
| contributors | **1** | GitHub API |
| licence | MIT (© 2025 DevCop95) | `LICENSE` |
| language | Shell | GitHub API |
| size / files / commits | 1.8 MB / 58 files / 16 commits | `du`, `find`, `git log` |
| tags | v1.0.5 … **v1.1.0** (4) | `git tag` |
| submodule | `vendor/shodan_reconsx` → `DevCop95/shodan_reconsx` | `.gitmodules` |
| AI engine | **T3MP3ST** — separate repo, Node ≥ 18, needs LLM API keys | `start-server.sh`, README |

## What is genuinely good — and verified, not assumed

| claim in the README | what I actually found | status |
|---|---|---|
| "Scope Enforced … all active scanners block it, no `FORCE` bypass" | `require_scope` is called with `\|\| exit 1` in `autopentest.sh:44`, `autopentest-pro.sh:41`, `file-upload-scanner.sh:29`, `pentest-express.sh:33`, `quickscan.sh:31`, `pentest.sh:74`, `auto-scan-daemon.sh:139,269` and the shodan integration `:48` | **VERIFIED true** |
| Scope guard quality | `scripts/scope_guard.py` (146 lines): out-of-scope is checked **before** in-scope (deny-first), rejects URL credentials/whitespace/control chars, handles IP **networks** and `*.`wildcards, and every error names the file and line | **VERIFIED** |
| CI | `.github/workflows/shellcheck.yml`: gitleaks secret scan, `shellcheck -x -S warning`, `bash -n`, `compileall` + `unittest`, a functional shell test, and a "reject tracked raw evidence" gate. **All four actions are pinned by commit SHA** — better hygiene than most repos | **VERIFIED** |
| Tests pass | 10 python tests `OK`; `bash -n` clean on all 25 scripts; `compileall` rc=0; `tests/test-shell-scope.sh` → "Shell scope checks passed." | **VERIFIED 2026-10-08** |
| "400+ tools" | registry holds **639** entries across 13 categories (`TOOLS_RECON` alone has 217) | **understated — honest** |
| Dangerous-pattern audit | no `curl\|bash`, no `rm -rf $VAR`, no `curl -k`, no executable `sudo`, no token-shaped strings. The only `eval` is inside an XSS *payload string* in `file-upload-scanner.sh:187`; the only token regexes are in their own detector `check-sensitive-files.sh:21` | **VERIFIED clean** |
| Network exposure default | `start-server.sh` binds **`127.0.0.1:3333` only** by default, preflights `node_modules` and demands an explicit `.env` before starting | **VERIFIED** |
| Evidence discipline | `scope_filter_file()` in `lib/common.sh` logs every dropped candidate to `*.discarded.txt` and writes unlisted-but-live ones to `candidates-pending-scope.txt` instead of letting them vanish | **VERIFIED — above average** |

## Where it is weak — stated plainly

1. **Nothing here runs on this lab.** The arsenal is Kali `apt` packages (`nmap`, `amass`,
   `ffuf`, `nikto`, `nuclei`…) on x86. `tool-checker.sh` prints `sudo apt install …`. On
   this aarch64 proot: no Kali, no root, no apt. The *framework* is portable; the *tools*
   are not.
2. **External dependencies for the headline feature.** T3MP3ST is a separate repo that
   needs `npm install` **and** LLM API keys; `vendor/shodan_reconsx` is a submodule that a
   plain `git clone` (no `--recursive`) leaves empty. The README does say to init
   submodules, so this is documented, not hidden.
3. **Bus factor 1.** One contributor, 2 subscribers. 467 stars and 0 open issues is a
   good sign, but a single-maintainer project is a single point of failure.
4. **The i18n blemish.** Two commits claim "translate shell scripts to English" and
   "translate all documentation to English", yet `auto-scanner/burp-integration/burp_api.py:91`
   still carries `# MÉTODOS DE LA API`. Small, but it is the one place a stated claim and
   the tree disagree.
5. `bugbounty-hunter.sh` uses `set -uo pipefail` without `-e`. Defensible for an
   interactive menu, but it means a failed mid-function step does not abort the script.
6. 10/16 commits are conventional-commit shaped; the rest are free-form (`Fix ShellCheck
   SC2155…`, `v1.1: Refactor…`). Fine in practice, inconsistent as a rule.
7. Debt markers are near-zero (1 TODO, 0 FIXME/HACK), but 9 `XXX` hits — all benign
   (`mktemp` templates like `/tmp/ghscan.XXXXXX`, a `CVE-2025-XXX` doc example).

## Fit for this lab

| our asset | does it apply? |
|---|---|
| Android RE (`/root/re_apk.sh`, wiki/ANDROID-RE-REFERENCES.md) | **No** — nothing here touches APKs |
| MCP server auditing (the paused revenue focus) | **No** — no MCP surface in this repo |
| Signal-36 / aarch64 / proot knowledge | **No** — irrelevant to them |
| **Scope-guard + evidence-trail pattern** | **Yes, directly reusable** — `scope_guard.py` is a better version of "never act without documented authorisation", which is exactly the posture our own audit work needs |
| **CI gates incl. gitleaks + pinned SHAs + an evidence-leak check** | **Yes** — our memory repo commits run a secret scan; their `check-sensitive-files.sh` is the sharper version of that idea |
| `docs/ai-llm-security.md`, `docs/ai-assisted-code-review.md` (223 lines) | **Partly** — relevant background if we ever take AI-security work; not a substitute for reading primary sources |

## Rating

| dimension | score | why |
|---|---|---|
| Engineering quality | **8.5/10** | strict input validation, deny-first authorisation, evidence trails, `mktemp` discipline, shellcheck-clean history |
| Testing & CI | **8/10** | real gates that all pass locally; no coverage numbers, and the lint step is not reproducible outside CI |
| Documentation | **9/10** | 1,289 lines of docs, a 580-line quick reference, a workflow diagram, and a 170-line CHANGELOG |
| Security responsibility | **9/10** | scope enforced with no bypass, loopback-only default, no pipe-to-shell, no secrets, an anti-evidence-leak CI gate |
| Claim honesty | **8.5/10** | the two big claims (scope enforcement, tool count) checked out; one i18n claim did not |
| Maintenance | **7/10** | active for 3 months, tagged releases, 0 open issues — but bus factor 1 |
| Fit for this lab | **4/10** | cannot run any of it here; value is in patterns and docs |
| **Overall as a repo** | **8/10** | would work from without hesitation in a Linux/x86 environment |

## Recommendation

**Read two files, run none of it.** Take `scripts/scope_guard.py` (deny-first
authorisation as a hard gate, not a warning) and `scripts/check-sensitive-files.sh`
(machine-checked "don't commit real evidence") as patterns for our own tooling — the
latter is the natural next version of the `secret_scan` in our sync scripts. Do not
attempt to install the arsenal here; there is no Kali, no root and no x86. If we ever
take AI-security work, `docs/ai-llm-security.md` is a reasonable index, not an authority.

Anything outward — a PR, an issue, a message to DevCop95 — is a user decision and is
**not** done by the AI (same rule as the quiet-path decision in MEMORY.md).

## Verification notes

All commands run 2026-10-08 in `/tmp/opencode/assess/bugbounty-lab101` (clone of `main`
@ `20e6d96`):

```
gh api repos/DevCop95/bugbounty-lab101 --jq …        -> 467 stars, 76 forks, 0 issues, 1 contributor, MIT, pushed 2026-10-06
python3 -m unittest discover -s tests -p 'test_*.py' -> Ran 10 tests … OK
find . -name '*.sh' -exec bash -n {} \;              -> 25 scripts, 0 syntax failures
python3 -m compileall -q scripts auto-scanner/burp-integration tests -> rc=0
bash tests/test-shell-scope.sh                       -> "Shell scope checks passed." rc=0
grep -cE '^\s*TOOLS_[A-Z_]+\[[^]]+\]=' auto-scanner/tools/registry.sh -> 639
grep -rn "require_scope" --include='*.sh' .          -> 11 call sites, all `|| exit 1`
grep -rnE "(curl|wget)[^|]*\|\s*(sudo\s+)?(ba)?sh"  -> no matches
apksigner-style audits: no curl -k, no rm -rf "$VAR", no executable sudo, no token literals
```

`shellcheck` is **not installed** in this proot, so the CI lint step could not be
reproduced locally — that is the one CI gate I report as **unverified here**, not passed.
Everything else above was run and produced the stated output.
