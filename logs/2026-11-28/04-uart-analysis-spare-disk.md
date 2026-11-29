# UART log: boot with a spare disk (2026-11-28)

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="04-uart-analysis-spare-disk.pl.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Author: WR. Source: `03-uart-boot-spare-disk.log` (PuTTY, COM6, 115200 8N1, receive only).

## Conditions

- Instead of the original disk a spare SATA disk was connected: WDC WD3200BEKX-60B7WT0 (320 GB), without the WD system.
  Serial number redacted. No network cable, no RESET button, nothing typed.
- Original log outside the repository (on the owner's PC), partial capture while the board was running
  (6144 B, SHA-256 `d2f7012bac6ebb2a16c0c02e8456557d6cd0a9dc20cf0419add7bea6206aa838`).

## Facts (PASS, from this unit)

| # | Observation |
|---|---|
| Z-01 | FSBL and U-Boot 32 as in the no-disk log (`sys_secure_type = 0x0000BEEE`, `4.2.2`) |
| Z-02 | SATA works: `AHCI 0001.0301 32 slots 2 ports`, disk detected (model, firmware, 625142448 sectors) |
| Z-03 | No GPT protective MBR (`failed to 0xEE type in MBR`), `gpt_ver = 3` from the env |
| Z-04 | Looks for the `bootConfig` file on partition 18 (FAT): missing → `Unknown bootState(6), boot CBR` (B-04 confirmed as a mechanism) |
| Z-05 | `LOAD NORMAL FW TABLE(2)` → `rtk_plat_prepare_fw_image_from_SATA:Signature() error!` |
| Z-06 | Moves to `boot_rescue_from_usb`: looks for `wd_uboot.bin` and `rescue.sata.dtb` on USB (B-07 partly) |
| Z-07 | **Write to the disk without asking:** `rtkgpt_gen` creates a new MBR, GPT, backup GPT header and 32 PTE sectors (`ret val = OK`) |
| Z-08 | **Write to SPI without asking:** `Saving Environment to FACTORY` → `Save to SPI (spi addr#:0x88118000, total length:0x2600)`, `seq#:0x61, pp:1` (the second env copy, offset 0x18000; previously seq 0x60, pp 0) |
| Z-09 | Then a network boot (`BOOTP broadcast 1..5`), without a cable |

## Consequences

- SPI NOR **changed** compared to the 2026-11-22 dump (area 0x18000–0x1A600). The factory copy exists
  (`dumps/SHA256SUMS`, 3 identical reads), so the state can be restored with the programmer.
- Spare disk: sectors 0–33 and the last sector overwritten (partition table). Data further on may be recoverable.
- B-08: U-Boot 32 handles SATA by itself (GPT, FAT, bootConfig), so reading internal SATA works.

## Hypotheses (NOT VERIFIED)

- With a disk without the FW table the board "installs" the WD partition layout (`rtkgpt_gen`) and saves the env, preparing
  an install from USB/network. With the original, healthy disk this path should not run.
- `Signature()` in Z-05 is most likely a check of the FW table marker, not a cryptographic signature.

## Next step

Read SPI with the CH341A (read only, 3×) and compare with the 2026-11-22 copy: which env variables changed
(`bootstate`, `cbr`, `nbr`?). Only then decide about the original disk.
