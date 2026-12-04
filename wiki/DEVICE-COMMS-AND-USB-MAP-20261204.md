# Device comms + USB map (2026-12-04)

**The one-device model:** the Android phone (SM-S721B, `r12s`) and the openSUSE Tumbleweed
proot are ONE device, two viewpoints. The proot shares the phone's loopback/network
namespace, so a connect from the proot reaches Android-app listeners and vice versa.
Every attribution below therefore comes from the DEVICE side socket table
(`/proc/net/*` is Permission denied inside the proot), where the whole proot is just
`u0_a386` (uid 10386, `com.termux`).

## 1. Loopback listeners, attributed (VERIFIED 2026-12-04)

Connect-tested from the proot in one process, then joined inode -> `/proc/pid/fd` -> owner.

| port | owner (proot, uid 10386) | pid:comm | role |
|---|---|---|---|
| 2222 | sshd | 29757:sshd | SSH into proot |
| 4713 | pulseaudio | 13263:pulseaudio | Termux PulseAudio bridge |
| 4870 | nostr_bus relay | 1473:node | `relay.mjs --bind=127.0.0.1` |
| 5037 | adb server | 27795:adb | local ADB server |
| 8323 | webhook-runner | 5434:python3 | `/root/webhook-runner/server.py` |
| 8390 | in-house relay | 5853:python3 | HTTP inbox |
| 8399 | endpoint_sync | 18137:python3 | wireless-debug endpoint receiver |
| 8400 | pybridge | 12871:python3 | `pybridge.py 8400 tcp:127.0.0.1:8790` |
| 8787 | whatsapp serve | 31240:whatsapp | bridge |
| 8790 | device-control MCP | 10382:python3 | |
| 8791 | kazang MCP | 10892:python3 | |
| 8792 | social MCP | 11383:python3 | |
| 8793 | meta-business MCP | 11848:python3 | |
| 11434 | ollama | 13838:ollama | local LLM |
| 18789 | OpenClaw gateway | 3191:openclaw-gatewa | tcp 127.0.0.1 + tcp6 ::1 |
| 49374 | opencode main | 24611:opencode | |
| 49375 | opencode nested desk | 32231:opencode | |
| 61148 | tailscaled | 790:tailscaled | tcp, userspace networking |

Refused (DOWN at probe time): 5951 VNC, 8081 terminal_server, 8794 library base, 8888 termux-ai.

### Non-proot listeners on the same phone
| port | uid | package | note |
|---|---|---|---|
| 5555 | 2000 | com.android.shell (adbd) | legacy tcp adb |
| 36527 | 2000 | com.android.shell (adbd) | |
| 8322 | 10490 | io.github.swiftstagrime.termuxrunner | NanoHTTPD trigger (Bearer) |
| 35131 | 10115 | com.android.proxyhandler | |
| 41091 + 3 on 192.168.1.68 (51692/53601/64660) | 10275 | com.google.android.gms | LAN-facing |

## 2. ADB transports (VERIFIED)
`adb devices -l` -> only `emulator-5554 ... product:r12sxxx model:SM_S721B device:r12s transport_id:1`
(the USB transport of the lab phone itself; no wireless transport at probe time, no TV).

## 3. USB (phone is the HOST) (VERIFIED topology, identities INCONCLUSIVE)
`dumpsys usb`: `IsHostConnected=true`, `IsDeviceConnected=false`, port0 dual-role connected,
`mSupportDualRole=true`. Phone's own device-side config: `sys.usb.config=rndis,adb`.

Current sysfs/devfs tree (bus 1 = 001, bus 2 = 002):
- `/dev/bus/usb/001` -> 001(root hub), 002, 003, 004, 005
- `/dev/bus/usb/002` -> 001(root hub), 004, 005
- sysfs: `1-1` (hub) -> `1-1.4` -> `1-1.4.1`, `1-1.4.4`; `2-1` -> `2-1.1`
- connection log: 002/003, 002/005, 001/004, 001/005 (num_connects=5)

