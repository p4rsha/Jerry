# Topic 19: Debian 12 and 13 ground truth from documentation

Research date: 2026-12-22. "13" means Debian 13 "trixie" (point release 13.8), "12" means Debian 12 "bookworm" (last point release 12.15).

**Nothing in this file was run on Debian.** The Debian mirrors are not reachable from the research sandbox. Labels:

- **verified**: read in the source that is linked or named. Debian's own lines were read in three places: Debian packages that Ubuntu carries unchanged, Ubuntu packages whose changelog lists every difference from Debian, and the [difference files][patches] that Ubuntu publishes for each package.
- **third party**: a public rebuild project that compared itself with the official Debian 13 images in November 2026 ([parity]). Good evidence, but not Debian's own word.
- **own knowledge**: not checked.
- **live test**: must be tried on a real Debian server. All of these are collected in the section "Needs a live test on Debian".

"Official image" means the cloud images `generic` and `genericcloud` that Debian builds. "ISO install" means the classic Debian installer. "Provider template" means anything a hosting company built itself.

## Summary for the report

**One code path works.** Most Debian exceptions disappear if the tool writes the same files on all four releases and asks the system instead of the distribution name. Five real branches remain (section "The short list of Debian exceptions"). Debian 12 works too, but it is in long-term support (LTS) since July 2026: support existing servers, do not offer it for new ones. Nothing here ran on Debian. 26 points need a live test.

**Different on Debian**

- The first login is `debian` (official image) or `root` (many providers).
- **New trap:** over SSH a normal user has no `/usr/sbin` in `PATH`. `ufw`, `sysctl` and `swapon` look as if they were missing. Set `PATH` at the top of every script.
- `ufw` and `unzip` are never there. `unattended-upgrades` is in the official images and on by default, not on ISO installs.
- The `-updates` archive needs an `Origins-Pattern` line with `codename=`. Ubuntu's `Allowed-Origins` line matches nothing.
- `ssh.service` listens itself, without a socket. A new port is a drop-in and `systemctl reload ssh`.
- With a locked root there is no emergency shell. Two small drop-ins must come first.
- Debian builds systemd-resolved with LLMNR on, also in 13 (topic 2 says off). So port 5355 can be open. One drop-in closes it on all releases.
- Ubuntu sets `ptrace_scope` and `kptr_restrict` to 1, Debian does not. Write both.
- No `auth.log`: read the journal. No Pro, Livepatch, snapd, apport, motd news or update-notifier: nothing to do.

**Only on 12:** `PerSourcePenalties` and ML-KEM names make `sshd -t` fail. Rollback timers must call a script file. cloud-init has no exit code 2. `useradd -m` makes homes readable for all. `SocketBindDeny=` does nothing.

**Often the generation counts, not the family.** 12 behaves like 24.04 and 13 like 26.04: `/tmp`, `/etc/sysctl.conf`, `last`, a reboot refused while apt works.

**The same as on Ubuntu** (read in the packages): ufw's code and rules, apt's daily script and timers, the three silent update failures and their fixes, the automatic reboot, the persistent journal, BBR and fq as modules.

**Liability.** Nothing in the exceptions is a secret or a recognisable constant. Debian fixed the kernel hole CVE-2026-98432 after 1 day (13) and 2 days (12); Ubuntu needed 22 to 27. Templates older than November 2026 carry the apt hole, so the first run needs `Acquire::Retries=0`. Vultr's Debian images start with their own nftables firewall: look before you install ufw.

**Set up once, then forgotten.** 13 gets updates until 2028-08-09 and LTS until 2030-06-30 from the same apt sources, without an account. Nobody has to act on the first date. After the second one updates stop in silence, as on Ubuntu. The kernel got 23 security updates in 2026: expect a reboot about every two weeks.

## Corrections to round 1

Errors:

- Round 1 (00-checklist.md, item 2.3; 03-patching-vulns.md, item 4) said: Debian "needs `apt install unattended-upgrades`", "often present on official cloud images, check" | Correct: the official images of 12 and 13 contain it, and it switches itself on. ISO installs do not have it. The install command is right in both cases | Source: image package lists [img13], [img12]; debconf default `true` in the package
- Round 1 (00-checklist.md, item 9.11; 03-patching-vulns.md, items 8 and 11) said: Debian sets `/run/reboot-required` only for kernel updates | Correct: the `dbus` package sets it too, at every upgrade | Source: Debian changelog of `dbus` 1.12.16-2 and `dbus.postinst` ([difference files][patches])
- Round 1 (02-firewall-bruteforce.md, items F3 and F14) said: nftables is installed on Debian | Correct: on ISO installs (archive priority "important"). The official images contain `iptables` but not `nft`. A "command not found" from `nft list ruleset` must not count as "no rules" | Source: [img13], [img12]
- Round 1 (02-firewall-bruteforce.md, item F16) said: "Debian usually does not" run systemd-resolved | Correct: the official images of 12 and 13 do, and Debian builds it with LLMNR on | Source: [img13], [img12]; `debian/rules` of systemd (section "Firewall and listeners")
- Round 1 (04-system-basics.md, item 12) said: "`logrotate` is installed on Debian and Ubuntu" | Correct: on ISO installs. The official Debian 13 image has no `logrotate` and no `cron`, so log files there grow without limit | Source: [img13], [set13]
- Round 1 (02-firewall-bruteforce.md, item F26) said: on Debian `sshd -t && systemctl restart ssh` after a port change | Correct: `reload` is enough, sshd opens the new ports itself. A restart with a broken file leaves no listener | Source: topic 1 notes (sshd source); lab-tested on Ubuntu (topic 22 notes)
- Round 1 (01-access-ssh.md, version table) said: DSA host keys on Debian 12 are "supported, not generated" | Correct: the package makes none, but cloud-init 22.4.2 does (`/etc/ssh/ssh_host_dsa_key`). sshd does not load it. Delete it | Source: [cc_ssh.py 22.4.2, line 174][ci-ssh-12]
- Round 1 (05-network-xray-runtime.md, item 5.08) said: `rp_filter` on Debian 12 "not verified", `fs.protected_fifos` and `protected_regular` "check" | Correct: `rp_filter` 0; fifos 1, regular 2 | Source: Debian 12 removes systemd's `50-default.conf` (`debian/rules`), and `procps` ships `99-protect-links.conf`
- Round 1 (05-network-xray-runtime.md, item 5.08) said: "a 2026 Debian MR proposes dropping" the kernel patch that sets `ptrace_scope` to 0 | Correct: the merge request is from May 2025 | Source: [Debian kernel merge request 1507][mr1507] (title and number; the page itself does not allow automated reading)
- Round 1 (05-network-xray-runtime.md, items 5.03 and 5.08) said: minimal images may lack `linux-sysctl-defaults` | Correct: the official Debian 13 image lists it by name. It can still be missing in provider templates | Source: [img13]
- Round 1 (00-checklist.md, item 12.3) said: "patch now" ends with `needrestart -r a` | Correct: needrestart is not installed on Debian. Without it, reboot | Source: [img13], [img12]

Claims of round 1 that were unverified and are now confirmed:

- 01, version table: sshd starts through `ssh.service` on 12 and 13. Debian's build rule is `dh_installsystemd -popenssh-server --no-enable ssh.socket` ([difference files][patches], openssh).
- 01, item 8: `adduser` takes both `--gecos` and `--comment` on 12 and 13.
- 03, item 2: LTS updates for 12 come through the same `bookworm-security` suite. The security index of 2026-12-22 holds LTS versions there, for example `linux` 6.1.195-1 ([vuln]).
- 03, items 8 and 10: same `Automatic-Reboot` code; needrestart's default "i" turns into "list only" without a terminal.
- 04, item 7: `systemd-timesyncd` is Debian's default time client ([release notes of 12][rn12], 5.1.2) and in the official 13 images except Azure ([parity]).
- 04, item 11: no rsyslog by default since 12 ([rn12], 5.1.7), journal on disk.
- 05, item 5.03: Debian 13 ignores `/etc/sysctl.conf` at boot ([rn13], 5.1.15).
- 05, item 5.08: `kptr_restrict` and `ptrace_scope` are 0 on Debian, `dmesg_restrict` is 1. (`ptrace_scope` on 13: live test.)
- 06, versions: systemd 252 and 257, OpenSSH 9.2 and 10.0.
- 02: ufw 0.36.2-1 and 0.36.2-9 behave like Ubuntu's. The Python code of 0.36.2-9 is identical.

## Checklist rows

Only rows where Debian differs from Ubuntu, or where the tool needs a Debian value. For every other item of round 1 the command, path, package, service and default are the same on 13 and 12. The section "Every round-1 item on Debian" has all 151.

