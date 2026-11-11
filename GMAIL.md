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
