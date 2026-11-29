# Research log

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="pl/research-log.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Entry format: date · stage · what was done · result · status · evidence.

---

## 2026-11-22 · Stage 0 · Project start

- Created the documentation structure (README, inventory, research notes, photos, logs, measurements,
  a private dumps folder). Status: PASS (files exist).
- The `wr-homedev-os` v4.3 skill was available in the session and applied to the rules (statuses,
  KISS, approvals, authorship). The `wr.py verify` check does not apply: this is a hardware project,
  not an application. Status: NOT VERIFIED (deliberately not run).

## 2026-11-22 · Stage 0 · Source research

- Cloned 4 repositories read-only, checked issues/PRs/forks via the GitHub search API, read the
  dft.wiki article. No scripts were run.
- Result: `docs/research/sources-2026-11-22.md`. Hypothesis register extended
  (`docs/inventory.md`, sections B–D).
- Key findings (from literature, NOT VERIFIED for our unit):
  - boot chain ROM → bootcode/BL31 → U-Boot 2015.07 → kernel from the SATA disk via fw_table;
  - A/B/GOLD slots; GOLD performs a factory reset with formatting, never boot it;
  - no source describes the SPI NOR contents or the UART pads;
  - the R16008882 repository targets the MCH Duo and is out of scope;
  - alpine-builder and Fireblossom contradict each other on booting from SATA (B-08).
- Status: PASS (analysis done, sources recorded).

## 2026-11-22 · Stage 0 · Step 0.1 handed to the owner

- Identify the variant from the label, device state, state of the data backup, list of equipment.
- Status: waiting for data.

## 2026-11-22 · Stage 0/2 · Findings from an earlier chat (pasted transcript)

- The owner pasted a transcript of a conversation from another chat. Taken over as hypotheses (H-07..H-09, T-01, T-02).
- The transcript contains **no** voltage measurement and no flashrom or CH341A software output.
  Nothing with the programmer had been verified yet. Status: NOT VERIFIED.
- Claims from that chat with no source in our analysis (UART root lock "at the end of 2022",
  firmware signing, USB boot lock in newer firmware): NOT VERIFIED, to check in Stage 5.
- Owner's computer: Windows x64 (flashrom on Windows needs the WinUSB driver;
  alternative: NeoProgrammer/AsProgrammer with the CH341 driver). Installations only with approval.

## 2026-11-22 · Stage 2 · Step 2.1 handed over: programmer voltages at the clip

- Programmer + adapter + clip assembled, clip NOT on the chip, USB plugged in.
- Measurement on the clip contacts: pin 4 (GND) → pin 8 (VCC), pin 4 → pin 1 (CS).
- Abort condition: any reading > 3.6 V.
- Status: waiting for result.

## 2026-11-22 · Stage 2 · SPI chip JEDEC ID read

- Step 2.1 (voltage measurement) skipped by the owner's decision (D-002, risk accepted).
- Installed with approval: MSYS2 20260927 (winget, hash verified), flashrom 1.8.0 (pacman),
  Zadig 2.9 (Akeo signature: Valid). The owner switched the CH341A driver to WinUSB.
- `flashrom -p ch341a_spi` (probe only): `Found GigaDevice flash chip "GD25Q80(B)" (1024 kB, SPI)`.
  The libusb warning "Cannot detach the existing USB driver" did not get in the way.
  Log: `logs/2026-11-22/01-flashrom-probe.txt`.
- Interpretation: the chip is alive and answers correctly through the in-circuit clip (board unpowered).
  3.3 V family, 1 MiB. Matches hypothesis H-04. Status: PASS (AC-002.1 partly: no raw ID).
- Repository: private `vviktooor/openmonarch` (D-005, D-006). Binary dumps kept out of git (D-004).
- Next step: 3× full read `-r`, compare SHA-256 (AC-003.1).

## 2026-11-22 · Stage 3 · Full SPI NOR read

