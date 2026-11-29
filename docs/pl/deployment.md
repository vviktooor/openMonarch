# Wdrożenie: Debian 13 na WD My Cloud Home

<p><a href="../deployment.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Droga, która zadziałała na jednym egzemplarzu jednozatokowym 2026-11-29 (tam PASS, nigdzie indziej NOT VERIFIED).
Dowody: [raport z instalacji Debiana](../../logs/2026-11-29/01-usb-rescue-and-debian-slot-b.pl.md). Tło: [przewodnik techniczny](technical-guide.md).

**Ta droga kasuje partycję danych WD i zmienia konfigurację startu na dysku.** Najpierw wykonaj wszystkie kopie.
Nigdy nie wpisuj do `bootConfig` stanu `5` (GOLD, reset fabryczny z formatowaniem) ani `3` (zapisuje env w SPI) i nigdy
nie uruchamiaj `saveenv` w U-Boocie.

## Wymagania

- WD My Cloud Home **jednozatokowy** z oryginalnym dyskiem. Nie dla wersji Duo.
- PC z Linuxem albo Windows + WSL 2, adapter SATA-USB (albo wolny port SATA) i miejsce na kopie.
- Adapter USB-UART 3,3 V na złączu J2 (GND, RX, TX; 115200 8N1) do podglądu pierwszego startu. Bardzo zalecany.
- Wydanie Fireblossom `wd-mch-kernel` `6.18.40-r7`: `Image-6.18.40-mch`, `mch.dtb` (używane jako jeden zestaw).
- `debootstrap` i `qemu-user-binfmt` (albo `qemu-user-static`) na PC do zbudowania rootfs arm64.

## Kopie zapasowe

1. Skopiuj swoje pliki z NAS przez SMB, póki działa system WD, i sprawdź kopię (liczba plików i bajtów).
2. Wyłącz NAS, wyjmij dysk i podłącz go do PC. Na Windows: `wsl --mount \\.\PHYSICALDRIVEn --bare`.
3. Ustaw dysk tylko do odczytu i zrób obrazy partycji 1–23 z sumami:
   ```bash
   sudo blockdev --setro /dev/sdX
   for n in $(seq 1 23); do sudo dd if=/dev/sdX$n of=p$n.img bs=4M status=progress; done
   sudo dd if=/dev/sdX of=fw_table-stock.bin bs=512 skip=$((0x22)) count=16
   sha256sum p*.img fw_table-stock.bin > SHA256SUMS
   ```
4. Skopiuj też `bootConfig` z partycji 18 (vfat). Wszystko trzymaj poza Gitem i poza NAS-em.

## Instalacja

1. Zbuduj rootfs na PC: `sudo debootstrap --arch=arm64 trixie rootfs http://deb.debian.org/debian`.
   W chroot: ustaw hasło roota, nazwę hosta, zainstaluj `openssh-server ifupdown systemd-timesyncd`, dodaj swój klucz SSH,
   `/etc/fstab` z `LABEL=debian-root / ext4 defaults,noatime 0 1`, a w `/etc/network/interfaces`
   `allow-hotplug eth0` + `iface eth0 inet dhcp` (przy `auto eth0` start czeka minutami, gdy nie ma kabla).
2. Przełącz dysk na zapis (`sudo blockdev --setrw /dev/sdX`). Od tej chwili każdy krok zapisuje.
3. Partycja danych: `sudo mkfs.ext4 -L debian-root /dev/sdX24` (**kasuje dane WD**), zamontuj ją i rozpakuj rootfs.
4. Obrazy slotu B, w tej kolejności, każdy sprawdzony odczytem i porównaniem SHA-256:
   ```bash
   sudo dd if=mch.dtb of=/dev/sdX bs=512 seek=$((0x31000)) conv=fsync
   sudo dd if=Image-6.18.40-mch of=/dev/sdX bs=512 seek=$((0x33800)) conv=fsync
   ```
5. Tabela FW na końcu: `python3 tools/patch_fwtable.py fw_table-stock.bin Image-6.18.40-mch mch.dtb fw_table-b.bin`, potem
   `sudo dd if=fw_table-b.bin of=/dev/sdX bs=512 seek=$((0x22)) conv=fsync`. Nie używaj `fw_table.bin` z pakietu r7:
   pochodzi z innego układu dysku.
6. Zamontuj partycję 18, zachowaj kopię `bootConfig` i wpisz do niego `2:B:1:;`. Najpierw obejrzyj oryginał przez `xxd`
   i zachowaj tę samą długość 16 bajtów i dopełnienie.
7. `sync`, odłącz dysk, włóż go z powrotem do NAS-a.

## Weryfikacja

- UART pokazuje `BOOT_STATE_OTA_TRIGGERED` → `Setting bootargs to B` → `Linux version 6.18.40` →
  `Debian-like rootfs detected on /dev/sda24` → ekran logowania.
- Z kablem sieciowym: SSH Twoim kluczem działa, `systemctl --failed` nic nie pokazuje, czas się synchronizuje.
- Potem skonfiguruj NAS jak w [instrukcji użytkownika](user-guide.md).

## Powrót

- Powrót do slotu A z systemem fabrycznym: zapisz `fw_table-stock.bin` pod LBA 0x22 i przywróć oryginalny `bootConfig`
  (`0:F:0:;` na tym egzemplarzu). Danych WD z partycji 24 już nie ma; pliki przywróć z kopii.
- Uszkodzone obrazy slotu B: przywróć partycje 6 i 8 z `p6.img` i `p8.img`.
- Ta droga nigdy nie zapisuje SPI. Gdyby jednak do tego doszło, przywróć je z własnego zrzutu SPI przez CH341A.
