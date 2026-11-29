# SPI po teście z dyskiem zapasowym (2026-11-28)

<p><a href="05-spi-after-disk-test.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Tylko odczyt: `flashrom v1.8.0 -p ch341a_spi -r` ×3 (CH341A w trybie SPI, PID 5512), NAS wyłączony.
Zrzuty poza gitem (na PC właściciela), logi flashrom obok nich.

## Wynik

| Kontrola | Wynik | Status |
|---|---|---|
| Probe | `Found GigaDevice flash chip "GD25Q80(B)" (1024 kB, SPI)`, exit 0 | PASS |
| 3 odczyty | exit 0, 1 048 576 B każdy, SHA-256 `31be6c0c…6a3b1` ×3 | PASS |
| Kopia fabryczna | `gd25q80_1.bin` nadal `4088aa67…2d80a` | PASS |
| Różnica fabryczny → nowy | **9 bajtów**, wszystkie w 0x18000–0x1A600 (obszar zapisu z logu `03`) | PASS |

## Wyjaśnienie wszystkich 9 bajtów

| Offset | Było → jest | Znaczenie |
|---|---|---|
| 0x018099, 0x01A499 | `1` → `3` | suma kontrolna nagłówka tar (pole 0x94–0x9B) |
| 0x0181F4, 0x01A5F4 | `5F` → `61` | numer kopii env (pole `seq` + znacznik `RTK`) |
| 0x018400–02 | `C13D35` → `0860F1` | CRC32 `env.txt` |
| 0x0184A1 | `B` → `A` | `cbr=B` → `cbr=A` |
| 0x018563 | `B` → `A` | `nbr=B` → `nbr=A` |

Struktura: 0x18000 nagłówek `tmp/factory/` (katalog), 0x18200 `tmp/factory/env.txt`, dane od 0x18400,
0x1A400 drugi nagłówek `tmp/factory/`, od 0x1A600 puste (FF).

## Wniosek

- Przed testem nowszą kopią env była 0x10000 (seq 0x60: `cbr=A`, `nbr=A`, `bootstate=3`, `bna=0`);
  starsza 0x18000 (seq 0x5F) miała `cbr=B`, `nbr=B`.
- U-Boot zapisał nową kopię 0x18000 (seq 0x61) z wartościami **takimi samymi jak dotychczas obowiązujące**:
  `cbr=A`, `nbr=A`, `bootstate=3`, `bna=0`. Kopia 0x10000 bez zmian.
- Skutek: **efektywne ustawienia startu nie zmieniły się**; zniknęła tylko starsza kopia ze slotem B.
  Bootloader identyczny z fabrycznym. Status: PASS (wszystkie bajty wyjaśnione).
- Wartości `serial`, `ethaddr`, `Security_Code` nie były wypisywane.
