# GMAIL.md
## Gmail connector for dev-lab

**Purpose:** Gmail IMAP connectivity for the homelab launcher / connector probes.

**Status:** App Password stored, IMAP auth tested `connected` via `imap.gmail.com:993`.

### Patch / profile

Credentials live in `/root/.profile`:

```bash
export GMAIL_APP_PASSWORD="nlzy kjqc xlfa wtsi"
export GMAIL_USER="Digivas.server@gmail.com"
```

Source them before running probes:

```bash
source /root/.profile
```

### IMAP probe

```bash
python3 -c "import imaplib; m=imaplib.IMAP4_SSL('imap.gmail.com'); m.login(os.environ.get('GMAIL_USER'), os.environ.get('GMAIL_APP_PASSWORD')); print('connected'); m.logout()"
```

### Android launcher

Path of the API key artifact if stored via the dev.digivas.homelab app:

```
/sdcard/Android/data/dev.digivas.homelab/files/api_keys.conf
```

Contents shape:

```bash
SERVICE_KEY=nlzy kjqc xlfa wtsi
```

### Notes

- `imaplib` / `smtplib` need the 16-char App Password, not the account password, when 2FA is on.
- Gmail must have IMAP enabled (Settings → See all settings → Forwarding and POP/IMAP).
- The homelab APK cannot read /root directly; probes scrape the output of the above command as the `gmail imap` connector label.

## One-command checkmail (added 2026-11-11)

`checkmail` is the only mail command needed; it hides IMAP, OAuth and MCP entirely.

    checkmail                # new mail, last 30 days, NVIDIA forum noise removed
    checkmail nvidia         # search subject/body for any word
    checkmail forums         # only NVIDIA forum notifications, collapsed into threads
    checkmail all            # newest, unfiltered
    checkmail read <uid>     # one message in full
    checkmail --since 90d    # change the window

Files: `/root/checkmail.sh` (trap '' 36 wrapper, sources `/root/.profile`) ->
`/root/checkmail.py`; symlink `/usr/local/bin/checkmail`. State `/root/.checkmail_state.json`
keeps the last UID so the first line reads "NEW since your last check".

**LAN access**: the webhook runner exposes it at `GET /trigger/script/checkmail`
(Bearer header or `?token=`), via `/root/webhook-runner/scripts/checkmail`.
`loop_watchdog.sh` supervises the runner as service 18. From the LAN:
`http://192.168.1.23:8322/trigger/script/checkmail?token=<WEBHOOK_TOKEN>&timeout=180`
(token lives in the runner env, never in git). Runner listens on 0.0.0.0:8322.

VERIFIED 2026-11-11: `checkmail` -> 1136 matches in 30d (control search: 5386 messages
in the same window, so the channel is proved alive); HTTP trigger -> `status ok,
exit 0, 7651.8 ms`; `loop_watchdog.sh --status` -> `18/18 up, supervision gap: none`.

Trap: the `google-workspace` MCP Gmail tool is unusable headless - every call returns
an OAuth consent URL instead of mail. Use `checkmail`, not the MCP.

## NVIDIA account provenance - why "account holder" mail arrives (VERIFIED 2026-11-11)

The owner asked why NVIDIA writes to them as the account holder. Answer: because the
account is genuinely theirs, registered to `digivas.server@gmail.com`.

| fact | proof |
|---|---|
| created 25 Jul 2026 07:31:34 UTC | uid 414 `NVIDIA Account Created`, From `account@nvidia.com`, To `digivas.server@gmail.com` |
| then 3x NGC cloud welcome + Developer Program welcome | uids 415-418, 07:34:45-07:35:20 UTC same morning |
| authentic NVIDIA, not phishing | `Authentication-Results` DKIM `d=nvidia.com` pass; `Return-Path` `@idm.nvidia.com`; via `*.smtp-out.amazonses.com`; links land on `accounts.nvgs.nvidia.com` |
| every action came from the owner's city | the template carries a `Location:` footer - all 13 mails that have one say `Cape Town` (reset 1510, 12x Authenticate, passkey 7082) |
| the lab already uses this account | `NVIDIA_API_KEY` in `/root/.profile` -> `GET https://integrate.api.nvidia.com/v1/models` HTTP 200, 84 models visible |
| no money exposure | the single money-shaped nvidia.com hit (uid 3595) is a *forum* post ("order-3 allocation"); zero invoices/receipts/payments |
| nobody else logged in | zero one-time-code / new-device / logged-in-elsewhere mails among 57 messages from nvidia.com |

### The 12 "Authenticate Your Email Address" mails
uids 1512-1517 (6x in 17 min on 2 Sep), 1993 (18 Sep), 2612 (6 Oct), 3271/3283/3286
(3x on 25 Oct), 7080 (7 Nov). All Cape Town. They are re-sends: the verification link
was never clicked, so NVIDIA re-issues it on each later account action. The ordering that
looks alarming is not - password reset (1510, 12:30:21) and "password was changed"
(1511, 12:31:05) both precede the first verification mail (1512, 12:31:23), because
changing a password needs a session, not a verified address. Net: the account is active
and usable while the email address is still unverified on NVIDIA's side.

### Probing trap worth keeping
`Location:` renders as `<strong>Location:</strong> Cape Town`. The regex
`Location:\s*([^\n]{0,160})` matches the closing tag and reports `</strong>` as the
value. Read the raw HTML part and take the text AFTER `</strong>`, never across it.

Refresh with `checkmail nvidia` (48 hits/30d) and `checkmail read <uid>`.
