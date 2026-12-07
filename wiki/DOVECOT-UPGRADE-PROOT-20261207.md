# Dovecot 2.4.5-2.2 upgrade fixed: two separate faults, one systemd, one rpm verb (2026-12-07)

Owner pasted a zypper failure: `%prein(dovecot24-2.4.5-2.2.aarch64) scriptlet failed, exit
status 1`, and answered `i` to skip the erase. `dovecot24-2.4.5-2.1` was installed and working;
only the upgrade would not land.

## Fault 1 - the preinstall calls systemctl, and there is no systemd here

Read from the downloaded rpm:

```sh
preinstall scriptlet (using /bin/sh):
  if [ "$1" -ge "1" ]; then
    rm -f /var/run/dovecot/dovecot-restart-after-rpm-install
      if [ -x /bin/systemctl -a -e /usr/lib/systemd/system/dovecot.service ] ; then
        /bin/systemctl is-active dovecot.service >/dev/null 2>&1 && touch ... ||:
        /bin/systemctl stop      dovecot.service >/dev/null 2>&1
      fi
  fi
```

The `stop` line has **no `|| :` fallback**. The guard only tests that `/bin/systemctl` and the
unit file exist - and both exist here - so it runs, and:

```
$ /bin/systemctl stop dovecot.service
System has not been booted with systemd as init system (PID 1). Can't operate.
Failed to connect to system scope bus via local transport: Host is down
```

That is the whole cause of the `%prein ... exit status 1`. The scriptlet's job is to stop the
old daemon before upgrading; there is no systemd to stop, so the call cannot succeed, and the
non-zero return kills the transaction.

## Fault 2 - I used `rpm -i` where the conflict demands `rpm -U`

`rpm -i --noscripts --force` then failed on a different thing:

```
error: Failed dependencies:
  dovecot-implementation conflicts with dovecot24-2.4.5-2.2.aarch64
  dovecot-implementation conflicts with (installed) dovecot24-2.4.5-2.1.aarch64
```

`dovecot-implementation` is the virtual capability the installed 2.1 provides and the new 2.2
also provides. Installing *alongside* is exactly what that conflict exists to prevent. The
correct verb is **upgrade**, not install.

## The working sequence

```
rpm -U --noscripts /var/cache/zypp/packages/repo-oss/aarch64/dovecot24-2.4.5-2.2.aarch64.rpm
/sbin/ldconfig
```

Verified after:

```
rpm -q dovecot24      -> dovecot24-2.4.5-2.2.aarch64
/sbin/dovecot --version -> 2.4.5 (0cbb641e3e)
ls -l /sbin/dovecot     -> 133 392 bytes
dovecot -F              -> starts
dovecot -n              -> config check runs
```

Skipping the scriptlets is safe **here** because every skipped step was about stopping or
starting a systemd service, and there is no systemd to stop or start. It is not a general
licence to use `--noscripts` everywhere; on a host with a real init system the preinstall is
there to avoid upgrading a live daemon, and skipping it would be a genuine risk.

## The durable rule

When a package scriptlet fails in this proot, **read the scriptlet before touching the
package**. The failure is almost always one of a handful of environment assumptions - here,
`systemctl` with no `|| :` - and the fix is to skip the step that cannot apply, not to force
the install. And when the blocker turns out to be a `conflicts with` on a virtual capability,
the answer is `rpm -U`, because that is what the conflict exists to stop you doing by accident.
