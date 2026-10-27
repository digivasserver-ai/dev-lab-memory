# DEV LAB SAVE POINT — v1.0 (2026-10-27)

**Lab:** openSUSE Tumbleweed proot on Samsung SM-S721B (r12s), Android 16, aarch64  
**Save Point ID:** SP-20261027-v1  
**Status:** Operational — Phase 1 complete, Phase 2 website built (blocked: needs domain + cloud token for public access), Both Tracks active

---

## 1. Environment Snapshot

| Component | Version/Detail |
|-----------|---------------|
| Host OS | openSUSE Tumbleweed 20261020 |
| Architecture | aarch64 (ARM64) |
| Kernel | Linux 6.17.0-PRoot-Distro |
| RAM / CPU | ~7 GB / 10 cores |
| LAN IP | 192.168.1.23 (wlan0) |
| Init | No systemd (manual service start) |
| Capabilities | All dropped (no CAP_NET_BIND_SERVICE, etc.) |
| Signal 36 | Active (SIGRTMIN+2) — `trap '' 36` required |
| Python | 3.10.21 (uv shim at `/root/bin/python3`) |
| Rust | 1.99.0 via rustup (targets: aarch64-unknown-linux-gnu) |
| Git | 2.56.0 |

---

## 2. Phase 1 — LAN Website + Email Server (COMPLETE)

### Website (Caddy v2.11.4)
| Item | Detail |
|------|--------|
| Binary | `/usr/bin/caddy` |
| Config | `/etc/caddy/Caddyfile` |
| Root | `/srv/www` |
| Ports | 80 (HTTP) + 443 (HTTPS, local TLS cert) |
| URL | `http://192.168.1.23` / `https://192.168.1.23` |
| Process | `caddy run --config /etc/caddy/Caddyfile` |

### Email (Python-based — Postfix/Dovecot cannot run in proot)
| Item | Detail |
|------|--------|
| SMTP | `/root/lanmail/smtp_server.py` → port 2525 |
| IMAP | `/root/lanmail/imap_server.py` → port 1143 |
| Mail user | `mailuser` / `Passw0rd!` |
| Maildir | `/home/mailuser/Maildir/{new,cur,tmp}` |
| Verified | SMTP send → IMAP read end-to-end |

### Restart command (after reboot):
```bash
trap '' 36
nohup caddy run --config /etc/caddy/Caddyfile >/tmp/caddy.log 2>&1 &
nohup python3 /root/lanmail/smtp_server.py >/tmp/smtp.log 2>&1 &
nohup python3 /root/lanmail/imap_server.py >/tmp/imap.log 2>&1 &
```

---

## 3. Web Development Toolbox

### Scripts (`/root/webdev/`, aliases in `/root/.bashrc`)

| Command | Purpose |
|---------|---------|
| `web-new <name> [template]` | Create project scaffold (`basic`, `blog`, `portfolio`, `landing`) |
| `web-deploy <name>` | Deploy project to `/srv/www` (live on LAN) |
| `web-serve [port] [dir]` | Local preview server (Python http.server) |
| `web-watch <name>` | Auto-deploy on file changes |
| `web-render.sh <src> <out>` | Basic static site renderer with `{{VAR}}` substitution |

### First project: `mysite`
- Path: `/root/webdev/projects/mysite/`
- Git-initialized, deployed to `/srv/www`
- Files: `index.html`, `pages/about.html`, `css/style.css`, `js/main.js`

---

## 4. Rust Tool: lab-sentinel (Service Monitor)

**Binary:** `/usr/local/bin/lab-sentinel` (521 KB, aarch64 release)  
**Source:** `/root/rust-tools/lab-sentinel/`  
**Linker workaround:** `RUSTFLAGS="-C link-arg=-fuse-ld=bfd"` (lld incompatible in proot)

| Feature | Implementation |
|---------|---------------|
| Health checks | TCP connect to ports 80, 2525, 1143 every 30s |
| Auto-restart | Spawns `caddy run`, `python3 smtp_server.py`, `python3 imap_server.py` if down |
| Signal 36 | `signal(SIGRTMIN+2, SIG_IGN)` in Rust |
| Atomic logs | Write to `.tmp` then `rename()` — no truncation on kill |
| No systemd | Plain `nohup` background process |
| Modes | `--check` (one-shot) or watch loop |

### Commands:
```bash
lab-sentinel --check
cat /tmp/lab-sentinel.log
trap '' 36
nohup lab-sentinel >/tmp/lab-sentinel-stdout.log 2>&1 &
```

