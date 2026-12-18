# Area 7: Existing baselines and tools

**Summary.** No public baseline fits a one-admin proxy VPS as it is. CIS Level 1 Server is the most complete list. About half of it applies directly: kernel modules, sysctl, mount options, core dumps, AppArmor, file permissions, listening services and SSH. The other half was written for multi-user enterprise fleets: password aging and complexity, auditd, AIDE, separate partitions, GRUB passwords and remote logging. On a box with key-only SSH, those cost time and RAM, and some create traps for automation. One example: password expiry makes `sudo` ask for a new password, which breaks Jerry. The dev-sec `os_hardening` and `ssh_hardening` roles are the best readable "what to change" reference. Read them, but don't run them unmodified. Their defaults include `net.ipv4.tcp_timestamps=0`, IPv6 RA off, 60-day password aging, auditd, and an SSH KEX list without ML-KEM. Lynis (upstream 3.1.7) and `ssh-audit` (3.9.0, run from the laptop) are the right measuring sticks. Run Lynis before and after setup and compare its hardening index and suggestions on the same box. Don't chase 100. Ubuntu's `usg` needs Ubuntu Pro (free for up to 5 personal machines) and covers 24.04 but not yet 26.04. It is a useful second opinion, not a tool to apply blindly. cloud-init user-data works on the big clouds (Hetzner, DigitalOcean, Vultr, Akamai/Linode), not on most cheap panel-based VPS hosts. So Jerry's SSH path stays primary. Ansible would give idempotence for free, but its control node is not supported on Windows without WSL, and Jerry is a learning project. A "check, apply, verify" triple per item in plain SSH is enough. Xray installers and panels (XTLS/Xray-install, 3x-ui, Marzban) do almost no system hardening. 3x-ui runs as root, opens a web panel, and its optional firewall menu does `ufw allow ssh`, which means port 22 only.

Date of research: 2026-12-18. Some pages (the DigitalOcean and Linode guides, the Lynis docs pages) could not be re-read this session. I fetched GitHub-hosted sources with `curl` from `raw.githubusercontent.com` and read them directly. Statements marked **(own knowledge)** were not re-checked this session.

---

## 0. Date-sensitive facts checked

