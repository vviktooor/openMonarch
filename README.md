<p>
  <img src=".github/readme/banner.svg" width="100%" alt="WR · openMonarch: Open Linux for WD My Cloud Home">
</p>

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="README.pl.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

<p>
  <img alt="status: active" src="https://img.shields.io/badge/status-active-20C9B0?style=flat-square&labelColor=121B2B">
  <img alt="stack: RTD1295 · Debian 13 · Python" src="https://img.shields.io/badge/stack-RTD1295%20%C2%B7%20Debian%2013%20%C2%B7%20Python-3267E9?style=flat-square&labelColor=121B2B">
  <img alt="license: MIT and CC BY 4.0" src="https://img.shields.io/badge/license-MIT%20%C2%B7%20CC%20BY%204.0-526077?style=flat-square&labelColor=121B2B">
</p>

**Reverse engineering and an open Linux for the single-bay WD My Cloud Home (Realtek RTD1295, codename "Monarch").**
We map the hardware and the boot chain, keep every step recoverable, and run current Debian on the original board and disk.
Community project, not affiliated with Western Digital.

[Research log](docs/research-log.md) · [Inventory](docs/inventory.md) · [Debian install report](logs/2026-11-29/01-usb-rescue-and-debian-slot-b.md)

## Features

- **Recoverability first**: read-only methods first; SPI or disk writes only after a verified copy and separate approval.
- **Evidence**: raw tool output in `logs/`, every fact has a status (PASS / FAIL / NOT VERIFIED / BLOCKED).
- **Debian 13 on the original hardware**: Fireblossom's Linux 6.18 kernel in boot slot B, Debian on the data partition, Samba NAS.
- **No dumps in Git**: firmware and disk images stay outside the repository, only their SHA-256 (`tools/check_no_dumps.py`).
- **Never boot the GOLD slot**: it triggers a factory reset that formats the disk.

## Compatibility

| Item | Status |
|---|---|
| WD My Cloud Home, **single-bay** (board "monarch", RTD1295, 1 GB RAM) | tested on one unit |
| WD My Cloud Home **Duo** and other RTD129x devices | not supported, not tested |
| SPI NOR GigaDevice GD25Q80 (1 MiB), bootloader U-Boot 4.2.2 + 2015.07 | read and analysed |
| Factory WD OS with kernel 4.9.330 (2025) on a WD40EFAX 4 TB disk | analysed before replacement |
| Debian 13.8 arm64 + kernel 6.18.40 (Fireblossom r7) in slot B | boots, network, SSH, Samba: PASS |

Everything here was verified on one unit only. Firmware revisions differ between units, so treat each step as a hypothesis on yours.
"WD", "Western Digital" and "My Cloud" are trademarks of Western Digital Corporation, used here only to name the hardware.
No WD firmware is distributed in this repository.

## Quick start

Requirements: Python 3, Git. For hardware work: a 3.3 V USB-UART adapter, and for SPI reads a CH341A with a SOIC-8 clip and flashrom 1.8+.

```bash
git clone https://github.com/vviktooor/openMonarch.git
cd openMonarch
python3 tools/check_no_dumps.py
```

## Usage

- Analyse your own SPI dump (read only, offline): `python3 -I tools/spi_map.py <dump.bin> > map.md`, then
  `python3 -I tools/spi_deep.py <dump.bin> <output_dir>`.
- Patch only the slot B entries of your own disk's `fw_table`: `python3 tools/patch_fwtable.py STOCK_FW IMAGE DTB OUT_FW`.
- Install route used here: [deployment guide](docs/deployment.md), evidence in the [Debian install report](logs/2026-11-29/01-usb-rescue-and-debian-slot-b.md).
  It writes to the disk. Copy your data and partitions 1–23 first.

## Languages

English is the default. Polish is fully available: [README.pl.md](README.pl.md), `docs/pl/`, and `*.pl.md` next to each log analysis.

## Repository layout

| Where | What |
|---|---|
| `docs/` | Requirements, inventory, research log, plans and source analyses (English); `docs/pl/` in Polish |
| `logs/YYYY-MM-DD/` | Raw tool and UART output (`.log`, `.txt`) and their analyses (`.md` English, `.pl.md` Polish) |
| `tools/` | Python helper scripts (standard library only) |
| `dumps/` | Only `SHA256SUMS`; the dumps themselves never enter Git |
| `docs/images/` | Photos used by the guides (no serial numbers or MAC) |
| `measurements/` | Measurements |

## Tests and quality

```bash
python3 tools/check_no_dumps.py
python3 .github/wr/repo_check.py .
```

| Check | Result | Date |
|---|---|---|
| `check_no_dumps.py` | PASS | 2026-11-29 |
| `repo_check.py` (WR gate) | PASS | 2026-11-29 |

## Documentation

- [Hardware setup](docs/hardware-setup.md) · [Deployment guide](docs/deployment.md) · [User guide](docs/user-guide.md) · [Technical guide](docs/technical-guide.md)
- [Requirements and decisions](docs/requirements.md)
- [Facts and hypotheses register](docs/inventory.md)
- [Research log](docs/research-log.md)
- [Debian 13 + NAS plan](docs/debian-nas-plan.md)
- Source analyses: [community projects](docs/research/sources-2026-11-22.md), [SSH over USB](docs/research/ssh-over-usb-2026-11-28.md), [Linux 6.18 USB boot](docs/research/linux-6.18-usb-boot-2026-11-29.md)

## Status and plan

| Stage | Status |
|---|---|
| 0–5 Inventory, SPI dump, UART, boot chain | done (see [requirements](docs/requirements.md)) |
| 7–8 USB boot, Debian 13 in slot B | PASS (2026-11-29) |
| 9 NAS (SSH, NTP, Samba, static address) | PASS; stability under heavy writes and nightly backups NOT VERIFIED |
| 6, 10 | not started |

## License

Code (`tools/`, `.github/`) under the [MIT License](LICENSE). Documentation and logs under
[CC BY 4.0](LICENSE-DOCS.md). Third-party projects referenced here keep their own licences. Author: WR.

Found a bug or have an idea? [Open an issue](../../issues).
