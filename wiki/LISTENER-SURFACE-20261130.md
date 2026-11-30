# LISTENER SURFACE — attributed port map (2026-11-30 08:06Z)

**Kind:** device probe, read-only (no state change, no permission change, no devscope call needed)
**Mode:** android
**Status:** VERIFIED for every row below unless tagged otherwise.

Why this page exists: the lab recorded *some* loopback ports by hand (8390 relay,
8787 bridge, 8790 device MCP, 18789 OpenClaw, 8399 endpoint_sync, 8322
termuxrunner, 8323 webhook runner, 4713 PulseAudio, 2222 SSH) but never attributed
them from the device side. One of those recorded rows is **wrong** (8322's bind
address), one port had no row anywhere (4870), and 8323 was documented yet its
all-interfaces bind had never been noticed. This is the method that settles it in
one pass.

## 1. The method (reusable)

Inside the proot `/proc/net/tcp` is denied, so `ss`/`lsof` return **empty, not
zero** — the known trap (see DECIPHERING-PACKED-SETTINGS). From **adb shell
(uid 2000)** the same files ARE readable, which makes uid attribution possible
without root:

```bash
adb -s <phone> shell cat /proc/net/tcp  > tcp4.txt   # IPv4
adb -s <phone> shell cat /proc/net/tcp6 > tcp6.txt   # IPv6 + all-interfaces binds
adb -s <phone> shell pm list packages -U > pmu.txt   # uid -> package
```
Then keep only `st=0A` (LISTEN), decode the hex port, and join column 8 (`uid`)
against `pm list packages -U`. Small `/root/bin/python3` join, 3 adb calls total.

Field notes that matter:
- `ss -ltn` on the device prints `Cannot open netlink socket: Permission denied`
  **and still lists the sockets** — the error is about process attribution only.
  Sent to a log, that line looks like failure. It is not.
- `pm list packages -U` is the attribution source. `ss -ltnp` (pid) stays denied,
  so attribution stops at **uid**, never at pid. Anything finer is INCONCLUSIVE.
- A bind shown as all-zeros in `/proc/net/tcp6` = `::` = **every interface**,
  including IPv4 via v4-mapped. That is the difference between "loopback tool"
  and "LAN-exposed tool" — and it is invisible in `ss` output if you only look
  at the address string.

## 2. Attributed listeners (23, one snapshot)

| port | bind | uid | owner | note |
|---|---|---|---|---|
| 2222 | 0.0.0.0 | 10386 | Termux | sshd, by design (TMUX.md) |
| 4713 | 127.0.0.1 | 10386 | Termux | PulseAudio (PROOT-SOUND.md) |
| 4870 | 127.0.0.1 | 10386 | Termux | **undocumented** |
| 5037 | 127.0.0.1 | 10386 | Termux | adb server |
| 5555 | :: | 2000 | com.android.shell | wireless adbd |
| 8322 | **:: (all)** | 10490 | io.github.swiftstagrime.termuxrunner | **DEFECT-60 below** |
| 8323 | **0.0.0.0 (all)** | 10386 | Termux → `DevLabWebhookRunner/1.0` | lab webhook runner, moved off 8322 on 2026-11-22; documented in AUTOMATION-PLAYBOOK |
| 8390 | 127.0.0.1 | 10386 | Termux | in-house relay |
| 8399 | 127.0.0.1 | 10386 | Termux | endpoint_sync |
| 8787 | 127.0.0.1 | 10386 | Termux | WhatsApp bridge |
| 8790-8793 | 127.0.0.1 | 10386 | Termux | 8790 = device-control MCP; 8791-8793 = other MCP HTTP surfaces |
| 11434 | 127.0.0.1 | 10386 | Termux | ollama |
| 18789 | 127.0.0.1 + ::1 | 10386 | Termux | OpenClaw gateway (both stacks, loopback only) |
| 33575 | :: | 10275 | com.google.android.gms | Google service |
| 35865 | :: | 10115 | com.android.proxyhandler | captive-portal proxy, system |
| 49374 / 49375 | 127.0.0.1 | 10386 | Termux | OpenCode main + nested desk |
| 61148 | 0.0.0.0 | 10386 | Termux | **INCONCLUSIVE** — see §4 |
| 64660 | ::ffff:192.168.1.61 | 10275 | com.google.android.gms | Google service |

## 3. LAN reachability test (the claim that matters)

Bind address alone does not prove exposure, so each candidate was connect-tested
from the proot against the phone's LAN IP (1080p `bash /dev/tcp`, 3 s timeout):

| target | via 127.0.0.1 | via 192.168.1.61 | verdict |
|---|---|---|---|
| 8322 termuxrunner | OPEN | **OPEN** | LAN-reachable |
| 8323 webhook runner | OPEN | **OPEN** | LAN-reachable |
| 8790 device MCP | — | refused | loopback-only, correct |
| 2222 ssh | — | OPEN | by design |
| 61148 | — | refused | see §4 |

So the loopback-only discipline holds for every lab service **except** 8322 and
8323. Both are on the same Wi-Fi as the rest of the house.

## 4. Open items / honest gaps

