# Part A: setting up a fresh server

This is the full list of what a freshly bought Debian or Ubuntu VPS needs before Xray goes on it. The goal is a server that is secure and as close to "set up once, then forget about it" as possible. The list is in the order the steps would run, because some steps lock you out when they run too early.

Researched on 2026-12-18 for Ubuntu Server 24.04 and 26.04 LTS and Debian 13 (and 12), on a small KVM VPS (1 to 2 vCPU, 1 to 2 GB RAM). Each row names the detail file that holds the commands, config files, pitfalls and sources.

## Files

| File | Area |
| ---- | ---- |
| `00-checklist.md` | This list. |
| [`01-access-ssh.md`](01-access-ssh.md) | Area 1: first access, users, SSH. |
| [`02-firewall-bruteforce.md`](02-firewall-bruteforce.md) | Area 2: firewall, brute-force protection. |
| [`03-patching-vulns.md`](03-patching-vulns.md) | Area 3: updates, reboots, vulnerability awareness, end-of-life dates. |
| [`04-system-basics.md`](04-system-basics.md) | Area 4: swap, memory, time, logs, disk, cloud-init. |
| [`05-network-xray-runtime.md`](05-network-xray-runtime.md) | Area 5: kernel and network tuning, how Xray is installed and run. |
| [`06-monitoring-backup.md`](06-monitoring-backup.md) | Area 6: alerts, self-healing, backups, the human review. |
| [`07-baselines-tools.md`](07-baselines-tools.md) | Area 7: CIS, dev-sec, Lynis, ssh-audit, cloud-init, installer scripts. |

The detail files refer to each other as "area 1" to "area 7".

## How to read the tables

- **Pri:** `must`, `rec` (recommended) or `opt` (optional), for a single-admin VPS.
- **Kind:** `once` (set up once) or `ongoing` (keeps doing something, or keeps needing attention).
- **Runs as:**
  - `built-in`: a package or a config file does the work once it is set up. Jerry writes the file or runs the install.
  - `script`: nothing standard does it. It needs a custom command or a script on a timer.
  - `human`: a person decides or watches.
- **Mark:** empty, for your own pass (not needed / needs an install or a curl / Jerry cooks it).

## The AI-era question, short

Area 3 looked into it. The number of published CVEs keeps rising (48,174 in 2025, about 66,000 forecast for 2026), and the time between disclosure and exploitation is shrinking. Fewer than 1% of CVEs are ever exploited. In practice this means automatic security updates that you verify actually run, automatic reboots (or Livepatch) so that the updates take effect, and a "patch now" command for the rare emergency. It does not call for panic or for heavy tools. The figures and their sources are in area 3.

## Decisions that are yours

These come up in the list. Each row of the tables below assumes the first option unless it says otherwise.

| Decision | Options | Where |
| -------- | ------- | ----- |
| Release | Debian 13, Ubuntu 24.04 or 26.04. Debian 12 left full support on 2026-07-11. | 0.5 |
| Sudo | `NOPASSWD` (needed for non-interactive `ssh alias "sudo …"`, so the key equals root) or a password (Jerry has to supply it). | 3.4 |
| Root | Lock its password (rescue mode is then the only way in when sudo breaks) or keep a strong one offline. | 3.17 |
| SSH port | Keep 22 or move it. Moving it cuts log noise and adds no real security. | 3.16 |
| Firewall | ufw (default) or a generated nftables file. Never both. | 4.2 |
| Brute-force tool | fail2ban, sshguard, or nothing beyond OpenSSH's own PerSourcePenalties. | 4.14 |
| `ufw limit` | Turn it on only if Jerry uses ControlMaster, or it blocks Jerry's own bursts of calls. | 4.9 |
| Update origins | Security only, or also `-updates`. | 2.4 |
| Auto-reboot | On, at a fixed time, or Livepatch on Ubuntu. | 2.7, 2.11 |
| IPv6 | Keep, fix, or disable. | 6.8 |
| `rp_filter` | 2 (area 5: safe default) or 1 (CIS). | 6.6 |
| Xray restart | Areas 4, 5 and 6 suggest slightly different `Restart=` values. One drop-in, one choice. | 8.5 |
| Alerts | ntfy, Telegram or email. It must reach you without the proxy. | 9.1 |
| snapd, cloud-init | Keep or remove. | 5.12, 5.13 |

## Phase 0: before the first login

