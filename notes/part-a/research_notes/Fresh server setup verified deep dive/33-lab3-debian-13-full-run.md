# LAB 3, topic 33: Debian 13, what the official image ships and the fourteen steps in one go

**All tests ran on the official Debian 13 "trixie" cloud image `debian-13-genericcloud-amd64`. "New image" is build `20261217-2695` of 2026-12-17 (Debian 13.8, kernel 6.12.122-1), used for T33-1 to T33-7. "Old image" is build `20261103-2651` of 2026-11-03 (kernel 6.12.115-2), used for T33-8 to T33-16, because it has 40 waiting updates and a new kernel.** Emulated QEMU 8.2.2 machines without hardware acceleration, 1 processor, 1024 MB of memory, 20 GB disk, NoCloud data with one public key and nothing else. One machine at a time, on a host with three other testers. All times are emulated and far above those of a real server. A provider's own Debian image can differ (cloud-init settings, SSH files, default user, apt sources): each finding that depends on the image and not on Debian's packages says so. Date of all tests: 2026-12-23.

The scripts are the code blocks of the report, copied by machine, with the placeholders filled in (`<admin>` is `keeper`, `<tool>` is `vps`). Lab-only changes, never steps for a real server: a proxy line for apt, the lab certificate, one `allow` rule in Xray's config, and a decoy site with a test client inside the guest. The apt sources did not need the third change of the Ubuntu runs: they are `https://` as shipped.

**Status: finished, 2026-12-23 10:15 UTC. T33-1 to T33-16 are done.**

## Summary for the report

- **The whole order works on Debian 13.** On the official image with 1 GB of memory all fourteen steps ran from start to end: as written on the newest build, and as written on a build that is seven weeks old (40 updates and a new kernel). No failure, no hang, no question, no lockout. The sentence "Debian was never booted" is no longer true. (T33-4, T33-8) A third run with the corrections of this note also passed in one go. (T33-14)
- **Both rollbacks fired for real** with the exact scripts of the report. Login worked again 7 seconds after the one of step 5 fired, and 1 second after the one of step 7. (T33-5, T33-6, T33-10)
- **A second run changes nothing** but the backup file `/etc/shadow-`. (T33-7)
- **What Debian needs.** Already in the report and now proven: the two files for the emergency shell, the LLMNR file (port 5355 is open to everybody as shipped), `logrotate`, the needrestart file, the `Origins-Pattern` block. New: `grep -s` in the first scan of step 5, and a check of its own for the boot image in step 10. (T33-2)
- **Two faults that are not about Debian.** (1) Step 7 locks a server out on a second run when its rules were emptied before, because the first `ufw` line works before the timer is armed. Put the timer first and add `ufw-init flush-all`. (T33-10) (2) A long upgrade in a unit of its own (N-067) is restarted by needrestart when `libc6` is replaced, and runs twice. One line in needrestart's file cures it. (T33-9) Both were shown on Debian 13 only. On Ubuntu they are likely, not proven.

What the author's two statements mean here:

- *The setup must not become a liability.* Debian adds one weak moment: port 5355 is open until step 7. Nothing in Debian's forms marks the server as made by this tool more than on Ubuntu. After a fired rollback of step 7 there is no firewall, so the tool must stop and say so.
- *Set up once, then forgotten.* The official image updates itself from the first day but never restarts. Step 13 cures that. A server that stops in emergency mode restarts itself (T33-12). Support ends on 2030-06-30.
- *In proportion.* With 1 GB, more than 600 MB stayed free during a kernel update, so `COMPRESSLEVEL=1` is a small help and no need.

**Not shown:** a real provider or its own Debian image, IPv6 from outside, arm64, real times, Debian 12. The list of tests that were not run is at the end.

## Corrections to round 1

- Report (step 7) said: first the `ufw` lines, then the timer | Correct: the timer first, then `/usr/lib/ufw/ufw-init flush-all`, then the `ufw` lines. On a running firewall with emptied rules the first `ufw` line shuts SSH before any rollback is armed | Source: lab-tested, test T33-10
- Report (row N-067, with 2.1 and 2.9) said: long steps as a named unit, `NEEDRESTART_MODE=a` | Correct: together only with the line `$nrconf{override_rc}{qr(^<tool>-)} = 0;`, or with `NEEDRESTART_MODE=l` for this command. Else the unit is restarted and runs twice | Source: lab-tested, test T33-9 (also note 34, T6.1)
- Report (step 10, N-068) said: "another check is needed there" | Correct: `lsinitramfs`, exit status 0 and `init` in the list | Source: lab-tested, test T33-2 (also note 34, T2.2)
- Report (step 5, N-018) said: the first scan prints "nothing" | Correct: on Debian it prints an error, because `sshd_config.d` is empty. Write `grep -sHniE` | Source: lab-tested, tests T33-1 and T33-4
- Report (step 5, last block) said: `pkill` 2 means "already done" | Correct: also 1, when the default user exists but has no process. Then `reset-failed` ends with 1 too. Both are good | Source: lab-tested, tests T33-4 and T33-8
- Report (step 11) said: the refusal reads `Operation denied due to active block inhibitor` | Correct: on Debian 13 `Access denied`. The exit status is 1 on both | Source: lab-tested, test T33-11
- Report (row 2.2) said for Debian: also `logrotate`, `curl`, `sudo` are missing | Correct: in the official image `curl` and `sudo` are there | Source: lab-tested, test T33-1
- Report (row 1.6) said: the address may be `mirror+file:` | Add: the real host stands only in `/etc/apt/mirrors/*.list` | Source: lab-tested, test T33-1
- Report (step 1) | Add: on Debian `firewall_modules` is never empty | Source: lab-tested, test T33-1
- Report ("What was tested live") said: "Debian was never booted" | Correct: booted and run from start to end on 2026-12-23 | Source: lab-tested, tests T33-4 and T33-8
- Round 2 (19-debian-ground-truth.md:475) said: the default user is in the group `netdev` | Correct: not in the image | Source: lab-tested, test T33-1
- Round 2 (19-debian-ground-truth.md:825) said: zswap is there, off | Correct: not built into the cloud kernel | Source: lab-tested, test T33-1
- Round 2 (19-debian-ground-truth.md:277) said: only `/etc/motd` and `10-uname` | Correct: also `92-unattended-upgrades` | Source: lab-tested, test T33-1

Confirmed, and not lab-tested on Debian before:

