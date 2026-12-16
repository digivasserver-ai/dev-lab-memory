# Digivas Connect — identity & shape (2026-12-12)

Owner directive (RECORDED 2026-12-12, verbatim intent): *"I need a PR manager — a focus on public
image and building the Digivas Connect project. At the moment the project is struggling with shape
and identity. With a focus on AI systems and AI learning and workshops, along with software and
hardware integrations among all OS. Digivas Dev Project is paving the way for AI systems integration
and learning advancements in condition design and work orchestration. Don't just state I'm on
Android — but on all platforms. I've been on Linux, Windows and Android."*

This document is the shape that directive defines. It is the reference the `pr-manager` agent
loads on activation.

---

## 1. The diagnosis — why the identity reads as confused

"Struggling with shape and identity" is not a feeling; it is measurable on disk. Six directories
carry the brand or a near-miss of it, and they answer "what is Digivas Connect?" four different
ways (VERIFIED 2026-12-12, `ls /root` + each README/package.json):

| path | self-description | what a reader concludes |
|---|---|---|
| `/root/devlab-digivas-connect` | "**1 Voucher that does it all** — a SaaS platform for South African vouchers, banking, travel and prepaid" | a voucher product |
| `/root/DigiVasConnect` | "**WhatsApp-Native VAS Platform for the Unbanked** — pre-launch beta" | a VAS platform |
| `/root/digivas-connect` | CloudStream fork, brand concept "**Signal**" (Dracula palette, `com.digivas.connect`) | a streaming app |
| `/root/digivas-launcher` | "Ubuntu/blackbox-inspired **desktop shell theme launcher** for Android" | a launcher theme |
| `/root/Digivas OS` | TS monorepo, `"name": "Digivas OS"`, workspaces `apps/* packages/ts/*` | an OS project |
| `/root/digivas-pocket` | "**Developer Assistant in Your Pocket** — Android terminal dashboard" | a dashboard tool |

On top of that, the public surface has led with the lab's **host**: the GitHub profile headline at
`c5a6cd2` reads *"Full openSUSE Tumbleweed on Android · integrated AI · kernel-map compute ·
Exynos silicon measured — on a phone, no root, no VM"* (VERIFIED `git show origin/main:README.md`).
That is a true and unusual fact, but as the first line it makes the practice look like an Android
curiosity rather than what it is.

**Consequence:** a stranger landing on any two surfaces cannot repeat one sentence about the
project, because there is no one sentence. Every surface is currently its own identity.

## 2. The decision — one umbrella, one engineering arm, products underneath

Set by the owner directive above and adopted here (RECORDED; naming rule below is a **proposal**
until the owner confirms it):

- **Digivas Connect** = the umbrella. The practice and the brand. Registered entity
  Digivasconnect PTY (LTD), South Africa.
- **Digivas Dev Project** = the engineering arm inside it — the lab, the builds, the systems.
- **Products are outputs, not the identity.** The VAS platform, the voucher SaaS, the streaming
  demo, the launcher, the pocket dashboard and the OS workspace each get their own product name
  and their own README. None of them *is* Digivas Connect.

**Why this is the right shape:** it is the only arrangement that makes the owner's actual skill
legible. The skill is not "vouchers" or "streaming" — it is building AI systems that survive real
constraints, on any platform, and teaching that. The products are evidence, not the thesis.

## 3. Platforms — all three, stated plainly

Owner statement (RECORDED 2026-12-12): the owner has worked on **Linux, Windows and Android**.
The lab's daily host happens to be Android, but that is *where the current build runs*, not the
identity.

- **Linux** — openSUSE Tumbleweed, daily driver; packaging, services, shell, kernel-adjacent work.
- **Windows** — owner experience (RECORDED); cross-platform tooling and integrations.
- **Android** — the current build host and the device-integration surface (ADB, MCP, on-device
  automation). Presented as *one platform among three*, and as the constraint story — never as the
  headline.

**Rule:** public copy never says or implies "Android developer" as the identity. Android appears
as a platform worked on, and as the notable constraint that produced the method.

## 4. The one-liner

> **Digivas Connect — AI systems integration, learning and orchestration, across Linux, Windows and Android.**

Supporting line (the devcard tagline, already brand-owned): *"Build things that outlive the hype."*

Three-second test: a reader should be able to answer *what*, *for whom*, *on what*. If a surface
cannot pass that test with its first line, it is not ready.

## 5. Message house — four pillars

| pillar | what it actually means | proof we can point at today | status |
|---|---|---|---|
| **AI systems & integration** | MCP servers, agent memory with guardrails in code, multi-model and multi-tool wiring, local inference | mcp-audit-toolkit (public); self-maintaining memory layer (public write-up); Braintrust MCP integration; 42 supervised services in the lab | VERIFIED |
| **AI learning & workshops** | teaching AI systems in practice: building agents, guardrails, evidence discipline | a working teaching pipeline and a curated training corpus (7,519 pairs, three weighted layers) built from the lab's own record; teaching docs in the memory layer | material VERIFIED; **no workshop delivered yet** — offering is in development, never claimed as shipped |
| **Condition design** | designing the conditions an AI operates under: context architecture, instructions, constraints, evidence rules, gates and evaluation — so behaviour is predictable in a domain | deny-first authorisation gate (24/24 tests); evidence gate that blocks a commit on a leak; confidence gates; canonical-truth layer for the lab's own model | VERIFIED (the method) |
| **Work orchestration** | coordinating agents, services and humans around a process: routing, supervision, heartbeats, checkpoints, recovery | 42-service supervised fleet with a heartbeat watchdog; in-house relay between roles; multi-agent sessions with registered roles | VERIFIED (live fleet) |

