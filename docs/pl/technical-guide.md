# Przewodnik techniczny

<p><a href="../technical-guide.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Jak startuje jednozatokowy WD My Cloud Home i gdzie co leży, według pomiarów na jednym egzemplarzu
(dowody w `logs/` i `docs/pl/inventory.md`). Na innych egzemplarzach i wersjach firmware wartości mogą się różnić.

## Łańcuch startu

1. Boot ROM w RTD1295 czyta **SPI NOR** (GigaDevice GD25Q80, 1 MiB).
2. FSBL Realtek i hwsetting działają z SPI (`sys_secure_type = 0x0000BEEE`, brak kluczy RSA w nagłówku, więc sprawdzanie
   podpisów najpewniej nie jest wymuszone).
3. **U-Boot 32-bit 4.2.2** (w SPI) uruchamia SATA, czyta GPT, plik `bootConfig` na partycji CONFIG i tabelę FW
   na partycji 1, potem ładuje z dysku kernel, DTB i rootfs.
4. **U-Boot 2015.07 64-bit + BL31/OP-TEE** (też w SPI, obszar „rescue”) przejmują start i uruchamiają kernel.
5. System fabryczny: Linux 4.9.330 (WD OS na bazie Androida). Ten projekt: Linux 6.18.40 + Debian 13 ze slotu B.

Przytrzymanie RESET przy włączaniu sprawia, że U-Boot 32 ładuje `sata.uImage`, `rescue.sata.dtb` i `rescue.root.sata.cpio.gz_pad.img`
z pendrive FAT32. Drugi U-Boot gubi potem DTB i initrd; działający przepis ręczny jest w
[raporcie z instalacji Debiana](../../logs/2026-11-29/01-usb-rescue-and-debian-slot-b.pl.md).

## Układ SPI NOR

| Zakres | Zawartość |
|---|---|
| 0x000000–0x010000 | 8 bajtów danych, reszta 0xFF |
| 0x010000, 0x018000 | dwie kopie env U-Boota jako archiwum tar `tmp/factory/env.txt` (CRC32, licznik `seq`; wygrywa wyższy `seq`) |
| 0x020000–0x022000 | nagłówki hwsetting |
| 0x022000–0x06C000 | kod AArch32 |
| 0x06C000–0x08A000 | ciągi U-Boot 2012.07 (etap 32-bitowy, przedstawia się jako 4.2.2) |
| 0x08A000–0x0A0000 | kod AArch64, FSBL, BL31/OP-TEE |
| 0x0A0000–0x0C5000 | U-Boot 2015.07 (64-bit) |
| 0x0C5000–0x100000 | puste (236 KiB) |

Env zawiera `serial`, `ethaddr` i `Security_Code`: nigdy nie publikuj surowych zrzutów.

## Układ dysku

GPT v3 z 24 partycjami. Numery sektorów to LBA po 512 B z analizowanego dysku 4 TB.

| # | Nazwa | Zastosowanie |
|---|---|---|
| 1 | FW_TABLE | tabela FW pod LBA 0x22 (8192 B): który obraz gdzie dla slotów A/B/GOLD |
| 2–17 | KERNEL_*, ROOTFS_*, FDT_*, AFW_*, BOOTCODE*, BL31, BL32 | obrazy dla slotów A/B/GOLD (6 i 8 poniżej to te ze slotu B użyte tutaj) |
| 6 | FDT_B | LBA 200704 (0x31000): DTB dla slotu B |
| 8 | KERNEL_B | LBA 210944 (0x33800): obraz kernela dla slotu B |
| 18 | CONFIG (vfat) | `bootConfig` (16 B) wybiera stan startu i slot |
| 19–22 | SYSTEM_A/B, CACHE, DATA | fabryczny system WD |
| 23 | SWAP | 2 GiB, używany jako swap Debiana |
| 24 | DISKVOLUME1 | 3,6 TiB; tu sformatowany jako ext4 `debian-root` |

## Tabela FW i bootConfig

- Tabela FW zaczyna się od `VERONA__`; suma nagłówka u16 pod offsetem 8 = suma bajtów od 0x0A do końca.
- Każdy wpis: bajt typu, adres ładowania (u32 pod +6), offset na dysku w bajtach (u32 pod +10), długość, długość z dopełnieniem
  i 32-bitowa suma addytywna (trzy u32 od +14). Wpisy slotu B: 0x1A0 (typ 0x03, DTB → 0x01F00000, LBA 0x31000) i
  0x260 (typ 0x2B, kernel → 0x03000000, LBA 0x33800).
- `tools/patch_fwtable.py` zmienia tylko te dwa wpisy i sumę nagłówka, a każdą inną różnicę odrzuca.
- Zaobserwowane i używane stany `bootConfig`: `0:F:0:;` zwykły start fabryczny; `2:B:1:;` próbny start slotu B (trwały, bez zapisu do SPI);
  `3:B:0:;` zatwierdzenie (zapisuje `cbr` do env w SPI, unikamy); **`5:…` = GOLD = reset fabryczny z formatowaniem dysku, nigdy**.
  U-Boot nie ma automatycznego powrotu.

## Uwagi o kernelu i systemie

- Kernel: Fireblossom `wd-mch-kernel` 6.18.40-r7; Image, DTB i tabela FW to jeden nierozłączny zestaw.
- W kernelu ratunkowym z USB potrzebne jest `CONFIG_IRQ_RTD129X_MUX=y`: rodzicem przerwania UART jest mux IRQ RTD129x,
  bez niego nie ma konsoli, a `/init` kończy się błędem.
- Initramfs szuka roota Debiana po `/etc/debian_version` na urządzeniach md, potem na ext4 `sda19–24`, `sda9`.
- Brak `poweroff` (brak PSCI); wyłączanie przez `sync` i odłączenie zasilania. RTC nie trzyma czasu; potrzebny NTP.
- 1 GB RAM: sterownik r8169 przy dużym zapisie może nie dostać pamięci atomowej; zostaw `vm.min_free_kbytes=65536` i małe
  limity dirty (`/etc/sysctl.d/90-nas-wd.conf`).

## Narzędzia

| Narzędzie | Co robi |
|---|---|
| `tools/check_no_dumps.py` | zwraca FAIL, jeśli Git śledzi jakikolwiek zrzut lub obraz dysku |
| `tools/spi_map.py` | mapa regionów zrzutu SPI offline, test CRC env, redakcja identyfikatorów |
| `tools/spi_deep.py` | sprawdzenie nagłówków uImage/FDT, ciągi przerywania startu i secure boot |
| `tools/patch_fwtable.py` | zmienia wpisy slotu B w Twojej własnej tabeli FW pod kernel i DTB r7 |