- Step 7: the rollback script with `flush-all` in front, which "was not fired itself", works (T33-6, T33-10).
- N-038: without the two files no emergency shell, with them a root shell (T33-3, T33-12).
- N-050: LLMNR is on as shipped and closed by the file (T33-1, T33-4). The image has no file against it (19:786 was open).
- N-045: the official image fetches packages over HTTPS (T33-1).
- 5.1: no swap in the image (T33-1). 5.11: `logrotate` brings a rule for `btmp` and a timer, without cron (T33-4).
- 6.1, 6.2, 6.3, N-060, 9.24a: all values are active after a restart, `bbr` also in the cloud kernel (T33-4). With `kernel.panic = 10` the server came back from a real kernel crash (T33-16).
- N-056: the repair file cures an interrupted package run (T33-15).
- N-061: not needed on Debian 13 (T33-8). N-053: the file works (T33-8).
- N-069: Debian 13 refuses a restart while apt works (T33-11).
- N-072: the bind rules are enforced (T33-4).
- L2-2 (T33-12), L2-4 and N-124 (T33-7), L2-6 (T33-4).
- The six core rows that the runs on Ubuntu had left out work at their place in the order (T33-4).
- 19:365, 19:477, 19:481, 19:484, 19:561, 19:717, 19:835, 19:863 (T33-1).

## Checklist rows

Evidence "lab 13" = lab-tested on the official Debian 13 image, 1 GB.

1.6 | The apt sources contain the security archive | must | once | script | nothing (check) | lab 13 | Debian: read `/etc/apt/mirrors/*.list` too
N-018 | Look for everything that beats `00-hardening.conf` | must | ongoing | script | nothing (check) | lab 13 | `grep -s`, the folder can be empty
2.2 | Install what is missing | must | once | script | command | lab 13 | Official image: `ufw unzip needrestart logrotate`
2.9 | needrestart restarts services | rec | once | built-in | file with two lines | lab 13 | The second line protects the tool's own units
N-067 | Long steps as a named unit | rec | ongoing | script | nothing (a transient unit) | lab 13 | Only with the second line of 2.9. Compare the invocation ID at the end
3.8 | Rollback timer | must | once | script | script file, timer, mark file | lab 13, fired four times | Step 5 twice, step 7 twice
NEW | Step 7 in this order: timer, `flush-all`, rules, enable, check | must | ongoing | script | order of the commands | lab 13, in four states (T33-10, T33-14) | Else a second run can lock the server out without a timer
N-096 | Repair of a damaged firewall | rec | ongoing | script | commands | lab 13 for emptied rules | The new order of step 7 already heals emptied rules
N-038 | Files for the emergency shell | must on Debian | once | built-in | two files | lab 13, need and effect | Serial console
L2-2 | Emergency mode restarts the server | rec | once | built-in | file | lab 13, with 90 s | Three restarts in a row until the cause was gone
N-050 | LLMNR and mDNS off | rec, needed on Debian | once | built-in | file | lab 13, need and effect | Four open sockets before, none after
5.1 | Swap | must up to 1 GB | once | built-in | file and fstab line | lab 13 | The image has none
N-053 | Lighter boot image | opt | once | built-in | file | lab 13 | `zstd` takes 15 MB instead of 61 MB
N-061 | Rebuild the boot image after a sysctl change | not on Debian | | | | lab 13 | No sysctl file in the image
5.11 | `btmp` must not grow | rec | once | built-in | installs `logrotate` | lab 13 | Its timer needs no cron
6.1 | BBR | rec | once | built-in | one line | lab 13 | Works in the cloud kernel
N-068 | Boot image whole before each restart | must | ongoing | script | nothing (check) | lab 13 | The loop of T33-2
N-069 | No restart while apt works | must | ongoing | script | nothing (check) | lab 13 | Other words than on 26.04, same exit status
N-072 | Bind rules for Xray | opt | once | built-in | three lines | lab 13 | Enforced
N-124 | A second run changes nothing | must | ongoing | script | nothing | lab 13 | Except the new order for step 7
N-056 | Repair of an interrupted package run before the daily update | must | once | built-in | file `10-repair.conf` | lab 13 | Without it the unit returns 0 and installs nothing
9.24a | Restart after a kernel crash | rec | once | built-in | one line | lab 13, real crash | Only the case with 10 was run
11.1a | First restart, proven | must | once | script | nothing (check) | lab 13, in three runs, two with a new kernel | New boot ID, no failed unit

## T33-1. What does an untouched Debian 13 system ship?

**Takeaway.** A small server with SSH, cloud-init, netplan, systemd-resolved, timesyncd, AppArmor and unattended-upgrades, 322 packages, 602 MB on disk. Missing for the checklist: `ufw`, `nft`, `needrestart`, `unzip`, `logrotate`. Most predictions of note 19 hold.

How: first boot of an untouched overlay of the new image, then read-only scripts over SSH, as the default user and as root. First SSH answer after about 160 s, `cloud-init status --wait` returned at 182 s of uptime with exit 0.

