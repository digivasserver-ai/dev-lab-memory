# Connectivity flap + the vhosts-VPN amplifier (2026-12-19, VERIFIED)

**Incident:** owner reported "labs internetvis down" ~00:08Z. The lab's internet was
**flapping**, not down: one probe caught it up, the next caught a hard-outage window,
the third caught it up again. Root cause visible in `dumpsys connectivity`: a Wi-Fi
network-agent re-creation at **00:11:34Z** inside the outage window, amplified into a
full outage by a third-party VPN sitting in the traffic path for nearly every uid.

## Timeline (all VERIFIED live, 2026-12-19)

| time (Z) | event | evidence |
|---|---|---|
| ~00:08 | owner reports internet down | owner message |
| ~00:10 | probe 1: UP — DNS resolves, `api.github.com` HTTP/2 200, Wi-Fi COMPLETED, gateway ping 4.1 ms | curl + adb batch |
| **00:11:34** | **Wi-Fi network agent re-created** (disconnect/reconnect event) | `dumpsys connectivity`: network{103} `created=2026-12-19T00:11:34.487Z`, `firstValidated` +1.5 s |
| ~00:12 | probe 2: **ALL 000** — forms.office.com, github.com, gitlab.com, mega.co.nz all fail (4 × 8 s HEAD) | curl matrix |
| ~00:15 | probe 3: UP — github 200 ×2 (2 s apart), gateway 5.7 ms, RSSI −63→−49 | curl + adb batch |
| ~00:17 | the SOSF form URL itself: **405 ×2** = endpoint alive (HEAD rejected; browser GET loads) | curl |

## The mechanism — two layers

1. **Wi-Fi flaps.** Agent re-created 00:11:34; the phone is on 2.4 GHz channel 11
   (2467 MHz), RSSI moved −63 → −49 within minutes, link 104 Mbps. The AP is
   "Openserve-DDD9" (BSSID ac:60:6f:a8:c1:e9). Why it flapped (interference? ONT? phone
   side?) is **UNVERIFIED** — no logcat was captured during the events.
2. **The vhosts VPN amplifies every blink into a total outage.** network{101} =
   `VPN:com.github.xfalcon.vhosts` ("Virtual Hosts" app), tun0, DNS 8.8.8.8,
   `UnderlyingNetworks: [103]` (pinned to Wi-Fi), covering uids 0–10281, 10345–99999 —
   **including Termux's 10386**, i.e. the entire lab. When the Wi-Fi agent dies and
   re-creates, the VPN's route dies with it: most apps see "no internet" while the
   gateway answers in 5 ms. Cellular (network{100}, LTE, rmnet1 6.39.212.3) is
   **independently VALIDATED** with its own default route in table 1016 — a real backup
   path that the Wi-Fi-pinned VPN does not automatically ride.

**Provenance of the vhosts VPN: UNCONFIRMED — grep resolved 2026-12-19**: zero mentions
anywhere in the memory repo (wiki/ + MEMORY.md + MEMORY-CORE.md); the single hit lab-wide
is `com.github.xfalcon.vhosts/.VhostsActivity` at
`/root/artifacts/desktop-layer-20261218/launcher_acts.txt:77`, confirming the app is
installed with a launcher icon but saying nothing about who installed it or why. The lab
documents everything it installs itself (Shizuku, Dhizuku, rishrelay, ...); this is not
documented, so it is most likely owner-installed. Decide keep/disable deliberately;
do not disable blind — it may be there for hosts-based domain routing.

## Routing facts (Android policy tables — do not misread)

- `ip route` (main table) shows **no default route** on this phone — that is normal
  Android per-network policy routing, not a fault: `default via 192.168.1.254 dev wlan0
  table 1055` and `default via 6.39.212.1 dev rmnet1 table 1016`. Same phenomenon as
  `wiki/PENDING-CONTRIBUTIONS-QUEUE.md` §gateway draft (RTA_TABLE / main-table filter).
- Read defaults with `ip route show table all | grep default`, never the main table alone.

## Reusable probe recipe (one adb spawn)

```sh
adb -s emulator-5554 shell "dumpsys wifi 2>/dev/null | grep -m1 'mWifiInfo'; \
  ip -br addr | head -8; ip route show table all 2>/dev/null | grep -i default | head -4; \
  ping -c3 -W2 192.168.1.254 2>&1 | tail -1"
adb -s emulator-5554 shell "dumpsys connectivity 2>/dev/null | grep -E 'NetworkAgentInfo|VALIDATED' | head -6"
# from proot: curl matrix over the endpoints that matter, x2 with a gap (flapping needs paired samples)
```

## Traps recorded (each cost time or nearly misled)

- **proot cannot ping**: `/system/bin/ping` → Operation not permitted (known wall).
  Device-side pings over adb are the valid ICMP source.
- **Device-side ICMP to 8.8.8.8 produced no summary line** (twice) — plausibly filtered;
  never read that as evidence. The functional HTTP tests are authoritative.
- **A single "up" probe between failures proves nothing.** The owner saw down, probe 1
  saw up, probe 2 saw dead, probe 3 saw up — only the paired bracket (probe 2's window
  vs the agent's created timestamp) identified the flap. Sample twice, with a gap.
- **All-endpoints-000 is a path failure, not per-site breakage** — four unrelated
  domains failing identically points at the local path (Wi-Fi/VPN), not the targets.
- **HEAD 405 on forms.office.com = UP**, not an error to chase.
- The first flap (~00:08, owner's report) predates probe 1's recovery — the full flap
  history was never captured; this doc records one observed flap, not all of them.

## Recommendations (owner actions, nothing changed by the lab)

1. The SOSF form is submittable now (endpoint verified alive at ~00:17Z).
2. If flapping continues: power-cycle the ONT/router, or move the phone to 5 GHz if the
   AP offers it (currently 2.4 GHz ch11, the interference-prone band).
3. The vhosts VPN is a single point of failure for connectivity *visibility*: every Wi-Fi
   blink reads as "internet down" for most apps. Either keep it knowing that, or disable
   it during connectivity-sensitive work — owner's call, provenance unconfirmed.
4. If this recurs, capture `logcat -d -b all -t 200` + a second `dumpsys connectivity`
   read DURING the dead window — that is what would have named the flap cause.

Companion docs: `wiki/PENDING-CONTRIBUTIONS-QUEUE.md` §gateway draft (policy-table
routing), `wiki/USB-INDEX.md` (transport walls), `wiki/LINUX-SIDE-VERIFY-20261202.md`
(proot fakes — the proot's own `ip route` view is not the device's).