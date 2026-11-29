# Route to root: booting our own Linux 6.18 from USB (2026-11-29)

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="../pl/research/linux-6.18-usb-boot-2026-11-29.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Author: WR. Goal: get root on the unit **without writing** to SPI or the HDD and **without a WD signature**.
Context: the "USB + sshd on stock" route is blocked, see `docs/research/ssh-over-usb-2026-11-28.md`
(condition C: `sshd.cert` must pass `fw_verify` with a WD signature; no such package is public for the
single-bay "monarch"). So we look for a route that does not feed the stock init but boots
our own kernel instead.

## Status: HYPOTHESIS (NOT VERIFIED for this unit)

Everything below comes from community project READMEs, not from a test on our board.
PASS only after a successful USB boot confirmed by a UART log. Later result: USB boot PASS on 2026-11-29,
see `logs/2026-11-29/01-usb-rescue-and-debian-slot-b.md`.

## Findings (community sources, 2026-11-29)

| ID | Finding | Source |
|---|---|---|
| H-L618-1 | **Fresh Linux 6.18 ports** exist for exactly this model (RTD1295, codename "monarch") | `github.com/okura1234/monarch-6.18`, `github.com/qzydustin/wd-mch-kernel`, base `github.com/Fireblossom/wd-mch-kernel` |
| H-L618-2 | `okura1234/monarch-6.18` describes a **USB rescue boot** that according to the author "touches nothing on the device's flash or disk". It loads from a stick (GPT/FAT): `rescue.sata.dtb`, `sata.uImage` (raw, patched `Image` + padding, no mkimage), `rescue.root.sata.cpio.gz_pad.img` (gzip cpio padded to exactly 4,194,304 B) | README okura1234/monarch-6.18 |
| H-L618-3 | USB boot trigger: **RESET button at power-on** (the loader looks for a marker file, earlier `bluecore.audio` for us), or "when the factory partition is missing". Whether the single-bay has a dedicated USB-install button: unconfirmed | okura README + `docs/research/ssh-over-usb-2026-11-28.md` (H-SSH-2) |
| H-L618-4 | `qzydustin/wd-mch-kernel` = **flashing slot B** on the disk (raw SATA sectors: `fw_table.bin` @0x22/0x10, `mch.dtb` @0x31000/0x38, `Image-6.18.40-mch` @0x33800/0x8110). Needs Debian 13 arm64 on `/dev/md1` first. This is the **permanent** install route, a **disk write** | README qzydustin/wd-mch-kernel (release r7) |
| H-L618-5 | Build: `tools/monarch/patch-header.py arch/arm64/boot/Image` (before packaging), `make LOCALVERSION= Image modules dtbs` (ARCH=arm64, CROSS_COMPILE), raw packaging (not gzip), `dd`-append 512 KB of zeros | okura/qzydustin READMEs |

## Threat carried over from the previous analysis

H-SSH-3 (`docs/research/ssh-over-usb-2026-11-28.md`): **some rescue images WIPE the disk** if the initramfs
starts an installer (e.g. a missing `/omv` directory). Our rescue image must give **only a shell** (and maybe
dropbear), with no install step at all. This is a condition for the non-destructive route.

## Recommended plan (non-destructive)

1. Build our own rescue image: `sata.uImage` (kernel 6.18 + patched header), `rescue.sata.dtb`,
   `rescue.root.sata.cpio.gz_pad.img` with a **minimal** initramfs (busybox + shell, NO installer).
2. Write it to a FAT stick + the marker file that triggers the USB boot.
3. USB boot **with the data disk disconnected** (first without an HDD, to rule out writes physically),
   watched over UART. Only then possibly with the disk attached read-only.
4. Confirm: no writes to SPI/HDD (compare SPI before/after as in `logs/2026-11-28/05-spi-after-disk-test.md`).
5. Only when this works → consider a **permanent** Debian install (qzydustin route, slot B).
   That is a disk write → separate owner approval + gate G0.

## Open questions (to settle before the hardware test)

- The exact, verified USB boot trigger for the single-bay (RESET vs missing factory vs button).
- Whether the rescue boot really writes nothing to the disk/SPI (the author's claim, to be verified by measurement).
- Where to build the kernel (a cloud container with an aarch64 cross toolchain, or the owner's WSL).
- Whether a ready rescue image exists (to avoid compiling from scratch): none found so far.

## Sources

- `github.com/okura1234/monarch-6.18` ("Monarch" port, USB rescue boot)
- `github.com/qzydustin/wd-mch-kernel` (flashing slot B, Debian 13 on /dev/md1)
- `github.com/Fireblossom/wd-mch-kernel` (base of the 4.9 → 6.18 port)
- `github.com/symops/monarch-4.9.330` (vendor GPL sources, hardware reference; not downloaded)
- `docs/research/ssh-over-usb-2026-11-28.md` (stock sshd mechanism, disk wipe threat)
