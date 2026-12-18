# microsoft/mxc — contribution fit for this lab (assessed 2026-12-18)

**MXC = Microsoft eXecution Container**: sandboxed execution of untrusted code
(model output, plugins, tools) on Windows/Linux/macOS; Rust core + TypeScript SDK;
MIT; 3,271 stars; repo created 2026-02-06, last push 2026-12-17. Page as pasted:
211 open issues / 45 PRs.

## Platform matrix (README)
- Windows x64/ARM64 — `processcontainer` (default), `windows_sandbox`, `wslc`,
  `microvm`, `hyperlight`, `isolation_session`
- **Linux x64/ARM64 — `bubblewrap` (default), `lxc`, `hyperlight`**
- macOS ARM64/x64 — `seatbelt`

## What this lab can and cannot do
- **Can build:** rustup stable `aarch64-unknown-linux-gnu` toolchain present.
- **Cannot run the Linux backends for real:** this is a proot, not a kernel.
  `/proc/self/uid_map` does not exist; `unshare -Ur` "succeeds" only because
  proot fakes `uid 0`; `bwrap --ro-bind / / true` rc=0 is equally unproven
  (same false-positive class as the fake `/proc/uptime`). No real user
  namespaces, no cgroups, no root → no containment behaviour can be validated
  here.

## Gate check (F-086: helps the project AND upstream doesn't have it)
- (2) fails naively: upstream already has active ARM64 work — `aarch64` issues
  8 total / 2 open; `arm64` 47. A generic "ARM64 support" PR would duplicate.
- (1) only plausible as: a specific aarch64 **build** breakage with a repro, or a
  docs correction. Both would be evidence-backed *from this environment*; runtime
  claims would not be.

## Process barriers (CONTRIBUTING.md)
- Microsoft **CLA** required before a PR counts.
- PR CI does **not** start automatically: a Microsoft employee must comment
  `/azp run`. An outside PR can sit with no CI.
- `/investigate` is maintainer/admin-only; `/investigate` output is one public
  comment (or a docs/test-only draft PR).
- Features need an agreed issue + approved design/API spec **before**
  implementation; tests required; docs-only edits exempt from runtime tests.
- Lockfiles must carry public `registry.npmjs.org` URLs + SHA-512 (internal 1ES
  feed normalization); rebase/squash/force-push discouraged once a PR is open.
- **Same credential wall as the other drafts:** our PAT has no upstream
  `Issues: write` (`addComment` denied 2026-12-18), so even a comment needs an
  owner-side PAT change.

## Verdict
Not a first contribution target. The lab can *build* aarch64 but cannot *run*
any MXC backend, so our strongest evidence rule (observe the consequence) cannot
be applied. If pursued later: clone → `cargo build --workspace` for
aarch64-unknown-linux-gnu → report only a concrete, reproducible build failure,
after checking the 2 open aarch64 issues do not already cover it.

## BUILD RESULT 2026-12-18 — rc=101, toolchain defect not MXC

`cargo build --release -p lxc` fails: `cannot produce proc-macro for clap_derive v4.6.1
as the target aarch64-unknown-linux-gnu does not support these crate types`.
Minimal repro (zero-dep proc-macro crate, `proc-macro=true`) fails identically:
this rustc 1.99.0 here cannot build proc-macro crates at all (host == target
aarch64-unknown-linux-gnu). Root cause INCONCLUSIVE. So X/build evidence is an
environment fault, not a reportable MXC bug.
