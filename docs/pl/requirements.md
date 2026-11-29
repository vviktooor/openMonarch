# Rejestr wymagań: openMonarch

<p><a href="../requirements.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR

## Cel

Zrozumieć sprzęt i łańcuch startu jednozatokowego WD My Cloud Home, zachować pełną możliwość
odzyskania, a następnie uruchomić aktualny Linux (Debian, Samba, SSH, lekkie kontenery) na oryginalnej płycie
z oryginalnym dyskiem.

## Założenia i decyzje

- D-001 (2026-11-22, właściciel): kolejność etapów 0–10 wg briefu; najpierw zrozumienie i możliwość powrotu.
- D-002 (2026-11-22, właściciel): odczyt JEDEC ID kostki SPI bez wcześniejszego pomiaru napięć
  programatora; ryzyko świadomie zaakceptowane przez właściciela.
- D-003 (2026-11-22, właściciel): narzędzia na Windows: MSYS2 + flashrom 1.8.0 + Zadig (WinUSB).
- D-004 (2026-11-22, WR): binaria zrzutów poza gitem; w repo tylko sumy SHA-256 i analizy.
- D-005 (2026-11-22, właściciel): prywatne repozytorium GitHub, Conventional Commits.
- D-006 (2026-11-22, właściciel): nazwa repo `openmonarch` (obecnie `openMonarch`); docelowo możliwa publikacja,
  stąd zakaz binariów w historii gita.
- D-007 (2026-11-22, właściciel): UART przez dedykowany adapter USB-UART 3,3 V zamiast CH341A z diodą/rezystorem.
- D-008 (2026-11-28, właściciel): NAS po instalacji Debiana = Debian + Samba konfigurowana przez Ansible (bez OpenMediaVault na start).
- D-009 (2026-11-29, właściciel): instalacja Debiana 13 + kernela Fireblossom w slocie B od razu na oryginalnym dysku 4 TB
  (bez próby na dysku zapasowym), po kopii partycji 1–23 w trybie tylko do odczytu.
- D-010 (2026-11-29, właściciel): repo przygotowane do publikacji: domyślnie po angielsku, z pełnymi wersjami polskimi,
  MIT dla kodu, CC BY 4.0 dla dokumentacji.

## Etapy i kryteria odbioru

### F-000 Inwentaryzacja
- AC-000.1: numer modelu z etykiety potwierdza wariant jednozatokowy (zdjęcie).
- AC-000.2: stan kopii danych użytkownika z HDD jest znany i zapisany.
- Status: NOT VERIFIED (AC-000.2: kopia wykonana 2026-11-28, zob. dziennik badań)

### F-002 Walidacja elektryczna
- AC-002.1: JEDEC ID kostki SPI odczytane i zgodne z datasheetem wariantu (log flashrom).
- AC-002.2: napięcie VCC kostki w pracy zmierzone (wpis w `measurements/`).
- AC-002.3: pinout i napięcie UART zmierzone przed podłączeniem adaptera.
- Status: NOT VERIFIED

### F-003 Pozyskanie firmware
- AC-003.1: co najmniej 3 pełne odczyty SPI z identycznym SHA-256 (log + sumy w repo). PASS (2026-11-22).
- AC-003.2: obraz HDD lub co najmniej partycji systemowych z sumami SHA-256, przechowywany poza gitem. PASS (2026-11-29, partycje 1–23).
- Status: PASS

### F-005 Łańcuch startu
- AC-005.1: pełny log UART fabrycznego startu zapisany w `logs/`. PASS (2026-11-28, z oryginalnym dyskiem).
- AC-005.2: ustalone, co fizycznie zawiera SPI NOR (z dowodem z analizy zrzutu). PASS (2026-11-22/28).
- Status: PASS

### F-008 Własny Linux na oryginalnym sprzęcie
- AC-008.1: własny kernel startuje z USB z konsolą na UART, bez zapisu na SPI i dysk.
- AC-008.2: Debian 13 startuje sam z dysku (bez USB, bez RESET) do ekranu logowania.
- Status: PASS (2026-11-29, `logs/2026-11-29/01-usb-rescue-and-debian-slot-b.pl.md`)

### F-009 NAS
- AC-009.1: SSH z logowaniem kluczem, synchronizacja czasu, udział Samba dostępny z innego komputera.
- AC-009.2: po restarcie NAS wraca sam na stały adres ze wszystkimi usługami.
- AC-009.3: duże kopiowanie (setki GB) i nocny backup hypervisora kończą się bez zrywania sieci.
- Status: AC-009.1 i AC-009.2 PASS; AC-009.3 NOT VERIFIED

Etapy 6 i 10: kryteria zostaną dopisane, gdy się zaczną (YAGNI).

## Rejestr zmian

| ID | Data | Zmiana | Wpływ | Zatwierdził |
| --- | --- | --- | --- | --- |
| C-001 | 2026-11-29 | Repo uporządkowane wg standardu WR (angielskie nazwy, dokumentacja EN/PL, licencje) | zmienione ścieżki dokumentów i logów | właściciel |
