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
