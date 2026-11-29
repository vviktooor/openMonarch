# Podłączenie sprzętu: konsola UART i odczyt pamięci SPI

<p><a href="../hardware-setup.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Krok po kroku: jak podłączaliśmy stanowisko w tym projekcie, napisane dla kogoś, kto robi to pierwszy raz.
Dwie osobne czynności, **nigdy jednocześnie**:

- **A. Konsola UART**: podgląd (i wpisywanie) startu działającej płyty.
- **B. Odczyt pamięci SPI**: kopia układu z bootloaderem programatorem CH341A, płyta **bez zasilania**.

![Stanowisko z ponumerowanymi elementami](../images/bench-setup.jpg)

| # | Element | Do czego służy |
|---|---|---|
| 1 | Adapter Waveshare USB TO TTL, **przełącznik na 3V3** | konsola UART na PC (port COM) |
| 2 | Złącze **J2** na płycie (GND, RX, TX) | konsola szeregowa płyty |
| 3 | Pamięć SPI NOR (SOIC-8, GigaDevice GD25Q80, obok J8) | bootloadery (1 MiB) |
| 4 | Klips SOIC-8 z 8-żyłową taśmą | łapie układ bez lutowania |
| 5 | Programator CH341A (czarna wersja), zworka na **1–2** | odczyt układu przez USB |
| 6 | Zielona przejściówka w części **25xx** gniazda ZIF | łączy taśmę z programatorem |
| 7 | Pendrive (FAT32) | start ratunkowy, zob. [raport z instalacji](../../logs/2026-11-29/01-usb-rescue-and-debian-slot-b.pl.md) |

## Zanim zaczniesz

