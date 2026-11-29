# Droga do roota: boot własnego Linuksa 6.18 z USB (2026-11-29)

<p><a href="../../research/linux-6.18-usb-boot-2026-11-29.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Cel: uzyskać root na egzemplarzu **bez zapisu** na SPI ani HDD i **bez podpisu WD**.
Kontekst: droga „USB + sshd na stocku” jest zablokowana — patrz `docs/pl/research/ssh-over-usb-2026-11-28.md`
(warunek C: `sshd.cert` musi przejść `fw_verify` podpisem WD; publicznie brak takiego pakietu dla
single-bay „monarch”). Dlatego szukamy drogi, która nie karmi stockowego initu, tylko uruchamia
nasz własny kernel.

## Status: HIPOTEZA (NOT VERIFIED dla tego egzemplarza)

Wszystko poniżej pochodzi z README projektów społeczności, nie z testu na naszej płycie.
PASS dopiero po udanym boocie z USB potwierdzonym logiem UART. Późniejszy wynik: start z USB PASS 2026-11-29,
zob. `logs/2026-11-29/01-usb-rescue-and-debian-slot-b.pl.md`.

## Ustalenia (źródła społeczności, 2026-11-29)

| ID | Ustalenie | Źródło |
|---|---|---|
| H-L618-1 | Istnieją **świeże porty Linuksa 6.18** dokładnie na ten model (RTD1295, kryptonim „monarch”) | `github.com/okura1234/monarch-6.18`, `github.com/qzydustin/wd-mch-kernel`, baza `github.com/Fireblossom/wd-mch-kernel` |
| H-L618-2 | `okura1234/monarch-6.18` opisuje **boot ratunkowy z USB**, który wg autora „nie dotyka niczego na flashu ani dysku urządzenia”. Ładuje z pendrive (GPT/FAT) pliki: `rescue.sata.dtb`, `sata.uImage` (surowy, załatany `Image` + padding, bez mkimage), `rescue.root.sata.cpio.gz_pad.img` (gzip cpio dopełniony do dokładnie 4 194 304 B) | README okura1234/monarch-6.18 |
| H-L618-3 | Wyzwalacz boot z USB: **przycisk RESET przy starcie** (loader szuka pliku-znacznika, u nas wcześniej `bluecore.audio`), albo „gdy brak partycji factory”. Czy single-bay ma dedykowany przycisk USB-install — niepotwierdzone | README okura + `docs/pl/research/ssh-over-usb-2026-11-28.md` (H-SSH-2) |
| H-L618-4 | `qzydustin/wd-mch-kernel` = **flashowanie slotu B** na dysku (surowe sektory SATA: `fw_table.bin` @0x22/0x10, `mch.dtb` @0x31000/0x38, `Image-6.18.40-mch` @0x33800/0x8110). Wymaga wcześniej Debiana 13 arm64 na `/dev/md1`. To droga **stałej** instalacji — **zapis na dysk** | README qzydustin/wd-mch-kernel (release r7) |
| H-L618-5 | Build: `tools/monarch/patch-header.py arch/arm64/boot/Image` (przed pakowaniem), `make LOCALVERSION= Image modules dtbs` (ARCH=arm64, CROSS_COMPILE), pakowanie surowe (nie gzip), `dd`-append 512 KB zer | README okura/qzydustin |

## Zagrożenie do przeniesienia z poprzedniej analizy

H-SSH-3 (`docs/pl/research/ssh-over-usb-2026-11-28.md`): **niektóre obrazy rescue KASUJĄ dysk**, jeśli initramfs
odpala instalator (np. brak katalogu `/omv`). Nasz obraz rescue musi dawać **wyłącznie powłokę** (i ew.
dropbear), bez żadnego kroku instalacyjnego. To warunek bezbłędności drogi nieniszczącej.

## Rekomendowany plan (nieniszczący)

1. Zbudować własny obraz rescue: `sata.uImage` (kernel 6.18 + załatany nagłówek), `rescue.sata.dtb`,
   `rescue.root.sata.cpio.gz_pad.img` z **minimalnym** initramfs (busybox + powłoka, BEZ instalatora).
2. Zapisać na pendrive FAT + plik-znacznik wyzwalający boot z USB.
3. Boot z USB **przy odłączonym dysku danych** (najpierw bez HDD, żeby fizycznie wykluczyć zapis),
   obserwacja przez UART. Dopiero potem ew. z dyskiem podłączonym tylko do odczytu.
4. Potwierdzić: brak zapisu na SPI/HDD (porównać SPI przed/po jak w `logs/2026-11-28/05-spi-after-disk-test.pl.md`).
5. Dopiero gdy to działa → rozważyć **stałą** instalację Debiana (droga qzydustin, slot B) —
   to zapis na dysk → osobna zgoda właściciela + bramka G0.

## Pytania otwarte (do rozstrzygnięcia przed testem na sprzęcie)

- Dokładny, zweryfikowany wyzwalacz boot z USB dla single-bay (RESET vs brak factory vs przycisk).
- Czy boot rescue na pewno nie pisze nic na dysk/SPI (twierdzenie autora, do zweryfikowania pomiarem).
- Gdzie budujemy kernel (kontener chmurowy z cross-toolchainem aarch64, czy WSL właściciela).
- Czy jest gotowy obraz rescue (uniknięcie kompilacji od zera) — na razie nie znaleziono.

## Źródła

- `github.com/okura1234/monarch-6.18` (port „Monarch”, boot rescue z USB)
- `github.com/qzydustin/wd-mch-kernel` (flashowanie slotu B, Debian 13 na /dev/md1)
- `github.com/Fireblossom/wd-mch-kernel` (baza portu 4.9 → 6.18)
- `github.com/symops/monarch-4.9.330` (źródła GPL producenta — referencja sprzętowa; niepobrane)
- `docs/pl/research/ssh-over-usb-2026-11-28.md` (mechanizm stock sshd, zagrożenie kasowania dysku)
