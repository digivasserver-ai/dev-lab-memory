# Package inventory — from pasted dumpsys

> **Revision 2 exists (2026-10-09): `ANDROID-INSTALLED-APPS.md` + `android/INSTALLED-APPS-20261009/`.**
> This page is revision 1 and its `dumpsys` source **overcounts**: dumpsys keeps stanzas for
> uninstalled apps that still hold data, so "246 with `/data/app` codePath" ≠ installed.
> Live `pm list packages -3` on 2026-10-09 = **185** (this page's own live figure, 162, is
> dated 2026-10-03). The "default HOME" line below is also stale — the launcher is now
> `com.microsoft.launcher/.Launcher`. Counts, groups and the refresh command live in
> revision 2; this page is kept as the historical paste record.

Source: full `dumpsys package` output pasted by the user in the prior session
("Integrating Termux additions and F-Droid APKs", 2026-10-03) — 415KB, 7692 lines,
641 `Package [...]` stanzas, 246 with `/data/app` codePath (third-party incl. stubs).

## Data-quality notes

- `dumpsys` keeps stanzas for uninstalled apps that still hold data, so 246 overcounts
  what is installed. Live `adb shell pm list packages -3` (2026-10-03) = **162**.
- `com.defang.launcher` and `io.github.swiftstagrime.termuxrunner` are **absent** from
  the paste but **verified installed live** — they were installed after the paste was taken.
- Default HOME (live): `com.katoaapps.openminilaunch/.ui.launcher.MainActivity` (v1.5.5 in paste).

## Automation-relevant apps

| package | version in paste | live status | role |
|---|---|---|---|
| `adb.captain` | 1.4 | in paste | ADBCaptain? verify live |
| `app.devswitch` | 1.0.1 | in paste | device switch tool? verify live |
| `alsultan.shell` | 22.88.2607091708 | in paste, v22.88 | handles .sh/.apk VIEW+SEND intents (live dumpsys) |
| `com.asdoi.quicktiles` | 1.8 | in paste | quick-settings tiles |
| `com.autopi` | 0.19.0-beta | in paste, v0.19.0-beta | AutoPie automation APK (also in /sdcard/Download) |
| `com.defang.launcher` | — | NOT in paste | VERIFIED live v0.1.20: HOME launcher + accessibility + notification listener |
| `com.foxdebug.acode` | 1.13.2 | in paste | code editor |
| `com.gazlaws.codeboard` | 6.0.3 | in paste | keyboard, useful for `input text` alternative |
| `com.katoaapps.openminilaunch` | 1.5.5 | in paste, v1.5.5 | VERIFIED live: current default HOME launcher |
| `com.oasisfeng.greenify` | 5.1.1 | in paste | background killer — exclude automation targets |
| `com.termux` | 0.118.3 | in paste, v0.118.3 | terminal + proot host |
| `com.termux.api` | 0.53.0 | in paste | Termux:API |
| `com.termux.boot` | 0.8.1 | in paste | boot scripts |
| `com.termux.gui` | 0.1.6 | in paste | Termux:GUI plugin |
| `com.termux.tasker` | 0.9.0 | in paste | Tasker event bridge |
| `dev.victorialauncher` | 0.73.2 | in paste | alt launcher |
| `app.murinelauncher` | 1.2.5 | in paste | alt launcher |
| `io.github.swiftstagrime.termuxrunner` | — | NOT in paste | VERIFIED live: event/widget/QS-triggered Termux runner |
| `moe.shizuku.privileged.api` | 13.6.0.r1086.2650830c | in paste, v13.6.0 | Shizuku — running via shizuku_up.sh |
| `net.gsantner.markor` | 2.16.1 | in paste | markdown editor/viewer |
| `com.arslan.shizuwall` | 4.6.4 | check | ShizuWall firewall (seen live uid 10474) |

## Full third-party list (from paste)

