# Blogzilla "Ad Blocking" (Google cache 2004-08-04, post 2002-04-10, saved 2026-10-03)

Origin: deftone.com/blogzilla ad_blocking.html via Google cache. Mozilla-era
client-side adblocking: popup prefs, "Block Images from this Server",
cookperm.txt conversions of hosts lists, BannerBlind (size-based),
userContent.css flash hiding, Privoxy+eDexter, PAC-file proxy routing.

Key lineage points:
- Hosts-file blocking caused "server not found" alert boxes in Mozilla (later
  fixed; mapping to 0.0.0.0 instead of 127.0.0.1 also avoided it).
- cookperm.txt: Mozilla's per-server image-permission file; users converted
  hosts lists into it (same feed family as pgl.yoyo.org).
- eDexter: trivial local web server filling blocked-image blanks — the
  Pixelserv idea before Pixelserv.
- Privoxy (ex-Junkbuster): rewriting proxy + hosts file = near-zero ads.
- PAC (proxy auto-config) JavaScript routing of ad URLs to a transparent-gif
  proxy — declarative blocking, ancestor of today's filter lists.

Full text: /root/devspace/data/blogzilla-adblocking-2004.txt
