# DevLab Roles & Relay Function — The Small Team Model

**Version**: 1.0 | **Updated**: 2026-11-18 | **Concept**: Each tab/session = a role in a small team

---

## 1. The Team Analogy

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         DIGIVAS DEVLAB — THE TEAM                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   ┌──────────────┐     FIELD DATA      ┌──────────────┐     BUILDS      │
│   │  SALES REP   │ ◄──────────────────► │  MAIN BUILD  │ ◄──────────────► │
│   │  (Tab 1)     │   relay / escalate   │  (Tab 2)     │   patches /     │
│   └──────────────┘                      └──────────────┘   versions      │
│        │                                      ▲                      │
│        │ CUSTOMER                             │ INTEGRATION          │
│        ▼                                      │ DATA                 │
│   ┌──────────────┐                           │                      │
│   │  CUSTOMER    │                           │                      │
│   │  (WhatsApp)  │                           │                      │
│   └──────────────┘                           │                      │
│                                              │                      │
│        ▲                                      │                      │
│        │ PRODUCTS/SERVICES                    │                      │
│   ┌──────────────┐                           │                      │
│   │  DEVELOPER   │ ──────────────────────────┘                      │
│   │  (Prep/Maps) │   extracts from integration, maps products       │
│   └──────────────┘                                                   │
│                                                                             │
│   ┌──────────────┐     MAINTAINS REP      ┌──────────────┐               │
│   │  DEVLAB OPS  │ ◄─────────────────────► │  SUPERVISOR  │               │
│   │  (Watcher)   │   health / config       │  (TUI/Daemon)│               │
│   └──────────────┘                         └──────────────┘               │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Role Definitions

### 2.1 SALES REP (Customer-Facing Role)

**Activation**: Owner says `"sales mode"` → `sales-rep` agent loads

**Responsibilities**:
| Area | Duty |
|---|---|
| **Customer conversation** | Autonomous replies via WhatsApp bridge (`wasend`) |
| **Product knowledge** | Uses `KAZANG-PRODUCT-CATALOG.md` + `kazang menu` (when live) |
| **Order intake** | Clarify → confirm → escalate spend to owner |
| **Field management** | Detects gaps, reports to Main Build via relay |
| **Escalation** | Money/disputes/credentials → owner; technical gaps → Main Build |

**Orientation (On Hire)**:
1. Company preps: `SALES-REP-FIELD-GUIDE.md` + `KAZANG-PRODUCT-CATALOG.md`
2. DevLab provides: `THE-DIGIVAS-SALES-STORY.md` + `KAZANG-REAUTH.md` (blocker status)
3. Stack verified: Bridge + feed + nested server + supervisor TUI

**Relay Output** (to Main Build):
- Product gaps ("customer asked for X, not in catalog")
- Integration issues ("Ozow link not sending", "Kazang session expired")
- Feature requests ("customers want bulk airtime purchase")
- Bug reports ("receipt not delivering", "wrong amount charged")

---

### 2.2 MAIN BUILD MODE (Implementation Role)

**Agent**: `dev-unlimited` (default, always available)

**Responsibilities**:
| Area | Duty |
|---|---|
| **Build & Extract** | ARM builds (Digivas Connect, Cloudstream), APK triage, RE |
| **Implement** | New features, bug fixes, pipeline automation |
| **Version Management** | Pull versions together, tag, release, rollback |
| **Patch & Debug** | Signal-36 hardening, ADB keepalive, memory_sync fixes |
| **Evolve** | Architecture migrations (watchdog → supervisor), new integrations |

**Input from Sales Rep** (via relay):
- Prioritized field gaps (what customers actually need)
- Integration pain points (what breaks in production)
- Feature requests with real usage context

**Output to Sales Rep**:
- Fixed/improved products (new APKs, updated CLI, patched flows)
- New capabilities (new Kazang product support, Ozow flow fixes)
- Updated catalog/docs (when integration data changes)

---

### 2.3 DEVELOPER (Product/Integration Mapping Role)

**Not a persistent tab** — a **function** performed by Main Build when needed

**Responsibilities**:
| Task | Source | Output |
|---|---|---|
| **Map Kazang products** | `kazang menu` + `productMenu` API + Phoenix APK (jadx) | `KAZANG-PRODUCT-CATALOG.md` (internal) |
| **Map Ozow flow** | Phoenix APK (jadx) + live backend probes | `SALES-SYSTEM-UNIFICATION.md` §42+ |
| **Map customer language** | WhatsApp benchmark + INBOX + support portal | `CUSTOMER-LANGUAGE-*.md` |
| **Map device capabilities** | ADB probes + `android_ctl.sh` + `list_apps.sh` | `APP-REGISTRY.md`, `ANDROID-INSTALLED-APPS.md` |

**Key Principle**: **Developer extracts from integration → maps products/uses → Sales Rep consumes mapped docs**. Sales Rep never hits raw APIs or backend endpoints.

