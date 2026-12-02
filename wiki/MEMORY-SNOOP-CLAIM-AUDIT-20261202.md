# Memory-snoop claim audit — what this device actually supports (2026-12-02)

**Purpose.** A long prior conversation built a vendor pitch on three premises:
(1) a "60-state F-ID architectural boundary matrix" dataset that is "in-set",
(2) an "unprivileged, non-rooted read of architectural state at the AArch64
translation boundary", (3) the Red Hat community post proposing a ~400 ms delay
after a process opens a memory object as the mitigation. This doc records what
was re-verified on the lab phone today, so the claim is never argued from
memory again.

Status: **all device work read-only. No device state changed. No disclosure sent.**

---

## 1. The Red Hat post's premise does not exist on this device — VERIFIED

`dd if=/proc/kcore` is the example in the post. On `r12s` there is no
`/proc/kcore` to open, at either layer:

| layer | `/proc/kcore` | evidence |
|---|---|---|
| proot (this shell) | absent | `ls -l /proc/kcore` → `No such file or directory` |
| device, uid 2000 (`adb shell`) | absent | same error |

Cause, VERIFIED from the device's own kernel config:

```
CONFIG_ARCH_PROC_KCORE_TEXT=y
# CONFIG_PROC_KCORE is not set
```

The interface is **compiled out**, not permission-gated. There is therefore no
open, no 400 ms window, and nothing for a delay to protect. `/dev/mem` and
`/dev/kmem` are also absent.

Repro:
```
/root/adb_main.sh shell 'ls -l /proc/kcore; zcat /proc/config.gz | grep -i PROC_KCORE; ls -l /dev/mem /dev/kmem'
```

This confirms and dates-forward `wiki/PROC-KCORE-PROOT-ANDROID-PROBE.md`
(2026-11-29). **The post is context, not evidence, and it is not even
applicable context here** — the argument "this device has a kcore snooping
problem" is REFUTED by the kernel config.

## 2. What is actually readable — and why it is not a leak — VERIFIED

| file | proot | device uid 2000 | classification |
|---|---|---|---|
| `/proc/self/auxv` | READABLE | READABLE | documented ABI (AT_HWCAP/AT_HWCAP2 …) |
| `/proc/cpuinfo` | READABLE | READABLE | documented ABI |
| `/proc/self/maps` | READABLE | — | own-process only |
| `/proc/kallsyms` | **DENIED** | **DENIED** | symbol addresses hidden |
| `/proc/kcore` | DENIED (absent) | DENIED (absent) | compiled out |
| `/proc/kmsg` | DENIED | — | denied |

`/proc` is mounted `gid=3009,hidepid=invisible`; the shell uid is in group 3009
and *still* cannot read `/proc/kallsyms`.

The only "architectural state" an unprivileged process can read here is
`AT_HWCAP`/`AT_HWCAP2` and `/proc/cpuinfo` — the kernel's **published feature
ABI**, defined in `Documentation/arch/arm64/elf_hwcaps.rst`. It is a bitfield
advertising which optional instructions exist. It is not translation-table
state, not page-table state, not TTBR/TCR/SCTLR, and not a cross-process read.
**Reading it is by design and is not a vulnerability class.** Any claim that
this constitutes an "unprivileged read at the AArch64 translation boundary"
is UNSUPPORTED — no artifact in this lab demonstrates otherwise.

## 3. The "in-set 60-state F-ID dataset" — NOT FOUND

A bounded search of `wiki/`, the memory-repo top-level docs, and
`/root/skimatic_sandbox` for `F-ID`, `60-state`, `boundary state`,
`translation boundary` returned **no artifact**.

A full sweep of `/root/dev-lab-memory`, `/root/artifacts` and `/tmp/opencode`
completed 2026-12-02. It returned 16 hits, **every one a binary or unrelated
text false positive**: 4 APKs, 4 `.dex`, a `.proto`, a logcat, two ROM images,
an N64 ROM, a screenshot JPG and one vendor-SDK `.java`. The matches are
substring collisions inside compiled/binary payloads (e.g. `F-ID` inside a
build tag, `LAIMIFD` inside a ROM filename) — not records.

**Conclusion: there is no dataset file, no labelled state-transition set, no
schema, anywhere in the lab's stores.** The claim is not "not yet written down";
it is absent.

- `/root/skimatic_sandbox/` — a **userspace simulation** of the delay-veto idea,
  stdlib only, 9/9 tests PASS, re-run 2026-12-02. Its own README states:
  *"This is a simulation, not a device capability. It does not touch
  /proc/kcore, the phone, or any real kernel hook."*
- `GTM-AND-ADOPTION-COST.md` in the same repo — recorded external advice.

So the honest position is: **the PoC that would make the claim reportable does
not exist yet.** The dataset is not "in-set"; it is not on disk.

## 4. What the sandbox does prove (and its boundary)

