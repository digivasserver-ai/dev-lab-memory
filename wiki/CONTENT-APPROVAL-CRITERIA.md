# Content Approval Criteria — every social/marketing item

**Created**: 2026-11-19 | **Owner ask**: "Set approval criteria for all content"
**Applies to**: every queued post in `/root/artifacts/admin/social_queue.json` and any manual post.

## Machine-readable queue contract

```json
{
  "id": "post_<ts>_<plat>_<n>",
  "platform": "facebook|x|instagram|tiktok|whatsapp_status",
  "pillar": "meme|counter_utility|human_story|trend_jack|trust_receipt",
  "text": "...",
  "media": "/path/or/null",
  "media_type": "image|video|null",
  "scheduled_for": "2026-11-20T08:30:00Z",
  "status": "draft|pending_approval|approved|rejected|scheduled|posted|failed|tracked",
  "approved_by": "",
  "approved_at": "",
  "variant": "A|B|null",
  "experiment_id": "",
  "proof_path": "",
  "external_url": "",
  "attempts": 0,
  "last_error": ""
}
```

State machine: `draft → pending_approval → approved → scheduled → posted → tracked`
(or `rejected` / `failed`). **Only `approved` or `scheduled` items may be published.**

## Hard gates (automatic reject)

1. **Contact accuracy** — only the verified line **27641725210** (or `https://wa.me/27641725210`). No placeholder numbers, no unverified links.
2. **Product scope** — only live catalogue families: airtime & data, vouchers (incl. OTT/1Voucher/BluVoucher), electricity/DStv bill pay, money transfer/cash-in-out, bus tickets, gaming/betting (Rule 14). No groceries, veg, physical goods, or delivery promises.
3. **No invented facts** — every number, price, testimonial, person, or case study must have a same-day source recorded next to the item. Denominations are not sell prices.
4. **No fabricated social proof** — no made-up customers, volumes, or "X families helped" counts.
5. **Privacy (POPIA / Rule 12)** — no customer names, numbers, chat screenshots, or order details without explicit written consent; never leak lab internals or backend/provider names (Rule 13).
6. **Regulated content (Rule 14)** — betting: 18+ line, responsible-gambling note, neutral "Sports & betting" label, no win/jackpot/lucky language, never ask for PIN/card/CVV, **owner go required**.
7. **Platform policy** — no engagement bait, no misleading financial claims, no unsolicited group/DM injection, no explicit content. Bold and cheeky is fine; crude or deceptive is not.
8. **Fulfilment gate** — while Kazang is not re-authenticated and verified (`kazang menu` returns a catalogue), **no awareness campaign may publish**. Enquiries-only copy is allowed only if it explicitly does not promise a purchasable item.
9. **Capability gate** — a platform may only be scheduled if the publisher for it is implemented and the session is verified logged-in.
10. **Assets** — Instagram requires an image; TikTok requires a video; Facebook/X may be text-only. Licensed/own assets only.

## Brand criteria (automatic reject if missed)

- Voice: warm, familiar, cheeky, neighbourly — "my friend at the counter". No corporate speak.
- Pillars: meme/joke, counter utility, human/spaza story, trend-jacking, trust/receipt.
- Identity: Digivas Connect framing, Dracula palette for visuals (#1E1E2E, #FF79C6 signal), no scanlines/neon.
- Local first: Mzansi phrasing where natural; never mock the audience or treat spaza owners as charity cases.

## Human approval

- Who: **owner** (or field manager explicitly delegated in writing).
- What: every item moves `pending_approval → approved` by name + timestamp, or is rejected with a reason.
- Blanket approval: allowed only for a named set of item ids and a date window; it expires automatically.
- First live cycle of any platform always needs an explicit owner go.

## Proof and audit (after publish)

- Screenshot saved under `/root/artifacts/admin/proof/<id>.png` (never committed to git).
- One `audit.jsonl` line in the memory repo: action `social_publish`, item id, platform, result.
- Post URL captured in the queue item; metrics tracked for 7 days.

## Review verdict on the 2026-11-19 sample

See `/root/artifacts/marketing-tasks/content-review-20261119-150817.md` — **REJECTED**, rewrite v2 supplied.
