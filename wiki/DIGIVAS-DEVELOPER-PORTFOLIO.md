# Digivas — Developer Portfolio

Built 2026-11-23, updated 2026-12-15 from the lab's own evidence record. Every number below is `VERIFIED`
(re-runnable command given in §Evidence index), `RECORDED` (second-hand, tagged as such), or
`DEFECT`. Nothing here is estimated.

Deliberately excluded, per the house rules: credentials, provider endpoints, partner API paths,
session identifiers, operator/customer account numbers, and any other customer's data. Products
are described by generic function names, not by provider brand.

---

## 1. Who

**Digivas** — a South African township-retail technology practice, run by the owner ("JP",
owner-RECORDED) from a Samsung SM-S721B phone. Two hardware facts shape everything: the whole
studio is a single **aarch64 phone in a proot Linux container**, and the owner's device is also
the shop's point-of-sale terminal.

That constraint produced the practice: build real, production-grade software on hardware that was
never meant to run it, and prove it with evidence instead of claims.

## 2. What was built (VERIFIED)

| # | project | what it is | evidence tag |
|---|---|---|---|
| 1 | **Digivas Connect** — branded Android streaming app | Fork of an upstream open-source streaming client, rebranded with a documented design system (palette, glyph, applicationId), compiled on ARM where the upstream project does not support it | VERIFIED (BRAND.md + ARM build env) |
| 2 | **WhatsApp sales assistant** | Order-taking bot + authenticated local bridge on the linked WhatsApp Business companion link: numbered text menus, guided cart flow, YES-confirm before any commit, per-customer state, groups ignored, a dry-run outbound guard that logged instead of sending until the owner gave the go | VERIFIED (self-test PASS, 12 assertions) |
| 3 | **Kazang/flash VAS control plane** | A Model-Context-Protocol server (11 tools) and CLI over a VAS operator's product/execution API: catalogue browsing, wallet balance, allowlisted vend calls with a separate confirm step, plus an endpoint map derived from static analysis and live probing | VERIFIED (251 products / 19 categories captured live) |
| 4 | **Five reusable Android build patches** | Building a third-party ADB client on proot needed: a foojay daemon-toolchain file, the `gradlew` exec bit, an scrcpy submodule, an aarch64 AIDL shim (the build toolchain ships no ARM override for AIDL), and a heap reduction. Build completed in 12m 36s, rc=0, APK signed and checked | VERIFIED (SHA-256 + `apksigner` on file) |
| 5 | **Device-control MCP server** | JSON-RPC over Unix-socket + HTTP + stdio wrapping the phone's UI: accessibility snapshot (8s TTL, node-capped), tap/type/wake/launch, observe-vs-act gated by a flag file, with an audit log. Verified end-to-end against the device | VERIFIED |
| 6 | **AI memory layer v2** | A self-maintaining memory service on a 5-minute cycle with the guardrails written *in code*, not policy: fixed scope, rate limit, confidence floor, decency/PII/shape checks (card and ID Luhn, inline credentials, bearer/JWT), category whitelist, kill switch, append-only audit. Release deliberately held by the owner pending real corrections | VERIFIED (guardrails + refusal audit) |
| 7 | **WhatsApp Business API webhook** | Cloud API webhook handshake, raw-body HMAC validation, message-id idempotency, fast-ack queue, env-only secrets. Self-test plus live path verified | VERIFIED |
| 9 | **PureShell** — embeddable Android shell SDK (Apache-2.0) | A real `shell.c` (2,197 lines) + PTY/JNI bridge packaged as a frozen Kotlin facade (`run`/`runStreaming`/`runScript`/`openSession`) plus an emulator-backed session layer; dual bundled/system shell modes, no root/no proot/no GPL. SDK unified as single source of truth (demo `:app` dogfoods it), evidence gate with size+SHA-256 pins and single-source version checks, `ubuntu-24.04-arm` CI leg executing the shell logic, Maven Central pipeline wired to Sonatype's compatibility endpoint + manual handoff (upload itself pending owner secrets). | VERIFIED (`tools/verify_measurements.sh` green, conformance 18/18, differential 24/24, CI run 49620410206 green, `publishReleasePublicationToMavenLocal` + sample-on-published-coordinate builds) |
| 8 | **Reverse-engineering station** | Offline APK triage pipeline: badging, manifest/intent-filter decode, signature verification, archive layout, secret-shaped string sweep, dex→Java decompilation; plus full assessments of four third-party apps (a POS, an assistant overlay, a chat-gateway node, a remote-control app) | VERIFIED / RECORDED per doc |

## 3. Systems engineering (VERIFIED)

This is the part that separates a demo from an operation. The lab runs as a supervised fleet, not
as scripts someone forgot:

