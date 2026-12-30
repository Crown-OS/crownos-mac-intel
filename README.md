# CrownOS for Intel Macs

This repository holds the files that turn the x86-64 CrownOS image into the image for Intel
Macs without the T2 chip:

- `media.toml`: the Mac models that the image approves, and the T2 models that it refuses.
- `airootfs/`: the udev rules that keep macOS read-only.
- `scripts/mac-media`: checks the descriptor and prints the approved models.

## Build

In `crownos-iso`, with `crownos-mac-intel` and `crownos-icon-theme` beside it, on an x86-64
Arch Linux host with `archiso`, `libisoburn` and `squashfs-tools`:

```sh
export CROWNOS_PLATFORM=mac-intel
scripts/manifest.sh resolve target/repo-mac-intel
scripts/build-mac-intel.sh
```

Output: `out/crownos-VERSION-mac-intel.iso`. The script uses `target/repo-mac-intel` when it
holds a database, or the directory of `--repo`. It works on a copy in `target/mac-intel`.
`mkarchiso` asks sudo for root. `--stage-only` prepares the copy and stops, without root.

## Protection of macOS

- The live image sets each partition with an Apple type (APFS, HFS+, Core Storage and
  recovery) read-only. It does this again each time the kernel reads the partition table.
- `/usr/lib/crownos/models` holds the approved models. The installer refuses all others.
- `media.toml` cannot approve a T2 model. On a T2 Mac, the live image also sets the internal
  disk read-only.

Make the free space for CrownOS in macOS, with Disk Utility, before the installation. Make a
Time Machine backup first.

## Limits

- All approved models are `candidate`: the image was not tested on a Mac. A stable image
  needs a `verified` model with evidence. `--include-candidates` makes the image for the test.
- The rules do not protect the partition table. A tool with root rights can still erase the
  whole disk through its disk device. The installer must refuse this.
- Macs with a BCM4360 Wi-Fi chip need the `broadcom-wl` driver, which is not in the image. Use
  Ethernet or a USB network adapter.
- The Touch Bar, the FaceTime camera and the speakers of some 2016 and 2017 models have no
  driver in the standard Arch Linux kernel.
- T2 Macs are for a later release. They need another kernel and changed Secure Boot settings.

## Test

```sh
python3 -m unittest discover -s tests
```

On 2026-12-30, an image with a small package set and without the CrownOS desktop started in
QEMU with the model name of a MacBook Pro. A write to an APFS partition was refused, and a
write to a Linux partition was not.

Licensed under [Apache 2.0](LICENSE-APACHE) or [MIT](LICENSE-MIT).
