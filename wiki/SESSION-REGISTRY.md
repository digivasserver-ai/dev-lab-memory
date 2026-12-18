# Session Registry — session id IS the role's identity

**Generated**: 2026-12-18T00:30:30Z by `/root/session_registry.py` (do not hand-edit)
**Owner directive 2026-11-18**: every session must know which id is which role, and where messages flow (WhatsApp -> Sales Rep).

## Flow endpoints

| endpoint | value | note |
|---|---|---|
| `whatsapp_inbound_target` | `ses_e05a4e30affe5izYMQVi1CgY1G` | WhatsApp 1:1 DMs land in this session (owner directive 2026-11-18) |
| `whatsapp_business_user` | `27641725210` | linked WhatsApp Business number (companion device) |
| `whatsapp_bridge` | `http://127.0.0.1:8787` | whatsapp serve HTTP bridge (Bearer token file) |
| `whatsapp_feed` | `/root/whatsapp_feed.py --mode rep` | injector: bridge -> session prompt, --mode rep |
| `inhouse_relay` | `http://127.0.0.1:8390` | internal agent bus: POST /message, GET /messages?after_rowid=N |
| `inhouse_producer` | `/root/inhouse-send <text> [source] [channel] [target-session]` | how to post into the relay |
| `opencode_main` | `http://127.0.0.1:49374` | main OpenCode server (holds the sales-rep agent) |
| `opencode_nested_sales_desk` | `http://127.0.0.1:49375` | isolated desk (defines sales-desk only, no sales-rep) |
| `webhook_runner` | `http://127.0.0.1:8322` | script runner :8323 |
| `build_mode_session` | `ses_e11f60ab2ffeLSE9bTWVAtWW8b` | build tab - product mapping, catalog, patches |
| `plan_mode_session` | `ses_e11dd62a2ffe9Bsag46RBPQc2g` | plan tab - designs, research, doc generation |
| `field_manager_session` | `ses_e11e0f579ffeKjJlX7xuydJyEY` | field manager - relay/flow supervision, ops answers |
| `owner_tui_session` | `ses_e157920e5ffez18XptiQmXZE6Q` | owner's TUI - final authority, spend approval |
| `kazang_status` | `RE-AUTHENTICATED 2026-11-22 (response_code 0) - live session_uuid 4d9c8fcd-673a-4afb-831f-79624ffbbd29; catalog 251 products / 19 categories; balance R0.00. Auto-reauth supervised via /root/bin/kazang_autoauth.sh (devlab_watch periodic init loop). Vend only when balance actually rises.` | live supply status the rep must respect |
| `admin_session` | `ses_e0c74053affembtDhw1z6P3Ty8` |  |

## Registered sessions

| session id | role | label | owns | updated |
|---|---|---|---|---|
| `ses_e11dd62a2ffe9Bsag46RBPQc2g` | admin | Admin tab (previous relay emitter) | admin tasks, research, doc generation, socials, orchestration | 2026-11-19T11:26:18Z |
| `ses_e0c74053affembtDhw1z6P3Ty8` | admin | Admin relay session (current, owner-designated 2026-11-19) | admin tasks, research, doc generation, socials, brand awareness, orchestration, in-house relay | 2026-11-19T11:26:18Z |
| `ses_dcd4fdfc8ffeOcDvlun4p6naDT` | android | Android device/RE tab | device probes, APK triage, packed settings decode, library base | 2026-12-01T19:28:18Z |
| `ses_e11f60ab2ffeLSE9bTWVAtWW8b` | build | Main Build (build-mode tab) | builds, APK triage, product mapping, catalog, prescriptions | 2026-11-18T13:56:20Z |
| `ses_e11abce9bffeO8XtmyMpINEG2F` | build | Build (Greeting tab, older) |  | 2026-11-18T13:59:18Z |
| `ses_de1e86cfeffealKkRqvoqbJVkI` | build | Continuity Build (V3 + Sentinel T-10) | V3 integrity fixes A-G, Sentinel T-10 heartbeat chain + refinement, continuity docs | 2026-11-28T19:11:51Z |
| `ses_e11e0f579ffeKjJlX7xuydJyEY` | ops | Field Manager (relay/flow supervision) | relay routing, healthchecks, flow endpoints, ops answers, docs | 2026-11-18T13:56:13Z |
| `ses_e157920e5ffez18XptiQmXZE6Q` | owner | Owner TUI (final authority) | spend approval, policy, credentials | 2026-11-18T13:59:17Z |
| `ses_e11e06607ffeUkwIvLAobawTSZ` | sales | sales-rep-active | whatsapp relay replies, order intake, customer conversation | 2026-11-21T05:29:59Z |
| `ses_e14599f49ffeBjpTdeFcPP0ppr` | sales | Nested sales desk (post 2026-12-02 restart) -- ACTIVE sender | whatsapp relay replies, order intake | 2026-12-02T09:59:22Z |
| `ses_e11f43bbfffeX4m1Vq6aJg6leu` | sales | Sales (Greeting tab, older) |  | 2026-11-18T13:59:18Z |
| `ses_e05a4e30affe5izYMQVi1CgY1G` | sales | Sales Rep (customer-facing) — ACTIVE | whatsapp relay replies, order intake, customer conversation | 2026-11-20T19:15:54Z |
| `ses_dc988d1e6ffeAQ7HaJ31TiCEVy` | security-research | Samsung security + Android bug bounties |  | 2026-12-05T03:32:54Z |

## Rules

- A session's id is its identity: `echo $OPENCODE_SESSION_ID`.
- Unregistered = no role. Register before taking work.
- No credentials in this file (F-015); roles and endpoints only.
- Every role ANSWERS relay messages; an unanswered relay stalls a customer.
- Regenerate with `session_registry.py refresh`; supervised hourly (watchdog service).
