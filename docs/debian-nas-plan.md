# Plan: Debian 13 + NAS on the WD My Cloud Home (stages 7–9)

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="pl/debian-nas-plan.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Author: WR. Date: 2026-11-28. Plan status as written: **NOT VERIFIED** (nothing below had been run on this unit
when the plan was made). The document itself changes nothing on the device.

Update 2026-11-29: the owner chose to skip the spare-disk rehearsal (D-009). Steps 7.1, 8.1 (USB boot) and 9.1
were done on the original disk; results in `logs/2026-11-29/01-usb-rescue-and-debian-slot-b.md`.

## 1. Goal and decisions

- Goal: a current Debian (arm64) on the original board and the original disk, acting as a NAS that matches the
  owner's home lab, without recreating users and shares from scratch.
- **TrueNAS is ruled out**: it supports only x86-64, and this is ARM64 (Realtek RTD1295).
- Base system: **Debian 13 (trixie) arm64** + the **Fireblossom `6.18.40-r7`** kernel (the only current port
  for the single-bay MCH, tested on 1 unit; its author confirms on their unit among others
  1 Gb/s Ethernet, USB 3.0, Docker, OpenMediaVault, watchdog).
- NAS layer: **option A chosen** (decision D-008, 2026-11-28):
  - A (recommended): Samba configured by an Ansible role in the owner's home lab repository. Fits the rule
    "the repository is the source of truth", lighter with 1 GB RAM.
  - B: OpenMediaVault 8 (supports Debian 13 arm64). Web panel, but OMV keeps its settings in its own database
    (`config.xml`) and generates `smb.conf` itself, so Ansible can only feed it through `omv-rpc`.
  - C: A now, B as a separate later step.

## 2. What we know (from this unit)

| # | Fact | Status | Evidence |
|---|---|---|---|
| F-1 | The whole bootloader (FSBL, U-Boot 32, U-Boot 64 + BL31) is in SPI; we have 3 identical copies | PASS | `logs/2026-11-22/`, `dumps/SHA256SUMS` |
| F-2 | Kernel, DTB and rootfs are loaded from the SATA disk via the FW table (slot A, `bootConfig` on the CONFIG partition) | PASS | `logs/2026-11-28/07-uart-analysis-original-disk.md` |
| F-3 | Disk WD40EFAX 4 TB, GPT v3, 24 partitions, data on `sda24` | PASS | as above |
| F-4 | A disk without the WD table triggers the U-Boot install path: **it writes a GPT to the disk and the env to SPI on its own**, then looks for `wd_uboot.bin` and `rescue.sata.dtb` on USB, then BOOTP | PASS | `logs/2026-11-28/04-uart-analysis-spare-disk.md` |
| F-5 | The WD system looks for `sshd` on a USB stick when "root privilege" is enabled | PASS (message), conditions NOT VERIFIED | O-09 |
| F-6 | UART console: `Please press Enter to activate this console` | PASS (message), access NOT VERIFIED | O-10 |

## 3. Link to the owner's home lab (critical)

The owner's home lab repository describes this WD My Cloud Home as the storage target of the hypervisor backups:

- A CIFS storage pointing at one share with a backup subdirectory and a dedicated user
  (the password lives only on the hypervisor, never in a repository).
- A daily backup job at midnight with a 7/4/3 retention; about 1.1 TB used.
- The NAS holds **the only copies of two deleted VMs**.
- In the Ansible inventory the NAS host is marked as not managed.

Conclusion: **if this is the same unit** (to be confirmed by the owner), the data on the disk is not
"non-critical". Any write to the original disk first requires gate G0 (section 5).
While the NAS is disconnected, the nightly backup fails.

Hypothesis (NOT VERIFIED): My Cloud Home stores user files in the `restsdk` database under
encoded names, so "keep `sda24` and mount it in Debian" will not give readable files.
That is why the copy is made **through the SMB share** from the running WD system, not from the raw partition.

## 4. Community projects (as of 2026-11-28)

| Project | What it gives | Limitation | Our use |
|---|---|---|---|
| Fireblossom/wd-mch-kernel `r7` (last push 2026-09-27) | Kernel 6.18.40 + DTB + `fw_table`, writes **slot B only** | Assumes an existing Debian 13 on `/dev/md1`; no `poweroff` (reset via watchdog); 1 test unit | **Yes**: target kernel |
| dominicusin/alpine-wdmch-builder (2026-10-06) | USB rescue image (Alpine + Dropbear), does not write to the disk until you call `install-alpine` | Single-maintainer project; claims U-Boot cannot boot from SATA (disproved here, F-2) | **Yes**: USB boot, disk inspection, install environment |
| dft.wiki / CyberTalk (Debian 11 + OMV 6) | Ready image | Overwrites `fwtable`, `bootConfig`, partitions 20–22; password `password`; old system | **No** |
| adam-gaia/WDMyCloudHomeNASDebian | Links, other people's partition images | Abandoned (2022) | **No** |
| OpenMediaVault 8 "Synchrony" (Dec 2025) | NAS panel on Debian 13, amd64 and arm64 | Own configuration database | **No** at first (D-008) |

No project offers a ready path "factory MCH → Debian 13" without destructive steps.
We assemble the path from two pieces: USB boot (alpine-builder) + slot B (Fireblossom).

## 5. Staged route (with gates)

