# Rejestr faktów i hipotez

<p><a href="../inventory.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Ostatnia aktualizacja: 2026-11-22 (wieczór), z późniejszymi zmianami statusów. Każdy wpis ma źródło i status. Przejście na `PASS`
wymaga dowodu z TEGO egzemplarza (zdjęcie, log, pomiar), nie z internetu.

## A. Urządzenie

| ID | Informacja | Źródło | Status |
|---|---|---|---|
| D-01 | Wariant: WD My Cloud Home, jednozatokowy (nie Duo) | deklaracja użytkownika („prawdopodobnie”) | NOT VERIFIED |
| D-02 | Numer modelu z etykiety (WDBVXC…/WDBCTL… itp.) | — | NOT VERIFIED (krok 0.1) |
| D-03 | Pojemność / model HDD | — | NOT VERIFIED |
| D-04 | Stan: działa na fabrycznym WD OS / był modyfikowany / nie startuje | — | NOT VERIFIED (krok 0.1) |
| D-05 | Wersja firmware WD OS | — | NOT VERIFIED |
| D-06 | Dane użytkownika na HDD: użytkownik nie traktuje ich jako krytycznych; HDD odłączony od płyty | użytkownik, 2026-11-22 | deklaracja; stan kopii NOT VERIFIED |
| D-07 | Hipoteza: WD OS przechowuje pliki pod losowymi nazwami z indeksem w bazie (nie w zwykłych folderach) | wiedza ogólna, bez źródła w repo | NOT VERIFIED (etap 6) |

## B. Płyta i układy

| ID | Informacja | Źródło | Status |
|---|---|---|---|
| H-01 | SoC Realtek RTD1295, 4× Cortex-A53 | użytkownik; zgodne z repo Fireblossom i alpine-wdmch-builder (dla jednozatokowego MCH) | NOT VERIFIED (brak zdjęcia oznaczenia SoC) |
| H-02 | RAM 1 GB | użytkownik („prawdopodobnie”); dft.wiki i alpine-builder podają 1 GB | NOT VERIFIED |
| H-03 | PCB „QSI REV C0” | użytkownik („prawdopodobnie”) | NOT VERIFIED |
| H-04 | Układ SOIC-8 z oznaczeniem podobnym do „GD25Q80”, dalej „CS16/QS16, UFU 617, AM 2123” | użytkownik, odczyt wzrokowy | NOT VERIFIED (potrzebne zdjęcie makro) |
| H-05 | Kostka SPI odpowiada jako GigaDevice GD25Q80, 1024 kB; flashrom zgłasza „GD25Q80(B)”. ID z tej grupy flashrom należy do rodziny 3,3 V (wariant 1,8 V GD25LQ80 ma inne ID) | `logs/2026-11-22/01-flashrom-probe.txt` | **PASS** (rodzina i pojemność); rewizja B vs C i surowe ID NOT VERIFIED (potrzebny przebieg `-V`) |
| H-06 | Oznaczenie J8 identyfikuje układ SPI | — | **odrzucone jako założenie**; do sprawdzenia na zdjęciu |
| H-07 | Drugi odczyt oznaczenia (z latarką): „GigaD… 25?80 CS16/QS16, UFU 617, AM 2123”; poprzedni czat sugerował GD25Q80C…, data 2021/tydz. 23 | użytkownik, 2026-11-22 (dwa różne odczyty znaku po „25”) | częściowo rozstrzygnięte przez H-05 |
| H-08 | Złącze J2 (lewy dolny róg, 4 piny, opis GND/RX/TX) = UART | poprzedni czat, ze zdjęć użytkownika (zdjęć nie ma w projekcie) | **PASS** (2026-11-28: czytelny log UART z J2, `logs/2026-11-28/`) |
| H-09 | SW1/SW2, RAM U1/U2, kody dat na złączach 2109/2142 | poprzedni czat, ze zdjęć | NOT VERIFIED (kody dat złączy nic nie mówią o wersji firmware) |

## C. Boot chain i pamięci (hipotezy z literatury)

