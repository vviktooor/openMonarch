# UART log: boot without a disk (2026-11-28)

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="02-uart-analysis.pl.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Author: WR. Source: `01-uart-boot-no-disk.log` (PuTTY, COM6, 115200 8N1, receive only; nothing typed).

## Conditions

- Waveshare USB-TTL adapter, 3V3 jumper; GND, RX, TX connected to the board's J2.
- Power: original power supply. **Disk disconnected.**
- Original file (outside the repository, on the owner's PC): 194,923 B,
  SHA-256 `d4c0f2747c8eb7193eb9a79aec071fdf8f2852ab3480cb0a413ef0c5a92ba491`.
- Version in the repository: NUL and CR bytes removed, runs of 0x80–0xFF bytes (line noise on restart and power-off)
  replaced with a `<N B 0x80-0xFF: szum linii>` marker (Polish for "line noise"). Text content unchanged.
- Recorded from 17:15:42 (PC local time) to about 17:20 → 74 identical boot runs, about 3.6 s each.

## Facts (PASS, from this unit)

| # | Observation | Log line |
|---|---|---|
| L-01 | UART works at 115200 8N1, readable text | whole log |
| L-02 | FSBL: `sys_secure_type = 0x0000BEEE`, `sys_boot_type = 0x00000001`, `sys_boot_enc = 0x00000000`, `sys_bisr_done = 0x00000000` | `fsbl_main:` |
| L-03 | Sizes in the header: `sys_secure_os_size`, `sys_rsa_key_fw_size`, `sys_rsa_key_tee_size` = 0 | `sys_*_size` |
| L-04 | Bootloader table in SPI (addresses 0x881xxxxx). After subtracting base 0x88100000: hwsetting 0x20800–0x20E80, bootcode 0x20E80–0x884A0, FSBL 0x884A0–0x98FC0, BL31 0x98FC0–0x9E020, rescue 0x9E020–0xC43A0 | `*_blk_no`, `*_total_size` |
| L-05 | Bootcode: `isGolden: 00000001`, loaded to DDR 0x00020000, "sha256 Fw" | `fwInfo->*` |
| L-06 | 32-bit U-Boot: version `4.2.2`, `CPU : Cortex-A53 quad core - AARCH32`, `Board: Realtek QA Board`, `DRAM: 256 MiB` | after `64b` |
| L-07 | SPI: `nor flash id [0x00c84014]`, `GD25Q80C_08Mbit`, `max capacity 0x00100000` | `spi type name` |
| L-08 | `Factory: NOR`, `pp:0, seq#:0x60, size:0x2400`; no `tmp/factory/000BootParam.h` and no `tmp/factory/recovery` | `Factory:` |
| L-09 | Network: `Realtek PCIe GBE Family Controller mcfg = 0024`, `r8168#0` | `Net:` |
| L-10 | Interrupt window: `Hit Esc or Tab key to enter console mode or rescue linux:  0` (counter 0 s) | `Hit Esc` |
| L-11 | Without a disk: `start link port 0` → `link fail, power off sata & reset` → restart. A loop; never reaches U-Boot 64 or the kernel | end of each run |

## Interpretation (hypotheses)

- **Secure boot (S-04/S-11):** the value `0xBEEE` is not described in any analysed source.
  No RSA keys (sizes 0), no encryption (`sys_boot_enc = 0`) and no TEE OS in the header suggest
  that signature verification is **not enforced**. Status: NOT VERIFIED (evidence, not proof).
- **B-02:** the boundaries from L-04 match the dump map (`../2026-11-22/06-spi-map.md`, `07-spi-deep.md`):
  FSBL @0x93282 in 0x884A0–0x98FC0, BL31/OP-TEE in 0x98FC0–0x9E020, U-Boot 2015.07 in the "rescue" area
  0x9E020–0xC43A0, 0xC5000+ empty. The base 0x88100000 is inferred from this match.
- **DRAM 256 MiB:** the sources state 1 GB. U-Boot 32 probably maps only part of the memory. NOT VERIFIED.
- **"Golden" bootcode (L-05)** is a copy of the bootloader in SPI, not the GOLD system slot on the disk (B-05).
- **Esc/Tab window (S-10):** the message exists, but the counter = 0. Whether a key sent in advance works: NOT VERIFIED
  and deliberately not tested (no approval for interaction).
- **B-08:** unresolved; without a disk the boot ends before slot selection.

## Next step

The same passive log **with the original disk connected** (no RESET button, no keys in PuTTY).
It will show U-Boot 64, slot selection (A/B), loading the kernel and DTB from SATA.
