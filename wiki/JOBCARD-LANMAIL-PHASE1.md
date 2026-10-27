# JOBCARD — Phase 1: LAN Self-Hosted Website + Email

**Job ID:** JOB-LANMAIL-PHASE1  
**Status:** COMPLETE (operational on LAN)  
**Date:** 2026-10-27  
**Engineer:** AI assistant (openCode)  
**Handover target:** Next assistant / human operator  

---

## 1. Objective

Build a self-hosted website + email stack on local hardware (openSUSE Tumbleweed proot on Samsung S24 FE), reachable from devices on the same WiFi LAN. No custom domain, no internet exposure — Phase 1 is a LAN-only lab.

---

## 2. Environment

| Item | Value |
|------|-------|
| Host | openSUSE Tumbleweed 20261020, aarch64, proot (Termux) |
| Device | Samsung SM-S721B (r12s), Android 16 |
| LAN IP | `192.168.1.23` (WiFi, `wlan0`) |
| RAM | ~7 GB |
| Storage | Internal `/` (f2fs, 67% used); SD card writable at `/sdcard/Download` |
| Init system | **No systemd** (PID 1 is not systemd) — services started manually |
| Capabilities | All capabilities dropped (`capsh` shows empty) — `CAP_NET_BIND_SERVICE` missing, netlink blocked |
| Signal 36 | `SIGRTMIN+2` kills processes — `signal.SIG_IGN` used in Python servers |

---

## 3. What Was Built

### 3.1 Website (Caddy)

| Item | Detail |
|------|--------|
| Binary | `/usr/bin/caddy` (v2.11.4) |
| Config | `/etc/caddy/Caddyfile` — listens on `192.168.1.23`, root `/srv/www` |
| Web root | `/srv/www/index.html` |
| TLS | Local self-signed cert (Caddy auto-provisioned) |
| Ports | 80 (HTTP), 443 (HTTPS) |
| Process PID | `20581` (`caddy run --config /etc/caddy/Caddyfile`) |
| Log | `/tmp/caddy.log` |

**Test:** `http://192.168.1.23/` or `https://192.168.1.23/` from any device on the same WiFi.

### 3.2 Email (Python-based, replaces Postfix/Dovecot)

Postfix and Dovecot are **installed** (`zypper install postfix dovecot mailx`) but **cannot run** in this proot — netlink sockets and `CAP_NET_BIND_SERVICE` are blocked. Python-based servers were written instead.

| Item | Detail |
|------|--------|
| SMTP server | `/root/lanmail/smtp_server.py` — port `2525` |
| IMAP server | `/root/lanmail/imap_server.py` — port `1143` |
| Maildir format | `/home/<user>/Maildir/{new,cur,tmp}` |
| Mail user | `mailuser` / password `Passw0rd!` |
| SMTP PID | `30586` |
| IMAP PID | `26418` |
| SMTP log | `/tmp/smtp.log` |
| IMAP log | `/tmp/imap.log` |

**Verified end-to-end:**
- SMTP: `EHLO` → `MAIL FROM` → `RCPT TO` → `DATA` → `.` → `250 OK: queued`
- IMAP: `LOGIN mailuser Passw0rd!` → `SELECT INBOX` → `FETCH 1 RFC822` → returns full message
- Test message delivered: `Subject: Delivery Test`, body `Mail delivered successfully!`

### 3.3 Postfix Config (installed, not running)

`/etc/postfix/main.cf` includes LAN-only settings:
```
mynetworks = 127.0.0.0/8, 192.168.1.0/24
home_mailbox = Maildir/
mydomain = lan
myhostname = mail.lan
```

### 3.4 Dovecot Config (installed, not running)

`/etc/dovecot/dovecot.conf` includes:
- `mail_driver = maildir`, `mail_path = ~/Maildir`
- `service imap-login` on port 143
- `passdb pam`, `userdb passwd`

---

## 4. Running Processes

```bash
PID   COMMAND
20581 caddy run --config /etc/caddy/Caddyfile
26418 python3 /root/lanmail/imap_server.py
30586 python3 /root/lanmail/smtp_server.py
```

