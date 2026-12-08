# Positioning, Titles and Framing

**Built 2026-12-08.** Trigger: owner — *"i know whats holding this lab back from getting the
attention it deserves … we need to project and frame our work better"*, with three reference
points: `kiranShamsHere` (profile), `T4P4N/Awesome-Termux` (README), `digivasserver-ai` (our
profile). The owner asked for a **title** for the Tumbleweed-on-Android + AI work and named the
role **Mobile Cognitive Systems Architect**.

This doc is the naming architecture and the honest evidence behind it. Tags: `VERIFIED` (re-runnable
command in §8), `RECORDED`, `DEFECT`.

---

## 1. The measurement — why the work does not travel

Measured live 2026-12-08 (`gh api`), not estimated:

| surface | value |
|---|---|
| public repos on `digivasserver-ai` | **33** (all public, none private) |
| total stars across all 33 | **6** |
| followers | **1** |
| private knowledge repo | 271 wiki docs, 13 039 commits, 16 865 audit lines, 42 supervised services |
| public repo that describes the lab itself | **none** — the profile calls it "a private Android/Termux assistant lab" |

So the deepest artifact in the account is invisible, and the visible surface is fragments: a fork,
a shell library, an IDE guide, a site. Nothing in the account answers, in five seconds, **"what is
this person actually doing?"**

Two reference points explain the gap better than any theory of promotion:

- **`T4P4N/Awesome-Termux` — 654 stars, 40 forks, 32 commits.** It wins because it owns a
  *category* and does *one job*: a curated list. It is also proof of what the ecosystem thinks this
  space is — section headings are *"Proot (Run Linux Distributions inside Termux)"*, *"Android as VPS"*,
  *"Servers & Daemons"*. The category is **setup**: how to get Linux running.
- **`kiranShamsHere` — 1 040 followers, 40 repos, most with 3-13 stars.** Not deeper than this lab
  and not longer-lived, but every repo has a premise a stranger can evaluate in one line
  (*"Evidence based case workspace for small legal aid teams"*). Volume of **legible** artifacts
  compounds; volume of private rigor does not.

**The three failures, in order of cost:**

1. **No named artifact.** The lab is a private repo and an internal vocabulary (`devlab`,
   `memory sync`, `save point`). Nobody can link to it, star it, or cite it.
2. **No named field.** The profile describes a stack (*Android · Termux · proot · Tumbleweed*).
   A stack is a category someone else already owns — and it is the *setup* category, where we look
   like one more phone-Linux demo.
3. **No single thesis line.** The README opens on hardware, not on the claim. Hardware is
   context; the claim is what survives the hardware.

None of that is fixed by writing more docs. It is fixed by **naming the thing, naming the field, and
publishing one link.**

---

## 2. Name architecture

Four levels, no new brands beyond one public repo name. `Digivas` is kept as the company; the
lab is not given a second product identity.

| level | name | job |
|---|---|---|
| company | **Digivasconnect PTY (LTD)** | existing |
| revenue product | **Digivas Connect** | the VAS / WhatsApp counter business (existing) |
| **platform** | **Digivas DevLab** | the phone-hosted lab; the technical flagship; repo `devlab` |
| **role** | **Mobile Cognitive Systems Architect** | what the owner is, professionally |
| **field** | **Mobile Cognitive Systems** | the category the work belongs to and helps define |
| **thesis** | **"The phone is the lab."** | the one line that survives a five-second read |

`Pocket Tumbleweed` was considered and is **clean on GitHub (0 repos, checked 2026-12-08)** — keep it
as an informal/talk title only. Reason for not making it the brand: it would add a fifth name for
the same thing, and it names the *distribution*, which is the least defensible part (anyone can
`proot-distro install opensuse`). What is defensible is six months of operating it.

Naming caution: **Tumbleweed is openSUSE's distribution name.** Use it descriptively ("runs
openSUSE Tumbleweed"), never as if it were ours, with a plain "not affiliated with openSUSE" line
where it appears as a product name.

---

## 3. The title

**Recommended (the one to use everywhere):**

> ## The Phone Is the Lab
> **A self-maintaining openSUSE Tumbleweed + AI development lab that runs unattended on a single
> Android phone. No root. No VM. No desktop.**

Why this one: it states a *discontinuity* (a phone is not supposed to be a lab), it is provable in
one paragraph, and it cannot be copied by installing a distro — the proof is operational, not
installation.

**Alternates, ranked:**

1. **"Pocket Tumbleweed: the phone is the lab"** — friendlier, better for a talk or a video; weaker
   as a repo name because it centres the distro.
2. **"No Root, No VM, No Desk"** — strongest hook for a conference abstract; weakest for search.
3. **"A Lab That Fits in a Pocket"** — most accessible, least technical; good for a non-developer
   audience.

