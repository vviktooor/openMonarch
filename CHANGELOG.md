# Changelog

All notable changes, newest first. Dates are local (Europe/Warsaw).

## 2026-11-29

- Repository restructured to the WR standard: English file names, docs in English (`docs/`) and Polish (`docs/pl/`),
  log analyses as `.md` (English) and `.pl.md` (Polish), MIT licence for code and CC BY 4.0 for documentation.
- **PASS**: USB rescue boot with a manual `loady` + `booti` workaround; kernel fix `CONFIG_IRQ_RTD129X_MUX=y` gives a UART console.
- **PASS**: Debian 13.8 arm64 installed on the original disk, Fireblossom r7 kernel in slot B, autonomous boot to login.
- **PASS**: network, SSH, NTP, Samba and a static address that survives a reboot.
- **FAIL → fix**: r8169 dropped the network under heavy writes (out of memory); `vm.*` settings persisted, re-test NOT VERIFIED.
- New tool: `tools/patch_fwtable.py` (patches only the slot B entries of the disk's own `fw_table`).

## 2026-11-28

- **PASS**: UART with a 3.3 V adapter (J2, 115200 8N1, receive only). Boot logs without a disk, with a spare disk and with the original disk.
- FSBL `sys_secure_type = 0x0000BEEE`, `sys_boot_enc = 0`, no RSA keys in the header; U-Boot 32 `4.2.2`.
- Incident: with a spare disk the bootloader wrote a GPT to the disk and the env to SPI on its own; SPI re-read, all 9 changed bytes explained.
- Boot chain confirmed: ROM → FSBL → U-Boot 32 (SPI) → `bootConfig` + FW table (SATA) → U-Boot 64 + BL31 (SPI) → kernel from the disk.

## 2026-11-22

- **PASS**: CH341A programmer works on Windows (flashrom 1.8.0, WinUSB driver).
- **PASS**: SPI chip GD25Q80 identified; 3 full reads with identical SHA-256 `4088aa67…2d80a`.
- SPI dump mapped offline (`tools/spi_map.py`, `tools/spi_deep.py`): FSBL, U-Boot 2012.07, BL31/OP-TEE, U-Boot 2015.07, two env copies in tar archives.
- Repository created; binary dumps excluded from Git, only `dumps/SHA256SUMS`.
