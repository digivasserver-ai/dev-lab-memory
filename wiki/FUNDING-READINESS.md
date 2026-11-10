# Funding readiness — honest assessment, 2026-11-10

Written after reading `grants-2026-11.md`, `SYSTEM-ARCHITECTURE.md`, the public repos
on `digivasserver-ai`, and verifying upstream PR state via `gh` the same day.

**Rule of this page:** every claim carries an evidence state. `VERIFIED` = command run
today. `RECORDED` = second-hand from another doc. Do not upgrade a RECORDED claim to
VERIFIED without re-running it.

---

## 1. Where the work actually stands

| asset | licence | evidence | sponsor-ready? |
|---|---|---|---|
| `durable-sh` | MIT | 18/18 tests pass (VERIFIED 2026-11-10), measured kill-rate table, tagged release | **Yes** — the strongest, genuinely novel piece |
| `mcp-audit-toolkit` | MIT | README + METHODOLOGY + SAMPLE-AUDIT + MAINTENANCE pledge (VERIFIED present) | **Yes**, narrow audience |
| `demo-emulator` | MIT | AOSP on CI without KVM | Yes, niche |
| `UpgradeAll` contributions | GPL-3.0 upstream | **2 PRs open, unmerged** since 2026-10-06: #528 signal-36 CI guard, #529 ARM build guide (VERIFIED) | Not yet — unmerged |
| `digivas-connect` | **GPL-3.0** (Cloudstream fork) | 13 real files + 47 auto-l10n; appId `com.digivas.connect`; Termux aapt2 override (VERIFIED) | Needs GPL attribution + honest framing |
| `protoprimer` patches | upstream licence | 5 modified files, uncommitted (VERIFIED) | No — invisible |
| AI memory layer v2 | — | **HELD** by owner; `corrections.jsonl` absent (VERIFIED) | No — do not pitch |

**Verdict:** the publishable claims are `durable-sh`, `mcp-audit-toolkit`, and a
correctly-framed Cloudstream fork. Everything else is either unmerged, uncommitted,
or held.

---

## 2. What blocks sponsorship today

1. **Discovery.** Public repos sit at ~0–1 stars. GitHub Sponsors has no stated
   traction requirement, but the HBS study of Sponsors found only 32.7% of sponsorable
   developers ever received anything. Visibility is the binding constraint, not merit.
2. **An open token.** `ghp_Mbuh…` is embedded in `/root/UpgradeAll/.git/config` and
   `/root/UpgradeAll-rules/.git/config`, and mirrored into `.qoder` session logs and
   this session's transcript (VERIFIED 2026-11-10). **Rotate before any push** — this
   is the one item that gates publication.
3. **Unmerged contributions.** Sponsors profiles are judged partly on contribution
   history. Two unmerged docs/CI PRs read as "interested", not "maintainer".
4. **Claims that outrun the evidence.** The lab cannot currently support statements
   about civil-infrastructure use, unattended server management on handsets, or
   "used instead of something more serious". The docs are explicit that supervision
   has a residual gap (Termux app killed → only reboot/manual recovery), that
   `chmod 600` is unenforced, and that signal-36's root cause is still UNVERIFIED at
   kernel level. A funder's due diligence would find that mismatch.

---

## 3. Platforms, ranked for a solo developer

| route | realistic? | notes |
|---|---|---|
| **GitHub Sponsors** | **Yes, start now** | SA is a supported region. 0% fee for personal sponsors. Payout via Stripe (SA = extended network; verify rails at setup). Expect €0–50/mo initially. |
| **Polar / Ko-fi** | Yes, fallback | Polar supports SA individuals; Ko-fi 5%. Liberapay is PayPal-only for SA — avoid. |
| **HackerOne bounties** | Yes, with effort | Pays ZAR via SWIFT ($100 min). Your own-device, no-intrusion research qualifies. Build valid-report history first. |
| **NLnet CodeSupply** | Yes, 3 Jan 2027 | €5–50k. Shape = MCP tool-contract dataset (see `grants-2026-11.md`). Next deadline 3 Jan 2027, form reopens for that round. |
| **Google OSS VRP** | Not now | Suspended 2026-10-01; revamped programme expected Q1 2027. |
| **Sovereign Tech Fund** | Not yet | Min €50k, core-infrastructure track record expected. |
| **SA government (TIA SEED / Grassroots)** | Uncertain | Company-oriented; the Pty may qualify, individual eligibility unverified. |

