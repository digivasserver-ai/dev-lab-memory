# Thor browser (lp2p) — site content, saved 2026-10-03

Source: https://gitlab.com/lp2p (group) / Thor README. APK on disk:
`Resources for Dev/foss-release.apk` → `com.valhalla.thor`.
F-Droid: `threads.thor`. Author: Remmer Wilts.

## README

The Thor app is a simple web browser with the focus on speed and usability.
It supports the download of Torrents via the **magnet** protocol.

An Ad-blocker is integrated which based on https://pgl.yoyo.org/adservers

Javascript is disabled, which makes the browser not suitable for a lot of pages.

## General

Open source, free of charge, transparent, free of advertising, respect of
personal data, and legally impeccable.

## Settings (WebKit API)

```
settings.javaScriptEnabled = false
settings.javaScriptCanOpenWindowsAutomatically = false
settings.safeBrowsingEnabled = true
settings.allowContentAccess = true
settings.loadsImagesAutomatically = true
settings.blockNetworkLoads = false
settings.blockNetworkImage = false
settings.cacheMode = WebSettings.LOAD_DEFAULT
settings.setSupportZoom(true)
settings.builtInZoomControls = true
settings.displayZoomControls = false
settings.layoutAlgorithm = WebSettings.LayoutAlgorithm.NORMAL
settings.mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
settings.useWideViewPort = true
settings.loadWithOverviewMode = true
settings.mediaPlaybackRequiresUserGesture = true
settings.setSupportMultipleWindows(false)
settings.setGeolocationEnabled(false)
```

### Cookies

Accepts cookies, but no third party cookies.

```
CookieManager.getInstance().setAcceptCookie(true)
CookieManager.getInstance().setAcceptThirdPartyCookies(webView, false);
```

## Links

- Privacy Policy: https://gitlab.com/lp2p/thor/-/blob/master/POLICY.md
- Apache License: https://gitlab.com/lp2p/thor/-/blob/master/LICENSE

## Adblock data (saved 2026-10-03)
- Full Peter Lowe list fetched from origin: `/root/devspace/data/adservers-hosts.txt`
  (3646 lines, 3551 `127.0.0.1` entries — matches the 2026-09-30 published header).
- Use: hosts-format blocklist. Usable for device-wide adblocking (root hosts file
  or DNS-level), and as the reference behind Thor's built-in blocker.

## Version archaeology (on disk 2026-10-03)
- `threads.thor_189.apk` → `threads.thor` v1.8.9; `threads.thor_200.apk` → v2.0.0.
  (F-Droid ID matches: `threads.thor`.)
- aShellYou fdroid release also downloaded (v7.4.0, alongside the github one).

## Blocklist archaeology (Download, vintage Windows era)
- `blockdns/` (2003): BLOCKDNS.exe + readme — Mark Lee (wizbang.org.uk) hosts-file
  blocker, points entries at 127.0.0.1. Provenance file thethinnet.txt: downloaded
  from thethin.net with author permission.
- `nsblock.zip` (2003): nsblock.bat + h2d.vbs (hosts-to-DNS helpers).
- `winbind.zip` (1996): WINBIND.EXE + BWCC32.DLL — oldest artifact in the folder.
- `bind_config.pl` (saved at /root/devspace/data/): BIND zone generator off the
  same pgl.yoyo.org feed. Same idea, three eras: hosts file (1996-2003) -> BIND
  zones (2005) -> Thor's built-in list (today).
- `getadhosts.bat` (Ethan Conner, 2004): DOS downloader for the same feed
  (`serverlist.php?hostformat=hosts`, w3c.exe + unix2dos), appends localhost,
  swaps into `hosts`. Same lineage, fourth artifact.
- pgl's own ops scripts (saved under /root/devspace/data/): `ad_zones_add.sh`
  (append null zones to named.conf), `ad_zones_extract.pl` (named.conf ->
  list.txt -> scp to yoyo.org), `ad_zones_deadcheck.sh` (hosts that no longer
  resolve), `ad_zones_leakcheck.sh` (hosts NOT resolving to 127.0.0.1 = leaks).
- Squid variants (`ad_squid.sh` dstdom-regex, `ad_squid_nohtml.sh` plain):
  fetch -> extras -> sort/dedupe -> reload squid (Patterson, butchered by pgl).
- Hosts-to-BIND converter (pgl.yoyo.org form): paste/upload hosts file (5MB max),
  emits a BIND zone file (lowercased, domain-stripped A records) + null zone file
  for adblocking at DNS scale instead of distributing hosts files. SOA/NS/MX/
  refresh/retry/expire/TTL fields configurable.
- Converter drill detail: textarea preferred over upload; lines parsed as
  `<ip> <host> [host...]`, unknowns ignored, exact dupes removed (subdomains
  kept — ObiWan's VB script alternative prunes those); output names the bogus
  data file (null.zone.file, downloadable example).