| ID | Hipoteza | Źródło | Status |
|---|---|---|---|
| B-01 | Łańcuch: boot ROM → bootcode / BL31 → U-Boot 2015.07 (prompt `Realtek>`, komunikat `CPU : Cortex-A53 quad core - AARCH32`) → kernel+DTB z dysku SATA | Fireblossom PORTING_GUIDE §1, FLASHING.md; alpine-builder architecture.md | **PASS** (2026-11-28, `logs/2026-11-28/07-uart-analysis-original-disk.pl.md`) |
| B-02 | Gdzie fizycznie leży pierwszy etap bootloadera (SPI NOR?) — **2026-11-22: zrzut SPI zawiera FSBL Realtek (0x93282), hwsetting, U-Boot 2012.07 (0x70356, ładuje „U-Boot 64” i BL31), BL31/OP-TEE (0x9b5e8) i U-Boot 2015.07-g5a4a178 (0xb9800); środowisko U-Boot najpewniej w dwóch kopiach od 0x10000 i 0x18000. Silna przesłanka, że cały bootloader (32- i 64-bit) jest w SPI; potwierdzi log UART** | `logs/2026-11-22/05-dump-strings.txt`; wcześniej: kod WD U-Boot (`BOOT_NOR_SERIAL` + `CONFIG_BOOT_FROM_SATA`) | zawartość: PASS (ciągi w zrzucie); że wykonuje się z SPI: **PASS** (2026-11-28: FSBL czyta tabelę hwsetting/bootcode/FSBL/BL31/rescue z adresów 0x881xxxxx zgodnych z mapą zrzutu, `Factory: NOR`) |
| B-03 | Dysk ma tablicę GPT; fabrycznie 24 partycje (FW_TABLE, KERNEL_A/B/GOLD, FDT_*, AFW_*, BOOTCODE*, BL31, BL32, CONFIG, SYSTEM_A/B, CACHE, DATA, SWAP, DISKVOLUME1) | WD U-Boot `cmd_rtkgpt.c` (`fill_GPT_PTES_V3`) cytowany przez Fireblossom; dft.wiki (24 partycje) | **PASS** (2026-11-28: GPT v3, `sda1..sda24`) |
| B-04 | Wybór slotu: plik `bootConfig` (16 B, np. `0:F:0:;`) na partycji CONFIG (FAT32); bootState 5 = GOLD | Fireblossom PORTING_GUIDE §1.6 | mechanizm **PASS** (2026-11-28: `bootConfig` 16 B z partycji CONFIG → `BOOT_STATE_NO_OTA`); znaczenie pól NOT VERIFIED |
| B-05 | GOLD = obraz recovery Android 6.0.1, który przy KAŻDYM starcie robi reset fabryczny (`do_reset.sh`, `mke2fs -E discard`) | Fireblossom (zdarzenie z 2026-07-27 na ich egzemplarzu) | NOT VERIFIED, ale traktujemy jako **realne zagrożenie** |
| B-06 | U-Boot nie ma automatycznego rollbacku slotu | Fireblossom (analiza źródeł U-Boot) | NOT VERIFIED |
| B-07 | Przytrzymanie RESET przy włączaniu uruchamia ładowanie plików ratunkowych z pendrive FAT32 (`sata.uImage`, `rescue.sata.dtb`, `rescue.root.sata.cpio.gz_pad.img`) | adam-gaia, dft.wiki, alpine-builder (zgodnie) | **PASS** (2026-11-29: `logs/2026-11-29/01-usb-rescue-and-debian-slot-b.pl.md`, R-02) |
| B-08 | Sprzeczność: alpine-builder twierdzi, że U-Boot „nie umie bootować z wewnętrznego SATA”; Fireblossom bootuje slot B z sektorów SATA | porównanie źródeł | 2026-11-28: U-Boot 32 czyta GPT i FAT z wewnętrznego SATA (`bootConfig` na partycji 18) — odczyt SATA działa (PASS); ładowanie kernela z SATA **PASS** (log z oryginalnym dyskiem) |

## C2. Zawartość SPI NOR (zrzut SHA-256 4088aa67…d80a, 3 identyczne odczyty)

