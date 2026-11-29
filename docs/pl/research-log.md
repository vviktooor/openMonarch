# Dziennik badań

<p><a href="../research-log.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Format wpisu: data · krok · co zrobiono · wynik · status · dowód.

---

## 2026-11-22 · Etap 0 · Start projektu

- Utworzono strukturę dokumentacji (README, inwentarz, notatki z badań, zdjęcia, logi, pomiary,
  prywatny katalog na zrzuty). Status: PASS (pliki istnieją).
- Skill `wr-homedev-os` v4.3 dostępny w sesji i zastosowany w zakresie zasad (statusy,
  KISS, zgody, autorstwo). Kontrola `wr.py verify` nie dotyczy — to projekt sprzętowy,
  nie aplikacja. Status: NOT VERIFIED (nie uruchamiano, celowo).

## 2026-11-22 · Etap 0 · Research źródeł

- Sklonowano tylko do odczytu 4 repozytoria, sprawdzono issues/PR/forki przez GitHub
  search API, przeczytano artykuł dft.wiki. Żadnych skryptów nie uruchamiano.
- Wynik: `docs/pl/research/sources-2026-11-22.md`. Rejestr hipotez uzupełniony
  (`docs/pl/inventory.md`, sekcje B–D).
- Kluczowe ustalenia (z literatury, NOT VERIFIED dla naszego egzemplarza):
  - boot chain ROM → bootcode/BL31 → U-Boot 2015.07 → kernel z dysku SATA wg fw_table;
  - sloty A/B/GOLD; GOLD robi reset fabryczny z formatowaniem — nie uruchamiać;
  - żadne źródło nie opisuje zawartości SPI NOR ani padów UART;
  - repo R16008882 dotyczy MCH Duo — wykluczone z zakresu;
  - sprzeczność alpine-builder vs Fireblossom co do bootu z SATA (B-08).
- Status: PASS (analiza wykonana, źródła zapisane).

## 2026-11-22 · Etap 0 · Krok 0.1 zlecony użytkownikowi

- Identyfikacja wariantu z etykiety, stan urządzenia, stan kopii danych, lista sprzętu.
- Status: oczekuje na dane.

## 2026-11-22 · Etap 0/2 · Ustalenia z poprzedniego czatu (wklejony zapis)

- Użytkownik wkleił zapis rozmowy z innym czatem. Przejęte jako hipotezy (H-07..H-09, T-01, T-02).
- W zapisie **nie ma** żadnego pomiaru napięcia ani wyniku flashrom/programu do CH341A.
  Nic z programatorem nie zostało jeszcze zweryfikowane. Status: NOT VERIFIED.
- Twierdzenia z tamtego czatu bez źródła w naszej analizie (blokada roota przez UART
  „pod koniec 2022”, podpisywanie firmware, blokada bootu z USB w nowym firmware):
  NOT VERIFIED, do sprawdzenia w Etapie 5.
- Komputer użytkownika: Windows x64 (flashrom na Windows wymaga sterownika WinUSB;
  alternatywa: NeoProgrammer/AsProgrammer na sterowniku CH341). Instalacje tylko za zgodą.

## 2026-11-22 · Etap 2 · Krok 2.1 zlecony: pomiar napięć programatora na końcówce klipsa

- Programator + przejściówka + klips złożone, klips NIE na kostce, USB wpięte.
- Pomiar na stykach klipsa: pin 4 (GND) → pin 8 (VCC), pin 4 → pin 1 (CS).
- Warunek przerwania: którykolwiek odczyt > 3,6 V.
- Status: oczekuje na wynik.

## 2026-11-22 · Etap 2 · Odczyt JEDEC ID kostki SPI

- Krok 2.1 (pomiar napięć) pominięty decyzją użytkownika (D-002, ryzyko zaakceptowane).
- Zainstalowano za zgodą: MSYS2 20260927 (winget, hash zweryfikowany), flashrom 1.8.0 (pacman),
  Zadig 2.9 (podpis Akeo: Valid). Użytkownik zamienił sterownik CH341A na WinUSB.