**Identity of each device is UNREADABLE from shell**: every sysfs attribute
(idVendor/idProduct/manufacturer/product/bDeviceClass/busnum/devnum/speed/...) is
`Permission denied` (SELinux, u:r:shell:s0), uevent files empty, and `/dev/bus/usb/*`
nodes are `root usb` (shell not in group usb) so they cannot be opened either.
What IS verified is the tree shape and the mounted storage below.

### Mounted USB storage (two ntfs3 volumes, read-only)
```
/dev/block/vold/public:8,81 -> /mnt/media_rw/70402EB4402E8148  ntfs3 ro
/dev/block/vold/public:8,82 -> /mnt/media_rw/64703A88703A614A  ntfs3 ro
```
Both MOUNTED to user 0. Content, size and labels are INCONCLUSIVE: `/mnt/media_rw`
is gid 1077 (media_rw) and shell gets Permission denied on `ls`/`df`; `/sys/block/sd*`
exists neither to shell nor in the proot. This updates USB-DRIVE.md - the second disk
now presents two readable-as-blockdev partitions (public:8,81/8,82) instead of the
earlier "unreadable, sgdisk failed".

## 3b. Ethernet / network interfaces (VERIFIED 2026-12-04)
Device side (`ip -br addr`, `dumpsys ethernet`):
- **eth0**: ifindex 60, MAC `00:e0:4c:68:10:96` (Realtek OUI), state **DOWN, NO-CARRIER**,
  no IP configuration, `networkAgent: null`, IpClient null. EthernetTracker is enabled,
  interface filter `eth\d`, eth0 is the tethering interface, advertised capability
  LinkUp/DnBandwidth >= 100000 Kbps. So a wired NIC exists but has no link and no address.
- **usb0**: the phone's own RNDIS gadget (`gadget.0`), DOWN. `sys.usb.config=rndis,adb`
  means the phone presents RNDIS+ADB to whatever host it is plugged into.
- **wlan0** is the only active uplink: 192.168.1.68/24, fe80::205e:cdff:febb:9342/64.
- Which USB device backs eth0 is INCONCLUSIVE: `readlink /sys/class/net/eth0/device`
  yields nothing readable and every sysfs attribute is denied. The Realtek MAC is
  consistent with the documented RTL8153 dock, but that is inference, not evidence.

Proot side: `ip -br addr` shows only `wlan0`, `dummy0`, `lo` - a narrower netlink view
for the Termux app uid than shell gets, not a different network: loopback sockets are
shared (proven by the port test in section 1). `/sys/class/net/` is Permission denied
in the proot.

## 3c. USB mass storage, refined (VERIFIED via /proc/partitions)
`/proc/partitions` names the disks the earlier probe could not:
- **sdf = 78,150,744 KiB (74.5 GiB)**: sdf1 (100 MiB) + sdf2 (74.4 GiB) - the two
  ntfs3 volumes mounted ro are BOTH partitions of this one disk.
- **sdg**: present in `/sys/class/block` but absent from `/proc/partitions` - the
  second disk stays unreadable (vold: `sgdisk failed to scan /dev/block/vold/disk:8,96`).
- sda = 249,892,864 KiB (~238 GiB) internal storage; sdb/sdc/sdd/sde are small
  (4-20 MiB) virtual devices.
Sizes are verified; filesystem labels and contents remain unreadable (gid 1077).

## 4. Walls (unchanged)
- `/proc/net/*` denied in the proot -> attribution must go through the device side.
- Proot cannot open `/dev/bus/usb`; shell cannot either on this build (group usb absent).
- USB volume bytes unreadable by uid 2000; the proot is further away still.

## 5. Repro
```
/root/bin/python3 /tmp/opencode/port_probe.py        # connect test + /proc/net + sysfs
adb -s emulator-5554 shell 'for f in /proc/net/tcp /proc/net/tcp6 /proc/net/udp; do awk "NR>1 && \$4==\"0A\" {print \$2, \$8, \$10}" $f; done'
adb -s emulator-5554 shell 'dumpsys usb | head -80; dumpsys mount | grep -E "StorageVolume|state="; cat /proc/mounts | grep media_rw'
```

Pids are a sample; re-run the join to refresh. Tags: port owners + USB topology +
mounted volumes VERIFIED; device identities and volume contents INCONCLUSIVE
(permission walls), never zero.
