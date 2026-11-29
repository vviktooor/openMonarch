# Requirements register: openMonarch

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="pl/requirements.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Author: WR

## Goal

Understand the hardware and boot chain of the single-bay WD My Cloud Home, keep full recovery possible,
then run a current Linux (Debian, Samba, SSH, light containers) on the original board with the original disk.

## Assumptions and decisions

- D-001 (2026-11-22, owner): stages 0–10 in the order of the brief; understanding and recovery first.
- D-002 (2026-11-22, owner): read the SPI chip JEDEC ID without measuring the programmer voltages first;
  risk knowingly accepted by the owner.
- D-003 (2026-11-22, owner): tools on Windows: MSYS2 + flashrom 1.8.0 + Zadig (WinUSB).
- D-004 (2026-11-22, WR): binary dumps outside git; the repository holds only SHA-256 sums and analyses.
- D-005 (2026-11-22, owner): private GitHub repository, Conventional Commits.
- D-006 (2026-11-22, owner): repository name `openmonarch` (now `openMonarch`); publication possible later,
  hence no binaries in git history.
- D-007 (2026-11-22, owner): UART through a dedicated 3.3 V USB-UART adapter instead of a CH341A with a diode/resistor.
- D-008 (2026-11-28, owner): after the Debian install the NAS = Debian + Samba configured by Ansible (no OpenMediaVault at first).
- D-009 (2026-11-29, owner): install Debian 13 + the Fireblossom kernel in slot B directly on the original 4 TB disk
  (no rehearsal on a spare disk), after a read-only copy of partitions 1–23.
- D-010 (2026-11-29, owner): the repository is prepared for publication: English by default with full Polish versions,
  MIT for code, CC BY 4.0 for documentation.

## Stages and acceptance criteria

### F-000 Inventory
- AC-000.1: the model number on the label confirms the single-bay variant (photo).
- AC-000.2: the state of the user data backup from the HDD is known and recorded.
- Status: NOT VERIFIED (AC-000.2: copy made 2026-11-28, see the research log)

### F-002 Electrical validation
- AC-002.1: SPI chip JEDEC ID read and consistent with the datasheet of the variant (flashrom log).
- AC-002.2: chip VCC voltage measured during operation (entry in `measurements/`).
- AC-002.3: UART pinout and voltage measured before connecting the adapter.
- Status: NOT VERIFIED

### F-003 Firmware acquisition
- AC-003.1: at least 3 full SPI reads with identical SHA-256 (log + sums in the repository). PASS (2026-11-22).
- AC-003.2: HDD image or at least the system partitions with SHA-256 sums, stored outside git. PASS (2026-11-29, partitions 1–23).
- Status: PASS

### F-005 Boot chain
- AC-005.1: full UART log of the factory boot saved in `logs/`. PASS (2026-11-28, with the original disk).
- AC-005.2: established what the SPI NOR physically contains (evidence from the dump analysis). PASS (2026-11-22/28).
- Status: PASS

### F-008 Own Linux on the original hardware
- AC-008.1: own kernel boots from USB with a console on UART, without writing to SPI or the disk.
- AC-008.2: Debian 13 boots from the disk on its own (no USB, no RESET) to a login prompt.
- Status: PASS (2026-11-29, `logs/2026-11-29/01-usb-rescue-and-debian-slot-b.md`)

### F-009 NAS
- AC-009.1: SSH with key login, time sync, Samba share reachable from another computer.
- AC-009.2: after a reboot the NAS comes back by itself at its static address with all services.
- AC-009.3: a large copy (hundreds of GB) and a nightly hypervisor backup finish without the network dropping.
- Status: AC-009.1 and AC-009.2 PASS; AC-009.3 NOT VERIFIED

Stages 6 and 10: criteria will be added when they start (YAGNI).

## Change register

| ID | Date | Change | Impact | Approved by |
| --- | --- | --- | --- | --- |
| C-001 | 2026-11-29 | Repository restructured to the WR standard (English names, EN/PL docs, licences) | paths of documents and logs changed | owner |
