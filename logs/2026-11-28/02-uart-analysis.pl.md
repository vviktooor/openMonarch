# Log UART: start bez dysku (2026-11-28)

<p><a href="02-uart-analysis.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Źródło: `01-uart-boot-no-disk.log` (PuTTY, COM6, 115200 8N1, tylko odbiór; nic nie wpisywano).

## Warunki

- Adapter Waveshare USB-TTL, zworka 3V3; połączenia GND, RX, TX do J2 płyty.
- Zasilanie: oryginalny zasilacz. **Dysk odłączony.**
- Plik oryginalny (poza repo, na PC właściciela): 194 923 B,
  SHA-256 `d4c0f2747c8eb7193eb9a79aec071fdf8f2852ab3480cb0a413ef0c5a92ba491`.
- Wersja w repo: usunięte bajty NUL i CR, ciągi bajtów 0x80–0xFF (szum linii przy restarcie i wyłączeniu
  zasilania) zastąpione znacznikiem `<N B 0x80-0xFF: szum linii>`. Treść tekstowa bez zmian.
- Zapis od 17:15:42 (czas lokalny PC) do ok. 17:20 → 74 identyczne przebiegi startu, ok. 3,6 s każdy.

## Fakty (PASS, z tego egzemplarza)

| # | Obserwacja | Linia logu |
|---|---|---|
| L-01 | UART działa na 115200 8N1, czytelny tekst | cały log |
| L-02 | FSBL: `sys_secure_type = 0x0000BEEE`, `sys_boot_type = 0x00000001`, `sys_boot_enc = 0x00000000`, `sys_bisr_done = 0x00000000` | `fsbl_main:` |
| L-03 | Rozmiary w nagłówku: `sys_secure_os_size`, `sys_rsa_key_fw_size`, `sys_rsa_key_tee_size` = 0 | `sys_*_size` |
| L-04 | Tabela bootloadera w SPI (adresy 0x881xxxxx). Po odjęciu bazy 0x88100000: hwsetting 0x20800–0x20E80, bootcode 0x20E80–0x884A0, FSBL 0x884A0–0x98FC0, BL31 0x98FC0–0x9E020, rescue 0x9E020–0xC43A0 | `*_blk_no`, `*_total_size` |
| L-05 | Bootcode: `isGolden: 00000001`, ładowany do DDR 0x00020000, „sha256 Fw” | `fwInfo->*` |
| L-06 | U-Boot 32-bit: wersja `4.2.2`, `CPU : Cortex-A53 quad core - AARCH32`, `Board: Realtek QA Board`, `DRAM: 256 MiB` | po `64b` |
| L-07 | SPI: `nor flash id [0x00c84014]`, `GD25Q80C_08Mbit`, `max capacity 0x00100000` | `spi type name` |
| L-08 | `Factory: NOR`, `pp:0, seq#:0x60, size:0x2400`; brak `tmp/factory/000BootParam.h` i `tmp/factory/recovery` | `Factory:` |
| L-09 | Sieć: `Realtek PCIe GBE Family Controller mcfg = 0024`, `r8168#0` | `Net:` |
| L-10 | Okno przerwania: `Hit Esc or Tab key to enter console mode or rescue linux:  0` (licznik 0 s) | `Hit Esc` |
| L-11 | Bez dysku: `start link port 0` → `link fail, power off sata & reset` → restart. Pętla, nie dochodzi do U-Boot 64 ani kernela | koniec przebiegu |

## Interpretacja (hipotezy)

- **Secure boot (S-04/S-11):** wartość `0xBEEE` nie jest opisana w żadnym przeanalizowanym źródle.
  Brak kluczy RSA (rozmiary 0), brak szyfrowania (`sys_boot_enc = 0`) i brak TEE OS w nagłówku sugerują,
  że weryfikacja podpisów **nie jest wymuszona**. Status: NOT VERIFIED (przesłanka, nie dowód).
- **B-02:** granice z L-04 zgadzają się z mapą zrzutu (`../2026-11-22/06-spi-map.pl.md`, `07-spi-deep.pl.md`):
  FSBL @0x93282 w 0x884A0–0x98FC0, BL31/OP-TEE w 0x98FC0–0x9E020, U-Boot 2015.07 w obszarze „rescue”
  0x9E020–0xC43A0, 0xC5000+ puste. Baza 0x88100000 = wniosek z tej zgodności.
- **DRAM 256 MiB:** źródła podają 1 GB. Prawdopodobnie U-Boot 32 mapuje tylko część pamięci. NOT VERIFIED.
- **„Golden” bootcode (L-05)** to kopia bootloadera w SPI, nie slot GOLD systemu na dysku (B-05).
- **Okno Esc/Tab (S-10):** komunikat istnieje, ale licznik = 0. Czy klawisz wysłany zawczasu zadziała — NOT VERIFIED
  i celowo nie testowane (bez zgody na interakcję).
- **B-08:** nierozstrzygnięte; bez dysku start kończy się przed wyborem slotu.

## Następny krok

Ten sam pasywny log z **podłączonym oryginalnym dyskiem** (bez przycisku RESET, bez klawiszy w PuTTY).
Pokaże U-Boot 64, wybór slotu (A/B), ładowanie kernela i DTB z SATA.
