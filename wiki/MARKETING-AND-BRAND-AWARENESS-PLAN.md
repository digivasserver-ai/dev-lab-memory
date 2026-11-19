# Marketing & Brand Awareness Plan — Admin Agent Responsibility

**Built**: 2026-11-19 | **Owner**: Admin agent (ses_e11dd62a2ffe9Bsag46RBPQc2g)
**Purpose**: The admin agent owns marketing, brand awareness, and advertising for Digivas Connect. Daily content creation, distribution planning, cultural fit analysis, and result tracking.

---

## 1. Admin agent marketing responsibilities

The admin agent is responsible for:

1. **Content creation** — daily social media posts (Facebook, Twitter/X, TikTok)
2. **Distribution planning** — which platform, which time, which audience
3. **Cultural fit analysis** — content must fit local RSA township culture
4. **Ad performance tracking** — planned results vs actual
5. **Group/community targeting** — identify local groups and cultural feeds for best placement
6. **Brand voice consistency** — "my friend's counter in your pocket" across all posts

---

## 2. Brand voice & identity

- **Name**: Digivas Connect — "my friend's counter in your pocket"
- **Voice**: warm, familiar, cheeky, neighbourly — "my friend" at the counter, never corporate
- **Palette**: Dracula terminal (#1E1E2E onyx, #FF79C6 signal, #BD93F9 secondary)
- **Promise**: reach anyone, lazy or smart — no walking to the shop
- **Nando's model**: own a specific local human world with cheeky, warm voice; product is the vehicle

### Content pillars (from BRAND-AWARENESS-AND-CONTENT.md)
1. **Spaza world** — the local human world we serve
2. **Product stories** — generic product names, never backend providers
3. **Cultural moments** — Mzansi jokes, memes, circulating topics
4. **Trust building** — "my friend" reliability, receipts, transparency

---

## 3. Daily content distribution plan

### Daily schedule (automated by admin loops)

| Time | Platform | Content type | Audience |
|------|----------|-------------|----------|
| 07:00 | WhatsApp Status | Morning greeting + product tip | Existing contacts |
| 08:30 | Facebook | Educational post (how-to, product info) | Local community groups |
| 10:00 | Twitter/X | Quick tip or meme (RSA culture) | Broad RSA audience |
| 12:00 | Facebook | Product spotlight (generic names) | Spaza owners groups |
| 14:00 | TikTok | Short video (product demo, cultural moment) | Young adults |
| 16:00 | Facebook | Engagement post (question, poll) | Community groups |
| 18:00 | Twitter/X | Evening recap / cultural moment | Broad audience |
| 20:00 | WhatsApp Status | Evening product tip | Existing contacts |

### Platform-specific strategy

#### Facebook
- **Best for**: Community groups, spaza owners, local township audiences
- **Content**: Educational posts, product tips, community engagement
- **Groups to target**: Spaza shop owner groups, township community groups, RSA small business groups
- **Format**: Text + image, 1-2 posts/day
- **Tone**: Warm, neighbourly, "my friend" voice

#### Twitter/X
- **Best for**: Broad RSA audience, viral moments, quick tips
- **Content**: Short tips, memes, cultural moments, quick product mentions
- **Format**: Short text (280 chars), 2-3 tweets/day
- **Tone**: Cheeky, warm, Mzansi-flavoured

#### TikTok
- **Best for**: Young adults, visual demos, cultural moments
- **Content**: Short videos (15-30s), product demos, cultural moments
- **Format**: Video + text overlay, 1 post/day
- **Tone**: Fun, relatable, township culture

#### WhatsApp Status
- **Best for**: Existing customers, direct reach
- **Content**: Product tips, greetings, quick updates
- **Format**: Text + image, 2-3 status updates/day
- **Tone**: Personal, "my friend" voice

---

## 4. Cultural fit analysis

### Local & cultural feeds to target

| Platform | Group/Feed type | Focus | Content fit |
|----------|----------------|-------|-------------|
| Facebook | Spaza shop owner groups | Business tips, product info | Educational, practical |
| Facebook | Township community groups | Local news, events, memes | Cultural, relatable |
| Facebook | RSA small business groups | Entrepreneurship, growth | Professional but warm |
| Facebook | Mzansi meme pages | Viral content, jokes | Cheeky, cultural |
| Twitter/X | #Mzansi #Spaza #Township hashtags | Trending topics | Quick, punchy |
| Twitter/X | RSA fintech accounts | Industry news, tips | Professional, informative |
| TikTok | Township lifestyle creators | Culture, daily life | Visual, fun |
| TikTok | Small business tips | Entrepreneurship | Educational, relatable |

### Content rules for cultural fit
1. **Use local language** — mix English with isiZulu, isiXhosa, Afrikaans where natural
2. **Reference local moments** — load shedding, taxi ranks, spaza counters, "my friend"
3. **Avoid corporate speak** — no "synergy", "leverage", "ecosystem"
4. **Respect the audience** — spaza owners are business people, not charity cases
5. **Never leak** — no other customers' details, no lab internals, no secrets
6. **Generic product names** — airtime, vouchers, bill payment (Rule 13)

---

## 5. Planned results & tracking

### Daily metrics to track

| Metric | Target | Platform |
|--------|--------|----------|
| Posts created | 7-8/day | All platforms |
| Engagement (likes/comments/shares) | Track daily | Facebook, Twitter, TikTok |
| WhatsApp Status views | Track daily | WhatsApp |
| Group reach | Track weekly | Facebook groups |
| Content radar points | 52+ (current) | Google News RSS |

### Weekly review
- Which posts got the most engagement?
- Which platforms performed best?
- Which cultural moments resonated?
- Adjust next week's plan based on data

### Monthly review
- Overall reach and engagement trends
- Brand awareness growth
- Customer acquisition from social channels
- Content pillar performance

---

## 6. Admin agent marketing loops

### Loop 1: Content Creation (daily)
- Scrape Google News RSS for RSA/township/spaza keywords (content_radar.py)
- Filter by content pillars
- Draft 1-2 posts per platform
- Queue in `/root/artifacts/admin/social_queue.json` with status: pending_approval
- Relay summary to field manager

### Loop 2: Cultural Fit Analysis (daily)
- Monitor trending topics on Twitter/X (#Mzansi, #Spaza, #Township)
- Check Facebook group activity for local conversations
- Identify best posting times and groups
- Adjust content based on cultural moments

### Loop 3: Distribution Planning (weekly)
- Review which platforms performed best
- Plan next week's content calendar
- Identify new groups/communities to target
- Update content pillars based on performance

### Loop 4: Result Tracking (weekly)
- Compile engagement metrics
- Compare planned vs actual results
- Report to field manager + owner
- Adjust strategy based on data

---

## 7. Social posting via MCP

The admin agent uses the **social MCP** (`/root/social_mcp.py`) for browser-based posting:

| Tool | Purpose |
|------|---------|
| `social_status` | Check if browser (tbp) is running |
| `social_post_facebook` | Navigate to Facebook for posting (act-gated) |
| `social_post_twitter` | Navigate to Twitter/X compose (act-gated) |
| `social_post_tiktok` | Navigate to TikTok upload page (act-gated) |
| `social_screenshot` | Take screenshot of current page |
| `social_navigate` | Navigate to a URL |
| `social_text` | Get text content of current page |

**Safety**: All posting tools require act mode (`touch /root/.local/share/social-mcp/act-enabled`).

### Posting workflow
1. `social_status` — verify browser is running
2. `social_navigate` — go to platform login page (if not logged in)
3. Manual login (owner or admin, one-time)
4. `social_post_facebook` / `social_post_twitter` / `social_post_tiktok` — navigate to compose
5. Use tbp commands (click, type) to complete the post
6. `social_screenshot` — verify post was published

---

## 8. Content queue

Social posts are queued in `/root/artifacts/admin/social_queue.json`:

```json
[
  {
    "id": "post_001",
    "platform": "facebook",
    "text": "Post content here",
    "image": "/path/to/image.png",
    "status": "pending_approval",
    "created_at": "2026-11-19T10:00:00Z",
    "target_groups": ["spaza-owners-gauteng"],
    "cultural_fit": "high",
    "planned_result": "5-10 engagements"
  }
]
```

### Queue workflow
1. Admin drafts post → queues with `status: pending_approval`
2. Owner approves → status changes to `approved`
3. Admin posts via social MCP → status changes to `posted`
4. Admin tracks results → status changes to `tracked`

---

## 9. Related docs

- `BRAND-AWARENESS-AND-CONTENT.md` — full brand/awareness/advertising plan
- `THE-DIGIVAS-SALES-STORY.md` — master narrative
- `CUSTOMER-LANGUAGE-AND-ISSUES.md` — how customers talk about products
- `CUSTOMER-LANGUAGE-3-PASSES.md` — customer language from multiple sources
- `SALES-REP-FIELD-GUIDE.md` — sales rep field training
- `SOCIAL-MCP.md` — social media MCP server reference
- `TERMUX-BROWSER-PILOT.md` — browser automation tool
- `CONTENT-RADAR.md` (if exists) — content radar documentation