<p>
  <img src=".github/readme/banner.pl.svg" width="100%" alt="WR · openMonarch: Otwarty Linux dla WD My Cloud Home">
</p>

<p><a href="README.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

<p>
  <img alt="status: aktywny" src="https://img.shields.io/badge/status-aktywny-20C9B0?style=flat-square&labelColor=121B2B">
  <img alt="stack: RTD1295 · Debian 13 · Python" src="https://img.shields.io/badge/stack-RTD1295%20%C2%B7%20Debian%2013%20%C2%B7%20Python-3267E9?style=flat-square&labelColor=121B2B">
  <img alt="licencja: MIT i CC BY 4.0" src="https://img.shields.io/badge/licencja-MIT%20%C2%B7%20CC%20BY%204.0-526077?style=flat-square&labelColor=121B2B">
</p>

**Inżynieria wsteczna i otwarty Linux dla jednozatokowego WD My Cloud Home (Realtek RTD1295, kryptonim „Monarch”).**
Mapujemy sprzęt i łańcuch startu, każdy krok zostawiamy odwracalny i uruchamiamy aktualnego Debiana na oryginalnej płycie i dysku.
Projekt społecznościowy, niepowiązany z Western Digital.

[Dziennik badań](docs/pl/research-log.md) · [Inwentarz](docs/pl/inventory.md) · [Raport z instalacji Debiana](logs/2026-11-29/01-usb-rescue-and-debian-slot-b.pl.md)

## Funkcje

- **Najpierw możliwość powrotu**: najpierw metody tylko do odczytu; zapis na SPI lub dysk dopiero po sprawdzonej kopii i osobnej zgodzie.
- **Dowody**: surowe wyjście narzędzi w `logs/`, każdy fakt ma status (PASS / FAIL / NOT VERIFIED / BLOCKED).
- **Debian 13 na oryginalnym sprzęcie**: kernel Linux 6.18 od Fireblossom w slocie startowym B, Debian na partycji danych, NAS na Sambie.
- **Bez zrzutów w Gicie**: obrazy firmware i dysków zostają poza repo, w repo tylko ich SHA-256 (`tools/check_no_dumps.py`).
- **Nigdy nie uruchamiać slotu GOLD**: wywołuje reset fabryczny, który formatuje dysk.

## Zgodność

| Element | Status |
|---|---|
| WD My Cloud Home, **jednozatokowy** (płyta „monarch”, RTD1295, 1 GB RAM) | przetestowany na jednym egzemplarzu |
| WD My Cloud Home **Duo** i inne urządzenia RTD129x | nieobsługiwane, nietestowane |
| SPI NOR GigaDevice GD25Q80 (1 MiB), bootloader U-Boot 4.2.2 + 2015.07 | odczytany i przeanalizowany |
| Fabryczny WD OS z kernelem 4.9.330 (2025) na dysku WD40EFAX 4 TB | przeanalizowany przed wymianą |
| Debian 13.8 arm64 + kernel 6.18.40 (Fireblossom r7) w slocie B | startuje, sieć, SSH, Samba: PASS |

Wszystko tutaj sprawdzono na jednym egzemplarzu. Wersje firmware różnią się między egzemplarzami, więc na swoim traktuj każdy krok jak hipotezę.
„WD”, „Western Digital” i „My Cloud” to znaki towarowe Western Digital Corporation, użyte tu tylko do nazwania sprzętu.
Repo nie rozpowszechnia żadnego firmware WD.

## Szybki start

Wymagania: Python 3, Git. Do pracy ze sprzętem: adapter USB-UART 3,3 V, a do odczytu SPI CH341A z klipsem SOIC-8 i flashrom 1.8+.

```bash
git clone https://github.com/vviktooor/openMonarch.git
cd openMonarch
python3 tools/check_no_dumps.py
```

## Użycie

- Analiza własnego zrzutu SPI (tylko odczyt, offline): `python3 -I tools/spi_map.py <zrzut.bin> > mapa.md`, potem
  `python3 -I tools/spi_deep.py <zrzut.bin> <katalog_wyników>`.
- Zmiana tylko wpisów slotu B w `fw_table` z własnego dysku: `python3 tools/patch_fwtable.py STOCK_FW IMAGE DTB OUT_FW`.
- Droga instalacji użyta tutaj: [instrukcja wdrożenia](docs/pl/deployment.md), dowody w [raporcie z instalacji Debiana](logs/2026-11-29/01-usb-rescue-and-debian-slot-b.pl.md).
  Zapisuje na dysk. Najpierw skopiuj swoje dane i partycje 1–23.

## Języki

Domyślnie angielski. Polski jest w pełni dostępny: ten plik, `docs/pl/` i `*.pl.md` obok każdej analizy logów.

## Układ repozytorium

| Gdzie | Co |
|---|---|
| `docs/` | Wymagania, inwentarz, dziennik badań, plany i analizy źródeł (po angielsku); `docs/pl/` po polsku |
| `logs/RRRR-MM-DD/` | Surowe wyjście narzędzi i UART (`.log`, `.txt`) oraz ich analizy (`.md` po angielsku, `.pl.md` po polsku) |
| `tools/` | Skrypty pomocnicze w Pythonie (tylko biblioteka standardowa) |
| `dumps/` | Tylko `SHA256SUMS`; same zrzuty nigdy nie trafiają do Gita |
| `docs/images/` | Zdjęcia do instrukcji (bez numerów seryjnych i MAC) |
| `measurements/` | Pomiary |

## Testy i jakość

```bash
python3 tools/check_no_dumps.py
python3 .github/wr/repo_check.py .
```

| Kontrola | Wynik | Data |
|---|---|---|
| `check_no_dumps.py` | PASS | 2026-11-29 |
| `repo_check.py` (bramka WR) | PASS | 2026-11-29 |

## Dokumentacja

- [Podłączenie sprzętu](docs/pl/hardware-setup.md) · [Instrukcja wdrożenia](docs/pl/deployment.md) · [Instrukcja użytkownika](docs/pl/user-guide.md) · [Przewodnik techniczny](docs/pl/technical-guide.md)
- [Wymagania i decyzje](docs/pl/requirements.md)
- [Rejestr faktów i hipotez](docs/pl/inventory.md)
- [Dziennik badań](docs/pl/research-log.md)
- [Plan Debian 13 + NAS](docs/pl/debian-nas-plan.md)
- Analizy źródeł: [projekty społeczności](docs/pl/research/sources-2026-11-22.md), [SSH przez USB](docs/pl/research/ssh-over-usb-2026-11-28.md), [start Linuksa 6.18 z USB](docs/pl/research/linux-6.18-usb-boot-2026-11-29.md)

## Status i plan

| Etap | Status |
|---|---|
| 0–5 Inwentaryzacja, zrzut SPI, UART, łańcuch startu | zrobione (zob. [wymagania](docs/pl/requirements.md)) |
| 7–8 Start z USB, Debian 13 w slocie B | PASS (2026-11-29) |
| 9 NAS (SSH, NTP, Samba, stały adres) | PASS; stabilność przy dużym zapisie i nocne kopie NOT VERIFIED |
| 6, 10 | nierozpoczęte |

## Licencja

Kod (`tools/`, `.github/`) na [licencji MIT](LICENSE). Dokumentacja i logi na
[CC BY 4.0](LICENSE-DOCS.md). Projekty innych autorów, do których się odwołujemy, mają własne licencje. Autor: WR.

Masz problem albo pomysł? [Zgłoś issue](../../issues).