---

## 5. Both Tracks: RenderScript + Rust Image Processing

### Track A: Android RenderScript APK Analysis
**Target Repo:** https://github.com/android/renderscript-samples (BasicRenderScript)

| Status | Detail |
|--------|--------|
| GitHub clone | ❌ BLOCKED — DNS cannot resolve github.com (network restriction in proot) |
| Local APK analysis | ✅ Working — analyzed `Unexpected-Keyboard-release.apk` with `/root/re_apk.sh` |
| APK tools available | `apktool`, `jadx`, `re_apk.sh` at `/root/` |
| Execution | ❌ Cannot run Android APKs inside openSUSE proot |
| Analysis | ✅ Can decompile/inspect APKs with `jadx` / `re_apk.sh` |
| Sample APK analyzed | `Unexpected-Keyboard-release.apk` (juloo.keyboard2 v2.1.0, arm64-v8a + others) |

### Track B: Rust Image Processing (lab-native)
**Project:** `/root/rust-tools/imgproc/` — BUILD COMPLETE

| Status | Detail |
|--------|--------|
| Binary | `/usr/local/bin/imgproc` (5.6 MB, aarch64 release) |
| Source | `/root/rust-tools/imgproc/` (Cargo.toml, src/main.rs) |
| Dependencies | `image` crate v0.25 |
| Build flags | `RUSTFLAGS="-C link-arg=-fuse-ld=bfd"` (lld incompatible in proot) |
| Tested | ✅ Resized 736×1299 JPEG → 400×300; 1080×1920 JPEG → 200×200 |
| Usage | `imgproc <input.jpg> <output.jpg> [width] [height]` |

---

## 6. Known Limitations & Debug Notes

| Issue | Impact | Workaround |
|-------|--------|------------|
| No systemd | `systemctl` doesn't work | `nohup` + manual process management |
| All capabilities dropped | Ports <1024 blocked, netlink blocked | Use high ports (2525, 1143); Caddy on 80 works as root |
| Signal 36 | ~10-15% of processes die (exit 164) | `trap '' 36` in shell; `SIG_IGN` in Rust/Python |
| Postfix/Dovecot | Cannot start in proot | Python SMTP/IMAP replacements |
| CGNAT / no public IPv4 | No direct inbound internet | Cloudflare Tunnel (Phase 2) |
| Port 25 blocked | No direct internet SMTP | VPS relay (Phase 3) |
| lld linker incompatible | Rust linking fails with `--fix-cortex-a53` | Use `ld.bfd` via `RUSTFLAGS` |
| `which` command missing | Some scripts fail | Use `command -v` or full paths |

---

## 7. Phase 2 — Public Website (BUILT — BLOCKED on domain + cloud token)

### Website Pages Built
| Page | Path | Purpose |
|------|------|---------|
| Home | `/srv/www/index.html` | Landing page with service grid + APK download |
| 1Voucher Dashboard | `/srv/www/1voucher.html` | Unified voucher + bank + travel + funds |
| Voucher Store | `/srv/www/vouchers.html` | Individual voucher purchase with amount entry |
| Bus Booking | `/srv/www/travel.html` | Location/destination/date/passengers search |
| Load Funds | `/srv/www/funds.html` | Ozow Instant EFT + wallet balance |
| Merchant Portal | `/srv/www/merchant.html` | Universal voucher redemption (DVC-0042) |
| APK Download | `/srv/www/downloads/digivas-connect-debug.apk` | 95 MB debug build |
| Catalog Data | `/srv/www/data/catalog.json` | Product catalog JSON |

### Catalog: voucher brands
Betway Bucks, Hollywood Bets, OTT Voucher, Bet.co.za, LottoStar, BluVoucher, Marshalls World of Sport, TabGold, YesPlay, Steam, Uber, Easyload Voucher, 1Voucher

### Catalog: bank cash-out
Nedbank Cashout, Std Bank Money

### Catalog: travel
Bus Booking (location, destination, departure date, adults/children/infants)

### Catalog: load funds
Ozow Instant EFT (phone for SMS link, amount), Add to Balance

### Blocked — Needs Your Action
| Step | What's needed |
|------|--------------|
| Buy domain | ~$10–15/year (Namecheap, Cloudflare, Porkbun, etc.) |
| Add to Cloudflare | Account + nameserver update at registrar |
| Create tunnel | Cloudflare Zero Trust dashboard → Tunnels → create tunnel → copy token |
| Run tunnel | `cloudflared tunnel run --token <YOUR_TOKEN>` (headless) |

