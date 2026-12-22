# LAB: default state of fresh Ubuntu 24.04 and 26.04 cloud images (topic 21)

## Summary for the report

This lab read the real contents of four Ubuntu cloud images: 24.04 standard (serial 20261215), 26.04 standard (serial 20261212), 24.04 minimal (20261211) and 26.04 minimal (20261215). The two standard disk images were mounted read-only. Round 1's files were run through the real programs in a chroot of an overlay copy. Nothing was booted, so run-time values belong to topics 22 and 23.

What all four images share: `ssh.socket` on port 22 is the only network listener defined in the image. Password login over SSH is already off (`60-cloudimg-settings.conf`). Root has no usable password. unattended-upgrades is installed and on, with the security origins. The journal is already persistent. LLMNR and mDNS are already off. AppArmor and apport are on. There is no swap, no kdump, no `crashkernel=`, no systemd-oomd, no fail2ban and no `unzip`.

What differs between 24.04 and 26.04 and changes Jerry's files: OpenSSH 9.6 against 10.2 (the 10.x key exchange list fails `sshd -t` on 24.04; `PerSourcePenalties` exists only on 26.04). Classic sudo against sudo-rs (on 26.04 `visudo` is visudo-rs and classic sudo is `sudo.ws`). systemd-timesyncd against chrony with NTS. 26.04 has no `/etc/sysctl.conf`, and boot would not read one. `/tmp` is a tmpfs on 26.04. Core dumps are limited on 26.04. The cloud-init unit names differ. Most coreutils commands are the Rust versions on 26.04. The 24.04 cloud image has no `linux-modules-extra`, so `zram`, `i6300esb` and `rds` are missing there.

What differs between standard and minimal: minimal images have no ufw, nftables, iptables, needrestart, rsyslog, cron, logrotate, jq, less, ping or any text editor. Jerry must test for each tool with `command -v`, not by release name.

Round 1 errors found: the checklist says 26.04 turns kdump on (not on cloud images). The apt timer example `OnCalendar=*-*-* 01:30,13:30` means 01:13:30 and 01:30:30 (write `01,13:30`). A broken file in `/etc/sudoers.d/` does not disable sudo; it is skipped with an error. `Defaults !authenticate` does not break sudo-rs; only that line is rejected. A second `Subsystem sftp` line is not an error. The cloud-init example creates a user named `admin`, which fails because a group `admin` already exists. "Ubuntu has ufw" and "needrestart is automatic on Ubuntu" are false on minimal images. The crypto drop-in is not for OpenSSH 9.x only: the 10.2 defaults still offer SHA-1 and 64-bit umac MACs.

Validation result: round 1's sshd drop-ins, sudoers rule, apt drop-ins, systemd units and drop-ins, ufw commands, nftables file, fail2ban jail files and modprobe blacklist all pass the real validators on the matching release, apart from the errors above. Two validators are weaker than round 1 assumes: `fail2ban-client -t` accepts a jail with the wrong backend, and `systemd-analyze verify` accepts the wrong calendar line. Two more traps: `ufw insert 1` fails when the rule list is empty, and ufw applies its own `/etc/ufw/sysctl.conf` at every start.

Still open: everything that needs a running system. That is the real listeners, `systemctl reload ssh` under socket activation, the log tags of OpenSSH 10.2 for fail2ban, and what cloud-init writes on first boot.

## Corrections to round 1

Errors:

Round 1 (00-checklist.md, item 5.5) said: "26.04 turns kdump on; the reserved memory hurts on 1 to 2 GB." | Correct: not on the cloud images. None of the four images has `kdump-tools`, `kexec-tools` or `linux-crashdump`, and the kernel command line of both standard images has no `crashkernel=`. Keep the item as an inventory check only, because an ISO install or a provider template can differ. | Source: lab-tested (dpkg status, `/boot/grub/grub.cfg` and `/etc/default/grub*` in images 20261215 and 20261212; manifests of the minimal images).

Round 1 (03-patching-vulns.md, item 9) said: timer drop-in `OnCalendar=*-*-* 01:30,13:30` for `apt-daily.timer`. | Correct: systemd reads this as hour 01, minutes 13 and 30, second 30. `systemd-analyze calendar` prints `*-*-* 01:13,30:30`. Write `OnCalendar=*-*-* 01,13:30`. `systemd-analyze verify` does not catch the mistake. | Source: lab-tested (`systemd-analyze calendar` on systemd 255.4 and 259.9).

Round 1 (01-access-ssh.md, item 9) said: "A syntax error in any sudoers file breaks sudo for everyone." | Correct: a broken file in `/etc/sudoers.d/` is reported on stderr and skipped. Rules in the other files still work (`sudo -n true` returns 0). Still validate first: `visudo -c` returns 1, and a broken file that holds the admin's only rule does lock that admin out. A broken main `/etc/sudoers` was not tested. | Source: lab-tested (sudo 1.9.15p5 on 24.04; sudo.ws 1.9.17p2 and sudo-rs 0.2.13 on 26.04).

Round 1 (01-access-ssh.md, item 9) said: "`Defaults !authenticate` ... sudo-rs rejects it and sudo breaks completely". | Correct: sudo-rs 0.2.13 rejects only that line. `visudo` returns 1 with `syntax error: unknown setting: 'authenticate'`. `sudo` prints a warning and still honours a `NOPASSWD:` rule. A user whose only passwordless path was `!authenticate` gets a password prompt (inference: with a locked password that looks like "sudo is broken"). | Source: lab-tested (26.04 image, sudo-rs 0.2.13-0ubuntu1.3).

Round 1 (01-access-ssh.md, item 14) said: a duplicate `Subsystem sftp` in a drop-in "can be an error (own knowledge)". | Correct: it is not an error on OpenSSH 9.6p1 or 10.2p1. `sshd -t` returns 0 and the first definition read wins, which is the drop-in, because `Include` is the first line of `sshd_config`. The advice to leave it out is still good: a drop-in line silently replaces the main file's line. | Source: lab-tested (`sshd -t`, `sshd -T` in both images).

Round 1 (07-baselines-tools.md, section (a), cloud-init example) said: user-data with `users: - name: admin`. | Correct: both images already have an empty group `admin` (GID 110 on 24.04, 107 on 26.04). `useradd admin` fails with exit code 9 ("group admin exists"), with and without `-U`. The name is also covered by `%admin ALL=(ALL) ALL` in `/etc/sudoers`. Use another name. | Source: lab-tested (`useradd` in both images). That cloud-init then fails to create the user is an inference.

Round 1 (00-checklist.md, item 4.3) said: "Ubuntu has it [ufw], inactive." | Correct: true for the standard cloud images (ufw 0.36.2, `ENABLED=no`). The minimal cloud images have no ufw, no iptables and no nftables. | Source: verified (manifests and dpkg status of all four images).

Round 1 (00-checklist.md, item 2.9) said: needrestart is "Automatic on Ubuntu 24.04+". | Correct: true only where needrestart is installed. It is in the standard images (3.6 and 3.11) and absent from both minimal images. | Source: verified (manifests); the automatic mode itself was confirmed in the package's apt hook and code.

Round 1 (00-checklist.md, item 6.1 and the "Decisions" list) said: "Debian 13 ignores `/etc/sysctl.conf`", with no word on Ubuntu. | Correct: Ubuntu 26.04 has the same trap. The image has no `/etc/sysctl.conf` and no `99-sysctl.conf` link. A hand-made `/etc/sysctl.conf` is read by `sysctl --system` but not by `systemd-sysctl`, so it is lost at the next boot. | Source: lab-tested (`systemd-sysctl --cat-config` and `sysctl --system` in the 26.04 image).

Round 1 (00-checklist.md, item 5.10) said: "journald persistent" as work to do. | Correct: already true in all four images. Round 1's own area file 04, item 11, says so for 24.04, so this is a fix to the checklist wording. `/var/log/journal` exists, so the 24.04 default `Storage=auto` writes to disk, and the 26.04 built-in default is `Storage=persistent`. Only the size cap is new work. | Source: verified (`var/log/journal`, `etc/systemd/journald.conf` in the images).

Round 1 (00-checklist.md, item 9.16) said: fail2ban health is "`fail2ban-client -t`, the jail matches something". | Correct: only the second half proves anything. `-t` checks syntax only. It returned 0 for a recidive jail with the wrong `backend = systemd`. A health check must also read `fail2ban-client status <jail>` and test the filter with `fail2ban-regex`. | Source: lab-tested (fail2ban 1.0.2-3ubuntu0.1 and 1.1.0-9, installed in overlay copies; the install is a lab artefact).

Round 1 (05-network-xray-runtime.md, Summary table and item 5.08) said: on Ubuntu 26.04 "kdump is on by default", so do not set `kernel.kexec_load_disabled = 1` there. | Correct: the same as the line for checklist 5.5. On a cloud image there is no kdump, so that reason does not apply. | Source: lab-tested, as above.

Round 1 (03-patching-vulns.md, item 12) said: alert when `/var/lib/apt/periodic/update-success-stamp` is older than 3 days. | Correct: that file is written only by the hook `/etc/apt/apt.conf.d/15update-stamp` of `update-notifier-common`. Minimal images do not have the hook, so this check would alert for ever there. `/var/lib/apt/periodic/update-stamp` is written by apt's own daily script after a successful `apt-get update` in all four images. | Source: verified (`etc/apt/apt.conf.d/` of all four images; `usr/lib/apt/apt.systemd.daily`, lines 450 to 454, in both standard images).

Round 1 (03-patching-vulns.md, items 4 and 10; 06-monitoring-backup.md, short list) said: needrestart is installed by default on Ubuntu Server 24.04 and 26.04. | Correct: on the standard cloud images, yes. On the minimal cloud images, no. This is the image as Canonical builds it, not a provider that stripped packages. | Source: verified (manifests).

Round 1 (04-system-basics.md, item 18) said: "Ubuntu Server has most [tools] already", and minimal cloud images "lack man pages and docs". | Correct: the minimal cloud images lack much more: `jq`, `less`, `htop`, `lsof`, `tmux`, `vim`, `nano`, `git`, `rsync`, `ping`, `dig`, `gnupg`. `unzip` is missing from all four images. | Source: verified (manifests and dpkg status).

Round 1 (05-network-xray-runtime.md, item 5.08) said: "Ubuntu ships `/etc/sysctl.d/10-*.conf`" (own knowledge). | Correct: only on 24.04 (nine `10-*.conf` files). On 26.04 `/etc/sysctl.d/` holds only `99-cloudimg-ipv6.conf` and a README. The same settings are in `/usr/lib/sysctl.d/55-*.conf` and `50-default.conf`. A script that reads `/etc/sysctl.d/` to learn the defaults finds nothing on 26.04. | Source: verified (directory listings of both images).

Round 1 (06-monitoring-backup.md, item 21) said: "Ubuntu's default for `kernel.panic` may already be non-zero on some images (own knowledge)". | Correct: it is 0 on both cloud images. No sysctl file sets `kernel.panic`, and both kernels have `CONFIG_PANIC_TIMEOUT=0`. | Source: verified (sysctl directories and `boot/config-*`). The live value was not read, because nothing was booted.

Round 1 (07-baselines-tools.md, section 0) said: on 26.04 the Rust coreutils replace all commands "except `cp`, `mv`, `rm`". | Correct: `df` and `true` are GNU too. In the image 108 names in `/usr/bin` point to the Rust programs and five (`cp`, `df`, `mv`, `rm`, `true`) point to `gnucp`, `gnudf` and so on. | Source: verified (symlinks in `usr/bin` of the 26.04 image, `rust-coreutils` 0.10.0-1ubuntu2~26.04.1).

Round 1 (00-checklist.md, item 3.13) said: the crypto drop-in is "needed on OpenSSH 9.x only ... drop DH-GEX, SHA-1, umac-64. OpenSSH 10.x defaults are already good." | Correct: only the key exchange defaults got better in 10.2 (no finite-field DH). The default MAC list is the same on 9.6 and 10.2 and still holds `hmac-sha1`, `hmac-sha1-etm@openssh.com`, `umac-64@openssh.com` and `umac-64-etm@openssh.com`. The 10.2 key exchange list also still holds the three `ecdh-sha2-nistp*` entries. A clean `ssh-audit` result needs a drop-in on 26.04 too. | Source: lab-tested (`sshd -T` on the untouched config of both images). That `ssh-audit` flags these entries is own knowledge.

Unverified round 1 claims that are now confirmed:

Confirmed (04-system-basics.md, item 6): "cloud images may not [enable kdump] (not verified)". They do not. | Source: lab-tested, as above.

Confirmed (04-system-basics.md, item 3): "`/etc/sysctl.conf`: newer releases may not ship or read it (own knowledge, not verified)". True for Ubuntu 26.04. | Source: lab-tested.

Confirmed (04-system-basics.md, item 4): zswap is built in and off by default on both kernels (`CONFIG_ZSWAP=y`, `CONFIG_ZSWAP_DEFAULT_ON` not set). | Source: verified (`boot/config-6.8.0-155-generic`, `boot/config-7.0.0-48-generic`).

Confirmed (04-system-basics.md, release table): on 26.04 chrony with NTS replaces systemd-timesyncd, `/tmp` is a tmpfs, and `sudo` is sudo-rs with classic sudo as `sudo.ws`. | Source: verified in the 26.04 image.

Confirmed (01-access-ssh.md, item 14; checklist 3.9): sshd keeps the first value it reads. `00-hardening.conf` beats `50-cloud-init.conf`, and `50-` beats the image's `60-cloudimg-settings.conf`. | Source: lab-tested (`sshd -T`, both releases).

Confirmed (01-access-ssh.md, item 18): the OpenSSH 10.x key exchange list fails on 9.6 with `Unsupported KEX algorithm "mlkem768x25519-sha256"`. The 9.x list passes on both. | Source: lab-tested.

Confirmed (01-access-ssh.md, item 21): `ssh.socket` is enabled, and `sshd-socket-generator` turns `Port` and `ListenAddress` lines into a socket drop-in at `daemon-reload`. | Source: lab-tested (generator run in both images).

Confirmed (01-access-ssh.md, item 9): the command `visudo-rs` exists on 26.04; plain `visudo` points to the same program. File names in `/etc/sudoers.d/` with a dot or a trailing `~` are ignored by all three sudo programs. | Source: lab-tested.

Confirmed (01-access-ssh.md, item 25; checklist 3.19): `PerSourcePenalties` is on by default on 26.04. | Source: lab-tested (`sshd -T`).

Confirmed (00-checklist.md, item 3.3): Ubuntu's `/etc/sudoers` grants `%admin`. | Source: verified (both images).

Confirmed (03-patching-vulns.md, item 9): default timers are `apt-daily.timer` `*-*-* 6,18:00` plus up to 12 h, and `apt-daily-upgrade.timer` `*-*-* 6:00` plus up to 60 min. | Source: verified (unit files in all four images).

Confirmed (03-patching-vulns.md): default `Allowed-Origins` are the release pocket, `-security` and the two ESM pockets. A second `Allowed-Origins` block adds to the list; `#clear` replaces it. | Source: lab-tested (`apt-config dump` with apt 2.8.4 and 3.2.2).

Confirmed (02-firewall-bruteforce.md): `/etc/default/ufw` is the same on both releases; `ufw limit` means 6 new connections in 30 seconds; the `OpenSSH` application profile is fixed to port 22. | Source: lab-tested (`ufw --dry-run`, files).

Confirmed (02-firewall-bruteforce.md): Ubuntu's fail2ban package already turns the `sshd` jail on with the systemd backend and nftables in `defaults-debian.conf`. | Source: lab-tested (package installed in overlay copies).

Confirmed (02-firewall-bruteforce.md): standard cloud images install rsyslog and write `/var/log/auth.log`; minimal images do not. | Source: verified (manifests, rsyslog rules).

Confirmed (05-network-xray-runtime.md, item 5.03): BBR is a module (`CONFIG_TCP_CONG_BBR=m`), the default is cubic, and `tcp_bbr` and `sch_fq` are in the base module package of both images. | Source: verified.

Confirmed (07-baselines-tools.md): cloud-init writes `/etc/ssh/sshd_config.d/50-cloud-init.conf` and `/etc/sudoers.d/90-cloud-init-users`. | Source: verified (cloud-init 26.2 code and `cloud.cfg` inside the images). The netplan file `50-cloud-init.yaml` was not confirmed: `/etc/netplan` is empty before first boot.

Confirmed (01-access-ssh.md, item 4; 04-system-basics.md, item 10): the client config `/etc/ssh/ssh_config` has `HashKnownHosts yes` and `SendEnv LANG LC_*`, and `sshd_config` has `AcceptEnv LANG LC_*`. 26.04 adds `COLORTERM NO_COLOR` to both lines. | Source: verified (both images).

Confirmed (03-patching-vulns.md, item 8): the default of `Automatic-Reboot-Time` is `now`. | Source: verified (`usr/bin/unattended-upgrade` in both images).

Confirmed (03-patching-vulns.md, release list): 26.04 has no `apt-key`; 24.04 still has it. The 26.04 image has apt 3.2.2, which is newer than the 3.1 of the release notes. | Source: verified (`usr/bin/apt-key`, dpkg status).

Confirmed (04-system-basics.md, item 7): the chrony sources are in `/etc/chrony/sources.d/ubuntu-ntp-pools.sources`. | Source: verified (26.04 image).

Confirmed (04-system-basics.md, item 11): rsyslog is still installed on the 26.04 standard image (8.2512.0), next to the persistent journal. It is not on the minimal images. | Source: verified.

Confirmed (04-system-basics.md, item 19): `/etc/skel/.bashrc` defines `alias ll`. | Source: verified (both images).

Confirmed (06-monitoring-backup.md, items 4 and 10): `ssh.service` has `Restart=on-failure`, and SSH runs through `ssh.socket` by default on 24.04 and on 26.04. | Source: verified (unit files and `sockets.target.wants` in the images).

Confirmed (07-baselines-tools.md, section (b)): new passwords are hashed with yescrypt on both releases (`pam_unix.so obscure yescrypt` in `/etc/pam.d/common-password`), although `login.defs` on 24.04 still says `ENCRYPT_METHOD SHA512`. | Source: verified.

Confirmed (07-baselines-tools.md, section (a)): the Ubuntu Pro client is preinstalled. The package is `ubuntu-pro-client`; the old name `ubuntu-advantage-tools` is not installed. | Source: verified (dpkg status).

Confirmed (02-firewall-bruteforce.md, F20): `bantime.increment` is commented out in the packaged `jail.conf` of both fail2ban versions. | Source: lab-tested (package installed in overlay copies).

Confirmed (05-network-xray-runtime.md, item 5.09): the cloud image turns IPv6 privacy addresses off with `/etc/sysctl.d/99-cloudimg-ipv6.conf` (`use_tempaddr = 0`). | Source: verified (both images).

Confirmed (00-checklist.md, item 1.1): Ubuntu cloud images log in as `ubuntu`. `cloud.cfg` has `disable_root: true` and the default user `ubuntu`; the user is created on first boot. | Source: verified (`etc/cloud/cloud.cfg` in all four images).

Confirmed (00-checklist.md, item 9.17): `pro cves --fixable` exists in ubuntu-pro-client 38 on both releases. | Source: lab-tested (`pro cves --help` in both images).

Confirmed (00-checklist.md, item 2.10): fail2ban, msmtp and crowdsec are in `universe` on both releases. One nuance: on 24.04 the current crowdsec build comes from `noble-security/universe`, so a universe package can get a fix without Pro, but nothing promises it. | Source: lab-tested (`apt-cache policy` with package lists fetched on 2026-12-22; the fetch is a lab artefact).

Confirmed (00-checklist.md, item 5.13): an empty `/etc/cloud/cloud-init.disabled` turns cloud-init off on both releases. The generator is the same file on both and calls `ds-identify`, which checks that marker and the kernel option `cloud-init=disabled`. | Source: verified (`usr/lib/systemd/system-generators/cloud-init-generator`, `usr/lib/cloud-init/ds-identify` line 1285, both images).

Confirmed (00-checklist.md, item 4.13): no rpcbind, avahi, cups, exim4, postfix or nfs-common in any of the four images. | Source: verified (dpkg status).

## Checklist rows

