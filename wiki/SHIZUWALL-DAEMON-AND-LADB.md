# ShizuWall daemon + LADB setup (VERIFIED 2026-12-15)

**ShizuWall** (`com.arslan.shizuwall` 4.7.2 / versionCode 56, installed
2026-10-02, minSdk 30 / targetSdk 36) is a per-app firewall that runs without
root: a shell-uid daemon (`SystemDaemon`, via `app_process`) exposes a
token-gated control server on loopback, started either by the app's LADB
(Local ADB) flow or manually through the setup script the app writes to its
cache. Shizuku API permission is granted on this device. Full component
inventory: see `wiki/APK-DICTIONARY.md` §ShizuWall (that entry is the older
4.6.4 build; versions/permissions below are re-read live).

> The daemon token's **value is deliberately not recorded here** — it lives
> only in `/data/local/tmp/shizuwall.token` (mode 600) on the device and in
> the app-generated setup script. Read it there when needed; never copy it
> into docs, commits, or chat logs.

## The daemon (VERIFIED 2026-12-15)

Setup script (app-written, run as the shell user — **not** root, it refuses
uid 0):

```
/storage/emulated/0/Android/data/com.arslan.shizuwall/cache/shizuwall_adb_setup.sh
```

What it does, in order:

1. Copies `daemon.dex` from the app cache to `/data/local/tmp/daemon.dex` (mode 700).
2. Writes the daemon token to `/data/local/tmp/shizuwall.token` (mode 600) — value not recorded here.
3. Kills any previous daemon (pidfile `/data/local/tmp/daemon.pid`, then
   `pkill -f com.arslan.shizuwall.daemon.SystemDaemon`).
4. Truncates `/data/local/tmp/daemon.log`, then:
   `nohup env CLASSPATH=/data/local/tmp/daemon.dex /system/bin/app_process /system/bin com.arslan.shizuwall.daemon.SystemDaemon >> /data/local/tmp/daemon.log 2>&1 &`
5. Records the new pid, waits 2 s, reports success only if `/proc/<pid>` exists.

Device actions go through the devscope gate first
(`/root/devscope/devscope.py r12s --class destructive` → authorised), then:

```sh
/root/adb_main.sh shell sh /storage/emulated/0/Android/data/com.arslan.shizuwall/cache/shizuwall_adb_setup.sh
```

Verified result 2026-12-15: `ShizuWall daemon started (pid 20046)`, rc=0;
independently re-read: pid alive with PPID 1, cmdline
`/system/bin/app_process /system/bin com.arslan.shizuwall.daemon.SystemDaemon`,
log shows `TCP server started on port 18522` / `Listening on 127.0.0.1:18522`.
The log also showed repeated `Unauthorized access attempt` lines immediately
after startup — **who** is probing 18522 without the token is INCONCLUSIVE
(not identified this session; the gate itself demonstrably works).

## The LADB `ECONNREFUSED` trap (VERIFIED 2026-12-15)

Symptom (from the app): `ConnectException: failed to connect to
/192.168.1.95 (port 46243) … ECONNREFUSED`, state DISCONNECTED.

Cause: **46243 was the pairing port, not the connect port.** Pairing ports are
ephemeral (they exist only while the "Pair device using Wi-Fi" dialog is open);
the connect port is the "IP address & port" shown under Wireless debugging —
here `service.adb.tcp.port=5555`, `adb_enabled=1`, phone wlan0 at
`192.168.1.95`, and `ss -ltn` shows adbd listening on `*:5555` with nothing on
46243. Proof: `adb connect 192.168.1.95:5555` → `connected to 192.168.1.95:5555`
(`SM_S721B` listed). Fix in the app's LADB setup: host `192.168.1.95`, port
`5555`. The wireless-debug port rotates on toggle/restart — re-read it from
the IP & port dialog each time; never enter a pairing port there.

## Fit for this userspace (assessed 2026-12-15)

**Good fit, with guardrails.** For this specific device+lab:

- No root needed and no **VPN slot** consumed — unlike NetGuard/Rethink-style
  VpnService firewalls, which would drag the proot's networking and loopback
  MCP services through a tunnel. A shell-uid packet-filter daemon leaves
  loopback lab services untouched in principle.
- Shizuku is already Device Owner here, so the required shell privilege is
  proven infrastructure, not a new grant.
- Control channel is loopback-only and token-gated (mode-600 token file).

Guardrails before real block rules:

1. **Exempt the Termux uid first** (`u0_a386`) and start logging-only/
   allowlist-first — one over-broad rule takes the lab's outbound
   (mirrors/Mega/HF) down with it.
2. **Reboot survival unproven**: daemon lives in `/data/local/tmp`; a boot
   receiver exists, but whether the setup script must be re-run after reboot
   is UNVERIFIED — test deliberately.
3. Scope limit (recorded earlier in `wiki/AUTOMATION-PLAYBOOK.md`): ShizuWall
   is per-app firewall only, no DNS/hosts import — host blocklists still
   belong to RethinkDNS-class tooling.

## Evidence commands

```sh
/root/adb_main.sh shell sh /storage/emulated/0/Android/data/com.arslan.shizuwall/cache/shizuwall_adb_setup.sh
/root/adb_main.sh shell "cat /data/local/tmp/daemon.pid; cat /data/local/tmp/daemon.log"
/root/adb_main.sh shell "getprop service.adb.tcp.port; ss -ltn | grep 5555"
adb connect 192.168.1.95:5555
```
