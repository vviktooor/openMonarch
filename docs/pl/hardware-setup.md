# Podłączenie sprzętu: konsola UART i odczyt SPI

<p><a href="../hardware-setup.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Jak krok po kroku podłączaliśmy wszystko do płyty jednozatokowego WD My Cloud Home, dla każdego, kto chce
spróbować. Sprawdzone na jednym egzemplarzu (tam PASS, nigdzie indziej NOT VERIFIED). Tło: [przewodnik techniczny](technical-guide.md).

![Cały sprzęt użyty w projekcie, ponumerowany](../images/hardware-setup.jpg)

## Co jest potrzebne

| # | Element | Do czego |
|---|---|---|
| 1 | Adapter Waveshare USB TO TTL (pasuje każdy adapter USB-UART z trybem **3,3 V**) | konsola szeregowa płyty |
| 2 | Jego przewód z końcówkami dupont (żeńskimi) | adapter ↔ złącze J2 na płycie |
| 3 | Pendrive, FAT32 | start ratunkowy z USB (opcjonalnie) |
| 4 | Programator CH341A (czarna wersja) z zieloną przejściówką SOIC-8 w gnieździe ZIF | odczyt pamięci SPI |
| 5 | Klips testowy SOIC-8 z 8-żyłową taśmą | zaciśnięcie na układzie SPI bez lutowania |
| 6 | Układ SPI NOR GigaDevice GD25Q80 (8 nóżek, obok radiatora) | przechowuje bootloader |
| 7 | Złącze J2 (4 piny, na płycie opisane GND, RX, TX) | konsola UART |

Do tego: oryginalny zasilacz, PC z Windows albo Linuxem i program terminala (PuTTY albo Tera Term).

## Najpierw bezpieczeństwo

- **Przed podłączaniem lub odłączaniem czegokolwiek wyjmij wtyczkę zasilacza.** Na czas eksperymentów wyjmij dysk.
- Nigdy nie podawaj na płytę sygnału **5 V**. SoC pracuje na 3,3 V. Dlatego CH341A **nie** służy tu za adapter
  szeregowy: na jego pinach UART zmierzyliśmy około 5 V.
- Nie podłączaj przewodu VCC adaptera USB do płyty. Płyta ma zasilanie tylko z własnego zasilacza.
- Odczyt jest bezpieczny. Zapis do układu SPI może uceglić płytę: ta instrukcja tylko czyta.

## Otwarcie obudowy

