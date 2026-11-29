# Start z USB, poprawka kernela i Debian 13 w slocie B (2026-11-29)

<p><a href="01-usb-rescue-and-debian-slot-b.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Źródła: logi UART `uart-boot-05..08.log` (Tera Term/PuTTY, COM6, 115200 8N1) na PC właściciela,
poza repo. W tym dokumencie pominięto numer seryjny, MAC i `Security_Code` z env U-Boota.

## Wyniki

| # | Krok | Status | Dowód |
|---|---|---|---|
| R-01 | Build obrazu alpine-wdmch-builder w WSL (kernel 6.18.52 monarch, Alpine rootfs) | PASS | `make validate` 3× PASSED, initrd = 4194304 B |
| R-02 | Pendrive FAT32 + `norescue`, RESET przy starcie → U-Boot 32 czyta 3 pliki z USB | PASS | `uart-boot-05`: dtb→0x01F00000, Image→0x03000000, initrd→0x02200000 |
| R-03 | Drugi U-Boot (2015.07, 64-bit, z SPI) startuje kernel z USB | FAIL | `Did not find a cmdline FDT`; `bootcmd=bootr`; obszary DTB i initrd nadpisane, kernel przetrwał |
| R-04 | Ręczny start: DTB i initrd przez UART (`loady`), `fdt chosen`, `booti` | PASS | kernel startuje (`uart-boot-06`) |
| R-05 | Konsola i `/init` w obrazie ratunkowym | FAIL → PASS | przyczyna: `CONFIG_IRQ_RTD129X_MUX` wyłączone; po włączeniu `ttyS0 at MMIO 0x98007800 (irq = 34)`, powłoka `~ #` (`uart-boot-07`) |
| R-06 | Kopia partycji 1–23 oryginalnego dysku (tylko odczyt) | PASS | 7,07 GB + SHA256SUMS poza repo, na PC właściciela |
| R-07 | Debian 13.8 arm64 (debootstrap w WSL) na `sda24`, kernel Fireblossom r7 w slocie B, `bootConfig` = `2:B:1:;` | PASS | odczyt kontrolny po zapisie: p6 = `a12d22c9…`, p8 = `0cf1cbe9…`, p1 = `b8a2c36b…` |
| R-08 | Samodzielny start z dysku (bez USB, bez RESET) | PASS | `uart-boot-08`: `BOOT_STATE_OTA_TRIGGERED` → `Setting bootargs to B` → Linux 6.18.40 → `Debian-like rootfs detected on /dev/sda24` → `nas-wd login:` |
| R-09 | Sieć i SSH | PASS | po podłączeniu kabla: eth0 UP (DHCP), logowanie kluczem, internet OK, `systemctl --failed` = 0 |
| R-10 | Zegar (NTP) | PASS | `systemd-timesyncd`: „Initial clock synchronization” z routera, strefa czasowa właściciela (brak dbus, `timedatectl` nie działa) |
| R-11 | Samba | PASS | jeden udział w `/srv/samba/` (+ podkatalog na kopie), jeden użytkownik bez powłoki, min. SMB2; `net use` z Windows OK |
| R-12 | Stały adres + restart | PASS | `/etc/network/interfaces` static, `auto eth0`; po restarcie NAS wraca sam w ok. 40 s na stały adres, Samba/SSH/NTP/swap OK; pasująca rezerwacja na routerze |
| R-13 | Backup hypervisora na NAS | NOT VERIFIED | czeka na nocne zadanie kopii |
| R-14 | Stabilność sieci przy dużym zapisie | FAIL | r8169 `page allocation failure … GFP_ATOMIC` w `__netdev_alloc_skb` (1 GB RAM). Poprawka: `vm.min_free_kbytes=65536`, `vm.dirty_background_bytes=16M`, `vm.dirty_bytes=64M` w `/etc/sysctl.d/90-nas-wd.conf` (aktywne: PASS; po restarcie i przy dużym kopiowaniu: NOT VERIFIED) |

## Ustalenia techniczne

- Drugi U-Boot nie ma `usb`/`fatload`, ma `loady`, `fdt`, `booti`, `md`. `booti` przenosi Image na
  `0x200000` (text_offset) o rozmiarze ok. 40 MiB, więc dodatkowe pliki trzeba ładować wyżej:
  `loady 0x06000000` (DTB), `loady 0x06100000` (initrd), `fdt addr 0x06000000; fdt resize;
  fdt chosen 0x06100000 0x06500000; booti 0x03000000 - 0x06000000`.
- Builder: pakował stary `build/kernel/Image.unpatched`; poprawka w `kernel/build-kernel.sh` (kopiowanie
  świeżego Image przy każdym buildzie). W `rootfs/build-rootfs.sh` podbite piny APK (musl r12,
  zlib 1.4-r0, apk-tools-static 2.14.13-r0) i dodane `skalibs-libs` (brak `libskarnet.so.2.14` blokował
  dropbear). Ubuntu 26.04: `qemu-user-binfmt` zamiast `qemu-user-static`. Zmiany lokalne w WSL, bez commita.
- Układ dysku (GPT, sektory): p1 FW_TABLE 34, p6 FDT_B 200704, p8 KERNEL_B 210944 (0x33800),
  p18 CONFIG (vfat, `bootConfig`), p19–22 ext4 WD, p24 DISKVOLUME1 3,6 TiB. Zgodny z oczekiwaniami Fireblossom r7.
- `fw_table` z pakietu r7 pochodzi z innego układu (4PDA). Użyto własnej tabeli z dysku i zmieniono tylko
  wpisy slotu B (0x1A0 RESCUE_DT, 0x260 RESCUE_KERNEL) oraz sumę nagłówka: `tools/patch_fwtable.py`
  (test tożsamości na tabeli r7: wynik identyczny bajt w bajt).
- `bootConfig` `2:B:1:;` (próba slotu B) zamiast `3:B:0:;`: stan 3 zapisuje `cbr` do env w SPI. Stan 5 (GOLD) zakazany.

## Powrót

Oryginalne `fw_table`, `bootConfig` i partycje 1–23 są w kopii (R-06). Powrót do systemu WD:
zapis `fw_table-stock.bin` na p1 i `bootConfig` = `0:F:0:;` (dane WD na p24 zostały świadomie usunięte,
kopia plików użytkownika wykonana 2026-11-28).

## Następne kroki

1. Potwierdzić, że ustawienia `vm.*` z R-14 działają po restarcie i przy dużym kopiowaniu.
2. Sprawdzić nocny backup hypervisora (R-13).
3. Samba skonfigurowana ręcznie (kopia `smb.conf.orig`); opcjonalnie przenieść konfigurację do narzędzia zarządzania konfiguracją właściciela.
4. Swap `/dev/sda23` (2 GiB) włączony w `/etc/fstab` po UUID.