---

### 2.4 DEVLAB OPS (Infrastructure Role)

**Persistent**: `loop_watchdog.sh` (29 services @ 2026-11-19 — derive with `--status`) + `devlab_supervisor` (TUI/daemon)

**Responsibilities**:
| Area | Duty |
|---|---|
| **Supervision** | All 29 services healthy @ 2026-11-19 (heartbeat 15s; derive count from `--status`) |
| **Boot Recovery** | Termux:Boot → devlab_keepalive → devlab_ensure_stack |
| **Signal-36 Hardening** | `trap '' 36`, atomic writes, batch probes, parent-shell retries |
| **Mirror Parity** | GitHub = GitLab at same commit (`--push-only` reconcile) |
| **Memory Layer** | `ai_memory_layer_v2.py` (5-min cycle, guardrails, hourly commit) |
| **Storage Mapping** | 30-min scan → `storage_map.db` → `STORAGE_MAP.md` + `MASTER_MAP.md` |

**Relay Function**: Exposes health via TUI (4 tabs) + Unix socket → Main Build / Sales Rep can query status.

---

## 3. Relay Protocol (Inter-Role Communication)

### 3.1 Sales Rep → Main Build (Field → Factory)

**Channel**: INBOX.md (append-only sections) + `audit.jsonl` structured events

**Format**:
```markdown
## FIELD RELAY — <timestamp> — Sales Rep → Main Build

**Type**: GAP | BUG | FEATURE | INTEGRATION_ISSUE
**Priority**: HIGH | MEDIUM | LOW
**Customer Impact**: <description>
**Details**: <what happened, what's missing, what broke>
**Suggested Fix**: <if known>
**Blocker**: <yes/no — e.g., Kazang session expired>
```

**Example**:
```markdown
## FIELD RELAY — 2026-11-18T14:30:00Z — Sales Rep → Main Build

**Type**: INTEGRATION_ISSUE
**Priority**: HIGH
**Customer Impact**: 3 customers tried Betway R30, Ozow link sent but payment not reflecting in Kazang wallet
**Details**: `kazang loadfunds` 2-step flow completes (confirmation_number + SMS sent), but `kazang session` balance stays R0.01 after customer pays. No webhook on our side (Kazang auto-tops wallet).
**Suggested Fix**: Add balance-poll detection after loadfunds; verify Kazang auto-credit timing.
**Blocker**: Kazang session expired (response_code 8) — need re-auth first.
```

---

### 3.2 Main Build → Sales Rep (Factory → Field)

**Channel**: INBOX.md + updated wiki docs + TUI notification

**Format**:
```markdown
## BUILD RELAY — <timestamp> — Main Build → Sales Rep

**Type**: FIX | FEATURE | DOCS_UPDATE | CAPABILITY
**Deployed**: <commit/tag/APK path>
**What Changed**: <summary>
**Sales Impact**: <what rep can now do/say>
**Action Required**: <update catalog? new command? test flow?>
```

**Example**:
```markdown
## BUILD RELAY — 2026-11-18T15:45:00Z — Main Build → Sales Rep

**Type**: FIX
**Deployed**: commit `a1b2c3d` (tag `sales-fix-20261118-1`)
**What Changed**: `kazang loadfunds` now polls `kazang session` balance for 60s after step 2; logs balance delta; prints "WALLET TOPUP CONFIRMED +R50.00" when detected.
**Sales Impact**: Rep can now tell customer "payment received, wallet topped up" with confidence. No more "wait and see".
**Action Required**: Test with placeholder number; update SALES-REP-FIELD-GUIDE.md §4 flow.
```

---

### 3.3 DevLab Ops → All (Infrastructure Status)

**Channel**: TUI (4 tabs) + `devlab-ctl` + `loop_watchdog.sh --status`

**Real-time**: Supervisor socket `/run/devlab-supervisor.sock` → `{"cmd":"status_all"}`

**Periodic**: `MASTER_MAP.md` (auto-regenerated every 30 min)

---

## 4. Document Ownership Matrix

| Document | Owner Role | Updated By | Consumed By |
|---|---|---|---|
| `SALES-REP-FIELD-GUIDE.md` | **Sales Rep** | Main Build (when flow changes) | Sales Rep (daily) |
| `KAZANG-PRODUCT-CATALOG.md` | **Developer** | Main Build (after integration extract) | Sales Rep (reference) |
| `THE-DIGIVAS-SALES-STORY.md` | **Sales Rep** | Main Build (narrative evolution) | Sales Rep (orientation) |
| `SALES-SYSTEM-UNIFICATION.md` | **Main Build** | Main Build | Sales Rep + DevLab Ops |
| `KAZANG-REAUTH.md` | **DevLab Ops** | Main Build (when CLI changes) | Sales Rep (blocker status) |
| `CUSTOMER-LANGUAGE-*.md` | **Developer** | Main Build | Sales Rep (decoding) |
| `DEVLAB-TUI.md` | **DevLab Ops** | Main Build | All (console reference) |
| `DEVLAB-CONTACT-AND-STRUCTURE.md` | **DevLab Ops** | Main Build | All (onboarding) |
| `MASTER_MAP.md` | **DevLab Ops** | Auto (map_storage_loop) | All (system state) |
| `MEMORY.md` / `MEMORY-CORE.md` | **DevLab Ops** | AI Memory Layer + Main Build | All (long-term) |