- `flashrom -p ch341a_spi` (sam probe): `Found GigaDevice flash chip "GD25Q80(B)" (1024 kB, SPI)`.
  Ostrzeżenie libusb „Cannot detach the existing USB driver” nie przeszkodziło.
  Log: `logs/2026-11-22/01-flashrom-probe.txt`.
- Interpretacja: kostka żyje i odpowiada poprawnie przez klips w układzie (płyta bez zasilania).
  Rodzina 3,3 V, 1 MiB. Zgodne z hipotezą H-04. Status: PASS (AC-002.1 częściowo: brak surowego ID).
- Repozytorium: prywatne `vviktooor/openmonarch` (D-005, D-006). Zrzuty binarne poza gitem (D-004).
- Następny krok: 3× pełny odczyt `-r`, porównanie SHA-256 (AC-003.1).

## 2026-11-22 · Etap 3 · Pełny odczyt SPI NOR

- 3× `flashrom -p ch341a_spi -r`, każdy kod 0, ok. 9 s. Rozmiar 1 048 576 B, SHA-256 identyczne:
  `4088aa673dd6c719aea746f79150f65b498988ffb27e2255c93344157c32d80a`. Status: **PASS (AC-003.1)**.
- Zrzuty: na PC użytkownika w dwóch lokalizacjach poza gitem; w repo tylko `dumps/SHA256SUMS` i logi.
- Pierwsze obserwacje (ciągi ASCII, `logs/2026-11-22/05-dump-strings.txt`), rejestr C2:
  FSBL Realtek → U-Boot 2012.07 (32-bit, prompt `Realtek>`) → ładuje BL31 + „U-Boot 64”
  (2015.07-g5a4a178, 2016-06-22) + OP-TEE. Zgodne z opisem boot chain Fireblossom (B-01).
  Hipoteza B-02 („bootloader jest w SPI”) mocno wsparta, nadal do potwierdzenia logiem UART.
- Ryzyko prywatności: ciąg `11720412623` (S-05) może identyfikować egzemplarz.
  Przed ewentualną publikacją repo — przegląd i czyszczenie logów.
- Następny krok: analiza struktury zrzutu (mapa regionów, nagłówki, środowisko U-Boot) w piaskownicy,
  potem pasywny log UART.

## 2026-11-22 · Etap 4 · Mapa regionów zrzutu SPI (offline, na PC użytkownika)

- `tools/spi_map.py` (stdlib, tylko odczyt) na `gd25q80_1.bin` (SHA-256 zgodne). Wynik: `logs/2026-11-22/06-spi-map.pl.md`.
- Hipoteza „surowe env U-Boot pod 0x10000/0x18000”: **FAIL** — to dwie kopie archiwum tar
  `tmp/factory/` z `env.txt` (CRC OK). Kopie różnią się tylko `cbr`/`nbr` → ślad przełączania slotów.
- S-05 wyjaśnione: ciąg cyfr to mtime tar (2012-02-20), nie identyfikator. Identyfikatory (`serial`,
  `ethaddr`, `Security_Code`) są w env i zostały zredagowane.
- 236 KiB wolnego miejsca na końcu kostki (0xC5000–0x100000).
- Następny krok: pasywny log UART fabrycznego startu (potwierdzi B-01/B-02, secure boot S-04, slot startowy).

## 2026-11-22 · Zakres i UART

- Użytkownik: zakres prac teraz = płyta; dane z HDD niekrytyczne, HDD odłączony.
- Brak adaptera USB-UART 3,3 V → zalecony zakup (CP2102/FT232RL/CH340 z 3,3 V). Tryb UART czarnego
  CH341A odrzucony (poziom 5 V). Status UART: BLOCKED (brak narzędzia).