Each gate (G) is a condition to move on. Any write to the disk or SPI always needs separate approval.

| Step | What | Write? | Gate / evidence |
|---|---|---|---|
| **G0** | Copy the home lab data (about 1.1 TB) from the NAS share to another medium (WD system still running), verify archives with `zstd -t` and compare sizes; pause the backup job during the work | not on the NAS | file list + `zstd -t` result in `logs/`; owner's approval |
| 7.1 | "System" copy of the original disk: partitions 1–23 (FW_TABLE, CONFIG, A/B/GOLD slots, a few GB) imaged from a PC, disk attached **read-only** | no | SHA-256 in `dumps/SHA256SUMS` (images outside git) |
| 7.2 | Build the USB image with alpine-builder **ourselves** (review the scripts before running, compare with their binaries) | no | build log, sums |
| 8.1 | First USB boot on the **320 GB spare disk** (already has a GPT from U-Boot): RESET at power-on, UART receive only | possible write to the spare disk and SPI env (F-4) | UART log; after the test 3× SPI read and comparison |
| 8.2 | Rehearsal on the spare disk: Debian 13 rootfs (debootstrap arm64, built on a PC) + `r7` kernel in slot B; switch slots; return to A | yes, spare disk only | Debian boots, SSH, network, Samba; return to A works |
| 8.3 | Validation on the spare disk: 72 h of running, temperatures, watchdog, SMB transfer, restart after power loss | no | report in `logs/` |
| 9.1 | Original disk: only after G0 and 8.3. Install as in 8.2 (slot B + rootfs), A and GOLD untouched | **yes, destructive** | separate approval; UART log |
| 9.2 | Configuration from the home lab repository (section 6), restore data from the G0 copy | yes (data) | hypervisor storage shows the NAS as active; a test backup of one VM |

## 6. Home lab compatibility: deployment from the repository

Rule: after the change the NAS looks **identical** to the hypervisor, so its storage configuration does not change.

| Item | Value | How to recreate |
|---|---|---|
| Address | the old static LAN address of the NAS | DHCP reservation on the router by MAC (MAC from the SPI env `ethaddr`; whether the `r7` kernel uses it: NOT VERIFIED) or a static address |
| Share | the old share name with the backup subdirectory | Ansible role `nas_samba` |
| User | the old share user | system account without a shell + `smbpasswd`; password from a secrets file outside the repository (the same as on the hypervisor) |
| Time zone, updates | owner's time zone, `updates` role | existing `base` and `updates` roles |
| Monitoring | uptime monitor | TCP 445 monitor + ping |

Changes in the home lab repository (separate PR, only after 8.3):

1. Inventory: move the NAS host from "not managed" to a `nas_hosts` group, `os: Debian 13`, `ansible_user: ansible`.
2. `base` role: allow Debian 13 for `nas_hosts` (today an assertion requires 12).
3. New `nas_samba` role: `samba` package, `smb.conf` template (SMB3 only, no guest, one share),
   the share account, data directory on `sda24` (after formatting in 9.1).
4. `site.yml`: a new "NAS host" play with the same `--check` guard.
5. Service inventory and emergency runbook: NAS card and restore procedure.

Deployment: first `ansible-playbook … --check --diff`, then apply with `-e homelab_allow_apply=true`
only with the owner's approval (rule of the home lab repository).

## 7. Risks and rollback

| Risk | Effect | Prevention | Rollback |
|---|---|---|---|
| GOLD boot | factory reset, `mke2fs` of the data | never set `bootConfig` to state 5; never touch GOLD | none; hence G0 |
| U-Boot install path (F-4) | GPT written to the disk + SPI env | USB experiments only on the spare disk | SPI env from the copy (F-1) via CH341A |
| Wrong kernel/DTB/`fw_table` set | slot B does not boot | treat the `r7` package as an inseparable set; copy of the slot B partitions (7.1) | `bootConfig`/`nbr` back to A, restore partition B |
| No `poweroff` in kernel 6.18 | shutdown = pulling the plug | `sync` + `halt`, then unplug; consider a UPS | — |
| 1 GB RAM | OMV + Docker may choke | option A, swap on disk, container limits | disable services |
| Loss of home lab data | no VM archives and daily copies | G0 before 9.1 | restore from the G0 copy |
| SPI damage | no boot | no SPI writes in this plan | write the copy from `dumps/` via CH341A (clip on the SPI chip) |

## 8. Required approvals

1. G0: pause the backup job and copy the data from the NAS.
2. 8.1–8.2: write to the spare disk (and a possible SPI env write by U-Boot).
3. 9.1: install on the original disk (destructive).
4. 9.2: Ansible apply on the NAS host and change of the DHCP reservation.

## 9. Sources

- Fireblossom/wd-mch-kernel, README and `release/wd-mch-kernel-6.18.40-r7/docs/` (read-only clone 2026-11-28).
- dominicusin/alpine-wdmch-builder, README (read-only clone 2026-11-28).
- `docs/research/sources-2026-11-22.md` (analysis of the other projects).
- OpenMediaVault 8 for amd64 and arm64: https://www.cnx-software.com/2025/12/26/openmediavault-8-omv8-synchrony-released-for-64-bit-x86-amd64-and-arm-arm64-platforms-only/
- The owner's private home lab repository (storage configuration, inventory, backup policy).
