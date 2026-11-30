# What proot's uid 0 can and cannot do (measured 2026-11-30)

**Kind:** device + local probe, read-only. No state changed beyond scratch files in `/tmp/opencode`.
**Status:** every row VERIFIED here unless tagged otherwise.
**Why:** the question "can I change my IP and ports because it's proot — can that grant write?" mixes three separate axes. Proot is a *narrator*, not a granter.

## 1. The identity, measured two ways in one process

```
os.getuid()                    -> 0            # what proot claims
/proc/self/status  Uid:        -> 10386 ×4     # what the kernel records
/proc/self/status  CapEff      -> 0000000000000000
/proc/self/status  CapPrm      -> 0000000000000000
```

Same process, two different answers about who it is. `10386` is `com.termux`,
independently confirmed from the device side by `pm list packages -U`. **Zero
effective capabilities.** So the "root" is a string returned to the caller; the
kernel still sees an ordinary app.

## 2. It fakes exactly the checks it cannot pass

The demonstration: a file with **mode 000** is still readable.

```
chmod 000 -> mode reads back 0o0
read the same file, same process   -> 'secret'      # should be EACCES
read the same file, NEW process    -> 'secret'      # still should be EACCES
```

A real uid 10386 would get `PermissionError`. Proot's fake-id0 believes it is root,
root bypasses mode bits, so it answers in userspace before the kernel ever refuses.
**The permission model you observe inside the proot is not the kernel's permission
model.** This is the mechanism behind CREDENTIALS.md's note that `chmod 600` is not
a defence here — and it is worse than a denial, because it manufactures confidence.

The converse is what makes it confusing: when the real uid *is* allowed, the
operation is genuine, not faked.

```
chmod 600 on a file I own  -> new process sees 0o600, ls -l shows -rw-------   REAL
bind 127.0.0.1:80          -> port 80 really appears in the DEVICE's LISTEN set  REAL
```

## 3. Ports: genuinely yours, and genuinely meaningless for authority

- Binding **a privileged port (<1024) works** on this device. `ip_unprivileged_port_start`
  read from an `adb shell` says `1024`, but the app network namespace permits it — the
  device kernel showed `80` in `LISTEN` while the proot held the socket, so the bind was
  real, not faked. **Correction to my own first reading:** I called that a fake because of
  the sysctl mismatch; the device-side check refuted me.
- Changing a port is free and grants **nothing**. A port is an L4 door number. It changes
  *who can reach you*, never *what you may do*.

## 4. IP addresses: not yours to assign

```
ip -4 -o addr -> lo 127.0.0.1/8 ; wlan0 192.168.1.61/24
CapEff        -> 0          # no CAP_NET_ADMIN
```

You may **choose among addresses that already exist** (bind `127.0.0.1` vs `0.0.0.0` vs
`192.168.1.61`). You may not create or reassign one: that needs `CAP_NET_ADMIN`, which
uid 10386 does not have and proot cannot manufacture — proot fakes *answers*, not
*capabilities*. Note also that reachability can still be refused downstream: port 61148
listens on `0.0.0.0` yet only answers on loopback (LISTENER-SURFACE §4). **Address
nominates, the gate decides.**

## 5. Write access is a different axis entirely

```
write  = uid  +  SELinux context  +  mount flags  +  inode mode
socket = netns  +  address  +  port
```

Nothing in the second row appears in the first. Changing ports or binding a different
address cannot move a single byte into a file, because no write path consults the
network layer. This is the same lesson as every other entry in this series: **the name
(line 4) and the authority (line 5) are separate systems that merely cooperate.**

## 6. Where a proot denial actually comes from — corrected

The recorded claim was "the proot cannot open `/dev/bus/usb` — Permission denied even
as uid 0". Measured here: **`/dev/bus` and `/dev/bus/usb` do not exist in the proot at
all** (`ENOENT`, `ls` cannot access them), while `/dev` holds 405 entries. So the wall
is **mount absence**, not a permission refusal. Both block, but they are different
findings: one says "you may not", the other says "it was never presented to you".

## 7. Reproduce

```bash
trap '' 36
/root/bin/python3 -c "import os;print(os.getuid())"        # 0
grep ^Uid /proc/self/status                                # 10386 ×4
/root/bin/python3 -c "import os;p='/tmp/x';open(p,'w').write('s');os.chmod(p,0);print(repr(open(p).read()))"
# -> 's'   : a 000 file, readable
ip -4 -o addr                                              # only lo + wlan0
```