- Propozycja: eksperymenty bootowania na zapasowym dysku SATA, oryginalny HDD jako wzorzec.
- Korekta: do pasywnego logu UART wystarczy CH341A w trybie UART (jumper 2–3), podłączony tylko
  GND + TX płyty → RX programatora. Kierunek do płyty (TX programatora) dopiero po pomiarze poziomu.
  Zlecony krok 2.3: zdjęcia programatora (oznaczenia pinów, „5V/3.3V”), test wykrycia jako port COM.

## 2026-11-22 · Etap 4 · Pogłębiona analiza SPI (offline)

- `tools/spi_deep.py`, raport `logs/2026-11-22/07-spi-deep.pl.md`.
- **FAIL** hipotezy „w SPI są 4 uImage i 2 DTB”: to fałszywe dopasowania w kodzie (S-09). DTB trzeba wziąć
  z dysku (partycje FDT_*, `rescue.sata.dtb`) albo z logu UART.
- Konsola: U-Boot 2012.07 oczekuje Esc/Tab (S-10). Kod weryfikacji podpisów RSA/SHA256 obecny (S-11);
  czy aktywny, pokaże log UART (`fsbl_main: sys_secure_type = 0x…`).
- Incydent zapobiegnięty: pierwsza wersja raportu zawierała wartość `Security_Code`; usunięta przed commitem.

## 2026-11-22 · Etap 2 · Krok 2.3: CH341A jako UART

- Zdjęcie spodu programatora: piny UART TXD/RXD/GND/5V, bez 3,3 V i bez przełącznika poziomu → zakładamy 5 V na TXD.
- Plan: tylko odbiór (TX płyty → RXD, GND). Pomiar TXD i RXD (podciągnięcie wejścia) przed podłączeniem do płyty.
- Pomiar (użytkownik, multimetr): TXD ≈ 5 V, RXD ≈ 5 V względem GND w trybie UART. PASS.
- Decyzja techniczna: bezpośrednie RXD↔TX płyty odrzucone (podciąganie 5 V do pinu 3,3 V SoC).
  Opcje: dioda Schottky (RXD=anoda, TX płyty=katoda), rezystor 4,7 kΩ, albo adapter CP2102/FT232RL 3,3 V.
- Wyjaśnienie: zdjęcie miernika (pokrętło na DCA) pochodziło sprzed pomiaru. Właściciel potwierdził, że pomiar
  wykonał na DCV 20, z masą w gnieździe 10ADC (gniazdo COM lub czarny przewód uszkodzone), sprawdzone baterią.
  Pomiar TXD/RXD ≈ 5 V uznany za ważny (PASS).

## 2026-11-22 · Decyzja: zakup adaptera USB-UART 3,3 V

- Użytkownik rezygnuje z obejścia przez CH341A (dioda/rezystor) na rzecz adaptera 3,3 V. Status UART: BLOCKED do dostawy.
- Miernik: gniazdo COM lub czarny przewód prawdopodobnie uszkodzone; obejście czarny→10ADC, czerwony→VΩmA, DCV
  (tylko pomiar napięcia). Zalecona wymiana baterii 9 V / przewodów.
- Do zakupu: adapter CP2102 lub FT232RL z wyborem 3,3 V, przewody dupont F-F, ewentualnie nowe przewody pomiarowe.

## 2026-11-28 · Etap 2 · Pierwszy log UART (bez dysku)

- Adapter Waveshare USB-TTL (zworka 3V3) na COM6, PuTTY 115200 8N1, J2: GND, RX, TX. Dysk odłączony,
  oryginalny zasilacz. Tylko odbiór, nic nie wpisywano. Status UART: **PASS** (wcześniej BLOCKED).
- Log: `logs/2026-11-28/01-uart-boot-no-disk.log`, analiza: `logs/2026-11-28/02-uart-analysis.pl.md`.
- Wynik: 74 identyczne przebiegi. FSBL `sys_secure_type = 0x0000BEEE`, `sys_boot_enc = 0`, klucze RSA rozmiar 0;
  U-Boot 32 `4.2.2`; tabela bootloadera w SPI zgodna z mapą zrzutu (B-02 → PASS); bez dysku
  `link fail, power off sata & reset` i restart co ok. 3,6 s.