| # | Item | Pri | Kind | Runs as | Note | Detail | Mark |
| - | ---- | --- | ---- | ------- | ---- | ------ | ---- |
| 0.1 | 2FA on the provider account | must | once | human | The web console is a root shell behind the provider login. | 07 | |
| 0.2 | Know the fallbacks: web console, rescue mode, snapshots. Log in through the console once. | must | once | human | Console passwords of letters and digits only (noVNC keyboard layouts). | 01 | |
| 0.3 | Laptop key: `ssh-keygen -t ed25519 -a 100 -f ~/.ssh/<alias>_ed25519`, with a passphrase and ssh-agent | must | once | script | Jerry checks `ssh-add -l` before it runs. | 01 | |
| 0.4 | A second, offline backup key | rec | once | human | The way back in after a lost laptop. | 01 | |
| 0.5 | Pick the release | must | once | human | See "Decisions". | 03 | |

## Phase 1: first contact and inventory

| # | Item | Pri | Kind | Runs as | Note | Detail | Mark |
| - | ---- | --- | ---- | ------- | ---- | ------ | ---- |
| 1.1 | First login as root, change the root password | must | once | human | A forced change on first login breaks non-interactive SSH. Later changes go through `chpasswd` on stdin, never in the command string. Ubuntu cloud images log in as `ubuntu`. | 01 | |
| 1.2 | Verify the host key fingerprint and pin it | must | once | human | Read `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` on the console, compare with `ssh-keyscan`, pin it with `HostKeyAlias` in `~/.ssh/known_hosts.d/<alias>`. | 01 | |
| 1.3 | Bootstrap key for root (`ssh-copy-id` or the provider panel) | must | once | human | Never `sshpass`. | 01 | |
| 1.4 | Read-only inventory: OS release, kernel, `systemd-detect-virt`, RAM, disk, addresses, listeners, users and keys, cloud-init, `ssh.socket`, `sshd -T`, existing firewall rules | must | once | script | Later steps branch on it. Red flags: OpenVZ or LXC (no control over swap, sysctl, BBR or the clock), a private IPv4 behind NAT, broken IPv6, unknown keys, firewall rules the image already ships. | 01 02 04 05 07 | |
| 1.5 | Kernel metapackage present, nothing on hold (`linux-image-virtual` or `linux-image-amd64`, `apt-mark showhold`) | must | once | script | Without the metapackage, kernel updates never arrive. | 03 | |
| 1.6 | APT sources include the security archive | must | once | script | Some provider images use a mirror or leave it out. Never add `-proposed`. | 03 | |

## Phase 2: packages and automatic updates

| # | Item | Pri | Kind | Runs as | Note | Detail | Mark |
| - | ---- | --- | ---- | ------- | ---- | ------ | ---- |
| 2.1 | First full upgrade, non-interactive: `DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -o Dpkg::Options::=--force-confold full-upgrade` | must | once | script | Reboot only after the admin login from phase 3 works. | 03 | |
| 2.2 | Base tools: `ca-certificates curl unzip sudo`, then `jq less htop lsof tmux bind9-dnsutils` and so on | must | once | built-in | Use `--no-install-recommends`. Debian minimal may lack `sudo` and `curl`. | 04 | |
| 2.3 | unattended-upgrades installed and enabled (`/etc/apt/apt.conf.d/20auto-upgrades`) | must | ongoing | built-in | On by default on Ubuntu. Debian needs `apt install unattended-upgrades`. | 03 | |
| 2.4 | Update origins in `52unattended-upgrades-local` | must | once | human | Default: security (plus ESM on Ubuntu, point releases on Debian). | 03 | |
| 2.5 | `Dpkg::Options {"--force-confdef";"--force-confold";}`, and every change as a drop-in file | rec | once | built-in | Otherwise a package whose conffile you edited is skipped every day, without notice. | 03 | |
| 2.6 | Automatic cleanup: `Remove-Unused-Kernel-Packages`, `Remove-Unused-Dependencies`, `AutocleanInterval` | rec | ongoing | built-in | Keeps `/boot` and `/` from filling up. Install Jerry's tools explicitly so autoremove keeps them. | 03 04 | |
| 2.7 | Automatic reboot: `Automatic-Reboot "true"`, `Automatic-Reboot-WithUsers "true"`, a fixed time | rec | ongoing | built-in | A must without Livepatch. A bad kernel then needs the console. Every service must be enabled so it comes back. | 03 | |
| 2.8 | Fixed times for `apt-daily.timer` and `apt-daily-upgrade.timer` (drop-ins) | rec | once | built-in | The default random delays mean a fix can take 1 to 2 days. | 03 | |
| 2.9 | needrestart restarts services after library updates | must | ongoing | built-in | Automatic on Ubuntu 24.04+. Debian: install it and set `$nrconf{restart}='a'`. It never restarts Xray (a static Go binary). | 03 | |
| 2.10 | Ubuntu Pro (free for 5 machines): ESM | rec | once | built-in | Ubuntu only. fail2ban, msmtp and crowdsec live in universe and get security fixes only with esm-apps. The token is a secret. | 03 | |
| 2.11 | Canonical Livepatch | opt | ongoing | built-in | Ubuntu only, supported kernels only, high and critical CVEs only. Needs snapd. Debian has nothing comparable. | 03 | |