| Subject | Found (**lab-tested**) | Report or note 19 said |
|---|---|---|
| Release | Debian 13.8, `ID=debian`, `VERSION_ID=13`, no `/etc/cloud/build.info`. Image date only from file dates (`/etc/apt/sources.list`: 2026-12-17) | same |
| Kernel | `6.12.122+deb13-cloud-amd64`, `uname -v` ends in `Debian 6.12.122-1 (2026-12-15)`. Metapackage `linux-image-cloud-amd64`, nothing on hold | same (19:219) |
| OpenSSH | `OpenSSH_10.0p2 Debian-7+deb13u4` (package 1:10.0p1-7+deb13u4) | same (19:405) |
| `/etc/ssh/sshd_config` | Changed by the **image**: `PasswordAuthentication no` (line 57) and `ClientAliveInterval 120` (line 125). `Include` is the first active line (12). Also active: `KbdInteractiveAuthentication no`, `UsePAM yes`, `X11Forwarding yes`, `PrintMotd no`, `AcceptEnv LANG LC_* COLORTERM NO_COLOR`, sftp | open (19:678) |
| `/etc/ssh/sshd_config.d/` | **empty** | cloud-init writes `50-cloud-init.conf` only when asked: right |
| `sshd -T` | port 22, `permitrootlogin without-password`, `passwordauthentication no`, `kbdinteractiveauthentication no`, `maxauthtries 6`, `logingracetime 120`, `persourcepenalties` on (`authfail:5 … min:15 max:600`), `authorizedkeysfile .ssh/authorized_keys .ssh/authorized_keys2`, `loglevel INFO` | penalties on: right |
| SSH units | `ssh.service` enabled, sshd itself holds port 22. `ssh.socket` exists, disabled. A local socket `sshd-unix-local.socket` (`/run/ssh-unix-local/socket`), made by systemd's generator. The generator prints one harmless error about vsock at each start | right (19:365) |
| Default user | `debian`, uid 1000, password locked, `debian ALL=(ALL) NOPASSWD:ALL` in `/etc/sudoers.d/90-cloud-init-users`, home 0700, groups adm, dialout, cdrom, floppy, sudo, audio, dip, video, plugdev (no `netdev`) | right, except `netdev` (19:475) |
| Root | password `L`. `/root/.ssh/authorized_keys` holds a line that prints `Please login as the user "debian" rather than the user "root".` and ends with exit code **142** after ten seconds | right |
| sudo | classic 1.9.16p2, `use_pty`, `secure_path` with `sbin`, no `/etc/sudoers-rs` | right |
| `PATH` over SSH | `/usr/local/bin:/usr/bin:/bin:/usr/games`. Not found as a normal user: `sshd sysctl swapon ufw iptables iptables-save nft modinfo tc visudo useradd usermod mkswap sfdisk`. Found: `findmnt ss ip lslocks growpart networkctl resolvectl` | right (19:717) |
| Shell | `/bin/sh` is dash, `set -o pipefail` works. `awk` is mawk | right |
| apt | 3.0.4. `/etc/apt/sources.list.d/debian.sources`, new format, `Types: deb deb-src`, `URIs: mirror+file:///etc/apt/mirrors/debian.list` (and `debian-security.list`), suites `trixie trixie-updates trixie-backports` and `trixie-security`, component `main`. The two mirror files are written by cloud-init at the first boot: `https://deb.debian.org/debian` and `https://deb.debian.org/debian-security`. `sources.list` holds one comment. The package lists are empty | right (19:481) |
| Automatic updates | `unattended-upgrades` 2.12 installed, `20auto-upgrades` with both values `"1"`, both apt timers enabled (6:00 and 18:00 plus up to 12 h; 6:00 plus up to 60 min), service active. Three `Origins-Pattern` lines, `-updates` not among them | right (19:561) |
| Installed | `iptables` 1.8.11 (nft backend), `curl`, `wget`, `zstd` 1.5.7, `sudo`, `polkitd`, `apt-listchanges`, `initramfs-tools`, `python3`, `linux-sysctl-defaults`, `sqv` | right; `zstd` was not in the note |
| Missing | `ufw nft needrestart unzip logrotate cron rsyslog jq lsof rsync gnupg gpgv fail2ban chrony tmux htop qemu-guest-agent` | right |
| Port 5355 (LLMNR) | **open on `0.0.0.0` and `[::]`, TCP and UDP**, `resolvectl` shows `+LLMNR -mDNS`. No file of the image against it | "can be open" (19:786) |
| Other listeners | 22, the local resolver on 127.0.0.53 and 127.0.0.54, DHCP client on UDP 68 | right |
| Firewall | no rules, policy `ACCEPT`. The module `ip_tables` is loaded all the same | |
| systemd | 257.13-1~deb13u1, state `running`, no failed unit | right |
| Boot image | `initramfs-tools` 0.148.4, `COMPRESS=zstd`, level 9 unless `COMPRESSLEVEL` is set, `MODULES=most`. The file is 18.3 MB and starts with an unpacked cpio part | right (19:835), size was open |
| Disk | One ext4 partition with `/boot` in it, `/boot/efi` apart. Grown to 20 GB at the first boot, `growpart --dry-run` prints `NOCHANGE`, exit 1 | |
| Memory, swap | 966 MB total, about 740 MB free when idle. **No swap.** `zram` is a module in the cloud kernel, **`zswap` is not built in** (`# CONFIG_ZSWAP is not set`) | zswap "there, off" (19:825) is wrong for the cloud kernel |
| `/tmp` | tmpfs, `size=495068k`, half of the memory, `rw,nosuid,nodev` | right |
| cloud-init | 25.1.4. No `datasource_list` in the image: all sources are tried, `ds-identify` picks one. `01_debian_cloud.cfg` sets the user and `generate_mirrorlists: true`. Default `preserve_hostname: false`, `disable_root: true` | right |
| Left by cloud-init | `/etc/netplan/50-cloud-init.yaml` (0600), `/etc/sudoers.d/90-cloud-init-users`, both keys files, three new host keys, `/etc/apt/mirrors/*.list`, `/etc/hostname`, `/var/lib/cloud/instance/user-data.txt` (0600), two log files | |
| Congestion control | `cubic`, available `reno cubic`. `sysctl -w net.ipv4.tcp_congestion_control=bbr` returned 0 and loaded the module by itself. Default qdisc `fq_codel` | cloud kernel was open (19:812) |
| Other kernel values | `ptrace_scope` 0, `kptr_restrict` 0, `dmesg_restrict` 1, `kernel.panic` 0, `net.mptcp.enabled` 1, `sysrq` 438, `rp_filter` default 2, `kernel.unprivileged_userns_clone` 1. No `/etc/sysctl.conf` at all | right |
| Modules in the cloud kernel | there: `tcp_bbr sch_fq nf_tables nft_compat xt_recent xt_conntrack xt_LOG xt_limit xt_hl nf_conntrack i6300esb softdog zram wireguard tun dummy dccp sctp rds tipc`. Not there: `iTCO_wdt` | was open (19:906) |
| Journal | on disk, no limit set. The maximum at the first start was 282.5 MB on two machines and 1000.2 MB on one: the journal starts while the file system is still growing. A limit of its own (row 5.10) is better than this lottery | right |
| Log files | `btmp` 0 bytes, `wtmp`, `lastlog`, no `auth.log`. No `last`, `lastb`, `lastlog` command | right |
| Time | timesyncd active, `Etc/UTC`, no `/etc/timezone` | right |
| Login message | `/etc/motd`, `10-uname` and also `92-unattended-upgrades` | one script more than in 19:277 |
| Locale | `LANG=C.UTF-8` | right |
| Core dumps | `DefaultLimitCORE=0:infinity` | right |

**The checks of step 1 as the report writes them** (as the default user, 13 s): all ran. `missing=ufw nft needrestart unzip`, `deny_rules=0`, `nft_lines=no-tool`, `firewall_modules=ip_tables nf_tables`. The conffile check, the trust switches, the hold list, port 443 and the lock check print nothing, as they should. Two remarks:

- The first grep of step 5 (`sshd_config.d/*.conf`) prints `grep: sshd_config.d/*.conf: No such file or directory`, because the folder is empty. "Nothing" is the good answer there, so the line needs `-s` or `2>/dev/null`.
- `firewall_modules` is not empty on an untouched Debian. `ip_tables` is there from the start, and `nf_tables` is loaded by the check itself, because `iptables-save` runs one line earlier. This line is no sign of foreign rules there.

## T33-2. Which check finds a cut-off boot image on Debian 13?

**Takeaway.** `lsinitramfs`, with two conditions: exit status 0 **and** the name `init` in the list. The two Ubuntu checks of step 10 do not fit. The report had no command for Debian (N-068: "another check is needed there"). Topic 34 found the same form on its own (note 34, T2.2).