**Do not title it** "Linux on Android", "Termux setup", "Android VPS" or anything containing
"mobile DevOps" — every one of those collides with a genre that is already saturated and where
depth reads as noise.

---

## 4. Copy blocks (paste-ready)

**GitHub bio** (≤160 chars):

```
Mobile Cognitive Systems Architect — a full openSUSE Tumbleweed + AI lab running unattended on one Android phone. No root, no VM. Evidence first.
```

**Repo description** — `digivasserver-ai/devlab`:

```
A self-maintaining openSUSE Tumbleweed + AI development lab on an Android phone: 42 supervised services, hash-chained memory, dual git mirrors, no root, no VM, no desktop.
```

**README head** (first screen):

```markdown
# The Phone Is the Lab

A complete openSUSE Tumbleweed development environment and a supervised AI agent stack,
running unattended on a single Android phone. **No root. No VM. No desktop.**

42 long-lived services · 13 000 commits · two mirrored knowledge stores · a hash-chained
memory scheduler that can prove *the exact interval it was not watching*.

Every claim in the documentation carries the command that verifies it — including the
67 defects found by running the thing.
```

**Talk / article title:**

> The Phone Is the Lab — running a production AI development environment on hardware that was
> never meant to host it.

**Email sign-off:** *Mobile Cognitive Systems Architect, Digivasconnect PTY.*

---

## 5. What "Mobile Cognitive Systems Architect" means here

The role has three common readings — on-device agentic app architecture; autonomous/embodied mobile
systems (drones, vehicles, robots); cognitive telecom/edge networks. Being precise about which one
we occupy is what keeps the title a description instead of costume.

**We are reading 1, with reading 2's continuity discipline and none of reading 3.**

- **Reading 1 — mobile AI / agentic architecture:** yes. On-device + remote split, memory tiers,
  tool calling, policy gates, audit trails, battery/thermal budgets. This is the practice.
- **Reading 2 — autonomous/embodied:** the *discipline* transfers (perception → plan → act,
  deterministic fallbacks, proving continuity when the link drops). There are no actuators here, so
  no robotics claim.
- **Reading 3 — telecom/edge:** **no.** No RAN, no spectrum, no edge fabric. One handset is not a
  network.

### 5a. The four pillars, instantiated

| pillar | this lab's component | evidence |
|---|---|---|
| **Closed-loop cognition** (state → memory tiers → plan → error correction) | memory layer v2 (5-min cycle, 10 observation types, confidence floor 0.7, writes a correction when a prediction fails) + memory V3 (round-robin revisits, hash-chained cycles, Merkle digests) + Sentinel T-10 (heartbeat chain, gap events, PINNED/ROLLING/STALLED/SILENT watermark) | `wiki/AI-MEMORY-LAYER.md`, `wiki/AI-MEMORY-V3.md`, `/root/sentinel_t10/README.md` |
| **Split compute & sync** (local vs remote, conflict-safe state) | model pinning after 2 113 failed relay calls from a *moving* default (`DEFECT-23`); `MODEL-400` (catalogue ≠ entitlement, verified by calling each model); local ollama 0.6B vs remote frontier; write costs the same as read, so local caching is free both ways | `wiki/MODEL-400.md`, `MEMORY-CORE` F-070/F-073 |
| **Constraints & governance** (latency, thermal, permissions, audit, fallback) | deny-first device authorisation (`devscope.py`, 24/24 gate tests, no `--force`); PII/decency/shape checks in code; `/tmp/ai_memory_pause` kill switch; append-only `audit.jsonl` (16 865 lines); thermal/battery measured (`PERFORMANCE-BURST-OTA`, SEVERE at 42.5 °C skin); empty probe ⇒ `INCONCLUSIVE`, never zero | `wiki/SCOPE-AND-EVIDENCE-GATES.md`, `MEMORY-CORE` F-012 |
| **Modular boundaries** (UI/actuators ↔ orchestration ↔ retrieval ↔ model swap) | MCP as the tool boundary (device-control, kazang, library, suse, braintrust); request-router's 6-verb normalized envelope with allow-list + act gate; tiered memory (5 always-on docs / 78 on-demand references); model swaps isolated to a pinned config key | `wiki/ANDROID-LINUX-REQUEST-PIPELINE.md`, `MASTER_MAP` §6b |

### 5b. The four-layer blueprint, instantiated

