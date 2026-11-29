# SPI after the spare-disk test (2026-11-28)

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="05-spi-after-disk-test.pl.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Author: WR. Read only: `flashrom v1.8.0 -p ch341a_spi -r` ×3 (CH341A in SPI mode, PID 5512), NAS powered off.
Dumps outside git (on the owner's PC), flashrom logs next to them.

## Result

| Check | Result | Status |
|---|---|---|
| Probe | `Found GigaDevice flash chip "GD25Q80(B)" (1024 kB, SPI)`, exit 0 | PASS |
| 3 reads | exit 0, 1,048,576 B each, SHA-256 `31be6c0c…6a3b1` ×3 | PASS |
| Factory copy | `gd25q80_1.bin` still `4088aa67…2d80a` | PASS |
| Difference factory → new | **9 bytes**, all in 0x18000–0x1A600 (the write area from log `03`) | PASS |

## Explanation of all 9 bytes

| Offset | Was → is | Meaning |
|---|---|---|
| 0x018099, 0x01A499 | `1` → `3` | tar header checksum (field 0x94–0x9B) |
| 0x0181F4, 0x01A5F4 | `5F` → `61` | env copy number (`seq` field + `RTK` marker) |
| 0x018400–02 | `C13D35` → `0860F1` | CRC32 of `env.txt` |
| 0x0184A1 | `B` → `A` | `cbr=B` → `cbr=A` |
| 0x018563 | `B` → `A` | `nbr=B` → `nbr=A` |

Structure: 0x18000 header `tmp/factory/` (directory), 0x18200 `tmp/factory/env.txt`, data from 0x18400,
0x1A400 second `tmp/factory/` header, empty (FF) from 0x1A600.

## Conclusion

- Before the test the newer env copy was 0x10000 (seq 0x60: `cbr=A`, `nbr=A`, `bootstate=3`, `bna=0`);
  the older 0x18000 (seq 0x5F) had `cbr=B`, `nbr=B`.
- U-Boot wrote a new copy at 0x18000 (seq 0x61) with **the same values as the ones in effect**:
  `cbr=A`, `nbr=A`, `bootstate=3`, `bna=0`. Copy 0x10000 unchanged.
- Effect: **the effective boot settings did not change**; only the older copy with slot B disappeared.
  Bootloader identical to factory. Status: PASS (all bytes explained).
- The values of `serial`, `ethaddr`, `Security_Code` were not printed.
