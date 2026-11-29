# Plan: Debian 13 + NAS na WD My Cloud Home (etapy 7–9)

<p><a href="../debian-nas-plan.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Data: 2026-11-28. Status planu w chwili pisania: **NOT VERIFIED** (nic z poniższego nie zostało jeszcze
uruchomione na tym egzemplarzu w chwili pisania planu). Sam dokument nie zmienia niczego na urządzeniu.

Aktualizacja 2026-11-29: właściciel zrezygnował z próby na dysku zapasowym (D-009). Kroki 7.1, 8.1 (start z USB) i 9.1
wykonano na oryginalnym dysku; wyniki w `logs/2026-11-29/01-usb-rescue-and-debian-slot-b.pl.md`.

## 1. Cel i decyzje

- Cel: aktualny Debian (arm64) na oryginalnej płycie i oryginalnym dysku, w roli NAS zgodnego z home labem
  właściciela, bez zakładania użytkowników i udziałów od zera.
- **TrueNAS odpada**: wspiera tylko x86-64, a tu jest ARM64 (Realtek RTD1295).
- System bazowy: **Debian 13 (trixie) arm64** + jądro **Fireblossom `6.18.40-r7`** (jedyny aktualny port
  na jednozatokowy MCH, testowany na 1 egzemplarzu; jego autor potwierdza na swoim egzemplarzu m.in.
  Ethernet 1 Gb/s, USB 3.0, Docker, OpenMediaVault, watchdog).
- Warstwa NAS: **wybrano A** (decyzja D-008, 2026-11-28):
  - A (rekomendacja): Samba konfigurowana rolą Ansible w repo home labu właściciela. Pasuje do zasady „repo jest
    źródłem prawdy”, lżejsza przy 1 GB RAM.
  - B: OpenMediaVault 8 (wspiera Debian 13 arm64). Panel WWW, ale OMV trzyma ustawienia we własnej bazie
    (`config.xml`) i sam generuje `smb.conf`, więc Ansible może je tylko wpisywać przez `omv-rpc`.
  - C: A teraz, B jako osobny, późniejszy krok.

## 2. Co wiemy (z tego egzemplarza)

| # | Fakt | Status | Dowód |
|---|---|---|---|
| F-1 | Cały bootloader (FSBL, U-Boot 32, U-Boot 64 + BL31) jest w SPI; mamy 3 identyczne kopie | PASS | `logs/2026-11-22/`, `dumps/SHA256SUMS` |
| F-2 | Kernel, DTB i rootfs ładowane z dysku SATA wg tabeli FW (slot A, `bootConfig` na partycji CONFIG) | PASS | `logs/2026-11-28/07-uart-analysis-original-disk.pl.md` |
| F-3 | Dysk WD40EFAX 4 TB, GPT v3, 24 partycje, dane na `sda24` | PASS | jw. |
| F-4 | Dysk bez tabeli WD uruchamia ścieżkę instalacyjną U-Boota: **sam zapisuje GPT na dysk i env do SPI**, potem szuka `wd_uboot.bin` i `rescue.sata.dtb` na USB, potem BOOTP | PASS | `logs/2026-11-28/04-uart-analysis-spare-disk.pl.md` |
| F-5 | System WD szuka `sshd` na pendrive, gdy „root privilege” jest włączone | PASS (komunikat), warunki NOT VERIFIED | O-09 |
| F-6 | Konsola UART: `Please press Enter to activate this console` | PASS (komunikat), dostęp NOT VERIFIED | O-10 |

## 3. Powiązanie z home labem właściciela (krytyczne)

Repo home labu właściciela opisuje ten WD My Cloud Home jako magazyn kopii hypervisora:

- Magazyn CIFS wskazujący na jeden udział z podkatalogiem na kopie i osobnym użytkownikiem
  (hasło tylko na hypervisorze, nigdy w repozytorium).
- Codzienne zadanie kopii o północy, retencja 7/4/3; ok. 1,1 TB zajęte.
- Na NAS leżą **jedyne kopie dwóch usuniętych VM**.
- W inwentarzu Ansible host NAS jest oznaczony jako niezarządzany.

Wniosek: **jeśli to ten sam egzemplarz** (do potwierdzenia przez właściciela), dane na dysku nie są
„niekrytyczne”. Każdy zapis na oryginalny dysk wymaga najpierw bramki G0 (rozdz. 5).
Dopóki NAS jest odłączony od sieci, nocny backup kończy się błędem.

