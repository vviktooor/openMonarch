# User guide: the NAS on Debian 13

<p><img alt="English" src="https://img.shields.io/badge/English-20C9B0?style=flat-square">&nbsp;<a href="pl/user-guide.md"><img alt="Polski" src="https://img.shields.io/badge/Polski-526077?style=flat-square"></a></p>

Author: WR. Day-to-day use of a WD My Cloud Home that runs Debian 13 from slot B, as set up in the
[deployment guide](deployment.md). Names in angle brackets are placeholders: `<nas-ip>`, `<share>`, `<user>`.

## Network address

- Give the NAS a fixed address with a DHCP reservation on your router (by the NAS MAC address), then renew the lease
  or reboot the NAS. The reservation keeps the address after every restart.
- Check it from the NAS: `ip -4 addr show eth0`.

## Files over SMB

- Create a Samba user that matches the share: `sudo adduser --no-create-home <user>` and `sudo smbpasswd -a <user>`.
- Share in `/etc/samba/smb.conf` (path on the Debian root, here ext4 on partition 24):
  ```ini
  [<share>]
     path = /srv/<share>
     valid users = <user>
     read only = no
  ```
  Then `sudo systemctl restart smbd` and `testparm -s` to check the file.
- Windows: `net use Z: \\<nas-ip>\<share> /user:<user> /persistent:yes`.
- iPhone and iPad: Files → Connect to Server → `smb://<nas-ip>`. Android: any SMB client, for example a file manager
  with SMB2/3 support.
- Never store passwords in the repository or in shared notes.

## Administration over SSH

- Log in with a key only: `ssh root@<nas-ip>` (or your admin user). Keep `PasswordAuthentication no` in `sshd_config`.
- Health check: `systemctl --failed`, `timedatectl` (NTP synced: yes), `free -h` (swap on), `df -h /`.
- The memory settings in `/etc/sysctl.d/90-nas-wd.conf` (`vm.min_free_kbytes=65536`, small dirty limits) must stay;
  `sysctl vm.min_free_kbytes` shows the active value.

## Shutdown and restart

- Restart: `sudo reboot`. After about two minutes SSH and SMB answer again.
- Shutdown: there is no working `poweroff` on this board. Run `sync`, wait until the disk is idle, then pull the plug.
- After a power cut the RTC has no time; NTP fixes it once the network is up.

## Updates

- `sudo apt update && sudo apt full-upgrade`. Debian packages are safe to update.
- Do not install a Debian kernel package and do not touch the FW table, `bootConfig` or slot B images: the kernel comes
  from the Fireblossom release and is written to the disk as described in the [deployment guide](deployment.md).

## Troubleshooting

| Symptom | What to check |
|---|---|
| No SSH or SMB | Cable and router lease; the NAS takes about two minutes to boot. Watch the UART if it never answers. |
| Network drops during large copies | `dmesg` for r8169 allocation failures; check the sysctl values above. |
| Wrong time, failing TLS | `timedatectl`; `systemctl status systemd-timesyncd`. |
| Share missing | `testparm -s`, `systemctl status smbd`, the user exists in `pdbedit -L`. |
| Does not boot | UART log; roll back as in the [deployment guide](deployment.md#rollback). |

## Safety rules

- Never write state `5` (GOLD: factory reset that formats the disk) or `3` to `bootConfig`, and never run `saveenv` in U-Boot.
- Keep a copy of your data elsewhere: the NAS has one disk and no redundancy.
- Background: [technical guide](technical-guide.md).