| Fact | Value | Source |
|---|---|---|
| Ubuntu 26.04 LTS | Released (April 2026); 26.04.1 notes updated Aug 2026. sudo-rs is default `sudo`; rust-coreutils (except `cp`, `mv`, `rm`); chrony replaces systemd-timesyncd on new installs (NTS on); OpenSSH 10.2p1 (DSA gone, hybrid PQ KEX `mlkem768x25519-sha256` default); kernel 7.0; `/tmp` is tmpfs by default (since 24.10); kdump enabled by default on server installs; `apt-key` removed; cgroup v1 removed | [26.04 summary for LTS users](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/), [26.04 security blog](https://ubuntu.com/blog/ubuntu-26-04-lts-security-updates), [26.04.1 notes](https://documentation.ubuntu.com/release-notes/26.04/1/) |
| Debian 13 "trixie" | Current stable. `/etc/sysctl.conf` is no longer read (use `/etc/sysctl.d/*.conf`); `/tmp` is tmpfs (up to 50% RAM) and `/tmp` files are deleted after 10 days, `/var/tmp` after 30; OpenSSH 10.0p1; `last`/`lastb`/`lastlog` replaced by `wtmpdb`/`lastlog2` | [Debian 13 release notes](https://www.debian.org/releases/trixie/release-notes/), [bug about sysctl.conf note](https://lists.debian.org/debian-doc/2025/09/msg00000.html) |
| Debian 12 "bookworm" | Security support handed to the LTS team in mid-2026 (LTS to 2028-06-30, **own knowledge** for the end date) | [Debian news 2026-07-12](https://www.debian.org/News/2026/20260712.en.html) |
| CIS Ubuntu 24.04 | v1.0.0 (what USG implements) and v2.0.0 (333 controls; firewall section is UFW-only; nftables/iptables sections removed) | [USG CIS docs](https://ubuntu.com/security/certifications/docs/usg/cis), [ansible-lockdown UBUNTU24-CIS README](https://github.com/ansible-lockdown/UBUNTU24-CIS), [Tenable v2.0.0 L2 audit](https://www.tenable.com/audits/CIS_Ubuntu_Linux_24.04_LTS_v2.0.0_L2_Server) |
| CIS Ubuntu 26.04 | v1.0.0 published Sept 2026 | [CIS Sept 2026 update](https://www.cisecurity.org/insights/blog/cis-benchmarks-september-2026-update) |
| CIS Debian 13 | v1.0.0 (mid-2026), v1.1.0 (Sept 2026) | [CIS Sept 2026 update](https://www.cisecurity.org/insights/blog/cis-benchmarks-september-2026-update), [Tenable Debian 13 L1](https://www.tenable.com/audits/CIS_Debian_Linux_13_v1.0.0_L1_Server), [BigFix note](https://forum.bigfix.com/t/bigfix-compliance-new-cis-checklist-for-debian-linux-13-published-2026-6-17/54855) |
| CIS Debian 12 | v1.1.0 (as implemented in ComplianceAsCode) | [ComplianceAsCode `controls/cis_debian12.yml`](https://github.com/ComplianceAsCode/content/blob/master/controls/cis_debian12.yml) |
| USG | Profiles `cis_level1_server`, `cis_level2_server`, workstation variants, DISA-STIG; 20.04/22.04/24.04 only (26.04 not listed) | [USG docs](https://documentation.ubuntu.com/security/docs/compliance/usg/) |
| dev-sec hardening collection | 11.0.1 (2026-12-03); supports Ubuntu jammy/noble/resolute, Debian bookworm/trixie | [CHANGELOG](https://github.com/dev-sec/ansible-collection-hardening/blob/master/CHANGELOG.md), [os_hardening README](https://github.com/dev-sec/ansible-collection-hardening/tree/master/roles/os_hardening) |
| Lynis | Upstream 3.1.7 (2026-06-25); Debian 13 ships 3.1.4; Ubuntu 24.04 ships an older 3.0.x (**own knowledge**: 3.0.9) | [Lynis CHANGELOG](https://github.com/CISOfy/lynis/blob/master/CHANGELOG.md), [packages.debian.org trixie](https://packages.debian.org/source/trixie/lynis) |
| ssh-audit | 3.9.0 (2026-07-04); built-in policies and hardening guides for Ubuntu 26.04 and Debian 13 | [ssh-audit README](https://github.com/jtesta/ssh-audit) |
| pyinfra | 3.11.3 | [pyinfra CHANGELOG](https://github.com/pyinfra-dev/pyinfra/blob/3.x/CHANGELOG.md) |

---

## (a) Baselines and tools

### A1. CIS Benchmarks (Ubuntu 24.04 / 26.04, Debian 12 / 13)

**What it is.** It is a long consensus checklist from the Center for Internet Security. The PDF needs a free registration (**own knowledge**: free for non-commercial use). I did not use the PDF. I used the control lists that free tools ship: ComplianceAsCode's `controls/cis_ubuntu2404.yml` (v1.0.0), `cis_debian13.yml` (v1.0.0) and `cis_debian12.yml` (v1.1.0), plus Tenable's public audit pages and the ansible-lockdown README for v2.0.0.

**Profiles.** Level 1 is meant to be practical with little breakage. Level 2 is "defense in depth" and may break things. Server and Workstation are separate. On a server, ignore the GDM/X items in section 1.7.

**Structure of Level 1 Server and what matters here** (numbers from Ubuntu 24.04 v1.0.0; Debian 13 is similar):

| Section | Content | For a one-admin Xray VPS |
|---|---|---|
| 1.1.1 | Disable filesystem modules (cramfs, freevxfs, hfs, hfsplus, jffs2, usb-storage; L2: overlay, squashfs, udf). Debian 13 adds firewire-core | Cheap. Optional. Don't disable squashfs (snaps) or overlay (Docker) |
| 1.1.2 | `/tmp`, `/dev/shm` as separate mounts with nodev/nosuid/noexec; options for `/home`, `/var`, `/var/tmp`, `/var/log`, `/var/log/audit` if those are separate (separate partitions are L2) | `/tmp` and `/dev/shm` options: yes. Partitions: overkill on a VPS image |
| 1.2 | APT keys and repos, updates installed. Debian 13 adds `Signed-By` and keyring permissions | Yes (area 3) |
| 1.3 | AppArmor installed, enabled, profiles in enforce/complain (L2: all enforce) | Yes, check only |
| 1.4 | GRUB password, grub.cfg permissions | Overkill on a VPS (see B30) |
| 1.5 | ASLR, ptrace_scope, core dumps, prelink absent, Apport off. Debian 13 adds protected_hardlinks/symlinks, dmesg_restrict, kptr_restrict, systemd-coredump settings | Yes, mostly defaults |
| 1.6 | motd, `/etc/issue`, `/etc/issue.net` without OS info, permissions | Optional |
| 2.1 | ~20 server services "not in use" (avahi, cups, rpcbind, nfs, samba, snmp, ftp, squid, web servers, xinetd…), MTA local-only, "only approved services listening" | Yes. Mostly already absent. The listening check is the valuable part |
| 2.2 | Client packages absent (nis, rsh, talk, telnet, ldap-utils, ftp) | Cheap, optional |
| 2.3 | Exactly one time daemon, authorized servers | Yes (area 4) |
| 2.4 | cron enabled, cron file permissions, `cron.allow`/`at.allow` | Optional |
| 3.1–3.2 | IPv6 status identified, wireless/bluetooth off; L2 (Ubuntu) or L1 (Debian 13): dccp/tipc/rds/sctp modules off | Protocol modules: yes, cheap |
| 3.3 | Network sysctl: no forwarding, no redirects, no source routing, rp_filter, log_martians, syncookies, no IPv6 RA | Yes, with an IPv6 RA caveat |
| 4 | One firewall tool; default deny; loopback; rules for open ports. v2.0.0 and Debian 13: UFW only | Yes (area 2). L2 "outgoing deny" breaks Xray's outbound traffic |
| 5.1 | ~22 sshd settings, including ciphers/KEX/MACs and a PQ KEX item on Debian 13 | Yes (area 1) |
| 5.2 | sudo: installed, `use_pty`, logfile, timeout, `su` restricted; L2: no NOPASSWD | Partly. Conflicts with Jerry's need for non-interactive sudo at L2 only |
| 5.3–5.4 | PAM pwquality/faillock/pwhistory, password aging, UID 0, system account shells, root umask, shell timeout, user umask | Mostly overkill with key-only login. The account sanity checks are worth keeping |
| 6.1 | journald/rsyslog, log permissions, logrotate, remote logging | Local part: yes (area 4). Remote: overkill |
| 6.2 | auditd and ~20–37 audit rules (all L2) | Overkill |
| 6.3 | AIDE installed and run regularly (L1); audit tool integrity (L2) | Optional; heavy for 1 vCPU / 1 GB |
| 7.1 | Permissions on passwd/shadow/group/gshadow/shells/opasswd; world-writable, unowned, SUID/SGID review | Yes as a check; defaults are fine |
| 7.2 | No empty passwords, no duplicate UIDs/GIDs/names, shadow group empty, home dirs and dotfiles | Yes as a check |

**CIS values worth knowing** (from ComplianceAsCode variables for cis_ubuntu2404/cis_debian13): `PASS_MAX_DAYS 365`, `PASS_MIN_DAYS 1`, `PASS_WARN_AGE 7`, inactive lock after 45 days, faillock `deny=4` (Ubuntu) and `unlock_time=900`, pwquality `minlen=14`, `minclass=4`, `difok=2`, `maxrepeat=3`, history `remember=24`, `yescrypt`, umask `027`, `TMOUT` 15 min, sudo `timestamp_timeout` 15 min, sshd `MaxSessions 10`, `MaxStartups 10:30:60`, `LoginGraceTime 60`, keepalive count 3, `su` restricted via a dedicated empty group, postfix `inet_interfaces = loopback-only`.

**Verdict.** It is useful as a checklist to pick from. Don't apply all of Level 1 blindly on this box. It is a superset that assumes many users, a compliance auditor, and the disk layout chosen at install time. Level 2 is wrong for this case (auditd halt-on-full, outbound deny, all-AppArmor-enforce, separate partitions).

### A2. Ubuntu Security Guide (`usg`)

**What it is.** Canonical's CIS and DISA-STIG audit and remediation tool, built on OpenSCAP content. It is available with Ubuntu Pro. Personal Pro is free for up to 5 machines ([Ubuntu Pro pricing](https://ubuntu.com/pricing/pro), [launch post](https://ubuntu.com/blog/ubuntu-pro-beta-release)). Profiles: `cis_level1_server`, `cis_level2_server`, `cis_level1_workstation`, `cis_level2_workstation`, and DISA-STIG. Benchmark versions: CIS v1.0.0 on 24.04, STIG V1R1 on 24.04. The docs list 20.04, 22.04 and 24.04 only. **No 26.04 yet** ([USG docs](https://documentation.ubuntu.com/security/docs/compliance/usg/)).

**Commands** ([install](https://documentation.ubuntu.com/security/compliance/usg/install-usg/), [apply](https://documentation.ubuntu.com/security/compliance/usg/cis-comply/), [24.04 blog](https://www.ubuntu.com/blog/hardening-automation-for-cis-benchmarks-now-available-for-ubuntu-24-04-lts)):
```
sudo apt install ubuntu-advantage-tools     # Pro client (usually preinstalled)
sudo pro attach <token>                      # token from ubuntu.com/pro (free personal)
sudo pro enable usg
sudo apt install usg
sudo usg audit cis_level1_server             # writes an HTML/XML report (path printed at the end)
sudo usg generate-tailoring cis_level1_server tailor.xml   # then edit to switch rules off
sudo usg audit --tailoring-file tailor.xml
sudo usg fix  --tailoring-file tailor.xml    # applies changes; test on a throwaway box first
```
Canonical's own warnings: "there will likely be some rules within the profile that don't align with your own particular system setup", Level 2 "might negatively impact the operation of the system", and hardening an existing image "can take a long time due to filesystem checks". The 24.04 tailoring file lets you pick the firewall (nftables default, iptables or ufw) and the time daemon.

**How Jerry would use it.** Optional, Ubuntu 24.04 only. Use `usg audit` as a second audit next to Lynis. Pull the report with `scp` and diff it between runs. Do not run `usg fix` on the live box. It will also apply items this file marks as overkill (password aging, AIDE, faillock, auditd if L2, banner text).

**Verdict.** Good free auditor for 24.04. Remediation is too blunt for this case. It doesn't help on Debian or 26.04 (yet).

**Free equivalents.** The same rules come from [ComplianceAsCode](https://github.com/ComplianceAsCode/content) as OpenSCAP data streams (`oscap xccdf eval --profile cis_level1_server …`). [ansible-lockdown](https://github.com/ansible-lockdown/UBUNTU24-CIS) ships free Ansible remediation roles: `UBUNTU24-CIS` (benchmark v2.0.0) and `DEBIAN12-CIS`. Its README says plainly: "This role **will make changes to the system** which may have unintended consequences", "Check mode is not supported", and "developed against a clean install". Disruptive controls (pam-auth-update profile changes, password aging on existing accounts, locking accounts without a valid shell) are gated by `ubtu24cis_disruption_high`, which defaults to `true`. Verdict: same as USG. Use it as a reference, not as a dependency.

### A3. dev-sec.io: `devsec.hardening` collection (`os_hardening`, `ssh_hardening`) and the InSpec baselines

**What it is.** A long-lived open-source Ansible collection, version 11.0.1. It supports Ubuntu 22.04/24.04/26.04 and Debian 12/13. A matching test suite exists: `linux-baseline` and `ssh-baseline`, which are InSpec profiles. Everything below was read from the role source on `master` ([repo](https://github.com/dev-sec/ansible-collection-hardening)).

**What `os_hardening` changes (defaults, Debian/Ubuntu path):**

| Area | Exact change |
|---|---|
| sysctl | Writes `/etc/sysctl.d/90-dev-sec.conf` (mode 0440). Sets `fs.protected_hardlinks=1`, `fs.protected_symlinks=1`, `fs.protected_fifos=1`, `fs.protected_regular=2`, `fs.suid_dumpable=0`, `kernel.core_uses_pid=1`, `kernel.kptr_restrict=2`, `kernel.kexec_load_disabled=1`, `kernel.sysrq=0`, `kernel.randomize_va_space=2`, `kernel.yama.ptrace_scope=2`, `net.ipv4.ip_forward=0`, `net.ipv6.conf.all.forwarding=0`, `rp_filter=1` (all/default), `icmp_echo_ignore_broadcasts=1`, `icmp_ignore_bogus_error_responses=1`, `icmp_ratelimit=100`, `icmp_ratemask=88089`, **`net.ipv4.tcp_timestamps=0`**, `arp_ignore=1`, `arp_announce=2`, `tcp_rfc1337=1`, `tcp_syncookies=1`, `shared_media=1`, no source routing (v4+v6), `send_redirects=0`, `log_martians=1`, `accept_redirects=0` (v4+v6), `secure_redirects=0`, **`net.ipv6.conf.{all,default}.accept_ra=0`, `autoconf=0`, `router_solicitations=0`, `accept_ra_defrtr=0`, `accept_ra_pinfo=0`, `accept_ra_rtr_pref=0`, `dad_transmits=0`, `max_addresses=1`**, `vm.mmap_min_addr=65536`, `vm.mmap_rnd_bits=32`, `vm.mmap_rnd_compat_bits=16`. On Debian it also adds `kernel.unprivileged_userns_clone=0` and `kernel.unprivileged_bpf_disabled=1`. **Skipped automatically when the virtualization type is docker, lxc or openvz.** |
| Module blacklist | `/etc/modprobe.d/dev-sec.conf` for cramfs, freevxfs, jffs2, hfs, hfsplus, squashfs, udf, vfat, dccp, rds, sctp, tipc. It drops `vfat` if `/sys/firmware/efi` exists and drops any filesystem currently mounted |
| login.defs | Template: `UMASK 027`, `PASS_MAX_DAYS 60`, `PASS_WARN_AGE 7`, `LOGIN_RETRIES 5`, `LOGIN_TIMEOUT 60`, `ENCRYPT_METHOD SHA512` with `SHA_CRYPT_MIN/MAX_ROUNDS 640000`, `DEFAULT_HOME no`, UID/GID ranges, `LOG_OK_LOGINS yes`, `SYSLOG_SU_ENAB yes` |
| User accounts | Sets password ageing (max 60, warn 7) on **existing** regular users that have a password. Sets `/usr/sbin/nologin` and a locked `*` password on all system accounts (UID 1–999) except an ignore list. `chmod 0700` on root's and users' home directories |
| PAM | Removes `libpam-ccreds`. Installs `libpam-passwdqc` (`min=disabled,disabled,16,12,8`). On PAM ≥1.4 it writes `/etc/security/faillock.conf` and pam-configs for faillock (5 tries, 600 s lockout). Runs `pam-auth-update --package`. Adds `no_pass_expiry` to `pam_unix` account so SSH-key logins still work when a password is expired |
| Core dumps | `/etc/security/limits.d/10.hardcore.conf` with `* hard core 0`; `/etc/systemd/coredump.conf.d/custom.conf`; `/etc/profile.d/pinerolo_profile.sh` (ulimit) |
| Shell | `/etc/profile.d/tmout.sh` (`os_security_auto_logout`, default 0 = off) |
| Mounts | Remounts `/proc` with `rw,nosuid,nodev,noexec,relatime,hidepid=2`. Enforces options for `/dev` (`nosuid,noexec`), `/dev/shm` (`nosuid,nodev,noexec`), `/run` (`nosuid,nodev`). `/tmp`, `/var`, `/var/tmp`, `/var/log`, `/home`, `/boot` options only if you enable them |
| Permissions | `go-w` on files in PATH dirs. `/etc/shadow`, `/etc/gshadow` (and `-` backups) `root:shadow 0640`. `/etc/passwd`, `/etc/group` `0644`. `/bin/su` set to `root:root 0750`. cron files and dirs `og-rwx`. Removes SUID/SGID from a blacklist |
| Packages | Purges `xinetd`, `inetd`, `ypserv`, `telnet-server`, `rsh-server`, `prelink` |
| auditd | **Installs auditd by default** (`os_auditd_enabled: true`), writes `auditd.conf`, masks `systemd-journald-audit.socket` |
| ufw | Writes `/etc/default/ufw` (input DROP, output ACCEPT, forward DROP, IPv6 on). It doesn't enable ufw |
| ctrl-alt-del | `systemctl mask ctrl-alt-del.target`, but only if `os_ctrlaltdel_disabled: true` (default false) |
| Others | `/etc/securetty` (console, tty1–6), removes `.rhosts`/`hosts.equiv` and `.netrc` |

**What `ssh_hardening` changes (defaults):** `PermitRootLogin no`, `PasswordAuthentication no`, `AuthenticationMethods publickey`, `KbdInteractive/ChallengeResponse no`, `MaxAuthTries 2`, `MaxSessions 10`, `MaxStartups 10:30:60`, `LoginGraceTime 30s`, `ClientAliveInterval 300`, `ClientAliveCountMax 3`, `AllowTcpForwarding no`, `AllowAgentForwarding no`, `X11Forwarding no`, `PermitTunnel no`, `GatewayPorts no`, `UseDNS no`, `Compression no`, `LogLevel VERBOSE`, `PrintMotd no`, `PrintLastLog no`, `DebianBanner no`, `PermitUserEnvironment no`, `StrictModes yes`, SFTP with chroot and umask 0027, moduli with `< 2048` bits removed, RSA host key 4096. Crypto lists are pinned. For OpenSSH ≥ 8.5 the KEX list is `sntrup761x25519-sha512@openssh.com, curve25519-sha256@libssh.org, diffie-hellman-group-exchange-sha256`, **with no `mlkem768x25519-sha256`**, which is the default PQ KEX on OpenSSH 10.x (Debian 13 and Ubuntu 26.04). Release 11.0.1 also disables Ubuntu's `ssh.socket` activation and goes back to `ssh.service`.

**The defaults that hurt this box:**
- `net.ipv4.tcp_timestamps=0`. The old reason (uptime leak) no longer holds. Linux has randomized timestamp offsets per connection since 4.10 **(own knowledge)**. Timestamps help PAWS and RTT measurement on a busy proxy. Lynis accepts `0|1`.
- `accept_ra=0` and `autoconf=0` break IPv6 if the provider uses SLAAC through the kernel.
- `PASS_MAX_DAYS 60` on existing users means the admin password expires and `sudo` then asks for a new one, which breaks automation. `no_pass_expiry` only saves the SSH login, not sudo **(own knowledge for the sudo behaviour)**.
- auditd is installed by default and costs RAM and disk.
- `hidepid=2` and `ptrace_scope=2` add little value with one admin.
- The SSH KEX pin downgrades OpenSSH 10.x from ML-KEM to sntrup.

You can override all of these (`sysctl_overwrite`, `os_user_pw_ageing: false`, `os_auditd_enabled: false`, `ssh_kex: [...]`).

**`linux-baseline` / `ssh-baseline`.** These are InSpec profiles that test the same things ([linux-baseline](https://github.com/dev-sec/linux-baseline), v2.11.0; [ssh-baseline](https://github.com/dev-sec/ssh-baseline)). Chef InSpec 6+ needs a license key ([Chef licensing](https://docs.chef.io/inspec/license)). The free community build is Cinc Auditor ([cinc-project/auditor](https://github.com/cinc-project/auditor)). It runs **from the laptop over SSH** and installs nothing on the server: `cinc-auditor exec https://github.com/dev-sec/linux-baseline -t ssh://admin@HOST:PORT -i ~/.ssh/key --sudo`. Inputs such as `sysctl_forwarding`, `login_defs_passmaxdays` and `mount_exec_blocklist` let you encode your own choices.

**Verdict.** It is the best concrete "what to change" reference, and the code is short and readable. As a dependency it is wrong for Jerry: it needs Ansible and a dozen overrides. The InSpec baselines via Cinc Auditor are a good optional external check, run from the laptop.

### A4. Lynis

**What it is.** A shell-script auditor from CISOfy (GPLv3). It runs on the host, changes nothing, and checks about 300 things in groups: boot and services, kernel, memory and processes, users/groups/authentication, shells, filesystems, USB/storage, NFS, name services, ports and packages, networking, printers, email, firewalls, web servers, SSH, SNMP, databases, PHP, logging, insecure services, banners, scheduled tasks, accounting, time, cryptography, virtualization and containers, MAC frameworks (AppArmor), file integrity, malware tools, file permissions, home directories, kernel hardening (sysctl), and compilers. Examples verified in the source: `BOOT-5122` GRUB password, `BOOT-5264` runs `systemd-analyze security`, `KRNL-6000` compares sysctl to the profile, `SHLL-6220` idle timeout, `SHLL-6230` umask, `SCHD-7718/7720` at users, `BANN-7126/7130` banners, `STRG-1846` firewire, `HRDN-7222` compilers, `HRDN-7230` malware scanner, `PKGS-7346` unpurged packages, `PKGS-7392` pending security updates, `PKGS-7420` auto-update tool ([include/tests_*](https://github.com/CISOfy/lynis/tree/master/include)).

**Hardening index.** Each test adds points (`AddHP current max`). The index is points earned divided by points possible × 100 ([include/functions](https://github.com/CISOfy/lynis/blob/master/include/functions), [linux-audit.com on the index](https://linux-audit.com/lynis/lynis-hardening-index/)). It only makes sense as a **delta on the same box with the same Lynis version**. Don't compare across machines or versions. Don't chase 100. The default profile expects `kernel.modules_disabled=1`, which blocks all later module loading (nftables helpers, `tcp_bbr` if built as a module) ([default.prf](https://github.com/CISOfy/lynis/blob/master/default.prf)).

**Install the current version** (the distro package lags, and since 3.1.6 Lynis warns about versions older than 6 months):
```
# Option 1: CISOfy community repo (third-party APT repo). Keep the key scoped with signed-by:
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL https://packages.cisofy.com/keys/cisofy-software-public.key | sudo gpg --dearmor -o /etc/apt/keyrings/cisofy.gpg
echo "deb [arch=amd64,arm64 signed-by=/etc/apt/keyrings/cisofy.gpg] https://packages.cisofy.com/community/lynis/deb/ stable main" | sudo tee /etc/apt/sources.list.d/cisofy-lynis.list
sudo apt update && sudo apt install lynis && lynis show version
# Option 2: no repo. Pin a git tag and run in place (nothing installed system-wide):
sudo git clone --depth 1 --branch 3.1.7 https://github.com/CISOfy/lynis /opt/lynis && sudo chown -R root:root /opt/lynis
cd /opt/lynis && sudo ./lynis audit system --cronjob
```
CISOfy's own page puts the key in `/etc/apt/trusted.gpg.d/`, which makes it trusted for *all* repos ([CISOfy repo page](https://packages.cisofy.com/community/)). Use `/etc/apt/keyrings` instead. This is also what CIS Debian 13 item 1.2.1.1 ("sources use Signed-By") wants.

**How Jerry uses it** (measuring stick, before and after):
```
ssh <alias> "sudo lynis audit system --cronjob --no-colors >/dev/null 2>&1; sudo cat /var/log/lynis-report.dat" > lynis-<date>.dat
grep '^hardening_index=' lynis-<date>.dat
grep -E '^(warning|suggestion)\[\]=' lynis-<date>.dat      # format: TEST-ID|text|details|solution|
```
`--cronjob` means no colours, no questions, no pauses ([man page](https://github.com/CISOfy/lynis/blob/master/lynis.8)). Accepted deviations go into `/etc/lynis/custom.prf` as `skip-test=AUTH-9286` (password aging) or `skip-test=SSH-7408:port`, so the report stays focused. Typical fresh-box suggestions that are **not worth doing here**: GRUB password, legal banners, password aging and strength module, separate partitions, malware scanner, process accounting, auditd rules, `kernel.modules_disabled`. **(own knowledge)**: fresh Ubuntu/Debian VPS images usually score around 55–65. A sensible hardened box lands around 70–80.

**Verdict.** Recommended as the measuring stick. Run it once before any change, once after setup, and then monthly or after big changes through a timer. Jerry stores the `.dat` files on the laptop and diffs them.

### A5. `ssh-audit`

**What it is.** A Python tool that connects to an SSH server and grades its banner, KEX, host keys, ciphers and MACs. It knows about known CVEs, PQ readiness (3.9.0 warns on non-PQ KEX) and DHEat rate limits. It also has policy files and built-in hardening guides ([repo](https://github.com/jtesta/ssh-audit)). Version 3.9.0 (2026-07-04) has policies and guides for Ubuntu 24.04, Ubuntu 26.04, Debian 12 and Debian 13, and OpenSSH 10.0–10.4. Install on the laptop with `pip3 install ssh-audit` (or `uv tool install ssh-audit` / `pipx`), snap, or Docker. Debian and Ubuntu also package it, but the packages lag.

**How Jerry uses it** (from the laptop; nothing on the server):
```
read HOST PORT < <(ssh -G <alias> | awk '$1=="hostname"{h=$2} $1=="port"{p=$2} END{print h, p}')
ssh-audit -p "$PORT" "$HOST"                    # human report
ssh-audit -L                                    # list built-in policies (exact names)
ssh-audit -P "<policy name from -L>" -p "$PORT" "$HOST"   # exit code != 0 on failure
ssh-audit --list-hardening-guides ; ssh-audit --get-hardening-guide "<name>"
```
`ssh-audit` doesn't read `~/.ssh/config`, so Jerry has to resolve the alias with `ssh -G`. By default it runs a connection-rate test. Use `--skip-rate-test` when fail2ban or OpenSSH `PerSourcePenalties` (OpenSSH ≥ 9.8) is active, so the laptop's IP doesn't get penalised.

**Verdict.** Recommended. It is the cheapest way to check SSH crypto and catch config drift after OpenSSH upgrades, and it runs where Jerry runs.

### A6. Debian Security Manual and Debian wiki hardening pages

- **Securing Debian Manual** (package `harden-doc`, version 3.19 / `3.19+nmu1` in stable) ([manual](https://www.debian.org/doc/manuals/securing-debian-manual/changelog.en.html), [package](https://packages.debian.org/stable/harden-doc)). The content is old (sysvinit era, few systemd mentions) **(own knowledge for the age)**. The principles still hold: minimal services, no remote root login, restricted `su`, AppArmor, tmp mount options, tripwire/AIDE. The commands often don't. Verdict: background reading only.
- **wiki.debian.org/Hardening** is about **compiler hardening flags for package builds** (PIE, RELRO, stack protector, `dpkg-buildflags`), not about admin hardening ([page](https://wiki.debian.org/Hardening), [walkthrough](https://wiki.debian.org/HardeningWalkthrough)). It doesn't matter for this checklist. Debian packages already ship with those flags.
- **wiki.debian.org/AppArmor/HowToUse** and the [Debian Handbook AppArmor chapter](https://www.debian.org/doc/manuals/debian-handbook/sect.apparmor.en.html) say AppArmor is on by default since Debian 10. They show `aa-status`, `aa-enforce` and `aa-complain` ([wiki](https://wiki.debian.org/AppArmor/HowToUse/)).
- The Debian 13 release notes matter more than any of these for this checklist: `/etc/sysctl.conf` ignored, `/tmp` tmpfs and cleanup, OpenSSH 10, wtmpdb.

### A7. "Initial server setup" guides (DigitalOcean, Linode/Akamai)

The pages could not be re-fetched during this research. The step lists below are **(own knowledge)**; the links are the current URLs.
- **DigitalOcean**, [Initial Server Setup with Ubuntu](https://www.digitalocean.com/community/tutorials/initial-server-setup-with-ubuntu): (1) log in as root, (2) `adduser sammy`, (3) `usermod -aG sudo sammy`, (4) `ufw app list`, `ufw allow OpenSSH`, `ufw enable`, (5) copy root's keys to the user with `rsync --archive --chown=sammy:sammy ~/.ssh /home/sammy`, then test login in a new session. It does not disable password auth or root login in that guide. DO's [production-ready Droplet](https://docs.digitalocean.com/products/droplets/getting-started/recommended-droplet-setup) page adds monitoring and backups.
- **Linode/Akamai**, [Set up and secure a compute instance](https://techdocs.akamai.com/cloud-computing/docs/set-up-and-secure-a-compute-instance): update packages, set timezone, set hostname and `/etc/hosts`, add a limited sudo user, upload an SSH key, harden sshd (no root login, no password auth, optionally `AddressFamily inet`), fail2ban, remove unused network-facing services (`ss -atpu`), configure a firewall. Akamai also has a [cloud-init version](https://www.linode.com/docs/guides/configure-and-secure-servers-with-cloud-init).

**Cross-check of the order.** Both put "new user with key, test it" before "disable root and passwords", and "allow SSH in the firewall" before "enable the firewall". Neither covers what this area adds: a baseline audit first, sysctl/modules/mounts/core dumps, verifying after a reboot, or re-auditing. Suggested order for Jerry:
1. Gather facts and audit (B1, B2: virt type, OS version, Lynis "before", `ss` listeners).
2. `apt update && apt full-upgrade` (area 3).
3. Admin user and key, then test a new SSH session (area 1).
4. sshd drop-in, then `sshd -t`, reload, test in a second session (area 1).
5. Firewall: allow the SSH port first, then enable (area 2).
6. Lock root's password and disable root SSH (area 1).
7. System hardening from this file (sysctl, modules, mounts, core dumps, AppArmor check).
8. Time, logs, swap, auto-updates (areas 3 and 4).
9. Install Xray (area 5).
10. **Reboot**, then re-verify everything: mounts, sysctl, modprobe, firewall and Xray all have to survive a reboot.
11. Lynis "after", `ssh-audit`, listener allowlist. Save the reports.

### A8. cloud-init user-data (first-boot setup)

**What it is.** It reads instance metadata and "user-data" (`#cloud-config` YAML or a script) on first boot. Relevant modules: `users_groups`, `ssh` (authorized keys, host keys), `set_passwords` (`ssh_pwauth`), `package_update_upgrade_install`, `write_files`, `runcmd`, `ntp`, `timezone`. Datasources include Akamai (Linode), DigitalOcean, Vultr, EC2, GCE, Azure, Oracle, OpenStack, ConfigDrive, NoCloud, Scaleway and UpCloud ([datasource list in the cloud-init repo](https://github.com/canonical/cloud-init/blob/main/doc/rtd/reference/datasources.rst), [Akamai datasource](https://github.com/canonical/cloud-init/blob/main/doc/rtd/reference/datasources/akamai.rst)).

**Provider support.** Hetzner Cloud ("Cloud config" field, **own knowledge**), DigitalOcean ("User data", **own knowledge**), [Vultr](https://docs.vultr.com/how-to-deploy-a-vultr-server-with-cloudinit-userdata/), Akamai/Linode Metadata ([guide](https://www.linode.com/docs/guides/configure-and-secure-servers-with-cloud-init)), [RamNode](https://ramnode.com/support/documentation/cloud-vps/cloud-init-user-data), [Tilaa](https://support.tilaa.com/hc/en-us/articles/228652567-Automating-First-Boot-with-Cloud-init-User-Data) and [EDIS](https://docs.edisglobal.com/vps-management/edis-cloud-init-vps-installation.md) all accept user-data. Hostinger documents cloud-init on its VPS ([page](https://www.hostinger.com/support/9553229-understanding-cloud-init-on-hostinger-vps/)). Many budget KVM sellers run SolusVM or Virtualizor panels. Those often use cloud-init (or ConfigDrive) only to inject the root password, SSH key and network config, and don't offer a user-data field to the buyer. SolusVM documents first-boot scripts as something the *provider* wires up through WHMCS ([SolusVM KB](https://support.solusvm.com/hc/en-us/articles/13266436327959-How-to-add-a-first-boot-script-for-SolusIO-VPS-created-via-WHMCS-VPS-Provisioning-module)). The claim about budget sellers is **(own knowledge, typical)**.

**Leftovers cloud-init puts on images even when you never used user-data** (verified in source):
- `/etc/ssh/sshd_config.d/50-cloud-init.conf`, written by `set_passwords` when `sshd_config` includes the `.d` directory. It contains `PasswordAuthentication yes` when the provider set a password ([ssh_util.py](https://github.com/canonical/cloud-init/blob/main/cloudinit/ssh_util.py), [cc_set_passwords.py](https://github.com/canonical/cloud-init/blob/main/cloudinit/config/cc_set_passwords.py)).
- `/etc/sudoers.d/90-cloud-init-users` ([distros/__init__.py](https://github.com/canonical/cloud-init/blob/main/cloudinit/distros/__init__.py)).
- Network config such as `/etc/netplan/50-cloud-init.yaml` **(own knowledge)**.

Check with `cloud-init status --long` and `ls /etc/cloud/cloud.cfg.d/ /etc/ssh/sshd_config.d/ /etc/sudoers.d/`.

**Fit for Jerry.** Jerry works over SSH after boot, and the target is "any VPS that gives a root password", so cloud-init can't be the main path. Optional extra: Jerry could *also emit* a `#cloud-config` file with the same user, key and sshd drop-in, for providers that accept it. That cuts the window during which root/password SSH is open. Minimal shape:
```yaml
#cloud-config
users:
  - name: admin
    groups: [sudo]
    shell: /bin/bash
    sudo: "ALL=(ALL) NOPASSWD:ALL"   # area 1 decides; fails CIS L2 5.2.4
    ssh_authorized_keys: ["ssh-ed25519 AAAA... jerry"]
ssh_pwauth: false
disable_root: true
package_update: true
package_upgrade: true
write_files:
  - path: /etc/ssh/sshd_config.d/00-jerry.conf
    permissions: "0600"
    content: |
      PermitRootLogin no
      PasswordAuthentication no
      KbdInteractiveAuthentication no
```
**Verdict.** Optional. Note the leftovers in every case (area 1 must handle `50-cloud-init.conf`).

### A9. Ansible versus plain shell commands over SSH (for Jerry)

| | Ansible (+ dev-sec roles) | Plain `ssh <alias> "<cmd>"` from Jerry |
|---|---|---|
| Transport | OpenSSH; reads `~/.ssh/config` aliases **(own knowledge)** | Same |
| Server needs | Python 3 on the managed node ([Ansible docs](https://docs.ansible.com/ansible/latest/installation_guide/intro_installation.html)). Present on Ubuntu/Debian cloud images | A POSIX shell |
| Laptop needs | Linux or macOS. **Windows only through WSL** ("Windows without WSL is not natively supported as a control node", same doc) | Python + OpenSSH client (any OS) |
| Idempotence | Built in: modules check state first; `--check --diff` dry run; handlers restart only on change | Jerry must write it |
| Ready-made content | dev-sec, ansible-lockdown | None |

**What Jerry would have to reimplement (and should, as a pattern):**
1. Fact gathering (OS ID/version, virt type, OpenSSH version, IPv6 mode).
2. Per item: `check` (read-only command, exit 0 = already compliant), `apply`, `verify`.
3. Own whole drop-in files (`/etc/ssh/sshd_config.d/00-jerry.conf`, `/etc/sysctl.d/90-jerry-*.conf`, `/etc/modprobe.d/90-jerry.conf`, `/etc/sudoers.d/90-jerry`) instead of editing lines in vendor files. That avoids "lineinfile" logic and survives package upgrades.
4. Atomic writes (`install -m MODE -o USER -g GROUP tmp dst`, or write a temp file then `mv`).
5. Validate before reload: `sshd -t`, `visudo -cf`, `nft -c -f`, `systemd-analyze verify`.
6. "Changed" tracking, so services restart only when needed.
7. Backups of anything replaced.
8. Non-interactive sudo (`sudo -n`) and clear exit codes.

That is maybe 150–300 lines of Python. It is a good learning exercise and needs no extra dependency.

**Middle ground.** [pyinfra](https://github.com/pyinfra-dev/pyinfra) (3.11.3) "turns Python code into shell commands" with idempotent operations, diffs and dry runs, over SSH. It is a library Jerry could call, and it needs no agent. **Verdict.** For Jerry, keep plain SSH with the check/apply/verify pattern. Use dev-sec's code as the reference for *what* to set. pyinfra is the upgrade path if you later want idempotence without writing it himself. Running full Ansible from Jerry is possible (`ansible-playbook -i '<alias>,' …`) but adds a heavy dependency, and doesn't work on Windows without WSL.

### A10. Xray installers and panels: what they do beyond Xray, and what they skip

Read from the current scripts on GitHub.

| | XTLS/Xray-install (`install-release.sh`) | 3x-ui (`install.sh` + `x-ui.sh` menu) | Marzban (`Marzban-scripts/marzban.sh`) |
|---|---|---|---|
| Runs as | Creates a dedicated **`xray` user** with `systemd-sysusers` (no longer `nobody`); unit has `User=xray`, `CapabilityBoundingSet`/`AmbientCapabilities=CAP_NET_ADMIN CAP_NET_BIND_SERVICE CAP_NET_RAW`, `NoNewPrivileges=yes`, `UMask=0077`, `LimitNOFILE=1000000`, `Restart=on-failure` | Panel `x-ui` **runs as root** (the unit comment says so on purpose), with `NoNewPrivileges=yes`, `ProtectSystem=full`, no `PrivateTmp`. Xray runs as a child process | Docker container with `network_mode: host`; data in `/var/lib/marzban`, app in `/opt/marzban` |
| Files | `/usr/local/bin/xray`, `/usr/local/etc/xray/config.json` (`root:xray 0640`, dir `0750`), `/usr/local/share/xray/*.dat`, `/var/log/xray/` (`0700 xray`), `/etc/systemd/system/xray.service` and `xray@.service` | `/usr/local/x-ui/`, DB and `install-result.env` in `/etc/x-ui/` (0700), logs `/var/log/x-ui/` | `/opt/marzban/docker-compose.yml`, `.env` |
| Extra system changes | Installs curl/unzip; checks SHA-256 against the release `.dgst`; optional `--logrotate` adds `logrotate@.timer` and `/etc/logrotate.d/xray`; `update-geodata` action (no timer) | Installs `curl tar tzdata socat ca-certificates openssl cron`; random panel port, user, password and web base path; acme.sh with a cron job and `--standalone` on port 80 for TLS (panel served over plain HTTP if TLS is skipped); optional menus: BBR (writes `/etc/sysctl.d/99-bbr-x-ui.conf`), ufw (`ufw allow ssh`, `http`, `https`, `2053/tcp`, `2096/tcp`, then `ufw --force enable`), fail2ban "IP limit" jails (also tweaks the sshd jail backend), optional PostgreSQL | Installs Docker with `curl -fsSL https://get.docker.com \| sh`; optional MariaDB/MySQL; optional cron backup to Telegram |
| Skips | Firewall, SSH, updates, sysctl/BBR, time, swap, monitoring, **auto-update of Xray itself**, geodata timer | Admin user, SSH hardening, auto security updates, swap, journald limits; **`ufw allow ssh` means port 22 only**, so with a custom SSH port the menu can lock you out; panel exposed to the Internet unless bound to 127.0.0.1 and reached via SSH tunnel (menu option `-listenIP 127.0.0.1` exists) | All host hardening; Docker adds a large attack surface and RAM use. Upstream development has slowed and the PasarGuard fork offers a migration ([PasarGuard migration](https://docs.pasarguard.org/en/migration)), **(own knowledge for the "slowed" part)** |

**Gotchas for Jerry:**
- `install-release.sh --local` runs the downloaded binary from `mktemp -d` (in `/tmp`) to check its version. A `noexec` `/tmp` breaks that, so run it with `TMPDIR=/root/tmp`.
- Many one-click scripts append to `/etc/sysctl.conf`. On Debian 13 that file is **ignored**, so their tuning silently disappears after a reboot.
- Jerry should install with the official Xray-install script (area 5) and do all host hardening itself.

Sources: [Xray-install](https://github.com/XTLS/Xray-install/blob/main/install-release.sh), [3x-ui install.sh](https://github.com/MHSanaei/3x-ui/blob/main/install.sh), [3x-ui x-ui.sh](https://github.com/MHSanaei/3x-ui/blob/main/x-ui.sh), [3x-ui unit](https://github.com/MHSanaei/3x-ui/blob/main/x-ui.service.debian), [Marzban-scripts](https://github.com/Gozargah/Marzban-scripts/blob/master/marzban.sh), [Marzban](https://github.com/Gozargah/Marzban).

---

## (b) Items the baselines include

Format per item: **What and why / How / Kind / Automation / Priority / Sources.** "Owned by area N" means another researcher covers the details. The item is listed here because a baseline contains it, and only the baseline-specific notes are given.

Short source keys used below:
- **CIS-U24** = [ComplianceAsCode cis_ubuntu2404.yml](https://github.com/ComplianceAsCode/content/blob/master/controls/cis_ubuntu2404.yml) (CIS Ubuntu 24.04 v1.0.0)
- **CIS-D13** = [ComplianceAsCode cis_debian13.yml](https://github.com/ComplianceAsCode/content/blob/master/controls/cis_debian13.yml)
- **DEVSEC** = [dev-sec os_hardening / ssh_hardening](https://github.com/dev-sec/ansible-collection-hardening)
- **LYNIS** = [Lynis tests and default.prf](https://github.com/CISOfy/lynis)

### Measuring and gating

**B1. Confirm virtualization type and kernel control**
- *What and why:* Sysctl, kernel modules, AppArmor, mount units and BBR all need your own kernel (KVM). On OpenVZ or LXC "VPS" plans most kernel items fail or don't apply. dev-sec skips its sysctl block on docker/lxc/openvz.
- *How:* `systemd-detect-virt` (expect `kvm`, `qemu`, `microsoft`, `xen` or `vmware`); `uname -r`; `cat /sys/kernel/security/lsm`; `. /etc/os-release; echo $ID $VERSION_ID`; `sshd -V 2>&1`.
- *Kind:* one-time (facts, re-read each run). *Automation:* script. *Priority:* **must**. It is cheap and decides which items apply.
- *Sources:* DEVSEC `tasks/sysctl.yml`; LYNIS virtualization tests.

**B2. Lynis audit before and after, with saved reports**
- *What and why:* An objective before/after measure and a drift check later on. See A4.
- *How:* Install the upstream version (A4). Run `sudo lynis audit system --cronjob`. Pull `/var/log/lynis-report.dat` to the laptop. Compare `hardening_index`, `warning[]` and `suggestion[]`. Record accepted deviations in `/etc/lynis/custom.prf` (`skip-test=...`). Optional monthly systemd timer.
- *Kind:* ongoing. *Automation:* script or timer. *Priority:* **recommended**.
- *Sources:* [Lynis](https://github.com/CISOfy/lynis), [CISOfy repo](https://packages.cisofy.com/community/), [hardening index](https://linux-audit.com/lynis/lynis-hardening-index/).

**B3. ssh-audit from the laptop**
- *What and why:* Grades the SSH algorithms and checks them against the built-in Ubuntu 24.04/26.04 and Debian 12/13 policies. It catches config drift after OpenSSH upgrades.
- *How:* See A5. `ssh-audit -P "<policy>" -p PORT HOST --skip-rate-test`; a non-zero exit means failure.
- *Kind:* ongoing (after SSH changes and OpenSSH upgrades). *Automation:* script (local). *Priority:* **recommended**.
- *Sources:* [ssh-audit](https://github.com/jtesta/ssh-audit).

**B4. Only approved services are listening (CIS-U24 2.1.22 / CIS-D13 2.1.23)**
- *What and why:* The single most useful CIS service check. Anything listening that you didn't plan for is attack surface.
- *How:* `sudo ss -Htulpn` compared with an allowlist: `sshd` on the SSH port, `xray` on 443/tcp, and loopback only for `systemd-resolved` (127.0.0.53/127.0.0.54:53), `chronyd` (127.0.0.1/::1:323) and any Xray API port. Also run `systemctl list-units --type=service --state=running --no-legend`. Report any difference.
- *Kind:* ongoing. *Automation:* script or timer (alerting is area 6). *Priority:* **must**.
- *Sources:* CIS-U24, CIS-D13.

**B5. Service sandboxing score (`systemd-analyze security`, Lynis BOOT-5264)**
- *What and why:* Shows how exposed each service is (0–10). Xray's unit from Xray-install is already partly sandboxed. A drop-in can add `ProtectSystem=strict`, `ProtectHome=yes`, `PrivateTmp=yes`, `ProtectKernelTunables=yes` and `RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX`. This is the practical alternative to writing an AppArmor profile for Xray.
- *How:* `systemd-analyze security xray.service`. Re-check after every change to the drop-in. The drop-in itself is owned by area 5.
- *Kind:* one-time, plus a check after Xray updates. *Automation:* script. *Priority:* **recommended**.
- *Sources:* LYNIS `tests_boot_services` (BOOT-5264); [Xray-install unit](https://github.com/XTLS/Xray-install/blob/main/install-release.sh).

### Packages and services

**B6. Remove unneeded server and client packages (CIS 2.1.x, 2.2.x, 1.5.4 prelink; DEVSEC package purge)**
- *What and why:* Less code means less to patch and less attack surface. On a fresh VPS image most CIS-listed services are absent already. Check anyway, and purge leftovers.
- *How:* `dpkg -l | awk '$1=="ii"{print $2}'` checked against a deny list: xinetd, inetd, ypserv, rsh-server, telnetd, prelink, avahi-daemon, cups, rpcbind, nfs-kernel-server, samba, snmpd, tftpd-hpa, vsftpd, squid, apache2, nginx (unless used), dnsmasq, slapd, dovecot, nis, rsh-client, talk, telnet, ldap-utils, ftp. Purge with `apt-get purge -y <pkgs> && apt-get autoremove --purge -y`. Purge "rc" leftovers with `dpkg -l | awk '/^rc/{print $2}' | xargs -r apt-get purge -y` (Lynis PKGS-7346). Image-specific candidates on Ubuntu Server: `snapd`, `lxd-installer`, `multipath-tools`, `open-iscsi`, `udisks2`, `fwupd`, `ModemManager`, `apport`, `popularity-contest` **(own knowledge; confirm on the actual image before removing)**.
- *Kind:* one-time. *Automation:* script. *Priority:* **recommended**.
- *Sources:* CIS-U24 2.1–2.2; DEVSEC `tasks/apt.yml`; LYNIS `tests_ports_packages`.

**B7. Mail transfer agent absent or loopback-only (CIS-U24 2.1.21 / CIS-D13 2.1.22)**
- *What and why:* An Internet-facing MTA on a proxy box is pure risk.
- *How:* `ss -Htlnp '( sport = :25 or sport = :465 or sport = :587 )'` should be empty or loopback only. For postfix: `postconf -e 'inet_interfaces = loopback-only'; systemctl restart postfix`. For exim4 (Debian): set `dc_local_interfaces='127.0.0.1 ; ::1'` in `/etc/exim4/update-exim4.conf.conf`, then `update-exim4.conf`.
- *Kind:* one-time. *Automation:* script. *Priority:* **recommended** (usually nothing to do).
- *Sources:* CIS-U24, CIS-D13 (`var_postfix_inet_interfaces=loopback-only`).

**B8. Automatic error reporting (Apport) off on Ubuntu (CIS-U24 1.5.5)**
- *What and why:* Apport collects crash data and sets `kernel.core_pattern` to a pipe. It had local information-disclosure bugs in 2025 ([Canonical blog](https://ubuntu.com/blog/apport-local-information-disclosure-vulnerability-fixes-available)). A server doesn't need it.
- *How:* `systemctl disable --now apport.service`, set `enabled=0` in `/etc/default/apport` (or `apt-get purge apport`), then check `cat /proc/sys/kernel/core_pattern`. Apport ≥ 2.28 can also work through systemd-coredump ([Ubuntu discourse](https://discourse.ubuntu.com/t/apport-2-28-0-gained-systemd-coredump-integration/44910)).
- *Kind:* one-time. *Automation:* script. *Priority:* **recommended**.
- *Sources:* CIS-U24; [Tenable CIS item](https://www.tenable.com/audits/items/CIS_Ubuntu_20.04_LTS_v2.0.1_L1_Server.audit:21e478c3620fa913dc2916cdf367d937).

### Kernel: memory, processes, modules, sysctl

**B9. Core dumps off (CIS-U24 1.5.3; CIS-D13 1.5.4, 1.5.11–1.5.13; DEVSEC limits)**
- *What and why:* A core dump of `xray` could contain the REALITY private key and client UUIDs. Nothing on this box needs cores.
- *How:*
  - `/etc/security/limits.d/10-hardcore.conf`: `* hard core 0` (PAM sessions only).
  - `/etc/sysctl.d/90-jerry-hardening.conf`: `fs.suid_dumpable = 0`. This overrides systemd-coredump's `50-coredump.conf`, which sets `fs.suid_dumpable=2` when installed ([systemd 50-coredump.conf.in](https://github.com/systemd/systemd/blob/main/sysctl.d/50-coredump.conf.in)).
  - If `systemd-coredump` is installed: `/etc/systemd/coredump.conf.d/90-jerry.conf` with `[Coredump]`, `Storage=none`, `ProcessSizeMax=0`.
  - Plus B8.
  - Verify with `sysctl fs.suid_dumpable`, `ulimit -Hc` in a new login, `cat /proc/sys/kernel/core_pattern`.
- *Kind:* one-time. *Automation:* script. *Priority:* **recommended**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC `tasks/limits.yml`, LYNIS default.prf (`fs.suid_dumpable=0`).

**B10. Kernel self-protection sysctls (CIS-U24 1.5.1–1.5.2; CIS-D13 1.5.1–1.5.10; DEVSEC; LYNIS KRNL-6000)**
- *What and why:* These make local exploitation harder if Xray or another service is compromised. Most are already default, so the item is mostly "pin and verify".
- *How:* `/etc/sysctl.d/90-jerry-hardening.conf` (never `/etc/sysctl.conf`, which Debian 13 ignores), then `sysctl --system`, then verify each with `sysctl -n`:
  ```
  kernel.randomize_va_space = 2
  kernel.kptr_restrict = 2            # Ubuntu default 1
  kernel.dmesg_restrict = 1
  kernel.yama.ptrace_scope = 1        # dev-sec uses 2; 3 cannot be lowered until reboot
  fs.protected_hardlinks = 1
  fs.protected_symlinks = 1
  fs.protected_fifos = 2              # systemd default 1, Lynis wants 2
  fs.protected_regular = 2            # systemd default 1, Lynis/dev-sec want 2
  fs.suid_dumpable = 0
  kernel.unprivileged_bpf_disabled = 1
  net.core.bpf_jit_harden = 2
  dev.tty.ldisc_autoload = 0
  kernel.kexec_load_disabled = 1      # one-way until reboot
  kernel.sysrq = 0                    # optional; Ubuntu default 176, systemd 16
  ```
  Do **not** set `kernel.modules_disabled=1` (in Lynis's profile). It blocks all later module loads, including firewall helpers and `tcp_bbr` if built as a module. The Ubuntu/Debian default values quoted are **(own knowledge)** except systemd's, which come from [systemd 50-default.conf](https://github.com/systemd/systemd/blob/main/sysctl.d/50-default.conf).
- *Kind:* one-time (reapplied at every boot by `systemd-sysctl`). *Automation:* built-in after the file is written. *Priority:* **recommended**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC defaults, LYNIS default.prf, [Debian 13 release notes](https://www.debian.org/releases/trixie/release-notes/).

**B11. Network security sysctls (CIS-U24 3.3.1–3.3.10; CIS-D13 3.3.1.x, 3.3.2.1–3.3.2.6; DEVSEC)**
- *What and why:* Refuse redirects and source routes, enable reverse-path filtering, keep syncookies on. No forwarding is fine for Xray: VLESS+REALITY is a userspace proxy that opens its own outbound sockets. Forwarding is only needed for WireGuard, TUN or TProxy setups, or Docker bridge networking. Marzban uses host networking.
- *How:* Same file, or a separate `90-jerry-net-security.conf`. Coordinate with area 5's tuning file so no key appears twice with different values:
  ```
  net.ipv4.ip_forward = 0
  net.ipv4.conf.all.forwarding = 0
  net.ipv6.conf.all.forwarding = 0
  net.ipv4.conf.all.send_redirects = 0
  net.ipv4.conf.default.send_redirects = 0
  net.ipv4.conf.all.accept_redirects = 0
  net.ipv4.conf.default.accept_redirects = 0
  net.ipv6.conf.all.accept_redirects = 0
  net.ipv6.conf.default.accept_redirects = 0
  net.ipv4.conf.all.secure_redirects = 0
  net.ipv4.conf.default.secure_redirects = 0
  net.ipv4.conf.all.accept_source_route = 0
  net.ipv4.conf.default.accept_source_route = 0
  net.ipv6.conf.all.accept_source_route = 0
  net.ipv6.conf.default.accept_source_route = 0
  net.ipv4.conf.all.rp_filter = 1          # systemd/Ubuntu default 2 (loose); 1 is fine on one NIC
  net.ipv4.conf.default.rp_filter = 1
  net.ipv4.conf.all.log_martians = 1       # optional; adds kernel log lines
  net.ipv4.conf.default.log_martians = 1
  net.ipv4.icmp_echo_ignore_broadcasts = 1
  net.ipv4.icmp_ignore_bogus_error_responses = 1
  net.ipv4.tcp_syncookies = 1
  ```
- *Kind:* one-time. *Automation:* built-in after the file is written. *Priority:* **recommended**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC, LYNIS default.prf.

**B12. IPv6 router-advertisement sysctls (CIS-U24 3.3.11; CIS-D13 3.3.2.7–3.3.2.8; DEVSEC accept_ra/autoconf/max_addresses)**
- *What and why:* Stops rogue RAs on shared L2. But if the provider gives IPv6 by SLAAC and the kernel handles RAs (ifupdown setups), this removes the IPv6 address and default route **after the next reboot**. systemd-networkd (netplan) handles RAs in userspace, so the kernel value matters less there **(own knowledge)**.
- *How:* Set it only if IPv6 is static. Check `ip -6 addr show scope global`: `dynamic`/`mngtmpaddr` means SLAAC. Check `ip -6 route show default`: `proto ra` means learned from RA. If both are static: `net.ipv6.conf.all.accept_ra = 0` and `net.ipv6.conf.default.accept_ra = 0`. Skip dev-sec's `autoconf=0` and `max_addresses=1` unless you understand them. Test IPv6 after a reboot.
- *Kind:* one-time. *Automation:* script with a guard, plus a human decision. *Priority:* **optional** (conditional).
- *Sources:* CIS-U24, CIS-D13, DEVSEC.

**B13. `net.ipv4.tcp_timestamps=0` (DEVSEC default): skip**
- *What and why:* dev-sec disables TCP timestamps to hide uptime. Linux has used per-connection random offsets since 4.10 **(own knowledge)**, and timestamps help PAWS and RTT on a busy proxy. Lynis accepts `0|1`. CIS doesn't ask for it.
- *How:* Leave the default (1). With dev-sec, set `sysctl_overwrite: {net.ipv4.tcp_timestamps: 1}`.
- *Kind:* one-time. *Automation:* none. *Priority:* **optional (skip)**.
- *Sources:* DEVSEC defaults; LYNIS default.prf.

**B14. Disable rare network-protocol modules (CIS-U24 3.2.1–3.2.4 [L2]; CIS-D13 3.2.1–3.2.6 [L1: atm, can, dccp, rds, sctp, tipc]; DEVSEC)**
- *What and why:* An unprivileged `socket()` call can auto-load these modules, and several have had local root bugs. Xray uses none of them.
- *How:* `/etc/modprobe.d/90-jerry-blacklist.conf`, one pair per module:
  ```
  install dccp /bin/false
  blacklist dccp
  install sctp /bin/false
  blacklist sctp
  install rds /bin/false
  blacklist rds
  install tipc /bin/false
  blacklist tipc
  install atm /bin/false
  blacklist atm
  install can /bin/false
  blacklist can
  ```
  Verify with `modprobe -n -v sctp` (expect `install /bin/false`) and `lsmod | grep -E '^(dccp|sctp|rds|tipc|atm|can)\b'` (should be empty, or `modprobe -r` the module). Newer kernels may not ship DCCP at all; the entry is harmless.
- *Kind:* one-time. *Automation:* script. *Priority:* **recommended**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC `tasks/modprobe.yml`.

**B15. Disable unused filesystem and USB/FireWire modules (CIS-U24 1.1.1.1–1.1.1.10; CIS-D13 1.1.1.x; DEVSEC; LYNIS STRG-1846)**
- *What and why:* Small attack-surface cut (filesystem parsers). A VPS never mounts these.
- *How:* Same file and pattern as B14 for `cramfs freevxfs hfs hfsplus jffs2 usb-storage firewire-core`. **Don't** disable `squashfs` on Ubuntu with snapd (snaps are squashfs). **Don't** disable `overlay` if you will ever use Docker (Marzban) or Podman. Don't disable `vfat` on UEFI guests (`/boot/efi`; dev-sec checks `/sys/firmware/efi`). Skip `udf`.
- *Kind:* one-time. *Automation:* script. *Priority:* **optional**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC.

### Mounts

**B16. `/tmp` as tmpfs with `nosuid,nodev` and a size cap; `noexec` optional (CIS-U24 1.1.2.1.x; CIS-D13 1.1.2.1.x "tmpfs or separate partition")**
- *What and why:* Stops SUID and device files in a world-writable place, and keeps `/tmp` junk from filling the root disk. Debian 13 and Ubuntu 26.04 already mount `/tmp` as tmpfs through the upstream unit with `mode=1777,strictatime,nosuid,nodev,size=50%%,nr_inodes=1m` ([systemd tmp.mount](https://github.com/systemd/systemd/blob/main/units/tmp.mount)). Ubuntu 24.04 and Debian 12 keep `/tmp` on the root disk.
- *How:*
  - On 24.04 or Debian 12: `cp /usr/share/systemd/tmp.mount /etc/systemd/system/ && systemctl daemon-reload && systemctl enable tmp.mount` (the path under `/usr/share/systemd` is **own knowledge**; check that it exists first). Or use an fstab line `tmpfs /tmp tmpfs rw,nosuid,nodev,mode=1777,size=256M 0 0`.
  - Size cap on every release with a 1 GB box: `systemctl edit tmp.mount` with `[Mount]` and `Options=mode=1777,strictatime,nosuid,nodev,size=256M,nr_inodes=1m`. Debian documents this exact method.
  - Apply by **reboot**. Mounting over a live `/tmp` hides files in use.
  - Verify with `findmnt -no FSTYPE,OPTIONS /tmp`.
  - `noexec` (CIS L1) breaks tools that run code from `/tmp`. For example, `Xray-install --local` executes the binary from `mktemp -d`. Some package scripts do too. If you add `noexec`, run installers with `TMPDIR=/root/tmp`.
- *Kind:* one-time. *Automation:* script plus reboot. *Priority:* **recommended** (`nosuid,nodev` and cap); `noexec` **optional**.
- *Sources:* CIS-U24, CIS-D13, [Debian 13 release notes](https://www.debian.org/releases/trixie/release-notes/), [Ubuntu 26.04 notes](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/), DEVSEC (`os_mnt_tmp_*`).

**B17. `/dev/shm` with `nosuid,nodev,noexec` (CIS-U24 1.1.2.2.x; CIS-D13 1.1.2.2.x; DEVSEC)**
- *What and why:* Another world-writable tmpfs. The defaults are already `nosuid,nodev`; this adds `noexec`.
- *How:* Add to `/etc/fstab`: `tmpfs /dev/shm tmpfs defaults,rw,nosuid,nodev,noexec,relatime 0 0`. Then `mount -o remount /dev/shm` and verify with `findmnt -no OPTIONS /dev/shm`.
- *Kind:* one-time. *Automation:* script. *Priority:* **recommended** (cheap).
- *Sources:* CIS-U24, CIS-D13, DEVSEC.

**B18. Separate partitions for `/home`, `/var`, `/var/tmp`, `/var/log`, `/var/log/audit` and their options (CIS L2 partitions, L1 options if present)**
- *What and why:* Protects against disk-fill and adds mount options. A provider VPS image has one root partition, and repartitioning a live VPS is risky.
- *How:* Skip. Get disk-fill protection from journald limits, `/tmp` size cap and disk monitoring (areas 4 and 6).
- *Kind:* one-time. *Automation:* none. *Priority:* **optional (overkill, skip)**.
- *Sources:* CIS-U24 1.1.2.3–1.1.2.7.

**B19. `/proc` with `hidepid=2` (DEVSEC)**
- *What and why:* Hides other users' processes. With one admin and service users only, there is little gain, and it can confuse tools (dev-sec documents a polkit issue).
- *How:* Skip, or add `proc /proc proc rw,nosuid,nodev,noexec,relatime,hidepid=2 0 0` to fstab.
- *Kind:* one-time. *Automation:* script. *Priority:* **optional (skip)**.
- *Sources:* DEVSEC `tasks/minimize_access.yml`, README.

### Mandatory access control

**B20. AppArmor installed, enabled, profiles loaded (CIS-U24 1.3.1.1–1.3.1.3 [L1], 1.3.1.4 [L2 all enforce]; CIS-D13 1.3.1.1–1.3.1.4)**
- *What and why:* It is on by default on Ubuntu and Debian (Debian since 10). It is worth one check, because minimal images built without Recommends can lack the `apparmor` userspace package, and container-type VPS can't use it.
- *How:* `aa-enabled` (prints `Yes`), `sudo aa-status` (profiles in enforce and complain, processes confined), `cat /sys/module/apparmor/parameters/enabled` (prints `Y`). If missing: `apt install apparmor apparmor-utils` and reboot. `sudo aa-unconfined` lists network-facing processes without a profile; Xray will show up, which is expected (see B5). Ubuntu 24.04+ also restricts unprivileged user namespaces through AppArmor. CIS-D13 1.3.1.4 asks for `kernel.apparmor_restrict_unprivileged_unconfined=1`. Don't force all profiles to enforce (L2).
- *Kind:* one-time, plus an ongoing check. *Automation:* built-in (default on), with a script check. *Priority:* **must** (check only).
- *Sources:* CIS-U24, CIS-D13, [Debian wiki AppArmor](https://wiki.debian.org/AppArmor/HowToUse/), [Debian Handbook](https://www.debian.org/doc/manuals/debian-handbook/sect.apparmor.en.html).

### Accounts, PAM, login.defs, sudo, su

**B21. Password aging in `login.defs` (CIS 5.4.1.x; DEVSEC `PASS_MAX_DAYS 60`): skip on key-only boxes**
- *What and why:* CIS wants `PASS_MAX_DAYS 365`, `PASS_MIN_DAYS 1` (L2), `PASS_WARN_AGE 7`, inactive lock after 45 days (`useradd -D -f 45`), and the same applied to existing users with `chage`. With key-only SSH, a password is used only for `sudo` (if not NOPASSWD) and the web console. Aging adds a trap: when the admin password expires, `sudo` demands a password change interactively, and `ssh <alias> "sudo …"` fails **(own knowledge)**. Inactive lock can also lock a rarely used console password.
- *How:* Keep the defaults (`PASS_MAX_DAYS 99999`). Check with `chage -l <admin>`. If Lynis flags `AUTH-9286`, add `skip-test=AUTH-9286` to `custom.prf`. Use a long random password stored in a password manager instead.
- *Kind:* one-time. *Automation:* none. *Priority:* **optional (skip)**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC `user_accounts.yml` and `login.defs.j2`.

**B22. PAM pwquality, faillock and pwhistory (CIS 5.3.x; DEVSEC passwdqc and faillock)**
- *What and why:* Password strength, lockout after N failures, and history. They protect password logins, and there are none over SSH. Lockout can block your own `sudo` or console login for 15 minutes. Hashing is already strong: Debian/Ubuntu `pam_unix` uses `yescrypt` **(own knowledge)**, which satisfies CIS 5.3.3.4.3. Check with `grep pam_unix /etc/pam.d/common-password`.
- *How:* Skip pwquality, faillock and pwhistory. If you want them, enable through `pam-auth-update` profiles, not by editing `common-*` files by hand: hand edits get overwritten when a PAM package runs `pam-auth-update`.
- *Kind:* one-time. *Automation:* none. *Priority:* **optional (skip)**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC `pam_debian.yml`.

**B23. No empty passwords; `nullok` moot (CIS 5.3.3.4.1, 7.2.2)**
- *What and why:* Debian/Ubuntu `common-auth` has `pam_unix.so nullok`, so an account with an empty password field could log in at the console. The robust fix is to make sure no account has an empty field.
- *How:* `sudo awk -F: '($2==""){print $1}' /etc/shadow` must print nothing. Lock any hit with `passwd -l <user>`. Optionally remove `nullok` through a local pam-config profile.
- *Kind:* ongoing (cheap check). *Automation:* script. *Priority:* **recommended**.
- *Sources:* CIS-U24, CIS-D13.

**B24. Account sanity checks (CIS 5.4.2.1–5.4.2.8, 7.2.1–7.2.10; DEVSEC user_accounts)**
- *What and why:* Catches backdoor accounts and broken entries. Cheap, and useful as an ongoing integrity signal.
- *How:*
  - `awk -F: '$3==0{print $1}' /etc/passwd` prints only `root`.
  - `awk -F: '$4==0{print $1}' /etc/passwd` prints only `root`, or `sync` on Debian **(own knowledge)**.
  - No duplicates: `cut -d: -f3 /etc/passwd | sort | uniq -d` (same for GIDs and names).
  - Shadow group empty: `getent group shadow` has no members.
  - System accounts have no login shell: `awk -F: '$3<1000 && $1!="root" && $7!~/(nologin|false|sync|shutdown|halt)$/' /etc/passwd`.
  - `pwck -r` and `grpck -r`.
  - Root PATH has no `.` or empty part: `sudo -i sh -c 'echo $PATH'`.
- *Kind:* ongoing. *Automation:* script. *Priority:* **recommended**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC.

**B25. Default umask 027 (CIS 5.4.2.6 root, 5.4.3.3 users; DEVSEC `UMASK 027`; LYNIS AUTH-9328/SHLL-6230)**
- *What and why:* New files are not world-readable. The gain is small with one admin. The cost: `pam_umask` applies the `login.defs` UMASK to every SSH session, including Jerry's non-interactive commands **(own knowledge)**. New files Jerry creates then become `root:root 0640`, and the `xray` user can't read a newly created `config.json`.
- *How:* If adopted: `sed -i 's/^UMASK.*/UMASK 027/' /etc/login.defs`, plus `/etc/profile.d/90-umask.sh` with `umask 027`. Either way Jerry must always set modes explicitly: `install -m 0640 -o root -g xray config.json /usr/local/etc/xray/config.json`. Xray-install itself uses `root:xray 0640`.
- *Kind:* one-time. *Automation:* script. *Priority:* **optional**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC `vars/Debian.yml`, LYNIS `tests_authentication`/`tests_shells`, [Xray-install](https://github.com/XTLS/Xray-install/blob/main/install-release.sh).

**B26. Restrict `su` (CIS 5.2.7; DEVSEC `/bin/su` 0750)**
- *What and why:* Providers set a root password. Combined with `su`, any local account with a shell could become root by knowing it. The admin uses `sudo` anyway, and root's password should be locked (area 1).
- *How:* `groupadd sugroup` (keep it empty). In `/etc/pam.d/su` add `auth required pam_wheel.so use_uid group=sugroup`. Test: `su -` as the admin must fail; `sudo -i` must still work. On Ubuntu 26.04, check which `su` is in use (`readlink -f "$(command -v su)"`).
- *Kind:* one-time. *Automation:* script. *Priority:* **optional**.
- *Sources:* CIS-U24, CIS-D13 (`var_pam_wheel_group_for_su=cis`), DEVSEC `minimize_access.yml`.

**B27. sudo settings (CIS 5.2.1–5.2.6)**
- *What and why:* `Defaults use_pty`, `Defaults logfile="/var/log/sudo.log"`, `Defaults timestamp_timeout=15`, and no global `!authenticate`. L2 5.2.4 forbids `NOPASSWD`, which conflicts with Jerry's non-interactive sudo; area 1 decides. **Ubuntu 26.04 uses sudo-rs**: `logfile` is "not supported" (logging always goes to syslog), and unsupported options give an error ([sudo-rs README](https://github.com/trifectatechfoundation/sudo-rs)).
- *How:* Put settings in `/etc/sudoers.d/90-jerry` (mode 0440). **Always** validate with `visudo -cf /path/to/new` before moving it into place. Omit `logfile` on sudo-rs. Read sudo logs with `journalctl _COMM=sudo`.
- *Kind:* one-time. *Automation:* script. *Priority:* **recommended** (validation and no global `!authenticate`); `use_pty`/`logfile` **optional**.
- *Sources:* CIS-U24, CIS-D13, [sudo-rs](https://github.com/trifectatechfoundation/sudo-rs), [Ubuntu 26.04 notes](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/).

**B28. Shell idle timeout (CIS 5.4.3.2 `TMOUT` 900; DEVSEC `tmout.sh`, default off; LYNIS SHLL-6220)**
- *What and why:* Logs out idle interactive shells. It doesn't affect Jerry's one-shot commands. A forgotten root shell on a laptop is the real risk, and that is the laptop's problem.
- *How:* `/etc/profile.d/90-tmout.sh` with `TMOUT=900; readonly TMOUT; export TMOUT`.
- *Kind:* one-time. *Automation:* script. *Priority:* **optional**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC, LYNIS.

### File permissions and integrity

**B29. Critical file permissions (CIS 7.1.1–7.1.10, 5.1.1–5.1.3, 2.4.1.2–2.4.1.8, 1.4.2; DEVSEC minimize_access and cron)**
- *What and why:* Mostly already correct on fresh images. This is a cheap drift check.
- *How:* `stat -c '%a %U:%G %n'` on:
  - `/etc/passwd` `/etc/group` (644 root:root)
  - `/etc/shadow` `/etc/gshadow` (640 root:shadow, or stricter)
  - the `-` backups of all four
  - `/etc/shells` (644)
  - `/etc/security/opasswd` (600)
  - `/etc/ssh/sshd_config` (600)
  - `/etc/ssh/ssh_host_*_key` (600 root:root) and `*.pub` (644)
  - `/etc/crontab` (600), `/etc/cron.{hourly,daily,weekly,monthly,d}` (700)
  - `/boot/grub/grub.cfg` (CIS wants 600; `update-grub` rewrites it, so expect drift, **own knowledge**)
  - home dirs (750 or 700) and dotfiles not group/world-writable

  Fix with `chmod` and `chown`.
- *Kind:* ongoing. *Automation:* script. *Priority:* **recommended** (check).
- *Sources:* CIS-U24, CIS-D13, DEVSEC.

**B30. World-writable, unowned and SUID/SGID files (CIS 7.1.11–7.1.13; DEVSEC suid_sgid)**
- *What and why:* Finds planted SUID binaries and loose permissions.
- *How:*
  - `find / -xdev -type f -perm -0002`
  - `find / -xdev \( -nouser -o -nogroup \)`
  - `find / -xdev -type f \( -perm -4000 -o -perm -2000 \) | sort > suid.now`, then diff against the list saved on first run.
- *Kind:* ongoing. *Automation:* script or timer. *Priority:* **optional**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC.

**B31. File integrity: AIDE (CIS 6.3.1–6.3.2, L1) or the lighter `debsums` (LYNIS PKGS-7370)**
- *What and why:* Detects changed system files. AIDE's first database build is heavy on 1 vCPU. Every unattended upgrade causes a change report. It is only useful if someone reads it.
- *How:* Lighter option: `apt install debsums` and run `debsums -s` weekly by timer (lists only changed package files). Full option: `apt install aide aide-common && aideinit`, with `dailyaidecheck.timer`.
- *Kind:* ongoing. *Automation:* timer. *Priority:* **optional**.
- *Sources:* CIS-U24, CIS-D13, ansible-lockdown README, LYNIS.

**B32. auditd with CIS audit rules (CIS 6.2.x, all L2; DEVSEC installs auditd by default)**
- *What and why:* Kernel audit trail. On this box it costs RAM and disk, and nobody reviews it. CIS's `admin_space_left_action=halt` can **stop the server** when the disk fills.
- *How:* Skip. With dev-sec, set `os_auditd_enabled: false`.
- *Kind:* n/a. *Automation:* none. *Priority:* **optional (overkill, skip)**.
- *Sources:* CIS-U24 6.2, CIS-D13 6.2, DEVSEC `tasks/auditd.yml`.

### Boot, console and banners

**B33. GRUB bootloader password (CIS 1.4.1, L1)**
- *What and why:* It blocks single-user boot from the console. On a VPS, whoever sees GRUB is already in your provider web console, and the provider can read your disk directly. A GRUB password mostly slows down your own recovery. The real control is a strong unique password plus 2FA on the provider account.
- *How:* Skip. If you want it anyway: `grub-mkpasswd-pbkdf2`; add `set superusers` and `password_pbkdf2` to `/etc/grub.d/40_custom`; mark normal entries `--unrestricted`; run `update-grub`.
- *Kind:* one-time. *Automation:* none. *Priority:* **optional (skip)**.
- *Sources:* CIS-U24, CIS-D13, LYNIS BOOT-5122.

**B34. Mask `ctrl-alt-del.target` (DEVSEC `os_ctrlaltdel_disabled`; LYNIS profile `kernel.ctrl-alt-del`)**
- *What and why:* Provider web consoles have a "Send Ctrl-Alt-Del" button, and a stray click reboots the box. Masking costs nothing.
- *How:* `systemctl mask ctrl-alt-del.target && systemctl daemon-reload`. Optionally `/etc/systemd/system.conf.d/90-jerry.conf` with `[Manager]` and `CtrlAltDelBurstAction=none`, because systemd otherwise forces a reboot after 7 presses in 2 s **(own knowledge)**. Verify with `systemctl is-enabled ctrl-alt-del.target` (expect `masked`). Provider "soft reboot" or ACPI power buttons still work.
- *Kind:* one-time. *Automation:* script. *Priority:* **optional** (low value, zero risk).
- *Sources:* DEVSEC `tasks/ctrlaltdel.yml`, LYNIS default.prf.

**B35. Login banners and motd (CIS 1.6.1–1.6.6, 5.1.5 SSH `Banner`; LYNIS BANN-7126/7130)**
- *What and why:* CIS wants no OS details (`\m \r \s \v`, distro name) in `/etc/issue`, `/etc/issue.net` and `/etc/motd`, files at 644 root:root, and an SSH warning banner. For a personal VPS a legal banner has no practical value and is not a security control. The SSH ident string still shows the distro patch level. `DebianBanner no` (Debian/Ubuntu sshd option, set by dev-sec) trims that, but it is obscurity only.
- *How:* Optional: `printf 'Authorized access only.\n' > /etc/issue.net`, same for `/etc/issue`. On Ubuntu, optionally stop motd-news fetching with `ENABLED=0` in `/etc/default/motd-news` **(own knowledge)**.
- *Kind:* one-time. *Automation:* script. *Priority:* **optional**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC ssh defaults, LYNIS `tests_banners`.

**B36. cron and at access (CIS 2.4.1.1–2.4.1.8, 2.4.2.1; LYNIS SCHD-7718/7720)**
- *What and why:* Limits who can schedule jobs. With one admin the value is small. systemd timers, which Jerry should prefer, ignore `cron.allow`.
- *How:* Check `systemctl is-enabled cron`. Then `printf 'root\n' > /etc/cron.allow; chmod 640 /etc/cron.allow; rm -f /etc/cron.deny`. Same with `/etc/at.allow` if `at` is installed (often not: `dpkg -l at`). Debian's cron always allows root **(own knowledge)**. Permissions are in B29.
- *Kind:* one-time. *Automation:* script. *Priority:* **optional**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC `tasks/cron.yml`, LYNIS.

### Lynis-only suggestions

**B37. Malware scanner, process accounting, compiler restriction (LYNIS HRDN-7230, ACCT-9622/9626, HRDN-7220/7222)**
- *What and why:* ClamAV's signature database needs roughly 1 GB+ of RAM **(own knowledge)**, too heavy for this box. rkhunter and chkrootkit are noisy. Process accounting (`acct`) is rarely read. `sysstat` is useful but belongs to monitoring (area 6). Compilers are not installed on server images by default; keep it that way.
- *How:* Skip. Add `skip-test=` entries to `custom.prf` so they stop showing up.
- *Kind:* n/a. *Automation:* none. *Priority:* **optional (skip)**.
- *Sources:* LYNIS `tests_hardening`, `tests_accounting`.

### Items owned by other areas (baseline-specific notes only)

**B38. SSH daemon baseline (CIS 5.1.4–5.1.22; DEVSEC ssh_hardening): owned by area 1**
- *Notes:*
  - CIS values: `PermitRootLogin no`, `PermitEmptyPasswords no`, `HostbasedAuthentication no`, `IgnoreRhosts yes`, `PermitUserEnvironment no`, `UsePAM yes`, `MaxAuthTries 4`, `LoginGraceTime 60`, `ClientAliveCountMax 3`, `MaxStartups 10:30:60`, `MaxSessions 10`, `LogLevel VERBOSE` or `INFO`, `AllowUsers`/`AllowGroups` set, `Banner` set. L2 adds `DisableForwarding yes` and `GSSAPIAuthentication no`.
  - dev-sec is stricter (`MaxAuthTries 2`, `LoginGraceTime 30s`, `AllowTcpForwarding no`). That blocks `ssh -L` tunnels to loopback-only panels or APIs, so decide on purpose.
  - Put settings in `/etc/ssh/sshd_config.d/00-jerry.conf`. sshd keeps the *first* value it reads, and cloud-init's `50-cloud-init.conf` may say `PasswordAuthentication yes`.
  - Validate with `sshd -t`, confirm with `sshd -T`.
- *Kind:* one-time. *Automation:* script. *Priority:* **must**.
- *Sources:* CIS-U24, CIS-D13, DEVSEC, [cloud-init ssh_util.py](https://github.com/canonical/cloud-init/blob/main/cloudinit/ssh_util.py).

**B39. SSH algorithms (CIS 5.1.6, 5.1.12, 5.1.15; CIS-D13 5.1.13 post-quantum KEX): owned by area 1**
- *Notes:* On OpenSSH 10.x (Debian 13 10.0, Ubuntu 26.04 10.2) the defaults already lead with `mlkem768x25519-sha256`. Pinned lists age badly: dev-sec's pin drops ML-KEM. Prefer defaults on 10.x. On Ubuntu 24.04 (9.6), optionally remove weak entries with the `-alg` syntax (for example `KexAlgorithms -diffie-hellman-group14-sha256`) instead of a full list, then check with ssh-audit (B3).
- *Kind:* one-time, plus re-check after upgrades. *Automation:* script. *Priority:* **recommended**.
- *Sources:* CIS-D13, DEVSEC `ssh_hardening/vars/main.yml`, [ssh-audit](https://github.com/jtesta/ssh-audit), [Ubuntu 26.04 notes](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/).

**B40. Host firewall with one tool, default deny (CIS-U24 v2.0.0 and CIS-D13 section 4: UFW only): owned by area 2**
- *Notes:* CIS checks: ufw installed and enabled, loopback rules, `default deny incoming`, `routed` deny, a rule for every open port, and no iptables-persistent next to ufw. L2 "outgoing deny" would break Xray's freedom outbound, so skip it. 3x-ui's firewall menu opens 22, 80, 443, 2053 and 2096 regardless of your real ports.
- *Kind:* one-time. *Automation:* script. *Priority:* **must**.
- *Sources:* CIS-D13, [ansible-lockdown UBUNTU24-CIS](https://github.com/ansible-lockdown/UBUNTU24-CIS), [3x-ui x-ui.sh](https://github.com/MHSanaei/3x-ui/blob/main/x-ui.sh).

**B41. Updates installed and APT trust (CIS 1.2.x; CIS-D13 1.2.1.1–1.2.1.9 Signed-By and keyring permissions): owned by area 3**
- *Notes:* Any third-party repo that Jerry adds (CISOfy, Docker) must use `signed-by=/etc/apt/keyrings/<name>.gpg`, not `/etc/apt/trusted.gpg.d/`. `apt-key` is gone on Ubuntu 26.04. On Debian 13, `apt modernize-sources` converts to deb822 format.
- *Kind:* ongoing. *Automation:* timer (unattended-upgrades). *Priority:* **must**.
- *Sources:* CIS-D13, [Debian 13 release notes](https://www.debian.org/releases/trixie/release-notes/), [Ubuntu 26.04 notes](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/).

**B42. Logging: one system, journald settings, log permissions (CIS 6.1.x): owned by area 4**
- *Notes:* CIS checks: journald active, `Storage=persistent`, `Compress=yes`, rotation set, only one logging system (journald alone, or journald forwarding to rsyslog), log files not world-readable. Remote logging (`systemd-journal-upload` or rsyslog forwarding, L1 "manual") is overkill for one VPS.
- *Kind:* one-time. *Automation:* script. *Priority:* **recommended**.
- *Sources:* CIS-U24 6.1, CIS-D13 6.1.

**B43. Time sync: exactly one daemon with known servers (CIS 2.3.x): owned by area 4**
- *Notes:* Ubuntu 26.04 new installs use chrony (NTS on by default); 24.04 uses systemd-timesyncd; Debian varies. CIS wants exactly one daemon running, and chrony running as `_chrony`.
- *Kind:* one-time. *Automation:* built-in. *Priority:* **recommended**.
- *Sources:* CIS-U24, CIS-D13, [Ubuntu 26.04 notes](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/).

---

## Optional external audits (for Jerry's "audit" mode)

- **Cinc Auditor + dev-sec `linux-baseline` and `ssh-baseline`** from the laptop over SSH (A3). Nothing is installed on the server.
- **USG** (`usg audit cis_level1_server`) on Ubuntu 24.04 with free Ubuntu Pro (A2).
- **OpenSCAP** with ComplianceAsCode content, for Debian 12/13 (A2). Heavier to set up.

---

## Sources (all links used above)

- Ubuntu: [26.04 summary](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/), [26.04 security](https://ubuntu.com/blog/ubuntu-26-04-lts-security-updates), [26.04.1](https://documentation.ubuntu.com/release-notes/26.04/1/), [USG docs](https://documentation.ubuntu.com/security/docs/compliance/usg/), [USG install](https://documentation.ubuntu.com/security/compliance/usg/install-usg/), [USG CIS apply](https://documentation.ubuntu.com/security/compliance/usg/cis-comply/), [USG CIS versions](https://ubuntu.com/security/certifications/docs/usg/cis), [USG 24.04 blog](https://www.ubuntu.com/blog/hardening-automation-for-cis-benchmarks-now-available-for-ubuntu-24-04-lts), [Ubuntu Pro pricing](https://ubuntu.com/pricing/pro), [free personal Pro](https://ubuntu.com/blog/ubuntu-pro-beta-release), [apport + systemd-coredump](https://discourse.ubuntu.com/t/apport-2-28-0-gained-systemd-coredump-integration/44910), [apport vuln fixes](https://ubuntu.com/blog/apport-local-information-disclosure-vulnerability-fixes-available), [kernel crash dump](https://documentation.ubuntu.com/server/how-to/software/kernel-crash-dump/)
- Debian: [trixie release notes](https://www.debian.org/releases/trixie/release-notes/), [bookworm to LTS](https://www.debian.org/News/2026/20260712.en.html), [Securing Debian Manual](https://www.debian.org/doc/manuals/securing-debian-manual/changelog.en.html), [harden-doc](https://packages.debian.org/stable/harden-doc), [wiki Hardening](https://wiki.debian.org/Hardening), [wiki AppArmor](https://wiki.debian.org/AppArmor/HowToUse/), [Debian Handbook AppArmor](https://www.debian.org/doc/manuals/debian-handbook/sect.apparmor.en.html), [lynis in trixie](https://packages.debian.org/source/trixie/lynis)
- CIS: [CIS Ubuntu](https://www.cisecurity.org/benchmark/ubuntu_linux/), [CIS Debian](https://www.cisecurity.org/benchmark/debian_linux), [Sept 2026 update](https://www.cisecurity.org/insights/blog/cis-benchmarks-september-2026-update), [Tenable Debian 13 L1](https://www.tenable.com/audits/CIS_Debian_Linux_13_v1.0.0_L1_Server), [Tenable Ubuntu 24.04 v2.0.0 L2](https://www.tenable.com/audits/CIS_Ubuntu_Linux_24.04_LTS_v2.0.0_L2_Server), [ComplianceAsCode](https://github.com/ComplianceAsCode/content) (`controls/cis_ubuntu2404.yml`, `cis_debian12.yml`, `cis_debian13.yml`), [ansible-lockdown UBUNTU24-CIS](https://github.com/ansible-lockdown/UBUNTU24-CIS), [ansible-lockdown DEBIAN12-CIS](https://github.com/ansible-lockdown/DEBIAN12-CIS)
- dev-sec: [ansible-collection-hardening](https://github.com/dev-sec/ansible-collection-hardening), [linux-baseline](https://github.com/dev-sec/linux-baseline), [ssh-baseline](https://github.com/dev-sec/ssh-baseline), [Chef InSpec license](https://docs.chef.io/inspec/license), [Cinc Auditor](https://github.com/cinc-project/auditor)
- Tools: [Lynis](https://github.com/CISOfy/lynis), [Lynis changelog](https://cisofy.com/changelog/lynis/), [CISOfy repo](https://packages.cisofy.com/community/), [Lynis hardening index](https://linux-audit.com/lynis/lynis-hardening-index/), [ssh-audit](https://github.com/jtesta/ssh-audit), [pyinfra](https://github.com/pyinfra-dev/pyinfra), [Ansible install requirements](https://docs.ansible.com/ansible/latest/installation_guide/intro_installation.html), [sudo-rs](https://github.com/trifectatechfoundation/sudo-rs), [systemd tmp.mount](https://github.com/systemd/systemd/blob/main/units/tmp.mount), [systemd 50-default.conf](https://github.com/systemd/systemd/blob/main/sysctl.d/50-default.conf), [systemd 50-coredump.conf.in](https://github.com/systemd/systemd/blob/main/sysctl.d/50-coredump.conf.in)
- Guides: [DigitalOcean initial setup](https://www.digitalocean.com/community/tutorials/initial-server-setup-with-ubuntu), [DO production-ready Droplet](https://docs.digitalocean.com/products/droplets/getting-started/recommended-droplet-setup), [Akamai/Linode set up and secure](https://techdocs.akamai.com/cloud-computing/docs/set-up-and-secure-a-compute-instance), [Akamai cloud-init guide](https://www.linode.com/docs/guides/configure-and-secure-servers-with-cloud-init)
- cloud-init: [repo](https://github.com/canonical/cloud-init) (`ssh_util.py`, `cc_set_passwords.py`, `distros/__init__.py`, datasources docs), [Vultr](https://docs.vultr.com/how-to-deploy-a-vultr-server-with-cloudinit-userdata/), [Hostinger](https://www.hostinger.com/support/9553229-understanding-cloud-init-on-hostinger-vps/), [RamNode](https://ramnode.com/support/documentation/cloud-vps/cloud-init-user-data), [Tilaa](https://support.tilaa.com/hc/en-us/articles/228652567-Automating-First-Boot-with-Cloud-init-User-Data), [EDIS](https://docs.edisglobal.com/vps-management/edis-cloud-init-vps-installation.md), [SolusVM first-boot script](https://support.solusvm.com/hc/en-us/articles/13266436327959-How-to-add-a-first-boot-script-for-SolusIO-VPS-created-via-WHMCS-VPS-Provisioning-module)
- Xray: [XTLS/Xray-install](https://github.com/XTLS/Xray-install), [3x-ui](https://github.com/MHSanaei/3x-ui), [Marzban](https://github.com/Gozargah/Marzban), [Marzban-scripts](https://github.com/Gozargah/Marzban-scripts), [PasarGuard migration](https://docs.pasarguard.org/en/migration)