- `zstd -tq` on a healthy image: `unsupported format`, exit 1. The loop of the report prints `damaged:` for a good image, because Debian's file starts with an unpacked archive (7.6 MB) and only the second part is `zstd`. **lab-tested**
- `find /boot -name 'initrd.img-*' -size -10M`: prints nothing (18 to 21 MB), so no false alarm. But every cut above 10 MB passes too. **lab-tested**
- `lsinitramfs <file>`, tried on copies of two images (18.3 MB made by Debian with level 9, 21.0 MB made in T33-8 with `COMPRESSLEVEL=1`). **lab-tested**

| Copy | Exit status | `init` in the list | Status alone | Status and `init` |
|---|---|---|---|---|
| whole | 0 | yes | good | **good** |
| empty file | **0** | no | good (wrong) | **damaged** |
| cut exactly between the two parts | **0** | no | good (wrong) | **damaged** |
| cut at 500 kB, in the first part, 100 kB into the second part | 1 | no | damaged | **damaged** |
| cut in the middle of the second part, last 100 bytes missing, last byte missing | 1 | yes | damaged | **damaged** |

It always ended by itself, 2 seconds for each file (emulated). `unmkinitramfs` gives the same answers but is slower.

The form for step 10:

```sh
# Debian 13, as root. Good = no output
for k in /boot/vmlinuz-*; do i="/boot/initrd.img-${k#/boot/vmlinuz-}"
  [ -e "$i" ] || { echo "missing: $i"; continue; }
  l=$(timeout 300 lsinitramfs "$i" 2>/dev/null) && printf '%s\n' "$l" | grep -qx init || echo "damaged: $i"
done
```

How Debian writes the file (seen in `/usr/sbin/update-initramfs` and in `/boot` while it ran, T33-8): the new image grows as `initrd.img-<version>.new` and is renamed only after success. So a build that is killed leaves no cut-off image under the final name. **lab-tested** for the `.new` file, the rename **verified** in the script.

## T33-3. Is there an emergency shell on Debian 13 when root is locked?

**Takeaway.** No. The two files of row N-038 cure it. Prediction of the report right.

- Untouched image, root `L`, `systemctl emergency`, serial console: `Cannot open access to console, the root account is locked. See sulogin(8) man page for more details. Press Enter to continue.` Enter starts the default target again, and SSH came back after 45 s. **lab-tested**
- With `[Service]` and `Environment=SYSTEMD_SULOGIN_FORCE=1` for `emergency.service` and `rescue.service`: `Press Enter for system maintenance`, then `root@…:~#` without a password, while `passwd -S root` still shows `L`. `exit` went on with the start, SSH back after 47 s. **lab-tested**

## T33-4. The fourteen steps in one go

**Takeaway.** Everything passed at the first try on an untouched overlay of the new image with 1 GB of memory, 07:33:24 to 07:54:45 UTC. Both rollbacks were armed and called off. The six core rows that the end-to-end runs on Ubuntu had left out ran here at their place in the order: the two emergency shell files, the dpkg repair, ufw's log off, the journal limits, the LLMNR file and the look at the apt locks. So did the final forms of the sshd file (without `LogLevel`) and of the reload (`systemctl try-reload-or-restart ssh`).

"As written" means: the command block of the report, nothing changed but the placeholders.

| Step | Verdict | What happened (**lab-tested**) | Emulated time |
|---|---|---|---|
| 1 Look | as written, one noisy line in step 5's scan | See T33-1. The key fingerprint on the serial console and the one from the network were equal, then pinned | 39 s and 25 s |
| 2 First login | as written, user `debian` | `true` 0, `sudo -n true` 0. Root prints "Please login as the user "debian"…", exit 142 | in step 1 |
| 3 cloud-init | as written | `status --wait` 0, `Valid schema`, marker file there | 19 s |
| 4 Admin | as written | `useradd` 0, `visudo` OK, both keys in, modes 700, 700, 600, 440, password `L`. Fresh login and `sudo -n true` 0. The new user has the group `sudo` only | 5 s |
| 5 SSH | as written | copy 0, timer `active`, `sshd -t` 0, `allowusers keeper`, `port 22`, reload 0. From outside: admin 0; root, `debian` and a password each 255 `Permission denied (publickey).` Cancel 0, mark file absent. Sulogin files `verify` 0, root `L`, default user and its sudo rule gone | 15 s and 27 s |
| 6 Packages | one package more: `logrotate` | Name lookup 0, `dpkg --configure -a` 0, lists at the first try (28.8 MB, of which 10.5 MB are source lists), apt was the newest already. 13 new packages, 8.9 MB to load, 57.9 MB on disk (ufw 0.36.2-9, needrestart 3.11-1.1~deb13u2, logrotate 3.22.0-1, unzip, Perl). No new listener. needrestart file written, `syntax OK` | 78 s and 122 s |
| 7 Firewall | as written | Rules, `ufw logging off` 0, enable 0, fresh login 0, joined check `OK`, port 25 rejected in IPv4 and IPv6, cancel 0. LLMNR: four sockets on 5355 before, none after, name lookup still 0 | 24 s, 4 s and 10 s |
| 8 Files | two Debian forms, both named in the report: `Origins-Pattern` and `COMPRESSLEVEL=1` | Swap 1 GB, `findmnt --verify` 0 before and after (two harmless warnings), all unit files `verify` 0, journal limit 200 MB active, `sysctl` 0, connection table 65,536, timezone right already. `apport`, `motd-news`, `fwupd-refresh`: `not-found`. No failed unit | 48 s |
| 9 Upgrade | as written | One update only (`sudo`), exit 0, no question. `dpkg --audit` empty, 0 left. For a real load of updates see T33-8 | 49 s |
| 10 Boot image | **needed the Debian command** of T33-2 | 26.04 form: false alarm. 24.04 form: nothing. Debian form: nothing, 2 s | 5 s |
| 11 Restart | as written | New boot ID, `running`, no failed unit. Read back: root `rw`, swap, `bbr`, `tcp_mtu_probing` 1, `mptcp` 0, `panic` 10, table 65536 and 8192, cloud-init `disabled`, `-LLMNR`, firewall check `OK` | 111 s |
| 12 Xray | as written | Hash OK, unit `verify` 0, `run -test` as `xray` 0, `active`, `running`, `enabled`, `NRestarts=0`, `*:443` with `bbr`, the nine paths with the report's owners and modes. Through the tunnel `200 200 200`; a private address and the server's own localhost refused; a stranger sees the decoy with a valid certificate. `CapEff` 0x400, `Seccomp` 2, exposure `1.4 OK`, 42 MB of memory. TLS check `0.94 0 55` | 6 s and 28 s |
| 13 Clean-up | as written | `clean` 0, timers on, three reboot lines in `apt-config dump`, state file 0600, `sync` 0. The leftover check shows nothing of the setup | 5 s and 4 s |
| 14 Last look | as written | Restart: `running`, no failed unit. The status script ran unchanged: `release=debian 13`, `support_ends=2030-06-30`, `kernel_running` and `kernel_newest` equal, `xray_tls=1.35 0 16`, `failed_units=` empty. Firewall check `OK`, VPN test the same as in step 12 | 140 s and 22 s |

