# USB boot, kernel fix and Debian 13 in slot B (2026-11-29)

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="01-usb-rescue-and-debian-slot-b.pl.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Author: WR. Sources: UART logs `uart-boot-05..08.log` (Tera Term/PuTTY, COM6, 115200 8N1) on the owner's PC,
outside the repository. This document leaves out the serial number, MAC and `Security_Code` from the U-Boot env.

## Results

| # | Step | Status | Evidence |
|---|---|---|---|
| R-01 | Build of the alpine-wdmch-builder image in WSL (kernel 6.18.52 monarch, Alpine rootfs) | PASS | `make validate` 3× PASSED, initrd = 4194304 B |
| R-02 | FAT32 stick + `norescue`, RESET at power-on → U-Boot 32 reads 3 files from USB | PASS | `uart-boot-05`: dtb→0x01F00000, Image→0x03000000, initrd→0x02200000 |
| R-03 | Second U-Boot (2015.07, 64-bit, from SPI) starts the kernel from USB | FAIL | `Did not find a cmdline FDT`; `bootcmd=bootr`; DTB and initrd areas overwritten, the kernel survived |
| R-04 | Manual boot: DTB and initrd over UART (`loady`), `fdt chosen`, `booti` | PASS | the kernel starts (`uart-boot-06`) |
| R-05 | Console and `/init` in the rescue image | FAIL → PASS | cause: `CONFIG_IRQ_RTD129X_MUX` disabled; once enabled `ttyS0 at MMIO 0x98007800 (irq = 34)`, shell `~ #` (`uart-boot-07`) |
| R-06 | Copy of partitions 1–23 of the original disk (read only) | PASS | 7.07 GB + SHA256SUMS outside the repository, on the owner's PC |
| R-07 | Debian 13.8 arm64 (debootstrap in WSL) on `sda24`, Fireblossom r7 kernel in slot B, `bootConfig` = `2:B:1:;` | PASS | read-back after writing: p6 = `a12d22c9…`, p8 = `0cf1cbe9…`, p1 = `b8a2c36b…` |
| R-08 | Autonomous boot from the disk (no USB, no RESET) | PASS | `uart-boot-08`: `BOOT_STATE_OTA_TRIGGERED` → `Setting bootargs to B` → Linux 6.18.40 → `Debian-like rootfs detected on /dev/sda24` → `nas-wd login:` |
| R-09 | Network and SSH | PASS | after plugging in the cable: eth0 UP (DHCP), key login, internet OK, `systemctl --failed` = 0 |
| R-10 | Clock (NTP) | PASS | `systemd-timesyncd`: "Initial clock synchronization" from the router, owner's time zone (no dbus, `timedatectl` does not work) |
| R-11 | Samba | PASS | one share under `/srv/samba/` (+ backup subdirectory), one user without a shell, min. SMB2; `net use` from Windows OK |
| R-12 | Static address + reboot | PASS | `/etc/network/interfaces` static, `auto eth0`; after a reboot the NAS comes back by itself in about 40 s at the static address, Samba/SSH/NTP/swap OK; matching reservation on the router |
| R-13 | Hypervisor backup to the NAS | NOT VERIFIED | waits for the nightly backup job |
| R-14 | Network stability under heavy writes | FAIL | r8169 `page allocation failure … GFP_ATOMIC` in `__netdev_alloc_skb` (1 GB RAM). Fix: `vm.min_free_kbytes=65536`, `vm.dirty_background_bytes=16M`, `vm.dirty_bytes=64M` in `/etc/sysctl.d/90-nas-wd.conf` (active: PASS; after reboot and under a large copy: NOT VERIFIED) |

## Technical findings

- The second U-Boot has no `usb`/`fatload`, but has `loady`, `fdt`, `booti`, `md`. `booti` moves the Image to
  `0x200000` (text_offset), about 40 MiB in size, so extra files must be loaded higher:
  `loady 0x06000000` (DTB), `loady 0x06100000` (initrd), `fdt addr 0x06000000; fdt resize;
  fdt chosen 0x06100000 0x06500000; booti 0x03000000 - 0x06000000`.
- Builder: it packaged a stale `build/kernel/Image.unpatched`; fixed in `kernel/build-kernel.sh` (copy a
  fresh Image on every build). In `rootfs/build-rootfs.sh` the APK pins were bumped (musl r12,
  zlib 1.4-r0, apk-tools-static 2.14.13-r0) and `skalibs-libs` added (a missing `libskarnet.so.2.14` blocked
  dropbear). Ubuntu 26.04: `qemu-user-binfmt` instead of `qemu-user-static`. Local changes in WSL, not committed.
- Disk layout (GPT, sectors): p1 FW_TABLE 34, p6 FDT_B 200704, p8 KERNEL_B 210944 (0x33800),
  p18 CONFIG (vfat, `bootConfig`), p19–22 ext4 WD, p24 DISKVOLUME1 3.6 TiB. Matches what Fireblossom r7 expects.
- The `fw_table` in the r7 package comes from a different layout (4PDA). We used our own table from the disk and changed only
  the slot B entries (0x1A0 RESCUE_DT, 0x260 RESCUE_KERNEL) and the header checksum: `tools/patch_fwtable.py`
  (identity test on the r7 table: byte-for-byte identical result).
- `bootConfig` `2:B:1:;` (trial of slot B) instead of `3:B:0:;`: state 3 writes `cbr` to the env in SPI. State 5 (GOLD) is forbidden.

## Rollback

The original `fw_table`, `bootConfig` and partitions 1–23 are in the copy (R-06). Back to the WD system:
write `fw_table-stock.bin` to p1 and set `bootConfig` = `0:F:0:;` (the WD data on p24 was deliberately removed;
the user's files were copied on 2026-11-28).

## Next steps

1. Confirm the `vm.*` settings from R-14 survive a reboot and a large copy.
2. Check the nightly hypervisor backup (R-13).
3. Samba was configured by hand (backup `smb.conf.orig`); move the configuration to an Ansible role `nas_samba` in the owner's home lab repository.
4. Swap `/dev/sda23` (2 GiB) enabled in `/etc/fstab` by UUID.
