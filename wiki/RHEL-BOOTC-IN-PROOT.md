# RHEL / bootc / UBI containers in this proot — wall (2026-11-29)

**Question (owner, 2026-11-29):** pasted the Red Hat RHEL 10 image-mode doc
("Use the command-line assistant component functions in image mode for RHEL")
and asked to "download a version of redhat os to see how it runs in proot",
then gave explicit go to try.

## What the doc actually is (RECORDED)
A **build recipe**, not a downloadable OS ISO: `Containerfile` FROM
`registry.redhat.io/rhel10/rhel-bootc:latest`, `dnf install -y command-line-assistant`,
`bootc container lint`, `podman build`, `bootc-image-builder` → QCOW2 → boot in
KVM. The `c "..."` command-line assistant ("Asking RHEL Lightspeed") is an
in-image helper. The registry image needs a **Red Hat subscription**; no Red Hat
credentials are recorded in this lab and none were searched for.

## Verdict: cannot run here (VERIFIED, read-only probes + bounded pull attempt)

### Proot state (VERIFIED 2026-11-29)
- OS = openSUSE Tumbleweed, arch `aarch64`, kernel from Android host.
- PRESENT: `podman` 6.2.0, `docker` CLI, `curl`, `wget`, `tar`, `xz`, `zstd`.
- ABSENT: `qemu-system-aarch64`, `qemu-system-x86_64`, `bootc`, `rpm-ostree`.
- 59 GB free. `/proc/self/uid_map` **does not exist** in this proot.

### Attempts (all VERIFIED, rc captured)
| attempt | result |
|---|---|
| `podman version` / `podman info` | warning `Using rootless single mapping into the namespace...`; `Error: cannot re-exec process to join the existing user namespace` — **rc=125** |
| `podman pull --platform linux/arm64 registry.access.redhat.com/ubi10/ubi-minimal:latest` | same re-exec error **rc=125** — failed **before any network pull**; no image bytes downloaded |
| `podman --storage-driver=vfs --root /root/.local/share/containers/storage-proot info` (rootful-style) | same rc=125 |
| `_CONTAINERS_USERNS_CONFIGURED=done podman … info` | `Internal error, failed to re-exec podman into user namespace`, then a Go **SIGSEGV panic** in `libpod.(*Runtime).hostInfo` — rc=2 |
| `docker info` | `Cannot connect to the Docker daemon at unix:///var/run/docker.sock` — rc=1 (no daemon) |

A bare storage dir was created at `/root/.local/share/containers/storage-proot`
(db.sql + vfs layout) but **no container image was pulled** and free space did
not change (59 GB). It is empty scaffolding from the failed info calls, not a
usable image store.

### Why (INFERRED from the verified errors, not root-caused in code)
podman 6.2.0 insists on re-execing into a user namespace; this proot has no
`/proc/self/uid_map`, so the re-exec cannot happen. The `vfs` driver and the
`_CONTAINERS_USERNS_CONFIGURED=done` escape hatch do not avoid it — the latter
panics. No root or devscope action can fix a missing proc entry from inside the
proot; a different container runtime (e.g. one with no userns re-exec) would be
needed, and none is present.

### Bootc disk image = separate hard wall (RECORDED from VERIFIED earlier lab data)
`wiki/CHROMEOS-FLEX-LIMBO-REQUIREMENTS.md` §2/§5: host arm64, `/dev/kvm`
SELinux-denied, no `VirtualizationService`/AVF/crosvm, Limbo QEMU is TCG-only.
Even with an aarch64 bootc QCOW2, there is no accessible hypervisor here to
boot it. KVM accelerates only same-ISA guests, so x86 images are doubly out.

## What this is NOT
- Not an authentication failure (no registry request was made).
- Not a disk-space problem (59 GB free).
- Not "Red Hat doesn't work" in general — only that **this proot** cannot host
  podman's userns re-exec and has no hypervisor for bootc disk images.

## Reproduction (bounded; no network on the failing pull path)
```
trap '' 36
podman info                       # rc=125, cannot re-exec into user namespace
cat /proc/self/uid_map            # No such file or directory
ls /usr/bin/qemu-system-*         # absent
command -v bootc rpm-ostree       # absent
docker info                       # rc=1, no daemon
```
