# LORA-TRAILCAM-SENTINEL-PATH — from concept sketch to gated proof (2026-11-29)

**Status: DESIGN PATH. Nothing prototyped. No hardware bought. No field claim.**
This concept recurs in `INBOX.md` (2026-11-28, three separate relays: lines ~1912–1941,
~2055–2076, ~2313–2345) and has never landed as a prototype, a hardware spec, or a
decision. The owner's words each time: *"LoRa AI surveillance for trail cams/hunters
using old phone hardware"*, *"AI memory service latency devices for trail cams/hunters"*.
This doc converts the sketch into a path with honest gates so a fresh session does not
restart from zero.

---

## 0. Evidence tags (read before trusting anything here)

| Item | Tag | Basis |
|---|---|---|
| Sentinel T-10 chain works on the desk | **VERIFIED 2026-11-29** | `heartbeat.py verify` OK on **2355** live events; `status` PINNED node 10 s / hub 60 s; real V3 cycle 598 witness; 5 signed reboot gaps (`sentinel_t10/README.md`) |
| V3 memory scheduler + hash chain | **VERIFIED 2026-11-28** | `wiki/AI-MEMORY-V3.md`, round-robin default, 12/12 + fresh-eyes fixes |
| Coverage is a *temporal* claim; silence must be signed | **RECORDED (design)** | `SENTINEL-COVERAGE-AND-CONTINUITY.md` §B1–B5 |
| LoRa as the transport for this | **RECORDED concept, UNVERIFIED feasibility** | owner relays only; no radio ever bench-tested here |
| 5 old phones, no working display | **RECORDED, owner-confirmed** | `wiki/USB-INDEX.md`; MTP + CDC ACM only, no ADB endpoint, proot cannot open `/dev/bus/usb` |
| Flasher route closed | **VERIFIED 2026-11-29** | `wiki/USB-INDEX.md`: OPxFlasher + universal-flasher both cannot serve Exynos SM-S721B |
| No LoRa radios / field-node hardware in the lab | **VERIFIED absence (searched)** | grep across wiki/plan found only "LoRA" = low-rank model adaptation, not LoRa radio |
| Field premise (power, SD wear, weather, 10 s interval) | **UNMEASURED** | T-20 BLOCKED on B6/B7 |

---

## 1. The reframe that makes this tractable

**LoRa is not the image plane. It is the continuity plane.**

A trailcam image is hundreds of KB to MB; LoRa is kilobits/sec with duty-cycle limits.
Trying to push pictures over LoRa is the wrong problem. But the thing this lab has
already built — the *heartbeat/continuity chain* — is tiny, and is exactly what LoRa is
good at: a 10 s `hb` event, a signed `gap`, a last-seen witness.

So the old phones split cleanly into three planes:

| Plane | Carries | Runs on | Status |
|---|---|---|---|
| **Image/data** | stills, short clips | phone-local SD (never over LoRa) | conventional trailcam, off-the-shelf |
| **Continuity/control** (`hb`/`gap`/`seen`) | liveness, camera state, power, disk, commands | **LoRa** (node→hub), LTE (hub→cloud) | T-10 payload already defined; transport unverified |
| **AI memory** | observation → V3 cycle → Merkle digest | on-device, CPU | V3/T-10 already built and desk-proven |

The differentiator is therefore **not** "another trailcam". It is claim 3 of the coverage
doc: *"we were watching continuously, and here is the exact interval we were not."*
An insurer, a court, or a farmer with stolen livestock needs that and almost nobody sells
it. The old phones become **witness nodes**, not cameras — the camera is commodity, the
witness is the product.

Static cameras are exempt from the rosette coverage maths (`SENTINEL-COVERAGE...` §A);
rosette applies only to panning/PTZ nodes. So a fixed trailcam node needs none of that
scheduling complexity — another reason this is cheaper than it sounds.

---

## 2. Path (phased, each with a gate — nothing spends without a decision)