- `adb.captain` — 1.4
- `ag.jup.jupiter.android` — 3.19.0+272
- `alsultan.networker` — 17.55.2508280202
- `alsultan.shell` — 22.88.2607091708
- `android.autoinstalls.config.samsung` — 1007
- `app.devswitch` — 1.0.1
- `app.murinelauncher` — 1.2.5
- `authenticator.app.otp.mfa.password.manager.private.browser` — 1.0.73
- `cn.rbc.termuc` — 0.2.4
- `com.Slack` — 26.09.40.0
- `com.amrdeveloper.turtle` — 2.0.12
- `com.android.chrome` — 154.0.8037.57
- `com.android.vending` — 53.3.21-34
- `com.arslan.shizuwall` — 4.6.4
- `com.asdoi.quicktiles` — 1.8
- `com.autopi` — 0.19.0-beta
- `com.azure.authenticator` — 6.2609.6214
- `com.binance.dev` — 3.20.6
- `com.catchingnow.icebox` — 3.30.13
- `com.coingecko.coingeckoapp` — 3.57.0
- `com.discord` — 346.13
- `com.dking.crocapp` — 6.1.0
- `com.doubleangels.nextdnsmanagement` — 5.5.25
- `com.dropbox.android` — 492.2.2
- `com.dubox.drive` — 4.26.5
- `com.espruino.gadgetbridge.banglejs` — 0.94.0-banglejs
- `com.facebook.appmanager` — 137.0.26
- `com.facebook.katana` — 580.0.0.51.74
- `com.facebook.services` — 184.0.36
- `com.facebook.system` — 137.0.26
- `com.flash.flashtrader` — 4.1.110-flash-android-google
- `com.flashbyte` — 2.1.1
- `com.foxdebug.acode` — 1.13.2
- `com.gazlaws.codeboard` — 6.0.3
- `com.giantturtle.dextop` — 2.67
- `com.giantturtle.dextop.lite` — 2.73
- `com.giantturtle.quickfreeze` — 1.10
- `com.github.android` — 1.278.0
- `com.google.android.aicore` — 0.release.samsungslsi.prod_aicore_20260820.00_RC08.974405357
- `com.google.android.apps.accessibility.voiceaccess` — 17.0.896515536
- `com.google.android.apps.authenticator2` — 7.2
- `com.google.android.apps.bard` — 1.0.971139365
- `com.google.android.apps.carrier.carrierwifi` — 1.7.0.929007131
- `com.google.android.apps.cloudconsole` — 26.09.111500
- `com.google.android.apps.docs` — 2.26.377.5.all.alldpi
- `com.google.android.apps.docs.editors.docs` — 1.26.381.05.90
- `com.google.android.apps.maps` — 26.38.01.980791571
- `com.google.android.apps.messaging` — messages.android_20260910_03_RC02.phone_samsung_dynamic
- `com.google.android.apps.nbu.files` — 1.12582.983680946.3-release
- `com.google.android.apps.photos` — 7.93.0.982110057
- `com.google.android.apps.restore` — 1.0.979797872
- `com.google.android.apps.tachyon` — 377.0.981860830.duo.android_20260914.01_p1.s
- `com.google.android.apps.walletnfcrel` — 26.37.981219770
- `com.google.android.apps.youtube.kids` — 11.36.541
- `com.google.android.apps.youtube.music` — 9.38.51
- `com.google.android.as` — B.29.playstore.oemfull.988117775
- `com.google.android.as.oss` — 1.0.release.973961072
- `com.google.android.calendar` — 2026.36.0-980779909-release
- `com.google.android.captiveportallogin` — 17
- `com.google.android.contactkeys` — 1.443.978654235
- `com.google.android.documentsui` — 17
- `com.google.android.euicc` — D.2.1.975645525-gms
- `com.google.android.gm` — 2026.09.07.986350278.Release
- `com.google.android.gms` — 26.36.33
- `com.google.android.googlequicksearchbox` — 17.60.15.ve.arm64
- `com.google.android.inputmethod.latin` — 18.2.6.969776716-release-arm64-v8a
- `com.google.android.modulemetadata` — 2026-08-01S+
- `com.google.android.networkstack` — 17
- `com.google.android.partnersetup` — 100.966231907
- `com.google.android.projection.gearhead` — 17.6.663454-release
- `com.google.android.safetycore` — 1.0.973626449
- `com.google.android.tts` — googletts.google-speech-apk_20260817.01_p0.966249458
- `com.google.android.verifier` — 1.0.983304623
- `com.google.android.videos` — 4.39.4903.975565386.7-release
- `com.google.android.webview` — 153.0.8010.36
- `com.google.android.youtube` — 21.38.130
- `com.google.ar.core` — 1.56.262080393
- `com.google.audio.hearing.visualization.accessibility.scribe` — 9.0.965827460
- `com.google.mainline.adservices` — 2026-08-01T+
- `com.google.mainline.telemetry` — 2026-08-01S+
- `com.idunnololz.summit.fdroid` — 1.86.1-fdroid
- `com.jarves.mh` — 1.0.2
- `com.jiaqifeng.hacki` — 3.8.1
- `com.katoaapps.openminilaunch` — 1.5.5
- `com.lenovo.anyshare.gps` — 6.27.49_ww
- `com.limelight` — 12.1
- `com.linkedin.android` — 4.1.1252.1
- `com.machiav3lli.fdroid` — 1.3.0
- `com.microsoft.appmanager` — 1.26082.130.0
- `com.microsoft.emmx` — 153.0.4234.49
- `com.microsoft.launcher` — 6.260402.0.1178950
- `com.microsoft.office.officehubrow` — 16.0.20513.20022
- `com.microsoft.office.outlook` — 5.2637.2
- `com.microsoft.office.word` — 16.0.20513.20014
- `com.microsoft.rdc.androidx` — 11.0.26071.13915
- `com.microsoft.skydrive` — 7.63
- `com.networkapps.casttv.screenmirroring` — 1.1.0
- `com.norsehorse.scrubpony` — 1.3.2
- `com.oasisfeng.greenify` — 5.1.1
- `com.opera.minipay` — 2026.38.1252029
- `com.osp.app.signin` — 15.7.01.1
- `com.panruyiapp.android.phone.system.update.check.samsung` — 1.0.6
- `com.paypal.android.p2pmobile` — 10.14.0
- `com.perol.asdpl.play.pixivez.libre` — 2.3.0
- `com.reddit.frontpage` — 2026.38.0
- `com.retekey` — 0.2.0
- `com.rsupport.rs.activity.rsupport.aas2` — 1.5
- `com.samsung.SMT` — 3.5.02.16
- `com.samsung.SMT.lang_ar_ae_m00` — 3.1.26.4
- `com.samsung.SMT.lang_en_gb_l02` — 3.1.25.0
- `com.samsung.SMT.lang_fr_fr_l01` — 3.1.25.2
- `com.samsung.SMT.lang_hi_in_f00` — 3.1.27.1
- `com.samsung.accessory.budsunitemgr` — 8.5.10.1510
- `com.samsung.android.app.aodservice` — 8.9.36.23
- `com.samsung.android.app.find` — 2.0.00.20
- `com.samsung.android.app.notes` — 4.4.45.37
- `com.samsung.android.app.parentalcare` — 2.9.01.2
- `com.samsung.android.app.reminder` — 12.7.07.10
- `com.samsung.android.app.sharelive` — 13.8.53.20
- `com.samsung.android.app.spage` — 7.6.04.5
- `com.samsung.android.app.tips` — 8.5.02.1
- `com.samsung.android.app.watchmanager` — 2.2.70.26060861
- `com.samsung.android.authfw` — 5.2.10.3
- `com.samsung.android.aware.service` — 3.5.22.24
- `com.samsung.android.bixby.agent` — 4.1.20.20
- `com.samsung.android.bixby.ondevice.engb` — 3.1.08.5
- `com.samsung.android.bixby.ondevice.frfr` — 3.1.09.2
- `com.samsung.android.bixby.wakeup` — 4.1.30.18
- `com.samsung.android.calendar` — 12.7.07.3
- `com.samsung.android.carkey` — 1.5.30.2
- `com.samsung.android.dkey` — 1.5.31.1
- `com.samsung.android.easysetup` — 11.1.23.4
- `com.samsung.android.email.provider` — 6.2.15.11
- `com.samsung.android.fmm` — 7.3.22.30
- `com.samsung.android.forest` — 6.1.02.71
- `com.samsung.android.galaxy` — 1.0.10.0
- `com.samsung.android.game.gamehome` — 8.0.05.8
- `com.samsung.android.game.gametools` — 8.0.03.2
- `com.samsung.android.honeyboard` — 5.9.30.97
- `com.samsung.android.incallui` — 17.6.00.165
- `com.samsung.android.intellivoiceservice` — 1.3.10.24
- `com.samsung.android.ipsgeofence` — 4.1.19.02
- `com.samsung.android.kmxservice` — 2.0.16.55600
- `com.samsung.android.lool` — 13.8.82.1
- `com.samsung.android.mcfds` — 2.0.02.18
- `com.samsung.android.mdx` — 3.6.01.2
- `com.samsung.android.mdx.kit` — 1.5.14.1
- `com.samsung.android.mobileservice` — 13.9.02.3
- `com.samsung.android.mydevice` — 1.3.07.3844
- `com.samsung.android.nmt.apps.t2t.languagepack.enfr` — 2.2.05.2
- `com.samsung.android.offline.languagemodel` — 2.1.60.5
- `com.samsung.android.oneconnect` — 1.8.47.24
- `com.samsung.android.privateaccesstokens` — 1.1.05.0
- `com.samsung.android.rubin.app` — 3.8.01.3
- `com.samsung.android.samsungpass` — 5.2.10.10
- `com.samsung.android.samsungpassautofill` — 5.2.11.1
- `com.samsung.android.scloud` — 5.7.07.9
- `com.samsung.android.scpm` — 9.0.07.2
- `com.samsung.android.scs` — 5.5.01.6
- `com.samsung.android.sm.devicesecurity` — 9.5.06
- `com.samsung.android.smartsuggestions` — 7.2.31.0
- `com.samsung.android.spay` — 6.8.05
- `com.samsung.android.spayfw` — 16.5.41
- `com.samsung.android.stickercenter` — 2.7.03.39
- `com.samsung.android.themestore` — 6.0.14.4
- `com.samsung.android.vision.model` — 2.1.09.20
- `com.samsung.android.visionintelligence` — 3.8.52.5
- `com.samsung.android.voc` — 5.8.11.2
- `com.samsung.sree` — 3.6.01.2
- `com.sbg.mobile.phone` — 3.82.1
- `com.sdcardstoryteller` — 1.2
- `com.sec.android.app.billing` — 5.1.01.9
- `com.sec.android.app.clockpackage` — 12.5.60.27
- `com.sec.android.app.kidshome` — 12.8.01.9
- `com.sec.android.app.myfiles` — 15.4.09.5
- `com.sec.android.app.popupcalculator` — 12.5.10.28
- `com.sec.android.app.samsungapps` — 4.6.11.4
- `com.sec.android.app.sbrowser` — 30.0.0.67
- `com.sec.android.app.shealth` — 7.00.6.011
- `com.sec.android.app.voicenote` — 21.5.86.35
- `com.sec.android.easyMover` — 3.7.73.4
- `com.smmservice.authenticator` — 1.7.7
- `com.solflare.mobile` — 2.29.0
- `com.spotify.music` — 9.1.84.2231
- `com.symeonchen.wakeupscreen` — 4.3.0
- `com.tailscale.ipn` — 1.102.4-t3caf7d9e7-g1b32d3caa
- `com.terminator.app` — 2.3.3
- `com.termoneplus` — 5.7.0/X
- `com.termux` — 0.118.3
- `com.termux.api` — 0.53.0
- `com.termux.boot` — 0.8.1
- `com.termux.gui` — 0.1.6
- `com.termux.nix` — 0.118.0_v0.3.7_nix
- `com.termux.styling` — 0.32.1
- `com.termux.tasker` — 0.9.0
- `com.twitter.android` — 12.28.0-prod.01
- `com.voyagerfiles` — 1.10.0
- `com.vsmartcard.acardemulator` — 4.0
- `com.whatsapp` — 2.26.37.73
- `consumer.cbsa.smartapp` — 2.31.0
- `de.hohnepeople.keepadb` — 1.8.38
- `dev.bikram.filepipe.gh` — 3.11.3
- `dev.digivas.ember` — 0.1.0-foundation
- `dev.mage.age` — 0.1.7
- `dev.renkinProject.renkin` — 2026.09.02
- `dev.renkinProject.renkinpack` — 0.1.0
- `dev.victorialauncher` — 0.73.2
- `exa.lnx.a` — 6.77
- `io.element.android.x` — 26.09.2
- `io.github.jeffin_v.apiflow` — 1.0.4
- `io.github.luantak.fokuslauncher` — 1.9.6
- `io.github.sds100.keymapper.inputmethod.latin` — 1.4.6
- `io.metamask` — 8.12.0
- `juloo.keyboard2` — 2.1.0
- `me.river.nightbell` — 3.14.0
- `me.velc.devqs` — 1.2.1
- `me.zhanghai.android.files` — 1.7.5
- `mega.privacy.android.app` — 16.13.1(262721505)(c4f56bede4)
- `mobi.debonairspizza.iosapp` — 2.2.205
- `moe.shizuku.privileged.api` — 13.6.0.r1086.2650830c
- `neion.nlchr2` — 1.3
- `net.gsantner.markor` — 2.16.1
- `net.kazang.phoenix` — 6.9.10
- `nl.patrickkostjens.kandroid` — 0.6.0
- `nutstore.android` — 4.26.7
- `one.zagura.IonLauncher` — y25-v3
- `onevoucher.flash.com.a1voucher` — 4.10.16
- `oracle.idm.mobile.authenticator` — 9.12
- `org.chromium.webapk.a3b29f9ba23c3f7c7_v2` — 1
- `org.chromium.webapk.a4b0041693afb9e6e_v2` — 1
- `org.chromium.webapk.add8c1a91f3474316_v2` — 2
- `org.droidtr.keyboard` — 7.7.3
- `org.elnix.dragonlauncher` — 4.3.0
- `org.fdroid.fdroid` — 1.23.2
- `org.kde.kdeconnect_tp` — 1.35.17
- `org.mozilla.firefox` — 156.0.1
- `org.mupen64plusae.v3.alpha` — 3.0.246
- `org.rubenpgrady.dpcopycat` — 2.1
- `org.torproject.android` — 17.9.5-RC-4-tor-0.4.9.11
- `org.toshi` — 30.13.0
- `org.virtualkeyboard.tecladovirtual` — 1.0
- `org.xphnx.ameixamonochrome` — 4.11.1
- `sushi.hardcore.droidfs` — 2.3.2
- `threads.server` — 4.0.0
- `za.co.gotyme` — 1.15.0
- `zip.arcanum` — 1.6