- **43 supervised long-lived services, 43/43 up** (measured 2026-12-15; two same-day in-house-relay restarts recovered OK within seconds) — storage mapper, relay
  watchers, health-checks heartbeat, WhatsApp bridge and feed, salesbot, VPN, nostr bus, gateway,
  AI memory layer, MCP servers, and more. Count is derived live from the supervisor's own table,
  never quoted from prose (that drift is a logged defect).
- **Self-healing authentication** — the VAS session re-authenticates itself from durable
  credentials with a 15-minute backoff and a lockout guard, instead of repeating a human ritual.
- **Two-mirror parity** — the knowledge base is mirrored to two private git remotes and reconciled
  after every sync; the parity check is a four-way `rev-list --count`, all zeros, not a prose line.
- **Process-hold hardening** — a Termux-side keeper plus a guard that watches the keeper itself,
  re-armed at OS boot, because one proot holds the whole fleet.
- **Measured data-call economics** drove the architecture: a local read is 0.37 ms versus 155 ms
  for an ADB round-trip and 6.1 s for a full package dump, so metadata is cached locally and never
  re-derived. Write costs the same as read, so caching is free in both directions.

## 4. Engineering discipline, quantified (VERIFIED)

| metric | value |
|---|---|
| commits in the knowledge repo (span 2026-09-30 → 2026-12-15) | **15 067** |
| wiki documents (topic-indexed, on-demand loadable) | **304** |
| numbered defects logged, ids unique | **50** |
| evidence-tagged VERIFIED lines in the playbook | **613** |
| supervised services up | **43 / 43** |
| PureShell conformance (harness / differential vs dash) | **18/18 · 24/24** (CI-proven logic; Android ELF lab/device-verified) |
| Android skills installed in the workspace | **25 Google skills** |
| project artifact folders under version control with SHA-256 notes | **24 folders / 906 MB** |
| recorded agent sessions (relay pump excluded) | **195** |

The defect log is the point. It records a supervisor that matched a *ptrace-stopped* process and
called it alive; a reviver that killed the thing it revived; two mirrors that silently diverged by
two commits; and a service count that was quoted as 10 while the live table held 31 (43 by 2026-12-15). Each has a
reproduction command and a fix. **The lab's memory is written so the next engineer — or the next
AI — cannot be gaslit by a stale page.**

## 5. Domain work

A township-counter retail operation, mapped end to end: 19 product families and 1119 catalogue
items captured live, with the fulfilment flow, fee schedule, wrong-reference handling, customer
language decoding ("lights out", "load airtime", "not settling"), and a 4-step inbound service
flow adapted for WhatsApp with hard constraints the lab enforces: never ask a customer for a PIN,
card, CVV, OTP or date of birth; money disputes escalate to the owner; product names stay generic.

Reverse engineering was used to *verify* that flow rather than trust documentation: endpoint
vendoring, confirmation semantics, response codes, and a before/after wallet snapshot harness for
the one movement that had conflicting documentation (the redeem direction is documented as
conflicting, not asserted, until a real redemption settles it).

## 6. Deliberately not claimed

- **Root access: absent.** `su` is unreachable; boot state is green with enforcing verity. Three
  root-manager APKs on the device are inert samples.
- **No completed sale.** The operator wallet stands at R0.00, so the end-to-end vending and
  redeem-direction measurements are blocked, not done.
- The third-party streaming fork is a *branding and build* exercise; upstream licensing terms are
  preserved and recorded.
- Contributed-back recognition (a 5-star rating the owner reports giving an upstream project) is
  tagged RECORDED because it happened on the owner's own account, where the lab cannot verify it.
- **PureShell is not yet on Maven Central** and its hosted APK is debug-signed (disclosed);
  the publish pipeline is wired and proven to `mavenLocal`, but the upload needs owner
  Portal/GPG secrets. On-device smoke test of the unified build is likewise pending.

## 7. Evidence index — re-verify everything

```bash
git -C /root/dev-lab-memory rev-list --count HEAD            # 15067 (2026-12-15)
/root/loop_watchdog.sh --status                              # 43/43 up (2026-12-15)
grep -c "VERIFIED 2026" /root/dev-lab-memory/PLAYBOOK.md     # 613
ls /root/dev-lab-memory/wiki/*.md | wc -l                    # 304
bash /root/pureshell/tools/verify_measurements.sh            # MEASUREMENTS VERIFIED (incl. SHA-256 pins)
gh -R digivasserver-ai/pureshell run list --workflow verify.yml --limit 1   # latest: success
git -C /root/dev-lab-memory rev-list --count origin/master..master   # 0 after sync (1 measured 2026-12-15 pre-sync; gitlab 0)
cat /root/artifacts/kazang/full_catalog_summary_20261122.txt         # live catalogue
/root/re_apk.sh <apk>                                        # offline triage pipeline
```