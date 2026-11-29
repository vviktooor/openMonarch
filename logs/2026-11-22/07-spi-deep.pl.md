# Analiza pogłębiona zrzutu SPI NOR — `dumps/gd25q80_1.bin`

<p><a href="07-spi-deep.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Wygenerowano: `python -I tools/spi_deep.py <zrzut> <katalog>`. Tylko obserwacje.

## 1. Nagłówki uImage (magic 0x27051956)

| Offset | Nazwa | Czas (UTC) | Rozmiar danych | Load | Entry | OS / Arch / Typ / Komp. | Header CRC | Data CRC | Mieści się w zrzucie |
|---|---|---|---|---|---|---|---|---|---|
| 0x02998C | `g..` | 2068-12-02 12:48:00 UTC | 0xcf110700 (3473999616 B) | 0xea110700 | 0x53100700 | 56 / 18 / filesystem / none | błąd | n/d | nie |
| 0x032914 | `?T.` | 2081-10-25 22:24:00 UTC | 0xe2530700 (3797092096 B) | 0xf0530700 | 0x00540700 | 41 / 84 / filesystem / none | błąd | n/d | nie |
| 0x039D64 | `.....P.......@...p..n...` | 2008-04-12 10:37:25 UTC | 0x90e2 (37090 B) | 0x0100a013 | 0x1eff2fe1 | invalid / 144 / 160 / 225 | błąd | błąd | tak |
| 0x03B258 | `.s.` | 2068-12-02 12:48:00 UTC | 0xcf110700 (3473999616 B) | 0xea110700 | 0x53100700 | 97 / 115 / filesystem / none | błąd | n/d | nie |

## 2. Device tree (FDT)

### FDT @ 0x05C1E0 — nagłówek niewiarygodny

- totalsize 0x70402de9, version 251658266 (poza zakresem). Bajty przed magic: `08 d0 8d e2 f0 8e bd e8`; po: `70 40 2d e9 00 40 a0 e1`. Pliku nie utworzono.

### FDT @ 0x05C7E8 — nagłówek niewiarygodny

- totalsize 0x13402de9, version 69246437 (poza zakresem). Bajty przed magic: `08 d0 8d e2 f0 82 bd e8`; po: `13 40 2d e9 03 40 a0 e1`. Pliku nie utworzono.

## 3. Ciągi związane z przerwaniem startu

| Słowo | Offset | Obszar | Ciąg (≤100 zn.) |
|---|---|---|---|
| Hit | 0x0789C0 | U-Boot 2012.07 | `Hit Esc or Tab key to enter console mode or rescue linux: %2d ` |
| Hit | 0x0B9E28 | U-Boot 2015.07 | `Hit any key to stop autoboot: %2d ` |
| Esc | 0x074186 | U-Boot 2012.07 | `## Switch baudrate to %d bps and press ESC ...` |
| Esc | 0x0789C0 | U-Boot 2012.07 | `Hit Esc or Tab key to enter console mode or rescue linux: %2d ` |
| Esc | 0x078A5D | U-Boot 2012.07 | `Press Esc Key` |
| Esc | 0x0BBCC1 | U-Boot 2015.07 | `## Switch baudrate to %d bps and press ESC ...` |
| Tab | 0x0789C0 | U-Boot 2012.07 | `Hit Esc or Tab key to enter console mode or rescue linux: %2d ` |
| Tab | 0x078A6D | U-Boot 2012.07 | `Press Tab Key` |
| abort | 0x07058A | U-Boot 2012.07 | `prefetch abort` |
| abort | 0x07059A | U-Boot 2012.07 | `data abort` |
| abort | 0x07A86A | U-Boot 2012.07 | `tx abort!!!!` |
| abort | 0x07B870 | U-Boot 2012.07 | `[%s] abort creating BB on page %x !!` |
| abort | 0x07DA12 | U-Boot 2012.07 | `Abort` |
| abort | 0x09C4B8 | poza U-Boot | `ERROR:   ABORT` |
| abort | 0x0B9A58 | U-Boot 2015.07 | `Bad mode in "Synchronous Abort" handler, esr 0x%08x` |
| abort | 0x0B9C19 | U-Boot 2015.07 | ` ** Abort` |
| abort | 0x0BDC62 | U-Boot 2015.07 | `abort` |
| bootdelay | 0x010485 | poza U-Boot | `bootdelay=0` |
| bootdelay | 0x018485 | poza U-Boot | `bootdelay=0` |
| bootdelay | 0x06D9F2 | U-Boot 2012.07 | `bootdelay=0` |
| bootdelay | 0x078BC0 | U-Boot 2012.07 | `bootdelay` |
| bootdelay | 0x0B85B6 | poza U-Boot | `bootdelay=0` |
| bootdelay | 0x0B9E16 | U-Boot 2015.07 | `bootdelay` |
| autoboot | 0x0B9E28 | U-Boot 2015.07 | `Hit any key to stop autoboot: %2d ` |
| console mode | 0x0789C0 | U-Boot 2012.07 | `Hit Esc or Tab key to enter console mode or rescue linux: %2d ` |
| console mode | 0x078C30 | U-Boot 2012.07 | `Enter console mode, disable watchdog ...` |
| stop | 0x07694F | U-Boot 2012.07 | `stop` |
| stop | 0x076D29 | U-Boot 2012.07 | `usb stop [f] - stop USB [f]=force stop` |
| stop | 0x078C5B | U-Boot 2012.07 | `failed to stop USB controller %d` |
| stop | 0x0B9E28 | U-Boot 2015.07 | `Hit any key to stop autoboot: %2d ` |
| ctrl | brak | | |
| password | brak | | |
| Security_Code | 0x010404 | poza U-Boot | `Security_Code=<REDACTED:identyfikator>` |
| Security_Code | 0x018404 | poza U-Boot | `Security_Code=<REDACTED:identyfikator>` |

