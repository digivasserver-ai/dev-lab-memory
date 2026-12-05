# Mega backup of the session artifacts — partial, unverified, and why (2026-12-05)

Owner ask: *"megastorage"*. This is the off-device backup that `41k` recorded as explicitly
**not done**. It is now partially done and **not verifiable**, which is the honest state.

## What worked

```code
Mega login          : OK (Digivas.server@gmail.com)
space               : 2,757,022,517 used / 26,843,545,600 total
account root        : writable (a test folder was created under root id evp1lLDA and destroyed)
Tumbleweed-Dev-Lab  : exists, root-level, id Km4VADbK
subfolder           : session-artifacts-20261205 created, id rrpwzb6I
```

## What uploaded

| bundle | size | sha256 (local) | result |
|---|---|---|---|
| `metrics.tar.gz` | 17,889 B | `117cb896d90cf5b9` | **UPLOADED** |
| `home-model-data.tar.gz` | 8,373,839 B | `6fbfce459bf7521a` | **UPLOADED** |
| `corpus-both-sides.tar.gz` | 29,467,701 B | `cd775bf6a38e35aa` | **UPLOADED** (on retry 1) |

Each returned success, and each SHA was computed from the **local** file immediately before
upload. So the upload layer worked.

## What is NOT proven

**None of it is verified on Mega.** After the uploads, three separate listing attempts
returned, in order: *0 entries matching the folder*, *24 nodes with the folder present*,
then **3 nodes total** — against the 24+ the same call returned earlier. The API is
truncating responses. Earlier the same call produced a raw `requests.exceptions.ConnectionError:
Read timed out` on `g.api.mega.co.nz`.

So the correct tag is **INCONCLUSIVE**: the uploads reported success and cannot be confirmed
present by any read I have been able to complete. An upload's own return value is not
evidence — the same rule as `id -u` returning 0 and `pm` reporting "new state: disabled-user".

## Three `mega.py` API quirks, which are the reusable part

1. **Path strings do not work.** `create_folder(name, "/Tumbleweed-Dev-Lab")` returns
   `EACCESS, Access violation`. The library wants a **node id**, not a path. Resolving the
   parent id by name first fixes it.
2. **`create_folder`'s return value is not a usable id.** Passing it straight to `upload`
   gives `ENOENT`. Re-resolving the folder by name after creation works.
3. **Only `/root/bin/python3` and `/usr/bin/python3` lack the module.** The documented
   invocation works: `uv run --with mega.py --python 3.10 python /root/mega_cli.py info`.
   `/root/venvs/mega/bin/python3` does not exist as a real interpreter, so it cannot be used.

## Honest state

- **The backup is NOT done.** It is attempted, partially reported, and unverified.
- **The verification needs a stable connection.** The phone is on cellular with load ~20
  and a proot consuming 77 % of a core; the Mega API is timing out mid-response.
- **The local copies remain authoritative** and the hashes in `41k` still let anyone verify
  the bundles once a read completes.

## Evidence tags

- **VERIFIED** (2026-12-05, live): the login, the space figures, the writable root, the
  parent and folder node ids, the two successful upload returns, and the local SHA-256 of
  each bundle.
- **INCONCLUSIVE:** whether the three files exist on Mega. Three listing attempts gave 0,
  24 and 3 nodes respectively, and one raw call raised a read timeout.
- **CORRECTED:** `/root/mega_cli.py` was mode 644 and could not execute — a third instance
  of the mode-stripping defect this session.
- **NOT DONE:** a verified backup. `map_mega.py` will index whatever is actually there on
  its next pass, which is an independent check worth waiting for.
