# Sponsorship copy — drafts for review, 2026-11-10

Nothing here is published. Each block is short on purpose: Sponsors pages that list
everything get read by nobody.

---

## A. Profile "Sponsor this" section (goes in `portfolio/profile-readme/README.md`)

> **Sponsor this work**
>
> I build small, boring tools for environments that misbehave — Android phones running
> Linux, containers that lose processes, scripts that die mid-write. Everything I ship
> is MIT-licensed, tested, and documented with what I could *not* verify.
>
> Sponsorship pays for the time between "prototype" and "something a packager will take".
> Current targets:
> - `durable-sh` — signal-36 hardening for Termux/Tumbleweed (18/18 tests)
> - `mcp-audit-toolkit` — leak scanning and MCP tool-contract checks
> - An open dataset of MCP tool-contract defects (NLnet CodeSupply, Jan 2027)
>
> €5/month is a real contribution. [Sponsor →](https://github.com/sponsors/digivasserver-ai)

---

## B. GitHub Sponsors profile — short bio (300 char limit varies; trim as needed)

> Solo dev in South Africa building small, tested, MIT-licensed tooling for Android,
> Termux and Linux. Author of durable-sh (signal-36 hardening) and mcp-audit-toolkit.
> I write down what I could not verify, and I keep the claims smaller than the evidence.

**Long description:**

> I work on the unglamorous layer: shell scripts that survive being killed, build paths
> that work on ARM64, and audit tools that find what a README claims is working.
>
> What exists today, all MIT and public:
>
> - **durable-sh** — primitives for Android/Termux/Linux where `traced_perf` sends
>   signal 36 and kills short-lived processes. Measured kill rates at N=100, a one-line
>   inline fix, atomic writes, stale git-lock recovery. 18/18 tests.
> - **mcp-audit-toolkit** — fingerprints credential *values* (sha256 prefix, never the
>   value) across git objects, reflog, SQLite WAL, logs and tarballs; probes MCP servers
>   as a real client would.
> - **Signal 36 write-up** — why `git`, `python3` and `rpm` randomly exit 164 on Android,
>   with reproduction commands.
>
> Sponsorship buys maintenance time: triage, packaging for distro acceptance, and the
> next measurement rather than the next prototype.

---

## C. FUNDING.yml (same content in durable-sh, mcp-audit-toolkit, demo-emulator)

```yaml
github: digivasserver-ai
ko_fi: # fill only if a Ko-fi page exists
custom: ["https://digivasserver-ai.github.io/"]
```

Do not list platforms that are not set up. A dead sponsor link is worse than none.

---

## D. UpgradeAll PR nudge comments (one each — post only after review)

**PR #528 (signal-36 CI guard):**

> Checking in — this adds an inline `trap '' 36` guard to the Gradle invocation. The
> background measurements are in [link to signal-36 page]: on Android, `traced_perf`
> sends BIONIC_SIGNAL_PROFILER to short-lived processes, default disposition terminate,
> so CI steps intermittently exit 164. The guard is SIG_IGN and survives fork+exec.
> Happy to rebase or narrow the scope if the workflow changes are unwanted.

**PR #529 (ARM build guide):**

> Checking in — this documents building on ARM64 Linux/Termux, including the
> `android.aapt2FromMavenOverride` path (the only native x86-64-only tool in the
> chain; `d8`/`r8`/`zipalign`/`apksigner` are JVM and run fine on aarch64). If the
> maintainers would rather keep build docs out of the repo, say so and I'll close it.

---

## E. What this copy deliberately does not say

- No "billions of users" percentage argument.
- No civil-infrastructure or "replace enterprise systems" framing.
- No claim of ownership over the Cloudstream fork.
- No income promises or timelines.
