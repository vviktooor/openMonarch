# Facts and hypotheses register

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="pl/inventory.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Last update: 2026-11-29. Every entry has a source and a status. Moving to `PASS`
requires evidence from THIS unit (photo, log, measurement), not from the internet.

## A. Device

| ID | Information | Source | Status |
|---|---|---|---|
| D-01 | Variant: WD My Cloud Home, single-bay (not Duo) | initial identification; SPI string `androidboot.hardware=monarch` (S-02) | NOT VERIFIED (label not recorded) |
| D-02 | Model number from the label (WDBVXC…/WDBCTL… etc.) | — | NOT VERIFIED (label not recorded) |
| D-03 | HDD capacity / model | — | NOT VERIFIED |
| D-04 | State at the start of the project | UART log with the original disk (`logs/2026-11-28/06-uart-boot-original-disk.log`) | **PASS**: booted factory WD OS (Linux 4.9.330) |
| D-05 | WD OS firmware version | — | NOT VERIFIED |
| D-06 | User data on the HDD treated as non-critical; HDD disconnected from the board during board work | project decision, 2026-11-22 | decision; backup state NOT VERIFIED |
| D-07 | Hypothesis: WD OS stores files under random names indexed in a database (not in plain folders) | general knowledge, no source in the repository | NOT VERIFIED (stage 6) |

## B. Board and chips

| ID | Information | Source | Status |
|---|---|---|---|
| H-01 | SoC Realtek RTD1295, 4× Cortex-A53 | initial identification; matches the Fireblossom and alpine-wdmch-builder repositories (for the single-bay MCH) | NOT VERIFIED (no photo of the SoC marking) |
| H-02 | 1 GB RAM | initial identification; dft.wiki and alpine-builder state 1 GB | NOT VERIFIED |
| H-03 | PCB "QSI REV C0" | initial identification | NOT VERIFIED |
| H-04 | SOIC-8 chip marked similar to "GD25Q80", then "CS16/QS16, UFU 617, AM 2123" | visual inspection of the chip marking | NOT VERIFIED (macro photo needed) |
| H-05 | The SPI chip answers as GigaDevice GD25Q80, 1024 kB; flashrom reports "GD25Q80(B)". IDs in this flashrom group belong to the 3.3 V family (the 1.8 V GD25LQ80 has a different ID) | `logs/2026-11-22/01-flashrom-probe.txt` | **PASS** (family and capacity); revision B vs C and raw ID NOT VERIFIED (needs a `-V` run) |
| H-06 | Designator J8 identifies the SPI chip | — | **rejected as an assumption**; to check on a photo |
| H-07 | Repeated inspection of the marking: "GigaD… 25?80 CS16/QS16, UFU 617, AM 2123"; possible part GD25Q80C…, date code 2021/week 23 | visual inspection, 2026-11-22 (the character after "25" is ambiguous) | partly settled by H-05 |
| H-08 | Header J2 (bottom left corner, 4 pins, labelled GND/RX/TX) = UART | board inspection; [bench photo](images/bench-setup.jpg) | **PASS** (2026-11-28: readable UART log from J2, `logs/2026-11-28/`) |
| H-09 | SW1/SW2, RAM U1/U2, date codes on connectors 2109/2142 | board inspection | NOT VERIFIED (connector date codes say nothing about the firmware version) |

## C. Boot chain and memories (hypotheses from literature)