Items of round 1 that are not listed here have no image default behind them (laptop, provider panel, Xray, or Jerry's own files). "Jerry generates" names what Jerry writes or runs for the item.

1.1 | First login as root | must | once | human | nothing | verified | On an untouched Ubuntu cloud image root cannot log in over SSH: `disable_root: true`, no root password, and the login user is `ubuntu`. A provider that hands out a root password has changed this.

1.4 | Read-only inventory | must | once | script | command: `command -v <tool>` for every tool Jerry needs, plus `cat /etc/cloud/build.info` | verified | Add "standard or minimal image" to the inventory. Minimal images lack ufw, nftables, needrestart, rsyslog, cron, logrotate, jq, less, ping and every editor.

1.5 | Kernel metapackage present, nothing on hold | must | once | script | command: `dpkg-query -W linux-image-virtual`, `apt-mark showhold` | verified | All four images: `linux-image-virtual` (generic flavour, 6.8.0-155 or 7.0.0-48), no holds. Standard images also have `linux-virtual` and `linux-headers-generic`.

1.6 | APT sources include the security archive | must | once | script | nothing (check only) | verified | Default file is `/etc/apt/sources.list.d/ubuntu.sources` (deb822): release, `-updates`, `-backports` from `http://archive.ubuntu.com/ubuntu/` and `-security` from `http://security.ubuntu.com/ubuntu/`. Plain http.

2.2 | Base tools | must | once | built-in | command: `apt-get install --no-install-recommends` for the tools that `command -v` did not find | verified | `unzip` is in none of the four images. `ca-certificates`, `curl`, `sudo` are in all four. `jq`, `less`, `htop`, `lsof`, `tmux`, `bind9-dnsutils` are only in the standard images.

2.3 | unattended-upgrades installed and enabled | must | ongoing | built-in | nothing (verify `20auto-upgrades`) | verified | True in all four images: package installed, both values "1", service and both apt timers enabled.

2.4 | Update origins in `52unattended-upgrades-local` | must | once | human | file: `52unattended-upgrades-local` | lab-tested | Default origins: release pocket, `-security`, ESM apps, ESM infra. `-updates` is commented out. A second block adds; `#clear` replaces.

2.6 | Automatic cleanup | rec | ongoing | built-in | file: apt drop-in sorted after `10periodic` | lab-tested | Standard images ship `10periodic` with `AutocleanInterval "0"`. A later file with "7" wins in `apt-config dump`.

2.7 | Automatic reboot | rec | ongoing | built-in | file: apt drop-in | verified | Off by default (no active `Automatic-Reboot` line). On minimal images only kernel updates write `/run/reboot-required`, because `update-notifier-common` is missing.

2.8 | Fixed times for the apt timers | rec | once | built-in | file: timer drop-ins with `OnCalendar=*-*-* 01,13:30` | lab-tested | Round 1's example value was wrong (see corrections). Test each value with `systemd-analyze calendar`.

2.9 | needrestart restarts services after library updates | must | ongoing | built-in | command: install `needrestart` when missing | lab-tested | Standard images: installed; the apt hook runs `needrestart -m u`, which restarts services by itself unless `$nrconf{restart}` is set. Minimal images: not installed.

2.10 | Ubuntu Pro | rec | once | built-in | nothing | verified | `ubuntu-pro-client` 38 is in all four images, not attached. The ESM origins are already in `Allowed-Origins`.

3.1 | cloud-init settings in `99-local.cfg` | must if cloud-init is there | once | built-in | file: `/etc/cloud/cloud.cfg.d/99-local.cfg` | verified | cloud-init 26.2 in all four. `cloud.cfg`: `disable_root: true`, `preserve_hostname: false`, no `ssh_pwauth` key, default user `ubuntu`. `cloud-init schema` cannot check a file with a `network:` key.

3.2 | Install `sudo` if missing | must | once | script | nothing on Ubuntu | verified | sudo is in all four Ubuntu images.

3.3 | Admin user | must | once | script | command: `useradd -m -s /bin/bash -U -G sudo <name>` after `getent group <name>` is empty | lab-tested | `useradd admin` fails with exit 9: the group `admin` exists. `HOME_MODE 0750` is the default. No account with UID 1000 or above exists in the image.

3.4 | Sudo rule `/etc/sudoers.d/90-<name>` | must | once | script | file: `/etc/sudoers.d/90-<name>`, mode 0440 | lab-tested | Passes `visudo -cf` with sudo 1.9.15p5, sudo.ws 1.9.17p2 and visudo-rs 0.2.13. On 26.04 `visudo` is visudo-rs. Never use `Defaults !authenticate`.

3.7 | Fresh-session test with `sudo -n true` | must | once | human | command: test the exit code | lab-tested | The refusal text differs: `sudo: a password is required` (classic) and `sudo: interactive authentication is required` (sudo-rs).

3.9 | `00-hardening.conf` | must | once | built-in | file: `/etc/ssh/sshd_config.d/00-hardening.conf` | lab-tested | `sshd -t` passes on 9.6p1 and 10.2p1. Stock active lines: `Include` first, `KbdInteractiveAuthentication no`, `UsePAM yes`, `X11Forwarding yes`, `PrintMotd no`, `AcceptEnv`, `Subsystem sftp`. A `Match` block in a drop-in ends with that file.

3.10 | Neutralise `50-cloud-init.conf` | must | once | script | nothing if `00-` exists; check with `sshd -T` | lab-tested | The image ships only `60-cloudimg-settings.conf` (`PasswordAuthentication no`). `50-cloud-init.conf` appears when the provider sets a password, and then wins over `60-`. `00-` wins over both.

3.11 | `sshd -t`, `sshd -T`, reload | must | ongoing | script | command | lab-tested | `sshd -T` prints `permitrootlogin without-password` on 9.6 and `prohibit-password` on 10.2 for the same default. Compare by meaning. Reload under socket activation needs a live check (topic 22).

3.13 | Crypto drop-in `01-crypto.conf` | rec | once | built-in | file chosen by the server's `sshd -V` | lab-tested | The 9.x list passes on both releases. The 10.x list fails on 9.6. The 10.2 defaults already have no finite-field Diffie-Hellman. The MAC defaults are the same on both and still hold `hmac-sha1` and `umac-64`, so the drop-in is useful on 10.x too.

3.14 | Host keys | rec | once | script | nothing, or `HostKey` lines | verified | No host keys in the image. cloud-init makes rsa, ecdsa and ed25519 keys on first boot. 26.04 also has `sshd-keygen.service`.

3.16 | Move SSH off port 22 | opt | once | script | value: `Port <port>` in a drop-in, then `systemctl daemon-reload` and `systemctl restart ssh.socket` | lab-tested | `ssh.socket` is enabled on all four images. The generator writes the socket drop-in itself. No hand-made `ssh.socket.d` file is needed.

3.17 | Lock root's password, remove root's keys | rec | once | script | command: check `passwd -S root` first | verified | In the image root's password field is already `*` and root has no `authorized_keys`. A provider that sets a root password changes this on first boot.

3.18 | Remove the image's default user | rec | once | script | command | verified | `ubuntu` is not in the image. cloud-init creates it on first boot with `NOPASSWD:ALL` in `/etc/sudoers.d/90-cloud-init-users`, a locked password and the groups `adm,cdrom,dip,lxd,sudo`.

3.19 | PerSourcePenalties | rec | ongoing | script | nothing, or an exempt list for Jerry's address | lab-tested | 26.04 default: `crash:90 authfail:5 noauth:1 grace-exceeded:10 refuseconnection:10 max:600 min:15`. OpenSSH 9.6 on 24.04 does not have the keyword.

4.1 | Pre-flight: existing rules and firewall managers | must | once | script | command | verified | Standard images: `nftables.service` is not enabled, `/etc/nftables.conf` is an empty skeleton that starts with `flush ruleset`, `iptables` is `iptables-nft`, and `ufw.service` is enabled but its start script exits at once while `ENABLED=no`.

4.3 | Install ufw | must | once | built-in | command: `apt-get install ufw` when `command -v ufw` fails | verified | Standard images: installed and inactive. Minimal images: ufw, iptables and nftables are all missing.

4.4 | Defaults: deny incoming, allow outgoing, deny routed | must | once | built-in | nothing (verify) | verified | `/etc/default/ufw` already has input DROP, output ACCEPT, forward DROP.

4.5 | `IPV6=yes` | must | once | built-in | nothing (verify) | verified | Already `IPV6=yes`.

4.6 | Allow SSH by port number before enabling | must | once | built-in | command: `ufw allow <port>/tcp` | lab-tested | `ufw insert 1 ...` fails with `ERROR: Invalid position '1'` while the rule list is empty. Add the first rule with `allow`.

4.9 | `ufw limit` on SSH | opt | once | built-in | command | lab-tested | The rule is 6 new connections in 30 seconds.

4.10 | `ufw logging low` | rec | once | built-in | nothing (verify) | verified | Already `LOGLEVEL=low`. Only standard images have rsyslog and so `/var/log/ufw.log`.

4.13 | Listening audit; LLMNR off | must | ongoing | script | value: allowlist | verified | In the image only `ssh.socket` listens on the network (`0.0.0.0:22`, `[::]:22`). `LLMNR=no` and `MulticastDNS=no` are already the built-in defaults. No rpcbind, avahi or cups. Real listeners need a boot (topics 22, 23).

4.15 | fail2ban `sshd` jail | rec | once | built-in | file: `/etc/fail2ban/jail.d/90-<name>.local` | lab-tested | fail2ban is in no image. The Ubuntu package (1.0.2-3ubuntu0.1 or 1.1.0-9) already enables the jail with the systemd backend. Round 1's file passes `fail2ban-client -t`.

4.16 | fail2ban action `nftables[type=multiport]` | rec | once | built-in | value in the jail file | lab-tested | `fail2ban-client -d` shows port 22 and type multiport. An inline `;` comment after the port is stripped.

4.19 | Recidive jail | opt | once | built-in | file | lab-tested | `fail2ban-client -t` passes with the right and with the wrong backend. It cannot prove the jail works.

5.1 | Swap file | must on 1 GB, rec on 2 GB | once | built-in | file and fstab line | verified | No swap in any image: no swap line in `/etc/fstab`, no swap file.

5.3 | zswap or zram | opt | once | built-in | file | verified | zswap is built in and off. The `zram` module is missing on the 24.04 cloud image (it needs `linux-modules-extra-<kernel version>`); it is present on 26.04.

5.4 | Out-of-memory handling | rec | once | built-in | nothing | verified | `systemd-oomd` and earlyoom are in none of the four images.

5.5 | kdump and crashkernel check | opt | once | script | command: `grep -c crashkernel= /proc/cmdline` | lab-tested | Not installed and no reservation on any cloud image. Keep as a check only.

5.6 | Time sync active | must | ongoing | built-in | nothing | verified | 24.04: systemd-timesyncd with `ntp.ubuntu.com`. 26.04: chrony 4.8 with NTS and no timesyncd. A check must work with both.

5.7 | Time zone UTC | rec | once | built-in | nothing (verify) | verified | Already `Etc/UTC`.

5.8 | Hostname and `/etc/hosts` | rec | once | built-in | value: hostname, `127.0.1.1` line | verified | Image hostname is `ubuntu`. `/etc/hosts` has no `127.0.1.1` line. cloud-init sets the hostname at first boot.

5.9 | Locale `C.UTF-8` | rec | once | built-in | nothing (verify) | verified | Already `LANG=C.UTF-8`. Minimal images have no `locales` package.

5.10 | journald size cap | must | once | built-in | file: `/etc/systemd/journald.conf.d/90-local.conf` with `SystemMaxUse=300M` | verified | Already persistent in all four images. On minimal images the journal is the only log: there is no rsyslog.

5.11 | Disk housekeeping | rec | ongoing | built-in | nothing | verified | 26.04: `/tmp` is a tmpfs (`size=50%`), cleaned after 10 days; `/var/tmp` after 30. 24.04: `/tmp` on disk, cleaned after 30 days, no rule for `/var/tmp`. `fstrim.timer` is on.

5.12 | snapd: keep or remove | opt | once | human | nothing | verified | snapd 2.78 is in all four images. No snap is preinstalled.

5.13 | Disable cloud-init after setup | rec | once | built-in | file: empty `/etc/cloud/cloud-init.disabled` | verified | Works on both releases through `ds-identify`. The cloud-init unit names differ between the releases, so do not disable units by name.

5.14 | MOTD noise off | opt | once | built-in | value: `ENABLED=0` in `/etc/default/motd-news` | verified | `motd-news.timer` is on in all four. The config file with `ENABLED=1` exists only on standard images.

6.1 | BBR and fq | rec | once | built-in | files: `/etc/modules-load.d/bbr.conf`, `/etc/sysctl.d/99-zz-proxy-network.conf` | lab-tested | Both modules are in the base module package. Defaults are cubic and `fq_codel`. Do not write a comment after a value on the same line: it goes to the kernel as part of the value.

6.5 | Security sysctls | rec | once | built-in | file | verified | Already set by image files: `kptr_restrict=1`, `ptrace_scope=1`, `fs.protected_*`, `mmap_min_addr=65536`, `sysrq=176`, `rp_filter=2`. On 26.04 these files are in `/usr/lib/sysctl.d/`, not `/etc/sysctl.d/`. No image file sets redirects, SYN cookies, martian logging or `ip_forward`: those are kernel defaults and need a booted system to read.

6.6 | `rp_filter` | rec | once | human | nothing or value | verified | Default is already 2 (loose) for `all` and `default`.

6.7 | `log_martians`, `accept_ra=0`, `tcp_timestamps=0` | opt | once | human | value: the same value in the sysctl file and in `/etc/ufw/sysctl.conf` | verified | ufw's start script runs `sysctl -p /etc/ufw/sysctl.conf`, and that file says `log_martians=0`. Read in the script; not run live.

7.1 | AppArmor enabled | must | ongoing | built-in | nothing | verified | On in both kernels. Profile files: 102 on 24.04 (11 enforce) and 154 on 26.04 (79 enforce). Unprivileged user namespaces are restricted on both.

7.2 | Core dumps off | rec | once | script | file | verified | 24.04: no limit. 26.04: soft `core 0` in `/etc/security/limits.d/10-coredump-debian.conf`, `DefaultLimitCORE=0:infinity`, `kernel.core_pattern=core`. `systemd-coredump` is in no image.

7.3 | Apport off | rec | once | script | value: `enabled=0` in `/etc/default/apport` | verified | apport is installed with `enabled=1` in all four images, minimal included.

7.4 | Purge unneeded packages | rec | once | script | value: list | verified | Standard images carry `modemmanager`, `multipath-tools`, `open-iscsi`, `udisks2`, `fwupd`, `packagekit`, `open-vm-tools`, `mdadm`, `lvm2`. Minimal images have none of them. No mail server in any image.

7.5 | Blacklist rare network protocols | rec | once | script | file: `/etc/modprobe.d/<name>.conf` | lab-tested | Ubuntu already turns off auto-load for RDS and seven older families. Not covered: dccp, sctp, tipc, atm, can. The 26.04 kernel has no DCCP. The 24.04 cloud image has no `rds` module.

7.6 | Blacklist rare filesystems | opt | once | script | file | verified | On the 24.04 cloud image `cramfs`, `freevxfs`, `jffs2`, `hfs` and `hfsplus` are not installed at all. They exist on 26.04.

7.7 | `/tmp` as tmpfs | rec | once | script | nothing on 26.04 | verified | Default on 26.04 with `nosuid,nodev,size=50%`. On 24.04 `/tmp` is on the root disk.

7.9 | Account checks | rec | ongoing | script | command | verified | Only `root` has UID 0. Only `root` and `sync` have a login shell. 32 accounts on 24.04, 31 on 26.04.

7.11 | umask, `ctrl-alt-del` | opt | once | script | value | verified | `UMASK 022` in `login.defs` on 24.04; no `UMASK` line on 26.04. Ctrl-Alt-Del is wired to `reboot.target` on both.

8.3 | Install Xray with the installer script | must | once | script | command | verified | `curl` is in all four images; `unzip` is in none. Install it first.

8.6 | Sandboxing drop-in | rec | once | built-in | file | lab-tested | `systemd-analyze verify` returns 0 on systemd 255 and 259. `systemd-analyze security --offline` drops from 6.7 to 1.7 with round 1's drop-ins (staged unit, lab artefact).

9.5 | systemd timers instead of cron | must | once | built-in | files: timer units | verified | cron and logrotate are missing on minimal images, so timers are the only scheduler there.

9.11 | Pending reboot | rec | ongoing | script | command | verified | `/run/reboot-required` for library updates exists only with `update-notifier-common` (standard images). `needrestart -b` exists only where needrestart is installed.

9.12 | Updates really run: stamp files | must | ongoing | script | command: read the age of `/var/lib/apt/periodic/update-stamp` | verified | `update-success-stamp` exists only with `update-notifier-common`, so never on minimal images. `update-stamp` is written by apt's own daily script in all four.

9.14 | SSH login alerts from the journal | rec | ongoing | script | command | lab-tested | fail2ban 1.1.0's filter matched samples tagged `sshd` and `sshd-session` but not `sshd-auth`. The real tags of OpenSSH 10.2 need a live test.

9.16 | fail2ban health | rec | ongoing | script | command: `fail2ban-client status sshd` plus a `fail2ban-regex` run | lab-tested | `fail2ban-client -t` is a syntax check only.

9.17 | Vulnerability summary with `pro cves --fixable` | rec | ongoing | script | command | lab-tested | The subcommand exists in ubuntu-pro-client 38 on both releases. Its output on a real system was not tested.

9.24 | `kernel.panic=10`, hardware watchdog | opt | once | built-in | file | verified | Ubuntu blacklists every watchdog driver, so a driver needs an explicit `modprobe`. The `i6300esb` module is not on the 24.04 cloud image.

12.9 | Re-check SSH and sudo after a release upgrade | rec | ongoing | human | nothing | lab-tested | The 9.x crypto file and the `NOPASSWD:` rule both keep working on 26.04.

NEW | Detect the image type and install what is missing | must | once | script | command: `command -v` for each needed tool, then one `apt-get install` | verified | Package counts: 664 against 284 on 24.04, 674 against 311 on 26.04.

NEW | Test every `OnCalendar=` value before installing a timer | must | once | script | command: `systemd-analyze calendar '<value>'` | lab-tested | `systemd-analyze verify` accepts a wrong but valid value.

NEW | Refuse an admin user name that already exists as a group | must | once | script | command: `getent group <name>` | lab-tested | `admin` exists as a group in both releases.

NEW | Never write `/etc/sysctl.conf`; check applied values after a reboot | must | once | script | command: `sysctl -n <key>` after boot | lab-tested | 26.04 has no such file and does not read one at boot.

NEW | No comment after a value in a sysctl file | rec | once | script | file format rule | lab-tested | The comment text is sent to the kernel with the value. Numbers still applied in the test; text values would break.

NEW | Check that a kernel module exists before a feature depends on it | rec | once | script | command: `modinfo <module>` | lab-tested | The 24.04 cloud image has no `linux-modules-extra`: no `zram`, no `i6300esb`.

NEW | Decide on sysstat data collection on 26.04 | opt | once | human | value: `ENABLED` in `/etc/default/sysstat` | verified | `ENABLED="false"` on 24.04 and `"true"` on 26.04, standard images only.

NEW | Check for the vsock SSH listener on 26.04 | rec | once | script | command: `systemctl list-sockets` | verified | `systemd-ssh-generator` can add an sshd listener on AF_VSOCK port 22 and a local unix socket. `ss -tulpn` does not show it. Needs a live check (topic 23).

NEW | Minimal images: read logs from the journal only | rec | once | script | value: journal backend for every log reader | verified | No rsyslog, so no `/var/log/auth.log`. No logrotate, so a file log would grow without limit.

NEW | Write Jerry's remote commands with POSIX options only | rec | ongoing | script | nothing | verified | On 26.04 108 command names in `/usr/bin` are the Rust coreutils 0.10.0; `cp`, `mv`, `rm`, `df` and `true` are still GNU 9.7.

NEW | Keep `/etc/ufw/sysctl.conf` in line with Jerry's sysctl file | rec | once | script | file: edit the matching lines in `/etc/ufw/sysctl.conf` | verified | Once ufw is enabled it sets `accept_redirects=0` (IPv4 and IPv6), `icmp_echo_ignore_broadcasts=1`, `icmp_ignore_bogus_error_responses=1`, `icmp_echo_ignore_all=0` and `log_martians=0` at every start and reload (`IPT_SYSCTL` in `/etc/default/ufw`). Round 1 does not mention this file.

NEW | Record the image serial in the inventory | opt | once | script | command: `cat /etc/cloud/build.info` | verified | It tells you how old the image is before the first upgrade.


## Differences table (main output)

Evidence words: **verified** means read in the image files; **lab-tested** means a real program was run in a chroot of the image. Details and paths are in the sections further down.

### A. Ubuntu 24.04 against Ubuntu 26.04 (standard cloud images)

The minimal images follow their release in every row, unless table B says otherwise.

| Topic | Ubuntu 24.04 (serial 20261215) | Ubuntu 26.04 (serial 20261212) | What it means for Jerry | Evidence |
| --- | --- | --- | --- | --- |
| Point release, kernel | 24.04.5, `6.8.0-155-generic` | 26.04.1, `7.0.0-48-generic` | Kernel flavour is `generic` on both (`linux-image-virtual`). | verified |
| systemd | 255.4 | 259.9 | Unit options must be valid on 255. Round 1's units pass on both. | lab-tested |
| OpenSSH | 9.6p1 | 10.2p1 | One crypto drop-in per major version. | lab-tested |
| Default key exchange | No ML-KEM. Has finite-field DH (group14, group16, group18, group-exchange). | Starts with `mlkem768x25519-sha256`. No finite-field DH. | The 10.x list fails `sshd -t` on 9.6. The 9.x list passes on both. | lab-tested |
| `PermitRootLogin` in `sshd -T` | `without-password` | `prohibit-password` | Same meaning. A drift check must treat them as equal. | lab-tested |
| `PerSourcePenalties` | keyword does not exist | on: `crash:90 authfail:5 noauth:1 grace-exceeded:10 refuseconnection:10 max:600 min:15` | Jerry's own failed logins can get its address blocked on 26.04. | lab-tested |
| `IPQoS` default | `lowdelay throughput` | `ef cs0` | None. | lab-tested |
| `AcceptEnv` in `sshd_config` | `LANG LC_*` | `LANG LC_* COLORTERM NO_COLOR` | None. | verified |
| Extra SSH units | none | `sshd-keygen.service`, `sshd@.service`, `systemd-ssh-generator` (AF_VSOCK port 22 and a unix socket) | The listening audit must know the vsock listener. | verified |
| `sshd.service` name | Only an alias of `ssh.service`. The link appears when `ssh.service` is enabled, which it is not in the image. | A link in `/usr/lib/systemd/system`. | Use the unit name `ssh` everywhere. | verified |
| sudo | sudo 1.9.15p5 | sudo-rs 0.2.13 is `sudo` (through alternatives). Classic sudo 1.9.17p2 is `sudo.ws`. | Write plain `NOPASSWD:` rules only. | lab-tested |
| visudo | classic | `visudo` is visudo-rs. Classic is `visudo.ws`. | `Defaults !authenticate` passes the check on 24.04 and fails it on 26.04. | lab-tested |
| `sudo -n` refusal text | `sudo: a password is required` | `sudo: interactive authentication is required` | Test the exit code, never the text. | lab-tested |
| `su` | util-linux | util-linux (`su-rs` is installed but is not the default) | None. | verified |
| `/etc/login.defs` | `UMASK 022`, `ENCRYPT_METHOD SHA512` | no `UMASK` line, `ENCRYPT_METHOD YESCRYPT` | None for Jerry. PAM hashes new passwords with yescrypt on both (`common-password`). | verified |
| `pam_lastlog` in `/etc/pam.d/login` | present | absent | No "last login" line on the 26.04 console. | verified |
| Time sync | systemd-timesyncd | chrony 4.8 with NTS; no timesyncd | A time check must work with both daemons. | verified |
| sysctl files | `/etc/sysctl.conf` (no active line), `/etc/sysctl.d/10-*.conf`, link `99-sysctl.conf` | No `/etc/sysctl.conf`. Defaults are in `/usr/lib/sysctl.d/`. | Write only `/etc/sysctl.d/*.conf`. | lab-tested |
| Extra sysctl defaults | none | `kernel.apparmor_restrict_unprivileged_unconfined=1`, `kernel.core_pattern=core` | None. | verified |
| Kernel LSM list | `landlock,lockdown,yama,integrity,apparmor` | the same plus `bpf` | None. | verified |
| DCCP | module (`CONFIG_IP_DCCP=m`) | not in the kernel | A blacklist line for `dccp` does nothing on 26.04. | verified |
| Extra kernel modules | `linux-modules-extra` is not installed. Missing: `zram`, `i6300esb`, `rds`, `cramfs`, `freevxfs`, `jffs2`, `hfs`, `hfsplus`. | all present | Run `modinfo <module>` before a feature depends on one. | lab-tested |
| zswap | built in, off, zpool default `zbud` | built in, off, zpool option gone | None. | verified |
| `/tmp` | on the root disk; files removed after 30 days | tmpfs with `size=50%,nosuid,nodev`; files removed after 10 days | Large temporary files use RAM on 26.04. | verified |
| `/var/tmp` cleanup | no rule | after 30 days | None. | verified |
| journald default | `Storage=auto`, which is persistent because `/var/log/journal` exists | `Storage=persistent` | Only the size cap is left to set. | verified |
| Core dumps | no limit | soft limit 0 (`limits.d`), `DefaultLimitCORE=0:infinity` | Less to do on 26.04. | verified |
| initramfs tool | initramfs-tools | dracut | None for Jerry. | verified |
| coreutils | GNU 9.4 | Rust uutils 0.10.0 for 108 command names; `cp`, `mv`, `rm`, `df`, `true` are GNU 9.7 | Use POSIX options in remote commands. | verified |
| apt | 2.8.4 | 3.2.2 | Round 1's apt drop-ins parse on both. | lab-tested |
| `apt-key` | present | removed | Use `signed-by` keyring files only. | verified |
| SSH client config | `SendEnv LANG LC_*`, `HashKnownHosts yes` | the same plus `COLORTERM NO_COLOR`, and a new `/etc/ssh/ssh_config.d/20-systemd-ssh-proxy.conf` | None on the server side. | verified |
| `kernel.panic` | not set by any file (0) | not set by any file (0) | Same on both. | verified |
| unattended-upgrades | 2.9.1 | 2.12, with a commented `Postpone-For-Days` | Same active defaults. | verified |
| needrestart (standard images) | 3.6 | 3.11 | Same automatic restart mode. | verified |
| sysstat (standard images) | `ENABLED="false"` | `ENABLED="true"` | 26.04 collects activity data by default. | verified |
| cloud-init units | `cloud-init-local`, `cloud-init`, `cloud-config`, `cloud-final` | `cloud-init-local`, `cloud-init-main`, `cloud-init-network`, `cloud-config`, `cloud-final` | Checks must not hard-code `cloud-init.service`. | verified |
| netplan | 1.1.2 | 1.2, plus `netplan-configure.service` | None. | verified |
| systemd-networkd | no drop-in | drop-in with `UseDomains=true` | None. | verified |
| AppArmor | 4.0.1; 102 profile files, 11 in enforce mode | 5.0.2; 154 profile files, 79 in enforce mode | More programs are confined on 26.04. | verified |
| Only in this release | `pollinate`, `byobu`, `systemd-timesyncd` | `chrony`, `sudo-rs`, `rust-coreutils`, `dracut`, `xfs_scrub_all.timer` | None. | verified |
| Python | 3.12.3 | 3.14 | Matters only if a script on the server needs Python. | verified |
| curl and OpenSSL | 8.5.0 and 3.0.13 | 8.18.0 and 3.5.5 | None. | verified |
| nftables, iptables, ufw (standard images) | 1.0.9, 1.8.10, 0.36.2-6 | 1.1.6, 1.8.11, 0.36.2-9build1 | Same ufw defaults. Round 1's nftables file passes `nft -c` on both. | lab-tested |
| fail2ban in the archive (not in the image) | 1.0.2-3ubuntu0.1 | 1.1.0-9 | The 1.0.2 filter knows only the tag `sshd`; 1.1.0 also knows `sshd-session`. | lab-tested |
| grub | 2.12 | 2.14 | Same settings: `GRUB_TIMEOUT=0`, consoles `tty1` and `ttyS0`. | verified |
| Accounts in `/etc/passwd` | 32, with `systemd-timesync` and `pollinate` | 31, with `_chrony` | None. | verified |
| GID of the group `admin` | 110 | 107 | The group exists on both. | verified |

### B. Standard image against minimal image (both releases)

| Topic | Standard image | Minimal image | What it means for Jerry | Evidence |
| --- | --- | --- | --- | --- |
| Number of packages | 664 on 24.04, 674 on 26.04 | 284 on 24.04, 311 on 26.04 | Never assume a tool from the release name. | verified |
| Firewall tools | `ufw` (inactive), `iptables`, `nftables` | None of the three. `/etc/ufw/applications.d/openssh-server` still exists, because openssh-server ships it. | Install ufw first. The profile file is no sign that ufw is there. | verified |
| needrestart | installed | not installed | Install it, or nothing restarts services after a library update. | verified |
| `update-notifier-common` | installed | not installed | On minimal only kernel updates write `/run/reboot-required`. | verified |
| Files in `/etc/apt/apt.conf.d/` | `01-vendor-ubuntu`, `01autoremove`, `10periodic`, `15update-stamp`, `20apt-esm-hook.conf`, `20archive`, `20auto-upgrades`, `20packagekit`, `20snapd.conf`, `50appstream`, `50command-not-found`, `50unattended-upgrades`, `70debconf`, `99needrestart`, `99update-notifier` | `01-vendor-ubuntu`, `01autoremove`, `20apt-esm-hook.conf`, `20auto-upgrades`, `20snapd.conf`, `50unattended-upgrades`, `70debconf` | No `update-success-stamp` on minimal. Do not use it as the sign that updates ran. | verified |
| rsyslog | installed; writes `auth.log`, `syslog`, `kern.log`, `ufw.log` | not installed | On minimal the journal is the only log. | verified |
| cron and logrotate | installed | not installed | Use systemd timers. A file log is never rotated on minimal. | verified |
| Text editors | `vim`, `nano`, `ed` | none | The admin cannot edit a file by hand on minimal until one is installed. | verified |
| Common tools | `jq`, `less`, `htop`, `lsof`, `tmux`, `git`, `rsync`, `strace`, `tcpdump`, `bind9-dnsutils`, `iputils-ping`, `man-db`, `bash-completion`, `locales`, `gnupg`, `file`, `bc` | none of them (26.04 minimal keeps `screen` and `netcat-openbsd`) | Even `ping` is missing on minimal. | verified |
| Hardware and storage services | `modemmanager`, `multipath-tools`, `open-iscsi`, `udisks2`, `fwupd`, `packagekit`, `open-vm-tools`, `mdadm`, `lvm2`, `polkitd`, `btrfs-progs`, `xfsprogs`, `cryptsetup` | none of them | The purge list of checklist 7.4 is empty on minimal. | verified |
| Kernel packages | `linux-image-virtual`, `linux-virtual`, `linux-headers-generic` | `linux-image-virtual` only | Same kernel. | verified |
| CPU microcode | not installed | `amd64-microcode`, `intel-microcode` | None. | verified |
| MOTD parts | `landscape-common`, `motd-news-config`, `update-notifier-common` | none of them; no `/etc/default/motd-news` | Less login noise on minimal. | verified |
| Timers | The minimal set plus `fwupd-refresh`, `logrotate`, `man-db`, `update-notifier-download`, `update-notifier-motd`, `mdcheck_*`, `sysstat-*` | `apt-daily`, `apt-daily-upgrade`, `dpkg-db-backup`, `e2scrub_all`, `fstrim`, `motd-news`, `snapd.snap-repair`, `ua-timer`, `apport-autoreport` | Both have the two apt timers. | verified |
| Accounts in `/etc/passwd` | 32 and 31 | 25 and 24 | None. | verified |
| Only in minimal | none | `ubuntu-cloud-minimal`, `unminimize` | None. | verified |

### C. The same in all four images

- `openssh-server` with `ssh.socket` enabled; `PasswordAuthentication no` from `60-cloudimg-settings.conf`.
- `sudo`, `curl`, `wget`, `ca-certificates`, `python3`, `cloud-init` 26.2, `netplan.io`, `systemd-resolved`, `apparmor`, `snapd` 2.78 (no snap preinstalled), `apport` (enabled), `ubuntu-pro-client` 38 (not attached).
- `unattended-upgrades` installed and enabled, with the same active origins.
- In both standard images: `nftables.service` not enabled, `iptables` is `iptables-nft`, and ufw carries its own `/etc/ufw/sysctl.conf` (same content on both releases).
- `/var/log/journal` exists, so the journal is persistent.
- Root's password field is `*`. No account has UID 1000 or above.
- Not installed: `unzip`, `zip`, `fail2ban`, `kdump-tools`, `kexec-tools`, `systemd-oomd`, `systemd-coredump`, `apparmor-utils`, `auditd`, `aide`, `irqbalance`, `qemu-guest-agent`, `net-tools`, `socat`, `msmtp`, any mail server, `debsums`, `vnstat`, `earlyoom`, `zram-tools`, `linux-firmware`, `ifupdown`, `resolvconf`, `ntp`.

All rows in part C are **verified** (manifests and dpkg status of the four images).


## Method and images

- All facts below are **lab-tested** or **verified** by reading the real image contents on 2026-12-22, unless a line says otherwise.
- Ubuntu 24.04: `noble-server-cloudimg-amd64.img`, serial **20261215** (`/etc/cloud/build.info`), Ubuntu 24.04.5 LTS, kernel 6.8.0-155-generic.
- Ubuntu 26.04: `resolute-server-cloudimg-amd64.img`, serial **20261212**, Ubuntu 26.04.1 LTS, kernel 7.0.0-48-generic.
- Minimal images: `ubuntu-24.04-minimal-cloudimg-amd64` release 20261211 and `ubuntu-26.04-minimal-cloudimg-amd64` release 20261215 (root tarballs and manifests from `cloud-images.ubuntu.com/minimal/releases/{noble,resolute}/release/`).
- How the standard images were read: `qemu-img convert` to raw, then the root partition and the `/boot` partition were loop-mounted read-only. "Path in image" below means a path in that mount. This is the real disk image, so it includes the kernel, grub and `/boot`, which the `-root.tar.xz` tarballs do not.
- How programs were run: in a chroot of an overlay (overlayfs, lower layer = the read-only image mount), with `/proc`, `/sys`, `/dev` and a tmpfs `/run` mounted. No virtual machine was booted (topics 22 and 23 do that). So "enabled" here means "enabled in the image". First-boot changes by cloud-init are named where they are known from the image's own files.
- Architecture: amd64 only.
- Status: finished on 2026-12-22 at about 11:27 UTC. All loop mounts and overlays of this topic were unmounted at the end. The shared read-only trees and the base images were never written to.

### Lab artefacts (not part of the default state)

The validation tests needed changes in the overlay copies. None of them is a default of the image. Every "default state" fact was read from the read-only mount.

- Host keys were made with `ssh-keygen -A`, because the image has none and `sshd -t` needs them.
- A test user `keeper` and a system user `xray` were added. A line `127.0.1.1 vm` was added to `/etc/hosts`.
- To install fail2ban, the apt sources of the copy were switched to https, the lab proxy and the lab CA file were given to apt on the command line, and a `policy-rc.d` file stopped services from starting. `apt-get update` then fetched fresh package lists. So the fail2ban versions are those of the archive on 2026-12-22, not of the image.
- ufw test rules were added in the copy. Round 1's systemd units and drop-ins were copied in with dummy programs under `/usr/local`.
- Kernel settings of the lab host were not changed. Tests that could write a sysctl ran in a private network namespace.

### What was not done

- Nothing was booted. Run-time facts are missing: real listeners (`ss`), loaded modules, live sysctl values, what cloud-init writes on first boot, whether `systemctl reload ssh` works while only `ssh.socket` is active.
- The minimal images were read from their root tarballs and manifests only. Their `/boot`, grub settings and kernel config were not read. In those unpacked trees absolute symlinks are stored as small files, which was taken into account for the unit lists.
- The build changelogs on `cloud-images.ubuntu.com` were not fetched. No web search or web fetch was used for this topic.
- A broken main `/etc/sudoers` file was not tested, only a broken file in `/etc/sudoers.d/`.
- The log tags that OpenSSH 10.2 really writes were not captured, so the fail2ban filter test used hand-made sample lines.
- arm64 images and Debian were not looked at (Debian is topic 19).
- Round 1 blocks that need a live system (`ufw enable`, service restarts, the rollback timer) were only checked for syntax or run as a dry run.


## Package inventory

### Takeaway
The standard cloud images carry 664 (24.04) and 674 (26.04) packages; the minimal images carry 284 and 311. The checklist's assumptions hold for the standard images with a few exceptions (`unzip`, `kdump-tools`, `systemd-oomd`, `irqbalance`, `qemu-guest-agent` are not there). On the minimal images most of what Part A relies on is missing: no `ufw`, `iptables`, `nftables`, `needrestart`, `rsyslog`, `cron`, `logrotate`, `update-notifier-common`, `polkitd`, `jq`, `less`, `ping`.

### Cited Findings
Source for every row: the `.manifest` file of each disk image (`/home/user/lab/images/*.manifest`, `cloud-images.ubuntu.com/minimal/releases/{noble,resolute}/release/*.manifest`). For the two standard images the manifest was compared with `var/lib/dpkg/status` of the mounted disk image: identical package sets (664 and 674). Label: **verified**.

| package | 24.04 standard | 24.04 minimal | 26.04 standard | 26.04 minimal |
| --- | --- | --- | --- | --- |
| `openssh-server` | 1:9.6p1-3ubuntu13.20 | 1:9.6p1-3ubuntu13.20 | 1:10.2p1-2ubuntu3.8 | 1:10.2p1-2ubuntu3.8 |
| `openssh-client` | 1:9.6p1-3ubuntu13.20 | 1:9.6p1-3ubuntu13.20 | 1:10.2p1-2ubuntu3.8 | 1:10.2p1-2ubuntu3.8 |
| `openssh-sftp-server` | 1:9.6p1-3ubuntu13.20 | 1:9.6p1-3ubuntu13.20 | 1:10.2p1-2ubuntu3.8 | 1:10.2p1-2ubuntu3.8 |
| `ssh-import-id` | 5.11-0ubuntu2.24.04.1 | 5.11-0ubuntu2.24.04.1 | 5.11-0ubuntu4 | 5.11-0ubuntu4 |
| `sudo` | 1.9.15p5-3ubuntu5.24.04.5 | 1.9.15p5-3ubuntu5.24.04.4 | 1.9.17p2-1ubuntu3.2 | 1.9.17p2-1ubuntu3.3 |
| `sudo-rs` | - | - | 0.2.13-0ubuntu1.3 | 0.2.13-0ubuntu1.3 |
| `cloud-init` | 26.2-0ubuntu1~24.04.3 | 26.2-0ubuntu1~24.04.3 | 26.2-0ubuntu1~26.04.3 | 26.2-0ubuntu1~26.04.3 |
| `cloud-init-base` | - | - | 26.2-0ubuntu1~26.04.3 | 26.2-0ubuntu1~26.04.3 |
| `cloud-initramfs-copymods` | 0.49~24.04.1 | - | 0.58ubuntu | - |
| `cloud-initramfs-dyn-netconf` | 0.49~24.04.1 | - | 0.58ubuntu | - |
| `cloud-guest-utils` | 0.33-1 | 0.33-1 | 0.33-1build1 | 0.33-1build1 |
| `systemd` | 255.4-1ubuntu8.19 | 255.4-1ubuntu8.19 | 259.9-0ubuntu0.1 | 259.9-0ubuntu0.1 |
| `systemd-sysv` | 255.4-1ubuntu8.19 | 255.4-1ubuntu8.19 | 259.9-0ubuntu0.1 | 259.9-0ubuntu0.1 |
| `systemd-resolved` | 255.4-1ubuntu8.19 | 255.4-1ubuntu8.19 | 259.9-0ubuntu0.1 | 259.9-0ubuntu0.1 |
| `systemd-timesyncd` | 255.4-1ubuntu8.19 | 255.4-1ubuntu8.19 | - | - |
| `systemd-cryptsetup` | - | - | 259.9-0ubuntu0.1 | - |
| `systemd-hwe-hwdb` | 255.1.7 | - | 259.5.3ubuntu | - |
| `networkd-dispatcher` | 2.2.4-1 | - | 2.2.4-1.1ubuntu1 | - |
| `chrony` | - | - | 4.8-2ubuntu1 | 4.8-2ubuntu1 |
| `ufw` | 0.36.2-6 | - | 0.36.2-9build1 | - |
| `iptables` | 1.8.10-3ubuntu2 | - | 1.8.11-2ubuntu3 | - |
| `nftables` | 1.0.9-1ubuntu0.2 | - | 1.1.6-1 | - |
| `libnftables1` | 1.0.9-1ubuntu0.2 | - | 1.1.6-1 | - |
| `libxtables12` | 1.8.10-3ubuntu2 | 1.8.10-3ubuntu2 | 1.8.11-2ubuntu3 | 1.8.11-2ubuntu3 |
| `unattended-upgrades` | 2.9.1+nmu4ubuntu1 | 2.9.1+nmu4ubuntu1 | 2.12ubuntu9 | 2.12ubuntu9 |
| `needrestart` | 3.6-7ubuntu4.6 | - | 3.11-1ubuntu2.26.04.1 | - |
| `apt` | 2.8.4ubuntu0.1 | 2.8.4ubuntu0.1 | 3.2.2ubuntu0.1 | 3.2.2ubuntu0.1 |
| `apt-utils` | 2.8.4ubuntu0.1 | - | - | - |
| `update-notifier-common` | 3.192.68.2 | - | 3.207.2 | - |
| `update-manager-core` | 1:24.04.12 | - | 1:26.04.5 | - |
| `ubuntu-release-upgrader-core` | 1:24.04.29 | 1:24.04.29 | 1:26.04.27 | 1:26.04.27 |
| `ubuntu-pro-client` | 38ubuntu0~24.04 | 38ubuntu0~24.04 | 38ubuntu0~26.04 | 38ubuntu0~26.04 |
| `ubuntu-pro-client-l10n` | 38ubuntu0~24.04 | - | 38ubuntu0~26.04 | - |
| `snapd` | 2.78+ubuntu24.04 | 2.78+ubuntu24.04 | 2.78+ubuntu26.04 | 2.78+ubuntu26.04 |
| `apparmor` | 4.0.1really4.0.1-0ubuntu0.24.04.9 | 4.0.1really4.0.1-0ubuntu0.24.04.9 | 5.0.2-0ubuntu1~26.04.1 | 5.0.2-0ubuntu1~26.04.1 |
| `rsyslog` | 8.2312.0-3ubuntu9.7 | - | 8.2512.0-1ubuntu4.5 | - |
| `cron` | 3.0pl1-184ubuntu2 | - | 3.0pl1-200ubuntu1 | - |
| `cron-daemon-common` | 3.0pl1-184ubuntu2 | - | 3.0pl1-200ubuntu1 | - |
| `logrotate` | 3.21.0-2build1 | - | 3.22.0-1build1 | - |
| `curl` | 8.5.0-2ubuntu10.16 | 8.5.0-2ubuntu10.16 | 8.18.0-1ubuntu2.8 | 8.18.0-1ubuntu2.8 |
| `wget` | 1.21.4-1ubuntu4.5 | 1.21.4-1ubuntu4.5 | 1.25.0-2ubuntu4.4 | 1.25.0-2ubuntu4.4 |
| `ca-certificates` | 20261130ubuntu0.24.04.1 | 20261130ubuntu0.24.04.1 | 20261130ubuntu0.26.04.1 | 20261130ubuntu0.26.04.1 |
| `python3` | 3.12.3-0ubuntu2.1 | 3.12.3-0ubuntu2.1 | 3.14.3-0ubuntu2 | 3.14.3-0ubuntu2 |
| `python3-minimal` | 3.12.3-0ubuntu2.1 | 3.12.3-0ubuntu2.1 | 3.14.3-0ubuntu2 | 3.14.3-0ubuntu2 |
| `python3-apt` | 2.7.7ubuntu5.3 | 2.7.7ubuntu5.3 | 3.1.0ubuntu1.1 | 3.1.0ubuntu1.1 |
| `linux-image-6.8.0-155-generic` | 6.8.0-155.155 | 6.8.0-155.155 | - | - |
| `linux-image-7.0.0-48-generic` | - | - | 7.0.0-48.48 | 7.0.0-48.48 |
| `linux-image-virtual` | 6.8.0-155.155 | 6.8.0-155.155 | 7.0.0-48.48 | 7.0.0-48.48 |
| `linux-virtual` | 6.8.0-155.155 | - | 7.0.0-48.48 | - |
| `linux-headers-generic` | 6.8.0-155.155 | - | 7.0.0-48.48 | - |
| `linux-headers-virtual` | 6.8.0-155.155 | - | 7.0.0-48.48 | - |
| `linux-modules-6.8.0-155-generic` | 6.8.0-155.155 | 6.8.0-155.155 | - | - |
| `linux-modules-7.0.0-48-generic` | - | - | 7.0.0-48.48 | 7.0.0-48.48 |
| `linux-base` | 4.5ubuntu9+24.04.2 | 4.5ubuntu9+24.04.2 | 4.15ubuntu5 | 4.15ubuntu5 |
| `grub-pc` | 2.12-1ubuntu7.3 | 2.12-1ubuntu7.3 | 2.14-2ubuntu2.1 | 2.14-2ubuntu2.1 |
| `grub-pc-bin` | 2.12-1ubuntu7.3 | 2.12-1ubuntu7.3 | 2.14-2ubuntu2.1 | 2.14-2ubuntu2.1 |
| `grub-efi-amd64-bin` | 2.12-1ubuntu7.3 | 2.12-1ubuntu7.3 | 2.14-2ubuntu1 | 2.14-2ubuntu1 |
| `grub-efi-amd64-signed` | 1.202.5+2.12-1ubuntu7.3 | 1.202.5+2.12-1ubuntu7.3 | 1.215+2.14-2ubuntu1 | 1.215+2.14-2ubuntu1 |
| `grub-efi-amd64-unsigned` | - | - | 2.14-2ubuntu1 | 2.14-2ubuntu1 |
| `grub2-common` | 2.12-1ubuntu7.3 | 2.12-1ubuntu7.3 | 2.14-2ubuntu2.1 | 2.14-2ubuntu2.1 |
| `grub-common` | 2.12-1ubuntu7.3 | 2.12-1ubuntu7.3 | - | - |
| `shim-signed` | 1.58+15.8-0ubuntu1 | 1.58+15.8-0ubuntu1 | 1.59+15.8-0ubuntu2 | 1.59+15.8-0ubuntu2 |
| `coreutils` | 9.4-3ubuntu6.3 | 9.4-3ubuntu6.3 | 9.5-1ubuntu2+0.0.0~ubuntu25 | 9.5-1ubuntu2+0.0.0~ubuntu25 |
| `coreutils-from-uutils` | - | - | 0.0.0~ubuntu25 | 0.0.0~ubuntu25 |
| `rust-coreutils` | - | - | 0.10.0-1ubuntu2~26.04.1 | 0.10.0-1ubuntu2~26.04.2 |
| `gnu-coreutils` | - | - | 9.7-3ubuntu2.1 | 9.7-3ubuntu2.1 |
| `netplan.io` | 1.1.2-8ubuntu1~24.04.3 | 1.1.2-8ubuntu1~24.04.3 | 1.2-1ubuntu5.1 | 1.2-1ubuntu5.1 |
| `netplan-generator` | 1.1.2-8ubuntu1~24.04.3 | 1.1.2-8ubuntu1~24.04.3 | 1.2-1ubuntu5.1 | 1.2-1ubuntu5.1 |
| `polkitd` | 124-2ubuntu1.24.04.4 | - | 127-2ubuntu1.1 | - |
| `multipath-tools` | 0.9.4-5ubuntu8.2 | - | 0.14.3-2ubuntu1 | - |
| `open-iscsi` | 2.1.9-3ubuntu5.6 | - | 2.1.11-3ubuntu3.2 | - |
| `apport` | 2.28.3-0ubuntu0.1 | 2.28.3-0ubuntu0.1 | 2.34.1-0ubuntu0.1 | 2.34.1-0ubuntu0.1 |
| `apport-core-dump-handler` | 2.28.3-0ubuntu0.1 | 2.28.3-0ubuntu0.1 | 2.34.1-0ubuntu0.1 | 2.34.1-0ubuntu0.1 |
| `python3-apport` | 2.28.3-0ubuntu0.1 | 2.28.3-0ubuntu0.1 | 2.34.1-0ubuntu0.1 | 2.34.1-0ubuntu0.1 |
| `landscape-common` | 26.02.2-0ubuntu1~24.04.1 | - | 26.02.2-0ubuntu1 | - |
| `motd-news-config` | 13ubuntu10.5 | - | 14ubuntu6.3 | - |
| `base-files` | 13ubuntu10.5 | 13ubuntu10.5 | 14ubuntu6.3 | 14ubuntu6.3 |
| `lxd-agent-loader` | 0.7ubuntu0.1 | 0.7ubuntu0.1 | 0.13ubuntu0 | 0.13ubuntu0 |
| `lxd-installer` | 4ubuntu0.1 | 4ubuntu0.1 | 14ubuntu0 | 14ubuntu0 |
| `open-vm-tools` | 2:13.0.10-0ubuntu0.24.04.2 | - | 2:13.0.10-1ubuntu1.1 | - |
| `modemmanager` | 1.23.4-0ubuntu2 | - | 1.25.95-1ubuntu1 | - |
| `udisks2` | 2.10.1-6ubuntu1.5 | - | 2.10.91-1ubuntu2.1 | - |
| `fwupd` | 2.0.20-1ubuntu2~24.04.2 | - | 2.1.6-3ubuntu4~26.04.1 | - |
| `packagekit` | 1.2.8-2ubuntu1.5 | - | 1.3.4-3ubuntu1.2 | - |
| `bolt` | 0.9.7-1 | - | 0.9.10-1 | - |
| `mdadm` | 4.3-1ubuntu2.1 | - | 4.5-5ubuntu1.1 | - |
| `lvm2` | 2.03.16-3ubuntu3.2 | - | 2.03.31-2ubuntu3 | - |
| `btrfs-progs` | 6.6.3-1.1build2 | - | 6.17.1-1build1 | - |
| `xfsprogs` | 6.6.0-1ubuntu2.1 | - | 6.18.0-3 | - |
| `cryptsetup` | 2:2.7.0-1ubuntu4.2 | - | 2:2.8.4-1ubuntu4 | - |
| `cryptsetup-bin` | 2:2.7.0-1ubuntu4.2 | - | 2:2.8.4-1ubuntu4 | - |
| `tpm-udev` | 0.6ubuntu1 | - | 4.1.3-6 | - |
| `sosreport` | 4.11.2-0ubuntu0~24.04.2 | - | - | - |
| `sos` | - | - | 4.11.2-0ubuntu0.2 | - |
| `pollinate` | 4.33-3.1ubuntu1.3 | 4.33-3.1ubuntu1.3 | - | - |
| `overlayroot` | 0.49~24.04.1 | - | 0.58ubuntu | - |
| `jq` | 1.7.1-3ubuntu0.24.04.3 | - | 1.8.1-4ubuntu2.2 | - |
| `tmux` | 3.4-1ubuntu0.3 | - | 3.6a-2ubuntu0.3 | - |
| `screen` | 4.9.1-1ubuntu1 | - | 4.9.1-3ubuntu2 | 4.9.1-3ubuntu2 |
| `htop` | 3.3.0-4build1 | - | 3.4.1-5build2 | - |
| `lsof` | 4.95.0-1build3 | - | 4.99.4+dfsg-2build2 | - |
| `less` | 590-2ubuntu2.1 | - | 668-1build1 | - |
| `vim` | 2:9.1.0016-1ubuntu7.20 | - | 2:9.1.2141-1ubuntu4.10 | - |
| `vim-tiny` | 2:9.1.0016-1ubuntu7.20 | - | 2:9.1.2141-1ubuntu4.10 | - |
| `nano` | 7.2-2ubuntu0.2 | - | 8.7.1-1ubuntu0.1 | - |
| `ed` | 1.20.1-1 | - | 1.22.4-1 | - |
| `git` | 1:2.43.0-1ubuntu7.5 | - | 1:2.53.0-1ubuntu1.2 | - |
| `rsync` | 3.2.8-0ubuntu0.24.04.1 | - | 3.5.2+ds1-2ubuntu0.26.04.1 | - |
| `tar` | 1.35+dfsg-3ubuntu0.5 | 1.35+dfsg-3ubuntu0.5 | 1.35+dfsg-4ubuntu0.5 | 1.35+dfsg-4ubuntu0.5 |
| `gnupg` | 2.4.4-2ubuntu17.7 | - | 2.4.8-4ubuntu3.2 | - |
| `gpg` | 2.4.4-2ubuntu17.7 | - | 2.4.8-4ubuntu3.2 | - |
| `gpgv` | 2.4.4-2ubuntu17.7 | 2.4.4-2ubuntu17.7 | 2.4.8-4ubuntu3.2 | 2.4.8-4ubuntu3.2 |
| `bind9-dnsutils` | 1:9.18.39-0ubuntu0.24.04.9 | - | 1:9.20.24-1ubuntu0.5 | - |
| `bind9-host` | 1:9.18.39-0ubuntu0.24.04.9 | - | 1:9.20.24-1ubuntu0.5 | - |
| `iproute2` | 6.1.0-1ubuntu6.4 | 6.1.0-1ubuntu6.4 | 6.19.0-1ubuntu1.1 | 6.19.0-1ubuntu1.1 |
| `iputils-ping` | 3:20240117-1ubuntu0.1 | - | 3:20250605-1ubuntu1 | - |
| `iputils-tracepath` | 3:20240117-1ubuntu0.1 | - | 3:20250605-1ubuntu1 | - |
| `ethtool` | 1:6.7-1build1 | 1:6.7-1build1 | 1:6.19-1 | 1:6.19-1 |
| `tcpdump` | 4.99.4-3ubuntu4.24.04.1 | - | 4.99.6-1 | - |
| `mtr-tiny` | 0.95-1.1ubuntu0.1 | - | 0.95-1.1ubuntu2 | - |
| `netcat-openbsd` | 1.226-1ubuntu2 | - | 1.234-1 | 1.234-1 |
| `telnet` | 0.17+2.5-3ubuntu4.2 | - | 0.17+2.7-2ubuntu1.1 | - |
| `inetutils-telnet` | 2:2.5-3ubuntu4.2 | - | 2:2.7-2ubuntu1.1 | - |
| `ftp` | 20230507-2build3 | - | 20260211-1 | - |
| `tnftp` | 20230507-2build3 | - | 20260211-1 | - |
| `strace` | 6.8-0ubuntu2 | - | 6.19+ds-0ubuntu5 | - |
| `sysstat` | 12.6.1-2 | - | 12.7.7-0ubuntu2 | - |
| `bpftrace` | 0.20.2-1ubuntu4.3 | - | 0.25.0-1ubuntu1 | - |
| `bpfcc-tools` | 0.29.1+ds-1ubuntu7 | - | 0.35.0+ds-1ubuntu2 | - |
| `trace-cmd` | 3.2-1ubuntu2 | - | 3.3.3-1ubuntu2 | - |
| `man-db` | 2.12.0-4build2 | - | 2.13.1-1build1 | - |
| `manpages` | 6.7-2 | - | 6.17-1 | - |
| `info` | 7.1-3build2 | - | 7.2-5ubuntu2 | - |
| `bash-completion` | 1:2.11-8 | - | 1:2.16.0-8build1 | - |
| `command-not-found` | 23.04.0 | - | 23.04.0build1 | - |
| `friendly-recovery` | 0.2.42 | - | 0.2.42build1 | - |
| `plymouth` | 24.004.60-1ubuntu7.2 | - | 24.004.60+git20250831.4a3c171d-0ubuntu8 | - |
| `dbus` | 1.14.10-4ubuntu4.2 | 1.14.10-4ubuntu4.2 | 1.16.2-2ubuntu4.1 | 1.16.2-2ubuntu4.1 |
| `dbus-user-session` | 1.14.10-4ubuntu4.2 | 1.14.10-4ubuntu4.2 | 1.16.2-2ubuntu4.1 | 1.16.2-2ubuntu4.1 |
| `libpam-systemd` | 255.4-1ubuntu8.19 | 255.4-1ubuntu8.19 | 259.9-0ubuntu0.1 | 259.9-0ubuntu0.1 |
| `libpam-modules` | 1.5.3-5ubuntu5.7 | 1.5.3-5ubuntu5.7 | 1.7.0-5ubuntu3.2 | 1.7.0-5ubuntu3.2 |
| `openssl` | 3.0.13-0ubuntu3.18 | 3.0.13-0ubuntu3.18 | 3.5.5-1ubuntu3.8 | 3.5.5-1ubuntu3.8 |
| `libssl3t64` | 3.0.13-0ubuntu3.18 | 3.0.13-0ubuntu3.18 | 3.5.5-1ubuntu3.8 | 3.5.5-1ubuntu3.8 |
| `dmidecode` | 3.5-3ubuntu0.2 | 3.5-3ubuntu0.2 | 3.6-2ubuntu1 | 3.6-2ubuntu1 |
| `pciutils` | 1:3.10.0-2build1 | 1:3.10.0-2build1 | 1:3.14.0-1build2 | 1:3.14.0-1build2 |
| `usbutils` | 1:017-3build1 | 1:017-3build1 | 1:019-1 | 1:019-1 |
| `lshw` | 02.19.git.2021.06.19.996aaad9c7-2ubuntu0.24.04.1 | - | 02.19.git.2021.06.19.996aaad9c7-2.1ubuntu3 | - |
| `hdparm` | 9.65+ds-1build1 | - | 9.65+ds-1.1build1 | - |
| `eject` | 2.39.3-9ubuntu6.7 | - | 2.41.3-3ubuntu2.4 | - |
| `parted` | 3.6-4ubuntu0.1 | 3.6-4ubuntu0.1 | 3.6-6ubuntu0.1 | 3.6-6ubuntu0.1 |
| `gdisk` | 1.0.10-1build1 | - | 1.0.10-2build1 | - |
| `fdisk` | 2.39.3-9ubuntu6.7 | 2.39.3-9ubuntu6.7 | 2.41.3-3ubuntu2.4 | 2.41.3-3ubuntu2.4 |
| `e2fsprogs` | 1.47.0-2.4~exp1ubuntu4.1 | 1.47.0-2.4~exp1ubuntu4.1 | 1.47.2-3ubuntu4 | 1.47.2-3ubuntu4 |
| `dosfstools` | 4.2-1.1build1 | - | 4.2-1.2build1 | - |
| `ntfs-3g` | 1:2022.10.3-1.2ubuntu3.2 | - | 1:2022.10.3-5ubuntu1.1 | - |
| `squashfs-tools` | 1:4.6.1-1build1 | 1:4.6.1-1build1 | 1:4.7.5-1 | 1:4.7.5-1 |
| `zstd` | 1.5.5+dfsg2-2ubuntu0.1 | - | 1.5.7+dfsg-3ubuntu0.1 | - |
| `xz-utils` | 5.6.1+really5.4.5-1ubuntu0.4 | 5.6.1+really5.4.5-1ubuntu0.4 | 5.8.3-1ubuntu0.1 | 5.8.3-1ubuntu0.1 |
| `busybox-initramfs` | 1:1.36.1-6ubuntu3.1 | - | 1:1.37.0-7ubuntu1 | - |
| `busybox-static` | 1:1.36.1-6ubuntu3.1 | - | 1:1.37.0-7ubuntu1 | - |
| `initramfs-tools` | 0.142ubuntu25.8 | - | - | - |
| `dracut` | - | - | 110-11ubuntu0.1 | - |
| `dracut-core` | - | - | 110-11ubuntu0.1 | - |
| `kmod` | 31+20240202-2ubuntu7.2 | 31+20240202-2ubuntu7.2 | 34.2-2ubuntu2 | 34.2-2ubuntu2 |
| `kpartx` | 0.9.4-5ubuntu8.2 | - | 0.14.3-2ubuntu1 | - |
| `sg3-utils` | 1.46-3ubuntu4.1 | - | 1.48-3ubuntu3.2 | - |
| `numactl` | 2.0.18-1ubuntu0.24.04.1 | - | 2.0.19-1build1 | - |
| `time` | 1.9-0.2build1 | - | 1.9-0.4 | - |
| `bc` | 1.07.1-3ubuntu4 | - | 1.07.1-4build1 | - |
| `file` | 1:5.45-3build1 | - | 1:5.46-5build2 | - |
| `tzdata` | 2026f-0ubuntu0.24.04.1 | 2026f-0ubuntu0.24.04.1 | 2026f-0ubuntu0.26.04.1 | 2026f-0ubuntu0.26.04.1 |
| `locales` | 2.39-0ubuntu8.13 | - | 2.43-2ubuntu2.8 | - |
| `debconf` | 1.5.86ubuntu1 | 1.5.86ubuntu1 | 1.5.92 | 1.5.92 |
| `software-properties-common` | 0.99.49.4 | - | 0.120.2 | - |
| `python3-software-properties` | 0.99.49.4 | - | 0.120.2 | - |
| `ubuntu-server` | 1.539.2 | - | 1.570.4 | - |
| `ubuntu-minimal` | 1.539.2 | - | 1.570.4 | - |
| `ubuntu-standard` | 1.539.2 | - | 1.570.4 | - |
| `ubuntu-cloud-minimal` | - | 1.539.2 | - | 1.570.4 |
| `ubuntu-keyring` | 2023.11.28.1 | 2023.11.28.1 | 2023.11.28.1build1 | 2023.11.28.1build1 |
| `dhcpcd-base` | 1:10.0.6-1ubuntu3.2 | 1:10.0.6-1ubuntu3.2 | 1:10.3.0-7 | 1:10.3.0-7 |

`-` means not installed in that image.

Not installed in **any** of the four images (checked by name): 
`sudo-ldap` `cloud-utils` `systemd-oomd` `systemd-coredump` `ubuntu-advantage-tools` `apparmor-utils` `systemd-cron` `linux-generic*` `linux-kvm` `linux-firmware` `kdump-tools` `kexec-tools` `makedumpfile` `linux-crashdump` `uutils-coreutils` `policykit-1` `pkexec` `landscape-client` `update-motd` `qemu-guest-agent` `thermald` `irqbalance` `tuned` `fail2ban` `auditd` `aide` `rpcbind` `avahi-daemon` `cups` `postfix` `exim4-base` `bsd-mailx` `msmtp` `earlyoom` `zram-tools` `systemd-zram-generator` `vnstat` `unzip` `zip` `sqv` `dnsutils` `net-tools` `socat` `dbus-broker` `libpam-pwquality` `libpam-google-authenticator` `libpam-tmpdir` `bzip2` `lz4` `language-pack-en` `debsums` `debian-goodies` `ubuntu-server-minimal` `cloud-minimal` `chrony-*` `tzdata-legacy` `systemd-container` `isc-dhcp-client` `ifupdown` `resolvconf` `dnsmasq-base` `ntpsec` `ntp` 

Points that matter for the checklist:

- **Kernel**: the metapackage is `linux-image-virtual` (standard images also `linux-virtual`, `linux-headers-virtual`). It pulls `linux-image-6.8.0-155-generic` on 24.04 and `linux-image-7.0.0-48-generic` on 26.04. So the kernel flavour is `generic`, not `kvm`. No `linux-firmware`. Nothing is on hold in the image (see the apt section).
- **sudo on 26.04**: both `sudo-rs` 0.2.13 and classic `sudo` 1.9.17p2 are installed. `/usr/bin/sudo` points to sudo-rs through the alternatives system (details in the sudo section).
- **coreutils on 26.04**: `coreutils` is a transition package that depends on `coreutils-from-uutils`; `rust-coreutils` 0.10.0 provides the commands; `gnu-coreutils` 9.7 is also installed (the GNU programs carry a `gnu` prefix: 104 files `gnu*` in `usr/bin`). In `usr/bin` 108 names link to `../lib/cargo/bin/coreutils/<name>` and five names link to the GNU programs: `cp`, `df`, `mv`, `rm`, `true`.
- **Time**: 24.04 has `systemd-timesyncd` and no chrony. 26.04 has `chrony` 4.8 and no `systemd-timesyncd`. Same in the minimal images.
- **Firewall tools**: standard images have `ufw` 0.36.2, `iptables` (nft backend) and `nftables`. Minimal images have none of the three (only the library `libxtables12`).
- **Updates**: `unattended-upgrades` is in all four. `needrestart` and `update-notifier-common` are only in the standard images.
- **Logs**: `rsyslog`, `logrotate` and `cron` are only in the standard images. A minimal image logs to the journal only and has no cron daemon.
- **Initramfs**: 24.04 standard uses `initramfs-tools`; 26.04 standard uses `dracut`. 
- **cloud-init** is 26.2 on all four (`26.2-0ubuntu1~24.04.3` and `~26.04.3`); on 26.04 it is split into `cloud-init-base` plus the `cloud-init` metapackage.
- **Ubuntu Pro client** is `ubuntu-pro-client` 38 on all four. The old name `ubuntu-advantage-tools` is not installed.
- **snapd** 2.78 is installed in all four. No snap is preseeded (see the units section).
- **Not there, although round 1 uses or assumes them**: `unzip` (the Xray installer needs it), `fail2ban`, `kdump-tools`, `kexec-tools`, `systemd-oomd`, `systemd-coredump`, `auditd`, `irqbalance`, `qemu-guest-agent`, `net-tools`, `msmtp`, any mail server, `debsums`, `vnstat`, `earlyoom`, `zram-tools`.
- **There, and easy to forget**: `modemmanager`, `udisks2`, `fwupd`, `packagekit`, `bolt`, `multipath-tools`, `open-iscsi`, `open-vm-tools`, `mdadm`, `lvm2`, `apport`, `landscape-common`, `telnet`, `ftp`, `tcpdump`, `git`, `byobu` (24.04 only), `pollinate` (24.04 only).

Differences between the image sets:

Counts (lines in the manifest of the disk image): 24.04 standard 664, 24.04 minimal 284, 26.04 standard 674, 26.04 minimal 311.
Manifest vs `var/lib/dpkg/status` of the mounted image (n-img): 664 packages in both, only in manifest: none; only in status: none.
Manifest vs `var/lib/dpkg/status` of the mounted image (r-img): 674 packages in both, only in manifest: none; only in status: none.
In the disk image but **not** in the shared root tarball tree (`/home/user/lab/ubuntu-defaults/noble/rootfs`): `bpfcc-tools`, `bpftrace`, `efibootmgr`, `fontconfig-config`, `fonts-dejavu-core`, `fonts-dejavu-mono`, `grub-common`, `grub-efi-amd64-bin`, `grub-efi-amd64-signed`, `grub-gfxpayload-lists`, `grub-pc`, `grub-pc-bin`, `grub2-common`, `hwdata`, `ieee-data`, `libaom3`, `libbpfcc`, `libc-dev-bin`, `libc-devtools`, `libc6-dev`, `libclang-cpp18`, `libclang1-18`, `libcrypt-dev`, `libdeflate0`, `libefiboot1t64`, `libefivar1t64`, `libfontconfig1`, `libfreetype6`, `libgd3`, `libheif-plugin-aomdec`, `libheif-plugin-aomenc`, `libheif1`, `libjbig0`, `libjpeg-turbo8`, `libjpeg8`, `liblerc4`, `libllvm18`, `libsharpyuv0`, `libtiff6`, `libwebp7`, `libxpm4`, `linux-headers-6.8.0-155`, `linux-headers-6.8.0-155-generic`, `linux-headers-generic`, `linux-headers-virtual`, `linux-image-6.8.0-155-generic`, `linux-image-virtual`, `linux-libc-dev`, `linux-modules-6.8.0-155-generic`, `linux-tools-6.8.0-155`, `linux-tools-6.8.0-155-generic`, `linux-tools-common`, `linux-virtual`, `manpages-dev`, `mokutil`, `os-prober`, `python3-bpfcc`, `python3-netaddr`, `rpcsvc-proto`, `shim-signed`, `ubuntu-kernel-accessories`. Only in the tarball tree: none.
In the disk image but **not** in the shared root tarball tree (`/home/user/lab/ubuntu-defaults/resolute/rootfs`): `bpfcc-tools`, `bpftool`, `bpftrace`, `efibootmgr`, `grub-efi-amd64-bin`, `grub-efi-amd64-signed`, `grub-efi-amd64-unsigned`, `grub-gfxpayload-lists`, `grub-pc`, `grub-pc-bin`, `grub2-common`, `hwdata`, `ieee-data`, `libbpfcc`, `libc-dev-bin`, `libc6-dev`, `libclang-cpp21`, `libclang1-21`, `libdebuginfod-common`, `libdebuginfod1t64`, `libefiboot1t64`, `libefivar1t64`, `libfreetype6`, `libllvm21`, `libnl-genl-3-200`, `linux-headers-7.0.0-48`, `linux-headers-7.0.0-48-generic`, `linux-headers-generic`, `linux-headers-virtual`, `linux-image-7.0.0-48-generic`, `linux-image-virtual`, `linux-libc-dev`, `linux-main-modules-v4l2loopback-7.0.0-48-generic`, `linux-main-modules-zfs-7.0.0-48-generic`, `linux-modules-7.0.0-48-generic`, `linux-perf`, `linux-sysctl-defaults`, `linux-tools-7.0.0-48`, `linux-tools-7.0.0-48-generic`, `linux-tools-common`, `linux-virtual`, `manpages-dev`, `mokutil`, `os-prober`, `pnp.ids`, `python3-bpfcc`, `python3-netaddr`, `rpcsvc-proto`, `shim-signed`, `ubuntu-kernel-accessories`, `wireless-regdb`. Only in the tarball tree: none.
Minimal 24.04: in the image manifest but not in the root tarball: `gettext-base`, `grub-common`, `grub-efi-amd64-bin`, `grub-efi-amd64-signed`, `grub-gfxpayload-lists`, `grub-pc`, `grub-pc-bin`, `grub2-common`, `libefiboot1t64`, `libefivar1t64`, `libfreetype6`, `libpng16-16t64`, `linux-image-6.8.0-155-generic`, `linux-image-virtual`, `linux-modules-6.8.0-155-generic`, `mokutil`, `shim-signed`.
Minimal 26.04: in the image manifest but not in the root tarball: `gettext-base`, `grub-efi-amd64-bin`, `grub-efi-amd64-signed`, `grub-efi-amd64-unsigned`, `grub-gfxpayload-lists`, `grub-pc`, `grub-pc-bin`, `grub2-common`, `libefiboot1t64`, `libfreetype6`, `libpng16-16t64`, `linux-image-7.0.0-48-generic`, `linux-image-virtual`, `linux-main-modules-v4l2loopback-7.0.0-48-generic`, `linux-main-modules-zfs-7.0.0-48-generic`, `linux-modules-7.0.0-48-generic`, `shim-signed`, `wireless-regdb`.

Only in 26.04 standard (not in 24.04 standard), 90 packages: `3cpio`, `binutils`, `binutils-common`, `binutils-x86-64-linux-gnu`, `bpftool`, `chrony`, `cloud-init-base`, `coreutils-from-uutils`, `dracut`, `dracut-core`, `dracut-network`, `exfatprogs`, `gcc-16-base`, `gir1.2-girepository-3.0`, `gnu-coreutils`, `grub-efi-amd64-unsigned`, `libapt-pkg7.0`, `libassuan9`, `libatomic1`, `libbinutils`, `libblockdev-smart3`, `libc-gconv-modules-extra`, `libclang-cpp21`, `libclang1-21`, `libctf-nobfd0`, `libctf0`, `libdebuginfod-common`, `libdebuginfod1t64`, `libfuse3-4`, `libfyaml0`, `libgirepository-2.0-0`, `libgpgme45`, `libgprofng0`, `libicu78`, `libjemalloc2`, `libjs-sphinxdoc`, `liblastlog2-2`, `libllvm21`, `liblsof0`, `libmpathcmd0`, `libmpathpersist0`, `libmultipath0`, `libperl5.40`, `libpython3.14`, `libpython3.14-minimal`, `libpython3.14-stdlib`, `libsframe3`, `libsgutils2-1.48`, `libssh2-1t64`, `libxml2-16`, `libxmlsec1-1`, `libxmlsec1-openssl1`, `linux-headers-7.0.0-48`, `linux-headers-7.0.0-48-generic`, `linux-image-7.0.0-48-generic`, `linux-main-modules-v4l2loopback-7.0.0-48-generic`, `linux-main-modules-zfs-7.0.0-48-generic`, `linux-modules-7.0.0-48-generic`, `linux-perf`, `linux-sysctl-defaults`, `linux-tools-7.0.0-48`, `linux-tools-7.0.0-48-generic`, `login.defs`, `openssl-provider-legacy`, `perl-modules-5.40`, `pnp.ids`, `python3-autocommand`, `python3-inflect`, `python3-jaraco.context`, `python3-jaraco.functools`, `python3-jaraco.text`, `python3-jsonschema-specifications`, `python3-linkify-it`, `python3-more-itertools`, `python3-passlib`, `python3-referencing`, `python3-rpds-py`, `python3-typeguard`, `python3-uc-micro`, `python3-zipp`, `python3.14`, `python3.14-gdbm`, `python3.14-minimal`, `rust-coreutils`, `sos`, `sudo-common`, `sudo-rs`, `systemd-cryptsetup`, `util-linux-extra`, `wireless-regdb`.

Only in 24.04 standard (not in 26.04 standard), 80 packages: `apt-utils`, `byobu`, `cryptsetup-initramfs`, `e2fsprogs-l10n`, `fontconfig-config`, `fonts-dejavu-core`, `fonts-dejavu-mono`, `gcc-14-base`, `gir1.2-girepository-2.0`, `grub-common`, `initramfs-tools`, `keyboxd`, `libaom3`, `libapt-pkg6.0t64`, `libarchive13t64`, `libargon2-1`, `libassuan0`, `libatm1t64`, `libc-devtools`, `libclang-cpp18`, `libclang1-18`, `libcrypt-dev`, `libdeflate0`, `libflashrom1`, `libfontconfig1`, `libftdi1-2`, `libfuse3-3`, `libgd3`, `libgirepository-1.0-1`, `libgpgme11t64`, `libheif-plugin-aomdec`, `libheif-plugin-aomenc`, `libheif1`, `libicu74`, `libjbig0`, `libjcat1`, `libjpeg-turbo8`, `libjpeg8`, `libjson-glib-1.0-0`, `libjson-glib-1.0-common`, `liblerc4`, `libllvm18`, `libmodule-scandeps-perl`, `libperl5.38t64`, `libprotobuf-c1`, `libpython3.12-minimal`, `libpython3.12-stdlib`, `libpython3.12t64`, `libreiserfscore0t64`, `libsgutils2-1.46-2`, `libsharpyuv0`, `libsigsegv2`, `libssh-4`, `libtiff6`, `libutempter0`, `libwebp7`, `libxml2`, `libxmlsec1t64`, `libxmlsec1t64-openssl`, `libxpm4`, `linux-headers-6.8.0-155`, `linux-headers-6.8.0-155-generic`, `linux-image-6.8.0-155-generic`, `linux-modules-6.8.0-155-generic`, `linux-tools-6.8.0-155`, `linux-tools-6.8.0-155-generic`, `packagekit-tools`, `pastebinit`, `perl-modules-5.38`, `pollinate`, `python3-colorama`, `python3-newt`, `python3-pyrsistent`, `python3-tz`, `python3.12`, `python3.12-minimal`, `run-one`, `sosreport`, `systemd-dev`, `systemd-timesyncd`.

In 24.04 standard but not in 24.04 minimal (libraries, python3-* modules and fonts left out), 170 of 388: `apport-symptoms`, `appstream`, `apt-utils`, `bash-completion`, `bc`, `bcache-tools`, `bind9-dnsutils`, `bind9-host`, `bind9-libs`, `bolt`, `bpfcc-tools`, `bpftrace`, `bsdextrautils`, `btrfs-progs`, `busybox-initramfs`, `busybox-static`, `byobu`, `cloud-initramfs-copymods`, `cloud-initramfs-dyn-netconf`, `command-not-found`, `cron`, `cron-daemon-common`, `cryptsetup`, `cryptsetup-bin`, `cryptsetup-initramfs`, `debconf-i18n`, `dirmngr`, `dmeventd`, `dosfstools`, `dracut-install`, `e2fsprogs-l10n`, `eatmydata`, `ed`, `efibootmgr`, `eject`, `file`, `finalrd`, `fontconfig-config`, `friendly-recovery`, `ftp`, `fwupd`, `fwupd-signed`, `gawk`, `gdisk`, `git`, `git-man`, `gnupg`, `gnupg-l10n`, `gnupg-utils`, `gpg`, `gpg-agent`, `gpg-wks-client`, `gpgconf`, `gpgsm`, `groff-base`, `hdparm`, `htop`, `hwdata`, `ibverbs-providers`, `ieee-data`, `inetutils-telnet`, `info`, `init`, `initramfs-tools`, `initramfs-tools-bin`, `initramfs-tools-core`, `install-info`, `iptables`, `iputils-ping`, `iputils-tracepath`, `iso-codes`, `jq`, `keyboxd`, `klibc-utils`, `kpartx`, `krb5-locales`, `landscape-common`, `less`, `linux-libc-dev`, `linux-tools-6.8.0-155`, `linux-tools-6.8.0-155-generic`, `linux-tools-common`, `linux-virtual`, `locales`, `logrotate`, `lshw`, `lsof`, `lvm2`, `man-db`, `manpages`, `manpages-dev`, `mdadm`, `modemmanager`, `motd-news-config`, `mtr-tiny`, `multipath-tools`, `nano`, `ncurses-term`, `needrestart`, `netcat-openbsd`, `networkd-dispatcher`, `nftables`, `ntfs-3g`, `numactl`, `open-iscsi`, `open-vm-tools`, `os-prober`, `overlayroot`, `packagekit`, `packagekit-tools`, `pastebinit`, `patch`, `perl`, `perl-modules-5.38`, `pinentry-curses`, `plymouth`, `plymouth-theme-ubuntu-text`, `polkitd`, `powermgmt-base`, `psmisc`, `publicsuffix`, `python-babel-localedata`, `rpcsvc-proto`, `rsync`, `rsyslog`, `run-one`, `screen`, `sg3-utils`, `sg3-utils-udev`, `sgml-base`, `shared-mime-info`, `software-properties-common`, `sosreport`, `strace`, `sysstat`, `systemd-hwe-hwdb`, `tcl`, `tcl8.6`, `tcpdump`, `telnet`, `thin-provisioning-tools`, `time`, `tmux`, `tnftp`, `tpm-udev`, `trace-cmd`, `ubuntu-kernel-accessories`, `ubuntu-minimal`, `ubuntu-pro-client-l10n`, `ubuntu-server`, `ubuntu-standard`, `udisks2`, `ufw`, `update-manager-core`, `update-notifier-common`, `usb-modeswitch`, `usb-modeswitch-data`, `usb.ids`, `uuid-runtime`, `vim`, `vim-common`, `vim-runtime`, `vim-tiny`, `whiptail`, `xauth`, `xdg-user-dirs`, `xfsprogs`, `xml-core`, `zerofree`, `zstd`.

In 26.04 standard but not in 26.04 minimal (same filter), 173 of 371: `apport-symptoms`, `appstream`, `bash-completion`, `bc`, `bcache-tools`, `bind9-dnsutils`, `bind9-host`, `bind9-libs`, `binutils`, `binutils-common`, `binutils-x86-64-linux-gnu`, `bolt`, `bpfcc-tools`, `bpftool`, `bpftrace`, `bsdextrautils`, `btrfs-progs`, `busybox-initramfs`, `busybox-static`, `cloud-initramfs-copymods`, `cloud-initramfs-dyn-netconf`, `command-not-found`, `cpio`, `cron`, `cron-daemon-common`, `cryptsetup`, `cryptsetup-bin`, `debconf-i18n`, `dirmngr`, `dmeventd`, `dosfstools`, `dracut`, `dracut-core`, `dracut-install`, `dracut-network`, `eatmydata`, `ed`, `efibootmgr`, `eject`, `exfatprogs`, `file`, `finalrd`, `friendly-recovery`, `ftp`, `fwupd`, `fwupd-signed`, `gawk`, `gdisk`, `git`, `git-man`, `gnupg`, `gnupg-l10n`, `gnupg-utils`, `gpg`, `gpg-agent`, `gpg-wks-client`, `gpgconf`, `gpgsm`, `groff-base`, `hdparm`, `htop`, `hwdata`, `ibverbs-providers`, `ieee-data`, `inetutils-telnet`, `info`, `init`, `initramfs-tools-bin`, `initramfs-tools-core`, `install-info`, `iptables`, `iputils-ping`, `iputils-tracepath`, `iso-codes`, `jq`, `klibc-utils`, `kpartx`, `krb5-locales`, `landscape-common`, `less`, `linux-libc-dev`, `linux-perf`, `linux-sysctl-defaults`, `linux-tools-7.0.0-48`, `linux-tools-7.0.0-48-generic`, `linux-tools-common`, `linux-virtual`, `locales`, `logrotate`, `lshw`, `lsof`, `lvm2`, `man-db`, `manpages`, `manpages-dev`, `mdadm`, `modemmanager`, `motd-news-config`, `mtr-tiny`, `multipath-tools`, `nano`, `ncurses-term`, `needrestart`, `networkd-dispatcher`, `nftables`, `ntfs-3g`, `numactl`, `open-iscsi`, `open-vm-tools`, `os-prober`, `overlayroot`, `packagekit`, `patch`, `perl`, `perl-modules-5.40`, `pinentry-curses`, `plymouth`, `plymouth-theme-ubuntu-text`, `pnp.ids`, `polkitd`, `powermgmt-base`, `psmisc`, `publicsuffix`, `python-babel-localedata`, `python3.14-gdbm`, `rpcsvc-proto`, `rsync`, `rsyslog`, `sg3-utils`, `sg3-utils-udev`, `sgml-base`, `shared-mime-info`, `software-properties-common`, `sos`, `strace`, `sysstat`, `systemd-cryptsetup`, `systemd-hwe-hwdb`, `tcl`, `tcl8.6`, `tcpdump`, `telnet`, `thin-provisioning-tools`, `time`, `tmux`, `tnftp`, `tpm-udev`, `trace-cmd`, `ubuntu-kernel-accessories`, `ubuntu-minimal`, `ubuntu-pro-client-l10n`, `ubuntu-server`, `ubuntu-standard`, `udisks2`, `ufw`, `update-manager-core`, `update-notifier-common`, `usb-modeswitch`, `usb-modeswitch-data`, `usb.ids`, `util-linux-extra`, `uuid-runtime`, `vim`, `vim-common`, `vim-runtime`, `vim-tiny`, `whiptail`, `xauth`, `xdg-user-dirs`, `xfsprogs`, `xml-core`, `zerofree`, `zstd`.

In 24.04 minimal but not in 24.04 standard: `amd64-microcode`, `intel-microcode`, `iucode-tool`, `microcode-initrd`, `python3-xkit`, `ubuntu-cloud-minimal`, `ubuntu-drivers-common`, `unminimize`.

In 26.04 minimal but not in 26.04 standard: `amd64-microcode`, `intel-microcode`, `iucode-tool`, `microcode-initrd`, `python3-xkit`, `ubuntu-cloud-minimal`, `ubuntu-drivers-common`, `unminimize`.

### Inferences
- A provider that builds its template from the minimal image gives you a server without ufw, cron, rsyslog, needrestart and ping. Jerry's inventory step (1.4) must test for each tool it wants to use, not for "Ubuntu".
- The shared tree `/home/user/lab/ubuntu-defaults/*/rootfs` comes from the root tarball. It has no kernel, no grub and an empty `/boot` (see the list above). Kernel facts in this file come from the mounted disk image.

### Gaps
- Provider images (Hetzner, DigitalOcean, Vultr and others) are built from these images but changed by the provider. Their package sets were not inspected here.

## Enabled units, timers, sockets, and what listens after boot

### Takeaway
SSH is socket-activated on all four images (`ssh.socket` enabled, `ssh.service` not enabled on its own). No snap is preseeded. The only network listeners that the image itself sets up are SSH on TCP 22 (IPv4 and IPv6) and the local DNS stub of systemd-resolved on `127.0.0.53` and `127.0.0.54`; on 26.04 chrony adds its command port on loopback (UDP 323). `ufw.service` is enabled but ufw itself is `ENABLED=no`.

### Cited Findings
Source: the links in `etc/systemd/system/*.wants/` of each image (standard images: the mounted disk image; minimal images: the root tarball). Label: **verified**. These are the units enabled in the image before first boot. cloud-init and generators add units at boot; topics 22 and 23 list the running state.


**Timers enabled in the image (`etc/systemd/system/timers.target.wants`)**

| unit | 24.04 standard | 24.04 minimal | 26.04 standard | 26.04 minimal |
| --- | --- | --- | --- | --- |
| `apport-autoreport.timer` | timers | timers | timers | timers |
| `apt-daily-upgrade.timer` | timers | timers | timers | timers |
| `apt-daily.timer` | timers | timers | timers | timers |
| `dpkg-db-backup.timer` | timers | timers | timers | timers |
| `e2scrub_all.timer` | timers | timers | timers | timers |
| `fstrim.timer` | timers | timers | timers | timers |
| `fwupd-refresh.timer` | timers | - | timers | - |
| `logrotate.timer` | timers | - | timers | - |
| `man-db.timer` | timers | - | timers | - |
| `mdcheck_continue.timer` | mdmonitor.service | - | mdmonitor.service | - |
| `mdcheck_start.timer` | mdmonitor.service | - | mdmonitor.service | - |
| `mdmonitor-oneshot.timer` | mdmonitor.service | - | mdmonitor.service | - |
| `motd-news.timer` | timers | timers | timers | timers |
| `snapd.snap-repair.timer` | timers | timers | timers | timers |
| `sysstat-collect.timer` | sysstat.service | - | sysstat.service | - |
| `sysstat-rotate.timer` | - | - | sysstat.service | - |
| `sysstat-summary.timer` | sysstat.service | - | sysstat.service | - |
| `ua-timer.timer` | timers | timers | timers | timers |
| `update-notifier-download.timer` | timers | - | timers | - |
| `update-notifier-motd.timer` | timers | - | timers | - |
| `xfs_scrub_all.timer` | - | - | timers | - |

**Sockets enabled in the image**

| unit | 24.04 standard | 24.04 minimal | 26.04 standard | 26.04 minimal |
| --- | --- | --- | --- | --- |
| `apport-forward.socket` | sockets | sockets | sockets | sockets |
| `cloud-init-hotplugd.socket` | cloud-config | cloud-config | cloud-config | cloud-config |
| `dm-event.socket` | sockets | - | sockets | - |
| `iscsid.socket` | sockets | - | sockets | - |
| `lvm2-lvmpolld.socket` | sysinit | - | sysinit | - |
| `lxd-installer.socket` | multi-user | multi-user | multi-user | multi-user |
| `multipathd.socket` | sockets | - | - | - |
| `polkit-agent-helper.socket` | - | - | sockets | - |
| `snapd.socket` | sockets | sockets | sockets | sockets |
| `ssh.socket` | sockets,ssh.service.requires | sockets,ssh.service.requires | sockets,ssh.service.requires | sockets,ssh.service.requires |
| `systemd-networkd.socket` | sockets | sockets | sockets | sockets |
| `systemd-resolved-monitor.socket` | - | - | sockets | sockets |
| `systemd-resolved-varlink.socket` | - | - | sockets | sockets |
| `uuidd.socket` | sockets | - | sockets | - |

**Services enabled in the image**

| unit | 24.04 standard | 24.04 minimal | 26.04 standard | 26.04 minimal |
| --- | --- | --- | --- | --- |
| `ModemManager.service` | multi-user | - | multi-user | - |
| `apparmor.service` | sysinit | sysinit | sysinit | sysinit |
| `apport.service` | multi-user | multi-user | multi-user | multi-user |
| `blk-availability.service` | sysinit | - | sysinit | - |
| `chrony.service` | - | - | multi-user | multi-user |
| `cloud-config.service` | cloud-init | cloud-init | cloud-init | cloud-init |
| `cloud-final.service` | cloud-init | cloud-init | cloud-init | cloud-init |
| `cloud-init-local.service` | cloud-init | cloud-init | cloud-init | cloud-init |
| `cloud-init-main.service` | - | - | cloud-init | cloud-init |
| `cloud-init-network.service` | - | - | cloud-init | cloud-init |
| `cloud-init.service` | cloud-init | cloud-init | - | - |
| `console-setup.service` | multi-user | multi-user | multi-user | multi-user |
| `cron.service` | multi-user | - | multi-user | - |
| `dmesg.service` | multi-user | - | multi-user | - |
| `e2scrub_reap.service` | multi-user | multi-user | multi-user | multi-user |
| `finalrd.service` | sysinit | - | sysinit | - |
| `getty@tty1.service` | getty | getty | getty | getty |
| `gpu-manager.service` | - | display-manager.service,oem-config.service | - | display-manager.service,oem-config.service |
| `grub-common.service` | hibernate,hybrid-sleep,multi-user,suspend-then-hibernate,suspend | - | - | - |
| `grub-initrd-fallback.service` | emergency,multi-user,rescue,sleep | - | emergency,multi-user,rescue,sleep | - |
| `grub2-common.service` | - | - | hibernate,hybrid-sleep,multi-user,suspend-then-hibernate,suspend | - |
| `keyboard-setup.service` | sysinit | sysinit | sysinit | sysinit |
| `lvm2-monitor.service` | sysinit | - | sysinit | - |
| `multipathd.service` | sysinit | - | sysinit | - |
| `netplan-configure.service` | - | - | sysinit | sysinit |
| `networkd-dispatcher.service` | multi-user | - | multi-user | - |
| `open-iscsi.service` | sysinit | - | sysinit | - |
| `open-vm-tools.service` | multi-user | - | multi-user | - |
| `pollinate.service` | multi-user | multi-user | - | - |
| `rsyslog.service` | multi-user | - | multi-user | - |
| `secureboot-db.service` | multi-user | multi-user | multi-user | multi-user |
| `setvtrgb.service` | sysinit | sysinit | sysinit | sysinit |
| `snapd.apparmor.service` | multi-user | multi-user | multi-user | multi-user |
| `snapd.autoimport.service` | multi-user | multi-user | multi-user | multi-user |
| `snapd.core-fixup.service` | multi-user | multi-user | multi-user | multi-user |
| `snapd.recovery-chooser-trigger.service` | multi-user | multi-user | multi-user | multi-user |
| `snapd.seeded.service` | cloud-final.service,multi-user | cloud-final.service,multi-user | cloud-final.service,multi-user | cloud-final.service,multi-user |
| `snapd.service` | multi-user | multi-user | multi-user | multi-user |
| `snapd.system-shutdown.service` | final | final | final | final |
| `sshd-keygen.service` | - | - | ssh.service,ssh.socket,sshd.service,sshd@.service | ssh.service,ssh.socket,sshd.service,sshd@.service |
| `sysstat.service` | multi-user | - | multi-user | - |
| `systemd-networkd-wait-online.service` | network-online | network-online | network-online | network-online |
| `systemd-networkd.service` | multi-user | multi-user | multi-user | multi-user |
| `systemd-pstore.service` | sysinit | sysinit | sysinit | sysinit |
| `systemd-resolved.service` | sysinit | sysinit | sysinit | sysinit |
| `systemd-timesyncd.service` | sysinit | sysinit | - | - |
| `ua-reboot-cmds.service` | multi-user | multi-user | multi-user | multi-user |
| `ubuntu-advantage.service` | multi-user | multi-user | multi-user | multi-user |
| `udisks2.service` | graphical | - | graphical | - |
| `ufw.service` | multi-user | - | multi-user | - |
| `unattended-upgrades.service` | multi-user | multi-user | multi-user | multi-user |
| `vgauth.service` | open-vm-tools.service.requires | - | open-vm-tools.service.requires | - |

**Path units**

| unit | 24.04 standard | 24.04 minimal | 26.04 standard | 26.04 minimal |
| --- | --- | --- | --- | --- |
| `apport-autoreport.path` | paths | paths | paths | paths |
| `tpm-udev.path` | paths | - | paths | - |

**Targets**

| unit | 24.04 standard | 24.04 minimal | 26.04 standard | 26.04 minimal |
| --- | --- | --- | --- | --- |
| `remote-fs.target` | multi-user | multi-user | multi-user | multi-user |

The cell names the target that wants the unit (`multi-user` = `multi-user.target.wants`, and so on). `-` = not enabled or not installed.


**Masked units and other entries in `etc/systemd/system`**

| entry | 24.04 standard | 24.04 minimal | 26.04 standard | 26.04 minimal |
| --- | --- | --- | --- | --- |
| `chronyd.service` | - | - | `-> /usr/lib/systemd/system/chrony.service` | `-> /usr/lib/systemd/system/chrony.service` |
| `dbus-com.ubuntu.Drivers.service` | - | - | - | `-> /usr/lib/systemd/system/ubuntu-drivers.service` |
| `dbus-org.freedesktop.ModemManager1.service` | `-> /usr/lib/systemd/system/ModemManager.service` | - | `-> /usr/lib/systemd/system/ModemManager.service` | - |
| `dbus-org.freedesktop.resolve1.service` | `-> /usr/lib/systemd/system/systemd-resolved.service` | `-> /usr/lib/systemd/system/systemd-resolved.service` | `-> /usr/lib/systemd/system/systemd-resolved.service` | `-> /usr/lib/systemd/system/systemd-resolved.service` |
| `dbus-org.freedesktop.timesync1.service` | `-> /usr/lib/systemd/system/systemd-timesyncd.service` | `-> /usr/lib/systemd/system/systemd-timesyncd.service` | - | - |
| `iscsi.service` | `-> /usr/lib/systemd/system/open-iscsi.service` | - | `-> /usr/lib/systemd/system/open-iscsi.service` | - |
| `syslog.service` | `-> /usr/lib/systemd/system/rsyslog.service` | - | `-> /usr/lib/systemd/system/rsyslog.service` | - |
| `vmtoolsd.service` | `-> /usr/lib/systemd/system/open-vm-tools.service` | - | `-> /usr/lib/systemd/system/open-vm-tools.service` | - |

Other facts (**verified**, paths in the mounted image):

- `default.target` is `graphical.target` on both releases (`usr/lib/systemd/system/default.target`; no override in `etc`). So units wanted only by `graphical.target`, such as `udisks2.service`, do start.
- `ssh.service` is **not** in `multi-user.target.wants` on any image. sshd starts on the first connection through `ssh.socket`. On 26.04 `sshd-keygen.service` is wanted by `ssh.service` and `ssh.socket` (it creates missing host keys); 24.04 has no such unit.
- No snap is preseeded: there is no `var/lib/snapd/seed/`, `/snap` is empty and `var/lib/snapd/snaps/` holds only an empty `partial` folder (both standard images). `snapd.service`, `snapd.socket` and `snapd.seeded.service` are enabled. `lxd-installer.socket` is enabled: it installs the LXD snap the first time someone runs `lxc` or `lxd`.
- `ufw.service` is enabled, and `etc/ufw/ufw.conf` says `ENABLED=no` and `LOGLEVEL=low`. `etc/default/ufw` says `IPV6=yes`, `DEFAULT_INPUT_POLICY="DROP"`, `DEFAULT_OUTPUT_POLICY="ACCEPT"`, `DEFAULT_FORWARD_POLICY="DROP"`. Same on 24.04 and 26.04. The minimal images have no ufw.
- `unattended-upgrades.service` is enabled on all four (it is the shutdown helper; the work is done by `apt-daily-upgrade.timer`).
- `sysstat.service` is enabled on both standard images, but `etc/default/sysstat` says `ENABLED="false"` on 24.04 and `ENABLED="true"` on 26.04. So 26.04 collects sysstat data every 10 minutes out of the box (`sysstat-collect.timer`), 24.04 does not.
- `apport.service`, `apport-autoreport.path` and `apport-autoreport.timer` are enabled on all four.
- Services for hardware a VPS does not have are enabled on the standard images: `ModemManager.service`, `multipathd.service`, `open-iscsi.service` (it has a `ConditionDirectoryNotEmpty`), `open-vm-tools.service` (it has `ConditionVirtualization=vmware`), `lvm2-monitor.service`, `mdmonitor` timers, `udisks2.service`, `fwupd-refresh.timer`.
- The vendor preset file is only `usr/lib/systemd/system-preset/90-systemd.preset`. It still lists `enable systemd-timesyncd.service` on 26.04, where that package is not installed.
- Static timer on all images: `systemd-tmpfiles-clean.timer`.
- Generators present: `cloud-init-generator`, `netplan`, `sshd-socket-generator`, `snapd-generator`, `friendly-recovery`, the systemd ones; 26.04 adds `systemd-ssh-generator`, `lxd-agent-generator`, `systemd-tpm2-generator`, `systemd-factory-reset-generator`.

Socket units enabled in the standard images and their listen lines (**verified**, from `usr/lib/systemd/system/<unit>`):

24.04:

| socket | Listen lines |
| --- | --- |
| `apport-forward.socket` | `ListenStream=/run/apport.socket ` |
| `cloud-init-hotplugd.socket` | `ListenFIFO=/run/cloud-init/share/hook-hotplug-cmd ` |
| `dbus.socket` | `ListenStream=/run/dbus/system_bus_socket ` |
| `dm-event.socket` | `ListenFIFO=/run/dmeventd-server ListenFIFO=/run/dmeventd-client ` |
| `iscsid.socket` | `ListenStream=@ISCSIADM_ABSTRACT_NAMESPACE ` |
| `lvm2-lvmpolld.socket` | `ListenStream=/run/lvm/lvmpolld.socket ` |
| `lxd-installer.socket` | `ListenStream=/run/lxd-installer.socket ` |
| `multipathd.socket` | `ListenStream=@/org/kernel/linux/storage/multipathd ` |
| `snapd.socket` | `ListenStream=/run/snapd.socket ListenStream=/run/snapd-snap.socket ` |
| `ssh.socket` | `ListenStream=0.0.0.0:22 ListenStream=[::]:22 ` |
| `systemd-initctl.socket` | `ListenFIFO=/run/initctl ` |
| `systemd-journald-dev-log.socket` | `ListenDatagram=/run/systemd/journal/dev-log ` |
| `systemd-journald.socket` | `ListenDatagram=/run/systemd/journal/socket ListenStream=/run/systemd/journal/stdout ` |
| `systemd-networkd.socket` | `ListenNetlink=route 1361 ` |
| `systemd-pcrextend.socket` | `ListenStream=/run/systemd/io.systemd.PCRExtend ` |
| `systemd-sysext.socket` | `ListenStream=/run/systemd/io.systemd.sysext ` |
| `systemd-udevd-control.socket` | `ListenSequentialPacket=/run/udev/control ` |
| `systemd-udevd-kernel.socket` | `ListenNetlink=kobject-uevent 1 ` |
| `uuidd.socket` | `ListenStream=/run/uuidd/request ` |

26.04:

| socket | Listen lines |
| --- | --- |
| `apport-forward.socket` | `ListenStream=/run/apport.socket ` |
| `cloud-init-hotplugd.socket` | `ListenFIFO=/run/cloud-init/share/hook-hotplug-cmd ` |
| `dbus.socket` | `ListenStream=/run/dbus/system_bus_socket ` |
| `dm-event.socket` | `ListenFIFO=/run/dmeventd-server ListenFIFO=/run/dmeventd-client ` |
| `iscsid.socket` | `ListenStream=@ISCSIADM_ABSTRACT_NAMESPACE ` |
| `lvm2-lvmpolld.socket` | `ListenStream=/run/lvm/lvmpolld.socket ` |
| `lxd-installer.socket` | `ListenStream=/run/lxd-installer.socket ` |
| `polkit-agent-helper.socket` | `ListenStream=/run/polkit/agent-helper.socket ` |
| `snapd.socket` | `ListenStream=/run/snapd.socket ListenStream=/run/snapd-snap.socket ` |
| `ssh.socket` | `ListenStream=0.0.0.0:22 ListenStream=[::]:22 ` |
| `systemd-ask-password.socket` | `ListenStream=/run/systemd/io.systemd.AskPassword ` |
| `systemd-creds.socket` | `ListenStream=/run/systemd/io.systemd.Credentials ` |
| `systemd-factory-reset.socket` | `ListenStream=/run/systemd/io.systemd.FactoryReset ` |
| `systemd-hostnamed.socket` | `ListenStream=/run/systemd/io.systemd.Hostname ` |
| `systemd-journald-dev-log.socket` | `ListenDatagram=/run/systemd/journal/dev-log ` |
| `systemd-journald.socket` | `ListenDatagram=/run/systemd/journal/socket ListenStream=/run/systemd/journal/stdout ` |
| `systemd-logind-varlink.socket` | `ListenStream=/run/systemd/io.systemd.Login ` |
| `systemd-mute-console.socket` | `ListenStream=/run/systemd/io.systemd.MuteConsole ` |
| `systemd-networkd.socket` | `ListenNetlink=route 1361 ` |
| `systemd-pcrextend.socket` | `ListenStream=/run/systemd/io.systemd.PCRExtend ` |
| `systemd-pcrlock.socket` | `ListenStream=/run/systemd/io.systemd.PCRLock ` |
| `systemd-resolved-monitor.socket` | `ListenStream=/run/systemd/resolve/io.systemd.Resolve.Monitor ` |
| `systemd-resolved-varlink.socket` | `ListenStream=/run/systemd/resolve/io.systemd.Resolve ` |
| `systemd-sysext.socket` | `ListenStream=/run/systemd/io.systemd.sysext ` |
| `systemd-udevd-control.socket` | `ListenSequentialPacket=/run/udev/control ` |
| `systemd-udevd-kernel.socket` | `ListenNetlink=kobject-uevent 1 ` |
| `systemd-udevd-varlink.socket` | `ListenStream=/run/udev/io.systemd.Udev ` |
| `uuidd.socket` | `ListenStream=/run/uuidd/request ` |

- Firewall state of the standard images (**verified**, both releases): no `nftables.service` link in `etc/systemd/system/*.wants/`, so the unit is not enabled. `etc/nftables.conf` holds `flush ruleset` and one `inet filter` table with empty `input`, `forward` and `output` chains. `etc/alternatives/iptables` points to `/usr/sbin/iptables-nft`. `usr/lib/ufw/ufw-init` line 36 leaves at once when it is called as `start quiet` and `ENABLED=no`, so the enabled `ufw.service` loads nothing on a fresh image.

### Inferences
- Expected network listeners after first boot, from the unit and config files (not from a running system): TCP 22 on `0.0.0.0` and `[::]` (systemd, for `ssh.socket`), TCP and UDP 53 on `127.0.0.53` and `127.0.0.54` (systemd-resolved stub), UDP 68 on the interface while the DHCP client runs (systemd-networkd), and on 26.04 UDP 323 on `127.0.0.1` and `::1` (chronyd command port). Nothing else in the image opens a TCP or UDP port. The other sockets in the table are unix sockets or netlink.
- 26.04 ships `systemd-ssh-generator`. In a VM that has a vsock device it adds an sshd listener on AF_VSOCK port 22 (reachable from the hypervisor only), and a local unix socket. `ss -tulpn` does not show AF_VSOCK. Topic 23 should check `systemctl list-sockets | grep ssh` on the booted image.

### Gaps
- The list of listeners was not measured on a running system here. Topics 22 and 23 boot the images.

## SSH: server config, effective settings, units, client config

### Takeaway
`sshd_config` is the same on all four images apart from `AcceptEnv`: the only active settings are `Include`, `KbdInteractiveAuthentication no`, `UsePAM yes`, `X11Forwarding yes`, `PrintMotd no`, `AcceptEnv`, and the sftp subsystem. The image adds one drop-in, `60-cloudimg-settings.conf`, with `PasswordAuthentication no`. Round 1's hardening drop-in and both crypto drop-ins pass `sshd -t` on the release they are meant for; the 10.x crypto file fails on 24.04, as round 1 warned.

### Cited Findings

**Versions** (**lab-tested**, `sshd -V` in a chroot of each image):

- 24.04: `OpenSSH_9.6p1 Ubuntu-3ubuntu13.20, OpenSSL 3.0.13 30 Jan 2024`
- 26.04: `OpenSSH_10.2p1 Ubuntu-2ubuntu3.8, OpenSSL 3.5.5 27 Jan 2026`

**`/etc/ssh/sshd_config`, active lines** (**verified**; identical in the standard and the minimal image of each release):

```
Include /etc/ssh/sshd_config.d/*.conf
KbdInteractiveAuthentication no
UsePAM yes
X11Forwarding yes
PrintMotd no
AcceptEnv LANG LC_*                      # 26.04: AcceptEnv LANG LC_* COLORTERM NO_COLOR
Subsystem	sftp	/usr/lib/openssh/sftp-server
```

The `Include` line is the first active line of the file, so drop-ins are read before everything else in it.

**`/etc/ssh/sshd_config.d/`** (**verified**, all four images): one file, `60-cloudimg-settings.conf`, mode 644 root:root, one line:

```
PasswordAuthentication no
```

There is no `50-cloud-init.conf` in the image. cloud-init writes that file at first boot only when `ssh_pwauth` or a password is set in user-data (see the cloud-init section). Because sshd keeps the first value it reads, a `50-cloud-init.conf` that says `PasswordAuthentication yes` beats the image's `60-cloudimg-settings.conf` (tested below, T5).

**Host keys** (**verified**): the image holds no host keys (`etc/ssh/` has only `moduli`, `ssh_config`, `ssh_config.d`, `ssh_import_id`, `sshd_config`, `sshd_config.d`). They are created at first boot: by cloud-init on both releases (`ssh_deletekeys` and `ssh_genkeytypes` in `cloud.cfg`), and 26.04 also has `sshd-keygen.service` (`ConditionFirstBoot=yes`, `ExecStart=ssh-keygen -A`). `ssh-keygen -A` in the chroot created RSA, ECDSA and ED25519 keys on both releases.

**Effective configuration** (**lab-tested**: `ssh-keygen -A`, then `sshd -T` as root in a chroot of the unchanged image; no host, user or address given). Bold rows differ between the releases.

| keyword | 24.04 (OpenSSH 9.6p1) | 26.04 (OpenSSH 10.2p1) |
| --- | --- | --- |
| **`acceptenv`** | `LANG ; LC_*` | `LANG ; LC_* ; COLORTERM ; NO_COLOR` |
| `addressfamily` | `any` | same |
| `allowagentforwarding` | `yes` | same |
| `allowstreamlocalforwarding` | `yes` | same |
| `allowtcpforwarding` | `yes` | same |
| `authenticationmethods` | `any` | same |
| `authorizedkeyscommand` | `none` | same |
| `authorizedkeyscommanduser` | `none` | same |
| `authorizedkeysfile` | `.ssh/authorized_keys .ssh/authorized_keys2` | same |
| `authorizedprincipalscommand` | `none` | same |
| `authorizedprincipalscommanduser` | `none` | same |
| `authorizedprincipalsfile` | `none` | same |
| `banner` | `none` | same |
| `casignaturealgorithms` | `ssh-ed25519,ecdsa-sha2-nistp256,ecdsa-sha2-nistp384,ecdsa-sha2-nistp521,sk-ssh-ed25519@openssh.com,sk-ecdsa-sha2-nistp256@openssh.com,rsa-sha2-512,rsa-sha2-256` | same |
| `channeltimeout` | `none` | same |
| `chrootdirectory` | `none` | same |
| **`ciphers`** | `chacha20-poly1305@openssh.com,aes128-ctr,aes192-ctr,aes256-ctr,aes128-gcm@openssh.com,aes256-gcm@openssh.com` | `chacha20-poly1305@openssh.com,aes128-gcm@openssh.com,aes256-gcm@openssh.com,aes128-ctr,aes192-ctr,aes256-ctr` |
| `clientalivecountmax` | `3` | same |
| `clientaliveinterval` | `0` | same |
| `compression` | `yes` | same |
| `debianbanner` | `yes` | same |
| `disableforwarding` | `no` | same |
| `exposeauthinfo` | `no` | same |
| `fingerprinthash` | `SHA256` | same |
| `forcecommand` | `none` | same |
| `gatewayports` | `no` | same |
| `gssapiauthentication` | `no` | same |
| `gssapicleanupcredentials` | `yes` | same |
| **`gssapikexalgorithms`** | `gss-group14-sha256-,gss-group16-sha512-,gss-nistp256-sha256-,gss-curve25519-sha256-,gss-group14-sha1-,gss-gex-sha1-` | `gss-group14-sha256-,gss-group16-sha512-,gss-nistp256-sha256-,gss-curve25519-sha256-` |
| `gssapikeyexchange` | `no` | same |
| `gssapistorecredentialsonrekey` | `no` | same |
| `gssapistrictacceptorcheck` | `yes` | same |
| `hostbasedacceptedalgorithms` | `ssh-ed25519-cert-v01@openssh.com,ecdsa-sha2-nistp256-cert-v01@openssh.com,ecdsa-sha2-nistp384-cert-v01@openssh.com,ecdsa-sha2-nistp521-cert-v01@openssh.com,sk-ssh-ed25519-cert-v01@openssh.com,sk-ecdsa-sha2-nistp256-cert-v01@openssh.com,rsa-sha2-512-cert-v01@openssh.com,rsa-sha2-256-cert-v01@openssh.com,ssh-ed25519,ecdsa-sha2-nistp256,ecdsa-sha2-nistp384,ecdsa-sha2-nistp521,sk-ssh-ed25519@openssh.com,sk-ecdsa-sha2-nistp256@openssh.com,rsa-sha2-512,rsa-sha2-256` | same |
| `hostbasedauthentication` | `no` | same |
| `hostbasedusesnamefrompacketonly` | `no` | same |
| `hostkey` | `/etc/ssh/ssh_host_rsa_key ; /etc/ssh/ssh_host_ecdsa_key ; /etc/ssh/ssh_host_ed25519_key` | same |
| `hostkeyagent` | `none` | same |
| `hostkeyalgorithms` | `ssh-ed25519-cert-v01@openssh.com,ecdsa-sha2-nistp256-cert-v01@openssh.com,ecdsa-sha2-nistp384-cert-v01@openssh.com,ecdsa-sha2-nistp521-cert-v01@openssh.com,sk-ssh-ed25519-cert-v01@openssh.com,sk-ecdsa-sha2-nistp256-cert-v01@openssh.com,rsa-sha2-512-cert-v01@openssh.com,rsa-sha2-256-cert-v01@openssh.com,ssh-ed25519,ecdsa-sha2-nistp256,ecdsa-sha2-nistp384,ecdsa-sha2-nistp521,sk-ssh-ed25519@openssh.com,sk-ecdsa-sha2-nistp256@openssh.com,rsa-sha2-512,rsa-sha2-256` | same |
| `ignorerhosts` | `yes` | same |
| `ignoreuserknownhosts` | `no` | same |
| **`ipqos`** | `lowdelay throughput` | `ef cs0` |
| `kbdinteractiveauthentication` | `no` | same |
| `kerberosauthentication` | `no` | same |
| `kerberosorlocalpasswd` | `yes` | same |
| `kerberosticketcleanup` | `yes` | same |
| **`kexalgorithms`** | `sntrup761x25519-sha512@openssh.com,curve25519-sha256,curve25519-sha256@libssh.org,ecdh-sha2-nistp256,ecdh-sha2-nistp384,ecdh-sha2-nistp521,diffie-hellman-group-exchange-sha256,diffie-hellman-group16-sha512,diffie-hellman-group18-sha512,diffie-hellman-group14-sha256` | `mlkem768x25519-sha256,sntrup761x25519-sha512,sntrup761x25519-sha512@openssh.com,curve25519-sha256,curve25519-sha256@libssh.org,ecdh-sha2-nistp256,ecdh-sha2-nistp384,ecdh-sha2-nistp521` |
| `listenaddress` | `[::]:22 ; 0.0.0.0:22` | same |
| `logingracetime` | `120` | same |
| `loglevel` | `INFO` | same |
| `macs` | `umac-64-etm@openssh.com,umac-128-etm@openssh.com,hmac-sha2-256-etm@openssh.com,hmac-sha2-512-etm@openssh.com,hmac-sha1-etm@openssh.com,umac-64@openssh.com,umac-128@openssh.com,hmac-sha2-256,hmac-sha2-512,hmac-sha1` | same |
| `maxauthtries` | `6` | same |
| `maxsessions` | `10` | same |
| `maxstartups` | `10:30:100` | same |
| `modulifile` | `/etc/ssh/moduli` | same |
| **`pamservicename`** | `(keyword does not exist)` | `sshd` |
| `passwordauthentication` | `no` | same |
| `permitemptypasswords` | `no` | same |
| `permitlisten` | `any` | same |
| `permitopen` | `any` | same |
| **`permitrootlogin`** | `without-password` | `prohibit-password` |
| `permittty` | `yes` | same |
| `permittunnel` | `no` | same |
| `permituserenvironment` | `no` | same |
| `permituserrc` | `yes` | same |
| `persourcemaxstartups` | `none` | same |
| `persourcenetblocksize` | `32:128` | same |
| **`persourcepenalties`** | `(keyword does not exist)` | `crash:90 authfail:5 noauth:1 grace-exceeded:10 refuseconnection:10 max:600 min:15 max-sources4:65536 max-sources6:65536 overflow:permissive overflow6:permissive` |
| **`persourcepenaltyexemptlist`** | `(keyword does not exist)` | `none` |
| `pidfile` | `/run/sshd.pid` | same |
| `port` | `22` | same |
| `printlastlog` | `yes` | same |
| `printmotd` | `no` | same |
| `pubkeyacceptedalgorithms` | `ssh-ed25519-cert-v01@openssh.com,ecdsa-sha2-nistp256-cert-v01@openssh.com,ecdsa-sha2-nistp384-cert-v01@openssh.com,ecdsa-sha2-nistp521-cert-v01@openssh.com,sk-ssh-ed25519-cert-v01@openssh.com,sk-ecdsa-sha2-nistp256-cert-v01@openssh.com,rsa-sha2-512-cert-v01@openssh.com,rsa-sha2-256-cert-v01@openssh.com,ssh-ed25519,ecdsa-sha2-nistp256,ecdsa-sha2-nistp384,ecdsa-sha2-nistp521,sk-ssh-ed25519@openssh.com,sk-ecdsa-sha2-nistp256@openssh.com,rsa-sha2-512,rsa-sha2-256` | same |
| `pubkeyauthentication` | `yes` | same |
| `pubkeyauthoptions` | `none` | same |
| **`refuseconnection`** | `(keyword does not exist)` | `no` |
| `rekeylimit` | `0 0` | same |
| `requiredrsasize` | `1024` | same |
| `revokedkeys` | `none` | same |
| `securitykeyprovider` | `internal` | same |
| **`sshdauthpath`** | `(keyword does not exist)` | `/usr/lib/openssh/sshd-auth` |
| **`sshdsessionpath`** | `(keyword does not exist)` | `/usr/lib/openssh/sshd-session` |
| `streamlocalbindmask` | `0177` | same |
| `streamlocalbindunlink` | `no` | same |
| `strictmodes` | `yes` | same |
| `subsystem` | `sftp /usr/lib/openssh/sftp-server` | same |
| `syslogfacility` | `AUTH` | same |
| `tcpkeepalive` | `yes` | same |
| `trustedusercakeys` | `none` | same |
| `unusedconnectiontimeout` | `none` | same |
| `usedns` | `no` | same |
| `usepam` | `yes` | same |
| `versionaddendum` | `none` | same |
| `x11displayoffset` | `10` | same |
| `x11forwarding` | `yes` | same |
| `x11uselocalhost` | `yes` | same |
| `xauthlocation` | `/usr/bin/xauth` | same |

Reading the table: `PermitRootLogin` is `without-password` on 9.6 and `prohibit-password` on 10.2. These are two names for the same setting. `PasswordAuthentication no` comes from the image's drop-in. `PerSourcePenalties` exists only on 26.04 and is on. The 10.2 key exchange list starts with `mlkem768x25519-sha256` and has no finite-field Diffie-Hellman; the 9.6 list still has `diffie-hellman-group-exchange-sha256`, group 14, 16 and 18. `IPQoS` changed from `lowdelay throughput` to `ef cs0`.

**Units** (**verified**, `usr/lib/systemd/system/` in the mounted images):

- `ssh.socket` (same text on both): `ListenStream=0.0.0.0:22`, `ListenStream=[::]:22`, `BindIPv6Only=ipv6-only`, `Accept=no`, `FreeBind=yes`, `ConditionPathExists=!/etc/ssh/sshd_not_to_be_run`, `WantedBy=sockets.target`, `RequiredBy=ssh.service`.
- `ssh.service`: `ExecStartPre=/usr/sbin/sshd -t`, `ExecStart=/usr/sbin/sshd -D $SSHD_OPTS`, `ExecReload=/usr/sbin/sshd -t` then `kill -HUP $MAINPID`, `KillMode=process`, `Restart=on-failure`, `RestartPreventExitStatus=255`, `Type=notify`, `RuntimeDirectory=sshd`, `Alias=sshd.service`. 26.04 adds `nss-user-lookup.target` to `After=`. `/etc/default/ssh` holds `SSHD_OPTS=` (empty).
- The unit name is `ssh` on both. On 26.04 `sshd.service` exists as a link to `ssh.service` in `usr/lib/systemd/system`; on 24.04 `sshd.service` is only the `Alias=` of `ssh.service`, and that link is created when `ssh.service` is enabled, which it is not in the image (no `sshd.service` entry in `etc/systemd/system`). So on a fresh 24.04 commands that name `sshd` may not find the unit (from the files; needs a live check in topic 22). Always use the name `ssh`.
- 26.04 only: `sshd-keygen.service`, `sshd@.service` (per-connection sshd for the sockets that `systemd-ssh-generator` makes: AF_VSOCK port 22 in a VM with a vsock device, and a unix socket under `/run/ssh-unix-local/`), `ssh-access.target`, and `/etc/ssh/ssh_config.d/20-systemd-ssh-proxy.conf` (a tmpfiles link to `/usr/lib/systemd/ssh_config.d/`). `sshd@.service` starts sshd with an extra `AuthorizedKeysFile` entry that reads a systemd credential named `ssh.ephemeral-authorized_keys-all`.
- No drop-in directories `ssh.service.d` or `ssh.socket.d` exist under `etc/systemd/system` in the image.

**The socket generator** (**lab-tested**: `/usr/lib/systemd/system-generators/sshd-socket-generator <dir> <dir> <dir>` in the chroot, same result on 24.04 and 26.04):

| sshd config | generator output |
| --- | --- |
| unchanged image | nothing. It prints "No custom listen addresses configured. Will not generated anything." |
| drop-in with `Port 22` and `Port 22522` | `ssh.socket.d/addresses.conf` with `ListenStream=` (reset), then `0.0.0.0:22522`, `[::]:22522`, `0.0.0.0:22`, `[::]:22` |
| drop-in with only `Port 22522` | `addresses.conf` with `ListenStream=`, `0.0.0.0:22522`, `[::]:22522` (port 22 is gone) |
| drop-in with only `ListenAddress 203.0.113.10` | `addresses.conf` with `ListenStream=`, `203.0.113.10:22` |

So a `Port` or `ListenAddress` line in any sshd drop-in changes the listening socket after `systemctl daemon-reload` and `systemctl restart ssh.socket`. Nothing needs to be written under `/etc/systemd/system/ssh.socket.d/` by hand.

**Client config `/etc/ssh/ssh_config`** (**verified**): `Include /etc/ssh/ssh_config.d/*.conf`, then `Host *` with `SendEnv LANG LC_*` (26.04 adds `COLORTERM NO_COLOR`), `HashKnownHosts yes`, `GSSAPIAuthentication yes`. `ssh_config.d` is empty on 24.04 and holds the systemd proxy file on 26.04.

**Validation of round 1's proposed sshd files** (**lab-tested**; each test copies the named files into `/etc/ssh/sshd_config.d/` of a chroot of the image, next to `60-cloudimg-settings.conf`, and runs `sshd -t` as root; user `keeper` was created in the chroot for `AllowUsers`):

| test | files | 24.04 (9.6p1) | 26.04 (10.2p1) |
| --- | --- | --- | --- |
| T1 | round 1's `00-hardening.conf` (area 1, item 14), unchanged | pass (rc 0); `sshd -T` shows every value as written, also `debianbanner no` | pass (rc 0), same |
| T2 | T1 + the 9.x `01-crypto.conf` | pass; all five lines take effect | pass |
| T3 | T1 + the 10.x `01-crypto.conf` | **fail**, rc 255: `Unsupported KEX algorithm "mlkem768x25519-sha256"` and `/etc/ssh/sshd_config.d/01-crypto.conf line 1: Bad SSH2 KexAlgorithms '…'` | pass |
| T4 | T1 + `Port 22` and `Port 22522` in `02-port.conf` | pass; `sshd -T` lists both ports | pass, same |
| T5 | only a `50-cloud-init.conf` with `PasswordAuthentication yes` | pass; effective value is `yes` (it beats `60-cloudimg-settings.conf`) | same |
| T6 | T5 + `00-hardening.conf` | pass; effective value is `no` | same |
| T7 | a drop-in with `Subsystem sftp internal-sftp` (a second definition; the main file has one) | pass, **no error**; the drop-in wins: `subsystem sftp internal-sftp` | pass, same |
| T8 | a drop-in with `Match User keeper` + `PasswordAuthentication yes` | pass; global value stays `no` (from the later `60-` file), `sshd -T -C user=keeper,…` shows `yes`, another user shows `no` | same |
| T9 | the Match file sorted before the hardening file | pass; for `keeper` the Match value still wins (`passwordauthentication yes`) | same |

What the tests settle:

- "First value wins, so `00-` beats `50-cloud-init.conf`" (checklist 3.9): confirmed on both releases (T5, T6).
- The 10.x key exchange list must not be written on 24.04 (T3). Pick the file by the server's `sshd -V`, and always run `sshd -t` before a reload.
- A second `Subsystem sftp` line is not an error on OpenSSH 9.6 and 10.2 (T7). Round 1 said a duplicate "can be an error". That holds only for older versions (own knowledge: before 9.5; not tested here).
- A `Match` block in a drop-in ends at the end of that file (T8): the lines of later files are global again. A `Match` value overrides a global value for the matching user wherever the files sort (T9).
- `Port` lines add up (T4), and the socket generator follows them.

### Inferences
- On these images a password login is already off before Jerry does anything (`60-cloudimg-settings.conf`), unless the provider's user-data sets `ssh_pwauth: true` or a password, in which case cloud-init writes `50-cloud-init.conf` and wins.
- `PermitRootLogin` is not `no` by default. Root login with a key is possible as far as sshd is concerned; what stops it on a cloud image is cloud-init's `disable_root` text in root's `authorized_keys`.

### Gaps
- OpenSSH 9.2 (Debian 12) and 10.0 (Debian 13) were not tested: no Debian image here.
- sshd was not started; only the parser (`-t`) and the effective config (`-T`) were used. Login behaviour is for topics 22 and 23.

## sudo, PAM and login.defs

### Takeaway
`/etc/sudoers` has the same active lines on 24.04 and 26.04, and `/etc/sudoers.d/` holds only a README in the image (cloud-init adds `90-cloud-init-users` at first boot). On 26.04 `sudo` and `visudo` are sudo-rs 0.2.13 through the alternatives system; classic sudo 1.9.17p2 is installed next to it as `sudo.ws` and `visudo.ws`. Round 1's sudoers rule passes all three parsers. Two round-1 warnings are too strong: a syntax error in one drop-in and `Defaults !authenticate` under sudo-rs both print an error but do not stop the other rules from working.

### Cited Findings

**`/etc/sudoers`, active lines** (**verified**, identical on both standard images):

```
Defaults	env_reset
Defaults	mail_badpass
Defaults	secure_path="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/snap/bin"
Defaults	use_pty
root	ALL=(ALL:ALL) ALL
%admin ALL=(ALL) ALL
%sudo	ALL=(ALL:ALL) ALL
@includedir /etc/sudoers.d
```

- The `%admin ALL=(ALL) ALL` line exists on both releases. Round 1's warning not to name the admin user `admin` is confirmed (item 3.3).
- `/etc/sudoers.d/` in the image: only `README` (mode 0440 root:root). `90-cloud-init-users` is **not** in the image; cloud-init writes it when it creates the default user (see `sudo:` in `cloud.cfg`, cloud-init section).

**Which sudo** (**lab-tested**, in a chroot of each image):

| | 24.04 | 26.04 |
| --- | --- | --- |
| `sudo --version` | Sudo 1.9.15p5 (package `sudo` 1.9.15p5-3ubuntu5.24.04.5) | `sudo-rs 0.2.13-0ubuntu1.3` |
| `/usr/bin/sudo` | a setuid file | link to `/etc/alternatives/sudo`, which points to `/usr/lib/cargo/bin/sudo` (setuid, package `sudo-rs`) |
| classic sudo | the same file | `/usr/bin/sudo.ws` (setuid, package `sudo` 1.9.17p2-1ubuntu3.2), alternative with priority 40, not selected |
| `visudo --version` | visudo version 1.9.15p5 | `visudo-rs 0.2.13` (`/usr/sbin/visudo` → `/etc/alternatives/visudo` → `/usr/lib/cargo/bin/visudo`) |
| classic visudo | the same file | `/usr/sbin/visudo.ws` (version 1.9.17p2) |
| other names | `sudoedit`, `sudoreplay` | `sudo-rs`, `sudoedit-rs`, `visudo-rs`, `su-rs` in `/usr/bin`; `sudoreplay.ws` |
| `su` | util-linux | still util-linux (`/usr/bin/su` is a real setuid file; `su-rs` is installed but not the default) |

`update-alternatives --display sudo` on 26.04: "link currently points to /usr/lib/cargo/bin/sudo", with `sudoedit`, `visudo` and the man pages as slave links, and `/usr/bin/sudo.ws - priority 40` as the other choice. So `sudo update-alternatives --set sudo /usr/bin/sudo.ws` would switch back to classic sudo (not tested).

**Validation of round 1's sudoers file** (**lab-tested**; user `keeper` created in the chroot as round 1 does, member of group `sudo`, no password; rule file `keeper ALL=(ALL:ALL) NOPASSWD: ALL`):

| test | 24.04 sudo 1.9.15p5 | 26.04 sudo-rs 0.2.13 | 26.04 `sudo.ws` 1.9.17p2 |
| --- | --- | --- | --- |
| `visudo -cf <rule file>` | rc 0, "parsed OK" | rc 0, "parsed OK" | rc 0 (`visudo.ws`) |
| `visudo -c` on the unchanged image | rc 0 | rc 0 | rc 0 |
| `visudo -cf` on a file with `Defaults !authenticate` | rc 0 | **rc 1**: `syntax error: unknown setting: 'authenticate'`, `visudo: invalid sudoers file` | rc 0 |
| `visudo -cf` on a rule with the colon missing (`NOPASSWD ALL`) | rc 1: `1:31: syntax error` | rc 1: `syntax error: expecting ':' but found 'A'` | rc 1 |
| `sudo -n id -u` as keeper, no rule file (only `%sudo`) | rc 1: `sudo: a password is required` | rc 1: `sudo: interactive authentication is required` | rc 1: `sudo: a password is required` |
| rule in `/etc/sudoers.d/90-keeper`, mode 0440 | rc 0, prints `0` | rc 0 | rc 0 |
| same file, mode 0644 | rc 0 | rc 0 | rc 0 |
| rule only in `90-keeper.conf` | ignored: rc 1 | ignored: rc 1 | ignored: rc 1 |
| rule only in `90-keeper~` | ignored: rc 1 | ignored: rc 1 | ignored: rc 1 |
| only `Defaults !authenticate` in `91-noauth`, no rule file | rc 0 | rc 1: prints `unknown setting: 'authenticate'`, then `interactive authentication is required` | rc 0 |
| `90-keeper` **and** `91-noauth` | rc 0 | **rc 0**, with the `unknown setting` message on stderr | rc 0 |
| `90-keeper` **and** a file with a syntax error | **rc 0**, with the syntax error on stderr | **rc 0**, with the error on stderr | **rc 0**, with the error on stderr |
| `visudo -c` with the broken file present | rc 1 | rc 1 | rc 1 |

What the tests settle:

- The plain `NOPASSWD: ALL` rule works with all three programs (item 3.4). 
- On 26.04 the plain command `visudo` already is the sudo-rs parser. `visudo -cf` there checks what the active sudo will accept. `visudo-rs` is the same program under another name.
- A file name with a dot or a trailing `~` is ignored without any message, by classic sudo and by sudo-rs. Confirmed.
- Mode 0440 is the convention; 0644 also works.
- The text of the "no password" failure differs: `a password is required` (classic) and `interactive authentication is required` (sudo-rs). Jerry must test the exit status of `sudo -n true`, not the message.
- An error in one file under `/etc/sudoers.d/` does not disable sudo. All three programs print the error on stderr and keep using the rules that parse. The noise on stderr is the visible effect.
- `Defaults !authenticate` under sudo-rs: the line is reported and skipped. An account that relied on that line for passwordless sudo loses it and is asked for a password; accounts with a `NOPASSWD:` rule keep working.

**PAM** (**verified**, `etc/pam.d/` in the images):

- `sshd` on both releases: `@include common-auth`, `pam_nologin`, `common-account`, `pam_loginuid`, `pam_keyinit`, `common-session`, then `session optional pam_motd.so motd=/run/motd.dynamic` and `session optional pam_motd.so noupdate`, `pam_mail.so standard noenv`, `pam_limits`, `pam_env` (twice), `common-password`. There is no `pam_lastlog` line in `sshd` (sshd prints the last login itself: `printlastlog yes` in `sshd -T`). The only difference: 24.04 has `pam_env.so user_readenv=1 envfile=/etc/default/locale`, 26.04 has no `user_readenv=1`.
- `sudo`: `pam_limits`, `pam_env` (twice, `user_readenv=0`), `common-auth`, `common-account`, `common-session-noninteractive`. No `pam_motd`. `sudo-i` is the same with `common-session`.
- `login` (the console): has both `pam_motd` lines; 24.04 also has `session optional pam_lastlog.so`, 26.04 has not (that module is gone in PAM 1.7).
- `common-session`: `pam_umask`, `pam_unix`, `pam_systemd`. `common-auth`: `pam_unix.so nullok`, `pam_cap`. `common-password`: `pam_unix.so obscure yescrypt`. No `pam_pwquality`, no `pam_faillock`, no `pam_tmpdir`.

**`/etc/login.defs`, key values** (**verified**):

| key | 24.04 | 26.04 |
| --- | --- | --- |
| `UMASK` | `022` | not set in the file |
| `HOME_MODE` | `0750` | `0750` |
| `USERGROUPS_ENAB` | `yes` | `yes` |
| `PASS_MAX_DAYS` / `PASS_MIN_DAYS` / `PASS_WARN_AGE` | `99999` / `0` / `7` | same |
| `ENCRYPT_METHOD` | `SHA512` (PAM uses yescrypt for `passwd`; `chpasswd` follows login.defs unless told otherwise) | `YESCRYPT` |
| `UID_MIN` / `UID_MAX` | `1000` / `60000` | same |
| `LOGIN_RETRIES` / `LOGIN_TIMEOUT` | `5` / `60` | same |
| `FAILLOG_ENAB`, `SYSLOG_SU_ENAB`, `SYSLOG_SG_ENAB`, `SU_NAME`, `FTMP_FILE`, `TTYGROUP` | present | not in the file |
| `LOG_OK_LOGINS` | `no` | `no` |

On 26.04 `login.defs` is its own package (`login.defs`).

### Inferences
- Because home directories are created with `HOME_MODE 0750` on both releases, a new admin's home is not world-readable by default.
- With `USERGROUPS_ENAB yes` and `pam_umask`, the effective umask of a normal user is `002` on 24.04 (pam_umask relaxes the group bits when the user has a private group); the 26.04 file sets no `UMASK`, so pam_umask falls back to its own default. The real value should be read with `umask` on a booted system (topics 22 and 23).

### Gaps
- sudo was tested in a chroot with `su keeper -c …`, not over SSH. The PAM stack did run (the session lines were processed), but there was no systemd-logind.
- A syntax error in `/etc/sudoers` itself (not in a drop-in) was not tested.

## apt, unattended-upgrades, needrestart, reboot-required, Ubuntu Pro

### Takeaway
Automatic security updates are already on in all four images: `20auto-upgrades` sets both periodic switches to `"1"`, and `50unattended-upgrades` allows the release pocket, `-security` and the two ESM origins. Nothing reboots by itself (`Automatic-Reboot` is commented out, default false). needrestart restarts services automatically when it runs from the apt hook, on 24.04 and 26.04, but it is missing from the minimal images, and so is the script that sets `reboot-required` for non-kernel updates.

### Cited Findings

**Sources** (**verified**, `etc/apt/sources.list.d/ubuntu.sources`, deb822 format; `etc/apt/sources.list` has no active line; same in the minimal images):

```
Types: deb
URIs: http://archive.ubuntu.com/ubuntu/
Suites: noble noble-updates noble-backports        # 26.04: resolute resolute-updates resolute-backports
Components: main universe restricted multiverse
Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg

Types: deb
URIs: http://security.ubuntu.com/ubuntu/
Suites: noble-security                             # 26.04: resolute-security
Components: main universe restricted multiverse
Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg
```

- The URIs are plain `http://`. The security archive is present. `-backports` is enabled as a source. No `-proposed`.
- cloud-init can rewrite this file at first boot from its template (`apt` module, see the cloud-init section), so a provider image may show a mirror here.
- `etc/apt/preferences.d/` holds `ubuntu-pro-esm-apps` and `ubuntu-pro-esm-infra` (`Pin: release o=UbuntuESM`, `Pin-Priority: 510`). `etc/apt/keyrings/` is empty. `etc/apt/trusted.gpg.d/` holds the two Ubuntu keyrings.
- `apt-mark showhold` in the chroot prints nothing on both: no package is on hold.
- apt is 2.8.4 on 24.04 and 3.2.2 on 26.04.

**Files in `etc/apt/apt.conf.d/`** (**verified**): standard images: `01-vendor-ubuntu 01autoremove 10periodic 15update-stamp 20apt-esm-hook.conf 20archive 20auto-upgrades 20packagekit 20snapd.conf 50appstream 50command-not-found 50unattended-upgrades 70debconf 99needrestart 99update-notifier`. Minimal images: only `01-vendor-ubuntu 01autoremove 20apt-esm-hook.conf 20auto-upgrades 20snapd.conf 50unattended-upgrades 70debconf`.

**`20auto-upgrades`** (all four images, full text):

```
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
```

**`10periodic`** (standard images only, from `update-notifier-common`):

```
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Download-Upgradeable-Packages "0";
APT::Periodic::AutocleanInterval "0";
```

**`50unattended-upgrades`, active lines** (identical on 24.04 and 26.04, standard and minimal):

```
Unattended-Upgrade::Allowed-Origins {
	"${distro_id}:${distro_codename}";
	"${distro_id}:${distro_codename}-security";
	"${distro_id}ESMApps:${distro_codename}-apps-security";
	"${distro_id}ESM:${distro_codename}-infra-security";
};
Unattended-Upgrade::Package-Blacklist {
};
Unattended-Upgrade::DevRelease "auto";
```

Everything else in the file is commented out. The commented lines show these values: `AutoFixInterruptedDpkg "true"`, `MinimalSteps "true"`, `InstallOnShutdown "false"`, `Mail ""`, `MailReport "on-change"`, `Remove-Unused-Kernel-Packages "true"`, `Remove-New-Unused-Dependencies "true"`, `Remove-Unused-Dependencies "false"`, `Automatic-Reboot "false"`, `Automatic-Reboot-WithUsers "true"`, `Automatic-Reboot-Time "02:00"`, `Acquire::http::Dl-Limit "70"`, `SyslogEnable "false"`, `OnlyOnACPower "true"`, `Skip-Updates-On-Metered-Connections "true"`, `Allow-downgrade "false"`, `Allow-APT-Mark-Fallback "true"`. 26.04 adds `Postpone-For-Days "0"` and `Postpone-Wait-Time "300"`. `-updates`, `-proposed` and `-backports` are commented out in the origins list.

**`apt-config dump`** (**lab-tested**, in the chroot of each standard image; same on both):

```
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Download-Upgradeable-Packages "0";
APT::Periodic::AutocleanInterval "0";
APT::Periodic::Unattended-Upgrade "1";
Unattended-Upgrade::Allowed-Origins:: "${distro_id}:${distro_codename}";
Unattended-Upgrade::Allowed-Origins:: "${distro_id}:${distro_codename}-security";
Unattended-Upgrade::Allowed-Origins:: "${distro_id}ESMApps:${distro_codename}-apps-security";
Unattended-Upgrade::Allowed-Origins:: "${distro_id}ESM:${distro_codename}-infra-security";
Unattended-Upgrade::DevRelease "auto";
APT::Install-Recommends "1";
APT::NeverAutoRemove:: "^firmware-linux.*"; "^linux-firmware$"; "^linux-image-[a-z0-9]*$"; "^linux-image-[a-z0-9]*-[a-z0-9]*$";
DPkg::Post-Invoke:: "test -x /usr/lib/needrestart/apt-pinvoke && /usr/lib/needrestart/apt-pinvoke -m u || true";
```

`unattended-upgrade --dry-run --debug` in the chroot printed `Allowed origins are: o=Ubuntu,a=noble, o=Ubuntu,a=noble-security, o=UbuntuESMApps,a=noble-apps-security, o=UbuntuESM,a=noble-infra-security` (and the same with `resolute`). It also prints the debug line "Running on the development release" on both released images; that line comes from the `DevRelease "auto"` code path and is not an error.

Other apt settings in the image: `APT::Archives::MaxAge "30"`, `MinAge "2"`, `MaxSize "500"` (`20archive`), `Acquire::Changelogs::AlwaysOnline "true"` and `Acquire::http::User-Agent-Non-Interactive "true"` (`01-vendor-ubuntu`).

**Timers** (**verified**, `usr/lib/systemd/system/`, identical on both releases):

- `apt-daily.timer`: `OnCalendar=*-*-* 6,18:00`, `RandomizedDelaySec=12h`, `Persistent=true`. Service: `apt.systemd.daily update`.
- `apt-daily-upgrade.timer`: `OnCalendar=*-*-* 6:00`, `RandomizedDelaySec=60m`, `Persistent=true`, `After=apt-daily.timer`. Service: `apt.systemd.daily install`, `KillMode=process`, `TimeoutStopSec=900`.
- Both services have `ConditionACPower=true` and `ExecStartPre=-/usr/lib/apt/apt-helper wait-online`.
- `unattended-upgrades.service` is `unattended-upgrade-shutdown --wait-for-signal` (the shutdown helper), `TimeoutStopSec=1800`.

**needrestart** (**verified**; standard images only):

- 3.6-7ubuntu4.6 on 24.04, 3.11-1ubuntu2.26.04.1 on 26.04.
- `etc/needrestart/needrestart.conf`: `$nrconf{restart}` is commented out (`#$nrconf{restart} = 'i';`). The comment above it says: "UBUNTU: the default restart mode when running as part of the APT hook is 'a', unless a specific UI is configured". `kernelhints` and `ucodehints` are commented out too. `etc/needrestart/conf.d/` holds only a README.
- The hook is `etc/apt/apt.conf.d/99needrestart`: `DPkg::Post-Invoke {"test -x /usr/lib/needrestart/apt-pinvoke && /usr/lib/needrestart/apt-pinvoke -m u || true"; };`
- The code in `/usr/sbin/needrestart` (24.04, lines 214 to 272): with `-m u` it clears the restart mode, then: if the admin set `$nrconf{restart}`, it prints "Disabling Ubuntu mode, explicit restart mode configured" and uses that; else if a UI is set, restart mode `'i'`; else restart mode `'a'`. `NEEDRESTART_MODE` in the environment is read as well.
- The built-in list `override_rc` keeps needrestart from restarting, among others, `dbus`, display managers, `network*`, `NetworkManager`, `ModemManager`, `openvpn`, `getty@`, `user@`.

**Who writes `/run/reboot-required`** (**verified** by searching the images):

- `/etc/kernel/postinst.d/unattended-upgrades` (package `unattended-upgrades`, all four images): `touch /var/run/reboot-required` and adds the package name to `/var/run/reboot-required.pkgs` when a kernel is installed. It skips this when Livepatch reports that no reboot is needed.
- `/usr/share/update-notifier/notify-reboot-required` (package `update-notifier-common`, standard images only), also linked as `/etc/kernel/postinst.d/update-notifier`. The postinst scripts that mention `reboot-required` are `libc6`, `dbus`, `libpam0g`, plus `apparmor` on 24.04 and `polkitd` on 26.04.
- So on a minimal image only a kernel install sets the flag. A glibc update does not.

**Ubuntu Pro client** (**verified**): `ubuntu-pro-client` 38. `etc/ubuntu-advantage/uaclient.conf` holds `contract_url: https://contracts.canonical.com` and `log_level: debug`. `var/lib/ubuntu-advantage/` is empty (not attached). `ua-timer.timer` has `ConditionPathExists=/var/lib/ubuntu-advantage/private/machine-token.json`, so it does nothing until the machine is attached. `20apt-esm-hook.conf` starts `apt-news.service` and `esm-cache.service` on every `apt update` and runs `apt-esm-json-hook` on `apt upgrade`. `pro status` in the chroot tried to reach `contracts.canonical.com` (no network there).

**Release upgrades**: `etc/update-manager/release-upgrades` says `Prompt=lts` on both.

**MOTD news**: `etc/default/motd-news` says `ENABLED=1`, `URLS="https://motd.ubuntu.com"`; `motd-news.timer` fires at 00:00 and 12:00 with up to 12 h random delay.

- Late additions, same sources: `usr/bin/apt-key` exists on 24.04 and is gone on 26.04 (**verified**). The default of `Unattended-Upgrade::Automatic-Reboot-Time` is `"now"` in the code of `usr/bin/unattended-upgrade` on both (**verified**). `usr/lib/apt/apt.systemd.daily` (lines 450 to 454 on both) touches `/var/lib/apt/periodic/update-stamp` only when `apt-get update` returned success (**verified**). `/var/lib/apt/periodic/update-success-stamp` comes from `etc/apt/apt.conf.d/15update-stamp` (`APT::Update::Post-Invoke-Success`), a file of `update-notifier-common`; the minimal images do not have it (**verified**).
- `pro --help` lists `cves`, `cve`, `fix` and `security-status` on both; `pro cves` takes `--fixable` and `--unfixable` (**lab-tested**, ubuntu-pro-client 38).
- With package lists fetched on 2026-12-22 (lab artefact): `fail2ban` 1.0.2-3ubuntu0.1 from `noble-updates/universe` and 1.1.0-9 from `resolute/universe`; `msmtp` 1.8.24-1build2 and 1.8.32-1 from `universe`; `crowdsec` 1.4.6-6ubuntu0.24.04.2 from `noble-updates/universe` and `noble-security/universe`, and 1.4.6-10.1 from `resolute/universe` (**lab-tested**, `apt-cache policy`).

### Inferences
- With the image defaults a security fix is installed within about a day (the two timers), services are restarted by needrestart on the standard images, and the kernel waits for a manual reboot.
- On a minimal image Jerry has to install `needrestart` and `update-notifier-common` if it wants the same behaviour as on a standard image.
- `AutocleanInterval` is `"0"` in the image (`10periodic`). Round 1's `20auto-upgrades` with `AutocleanInterval "7"` takes effect because `20…` sorts after `10…` (tested in the validation section).

### Gaps
- No update run was executed (no network in the chroot). Topics 22 and 23 run real upgrades.

## Kernel, sysctl and modules

### Takeaway
Ubuntu 26.04 has **no `/etc/sysctl.conf`** and no `99-sysctl.conf` link: every default moved to `/usr/lib/sysctl.d/`, and `/etc/sysctl.d/` holds only the cloud image's `99-cloudimg-ipv6.conf`. On 24.04 the defaults still sit in `/etc/sysctl.d/10-*.conf` and `/etc/sysctl.conf` is read last. Both kernels build BBR, fq, conntrack, nf_tables and the `recent` match as modules; the default congestion control is cubic and Ubuntu's sysctl file asks for `fq_codel`. zswap is compiled in and off.

### Cited Findings

**sysctl files and their active lines** (**verified**; the order is what `systemd-sysctl --cat-config` and `sysctl --system --dry-run` printed in a chroot of each image, **lab-tested**).

24.04 (kernel 6.8.0-155-generic, procps-ng 4.0.4, systemd 255), in load order:

| file | package | active lines |
| --- | --- | --- |
| `/usr/lib/sysctl.d/10-apparmor.conf` | apparmor | `kernel.apparmor_restrict_unprivileged_userns = 1` |
| `/etc/sysctl.d/10-bufferbloat.conf` | procps | `-net.core.default_qdisc = fq_codel` |
| `/etc/sysctl.d/10-console-messages.conf` | procps | `kernel.printk = 4 4 1 7` |
| `/etc/sysctl.d/10-ipv6-privacy.conf` | procps | `net.ipv6.conf.all.use_tempaddr = 2`, `net.ipv6.conf.default.use_tempaddr = 2` |
| `/etc/sysctl.d/10-kernel-hardening.conf` | procps | `kernel.kptr_restrict = 1` |
| `/etc/sysctl.d/10-magic-sysrq.conf` | procps | `kernel.sysrq = 176` |
| `/etc/sysctl.d/10-map-count.conf` | procps | `vm.max_map_count=1048576` |
| `/etc/sysctl.d/10-network-security.conf` | procps | `net.ipv4.conf.default.rp_filter=2`, `net.ipv4.conf.all.rp_filter=2` |
| `/etc/sysctl.d/10-ptrace.conf` | procps | `kernel.yama.ptrace_scope = 1` |
| `/etc/sysctl.d/10-zeropage.conf` | procps | `vm.mmap_min_addr = 65536` |
| `/usr/lib/sysctl.d/50-pid-max.conf` | systemd | `kernel.pid_max = 4194304` |
| `/etc/sysctl.d/99-cloudimg-ipv6.conf` | (image build, no package) | `net.ipv6.conf.all.use_tempaddr = 0`, `net.ipv6.conf.default.use_tempaddr = 0` |
| `/usr/lib/sysctl.d/99-protect-links.conf` | procps | `fs.protected_fifos = 1`, `fs.protected_hardlinks = 1`, `fs.protected_regular = 2`, `fs.protected_symlinks = 1` |
| `/etc/sysctl.d/99-sysctl.conf` → `../sysctl.conf` | procps | `/etc/sysctl.conf` exists (2209 bytes) and has **no active line**, only comments |

26.04 (kernel 7.0.0-48-generic, procps-ng 4.0.4, systemd 259), in load order:

| file | package | active lines |
| --- | --- | --- |
| `/usr/lib/sysctl.d/10-apparmor.conf` | apparmor | `kernel.apparmor_restrict_unprivileged_userns = 1`, `kernel.apparmor_restrict_unprivileged_unconfined = 1` |
| `/usr/lib/sysctl.d/10-coredump-debian.conf` | systemd | `kernel.core_pattern=core` |
| `/usr/lib/sysctl.d/50-default.conf` | linux-sysctl-defaults | `kernel.sysrq = 0x01b6`, `kernel.core_uses_pid = 1`, `net.ipv4.conf.default.rp_filter = 2`, `net.ipv4.conf.*.rp_filter = 2`, `-net.ipv4.conf.all.rp_filter`, `net.ipv4.conf.default.accept_source_route = 0`, `net.ipv4.conf.*.accept_source_route = 0`, `-net.ipv4.conf.all.accept_source_route`, `net.ipv4.conf.default.promote_secondaries = 1`, `net.ipv4.conf.*.promote_secondaries = 1`, `-net.ipv4.conf.all.promote_secondaries`, `-net.ipv4.ping_group_range = 0 2147483647`, `-net.core.default_qdisc = fq_codel`, `fs.protected_hardlinks = 1`, `fs.protected_symlinks = 1`, `fs.protected_regular = 2`, `fs.protected_fifos = 1`, `vm.max_map_count = 1048576` |
| `/usr/lib/sysctl.d/50-pid-max.conf` | systemd | `kernel.pid_max = 4194304` |
| `/usr/lib/sysctl.d/55-bufferbloat.conf` | procps | `-net.core.default_qdisc = fq_codel` |
| `/usr/lib/sysctl.d/55-console-messages.conf` | procps | `kernel.printk = 4 4 1 7` |
| `/usr/lib/sysctl.d/55-ipv6-privacy.conf` | procps | `net.ipv6.conf.all.use_tempaddr = 2`, `net.ipv6.conf.default.use_tempaddr = 2` |
| `/usr/lib/sysctl.d/55-kernel-hardening.conf` | procps | `kernel.kptr_restrict = 1` |
| `/usr/lib/sysctl.d/55-magic-sysrq.conf` | procps | `kernel.sysrq = 176` |
| `/usr/lib/sysctl.d/55-map-count.conf` | procps | `vm.max_map_count=1048576` |
| `/usr/lib/sysctl.d/55-network-security.conf` | procps | `net.ipv4.conf.default.rp_filter=2`, `net.ipv4.conf.all.rp_filter=2` |
| `/usr/lib/sysctl.d/55-ptrace.conf` | procps | `kernel.yama.ptrace_scope = 1` |
| `/usr/lib/sysctl.d/55-zeropage.conf` | procps | `vm.mmap_min_addr = 65536` |
| `/etc/sysctl.d/99-cloudimg-ipv6.conf` | (image build) | `net.ipv6.conf.all.use_tempaddr = 0`, `net.ipv6.conf.default.use_tempaddr = 0` |

- On 26.04 `/etc/sysctl.conf` does not exist, and nothing links to it. **Lab-tested**: with a hand-made `/etc/sysctl.conf` in the 26.04 chroot, `sysctl --system --dry-run` still lists "Applying /etc/sysctl.conf ..." as the last file, but `systemd-sysctl --cat-config` (what runs at boot) does not include it. So on 26.04 a setting written to `/etc/sysctl.conf` works after `sysctl --system` or `sysctl -p` and is lost at the next boot. This is the same trap round 1 describes for Debian 13.
- On 24.04 a file must sort after `99-sysctl.conf` to beat `/etc/sysctl.conf`. Round 1's name `99-zz-proxy-network.conf` does. A name like `60-memory.conf` is read before `99-*` and loses to any later file that sets the same key (none does in the image).
- Values that Part A wants and that the image already sets: `rp_filter = 2` (both), `kptr_restrict = 1` (both), `ptrace_scope = 1` (both), the four `fs.protected_*` (both), `accept_source_route = 0` (26.04 by file; on 24.04 it is the kernel default and no file sets it).
- Not set by any file in either image: `net.ipv4.tcp_congestion_control`, `net.ipv4.ip_forward`, `net.ipv4.tcp_mtu_probing`, `vm.swappiness`, `net.netfilter.nf_conntrack_max`, `kernel.panic`, `fs.suid_dumpable`, `kernel.dmesg_restrict` (the kernel config sets `SECURITY_DMESG_RESTRICT=y`), `accept_redirects`, `send_redirects`, `log_martians`, `tcp_syncookies`, `kernel.unprivileged_bpf_disabled` (the kernel config sets `BPF_UNPRIV_DEFAULT_OFF=y`).
- The cloud image turns IPv6 privacy addresses off again (`use_tempaddr = 0` in `99-cloudimg-ipv6.conf`).
- `--dry-run` of procps 4.0.4 does not write. **Lab-tested** in a private network namespace: `sysctl --dry-run -w net.ipv4.ip_forward=1` printed the value and the key stayed `0`.

**Module load lists** (**verified**): `etc/modules` is empty; `etc/modules-load.d/modules.conf` is a link to it. `usr/lib/modules-load.d/` has `fwupd-i2c.conf` (`i2c_dev`), `fwupd-msr.conf` (`msr`), and on 24.04 `multipath.conf` (`dm-multipath`). Nothing loads `tcp_bbr`, `sch_fq` or `nf_conntrack`.

**modprobe.d** (**verified**):

- `etc/modprobe.d/blacklist-rare-network.conf` (both): `alias net-pf-3 off`, `net-pf-6`, `net-pf-9`, `net-pf-11`, `net-pf-12`, `net-pf-19`, `net-pf-21`, `net-pf-36` (address families 3 AX.25, 6 NET/ROM, 9 X.25, 11 ROSE, 12 DECnet, 19 Econet, 21 RDS, 36 IEEE 802.15.4; the family names are own knowledge). So RDS cannot auto-load already. DCCP, SCTP, TIPC, ATM and CAN are not covered.
- `etc/modprobe.d/disable-algif_aead.conf` (24.04 only): `install algif_aead /bin/false`.
- `etc/modprobe.d/blacklist.conf`, `blacklist-firewire.conf`, `blacklist-framebuffer.conf`, `blacklist-ath_pci.conf`, `iwlwifi.conf`, `mdadm.conf` (`options md_mod start_ro=1`).
- `usr/lib/modprobe.d/blacklist_linux_<version>-generic.conf` (67 entries on 24.04, 71 on 26.04) blacklists the watchdog drivers, including `i6300esb`, `iTCO_wdt`, `ib700wdt`, `softdog` and `wdat_wdt`. A blacklisted module does not load by itself; `modprobe <name>` by hand still works.

**Kernel build config** (**verified**, `/boot/config-6.8.0-155-generic` and `/boot/config-7.0.0-48-generic` on the `/boot` partition of each disk image):

| option | 24.04 (6.8.0-155-generic) | 26.04 (7.0.0-48-generic) |
| --- | --- | --- |
| `CONFIG_TCP_CONG_BBR` | `m` (module `tcp_bbr`) | `m` |
| `CONFIG_TCP_CONG_CUBIC` / `CONFIG_DEFAULT_TCP_CONG` | `y` / `"cubic"` | `y` / `"cubic"` |
| `CONFIG_NET_SCH_FQ` | `m` | `m` |
| `CONFIG_NET_SCH_FQ_CODEL` | `m` | `m` |
| `CONFIG_NET_SCH_CAKE` | `m` | `m` |
| `CONFIG_NET_SCH_DEFAULT` | not set (kernel default `pfifo_fast`; the sysctl file then asks for `fq_codel`) | not set |
| `CONFIG_NF_CONNTRACK` | `m` | `m` |
| `CONFIG_NETFILTER_XT_MATCH_RECENT` (used by `ufw limit`) | `m` | `m` |
| `CONFIG_NETFILTER_XT_MATCH_CONNTRACK`, `..._HASHLIMIT` | `m`, `m` | `m`, `m` |
| `CONFIG_NF_TABLES` / `CONFIG_NF_TABLES_INET` | `m` / `y` | `m` / `y` |
| `CONFIG_NFT_CT`, `CONFIG_NFT_LIMIT`, `CONFIG_NFT_COMPAT` | `m` | `m` |
| `CONFIG_IP_NF_IPTABLES`, `CONFIG_IP6_NF_IPTABLES` | `m`, `m` | `m`, `m`, plus `CONFIG_IP_NF_IPTABLES_LEGACY=m` |
| `CONFIG_ZSWAP` / `CONFIG_ZSWAP_DEFAULT_ON` | `y` / not set (off) | `y` / not set (off) |
| `CONFIG_ZSWAP_COMPRESSOR_DEFAULT` / `..._ZPOOL_DEFAULT` | `"lzo"` / `"zbud"` | `"lzo"` / (option gone) |
| `CONFIG_ZSWAP_SHRINKER_DEFAULT_ON` | `y` | `y` |
| `CONFIG_ZRAM` | `m` (`lzo-rle`) | `m` (`lzo-rle`) |
| `CONFIG_LSM` | `"landlock,lockdown,yama,integrity,apparmor"` | `"landlock,lockdown,yama,integrity,apparmor,bpf"` |
| `CONFIG_SECURITY_LOCKDOWN_LSM` / `..._EARLY` | `y` / `y` | `y` / `y` |
| `CONFIG_LOCK_DOWN_KERNEL_FORCE_NONE` | `y` (no forced lockdown) | `y` |
| `CONFIG_KEXEC`, `CONFIG_KEXEC_FILE`, `CONFIG_KEXEC_SIG`, `CONFIG_CRASH_DUMP` | all `y` | all `y` |
| `CONFIG_SECURITY_APPARMOR`, `CONFIG_DEFAULT_SECURITY_APPARMOR`, `CONFIG_SECURITY_YAMA`, `CONFIG_SECURITY_LANDLOCK` | `y` | `y` |
| `CONFIG_SECURITY_SELINUX` | `y` (built, not in the LSM list) | `y` |
| `CONFIG_SECURITY_DMESG_RESTRICT` | `y` | `y` |
| `CONFIG_BPF_UNPRIV_DEFAULT_OFF`, `CONFIG_BPF_JIT_ALWAYS_ON` | `y`, `y` | `y`, `y` |
| `CONFIG_USER_NS` | `y` | `y` |
| `CONFIG_MODULE_SIG` / `CONFIG_MODULE_SIG_FORCE` | `y` / not set | `y` / not set |
| `CONFIG_IP_DCCP` | `m` | **not in the config** (DCCP is gone from this kernel) |
| `CONFIG_IP_SCTP`, `CONFIG_RDS`, `CONFIG_TIPC`, `CONFIG_ATM`, `CONFIG_CAN` | `m` | `m` |
| `CONFIG_MPTCP`, `CONFIG_TCP_MD5SIG`, `CONFIG_IPV6` | `y` | `y` |
| `CONFIG_TLS`, `CONFIG_WIREGUARD`, `CONFIG_VSOCKETS`, `CONFIG_VIRTIO_VSOCKETS`, `CONFIG_OVERLAY_FS` | `m` | `m` |
| `CONFIG_TUN`, `CONFIG_SQUASHFS`, `CONFIG_TMPFS` | `y` | `y` |
| `CONFIG_WATCHDOG` / `CONFIG_SOFT_WATCHDOG`, `CONFIG_I6300ESB_WDT`, `CONFIG_ITCO_WDT` | `y` / `m` (blacklisted, see above) | same |
| `CONFIG_PANIC_TIMEOUT` / `CONFIG_PANIC_ON_OOPS` | `0` / not set | `0` / not set |
| `CONFIG_HZ` | `1000` | `1000` |
| `CONFIG_PREEMPT_DYNAMIC` | `y` (`PREEMPT_VOLUNTARY=y`) | `y` |
| `CONFIG_TRANSPARENT_HUGEPAGE_MADVISE` | `y` | `y` |
| `CONFIG_LRU_GEN_ENABLED` (MGLRU) | `y` | `y` |
| `CONFIG_PSI` | `y`, not disabled by default | same |
| `CONFIG_INIT_ON_ALLOC_DEFAULT_ON` | `y` | `y` |
| `CONFIG_STRICT_DEVMEM` | `y` | `y` |
| `CONFIG_DEFAULT_MMAP_MIN_ADDR` | `65536` | `65536` |
| `CONFIG_IKCONFIG` | not set (no `/proc/config.gz`; read `/boot/config-$(uname -r)`) | not set |

- ufw has its own sysctl file (**verified**, same on both standard images): `etc/default/ufw` line 35 says `IPT_SYSCTL=/etc/ufw/sysctl.conf`, and `usr/lib/ufw/ufw-init-functions` line 387 runs `sysctl -e -q -p $IPT_SYSCTL` in the start function. Active lines of `etc/ufw/sysctl.conf`: `net/ipv4/conf/all/accept_redirects=0`, `net/ipv4/conf/default/accept_redirects=0`, `net/ipv6/conf/all/accept_redirects=0`, `net/ipv6/conf/default/accept_redirects=0`, `net/ipv4/icmp_echo_ignore_broadcasts=1`, `net/ipv4/icmp_ignore_bogus_error_responses=1`, `net/ipv4/icmp_echo_ignore_all=0`, `net/ipv4/conf/all/log_martians=0`, `net/ipv4/conf/default/log_martians=0`. `ufw.service` has `DefaultDependencies=no`, `After=local-fs.target` and `Before=network-pre.target`; it has no ordering against `systemd-sysctl.service`. So at boot the order of the two is not fixed, and after every `ufw reload` ufw's values are the last ones written. Not run live.

### Inferences
- BBR needs `modprobe tcp_bbr` (or a modules-load.d file) on both releases, as round 1 says. `sch_fq` is a module too and loads when a qdisc of that type is first created.
- Blacklisting `dccp` on 26.04 does nothing useful: the kernel has no DCCP. An `install dccp /bin/false` line is harmless there.
- A softdog or i6300esb watchdog (checklist 9.24) needs an explicit `modprobe`, because Ubuntu blacklists every watchdog driver.

### Gaps
- Runtime values (`sysctl -a`) can only be read on a booted system. Kernel defaults for keys that no file sets were not measured here.
- The minimal images use the same kernel package version; their `/boot/config` was not read (the root tarball has no kernel).

## Logging, disk, boot loader, swap, crash dumps

### Takeaway
The journal is already persistent on both releases (`/var/log/journal` exists in the image), with no size limit set. The standard images also run rsyslog, so every message is stored twice; the minimal images have the journal only. There is no swap, no kdump and no `crashkernel=` on either release, and no systemd-oomd. `/tmp` is on disk on 24.04 and a tmpfs (`nosuid,nodev,size=50%`) on 26.04.

### Cited Findings

**journald** (**verified**):

- `etc/systemd/journald.conf` has no active setting on either release (only `[Journal]`). The commented defaults read `#Storage=auto` on 24.04 and `#Storage=persistent` on 26.04; `#SystemMaxUse=`, `#SystemKeepFree=`, `#MaxRetentionSec=` are empty; `#Compress=yes`; `#RateLimitIntervalSec=30s`, `#RateLimitBurst=10000`; `#MaxFileSec=1month`.
- `var/log/journal/` exists in all four images (mode `drwxr-sr-x+`, group `systemd-journal`). With `Storage=auto` that directory is what makes the journal persistent. So the journal survives reboots on a fresh server of either release.
- No `journald.conf.d` under `etc`. One vendor drop-in exists in all four images: `usr/lib/systemd/journald.conf.d/syslog.conf` with `ForwardToSyslog=yes` (it belongs to the `systemd` package, checked with `dpkg-query -S`). On the minimal images nothing listens on the syslog socket, so the setting has no effect there.
- `etc/machine-id` is an empty file in the image (it is filled at first boot).

**rsyslog** (**verified**; standard images only; 8.2312.0 on 24.04, 8.2512.0 on 26.04; same config on both):

- `etc/rsyslog.conf`: `imuxsock`, `imklog`, `$RepeatedMsgReduction on`, files owned by `syslog:adm` mode 0640, `$PrivDropToUser syslog`, `$IncludeConfig /etc/rsyslog.d/*.conf`. No network input module is loaded.
- `etc/rsyslog.d/50-default.conf`: `auth,authpriv.*` to `/var/log/auth.log`; everything else to `/var/log/syslog`; `kern.*` to `/var/log/kern.log`; `mail.*` to `/var/log/mail.log` and `mail.err`; `*.emerg` to all users.
- `20-ufw.conf`: messages containing `[UFW ` also go to `/var/log/ufw.log`. `21-cloudinit.conf`: cloud-init's syslog lines go to `/var/log/cloud-init.log`.

**logrotate** (**verified**; standard images only): `logrotate.conf` says `weekly`, `su root adm`, `rotate 4`, `create`. `etc/logrotate.d/` has `alternatives apport apt bootlog btmp cloud-init dpkg rsyslog ubuntu-pro-client ufw unattended-upgrades wtmp` (26.04 adds `chrony`, `dracut-core`, and names the cloud-init file `cloud-init-base`). The rsyslog rule covers `/var/log/syslog`, `mail.log`, `kern.log`, `auth.log`, `user.log`, `cron.log`: `rotate 4`, `weekly`, `compress`, `delaycompress`. `logrotate.timer` runs `daily` (`AccuracySec=1h` on 24.04, `RandomizedDelaySec=1h` on 26.04).

**`/var/log` in the image**: `alternatives.log`, `apt/`, `btmp`, `dist-upgrade/`, `dpkg.log`, `journal/`, `landscape/`, `lastlog`, `sysstat/`, `unattended-upgrades/`, `wtmp`.

**`/etc/fstab`** (**verified**, same on both standard images):

```
LABEL=cloudimg-rootfs	/	 ext4	discard,commit=30,errors=remount-ro	0 1
LABEL=BOOT	/boot	ext4	defaults	0 2
LABEL=UEFI	/boot/efi	vfat	umask=0077	0 1
```

- No swap line, no swap file in the image. One root partition (the image has partitions 1 root, 14 BIOS boot, 15 EFI, and a separate `/boot`: number 16 on 24.04, 13 on 26.04).
- The root file system is mounted with `discard`, and `fstrim.timer` is enabled as well.

**`/tmp` and `/var/tmp`** (**verified**):

| | 24.04 | 26.04 |
| --- | --- | --- |
| `tmp.mount` | only an example in `usr/share/systemd/tmp.mount`; not active, `/tmp` is on the root disk | `usr/lib/systemd/system/tmp.mount`, pulled in by `local-fs.target.wants`: tmpfs with `mode=1777,strictatime,nosuid,nodev,size=50%,nr_inodes=1m` |
| `usr/lib/tmpfiles.d/tmp.conf` | `D /tmp 1777 root root 30d` (emptied at boot, files older than 30 days removed daily) | `q /tmp 1777 root root 10d` and `q /var/tmp 1777 root root 30d` |
| `/var/tmp` cleaning | no rule: files stay for ever | files older than 30 days are removed |
| cleaning timer | `systemd-tmpfiles-clean.timer`: `OnBootSec=15min`, `OnUnitActiveSec=1d` | same |

**GRUB** (**verified**, same on both): `etc/default/grub` has `GRUB_DEFAULT=0`, `GRUB_TIMEOUT_STYLE=hidden`, `GRUB_TIMEOUT=0`, `GRUB_CMDLINE_LINUX_DEFAULT="quiet splash"`, `GRUB_CMDLINE_LINUX=""`. The cloud image overrides it in `etc/default/grub.d/50-cloudimg-settings.cfg`: `GRUB_RECORDFAIL_TIMEOUT=0`, `GRUB_TIMEOUT=0`, `GRUB_CMDLINE_LINUX_DEFAULT="console=tty1 console=ttyS0"`, `GRUB_TERMINAL=console`. That is the only file in `grub.d`. The kernel line in `/boot/grub/grub.cfg` is `root=LABEL=cloudimg-rootfs ro  console=tty1 console=ttyS0`.

**kdump and crashkernel** (**verified**): `kdump-tools`, `kexec-tools`, `makedumpfile` and `linux-crashdump` are not installed in any of the four images. There is no `etc/default/kdump-tools`, no `kdump-tools.cfg` in `grub.d`, and no `crashkernel=` on the kernel command line. `/var/crash` exists and is empty (it belongs to apport). The kernel itself is built with `KEXEC` and `CRASH_DUMP`.

**systemd-oomd**: not installed in any image. **systemd-coredump**: not installed (apport handles core dumps, see the security section).

**systemd manager defaults** (`etc/systemd/system.conf`, all commented): `#DefaultLimitNOFILE=1024:524288`, `#DefaultTasksMax=15%`, `#DefaultTimeoutStopSec=90s`, `#DefaultOOMPolicy=stop`, `#CtrlAltDelBurstAction=reboot-force`, `#RuntimeWatchdogSec=off`, `#DefaultLimitCORE=`. 26.04 adds a vendor drop-in `usr/lib/systemd/system.conf.d/10-coredump-debian.conf` (content in the security section).

### Inferences
- Round 1's item 5.10 ("journald persistent") is already true on Ubuntu. What Jerry adds is only the size cap (`SystemMaxUse=`). Without a cap journald uses up to 10% of the file system, at most 4 GB (systemd's documented default; own knowledge, not re-read here).
- On a standard image the same log line lands in the journal and in `/var/log/syslog` or `auth.log`. fail2ban with `backend = systemd` reads the journal, so it works on minimal images too.
- On 26.04 files in `/tmp` use RAM (up to half of it). On a 1 GB server a large download to `/tmp` can exhaust memory; use `/var/tmp` for big files.