- **Wyjęcie płyty z obudowy:** obudowę rozebraliśmy według tego filmu:
  [rozbiórka WD My Cloud Home (YouTube)](https://www.youtube.com/watch?v=2s4O0jLNxMQ).
  Film zewnętrznego autora, nie jest częścią projektu.
- Przed podłączaniem czegokolwiek wyjmij dysk i odłącz zasilacz.
- Płyta pracuje na **logice 3,3 V**. 5 V na linii danych może uszkodzić procesor.
- **Nigdy nie łącz z płytą pinu VCC/5V/3.3V adaptera.** Tylko GND i linie danych.
- Potrzebujesz: elementów z tabeli, przewodów żeńsko-żeńskich, komputera z Windows albo Linuksem.

## A. Konsola UART (Waveshare USB TO TTL)

1. **Ustaw adapter na 3,3 V.** Mały przełącznik `5V / 3V3` na górze adaptera przesuń na **3V3**.
   Ustala on poziom sygnałów TXD/RXD. Na `5V` podałbyś na płytę 5 V.
2. **Użyj górnego rzędu przewodów w złączu adaptera.** Wtyk kabla adaptera ma dwa rzędy pinów. **Górny rząd**
   to `RXD`, `TXD`, `GND`, `VCC` (zob. schemat pinów nadrukowany na adapterze) i tego używaliśmy.
   Dolny rząd (`RTS`, `CTS`, `GND`, `5V`) nie jest tu potrzebny. Przed podłączeniem sprawdź z nadrukiem.
3. **Podłącz tylko trzy przewody**, na krzyż (nadawanie jednej strony idzie do odbioru drugiej):

   | Adapter Waveshare | Złącze J2 na płycie |
   |---|---|
   | GND | GND |
   | TXD | RX |
   | RXD | TX |
   | VCC (czerwony) | **niepodłączony** |

   Opisy `GND`, `RX`, `TX` są nadrukowane przy J2 na płycie. Kolor każdego przewodu adaptera sprawdź na opisie
   adaptera albo w jego instrukcji; nie ufaj samym kolorom.
4. Włóż adapter do USB. W Menedżerze urządzeń Windows pojawi się nowy port COM (u nas `COM6`).
5. Otwórz terminal (PuTTY albo Tera Term): **Serial, ten port COM, 115200, 8 bitów danych, bez parzystości, 1 bit stopu,
   bez kontroli przepływu**. Włącz zapis do pliku.
6. Podłącz zasilacz płyty. Od razu pojawi się tekst startu (`fsbl_main…`, `U-Boot…`, potem jądro).
   - Krzaki zamiast tekstu: zła prędkość (musi być 115200).
   - Nic: zamienione TX i RX albo brak GND.
7. Do samego podglądu nic więcej nie trzeba. Żeby wpisywać (np. `loady` w U-Boot), musi być podłączony przewód TXD→RX.

> Czemu nie CH341A jako UART? Ma tryb UART (zworka 2–3), ale jego TXD i RXD mają ok. **5 V** (zmierzyliśmy to).
> To za dużo dla płyty. Użyj prawdziwego adaptera 3,3 V.

## B. Odczyt pamięci SPI (CH341A + klips)

Płyta **bez zasilania**, dysk wyjęty, adapter UART odłączony. Programator sam zasila układ.

1. **Zworka na CH341A: piny 1–2** (tryb programowania/SPI). Pozycja 2–3 to tryb UART (TTL) i tu nie zadziała.
   W trybie SPI Windows widzi urządzenie jako USB ID `1A86:5512`; w trybie UART jako `1A86:5523` z portem COM.
2. **Taśma do zielonej przejściówki.** Czerwony pasek na taśmie to **pin 1**. Wtyk 2×4 włóż do zielonej przejściówki
   tak, żeby czerwony pasek był przy pinie 1 opisanym na przejściówce.
3. **Zielona przejściówka do gniazda ZIF.** Podnieś dźwignię, włóż przejściówkę w część gniazda **25xx**
   (8 pozycji opisanych `25xx`, od strony dźwigni; druga część to `24xx` dla pamięci I²C, nie dla tego układu),
   pin 1 zgodnie z nadrukiem na programatorze, potem zamknij dźwignię. Prawidłowe położenie widać na zdjęciu (6).
4. **Klips na układ.** Znajdź pin 1 na układzie SOIC-8 (3): mała kropka albo wcięcie w rogu. Czerwony przewód klipsa
   idzie do pinu 1. Dociśnij klips prosto w dół, tak żeby wszystkie 8 styków siedziało na nóżkach. Nie zasilaj płyty.
5. **Sterownik (Windows, raz).** flashrom potrzebuje WinUSB: w Zadig wybierz urządzenie `1A86:5512` i zainstaluj WinUSB.
   (Na Linuksie nic nie trzeba.) flashrom na Windows: pakiet `flashrom` w MSYS2.
6. **Wykrycie, potem trzy odczyty i porównanie:**
   ```bash
   flashrom -p ch341a_spi                      # musi pokazać: GigaDevice "GD25Q80(B)" (1024 kB)
   flashrom -p ch341a_spi -r spi-1.bin
   flashrom -p ch341a_spi -r spi-2.bin
   flashrom -p ch341a_spi -r spi-3.bin
   sha256sum spi-*.bin                         # wszystkie trzy sumy muszą być identyczne
   ```
   - „No EEPROM/flash device found”: klips siedzi krzywo albo pin 1 jest odwrotnie. Popraw klips i wykryj ponownie.
   - Różne sumy: słaby styk. Popraw klips i odczytaj jeszcze raz.
7. Zrzuty trzymaj **poza Gitem i prywatnie**: zawierają adres MAC, numer seryjny i kod bezpieczeństwa egzemplarza.
   Nigdy nie uruchamiaj `flashrom -w` (zapis), chyba że przywracasz własny, sprawdzony zrzut.

## Co ustaliliśmy w ten sposób

Odczyt, mapa regionów i logi UART są w [dzienniku badań](research-log.md) i w `logs/`. Tabela faktów ze statusem
każdego punktu jest w [inwentarzu](inventory.md).