Hipoteza (NOT VERIFIED): My Cloud Home przechowuje pliki użytkownika w bazie `restsdk` pod
zakodowanymi nazwami, więc „zostawienie `sda24` i zamontowanie go w Debianie” nie da czytelnych plików.
Dlatego kopię robimy **przez udział SMB**, z działającego systemu WD, a nie z surowej partycji.

## 4. Projekty społeczności (stan na 2026-11-28)

| Projekt | Co daje | Ograniczenie | Użycie u nas |
|---|---|---|---|
| Fireblossom/wd-mch-kernel `r7` (ostatni push 2026-09-27) | Kernel 6.18.40 + DTB + `fw_table`, zapis **tylko slotu B** | Zakłada istniejący Debian 13 na `/dev/md1`; brak `poweroff` (reset przez watchdog); 1 egzemplarz testowy | **Tak**: kernel docelowy |
| dominicusin/alpine-wdmch-builder (2026-10-06) | Obraz ratunkowy USB (Alpine + Dropbear), nie pisze na dysk, dopóki nie wywołasz `install-alpine` | Projekt jednoosobowy; twierdzi, że U-Boot nie bootuje z SATA (u nas obalone, F-2) | **Tak**: start z USB, podgląd dysku, środowisko instalacyjne |
| dft.wiki / CyberTalk (Debian 11 + OMV 6) | Gotowy obraz | Nadpisuje `fwtable`, `bootConfig`, partycje 20–22; hasło `password`; stary system | **Nie** |
| adam-gaia/WDMyCloudHomeNASDebian | Linki, cudze obrazy partycji | Porzucone (2022) | **Nie** |
| OpenMediaVault 8 „Synchrony” (XII 2025) | Panel NAS na Debian 13, amd64 i arm64 | Własna baza konfiguracji | **Nie** na start (D-008) |

Żaden projekt nie daje gotowej ścieżki „fabryczny MCH → Debian 13” bez kroków destrukcyjnych.
Ścieżkę składamy z dwóch klocków: start z USB (alpine-builder) + slot B (Fireblossom).

## 5. Droga etapami (z bramkami)

Każda bramka (G) to warunek przejścia. Zapis na dysk lub SPI zawsze wymaga osobnej zgody.

| Krok | Co | Zapis? | Bramka / dowód |
|---|---|---|---|
| **G0** | Kopia danych home labu (ok. 1,1 TB) z udziału NAS na inny nośnik (system WD jeszcze działa), weryfikacja `zstd -t` archiwów i porównanie rozmiarów; wstrzymanie zadania kopii na czas prac | nie na NAS | lista plików + wynik `zstd -t` w `logs/`; zgoda właściciela |
| 7.1 | Kopia „systemowa” oryginalnego dysku: partycje 1–23 (FW_TABLE, CONFIG, sloty A/B/GOLD, ~kilka GB) obrazem z PC, dysk podłączony **tylko do odczytu** | nie | SHA-256 w `dumps/SHA256SUMS` (obrazy poza gitem) |
| 7.2 | Build obrazu USB z alpine-builder **u nas** (analiza skryptów przed uruchomieniem, porównanie z ich binariami) | nie | log buildu, sumy |
| 8.1 | Pierwszy start z USB na **dysku zapasowym 320 GB** (już ma GPT od U-Boota): RESET przy włączaniu, UART tylko odbiór | możliwy zapis na dysk zapasowy i env SPI (F-4) | log UART; po teście 3× odczyt SPI i porównanie |
| 8.2 | Próba generalna na dysku zapasowym: Debian 13 rootfs (debootstrap arm64, budowany na PC) + kernel `r7` w slot B; przełączenie slotu; powrót do A | tak, tylko dysk zapasowy | Debian wstaje, SSH, sieć, Samba; powrót do A działa |
| 8.3 | Walidacja na dysku zapasowym: 72 h pracy, temperatury, watchdog, transfer SMB, restart po zaniku prądu | nie | raport w `logs/` |
| 9.1 | Oryginalny dysk: tylko po G0 i 8.3. Instalacja tak jak w 8.2 (slot B + rootfs), A i GOLD nietknięte | **tak, destrukcyjne** | osobna zgoda; log UART |
| 9.2 | Konfiguracja z repo home labu (rozdz. 6), przywrócenie danych z kopii G0 | tak (dane) | magazyn hypervisora widzi NAS jako aktywny; testowa kopia jednej VM |

