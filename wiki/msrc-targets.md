# MSRC and security research — where your environment is an advantage

Prepared 2026-10-06. Every repo named here is a **hypothesis to test**, not a
finding. I have not read MSRC's per-programme scope pages, and scope is the
thing that gets reports rejected. Read scope first, always.

## Why this channel and not the others

Microsoft paid **$20M to 562 researchers across 64 countries** in the year to
July 2026 (MSRC year-in-review, Aug 2026) — 15 programmes, 2,531 eligible
reports, and it is still growing. It did **not** freeze.

That last point is the whole strategy. On **1 Oct 2026** Google suspended
submissions to its Open Source VRP because invalid AI-generated reports
overwhelmed reviewers; curl's HackerOne programme ended earlier in 2026 for the
same reason. The market's response to agent-generated findings is to close
programmes. So the surviving edge is *depth in one environment*, not breadth.

## The edge you actually have

Your primary workspace is an **aarch64 openSUSE Tumbleweed proot on Android: no
systemd, no display server, several coreutils absent.** Most security
researchers test on a full desktop, a laptop, or a Docker container that is
still a Debian-family userland with a package manager and `/proc` mounted the
way they expect.

Bugs that only reproduce on a minimal or unusual userland are:
- hard-coded paths from another distribution
- binaries assumed present but absent from minimal images
- process/namespace assumptions that fail without systemd or cgroups
- arch-specific issues (`aarch64`, alignment, endianness-neutral assumptions)
- `/proc`, `/sys`, `/run` layout differences

These go unreported, which means they are not already-known/duplicates, which is
the single most common reason a report gets closed. Your README already states
this; the discipline is to turn it into reports.

## Candidate classes to investigate (hypotheses)

Ranked by how much minimal-container breakage each one carries. **None of this
is verified as in-scope or buggy.**

| Class | Why minimal containers break it | Check first |
|---|---|---|
| PowerShell on Linux | Cross-platform path resolution, `/proc` reads, `Systemd`/cgroup detection, terminal assumptions | MSRC PowerShell programme scope |
| .NET runtime | Native library discovery, `DOTNET_ROOT`, ICU/NLS probing, signal handling without systemd | MSRC .NET scope |
| WSL | Tightly coupled to a specific kernel/userspace contract; your proot is adjacent to that problem domain | MSRC WSL scope |
| VS Code server / code-server | Resolution on headless installs, no-display paths | MSRC VS Code scope |
| Azure CLI / az | Python dependency probing, credential-chain filesystem assumptions | MSRC Azure scope |
| WMI / management agents | Assumes a service manager and an init system | probably out of scope — check |

MSRC does not publish one bounty list. Scope lives on each programme's page,
with explicit in-scope and out-of-scope asset lists. Pull those first; a
technically perfect report on an out-of-scope asset pays nothing.

## The method that already works for you

You have run this exact process once and it produced three PRs and a 253-test
suite. It is the right shape for a bounty submission too:

1. **Reproduce on the real platform**, not in a container that mimics it.
2. **Cross-check against independent ground truth** — `rpm -ql`, `/proc/uptime`,
   `df`, `zypper info`. Not the tool's own output.
3. **Write the failing test first.** A report with a red test attached is
   triaged; a report without one is queued.
4. **State the impact in the maintainer's terms**: what breaks for the user, on
   which platform, under which configuration.
5. **Respect the disclosure path** in the repo's SECURITY.md. Never report a
   live vulnerability through a public issue.

## The rule that keeps this channel open

Every programme that closed in 2026 closed because of *invalid* submissions.
Volume is the enemy here, and it is the natural output of an agent-driven lab.

- One hypothesis, one reproduction, one report. If it does not reproduce, it is
  discarded, not rephrased into something that might.
- No severity inflation. A tool that always throws is a bug. Reserve "security"
  for genuine impact on confidentiality, integrity or availability — inflating
  correctness bugs into CVEs is what your own METHODOLOGY.md forbids, and it is
  also what gets programmes shut.
- Cite the upstream issue if one exists, and say so. Duplicates are worse than
  misses.

## Ordering, honestly

| Channel | $/hour | Status | Why |
|---|---|---|---|
| MCP audit service | highest | built, needs leads | Buyer has a budget and a deadline |
| MSRC / security research | high, lumpy | open, not started | Real payouts; needs depth, not spray |
| NLnet CodeSupply, 3 Nov | €5–50k lump | 28 days | One proposal; see `grants-2026-11.md` |
| Algora / Opire paid issues | $20–200 | live | Grind. Never the main course |
| GitHub Sponsors | near zero today | pending approval | Tip jar |

The audit service out-earns all of these per hour. Everything on this page is
what to do with the capacity that is not going into it.