| blueprint layer | this lab | measured detail |
|---|---|---|
| **1. Ingress & context** | device-control MCP (accessibility snapshot, 8 s TTL), ADB transport resolution by `ro.product.device` not transport name, library base (`/api/search`, `/api/find`, `/api/clip`), WhatsApp bridge/feed with inbound treated as **untrusted data** | adb `echo` 155 ms vs local read 0.37 ms |
| **2. Memory & retrieval** | 271 wiki docs; LEBA FTS5 corpus (84 080 chunks); 4 084-file text library with SHA-256 manifest; recency-weighted search; saved clips prepended | `lib_search` before any web call |
| **3. Router & policy gate** | local-vs-remote model choice; deny-first scope; act gate off by default; shape refusals (Luhn card/ID, inline credentials, bearer/JWT); documented degraded-engine reporting ("blocked, not empty") | 402 on websearch ⇒ library base; Bing blocked ⇒ reported as blocked |
| **4. Execution & telemetry** | 42 supervised services with heartbeat + `kill -0` liveness (a stale pidfile proves nothing); 60 s device metrics CSV (load, memory, thermal, per-cluster clock, GPU); defect register of 67; dual git mirrors reconciled to the same commit | parity `rev-list --count origin/master..master` = 0 |

### 5c. The one gap, stated honestly

The architecture's weak half is **local inference**: ollama serves a 0.6B model and the larger
"home model" does not exist (0-byte model dir; the QLoRA half was never run). Inference today is
vendor-remote, which means the *split-compute* pillar is designed but only half-built. That is the
most interesting thing to publish next, not something to hide — and it is exactly the gap a
"Mobile Cognitive Systems" practice should own.

---

## 6. Publishing plan

The order matters: a name without a link is a slogan.

1. **One flagship repo: `digivasserver-ai/devlab`** — public, MIT, README per §4, containing the
   *operational* artifacts that are already generalisable: `durable-sh` primitives (already a
   separate repo, link it), supervisor pattern, memory V3 + Sentinel (hash-chained continuity),
   metrics recorder, and the evidence discipline (VERIFIED/RECORDED/DEFECT tags). It does not need
   to contain the 271 private docs — it needs to contain the **reference architecture and the
   proof commands**.
2. **Site:** retitle the homepage to "The Phone Is the Lab" and make `devlab` the first card
   (the current first card, `digivas-connect`, 404s and must stay delinked until the repo exists).
3. **Awesome-Termux entry** — legitimate and on-topic; that list already links *"Android as VPS"* and
   server/daemon guides, so a phone-hosted, self-maintaining lab belongs in it. Gate it on step 1:
   never submit a link to a private repo, and never submit an entry that is just self-promotion —
   the entry must tell the next reader what to do with it.
4. **Upstream patches** — already a standing scope (`MEMORY-CORE` F-086), route
   fork → branch → push → PR, verified end-to-end on 2026-12-04. Re-measure each queued draft before
   posting (one was refuted by live data).
5. **Then** the talk/article and the profile bio. Distribution amplifies a claim; it cannot
   substitute for one.

---

## 7. Do not claim

- **Root.** Absent. Locked bootloader, green verity, `su` unreachable.
- **A trained lab model.** Does not exist (empty model dir; only stock ollama models).
- **Robotics / telecom / edge-network architecture.** No actuators, no RAN, one handset.
- **Upstream Termux/proot contributions.** Three drafts, zero posted — the profile says so, and it
  should keep saying so until a PR number exists.
- **A commercial track record.** Wallet R 0.00; no completed sale recorded.
- **"Production-grade" for anything unsupervised.** Name the supervised services; the rest are
  experiments, and the docs already say which is which.

The credibility of this whole framing rests on §7 staying true. Depth is the differentiator; one
inflated line converts it back into noise.

---

## 8. Evidence index

```bash
gh api "users/digivasserver-ai/repos?per_page=100" \
  --jq '[.[]] | "repos=\(length) stars=\([.[].stargazers_count]|add)"'      # 33 repos / 6 stars
gh api users/digivasserver-ai --jq '.followers'                            # 1
git -C /root/dev-lab-memory rev-list --count HEAD                          # 13 039
ls /root/dev-lab-memory/wiki/*.md | wc -l                                  # 271
grep -o 'DEFECT-[0-9]\+' /root/dev-lab-memory/PLAYBOOK.md | sort -u | wc -l # 50 in PLAYBOOK, 67 issued
awk '/^SVC_TABLE=/{f=1} f{print} f&&/^\)/{exit}' /root/loop_watchdog.sh | grep -c '^  "'  # 42
wc -l /root/dev-lab-memory/audit.jsonl                                     # 16 865
git -C /root/dev-lab-memory rev-list --count origin/master..master          # 0
gh api "search/repositories?q=pocket+tumbleweed" --jq .total_count          # 0 (name is free)
```

Related: `wiki/DIGIVAS-DEVELOPER-PORTFOLIO.md` (the evidence portfolio), `wiki/GITHUB-PROFILE-REPOSITION-20261204.md`
(what the profile currently says and the three audit defects fixed), `wiki/BRAND-AWARENESS-AND-CONTENT.md`
(channels and content pillars), `wiki/GITHUB-GITLAB-MODE.md` (the publishing mode).
