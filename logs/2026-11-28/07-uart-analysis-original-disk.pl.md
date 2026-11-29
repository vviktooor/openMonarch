# Log UART: start z oryginalnym dyskiem (2026-11-28)

<p><a href="07-uart-analysis-original-disk.md"><img alt="English" src="https://img.shields.io/badge/English-526077?style=flat-square"></a>&nbsp;<img alt="Polski" src="https://img.shields.io/badge/Polski-20C9B0?style=flat-square"></p>

Autor: WR. Źródło: `06-uart-boot-original-disk.log` (PuTTY, COM6, 115200 8N1, tylko odbiór, nic nie wpisywano).
Warunki: oryginalny dysk, **bez kabla sieciowego**, bez przycisku RESET, programator odłączony.
Oryginał poza repo (na PC właściciela, 59 521 B, SHA-256 `07a65391af55063e5a64d34599760f29ec12718b95963d5145920233a5f70ea3`).
W repo zredagowano: numer seryjny NAS i dysku, MAC, nazwę hosta.

## Fakty (PASS, z tego egzemplarza)

| # | Obserwacja |
|---|---|
| O-01 | Dysk WDC WD40EFAX-68JH4N1 (4 TB), firmware 83.00A83; GPT v3, **24 partycje** (`sda1..sda24`) |
| O-02 | U-Boot 32 czyta `bootConfig` (16 B) z partycji `CONFIG` (start 0x6a000) → `BOOT_STATE_NO_OTA` |
| O-03 | `LOAD NORMAL FW TABLE(2)`, tabela FW pod 0x4400, 13 wpisów; kernel, DT, rootfs, firmware audio ładowane z dysku pod adresy 0x03000000, 0x01F00000, 0x02200000, 0x01B00000 (zgodnie z env, S-07) |
| O-04 | `Setting bootargs to A`; węzeł `/factory` w DT: `bootstate="0"`, `bna="0"`, `nbr="F"`, `cbr="A"`, `ver="4.2.2"` |
| O-05 | Drugi etap: U-Boot 2015.07-g5a4a178-dirty ładowany ze SPI (obszar „rescue” 0x9E020) wraz z BL31; `DRAM: 1 GiB`; `Hit any key to stop autoboot: 0` |
| O-06 | Kernel **Linux 4.9.330** (`#1 SMP PREEMPT Wed Feb 12 2025`, gcc 10.2.1 Debian), cmdline `… androidboot.hardware=monarch androidboot.storage=sata …` |
| O-07 | Pamięć: `713164K/1048576K available` — wyjaśnia „1 GB / ~730 MB użytkowe” ze źródeł i `DRAM: 256 MiB` U-Boota 32 |
| O-08 | initramfs (`model=monarch2`): `e2fsck` + `resize2fs` partycji 19–22 („Nothing to do”), montaż `sda24` (dane) |
| O-09 | Userspace WD (nasadmin, connservice, monit, otaclient). `[validate_start_sshd] Root privilege is enabled, try to search sshd from USB...` |
| O-10 | Konsola na UART: `Please press Enter to activate this console.` (nie naciskano) |
| O-11 | Brak `GOLD`, `mke2fs`, `do_reset`. Koniec logu: `ata1: hard resetting link` + szum = odłączenie zasilania |

## Wnioski

- B-01 (łańcuch startu): **PASS** — ROM → FSBL → U-Boot 32 (SPI) → `bootConfig` + tabela FW z SATA → U-Boot 64 + BL31 (SPI) → kernel+DT z dysku.
- B-03 (24 partycje): **PASS**. B-04 (`bootConfig` na partycji CONFIG): **PASS**. B-08: U-Boot ładuje kernel z wewnętrznego SATA — **PASS** (alpine-builder się mylił).
- Na dysku jest zaktualizowany system WD (kernel z 2025), nie fabryczny z 2016.

## Hipotezy (NOT VERIFIED)

- O-10: konsola UART może dawać powłokę bez hasła. Test (Enter) wymaga zgody — to już interakcja.
- O-09: system szuka `sshd` na USB, gdy „root privilege” jest włączone; flaga i warunki nieznane.