- Korekta: przy podglądzie ekranu na żywo odczytano `0x0000EEEE`; zapisany log pokazuje `0x0000BEEE` (obowiązuje log).
- Następny krok: ten sam pasywny log z oryginalnym dyskiem (bez RESET, bez klawiszy).

## 2026-11-28 · Etap 2 · Log UART z zapasowym dyskiem — incydent: zapis do SPI i na dysk

- Zgodnie z sugestią (dysk zapasowy zamiast oryginalnego) podłączono WD 320 GB bez systemu WD.
  Log: `logs/2026-11-28/03-uart-boot-spare-disk.log`, analiza: `04-uart-analysis-spare-disk.pl.md`.
- **Incydent:** bootloader sam zapisał nową tablicę GPT na dysku zapasowym i env do SPI (0x18000, seq 0x61).
  Ocena ryzyka przed krokiem („praktycznie zerowe”) była błędna: nie przewidziano ścieżki instalacyjnej U-Boota.
  Skutek odwracalny dla SPI (jest kopia fabryczna). Zalecono natychmiastowe wyłączenie zasilania.
- Wniosek: U-Boot 32 obsługuje wewnętrzny SATA (B-08), czyta `bootConfig` z partycji 18 (B-04).
- Następny krok: odczyt SPI (3×) i porównanie z kopią. Oryginalny dysk: wstrzymane.

## 2026-11-28 · Etap 4 · Ponowny odczyt SPI po incydencie

- 3 odczyty (tylko odczyt), identyczne: SHA-256 `31be6c0c…6a3b1`. Kopia fabryczna nienaruszona.
- Różnica 9 bajtów, wszystkie wyjaśnione: env w 0x18000 nadpisany (seq 0x5F → 0x61, `cbr`/`nbr` B → A).
  Obowiązujące ustawienia (`cbr=A`, `nbr=A`, `bootstate=3`, `bna=0`) bez zmian. Status: PASS.
- Raport: `logs/2026-11-28/05-spi-after-disk-test.pl.md`.
- Ryzyko startu z oryginalnym dyskiem wraca do oceny sprzed incydentu (slot A, bez sieci, bez RESET).

## 2026-11-28 · Etap 2 · Log UART z oryginalnym dyskiem

- Oryginalny dysk, bez sieci, bez RESET, tylko odbiór. Start normalny: `bootConfig` → `BOOT_STATE_NO_OTA`, slot A,
  U-Boot 64, Linux 4.9.330 (2025), userspace WD. Brak GOLD/mke2fs. Status: PASS.
- Log: `logs/2026-11-28/06-uart-boot-original-disk.log` (zredagowany), analiza: `07-uart-analysis-original-disk.pl.md`.
- Potwierdzone: B-01, B-03, B-04, B-08. Wyjaśnione: 256 MiB w U-Boot 32 vs 1 GiB.
- Nowe tropy: konsola UART „Please press Enter” (O-10), `validate_start_sshd` szuka sshd na USB (O-09).

## 2026-11-28 · Etap 7 · Plan Debian 13 + NAS (bez zmian na urządzeniu)

- Plan: `docs/pl/debian-nas-plan.md`. Status: NOT VERIFIED (sam dokument).
- TrueNAS odpada (tylko x86-64). Kierunek: Debian 13 arm64 + kernel Fireblossom `r7` w slocie B,
  start z USB z obrazu alpine-builder, próba generalna na dysku zapasowym.
- Ustalenie z home labu właściciela: ten NAS jest magazynem kopii hypervisora (ok. 1,1 TB,
  w tym jedyne archiwa dwóch usuniętych VM). Czy to ten egzemplarz: do potwierdzenia. Bramka G0 (kopia danych)
  przed każdym zapisem na oryginalny dysk.
