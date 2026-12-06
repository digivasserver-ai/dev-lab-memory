# USB role is not a battery app, and sys.usb.config is not writable at uid 2000 (2026-12-06)

Owner ask, in passing: *"when i plug the phone it charges via my phone it thinks my phone is a
charger. can we reverse engineer battery app to send package."* The premise is misdirected,
so this records what actually governs it and what the wall is.

## What the "it's a charger" behaviour really is

It is the **USB port role**, not anything a battery app decides. At the moment of the reads:

```
current_functions    = RNDIS
persist.sys.usb.config= sec_charging,adb
sys.usb.config       = rndis,adb
kernel_state         = DISCONNECTED
host_connected       = true
sys.usb.configured   = none
```

`host_connected=true` is the whole story: the phone is acting as the **USB host**, so a device
plugged into it draws power from it and sees the phone as the host/charger. That is OTG, and
it is a role switch, not a charging policy. No battery app is involved and nothing about it
is reverse-engineerable in the useful sense - the decision is the dual-role port's, and the
gadget functions are a property.

## The knob, and it is locked

`sys.usb.config` is what selects the functions the phone presents:

```
$ cat /system/etc/selinux/plat_property_contexts | grep usb
sys.usb.config      u:object_r:usb_control_prop:s0   exact string
sys.usb.configfs    u:object_r:usb_control_prop:s0   exact int
$ getenforce
Enforcing
```

`usb_control_prop` is not writable by the `shell` domain. **Proved, not assumed** - a no-op
write back to the value the property already holds:

```
$ setprop sys.usb.config rndis,adb
Failed to set property 'sys.usb.config' to 'rndis,adb'.   rc=1
$ getprop sys.usb.config        -> rndis,adb     (unchanged)
```

The refusal is a no-op test: nothing could change because the value written was the current
one, and both transports were verified alive immediately after (`192.168.1.68:5555` and
`emulator-5554`, and a follow-up `echo ok` returned). So the failure is the write permission,
not a side effect.

## So what "sends a package" to a plugged device

Two directions, and only one is open here:

**Gadget mode (phone presents itself so another host pulls from it)** - requires writing
`sys.usb.config`, i.e. root or the Settings tap. Blocked at uid 2000. This is also the
direction that would **drop the ADB transport the tether just restored**, so it is not a
change to make casually.

**Host mode (phone as the host, plugged device as a peripheral)** - already the phone's
current role, and it is how the lab has worked all day: the D-Link camera and the Realtek
Ethernet board were both found this way, as `eth0` at `10.19.19.x`. If a plugged device
presents a function Android can host - a network gadget (RNDIS/ether), MTP, or ADB in
peripheral mode - the phone talks to it and data moves in both directions. No root needed.

So for sending anything to a plugged device, keep the phone the host and give the device a
hostable function; do not try to re-rope the gadget.

## Evidence tags

- **VERIFIED** (2026-12-06, live): `current_functions=RNDIS`,
  `persist.sys.usb.config=sec_charging,adb`, `sys.usb.config=rndis,adb`,
  `kernel_state=DISCONNECTED`, `host_connected=true`, `sys.usb.configured=none`;
  the SELinux contexts from `/system/etc/selinux/plat_property_contexts`;
  `getenforce` -> `Enforcing`; the no-op `setprop` refusal with rc=1 and the property value
  unchanged; both transports still `device` and a shell round-trip OK afterwards.
- **REFUTED**: that a battery app decides the USB role.
- **BLOCKED**: changing the gadget functions from this layer (uid 2000, SELinux Enforcing,
  `usb_control_prop`).
- **NOT VERIFIED**: whether the Settings tap path works (untouched - it is a state change and
  it would drop the restored ADB transport, so it was not tried).