- 3× `flashrom -p ch341a_spi -r`, each exit code 0, about 9 s. Size 1,048,576 B, identical SHA-256:
  `4088aa673dd6c719aea746f79150f65b498988ffb27e2255c93344157c32d80a`. Status: **PASS (AC-003.1)**.
- Dumps: on the owner's PC in two locations outside git; the repository holds only `dumps/SHA256SUMS` and logs.
- First observations (ASCII strings, `logs/2026-11-22/05-dump-strings.txt`), register C2:
  Realtek FSBL → U-Boot 2012.07 (32-bit, prompt `Realtek>`) → loads BL31 + "U-Boot 64"
  (2015.07-g5a4a178, 2016-06-22) + OP-TEE. Matches the Fireblossom boot chain description (B-01).
  Hypothesis B-02 ("the bootloader is in SPI") strongly supported, still to be confirmed by a UART log.
- Privacy risk: the string `11720412623` (S-05) might identify the unit.
  Review and clean logs before any publication of the repository.
- Next step: analyse the dump structure (region map, headers, U-Boot environment) in a sandbox,
  then a passive UART log.

## 2026-11-22 · Stage 4 · SPI dump region map (offline, on the owner's PC)

- `tools/spi_map.py` (stdlib, read-only) on `gd25q80_1.bin` (SHA-256 matches). Result: `logs/2026-11-22/06-spi-map.md`.
- Hypothesis "raw U-Boot env at 0x10000/0x18000": **FAIL**. These are two copies of a tar archive
  `tmp/factory/` with `env.txt` (CRC OK). The copies differ only in `cbr`/`nbr`, a trace of slot switching.
- S-05 explained: the digit string is the tar mtime (2012-02-20), not an identifier. The identifiers (`serial`,
  `ethaddr`, `Security_Code`) are in the env and were redacted.
- 236 KiB of free space at the end of the chip (0xC5000–0x100000).
- Next step: passive UART log of a factory boot (confirms B-01/B-02, secure boot S-04, boot slot).

## 2026-11-22 · Scope and UART

- Owner: current scope = the board; HDD data not critical, HDD disconnected.
- No 3.3 V USB-UART adapter, purchase recommended (CP2102/FT232RL/CH340 with 3.3 V). The UART mode of the
  black CH341A rejected (5 V level). UART status: BLOCKED (missing tool).
- Proposal: boot experiments on a spare SATA disk, the original HDD as reference.
- Correction: a passive UART log only needs the CH341A in UART mode (jumper 2–3), connected only
  GND + board TX → programmer RX. Direction towards the board (programmer TX) only after measuring the level.
  Step 2.3 handed over: photos of the programmer (pin labels, "5V/3.3V"), test that it appears as a COM port.

## 2026-11-22 · Stage 4 · Deeper SPI analysis (offline)

- `tools/spi_deep.py`, report `logs/2026-11-22/07-spi-deep.md`.
- **FAIL** for the hypothesis "SPI holds 4 uImages and 2 DTBs": these are false matches inside code (S-09). The DTB
  must come from the disk (FDT_* partitions, `rescue.sata.dtb`) or from the UART log.
- Console: U-Boot 2012.07 waits for Esc/Tab (S-10). RSA/SHA256 signature verification code present (S-11);
  whether it is active will show in the UART log (`fsbl_main: sys_secure_type = 0x…`).
- Incident prevented: the first version of the report contained the `Security_Code` value; removed before commit.

## 2026-11-22 · Stage 2 · Step 2.3: CH341A as UART

- Photo of the programmer underside: UART pins TXD/RXD/GND/5V, no 3.3 V and no level switch → we assume 5 V on TXD.
- Plan: receive only (board TX → RXD, GND). Measure TXD and RXD (input pull-up) before connecting to the board.
- Measurement (owner, multimeter): TXD ≈ 5 V, RXD ≈ 5 V to GND in UART mode. PASS.
- Technical decision: direct RXD↔board TX rejected (5 V pull-up into a 3.3 V SoC pin).
  Options: Schottky diode (RXD = anode, board TX = cathode), 4.7 kΩ resistor, or a 3.3 V CP2102/FT232RL adapter.