### Gaps
- Whether a provider adds swap or changes fstab is outside the image.

## cloud-init

### Takeaway
cloud-init is version 26.2 on all four images, with the same `cloud.cfg`: default user `ubuntu` with `NOPASSWD:ALL` sudo and a locked password, `disable_root: true`, `preserve_hostname: false`. The image itself sets neither `ssh_pwauth` nor `manage_etc_hosts`. `cloud.cfg.d` holds only the logging file and the datasource list.

### Cited Findings

**Version** (**lab-tested**, `cloud-init --version` in the chroot): `26.2-0ubuntu1~24.04.3` on 24.04 and `26.2-0ubuntu1~26.04.3` on 26.04. On 26.04 the code is in the package `cloud-init-base`.

**`/etc/cloud/cloud.cfg`, active content** (**verified**; the module lists are identical on 24.04 and 26.04):

```yaml
users:
  - default
disable_root: true
preserve_hostname: false
cloud_init_modules:   [seed_random, bootcmd, write_files, growpart, resizefs, disk_setup, mounts,
                       set_hostname, update_hostname, update_etc_hosts, ca_certs, rsyslog,
                       users_groups, ssh, set_passwords]
cloud_config_modules: [wireguard, snap, ubuntu_autoinstall, ssh_import_id, keyboard, locale, grub_dpkg,
                       apt_pipelining, apt_configure, ubuntu_pro, ntp, timezone, disable_ec2_metadata,
                       runcmd, byobu]
cloud_final_modules:  [package_update_upgrade_install, fan, landscape, lxd, ubuntu_drivers,
                       write_files_deferred, puppet, chef, ansible, mcollective, salt_minion, reset_rmc,
                       scripts_vendor, scripts_per_once, scripts_per_boot, scripts_per_instance,
                       scripts_user, ssh_authkey_fingerprints, keys_to_console, install_hotplug,
                       phone_home, final_message, power_state_change]
system_info:
  distro: ubuntu
  default_user:
    name: ubuntu
    lock_passwd: True
    gecos: Ubuntu
    groups: [adm, cdrom, dip, lxd, sudo]
    sudo: ["ALL=(ALL) NOPASSWD:ALL"]
    shell: /bin/bash
  network:
    dhcp_client_priority: [dhcpcd, dhclient, udhcpc]
    renderers: ['netplan', 'eni', 'sysconfig']
    activators: ['netplan', 'eni', 'network-manager', 'networkd']
  ntp_client: auto
  package_mirrors:   # failsafe primary http://archive.ubuntu.com/ubuntu, security http://security.ubuntu.com/ubuntu
  ssh_svcname: ssh
```