| ID | Hypothesis | Source | Status |
|---|---|---|---|
| B-01 | Chain: boot ROM → bootcode / BL31 → U-Boot 2015.07 (prompt `Realtek>`, message `CPU : Cortex-A53 quad core - AARCH32`) → kernel+DTB from the SATA disk | Fireblossom PORTING_GUIDE §1, FLASHING.md; alpine-builder architecture.md | **PASS** (2026-11-28, `logs/2026-11-28/07-uart-analysis-original-disk.md`) |
| B-02 | Where the first bootloader stage physically lives (SPI NOR?). **2026-11-22: the SPI dump contains the Realtek FSBL (0x93282), hwsetting, U-Boot 2012.07 (0x70356, loads "U-Boot 64" and BL31), BL31/OP-TEE (0x9b5e8) and U-Boot 2015.07-g5a4a178 (0xb9800); the U-Boot environment most likely in two copies from 0x10000 and 0x18000. Strong evidence that the whole bootloader (32- and 64-bit) is in SPI; a UART log will confirm** | `logs/2026-11-22/05-dump-strings.txt`; earlier: WD U-Boot code (`BOOT_NOR_SERIAL` + `CONFIG_BOOT_FROM_SATA`) | contents: PASS (strings in the dump); executed from SPI: **PASS** (2026-11-28: the FSBL reads the hwsetting/bootcode/FSBL/BL31/rescue table from 0x881xxxxx addresses that match the dump map, `Factory: NOR`) |
| B-03 | The disk has a GPT; factory layout of 24 partitions (FW_TABLE, KERNEL_A/B/GOLD, FDT_*, AFW_*, BOOTCODE*, BL31, BL32, CONFIG, SYSTEM_A/B, CACHE, DATA, SWAP, DISKVOLUME1) | WD U-Boot `cmd_rtkgpt.c` (`fill_GPT_PTES_V3`) quoted by Fireblossom; dft.wiki (24 partitions) | **PASS** (2026-11-28: GPT v3, `sda1..sda24`) |
| B-04 | Slot selection: file `bootConfig` (16 B, e.g. `0:F:0:;`) on the CONFIG partition (FAT32); bootState 5 = GOLD | Fireblossom PORTING_GUIDE §1.6 | mechanism **PASS** (2026-11-28: 16 B `bootConfig` from CONFIG → `BOOT_STATE_NO_OTA`); field meaning NOT VERIFIED |
| B-05 | GOLD = Android 6.0.1 recovery image that performs a factory reset on EVERY boot (`do_reset.sh`, `mke2fs -E discard`) | Fireblossom (event of 2026-07-27 on their unit) | NOT VERIFIED, but treated as a **real threat** |
| B-06 | U-Boot has no automatic slot rollback | Fireblossom (U-Boot source analysis) | NOT VERIFIED |
| B-07 | Holding RESET at power-on loads rescue files from a FAT32 USB stick (`sata.uImage`, `rescue.sata.dtb`, `rescue.root.sata.cpio.gz_pad.img`) | adam-gaia, dft.wiki, alpine-builder (consistent) | **PASS** (2026-11-29: `logs/2026-11-29/01-usb-rescue-and-debian-slot-b.md`, R-02) |
| B-08 | Contradiction: alpine-builder claims U-Boot "cannot boot from internal SATA"; Fireblossom boots slot B from SATA sectors | comparison of sources | 2026-11-28: U-Boot 32 reads GPT and FAT from internal SATA (`bootConfig` on partition 18), so SATA reads work (PASS); loading the kernel from SATA **PASS** (log with the original disk) |

## C2. SPI NOR contents (dump SHA-256 4088aa67…d80a, 3 identical reads)

| ID | Observation | Evidence | Status |
|---|---|---|---|
| S-01 | Full read of 1,048,576 B ×3, identical SHA-256 | `dumps/SHA256SUMS`, logs 02–04 | PASS |
| S-02 | Cmdline string `earlycon=uart8250,mmio32,0x98007800 console=ttyS0,115200 … androidboot.hardware=monarch` | strings 0x71345 | PASS (string exists); confirms variant "monarch" = single-bay |
| S-03 | Build version `jenkins-MyCloudAndroid-5_0_4-QA-monarch-102` | strings 0x7d078 | PASS (string exists); whether it is the bootloader version or the whole firmware: NOT VERIFIED |
| S-04 | Strings `burn_ktee`, `write ktee key in efuse`, `fsbl_main: sys_secure_type`: an eFuse key / secure boot mechanism | strings 0x795ee, 0x96fd8 | 2026-11-28: `sys_secure_type = 0x0000BEEE`, `sys_boot_enc = 0`, RSA key sizes = 0 (PASS, read). Whether secure boot is enforced: NOT VERIFIED, the evidence points to no (`logs/2026-11-28/02-uart-analysis.md`) |
| S-05 | String `11720412623` in tar headers and at 0x7d2b8 | `06-spi-map.md` §6; octal = 1329730963 = 2012-02-20 09:42:43 UTC (independently recalculated) | **PASS: a tar mtime field and a constant in U-Boot code, not a unit identifier** |
| S-06 | 0x10000 and 0x18000: two copies of a tar archive with `tmp/factory/env.txt` (0x2000 B, CRC32 OK, variant without the flag byte); the copies differ only in `cbr`/`nbr` (+ CRC, tar checksum) | `06-spi-map.md` §5 | PASS |
| S-07 | The factory env in SPI contains among others `bootcmd=bootr`, `bootdelay=0`, `bootstate=3`, `cbr=A`, `nbr=A`, `bna=0`, `gpt_ver=3`, `ver=4.2.2`, USB rescue file names, load addresses kernel 0x03000000 / DTB 0x01F00000 / rootfs 0x02200000; `serial`, `ethaddr`, `Security_Code` present (redacted) | `06-spi-map.md` §5 | PASS (values from the copy @0x10400). Note: Fireblossom describes slot selection via the `bootConfig` file on disk (B-04); here the same fields are also in the SPI env; their relation NOT VERIFIED |
| S-09 | The 4 uImage hits and 2 FDT hits from the map are **false matches** inside AArch32 code (bad CRC, absurd sizes). The SPI dump **contains no** device tree and no uImage | `07-spi-deep.md` §1–2 | PASS (hypothesis of a DTB in SPI: FAIL) |
| S-10 | Boot interruption: U-Boot 2012.07 has "Hit Esc or Tab key to enter console mode or rescue linux: %2d" (0x0789C0); U-Boot 2015.07 "Hit any key to stop autoboot" (0x0B9E28); `bootdelay=0` in the env and in both U-Boots' default env; no console passwords in the strings | `07-spi-deep.md` §3 | PASS (strings); 2026-11-28: the message is printed with counter `0` (PASS); whether it can be interrupted: NOT VERIFIED (not tested) |
| S-11 | Signature verification code: FSBL `sys_secure_type`, `rsa_key_fw_*`, `rsa_key_tee_*`, "hwset verify fail"; U-Boot 2012.07 `do_RSA`, "verify hash fail", "Signature(%s) error!", `Verify_SHA256_hash` | `07-spi-deep.md` §4 | PASS (code present); **whether secure boot is enabled: NOT VERIFIED**, see S-04 (0xBEEE) |
| S-13 | 2026-11-28: pressing Enter on the UART console → `/bin/login` `Password:` (tty ttyS0). Factory console behind a password; no password attempts were made | terminal screenshot (not published) | PASS (observation) |
| S-12 | 2026-11-28: SPI after the spare-disk test differs from factory by 9 B in the env at 0x18000 (seq 0x5F→0x61, `cbr`/`nbr` B→A). Higher seq = authoritative copy; effectively `cbr=A`, `nbr=A`, `bootstate=3` unchanged | `logs/2026-11-28/05-spi-after-disk-test.md` | PASS |
| S-08 | Layout: 0x22000–0x6C000 AArch32 code (false uImage/FDT hits, see S-09), 0x6C000–0x8A000 U-Boot 2012.07, 0x8A000–0x9A000 AArch64 + FSBL/hwsetting, 0x9A000–0xA0000 BL31/OP-TEE, 0xA0000–0xC5000 U-Boot 2015.07 (64-bit), 0xC5000–0x100000 empty (236 KiB) | `06-spi-map.md` §1–4 | PASS (observation); region functions NOT VERIFIED |