The steps took about 15 minutes together, 21 minutes with the lab parts and my pauses.

Lines of the status script that look odd on a fresh Debian and are normal:

- `upgrade_run_age_days=unknown` until the first automatic run has written its stamp.
- `login=1 publickey root` in the list of logins: the admin's own first try as root in step 2. sshd accepts the key and then only prints the line about `debian`.
- `ntp_synced=no` is the lab, which has no time server.

More checks on the finished server, all **lab-tested**: the two lines of row L2-6 work (`User=xray`, `NoNewPrivileges=yes`, `ProtectSystem=strict`; the three reboot values). The last but one field of `uname -v` is the package version of the running kernel (`6.12.122-1`), so a rebuilt kernel with the same name can be told apart. `SocketBindDeny=any` is enforced: inside the same sandbox a bind to TCP 8081 fails with `Operation not permitted`, UDP is allowed. No packaged config file is changed. 335 packages, 1.9 GB used with the swap file.

## T33-5. Does the rollback of step 5 bring the old SSH back?

**Takeaway.** Yes, in both cases, on a server where nobody could log in any more. Login worked again 7 seconds after the timer fired.

**Case 1, a wrong name in `AllowUsers`.** Step 5 as written, but with `AllowUsers nobody-here`. `sshd -t` 0 and reload 0, so nothing warns you. The timer was not called off. **lab-tested**

| Time (UTC) | What |
|---|---|
| 08:02:48 | timer armed for 300 s, file written, reload |
| 08:02:54 and 08:04:41 | fresh logins as admin and as `debian`: 255, `Permission denied (publickey).` |
| 08:07:48 | the timer fires |
| 08:07:55 | sshd listens again with the old settings |
| 08:08:10 | fresh login as admin 0, as `debian` with `sudo -n true` 0 |

Afterwards `/etc/ssh/sshd_config.d` was empty as before step 5, `sshd -T` showed the image's values, the mark `/run/vps-rollback.fired` was there, the timer and its service were gone by themselves and no unit had failed. `systemctl stop vps-rollback.timer` then prints `Unit vps-rollback.timer not loaded.` with exit **5**. That is the sign that the rollback has fired. Two things stay in `/root`: the script and the copy `vps-sshd.old`. A second run of step 5 overwrites both.

**Case 2, a broken file and a restart.** `PermitRootLogin maybe` in the drop-in, timer at 120 s to save time. **lab-tested**

- `sshd -t`: `unsupported option "maybe"`, exit 255.
- `systemctl try-reload-or-restart ssh`: exit 1, and the old sshd went on listening. So the reload command of the report cannot shut you out with a file that does not parse.
- `systemctl restart ssh`: exit 1. systemd tried five more times, then `Start request repeated too quickly`. No listener on port 22, fresh logins 255. The open session lived on.
- The timer fired at 08:13:14, sshd listened at 08:13:21, both logins 0. The unit was in the state `failed` until then; the script's `reset-failed` clears that first.

## T33-6. Does the rollback of step 7 open the firewall again?

**Takeaway.** Yes. This is the first time that the exact script of the report fired: `flush-all` first, then `ufw disable`, then `flush-all` again (the report calls it a conclusion that "was not fired itself"). Afterwards there is no firewall, and step 7 can be run again at once.

Copy of the server from before step 7. Step 7 as written, but without the line `ufw allow 22/tcp`. **lab-tested**

| Time (UTC) | What |
|---|---|
| 08:15:41 | timer armed for 300 s, `ufw --force enable` (11 s emulated) |
| 08:15:53 to 08:16:18 | fresh login: `Connection timed out during banner exchange`, 255. The open session lived on |
| 08:20:41 | the timer fires |
| 08:20:56 | the script is done (15 s, 13.7 s of it processor time, emulated) |
| 08:20:58 | fresh login 0 |

Afterwards `iptables -S` and `ip6tables -S` showed three `ACCEPT` policies and no chain of ufw. `ufw status` said `inactive`, `ufw.conf` had `ENABLED=no`, no unit had failed. The wrong rules stay in ufw's own files, so the second try started with them and only added the SSH rule: enable 0, fresh login 0, joined check `OK`, cancel 0, 22 s.

One word lies here too: **`systemctl is-active ufw` said `active` before step 7, during the lockout and after the rollback.** The package switches its service on, and the service counts as active once it ran at boot, with or without a firewall. Read the kernel's rules, as the report says.

## T33-7. What does a second run change?

**Takeaway.** Nothing. The same as on Ubuntu 26.04 (test D6).

Steps 3 to 10 and 13 ran again on the finished server, with the rollbacks armed and called off. Step 12 was skipped because a config exists. I compared 2,524 lines before and after: checksums, owners and modes of all files in `/etc`, `/usr/local` and `/root`, the firewall rules, the state of all units. The only difference is `/etc/shadow-`, the backup copy that `passwd` and `chage` write. **lab-tested**

- Exit codes that mean "already done": `useradd` 9, `pkill` 2, `userdel` 6, `systemctl reset-failed` 1. `cloud-init status --wait` returns 0 at once with `status: disabled`. ufw prints `Skipping adding existing rule`.
- All fresh logins 0, root refused, the three reboot lines of step 13 still there (rule L2-4 works), firewall check `OK`.
- Step 7 took 86 s instead of 24 s (emulated). 78 s of it are the `ufw` lines **before** the timer: on a running firewall each `ufw default` stops and starts the whole firewall. On a healthy server that is only slow. On a damaged one it is a lockout, see T33-10.

## T33-8. The same order on an image that is seven weeks old

**Takeaway.** The same result, now with real work in steps 9 to 11: 40 updates, a new kernel, a new boot image, new boot loader files. No failure, no question, no lockout. The server came back with the new kernel.

Untouched overlay of the old image (Debian 13.7 packages, kernel 6.12.115-2), 1 processor, 1024 MB, 08:22 to 08:59 UTC. Only what differs from T33-4: **lab-tested**

| Step | What happened | Emulated time |
|---|---|---|
| 5 | Here `debian` still had an open connection. So `pkill` 0, `user@1000.service` was `failed`, `reset-failed` 0. In T33-4 there was none: `pkill` 1, no failed unit, `reset-failed` 1 with `not loaded`. **Both pairs are good** | 12 s and 18 s |
| 6 | apt itself 3.0.3 to 3.0.4 (three packages), then the same 13 packages | 129 s and 105 s |
| 9 | `40 upgraded, 1 newly installed`, 72.4 MB to load, 36 MB more on disk. Among them `libc6`, `openssl`, `sudo`, `passwd`, `dbus`, `grub`, the kernel. The boot image took about three minutes. GRUB was installed again for BIOS and for EFI: `No error reported`. `dpkg --audit` empty, nothing left to upgrade | 12 min |
| 10 | Both images whole (Debian form), 26.04 form: two false alarms | 8 s |
| 11 | `/run/reboot-required` was there, with `linux-image-6.12.122+deb13-cloud-amd64` and `dbus` in the `.pkgs` file. Restart: kernel 6.12.122-1, `running`, no failed unit, flag gone, firewall check `OK`, swap and all kernel values there | 132 s |
| 12 to 14 | the same as in T33-4: `200 200 200`, decoy for a stranger, exposure `1.4 OK`, `xray_tls=1.01 0 16`, no failed unit after the second restart | |