| ID | Obserwacja | Dowód | Status |
|---|---|---|---|
| S-01 | Pełny odczyt 1 048 576 B ×3, identyczne SHA-256 | `dumps/SHA256SUMS`, logi 02–04 | PASS |
| S-02 | Ciąg cmdline `earlycon=uart8250,mmio32,0x98007800 console=ttyS0,115200 … androidboot.hardware=monarch` | strings 0x71345 | PASS (ciąg istnieje); potwierdza wariant „monarch” = jednozatokowy |
| S-03 | Wersja buildu `jenkins-MyCloudAndroid-5_0_4-QA-monarch-102` | strings 0x7d078 | PASS (ciąg istnieje); czy to wersja bootloadera czy całego firmware — NOT VERIFIED |
| S-04 | Ciągi `burn_ktee`, `write ktee key in efuse`, `fsbl_main: sys_secure_type` — mechanizm kluczy w eFuse / secure boot | strings 0x795ee, 0x96fd8 | 2026-11-28: `sys_secure_type = 0x0000BEEE`, `sys_boot_enc = 0`, rozmiary kluczy RSA = 0 (PASS, odczyt). Czy secure boot wymuszony: NOT VERIFIED, przesłanki wskazują, że nie (`logs/2026-11-28/02-uart-analysis.pl.md`) |
| S-05 | Ciąg `11720412623` w nagłówkach tar i w 0x7d2b8 | `06-spi-map.pl.md` §6; ósemkowo = 1329730963 = 2012-02-20 09:42:43 UTC (przeliczone niezależnie) | **PASS: to pole mtime tar i stała w kodzie U-Boot, nie identyfikator egzemplarza** |
| S-06 | 0x10000 i 0x18000: dwie kopie archiwum tar z `tmp/factory/env.txt` (0x2000 B, CRC32 OK, wariant bez bajtu flagi); kopie różnią się tylko `cbr`/`nbr` (+ CRC, suma tar) | `06-spi-map.pl.md` §5 | PASS |
| S-07 | Fabryczne env w SPI zawiera m.in. `bootcmd=bootr`, `bootdelay=0`, `bootstate=3`, `cbr=A`, `nbr=A`, `bna=0`, `gpt_ver=3`, `ver=4.2.2`, nazwy plików rescue z USB, adresy ładowania kernel 0x03000000 / DTB 0x01F00000 / rootfs 0x02200000; `serial`, `ethaddr`, `Security_Code` obecne (zredagowane) | `06-spi-map.pl.md` §5 | PASS (wartości z kopii @0x10400). Uwaga: Fireblossom opisuje wybór slotu przez plik `bootConfig` na dysku (B-04) — tu te same pola są też w env SPI; relacja między nimi NOT VERIFIED |
| S-09 | 4 trafienia uImage i 2 trafienia FDT z mapy to **fałszywe dopasowania** w kodzie AArch32 (złe CRC, absurdalne rozmiary). Zrzut SPI **nie zawiera** device tree ani obrazu uImage | `07-spi-deep.pl.md` §1–2 | PASS (hipoteza o DTB w SPI: FAIL) |
| S-10 | Przerwanie startu: U-Boot 2012.07 ma „Hit Esc or Tab key to enter console mode or rescue linux: %2d” (0x0789C0); U-Boot 2015.07 „Hit any key to stop autoboot” (0x0B9E28); `bootdelay=0` w env i domyślnych env obu U-Bootów; brak haseł konsoli w ciągach | `07-spi-deep.pl.md` §3 | PASS (ciągi); 2026-11-28: komunikat wypisywany z licznikiem `0` (PASS); czy da się przerwać — NOT VERIFIED (nie testowano) |
| S-11 | Kod weryfikacji podpisów: FSBL `sys_secure_type`, `rsa_key_fw_*`, `rsa_key_tee_*`, „hwset verify fail”; U-Boot 2012.07 `do_RSA`, „verify hash fail”, „Signature(%s) error!”, `Verify_SHA256_hash` | `07-spi-deep.pl.md` §4 | PASS (kod obecny); **czy secure boot jest włączony — NOT VERIFIED**, zob. S-04 (0xBEEE) |
| S-13 | 2026-11-28: naciśnięcie Enter w konsoli UART → `/bin/login` `Password:` (tty ttyS0). Konsola fabryczna pod hasłem; hasła nie zgadywano | zrzut ekranu PuTTY (u użytkownika) | PASS (obserwacja) |
| S-12 | 2026-11-28: SPI po teście z dyskiem zapasowym różni się od fabrycznego o 9 B w env 0x18000 (seq 0x5F→0x61, `cbr`/`nbr` B→A). Seq większy = kopia obowiązująca; efektywnie `cbr=A`, `nbr=A`, `bootstate=3` bez zmian | `logs/2026-11-28/05-spi-after-disk-test.pl.md` | PASS |
| S-08 | Układ: 0x22000–0x6C000 kod AArch32 (fałszywe trafienia uImage/FDT, zob. S-09), 0x6C000–0x8A000 U-Boot 2012.07, 0x8A000–0x9A000 AArch64 + FSBL/hwsetting, 0x9A000–0xA0000 BL31/OP-TEE, 0xA0000–0xC5000 U-Boot 2015.07 (64-bit), 0xC5000–0x100000 puste (236 KiB) | `06-spi-map.pl.md` §1–4 | PASS (obserwacja); funkcje regionów NOT VERIFIED |