(The lists are written one item per line in the real file; they are folded here to save space.)

- Not present as keys in `cloud.cfg`: `ssh_pwauth`, `manage_etc_hosts`, `ssh_deletekeys`, `ssh_genkeytypes`, `apt`, `package_update`, `package_upgrade`. Their behaviour comes from the code defaults or from the provider's user-data.
- Code defaults read in the image (`usr/lib/python3/dist-packages/cloudinit/`, both releases): `cc_ssh.py` line 38 `GENERATE_KEY_NAMES = ["rsa", "ecdsa", "ed25519"]`; line 100 `if cfg.get("ssh_deletekeys", True):` (host keys are deleted and regenerated for a new instance unless set to false); `ssh_util.py` line 565 writes `sshd_config.d/50-cloud-init.conf`; `distros/__init__.py` line 135 `ci_sudoers_fn = "/etc/sudoers.d/90-cloud-init-users"`; `ssh_util.py` line 60 `DISABLE_USER_OPTS` is the `no-port-forwarding,no-agent-forwarding,no-X11-forwarding,command="echo 'Please login as the user …'` prefix that `disable_root: true` puts in front of root's keys.
- `cloud-init clean` removes `/etc/ssh/sshd_config.d/50-cloud-init.conf` among others (`cmd/clean.py` line 42).

