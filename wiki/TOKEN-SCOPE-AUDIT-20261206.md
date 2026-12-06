# Token scope audit — the replacement GitHub PAT is admin on all 33 repos (2026-12-06)

Owner, after the rotation: *"the camerathis token has extra privlages than the last"*. Correct,
and this is the measured extent rather than an impression.

## What the token can do

```
gh api users/digivasserver-ai/repos   -> 33 repos, 0 private
   push=true  on 33 of 33
   admin=true on 33 of 33
identity: digivasserver-ai
upstream (termux/proot-distro): push=false, admin=false
rate limit: 5000/h (any authenticated token)
```

The difference from the record of the old token is not subtle: the old one was **rejected**
(401 on every path), so its effective scope was zero. This one works, and it works with
**`admin=true` on all 33 repositories** — including the two public-facing ones:
`digivasserver-ai/digivasserver-ai` (the profile README) and
`digivasserver-ai/digivasserver-ai.github.io` (the site).

## Why `admin` is the number that matters

`push` alone lets an attacker alter code. `admin` additionally lets them, per repository:

- change settings and default-branch protection
- add or remove collaborators
- **delete the repository**, or flip it public/private
- rename it, which also breaks anything pointing at the old name

So a leak of this token is not "someone commits to your memory repo" — it is "someone
administers 33 repositories, two of which are your public face". The blast radius is the whole
account surface, not the one repo the mirror needs.

## The precedent that makes this urgent rather than theoretical

DEFECT-63 (2026-12-04) was a live GitHub token reaching the session log through two git
remotes; it was stripped and rotation was owed. **The 401 that opened DEFECT-66 is consistent
with exactly that rotation** — the old token being revoked for exposure. So the credential
class has already leaked once, and its replacement is strictly broader than what leaked.

## What was NOT done

- No repository was created, modified, renamed or deleted. Every check above is a read.
- The upstream contribution route is **unchanged**: `push=false, admin=false` on
  `termux/proot-distro` and by extension the other queued targets, so `fork -> branch -> push
  to our fork -> PR` remains the only route, which is the route that was already proven.

## Recommendation (owner decision, not applied)

The mirror only needs `contents: write` on `dev-lab-memory`. A fine-grained PAT scoped to that
one repository and that one permission would do the whole job and shrink the blast radius from
33 repos to 1. This token is the right shape for the work already done; it is the wrong shape to
leave in `/root/.profile` permanently, given the exposure history.

If a narrow token is minted, the rotation is the same three steps that just worked:
`/root/.profile` only, verify with `gh auth status` **after sourcing the file** (a running
shell keeps the old environment value and will read as `401`), then `--push-only` on both
mirrors to re-converge.

## Evidence tags

- **VERIFIED** (2026-12-06, live): 33 repos listed; `push=true` and `admin=true` on all 33 via
  `--jq '.permissions'`; `private=false` on all 33; identity `digivasserver-ai`;
  `termux/proot-distro` `push=false admin=false`; rate-limit 5000.
- **RECORDED**: the owner's observation that the new token has extra privileges - confirmed and
  quantified here.
- **DEFECT-63 precedent**: the earlier token leak that this 401 is consistent with.
- **NOT DONE**: nothing destructive, and no narrowing of the token (owner's call).