- Clarification: the meter photo (dial on DCA) was taken before the measurement. The owner confirmed the
  measurement was taken on DCV 20 with ground in the 10ADC socket (COM socket or black lead damaged), checked with a battery.
  The TXD/RXD ≈ 5 V measurement is valid (PASS).

## 2026-11-22 · Decision: buy a 3.3 V USB-UART adapter

- The owner drops the CH341A workaround (diode/resistor) in favour of a 3.3 V adapter. UART status: BLOCKED until delivery.
- Multimeter: COM socket or black lead probably damaged; workaround black→10ADC, red→VΩmA, DCV
  (voltage only). Recommended: replace the 9 V battery / test leads.
- To buy: CP2102 or FT232RL adapter with 3.3 V selection, F-F dupont wires, possibly new test leads.

## 2026-11-28 · Stage 2 · First UART log (no disk)

- Waveshare USB-TTL adapter (3V3 jumper) on COM6, PuTTY 115200 8N1, J2: GND, RX, TX. Disk disconnected,
  original power supply. Receive only, nothing typed. UART status: **PASS** (previously BLOCKED).
- Log: `logs/2026-11-28/01-uart-boot-no-disk.log`, analysis: `logs/2026-11-28/02-uart-analysis.md`.
- Result: 74 identical runs. FSBL `sys_secure_type = 0x0000BEEE`, `sys_boot_enc = 0`, RSA key sizes 0;
  U-Boot 32 `4.2.2`; the bootloader table in SPI matches the dump map (B-02 → PASS); without a disk
  `link fail, power off sata & reset` and a restart every ~3.6 s.
- Correction: the live screen showed `0x0000EEEE`; the saved log shows `0x0000BEEE` (the log is authoritative).
- Next step: the same passive log with the original disk (no RESET, no keys).

## 2026-11-28 · Stage 2 · UART log with a spare disk. Incident: write to SPI and disk

- As suggested (spare disk instead of the original), a WD 320 GB disk without the WD system was connected.
  Log: `logs/2026-11-28/03-uart-boot-spare-disk.log`, analysis: `04-uart-analysis-spare-disk.md`.
- **Incident:** the bootloader wrote a new GPT to the spare disk and the env to SPI (0x18000, seq 0x61) on its own.
  The pre-step risk assessment ("practically zero") was wrong: the U-Boot install path was not foreseen.
  Reversible for SPI (factory copy exists). Immediate power-off recommended.
- Conclusion: U-Boot 32 supports internal SATA (B-08) and reads `bootConfig` from partition 18 (B-04).
- Next step: read SPI (3×) and compare with the copy. Original disk: on hold.

## 2026-11-28 · Stage 4 · SPI re-read after the incident

- 3 reads (read only), identical: SHA-256 `31be6c0c…6a3b1`. Factory copy intact.
- 9-byte difference, all explained: env at 0x18000 overwritten (seq 0x5F → 0x61, `cbr`/`nbr` B → A).
  Effective settings (`cbr=A`, `nbr=A`, `bootstate=3`, `bna=0`) unchanged. Status: PASS.
- Report: `logs/2026-11-28/05-spi-after-disk-test.md`.
- Risk of booting with the original disk returns to the pre-incident assessment (slot A, no network, no RESET).

## 2026-11-28 · Stage 2 · UART log with the original disk

- Original disk, no network, no RESET, receive only. Normal boot: `bootConfig` → `BOOT_STATE_NO_OTA`, slot A,
  U-Boot 64, Linux 4.9.330 (2025), WD userspace. No GOLD/mke2fs. Status: PASS.
- Log: `logs/2026-11-28/06-uart-boot-original-disk.log` (redacted), analysis: `07-uart-analysis-original-disk.md`.
- Confirmed: B-01, B-03, B-04, B-08. Explained: 256 MiB in U-Boot 32 vs 1 GiB.
- New leads: UART console "Please press Enter" (O-10), `validate_start_sshd` looks for sshd on USB (O-09).