## Phase 3: admin user and SSH lockdown

Keep one session open during this whole phase and test every change from a second, fresh one.

| # | Item | Pri | Kind | Runs as | Note | Detail | Mark |
| - | ---- | --- | ---- | ------- | ---- | ------ | ---- |
| 3.1 | cloud-init settings in `/etc/cloud/cloud.cfg.d/99-local.cfg`: `ssh_pwauth: false`, `preserve_hostname: true`, `manage_etc_hosts: false`, `ssh_deletekeys: false` | must if cloud-init is there | once | built-in | Before any hostname or SSH work. Provider user-data can still override it, hence 3.9. | 04 01 | |
| 3.2 | Install `sudo` if missing | must | once | script | Ubuntu 26.04 uses sudo-rs. | 01 | |
| 3.3 | Admin user: `useradd -m -s /bin/bash -U -G sudo <name>`, plus a password for the console only | must | once | script | Don't call it `admin`: Ubuntu's sudoers already grants `%admin`. | 01 | |
| 3.4 | Sudo rule `/etc/sudoers.d/90-<name>` with `NOPASSWD: ALL`, checked with `visudo -cf` first | must | once | script | See "Decisions". No dot in the file name. Never `Defaults !authenticate` (sudo-rs rejects it). | 01 07 | |
| 3.5 | `authorized_keys` (700 / 600, owned by the user) with the main key and the backup key | must | once | script | `StrictModes` refuses bad permissions. | 01 | |
| 3.6 | Laptop `~/.ssh/config` entry: `HostName`, `User`, `Port`, `IdentityFile`, `IdentitiesOnly`, `HostKeyAlias`, `UserKnownHostsFile`, `StrictHostKeyChecking yes`, `ControlMaster` / `ControlPersist` | must | once | script | Jerry adds `-o BatchMode=yes` to each call. | 01 | |
| 3.7 | Fresh-session test `ssh -o ControlPath=none <alias> 'sudo -n true'`, plus a console login as the admin | must | once | human | A shared (multiplexed) connection hides sshd changes. | 01 | |
| 3.8 | Rollback timer before every risky change: `systemd-run --on-active=5min …`, disarmed with `systemctl stop <unit>.timer` | rec | ongoing | script | Undoes a bad sshd or firewall change by itself. Does not survive a reboot. | 01 02 | |
| 3.9 | `/etc/ssh/sshd_config.d/00-hardening.conf`: `PermitRootLogin no`, `PasswordAuthentication no`, `KbdInteractiveAuthentication no`, `AuthenticationMethods publickey`, `AllowUsers`, `MaxAuthTries 3`, `LoginGraceTime 30`, X11 / agent / TCP forwarding off, `ClientAliveInterval 300`, `ClientAliveCountMax 2`, `LogLevel VERBOSE` | must | once | built-in | sshd takes the first value it reads, so `00-` beats `50-cloud-init.conf`. | 01 07 | |
| 3.10 | Neutralise `50-cloud-init.conf` | must | once | script | It can say `PasswordAuthentication yes`. | 01 | |
| 3.11 | `sshd -t`, then `sshd -T`, then `systemctl reload ssh` | must | ongoing | script | The unit is `ssh` on both. Never reload after a failed `sshd -t`. | 01 | |
| 3.12 | Negative tests: root refused, password refused | must | once | script | Keep them few: failed logins earn PerSourcePenalties on OpenSSH 9.8+. | 01 | |
| 3.13 | Crypto drop-in `01-crypto.conf` | rec | once | built-in | Needed on OpenSSH 9.x only (Debian 12, Ubuntu 24.04): drop DH-GEX, SHA-1, umac-64. OpenSSH 10.x defaults are already good. Keep a post-quantum key exchange. | 01 | |
| 3.14 | Host keys: only ed25519 and RSA via `HostKey`. Regenerate only if they look shared with other machines. | rec | once | script | After regenerating, update the pin through the open session. | 01 | |
| 3.15 | `ssh-audit` from the laptop | rec | ongoing | script | Version 3.9.0 has policies for 24.04, 26.04 and Debian 13. Skip its rate test (it trips fail2ban). | 01 07 | |
| 3.16 | Move SSH off port 22 | opt | once | script | Ubuntu 24.04+: `systemctl daemon-reload` and `restart ssh.socket`. Open the firewall first, run both ports while testing. | 01 02 | |
| 3.17 | Lock root's password, remove root's `authorized_keys` | rec | once | script | Only after the console login as admin works. See "Decisions". | 01 | |
| 3.18 | Remove the image's default user and `/etc/sudoers.d/90-cloud-init-users` | rec | once | script | It has passwordless sudo. | 01 07 | |
| 3.19 | PerSourcePenalties (OpenSSH 9.8+, on by default in Debian 13 and Ubuntu 26.04) | rec | ongoing | script | Jerry needs to back off when a connection is refused. | 01 02 | |
| 3.20 | TOTP 2FA, FIDO2 keys, SSH certificates | opt | once | human | TOTP fits badly (Jerry would hold the secret). FIDO2 works with `ControlPersist`. Certificates pay off only with many servers. | 01 | |

