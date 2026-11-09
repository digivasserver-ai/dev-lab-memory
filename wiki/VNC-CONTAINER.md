# VNC-CONTAINER — UserLAnd / Complete Linux Installer remote access

**Created 2026-11-09.** Documents how to access the Fedora 44 container running
inside the Complete Linux Installer app on the lab phone (SM-S721B).

## What is running
- App: `com.devwithzachary.completelinuxinstaller` v1.7.2 (Complete Linux Installer)
- Container: Fedora 44 via proot (`libproot.so`)
- Rootfs: `/data/user/0/com.devwithzachary.completelinuxinstaller/files/containers/container_*/rootfs-b`
  (private app data — NOT accessible from ADB shell)
- App manifest: only `MainActivity` + `PRootForegroundService` (no VNC service)

## VNC server (VERIFIED 2026-11-09)
- Binary: `Xtightvnc` (installed inside the container via `dnf install tigervnc-server`)
- Typical display: `:51` → port 5951 (user started on display 51, not the default :2)
- Protocol: RFB 003.008, security types [2 (VNC auth), 16 (TLS)]
- Password: set via `vncpasswd` inside the container
- Reachable: `192.168.1.23:5951` (OPEN, RFB handshake successful)
- Port 5902 (display :2) is NOT active — user started on :51

## Tools
- `/root/test_endpoint.sh <host>:<port>` — TCP reachability probe with service hints
- `/root/vnc_container.sh {status|guide|start|test}` — VNC container management

## To start VNC on display :2 (port 5902)
Inside the container terminal:
```bash
vncserver -kill :51   # kill existing
vncserver :2 -geometry 1280x720 -depth 24
```

## Constraints (why automation is limited)
- Rootfs in app-private data dir → `run-as` fails (not debuggable)
- Shizuku (uid 2000) cannot read app-private data
- App has no exported service for VNC or command injection
- No VNC binary on the Android host — must run inside the container
- Proot shares host network namespace → container ports visible on phone IP

## Termux alternative
Termux SSH on port 2022 (key-based auth). Once in Termux:
```bash
proot -r /data/data/com.devwithzachary.completelinuxinstaller/files/containers/container_*/rootfs-b /bin/bash
```
" path="/root/dev-lab-memory/wiki/VNC-CONTAINER.md