### Tunnel config template (ready for your token)
```bash
mkdir -p ~/.cloudflared
cat > ~/.cloudflared/config.yml <<EOF
tunnel: <YOUR-TUNNEL-UUID>
credentials-file: ~/.cloudflared/<YOUR-TUNNEL-UUID>.json

ingress:
  - hostname: yourdomain.com
    service: http://127.0.0.1:80
  - hostname: downloads.yourdomain.com
    service: http://127.0.0.1:80
  - service: http_status:404
EOF

trap '' 36
nohup cloudflared tunnel run --token <YOUR-TOKEN> >/tmp/cloudflared.log 2>&1 &
```

---

## 8. Digivas Connect APK Build Status

| Item | Status |
|------|--------|
| Debug APK | ✅ `/root/digivas-connect/app/build/outputs/apk/stable/debug/app-stable-debug.apk` (95 MB) |
| Release APK | ❌ Needs signing keystore (`SIGNING_KEY_*` env vars) |
| Gradle build | ⚠️ Times out — signal 36 kills JVM processes |

---

## 9. GitHub Scaffolding (COMMITTED LOCALLY — PUSH BLOCKED)

**Repo:** `/root/devlab-digivas-connect/`  
**Commit:** `8847fec` — Initial scaffolding: Digivas Connect web platform  
**Remote:** `https://github.com/digivasserver-ai/digivas-connect.git` — **does not exist yet**

### Files committed locally (12 files, 1594 insertions)
| File | Purpose |
|------|---------|
| `README.md` | Project overview + deploy instructions |
| `package.json` | Node metadata + npm scripts |
| `.gitignore` | Ignore node_modules, APKs, keystores, logs |
| `LICENSE` | GPL-3.0 (CloudStream fork) |
| `docs/SCAFFOLDING.md` | Directory layout + next steps |
| `src/data/catalog.json` | Product catalog JSON |
| `src/pages/index.html` | Landing page |
| `src/pages/1voucher.html` | Unified dashboard |
| `src/pages/vouchers.html` | Voucher store |
| `src/pages/travel.html` | Bus booking |
| `src/pages/funds.html` | Load funds |
| `src/pages/merchant.html` | Merchant portal |

### Push blocker
```bash
remote: Repository not found.
fatal: repository 'https://github.com/digivasserver-ai/digivas-connect.git/' not found
```

### Action needed (you)
1. Create the repo at: https://github.com/digivasserver-ai/digivas-connect.git
2. Then run:
```bash
cd /root/devlab-digivas-connect
git push -u origin main
```

**Note:** The 95 MB APK is gitignored (`*.apk` in `.gitignore`) and won't be pushed. Use Git LFS or add it explicitly if needed.

---

## 10. Files Created This Session

```
/usr/local/bin/lab-sentinel          # Rust service monitor binary
/root/rust-tools/lab-sentinel/       # Rust source (Cargo.toml, src/main.rs)
/root/lanmail/smtp_server.py         # Python SMTP server (port 2525)
/root/lanmail/imap_server.py         # Python IMAP server (port 1143)
/etc/caddy/Caddyfile                 # Caddy website config
/srv/www/                            # Live website root
/srv/www/index.html                  # Landing page + service grid
/srv/www/1voucher.html               # Unified dashboard (voucher+bank+travel+funds)
/srv/www/vouchers.html               # Individual voucher purchase
/srv/www/travel.html                 # Bus booking search
/srv/www/funds.html                  # Ozow Instant EFT + wallet balance
/srv/www/merchant.html               # Universal voucher merchant portal
/srv/www/downloads/                  # APK download directory
/srv/www/downloads/index.html        # Digivas Connect download page
/srv/www/downloads/digivas-connect-debug.apk  # APK (95 MB)
/srv/www/data/catalog.json           # Product catalog JSON
/root/webdev/web-*.sh                # Web dev toolbox scripts
/root/rust-tools/imgproc/            # Rust image processor
/usr/local/bin/imgproc               # Built imgproc binary
/dev-lab-memory/wiki/JOBCARD-LANMAIL-PHASE1.md  # Phase 1 jobcard
/dev-lab-memory/wiki/SAVEPOINT-v1-20261027.md  # This save point
```

---

**Save point v1.0 complete.** Phase 1 operational on LAN. Phase 2 website built + GitHub scaffolding committed locally. Blocked waiting for: (1) domain purchase + Cloudflare tunnel token for public access, (2) GitHub repo creation at digivasserver-ai/digivas-connect.git to push the commit. All lab-side infrastructure ready.