- While apt worked, `systemd-inhibit --list --no-legend | grep ' block'` printed `APT 0 root … apt-get shutdown APT is installing or removing packages block`. So the look of row N-069 sees apt on Debian 13. **lab-tested**. The refused restart itself was not tried here.
- **Memory for the boot image, 1024 MB, Xray idle, looked at once a second.** With `COMPRESSLEVEL=1` `zstd` took 15 MB and the image has 21.0 MB. With Debian's own level 9 `zstd` took 61 MB, the image has 18.7 MB. In both cases more than 600 MB of memory stayed available and swap was not touched, also while the whole kernel package was installed. So with 1 GB row N-053 is a small help and no need. (One processor. `zstd` runs with one thread for each processor, so with two it takes more.) **lab-tested**
- The boot image holds no sysctl file (`lsinitramfs … | grep -c sysctl`: 0). So row N-061 (rebuild the boot image when the sysctl file changes) is not needed on Debian 13. **lab-tested**
- `apt-listchanges` reads all packages before the installation (up to 100 s between the last download and the first package, emulated) and then prints nothing. It never waited for a key.

## T33-9. needrestart restarts the unit in which the tool's own upgrade runs

**Takeaway.** Row N-067 (long steps as a named unit) and `NEEDRESTART_MODE=a` do not fit together. When the upgrade brings a new `libc6`, needrestart stops the tool's unit and starts it again, so the whole job runs twice and the result of the first run is lost. One line in the needrestart file that the tool writes anyway cures it. Topic 34 met the same trap (note 34, T6.1).

**Found by accident in T33-8.** I had started step 9 with `systemd-run --unit=lab-step9`, so that my own time limit could not cut it off. The end of the upgrade log: `Restarting services...` and then `systemctl restart lab-mem.service lab-step9.service ssh.service systemd-resolved.service systemd-timesyncd.service systemd-udevd.service`. The journal: `Stopping lab-step9.service`, `Stopped`, `Started`, one second apart.

**Repeated with a control**, on the finished server: `systemd-run --unit=vps-up -p RemainAfterExit=yes -p RuntimeMaxSec=1800 /bin/sh /root/nr.sh`, as in N-067. The script writes a line at its start and at its end, and installs `libc6` once more (`--reinstall`), which is what a security update of `libc6` looks like. **lab-tested**

| Variant | The job ran | needrestart about the unit |
|---|---|---|
| `NEEDRESTART_MODE=a`, file as in the report | **twice**: two start lines, one end line | `systemctl restart … vps-up.service` |
| the same, plus one line in the file (below) | once | listed under `Service restarts being deferred`; `ssh`, `systemd-resolved` and the others were restarted |
| `NEEDRESTART_MODE=l` for this one command | once | only listed, nothing restarted |

```perl
# /etc/needrestart/conf.d/50-local.conf, complete. perl -c: syntax OK
$nrconf{restart} = 'a';
$nrconf{override_rc}{qr(^<tool>-)} = 0;
```

- **The tool does not see it.** Afterwards the unit shows `Result=success`, `ExecMainStatus=0` and `NRestarts=0`, all from the second run. Only the invocation ID is another one than `systemd-run` printed.
- dpkg had finished in every case, so no package was harmed. A job that does more than the upgrade is cut off in the middle and starts again.
- The daily run is safe: needrestart's own list leaves `apt-daily.service`, `apt-daily-upgrade.service` and `unattended-upgrades.service` alone. So was step 9 over plain SSH: a login session is never restarted. **verified** in `/etc/needrestart/needrestart.conf` 3.11
- Xray was not restarted: it is one file without system libraries. Same start time, `NRestarts=0`. **lab-tested**
- Ubuntu ships the same program. Mode `a` and the same list are there too (note 21:1276), so the trap is likely there as well. Not run here, **inference**.
- When `libc6` is replaced, systemd starts itself again. For a moment `systemctl` fails with `Failed to connect to system scope bus via local transport: Connection refused`. A tool that polls a unit must ask again and not give up. **lab-tested**, seen in every run

## T33-10. Step 7 on a server whose firewall rules were emptied

**Takeaway.** As written, step 7 locks a server out when it runs a second time and the rules in the kernel were emptied before. The first `ufw` line does it, and at that moment no rollback is armed. Moving the timer to the top and adding one `flush-all` line cures it. This is about the order of the commands, not about Debian: ufw 0.36.2 has the same code on Ubuntu (inference, not run there).

**Why.** `ufw default …` on a firewall that is switched on stops and starts the whole firewall. **verified** in `/usr/lib/python3/dist-packages/ufw/frontend.py`, `set_default_policy`: `if self.backend.is_enabled(): stop_firewall(); start_firewall()`. That is the same as `ufw reload`, and the report forbids `ufw reload` for exactly this state (step 7, "three hard rules"). On the first run ufw is still off, so nothing happens there.

**The state** (that of test C1): `iptables -P INPUT ACCEPT; iptables -F`, the same for `ip6tables`. The server is open, `ufw status` says `active`, the joined check prints ten `DIFFERENT` lines. A tool or a tired admin can cause it. A second run is the report's repair "for every doubt".

| What ran | Fresh login afterwards | Timer |
|---|---|---|
| Only the first line of step 7, `ufw default deny incoming`, as a call of its own | **255**, `Connection timed out during banner exchange`. The open session froze too | **not armed.** Only a restart from the provider's panel would help here (inference: the rule files are good). In the lab a timer of my own opened it |
| The whole block as one script in one call | 255 for six minutes. The call froze after two lines, the script went on without it, armed the timer 70 s after the start of the call, and the rollback opened the server at the end. Then there was no firewall | armed after the lockout |
| **The order below** | **0** at once, joined check `OK`, no lockout | armed before the first change |

```sh
# step 7, proposed order. Nothing new but the place of the timer and the line with flush-all
#  1. write /root/<tool>-rollback.sh as in the report, arm the timer, systemctl is-active must print: active
/usr/lib/ufw/ufw-init flush-all                           # opens everything for some seconds, open sessions go on
ufw default deny incoming; ufw default allow outgoing
ufw allow <ssh-port>/tcp comment 'ssh'; ufw allow 443/tcp comment 'https'
ufw reject out 25/tcp
ufw logging off
ufw --force enable
#  2. fresh login, joined check, cancel the timer, as in the report
```

