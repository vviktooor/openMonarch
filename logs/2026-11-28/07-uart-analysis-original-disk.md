# UART log: boot with the original disk (2026-11-28)

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="07-uart-analysis-original-disk.pl.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Author: WR. Source: `06-uart-boot-original-disk.log` (PuTTY, COM6, 115200 8N1, receive only, nothing typed).
Conditions: original disk, **no network cable**, no RESET button, programmer disconnected.
Original outside the repository (on the owner's PC, 59,521 B, SHA-256 `07a65391af55063e5a64d34599760f29ec12718b95963d5145920233a5f70ea3`).
Redacted in the repository: NAS and disk serial numbers, MAC, host name.

## Facts (PASS, from this unit)

| # | Observation |
|---|---|
| O-01 | Disk WDC WD40EFAX-68JH4N1 (4 TB), firmware 83.00A83; GPT v3, **24 partitions** (`sda1..sda24`) |
| O-02 | U-Boot 32 reads `bootConfig` (16 B) from the `CONFIG` partition (start 0x6a000) → `BOOT_STATE_NO_OTA` |
| O-03 | `LOAD NORMAL FW TABLE(2)`, FW table at 0x4400, 13 entries; kernel, DT, rootfs, audio firmware loaded from the disk to 0x03000000, 0x01F00000, 0x02200000, 0x01B00000 (matches the env, S-07) |
| O-04 | `Setting bootargs to A`; `/factory` node in the DT: `bootstate="0"`, `bna="0"`, `nbr="F"`, `cbr="A"`, `ver="4.2.2"` |
| O-05 | Second stage: U-Boot 2015.07-g5a4a178-dirty loaded from SPI (the "rescue" area 0x9E020) together with BL31; `DRAM: 1 GiB`; `Hit any key to stop autoboot: 0` |
| O-06 | Kernel **Linux 4.9.330** (`#1 SMP PREEMPT Wed Feb 12 2025`, gcc 10.2.1 Debian), cmdline `… androidboot.hardware=monarch androidboot.storage=sata …` |
| O-07 | Memory: `713164K/1048576K available`, which explains "1 GB / ~730 MB usable" in the sources and U-Boot 32's `DRAM: 256 MiB` |
| O-08 | initramfs (`model=monarch2`): `e2fsck` + `resize2fs` of partitions 19–22 ("Nothing to do"), mounting `sda24` (data) |
| O-09 | WD userspace (nasadmin, connservice, monit, otaclient). `[validate_start_sshd] Root privilege is enabled, try to search sshd from USB...` |
| O-10 | Console on UART: `Please press Enter to activate this console.` (not pressed) |
| O-11 | No `GOLD`, `mke2fs`, `do_reset`. End of log: `ata1: hard resetting link` + noise = power disconnected |

## Conclusions

- B-01 (boot chain): **PASS**: ROM → FSBL → U-Boot 32 (SPI) → `bootConfig` + FW table from SATA → U-Boot 64 + BL31 (SPI) → kernel+DT from the disk.
- B-03 (24 partitions): **PASS**. B-04 (`bootConfig` on the CONFIG partition): **PASS**. B-08: U-Boot loads the kernel from internal SATA: **PASS** (alpine-builder was wrong).
- The disk holds an updated WD system (kernel from 2025), not the 2016 factory one.

## Hypotheses (NOT VERIFIED)

- O-10: the UART console may give a shell without a password. Testing (Enter) needs approval, since it is interaction.
- O-09: the system looks for `sshd` on USB when "root privilege" is enabled; the flag and conditions are unknown.