## 4. Ciągi związane z secure boot (maks. 60)

| Offset | Obszar | Pasujące słowa | Ciąg (≤100 zn.) |
|---|---|---|---|
| 0x06BE40 | poza U-Boot | sha256, verify, hash | `Verify_SHA256_hash` |
| 0x06C96E | U-Boot 2012.07 | verify | `/verify` |
| 0x0702CC | U-Boot 2012.07 | RSA | `==>HWRSA timeout !` |
| 0x0702E0 | U-Boot 2012.07 | hash | `[ERR] %s: caculate hash1 fail(%d)` |
| 0x070303 | U-Boot 2012.07 | RSA | `[ERR] %s: do_RSA return NULL` |
| 0x070321 | U-Boot 2012.07 | hash | `[ERR] %s: hash value not match` |
| 0x070EF5 | U-Boot 2012.07 | verify, hash | `[ERR] %s: verify hash fail(%d)` |
| 0x07120C | U-Boot 2012.07 | signature | `[ERR] %s:Signature(%s) error!` |
| 0x071FEF | U-Boot 2012.07 | verify | `verify` |
| 0x07204F | U-Boot 2012.07 | verify | `   Verifying Checksum ... ` |
| 0x072142 | U-Boot 2012.07 | verify, hash | `   Verifying Hash Integrity ... ` |
| 0x072163 | U-Boot 2012.07 | hash | `Bad Data Hash` |
| 0x074E02 | U-Boot 2012.07 | verify | `VERIFY` |
| 0x077EE2 | U-Boot 2012.07 | hash | `hash` |
| 0x077EE7 | U-Boot 2012.07 | hash | `%s  Hash algo:    ` |
| 0x077F0F | U-Boot 2012.07 | hash | `%s  Hash value:   ` |
| 0x07801A | U-Boot 2012.07 | hash | `Can't get hash algo property` |
| 0x07803F | U-Boot 2012.07 | hash | `Can't get hash value property` |
| 0x078065 | U-Boot 2012.07 | hash | `Unsupported hash algorithm` |
| 0x078089 | U-Boot 2012.07 | hash | `Bad hash value len` |
| 0x0780A4 | U-Boot 2012.07 | hash | `Bad hash value` |
| 0x0780DA | U-Boot 2012.07 | hash | `%s for '%s' hash node in '%s' image node` |
| 0x07812D | U-Boot 2012.07 | hash | `## Checking hash(es) for FIT Image at %08lx ...` |
| 0x07815E | U-Boot 2012.07 | hash | `   Hash(es) for Image %u (%s): ` |
| 0x078458 | U-Boot 2012.07 | hash | `Bad Data Hash` |
| 0x07951E | U-Boot 2012.07 | hash | `SHA1_hash failed` |
| 0x0795EE | U-Boot 2012.07 | ktee | `gen ktee.` |
| 0x0795F9 | U-Boot 2012.07 | ktee | `write ktee.` |
| 0x079606 | U-Boot 2012.07 | ktee | `ktee already gen.` |
| 0x079619 | U-Boot 2012.07 | ktee | `compare ktee key.` |
| 0x07963A | U-Boot 2012.07 | ktee | `burn_ktee` |
| 0x07971D | U-Boot 2012.07 | ktee | `-keyset burn_ktee` |
| 0x07972F | U-Boot 2012.07 | efuse, ktee | `'\|_ write ktee key in efuse'` |
| 0x079B81 | U-Boot 2012.07 | signature | `bad MBR sector signature 0x%02x%02x` |
| 0x079CB5 | U-Boot 2012.07 | signature | `%s signature is wrong: 0x%llX != 0x%llX` |
| 0x07A097 | U-Boot 2012.07 | signature | `Warning: failed to find the MSDOS MBR signature` |
| 0x07D189 | U-Boot 2012.07 | hash | `himport_r: can't insert "%s=%s" into hash table` |
| 0x096FD8 | poza U-Boot | secure, sys_secure_type | `fsbl_main: sys_secure_type =<REDACTED:identyfikator>` |
| 0x097720 | poza U-Boot | verify | `hwset verify fail` |
| 0x097738 | poza U-Boot | verify | `hwset verify fail (0x14)` |
| 0x097840 | poza U-Boot | RSA | `==>HWRSA timeout !` |
| 0x097930 | poza U-Boot | secure | `secure_fsbl_blk_no:` |
| 0x097948 | poza U-Boot | secure | `secure_fsbl_total_size:` |
| 0x097960 | poza U-Boot | secure | `secure_fsbl_blk_count:` |
| 0x097988 | poza U-Boot | secure | `secure_os_blk_no:` |
| 0x0979A0 | poza U-Boot | secure | `secure_os_total_size:` |
| 0x0979B8 | poza U-Boot | secure | `secure_os_blk_count:` |
| 0x097A10 | poza U-Boot | RSA | `RSA Key Fw:` |
| 0x097A20 | poza U-Boot | RSA | `rsa_key_fw_blk_no:` |
| 0x097A38 | poza U-Boot | RSA | `rsa_key_fw_total_size:` |
| 0x097A50 | poza U-Boot | RSA | `rsa_key_fw_blk_count:` |
| 0x097A68 | poza U-Boot | RSA | `RSA Key TEE:` |
| 0x097A78 | poza U-Boot | RSA | `rsa_key_tee_blk_no:` |
| 0x097A90 | poza U-Boot | RSA | `rsa_key_tee_total_size:` |
| 0x097AA8 | poza U-Boot | RSA | `rsa_key_tee_blk_count:` |
| 0x097BB0 | poza U-Boot | secure | `sys_secure_fsbl_size:` |
| 0x097BC8 | poza U-Boot | secure | `sys_secure_os_size:` |
| 0x097BF0 | poza U-Boot | RSA | `sys_rsa_key_fw_size:` |
| 0x097C08 | poza U-Boot | RSA | `sys_rsa_key_tee_size:` |
| 0x097DC0 | poza U-Boot | sha256 | `sha256 Fw ` |

