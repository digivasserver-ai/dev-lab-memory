# UNIVERSAL-FLASHER-ASSESSMENT — third-party repo assessed 2026-11-28 (VERIFIED)

**Repo**: `PHATWalrus/universal-flasher` — "Universal Android ROM Flasher" (MIT, Python 3.10+).
Cloned shallow to `/root/universal-flasher`, HEAD `5024638c` (`main` @ `5024638cd16bdf427de6ca066aa1dfe00b42007f`,
`testing` @ `4f727b7b`, 5 open PRs). **8 files / 658 KB** (excl. `.git`); the whole tool is one
29,870-byte `flash.py` plus a data-driven `devices.json`.

**Verdict: cannot serve the SM-S721B. Reference-only; no flash, erase or format command was run.**

Same shape as the OPxFlasher assessment (39d) — clone, read, refuse to execute destructive paths.

## Why it cannot serve this phone

| check | evidence | status |
|---|---|---|
| Supported devices | `devices.json` holds **5** entries: Nothing Phone 1 (`Spacewar`), Nothing Phone 2 (`taro`), Nothing Phone 2a (`Pacman`), Nothing Phone 2a Plus (`PacmanPro`), CMF Phone 1 (`Tetris`). `grep -icE "samsung\|sm-s\|r12s" devices.json` → **0** | VERIFIED |
| Lab phone's board | `adb_main.sh shell getprop ro.product.board` → **`s5e9945`**; `ro.board.platform` → **`erd9945`** (Exynos 2400). Not in the list above | VERIFIED |
| Platform class | `taro` is a Qualcomm SM8550 board; the tool flashes via **fastboot**. The lab phone is Samsung Exynos with a **locked bootloader**, `verifiedbootstate=green`, and no root (see `ONE-UI-CONTAINERS-AND-USER-LIMITS.md` §banks) | VERIFIED |
| Board gate | `verify_board_compatibility()` (`flash.py:65-83`) runs `fastboot getvar product`, compares against the selected device's `board`, and on mismatch prints a red warning and defaults to **abort** (`prompt_yes_no(..., default_yes=False)` → `sys.exit(1)`) | VERIFIED — the tool refuses unknown boards unless a human overrides |
| CLI start in this proot | `python3 -m py_compile flash.py` → OK, but `import colorama` (`flash.py:13`) fails: **`colorama` MISSING** (`requests` and `packaging` are present). So `python flash.py` dies at import, before any menu. It is also fully interactive (`input()` at lines 108/618/642 and `finally: input(...)` in `main()`), so it is not a headless tool | VERIFIED |

## Safety analysis (static, no execution)

- **Two-tier confirmation.** `confirm_flash()` (533) asks before flashing a partial set and prints
  found/expected counts first; `confirm_operation(operation, dangerous=True)` (549) requires the
  operator to *type* `yes`, not just `y`. That is the pattern worth stealing.
- **AVB disable is opt-in**, never default: `avb_flags = ["--disable-verity","--disable-verification"] if self.disable_avb else []` (`flash.py:464`).
- **No hardcoded credentials.** A credential-shaped grep over `flash.py` returned nothing.
- **Runtime network fetch**: `get_platform_tools_url()` builds a platform-tools URL and `requests.get(..., stream=True)` (210) downloads it; `requests.get(url)` also at line 89. Not exercised here.
- **Genuinely destructive but gated**: `resize_partitions()` (562) runs `fastboot delete-logical-partition` / `create-logical-partition` on `{part}_{slot}` for both slots; `flash_partitions()` (563) flashes per-partition `.img` files from the CWD.
- Windows-only `ctypes` UAC elevation code is inert on Linux.

## Reusable design patterns (worth borrowing, nothing copied)

1. **Typed-word confirmation for dangerous ops** — `prompt_yes_no("Type 'yes' to confirm", confirmation=True)`. Stronger than a `y/n`.
2. **Fail-closed board gate** — refuse a mismatched device by default and require an explicit override.
3. **Data-driven device support** — adding a phone is a `devices.json` entry (`model`/`codename`/`board`/`partitions`/`slot_specific`), not a code change.
4. **Command audit log** — every executed fastboot command is appended as `[ISO ts] COMMAND: <argv>` (584). Reproducible after the fact.
5. **Honest partial-state reporting** — `confirm_flash()` prints `found/expected` and names each missing `.img` before asking.

## Boundaries

Reference-only. No partition was flashed, erased, resized or formatted; no AVB flag was set; no
platform-tools download was performed. Rule 13: nothing here is customer-facing. The clone stays at
`/root/universal-flasher`; delete it with `rm -rf` if it is not wanted.

## Re-verify

```bash
git -C /root/universal-flasher log --oneline -1                      # 5024638
python3 -c "import json;print(len(json.load(open('/root/universal-flasher/devices.json'))['devices']))"   # 5
grep -icE 'samsung|sm-s|r12s' /root/universal-flasher/devices.json   # 0
```