## D. UART

| ID | Informacja | Źródło | Status |
|---|---|---|---|
| U-01 | 115200 8N1, wejście do U-Boot klawiszem Esc/Tab | Fireblossom FLASHING.md | 115200 8N1: **PASS** (2026-11-28); Esc/Tab: komunikat jest, licznik 0, NOT VERIFIED |
| U-02 | Lokalizacja padów UART, pinout i poziom napięcia | **brak w analizowanych źródłach** | J2 (GND/RX/TX) z adapterem 3,3 V: **PASS** (log czytelny); napięcie TX płyty multimetrem: NOT VERIFIED |
| U-03 | Bez dysku płyta restartuje się co ok. 3,6 s (`link fail, power off sata & reset`) | `logs/2026-11-28/01-uart-boot-no-disk.log` | PASS |
| U-05 | **Z dyskiem bez systemu WD bootloader sam zapisuje GPT na dysk i env do SPI (0x18000)** — każdy test z nowym dyskiem zmienia SPI | `logs/2026-11-28/03-uart-boot-spare-disk.log` | PASS (obserwacja) |
| U-04 | U-Boot 32 `4.2.2`, `Board: Realtek QA Board`, `DRAM: 256 MiB` (źródła: 1 GB, wyjaśnione w O-07), Ethernet r8168 | jw. | PASS (odczyt) |

## E. Wyposażenie użytkownika

| ID | Element | Status |
|---|---|---|
| T-01 | Klips SOIC-8 z taśmą 8-żyłową (czerwony pasek = pin 1), wtyk 2×4 + zielona przejściówka do ZIF | posiadany wg opisu i zdjęć z poprzedniego czatu; NOT VERIFIED |
| T-02 | Programator CH341A, czarna wersja, USB 1A86:5512, sterownik WinUSB (Zadig 2.9) | widoczny i działa (PASS); **napięcia VCC i linii danych nadal NIE zmierzone** (D-002) |
| T-07 | flashrom v1.8.0 (MSYS2 UCRT64) na Windows | PASS |
| T-02b | CH341A, oznaczenia (zdjęcie właściciela, nieopublikowane): górny rząd CLK, CS, MOSI, MISO, GND, 3.3V, 5V; dolny rząd 1-2-3 (1–2 programowanie, 2–3 TTL), TXD, RXD, GND, 5V. Brak przełącznika poziomu logiki | PASS (zdjęcie); tryb UART (jumper 2–3): **TXD ≈ 5 V, RXD ≈ 5 V** (pomiar właściciela 2026-11-22, DCV 20; masa przez gniazdo 10ADC z powodu uszkodzonego COM, zweryfikowane baterią) — PASS. Wniosek: TXD nigdy do płyty; RXD tylko przez diodę/rezystor albo adapter 3,3 V |
| T-02c | CH341A w trybie UART widoczny jako `USB-SERIAL CH341A (COM5)`, VID_1A86&PID_5523, sterownik WCH CH341SER_A64 (oem23.inf) już zainstalowany | PASS (odczyt PnP 2026-11-22) |
| T-02a | Adapter 1,8 V (zielona płytka z ZIF i regulatorem) | posiadany; na razie nieużywany |
| T-06 | Komputer: Windows x64 | potwierdzone z połączonego urządzenia; PASS |
| T-03 | Adapter USB-UART 3,3 V | **brak** (2026-11-22), później kupiony (Waveshare USB-TTL, zworka 3V3; używany od 2026-11-28) |
| T-04 | Multimetr | NOT VERIFIED (krok 0.1) |
| T-05 | Komputer z Linuxem i miejsce na kopię HDD | WSL na PC właściciela użyty do kopii partycji (2026-11-29) |