## 6. Zgodność z home labem: wdrożenie z repo

Zasada: NAS po zmianie wygląda dla hypervisora **identycznie**, więc konfiguracja magazynu się nie zmienia.

| Element | Wartość | Jak odtworzyć |
|---|---|---|
| Adres | dotychczasowy stały adres NAS w LAN | rezerwacja DHCP na routerze po MAC (MAC z env SPI `ethaddr`, czy kernel `r7` go używa: NOT VERIFIED) albo adres statyczny |
| Udział | dotychczasowa nazwa udziału z podkatalogiem na kopie | rola Ansible `nas_samba` |
| Użytkownik | dotychczasowy użytkownik udziału | konto systemowe bez powłoki + `smbpasswd`; hasło z pliku sekretów poza repo (to samo co na hypervisorze) |
| Strefa czasowa, aktualizacje | strefa właściciela, rola `updates` | istniejące role `base` i `updates` |
| Monitoring | monitor dostępności | monitor TCP 445 + ping |

Zmiany w repo home labu (osobny PR, dopiero po 8.3):

1. Inwentarz: host NAS z „niezarządzany” do grupy `nas_hosts`, `os: Debian 13`, `ansible_user: ansible`.
2. Rola `base`: dopuścić Debian 13 dla `nas_hosts` (dziś asercja wymaga 12).
3. Nowa rola `nas_samba`: pakiet `samba`, szablon `smb.conf` (tylko SMB3, bez gościa, jeden udział),
   konto udziału, katalog danych na `sda24` (po formatowaniu w 9.1).
4. `site.yml`: nowy play „Host NAS” z tą samą strażą `--check`.
5. Inwentarz usług i runbook awaryjny: karta NAS i procedura odtworzenia.

Wdrożenie: najpierw `ansible-playbook … --check --diff`, potem zapis z `-e homelab_allow_apply=true`
wyłącznie za zgodą właściciela (zasada repo home labu).

## 7. Ryzyka i powrót

| Ryzyko | Skutek | Zapobieganie | Powrót |
|---|---|---|---|
| Start GOLD | reset fabryczny, `mke2fs` danych | nigdy nie zmieniać `bootConfig` na stan 5; nie dotykać GOLD | brak; dlatego G0 |
| Ścieżka instalacyjna U-Boota (F-4) | zapis GPT na dysk + env SPI | eksperymenty USB tylko na dysku zapasowym | env SPI z kopii (F-1) przez CH341A |
| Zły zestaw kernel/DTB/`fw_table` | slot B nie wstaje | pakiet `r7` jako nierozłączny zestaw; kopia partycji slotu B (7.1) | `bootConfig`/`nbr` na A, przywrócenie partycji B |
| Brak `poweroff` w kernelu 6.18 | wyłączenie = odcięcie prądu | `sync` + `halt`, potem wtyczka; rozważyć UPS | — |
| 1 GB RAM | OMV + Docker mogą się dusić | wariant A, swap na dysku, limity kontenerów | wyłączenie usług |
| Utrata danych home labu | brak archiwów VM i kopii dziennych | G0 przed 9.1 | przywrócenie z kopii G0 |
| Uszkodzenie SPI | brak startu | brak zapisów do SPI w tym planie | zapis kopii z `dumps/` przez CH341A (klips na kostce SPI) |

## 8. Wymagane zgody

1. G0: wstrzymanie zadania kopii i kopia danych z NAS.
2. 8.1–8.2: zapis na dysk zapasowy (i możliwy zapis env do SPI przez U-Boot).
3. 9.1: instalacja na oryginalnym dysku (destrukcyjne).
4. 9.2: zapis Ansible na hoście NAS i zmiana rezerwacji DHCP.

## 9. Źródła

- Fireblossom/wd-mch-kernel, README i `release/wd-mch-kernel-6.18.40-r7/docs/` (klon do odczytu 2026-11-28).
- dominicusin/alpine-wdmch-builder, README (klon do odczytu 2026-11-28).
- `docs/pl/research/sources-2026-11-22.md` (analiza pozostałych projektów).
- OpenMediaVault 8 dla amd64 i arm64: https://www.cnx-software.com/2025/12/26/openmediavault-8-omv8-synchrony-released-for-64-bit-x86-amd64-and-arm-arm64-platforms-only/
- Prywatne repo home labu właściciela (konfiguracja magazynu, inwentarz, polityka kopii).