**`/etc/cloud/cloud.cfg.d/`** (**verified**, same on all four): `05_logging.cfg` (log to `/var/log/cloud-init.log`, command output to `/var/log/cloud-init-output.log`), `90_dpkg.cfg`, `README`. `90_dpkg.cfg`:

```
datasource_list: [ NoCloud, ConfigDrive, OpenNebula, DigitalOcean, Azure, AltCloud, VMware, OVF, MAAS, GCE, OpenStack, CloudSigma, SmartOS, Bigstep, Scaleway, AliYun, Ec2, CloudStack, Hetzner, IBMCloud, Oracle, Exoscale, RbxCloud, UpCloud, Vultr, LXD, NWCS, Akamai, WSL, CloudCIX, None ]
```

There is no `99-installer.cfg`, no `90-installer-network.cfg` and no `curtin` file: those belong to ISO installs, not to the cloud image.

**Other state** (**verified**): `/var/lib/cloud/` does not exist in the image (cloud-init has never run). `/etc/cloud/cloud-init.disabled` does not exist. `etc/cloud/` holds `build.info`, `clean.d/`, `cloud.cfg`, `cloud.cfg.d/`, `templates/`. 26.04 ships only the Ubuntu templates (`chrony.conf.ubuntu.tmpl`, `hosts.debian.tmpl`, `ntp.conf.ubuntu.tmpl`, `sources.list.ubuntu.deb822.tmpl`, `timesyncd.conf.tmpl`, `chef_client.rb.tmpl`); 24.04 ships the templates of every distribution.

