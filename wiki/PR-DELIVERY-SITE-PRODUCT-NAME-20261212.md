# PR delivery — a product is not the umbrella (2026-12-12)

Owner directive: public copy presents **Digivas Connect** as the umbrella/practice, with
products as outputs under it (identity brief §2, §8; `pr-manager` hard rule "a product described
as the umbrella" is a gap). The production site contradicted that on one card and narrowed the
About section to Android. This activation fixed both and pushed to the default branch.

## What was published

`https://digivasserver-ai.github.io/` — commit `63de9df` on `main`
(`digivasserver-ai/digivasserver-ai.github.io`), Pages rebuilt and serving the new content.

Two edits in `index.html`:

1. **The streaming app was titled "Digivas Connect"** — the umbrella's name on a product. It is
   now titled **"Signal — streaming app"**, tagged `product · source not yet public`, and opens
   with "A product of the practice, not the practice itself". "Signal" is the working product
   name from `BRAND.md` / identity brief §8; the umbrella name is no longer used for the product.
   The card remains unlinked because the source is not public, so there is no 404 risk.
2. **About narrowed the practice to Android** ("AI-assisted development and Android"). It now
   reads "AI systems and development across Linux, Windows and Android". The following sentence
   keeps the phone as a test-environment constraint, which is the correct place for it.

## Verification (VERIFIED)

- `git -C /root/digivas-site show origin/main:index.html | grep -n 'Signal — streaming app'`
  → line 44; the widened About line at 161 — both on the **default branch** `main`.
- Live: polled `https://digivasserver-ai.github.io/?nocache=…` until GitHub Pages caught up; the
  new card and About were served with HTTP 200 (first check still old, second updated).
- All outbound site links returned HTTP 200: 13 URLs checked with
  `curl -s -o /dev/null -w '%{http_code}' -L`, including the umbrella repo.
- Site local HEAD and `origin/main` both `63de9df` after `git fetch`.

## RECORDED (not re-tested)

- Identity brief §8's naming rule is a **proposal pending owner confirmation**; "Signal" is used
  here as a working name, not a confirmed brand.
- GitLab mirror is expired (DEFECT-68), so this record commits through GitHub only.

## UNVERIFIED / what would settle it

- Whether the owner confirms "Signal" as the product name; if not, the card reverts to an unnamed
  product description.
- The **unpublished app's own label still reads "Digivas Connect"**
  (`/root/digivas-connect/app/src/main/res/values/strings.xml:30`). That internal rename is a
  product-side change, not a public surface, and is not done here.

## Next gap

The site still has **no AI learning & workshops surface** (pillar 2), while the profile and the
umbrella repo both state it as "in development". Week 3 of the plan calls for the workshop
outline published as an outline; that is the next public artifact.
