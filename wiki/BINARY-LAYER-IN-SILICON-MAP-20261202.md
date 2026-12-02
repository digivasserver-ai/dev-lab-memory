# "The data on the binary layer in the silicon" — two-layer map (2026-12-02)

Owner token (RECORDED, ambiguous): *"the data on the binary layer in the
silicon"*. Read locally first: `wiki/BINARY-SWITCH-ACCESS-DENIED-MAP.md`
defines "binary 1/0" as the packed Rampart field layer, and
`wiki/DECIPHERING-PACKED-SETTINGS.md` supplies the 1/0 rule. This doc adds the
distinction the earlier maps left implicit: **the binary layer is not in the
silicon.** There are two separate layers, with different mutability and
different evidence.

All probes read-only on `r12s` via `adb_main.sh` (uid 2000). Nothing changed.

---

## Layer 1 — the binary 1/0 fields: software, stored in `/data`

`settings get secure rampart_misc_settings` (live, unchanged since 2026-11-30):

```
,1,0,0,1,1,1,1,1,1,1,0,0,1,0,140100000,1,1,1,0,0,1,0
```

`settings_decipher … --anchor 140100000` → **23 fields / 23 enum consts, rc 0,
anchor MATCHES at idx 15**. Decoded: MAIN_SWITCH=1, MESSAGE_GUARD=0,
BLOCK_APP_FROM_UNAUTHORIZED_SOURCE=0, BLOCK_COMMANDS_BY_USB_CABLE=0,
BLOCK_USB_DATA_TRANSFER=1, BLOCK_2G_NETWORK=1, BLOCK_UNSECURE_WIFI_AUTOJOIN=1,
AUTO_ENABLED=1, MTE=0.

**Where it lives:** a `Settings.Secure` value — an ordinary file under `/data`,
writable by `settings put secure` as shell. It is *not* burned into hardware,
not attested, and not protected by verified boot beyond the normal `/data`
filesystem. Every one of these 1/0 values can be changed from a shell in one
command.

**What the 1/0 means:** per the derived rule, these are `*_PREVIOUS_UI_STATE`
values — the remembered UI configuration, *not* live enforcement. Live
enforcement lives in the separate `rampart_*_enabled` keys, all read `0` today.
A stored `1` beside a live `0` means *configured but not enforced*, which is
exactly the Rampart trap found on 2026-11-29/30.

## Layer 2 — the silicon-rooted facts: hardware, read-only to shell

These are the values that genuinely live below the OS — in fuses, the AVB
metadata block and the secure element. uid 2000 can **read** them but cannot
write any of them:

| fact | live value | root of trust |
|---|---|---|
| `ro.boot.verifiedbootstate` | **green** | AVB / verified boot |
| `ro.boot.flash.locked` | **1** | bootloader lock |
| `ro.boot.vbmeta.device_state` | **locked** | AVB metadata |
| `ro.boot.warranty_bit` | **0** | Knox fuse/hardware bit |
| `ro.config.dmverity` | **G** | dm-verity mode |
| `getprop ro.boot.veritymode` | **enforcing** | dm-verity |
| `ro.hardware.keystore` | **mdfpp** | hardware-backed Keystore |
| `ro.hardware.keystore_desede` | **true** | device-encrypted storage key |
| StrongBox feature | `android.hardware.strongbox_keystore=300` | dedicated secure hardware |
| app attestation key | `android.hardware.keystore.app_attest_key` | hardware attestation |
| off-host secure element | **eSE1** (Samsung Wallet, Digital Key, Samsung Pay APDU services) | embedded SE |

Unset to uid 2000 (INCONCLUSIVE, not "absent"): `ro.boot.rollback`,
`ro.boot.slot_suffix`, `ro.boot.bootdevice`, `ro.boot.secureboot`,
`ro.boot.keymaster`, `ro.boot.verifiedbootstate.vbmeta`.

---

## The answer to the token

**The binary 1/0 data is *not* in the silicon.** It is an application setting in
`/data`, mutable by any shell with `settings`. The data that *is* in the silicon
is a different, smaller set — the boot/fuse/Keystore/eSE facts above — and none
of it is a boolean the owner can switch, nor is any of it reachable from inside
the proot (kernel facts there are fabricated; see
`wiki/LINUX-SIDE-VERIFY-20261202.md`).

That separation is the whole point:

| | binary layer (Rampart) | silicon layer (AVB/fuse/SE) |
|---|---|---|
| storage | `/data` settings | hardware / fused |
| read path | `settings get secure` | `getprop` over adb |
| write path | `settings put secure` — shell | none from shell |
| attested | no | yes |
| can be off while stored on | **yes** (configured ≠ enforced) | n/a — read is the state |

Conflating the two produces the exact error this lab keeps meeting: reading a
stored `1` and reporting the device as protected. The 2026-11-30 Rampart poll
made that mistake visible; this map makes the layer boundary explicit.

---

## Evidence tags

- **VERIFIED** (2026-12-02, read-only on `r12s`): blob byte-identical to
  2026-11-30; `settings_decipher` rc 0 with 23/23 fields and live anchor match;
  12 `secure` + 1 `system` + 2 `global` rampart keys; the 11 silicon facts in
  the table above; 6 unset props to uid 2000.
- **RECORDED:** owner token and its prior interpretation in
  `BINARY-SWITCH-ACCESS-DENIED-MAP.md`; the packed-field decode.
- **UNKNOWN:** the 6 unset `ro.boot.*` props — shell cannot read them, so
  rollback index and active slot are INCONCLUSIVE, not "none". A real
  `fastboot getvar` would be needed, and that is a different transport with a
  bootloader unlock gate — not attempted.
- **NOT CHECKED:** whether any Rampart value is mirrored into the secure
  element (no evidence of such a path; the fields are plain `Settings.Secure`).
- **INCONCLUSIVE:** the owner's intended referent. "The data on the binary
  layer" is read as the 1/0 packed fields per the existing vocabulary doc;
  "in the silicon" is read as a modifier the user believes applies. It does
  not — that correction is the finding. If a specific silicon datum was meant
  (fuse, RPMB, SE applet), name it and I'll probe that surface specifically.