**Units** (**verified**): 24.04 enables `cloud-init-local.service`, `cloud-init.service`, `cloud-config.service`, `cloud-final.service`. 26.04 enables `cloud-init-local.service`, `cloud-init-main.service`, `cloud-init-network.service`, `cloud-config.service`, `cloud-final.service` (there is no unit named `cloud-init.service` to query on 26.04). Both enable `cloud-init-hotplugd.socket`.

- How cloud-init is switched off (**verified**, both images): `usr/lib/systemd/system-generators/cloud-init-generator` is the same 3094-byte shell script on both releases. It runs `/usr/lib/cloud-init/ds-identify`. `ds-identify` returns "disabled" when `/etc/cloud/cloud-init.disabled` exists (line 1285) or when the kernel command line holds `cloud-init=disabled`. The generator also leaves cloud-init off when `ds-identify` finds no datasource.

### Inferences
- What a fresh server gets from cloud-init with no user-data: user `ubuntu` (groups adm, cdrom, dip, lxd, sudo; locked password; `/etc/sudoers.d/90-cloud-init-users`), new host keys of three types, root's `authorized_keys` prefixed with the "Please login as the user" command, hostname from the metadata, grown root partition. No sshd drop-in is written unless user-data sets `ssh_pwauth` or passwords.
- `preserve_hostname: false` is the image default, so round 1's item 3.1 (set it to true before changing the hostname) is needed on both releases.
- A script that checks cloud-init by unit name must use `cloud-init status` instead of `systemctl status cloud-init.service`, because the unit names differ between 24.04 and 26.04.