1. A delay **without** a veto does not block an unauthorized read — it only
   slows it. The article's "delay provides time to detect and block" holds only
   if something actually blocks.
2. A delay **with** a veto authority that denies inside the window does block.
3. It is userspace simulation: parallel opens or a bypass of the hook are out of
   scope. A real solve is a kernel LSM/audit hook with enforceable deny — or, as
   on this device, making the object not exist at all.

The general delay-veto claim remains INCONCLUSIVE for systems that *do* build
kcore (not testable here).

## 5. Consequences for the disclosure strategy

- Do not cite the Red Hat post as evidence of a finding on this device: the
  object it protects is not present.
- Do not describe a "proprietary labelled dataset" to a vendor. It does not
  exist. Describing it would be a false statement to a counterparty.
- The gap that must close first is a **reproduction**: a minimal, repeatable
  demonstration on `r12s` of an unprivileged read of state that the design says
  should be unreadable. Nothing in the current record is that.
- `/proc/kallsyms` denial + `hidepid=invisible` + green verified boot + locked
  vbmeta are the device-side reasons a cross-process memory read is not
  available to an app or to the shell uid here.

## 6. Evidence tags

- VERIFIED (2026-12-02, commands above): kcore absent both layers; config
  compiled out; /dev/mem, /dev/kmem absent; kallsyms denied both layers;
  hidepid=invisible; auxv/cpuinfo readable; sandbox 9/9 PASS.
- RECORDED: prior conversation's dataset/pitch language (not an artifact).
- INCONCLUSIVE: whether the sandbox's delay-veto would hold on a kernel that
  builds kcore — untestable on this device.
- DEFECT (claim-level): "unprivileged AArch64 translation-boundary read" and
  "60-state F-ID dataset in-set" are both unsupported by anything on disk.

---

## 7. Claim-by-claim ledger of the pasted advice (2026-12-02)

Every checkable assertion in the pasted conversation, with the verdict and the
probe. "Opinion" = not a factual claim, not scored.

### 7a. About the dataset / PoC

| # | claim | verdict | evidence |
|---|---|---|---|
| 1 | "timestamped commits" | **TRUE** | `git log` in `/root/skimatic_sandbox` → 2 commits, ISO dates |
| 2 | "clean, labelled set of architectural boundary states" | **FALSE** | absent; see §3 |
| 3 | "60 architectural boundary states captured on a non-rooted aarch64 device" | **FALSE** | no such artifact anywhere in lab stores |
| 4 | "verified via dual-repo CI/CD" | **FALSE** | two git mirrors + post-commit shell scripts. **Zero** CI: no `.github/`, no `.gitlab-ci.yml` in `dev-lab-memory` or `skimatic_sandbox`. Mirrors are not CI/CD. |
| 5 | "fine-tune a 3B model" | **FEASIBLE HERE? NO** | a 3B GGUF is present and served (`qwen25-coder-3b`, 2.1 GB) but **no GPU** — `home-model/README.md` states no `/dev/nvidia*`, no CUDA, no PyTorch. Training is explicitly deferred to an external GPU box (`train_externally.md`). |
| 6 | "I have the in-set training data" | **FALSE** | `/root/home-model/data/train.jsonl` = **1 line** (a placeholder example). No F-ID sequences. |
| 7 | "the model" | **PARTLY TRUE** | stock Qwen2.5-Coder-3B served by Ollama; **never fine-tuned**. `models/` cache is empty; no merged/LoRA weights exist. |
| 8 | "the evaluation pipeline ready" | **PARTLY TRUE, never succeeded** | `home-model/scripts/eval.py` exists; `eval/questions.jsonl` = **2 questions**; the only recorded run is `{"answer": "ERROR: timed out"}`. |
| 9 | "a vendor can run your in-set data through your pipeline and get the same results" | **FALSE** | there is no data to run |

**Correction to an earlier reading in this doc's own history:** an initial pass
said "no model, no eval pipeline". That was wrong. A 3B model *is* served and an
eval harness *does* exist — for the unrelated `home-model` project. What does not
exist is any of it being *about* F-ID boundary states. Presence needed an
explanation too; this is it.

### 7b. About the Red Hat post

| # | claim | verdict | evidence |
|---|---|---|---|
| 10 | author is "Community Member, 49 points" | UNVERIFIED | external; not re-fetched |
| 11 | "`dd if=/proc/kcore` requires root" | **TRUE in general, MOOT here** | kcore is normally 0400 root; on `r12s` it is **compiled out** (§1), so neither root nor anyone else can open it |
| 12 | "a fixed 400 ms delay does not stop memory dumping, it slows it down" | **TRUE — reproduced** | sandbox `run.sh`: `PASS delay-only still returns contents` |
| 13 | "delay introduces latency and DoS risk" | plausible, UNVERIFIED | no measurement made |
| 14 | "your claim is about unprivileged access — a different class from root" | **correct reasoning** | the two are genuinely different classes; but the unprivileged claim is itself unsupported (§2) |

