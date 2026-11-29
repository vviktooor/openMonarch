# Technical guide

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="pl/technical-guide.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Author: WR. How the single-bay WD My Cloud Home starts and where things live, as measured on one unit
(evidence in `logs/` and `docs/inventory.md`). Values may differ on other units or firmware revisions.

## Boot chain

1. Boot ROM in the RTD1295 reads the **SPI NOR** (GigaDevice GD25Q80, 1 MiB).
2. Realtek FSBL and hwsetting run from SPI (`sys_secure_type = 0x0000BEEE`, no RSA keys in the header, so signature
   checks are most likely not enforced).
3. **U-Boot 32-bit 4.2.2** (in SPI) brings up SATA, reads the GPT, the `bootConfig` file on the CONFIG partition and the
   FW table on partition 1, then loads the kernel, DTB and rootfs from the disk.
4. **U-Boot 2015.07 64-bit + BL31/OP-TEE** (also in SPI, "rescue" area) take over and start the kernel.
5. Factory system: Linux 4.9.330 (Android-based WD OS). This project: Linux 6.18.40 + Debian 13 from slot B.

Holding RESET at power-on makes U-Boot 32 load `sata.uImage`, `rescue.sata.dtb` and `rescue.root.sata.cpio.gz_pad.img`
from a FAT32 USB stick. The second U-Boot then loses the DTB and initrd; the working manual recipe is in the
[Debian install report](../logs/2026-11-29/01-usb-rescue-and-debian-slot-b.md).

## SPI NOR layout

| Range | Contents |
|---|---|
| 0x000000–0x010000 | 8 bytes of data, rest 0xFF |
| 0x010000, 0x018000 | two copies of the U-Boot env as a tar archive `tmp/factory/env.txt` (CRC32, `seq` counter; the higher `seq` wins) |
| 0x020000–0x022000 | hwsetting headers |
| 0x022000–0x06C000 | AArch32 code |
| 0x06C000–0x08A000 | U-Boot 2012.07 strings (32-bit stage, reports itself as 4.2.2) |
| 0x08A000–0x0A0000 | AArch64 code, FSBL, BL31/OP-TEE |
| 0x0A0000–0x0C5000 | U-Boot 2015.07 (64-bit) |
| 0x0C5000–0x100000 | empty (236 KiB) |

The env holds `serial`, `ethaddr` and `Security_Code`: never publish raw dumps.

## Disk layout

GPT v3 with 24 partitions. Sector numbers are 512 B LBAs from the analysed 4 TB disk.

| # | Name | Use |
|---|---|---|
| 1 | FW_TABLE | FW table at LBA 0x22 (8192 B): which image goes where for slots A/B/GOLD |
| 2–17 | KERNEL_*, ROOTFS_*, FDT_*, AFW_*, BOOTCODE*, BL31, BL32 | images for slots A/B/GOLD (6 and 8 below are the slot B ones used here) |
| 6 | FDT_B | LBA 200704 (0x31000): DTB for slot B |
| 8 | KERNEL_B | LBA 210944 (0x33800): kernel Image for slot B |
| 18 | CONFIG (vfat) | `bootConfig` (16 B) selects the boot state and slot |
| 19–22 | SYSTEM_A/B, CACHE, DATA | factory WD system |
| 23 | SWAP | 2 GiB, used as Debian swap |
| 24 | DISKVOLUME1 | 3.6 TiB; here reformatted as ext4 `debian-root` |

## FW table and bootConfig

- The FW table starts with the magic `VERONA__`; a u16 header checksum at offset 8 = sum of bytes from 0x0A to the end.
- Each entry: type byte, load target (u32 at +6), disk offset in bytes (u32 at +10), length, padded length and a
  32-bit additive checksum (three u32 from +14). Slot B entries: 0x1A0 (type 0x03, DTB → 0x01F00000, LBA 0x31000) and
  0x260 (type 0x2B, kernel → 0x03000000, LBA 0x33800).
- `tools/patch_fwtable.py` changes only those two entries and the header checksum, and refuses any other difference.
- `bootConfig` states seen and used: `0:F:0:;` normal factory boot; `2:B:1:;` trial boot of slot B (persistent, no SPI write);
  `3:B:0:;` commit (writes `cbr` to the SPI env, avoided); **`5:…` = GOLD = factory reset with disk formatting, never use**.
  U-Boot has no automatic rollback.

## Kernel and system notes

- Kernel: Fireblossom `wd-mch-kernel` 6.18.40-r7; Image, DTB and FW table form one inseparable set.
- For the USB rescue kernel, `CONFIG_IRQ_RTD129X_MUX=y` is required: the UART interrupt parent is the RTD129x IRQ mux,
  without it there is no console and `/init` fails.
- The initramfs finds the Debian root by looking for `/etc/debian_version` on md devices, then ext4 on `sda19–24`, `sda9`.
- No `poweroff` (no PSCI); shut down with `sync` and pull the plug. The RTC does not keep time; use NTP.
- 1 GB RAM: the r8169 driver can fail atomic allocations under heavy writes; keep `vm.min_free_kbytes=65536` and small
  dirty limits (`/etc/sysctl.d/90-nas-wd.conf`).

## Tools

| Tool | What it does |
|---|---|
| `tools/check_no_dumps.py` | fails if any dump or disk image is tracked by Git |
| `tools/spi_map.py` | offline region map of an SPI dump, env CRC test, redacts identifiers |
| `tools/spi_deep.py` | uImage/FDT header check, boot-interrupt and secure-boot strings |
| `tools/patch_fwtable.py` | patches the slot B entries of your own FW table for the r7 kernel and DTB |