Razem dopasowań: 74; pokazano 60.

## 5. Obserwacje (dopisane ręcznie)

- **uImage:** żaden z 4 nagłówków nie ma poprawnego header CRC. Rozmiary 0xCF110700 i 0xE2530700 przekraczają rozmiar zrzutu, nazwy są nieczytelne. Wszystkie 4 trafienia leżą w regionie z kodem o wzorcu AArch32 (0x022000–0x06C000). To fałszywe trafienia magic: w zrzucie nie ma poprawnego obrazu uImage.
- **FDT (BE):** oba trafienia mają niewiarygodny totalsize i version. Bajty tuż przed i po magic (`… bd e8`, `… 2d e9`) mają ten sam wzorzec co słowa kodu AArch32 w tym regionie. Zrzut nie zawiera poprawnego device tree, dlatego nie utworzono plików `07-fdt-*.txt`.
- **Pozostałe ślady FDT:** magic w kolejności LE (`ed fe 0d d0`) występuje raz, pod 0x05A914. Ciągi `compatible` (0x07C999, 0x07CF7C, 0x07D5AB, 0x0BD99F, 0x0BD9B2) i `#address-cells` (0x077651, 0x0BB5C8) leżą w obszarach obu U-Bootów. Ciągów `realtek,rtd*` i `rtd1295` nie znaleziono.
- **Przerwanie startu:** w U-Boot 2012.07 jest ciąg „Hit Esc or Tab key to enter console mode or rescue linux” (0x0789C0) oraz „Press Esc Key” i „Press Tab Key”. W U-Boot 2015.07 jest „Hit any key to stop autoboot” (0x0B9E28). Ciągów `ctrl` i `password` nie znaleziono. `bootdelay=0` występuje w env (obie kopie) i w domyślnych ustawieniach obu U-Bootów.
- **Secure boot:** ciągi FSBL `sys_secure_type`, `secure_fsbl_*`, `secure_os_*`, `rsa_key_fw_*`, `rsa_key_tee_*`, „HWRSA timeout”, w U-Boot 2012.07 `do_RSA`, „verify hash fail”, „Signature(%s) error!”, `burn_ktee` / „write ktee key in efuse”, a pod 0x06BE40 `Verify_SHA256_hash`.
- **Redakcja:** wartości `Security_Code`, `ethaddr` i `serial` zostały zredagowane. Skrypt sprawdził, że nie występują w tym pliku.