---

## 4. The order that actually works

1. **Rotate the token.** 5 minutes. Gates everything below.
2. **Nudge the two UpgradeAll PRs** with a short, useful comment (not a bump).
3. **Strengthen `durable-sh`**: link the `wiki/SIGNAL-36.md` measurement table from the
   README, add a "Who this is for" section naming Android/Termux/Linux distro
   packagers. This is the discoverable surface.
4. **Enable GitHub Sponsors** with a `FUNDING.yml` in all MIT repos and a profile
   "Sponsor this" section.
5. **Publish the Cloudstream fork** *with* GPL attribution, framed as "Termux/ARM64
   build path", not as an original app.
6. **Build the MCP dataset** for CodeSupply between now and 3 Jan 2027.

---

## 5. What to leave off every application

- Civil-infrastructure / "replace serious systems" claims.
- Unattended remote server management on handsets.
- The AI memory layer as a delivered product.
- Any figure not traceable to a command in this repo.

It is better to ask for €5k for work a reviewer can verify than €50k for a vision
they cannot.

---

## 6. Session log — 2026-11-10

**Done (VERIFIED 2026-11-10):**
- `durable-sh` README: added measured lifetime table (N=25–40) and the N=100 guard
  ablation from `wiki/SIGNAL-36.md`, a "Who this is for" section, and fixed two broken
  install lines. Commits `3ad3121` + `864f955`, pushed to `origin/master`.
- **DEFECT found and fixed:** the documented install command used `/main/`, which
  returned **404** (`main` does not exist; the branch is `master`). The `v0.1.0` tag URL
  returns 200. A public README whose install line 404s is worse than no README.
- `durable-sh` tests re-run after the edits: 18/18 pass.
- `SPONSORSHIP-COPY.md` written (profile section, Sponsors bio, FUNDING.yml, PR nudges).

**Blocked:**
- PR comments on `DUpdateSystem/UpgradeAll` #528/#529 **could not be posted**:
  `GraphQL: Resource not accessible by personal access token (addComment)`. The token
  in use lacks comment scope. This is the same token flagged for rotation in §2 —
  rotation with a correctly-scoped token unblocks it.

**Still not done, by choice:**
- GitHub Sponsors application (identity/bank/tax — owner must submit).
- Company outreach emails (scope claims outrun the lab's supervision evidence).
- Publishing `digivas-connect` (GPL-3.0; needs attribution and honest framing first).

## 7. Visibility pass — 2026-11-10

**Audited (VERIFIED 2026-11-10):** account `digivasserver-ai` is public; all 28 repos are
public; profile README renders; GitHub Pages `status: built`; all 4 site pages
(`index`, `signal-36`, `ai-memory-layer`, `arm64`) return 200.

**Fixed:**
- `durable-sh` README linked two pages in the **private** `dev-lab-memory` repo — a 404
  for every visitor. Replaced with the public `signal-36.html` write-up and reworded the
  provenance section so it no longer promises a repo outsiders cannot open.
- `durable-sh` install command pointed at a non-existent `main` branch (404) and at the
  `yourname/` placeholder. Both fixed; `master` and the `v0.1.0` tag both return 200.
- `homepage` set on `durable-sh` (→ signal-36 write-up), `mcp-audit-toolkit`,
  `demo-emulator`, and the profile repo (→ site). All were `null`, so nothing linked out.

**Verified link integrity:** every non-badge URL in the four READMEs now returns 200
(durable-sh 10/10, mcp-audit-toolkit and demo-emulator clean, profile 16/16).

**Note:** `raw.githubusercontent.com/.../master/` served a stale copy for ~30 s after the
push. Verify content at a pinned SHA, not the branch URL, or you will read a fix as
still-broken.

**Still open:** PR comment scopes (token), Sponsors application (owner), 0–1 star
discovery (needs distribution, not configuration).