## Phase 4: firewall and brute force

| # | Item | Pri | Kind | Runs as | Note | Detail | Mark |
| - | ---- | --- | ---- | ------- | ---- | ------ | ---- |
| 4.1 | Pre-flight: existing rules and firewall managers (`nft list ruleset`, `iptables-save`, `systemctl is-enabled nftables netfilter-persistent firewalld`) | must | once | script | Stop if the image ships its own rules. | 02 | |
| 4.2 | One firewall manager only | must | once | human | Never enable `nftables.service` next to ufw: its `flush ruleset` wipes ufw and fail2ban. | 02 | |
| 4.3 | Install ufw | must | once | built-in | Ubuntu has it, inactive. Debian does not. | 02 | |
| 4.4 | Defaults: deny incoming, allow outgoing, deny routed | must | once | built-in | Outbound must stay open for Xray. | 02 | |
| 4.5 | `IPV6=yes` in `/etc/default/ufw` | must | once | built-in | It is the default; `no` drops all IPv6. | 02 | |
| 4.6 | Allow SSH by port number before enabling: `ufw allow 22/tcp` | must | once | built-in | Never the `OpenSSH` profile: it hard-codes port 22. | 02 | |
| 4.7 | `ufw allow 443/tcp` | must | once | built-in | VLESS + REALITY on raw TCP needs no inbound UDP and no port 80. | 02 05 | |
| 4.8 | `ufw --force enable`, test a new connection, disarm the rollback, check again after a reboot | must | once | script | | 02 | |
| 4.9 | `ufw limit` on SSH | opt | once | built-in | Rejects the 6th new connection from one address within 30 s. Never on 443. | 02 | |
| 4.10 | `ufw logging low` | rec | once | built-in | Higher levels flood the disk. | 02 | |
| 4.11 | Keep ufw's ICMP and ICMPv6 rules | must | once | built-in | IPv6 neighbour discovery and path MTU discovery need them. | 02 | |
| 4.12 | Provider firewall as a second layer | rec | once | human | Mirror SSH, 443 and ICMP. No outbound rules (on Hetzner, one outbound rule blocks all other outbound traffic). Update both layers on a port change. | 02 | |
| 4.13 | Listening audit (`ss -H -tulpn`) against an allowlist; purge rpcbind, avahi, cups; LLMNR off | must | ongoing | script | Allowlist: sshd, Xray on 443, services on loopback. | 02 07 | |
| 4.14 | Choose a brute-force tool | rec | once | human | With key-only SSH it reduces noise; it is not the main defence. | 02 | |
| 4.15 | fail2ban `sshd` jail with `backend = systemd` in `/etc/fail2ban/jail.d/90-<name>.local` | rec | once | built-in | Debian 12 fails without it. Set `port =` to the real SSH port. | 02 | |
| 4.16 | fail2ban ban action `nftables[type=multiport]` | rec | once | built-in | If you ban yourself, the proxy stays reachable. | 02 | |
| 4.17 | `bantime.increment = true`, `dbpurgeage = 30d` | rec | once | built-in | The default purge forgets repeat offenders after a day. | 02 | |
| 4.18 | `ignoreip = 127.0.0.1/8 ::1` only | rec | once | built-in | Unban from the console with `fail2ban-client unban <ip>`. | 02 | |
| 4.19 | Recidive jail (`backend = auto`) | opt | once | built-in | Mostly redundant with 4.17. | 02 | |
| 4.20 | sshguard or CrowdSec instead of fail2ban | opt | once | built-in | sshguard is the lightest. CrowdSec is not recommended for this box. | 02 | |
| 4.21 | Block outbound TCP 25 | opt | once | built-in | Breaks alerts sent straight over SMTP. | 02 | |
| 4.22 | If Docker ever arrives: its published ports bypass ufw | opt | once | human | | 02 | |

## Phase 5: system basics

