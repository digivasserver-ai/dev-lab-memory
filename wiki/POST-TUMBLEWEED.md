# POST-TUMBLEWEED data wiki

Consolidated 2026-09-30. Source: /sdcard/Download (23 files).
Folder: `/sdcard/Download/POST-TUMBLEWEED/` (4.7G)
Single file: `/sdcard/Download/POST-TUMBLEWEED.tar` (4.7G)

## Install media
| file | size | date | use |
|---|---|---|---|
| Tumbleweed-OEM.x86_64-KDE.iso | 3.2G | 2026-09-30 | OEM KDE x86_64 install |
| openSUSE-Tumbleweed-NET-aarch64-Snapshot20260924-Media.iso | 437M | 2026-09-29 | NET installer aarch64 (this terminal arch) |
| openSUSE-Tumbleweed-NET-x86_64-Snapshot20260924-Media.iso | 400M | 2026-09-29 | NET installer x86_64 |
| openSUSE-Tumbleweed-Minimal-VM.aarch64-MS-HyperV.vhdx.xz | 183M | 2026-09-29 | Minimal VM HyperV aarch64 |

## Container / VM build artifacts (2026-09-29 image build)
| file | size | notes |
|---|---|---|
| disk.qcow2 | 364M | VM disk |
| rootfs.squashfs | 43M | squashfs root |
| rootfs.tar.xz | 39M | rootfs archive |
| delta-20260926_04_28.vcdiff | 1019K | binary delta |
| image.yaml | 11K | image definition |
| incus.tar.xz | 960B | incus metadata |
| meta.tar.xz | 944B | metadata |
| SHA256SUMS.asc / .bin | <1K | checksums |
| build.log | 57K | build log |
| *.asc | 833B each | detached signatures |

## Verification
- `*.asc` are GPG signatures for each artifact; verify with openSUSE keys before use.
- SHA256SUMS against .bin where available.

## Notes
- aarch64 media matches this terminal (aarch64 Tumbleweed proot). x86_64 ISOs are for other hosts.
- Single-file tar duplicates folder (4.7G x2 = 9.4G). Delete folder or tar to reclaim.

## Study (2026-09-30)
- Source: official openSUSE `image-opensuse` Jenkins #5321, built 2026-09-27 on native arm64 (`shf-buildd08`), serial 20260927_04:27, arch aarch64, variant default, types container+VM.
- Recipe: distrobuilder `opensuse.yaml` — Tumbleweed, zypper base (apparmor, dbus, iproute2, sudo, tar, which...), GRUB EFI (arm64/x86_64 shims), cloud-init, KDE Plasma desktop variant (sddm autologin user `opensuse`, NOPASSWD sudo).
- Integrity: SHA256SUMS covers 9 artifacts (rootfs, disk.qcow2, meta, incus, image.yaml, build.log, vcdiff). Note build.log shows `gpg: no valid OpenPGP data found` during base download — verify signatures manually before trusting images.
- This terminal matches: aarch64 Tumbleweed proot — use aarch64 NET ISO / rootfs, not x86_64 media.

## Extract study (2026-09-30, /tmp/study)
- rootfs.tar.xz extracts to full Linux tree (bin/boot/dev/etc/home/lib...). Container-ready aarch64 rootfs.
- incus metadata: `openSUSE-tumbleweed-aarch64-default-20260927_04:27`, arch aarch64, creation 1790483682, expiry +30d. Templates for hostname/hosts on create/copy.
- meta: LXC `common.conf`, arch aarch64, create-message confirms container identity.
- disk.qcow2 (364M VM disk) and ISOs not extracted (need qemu/loop, skipped in proot).