The same block ran in three states on the finished Debian server: rules emptied (85 s), ufw off after a fired rollback (25 s), healthy (83 s, all emulated). Each time: fresh login 0, joined check `OK`, cancel 0. The rule text after the last two was the same, IPv4 and IPv6 (hash of `iptables-save` without the counters). **lab-tested**

- Price: while the block runs a second time, the server has no firewall for some seconds. It listens on 22 and 443 only, so this costs little.
- `flush-all` removes every iptables rule. Row 4.1 has already stopped the tool when the image had rules of its own.
- With this order step 7 is also the short form of the repair in row N-096. Only damage in ufw's own files still needs `ufw --force reset`.

## T33-11. A restart while apt works

**Takeaway.** Debian 13 refuses, as the report predicted for row N-069. The text is another one than on Ubuntu 26.04, so a tool must look at the exit status and not at the words.

The kernel package was installed once more (`apt-get --reinstall install linux-image-…`) in a unit of its own. While dpkg built the boot image, as root:

```
# systemd-inhibit --list --no-legend | grep ' block'
APT   0 root 7541 apt-get   shutdown APT is installing or removing packages   block
# systemctl reboot
Call to Reboot failed: Access denied
# echo $?
1
```

- `reboot`, `shutdown -r now` and `systemctl poweroff` as root, and `systemctl reboot` as the admin without `sudo`: the same text, exit 1 each. The boot ID stayed the same, the package run ended with 0, nothing restarted later. So the restart is lost, not postponed. systemd 257.13. **lab-tested**
- Ubuntu 26.04 says `Operation denied due to active block inhibitor` (report, step 11).
- The fresh kernel package wrote `/run/reboot-required` and its name into `/run/reboot-required.pkgs`. **lab-tested** (open point 10 of note 19)

## T33-12. A server that stops in emergency mode

**Takeaway.** Row L2-2 works on Debian 13: the server restarts itself again and again until the cause is gone. Together with the two files of N-038 there is a root shell on the console in between.

On the finished server of T33-8: a line in `/etc/fstab` for a disk that does not exist, then a restart. To save time: 10 s for the device instead of 90 s, and `RuntimeMaxSec=90` instead of 15 minutes. **lab-tested**

```
[ TIME ] Timed out waiting for device dev-disk-by\x2duuid-…
[DEPEND] Dependency failed for local-fs.target - Local File Systems.
You are in emergency mode. …
Press Enter for system maintenance
        (90 seconds later, by itself)
systemd-shutdown[1]: Rebooting.
```

- No SSH during that time. It happened three times in a row, because the bad line was still there.
- In the third round I pressed Enter on the serial console: a root shell without a password, although root is locked. `mount -o remount,rw /`, the old `/etc/fstab` back. Nothing else. The server restarted itself at the end of its 90 seconds, and SSH, Xray and the firewall were back (`OK`).
- The time limit also ends a shell in which somebody is typing. 15 minutes are enough for a repair, but not for a search.

## T33-13. A second SSH port with a reload

**Takeaway.** Works on Debian 13 without a restart of SSH, because no socket unit is in the way (open point 1 of note 19).

A drop-in with `Port 22` and `Port 2222`: `sshd -t` 0, `systemctl try-reload-or-restart ssh` 0, the same main process before and after, both ports open in IPv4 and IPv6, the open session lived. After the four restarts of T33-12 both ports were open again. File removed, reload: only 22 is left. ufw was not changed and port 2222 was not tried from outside. **lab-tested**

## T33-14. The corrected order in one go

**Takeaway.** The report's order with the corrections of this note ran on an untouched overlay of the old image, driven by one script that stops at the first failed login gate. It never stopped. 09:41:53 to 10:07:52 UTC, 26 minutes (emulated, with the lab parts). **lab-tested**

Changed against T33-8, nothing else:

| Step | Change | Result |
|---|---|---|
| 5 | `grep -sHniE` in the first scan line | the scan prints nothing |
| 5 | no pause between the refused logins | root, `debian` and a password 255 each, the admin right after them 0. So three refused logins in a row did not trigger the penalty here. The machine is slow, a fast one was not tried |
| 6 | the second needrestart line | `perl -c` OK |
| 7 | the order of T33-10, here as a first run | fresh login 0, check `OK` |
| 9 | as a unit: `systemd-run --unit=vps-upgrade -p RemainAfterExit=yes -p RuntimeMaxSec=1h … full-upgrade` | 40 updates and the kernel in 488 s. needrestart restarted `ssh`, `systemd-resolved`, `systemd-timesyncd`, `systemd-udevd` and **not** the unit: same invocation ID, `Result=success`, `dpkg --audit` empty, 0 left |
| 10 | the loop of T33-2 | no output, 5 s |

At the end: new kernel, no failed unit, firewall check `OK`, `xray_tls=0.96 0 16`, three requests through the tunnel 200. While step 9 replaced `libc6`, one of my polls got `Failed to get properties: Message recipient disconnected from message bus without replying`. The next one worked.

## T33-15. dpkg was killed: does the daily update repair it?

**Takeaway.** Yes, with the file of N-056. Without it the updates stop in silence. The same as on Ubuntu (test B6).

A small lab package, dpkg killed with `kill -9` in the middle of its script. `apt-daily-upgrade.service` was started by hand, not by its timer. **lab-tested**

| | Start of the unit | State afterwards |
|---|---|---|
| after the kill | | package `iF`, 6 files in `/var/lib/dpkg/updates`, `apt-get check` 100: `dpkg was interrupted` |
| without `10-repair.conf` | exit **0**, `success`, 5 s | the same, no `upgrade-stamp` |
| with it | exit 0, 42 s | journal `Setting up labdemo (1) ...`, package `ii`, folder empty, `apt-get check` 0, new `upgrade-stamp` |

## T33-16. A kernel crash

`echo c > /proc/sysrq-trigger` on the finished server, `kernel.panic = 10` from step 8. Console: `Kernel panic - not syncing: sysrq triggered crash`, `Rebooting in 10 seconds..`, then a new start with `recovering journal`. Login back after 117 s (emulated), `running`, no failed unit, Xray active, firewall check `OK`. The counter-test with 0 was not run. **lab-tested**

## Where a command, a path or a package of the report is different on Debian 13

All **lab-tested** in the tests named in the last column, unless a line says otherwise. "Image" means that the point depends on the official image and can be different on a provider's own image. "Debian" means that it comes from Debian's packages.