| # | Item | Pri | Kind | Runs as | Note | Detail | Mark |
| - | ---- | --- | ---- | ------- | ---- | ------ | ---- |
| 5.1 | Swap file of 1 to 2 GiB at `/swapfile` (`dd`, `chmod 600`, `mkswap`, `swapon`, `/etc/fstab`, `findmnt --verify`) | must on 1 GB, rec on 2 GB | once | built-in | Not possible in containers. | 04 | |
| 5.2 | `vm.swappiness` 10 to 20 in `/etc/sysctl.d/60-memory.conf` | rec | once | built-in | | 04 | |
| 5.3 | zswap, or zram when there is no disk swap | opt | once | built-in | Never both. | 04 | |
| 5.4 | Out-of-memory handling: swap plus the Xray restart drop-in (8.5); earlyoom optional | rec | once | built-in | The kernel's OOM killer usually picks Xray. | 04 | |
| 5.5 | kdump and crashkernel check (Ubuntu) | rec | once | human | 26.04 turns kdump on; the reserved memory hurts on 1 to 2 GB. | 04 | |
| 5.6 | Time sync active (`timedatectl show -p NTPSynchronized`) | must | ongoing | built-in | 24.04 and Debian: timesyncd. 26.04: chrony with NTS. Outbound UDP 123 and TCP 4460 must pass. | 04 | |
| 5.7 | Time zone UTC | rec | once | built-in | Timers and the reboot time follow it. | 04 | |
| 5.8 | Hostname and `/etc/hosts` (`127.0.1.1`) | rec | once | built-in | Set `preserve_hostname` first (3.1), or cloud-init resets it. | 04 | |
| 5.9 | Locale `C.UTF-8`; Jerry prefixes its commands with `LC_ALL=C` | rec | once | built-in | SSH forwards the laptop's locale. Ubuntu 26.04 ships Rust coreutils, so prefer JSON or key=value output where a tool offers it. | 04 | |
| 5.10 | journald persistent, `SystemMaxUse=300M`, in `/etc/systemd/journald.conf.d/90-local.conf` | must | once | built-in | Debian has no rsyslog, so the journal is the only log. | 04 02 | |
| 5.11 | Disk housekeeping: apt autoclean, `/var/crash`, RAM used by a tmpfs `/tmp` | rec | ongoing | built-in | | 04 | |
| 5.12 | snapd: keep or remove (Ubuntu) | opt | once | human | Livepatch needs it. | 04 | |
| 5.13 | Disable cloud-init after setup (`/etc/cloud/cloud-init.disabled`) | rec | once | built-in | The panel's password reset, key injection and disk growth may stop working. | 04 | |
| 5.14 | MOTD noise off | opt | once | built-in | | 04 | |
| 5.15 | Admin shell niceties | opt | once | built-in | Jerry's non-interactive SSH does not load `.bashrc`: use absolute paths. | 04 | |

## Phase 6: kernel and network tuning

| # | Item | Pri | Kind | Runs as | Note | Detail | Mark |
| - | ---- | --- | ---- | ------- | ---- | ------ | ---- |
| 6.1 | BBR and fq: `/etc/modules-load.d/bbr.conf`, `/etc/sysctl.d/99-zz-proxy-network.conf` | rec | once | built-in | Not possible in LXC or OpenVZ. Debian 13 ignores `/etc/sysctl.conf`. The qdisc applies after a reboot or `tc qdisc replace`. | 05 | |
| 6.2 | `net.ipv4.tcp_mtu_probing = 1` | rec | once | built-in | The other popular proxy sysctls (somaxconn, fastopen, port range, file-max, `tw_*`) are cargo cult on this box. | 05 | |
| 6.3 | Conntrack maximum 65,536 (load `nf_conntrack` via modules-load.d) | rec | once | built-in | The default is about 7,500 on 1 GB. | 05 | |
| 6.4 | Open-file limits: check only | rec | once | built-in | Xray's unit already sets `LimitNOFILE=1000000`. `limits.conf` does not apply to services. | 05 | |
| 6.5 | Security sysctls in one file under `/etc/sysctl.d/`: no redirects, no source routing, `kptr_restrict=1`, `ptrace_scope=1`, `ip_forward=0` | rec | once | built-in | Most are default already. Never `kernel.modules_disabled=1`. | 05 07 | |
| 6.6 | `rp_filter` | rec | once | human | See "Decisions". | 05 07 | |
| 6.7 | `log_martians`, `accept_ra=0`, `tcp_timestamps=0` | opt | once | human | `accept_ra=0` removes automatic IPv6 after the next reboot. `tcp_timestamps=0` hurts a busy proxy. | 05 07 | |
| 6.8 | IPv6: test `ping -6` and `curl -6`, then keep, fix or disable | must | once | human | Xray listens on both families, and Go prefers IPv6. Check which family your SSH session uses first. | 05 | |

