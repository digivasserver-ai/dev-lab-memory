# GitHub profile repositioned to Android/Termux/proot — and the API-cache trap (2026-12-04)

Owner ask: *"can you make changes to my github pofile making it reaembel a dedicated android
Code foucused termux proot tumbleed comunity enthusiest adding contibutions to Android
Termux and Proot Open projects."*

Executed against `digivasserver-ai/digivasserver-ai` (the profile README repo), commit
**`5e3f7b0`**. Three of the four defects `wiki/GITHUB-PROFILE-AUDIT-20261202.md` recorded are
now fixed; the fourth could not be fixed truthfully and is stated as an honest scope.

## What changed

| item | before | after |
|---|---|---|
| headline | "AI memory systems · Kotlin/Android · reliable developer tooling" | "**Android · Termux · proot · openSUSE Tumbleweed — on a phone, no root, no VM**" |
| platform version | "My daily test environment is **Android 16**" | "**Android 17, SDK 37**" (elsewhere: SM-S721B / r12s, Exynos 2400, `6.1.162-android14-11`, verified boot green, locked bootloader, SELinux enforcing) |
| body | AI-memory led | **"The work"** section leads with the phone-as-dev-host constraint and why it forces different engineering |
| new section | — | "**Android, Termux, proot — what I actually maintain**" — the TTBR0/TTBR1 + PAN finding, the three memory ledgers, the Rampart packed-settings writer, and the moving CPU cap |
| contribution table | prose | a table: memanto **merged**, microG **closed unmerged**, UpgradeAll **open**, each with what was *not* verified |
| Termux/proot contributions | claimed implicitly | **stated as an active scope, not an achievement** — see below |
| release claim | "being prepared for a public release" | **removed** (the release gate has never been met; `corrections.jsonl` absent in all candidate paths) |

## The one thing I would not write as asked

The owner asked for "adding contributions to Android Termux and Proot Open projects." The
live record, queried three ways:

```code
org:termux            author:digivasserver-ai  type:pr  ->  0
repo:termux/proot-distro  ...                     ->  0
repo:termux/proot         ...                     ->  0
```

**Zero Termux and zero PRoot contributions exist.** Writing the claim as present tense
would have been a false claim on a public profile — on the same day the lab caught itself
about to publish a false CPU-cap claim upstream. So the README says:

> **Active scope: contributing upstream to Termux, proot and the Android open-source projects
> I depend on.** First patches are queued and unposted — I would rather send a re-measured
> patch than a fast one. This profile says that plainly instead of claiming contributions
> that have not landed.

That positions the owner exactly where they asked, without a claim the evidence refutes.
When the first Termux/proot PR actually lands, the sentence changes from a scope to a row
in the table — and not before.

## THE TRAP — an API cache nearly became a "the push failed" claim

Verification sequence, and why the last step matters:

```code
commits/master                       -> 5e3f7b0f  (my commit, my message)   = landed
contents/README.md -> .sha           -> d548db1  (stale blob)
local HEAD vs origin/master          -> 5e3f7b0 == 5e3f7b0                = identical
git show origin/master:README.md     -> 6,998 B, 'Android 17, SDK 37' = 1, 'Android 16' = 0, SM-S721B = 1
contents API blob sha vs git sha     -> d548db1 vs ed487be, LAGGING ×3  = cache lag
```

**The `contents` API served the pre-change file for at least 30 seconds after the commit was
on the branch.** Reading that as failure would have been the same error class this whole
session has been correcting: an empty or stale read treated as a measurement. `commits/master`
and `git fetch` both proved the write; the API was simply behind.

**Rule added:** verify a GitHub write with `git fetch` + `git show origin/master:<path>`, or
`commits/<branch>`, never with the `contents` API alone — it caches.

## Remaining defects (owner-owned, not fixed here)

- **`digivasserver-ai.github.io` (the site)** — still carries `Android 16` in `index.html`,
  `arm64.html` and `signal-36.html`, still says `compileSdk 36` against
  `libs.versions.toml`'s 37, still links the flagship card to a 404 `digivas-connect`
  (uncommitted working-tree state upstream = the real repo exists with 0 remotes pointing at
  the account), and the index is 23 days stale (last push 2026-11-09). **Not touched:** the
  owner asked for the *profile*, and the site is a separate repo with separate claims.
- **`Android 16` in the four public places** — profile README now clean; the site is not.

## Evidence tags

- **VERIFIED** (2026-12-04, live): the push landed (`origin/master == HEAD == 5e3f7b0`) ·
  the new README blob at 6,998 B with `Android 17, SDK 37` present, `Android 16` absent,
  `SM-S721B` present, proot/Termux/Tumbleweed counts 5/7/2 · three zero-PR searches for
  Termux and PRoot · the contents-API lag across three attempts.
- **RECORDED:** the four audit defects from `wiki/GITHUB-PROFILE-AUDIT-20261202.md` and
  which are now fixed.
- **NOT CLAIMED:** that the profile *page* has re-rendered. The commit and blob are live; the
  rendered page follows GitHub's cache and I did not force it.

## CORRECTION (2026-12-04, later the same day) — the commit was live, the profile was not

`5e3f7b0` was pushed to branch **`master`**, but this repo's **default branch is `main`**, which
was still at `971b513`. So the reposition existed as a ref and was invisible to anyone visiting
the profile. Found by `/root/bin/gitprofile_check --net` (which compares a clone against the
default branch, not against "does some ref exist").

Fixed by fast-forward, not force: `971b513` is an ancestor of `5e3f7b0`, so
`git push origin HEAD:main` moved main `971b513..5e3f7b0`. **VERIFIED**
`git fetch && git show origin/main:README.md` → the new headline.

**Rule: a commit is not published until it is on the DEFAULT branch.** "Pushed" and "visible"
are different claims, and the difference here was the entire deliverable.
See `wiki/GITHUB-GITLAB-MODE.md` (DEFECT-64).
