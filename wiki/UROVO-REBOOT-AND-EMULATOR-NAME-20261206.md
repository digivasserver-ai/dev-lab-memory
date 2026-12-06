# Two corrections: my ping sweep rebooted the Urovo, and `emulator-5554` is not a factory image (2026-12-06)

Two things this session got wrong, both owner-prompted, both now settled with evidence.

## 1. A ping sweep is a harmful discovery method here - the Urovo rebooted

**This was my fault.** While looking for the D-Link camera and later for a second device I ran
a 254-host parallel ICMP sweep, twice, from the phone itself:

```sh
for i in $(seq 1 254); do (ping -c1 -W1 192.168.1.$i >/dev/null 2>&1 &) ; done
```

254 concurrent echo requests, sustained for ~8 s. The owner reports the **Urovo device
rebooted**, and repeated it happens "even wireless". So on this LAN a sweep is not a read-only
probe: it takes an industrial handheld off the network for as long as its reboot takes.

**UPDATE, 2026-12-06 later the same session — the owner supplied a better mechanism, and the
evidence backs it.** Owner: *"i know why the urovo restarts, its each time a new device
enters the network."*

That reframes the cause correctly: it is not that ICMP floods the Urovo, it is that a sweep
**makes devices appear**. The phone's own ARP table is the evidence — before the sweep it held
two resolved entries (`.254` the ONT, `.12` the TV); immediately after it held **eleven**
(`.10 .12 .13 .14 .17 .19 .26 .70 .72 .73 .254`). So one command made **nine hosts appear at
once**, which under the owner's rule is nine triggers, not one packet storm.

The two explanations do not conflict - the sweep *is* a mass new-device event - but the owner's
version predicts the general case the mine did not: the D-Link camera joining `Openserve-DDD9`
at ~12:1x, the Realtek adapter appearing as `eth0`, and the second phone all qualify. So the
retirement decision stands, and it now stands for the right reason.

**What is NOT yet proved:** the rule itself. Nobody has watched the Urovo reboot in step with a
controlled single-device join, and a deliberate test costs a reboot every time - it is the
owner's call, not a probe to run. What would settle it: the reboot timestamps the owner has
observed, correlated against device-join times on this LAN.

**The method is retired.** What replaces it:

- **`/proc/net/arp` is a pure read** - no packets leave the device. It only lists hosts the
  phone has already spoken to, so it is a *known-hosts* list, not a discovery sweep.
- **Targeted TCP connect to a port**, on those known hosts only (10 connections, not 254),
  which is what found the lab TV on `192.168.1.12:5555` without touching anyone else.
- Anything broader needs the owner's explicit go, because on this network it costs a device.

Run that way, the ARP table gives: `.10` Commscope, `.12` the TV (32:82:a7), `.13`, `.14`,
`.19` Samsung, `.26`, `.70`, `.72`, `.73` the D-Link camera, `.254` the ONT. No Urovo entry
appears, and no host other than the TV has 5555 open - so there is no second ADB device on
this LAN right now.

**Context from the lab's own record** (2026-11-22 sessions, and a `Urovo` folder in Mega):
the Urovo is a **Urovo 9100, Qualcomm/Snapdragon 32-bit, damaged screen** - the same
screenless-device wall the lab already documents. That is why it was never joined, not
because it is absent.

## 2. `emulator-5554` is a port name, not a factory provisioning image

Owner theory: Samsung devices are loaded with Android in batches of thousands, and that
factory provisioning might explain the `emulator-5554` transport name. **Refuted** - the
props that would show an emulator or a provisioning image are readable, and all of them say
retail, finished, non-emulator:

```
ro.kernel.qemu                          = 0        <- not an emulator, definitively
ro.product.model                        = SM-S721B
ro.product.device                       = r12s
ro.serialno                             = R5CY63RDARF
ro.build.tags                           = release-keys   <- not dev/eng keys
ro.debuggable                           = 0
ro.boot.factory_mode                    = 0
persist.sys.knox.provisioning_in_progress = 0        <- Knox provisioning NOT running
ril.device_provisioned                  = 1        <- normal, long-since-provisioned
```

The actual mechanism is one line: **`service.adb.tcp.port = 5555`.** adb names a transport
after the port it was reached on, and adbd on the device listens inside the 5554/5555 range,
so a USB-attached phone is reported by the host as `emulator-5554`. The name is the *host's*
convention, and it says nothing about the device's build - which is exactly why the lab's
standing rule is that identity is `ro.product.device`, never the transport.

Two transports are live right now and both are the one phone: `192.168.1.68:5555` (wireless)
and `emulator-5554` (USB) - the same `r12s` / `R5CY63RDARF` on both, already proved by the
identical `android_id` and uptime.

## Evidence tags

- **VERIFIED** (2026-12-06, live): `ro.kernel.qemu=0`, `release-keys`, `ro.debuggable=0`,
  `ro.boot.factory_mode=0`, `persist.sys.knox.provisioning_in_progress=0`,
  `service.adb.tcp.port=5555`; `adb devices -l` showing two transports both `device:r12s`;
  `/proc/net/arp` with the ten known hosts and a targeted-TCP result of only `.12:5555` open.
- **OWNER-REPORTED (recorded as such, not self-verified)**: the Urovo reboots when an IP scan
  runs, including over wireless.
- **DEFECT (mine)**: a 254-host parallel ICMP sweep, twice, as a discovery method.
- **REFUTED**: the factory/provisioning explanation for the `emulator-5554` name.
- **INCONCLUSIVE**: which of the ten ARP hosts is the Urovo (none of the readable OUIs
  matched it - the macvendors API rate-limited mid-probe - and the device was not in ARP at
  the time of the reboot). What would settle it: reading the Urovo's own label or its
  `/proc` over ADB once it is paired.