## Phase 7: more hardening from the baselines

| # | Item | Pri | Kind | Runs as | Note | Detail | Mark |
| - | ---- | --- | ---- | ------- | ---- | ------ | ---- |
| 7.1 | AppArmor enabled with profiles loaded (`aa-status`) | must | ongoing | built-in | Don't force every profile to enforce. | 07 | |
| 7.2 | Core dumps off: `* hard core 0` in limits.d, `fs.suid_dumpable=0`, coredump `Storage=none` | rec | once | script | A core dump could contain the REALITY private key. | 07 | |
| 7.3 | Apport off (Ubuntu) | rec | once | script | | 07 | |
| 7.4 | Purge unneeded packages and their leftovers; no mail server, or one on loopback only | rec | once | script | Check what the image actually carries first. | 07 | |
| 7.5 | Blacklist rare network protocols: dccp, sctp, rds, tipc, atm, can | rec | once | script | | 07 | |
| 7.6 | Blacklist rare filesystems | opt | once | script | Never squashfs, overlay or vfat. | 07 | |
| 7.7 | `/tmp` as tmpfs with `nosuid,nodev` and a size cap | rec | once | script | Already tmpfs on Debian 13 and Ubuntu 26.04. `noexec` breaks `Xray-install --local`. | 07 | |
| 7.8 | `/dev/shm` with `nosuid,nodev,noexec` | rec | once | script | | 07 | |
| 7.9 | Account checks: only root has UID 0, no empty passwords, system accounts cannot log in | rec | ongoing | script | | 07 | |
| 7.10 | Third-party apt repositories with `signed-by` | must | ongoing | built-in | `apt-key` is gone on 26.04. | 07 | |
| 7.11 | `umask 027`, restrict `su`, `TMOUT`, mask `ctrl-alt-del.target`, banners, `cron.allow` | opt | once | script | Cheap, little value with one admin. The console's Ctrl-Alt-Del button reboots instantly unless masked. | 07 | |
| 7.12 | Skip on this box: password aging, PAM password rules, separate partitions, `hidepid`, a GRUB password, auditd, AIDE, rkhunter, chkrootkit, ClamAV | opt | once | human | Reasons in areas 6 and 7. Password aging would break Jerry's sudo. | 06 07 | |

## Phase 8: when Xray goes on

This is where Part A hands over to the VPN part.

| # | Item | Pri | Kind | Runs as | Note | Detail | Mark |
| - | ---- | --- | ---- | ------- | ---- | ------ | ---- |
| 8.1 | TCP 443 is free: `ss -H -ltnp 'sport = :443'` prints nothing | must | once | script | `xray run -test` does not bind ports, so it cannot catch this. | 05 | |
| 8.2 | Pin the installer (a stored sha256) and the Xray version (`--version v26.11.9`) | must | ongoing | script | A new version needs your review. | 05 | |
| 8.3 | Install with `XTLS/Xray-install` | must | once | script | Binary `/usr/local/bin/xray`, config `/usr/local/etc/xray/config.json` (root:xray, 0640), geodata in `/usr/local/share/xray/`, logs in `/var/log/xray`, a dedicated `xray` user. It installs no update timer. | 05 | |
| 8.4 | Changes only as drop-ins in `/etc/systemd/system/xray.service.d/` | must | once | built-in | `install` rewrites the vendor unit. | 05 | |
| 8.5 | One restart drop-in: `Restart=`, `RestartSec=5s`, start limits, `OnFailure=` | must | once | built-in | See "Decisions". Exit code 23 (bad config) is not restarted, on purpose. | 04 05 06 | |
| 8.6 | Sandboxing drop-in: `ProtectSystem=strict`, `ProtectHome`, `PrivateTmp` and so on | rec | once | built-in | Never `PrivateUsers` or `ProcSubset=pid`. Check with `systemd-analyze security xray`. | 05 07 | |
| 8.7 | Drop `CAP_NET_ADMIN` and `CAP_NET_RAW` | opt | once | built-in | REALITY needs only `CAP_NET_BIND_SERVICE`. | 05 | |
| 8.8 | Memory guard: `GOMEMLIMIT`, `MemoryHigh`, `MemoryMax` | opt | once | built-in | The numbers are a guess: watch first. | 05 | |
| 8.9 | Config deploy: upload through stdin, `xray run -test` as the `xray` user, backup, atomic move, restart, check 443 | must | ongoing | script | The private key never goes on a command line. | 05 | |
| 8.10 | Logging: `"access": "none"`, `"loglevel": "warning"`, to the journal | rec | once | built-in | The access log is the biggest disk-fill risk. | 05 06 | |
| 8.11 | `sockopt.tcpcongestion` | opt | once | built-in | Adds nothing when the system default is already BBR. | 05 | |
| 8.12 | Removal and rollback | opt | once | script | `remove --purge`, then delete the drop-ins and the sysctl files. | 05 | |