## 2026-11-28 · Stage 7 · Debian 13 + NAS plan (no changes on the device)

- Plan: `docs/debian-nas-plan.md`. Status: NOT VERIFIED (document only).
- TrueNAS ruled out (x86-64 only). Direction: Debian 13 arm64 + Fireblossom `r7` kernel in slot B,
  USB boot from an alpine-builder image, rehearsal on a spare disk.
- Finding from the owner's home lab: this NAS is the storage target of the hypervisor backups (about 1.1 TB,
  including the only archives of two deleted VMs). Whether it is this unit: to be confirmed. Gate G0 (data copy)
  before any write to the original disk.
- Decision D-008: Debian + Samba via Ansible (owner's home lab repository), no OMV at first.

## 2026-11-28 · Stage 5 · UART console behind a password + analysis of SSH via USB

- Enter on the UART console → `/bin/login`, `Password:` (S-13). Factory console locked; no password guessing.
- Analysis of route 1 (SSH via USB): `docs/research/ssh-over-usb-2026-11-28.md`. Result: the simple version is unconfirmed
  (`validate_start_sshd` is conditional; ready-made rescue images can destroy the disk).
- Safe next step: read the actual init script from the disk (SATA-USB, read-only mount) or from WD GPL sources
  before preparing a USB stick. No destructive actions without approval.

## 2026-11-29 · Stage 5 · Pivot: boot our own Linux 6.18 from USB instead of sshd on stock

- Confirmed the "sshd on stock" route is blocked: `sshd.cert` needs a WD signature (`fw_verify`),
  and no public package exists for the single-bay "monarch". Analysis: `docs/research/ssh-over-usb-2026-11-28.md` (condition C).
- Found Linux 6.18 ports for exactly this model: `okura1234/monarch-6.18` (USB rescue boot,
  non-destructive according to the author), `qzydustin/wd-mch-kernel` (flashing slot B, a disk write), based on
  `Fireblossom/wd-mch-kernel`. Notes: `docs/research/linux-6.18-usb-boot-2026-11-29.md`.
- Recommendation: non-destructive USB boot (our kernel + minimal initramfs, no installer;
  beware of threat H-SSH-3, disk wipe). Test over UART, first without a disk. Status: NOT VERIFIED.
- Waiting for the owner's decision.

## 2026-11-29 · Stages 7–8 · USB boot, Debian 13 in slot B

- alpine-builder image built in WSL, USB stick ready, USB boot: the kernel loads, but the second U-Boot
  loses the DTB and initrd. Workaround: `loady` over UART + `booti`. Status: PASS (manual boot).
- No console in rescue: `CONFIG_IRQ_RTD129X_MUX` disabled. After the fix, root shell on UART. Status: PASS.
- Decision D-009 (owner): install directly on the original 4 TB disk. Copy of partitions 1–23 (PASS),
  Debian 13.8 on `sda24`, Fireblossom r7 kernel in slot B, `bootConfig` `2:B:1:;`. Write verified by read-back.
- Autonomous boot from disk to `nas-wd login:`. Status: PASS. Network/SSH/Samba: NOT VERIFIED (no LAN).
- Report: `logs/2026-11-29/01-usb-rescue-and-debian-slot-b.md`, tool: `tools/patch_fwtable.py`.

## 2026-11-29 · Stage 9 · Network, Samba, static address

- LAN/SSH, NTP, Samba (one share, one user without a shell) and a static address with a reboot test: PASS.
- During large copies the r8169 driver dropped the network for lack of memory (FAIL). Fix: `vm.*` settings in
  `/etc/sysctl.d/` (active: PASS, after reboot: NOT VERIFIED). Hypervisor backup to the NAS: NOT VERIFIED.
- Details: `logs/2026-11-29/01-usb-rescue-and-debian-slot-b.md` (R-09…R-14).