Obudowę otworzyliśmy według tego filmu o rozbiórce:
[rozbiórka WD My Cloud Home na YouTube](https://www.youtube.com/watch?v=2s4O0jLNxMQ).
Pracuj powoli plastikowymi narzędziami; zatrzaski łatwo pękają. Przed dotykaniem płyty wyjmij dysk.

## Konsola UART z adapterem USB TO TTL

1. **Przełącznik napięcia:** na górnej krawędzi adaptera jest przełącznik opisany `5V | 3V3` (etykieta VCC).
   Ustaw go na **3V3** i przed podłączeniem sprawdź nadruk.
2. **Przewody na adapterze:** przewód adaptera ma dwie linie żył. Używamy **górnej linii**, tej od
   **RXD, TXD, GND, VCC**, nie dolnej (RTS, CTS, GND, 5V). Do płyty idą tylko RXD, TXD i GND.
3. **Przewód na płycie (J2, numer 7 na zdjęciu):** RX i TX na krzyż:

   | Adapter | Płyta J2 |
   |---|---|
   | TXD | RX |
   | RXD | TX |
   | GND | GND |
   | VCC | niepodłączony |

4. Włóż adapter do PC. Windows pokaże go jako port COM w Menedżerze urządzeń (u nas `COM6`).
5. Otwórz PuTTY albo Tera Term: Serial, ten port COM, **115200** bodów, **8N1**, bez kontroli przepływu.
6. Podłącz zasilacz do NAS-a. Od razu pojawią się komunikaty startu (`U-Boot`, `Realtek`…).
   Krzaczki oznaczają złą prędkość; brak czegokolwiek zwykle oznacza, że RX i TX nie są na krzyż.

Tera Term jest lepszy, jeśli później chcesz wysyłać pliki przez konsolę (YMODEM); PuTTY tego nie umie.

## Odczyt pamięci SPI programatorem CH341A

1. **Zworka programatora:** na CH341A załóż zworkę na piny **1–2** (tryb programowania). Piny 2–3 to tryb UART,
   który daje 5 V: na tej płycie nigdy go nie używaj.
2. **Klips do programatora:** taśma klipsa SOIC-8 kończy się zieloną przejściówką. Włóż ją do gniazda ZIF w pozycję
   oznaczoną **25xx** (układy SPI, część przy dźwigni, nie 24xx) i zamknij dźwignię. Pin 1 przejściówki musi trafić na pin 1 oznaczony na nadruku
   programatora; czerwona (kolorowa) żyła taśmy to pin 1. Zobacz numer 4 na zdjęciu.
3. **Znajdź układ:** 8-nóżkowy GD25Q80 obok radiatora (numer 6). Pin 1 oznacza mała kropka albo wcięcie na układzie.
4. **Całkowicie wyłącz płytę** (zasilacz wyjęty, dysk wyjęty). CH341A sam zasila układ napięciem 3,3 V.
5. **Załóż klips:** czerwona żyła na pin 1. Dociśnij prosto w dół, aż wszystkie 8 styków siądzie na nóżkach.
   GD25Q80 to układ 3,3 V, więc przejściówka 1,8 V nie jest potrzebna.
6. **Sterownik (Windows):** programem Zadig zainstaluj sterownik WinUSB dla urządzenia `1A86:5512`.
7. **Odczytaj trzy razy** i porównaj (flashrom 1.8 lub nowszy):
   ```bash
   flashrom -p ch341a_spi                      # wykrycie: musi pokazać GD25Q80(B), 1024 kB
   flashrom -p ch341a_spi -r spi-1.bin
   flashrom -p ch341a_spi -r spi-2.bin
   flashrom -p ch341a_spi -r spi-3.bin
   sha256sum spi-*.bin                         # wszystkie trzy muszą być identyczne
   ```
8. Zrzuty trzymaj **poza Gitem i prywatnie**: zawierają numer seryjny, adres MAC i `Security_Code`.
   Analizuj je offline narzędziami `tools/spi_map.py` i `tools/spi_deep.py`.

## Pendrive ratunkowy

- Pierwszy U-Boot ładuje `sata.uImage`, `rescue.sata.dtb` i `rescue.root.sata.cpio.gz_pad.img` z pendrive FAT32,
  gdy **trzymasz RESET podczas wkładania wtyczki zasilacza**. Na konsoli UART widać, że to się dzieje.
- Pełny działający przepis (z ręcznymi komendami startu) jest w
  [raporcie z instalacji Debiana](../../logs/2026-11-29/01-usb-rescue-and-debian-slot-b.pl.md).

## Rozwiązywanie problemów

| Objaw | Co zrobić |
|---|---|
| Brak portu COM | inny port USB lub kabel; zainstaluj sterownik adaptera |
| Krzaczki w konsoli | prędkość musi być 115200 8N1 |
| Pusta konsola | zamień RX i TX; sprawdź GND; czy płyta ma zasilanie? |
| flashrom nie widzi układu | klips źle siedzi (dociśnij, sprawdź pin 1), zworka nie na 1–2, brak sterownika WinUSB |
| Trzy odczyty się różnią | popraw klips i czytaj ponownie; nigdy nic nie zapisuj na podstawie różnych odczytów |

## Dalsze kroki

- Instalacja Debiana: [instrukcja wdrożenia](deployment.md).
- Codzienna obsługa NAS-a: [instrukcja użytkownika](user-guide.md).
