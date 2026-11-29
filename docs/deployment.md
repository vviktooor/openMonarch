# Deployment: Debian 13 on the WD My Cloud Home

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="pl/deployment.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Author: WR. The route that worked on one single-bay unit on 2026-11-29 (PASS there, NOT VERIFIED anywhere else).
Evidence: [Debian install report](../logs/2026-11-29/01-usb-rescue-and-debian-slot-b.md). Background: [technical guide](technical-guide.md).

**This route erases the WD data partition and changes the boot configuration on the disk.** Do every backup step first.
Never write state `5` (GOLD, factory reset with formatting) or `3` (writes the SPI env) to `bootConfig`, and never run
`saveenv` in U-Boot.

## Requirements

- WD My Cloud Home **single-bay** with its original disk. Not for the Duo.
- A PC with Linux or Windows + WSL 2, a SATA-USB adapter (or a free SATA port) and enough space for the backups.
- A 3.3 V USB-UART adapter on header J2 (GND, RX, TX; 115200 8N1) to watch the first boot. Strongly recommended.
- Fireblossom `wd-mch-kernel` release `6.18.40-r7`: `Image-6.18.40-mch`, `mch.dtb` (used as one set).
- `debootstrap` and `qemu-user-binfmt` (or `qemu-user-static`) on the PC to build an arm64 rootfs.

## Backups

1. Copy your files off the NAS over SMB while the WD system still runs, and check the copy (file count and bytes).
2. Shut the NAS down, take the disk out and attach it to the PC. On Windows: `wsl --mount \\.\PHYSICALDRIVEn --bare`.
3. Make the disk read-only and image partitions 1–23 with checksums:
   ```bash
   sudo blockdev --setro /dev/sdX
   for n in $(seq 1 23); do sudo dd if=/dev/sdX$n of=p$n.img bs=4M status=progress; done
   sudo dd if=/dev/sdX of=fw_table-stock.bin bs=512 skip=$((0x22)) count=16
   sha256sum p*.img fw_table-stock.bin > SHA256SUMS
   ```
4. Also copy `bootConfig` from partition 18 (vfat). Keep all of it outside Git and outside the NAS.

## Install

1. Build the rootfs on the PC: `sudo debootstrap --arch=arm64 trixie rootfs http://deb.debian.org/debian`.
   In a chroot: set the root password, host name, install `openssh-server ifupdown systemd-timesyncd`, add your SSH key,
   `/etc/fstab` with `LABEL=debian-root / ext4 defaults,noatime 0 1`, and in `/etc/network/interfaces`
   `allow-hotplug eth0` + `iface eth0 inet dhcp` (with `auto eth0` the boot waits minutes when no cable is plugged in).
2. Make the disk writable (`sudo blockdev --setrw /dev/sdX`). From here on every step writes.
3. Data partition: `sudo mkfs.ext4 -L debian-root /dev/sdX24` (**erases the WD data**), mount it and extract the rootfs.
4. Slot B images, in this order, each checked by reading back and comparing SHA-256:
   ```bash
   sudo dd if=mch.dtb of=/dev/sdX bs=512 seek=$((0x31000)) conv=fsync
   sudo dd if=Image-6.18.40-mch of=/dev/sdX bs=512 seek=$((0x33800)) conv=fsync
   ```
5. FW table last: `python3 tools/patch_fwtable.py fw_table-stock.bin Image-6.18.40-mch mch.dtb fw_table-b.bin`, then
   `sudo dd if=fw_table-b.bin of=/dev/sdX bs=512 seek=$((0x22)) conv=fsync`. Do not use the `fw_table.bin` from the r7
   package: it comes from a different disk layout.
6. Mount partition 18, keep a copy of `bootConfig`, and write `2:B:1:;` into it. Inspect the original with `xxd` first and keep
   the same 16-byte length and padding.
7. `sync`, detach the disk, put it back into the NAS.

## Verification

- UART shows `BOOT_STATE_OTA_TRIGGERED` → `Setting bootargs to B` → `Linux version 6.18.40` →
  `Debian-like rootfs detected on /dev/sda24` → a login prompt.
- With a network cable: SSH with your key works, `systemctl --failed` lists nothing, time syncs.
- Then configure the NAS as in the [user guide](user-guide.md).

## Rollback

- Back to slot A with the factory system: write `fw_table-stock.bin` to LBA 0x22 and set `bootConfig` back to the original
  (`0:F:0:;` on this unit). The WD data on partition 24 is gone; restore your files from the backup.
- Slot B images broken: restore partitions 6 and 8 from `p6.img` and `p8.img`.
- SPI is never written by this route. If it ever was, restore it from your own SPI dump with a CH341A.