---

## 5. Onboarding Flow (New Sales Rep Hire)

```mermaid
sequenceDiagram
    participant Owner
    participant DevLabOps
    participant Developer
    participant MainBuild
    participant SalesRep

    Owner->>DevLabOps: "Hire sales rep" (activate mode)
    DevLabOps->>SalesRep: Load orientation docs (4 core)
    DevLabOps->>SalesRep: Verify stack health (bridge, feed, TUI)
    Developer->>MainBuild: Extract integration data (Kazang/Ozow/API)
    MainBuild->>Developer: Map products → KAZANG-PRODUCT-CATALOG.md
    MainBuild->>SalesRep: Deliver mapped catalog + field guide
    SalesRep->>Customer: First conversation (autonomous reply)
    Customer->>SalesRep: Order / question
    SalesRep->>MainBuild: FIELD RELAY (gap/bug/feature)
    MainBuild->>SalesRep: BUILD RELAY (fix/feature/docs)
    DevLabOps->>All: MASTER_MAP.md + TUI health (continuous)
```

---

## 6. Relay Commands (Quick Reference)

### Sales Rep → Main Build
```bash
# Append FIELD RELAY to INBOX.md (manual or scripted)
cat >> /root/dev-lab-memory/INBOX.md <<'EOF'
## FIELD RELAY — $(date -u +%Y-%m-%dT%H:%M:%SZ) — Sales Rep → Main Build
**Type**: GAP
**Priority**: HIGH
**Customer Impact**: ...
**Details**: ...
**Blocker**: ...
EOF
```

### Main Build → Sales Rep
```bash
# Append BUILD RELAY to INBOX.md
cat >> /root/dev-lab-memory/INBOX.md <<'EOF'
## BUILD RELAY — $(date -u +%Y-%m-%dT%H:%M:%SZ) — Main Build → Sales Rep
**Type**: FIX
**Deployed**: commit abc1234
**What Changed**: ...
**Sales Impact**: ...
**Action Required**: ...
EOF
```

### Query Infrastructure Health
```bash
# Supervisor status (all services)
echo '{"cmd":"status_all"}' | socat - UNIX-CONNECT:/run/devlab-supervisor.sock

# Watchdog status (29 services @ 2026-11-19)
/root/loop_watchdog.sh --status

# Quick health
/root/devlab-ctl status_all
```

---

## 7. Current State (2026-11-18)

| Role | Status | Blocker |
|---|---|---|
| **Sales Rep** | Oriented, docs loaded, stack verified | Kazang session expired (response_code 8) |
| **Main Build** | Active (dev-unlimited), supervisor+TUI built | — |
| **Developer** | Function ready (jadx/apktool present) | Needs Kazang re-auth for live catalog extract |
| **DevLab Ops** | 22/22 watchdog up, supervisor watchdog-only | Supervisor guard refuses watchdog-owned services |

**Held Orders** (awaiting Sales Rep → Main Build → Owner):
- R30 betting voucher (Betway) — needs re-auth + owner go + 18+ gate
- R4 1Voucher — needs re-auth + owner go

---

## 8. Evolution Path

| Phase | Trigger | Change |
|---|---|---|
| **1. Current** | — | Sales Rep oriented; Main Build builds; DevLab Ops supervises |
| **2. Kazang Re-auth** | Owner runs `kazang_reauth.sh` | Developer extracts live catalog → Main Build maps → Sales Rep gets live products |
| **3. Supervisor Migration** | Main Build decides | Move 1 service from watchdog → supervisor (start with `devlab-init`) |
| **4. Salesbot v2** | Main Build implements | Enable `replies_enabled:true` + wire sales-ledger endpoint |
| **5. Full Relay Automation** | Volume demands | Scripted FIELD/BUILD RELAY with tags, priorities, auto-TUI notifications |

---

## 9. Principles (From MEMORY-CORE)

- **F-012**: Never bluff — every relay claim tagged VERIFIED/RECORDED/DEFECT
- **F-018**: Data-location rule — relay in INBOX.md (durable), health in TUI (ephemeral)
- **F-019**: Sales Rep autonomy — reply is the job; spend is owner-gated
- **Signal-36**: All relay scripts `trap '' 36`; atomic writes; parent-shell retries
- **Mirror Parity**: Both Git remotes at same commit before declaring "deployed"

---

**End of Document** — This defines the team, the roles, the relay, and the evolution. Update via `memory sync` when roles shift.