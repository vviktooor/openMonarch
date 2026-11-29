# Droga 1: dostęp SSH przez USB — analiza wstępna (2026-11-28)

<p><a href="../../research/ssh-over-usb-2026-11-28.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Cel: nieniszczący dostęp root/SSH do egzemplarza, bez zapisu na dysk ani do SPI.
Kontekst: w logu `logs/2026-11-28/06-uart-boot-original-disk.log` widać
`[validate_start_sshd] Root privilege is enabled, try to search sshd from USB...`,
a konsola UART kończy się na `/bin/login` → `Password:` (zablokowana hasłem, S-13).

## Co ustalono (z analizy źródeł, NOT VERIFIED dla tego egzemplarza)

| ID | Ustalenie | Źródło |
|---|---|---|
| H-SSH-1 | Fabryczny init WD ma krok `validate_start_sshd`, który **po spełnieniu warunku „Root privilege is enabled”** szuka sshd na USB. Warunku (skąd flaga) źródła nie opisują | log UART tego egzemplarza (string) |
| H-SSH-2 | Udokumentowana, powtarzalna droga to **USB rescue boot** (przycisk RESET przy starcie): bootloader ładuje z pendrive FAT32 pliki w katalogu głównym: `bluecore.audio`, `sata.uImage`, `rescue.sata.dtb`, `rescue.root.sata.cpio.gz_pad.img` | blog Lötzimmer cz. 2; `docs/pl/research/sources-2026-11-22.md` |
| H-SSH-3 | **Zagrożenie:** niektóre obrazy rescue **kasują dysk**, jeśli w initramfs brakuje katalogu `/omv` (relacja z komentarzy). Obraz musi dawać tylko powłokę/sshd i NIE instalować | blog Lötzimmer cz. 2 (ostrzeżenie w treści) |
| H-SSH-4 | Projekty budujące obraz rescue (Alpine + Dropbear) dla tego modelu: `dominicusin/alpine-wdmch-builder`, `qzydustin/wd-mycloudhome-linux-builder`. Domyślne hasło root w jednym z obrazów: `password` | `docs/pl/research/sources-2026-11-22.md` (strony repo nie udało się pobrać automatycznie 2026-11-28) |

## Wniosek roboczy

- Prosta wersja drogi 1 (wrzuć plik na USB → SSH) **nie jest potwierdzona**: stockowy `validate_start_sshd`
  jest warunkowy i nieudokumentowany, a gotowe obrazy rescue bywają **niszczące dla dysku**.
- Zgodnie z zasadą projektu (zrozumienie przed modyfikacją, bez działań niszczących bez zgody i dowodu)
  nie wolno podawać przepisu na USB, dopóki nie znamy **dokładnej, zweryfikowanej logiki** uruchamiania sshd.

## Bezpieczny następny krok (tylko odczyt, bez urządzenia WD)

Zdobyć i przeczytać **rzeczywisty skrypt init** tego egzemplarza (`validate_start_sshd` + logika rescue):
1. Wariant A (najpewniejszy, ten egzemplarz): wyjąć dysk, podłączyć do PC przez adapter SATA-USB,
   zamontować **tylko do odczytu** partycję z initramfs/rootfs, odczytać skrypt startowy. Nic nie zapisywać.
2. Wariant B: pobrać źródła GPL WD zbliżone do firmware z dysku (kernel 4.9.330, luty 2025) i odczytać
   skrypt z nich: `https://downloads.wdc.com/gpl/GPL_MCH_9.9.0-102_20251209.tar.xz` (do weryfikacji wersji).

Dopiero znając dokładny warunek i format, przygotujemy nieniszczący pendrive i opiszemy krok po kroku.

## Źródła

- Blog Lötzimmer, „Debian on WD My Cloud Home single-bay” cz. 2:
  `https://blog.loetzimmer.de/2021/01/debian-on-wd-my-cloud-home-single-bay.html`
- `github.com/dominicusin/alpine-wdmch-builder`, `github.com/qzydustin/wd-mycloudhome-linux-builder`
- `github.com/sgissi/wdmch-tools` (fwtablectl)
- Log UART tego egzemplarza: `logs/2026-11-28/06-uart-boot-original-disk.log`

## Uzupełnienie (2026-11-28 wieczór): dokładny mechanizm z tego egzemplarza

Odczytano skrypt `/script/system_init` z obrazu `image.cfs` (squashfs) partycji SYSTEM_A,
zamontowanej **tylko do odczytu** (WSL, `blockdev --setro` + `mount -o ro,noload`, montaż „bare”).
Dysku nie zmodyfikowano. To dowód z tego egzemplarza (PASS), nie z literatury.

Funkcja `validate_start_sshd()` uruchamia sshd tylko, gdy spełnione są **wszystkie trzy** warunki:

| Warunek | Szczegół |
|---|---|
| A | Istnieje plik-flaga `enable_root` na partycji CONFIG (tu `/wd_config/enable_root`). Bez niego skrypt kasuje `$DATA_PATH/ssh` i nie startuje sshd. **To wymaga ZAPISU na oryginalny dysk (partycja CONFIG, vfat).** |
| B | Na USB (FAT), do 2 katalogów w głąb, pliki w jednym folderze: `sshd`, `sshd.cert`, `id_ecdsa.pub` (klucz publiczny użytkownika) |
| C | `sshd.cert` musi przejść `fw_verify` (podpis WD dla danego MODEL). Zwykły `sshd` bez podpisu WD **nie przejdzie**. |

Konfiguracja sshd generowana przez skrypt: port 22, tylko `root`, tylko klucz (`PasswordAuthentication no`),
`authorized_keys` = `id_ecdsa.pub` z USB.

### Wniosek (koryguje wcześniejszy plan)

- Droga „USB + SSH” **nie jest w pełni nieniszcząca**: wymaga drobnego zapisu `enable_root` na partycję CONFIG.
  CONFIG nie zawiera danych użytkownika (te są na DISKVOLUME1), ale to i tak zapis na oryginalny dysk →
  obowiązuje zgoda właściciela i bramka G0 (najpierw zabezpieczyć kopie).
- Potrzebny **podpisany przez WD pakiet sshd** (`sshd` + `sshd.cert`). Do ustalenia: skąd go wziąć
  (wyciek społecznościowy dla „monarch”/MODEL, albo inna droga). Bez niego ta ścieżka nie zadziała.

### Mapa partycji dysku (z odczytu RO)

24 partycje GPT: FW_TABLE, KERNEL_A/B/GOLD (Image ARM64), ROOTFS_A/B/GOLD (32 MB, ramdysk gzip),
FDT_*, AFW_*, BOOTCODE32/64, BL31, BL32, CONFIG (vfat), SYSTEM_A/B (ext4 800 MB, każda = `image.cfs`
squashfs xz, zbudowany 2025-11-24), CACHE, DATA (ext4 2 GB), SWAP, DISKVOLUME1 (ext4 3,6 TB — dane + kopie).

### Stan kopii hypervisora na dysku (weryfikacja RO, bramka G0)

Potwierdzono: ten egzemplarz to NAS z kopiami home labu właściciela. Na DISKVOLUME1, w katalogu kopii,
253 pliki, ok. 1209 GB, w tym po 14 pełnych kopii dwóch usuniętych VM (najnowsze z 2026-11-22, chronione).
Sprawdzono istnienie i rozmiary; **integralności (zstd -t / vma) nie testowano**.
Kopie istniały **tylko tutaj** → przed jakimkolwiek zapisem na dysk trzeba je było zabezpieczyć.