**Restart command** (if terminal closes or phone reboots):
```bash
trap '' 36
nohup caddy run --config /etc/caddy/Caddyfile >/tmp/caddy.log 2>&1 &
nohup python3 /root/lanmail/smtp_server.py >/tmp/smtp.log 2>&1 &
nohup python3 /root/lanmail/imap_server.py >/tmp/imap.log 2>&1 &
```

---

## 5. Test Commands

From a LAN device (laptop, phone on same WiFi):

```bash
# Website
curl http://192.168.1.23/
curl -sk https://192.168.1.23/

# SMTP (send mail)
python3 -c "
import socket
s = socket.socket(); s.connect(('192.168.1.23', 2525))
print(s.recv(4096))
s.send(b'EHLO test\r\n'); print(s.recv(4096))
s.send(b'MAIL FROM:<test@lan>\r\n'); print(s.recv(4096))
s.send(b'RCPT TO:<mailuser@lan>\r\n'); print(s.recv(4096))
s.send(b'DATA\r\n'); print(s.recv(4096))
s.send(b'Subject: Hi\r\n\r\nHello\r\n.\r\n'); print(s.recv(4096))
s.send(b'QUIT\r\n'); print(s.recv(4096))
s.close()
"

# IMAP (read mail)
python3 -c "
import socket
s = socket.socket(); s.connect(('192.168.1.23', 1143))
print(s.recv(4096))
s.send(b'a001 LOGIN mailuser Passw0rd!\r\n'); print(s.recv(4096))
s.send(b'a002 SELECT INBOX\r\n'); print(s.recv(4096))
s.send(b'a003 FETCH 1 RFC822\r\n'); print(s.recv(8192))
s.close()
"
```

---

## 6. Limitations / Known Issues

| Issue | Impact | Mitigation |
|-------|--------|------------|
| No systemd in proot | `systemctl` doesn't work | Services started manually with `nohup` |
| `CAP_NET_BIND_SERVICE` missing | Cannot bind ports <1024 reliably | Port 80 works for Caddy; mail uses 2525/1143 |
| Netlink blocked | Postfix/Dovecot can't start | Python SMTP/IMAP servers used instead |
| Signal 36 | Random process death (exit 164) | `signal.SIG_IGN` in Python servers; `trap '' 36` in shell |
| LAN-only | Not reachable from internet | Use Cloudflare Tunnel (Phase 2) for public access |
| No reverse DNS / PTR | Internet email would be rejected | Phase 3 needs VPS relay for real SMTP |

---

## 7. Files Summary

```
/etc/caddy/Caddyfile                    # Website config
/srv/www/index.html                     # Website test page
/etc/postfix/main.cf                    # Postfix config (not running)
/etc/dovecot/dovecot.conf               # Dovecot config (not running)
/root/lanmail/smtp_server.py            # Python SMTP server (port 2525)
/root/lanmail/imap_server.py            # Python IMAP server (port 1143)
/home/mailuser/Maildir/new/             # Delivered mail
/tmp/caddy.log                          # Caddy log
/tmp/smtp.log                           # SMTP log
/tmp/imap.log                           # IMAP log
```

---

## 8. Next Steps (Phase 2 / Phase 3)

1. **Phase 2 — Public website:** Buy custom domain (~$10–15/yr), set up Cloudflare Tunnel (`cloudflared`) to expose `http://192.168.1.23` to the internet without port forwarding.
2. **Phase 3 — Internet email:** Add cheap VPS (~$3–5/month) with public IP + PTR as SMTP relay/smarthost. Phone Postfix relays outbound via VPS; inbound via fetchmail or Cloudflare Email Routing.
3. **External storage:** Move mailboxes from `/home/mailuser/Maildir` to SD card (`/sdcard/...`) to preserve space and survive wipes.
4. **More users:** `sudo useradd -m <name>` auto-creates mailbox via Maildir.

---

## 9. Handover Notes

- All services confirmed working at time of completion.
- If resuming after reboot: re-run the restart command block in §4.
- Do not open ports 2525/1143/80 on the router — LAN-only by design.
- The Python mail servers are minimal implementations (LOGIN, SELECT, FETCH, STORE, LOGOUT). For production use, replace with a full IMAP library or migrate to a VPS running real Dovecot/Postfix.
- Credentials: `mailuser` / `Passw0rd!` — change before any wider deployment.

---

**End of jobcard.** Phase 1 is live and ready for extension.