### Phase 0 — Desk continuity proof — ✅ DONE (2026-11-29)
T-10 proves the chain, gap detector and V3 mutual witness over 2355 real events on the
supervised desk stack. This is the foundation the whole concept rests on; it exists.
*Honest boundary:* desk proof, not field proof. T-04's 10 s interval is a target, not a
field measurement.

### Phase 1 — Local two-node simulation — NO RADIO, NO SPEND (next tractable step)
Prove the LoRa message contract **without buying hardware**:
- Map T-10 `hb`/`gap`/`seen` events onto a minimal LoRa-sized payload (target: one short
  frame per beat — the existing `v3`/`seen` payloads already fit).
- Run two local processes (node + hub) over a Unix/TCP socket instead of a radio — the
  same pattern as `pybridge.py` and `device_control_mcp.py`. Hub witnesses node; node
  witnesses V3 cycle, exactly as the live DB does today.
- Deliverable: a schema doc + a bounded local simulation whose output verifies with
  `heartbeat.py verify`. **No claim about radio range, power, or field behaviour.**
- Gate: this is pure local computation, within the no-spend / read-only boundary.

### Phase 2 — Measure the two real blocks on the lab phone — B6/B7
T-20 is blocked because two numbers have never been measured:
- **B6 — heartbeat power cost**: measure battery drain from a controlled 10 s-beat
  window on the SM-S721B (adb `dumpsys battery` over time; no root).
- **B7 — SD write amplification**: measure how much the hash-chained log actually adds
  to storage per day at that cadence.
Both are measurable on the device already in the lab, **without field deployment and
without buying anything**. Closing them is a prerequisite for any hardware decision.

### Phase 3 — One-node bench rig — HARDWARE DECISION (spend gate)
One old phone + one cheap LoRa module (SX1276/RFM95 class is the conventional choice).
**Not an action now**: it needs a hardware purchase, which is gated. The flasher route is
closed (`USB-INDEX.md`), and the screenless phones still have no ADB endpoint — so the
rig should be planned around a phone that *is* reachable, not worked around by
unlocking/flashing a screenless one. If no reachable node exists, Phase 3 stays BLOCKED.

### Phase 4 — Field trial = T-20 proper — BLOCKED on B6/B7 + hardware
One node, one pouch, one week outdoors. Still the gate that decides whether the premise
survives contact with a farm. Nothing above it matters if it fails.

### Phase 5 — Productisation gates (before any customer claim)
- **Legal/privacy**: trailcam/hunting and surveillance law is jurisdiction-specific
  (consent, recording notices, data retention). This is a real deployment gate, not a
  footnote — record it as such, do not hand-wave it.
- **Rule 13**: only generic product names to customers; no invented prices or coverage
  guarantees. An uptime number is meaningless unless the downtime is enumerable — the
  chain is what makes that honest.
- **Fulfilment before spend**: mirror the sales-side discipline; no claim the stack
  cannot back with evidence.

---

## 3. Hard boundaries (carry forward, never relax inside this path)

- No spend, no purchase, no PII, no cloud inference (owner constraints).
- Device work read-only: no `flash`, `unlock`, `root`, debloat, restore, repartition, format,
  or destructive fastboot on the screenless phones (V2 intake guardrails; `USB-INDEX.md`).
- Do not present any of this as proven or product-ready. Only Phase 0 is VERIFIED, and it
  is desk proof.
- Do not re-clone a third flasher, and do not repeat UI/pairing instructions for a device
  with no display.
- Scripts use `trap '' 36`; writes are atomic (`tmp` + `os.replace`).

## 4. Immediate next move

Phase 1 (local two-node simulation of the LoRa-sized continuity payload) is the only
step that is both tractable now and advances the open proof gates. Phase 2 (B6/B7
measurement) can run in parallel on the reachable lab phone. Phases 3–5 wait on a
hardware decision and the field trial.

**One-line summary:** the old phones are witness nodes, LoRa carries the heartbeat not
the picture, the product is provable continuous coverage, and the desk proof already
exists — what is missing is the field measurement and a hardware decision, both gated.
