# zypper repo refresh error — root cause and fix

**Status**: FIXED and VERIFIED 2026-11-19 15:17Z
**Symptom**: every `zypper ref` ended with

```
Error retrieving metadata for 'home_Herbster0815':
Cannot read input. Bad stream or EOF.
Skipping repository 'home_Herbster0815' because of the above error.
Some of the repositories have not been refreshed because of an error.
```

**Actual cause: an interactive GPG key-trust prompt with no TTY.** The repository metadata was
never broken. zypper downloaded the repo's signing key, could not find it in the RPM keyring, and
asked:

```
Do you want to reject the key, trust temporarily, or trust always? [r/t/a/?] (r):
Cannot read input: bad stream or EOF.
```

There is no terminal attached, so reading the reply failed and zypper reported that failure as a
metadata error. The wording is misleading: it blames the repository, not the missing answer.

## The red herring that cost the most time

`media.1/media` on that repo returns **404**, which looks like a deleted/broken repository. It is
not the problem:

| URL | Result |
|---|---|
| `.../openSUSE_Tumbleweed/media.1/media` | **404** (1083 B) |
| `.../openSUSE_Tumbleweed/repodata/repomd.xml` | **200** (2949 B, valid XML) |

OBS home repositories are plain `rpm-md` and do not have to publish `media.1/media`. A 404 there is
normal and does not stop a refresh. Do not disable a repo on the strength of that 404 alone.

## Fix

Verify the key over TLS, then import it into the RPM keyring:

```bash
curl -sS -o /tmp/herbster.key \
  "https://download.opensuse.org/repositories/home:/Herbster0815/openSUSE_Tumbleweed/repodata/repomd.xml.key"
gpg --show-keys --with-fingerprint /tmp/herbster.key     # compare to the prompt
rpm --import /tmp/herbster.key
zypper --non-interactive ref
```

The fingerprint must match the one zypper printed in its prompt. Observed:

```
29C7 F844 3514 9C42 EE43  8FF0 02BD 4948 C9EC 0F20
home:Herbster0815 OBS Project <home:Herbster0815@build.opensuse.org>
```

After import, `rpm -qa 'gpg-pubkey*'` lists `gpg-pubkey-c9ec0f20-670cfefc`, and
`zypper ref` ends with **`All repositories have been refreshed.`**

Generic alternative if the key is already trusted elsewhere:
`zypper --gpg-auto-import-keys ref` — but that trusts whatever a repo serves without a human
comparing a fingerprint, so prefer the explicit `rpm --import` above.

## Second, separate defect found by the same investigation

Once the refresh worked, `zypper dup --dry-run` surfaced a vendor conflict:

```
Problem: the installed terminfo-ghostty-1.3.1-47.91.noarch does not belong to a distupgrade
repository and must be replaced
```

| package | version | vendor | repo |
|---|---|---|---|
| `ghostty` | 1.3.1-2.2 | openSUSE | `openSUSE-Tumbleweed-Oss` |
| `terminfo-ghostty` (installed) | 1.3.1-**47.91** | `obs://build.opensuse.org/devel:languages:zig` | repo now **disabled** |
| `terminfo-ghostty` (available) | 1.3.1-2.2 | openSUSE | `openSUSE-Tumbleweed-Oss` |

`terminfo-ghostty` was auto-installed by `ghostty`, but the zig OBS repo carried a build with a
much higher release number (47.91 vs 2.2), so the solver kept the OBS copy after that repo was
disabled. The distro build of `ghostty` and its terminfo entry then disagreed.

Fix (downgrade + vendor change onto the distro copy):

```bash
zypper --non-interactive --no-refresh install --allow-vendor-change --oldpackage \
  --from openSUSE-Tumbleweed-Oss terminfo-ghostty
```

Verified afterwards: `rpm -qi terminfo-ghostty` → `1.3.1-2.2`, vendor `openSUSE`,
distribution `openSUSE Tumbleweed`; `zypper dup --dry-run` reaches the file-conflict stage with
**no Problem block**.

## Lesson

When zypper reports a metadata error, read the lines **above** it. A non-zero exit from a prompt
is reported as a repository fault. Distinguishing an unanswered prompt from a broken repo requires
looking at the question, and `zypper --non-interactive` turns an unanswered prompt into a visible
failure instead of a silent skip — use it in every scripted zypper call.

## Related

- `SUSE.md` — the suse-ops MCP server (22 tools) and its health check.
- `MEMORY-CORE.md` F-002/F-003 — device identity rules (unrelated, listed for orientation).