## Phase 9: monitoring, alerts and self-healing

Most of the "custom script" items live here. Area 6 has the script sketches.

| # | Item | Pri | Kind | Runs as | Note | Detail | Mark |
| - | ---- | --- | ---- | ------- | ---- | ------ | ---- |
| 9.1 | Alert channel and a `/usr/local/sbin/notify` wrapper (ntfy or Telegram, msmtp email as fallback); secrets in a root-only 0600 file | must | once | script | Pick a channel you receive without the proxy. An ntfy topic name works like a password. | 06 03 | |
| 9.2 | unattended-upgrades mail on errors (`MailReport "only-on-error"`) | rec | ongoing | built-in | Needs a sendmail, for example `msmtp-mta`. | 03 | |
| 9.3 | External uptime monitor on TCP 443 and ping, off the box | must | ongoing | built-in | UptimeRobot's free plan: 50 monitors, 5-minute checks. No HTTP check on 443: REALITY forwards it to the target site. | 06 | |
| 9.4 | Dead-man heartbeat to healthchecks.io | must | ongoing | built-in | Free plan: 20 checks. Silence means something died. | 06 | |
| 9.5 | systemd timers instead of cron | must | once | built-in | | 06 | |
| 9.6 | Health framework: a 5-minute timer and a daily timer, state in `/var/lib/…`, alerts only on a change, a RESOLVED message | must | ongoing | script | | 06 | |
| 9.7 | Disk and inode use: warn at 85%, critical at 95% | must | ongoing | script | Never delete files automatically. | 06 | |
| 9.8 | Memory, swap and OOM kills | rec | ongoing | script | | 06 | |
| 9.9 | Failed units, Xray active, 443 listening, Xray's restart count | must | ongoing | script | | 06 | |
| 9.10 | `OnFailure=` alert template | rec | once | built-in | Fires only once systemd gives up restarting. | 06 | |
| 9.11 | Pending reboot (`/run/reboot-required`, `needrestart -b`) | rec | ongoing | script | Debian sets the flag only for kernel updates. | 03 06 | |
| 9.12 | Updates really run: stamps in `/var/lib/apt/periodic/` under 3 days old, errors in the unattended-upgrades log, `dpkg --audit`, security updates pending over 2 days, `*.dpkg-dist` files | must | ongoing | script | `apt.systemd.daily` ignores unattended-upgrades' exit code, so `OnFailure=` cannot catch it. | 03 06 | |
| 9.13 | Time sync lost | rec | ongoing | script | | 04 | |
| 9.14 | SSH and console login alerts (a journal watcher that skips Jerry's key fingerprints) | rec | ongoing | script | Not `/etc/ssh/sshrc`: a user can bypass it. | 06 | |
| 9.15 | Drift check against a baseline: UID 0, sudoers, `authorized_keys`, `sshd -T`, firewall rules, listeners, enabled units and timers, `ld.so.preload`, file permissions, SUID files, the Xray binary's hash | rec | ongoing | script | Jerry takes a new baseline after its own changes. | 01 02 06 07 | |
| 9.16 | fail2ban health (`fail2ban-client -t`, the jail matches something) | rec | ongoing | script | | 02 | |
| 9.17 | Vulnerability summary: Ubuntu `pro cves --fixable`, Debian `debsecan --only-fixed` | rec | ongoing | script | Weekly. | 03 | |
| 9.18 | New Xray release (`install-release.sh check`) and geodata updates | must | ongoing | script | Weekly check. You approve the new version (12.5). | 03 05 | |
| 9.19 | Inventory of software that apt does not update | rec | ongoing | script | Keep it at Xray only. | 03 | |
| 9.20 | REALITY target health: TLS 1.3 and HTTP/2 to the `serverName` | rec | ongoing | script | Daily. | 06 | |
| 9.21 | Conntrack table near its maximum | rec | ongoing | script | | 05 | |
| 9.22 | vnStat traffic and a monthly cap alert | rec | ongoing | script | Set `MonthRotate` to the billing day. | 06 | |
| 9.23 | Weekly digest, which also proves the alert path works | rec | ongoing | script | logwatch and logcheck are not worth it here. | 06 03 | |
| 9.24 | `kernel.panic=10`, hardware watchdog | opt | once | built-in | A watchdog device is rare on KVM. | 06 | |
| 9.25 | Lynis monthly, `debsums -s` or `dpkg --verify` weekly | rec | ongoing | script | Lynis from upstream (3.1.7); the distro package lags. | 06 07 | |
| 9.26 | Heavy stacks: Netdata, Prometheus node_exporter, Monit | opt | ongoing | built-in | Skip on one small box. Monit is the only fair alternative to the scripts. | 06 | |

## Phase 10: backups and recovery

| # | Item | Pri | Kind | Runs as | Note | Detail | Mark |
| - | ---- | --- | ---- | ------- | ---- | ------ | ---- |
| 10.1 | Provider snapshot after setup and before risky changes | rec | ongoing | human | | 06 | |
| 10.2 | Off-box config backup pulled by Jerry over SSH (`/etc`, `/usr/local`, `.ssh`, the vnStat database), encrypted on the laptop with `age` | must | ongoing | script | After each change and monthly. No backup credentials on the server. | 06 | |
| 10.3 | Rebuild with Jerry as the main recovery, with a drill every 6 to 12 months | must | ongoing | human | | 06 | |

## Phase 11: prove it

| # | Item | Pri | Kind | Runs as | Note | Detail | Mark |
| - | ---- | --- | ---- | ------- | ---- | ------ | ---- |
| 11.1 | Reboot test: a new boot ID, `systemctl is-system-running`, no failed units, swap, time sync, sysctls, BBR, ufw active, 22 and 443 listening, Xray active | must | ongoing | script | After setup and after big changes. Run `findmnt --verify` and `sshd -t` first, with the console ready. | 04 05 01 | |
| 11.2 | Lynis before and after, `ssh-audit`, `systemd-analyze security xray` | rec | once | script | Compare the hardening index on the same box only. Don't chase 100. | 07 | |

## Phase 12: the human jobs that stay

| # | Item | Pri | Kind | Runs as | Note | Detail | Mark |
| - | ---- | --- | ---- | ------- | ---- | ------ | ---- |
| 12.1 | Monthly review (about 15 minutes) and quarterly review (about 45, with a test alert on every channel and a check of free-plan limits) | must | ongoing | human | The checklists are in area 6. | 06 | |
| 12.2 | Release upgrade or rebuild before end of life: Ubuntu 24.04 in May 2029, 26.04 in May 2031, Debian 13 on 2028-08-09 (LTS to 2030-06-30) | must | ongoing | human | A rebuild with Jerry is the recommended path. Snapshot first. | 03 | |
| 12.3 | "Patch now" for known-exploited or regreSSHion-class bugs: `apt-get update && unattended-upgrade -v && needrestart -r a`, then reboot if needed | rec | ongoing | human | Don't wait for the timers. | 03 | |
| 12.4 | Read advisories only for the exposed parts: OpenSSH, the kernel, OpenSSL, Xray | rec | ongoing | human | | 03 | |
| 12.5 | Approve Xray upgrades after testing the new binary against the current config | must | ongoing | human | | 05 | |
| 12.6 | Notice when the server's IP is blocked from the client's country | must | ongoing | human | The monitors stay green while clients fail. The fix is a new IP or a rebuild. | 06 | |
| 12.7 | Billing, account and abuse mail from the provider | must | ongoing | human | | 06 | |
| 12.8 | Access review, key rotation and a lost-laptop plan, every 6 months | rec | ongoing | human | | 01 | |
| 12.9 | Re-check SSH and sudo after a release upgrade (OpenSSH 9 to 10, sudo-rs) | rec | ongoing | human | | 01 | |

## Notes for Jerry's code

These came up in several areas at once.

- Run every step as check, then apply, then verify. Write whole drop-in files. Never edit a package's own config file: that holds back unattended upgrades, and the next upgrade may overwrite it.
- Stay non-interactive: `DEBIAN_FRONTEND=noninteractive`, `NEEDRESTART_MODE=a`, `--force-confold`, `ssh -o BatchMode=yes`, `sudo -n`.
- Prefix commands with `LC_ALL=C` and read machine-readable output where a tool offers it.
- Use `ControlMaster` and `ControlPersist` for many quick calls. That also keeps `ufw limit` and PerSourcePenalties away. But test SSH and firewall changes with `-o ControlPath=none`, or the test reuses the old connection.
- Send secrets through stdin, never in the command string: command lines show up in `ps` and in logs.
- Arm a rollback timer before any SSH or firewall change.
- Back off when a connection is refused.
- Keep one plan for the sysctl files in `/etc/sysctl.d/`. Debian 13 ignores `/etc/sysctl.conf`.
- Many settings prove themselves only after a reboot: end the setup with one.