| Step | In the report | On Debian 13 | Form that works | From | Test |
|---|---|---|---|---|---|
| 1 | `firewall_modules=` as a hint for foreign rules | never empty: `ip_tables` is loaded from the start | read `deny_rules` and `iptables-save`, not this line | image | T33-1 |
| 1 | apt sources show the package server | they show `mirror+file:///etc/apt/mirrors/…` | also read `/etc/apt/mirrors/*.list` | image | T33-1 |
| 2 | default user `ubuntu` | `debian` | the tool asks for the name or tries both | image | T33-1 |
| 2 to 5 | commands without `sudo` | no `sbin` in the search path of a normal user | run them with `sudo` or with a full `PATH`, as the report's scripts do | Debian | T33-1 |
| 5 | first scan line, `grep -HniE … sshd_config.d/*.conf` | the folder is empty, `grep` prints an error | `grep -sHniE …` | image | T33-1, T33-14 |
| 5 | reload through `ssh.socket` or `ssh.service` | `ssh.service` only, the socket is off | the same command, the undo script takes its `else` branch | Debian | T33-4, T33-5 |
| 5 | `pkill`, `reset-failed` | both end with 1 when the default user has no open connection | accept 0 and 1 for both | all systems | T33-4, T33-8 |
| 5 | locked root | no emergency shell | the two files of N-038, needed here | Debian | T33-3, T33-12 |
| 6 | `ufw`, `needrestart`, `unzip` | all three missing, `logrotate` too. `curl` and `sudo` are there | `apt-get install --no-install-recommends ufw unzip needrestart logrotate` | image | T33-1, T33-4 |
| 6 | needrestart restarts by itself | Debian's default is `i`, ask | the file `50-local.conf`, with the second line of T33-9 | Debian | T33-4, T33-9 |
| 7 | `/usr/lib/ufw/ufw-init`, the joined check | the same path, the check runs unchanged | as written, in the order of T33-10 | – | T33-4, T33-10 |
| 7 | LLMNR off | open on port 5355, TCP and UDP, all addresses | the file of N-050, needed here | Debian | T33-1, T33-4 |
| 8 | update file with `Allowed-Origins` | Ubuntu's line matches nothing. Debian reads `Origins-Pattern` | one more block: `Unattended-Upgrade::Origins-Pattern { "origin=Debian,codename=${distro_codename}-updates"; };` | Debian | T33-4; effect: note 34, T1.2 and T1.3 |
| 8 | lighter boot image through a dracut file | no dracut. `initramfs-tools` | `COMPRESSLEVEL=1` in `/etc/initramfs-tools/conf.d/90-local.conf`, optional | Debian | T33-8 |
| 8 | `apport`, `motd-news.timer`, `fwupd-refresh.timer`, rsyslog, snapd | none of them exists | ask with `systemctl cat` or skip on Debian | image | T33-4 |
| 8 | rebuild the boot image after a change of the sysctl file (N-061) | not needed: no sysctl file is copied into it | nothing | Debian | T33-8 |
| 9 | the full upgrade | the same command. `apt-listchanges` reads the packages first and prints no question | as written | – | T33-4, T33-8 |
| 10 | `zstd -tq` or the size | the first calls every image damaged, the second misses late cuts | the loop with `lsinitramfs` of T33-2 | Debian | T33-2 |
| 11 | "Operation denied due to active block inhibitor" | `Call to Reboot failed: Access denied`, exit status 1 too | test the exit status | Debian | T33-11 |
| 12 | the Xray steps and the three unit files | no difference. The bind rules are enforced | as written | – | T33-4 |
| 13, 14, S | clean-up, last look, status script | no difference. `support_ends=2030-06-30` is read from the system | as written | – | T33-4 |

No path of the report is missing on Debian 13. No option of a program was refused.

## The 26 open points of note 19, on the official image

| # | Point | Answer | Test |
|---|---|---|---|
| 1 | New SSH port with a reload | works, also after restarts | T33-13 |
| 2 | What the image wrote into `sshd_config` | two lines, both below `Include`. The drop-in wins | T33-1, T33-4 |
| 3 | The whole `00-hardening.conf` | no output, 0 | T33-4 |
| 4 | Admin before `debian` goes | 0, also after the default user and its sudo rule are gone | T33-4 |
| 5 | Rollback timer on 12 | not tested, 12 is out. On 13 it fires once | T33-5, T33-6 |
| 6 | ufw with the cloud kernel | rules are in the kernel, also after a restart and after a kernel update. The module for `limit` is there, `limit` itself was not used | T33-4, T33-8 |
| 7 | A provider's firewall | not testable here | – |
| 8 | Emergency shell with a locked root | refused, then a root shell with the two files | T33-3, T33-12 |
| 9 | Name lookup on templates with ifupdown | the official image has netplan and systemd-resolved, lookup 0. Such templates were not there to test | T33-4 |
| 10 | Restart flag, automatic restart | flag there after a kernel package. The restart by itself: note 34, T1.3 | T33-8, T33-11 |
| 11 | Automatic updates in the image | both values `"1"`, both timers on | T33-1 |
| 12 | One update file for all releases | yes, with the extra block | T33-4, note 34 T1.2 |
| 13 | Repair after an interrupted dpkg run | without the repair file the daily unit does nothing and reports success, with it everything is repaired | T33-15 |
| 14 | LLMNR | open before, no file of the image against it, closed after | T33-1, T33-4 |
| 15 | Xray's sandbox | works, bind rules enforced | T33-4 |
| 16 | Modules in the cloud kernel | all there | T33-1 |
| 17 | `fq` after a restart | the report writes no `fq` line. The interface keeps `fq_codel`, `bbr` works with it | T33-4 |
| 18 | Restart refused while apt works | yes, exit 1. `-i` was not tried | T33-11 |
| 19 | cloud-init's exit codes | 0 on four fresh machines | T33-1 |
| 20 | fail2ban | not offered by the report, not run | – |
| 21 | needrestart with `a` | restarts the services, SSH and the session stay. It also restarts the tool's own unit | T33-9 |
| 22 | `ptrace_scope` | 0 | T33-1 |
| 23 | Logs | no `auth.log`, no rsyslog, no logrotate, no cron | T33-1 |
| 24 | `/tmp` and swap | tmpfs with half of the memory, no swap | T33-1 |
| 25 | Search path over SSH | no `sbin`. `sysctl` is not found | T33-1 |
| 26 | Watchdog and zram | both modules are there, `zswap` is not | T33-1 |

## Not reached, and limits

- One run each, on slow emulated machines. The times say nothing about a real server.
- The official image only. A provider's own Debian image, a first login with a root password, ifupdown templates and a provider's firewall were not tested.
- The lockout of T33-10 and the double run of T33-9 were not repeated on Ubuntu.
- Not tried: IPv6 from outside, port 5355 from outside, `systemctl reboot -i`, a download or an installation that hangs, a second processor during the boot image build, the real 15 minutes of L2-2, arm64.
- The automatic restart at night, the start with a cut-off boot image and its repair are in note 34 (T1.3, T2.3, T2.4).
- The lab gave no time server, so `ntp_synced=no` was never seen as `yes`.