0.5 | Pick the release | must | once | human | nothing | verified | 13: full support to 2028-08-09, LTS to 2030-06-30. 12: LTS only, to 2028-06-30. No new server on 12.
1.1 | First login | must | once | human | value: the user name | verified (cloud-init template); own knowledge (EC2) | `debian` in the official images, `admin` on EC2, `root` at many providers.
1.4 | Inventory | must | once | script | command | verified | Add `cat /etc/os-release`, `uname -v`, `swapon --show`, `command -v nft ufw`. On an official image `nft` is missing, `iptables-save` works.
1.5 | Kernel metapackage | must | once | script | command | verified; third party | `linux-image-cloud-amd64` in `genericcloud`, `linux-image-amd64` in `generic` and on ISO installs. ARM: `-arm64`.
1.6 | Security archive in the apt sources | must | once | script | command | verified; third party (format in the images) | The suite is `<codename>-security`. The address can be `mirror+file:/etc/apt/mirrors/debian-security.list`: read that file too.
2.1 | First full upgrade | must | once | script | command | verified | Same command. With apt older than 3.0.4 (13) or 2.6.2 (12) add `-o Acquire::Retries=0`.
2.2 | Base tools | must | once | built-in | command | verified (package lists) | Missing in the official images: `unzip`, `jq`, `htop`, `tmux`, `bind9-dnsutils`; on 13 also `logrotate`. ISO installs can also lack `curl` and `sudo`.
2.3 | unattended-upgrades | must | ongoing | built-in | command and file `52unattended-upgrades-local` | verified (package lists); live test | In the official images and on. Missing on ISO installs. Always run the install command, it does no harm.
2.4 | Update origins | must | once | built-in | file lines | verified (code), not run | `Unattended-Upgrade::Origins-Pattern { "origin=Debian,codename=${distro_codename}-updates"; };`. May stand next to Ubuntu's `Allowed-Origins` in one file for all releases.
2.7 | Automatic reboot | must | ongoing | built-in | same file as on Ubuntu | verified (code); live test | Same keys. The flag comes from the kernel hook of unattended-upgrades and from `dbus`.
2.9 | needrestart | opt | ongoing | built-in | file `/etc/needrestart/conf.d/50-local.conf`: `$nrconf{restart} = 'a';` | verified | Not installed on Debian. Without the file it lists only, or asks and waits when there is a terminal.
2.10 | Ubuntu Pro | opt | once | built-in | nothing | verified | Skip. Debian has no such service and needs none: fail2ban and msmtp are in `main` and get normal security updates.
2.11 | Livepatch | opt | ongoing | built-in | nothing | verified (round 1) | Skip. Debian has no live patching. The automatic reboot does the job.
3.2 | `sudo` | must | once | script | command | verified | In the official images. ISO installs have it only when the root password was left empty. Classic sudo on both, never sudo-rs.
3.3 | Admin user | must | once | script | command, then `chmod 700 /home/<admin>` | verified | Home mode after `useradd -m`: 0700 on 13, 0755 on 12. Debian has no group `admin` and no `%admin` rule.
3.8 | Rollback timer | rec | ongoing | script | a script file and a timer | verified (topic 20 notes); live test | 12: never put a command with `;` or `$` into `systemd-run`, a `daemon-reload` damages it.
3.9 | `00-hardening.conf` | must | once | built-in | same file | verified (keywords compared); live test | Every keyword exists in 9.2 and 10.0, and `Include` is the first active line. Image or provider may have edited `sshd_config` above it: check with `sshd -T`.
3.10 | cloud-init's sshd file | must | once | script | same command | verified | Only `50-cloud-init.conf`. There is no `60-cloudimg-settings.conf` on Debian.
3.11 | `sshd -t`, `sshd -T`, reload | must | ongoing | script | command | verified | `mkdir -p /run/sshd` first, unit name `ssh`. More important than on Ubuntu: a broken file means no SSH after a reboot.
3.12 | Negative tests | must | once | script | command | verified | 12 (OpenSSH 9.2) has no penalties, 13 has.
3.13 | SSH crypto file | opt | once | built-in | file, subtracting form | verified | 13: not needed. 12: `mlkem768x25519-sha256` is unknown there and makes `sshd -t` fail.
3.14 | Host keys | rec | once | script | command: `rm -f /etc/ssh/ssh_host_dsa_key*` | verified | 12 with cloud-init has an unused DSA key.
3.16 | Move SSH off port 22 | opt | once | script | file, then `systemctl reload ssh` | verified (packaging and sshd source); live test | `ssh.socket` is off, there is no generator. Decide with `systemctl is-enabled ssh.socket` (topic 20 notes say why not `is-active`).
3.17 | Lock root's password | rec | once | script | command, after the two sulogin files | verified | Otherwise a boot problem leaves only the provider's rescue system.
3.18 | Remove the default user | rec | once | script | command | verified (template) | `debian` (EC2: `admin`). Same file `/etc/sudoers.d/90-cloud-init-users`.
3.19 | PerSourcePenalties | rec | ongoing | script | nothing | verified | On by default on 13. On 12 the keyword is unknown: `sshd -t` fails.
4.1 | Existing firewall rules | must | once | script | command | verified (Vultr's manual) | Vultr's Debian images start with an nftables firewall. Check `systemctl is-enabled nftables` and `iptables-save`; use `nft list ruleset` only where `nft` exists.
4.2 | One firewall manager | must | once | human | nothing | verified | `nftables.service` is off after installation on both.
4.3 | Install ufw | must | once | built-in | command | verified | Missing on all Debian systems. The package brings `iptables` along where it is missing (ISO installs).
4.10 | ufw logging | rec | once | built-in | command | verified | No `/var/log/ufw.log` without rsyslog. Read `journalctl -k -g UFW`.
4.13 | Listening audit | must | ongoing | script | command | verified; live test | Port 5355 (LLMNR) can be open on official images of 12 and 13. See the NEW row.
4.15 | fail2ban | opt | once | built-in | file, and the packages `nftables python3-systemd` by name | verified | 13 on the official image: runs, but bans nothing until `nftables` is installed. 12: does not start without `backend = systemd`.
4.16 | fail2ban ban action | opt | once | built-in | file line | verified | Default `nftables` on 13, `iptables-multiport` on 12. Install `nftables` by name on official images.
5.1 | Swap file | must on 1 GB | once | built-in | same commands | own knowledge | Official images have no swap. ISO installs usually have a swap partition: check `swapon --show` first.
5.3 | zswap or zram | opt | once | built-in | package name | verified | Both exist: `systemd-zram-generator` and `zram-tools`. zswap is built in and off.
5.6 | Time sync | must | ongoing | built-in | nothing | verified (12); third party (13) | `systemd-timesyncd` with `*.debian.pool.ntp.org`, without NTS. Azure images use chrony.
5.7 | Time zone UTC | rec | once | built-in | command | verified | 13 no longer writes `/etc/timezone`. Read `timedatectl show -p Timezone --value`.
5.10 | journald | must | once | built-in | same file | verified | On disk by default. No `auth.log` on 13. On 12 only where rsyslog is installed.
5.11 | Disk housekeeping | rec | ongoing | built-in | command: install `logrotate` | verified (package lists); live test | The official 13 image has no logrotate: `dpkg.log`, the apt and unattended-upgrades logs would grow for ever.
6.1 | BBR and fq | rec | once | built-in | same two files | verified (config of the normal kernel); live test (cloud kernel) | Both are modules. Debian's built-in default qdisc is `fq_codel`.
6.5 | Security sysctls | rec | once | built-in | file, with `kernel.yama.ptrace_scope = 1` and `kernel.kptr_restrict = 1` | verified; live test (`ptrace_scope` on 13) | Ubuntu sets these two by itself, Debian does not. Never use `/etc/sysctl.conf`.
6.6 | `rp_filter` | rec | once | human | file line | verified | Default 0 on 12, 2 per interface on 13. Write the value that you want.
7.2 | Core dumps off | rec | once | script | same files | verified | 13 sets the soft limit to 0. 12 has kernel defaults. No `systemd-coredump` on either.
7.7 | `/tmp` in memory | rec | once | script | file on 12 only | verified | 13 has it: half of the memory at most, files older than 10 days are deleted. 12 has it on disk.
7.10 | Third-party apt sources | must | ongoing | built-in | same | verified | `apt-key` exists on 12 and is gone on 13.
8.5 | Xray restart drop-in | must | once | built-in | same file | verified (topic 20 notes) | 12 ignores `RestartSteps=`, `RestartMaxDelaySec=` and `RestartMode=`, with a warning.
8.6 | Xray sandbox | rec | once | built-in | same file | verified (topic 20 notes); live test | `SocketBindDeny=` works on 13, does nothing on 12. Before `IPAddressDeny=` read `/etc/resolv.conf`: ISO installs have no local stub resolver.
9.10 | `OnFailure=` | rec | once | built-in | same file | verified (topic 20 notes) | 12: fires only when systemd gives up. 13: at every crash.
9.11 | Pending reboot | rec | ongoing | script | command | verified | Same file `/run/reboot-required`. Compare kernels with `uname -v`, not `uname -r`.
9.14 | Login history | rec | ongoing | script | command | verified | 13 has no `last`, `lastb`, `lastlog`. Use `journalctl -u ssh`.
9.17 | Vulnerability summary | opt | ongoing | script | command | verified (package exists) | `debsecan --only-fixed` instead of `pro cves`.
12.2 | End of the release | must | ongoing | human | value: a date | verified | Column 7 of `/usr/share/distro-info/debian.csv`. 13: 2030-06-30. 12: 2028-06-30.
12.3 | "Patch now" | rec | ongoing | human | command | verified | Same command without `needrestart`; then reboot.
12.4 | Advisories | rec | ongoing | human | nothing | verified | 13: DSA (debian-security-announce). 12: DLA (debian-lts-announce).
12.9 | Release upgrade 12 to 13 | opt | once | human | nothing | verified | Rebuild instead. If not: OpenSSH on 12 must be `deb12u7` or newer first.
NEW | A full `PATH` in the first line of every script | must | ongoing | script | file line: `PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin; export PATH` | verified (build rules of openssh) | Debian's sshd gives normal users a path without `sbin`. `command -v ufw` then says "missing" although it is there.
NEW | Boot image with light compression, on servers with 1 GB or less | opt | once | built-in | file `/etc/initramfs-tools/conf.d/90-local.conf`: `COMPRESSLEVEL=1` | verified (script and changelog); measured (memory) | Debian packs with zstd level 9. On 12 that takes 85 to 185 MB at every kernel update, on 13 less. Ubuntu 24.04 uses level 1. A swap file does the same job.
NEW | Two sulogin files before root is locked (topic 1's row, confirmed) | must if root is locked | once | built-in | two drop-ins with `Environment=SYSTEMD_SULOGIN_FORCE=1` | verified; live test | Debian lacks Ubuntu's patch, and the installer sets nothing. Harmless on Ubuntu, so write them everywhere.
NEW | LLMNR and mDNS off | rec | once | built-in | file `/etc/systemd/resolved.conf.d/90-local.conf`: `[Resolve]`, `LLMNR=no`, `MulticastDNS=no` | verified (build rules); live test | Debian builds systemd-resolved with LLMNR on, in 12 and 13. Changes nothing on Ubuntu, so write it everywhere the service exists.
NEW | Name lookup works after the first boot | must | once | script | command: `getent hosts deb.debian.org` | verified (forum report) | Templates with ifupdown and cloud-init 25.1.4 can end up without DNS. Stop before apt runs.
NEW | Ask the system, not the name of the distribution | must | once | script | command | inference | `systemctl is-enabled ssh.socket`, `command -v`, `ssh -V`. The name is needed only for the end date and for messages.
NEW | Kernel version from `uname -v` | rec | ongoing | script | command | own knowledge | On Debian `uname -r` shows an ABI name. The package version, for example `6.12.122-1`, is in `uname -v`.
NEW | Nothing that must survive a reboot goes to `/tmp` | must | ongoing | script | nothing | verified | 13: memory. 12: emptied at boot. Rollback scripts belong in `/root` or `/usr/local/sbin`.
NEW | Fresh package lists when an update looks stuck | opt | ongoing | script | command: `rm -rf /var/lib/apt/lists/*`, then `apt-get update` | verified (the bug); own knowledge (the cure) | An interrupted `apt-get update` can leave old lists that look current. Fixed only in apt 3.3.0.
NEW | Packages without LTS support (12 only) | opt | ongoing | script | command: `check-support-status` (package `debian-security-support`) | verified | LTS does not cover every package. Worth one run on an existing 12.

## The short list of Debian exceptions

### Takeaway

Write the same superset of files on all four releases, probe the system, and branch in five places. Then "Debian" and "Ubuntu" hardly appear in the code. The superset itself has never been run on Debian (live test).

### A. The same on all four releases, needed because of Debian

| What the tool writes or runs everywhere | Why Debian needs it | Effect on Ubuntu |
|---|---|---|
| In `52unattended-upgrades-local`: `Allowed-Origins { "${distro_id}:${distro_codename}-updates"; };` **and** `Origins-Pattern { "origin=Debian,codename=${distro_codename}-updates"; };` | The first line is compared with the archive's field `Suite`. On Debian that is `stable-updates` (13) or `oldstable-updates` (12), so it matches nothing there. The program adds both lists together (verified: `get_allowed_origins()` in 2.9.1 and 2.12; suite names in Debian's `50unattended-upgrades`) | The second line matches nothing |
| `/etc/systemd/system/emergency.service.d/90-local.conf` and `rescue.service.d/90-local.conf`, each with `[Service]` and `Environment=SYSTEMD_SULOGIN_FORCE=1` | With a locked root Debian's `sulogin` refuses | None: Ubuntu's patch already opens the shell |
| `/etc/systemd/resolved.conf.d/90-local.conf` with `[Resolve]`, `LLMNR=no`, `MulticastDNS=no`, then `systemctl restart systemd-resolved`. Only if the service exists | Debian builds the service with LLMNR on, in 12 and 13 | None: already off |
| In the sysctl file: `kernel.yama.ptrace_scope = 1`, `kernel.kptr_restrict = 1`, `rp_filter = 2` | 0, 0, and 0 on 12 | None: the same values as Ubuntu's own files |
| `chmod 700 /home/<admin>` after `useradd -m` | 0755 on 12 | 0750 becomes 0700 |
| Rollback as a script file, never as inline commands | 12 changes `;` and `$` after a `daemon-reload` (topic 20 notes) | None |
| `PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin; export PATH` as the first line of every script | sshd gives a normal user a path without `sbin`. Every probe without `sudo` would go wrong (section "SSH and accounts") | None: the same folders are in the path already |
| Scripts through `bash -s` | `dash` on 12 has no `pipefail` | 24.04 has none either |
| `apt-get install -y ufw unzip logrotate unattended-upgrades curl ca-certificates sudo` | each of them is missing somewhere on Debian | Already there, or missing on the minimal images too |
| Only with fail2ban: packages `fail2ban nftables python3-systemd`, jail file with `backend = systemd` and `banaction = nftables[type=multiport]` | 12 does not start without it. 13 on the official image would run and ban nobody | None: the same as the defaults |
| Optional, on 1 GB or less: `COMPRESSLEVEL=1` in `/etc/initramfs-tools/conf.d/90-local.conf` | Debian packs the boot image with zstd level 9 (section "System") | None: 24.04 uses level 1 already, 26.04 has dracut and does not read the file (topic 18 has its cure) |
| Only with needrestart: `$nrconf{restart} = 'a';` in `/etc/needrestart/conf.d/50-local.conf` | Debian's default only lists | None (topic 3 notes) |

### B. The five real branches

| # | Question to the system | One answer | The other answer |
|---|---|---|---|
| 1 | `systemctl is-enabled ssh.socket` | `enabled` (Ubuntu): a port change needs `systemctl daemon-reload && systemctl restart ssh.socket` | `disabled` (Debian): `systemctl reload ssh`. Not `is-active`: a *failed* socket on Ubuntu would look like Debian (topic 20 notes) |
| 2 | OpenSSH version, from `ssh -V` | 9.9 or newer: penalties and ML-KEM names may be written | 9.2 (12) and 9.6 (24.04): leave them out, or `sshd -t` fails. Penalties exist from 9.8, ML-KEM from 9.9 |
| 3 | cloud-init version, from `cloud-init --version` | 23.4 or newer: exit code 2 of `status --wait` is a warning, go on (topic 5 notes) | 22.4.2 (12): only 0 and 1. Read the word after `status:` |
| 4 | `ID` in `/etc/os-release` | `ubuntu`: end date from `ubuntu.csv` | `debian`: end date from column 7 (LTS) of `debian.csv` |
| 5 | `command -v pro snap` | there: the Ubuntu-only items 2.10, 2.11, 5.12 apply | not there: skip them without a message |

Not a branch:

- **The default user's name.** Read it from `/etc/sudoers.d/90-cloud-init-users` instead of expecting `ubuntu` or `debian`.
- **`/etc/debian_version`.** The file exists on Ubuntu too (`trixie/sid` on 24.04, `forky/sid` on 26.04, seen in both images). It does not tell Debian from Ubuntu. Use `ID` in `/etc/os-release`.
- **The kernel metapackage.** Any installed `linux-image-*` package without a version number in its name is right (item 1.5).
- **systemd 252 on Debian 12.** Unknown lines are only a warning. Leave `RestartSteps=`, `RestartMaxDelaySec=` and `RestartMode=` out everywhere: they are nice, not needed.

### C. Nothing to do on Debian

Ubuntu Pro and ESM (2.10), Livepatch (2.11), snapd (5.12), kdump and `crashkernel` (5.5), apport (7.3), `motd-news` and the slow login scripts (5.14), `update-notifier`, the vsock check on 12, `/etc/sudoers-rs`, the Rust versions of `sudo` and coreutils, `60-cloudimg-settings.conf`.

### D. Order

The same as on Ubuntu, with two additions: the name lookup test comes before the first apt run, and the two sulogin files come before root is locked.

### E. The generation often matters more than the family

12 behaves like 24.04, and 13 like 26.04, in these points. A tool that already handles both Ubuntu releases handles Debian too.

| Behaviour | 12 and 24.04 | 13 and 26.04 | Source |
|---|---|---|---|
| `/etc/sysctl.conf` at boot | read, through the link `/etc/sysctl.d/99-sysctl.conf` | not read | [rn13], 5.1.15; `debian/systemd.links` of 252 and changelog of 257; topic 21 notes |
| `/tmp` | on disk | in memory, files older than 10 days are deleted | [rn13], 5.1.6 and 5.2.1; topic 20 notes |
| Reboot command while apt installs something | goes through and cuts dpkg off | refused | topic 20 notes, not run |
| `SocketBindDeny=` | no effect, no message | works | topic 20 notes, not run |
| `PerSourcePenalties`, ML-KEM key exchange | do not exist | on by default | topic 1 notes |
| `set -o pipefail` in `sh` | error | works | topic 15 notes |
| `last`, `lastb`, `lastlog` | there | gone | [rn13], 5.1.9; topics 22 and 23 notes |

## Every round-1 item on Debian

### Takeaway

Of 151 items, 103 use the same command and path on Debian 13 as on Ubuntu 24.04, 59 of them without any remark. The other 48 differ in a value or a package name, or do not exist on Debian.

How to read it: "same" means that command, path, package, service name and default are those of Ubuntu 24.04. (v) verified, (3p) third party, (o) own knowledge, (t) needs a live test.

### Findings

| # | Item | Debian 13 | Debian 12, if different |
|---|---|---|---|
| 0.1–0.4 | provider account, fallbacks, laptop keys | same (o) | |
| 0.5 | release | support to 2028-08-09, LTS to 2030-06-30 (v) | LTS only, to 2028-06-30 (v) |
| 1.1 | first login | user `debian` or `root` (v) | |
| 1.2 | host key fingerprint | same (v) | |
| 1.3 | bootstrap key for root | same limit as on Ubuntu images: root's key only prints a message, start as `debian` (v, topic 1 notes) | |
| 1.4 | inventory | no `nft`, no `ufw`, socket off (v) | |
| 1.5 | kernel metapackage | `linux-image-cloud-amd64` or `linux-image-amd64` (v, 3p) | |
| 1.6 | security archive | suite `trixie-security` (v); images use `mirror+file:` (3p) | `bookworm-security`, also for LTS (v) |
| 2.1 | first upgrade | same (v) | |
| 2.2 | base tools | same package names (v); more of them missing | |
| 2.3 | unattended-upgrades | in the images and on (v, t); not on ISO installs | |
| 2.4 | origins | `Origins-Pattern` (v) | |
| 2.5 | dpkg options, drop-ins | same (v) | |
| 2.6 | cleanup | same keys (v) | |
| 2.7 | automatic reboot | same keys and code (v, t) | |
| 2.8 | apt timers | same units, same random delays of 12 hours and 60 minutes (v) | |
| 2.9 | needrestart | not installed; only lists by default (v) | |
| 2.10, 2.11 | Pro, Livepatch | do not exist (v) | |
| 3.1 | cloud-init settings | same path and keys (v) | |
| 3.2 | sudo | classic 1.9.16p2 (v) | classic 1.9.13p3 (v) |
| 3.3 | admin user | same; home 0700 (v) | home 0755 (v) |
| 3.4 | sudo rule | same (v) | |
| 3.5–3.7 | keys, client file, fresh login test | same (v) | |
| 3.8 | rollback timer | same (v, topic 20) | only with a script file (v, topic 20; t) |
| 3.9 | `00-hardening.conf` | same, all keywords known (v, t) | same (v, t) |
| 3.10 | cloud-init's sshd file | same name (v) | |
| 3.11 | test and reload | same (v) | |
| 3.12 | negative tests | penalties on (v) | no penalties (v) |
| 3.13 | crypto file | not needed (v) | no ML-KEM names (v) |
| 3.14 | host keys | same (v) | extra DSA key from cloud-init (v) |
| 3.15 | `ssh-audit` | same; Debian's own package is old, 3.3.0 (v) | 2.5.0 (v) |
| 3.16 | other port | `reload ssh`, no socket (v, t) | |
| 3.17 | lock root | same command; sulogin files first (v, t) | |
| 3.18 | default user | `debian` (v) | |
| 3.19 | penalties | on, same values as OpenSSH 10.2 (v) | do not exist (v) |
| 3.20 | second factor, certificates | same (o) | |
| 4.1 | existing rules | same commands; `nft` may be missing (v) | |
| 4.2 | one manager | same; `nftables.service` off (v) | |
| 4.3 | install ufw | never installed (v) | |
| 4.4–4.7 | ufw rules | same code (v) | |
| 4.8 | enable and check | same (v, t); repair script `/usr/lib/ufw/ufw-init` | `/lib/ufw/ufw-init` (v) |
| 4.9 | `ufw limit` | same; needs the module `xt_recent` (v, t for the cloud kernel) | |
| 4.10 | logging | journal only (v) | |
| 4.11, 4.12 | ICMP, provider firewall | same (v) | |
| 4.13 | listening audit | port 5355 (LLMNR) can be open (v, t) | |
| 4.14 | choice of a tool | same | |
| 4.15 | fail2ban jail | runs as shipped, bans only with the package `nftables` (v, t) | needs two changes (v, t) |
| 4.16 | ban action | `nftables` already (v) | `iptables-multiport` (v) |
| 4.17–4.19 | ban times, ignore list, recidive | same keys (v) | |
| 4.20 | sshguard, CrowdSec | sshguard 2.4.3, CrowdSec 1.4.6 (v) | 2.4.2, 1.4.6 (v) |
| 4.21, 4.22 | port 25, Docker | same (v) | |
| 5.1 | swap file | same commands; image without swap (o, t) | |
| 5.2 | swappiness | same (o) | |
| 5.3 | zswap, zram | zswap off (v); `systemd-zram-generator` 1.2.1, `zram-tools` 0.3.7 (v) | 1.1.2, 0.3.3 (v) |
| 5.4 | out of memory | same; `earlyoom` 1.8.2 (v) | 1.7 (v) |
| 5.5 | kdump | not installed (o) | |
| 5.6 | time sync | timesyncd (3p) | timesyncd (v) |
| 5.7 | time zone | same command; no `/etc/timezone` (v) | |
| 5.8 | hostname | same; `preserve_hostname: false` by default (v) | |
| 5.9 | locale | same; GNU coreutils (v) | |
| 5.10 | journald | same; on disk (v) | |
| 5.11 | disk housekeeping | no `logrotate` in the image; `/tmp` in memory (v) | `/tmp` on disk, emptied at boot (v) |
| 5.12 | snapd | not installed (v) | |
| 5.13 | cloud-init off | same marker file (v) | |
| 5.14 | login message | only `/etc/motd` and `10-uname` (v) | |
| 5.15 | shell comfort | same (o) | |
| 6.1 | BBR and fq | both as modules (v); effect on the interface after a reboot (t) | |
| 6.2, 6.3 | MTU probing, connection table | same (v) | |
| 6.4 | open files | same (v) | |
| 6.5 | security sysctls | two values lower than Ubuntu's (v) | |
| 6.6 | `rp_filter` | 2 per interface (v) | 0 (v) |
| 6.7, 6.8 | other sysctls, IPv6 | same (o) | |
| 7.1 | AppArmor | on (v) | |
| 7.2 | core dumps | soft limit 0 (v) | kernel default (v) |
| 7.3 | Apport | does not exist (v) | |
| 7.4 | unneeded packages | less to remove (v) | |
| 7.5 | rare protocols | all six exist as modules (v) | |
| 7.6 | rare file systems | same (v) | |
| 7.7 | `/tmp` in memory | default (v) | not by default (v) |
| 7.8 | `/dev/shm` | same (o) | |
| 7.9 | account checks | same (o) | |
| 7.10 | other apt sources | no `apt-key` (v) | `apt-key` still there (v) |
| 7.11 | small hardening | same; no `cron` in the image (v) | |
| 7.12 | things to skip | same | |
| 8.1–8.4 | Xray install | same (topic 8 notes; t) | |
| 8.5 | restart drop-in | same (v) | three keys unknown (v) |
| 8.6 | sandbox | same, `SocketBind…` works (v, t) | `SocketBind…` without effect (v) |
| 8.7–8.12 | the other Xray items | same (o) | |
| 9.1–9.9 | alert channel, monitors, checks | same; no `cron` in the image (v) | |
| 9.10 | `OnFailure=` | at every crash (v) | only at the end (v) |
| 9.11 | pending reboot | same file (v) | |
| 9.12 | updates really run | same stamps and files (v) | |
| 9.13 | time sync lost | same (o) | |
| 9.14 | login alerts | same; no `last` (v) | `last` exists (v) |
| 9.15, 9.16 | drift, fail2ban health | same (o) | |
| 9.17 | vulnerability summary | `debsecan` (v) | |
| 9.18–9.21 | Xray, inventory, target, connections | same (o) | |
| 9.22, 9.23 | vnStat, digest | vnStat 2.13 (v) | 2.10 (v) |
| 9.24 | watchdog | modules exist in the normal kernel (v), cloud kernel (t) | |
| 9.25 | Lynis, debsums | Debian's Lynis is 3.1.4 (v) | 3.0.8 (v) |
| 9.26 | heavy stacks | skip | |
| 10.1–10.3 | snapshots, backup, rebuild | same (o) | |
| 11.1 | reboot test | same (v) | |
| 11.2 | before and after | same (o) | |
| 12.1 | review | same | |
| 12.2 | end of the release | 2030-06-30 (v) | 2028-06-30 (v) |
| 12.3 | "patch now" | without needrestart (v) | |
| 12.4 | advisories | DSA | DLA |
| 12.5–12.8 | Xray, blocking, billing, keys | same | |
| 12.9 | after an upgrade to 13 | new defaults of OpenSSH 10.0 (v) | first OpenSSH `deb12u7` or newer (v) |

### NEW rows of the other topics

They hold on Debian as they are, with these exceptions:

| Row (topic) | On Debian |
|---|---|
| Wait for a new server without tripping penalties (1) | 12 has no penalties. The waiting is right anyway |
| Rollback and repair commands while sshd is down (1) | `mkdir -p /run/sshd` first, on both (topic 20 notes) |
| Go back to a plain `ssh.service` (1) | already so |
| Write files through a temporary file (1), POSIX options only (21) | Good practice. The traps of Ubuntu 26.04 (Rust coreutils) do not exist |
| `PerSourcePenaltyExemptList` (1) | only on 13 |
| `/etc/sudoers-rs` (1), stderr of sudo-rs (23) | does not apply |
| Install `nftables` with fail2ban (2) | needed on the official images |
| vsock listener for SSH (2, 21) | possible on 13 (systemd 257 has the generator), not on 12 |
| Update apt first, with `Acquire::Retries=0` (3, 11) | the advisory names the same setting ([DSA-6607-1][dsa6607]). Fixed in 3.0.4 and 2.6.2 |
| Repair an interrupted dpkg (3), age of the security list (3) | same. The file name ends in `-security_InRelease` with all three address forms |
| HTTPS in the apt sources (3) | the official images already use `https://deb.debian.org` (third party). ISO installs and providers: often plain HTTP (own knowledge) |
| GA kernel, no HWE kernel (3) | does not apply. There is one kernel per release. Do not take it from backports |
| Exit codes of `cloud-init status --wait` (5) | 12: only 0 and 1 |
| Admin name must not exist (5, 21) | same check. `admin` is free on Debian, avoid it anyway |
| `net.mptcp.enabled = 0` (11, 24) | same: MPTCP is built in on both |
| `systemd-run --expand-environment=no` (15) | not on 12 |
| `apt-get update --error-on=any` (15) | works on both |
| Kernel module check (21) | more important: the cloud kernel has fewer drivers |
| Slow login scripts (22) | none on Debian |
| `fq` at every boot (23) | unknown, live test |
| Login history without `last` (23) | 13 like 26.04 |

## True on Ubuntu, wrong on Debian

### Takeaway

One statement about Debian in the finished notes is wrong (LLMNR, topic 2). The other lines below are right for Ubuntu and must not be carried over, or they are open questions that can now be closed.

### Findings

| Note | Statement | Debian fact |
|---|---|---|
| **02**, corrections (F16), row 4.13, section on listeners | LLMNR is "already off on Ubuntu 24.04, Ubuntu 26.04 and Debian 13" | **Wrong for 13.** `debian/rules` turns LLMNR off only in the branch for Ubuntu. Debian's branch is empty in 257 and still in 263, and the upstream default is `yes`. Details in "Firewall and listeners" |
| **02**, version section | "a standard Debian has `nft` but not `iptables` until ufw pulls it in" | True for ISO installs. The official images are the other way round: `iptables` yes, `nft` no |
| **02**, "for topic 19" | is systemd-resolved in the images, with LLMNR on? | The package is there, on 12 and 13, and it is built with LLMNR on. Whether the image adds its own switch against it: live test |
| **01**, gaps | is `ssh.socket` really off after installation? | Yes: `dh_installsystemd -popenssh-server --no-enable ssh.socket`, and Debian's README says how to switch it on by hand ([difference files][patches], openssh) |
| **01**, gaps | does the installer set `SYSTEMD_SULOGIN_FORCE`? | No: `user-setup` 1.95 (12) and 1.107 (13) contain nothing about it |
| **01**, gaps | what does the image write into `sshd_config`? | Still open. The image build of 2018 did change the file (section "SSH and accounts") |
| **01**, users | home directory mode 0750; `%admin` in `/etc/sudoers`; group `admin` exists | 0700 on 13, 0755 on 12 with `useradd -m`. No `%admin`, no group `admin` |
| **01**, root | a locked root still gets the emergency shell | Not on Debian |
| **01, 20, 22, 23** | systemd owns port 22; `ssh.service` can be inactive; `/run/sshd` is missing until the first login | sshd owns the port and runs all the time, so `/run/sshd` is there |
| **03**, open question | do the official images ship unattended-upgrades? | Yes, in 12 and 13 (package lists), and its default is on |
| **03**, kernel section; **24**, gaps | dates of Debian's kernel fix not known | DSA-6568-1: 2026-10-16 (13). DLA-4841-1: 2026-10-17 (12) |
| **03**, `-updates` | the kernel fix reached `-updates` some days before the security archive | On Debian kernel fixes come through the security archive first. `-updates` is for urgent non-security fixes |
| **03**, `dbus` | writes the reboot flag (inference for Debian) | Confirmed in Debian's changelog |
| **03, 21** | needrestart restarts services by itself | That is Ubuntu's patch. Debian lists only |
| **05**, exit codes | 2 means "done with warnings"; `extended_status` in the JSON | 12 has neither. 13 has both |
| **05, 21, 22, 23** | `60-cloudimg-settings.conf` says `PasswordAuthentication no` | The file does not exist on Debian |
| **08**, sandbox | DNS goes to `127.0.0.53`, so `IPAddressDeny=` for private ranges is safe | True for the official images. ISO installs and ifupdown templates ask the provider's server directly. If its address is private, Xray loses DNS |
| **08, 24** | `SocketBindDeny=` protects | No effect on 12 (topic 20) |
| **21, 22** | `/var/log/auth.log`, rsyslog in the standard image | Not on 13. On 12 only where rsyslog is installed |
| **21, 23** | `/etc/sysctl.d/10-*.conf` (24.04) and `/usr/lib/sysctl.d/55-*.conf` (26.04) set `kptr_restrict`, `ptrace_scope` and others | All these files are Ubuntu's ([difference files][patches], procps) |
| **21** | unprivileged user namespaces are restricted by AppArmor | Debian's kernel has no such option. They are allowed |
| **21** | the cloud image has no `zram` and no `i6300esb` module (24.04) | The normal Debian kernel has both. The cloud kernel: live test |
| **15, 20–24**, read-only checks | `sysctl -n`, `swapon --show`, `tc qdisc show`, `modinfo`, `command -v ufw` run as a normal user | "command not found" on Debian over SSH, because the path has no `sbin`. Use `sudo` or set `PATH` first |
| **20**, reboots | root's `systemctl reboot` is refused while apt works, and one should never force it with `-i` | The same on 13: apt 3.0 takes the same lock (verified: `dpkgpm.cc`). But the polkit rule that would let `-i` through is switched on only in Ubuntu's build of systemd (verified: `debian/rules` of 259.5), so on 13 even `-i` may be refused (live test). If apt hangs: `systemctl kill --signal=KILL apt-daily-upgrade.service` first, then reboot |
| **18**, boot image | 24.04 packs with zstd level 1, 26.04 with dracut and level 15, which breaks small servers | Debian has initramfs-tools with level 9. That is no danger with a swap file (section "System") |
| **21**, module lists | `/etc/modprobe.d/blacklist-rare-network.conf` and the other `blacklist-*.conf` files switch rare protocols off | All of them are Ubuntu's ([difference files][patches], kmod). On Debian item 7.5 has more to do |
| **21, 22, 23** | motd scripts, `apport`, `snapd`, `pro`, `update-notifier`, `ubuntu-release-upgrader` | None of them on Debian |
| **23** | `sudo` is sudo-rs, coreutils in Rust, chrony with NTS, `fq` does not reach the interface | All only on 26.04. Debian has the classic tools and timesyncd. Its images use `initramfs-tools`, not dracut, so the `fq` problem should not occur (inference, live test) |

## Versions, and what follows from them

### Takeaway

Debian 13 sits between Ubuntu 24.04 and 26.04 and brings no surprise. Debian 12 is older than 24.04 in the four programs that matter for a setup tool: OpenSSH, systemd, cloud-init and dash.

### Findings

Versions on 2026-12-22. Source: Debian's source index and security index of that day ([vuln], folders `tracker/source` and `tracker/updates-source`; read with a script). "Security" is given only where it is newer than the main archive.

| Package | Debian 12 (12.15) | Debian 13 (13.8) | Ubuntu 24.04 / 26.04 |
|---|---|---|---|
| kernel | 6.1.176, security 6.1.195-1 | 6.12.117, security 6.12.122-1 | 6.8 / 7.0 |
| systemd | 252.39-1~deb12u2 | 257.13-1~deb13u1 | 255.4 / 259.9 |
| OpenSSH | 9.2p1-2+deb12u10 | 10.0p1-7+deb13u4 | 9.6p1 / 10.2p1 |
| sudo | 1.9.13p3-1+deb12u4 | 1.9.16p2-3+deb13u5, security +deb13u8 (2026-12-21) | 1.9.15p5 / sudo-rs 0.2.13 |
| apt | 2.6.1, security **2.6.2** | **3.0.4** | 2.8.4 / 3.2.1 |
| unattended-upgrades | 2.9.1+nmu3 | 2.12 | 2.9.1+nmu4 / 2.12 |
| needrestart | 3.6-4+deb12u3, security u4 | 3.11-1, security 3.11-1.1~deb13u2 | 3.6 / 3.11 |
| ufw | 0.36.2-1 | 0.36.2-9 | 0.36.2-6 / 0.36.2-9build1 |
| nftables | 1.0.6-2+deb12u2 | 1.1.3-1 | 1.0.9 / 1.1.6 |
| iptables | 1.8.9-2 | 1.8.11-2 | 1.8.10 / 1.8.11 |
| fail2ban | 1.0.2-2 | 1.1.0-8 | 1.0.2-3ubuntu0.1 / 1.1.0-9 |
| cloud-init | 22.4.2-1+deb12u4 | 25.1.4-1+deb13u1 | 26.2 / 26.2 |
| netplan | 0.106-2+deb12u1 | 1.1.2-7 | see topic 21 |
| systemd-resolved, systemd-timesyncd | as systemd | as systemd | as systemd |
| chrony | 4.3-2+deb12u3 | 4.6.1-3+deb13u2 | – |
| AppArmor | 3.0.8-3 | 4.1.0-1 | see topic 21 |
| Python | 3.11.2 | 3.13.5 | 3.12.3 / 3.14.3 |
| OpenSSL | 3.0.20, security 3.0.22 | 3.5.9, security 3.5.10 | – |
| rsyslog | 8.2302.0 | 8.2504.0 | – |
| dash | 0.5.12-2 | 0.5.12-12 | – |
| coreutils | GNU 9.1 | GNU 9.7 | GNU 9.4 / Rust 0.10 |
| initramfs-tools | 0.142 | 0.148.4 | initramfs-tools / dracut |

**What changes because of the version**

- **OpenSSH 9.2 (12).** Six keywords are missing compared with 10.0: `PerSourcePenalties`, `PerSourcePenaltyExemptList`, `RefuseConnection`, `PAMServiceName`, `SshdSessionPath`, `SshdAuthPath`. None was removed. (verified: keyword table in `servconf.c`, tags [V_9_2_P1][ossh] and V_10_0_P2) An unknown keyword makes `sshd -t` fail.
- `sshd -G` (print the settings without keys) exists on 13, not on 12. `sshd -T` works on both. (verified: option list in `sshd.c`)
- The default key exchange starts with `sntrup761x25519-sha512@openssh.com` on 12 and with `mlkem768x25519-sha256` on 13. 12 still offers the finite-field Diffie-Hellman groups, 13 does not. (verified: `myproposal.h`)
- `DebianBanner` works on both, but `sshd -T` prints it only on 13 (topic 1 notes).
- **systemd 252 (12).** No `RestartSteps=`, `RestartMaxDelaySec=`, `RestartMode=`. `OnFailure=` fires only at the end. `SocketBindDeny=` has no effect. `systemd-run` has no `--expand-environment`. A transient command with `;` or `$` is damaged by a `daemon-reload`. (verified in topic 20's notes)
- **cloud-init 22.4.2 (12).** `cloud-init status` ends with 1 on an error and with 0 in every other case (verified: [cmd/status.py, line 163][ci-status-12]). No code 2, no `extended_status`, no `recoverable_errors`. 25.1.4 has all three.
- **dash (12).** `set -o pipefail` came with 0.5.12-7 (verified: package changelog, topic 15 notes). So a script for `sh` with `pipefail` stops on 12 and works on 13.
- **fail2ban 1.0.2-2 (12).** Its defaults read `/var/log/auth.log`. Without that file the service does not start.
- **apt 2.6 and 3.0.** Same defaults where it matters (section "Automatic updates"). 3.0 has no `apt-key` any more: it left in 2.9.17 (verified: apt changelog; the file is in tag 2.6.1 and not in 3.0.3).
- Everything in topic 15's table about Debian (sudo, coreutils, `pipefail`, systemd, Python) is right. (verified)

### Gaps

- The newest `sudo` fix on 13 is one day old (DSA-6727-1). Its content was not read.

## The official cloud images

### Takeaway

The official image is a small, clean server: SSH, cloud-init, netplan, systemd-resolved, AppArmor, unattended-upgrades. It has no firewall tool, no `unzip` and no needrestart. Take `generic` if `genericcloud` misses a driver. Never take `nocloud` for a server.

### Findings

**The variants** (verified: [header page of the image directory][imgpage], a public mirror; topics 5 and 17 use the same page)

- `generic`: "should run in any environment using cloud-init".
- `genericcloud`: the same with "a reduced set of hardware drivers in the kernel".
- `nocloud`: "does not run cloud-init and boots directly to a root prompt". That is an open root console. It is meant for tests on your own machine.

**Packages.** Debian builds a metapackage from its image configuration. It is the union of all variants, so it can contain more than one image does. Read in Debian's own install logs: [version 0.0.9 of January 2025 for 13][img13], [version 0.0.6 of May 2022 for 12][img12]. The [package sets for 13][set13] and [for 12][set12] of the reproducible-builds project agree.

| | Debian 13 | Debian 12 |
|---|---|---|
| Login and boot | openssh-server, sudo, cloud-init, cloud-guest-utils, cloud-initramfs-growroot | the same |
| Kernel | `linux-image-cloud-amd64` or `linux-image-amd64`, GRUB | the same |
| Network | netplan.io, systemd-resolved, libnss-resolve | netplan.io, systemd-resolved; `libnss-resolve` was removed in April 2024 ([mailing list][cloudlist]) |
| Firewall tools | **iptables**, no nftables, no ufw | the same |
| Updates | **unattended-upgrades**, apt-listchanges, no needrestart | the same |
| Time | systemd-timesyncd, only Azure chrony ([parity]) | chrony is listed (Azure); the others: not verified |
| Logs | no rsyslog, **no logrotate, no cron** | rsyslog and logrotate were in the list of 2022, no cron |
| Hardening | apparmor, linux-sysctl-defaults | apparmor |
| Tools | curl, wget, ca-certificates, python3, screen, less, nano, vim, tcpdump, traceroute, socat, bind9-host | curl, wget, python3, screen, nano, vim, bind9-host |
| Missing | unzip, jq, htop, tmux, lsof, rsync, git, gnupg, dig, fail2ban | unzip, jq, tmux, rsync, gnupg, dig |

- The third-party comparison with the images of November 2026 confirms for 13: `genericcloud` has the cloud kernel, `generic` the normal one, both have cloud-init, netplan, systemd-networkd, systemd-resolved, systemd-timesyncd and AppArmor, and no agent of a provider.
- What Ubuntu has and Debian does not: ufw (standard image), needrestart (standard image), snapd, `ubuntu-pro-client`, apport, update-notifier, motd-news and its scripts, `unminimize`.

**Default user** (verified: [cloud.cfg.tmpl 25.1.4][ci-cfg-13]): `debian`, password locked, groups `adm, audio, cdrom, dialout, dip, floppy, netdev, plugdev, sudo, video`, rule `ALL=(ALL) NOPASSWD:ALL`. The rule goes into `/etc/sudoers.d/90-cloud-init-users`. On EC2 the user is `admin` ([parity] project's specification).

**Root** (verified: same template): `disable_root: true`. A key for root only prints "Please login as the user debian". The password of root is locked in the image (third party).

**Other defaults of that template**: `preserve_hostname: false`; `apt: preserve_sources_list: true`, so cloud-init leaves the apt sources alone; no `ssh_pwauth`, so cloud-init writes `50-cloud-init.conf` only when the provider's data ask for it. Package mirrors: `https://deb.debian.org`.

**apt sources** (third party): `/etc/apt/sources.list.d/debian.sources` in the new format, with `URIs: mirror+file:///etc/apt/mirrors/debian.list` and `.../debian-security.list`. Suites: release, `-updates`, `-backports` and `-security`. Backports have a low priority, so nothing comes from there by itself.

- A check of the sources must therefore read the `.sources` format and follow `mirror+file:`.
- The list files then have names such as `_etc_apt_mirrors_debian-security.list_dists_trixie-security_InRelease` (inference from `URItoFileName()` in apt). Topic 3's check with `*-security_*Release` finds them.

**Timers**: `apt-daily`, `apt-daily-upgrade`, `fstrim` (enabled by the package on both, verified), `systemd-tmpfiles-clean`, `man-db`, `dpkg-db-backup`, `e2scrub_all` (own knowledge). 13 has `apt-listchanges.timer`, which runs once and switches itself off (verified).

### Inferences

- The two package lists are older than today's images. The things that a tool depends on (unattended-upgrades on, no `nft`, no logrotate) are in "Needs a live test".

### Gaps

- The manifest of each image (`cloud.debian.org`) and the build configuration (`salsa.debian.org`) do not allow automated reading. Not bypassed.
- Whether the 12 image of today still has rsyslog. By the release notes it should not (5.1.7), by the list of 2022 it did.
- Debian's own `cloud.cfg` for 22.4.2: the upstream template of that version still says `ubuntu`, so Debian must have changed it. The result (`debian`) is well known.

## Provider templates

### Takeaway

Providers change three things: how you log in, the firewall, and the network stack. All three decide whether a tool works, so probe them before the first change.

### Findings

- **Vultr:** a firewall is on at the first start. On Debian it is **nftables**, on Ubuntu ufw (verified: [Vultr manual][vultr], updated 2023-11-21). ufw on top of it gives two firewalls. Look first; if the rules are the provider's own, switch `nftables.service` off in the same step that switches ufw on.
- **Hetzner:** login as root. With a key it comes through cloud-init and no password is sent; without a key a root password comes by mail (verified: [Hetzner FAQ][hetzner]).
- **OVHcloud:** user `debian`, root off, a temporary password that must be changed at the first login, and the session ends after that (verified: [OVHcloud guide][ovh]). A tool sees "password change required" and must stop with a clear message (topic 1 notes).
- **Proxmox and similar panels:** the official 13 image has netplan and a working resolver. A template with ifupdown writes `/etc/network/interfaces.d/50-cloud-init`, and cloud-init 25.1.4 puts the DNS servers under `lo`, where the hook for the resolver ignores them. Result: no DNS (verified as a report: [Proxmox forum][pve]).
- Often also (own knowledge): `PermitRootLogin yes` in the main `sshd_config`, an agent of the provider, plain HTTP mirrors, `exim4` or `rpcbind` on old templates.

**Probe before the first change** (read-only): `whoami`, `sshd -T`, `iptables-save`, `systemctl is-enabled nftables`, `getent hosts deb.debian.org`, `ls -l /etc/resolv.conf`, `ls /etc/netplan /etc/network/interfaces.d`.

## Automatic updates

### Takeaway

The machinery is the same as on Ubuntu, file for file. So all fixes of topic 3 apply. Three things differ: the origin list, who writes the reboot flag, and needrestart.

### Findings

**The same code** (verified, compared with `diff`)

- `/usr/lib/apt/apt.systemd.daily`, `apt-daily.service`, `apt-daily.timer`, `apt-daily-upgrade.service` and `apt-daily-upgrade.timer` are byte-identical in apt [2.6.1 and 3.0.3][apt] and in the unpacked root file systems of Ubuntu 24.04 and 26.04.
- The timers: `apt-daily` at 6:00 and 18:00 with a random delay of up to 12 hours, `apt-daily-upgrade` at 6:00 with up to 60 minutes. Both catch up after a downtime (`Persistent=true`).
- The program `unattended-upgrade`: Ubuntu's list of changes to 2.9.1+nmu3 (the version of 12) names only a Livepatch check in the kernel hook and two test files. The program of that version is byte-identical to the one on Ubuntu 24.04. So topic 3's tests on 24.04 were tests of Debian 12's program. For 2.12 (the version of 13) the list is the same; later Ubuntu versions add a "postpone" feature for desktops. (verified: `debian/changelog` of 2.9.1+nmu3ubuntu1 and 2.12ubuntu1 to 2.12ubuntu3)

**The three silent failures of topic 3**

| Failure | On Debian | Fix |
|---|---|---|
| Interrupted dpkg run: the daily script runs `apt-get check`, fails and ends with 0 | the same script (verified) | topic 3's drop-in with `dpkg --configure -a` |
| Dead mirror or network counts as success | the default of `APT::Update::Error-Mode` is `persistent` in both versions (verified: `update.cc`, line 54) | `APT::Update::Error-Mode "any";` |
| A busy apt costs the day | the default of `DPkg::Lock::Timeout` is 0 in both (verified: `debsystem.cc`, line 130) | `DPkg::Lock::Timeout "600";` |

- `Acquire::Retries` is 3 by default in both (verified: `acquire-item.cc`). The apt hole CVE-2026-109518 needs retries, so the first run uses `-o Acquire::Retries=0`. The advisory itself gives this advice ([DSA-6607-1][dsa6607]). Fixed: 3.0.4 on 13, 2.6.2 on 12. 2.6.2 is only in the security archive.
- One more silent failure is Debian's own entry in "known severe bugs": "apt update silently leaves old index data" (bug 1078608, [rn13], 5.4). An interrupted update leaves an old package list next to a new signature file. The next runs see nothing to do. Fixed in [apt 3.3.0][aptcl] of May 2026. The changelog of Ubuntu's 3.2.1 does not name the fix, so all four releases are probably affected (inference). Cure (own knowledge): `rm -rf /var/lib/apt/lists/*`, then `apt-get update`.

**Origins** (verified: `50unattended-upgrades` in Debian's package, both versions)

```
Unattended-Upgrade::Origins-Pattern {
        "origin=Debian,codename=${distro_codename},label=Debian";
        "origin=Debian,codename=${distro_codename},label=Debian-Security";
        "origin=Debian,codename=${distro_codename}-security,label=Debian-Security";
};
```

- So the main archive with its point releases and all security updates come by default. The line for `-updates` is there as a comment.
- On Debian the suite `-updates` is small: urgent fixes that are no security fixes, such as time zones and virus scanner data (own knowledge). Kernel fixes come through the security archive. So adding it matters less than on Ubuntu. It does no harm.
- The combined block for all four releases (from "The short list of Debian exceptions", not run):

```
// /etc/apt/apt.conf.d/52unattended-upgrades-local
Unattended-Upgrade::Allowed-Origins { "${distro_id}:${distro_codename}-updates"; };
Unattended-Upgrade::Origins-Pattern { "origin=Debian,codename=${distro_codename}-updates"; };
```

- Phased updates: Debian's archive does not use them (own knowledge). unattended-upgrades has no code for phasing in either version (verified).

**Switched on or not.** The package's question "Automatically download and install stable updates?" has the default `true`, and its script then writes `/etc/apt/apt.conf.d/20auto-upgrades` with both lines (verified: templates and postinst). In the official images the package is there, so the file should be there too (live test).

**Reboot flag `/run/reboot-required`**

| Who writes it | On Debian | On Ubuntu |
|---|---|---|
| Kernel hook of unattended-upgrades, `/etc/kernel/postinst.d/unattended-upgrades` | yes, on 12 and 13 (verified) | yes |
| `dbus`, at every upgrade | yes (verified: changelog of 1.12.16-2, postinst) | yes |
| `libc6` and `libpam0g`, through a script of `update-notifier-common` | **no**, Debian has no such package (verified: source index) | yes, on the standard images |

- So a new glibc on Debian does not ask for a reboot. (OpenSSL and OpenSSH do not ask on Ubuntu either, topic 3 notes.) Running programs keep the old library until they restart. What that means: the kernel comes about every two weeks and brings the reboot along. For a box with one service this is enough. needrestart in mode `a` closes the rest.
- `Automatic-Reboot`, `-WithUsers` and `-Time` are read by the same function with the same defaults (verified).
- Without unattended-upgrades nothing writes the flag for a kernel. Compare `uname -v` with the newest installed package instead.

**needrestart** (verified: the script and Debian's files, versions 3.6 and 3.11)

- Not in the images. After installation its mode is `i` (ask). Without a terminal, or with `DEBIAN_FRONTEND=noninteractive`, "ask" turns into "list".
- With a terminal and without `noninteractive` it asks and waits. So a tool always sets `DEBIAN_FRONTEND=noninteractive`.
- That it restarts services by itself on Ubuntu is Ubuntu's patch.

**apt-listchanges** is in the images. It shows news before an installation. Without a terminal, or with `-y`, it prints text and does not wait (verified: version 4.8, source).

**Read-only checks**

```sh
apt-config dump | grep -E '^APT::Periodic|^Unattended-Upgrade::(Origins|Allowed|Automatic)'
systemctl is-enabled apt-daily.timer apt-daily-upgrade.timer
unattended-upgrade --dry-run --debug 2>&1 | grep -i 'allowed origins'   # as root; writes to its own log
```

### Gaps

- `gpgv` and `sqv`: apt 3.0 on Debian 13 checks signatures with `sqv` (own knowledge). No effect on a tool is known.

## Support life cycle and release upgrade

### Takeaway

13 is good for a box that nobody touches: three years of full support, two more of LTS, from the same address. After the last date nothing breaks and nothing warns.

### Findings

| | Debian 12 | Debian 13 |
|---|---|---|
| Released | 2023-06-10 | 2025-08-09 |
| Newest point release | 12.15, 2026-07-11, the last one | 13.8, 2026-11-21 |
| Full support ends | ended in July 2026 | 2028-08-09 |
| LTS ends | 2028-06-30 | 2030-06-30 |
| LTS architectures | i386, amd64, armhf, arm64, ppc64el | not found |

(verified: [release page of 12][rel12], [release page of 13][rel13], [news of 2026-11-21][news138], [handover to LTS, 2026-07-12][lts12])

**What changes on the day of the handover to LTS.** Nothing on the server. The updates come through the same suite `bookworm-security`: the security index of 2026-12-22 holds LTS versions there (verified: [vuln]). unattended-upgrades already allows it. Advisories are named DLA instead of DSA and go to another mailing list. No account, no token, no new line in the apt sources. That is the big difference from Ubuntu Pro.

**What LTS does not cover.** Some packages are excluded. `check-support-status` from the package `debian-security-support` lists them (verified: news of 2026-07-12). Point releases end. Backports end.

**What happens at the very end**

- The LTS of Debian 11 ended on 2026-08-31 ([news][lts11]). In December 2026 the [archive page][archive] lists Debian 10 and older, not 11. So the files stay at their old address for months.
- Later they move to `archive.debian.org` (own knowledge). Then `apt-get update` fails with 404. With `Error-Mode "any"` that is at least visible, but only for someone who looks.
- So on the last day an unattended server keeps running, gets no more fixes, and says nothing. Same as Ubuntu.
- The date is in `/usr/share/distro-info/debian.csv`, column 7 (`eol-lts`). `unattended-upgrades` depends on `python3-distro-info`, so the file is always there (verified: package dependencies).

```sh
awk -F, -v c="$(. /etc/os-release; echo "$VERSION_CODENAME")" '$3==c {print "security until", $6, "- LTS until", $7}' /usr/share/distro-info/debian.csv
```

**Release upgrade 12 to 13 without `do-release-upgrade`** (verified: [upgrade chapter][upg13], short form)

1. Take a snapshot. Work inside `screen` or `tmux`, with the provider's console open.
2. Install all updates of 12, above all OpenSSH `1:9.2p1-2+deb12u7` or newer. With an older one an interrupted upgrade can lock you out ([rn13], 5.1.1).
3. `dpkg --audit` and `apt-mark showhold` must be empty. Remove foreign sources and backports.
4. Change `bookworm` to `trixie` in the apt sources, `apt update`.
5. `apt upgrade --without-new-pkgs`, then `apt full-upgrade`, then reboot.
6. `apt autoremove`, `apt purge '?config-files'`, `apt modernize-sources`.

Things that change under your feet: `/etc/sysctl.conf` is not read any more, `/tmp` moves into memory, fail2ban's defaults, OpenSSH penalties. Skipping a release is not supported (5.1.25).

### Inferences

- For a throwaway VPN box: rebuild on 13 instead. It takes less time than the upgrade, and the result is known. A tool should not offer the upgrade.
- LTS of 12 is good enough for a server that already runs. The two big holes since July (kernel, apt) were fixed there after two days and on the same day (section "Security response speed").

### Gaps

- How long an old release stays on the normal mirrors is not written down anywhere that could be read.

## SSH and accounts

### Takeaway

SSH is simpler on Debian: one service holds the port. But a mistake costs more, because sshd reads its file at every start of the service, also at boot. Debian also has no emergency shell when root is locked.

### Findings

**The service**

- `ssh.service` is enabled. `ssh.socket` is shipped, not enabled. Debian's build rule says `dh_installsystemd -popenssh-server --no-enable ssh.socket`. Its README tells how to switch it on by hand. The generator that turns `Port` into a socket setting, and the socket by default, are Ubuntu's. (verified: [difference files][patches], openssh 1:10.6p2-1 against ubuntu2; changelogs of 1:9.3p1-1ubuntu3 and 1:10.0p1-5ubuntu5)
- The unit: `ExecStartPre=/usr/sbin/sshd -t`, `ExecReload` tests first and then sends HUP, `KillMode=process`, `Restart=on-failure`, `RestartPreventExitStatus=255`, `RuntimeDirectory=sshd` (verified: package source).
- Port change: write the drop-in, `mkdir -p /run/sshd && sshd -t && systemctl reload ssh`. sshd opens the new port itself (topic 1 notes, from the source).
- Do not write `ListenAddress` with a fixed address. If the address is not there yet at boot, sshd ends with 255, and the unit does not try again (topic 20 notes).
- The unit name `ssh` works on all four releases. `sshd` is only an alias, made when the unit is enabled (verified: `Alias=sshd.service`).

**`/etc/ssh/sshd_config`, active lines** (verified: the package's patch `debian-config.patch`)

```
Include /etc/ssh/sshd_config.d/*.conf
KbdInteractiveAuthentication no
UsePAM yes
X11Forwarding yes
PrintMotd no
AcceptEnv LANG LC_*
Subsystem sftp /usr/lib/openssh/sftp-server
```

- 13 adds `COLORTERM NO_COLOR` to `AcceptEnv`. The `Include` is the first line, so a drop-in beats everything below it. This is the same as on Ubuntu.
- The package looks after this file with `ucf`. A tool that edits it causes a question at the next upgrade. A drop-in does not.
- **What the image adds** is not known for today. The build of 2018 changed the file itself: `PasswordAuthentication no`, `PermitRootLogin without-password`, `ClientAliveInterval 120` (verified: [debian-cloud-images 0.0.1][dci], `config_space/scripts/DEBIAN/11-misc`). All three stand below the `Include`, so a drop-in still wins. Check with `sshd -T`.
- cloud-init writes `/etc/ssh/sshd_config.d/50-cloud-init.conf` only if the provider's data contain `ssh_pwauth` (verified: both versions). A `00-` file wins over it.

**Host keys.** The package makes RSA, ECDSA and Ed25519 keys. cloud-init 22.4.2 on 12 also makes a DSA key (verified). 13 has `sshd-keygen.service` for the first boot.

**`DebianBanner`** works on both. Leave it alone: hiding the package version marks the server and gains nothing (topic 24 notes).

**Emergency shell when root is locked**

- `sulogin` is the program behind the emergency and the rescue mode. With a locked root password it prints "Cannot open access to console, the root account is locked" and gives no shell (verified: `sulogin.c` of [2.38.1][ul] and 2.41). The patch that opens it lies in `debian/patches/ubuntu/` and is Ubuntu's own (verified: `sulogin-lockedpwd.patch` in both package generations).
- The installer sets nothing against it (verified: `user-setup` 1.95 and 1.107). In the official images root is locked from the start (third party). So this is the state before a tool does anything.
- systemd passes `--force` to `sulogin` when `SYSTEMD_SULOGIN_FORCE=1` is in the unit's environment (verified: `sulogin-shell.c` and [ENVIRONMENT.md][sdenv], 252 and 257). Hence the two drop-ins.
- A 13 server without the drop-ins can still be saved: 257 also reads this word from the kernel command line (verified: `sulogin-shell.c`). In the provider's console edit the GRUB entry and add `SYSTEMD_SULOGIN_FORCE=1`. 252 does not know this. There `init=/bin/bash` is the way (own knowledge).
- Price: whoever holds the provider's console gets a root shell there without a password. He owns the machine anyway.
- If the root file system itself is not found, the shell of the initramfs opens. A locked root does not matter there (own knowledge).

**Accounts**

| | Debian 12 | Debian 13 | Ubuntu 24.04 |
|---|---|---|---|
| Home made by `adduser` | 0700 | 0700 | 0750 |
| Home made by `useradd -m` (cloud-init uses it) | **0755** | 0700 | 0750 |
| Extra group | `users` | `users` | `users` |
| `adduser --gecos` and `--comment` | both work | both work | both work |
| Password hash | SHA512 in `login.defs`, yescrypt through PAM | yescrypt | as on 12 |
| `PASS_MAX_DAYS`, `PASS_MIN_DAYS` | 99999, 0 | 99999, 0 | 99999, 0 |
| Group for sudo | `sudo` | `sudo` | `sudo` |
| `%admin` in `/etc/sudoers` | no | no | yes |
| `use_pty` | yes | yes | yes |
| `secure_path` | no `/snap/bin` | no `/snap/bin` | with `/snap/bin` |

(verified: `adduser.conf`, `login.defs`, `debian/etc/sudoers` in the package sources; `sudoers` on 12: from Debian's changelog, which names no change to these lines between 1.9.6 and 1.9.16p2; PAM line for 12: own knowledge)

- `/etc/sudoers.d` ignores names with a dot, as everywhere.
- In Debian's development version `secure_path` has lost `/usr/local/bin` ([difference files][patches], sudo 1.9.17p2-11). So write `/usr/local/bin/xray` with its full path in every script and rule.
- On ISO installs the root password decides: if you set one, `sudo` is not installed and the first user is not in the group (verified: `user-setup`).

**The search path over SSH: a trap for every tool that runs commands as a normal user**

- When you run `ssh <admin>@<host> '<command>'`, sshd sets `PATH` itself. Debian builds it as `/usr/local/bin:/usr/bin:/bin:/usr/games`, Ubuntu with `/usr/local/sbin`, `/usr/sbin` and `/sbin` in it. (verified: `DEFAULT_PATH` in `debian/rules` of both package generations). Ubuntu's `/etc/environment` adds the same folders once more. Debian has no `PATH` there (own knowledge).
- An interactive login on Debian has no `sbin` either: `/etc/profile` sets a path without it for everybody but root (verified: [difference files][patches], base-files).
- What fails without `sudo`: `sysctl`, `swapon`, `modinfo`, `tc`, `sshd`, `ufw`, `nft`, `iptables-save`, `logrotate`, `needrestart`, `visudo`, `ethtool`, `zramctl` (all live in `/usr/sbin`). The shell says "command not found", and `command -v ufw` says "not installed" although it is. A probe then takes the wrong branch.
- With `sudo` everything is found, because of `secure_path`. As root as well.
- The cure costs one line at the start of every script, harmless everywhere:

```sh
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin; export PATH
```

**Read-only checks**

```sh
systemctl is-enabled ssh.service ssh.socket      # enabled / disabled
sshd -T | grep -E '^(port|permitrootlogin|passwordauthentication|kbdinteractiveauthentication) '
passwd -S root                                   # L = locked
systemctl show -p Environment emergency.service rescue.service
stat -c '%a %U %n' /home/*
```

### Gaps

- Today's `sshd_config` in the official image, and what each provider writes into it.

## Firewall and listeners

### Takeaway

ufw on Debian is the same program as on Ubuntu. You must install it, and you must look for an existing firewall first. systemd-resolved is the one listener that Ubuntu closes and Debian does not.

### Findings

**ufw** (verified: both Debian packages unpacked and compared)

- The Python code of 0.36.2-9 (13) is identical to Ubuntu's 0.36.2-6 and 0.36.2-9build1. 0.36.2-1 (12) differs only in how regular expressions are quoted. `before.rules`, `ufw-init-functions`, `/etc/default/ufw` and `/etc/ufw/sysctl.conf` are the same.
- So topic 2's findings hold in the code. `ufw status` can say "active" while the kernel holds no rules. The check is `iptables -S ufw-user-input` or `ufw show raw`. The repair is `ufw reload`, or by hand:
  - 13: `/usr/lib/ufw/ufw-init force-reload`
  - 12: `/lib/ufw/ufw-init force-reload` (on 12 `/lib` is a link to `/usr/lib`, so the long path should work too: own knowledge)
- The package enables `ufw.service`. `ENABLED=no` in `/etc/ufw/ufw.conf` keeps it inactive until `ufw --force enable`.
- ufw depends on `iptables`, not on `nftables`. No rsyslog, so no `/var/log/ufw.log`: `journalctl -k -g UFW`.

**iptables and nftables** (verified: packaging)

- `iptables` uses the nft backend by default on both (priority 20 for nft, 10 for legacy).
- `nftables.service` is installed switched off, on 12 and 13. `/etc/nftables.conf` starts with `flush ruleset` and has three empty chains that accept everything. If somebody enables it next to ufw, it deletes ufw's rules at every start.
- On ISO installs `nftables` is present and `iptables` is not. In the official images it is the other way round.

**fail2ban**

| | 12 (1.0.2-2) | 13 (1.1.0-8) |
|---|---|---|
| `[sshd]` on after installation | yes | yes |
| Where it reads | `auto`: looks for `/var/log/auth.log` | `systemd` |
| Starts on a system without rsyslog | **no** | yes |
| Ban action | `iptables-multiport` | `nftables` |
| `python3-systemd` | only recommended | a dependency |

(verified: the packages' `jail.d/defaults-debian.conf` and `control`)

- **A silent trap on official images of 13.** The package recommends `nftables | iptables`. The image has `iptables`, so apt is satisfied and does not install `nft`. But the ban action is `nftables`. The service runs, finds attackers and bans nobody. (Inference from the package data. The silent failure itself: topic 2 notes, Debian's changelog.) So always install the three together: `apt-get install -y fail2ban nftables python3-systemd`.

With password login off, fail2ban is optional anyway (topic 2 notes). On 13 the penalties of OpenSSH do most of the job. On 12 there are none, so `ufw limit` is the light answer there.

**LLMNR: the contradiction with topic 2**

- Topic 2 read this line in Ubuntu's changelog of systemd 256: "Dropped changes, included in Debian: … Disable LLMNR by default". It sounds as if Debian had switched LLMNR off.
- The build file of the packages 257.4, 257.9, 259.5 and 263 shows what was meant: Debian took over the *text* of Ubuntu's rule, inside `ifeq ($(DEB_VENDOR),Ubuntu)`. The branch for Debian is empty: `CONFFLAGS_DISTRO =`. Upstream's default is `yes`. (verified: `debian/rules`, `meson_options.txt`)
- For 252 (Debian 12) the switch was never there: Ubuntu's changelog of 253.5-1ubuntu1 still lists it as a difference from Debian (verified).
- mDNS is off on 13 since 257.4-9, through `/usr/lib/systemd/resolved.conf.d/00-disable-mdns.conf` (verified). On 12 it is on in the program and off per interface under systemd-networkd (own knowledge).
- **What is not known:** whether the official image carries its own setting against it. Two hints that it might: the image project has an issue with the title "[ec2: disable LLMNR in systemd-resolved][issue80]" (only the title could be read), and the third-party rebuild ships a file with `LLMNR=no` ([parity]).
- What it means: LLMNR answers name questions from the same network segment. From the internet it is mostly unreachable, and ufw blocks it. It is one open port more that nobody needs. Verdict: write the drop-in, it takes no thought.

```ini
# /etc/systemd/resolved.conf.d/90-local.conf
[Resolve]
LLMNR=no
MulticastDNS=no
```

Then `systemctl restart systemd-resolved`. Check: `ss -Hlun 'sport = :5355'` and `ss -Hltn 'sport = :5355'` print nothing. `resolvectl status` shows `-LLMNR -mDNS`. Undo: delete the file and restart.

**Other listeners to expect** (own knowledge): systemd-resolved on `127.0.0.53` and `127.0.0.54`, DHCP client on UDP 68 (546 for IPv6), chrony on `127.0.0.1:323` in Azure images. ISO installs with the "standard" set: none more. Old provider templates: `exim4` on `127.0.0.1:25`, `rpcbind` on 111.

### Gaps

- The packet path of ufw with the cloud kernel was never tried. ufw needs `nf_tables`, `nft_compat`, `xt_recent`, `xt_conntrack`, `xt_LOG`, `xt_limit` and `xt_hl`.

## System: kernel, /tmp, sysctl, logs, time, DNS

### Takeaway

The Debian kernel has everything a proxy box needs, and Debian sets fewer safety values than Ubuntu. So a tool writes the values itself and does not rely on the distribution. The open question is the reduced "cloud" kernel.

### Findings

**Kernel options** (verified: configuration files of the normal kernels 6.1.176 and 6.12.117, x86-64 and ARM, in a [public archive][kconf]). The `cloud-amd64` kernel was not readable.

| Option | Debian 12 | Debian 13 | Ubuntu 24.04 / 26.04 |
|---|---|---|---|
| BBR (`TCP_CONG_BBR`) | module | module | module / module |
| Default congestion control | cubic | cubic | cubic / cubic |
| `fq` (`NET_SCH_FQ`) | module | module | module / module |
| Default qdisc | `fq_codel`, built in | `fq_codel`, built in | not set in the kernel, a sysctl file sets `fq_codel` |
| MPTCP | built in | built in | built in |
| Unprivileged user namespaces | allowed | allowed | allowed, but AppArmor restricts them |
| Default security module | AppArmor | AppArmor | AppArmor |
| nf_tables, nft_compat, xt_recent, WireGuard, TLS, zram | module | module | module |
| `tun`, `virtio_net` | module | module | built in |
| zswap | there, off | there, off | there, off |
| `i6300esb`, `softdog` (watchdog) | module | module | module |
| `dmesg_restrict`, SYN cookies, no eBPF for normal users | on | on | on |

- There is one kernel line per release, no HWE line. Newer kernels exist in backports. Do not use them: they get fixes later.
- MPTCP is on by default (`net.mptcp.enabled = 1`) because it is built in (verified for the option, own knowledge for the default). Topic 11's line `net.mptcp.enabled = 0` applies.
- The rare protocols of item 7.5 (DCCP, SCTP, RDS, TIPC and others) are modules on both (verified). Ubuntu's `blacklist-rare-network.conf` does not exist on Debian (verified: [difference files][patches], kmod). Debian's kernel has patches of its own that stop some of them from loading by themselves (own knowledge). So the block list of item 7.5 is right on Debian, and not redundant.

**Boot image**

- Debian 12 and 13 build it with initramfs-tools, not dracut. Every kernel update packs it with `zstd -9 -T0` (verified: changelog of 0.141 "compression level 9 is better", 0.142 "Add support for specifying compression level"; the script of 0.151 still has 9). Ubuntu patches this to level 1.
- Memory for that step, measured here with the `zstd` program of Ubuntu 24.04 on two test files:

| Level | 1 core | 2 cores | 4 cores |
|---|---|---|---|
| 1 (Ubuntu 24.04), 120 MB of data | 15 MB | 18 MB | 27 MB |
| **9 (Debian 12), 120 MB of data** | **85 MB** | **121 MB** | **185 MB** |
| **9 (Debian 13), 30 MB of data** | **49 MB** | **63 MB** | **63 MB** |
| 15 (Ubuntu 26.04), 120 MB of data | 139 MB | 230 MB | 406 MB |

- 13 has less to pack: its kernel modules are compressed already (verified: `CONFIG_MODULE_COMPRESS_XZ=y`, not set on 12), and initramfs-tools stores them as they are since 0.146 (verified: changelog). The sizes of the test files are guesses.
- If the memory runs out, initramfs-tools fails loudly (topic 18 saw this on 24.04). The kernel package stays half configured, and the following automatic updates stop (topic 3 notes). A swap file prevents it. Where there is no room for swap, write one line before the first full upgrade:

```sh
printf 'COMPRESSLEVEL=1\n' > /etc/initramfs-tools/conf.d/90-local.conf
```

- Check that the newest boot image is complete: `lsinitramfs /boot/initrd.img-<version> >/dev/null && echo ok`. Topic 18's check with `zstd -tq` does not fit 13, because the file starts with an unpacked part (inference from the changelog). Undo: delete the file.

**sysctl defaults**

| Key | Debian 12 | Debian 13 | Ubuntu |
|---|---|---|---|
| Who sets them | the kernel; `procps` adds `99-protect-links.conf` | package `linux-sysctl-defaults`: `/usr/lib/sysctl.d/50-default.conf` | many files, `10-*.conf` or `55-*.conf` |
| `/etc/sysctl.conf` | read at boot, through a link | **not read** | 24.04 read, 26.04 not |
| `net.ipv4.conf.default.rp_filter` and each interface | 0 | 2 | 2 |
| `net.ipv4.conf.*.accept_source_route` | kernel default | 0 | 0 |
| `net.core.default_qdisc` | `fq_codel` (kernel) | `fq_codel` | `fq_codel` |
| `kernel.yama.ptrace_scope` | **0** | **0** very likely | 1 |
| `kernel.kptr_restrict` | **0** | **0** | 1 |
| `kernel.sysrq` | 438 (`0x01b6`) | 438 | 176 |
| `fs.protected_hardlinks`, `_symlinks`, `_regular`, `_fifos` | 1, 1, 2, 1 | 1, 1, 2, 1 | the same |

(verified: `debian/rules` of systemd 252, `99-protect-links.conf` of procps 2:4.0.2, `50-default.conf` of linux-base, [difference files][patches] for procps; `ptrace_scope`: [merge request 1507][mr1507] and [Fedora's change page][fedora], which says that Debian switches this limit off)

- `linux-sysctl-defaults` has the priority "important". A minimal image built by a provider can lack it. Then 13 behaves like 12. So a tool writes `rp_filter`, `accept_source_route`, `ptrace_scope` and `kptr_restrict` itself.

**`/tmp`**

- 13: a tmpfs of at most half the memory. Files older than 10 days are deleted, in `/var/tmp` after 30 days ([rn13], 5.1.6 and 5.2.1). On 512 MB of memory `/tmp` has 256 MB. A big download does not belong there.
- 12: on disk, emptied at every boot, no age limit (verified: packaging of 252).
- Systems upgraded from 12 to 13 get `/etc/tmpfiles.d/tmp.conf` with the old cleaning rules.

**Logs**

- The journal is on disk by default on both: the package creates `/var/log/journal` on a new installation (verified: `systemd.postinst` of 252 and 257).
- rsyslog is not installed by default since 12 ([rn12], 5.1.7). So no `auth.log`, `syslog`, `kern.log`, `ufw.log`. Read `journalctl -u ssh`, `journalctl -k`.
- `last`, `lastb` and `lastlog` left 13. The replacements `wtmpdb` and `lastlog2` are packages of their own ([rn13], 5.1.9) and not in the image list.
- `logrotate` is not in the official 13 image. Files that grow without it: `/var/log/dpkg.log`, `alternatives.log`, `apt/*.log`, `unattended-upgrades/*.log`, `cloud-init*.log`. That is a few MB a year (own estimate). Install `logrotate` anyway: Xray's own logs need it too, if you write any.
- `cron` is not in the image either. Timers do everything. On ISO installs it is there.

**Time:** `systemd-timesyncd` with `0` to `3.debian.pool.ntp.org`, no NTS (verified: `debian/rules`). The official images use UTC (own knowledge). On Azure images chrony runs.

**DNS**

| | Official image | ISO install | ifupdown template |
|---|---|---|---|
| Resolver | systemd-resolved | none | none, or `resolvconf` |
| `/etc/resolv.conf` | link to the local stub, `127.0.0.53` | a file with the provider's servers | written by cloud-init or by hand |
| Matters for | LLMNR; Xray's sandbox works as on Ubuntu | `IPAddressDeny=` can block the DNS server if its address is private | DNS can be missing altogether |

(verified: the systemd-resolved package links the file at its first installation; the rest own knowledge)

**Swap:** none in the official images (own knowledge). The installer usually makes a swap partition.

**Locale and time zone:** `C.UTF-8` or `en_US.UTF-8`, UTC (own knowledge). 13: `/etc/default/locale` is a link to `/etc/locale.conf`, and `/etc/timezone` is not written any more (verified: packaging of 257). Set `LC_ALL=C.UTF-8` in scripts as on Ubuntu.

**Core dumps:** 13 sets a soft limit of 0 for services and logins (`10-coredump-debian.conf`, verified). `systemd-coredump` is not installed. There is no apport.

### Gaps

- The configuration of the `cloud-amd64` kernel. A person can read it at `sources.debian.org`, package `linux`, `debian/config/amd64/config.cloud-amd64`. It switches drivers off, so watch `i6300esb`, `zram`, `xt_*` and `sch_fq`.
- `net.core.default_qdisc = fq` at boot: with initramfs-tools the network card gets its queue after the sysctl files are read, as on 24.04, so `fq` should reach the interface (inference).

## Security response speed

### Takeaway

For the holes that matter to a VPN box, Debian was as fast as Ubuntu or faster in all five cases checked. With the two kernel holes Debian 12 was one day behind 13.

### Findings

| Hole | Public | Debian 13 | Debian 12 | Ubuntu |
|---|---|---|---|---|
| CVE-2024-6387, OpenSSH "regreSSHion" | 2024-07-01 | not released yet, its version had the fix | **same day**, DSA-5724-1, `1:9.2p1-2+deb12u3` | same day, USN-6859-1 |
| CVE-2025-32463, sudo `--chroot` | 2025-06-30 | released with the fix, `1.9.16p2-3` | **not affected**, 1.9.13 is older than the bug | same day, USN-7604-1 |
| CVE-2026-31431, kernel "Copy Fail" (local) | 2026-04-29 | **1 day**, DSA-6238-1, `6.12.85-1` | **2 days**, DSA-6243-1, `6.1.170-1` | module switched off after 1 day, fixed kernel for 24.04 after 20 days (topic 11 notes) |
| CVE-2026-98432, kernel TCP (remote) | 2026-10-15 | **1 day**, DSA-6568-1, `6.12.113-1` | **2 days**, DLA-4841-1, `6.1.190-1` | 22 days to `-updates`, 26 to 27 to `-security` (topic 3 notes) |
| CVE-2026-109518, apt | 2026-11-04 | **same day**, DSA-6607-1, `3.0.4` | **same day**, DLA-4880-1, `2.6.2` | same day, USN-8996-1 |

(verified: Debian's advisory data, [vuln], folders `tracker/DSA` and `tracker/DLA`; Ubuntu's CVE pages. "Days" count from the public date to the date of the advisory.)

- Kernel advisories in 2026 up to 22 December: 23 for 13, 16 for 12. Others for 13: OpenSSL 6, OpenSSH 1, sudo 1, glibc 1, util-linux 1, dbus 1, apt 1. cloud-init and systemd: none.
- The other side: Debian leaves "minor" holes open until the next point release, or for ever. Examples: CVE-2026-122155 in cloud-init is still open on 13, CVE-2026-96512 in sudo came with a point release on 13 and is postponed on 12. Topic 11 counts 19 open minor bugs in OpenSSH on 13. Point releases come every two months or so and need no action: unattended-upgrades installs them.

### Inferences

- With the default settings and `Automatic-Reboot`, a Debian 13 server was closed against the October hole on 17 or 18 October without a person.

### Gaps

- Whether an exploit was used in those days: see topic 11.

## Release notes of Debian 13 for a small server

### Takeaway

Fifteen points of the chapter "Issues to be aware of" touch a small server. Only four of them change what a setup tool does (bold).

### Findings

(verified: [rn13], read on 2026-12-22)

| Point | What it says | What a setup tool does |
|---|---|---|
| 5.1.1 | A remote upgrade that is interrupted can lock you out, unless OpenSSH on 12 is `deb12u7` or newer | only for upgrades |
| 5.1.5 | `/boot` needs 768 MB, 300 MB free | only with a separate `/boot`; the images have none |
| 5.1.6 | `/tmp` is in memory | **nothing important in `/tmp`** |
| 5.1.7 | sshd no longer reads `~/.pam_environment` | nothing |
| 5.1.8 | DSA keys are gone | use Ed25519, as planned |
| 5.1.9 | `last`, `lastb`, `lastlog` replaced | **use the journal** |
| 5.1.15 | `/etc/sysctl.conf` is not read | **own file in `/etc/sysctl.d/`** |
| 5.1.16 | `ping` needs `net.ipv4.ping_group_range`, set by `linux-sysctl-defaults` | nothing |
| 5.1.17 | Names of network cards can change at an upgrade | never write a card's name into a config file |
| 5.1.25 | No upgrade that skips a release | only for upgrades |
| 5.1.29 | Old time zone names moved to `tzdata-legacy` | use `Etc/UTC` |
| 5.1.30 | ARM cloud images upgraded from 12 need `grub-cloud-arm64` | only for upgrades |
| 5.2.1 | Automatic cleaning of `/tmp` and `/var/tmp` | **no backups in `/var/tmp`** |
| 5.2.3.2 | Programs in Go and Rust get fixes late, with point releases | do not take Xray or CrowdSec from Debian's archive |
| 5.4 | Known bug: `apt update` can keep old data | see "Automatic updates" |

Debian 12's release notes ([rn12]) add: timesyncd is the default (5.1.2), no rsyslog (5.1.7), Python's `pip` refuses to install into the system (5.2.2), systemd-resolved is a package of its own (5.2.3), `adduser` changed its options (5.2.6).

## Needs a live test on Debian

### Takeaway

26 points, ordered by the damage of a wrong assumption: lockout first, then a server that is open or no longer updated, then comfort. Use a throwaway server with the official image of 13, then one of 12, then one image of your provider. Keep the provider's console open for tests 1 to 8.

### The list

| # | What | How | Expected | If not |
|---|---|---|---|---|
| 1 | New SSH port with `reload` (12, 13) | drop-in with `Port 22` and `Port <ssh-port>`, then `mkdir -p /run/sshd && sshd -t && systemctl reload ssh`, `ss -Hltnp` | sshd listens on both ports, your session lives, the same after a reboot | use `restart ssh` |
| 2 | What the image wrote into `sshd_config` | `grep -nvE '^[[:space:]]*(#\|$)' /etc/ssh/sshd_config`, `ls /etc/ssh/sshd_config.d`, `sshd -T` before and after the drop-in | `Include` is the first active line, the drop-in wins | the tool must stop with a message |
| 3 | The whole `00-hardening.conf` (topic 1) | write it, `sshd -t; echo $?` | no output, 0, on both releases | leave the named keyword out |
| 4 | Admin account before `debian` goes | new login: `ssh <admin>@<host> sudo -n true; echo $?` | 0, also after `/etc/sudoers.d/90-cloud-init-users` was removed | keep `debian` |
| 5 | Rollback timer on 12 | topic 20's script version, then `systemctl daemon-reload`, wait | the script runs at its time | no automatic changes to SSH on 12 |
| 6 | ufw with the cloud kernel | topic 2's rules, `ufw --force enable`, `iptables -S ufw-user-input`, reboot, the same again | rules in the kernel, SSH works, `limit` works | install `linux-image-amd64`, reboot, repeat |
| 7 | A firewall of the provider (Vultr) | `systemctl is-enabled nftables`, `cat /etc/nftables.conf`, `nft list ruleset` | on and with its own rules | nothing to do |
| 8 | Emergency shell with a locked root | console: `systemctl rescue`, once without and once with the two drop-ins | refused, then a root shell | do not lock root on Debian |
| 9 | Name lookup on templates with ifupdown | `getent hosts deb.debian.org`, `ls -l /etc/resolv.conf` | an address | stop before the first apt run |
| 10 | Reboot flag and automatic reboot | `apt-get install --reinstall linux-image-$(uname -r)`, `cat /run/reboot-required.pkgs`; then a night with a pending kernel | flag there, server restarts at the time that was set | tool compares kernels itself |
| 11 | Automatic updates in the image | `cat /etc/apt/apt.conf.d/20auto-upgrades`, `systemctl is-enabled apt-daily-upgrade.timer`, next day the log | both values `"1"`, `enabled`, a run in the log | write the file |
| 12 | One update file for all releases | `unattended-upgrade --dry-run --debug 2>&1 \| grep -i 'allowed origins'` | the list has `<codename>-updates` | separate file per family |
| 13 | Repair after an interrupted dpkg run | topic 3's lab steps, without and with its drop-in | without: silence and no updates; with: repaired | – |
| 14 | LLMNR | `ss -Hlunp 'sport = :5355'`, `grep LLMNR /etc/systemd/resolved.conf`, then the drop-in, then again | open before (unless the image has its own file), closed after | – |
| 15 | Xray's sandbox (topic 8) on 12 and 13 | the drop-in, `systemd-analyze verify`, real traffic, `grep nameserver /etc/resolv.conf` | works; on 12 the bind rules do nothing | allow the DNS server's address |
| 16 | Modules in the cloud kernel | block below, line with `modinfo` | a path for each | install `linux-image-amd64` |
| 17 | `fq` after a reboot | `tc qdisc show dev <interface>` | `fq`, or `mq` with `fq` below it | topic 23's cure for 26.04 |
| 18 | Reboot refused while apt works (13) | start a large `apt-get install`, in a second session `systemctl reboot`, then `systemctl reboot -i` | "Access denied due to active block inhibitor"; for `-i` unknown | – |
| 19 | cloud-init's exit codes | right after creation: `cloud-init status --wait; echo $?` | 12: 0 or 1. 13: 0, 1 or 2 | – |
| 20 | fail2ban | install, `systemctl is-active fail2ban`, `fail2ban-client status sshd` | 13: runs, but a ban works only with `nftables` installed (`fail2ban-client set sshd banip 192.0.2.1`, then `nft list ruleset`). 12: starts only with the two changes | – |
| 21 | needrestart with `a` | the file, then `apt-get install --reinstall` of the OpenSSL library with `DEBIAN_FRONTEND=noninteractive` | services restart, SSH stays | – |
| 22 | `ptrace_scope` on 13 | `sysctl kernel.yama.ptrace_scope` | 0 | – |
| 23 | Logs | `ls /var/log/auth.log`, `dpkg -l rsyslog logrotate cron` | 13: none of them. 12: unknown | – |
| 24 | `/tmp` and swap | `findmnt /tmp`, `swapon --show` | 13: tmpfs. No swap | – |
| 25 | Search path over SSH | `ssh <admin>@<host> 'echo "$PATH"; command -v sysctl'` | no `sbin`, no result | – |
| 26 | Watchdog and zram in the cloud kernel | `modinfo -n i6300esb softdog zram` | unknown | leave both out |

### One block to paste on a fresh Debian server

It only reads. Run it as root **before** the first change. The output shows the server's addresses: do not publish it. Syntax checked with `sh -n`, never run on Debian.

```sh
. /etc/os-release; echo "$ID $VERSION_CODENAME"; cat /etc/debian_version; uname -v
for p in openssh-server sudo systemd apt unattended-upgrades needrestart ufw nftables iptables fail2ban cloud-init netplan.io ifupdown systemd-resolved systemd-timesyncd chrony rsyslog cron logrotate apparmor linux-sysctl-defaults initramfs-tools polkitd unzip curl; do
  dpkg-query -W -f='${Package} ${Version} ${db:Status-Status}\n' "$p" 2>/dev/null || echo "$p -"
done
systemctl is-enabled ssh.service ssh.socket nftables.service systemd-resolved.service apt-daily.timer apt-daily-upgrade.timer
grep -vE '^[[:space:]]*(#|$)' /etc/ssh/sshd_config; ls -l /etc/ssh/sshd_config.d /etc/sudoers.d
mkdir -p /run/sshd
sshd -T | grep -E '^(port|permitrootlogin|passwordauthentication|kbdinteractiveauthentication|usepam|clientaliveinterval|persourcepenalties|debianbanner) '
passwd -S root; systemctl show -p Environment emergency.service rescue.service
ss -H -tulpn
ls -l /etc/resolv.conf /etc/systemd/resolved.conf.d /usr/lib/systemd/resolved.conf.d; grep nameserver /etc/resolv.conf; grep LLMNR /etc/systemd/resolved.conf
command -v nft >/dev/null && nft list ruleset; iptables-save
apt-config dump | grep -E '^(APT::Periodic|Unattended-Upgrade::(Origins|Allowed|Automatic))'
cat /etc/apt/sources.list /etc/apt/sources.list.d/* /etc/apt/mirrors/* 2>/dev/null | grep -vE '^(#|$)'; ls /var/lib/apt/lists | grep InRelease
sysctl kernel.yama.ptrace_scope kernel.kptr_restrict net.ipv4.conf.all.rp_filter net.ipv4.conf.default.rp_filter net.core.default_qdisc net.ipv4.tcp_congestion_control net.mptcp.enabled
for m in tcp_bbr sch_fq nf_tables nft_compat xt_recent xt_conntrack xt_LOG xt_limit xt_hl nf_conntrack i6300esb softdog zram; do echo "$m: $(modinfo -n "$m" 2>&1)"; done
tc qdisc show; findmnt /tmp; swapon --show; ls -d /var/log/journal /var/log/auth.log
timedatectl show -p NTPSynchronized -p Timezone; systemctl list-timers --all --no-pager
cloud-init --version; cloud-init status --long; echo "exit $?"
```

(`mkdir -p /run/sshd` is the only line that can create something: an empty folder in memory.)

## For other topics

- **Topic 2 (firewall):** LLMNR is built in as "on" in Debian 13. Three places need the correction: F16, row 4.13, the section on listeners. The official images have `iptables` and no `nft`, so a check with `nft list ruleset` alone reports nothing there. The same gap makes fail2ban ban nobody on the official 13 image until `nftables` is installed by name.
- **Topics 2, 3, 15, 20–24 (all checks):** over SSH a normal user on Debian has no `sbin` in `PATH`. Every read-only check with `sysctl`, `swapon`, `tc`, `modinfo`, `ufw`, `nft` or `sshd` needs `sudo` or a full `PATH`.
- **Topic 3 (updates):** its open questions are answered: unattended-upgrades is in the official images; `dbus` sets the flag; the fix dates of the October hole are 2026-10-16 (13) and 2026-10-17 (12). New: Debian bug 1078608 (old package lists that look current). The check on the *date* of the security list may miss it, because the signature file is new and only the package list is old (inference).
- **Topic 5 (cloud-init):** version 22.4.2 on 12 has no exit code 2 and no `extended_status`.
- **Topic 1 (SSH):** `ssh.socket` is off and the installer does not set the sulogin variable: both confirmed. `systemd` 257 also reads `SYSTEMD_SULOGIN_FORCE` from the kernel command line.
- **Topics 8 and 24 (Xray):** read `/etc/resolv.conf` before `IPAddressDeny=` is written.
- **Topic 11 (threats):** Debian fixed "Copy Fail" (CVE-2026-31431) with DSA-6238-1 on 2026-04-30 and DSA-6243-1 on 2026-05-01. Ubuntu's file `disable-algif_aead.conf` does not exist on Debian (inference: it is an addition of Ubuntu's `kmod`).
- **Topic 15 (Python):** its table about Debian is right. Python in the images: 3.13.5 and 3.11.2.
- **Topic 18 (long-term failures):** Debian builds the boot image with initramfs-tools and `zstd` level 9. The failure of 26.04 with dracut does not apply. Its check `zstd -tq` does not fit Debian 13. Without `logrotate` on the official 13 image a few logs grow.
- **Topic 20 (systemd):** Ubuntu switches on a polkit rule that lets root pass a shutdown block with `-i`. Debian does not.

## Gaps

**Not readable by automated tools, and not bypassed**

- Browser check: `wiki.debian.org`, `sources.debian.org`, `packages.debian.org`, `lists.debian.org`, `salsa.debian.org`.
- robots.txt: `bugs.debian.org`, `cloud.debian.org`.
- Refused by the sandbox's proxy: `launchpadlibrarian.net`, and `debian.org` hosts with `curl`. Allowing `deb.debian.org`, `snapshot.debian.org` and `cloud.debian.org` would answer most of the open points below.

**Open because of that**

- The manifest of today's images. The package lists used here are from January 2025 (13) and May 2022 (12). The comparison of November 2026 is a third party's.
- What the image build changes in `/etc/ssh/sshd_config`, and whether the image has its own file against LLMNR.
- The configuration of the `cloud-amd64` kernel.
- Debian's own `cloud.cfg` for version 22.4.2.
- How long package lists stay on the mirrors after the end of LTS.
- Many Debian packages of 12 and 13 were read through Ubuntu's version of the same or a close upload, minus the differences that Ubuntu's changelog lists. The largest steps: for 12 openssh 9.3p1-1ubuntu3 (12 has 9.2p1-2) and systemd 252.5-2ubuntu3 (252.39); for 13 openssh 10.0p1-5ubuntu5 (10.0p1-7), systemd 257.9-0ubuntu2 (257.13) and sudo 1.9.16p2-1ubuntu1 (1.9.16p2-3). A change that came with a point release can be missed.

## Sources

Method: Ubuntu publishes, for every package, a file with all differences from Debian. The lines that start with `-` are Debian's own. Together with Ubuntu's changelogs ("Remaining changes") this shows Debian's defaults without access to a Debian server.

[patches]: https://patches.ubuntu.com/
[parity]: https://github.com/copyninja/debian-cloud-mkosi
[img13]: https://piuparts.debian.org/stable2sid/pass/debian-cloud-images-packages_0.0.9.log
[img12]: https://piuparts.debian.org/bookworm/pass/debian-cloud-images-packages_0.0.6.log
[set13]: https://tests.reproducible-builds.org/debian/trixie/amd64/pkg_set_cloud-image.html
[set12]: https://tests.reproducible-builds.org/debian/bookworm/amd64/pkg_set_cloud-image.html
[imgpage]: https://ftp.gwdg.de/pub/debian/debian-cloud-image/cloud/HEADER.html
[dci]: https://archive.ubuntu.com/ubuntu/pool/universe/d/debian-cloud-images/
[issue80]: https://salsa.debian.org/cloud-team/debian-cloud-images/-/issues/80
[cloudlist]: https://www.mail-archive.com/debian-cloud@lists.debian.org/msg06508.html
[ci-ssh-12]: https://github.com/canonical/cloud-init/blob/22.4.2/cloudinit/config/cc_ssh.py
[ci-status-12]: https://github.com/canonical/cloud-init/blob/22.4.2/cloudinit/cmd/status.py
[ci-cfg-13]: https://github.com/canonical/cloud-init/blob/25.1.4/config/cloud.cfg.tmpl
[mr1507]: https://salsa.debian.org/kernel-team/linux/-/merge_requests/1507
[fedora]: https://fedoraproject.org/wiki/Changes/Restrict_ptrace_by_default
[kconf]: https://github.com/oracle/kconfigs
[vuln]: https://github.com/aquasecurity/vuln-list-debian
[dsa6607]: https://openwall.com/lists/oss-security/2026/11/04/12
[apt]: https://github.com/Debian/apt/tree/3.0.3
[aptcl]: https://changelogs.ubuntu.com/changelogs/pool/main/a/apt/apt_3.3.6/changelog
[ossh]: https://github.com/openssh/openssh-portable/tree/V_9_2_P1
[ul]: https://github.com/util-linux/util-linux/blob/v2.38.1/login-utils/sulogin.c
[sdenv]: https://github.com/systemd/systemd/blob/v257/docs/ENVIRONMENT.md
[rn13]: https://www.debian.org/releases/trixie/release-notes/issues.en.html
[upg13]: https://www.debian.org/releases/trixie/release-notes/upgrading.en.html
[rn12]: https://www.debian.org/releases/bookworm/amd64/release-notes/ch-information.en.html
[rel13]: https://www.debian.org/releases/trixie/
[rel12]: https://www.debian.org/releases/bookworm/
[news138]: https://www.debian.org/News/2026/20261121
[lts12]: https://www.debian.org/News/2026/20260712.en.html
[lts11]: https://www.debian.org/news/2026/20260831
[archive]: https://www.debian.org/distrib/archive
[vultr]: https://docs.vultr.com/firewall-quickstart-for-vultr-cloud-servers/
[hetzner]: https://docs.hetzner.com/cloud/servers/faq
[ovh]: https://docs.ovhcloud.com/en/guides/bare-metal-cloud/virtual-private-servers/starting-with-a-vps
[pve]: https://forum.proxmox.com/threads/proxmox-9-cloud-init-and-debian-13-trixie-fails-to-set-dns.170804/post-857611

- Kernel, OpenSSH, sudo and other versions: [Debian's index data of 2026-12-22][vuln]
- Official images: [packages for 13][img13], [packages for 12][img12], [package set 13][set13], [package set 12][set12], [variants][imgpage], [build configuration of 2018][dci], [third-party comparison][parity]
- Differences between Debian and Ubuntu: [patches.ubuntu.com][patches]
- Release notes: [13][rn13], [12][rn12], [upgrade][upg13]
- Life cycle: [13][rel13], [12][rel12], [LTS of 12][lts12], [end of LTS of 11][lts11], [archive][archive]
- Source code: [apt][apt], [OpenSSH][ossh], [util-linux][ul], [systemd][sdenv], [cloud-init][ci-cfg-13]
- Kernel options: [kconfigs][kconf]
- Providers: [Vultr][vultr], [Hetzner][hetzner], [OVHcloud][ovh], [Proxmox forum][pve]