## D. UART

| ID | Information | Source | Status |
|---|---|---|---|
| U-01 | 115200 8N1, enter U-Boot with Esc/Tab | Fireblossom FLASHING.md | 115200 8N1: **PASS** (2026-11-28); Esc/Tab: the message exists, counter 0, NOT VERIFIED |
| U-02 | Location of the UART pads, pinout and voltage level | **missing from the analysed sources** | J2 (GND/RX/TX) with a 3.3 V adapter: **PASS** (readable log); board TX voltage with a multimeter: NOT VERIFIED |
| U-03 | Without a disk the board restarts every ~3.6 s (`link fail, power off sata & reset`) | `logs/2026-11-28/01-uart-boot-no-disk.log` | PASS |
| U-05 | **With a disk without the WD system the bootloader writes a GPT to the disk and the env to SPI (0x18000) on its own**: every test with a new disk changes SPI | `logs/2026-11-28/03-uart-boot-spare-disk.log` | PASS (observation) |
| U-04 | U-Boot 32 `4.2.2`, `Board: Realtek QA Board`, `DRAM: 256 MiB` (sources: 1 GB, explained in O-07), Ethernet r8168 | as above | PASS (read) |

## E. Equipment

| ID | Item | Status |
|---|---|---|
| T-01 | SOIC-8 clip with an 8-wire ribbon (red stripe = pin 1), 2×4 plug + green ZIF adapter | **PASS** (in use since 2026-11-22; [bench photo](images/bench-setup.jpg)) |
| T-02 | CH341A programmer, black version, USB 1A86:5512, WinUSB driver (Zadig 2.9) | visible and working (PASS); **VCC and data line voltages still NOT measured** (D-002) |
| T-07 | flashrom v1.8.0 (MSYS2 UCRT64) on Windows | PASS |
| T-02b | CH341A pin labels: top row CLK, CS, MOSI, MISO, GND, 3.3V, 5V; bottom row 1-2-3 (1–2 programming, 2–3 TTL), TXD, RXD, GND, 5V. No logic level switch | PASS (photo, not published); UART mode (jumper 2–3): **TXD ≈ 5 V, RXD ≈ 5 V** (multimeter, DC voltage range, 2026-11-22): PASS. Conclusion: TXD never to the board; RXD only through a diode/resistor or a 3.3 V adapter |
| T-02c | CH341A in UART mode visible as `USB-SERIAL CH341A (COM5)`, VID_1A86&PID_5523, WCH CH341SER_A64 driver (oem23.inf) already installed | PASS (PnP read 2026-11-22) |
| T-02a | 1.8 V adapter (green board with ZIF and regulator) | owned; unused so far |
| T-06 | Workstation: Windows x64 | PASS |
| T-03 | 3.3 V USB-UART adapter | Waveshare USB TO TTL, `5V/3V3` switch on 3V3; in use since 2026-11-28 (PASS) |
| T-04 | Multimeter | PASS (used for the T-02b measurement) |
| T-05 | Linux environment and space for an HDD copy | WSL on the workstation, used for the partition copy (2026-11-29): PASS |
