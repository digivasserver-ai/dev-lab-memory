# Proot as a full PC - scope map (2026-12-04)

Owner scope: "turn this proot to a full pc". Measured read-only; nothing installed yet.

## What a full PC decomposes into, and the live status
| layer | status | evidence |
|---|---|---|
| display transport | PARTIAL | `com.termux.x11` installed AND running (pid 6207); stale `/tmp/.X11-unix/X99` socket (connection refused) from Nov 27; no X server process yet. `com.iiordanov.freeaRDP` installed as the RDP alternative. No VNC viewer app. |
| external monitor | BLOCKED (wall) | dock never negotiates DP Alt Mode (USB-C-HDMI-NO-VIDEO); DeX not active. TV route = wireless cast of the viewer app only. |
| desktop environment | ABSENT | no Xorg/Xwayland/Xvnc/startx/xterm/WM/DE in the proot (`command -v` all absent, no xsessions). Installable via zypper. |
| input | PARTIAL | touch works via the app layer; `/dev/input` denied in proot; phone is USB host so an OTG keyboard/mouse is possible, none attached at probe time (dumpsys input lists only sec_touchscreen/sec_touchpad). |
| audio | WORKS | PulseAudio 4713 (PROOT-SOUND) |
| GPU | PARTIAL | `/dev/dri` card0/card1/renderD128/renderD129 visible in proot; Mesa 26.2.8 + exynos_dri.so installed |
| storage | WRITABLE local | 33G free on /; USB disks are read-only (see DEVICE-COMMS-AND-USB-MAP) |
| init | NOT systemd PID1 | `systemctl` binary exists but the proot is a `proot-distro login` session, not a booted host. A desktop does not need systemd. |
| network | WORKS | wlan0 192.168.1.68/24 |
| compute | GOOD | 10 cores, 7.2G RAM (2.3G available), 12G zram |

## Realistic target
A full Linux desktop **on the phone's own screen** (or cast), not a PC with an HDMI monitor -
that wall is verified and does not move without new hardware evidence.

## Routes (all reversible, proot-side only)
- A. Termux:X11 + XFCE (recommended): start the X server in the app, `DISPLAY=:99`,
  `zypper in xfce4 xterm`, run the session. Lowest latency; /tmp is shared (socket visible).
- B. xrdp + freeaRDP: `zypper in xrdp xfce4`, connect the installed RDP client to
  127.0.0.1:3389 (loopback shared). More robust, slightly laggier, survives app restarts.
- C. Minimal WM (openbox + tint2 + xterm): smallest install if only a terminal desktop is wanted.

## Built so far (2026-12-04, VERIFIED)
- Installed: xfce pattern (XFCE 4.20), xorg-x11-server, xterm, xrdp + xorgxrdp, chromium,
  thunar. `/usr/share/xsessions/xfce.desktop` is the default session.
- XFCE verified to start: under a throwaway Xvnc display, `xfce4-session` and `xfwm4` ran;
  display torn down afterwards.
- xrdp: `/etc/xrdp/startwm.sh` execs `xfce4-session`; sesman + xrdp are running and
  127.0.0.1:3389 LISTENS. A local root password was set for the RDP login (proot only).
- Termux:X11's X server cannot be started from inside the proot (it is a Termux-side
  binary), and the proot `/tmp` is NOT shared with Termux's tmp - so route B (xrdp) is the
  self-contained one; route A needs the user to start `termux-x11 :99` in Termux first.
- `lsblk` shim at /root/bin/lsblk (device-backed over adb) because the proot denies
  /sys/dev/block - see DEVICE-COMMS-AND-USB-MAP-20261204.md.
- Still absent: physical keyboard/mouse over OTG (none attached), external display (wall).

## What this does NOT change
No root, no HDMI out, no /dev/input in the proot, USB disks stay read-only.