### Gaps
- The effect of each module at first boot was not run here; topics 22 and 23 boot the images with user-data. The cloud-init behaviour of specific providers is topic 5 and topic 12.

## Time and network

### Takeaway
24.04 keeps time with systemd-timesyncd (fallback server `ntp.ubuntu.com`, plain NTP). 26.04 keeps time with chrony 4.8 and uses NTS against `1.` to `4.ntp.ubuntu.com`. The image holds no netplan file: cloud-init writes one at first boot. systemd-resolved has LLMNR and mDNS off by default on both releases, so nothing listens on port 5355 or 5353.

### Cited Findings

**Time, 24.04** (**verified**): package `systemd-timesyncd` 255.4, `systemd-timesyncd.service` enabled. `etc/systemd/timesyncd.conf` has no active line; the commented defaults are `#NTP=`, `#FallbackNTP=ntp.ubuntu.com`, `#RootDistanceMaxSec=5`, `#PollIntervalMinSec=32`, `#PollIntervalMaxSec=2048`. No chrony. Servers offered by DHCP are used first (networkd default; own knowledge).

**Time, 26.04** (**verified**): package `chrony` 4.8-2ubuntu1, `chrony.service` enabled (alias `chronyd.service`), no `systemd-timesyncd`, no `etc/systemd/timesyncd.conf`.

`etc/chrony/chrony.conf`, active lines:

```
sourcedir /run/chrony-dhcp
sourcedir /etc/chrony/sources.d
keyfile /etc/chrony/chrony.keys
driftfile /var/lib/chrony/chrony.drift
ntsdumpdir /var/lib/chrony
logdir /var/log/chrony
maxupdateskew 100.0
rtcsync
makestep 1 3
leapseclist /usr/share/zoneinfo/leap-seconds.list
confdir /etc/chrony/conf.d
```

`etc/chrony/sources.d/ubuntu-ntp-pools.sources`:

```
pool 1.ntp.ubuntu.com iburst maxsources 1 nts prefer
pool 2.ntp.ubuntu.com iburst maxsources 1 nts prefer
pool 3.ntp.ubuntu.com iburst maxsources 1 nts prefer
pool 4.ntp.ubuntu.com iburst maxsources 1 nts prefer
pool ntp-bootstrap.ubuntu.com iburst maxsources 1 nts certset 1
```

`etc/chrony/conf.d/ubuntu-nts.conf`: `ntstrustedcerts 1 /etc/chrony/nts-bootstrap-ubuntu.crt`. `etc/default/chrony`: `DAEMON_OPTS="-F 1"`, `SYNC_IN_CONTAINER="no"`. The unit runs as user `_chrony` with a capability bounding set. There is an AppArmor profile `usr.sbin.chronyd` in enforce mode. There is no `allow` line (chrony does not serve time) and no `cmdport` or `bindcmdaddress` line (the command port stays at its default, UDP 323 on loopback; chrony default, own knowledge). `sourcedir /run/chrony-dhcp` means NTP servers handed out by DHCP are added as well.

- NTS needs outbound TCP 4460 (key exchange) and UDP 123. All five sources are marked `nts`, so a network that blocks TCP 4460 leaves 26.04 without time sync unless DHCP supplies a server. Round 1 says the same (item 5.6).

**Time zone and locale** (**verified**): `/etc/localtime` → `/usr/share/zoneinfo/Etc/UTC` on both. `/etc/timezone` exists on 24.04 (`Etc/UTC`) and not on 26.04. `/etc/default/locale` is `LANG=C.UTF-8` on both; `locale.gen` has `en_US.UTF-8 UTF-8`.

**Hostname** (**verified**): `/etc/hostname` is `ubuntu` in the image (cloud-init replaces it). `/etc/hosts` has `127.0.0.1 localhost` and the IPv6 names; there is no `127.0.1.1` line. `nsswitch.conf` has `hosts: files dns` (no `myhostname`, no `resolve`). In the chroot, sudo printed "unable to resolve host" until a hosts line was added: sudo warns when the hostname does not resolve.

**netplan** (**verified**): `etc/netplan/` is empty in all four images and `usr/lib/netplan/` holds only a placeholder. netplan.io is 1.1.2 on 24.04 and 1.2 on 26.04. `etc/systemd/network/` is empty. cloud-init renders the network config through netplan at first boot (`renderers: ['netplan', 'eni', 'sysconfig']`); the file it writes is `/etc/netplan/50-cloud-init.yaml` (cloud-init default; own knowledge, to be confirmed by topics 22 and 23). 26.04 enables `netplan-configure.service`.