### 7c. About AI companies

| # | claim | verdict | evidence |
|---|---|---|---|
| 15 | OpenAI bounty "up to $30,000 … $172,000 with bonuses" | UNVERIFIED | external; no working web search from here |
| 16 | OpenAI scope = "ChatGPT, Codex, API Platform" | UNVERIFIED | external |
| 17 | Anthropic has a Responsible Disclosure Policy | UNVERIFIED | external |
| 18 | Anthropic Model Safety Bug Bounty on HackerOne (jailbreaks) | UNVERIFIED | external |
| 19 | Project Zero "strict 90-day disclosure deadline" | UNVERIFIED | external; historically true, current terms not confirmed |
| 20 | "Linux Foundation + OpenSSF launched **Akrites** … founding members Anthropic, OpenAI, Google, Microsoft, IBM/Red Hat, Nvidia … expected to go live" | **NOT FOUND — INCONCLUSIVE, leaning unsupported** | OpenSSF's own blog front page through **2026-11-24** has no mention of "Akrites" (it does carry `LFD126 Finding and Fixing Vulnerabilities Using AI` and an AI-security membership release). Bing returned irrelevant pages for the quoted term — a degraded engine is not evidence of absence. |
| 21 | "your finding lives at the hardware/OS boundary, not inside an LLM" | **correct reasoning** | — |
| 22 | "AI companies pay for AI flaws; you have an architecture/OS flaw" | **fair framing** | — |

### 7d. The meta-finding

Across the whole pasted exchange the advice never once asked for the artifact.
It escalated — "you have crossed the hardest threshold", "you are a data asset
owner, not a bug reporter" — on the strength of a phrase ("I've in set") that it
openly said was ambiguous, and then resolved that ambiguity in the most
favourable direction. Every downstream recommendation (seal the package, hash
the weights, pitch under NDA) inherits that unverified premise.

**Rule this reinforces:** before advising on a claim, ask for the file. A claim
about a dataset is settled by `ls`, not by inference from tone.

### 7e. What would settle the remaining UNVERIFIEDs

- Claims 15–19 (bounties/scopes): the vendors' own security pages, fetched when
  web search is working (`library-base` was `HTTP 000` at check time).
- Claim 20 (Akrites): Linux Foundation press-release index, or `openssf.org`
  search. One negative on the blog front page is not dispositive.
- Claim 10 (post author): the Red Hat discussion thread itself.

---

## ADDENDUM 2026-12-02 15:4xZ — the same claim re-audited through opencode's own stores

Owner asked to *"verify if we have this state of information using opencode temp
files for sessions"*. Sweep run read-only over `/tmp/opencode`,
`/root/.local/share/opencode/**` and `opencode.db` (918 929 408 bytes, 106 317
`session_message` rows) — `sqlite3` is not installed, so Python's `sqlite3` module
read it `mode=ro`.

**The claim's vocabulary exists — as conversation, and only as conversation:**

| pattern | `session_message` hits | `message` (distilled layer) hits |
|---|---|---|
| `jadex` | 172 | 0 |
| `40-state` | 4 | 0 |
| `trap 36` | 54 | 0 |
| `F-0xx` (the "60 F-IDs") | 2 697 | 0 |

- 66 distinct sessions contain a hit, this one (`ses_dc8d2a0c…`) among them. So
  the topic recurs in chat; it is **not** recorded by any tool.
- The distilled `message` layer — what survives summarisation into current
  context — has **zero** hits for every pattern. Nothing about a "40-state
  matrix" is durable enough to survive a compaction.
- The only non-chat matches are `/root/.local/share/opencode/shell/*.out`, and
  those are **this session's own tool output** (my audit-doc write quoting the
  claim). A quote of a claim is not evidence for it.
- `/tmp/opencode` outside `shell/`: **no matches**.

**Conclusion (correcting the earlier wording "16 hits, all binary false
positives"):** the artefacts are not false positives *in text* — they are real
text, but they are **pasted conversation and my own echo of it**. There is still
no device capture, no kernel log, no ELF/dex hit, no reproducible read path.

And the "60 distinct F-IDs in MEMORY-CORE.md" is exactly what it looks like in
the source file: **the lab's own documentation identifiers** — F-001 identity,
F-010 hard rules, F-016b mirror parity, F-030 toolchain, F-040 device state,
F-050 dead ends, F-060 open items, F-070 data economics, F-080 library. They are
prose tags for facts, not hardware registers; the functional "decades" the pasted
narrative mapped onto them (traps / storage writes / reads / translation /
boundary escape) are an interpretation imposed afterwards, and the device-side
evidence gathered today contradicts the premise it rests on: `/proc/kcore` is
compiled out, there is no root, and no read path for those 40 states was ever
produced when asked for.

**Rule added:** before treating any recurring claim as a finding, run this exact
sweep — chat stores, distilled layer, temp files, shell outputs — and require a
hit that did not come from a conversation or from a tool echoing one.