- **61148** reads `0.0.0.0` + uid 10386 in `/proc/net/tcp`, and is **reachable on
  127.0.0.1 but refused on 192.168.1.61** — confirmed on **two** samples
  (08:06Z and 09:25Z), so it is not a transient socket. That combination is a
  counterexample to reading exposure off the bind address: a `0.0.0.0` bind does
  **not** imply LAN-reachable. Mechanism UNVERIFIED — candidates are a
  `SO_BINDTODEVICE` restriction, a per-app netId/fwmark policy, or an iptables
  rule; settling it needs pid-level attribution and `iptables -L`, both of which
  uid 2000 is denied. Tagged **INCONCLUSIVE**: not proven safe, not proven exposed.
  **Practical rule: the connect test decides, the bind address only nominates.**
- **4870** is a Termux-uid loopback listener with no doc row anywhere. Low risk
  (loopback), unexplained.
- **8791-8793** — only 8790 is documented as the device-control MCP. The triple
  is presumably the other MCP HTTP surfaces, but that is inference, not a read.
- Auth posture of 8322's `/trigger/...` routes is **RECORDED (Bearer token
  required), not re-tested** — and deliberately not tested, because those routes
  EXECUTE a script. Hitting one to prove the 401 would be a state-changing probe.
  `/` was queried instead and returns `404 {"error": "Not found"}` with no auth,
  which is consistent with a route-level token gate but does not prove it.
- 8323 is **not** an unexplained listener: it is the lab's own webhook runner
  (`/root/webhook-runner/server.py`, supervised by `loop_watchdog.sh` as
  "webhook runner"), moved off 8322 on 2026-11-22 and already documented in
  AUTOMATION-PLAYBOOK. The all-interfaces bind is **deliberate code, not drift**:
  `HOST = os.environ.get("WEBHOOK_HOST", "0.0.0.0")` — `0.0.0.0` is the default
  literal. Whether that default is wise on a shared Wi-Fi is a policy question,
  not a mystery. (Its own docstring still says "Listens on 0.0.0.0:8322" — stale
  comment left over from the port move.)

## 5. DEFECT-60 — recorded bind address is wrong

`MEMORY-CORE.md` F-052 and `wiki/AUTOMATION-PLAYBOOK.md` record termuxrunner's
HTTP trigger as `127.0.0.1:8322`. **VERIFIED 2026-11-30: it is bound to `::`
(all interfaces) and answers on `192.168.1.61:8322`.** The token gate is what
stands between it and any host on the LAN, not the bind address. Correct the
claim, not the risk assessment: the app is still not an escalation path (adb
shell already dominates it), but "loopback-only" must stop being repeated.

## 5b. Self-defect — "undocumented" was my error, not the lab's

The first revision of this page called 8323 "undocumented" and its bind
"unintentional". Both were wrong, and the memory repo said so the whole time:
AUTOMATION-PLAYBOOK already had the row (`:8323` = `com.termux` uid 10386 serving
`DevLabWebhookRunner/1.0`), and the binder is `/root/webhook-runner/server.py`,
whose `start.sh` records the 2026-11-22 move off 8322.

The failure was method, not evidence: I probed first and grepped second, then
wrote the "no documentation exists" sentence from the *probe*. Absence is a claim
about the corpus and can only be made after reading the corpus. Cost: one wrong
line pushed to both mirrors before the correction. Fixed here; the count in §1
now matches what the repo actually holds.

## 6. Reproduce

```bash
trap '' 36
D=$(adb devices | awk '/product:r12s/{print $1; exit}')
adb -s "$D" shell cat /proc/net/tcp  > /tmp/opencode/tcp4.txt
adb -s "$D" shell cat /proc/net/tcp6 > /tmp/opencode/tcp6.txt
adb -s "$D" shell pm list packages -U > /tmp/opencode/pmu.txt
# join st==0A rows on uid  (script in the session record)
timeout 3 bash -c 'exec 3<>/dev/tcp/192.168.1.61/8322 && echo OPEN'
```

## 7. Package counts — no drift

Polled the same snapshot window as the 06:42Z baseline:
**728 total / 488 system / 240 third-party / 10 disabled — identical**, and the
240 third-party lines diff clean after normalising `pm list` (`package:name`)
against the snapshot format (`name versionCode:N`). That normalisation is
mandatory: comparing the two raw forms produces a fake 240/240 delta.
Device `r12s`, Android 17 / SDK 37, uptime 6083 s.

## 7b. Second poll 09:25Z — the surface is stable

Re-ran the full method 79 minutes later:

| measure | 08:06Z | 09:25Z | delta |
|---|---|---|---|
| listeners | 23 | 23 | **none new, none gone** |
| third-party packages | 240 | 240 | identical (240-row diff clean) |
| counts | 728/488/240/10 | 728/488/240/10 | identical |
| uptime | 6083 s | 10 941 s | monotonic → **no reboot** |

Two samples of the same set is worth more than one exhaustive pass: it
distinguishes a stable surface from a snapshot artefact. The only behavioural
surprise was 61148 (§4), and it repeated exactly — which is why it is now recorded
as a counterexample rather than a curiosity.

