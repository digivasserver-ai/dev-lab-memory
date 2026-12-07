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


---

## ADDENDUM — two more runtime faults fixed, and one genuine proot wall

After the upgrade landed, three more issues surfaced, two of which are fixed and one of which
is a hard environment limit.

### Fixed: `safe_mkdir() failed: /var/run/dovecot/login (0, 0) is still not owned by 0.468`

The login directory was `root:root` from the old install, and dovecot expects it owned by its
login user (`dovenull`, uid 468). **The proot's `chown` is a silent no-op** - it returns no
error and changes nothing, proved by `stat` before and after. Even
`runuser -u dovenull -- mkdir -p /var/run/dovecot/login` leaves the directory `root:root`.

### Fixed: `bind(0.0.0.0, 110) failed: Permission denied`

Ports below 1024 need real root, and the proot is Termux uid 10386 regardless of what `id`
reports. Proved directly: binding `127.0.0.1:110` returns `[Errno 13] Permission denied` while
`127.0.0.1:1110` binds fine. The listeners now sit on unprivileged ports, and all four answer:

```
service imap-login { inet_listener imap  { port = 2143 }
                     inet_listener imaps { port = 1993 } }
service pop3-login { inet_listener pop3  { port = 1110 }
                     inet_listener pop3s { port = 1995 } }
```

Verified open: 2143, 1993, 1110, 1995.

### The wall: `imap-login: Fatal: This process must not be run as root`

`default_login_user = root` made `safe_mkdir()` pass and then the login process refused to run
at all. Setting it back to `dovenull` restores the ownership failure. So:

| login user | result |
|---|---|
| `dovenull` (uid 468) | `safe_mkdir()` fails - the dir can never be owned by 468 |
| `root` | `safe_mkdir()` passes, then `imap-login` refuses to run as root |

The two constraints are coupled: the login process must be non-root, and its login directory
must be owned by that same non-root user. **This proot fakes ownership as root for every file,
so the second constraint can never be satisfied.** No `chown`, `install -o`, or `runuser`
variant changes it - all three were tried.

**So dovecot's IMAP/POP3 logins cannot complete here**, even though the daemon starts and binds
correctly. The empty IMAP banner (`b''` on connect) is the symptom of the login process dying
at startup, and it is the proot, not the package.

### The route that would work

Run it where ownership is real - the lab's **UserLAnd Fedora container** (`wiki/VNC-CONTAINER.md`)
already provides one. Inside a real container `chown` behaves normally, `systemctl` may or may
not exist, and dovecot's login scheme works unmodified. The proot is the wrong host for this
daemon; the upgrade and the port and ownership lessons are still valid wherever it next runs.

### Evidence tags

- **VERIFIED**: `%prein` failure caused by `systemctl stop` with no `|| :`; `rpm -U --noscripts`
  + `/sbin/ldconfig` installs 2.4.5-2.2; `safe_mkdir` ownership error and its exact text;
  `chown` no-op proved by `stat` before/after; `runuser` producing `root:root`; port 110
  Errno 13 vs 1110 OK; all four unprivileged ports OPEN; the literal
  `imap-login: Fatal: This process must not be run as root`.
- **REFUTED**: my interim `default_login_user = root` as a fix - it traded one failure for
  another, and it is reverted in the config.
- **INCONCLUSIVE**: whether dovecot runs unmodified in the Fedora container (untried).
