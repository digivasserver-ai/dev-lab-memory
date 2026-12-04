# knollage — the liveness probe, mirrored here so it survives a rebuild

**Live path:** `/root/devspace/scripts/knollage.sh` (regenerated into
`/root/devspace/reports/KNOLLAGE.md` on every `save point`).
**This copy:** `tools/knollage/knollage.sh` — byte-identical, kept in the memory repo
because `/root/devspace` is **not** a git repo, so an edit there is lost on a rebuild.

## What it is (and is not)

A **liveness** probe, not a knowledge base. Its own header says so: a green Knollage
means the box is alive, not that a capability exists. It duplicates MASTER_MAP.md for
most sections by design; only four sections are unique to it.

## The four unique sections (2026-12-04)

1. **Termux / Android bridge** — the bridge binaries, probed on BOTH the host and the
   device (the old probe checked only the host and called device tools "missing").
2. **Capability — measured, not assumed** — the check a settings key cannot make:
   accessibility services **configured** (settings secure) vs **bound**
   (`dumpsys accessibility`). 2026-12-04 live: 7 configured / 5 bound, the two not
   bound being `com.remotephone` and `com.zuler.deskin` — enabled in settings, not
   running. Plus the Termux Draw-Over-Apps gate, `su`, and the boot-lock state.
3. **Layer truth — the proot fakes syscall returns** — `id -u` = 0 and
   `uname -r` = 6.17.0-PRoot-Distro are both fake; the real values come from
   `/proc/self/status` (bind-mounted kernel file) and the device over adb. Encodes the
   **`st_size` discriminator**: a synthesised `/proc` file is a real file with bytes
   (non-zero size); a genuine procfs file reports size 0. See
   `wiki/PROOT-FAKES-EVERYTHING-20261204.md`.
4. **Google identity** — the gdrive auth state, with dependency noise stripped so a
   FutureWarning cannot masquerade as an identity.

## Design rules it obeys

- `trap '' 36` first line (F-010). Signal-36 exposure = spawn **count**, so the whole
  device side is **one** `adb shell` call carrying every key (`CAP_*`), split locally.
- Atomic write: `mktemp` → `chmod 0644` → `mv` (F-011). A kill mid-write must not leave
  an empty report.
- `--selftest` prints each claim against live state, including both `st_size` buckets and
  the configured-vs-bound pair, so a silent drift is visible on the next run.

## Verify

```
bash /root/devspace/scripts/knollage.sh --selftest
diff -q /root/devspace/scripts/knollage.sh /root/dev-lab-memory/tools/knollage/knollage.sh
```

To restore after a wipe: `cp tools/knollage/knollage.sh /root/devspace/scripts/`.
