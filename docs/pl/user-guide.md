# Instrukcja użytkownika: NAS na Debianie 13

<p><a href="../user-guide.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Codzienna obsługa WD My Cloud Home z Debianem 13 w slocie B, zainstalowanym według
[instrukcji wdrożenia](deployment.md). Nazwy w nawiasach ostrych oznaczają Twoje własne wartości: `<ip-nas>`, `<udział>`, `<użytkownik>`.

## Adres w sieci

- Nadaj NAS-owi stały adres przez rezerwację DHCP w routerze (po adresie MAC NAS-a), potem odnów dzierżawę albo
  zrestartuj NAS. Rezerwacja utrzymuje adres po każdym restarcie.
- Sprawdzenie na NAS-ie: `ip -4 addr show eth0`.

## Pliki przez SMB

- Utwórz użytkownika Samby pasującego do udziału: `sudo adduser --no-create-home <użytkownik>` i `sudo smbpasswd -a <użytkownik>`.
- Udział w `/etc/samba/smb.conf` (ścieżka na roocie Debiana, tu ext4 na partycji 24):
  ```ini
  [<udział>]
     path = /srv/<udział>
     valid users = <użytkownik>
     read only = no
  ```
  Potem `sudo systemctl restart smbd` i `testparm -s` do sprawdzenia pliku.
- Windows: `net use Z: \\<ip-nas>\<udział> /user:<użytkownik> /persistent:yes`.
- iPhone i iPad: Pliki → Połącz z serwerem → `smb://<ip-nas>`. Android: dowolny klient SMB, np. menedżer plików
  z obsługą SMB2/3.
- Nigdy nie zapisuj haseł w repozytorium ani we wspólnych notatkach.

## Administracja przez SSH

- Logowanie tylko kluczem: `ssh root@<ip-nas>` (albo Twój użytkownik administracyjny). Zostaw `PasswordAuthentication no` w `sshd_config`.
- Kontrola stanu: `systemctl --failed`, `timedatectl` (NTP synced: yes), `free -h` (swap włączony), `df -h /`.
- Ustawienia pamięci w `/etc/sysctl.d/90-nas-wd.conf` (`vm.min_free_kbytes=65536`, małe limity dirty) muszą zostać;
  `sysctl vm.min_free_kbytes` pokazuje aktywną wartość.

## Wyłączanie i restart

- Restart: `sudo reboot`. Po około dwóch minutach SSH i SMB znów odpowiadają.
- Wyłączanie: na tej płycie nie działa `poweroff`. Uruchom `sync`, poczekaj, aż dysk ucichnie, i odłącz zasilanie.
- Po zaniku zasilania RTC nie ma czasu; NTP poprawia go, gdy wstanie sieć.

## Aktualizacje

- `sudo apt update && sudo apt full-upgrade`. Pakiety Debiana można bezpiecznie aktualizować.
- Nie instaluj pakietu kernela Debiana i nie zmieniaj tabeli FW, `bootConfig` ani obrazów slotu B: kernel pochodzi
  z wydania Fireblossom i trafia na dysk tak, jak opisuje [instrukcja wdrożenia](deployment.md).

## Rozwiązywanie problemów

| Objaw | Co sprawdzić |
|---|---|
| Brak SSH lub SMB | Kabel i dzierżawę w routerze; start NAS-a trwa około dwóch minut. Jeśli nie odpowiada wcale, obejrzyj UART. |
| Sieć zrywa się przy dużym kopiowaniu | `dmesg` pod kątem błędów alokacji r8169; sprawdź wartości sysctl powyżej. |
| Zły czas, błędy TLS | `timedatectl`; `systemctl status systemd-timesyncd`. |
| Brak udziału | `testparm -s`, `systemctl status smbd`, czy użytkownik jest w `pdbedit -L`. |
| Nie startuje | Log z UART; powrót jak w [instrukcji wdrożenia](deployment.md#powrót). |

## Zasady bezpieczeństwa

- Nigdy nie wpisuj do `bootConfig` stanu `5` (GOLD: reset fabryczny formatujący dysk) ani `3` i nigdy nie uruchamiaj `saveenv` w U-Boocie.
- Trzymaj kopię danych gdzie indziej: NAS ma jeden dysk i brak redundancji.
- Tło: [przewodnik techniczny](technical-guide.md).