- Decyzja D-008: Debian + Samba z Ansible (repo home labu właściciela), bez OMV na start.

## 2026-11-28 · Etap 5 · Konsola UART pod hasłem + analiza drogi SSH przez USB

- Enter w konsoli UART → `/bin/login`, `Password:` (S-13). Konsola fabryczna zablokowana; nie zgadywano hasła.
- Analiza drogi 1 (SSH przez USB): `docs/pl/research/ssh-over-usb-2026-11-28.md`. Wynik: prosta wersja niepotwierdzona
  (`validate_start_sshd` warunkowy; gotowe obrazy rescue bywają niszczące dla dysku).
- Bezpieczny następny krok: odczytać rzeczywisty skrypt init z dysku (SATA-USB, montaż RO) albo ze źródeł GPL WD,
  zanim przygotujemy pendrive. Bez działań niszczących bez zgody.

## 2026-11-29 · Etap 5 · Zwrot: boot własnego Linuksa 6.18 z USB zamiast sshd na stocku

- Potwierdzono blokadę drogi „sshd na stocku”: `sshd.cert` wymaga podpisu WD (`fw_verify`),
  publicznie brak pakietu dla single-bay „monarch”. Analiza: `docs/pl/research/ssh-over-usb-2026-11-28.md` (warunek C).
- Znaleziono porty Linuksa 6.18 na dokładnie ten model: `okura1234/monarch-6.18` (boot rescue z USB,
  wg autora nieniszczący), `qzydustin/wd-mch-kernel` (flashowanie slotu B — zapis na dysk), baza
  `Fireblossom/wd-mch-kernel`. Zapis: `docs/pl/research/linux-6.18-usb-boot-2026-11-29.md`.
- Rekomendacja: nieniszczący boot z USB (nasz kernel + minimalny initramfs, bez instalatora —
  uwaga na zagrożenie H-SSH-3 kasowania dysku). Test przez UART, najpierw bez dysku. Status: NOT VERIFIED.
- Czeka na decyzję właściciela.

## 2026-11-29 · Etapy 7–8 · Start z USB, Debian 13 w slocie B

- Obraz alpine-builder zbudowany w WSL, pendrive gotowy, start z USB: kernel ładuje się, ale drugi U-Boot
  gubi DTB i initrd. Obejście: `loady` przez UART + `booti`. Status: PASS (start ręczny).
- Brak konsoli w rescue: wyłączony `CONFIG_IRQ_RTD129X_MUX`. Po poprawce powłoka root na UART. Status: PASS.
- Decyzja D-009 (właściciel): instalacja od razu na oryginalnym dysku 4 TB. Kopia partycji 1–23 (PASS),
  Debian 13.8 na `sda24`, kernel Fireblossom r7 w slocie B, `bootConfig` `2:B:1:;`. Zapis zweryfikowany odczytem.
- Samodzielny start z dysku do `nas-wd login:`. Status: PASS. Sieć/SSH/Samba: NOT VERIFIED (brak LAN).
- Raport: `logs/2026-11-29/01-usb-rescue-and-debian-slot-b.pl.md`, narzędzie: `tools/patch_fwtable.py`.

## 2026-11-29 · Etap 9 · Sieć, Samba, stały adres

- LAN/SSH, NTP, Samba (jeden udział, jeden użytkownik bez powłoki) i stały adres z testem restartu: PASS.
- Przy dużym kopiowaniu sterownik r8169 gubił sieć z braku pamięci (FAIL). Poprawka: ustawienia `vm.*` w
  `/etc/sysctl.d/` (aktywne: PASS, po restarcie: NOT VERIFIED). Backup hypervisora na NAS: NOT VERIFIED.
- Szczegóły: `logs/2026-11-29/01-usb-rescue-and-debian-slot-b.pl.md` (R-09…R-14).