**Cross-cutting frame:** *software and hardware integration across all OSes* — the same method
(observe → gate → verify) applied to Linux services, Windows tooling, Android devices, USB and
network hardware.

## 6. What not to say (public-voice rules)

1. **Not "Android developer"; not "on a phone" as the headline.** The phone is the constraint
   story, told after the thesis.
2. **No adjective stacks.** No "revolutionary", "cutting-edge", "world-class". Evidence does the
   persuading; the voice is plain and first-person.
3. **No claim without a tag in internal docs, and no claim without evidence in public copy.**
   Anything not measured is either left out or stated as intent ("in development", "opening soon").
4. **Workshops are in development until a session is delivered.** Never imply a curriculum that
   has not run. Publish the outline as an outline.
5. **Rule 13 is absolute.** Nothing public names Kazang/Lesaka/Ozow or any provider internals,
   customer data, lab credentials, endpoints, or session identifiers.
6. **No takedowns, no public arguments.** Corrections are made once, factually, in place.
7. **A 404 or a stale number costs more than a missing card.** Check every link and every date
   before publishing.

## 7. The story arc (how the identity is told)

**constraint → method → proof → invitation**

1. **Constraint.** Most AI work assumes a datacentre. This practice assumes a hostile host: a phone,
   no root, processes killed mid-write, a kernel that lies to userspace. (One paragraph, never the
   whole page.)
2. **Method.** Because the host is hostile, everything is built as if it will be killed: atomic
   state, parent-shell retries, supervised services, evidence tags, deny-first gates. That method is
   the product.
3. **Proof.** Public repos and write-ups: durable-sh, signal-36 PoC, mcp-audit-toolkit, memory layer,
   IntelliJ-on-proot. Each with a reproduction.
4. **Invitation.** Collaboration, funding, workshops, integrations. One call to action per surface.

## 8. Naming rule (PROPOSED — owner confirms, reversible)

- `Digivas Connect` is reserved for the umbrella. It does not name a product.
- The streaming fork keeps **Signal** as its product name (internal brand doc already defines it);
  if published, it publishes as a Signal product, not as "Digivas Connect".
- The VAS/voucher platforms take distinct product names of their own; their READMEs say
  "a Digivas Connect product".
- The local directory `/root/digivas-connect` is the streaming fork; when it is published it should
  be renamed `/root/digivas-signal` so the directory and the umbrella stop colliding.

Why: it resolves the recorded backlog item "digivas-connect deliberately unpublished — two
different local projects want the name" by giving the name to neither product and both the umbrella.

## 9. Surfaces and their state (VERIFIED 2026-12-12)

| surface | state | action |
|---|---|---|
| GitHub profile README (`digivasserver-ai`, branch `main`) | live at `c5a6cd2`, Android-led headline | **rewritten today** to the cross-platform thesis; pushed to the default branch |
| GitHub Pages site `digivasserver-ai.github.io` | live at `d57dbc2`; index is stale (last content push weeks ago) | next delivery: hero + about aligned to the one-liner |
| Umbrella repo `digivasserver-ai/digivas-connect` | **404** — the old profile card linked to a repo that never existed | **published today** from this document, so the name has a home |
| X `@DIGIvasCoNNeCt` — **corrected 2026-12-16: canonical handle is `@DigiDevTeam`** (owner-confirmed; this row records the state as of 2026-12-12, when the stale handle was what the profile linked) | account exists (linked from profile) | pinned intro post drafted from §4/§5 |
| WhatsApp line 27641725210 | live, but belongs to the **sales lane** (sales-rep agent) | never used for PR broadcasts without owner go |
| Facebook / TikTok / Instagram / YouTube | not created | owner-gated account creation; do not squat |

## 10. 30-day plan

**Week 1 — shape.** Identity doc (this file) · profile rewrite pushed · umbrella repo published ·
site hero aligned.
**Week 2 — proof.** One "what we build and how we verify it" post per pillar, each anchored to a
public repo or write-up · X pinned thread.
**Week 3 — learning.** Workshop outline published as an outline (three formats: AI-systems intro
lab, agent-building lab, guardrails-and-evidence lab) · one recorded demo.
**Week 4 — measure.** Profile clarity check (ask three readers to repeat the one-liner) · link
check on every surface · first workshop date or an honest "not yet".

**Definition of done for the identity:** any single surface, read alone, yields the same one-liner;
zero directories or repos described as "the Digivas Connect" that are not the umbrella.

## 11. Evidence index

| claim | command |
|---|---|
| six directories / four definitions | `ls /root` + `head` of each README/package.json |
| profile headline was Android-led at `c5a6cd2` | `git -C /root/github-profile-edit show origin/main:README.md` |
| site head | `git -C /root/digivas-site log --oneline -1` |
| umbrella repo 404 before today | `gh api repos/digivasserver-ai/digivas-connect` → 404 |
| 42 supervised services | `/root/loop_watchdog.sh --status` |
| training corpus 7,519 pairs | `wiki/TRAIN-DATASET-STEP1-20261205.md` |
| deny-first gate 24/24 | `wiki/SCOPE-AND-EVIDENCE-GATES.md` |

## 12. Companion docs

- `wiki/PR-MANAGER-ORIENTATION.md` — the agent that executes this.
- `BRAND.md` (`/root/digivas-connect/BRAND.md`) — visual identity ("Signal"); palette and glyph.
- `wiki/BRAND-AWARENESS-AND-CONTENT.md` — channels, content pillars, the sales-side brand lane.
- `wiki/DIGIVAS-DEVELOPER-PORTFOLIO.md` — the evidence record the public copy draws from.
- `wiki/GITHUB-PROFILE-REPOSITION-20261204.md` — the previous reposition (Android-host framing,
  now superseded by this doc's platform rule).
