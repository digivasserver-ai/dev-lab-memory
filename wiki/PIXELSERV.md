# Pixelserv (saved 2026-10-03)

Source: maniac.nl (Mark Janssen, maniac@maniac.nl). Original: Piet Wintjens (SF.net).
License: new BSD (no advertising clause).

## What
Super-minimal webserver whose only job is serving a 1x1 transparent gif.
Pair with netfilter/iptables redirects and ad/tracker requests sinkhole into it.

## Usage
- Daemon v1.0: set Port, run in background (for frequent hits).
- Inetd v1.1: `/etc/services` → `pixelserv 65000/tcp`, `/etc/inetd.conf` →
  `pixelserv stream tcp nowait nobody /path/to/pixelserv.pl pixelserv.pl`.
- Downloads: pixelserv-inetd.pl (1.1), pixelserv.pl (1.0).

## Lab relevance
- Goes with `/root/devspace/data/adservers-hosts.txt` (3551 hosts): hosts file
  sends ad domains to loopback; pixelserv answers them with 1px instead of
  timeouts — faster page loads than blackholing.
- Proot port: rewrite as 30-line Python on :65000 if ever needed on-device.
