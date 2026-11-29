# Log UART: start z zapasowym dyskiem (2026-11-28)

<p><a href="04-uart-analysis-spare-disk.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Źródło: `03-uart-boot-spare-disk.log` (PuTTY, COM6, 115200 8N1, tylko odbiór).

## Warunki

- Zamiast oryginalnego dysku podłączony zapasowy dysk SATA: WDC WD3200BEKX-60B7WT0 (320 GB), bez systemu WD.
  Numer seryjny zredagowany. Bez kabla sieciowego, bez przycisku RESET, nic nie wpisywano.
- Oryginał logu poza repo (na PC właściciela), zapis częściowy w trakcie pracy płytki
  (6144 B, SHA-256 `d2f7012bac6ebb2a16c0c02e8456557d6cd0a9dc20cf0419add7bea6206aa838`).

## Fakty (PASS, z tego egzemplarza)

| # | Obserwacja |
|---|---|
| Z-01 | FSBL i U-Boot 32 jak w logu bez dysku (`sys_secure_type = 0x0000BEEE`, `4.2.2`) |
| Z-02 | SATA działa: `AHCI 0001.0301 32 slots 2 ports`, dysk rozpoznany (model, firmware, 625142448 sektorów) |
| Z-03 | Brak ochronnego MBR GPT (`failed to 0xEE type in MBR`), `gpt_ver = 3` z env |
| Z-04 | Szuka pliku `bootConfig` na partycji 18 (FAT): brak → `Unknown bootState(6), boot CBR` (B-04 potwierdzone co do mechanizmu) |
| Z-05 | `LOAD NORMAL FW TABLE(2)` → `rtk_plat_prepare_fw_image_from_SATA:Signature() error!` |
| Z-06 | Przechodzi do `boot_rescue_from_usb`: szuka `wd_uboot.bin` i `rescue.sata.dtb` na USB (B-07 częściowo) |
| Z-07 | **Zapis na dysk bez pytania:** `rtkgpt_gen` tworzy nowy MBR, GPT, zapasowy nagłówek GPT i 32 sektory PTE (`ret val = OK`) |
| Z-08 | **Zapis do SPI bez pytania:** `Saving Environment to FACTORY` → `Save to SPI (spi addr#:0x88118000, total length:0x2600)`, `seq#:0x61, pp:1` (czyli druga kopia env, offset 0x18000; wcześniej seq 0x60, pp 0) |
| Z-09 | Następnie start z sieci (`BOOTP broadcast 1..5`), bez kabla |

## Skutki

- SPI NOR **zmienione** względem zrzutu z 2026-11-22 (obszar 0x18000–0x1A600). Kopia fabryczna jest
  (`dumps/SHA256SUMS`, 3 identyczne odczyty), więc stan da się przywrócić programatorem.
- Dysk zapasowy: nadpisane sektory 0–33 i ostatni sektor (tablica partycji). Dane dalej w sektorach mogą być do odzyskania.
- B-08: U-Boot 32 sam obsługuje SATA (GPT, FAT, bootConfig) — odczyt z wewnętrznego SATA działa.

## Hipotezy (NOT VERIFIED)

- Przy dysku bez tablicy FW płytka „instaluje” układ partycji WD (`rtkgpt_gen`) i zapisuje env, przygotowując
  instalację z USB/sieci. Przy oryginalnym, sprawnym dysku ta ścieżka nie powinna się uruchomić.
- `Signature()` w Z-05 to najpewniej sprawdzenie znacznika tabeli FW, nie podpisu kryptograficznego.

## Następny krok

Odczyt SPI CH341A (tylko odczyt, 3×) i porównanie z kopią z 2026-11-22: które zmienne env się zmieniły
(`bootstate`, `cbr`, `nbr`?). Dopiero potem decyzja o oryginalnym dysku.