**systemd-resolved** (**verified**): `etc/systemd/resolved.conf` has no active line. The commented defaults (they show the values compiled into Ubuntu's build): `#DNS=`, `#FallbackDNS=` (empty), `#DNSSEC=no`, `#DNSOverTLS=no`, `#MulticastDNS=no`, `#LLMNR=no`, `#DNSStubListener=yes`, `#ReadEtcHosts=yes`, `#Cache=no-negative` on 24.04 and `#Cache=yes` on 26.04. 26.04 adds two vendor drop-ins in `usr/lib/systemd/resolved.conf.d/`: `00-disable-mdns.conf` (`MulticastDNS=no`) and `cache-no-negative.conf` (`Cache=no-negative`). `/etc/resolv.conf` is a link to `../run/systemd/resolve/stub-resolv.conf`.

**systemd-networkd** (**verified**): `networkd.conf` has no active setting. 26.04 has `etc/systemd/networkd.conf.d/50-cloudimg-settings.conf` with `[Network]` `UseDomains=true`. `systemd-networkd-wait-online.service` is enabled with no arguments. `99-default.link` has `NamePolicy=keep kernel database onboard slot path` and `MACAddressPolicy=persistent`. `/etc/gai.conf` has no active line (default address selection: IPv6 first).

### Inferences
- Round 1's step "LLMNR off" (item 4.13) is already the default on Ubuntu 24.04 and 26.04. The drop-in `90-no-llmnr.conf` changes nothing there; keep it only as a guard for other distributions.
- A round-1 check that looks for `systemd-timesyncd` fails on 26.04, and one that calls `chronyc` fails on 24.04. `timedatectl show -p NTPSynchronized --value` works with both daemons (own knowledge; topics 22 and 23 test it live).

### Gaps
- Which DNS and NTP servers a real provider hands out is outside the image.

## Security defaults

### Takeaway
Both images ship AppArmor with the unprivileged user-namespace restriction on, apport enabled, no core dump limit on 24.04 (a soft limit of 0 on 26.04), a root account with no usable password (`*`), no user with UID 1000 or above, and Ctrl-Alt-Del wired to reboot. `useradd … admin` fails on both because a group `admin` already exists.

### Cited Findings

**AppArmor** (**verified**, files in `etc/apparmor.d/`; modes read from the `flags=(…)` of each top-level profile file, not from a running kernel):

| | 24.04 (apparmor 4.0.1) | 26.04 (apparmor 5.0.2) |
| --- | --- | --- |
| profile files | 102 | 154 |
| with `flags=(unconfined)` (the allow-list stubs for the user-namespace restriction) | 90 | 74 |
| with `flags=(complain)` | 1 (`transmission`) | 1 (`Xorg`) |
| enforce mode | 11: `unprivileged_userns`, `nvidia_modprobe`, `ubuntu_pro_apt_news`, `ubuntu_pro_esm_cache`, `unix-chkpwd`, `plasmashell`, `usr.bin.man`, `usr.sbin.rsyslogd`, `lsb_release`, `usr.bin.tcpdump`, `usr.lib.snapd.snap-confine.real` | 79, among them `usr.sbin.chronyd`, `usr.sbin.rsyslogd`, `usr.bin.tcpdump`, `usr.bin.man`, `unix-chkpwd`, `unprivileged_userns`, `bwrap-userns-restrict`, `fusermount3`, `wg`, `wg-quick`, `nc.openbsd`, `dig`, `nslookup`, `ssh-keyscan`, `hostname`, `who`, `lsblk`, `lsusb`, `locale`, `systemd-detect-virt`, `iotop-c`, `os-prober`, `tnftp`, `tinyproxy`, `mosquitto`, `proftpd`, the FRR daemons (`bgpd`, `ospfd` and others) and the `sbuild-*` tools |

- `etc/apparmor.d/disable/` and `force-complain/` are empty. `apparmor.service` is enabled. There is no profile for sshd on either release.
- `apparmor-utils` is not installed, so `aa-enforce`, `aa-complain` and `aa-logprof` are missing. `aa-status` exists (`/usr/sbin/aa-status`, package `apparmor`).
- User namespaces: `kernel.apparmor_restrict_unprivileged_userns = 1` on both (`usr/lib/sysctl.d/10-apparmor.conf`); 26.04 adds `kernel.apparmor_restrict_unprivileged_unconfined = 1`.
- On 26.04 common read-only tools that an inventory step calls (`hostname`, `who`, `lsblk`, `lsusb`, `locale`, `systemd-detect-virt`, `dig`) run under an enforce-mode profile. A denial shows up as an `apparmor="DENIED"` line in the journal.

**Accounts** (**verified**, `etc/passwd`, `etc/shadow`, `etc/group`):

- 32 accounts on 24.04, 31 on 26.04. UID 0: only `root`. No account with UID 1000 or above: `ubuntu` does not exist in the image, cloud-init creates it.
- Login shells: `root` (`/bin/bash`) and `sync` (`/bin/sync`). Every other account has `/usr/sbin/nologin` or `/bin/false`.
- Service accounts: `systemd-network`, `systemd-resolve`, `messagebus`, `syslog`, `uuidd`, `tss`, `sshd`, `tcpdump`, `landscape`, `fwupd-refresh`, `polkitd`, `dhcpcd`, `_apt`; 24.04 also `systemd-timesync` and `pollinate`; 26.04 also `_chrony`.
- `shadow`: `root:*:…:0:99999:7:::`. Root's password field is `*` on both: no password works, and the account is not marked locked with `!`. No entry holds a hash; no entry is empty. Modes: `shadow` 640 root:shadow, `passwd` 644.
- Groups: `sudo` (gid 27) and `admin` both exist and are empty; `adm` holds `syslog`; `lxd` exists.
- **Lab-tested**: `useradd -m -s /bin/bash -U -G sudo admin` fails on both releases with `useradd: group admin exists - if you want to add this user to that group, use -g.` (exit status 9).

**Limits and core dumps** (**verified**):

- `etc/security/limits.conf` has no active line on either release. `limits.d/` is empty on 24.04. On 26.04 it holds `10-coredump-debian.conf`: `* soft core 0`, `root soft core 0`, `* hard core infinity`, `root hard core infinity`. 26.04 also has `usr/lib/systemd/system.conf.d/10-coredump-debian.conf` with `DefaultLimitCORE=0:infinity`, and `usr/lib/sysctl.d/10-coredump-debian.conf` with `kernel.core_pattern=core`.
- apport: `etc/default/apport` says `enabled=1` on all four images; `apport.service` is enabled (`ExecStart=/usr/share/apport/apport --start`, `ConditionVirtualization=!container`). When it starts it points `kernel.core_pattern` at the apport pipe; `--stop` writes it back to `core`. `/var/crash` exists, empty. `apport-autoreport.path` and `.timer` are enabled.
- `systemd-coredump` is not installed. No file sets `fs.suid_dumpable`.

**umask** (**verified**): no `umask` line in `/etc/profile`, `/etc/bash.bashrc`, `/etc/profile.d/` or the skeleton files. `pam_umask` is in `common-session` and `common-session-noninteractive`. `login.defs` has `UMASK 022` on 24.04 and no `UMASK` line on 26.04; `USERGROUPS_ENAB yes` on both.

**Ctrl-Alt-Del** (**verified**): `usr/lib/systemd/system/ctrl-alt-del.target` → `reboot.target` on both; no mask under `etc/systemd/system`. `system.conf` shows `#CtrlAltDelBurstAction=reboot-force`.

**MOTD** (**verified**): `etc/update-motd.d/` on the standard images, all executable: `00-header`, `10-help-text`, `50-landscape-sysinfo` (link to `/usr/share/landscape/landscape-sysinfo.wrapper`), `50-motd-news` (prints the cache `/var/cache/motd-news`; the fetch from `https://motd.ubuntu.com` is done by `motd-news.timer`), `85-fwupd`, `90-updates-available` (prints `/var/lib/update-notifier/updates-available`), `91-contract-ua-esm-status`, `91-release-upgrade` (`/usr/lib/ubuntu-release-upgrader/release-upgrade-motd`), `92-unattended-upgrades`, `95-hwe-eol`, `97-overlayroot`, `98-fsck-at-reboot`, `98-reboot-required`. The minimal images have `00-header`, `10-help-text`, `50-motd-news`, `60-unminimize`, `91-contract-ua-esm-status`, `91-release-upgrade`, `92-unattended-upgrades`. There is no `/etc/motd`. `/etc/issue.net` is `Ubuntu 24.04.5 LTS` or `Ubuntu 26.04.1 LTS`. `pam_motd` runs for `sshd` and `login`, not for `sudo`.

**cron** (**verified**; standard images only): `cron.d/e2scrub_all` (and `sysstat` on 24.04); `cron.daily/` `apport`, `apt-compat`, `dpkg`, `logrotate`, `man-db` (and `sysstat` on 24.04); `cron.weekly/man-db`. No `cron.allow`, no `cron.deny`.

**Tools and their flavour** (**lab-tested**, version output in the chroot):

| tool | 24.04 | 26.04 |
| --- | --- | --- |
| `ls`, `cat`, `date`, `stat`, `sort` and 89 more | GNU coreutils 9.4 | uutils coreutils 0.10.0 (links into `/usr/lib/cargo/bin/coreutils/`) |
| `cp`, `mv`, `rm`, `df` | GNU coreutils 9.4 | still GNU coreutils 9.7 (they resolve to `/usr/bin/gnucp`, `gnumv`, `gnurm`, `gnudf`) |
| GNU versions under another name | n/a | `/usr/bin/gnu<name>` for every command (`gnuls`, `gnucat`, …) |
| `grep`, `sed`, `find`, `awk` | GNU grep 3.11, sed 4.9, findutils 4.9.0, gawk | GNU grep 3.12, sed 4.9, findutils 4.10.0, gawk |
| `sh` / `bash` | dash / 5.2.21 | dash / 5.3.9 |
| `python3` | 3.12.3 | 3.14.4 |
| `perl` | 5.38.2 | 5.40.1 |
| `openssl` | 3.0.13 | 3.5.5 |
| `systemctl --version` | 255 | 259 |
| `ip`, `ss` | iproute2 6.1.0 | iproute2 6.19.0 |
| `curl` | 8.5.0 | 8.18.0 |
| present on both standard images | `jq`, `ping`, `dig`, `nc`, `ufw`, `nft`, `iptables`, `timedatectl`, `aa-status`, `needrestart`, `snap`, `git`, `tmux`, `htop`, `lsof` | same, plus `chronyc` |
| missing on both | `unzip`, `fail2ban-client` | same |

### Inferences
- Round 1's item 3.17 ("lock root's password") finds root already without a usable password on a pristine cloud image. A provider that hands over a root password has changed that field; Jerry should read the field (`passwd -S root`) instead of assuming.
- Core dumps: on 24.04 nothing limits them and apport catches them; on 26.04 the soft limit is 0, so a process dumps core only if it raises its own limit. Round 1's item 7.2 is partly done by default on 26.04.
- Jerry's parsing of `ls`, `date`, `stat` or `sort` output must not rely on GNU-only behaviour on 26.04; `df` is still GNU there.

### Gaps
- Loaded AppArmor profiles and their modes at run time (`aa-status`) need a booted system.
- The effective umask of a login session was not measured.

## Validation of round 1's proposed files with the real programs

### Takeaway
Almost every file that round 1 proposes is accepted by the real program on both releases. Four things are wrong or fragile: the timer line `OnCalendar=*-*-* 01:30,13:30` does not mean "01:30 and 13:30"; the cloud-init example that creates a user named `admin` cannot work on Ubuntu; `ufw insert 1` fails while the rule list is empty; and `fail2ban-client -t` and `cloud-init schema` do not catch the mistakes round 1 expects them to catch.

### Cited Findings

Method (**lab-tested**): each file was copied into an overlay chroot of the image and checked with the program of that release. Tests that could touch kernel state (ufw, nft, sysctl, fail2ban) ran inside a private network namespace (`unshare -n`). Lab artefacts, not Part A steps: `https://` apt sources, the proxy option and CA file, a `policy-rc.d` that stops services from starting in the chroot, dummy executables for `ExecStart=` paths, and a system user `xray`.

**sshd** and **sudo**: see the SSH section (T1 to T9) and the sudo section.

**apt drop-ins** (`apt-config dump`, then `unattended-upgrade --dry-run --debug`):

| file from round 1 | 24.04 (apt 2.8.4) | 26.04 (apt 3.2.2) |
| --- | --- | --- |
| `20auto-upgrades` with `AutocleanInterval "7"` (area 3, item 4) | pass; effective `APT::Periodic::AutocleanInterval "7"` (it overrides `"0"` from `10periodic`) | pass, same |
| `52unattended-upgrades-local`: the `-updates` origin, `Dpkg::Options`, the three `Remove-*` lines, the three `Automatic-Reboot*` lines, `Mail`, `Sender`, `MailReport` | pass, rc 0, no warning. Dump shows `DPkg::Options:: "--force-confdef"; "--force-confold"`, `Automatic-Reboot "true"`, `Automatic-Reboot-Time "04:00"`, `MailReport "only-on-error"`. `unattended-upgrade --debug` prints `Allowed origins are: o=Ubuntu,a=noble, o=Ubuntu,a=noble-security, o=UbuntuESMApps,a=noble-apps-security, o=UbuntuESM,a=noble-infra-security, o=Ubuntu,a=noble-updates` | pass, same with `resolute` |
| variant with `#clear Unattended-Upgrade::Allowed-Origins;` and a new list | pass; the list is replaced: `Allowed origins are: o=Ubuntu,a=noble-security, o=Ubuntu,a=noble-updates` | pass, same |

So list entries in a later file are appended, and `#clear` replaces the list, as round 1 says.

**systemd units, timers and drop-ins** (`systemd-analyze verify`; systemd 255 on 24.04, 259 on 26.04):

| unit or drop-in from round 1 | result on both releases |
| --- | --- |
| `apt-daily.timer.d/override.conf`, `apt-daily-upgrade.timer.d/override.conf` (area 3) | verify rc 0. **But the calendar line is wrong**, see below. |
| `patch-report.service`, `patch-report.timer` (area 3) | rc 0 |
| `xray.service` as written by the Xray installer (area 5) | rc 0 |
| `xray.service.d/20-restart.conf`, `30-hardening.conf`, `40-caps.conf`, `50-memory.conf` (area 5), alone and together | rc 0 |
| `xray.service.d/20-memory.conf` (area 4: `Restart=always`, `RestartSec=5`) | rc 0 |
| `xray.service.d/50-jerry-restart.conf` (area 6: `StartLimitIntervalSec=10min`, `StartLimitBurst=5`, `OnFailure=jerry-unit-failed@%n.service`, `Restart=always`, `RestartSec=5s`) | rc 0 |
| all six xray drop-ins at once | rc 0, but they contradict each other: `StartLimitIntervalSec=0` (area 5, `20-restart.conf`) is overridden by `StartLimitIntervalSec=10min` (area 6, `50-jerry-restart.conf`, later name), and `Restart=always` replaces the vendor's `Restart=on-failure`. Pick one, as the checklist says (8.5). |
| `jerry-unit-failed@.service`, `jerry-health.service`, `jerry-health.timer`, the daily timer (area 6) | rc 0 |
| `journald.conf.d/90-local.conf` (`Storage=persistent`, `SystemMaxUse=300M`, `SystemKeepFree=1G`, `MaxRetentionSec=3month`) | `systemd-analyze cat-config systemd/journald.conf` shows the four lines merged; `systemd-analyze timespan 3month` parses (7889400 s). No validator exists for this file. |

The only messages were about the sandbox ("Binding to IPv6 address not available…") and, on 26.04, about vendor units (`xfs_scrub_all.service:26: Support for option CPUAccounting= has been removed and it is ignored`). Neither concerns round 1's files.

`systemd-analyze security --offline=yes xray.service` (**lab-tested**, same on 255 and 259): the installer's unit alone scores **6.7 MEDIUM**; with area 5's four drop-ins it scores **1.7 OK**.

**The `OnCalendar` error** (`systemd-analyze calendar`, same output on both releases):

```
$ systemd-analyze calendar '*-*-* 01:30,13:30'
  Original form: *-*-* 01:30,13:30
Normalized form: *-*-* 01:13,30:30
    Next elapse: Wed 2026-12-23 01:13:30 UTC
$ systemd-analyze calendar '*-*-* 01,13:30'
Normalized form: *-*-* 01,13:30:00
    Next elapse: Tue 2026-12-22 13:30:00 UTC
```

Round 1 (area 3, the apt-daily timer drop-in) writes `OnCalendar=*-*-* 01:30,13:30` and means "at 01:30 and at 13:30". systemd reads it as hour 01, minutes 13 and 30, second 30: the timer fires at 01:13:30 and 01:30:30, once a night. The correct line is `OnCalendar=*-*-* 01,13:30`. The other calendar lines (`03:00`, `05:00`, `09:00:00`) are fine.

**ufw** (`ufw --dry-run …` in the chroot; ufw 0.36.2 on both; identical results):

| command from round 1 (area 2) | result |
| --- | --- |
| `ufw default deny incoming`, `default allow outgoing`, `default deny routed` | rc 0, "Default incoming policy changed to 'deny'" and so on |
| `ufw allow 22/tcp comment 'ssh'` | rc 0; rule `-A ufw-user-input -p tcp --dport 22 -j ACCEPT` |
| `ufw allow 443/tcp comment 'xray vless-reality'` | rc 0 |
| `ufw limit 22/tcp comment 'ssh'` | rc 0; rules `-m conntrack --ctstate NEW -m recent --set` and `-m recent --update --seconds 30 --hitcount 6 -j ufw-user-limit`; `ufw-user-limit` ends in `REJECT` |
| `ufw logging low` | rc 0, "Logging enabled" |
| `ufw deny out 25/tcp comment 'no outbound smtp'` | rc 0; `-A ufw-user-output -p tcp --dport 25 -j DROP` |
| `ufw allow OpenSSH` | rc 0; the rule is `--dport 22`; `ufw app info OpenSSH` says `Port: 22/tcp` |
| `ufw insert 1 allow proto tcp from 198.51.100.7 to any port 22 comment 'admin'` with **no rule yet** | **rc 1: `ERROR: Invalid position '1'`** |
| the same `insert 1` after two rules were added | "Rules updated"; `ufw show added` lists it first |
| `ufw allow …` while ufw is inactive, then `ufw show added` | "Rules updated"; `ufw show added` prints `ufw allow 22/tcp comment 'ssh'` and `ufw allow 443/tcp comment 'xray vless-reality'` |
| `ufw status verbose` on the unchanged image | `Status: inactive` |

This confirms round 1 on the limit rule (the sixth new connection within 30 seconds is rejected), on the fixed port of the `OpenSSH` profile, and on adding rules before enabling. New: `ufw insert 1` needs at least one existing rule. `/etc/ufw/before.rules` accepts ICMP `destination-unreachable`, `time-exceeded`, `parameter-problem` and `echo-request`; `before6.rules` has 52 `icmpv6-type` lines.

**nftables** (`nft -c -f` on round 1's `/etc/nftables.conf` from area 2, in a private network namespace): rc 0 and no output on nftables 1.0.9 (24.04) and 1.1.6 (26.04). The dynamic sets, the `limit rate over 10/minute` rules, the ICMPv6 lines and the `table inet filter` / `delete table inet filter` header all parse. Note: the check ran against the sandbox's kernel, not the Ubuntu kernel.

**fail2ban** (installed in the chroot with `apt-get install --no-install-recommends fail2ban`):

- Versions: **1.0.2-3ubuntu0.1** on 24.04 (`noble-updates/universe`), **1.1.0-9** on 26.04 (`resolute/universe`). `python3-systemd` is already in both images. The package enables `fail2ban.service` on install.
- Ubuntu's own `/etc/fail2ban/jail.d/defaults-debian.conf`, 24.04: `[DEFAULT]` `banaction = nftables`, `banaction_allports = nftables[type=allports]`, `backend = systemd`; `[sshd]` `enabled = true`. On 26.04: `[DEFAULT]` `banaction = nftables`, `banaction_allports = nftables[type=allports]`; `[sshd]` `backend = systemd`, `journalmatch = _SYSTEMD_UNIT=ssh.service + _COMM=sshd`, `enabled = true`. So the sshd jail is on, with the systemd backend and nftables, as soon as the package is installed, on both releases. On 24.04 `backend = systemd` is in `[DEFAULT]` and applies to every jail.
- `fail2ban.conf`: `dbpurgeage = 1d`, `logtarget = /var/log/fail2ban.log`.

| test | 24.04 (1.0.2) | 26.04 (1.1.0) |
| --- | --- | --- |
| `fail2ban-client -t`, package defaults | rc 0, "OK: configuration test is successful" (plus a warning `'allowipv6' not defined in 'Definition'. Using default one: 'auto'`) | rc 0, no warning |
| round 1's `jail.d/90-jerry.local` (`[DEFAULT]` + `[sshd]`) | rc 0 | rc 0 |
| plus `fail2ban.d/90-jerry.local` (`dbpurgeage = 30d`) | rc 0; `fail2ban-client -d` shows `['set', 'dbpurgeage', '30d']` | same |
| effective sshd jail (`fail2ban-client -d`) | `bantime 1h`, `findtime 10m`, `maxretry 5`, `bantime.increment True`, `bantime.maxtime 4w`, `bantime.overalljails True`, `addignoreip 127.0.0.1/8 ::1`, action `nftables` with `type multiport`, `port 22`, `protocol tcp`, `blocktype reject`, `table f2b-table`, `chain_priority -1`; journal match `_SYSTEMD_UNIT=sshd.service + _COMM=sshd` | same values; journal match `_SYSTEMD_UNIT=ssh.service + _COMM=sshd` |
| plus round 1's `[recidive]` (`backend = auto`, `logpath = /var/log/fail2ban.log`) | rc 0; `addlogpath /var/log/fail2ban.log` | rc 0 |
| the mistake round 1 warns about: `[recidive]` with `backend = systemd` | **rc 0 as well** | **rc 0 as well** |

- The inline comment in round 1's file (`port    = 22            ; the real SSH port(s)…`) is stripped correctly: the effective port is `22`.
- `fail2ban-client -t` only parses. It did not object to a recidive jail on the systemd backend, so it cannot serve as the health check for "the jail matches something" (checklist 9.16).
- `fail2ban-regex` against sample lines (**lab-tested**, made-up log lines): the 1.0.2 filter (`_daemon = sshd`) matches lines tagged `sshd[…]` only and misses lines tagged `sshd-session[…]`. That is fine with OpenSSH 9.6 on 24.04. The 1.1.0 filter (`_daemon = sshd(?:-session)?`) matches `sshd` and `sshd-session`, and misses a line tagged `sshd-auth[…]`. Which tags OpenSSH 10.2 really writes for failed logins needs a live test (topic 23).

**Module blacklist** (round 1 area 7, `install <module> /bin/false` plus `blacklist <module>`; `modprobe -n -v` against the image's module tree): with the file in place `dccp`, `sctp`, `rds`, `tipc`, `atm` and `can` all end in `install /bin/false` on both releases (for `sctp` and `tipc` modprobe lists the dependencies first). Without the file: on 24.04 `rds` does not exist in the image ("Module rds not found": it is in `linux-modules-extra`, which is not installed); on 26.04 `dccp` does not exist at all.

**Modules that exist in the image's kernel package** (**verified**, `find /lib/modules/<version>`):

| module | 24.04 (`linux-modules-6.8.0-155-generic`, no `linux-modules-extra`) | 26.04 (`linux-modules-7.0.0-48-generic`) |
| --- | --- | --- |
| `tcp_bbr`, `sch_fq`, `sch_fq_codel`, `sch_cake`, `nf_conntrack`, `xt_recent`, `nf_tables`, `nft_ct`, `nft_limit`, `nft_log`, `wireguard`, `overlay`, `tls`, `softdog` | present | present |
| `zram` | **missing** | present |
| `i6300esb` (QEMU watchdog) | **missing** | present |
| `rds`, `cramfs`, `freevxfs`, `jffs2`, `hfs`, `hfsplus` | missing | present |
| `dccp` | present | missing (removed from the kernel) |
| `sctp`, `tipc`, `atm`, `can`, `udf` | present | present |
| `squashfs`, `vfat` | built in | built in |

**cloud-init files** (`cloud-init schema --config-file`, cloud-init 26.2 on both):

| file from round 1 | result |
| --- | --- |
| `99-jerry-ssh.cfg` (`ssh_pwauth: false`, `disable_root: true`; area 1) with a `#cloud-config` first line added | rc 0, "Valid schema" |
| `99-local.cfg` (area 4: `preserve_hostname`, `manage_etc_hosts`, `ssh_pwauth`, `ssh_deletekeys`, `network: {config: disabled}`) with the header added | **rc 1**: `network: Additional properties are not allowed ('network' was unexpected)` |
| the user-data example of area 7 (user `admin`, `write_files` for an sshd drop-in) | rc 0, "Valid schema" |

- The `network:` error is a limit of the tool, not of the file: `cloud-init schema --config-file` checks a file as user-data, and `network: {config: disabled}` is a system-config key that is valid in `/etc/cloud/cloud.cfg.d/`. The other four keys pass. So Jerry cannot use the schema command to validate its `cloud.cfg.d` file as a whole; validate it without the `network:` line, or do not rely on the tool.
- The area-7 user-data passes the schema and still cannot work on Ubuntu: it creates a user called `admin`, and `useradd admin` fails on both images because the group `admin` exists (tested with and without `-U`, exit status 9). A server built from that user-data would have no admin account.

**sysctl files** (syntax only; the keys were not applied to an Ubuntu kernel): `sysctl --dry-run -p` reads round 1's files without a parse error. Round 1's area-7 file puts comments at the end of value lines (`kernel.kptr_restrict = 2            # Ubuntu default 1`). **Lab-tested** in a private network namespace with two such lines for `net.ipv4.conf.all.*`: `systemd-sysctl` and `sysctl -p` both pass the whole text after `=` to the kernel, and the integer keys still took the number. A string key such as `net.core.default_qdisc` or `net.ipv4.tcp_congestion_control` would not survive a trailing comment. Put comments on their own lines.

### Inferences
- Jerry should run the real checker on the server before every activation (`sshd -t`, `visudo -cf`, `systemd-analyze verify`, `systemd-analyze calendar`, `nft -c -f`, `ufw --dry-run`), and should treat `fail2ban-client -t` and `cloud-init schema` as syntax checks only.
- `systemd-analyze calendar` is the check that would have caught the timer error; `systemd-analyze verify` does not.

### Gaps
- No unit was started, no firewall rule was loaded into an Ubuntu kernel, and fail2ban never ran. Those are the live tests of topics 22, 23 and 8.
- Round 1's shell scripts (the health scripts of area 6) were not executed.

## For other topics

For every topic that reads `/home/user/lab/ubuntu-defaults/{noble,resolute}/rootfs`:

- Those trees come from the `-root.tar.xz` tarballs. In the unpacked trees every **absolute** symlink is a small plain file that holds the target path. Example: an entry in `etc/systemd/system/multi-user.target.wants/` can be a 44-byte file and not a link. `test -L` and `readlink` give wrong answers there. Relative links are intact. (lab-tested)
- They have no kernel, no grub and an empty `/boot`. They hold 603 (24.04) and 623 (26.04) packages; the real disk images hold 664 and 674. Packages such as `linux-image-*`, `linux-modules-*`, `grub-*`, `shim-signed`, `linux-headers-*` and `bpftrace` are only in the disk image. For kernel, module and boot questions use the tables in this file. (lab-tested)

Topics 22 and 23 (live rehearsals), please confirm at run time:

- Listeners with `ss -tulpn`. Expected from the image files (inference): sshd on 22, the systemd-resolved stub on `127.0.0.53` and `127.0.0.54`, the DHCP client on UDP 68, and on 26.04 chrony on loopback UDP 323.
- `systemctl reload ssh` when only `ssh.socket` is active and no connection has started `ssh.service` yet. Also whether `systemctl reload sshd` works on 24.04, where `sshd.service` is only an alias that is linked when `ssh.service` is enabled.
- On 26.04: `systemctl list-sockets` for the AF_VSOCK listener of `systemd-ssh-generator`.
- The tags that OpenSSH 10.2 writes to the journal (`sshd`, `sshd-session`, `sshd-auth`) and whether fail2ban 1.1.0-9 counts failed logins from all of them.
- `/proc/cmdline` and `/sys/kernel/kexec_crash_size` (expected: no `crashkernel=`, size 0).
- What cloud-init writes on first boot: `50-cloud-init.conf`, `90-cloud-init-users`, `/etc/netplan/50-cloud-init.yaml`, the host keys, the hostname.
- `ufw insert 1 ...` on an empty rule list fails with `ERROR: Invalid position '1'` (lab-tested here in a chroot).

Topic 1 (SSH server and accounts):

- Duplicate `Subsystem sftp` is not an error; a `Match` block in a drop-in ends with the file; `sshd -T` spells the root login default differently on 9.6 and 10.2. See the SSH section.
- sudo-rs facts (a broken drop-in is skipped, `Defaults !authenticate` is rejected line by line, the refusal text differs) are in the sudo section.
- The name `admin` cannot be used for the admin user: the group exists.

Topic 2 (firewall and brute force):

- Minimal images have no ufw, iptables or nftables. `fail2ban-client -t` is a syntax check only. Ubuntu's `defaults-debian.conf` already enables the `sshd` jail.
- ufw applies its own `/etc/ufw/sysctl.conf` at every start and reload (`accept_redirects=0`, `log_martians=0` and three ICMP keys). Round 1 does not mention it. See the kernel section.

Topic 3 (updates):

- The `OnCalendar=*-*-* 01:30,13:30` mistake. Minimal images lack needrestart and `update-notifier-common`, so library updates never set `/run/reboot-required` there, and `/var/lib/apt/periodic/update-success-stamp` is never written there. `apt-key` is gone on 26.04.

Topic 4 (system basics) and topic 9 (monitoring):

- No kdump on the cloud images. The journal is already persistent. `zram` and `i6300esb` are missing on the 24.04 cloud image. Ubuntu blacklists all watchdog drivers. sysstat collects data by default on 26.04. `/tmp` is a tmpfs on 26.04.

Topic 5 (cloud-init):

- The unit names differ: 24.04 has `cloud-init.service`; 26.04 has `cloud-init-main.service` and `cloud-init-network.service`. `cloud-init schema` reports an error for a `cloud.cfg.d` file with a `network:` key, although such a file is allowed there. The user-data example with a user named `admin` cannot work.

Topic 6 (kernel and sysctl):

- ufw's `/etc/ufw/sysctl.conf` can override values from `/etc/sysctl.d/` (see topic 2 above). Topics 22 and 23 could confirm the order at boot.
- 26.04 has no `/etc/sysctl.conf` and `systemd-sysctl` does not read one. A comment after a value on the same line is sent to the kernel. DCCP is gone from the 26.04 kernel. The 24.04 cloud image has no `linux-modules-extra`.

Topic 7 (network):

- `/etc/netplan` is empty in the image. `LLMNR=no` and `MulticastDNS=no` are built-in defaults. 26.04 sets `UseDomains=true` for systemd-networkd.

Topics 15 and 17 (remote commands, tool design):

- On 26.04 most coreutils commands are the Rust versions, and `sudo` is sudo-rs. Test exit codes, not message texts. Detect tools with `command -v`. Minimal images have no editor, no `less` and no `ping`.

Topic 20 (systemd):

- `default.target` is `graphical.target` on both releases. Round 1's units pass `systemd-analyze verify` on 255 and 259, but `verify` does not catch a wrong calendar value.


