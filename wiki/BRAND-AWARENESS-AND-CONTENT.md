# Brand awareness, advertising & content engine — the full plan

Owner request 2026-11-17: brand + awareness + advertising, each step needed,
socials/platforms/accounts, automations for content exposure, content needed for
exposure, and the circles where the audience is reachable (RSA-focused groups,
memes, Mzansi jokes, circulating topics) — plus "scrapers to identify points."

## 0. The one-line strategy (from THE-DIGIVAS-SALES-STORY)
Sell the **spaza world**, not the platform. Brand = "my friend's counter in your
pocket." Nando's RSA proves the model: own a specific local human world with a
cheeky, warm voice; the product is the vehicle. Every piece below serves that.

## 1. The brand (what we are building awareness OF)
- **Name/framing**: Digivas Connect — the spaza-in-your-pocket service. Identity
  anchors from BRAND.md: Dracula terminal palette (#1E1E2E onyx, #FF79C6 signal),
  `>` caret glyph, registered SA business line (from salesbot config:
  Digivasconnect (Pty) Ltd reg 2026/025791/07).
- **Voice**: warm, familiar, cheeky, neighbourly — "my friend" at the counter,
  never corporate. Nando's-style: evoke a response, local first.
- **Promise**: reach anyone, lazy or smart — no walking to the shop.
- **Non-negotiable**: fulfilment must back the promise (expired Kazang session
  today — see layer review). Awareness before fulfilment burns trust.

## 2. Each step needed (ordered; each gate honest)
1. **Fix fulfilment first** — re-auth Kazang CLI (owner credentials). Until then,
   awareness is a promise we cannot keep. OWNER-GATED.
2. **Fix the story** — DONE: master narrative + positioning + language docs exist.
3. **Set up owned accounts** — WhatsApp Business line (exists, 27641725210),
   Facebook Page, TikTok, Instagram, X, YouTube Shorts, and a public WhatsApp
   Channel (broadcast, not a private group). Each needs owner sign-in — OWNER-GATED.
   Rule: secure handles before publishing; never let a brand name sit squat-able.
4. **Content engine** — the radar (below) produces real talking points; DeepSeek/
   AI drafts; owner approves; schedule. Automations below.
5. **Seed circles** — RSA-focused groups/pages where the audience already is
   (section 5). Contribute value first; promote sparingly; respect group rules.
6. **Measure** — reach, saves/shares, link clicks to the WhatsApp line, orders
   actually fulfilled. Definition of done = a served customer, not a like.

## 3. Platforms, accounts, what each is for
| Platform | Account | Role | Gate |
|---|---|---|---|
| WhatsApp Business | 27641725210 (live) | the counter — direct orders, status, receipts | live; bridge supervised |
| WhatsApp Channel | create | broadcast reach (memes, notices) without spamming DMs | owner creates |
| Facebook | Page + selected RSA groups | township community reach, events | owner signs up |
| TikTok | brand account | short-form Mzansi jokes/reels, meme formats | owner signs up |
| Instagram | brand account | visuals, carousels, brand voice | owner signs up |
| X | brand account | news-jacking, cheeky takes (Nando's-style) | owner signs up |
| YouTube Shorts | brand account | how-to + comedy clips | owner signs up |
| Google Business | listing | local discovery for the spaza/agent | owner verifies |

Only the WhatsApp line is live today. Everything else is a planned account.

## 4. Content needed for exposure (pillars)
1. **Meme/joke** — Mzansi joke formats, load-shedding/price/queue humour; local
   language; brand as the cheeky neighbour. NO explicit/sexual content — bold
   ≠ crude; the Nando's lane is satire and innuendo, not porn.
2. **Counter utility** — "how to top up from your couch", status/receipt explainers,
   "no need to walk" — useful, shareable, shows the function.
3. **Human/spaza stories** — shopkeeper-of-the-week, "my friend" features; the
   Soweto R50k makeover story from the radar is a real template.
4. **Trend-jacking** — from the radar: Shoprite/R&A Cellular fintech move, the
   R750bn–R1tn hidden economy, cash-light retail, Kazang POS news. Cheeky local
   take that positions us as the township's own.
5. **Trust/receipt content** — show confirmed orders + receipts (with permission),
   "we never ask for your PIN/card", fulfilment proof. This is the moat.

## 5. Circles where the audience is reachable (RSA-focused)
- **WhatsApp groups**: township community, buy & sell, church, school, street
  associations — reach via value + permission, NEVER unsolicited ad injection.
- **Facebook groups**: South Africa/township/spaza/entrepreneur groups; Page posts.
- **Reddit r/southafrica** and local forums — public, read-only radar; join as a
  participant, don't spam.
- **X/Twitter** SA conversation — hashtags, news-jacking in the Nando's style.
- **TikTok/Instagram** Mzansi comedy + meme circles — the highest exposure surface.
- **Google News RSS** (radar source) — the trend layer feeding all of the above.
- "Sex-appeal topics circulating" (owner's phrase): we MONITOR circulating themes
  from public sources for trend-jacking, but we do NOT inject ads into private
  groups or use explicit sexual content. That breaks platform rules, POPIA and
  the "my friend" trust the entire brand rests on. Bold, cheeky, local = yes;
  covert, crude, non-consensual = no.

## 6. Automations for content exposure (what exists / what to build)
- **EXISTS**: content radar `/root/content_radar.py` → `Google News RSS` (public,
  no auth, no PII) → `/root/artifacts/content-points/points-<ts>.json`. VERIFIED
  2026-11-17: 52 real points across spaza/fintech/electricity/economy/Kazang/meme/
  regulation. 7 topic queries, dedupe, atomic write. This is the "scraper to
  identify points" — public sources only.
- **WORKING (VERIFIED 2026-11-17)**: AI drafting via **NVIDIA through the OpenClaw
  gateway** (`oc-chat`, model nemotron-3.5-bolt-e4b) — produced 5 real content
  angles from the radar in 16s (saved `/root/artifacts/content-points/ANGLES-20261117.md`).
  Use this path. opencode free tier ("Free usage limit reached") and OpenRouter
  DeepSeek via curl (HTTP 403 "Key limit exceeded, monthly $0, resets 2026-12-01")
  are BLOCKED — not a capability failure, just unfunded keys. Radar output is real.
- **BUILD NEXT** (owner-gated to run live): radar → draft prompt → human approve →
  scheduler (webhook runner :8322 has script trigger + audit) → publish per platform
  via owner-authenticated sessions. Alert on "point matched our product family".
- Keep all generated content under `/root/artifacts/content-points/` (F-018 data
  location), never in git.

## 7. The mock/demo reality (owner's words)
The WhatsApp contact 34283234304034 opened with "Practice sales demo" and has
restarted several times. Treat all live replies as a demo until fulfilment works;
the brand plan is real, the counter is currently taking enquiries only.

## Evidence / tags
- VERIFIED: radar run 52 points; bridge/accounts state; web search of Nando's,
  Kazang/Ozow/SARS sources; model-limit errors captured verbatim.
- RECORDED/OWNER: spaza / "my friend" / north-star framing.
- POLICY: no private-group ad injection, no explicit content, no PII scraping;
  fulfilment before awareness spend.
