# LAB: live rehearsal of Part A on Ubuntu 26.04 (topic 23)

> Run of 2026-12-22, 10:41 to about 12:13 UTC (notes closed 12:23), on the official Ubuntu 26.04 cloud image in an emulated machine. Every finding is **lab-tested** on that image unless it says otherwise. The plan was not finished: see "Not done" at the end.

## Summary for the report

Round 1's commands for phases 1 to 7 ran on Ubuntu 26.04.1 (image build 20261212: kernel 7.0.0-48, OpenSSH 10.2p1, sudo-rs 0.2.13, apt 3.2.2, Rust coreutils 0.10.0) **without one change to a command**. No step locked the admin out. sudo-rs and the Rust coreutils caused no failure. What the report must add or correct:

1. **First contact.** No apt lock exists after boot. A root password alone gives no SSH access on the stock image (`PermitRootLogin prohibit-password`); the provider must change that. The console's host key fingerprints match `ssh-keyscan`.
2. **sudo-rs.** `visudo -cf` and `NOPASSWD` work. sudo-rs rejects `Defaults !authenticate`, `logfile`, `log_input`, `log_output`, `requiretty` and `syslog`. A bad drop-in does **not** break sudo: it is skipped, with an error on stderr at every call. Classic sudo is `/usr/bin/sudo.ws`.
3. **sshd.** First value wins, in file-name order: `00-hardening.conf` beat `50-cloud-init.conf` (`PasswordAuthentication yes`) and the image's `60-cloudimg-settings.conf`. `systemctl reload ssh` keeps open sessions. A port change needs `daemon-reload` and `restart ssh.socket`.
4. **PerSourcePenalties.** Four failed key logins within four seconds blocked the whole address for about 20 s, the correct key included; the client sees `Connection closed by <ip> port <port>`. Successful logins never count, and an open shared connection kept working. More than ten parallel logins hit `MaxStartups`. `invaliduser` is not a keyword in 10.2p1.
5. **Crypto.** The 10.2 defaults are not clean for ssh-audit (6 fail lines). Round 1's drop-in brings that to 0, but the tool's 26.04 policy still fails.
6. **Rollback timer.** Works through `ssh host "…"`. It can fire up to a minute late: add `--timer-property=AccuracySec=1s`, and `reset-failed` before arming.
7. **Firewall.** Enabling ufw over the live session is safe with the SSH rule in place. `systemctl is-active ufw` says `active` even when the firewall is off. `ufw limit` blocks the sixth connection in 30 s and retries keep the block alive; commands over one shared connection all passed (0.2 s each, against 7 to 13 s per fresh login). Sharing is silently off when `Host *` with `ControlPath none` comes first in the client config.
8. **fail2ban 1.1.0-9** bans on the `sshd-session` log lines with round 1's jail. Its ban rule has no connection-state condition: it cut a login that was already connected, and that client hung instead of failing. `fail2ban-client unban <ip>` from the console works.
9. **A new cloud-init instance ID** regenerated the host keys and unlocked root's password (the provider's `chpasswd`). Password login over SSH stayed off thanks to `00-hardening.conf`.
10. **Basics.** No kdump on the cloud image. `last` and `lastlog` do not exist. The MOTD scripts run on every fresh SSH connection, non-interactive ones too.
11. **Kernel.** BBR loads on 7.0. The interface keeps `pfifo_fast` even after a reboot, because the dracut initrd brings the link up before sysctl runs. For the same reason round 1's redirect settings (`conf.all`, `conf.default`) leave the real interface at 1; the glob form `net.ipv4.conf.*.accept_redirects = 0` fixes it. `sysctl --system` resets apport's `core_pattern`.
12. **Time (emulated).** Part A without the first upgrade: about 15 minutes.

## Corrections to round 1

Errors and wrong expectations:

- Round 1 (01-access-ssh.md, item 9; checklist 3.4) said: with `Defaults !authenticate` "sudo breaks completely", and "a syntax error in any sudoers file breaks sudo for everyone". | Correct: on 26.04 a drop-in with an unknown setting or a syntax error is skipped with an error on stderr at every call; other rules keep working (`sudo -n true` exit 0) under sudo-rs 0.2.13 and under classic `sudo.ws` 1.9.17p2. Only the rules inside the bad file are lost. `visudo -c` exits 1. | Source: lab-tested, section 2.2.
- Round 1 (01-access-ssh.md, item 25; checklist 3.19) said: the penalty defaults include `invaliduser` 5 s. | Correct: OpenSSH 10.2p1 on 26.04 has no such keyword. `sshd -T`: `crash:90 authfail:5 noauth:1 grace-exceeded:10 refuseconnection:10 max:600 min:15`. `sshd -t -o 'PerSourcePenalties invaliduser:5s'` fails with `unsupported PerSourcePenalties keyword`. Seven logins as a non-existent user earned 1 s each and no block. | Source: lab-tested, sections 2.6 and 4.4.
- Round 1 (01-access-ssh.md, item 25) said: a penalty shows as "Connection closed by remote host" or "kex_exchange_identification". | Correct (OpenSSH 9.6 client): `Connection closed by <ip> port <port>`, exit 255. | Source: lab-tested, section 2.6.
- Round 1 (01-access-ssh.md, item 18; checklist 3.13) said: the crypto drop-in is needed on OpenSSH 9.x only, the 10.x defaults are already good. | Correct: with the 10.2p1 defaults ssh-audit 3.9.0 reports 6 fail lines (NIST ECDH key exchange, ECDSA host key, `hmac-sha1` MACs) and 7 warnings; with round 1's drop-in 0 and 2. The built-in policy "Hardened Ubuntu Server 26.04 LTS (version 1)" fails in both states. | Source: lab-tested, section 2.8.
- Round 1 (02-firewall-bruteforce.md, F10) said: `ufw status verbose` shows `deny (routed)`. | Correct: `Default: deny (incoming), allow (outgoing), disabled (routed)`. | Source: lab-tested, section 4.2.
- Round 1 (05-network-xray-runtime.md, 5.03; checklist 6.1) said: the qdisc applies after a reboot. | Correct on 26.04: after a reboot the interface still has `pfifo_fast` although `net.core.default_qdisc = fq` and `sch_fq` is loaded. The initrd's networkd brings the link up 26 s before `systemd-sysctl` finishes. Only `tc qdisc replace dev <if> root fq` changed it, until the next boot. | Source: lab-tested, section 9.3.
- Round 1 (05-network-xray-runtime.md, 5.08; checklist 6.5) said: setting `net.ipv4.conf.all.*` and `net.ipv4.conf.default.*` (accept, secure and send redirects, and the IPv6 accept line) turns redirects off. | Correct: after `sysctl --system` and after a reboot the existing interface still has 1 for all four (`all / default / enp0s2 / lo` = `0 0 1 1`). Add the glob lines `net.ipv4.conf.*.accept_redirects = 0`, `...secure_redirects`, `...send_redirects` and `net.ipv6.conf.*.accept_redirects = 0`; then all are 0. | Source: lab-tested, section 9.4.
- Round 1 (04-system-basics.md, item 6; checklist 5.5) said: 26.04 turns kdump on (cloud images "not verified"). | Correct for the cloud image: no `crashkernel=`, `kexec_crash_size` is 0, `kdump-tools` is not installed, 1961 MB of 2048 MB visible. | Source: lab-tested, section 6.
- Round 1 (01-access-ssh.md, item 24) said: `last -n 20`. | Correct: `last`, `lastb`, `lastlog`, `lastlog2` and `wtmpdb` are not on the 26.04 image. | Source: lab-tested, section 6.
- Round 1 (04-system-basics.md, item 2) said: `findmnt --verify` must show no errors. | Correct: after the correct swap line it exits 0 and prints `0 parse errors, 0 errors, 2 warnings`. | Source: lab-tested, section 6.
- Round 1 (01-access-ssh.md, item 13; checklist 3.8) gave the rollback timer without limits. | Correct: it fired 31 s late (default `AccuracySec=1min`), and a rollback unit that failed blocks the next arm until `systemctl reset-failed`. | Source: lab-tested, section 3.
- Round 1 (04-system-basics.md, version facts) said: APT 3.1. | Correct: `apt 3.2.2` on the image. | Source: lab-tested, section 5.
- Round 1 (checklist 1.1; 01-access-ssh.md, item 3) assumes a root password gives a first SSH login. | Correct: on the stock image with `ssh_pwauth: true` and a root password, `ssh root@host` is refused (`Permission denied (publickey,password)`) until `PermitRootLogin yes` is set. | Source: lab-tested, section 1.

Round 1 claims marked "own knowledge", "assumed" or "not verified" that this run confirmed on 26.04:

- sshd takes the first value and reads drop-ins in name order; `00-` beats `50-cloud-init.conf` and `60-cloudimg-settings.conf` (which exists and says `PasswordAuthentication no`). Section 2.3.
- 26.04 uses `ssh.socket` with the `sshd-socket-generator`; a reload does not move the port; `sshd -t && systemctl daemon-reload && systemctl restart ssh.socket` does. Section 2.7.
- `DebianBanner no` is accepted by 10.2p1. All 20 settings of `00-hardening.conf` pass `sshd -t`. Section 2.3.
- sudoers file names with a dot or a trailing `~` are ignored (also by sudo-rs). `%admin ALL=(ALL) ALL` is in Ubuntu's `/etc/sudoers`. The last matching rule wins. Section 2.2.
- `sudo` without a terminal fails (sudo-rs wording: `sudo: A terminal is required to authenticate`). Section 2.2.
- A reload keeps open sessions. Section 2.4.
- `passwd -l root` puts `!` before the hash; the console then refuses root. A provider action can unlock it again (seen with a new instance ID). Sections 2.9 and 9.1.
- cloud-init's `set_passwords` runs again on a new instance ID. Section 9.1.
- `systemd-run --on-active` creates a transient timer and service; `systemctl stop <unit>.timer` disarms it. Section 3.
- `ufw limit` rules and the sixth-connection behaviour; `iptables` is the nft variant; ufw is installed and inactive. Section 4.
- A shared connection (`ControlMaster`) keeps both `ufw limit` and PerSourcePenalties away (checklist "Notes for Jerry's code"). Section 4.5.
- fail2ban 1.1.0-9 defaults on 26.04 and the `sshd(?:-session)?` filter; `fail2ban-client unban <ip>`. Section 4.4.
- rsyslog is installed on 26.04 and writes `/var/log/auth.log`. chrony with NTS and `sources.d/ubuntu-ntp-pools.sources`. `/tmp` is a tmpfs. zswap is off. Section 6.
- `modprobe tcp_bbr` works; the `99-zz-` file sorts after Ubuntu's files; most security sysctls are default already. Section 7.
- The default state of unattended-upgrades, both apt timers and needrestart. `apt-key` is gone. Section 5.

## Checklist rows

1.1 | First login when the provider gives a root password | must | once | human | nothing | lab-tested | Stock image refuses root password SSH until `PermitRootLogin yes`; the console login works.
1.2 | Compare the host key fingerprint from the console with `ssh-keyscan` | must | once | human | value (the pinned key) | lab-tested | cloud-init prints the three fingerprints between BEGIN/END lines; they matched.
1.4 | Read-only inventory | must | once | script | command | lab-tested | Round 1's script ran unchanged, 19 s emulated.
NEW | Wait for cloud-init, then check the apt lock | rec | once | script | command | lab-tested | `cloud-init status --wait` returned at once; no lock holder after boot on this image.
2.1 | First full upgrade, non-interactive | must | once | script | command | lab-tested (simulation only) | Options accepted by apt 3.2.2; 43 upgrades and a new kernel ten days after the image build. Real run not done.
2.3 | unattended-upgrades enabled | must | ongoing | built-in | nothing | lab-tested | On by default: `20auto-upgrades` has both lines.
2.8 | apt timer times | rec | once | built-in | file | lab-tested (defaults read) | Defaults are as round 1 says.
2.9 | needrestart | must | ongoing | built-in | nothing | lab-tested | Runs after each dpkg run; with `NEEDRESTART_MODE=a` no prompt.
3.2 | sudo present | must | once | script | nothing | lab-tested | sudo-rs 0.2.13 is `sudo`; classic is `sudo.ws`.
3.3 | Admin user with `useradd` and `chpasswd` on stdin | must | once | script | value (console password) | lab-tested | Verbatim commands pass.
3.4 | `/etc/sudoers.d/90-<name>` with `NOPASSWD: ALL`, `visudo -cf` first | must | once | script | file | lab-tested | Pass under sudo-rs. Only `NOPASSWD`; sudo-rs rejects six classic `Defaults`.
NEW | Read stderr of `sudo` for sudoers parse errors | rec | ongoing | script | command | lab-tested | A bad drop-in is skipped but reported on every call.
3.5 | `authorized_keys` 700/600 | must | once | script | file | lab-tested | Pass; uutils `install` behaves like GNU.
3.7 | Fresh-session test with `sudo -n true`, console login as admin | must | once | human | command | lab-tested | Both pass.
3.8 | Rollback timer | rec | ongoing | script | command | lab-tested | Add `--timer-property=AccuracySec=1s`; run `reset-failed` before arming; wait delay + 60 s.
3.9 | `00-hardening.conf` | must | once | built-in | file | lab-tested | All keywords accepted; 14 effective values change.
3.10 | Neutralise `50-cloud-init.conf` | must | once | script | file | lab-tested | `00-` wins even when `50-` says yes, also after cloud-init re-ran.
3.11 | `sshd -t`, `sshd -T`, `systemctl reload ssh` | must | ongoing | script | command | lab-tested | Sessions survive; main PID unchanged.
3.12 | Negative tests | must | once | script | command | lab-tested | Expect `Permission denied (publickey).` and exit 255.
3.13 | Crypto drop-in | rec | once | built-in | file | lab-tested | Worth it on 10.x too if ssh-audit matters: 6 fail lines to 0.
3.15 | ssh-audit | rec | ongoing | script | command | lab-tested | 3.9.0 from pip; use `--skip-rate-test`; the 26.04 policy also checks list order and wants RSA 4096.
3.16 | Move the SSH port | opt | once | script | file | lab-tested | `sshd -t && systemctl daemon-reload && systemctl restart ssh.socket`.
3.17 | Lock root's password | rec | once | script | command | lab-tested | Works; a new instance ID with a provider password unlocks it again.
3.19 | PerSourcePenalties | rec | ongoing | script | nothing | lab-tested | Four failures block for about 20 s; never write `invaliduser` on 10.2.
NEW | Limit parallel logins to well under 10 | rec | ongoing | script | nothing | lab-tested | `MaxStartups 10:30:100` dropped 1 of 20 parallel logins.
NEW | After a new instance ID: verify the host key again on the console | must | ongoing | human | nothing | lab-tested | Host keys were regenerated (item 3.1 was not applied).
4.1 | Firewall pre-flight | must | once | script | command | lab-tested | Empty ruleset; `iptables` is iptables-nft 1.8.11.
NEW | Check the firewall with `ufw status` or `ENABLED=` in `/etc/ufw/ufw.conf`, never with `systemctl is-active ufw` | must | ongoing | script | command | lab-tested | The unit is active on an untouched image.
4.6 | `ufw allow 22/tcp` before enabling | must | once | built-in | command | lab-tested | Pass.
4.7 | `ufw allow 443/tcp` | must | once | built-in | command | lab-tested | Pass; v6 rule added too.
4.8 | `ufw --force enable`, fresh connection, disarm | must | once | script | command | lab-tested | Session survived; active after reboot.
4.9 | `ufw limit` on SSH | opt | once | built-in | command | lab-tested | Sixth connection blocked; retries keep the block alive. Ten commands over one shared connection pass (section 4.5).
3.6 | Client alias with `ControlMaster`, `ControlPath`, `ControlPersist`; keep round 1's `ServerAliveInterval 30` and `ServerAliveCountMax 3` | must | once | script | file | lab-tested (speed, limits, the hang), own knowledge (that the keep-alive ends the hang) | 0.2 s per command instead of 7 to 13 s (emulated); immune to `ufw limit` and to sshd penalties while open. A login cut by a fail2ban ban hung for over 7 minutes instead of failing; `BatchMode=yes` alone means `ServerAliveInterval 300` on an Ubuntu client.
NEW | Hard timeout on every SSH subprocess that Jerry starts | must | ongoing | script | nothing | lab-tested (the hang) | `ConnectTimeout` covers only the connect and the banner exchange.
NEW | Verify that connection sharing is really on (`ssh -G <alias>` shows a `controlpath`; `ssh -O check <alias>`) | must | ongoing | script | command | lab-tested | A `Host *` block with `ControlPath none` above the host block disables it silently.
4.15 | fail2ban sshd jail | rec | once | built-in | file | lab-tested | Ban after 5 failures in 6 s; reads `sshd-session` lines.
4.16 | Ban action `nftables[type=multiport]` | rec | once | built-in | file | lab-tested | `table inet f2b-table`; the rule rejects every packet from the address to port 22; it cut a connection that was already established (a login in progress, section 4.5). An open shared connection was not tested.
4.18 | Unban from the console | rec | once | human | command | lab-tested | `sudo fail2ban-client unban <ip>` worked.
5.1 | Swap file | must on 1 GB | once | built-in | command | lab-tested | Pass; `findmnt --verify` prints 2 warnings; run `daemon-reload`.
5.5 | kdump check | rec | once | human | nothing | lab-tested | Not present on the cloud image.
5.6 | Time sync | must | ongoing | built-in | nothing | lab-tested | chrony with NTS by default; `timedatectl show -p NTPSynchronized` works with chrony.
5.10 | journald drop-in | must | once | built-in | file | lab-tested | Pass; journal was persistent already.
NEW | Login history without `last` | rec | ongoing | script | command | lab-tested | Use `journalctl -u ssh` on 26.04; `last` and `lastlog` are absent.
6.1 | BBR and fq | rec | once | built-in | file | lab-tested | BBR pass; `fq` does not reach the interface on 26.04, even after reboot.
6.3 | Conntrack maximum | rec | once | built-in | file | lab-tested | Default is already 65536 on 2 GB.
6.5 | Security sysctls | rec | once | built-in | file | lab-tested | 9 real changes; add the `net.ipv4.conf.*.` glob lines for redirects or the interface stays at 1; `sysctl --system` also resets `kernel.core_pattern`.
NEW | Read-only check of redirects on the real interface: `sysctl net.ipv4.conf.<if>.accept_redirects` | rec | ongoing | script | command | lab-tested | `all` and `default` alone say nothing about the interface.
NEW | Apply `fq` at every boot if wanted (`tc qdisc replace dev <if> root fq`) | opt | ongoing | script | file (a oneshot unit) | lab-tested (problem), own knowledge (fix) | `default_qdisc` does not reach the interface on 26.04.
7.1 | AppArmor | must | ongoing | built-in | nothing | lab-tested | Enabled; 103 profiles enforce.
7.2 | Core dumps off | rec | once | script | file | lab-tested (start state) | `suid_dumpable=2`, apport pipe, soft limit 0.
7.3 | Apport off | rec | once | script | command | lab-tested (start state) | Installed, enabled, active.
7.8 | `/dev/shm` options | rec | once | script | file | lab-tested (start state) | `nosuid,nodev`, no `noexec`.
11.1 | Reboot test | must | ongoing | script | command | lab-tested | Round 1's batch passes except the qdisc line; 36 s in one call.

## Lab setup (applies to every test below)

- Image: `resolute-server-cloudimg-amd64.img`, build serial `20261212` (`/etc/cloud/build.info`), Ubuntu 26.04.1 LTS, kernel `7.0.0-48-generic`.
- QEMU 8.2.2 without KVM (TCG emulation), `-machine q35 -cpu max -smp 2 -m 2048`, user-mode networking. All timings are **emulated** and several times slower than a real VPS. Two other emulated machines shared the same 4 host cores. Ratios between steps are still useful.
- The guest reaches the host only through QEMU's user-mode network. Every SSH connection arrives in the guest from `10.0.2.2`. So per-source limits (PerSourcePenalties, `ufw limit`, fail2ban) see one single client address.
- The SSH client on the lab host is OpenSSH 9.6p1 (Ubuntu 24.04). It has no ML-KEM key exchange. Tests that need a 10.x client were run from inside the guest against itself.
- The guest has no direct internet. Package work goes through the sandbox HTTPS proxy. Three lab artefacts are needed for that and are **not** steps of Part A: the proxy CA in `/usr/local/share/ca-certificates/`, apt sources switched to `https://`, and `-o Acquire::https::Proxy=...` on each apt call.
- NTP cannot reach the outside, so `NTPSynchronized=no` here means nothing.
- The admin user in all tests is `keeper` (round 1's example name). Labels: every finding below is **lab-tested** on this image unless it says otherwise.
- SSH connection sharing was **not** active in any test before section 4.5, because of a mistake in the lab's client config (explained in section 4.3). Where the text says "one SSH call", that is one fresh connection.

## 1. First contact

### Boot (b): key injected for the default user (first attempt, 06:33 UTC)

- Time to first answer of sshd (key scan): 139 s after QEMU start. Time to first working SSH login: 226 s (emulated). cloud-init was already `done` at that moment; `cloud-init status --wait` returned at once (13 s wall time for the SSH call, exit 0).
- `systemd-analyze`: `6.6s (kernel) + 45.3s (initrd) + 2min 44s (userspace)`.
- apt was not locked and nothing apt-related ran: `fuser` on the four lock files printed nothing, `lslocks` showed no apt or dpkg lock, `apt-daily.service` and `apt-daily-upgrade.service` were inactive. The only related process was `unattended-upgrade-shutdown --wait-for-signal` (it holds no lock).
- Listeners (`ss -H -tulpn`): sshd on 22 (IPv4 and IPv6, held by both `sshd` and `systemd`, that is socket activation), the resolved stub on `127.0.0.53` and `127.0.0.54`, chronyd on loopback UDP 323, the DHCP client of systemd-networkd on UDP 68.

### Boot (a): like a budget provider, root password and password login on (restart run, 10:41 UTC)

Seed: `ssh_pwauth: true`, `disable_root: false`, `chpasswd: {expire: false, users: [{name: root, password: <pw>, type: text}]}`.

| Step | Result (emulated time) |
|---|---|
| QEMU start to first sshd answer (`ssh-keyscan`) | 261 s (139 s in the first attempt with less host load) |
| Host key fingerprints on the console | Printed by cloud-init between `-----BEGIN SSH HOST KEY FINGERPRINTS-----` and `-----END ...`, one line per key: ECDSA, ED25519, RSA 3072. They matched `ssh-keyscan -p <port> <host> \| ssh-keygen -lf -` exactly. **Pass** (round 1 item 1.2). |
| `ssh root@host` with the password, stock image | **Refused**: `root@127.0.0.1: Permission denied (publickey,password).`, exit 255. `ssh_pwauth: true` only writes `PasswordAuthentication yes` into `50-cloud-init.conf`. `PermitRootLogin` stays at the compiled default `prohibit-password` (`sshd -T`: `permitrootlogin prohibit-password` in boot (b)). |
| Console login as root with the password | Works (`lab23a login: root`, `Password:`, shell). 35 s including the fix below (17 s in the first attempt). This is the "provider web console" path. |
| Provider-style fix on the console: `sed -i 's/^#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config && systemctl reload ssh` | After it, `sshpass ssh root@host` works. A budget provider that hands out a root password must ship this (or a drop-in) in its image. The rest of the run starts from this state. |
| `cloud-init status --wait` over SSH | `status: done`, exit 0, 14.9 s wall time (the wait itself returned at once; the time is one emulated SSH login). |
| apt lock right after boot | None. `fuser` on `/var/lib/dpkg/lock-frontend`, `/var/lib/dpkg/lock`, `/var/lib/apt/lists/lock`, `/var/cache/apt/archives/lock`: empty. `flock -n` on `lock-frontend`: free. `apt-daily.service` and `apt-daily-upgrade.service`: inactive. In the first attempt's two boots the first `apt-daily.timer` run was scheduled 14 to 16 hours later and `apt-daily-upgrade.timer` about 24 hours later. |
| Timers that fire soon after boot | `update-notifier-download.timer` (2 min), `sysstat-collect.timer`, `systemd-tmpfiles-clean.timer` (11 min), `fwupd-refresh.timer` (30 to 70 min), `motd-news.timer`. None of them takes the dpkg lock. |
| Listeners (`ss -H -tulpn`) | TCP 22 on `0.0.0.0` and `[::]` (owners `sshd` **and** `systemd`: socket activation); resolved stub on `127.0.0.53:53` and `127.0.0.54:53` (TCP and UDP); chronyd on `127.0.0.1:323` and `[::1]:323` UDP; systemd-networkd DHCP client on UDP 68. Nothing else. |
| `ssh-copy-id -i <key>.pub root@host` (round 1 item 1.3) | Works, 22 s. `/root/.ssh` is 700, `authorized_keys` 600. |

Inventory (round 1 area 1 item 6, run verbatim, 19 s over one SSH call): `ubuntu 26.04 resolute`, kernel `7.0.0-48-generic`, `OpenSSH_10.2p1 Ubuntu-2ubuntu3.8, OpenSSL 3.5.5`, `cloud-init 26.2-0ubuntu1~26.04.3`, `openssh-server 1:10.2p1-2ubuntu3.8`, `sudo 1.9.17p2-1ubuntu3.2` **and** `sudo-rs 0.2.13-0ubuntu1.3`. `ssh.socket` enabled and active, `ssh.service` disabled but active. `sshd_config` has `Include /etc/ssh/sshd_config.d/*.conf` on line 24, before every setting. Drop-ins: `60-cloudimg-settings.conf` (`PasswordAuthentication no`, from the image) and, only when the seed sets `ssh_pwauth`, `50-cloud-init.conf` (`PasswordAuthentication yes`, mode 0600). Users: `ubuntu` (UID 1000, password locked `L`, in group `sudo`, `/etc/sudoers.d/90-cloud-init-users` with `ubuntu ALL=(ALL) NOPASSWD:ALL`). Root: `passwd -S root` gives `L` in boot (b) and `P` in boot (a). In boot (b) cloud-init also writes the key into `/root/.ssh/authorized_keys` with a forced command (`command="echo 'Please login as the user \"ubuntu\" rather than the user \"root\".';echo;sleep 10;exit 142"`). Present on the image: `iptables`, `nft`, `ufw`, `needrestart`, `rsyslogd`, `cron`, `chronyc`. Not present: `fail2ban-client`, `last`, `lastlog`.

### Takeaway

First contact on 26.04 holds no surprise for Jerry except two: root password SSH needs `PermitRootLogin yes` from the provider (cloud-init does not set it), and there is no apt lock to wait for on this image (unlike what guides for older releases warn about).

### Gaps

- A real provider image can differ (its own cloud-init vendor data, an early `apt upgrade`, extra agents). Only the stock Canonical image was booted.

## 2. Lockout-critical SSH steps (phase 3)

All commands below are round 1's (area 1, items 8 to 25), run over SSH as a customer would. Timings are emulated.

### 2.1 Admin user, sudoers drop-in, authorized_keys (items 8, 9, 10): pass

One SSH call as root ran, verbatim: `useradd --create-home --shell /bin/bash --user-group --groups sudo keeper`, `chpasswd <<< "keeper:<pw>"`, `printf '%s ALL=(ALL:ALL) NOPASSWD: ALL\n' keeper > /root/sudoers-keeper`, `visudo -cf /root/sudoers-keeper && install -o root -g root -m 0440 /root/sudoers-keeper /etc/sudoers.d/90-keeper && visudo -c`, `install -d -m 0700 -o keeper -g keeper /home/keeper/.ssh`, the heredoc for `authorized_keys`, `chown`, `chmod 0600`, `chmod go-w /home/keeper`, `ssh-keygen -lf`.

- Every command exited 0. Output: `uid=1001(keeper) gid=1001(keeper) groups=1001(keeper),27(sudo)`; `/root/sudoers-keeper: parsed OK`; `/etc/sudoers: parsed OK`; home is `drwxr-x---` (750), `.ssh` 700, `authorized_keys` 600.
- `visudo` here is `visudo-rs`. Its `-c` and `-f` options work as round 1 uses them. It prints one `parsed OK` line and does not list the included files (classic `visudo.ws -c` lists each file).
- The Rust `install` (uutils) handled `-o -g -m` and `-d -m -o -g` the same as GNU.
- Fresh-session test (item 12): `ssh -o ControlPath=none -o BatchMode=yes <alias> 'id; sudo -n true && echo SUDO_OK'` printed `SUDO_OK`, exit 0 (12.7 s).
- Whole block: about 45 s emulated in one SSH call.

### 2.2 What sudo-rs 0.2.13 accepts and rejects

Where things are: `/usr/bin/sudo -> /etc/alternatives/sudo -> /usr/lib/cargo/bin/sudo` (package `sudo-rs`). `sudo --version` and `sudo -V` print `sudo-rs 0.2.13-0ubuntu1.3`. `/usr/sbin/visudo -> /etc/alternatives/visudo -> /usr/lib/cargo/bin/visudo` (`visudo-rs 0.2.13`; `update-alternatives --display visudo` knows no such group, so it is presumably a slave link of the `sudo` alternative). Classic sudo is installed next to it as `/usr/bin/sudo.ws` (`Sudo version 1.9.17p2`), with `/usr/sbin/visudo.ws`, `sudoreplay.ws`, `cvtsudoers.ws`. Also present: `su-rs`, `sudoedit-rs`, `sudo-rs`, `visudo-rs` in `/usr/bin`. `/usr/bin/su` is still the util-linux one. `/etc/sudoers` active lines: `Defaults env_reset`, `mail_badpass`, `secure_path=...:/snap/bin`, `use_pty`, `root ALL=(ALL:ALL) ALL`, `%admin ALL=(ALL) ALL`, `%sudo ALL=(ALL:ALL) ALL`, `@includedir /etc/sudoers.d`.

`visudo -cf <file>` (rs = the default visudo, ws = `visudo.ws`):

| Line in the file | visudo (sudo-rs) | visudo.ws |
|---|---|---|
| `keeper ALL=(ALL:ALL) NOPASSWD: ALL` | OK | OK |
| `Defaults !authenticate`, `Defaults:keeper !authenticate` | **exit 1**: `syntax error: unknown setting: 'authenticate'` | OK |
| `Defaults logfile="/var/log/sudo.log"` | **exit 1**: `unknown setting: 'logfile'` | OK |
| `Defaults log_input, log_output` | **exit 1**: `unknown setting: 'log_input'` | OK |
| `Defaults requiretty` | **exit 1**: `unknown setting: 'requiretty'` | OK |
| `Defaults syslog=auth` | **exit 1**: `unknown setting: 'syslog'` | OK |
| `Defaults use_pty`, `env_reset`, `env_keep += "EDITOR"`, `secure_path=...`, `timestamp_timeout=5`, `passwd_tries=3`, `lecture=never`, `rootpw`, `targetpw`, `mail_badpass`, `pwfeedback` | OK | OK |
| `Cmnd_Alias` plus a rule using it; `NOPASSWD: SETENV: ALL`; `NOEXEC: /usr/bin/less` | OK | OK |
| `@includedir /etc/sudoers.d`, `#includedir /etc/sudoers.d` | OK | OK |
| `keeper ALL=(ALL NOPASSWD ALL` (broken) | exit 1: `expecting ')' but found 'N'` | exit 1 |

Run-time behaviour (as the user, no terminal):

- `sudo -n true` with the NOPASSWD rule: exit 0. `sudo -l` lists `(ALL : ALL) ALL` and `(ALL : ALL) NOPASSWD: ALL` (the last match wins, as round 1 says).
- `sudo -n true` for a user who needs a password: `sudo: interactive authentication is required`, exit 1.
- `sudo -S` reads the password from stdin and works. The prompt on stderr is `[sudo: authenticate] Password: ` (classic sudo prints `[sudo] password for <user>: `). `sudo -S -p ''` works and prints an empty prompt.
- `sudo -S` with a wrong password: `sudo: Authentication failed, try again.`, then `sudo: Authentication required but not attempted`, exit 1.
- `sudo` with no terminal and neither `-n` nor `-S`: `sudo: A terminal is required to authenticate`, exit 1.
- File names in `/etc/sudoers.d`: `91-t2.conf`, `91.t2` and `91-t2~` are ignored without any message (the user gets `sudo: I'm sorry t2. I'm afraid I can't do that`, exit 1). `91-t2` is read. Round 1's rule (no dot, no trailing `~`) holds under sudo-rs.
- Mode and owner: 0440 and 0644 are accepted. 0666 is refused (`/etc/sudoers.d/91-t2 cannot be world-writable`), and a file not owned by root is refused (`must be owned by root`). In both cases the file is skipped and the message goes to stderr.
- **A bad drop-in does not break sudo.** With `/etc/sudoers.d/zz-break` holding `Defaults !authenticate`, and again with a real syntax error, `visudo -c` exits 1 but `sudo -n true` as `keeper` still exits 0. sudo-rs prints the error on stderr at every call (`/etc/sudoers.d/zz-break:1:11: unknown setting: 'authenticate'`) and uses the remaining rules. Classic `sudo.ws` 1.9.17p2 behaves the same way (prints `syntax error`, exits 0). Stderr of every later `sudo` call is polluted until the file is fixed.
- `Defaults logfile=` at run time: the error line is printed, sudo works, no log file is written. sudo-rs logs to syslog/journal only: `sudo[4034]: keeper :  PWD=/root ; USER=root ; COMMAND=/usr/bin/true` plus the `pam_unix(sudo:session)` lines. `journalctl _COMM=sudo` and `journalctl -t sudo` both find them.

### 2.3 `00-hardening.conf`, `sshd -T` before and after, which file wins

Round 1's file (item 14, with `AllowUsers keeper`) was written to `/etc/ssh/sshd_config.d/00-hardening.conf` through `ssh <alias> 'sudo -n bash -s'`. `sshd -t` exit 0. All 20 keywords are accepted by OpenSSH 10.2p1, including `DebianBanner no`.

`diff` of `sshd -T` before and after (complete; 103 lines each side, nothing else changed):

```
logingracetime 120 -> 30            maxauthtries 6 -> 3
clientaliveinterval 0 -> 300        clientalivecountmax 3 -> 2
permitrootlogin yes -> no           (yes was the provider-style setting; the stock value is prohibit-password)
passwordauthentication yes -> no    x11forwarding yes -> no
allowtcpforwarding yes -> no        allowagentforwarding yes -> no
allowstreamlocalforwarding yes -> no    debianbanner yes -> no
loglevel INFO -> VERBOSE            + allowusers keeper
authenticationmethods any -> publickey
```

Already at the wanted value before the change, so not in the diff: `pubkeyauthentication yes`, `kbdinteractiveauthentication no`, `permitemptypasswords no`, `permittunnel no`, `gatewayports no`, `permituserenvironment no`.

Which file wins: with only the image's files, boot (a) had `50-cloud-init.conf: PasswordAuthentication yes` and `60-cloudimg-settings.conf: PasswordAuthentication no`, and `sshd -T` said `passwordauthentication yes`. With `00-hardening.conf` added it says `no`. So the first value read wins and the files are read in name order: `00-` beats `50-` beats `60-`. **Round 1 is right** (items 3.9, 3.10). The Ubuntu image's own `60-cloudimg-settings.conf` is too late to protect against cloud-init's `50-` file.

### 2.4 `systemctl reload ssh` with socket activation: pass

- `systemctl reload ssh` exit 0. Journal: `Reloading ssh.service`, `sshd[1233]: Received SIGHUP; restarting.`, `Reloaded ssh.service`. `MainPID` stayed 1233 and `ExecMainStartTimestamp` did not change.
- Open sessions survive: a root session started before the change (`sleep 400`) was still running after the reload, although root was no longer allowed to log in (checked with `pgrep` in the guest and on the client). The admin session that issued the reload also went on.
- New connections get the new config at once (next section).
- `ssh.service` is `active` here because the first connection after boot started it. `systemctl is-enabled ssh.service` says `disabled`; only `ssh.socket` is enabled.

### 2.5 Negative tests (item 17): pass, with these exact messages

| Test | Client output | Exit |
|---|---|---|
| `ssh -o ControlPath=none -o BatchMode=yes root@host true` (valid key in root's `authorized_keys`) | `root@127.0.0.1: Permission denied (publickey).` | 255 |
| `ssh -o PubkeyAuthentication=no -o PreferredAuthentications=password,keyboard-interactive -o BatchMode=yes keeper@host true` | `keeper@127.0.0.1: Permission denied (publickey).` | 255 |
| `sshpass -p <root pw> ssh -o PreferredAuthentications=password -o PubkeyAuthentication=no root@host true` | `root@127.0.0.1: Permission denied (publickey).` | 255 |

The method list in brackets is the proof that only `publickey` is offered. Server log for the root attempts: `User root from 10.0.2.2 not allowed because not listed in AllowUsers`, then `Connection closed by invalid user root 10.0.2.2 port 51602 [preauth]`. For the password-only attempt: `Connection closed by authenticating user keeper 10.0.2.2 port 51612 [preauth]` and `srclimit_penalise: ipv4: new 10.0.2.2/32 deferred penalty of 1 seconds for penalty: connections without attempting authentication`.

### 2.6 PerSourcePenalties on OpenSSH 10.2p1

Effective defaults (`sshd -T`): `persourcepenalties crash:90 authfail:5 noauth:1 grace-exceeded:10 refuseconnection:10 max:600 min:15 max-sources4:65536 max-sources6:65536 overflow:permissive overflow6:permissive`, `persourcepenaltyexemptlist none`, `persourcenetblocksize 32:128`, `maxstartups 10:30:100`, `persourcemaxstartups none`. There is **no `invaliduser` entry** in this build's list (round 1 named one).

Test 1, failed logins (a key that is not in `authorized_keys`, six tries one after the other, about one per second):

```
fail#1..#5  keeper@127.0.0.1: Permission denied (publickey).
fail#6      Connection closed by 127.0.0.1 port 2226          (t = +6.3 s)
then, with the GOOD key every 3 s:
poll#1..#7  Connection closed by 127.0.0.1 port 2226          (t = +6.3 s ... +24.5 s)
poll#8      login works again                                 (started at t = +27.5 s)
```
Server log: after failure 1 `srclimit_penalise: ipv4: new 10.0.2.2/32 deferred penalty of 5 seconds for penalty: failed authentication`; after failure 4 `srclimit_penalise: 10.0.2.2/32: activating ipv4 penalty of 17 seconds for penalty: failed authentication`; then for each refused connection `drop connection #0 from [10.0.2.2]:40210 on [10.0.2.15]:22 penalty: failed authentication`.

- So: each failed authentication adds 5 s. The block starts when the sum reaches 15 s (here at the 4th failure in 4 s). Five failures gave a block of about 21 to 26 s. The correct key is refused too during the block.
- What the client sees: the TCP connection opens and is closed before the SSH banner. OpenSSH 9.6 client prints `Connection closed by <ip> port <port>`, exit 255. There is no "Connection refused".
- An already open shared (multiplexed) connection keeps working during the block: tested in section 4.5.
- The test ran with `LogLevel VERBOSE`. Which of these lines also appear at the default level `INFO` was not checked.

Test 2, successful logins:

- 20 logins one after the other, no connection sharing: 20 of 20 worked, no penalty line in the log (250 s emulated, 12.5 s per login with a busy guest).
- 20 logins started at the same moment: 15 worked, 5 failed. Two got `Connection closed by 127.0.0.1 port 2226` at connect (server: `drop connection #13 from [10.0.2.2]:56950 on [10.0.2.15]:22 Maxstartups`). Three got `Connection to 127.0.0.1 closed by remote host.` because under emulation their handshake took longer than `LoginGraceTime 30`; the server then logged `deferred penalty of 10 seconds for penalty: exceeded LoginGraceTime` and `activating ipv4 penalty of 18 seconds`. The grace-time part is a lab artefact of slow emulation. The `MaxStartups 10:30:100` drop is real: more than 10 logins in the handshake phase at once get dropped at random.

### 2.7 SSH port change (item 21): round 1's sequence passes

26.04 still has `/usr/lib/systemd/system-generators/sshd-socket-generator` (and a new `systemd-ssh-generator`). `ssh.socket` ships `ListenStream=0.0.0.0:22`, `ListenStream=[::]:22`, `BindIPv6Only=ipv6-only`, `Accept=no`, `FreeBind=yes`. Test with `/etc/ssh/sshd_config.d/02-port.conf` holding `Port 22` and `Port 2222`:

| Step | Listeners afterwards (`ss -tlnp`) |
|---|---|
| A. `sshd -t` (exit 0; `sshd -T` shows `port 22`, `port 2222`), then `systemctl reload ssh` only | still only 22. **A reload does not move the port.** |
| B. `systemctl daemon-reload` only | still only 22. The generator has now written `/run/systemd/generator/ssh.socket.d/addresses.conf` (`ListenStream=` reset, then `0.0.0.0:2222`, `[::]:2222`, `0.0.0.0:22`, `[::]:22`), and `systemctl show ssh.socket -p Listen` lists all four, but nothing is bound yet. |
| C. `systemctl restart ssh.socket` | 22 and 2222, IPv4 and IPv6. Exit 0. |

- Step C stops and starts `ssh.service` as well (journal: `Stopped ssh.service`, `Closed ssh.socket`, `Listening on ssh.socket`, `Starting ssh.service`, `Server listening on 0.0.0.0 port 2222` ...). The sshd main PID changed (1233 to 9394). The session that ran the command survived and printed the rest of its output; fresh logins on both ports worked right after.
- So the working sequence on 26.04 is round 1's: write the file, `sshd -t && systemctl daemon-reload && systemctl restart ssh.socket`, check `ss -tlnp`, test the new port from a fresh connection, and only then drop `Port 22`. Not tested: removing `Port 22` again, and the rollback variant for a port change.

### 2.8 Crypto drop-in and ssh-audit 3.9.0 (items 18, 20)

- `sshd -t` accepts round 1's `01-crypto.conf` for OpenSSH 10.x unchanged (exit 0). `sshd -T` then shows exactly the five lists from the file; `ciphers` stays at the default `chacha20-poly1305@openssh.com,aes128-gcm@openssh.com,aes256-gcm@openssh.com,aes128-ctr,aes192-ctr,aes256-ctr`.
- Negotiated key exchange (`ssh -v`, line `kex: algorithm`): an OpenSSH 10.2 client (run inside the guest) gets `mlkem768x25519-sha256`; the OpenSSH 9.6 client of the lab host gets `sntrup761x25519-sha512@openssh.com`. Host key algorithm `ssh-ed25519`, cipher `chacha20-poly1305@openssh.com` in both cases.
- `ssh-audit --skip-rate-test -p <port> <host>` (3.9.0, installed with `pip install --user ssh-audit`), a few seconds per run:

| | exit | `[fail]` lines | `[warn]` lines | What is flagged |
|---|---|---|---|---|
| Before (OpenSSH 10.2p1 defaults plus `00-hardening.conf`) | 3 | 6 | 7 | fail: KEX `ecdh-sha2-nistp256/384/521`, host key `ecdsa-sha2-nistp256`, MACs `hmac-sha1-etm@openssh.com` and `hmac-sha1`. warn: `curve25519-sha256` (twice, "no protection against post-quantum attacks"), `umac-64-etm`, `umac-64`, and the encrypt-and-MAC modes. |
| After round 1's `01-crypto.conf` | 2 | 0 | 2 | warn only: `curve25519-sha256` and `curve25519-sha256@libssh.org` are not post-quantum. |

- The built-in policy `Hardened Ubuntu Server 26.04 LTS (version 1)` (`ssh-audit -P "<name>"`) fails before **and** after (exit 3). After the drop-in the remaining differences are: the KEX list must not contain the two `curve25519` entries; the policy compares the *order* of `Ciphers` (`chacha20-poly1305@openssh.com, aes256-gcm@openssh.com, aes256-ctr, aes192-ctr, aes128-gcm@openssh.com, aes128-ctr`) and of `MACs` (`hmac-sha2-512-etm@openssh.com, hmac-sha2-256-etm@openssh.com, umac-128-etm@openssh.com`); and it wants a 4096-bit RSA host key (the image generates 3072).
- Default KEX list of this build, as ssh-audit read it: `mlkem768x25519-sha256, sntrup761x25519-sha512, sntrup761x25519-sha512@openssh.com, curve25519-sha256, curve25519-sha256@libssh.org, ecdh-sha2-nistp256, ecdh-sha2-nistp384, ecdh-sha2-nistp521`. No finite-field DH (round 1 is right on that). The default MAC list still has `umac-64*` and `hmac-sha1*` (round 1 said the 10.x defaults need no drop-in).
- The ssh-audit runs (two audits, two policy checks) did not trigger a penalty block. Each of its connections earns the 1 s `noauth` penalty.

### 2.9 Lock root, then the console (item 22): pass

As the admin: `sudo passwd -l root` printed `passwd: password changed.` (exit 0), `sudo passwd -S root` printed `root L 2026-12-22 0 99999 7 -1`, the shadow field starts with `!$y$`. `sudo rm -f /root/.ssh/authorized_keys` exit 0.

- Serial console, `root` with the old password: `Login incorrect`.
- Serial console, `keeper` with its password: login works, `sudo -n true && echo CONSOLE_SUDO_OK` prints `CONSOLE_SUDO_OK` (26 s to 95 s per console login with one command under emulation).
- The console prints systemd's `OSC 3008` context escape sequences around every prompt and command (`]3008;start=...;user=keeper;hostname=...`). Anything that scrapes console text must strip them.
- Not tested: the rescue and emergency shells with root locked (round 1: "root account is locked").

### Takeaway (sections 2.1 to 2.6)

Round 1's phase 3 commands run unchanged on 26.04. Successful logins never earn a penalty; failed ones block the whole source address, including the right key, within four tries. Jerry must use one shared connection, never start more than a few logins at once, and treat `Connection closed by <ip> port <port>` before the banner as "wait 30 s", not as "server down".

## 3. Dead-man rollback

Command, sent exactly like this from the client (double quotes for the local shell, single quotes for the remote one):

```sh
ssh <alias> "sudo -n systemd-run --unit=jerry-ssh-rollback --on-active=2min /bin/sh -c 'mv /etc/ssh/sshd_config.d/00-hardening.conf /root/00-hardening.conf.rolledback; systemctl reload ssh'"
```

Output: `Running timer as unit: jerry-ssh-rollback.timer` / `Will run service as unit: jerry-ssh-rollback.service`, exit 0. `systemctl cat jerry-ssh-rollback.service` shows the argument split that was wanted: `ExecStart="/bin/sh" "-c" "mv ...; systemctl reload ssh"`. Keep `$` and `%` out of the command text: systemd may expand both in `ExecStart` (own knowledge, not tested here).

- **It fires when not disarmed: pass.** Armed 10:56:08, drop-in written and sshd reloaded 10:56:57, not disarmed. At 10:58:39 the journal shows `Started jerry-ssh-rollback.service`, `Reloading ssh.service`, `Received SIGHUP; restarting.`, `jerry-ssh-rollback.service: Deactivated successfully.` Afterwards the drop-in was in `/root/00-hardening.conf.rolledback`, `sshd -T` showed `permitrootlogin yes` / `passwordauthentication yes` again, and a root key login worked.
- **It fired 31 s late.** `systemctl list-timers` announced 10:58:08; it ran at 10:58:39. Transient timers have `AccuracySec=1min` by default. Add `--timer-property=AccuracySec=1s`, and in any case wait "delay + 60 s + margin" before deciding the rollback has happened.
- **`systemctl stop jerry-ssh-rollback.timer` cancels it: pass.** Exit 0, `systemctl list-timers --all` no longer lists it, `systemctl status` says `Unit jerry-ssh-rollback.timer could not be found.` Four minutes later the drop-in was still in place and the journal had no second `Started jerry-ssh-rollback.service`.
- After a run that succeeded, or after a stop, both transient units are gone, so the same `--unit` name can be armed again at once.
- Arming while it is armed fails: `Failed to start transient timer unit: Unit jerry-ssh-rollback.timer was already loaded or has a fragment file.`, exit 1.
- If the rollback command itself **fails**, the service stays loaded in state `failed` and the next arm with the same name fails (`Unit jerry-rb-test.service was already loaded or has a fragment file.`, exit 1) until `systemctl reset-failed <unit>.service`. Round 1's clean-up line from area 2 (`systemctl stop <unit>.timer 2>/dev/null; systemctl reset-failed <unit>.service 2>/dev/null`) belongs before every arm.
- The rolled-back file under `/root` cannot be seen by the admin without sudo (`ls: cannot open file ... Permission denied`); use `sudo -n test -e`.

### Takeaway

The pattern works on 26.04 exactly as round 1 wrote it, through plain `ssh host "…"`. Two additions are needed: `--timer-property=AccuracySec=1s` (or a longer wait), and `reset-failed` before arming.

## 4. Firewall and fail2ban (phase 4)

### 4.1 Pre-flight and backend

- `iptables` **is** installed: `/usr/sbin/iptables -> xtables-nft-multi`, `iptables v1.8.11 (nf_tables)` (package `iptables 1.8.11-2ubuntu3`). `nftables 1.1.6-1` and `ufw 0.36.2-9build1` are installed. `netfilter-persistent` and `firewalld` are not.
- Before any change: `nft list ruleset` and `iptables-save` are both empty. `nftables.service` is disabled.
- **Trap for a read-only check:** on the untouched image `systemctl is-enabled ufw` says `enabled` and `systemctl is-active ufw` says `active`, while `ufw status` says `Status: inactive` and `/etc/ufw/ufw.conf` has `ENABLED=no`. The unit state says nothing about the firewall. Use `ufw status` (needs root) or `grep ^ENABLED /etc/ufw/ufw.conf`.
- Defaults in `/etc/default/ufw`: `IPV6=yes`, `DEFAULT_INPUT_POLICY="DROP"`, `DEFAULT_OUTPUT_POLICY="ACCEPT"`, `DEFAULT_FORWARD_POLICY="DROP"`, `MANAGE_BUILTINS=no`. `LOGLEVEL=low`.
- Backend after enabling: `nft list tables` shows `table ip filter` and `table ip6 filter`, each with the comment `# Warning: table ip filter is managed by iptables-nft, do not touch!`. 391 lines of rules. So ufw drives `iptables-restore`, which writes nftables rules through the compat layer. Round 1 is right.

### 4.2 Rules and `ufw --force enable` over the live session: pass

Commands (as root through `sudo -n`, in one SSH call): `ufw default deny incoming`, `ufw default allow outgoing`, `ufw default deny routed`, `ufw allow 22/tcp comment 'ssh'`, `ufw allow 443/tcp comment 'xray vless-reality'` (plus `2222/tcp` for the lab's second SSH port), `ufw show added`, then round 1's rollback `systemd-run --unit=fw-rollback --on-active=5m /usr/sbin/ufw disable`, then `ufw --force enable`.

- Each `ufw allow` prints `Rules updated` and `Rules updated (v6)`. `ufw show added` lists the three rules.
- `ufw --force enable`: `Firewall is active and enabled on system startup`, exit 0, 16.9 s emulated. The SSH session that ran it kept working and printed the rest of the script. A fresh connection right afterwards worked. `systemctl stop fw-rollback.timer` exit 0.
- `ufw status verbose` afterwards:
  ```
  Status: active
  Logging: on (low)
  Default: deny (incoming), allow (outgoing), disabled (routed)
  New profiles: skip
  22/tcp                     ALLOW IN    Anywhere                   # ssh
  443/tcp                    ALLOW IN    Anywhere                   # xray vless-reality
  22/tcp (v6)                ALLOW IN    Anywhere (v6)              # ssh
  443/tcp (v6)               ALLOW IN    Anywhere (v6)              # xray vless-reality
  ```
  The routed policy prints as **`disabled (routed)`**, not `deny (routed)` as in round 1's expected output, because IP forwarding is off. A parser must accept both.
- IPv6: `ip6tables -S ufw6-user-input` has the same three `--dport ... -j ACCEPT` rules as `iptables -S ufw-user-input`.
- Persistence flags: `ENABLED=yes` in `/etc/ufw/ufw.conf`, `systemctl is-enabled ufw` = `enabled`. State after a reboot: see section 9.

### 4.3 `ufw limit 22/tcp`

`ufw limit 22/tcp comment ssh` prints `Rule updated` / `Rule updated (v6)`; `ufw status` shows `22/tcp LIMIT Anywhere`. The rules are exactly the three that round 1 quotes (`-m recent --set`, `--update --seconds 30 --hitcount 6 -j ufw-user-limit`, `-j ufw-user-limit-accept`), and `ufw-user-limit` is `-m limit --limit 3/min -j LOG --log-prefix "[UFW LIMIT BLOCK] "` then `-j REJECT --reject-with icmp-port-unreachable`.

- Ten `ssh <alias> "echo ok"` started 1 s apart, **no** connection sharing: numbers 1 to 5 worked, 6 to 10 failed. The kernel log has the `[UFW LIMIT BLOCK] IN=enp0s2 ... SRC=10.0.2.2 ... DPT=22` lines. Through QEMU's user network the client saw `Connection timed out during banner exchange` (exit 255); on a real network the reject arrives as "Connection refused". That difference is a lab artefact.
- The block does not end while the client keeps trying: every new SYN refreshes the 30 s window (the kernel log shows the same source port twice, that is SYN retransmissions being counted). Ten more attempts over the next five minutes all failed. The block was gone at the next try, about 90 s after the last attempt (the rule's window is 30 s).
- `ufw allow 22/tcp` afterwards turns the rule back (`Rule updated`), no `recent` rule is left.
- **A lab mistake that is itself a finding.** The lab's client config had a `Host *` block with `ControlPath none` **above** the host block that set `ControlMaster auto`, `ControlPath <path>` and `ControlPersist 10m`. In `ssh_config` the first value wins, so sharing was silently off: `ssh -G <alias>` showed `controlmaster auto` and `controlpersist 600` but no `controlpath`, and `ssh -O check <alias>` answered `No ControlPath specified for "-O" command`. Every "shared" call in this run up to this point was a fresh connection. Two "shared" runs under the limit rule therefore only showed this: ten fresh connections during an active block, 0 of 10 worked; ten fresh connections about 10 s apart (emulated speed, so under 6 per 30 s), 10 of 10 worked. Jerry must check with `ssh -G <alias> | grep -i '^controlpath'` or `ssh -O check <alias>` that sharing is really on, and `Host *` defaults belong at the end of the file.
- The real test with a working master is in section 4.5.

### 4.4 fail2ban 1.1.0-9 with round 1's jail: failed logins are banned (pass)

Install (`DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get install -y fail2ban python3-systemd`): exit 0, 170 s emulated (packages were already downloaded). The package enables and starts the service at once with its own defaults (`/etc/fail2ban/jail.d/defaults-debian.conf`: `[DEFAULT] banaction = nftables`, `banaction_allports = nftables[type=allports]`, `[sshd] backend = systemd`, `journalmatch = _SYSTEMD_UNIT=ssh.service + _COMM=sshd`, `enabled = true`), as round 1 read from the package. Then round 1's `jail.d/90-jerry.local` and `fail2ban.d/90-jerry.local` verbatim (`port = 22`), `fail2ban-client -t` (`OK: configuration test is successful`), `systemctl enable fail2ban`, `systemctl restart fail2ban`: active, jail list `sshd`.

Test: seven logins as a user that does not exist (`admin`), each with a key, about one per second.

- Client: all seven got `admin@127.0.0.1: Permission denied (publickey).`
- Journal: the failure lines are logged by **`sshd-session`** (`_COMM=sshd-session`, `SYSLOG_IDENTIFIER=sshd-session`, `_SYSTEMD_UNIT=ssh.service`): `Invalid user admin from 10.0.2.2 port ...` and `Connection closed by invalid user admin 10.0.2.2 port ... [preauth]`. The same lines are in `/var/log/auth.log` (rsyslog is installed).
- fail2ban: five `[sshd] Found 10.0.2.2` lines, then `NOTICE [sshd] Ban 10.0.2.2` 6 s after the first failure. The jail's journal match works because of its first half (`_SYSTEMD_UNIT=ssh.service`); the filter's `_daemon = sshd(?:-session)?` matches the new process name.
- Firewall: `table inet f2b-table`, `chain f2b-chain { type filter hook input priority filter - 1; policy accept; tcp dport 22 ip saddr @addr-set-sshd reject with icmp port-unreachable }`, set `addr-set-sshd` with `elements = { 10.0.2.2 }`.
- Effect: new connections to port 22 from the banned address fail. The rule has no connection-state condition, so by its text it also rejects the packets of connections that are already open. In this test no connection was open at that moment (see section 4.3); section 4.5 shows the rule cutting a login that was already connected.
- **Unban:** from the serial console as the admin: `sudo fail2ban-client unban 10.0.2.2` (exit 0). `Currently banned: 0`, log line `Unban 10.0.2.2`, and port 22 worked again at once. Round 1's command is right.
- PerSourcePenalties did **not** fire in this test: for a non-existent user, OpenSSH 10.2p1 logged only `deferred penalty of 1 seconds for penalty: connections without attempting authentication` per try. So on 26.04 fail2ban is the layer that reacts to user-name guessing; the built-in penalty reacts to failed authentication of existing users (section 2.6).
- fail2ban used 17 MB of memory (`systemctl show fail2ban -p MemoryCurrent`).
- Lab note: while the ban (and earlier the limit block) was active, the lab's second forwarded SSH port also timed out, although neither rule covers it. The cause was not found; QEMU's user-mode network is suspected. Do not read this as a property of fail2ban.

### 4.5 The same limits with a shared connection that really is one (last test of the run)

Client options given on the command line: `-o ControlMaster=auto -o ControlPath=<dir>/cm-%C -o ControlPersist=10m`. `ssh -O check <alias>` answered `Master running (pid=...)`.

| Test | Result |
|---|---|
| Open the master (one fresh login) | 9.0 s (emulated) |
| `ssh <alias> true` through the master, five times | 0.14 to 0.23 s each. A fresh login for the same command took 7 to 13 s. |
| The same with all `/etc/update-motd.d/*` scripts made non-executable, three times | 0.23 to 0.75 s: no gain. Commands through an open master do not pay for the MOTD scripts. |
| `ufw limit 22/tcp` active, ten commands through the master | 10 of 10 in 2.4 s. **Round 1 is right: a shared connection keeps `ufw limit` away.** |
| Seven fresh connections to trigger the limit block (4 `[UFW LIMIT BLOCK]` lines logged), then a command through the master during the block | worked (exit 0) |
| Five failed key logins, then a fresh login and a command through the master | fresh login: `Connection closed by 127.0.0.1 port 2226`; through the master: worked in 1.1 s, and it read the `drop connection` line from the journal. **An open shared connection is not touched by PerSourcePenalties.** |
| fail2ban ban (seven logins as a non-existent user), then the master | Not completed: the seventh login hung and the master was closed before its check. What the hang shows is below. |

**The login that the ban cut.** The guest's `fail2ban.log` and `auth.log` were read afterwards from a raw copy of the stopped disk (`debugfs`, no boot). Times in UTC:

```
12:04:49.468 sshd-session[2054]: Connection from 10.0.2.2 port 33968 ...       (6th login)
12:04:49.524 fail2ban.actions  NOTICE [sshd] Ban 10.0.2.2                      (after the 5th "Found")
12:04:50.713 sshd-session[2054]: Connection closed by invalid user admin 10.0.2.2 port 33968 [preauth]
12:04:51.411 sshd-session[2065]: Connection from 10.0.2.2 port 33980 ...       (7th login, 1.9 s after the Ban line)
12:04:52.938 sshd-session[2065]: Invalid user admin from 10.0.2.2 port 33980
12:05:25.050 sshd[1164]: Timeout before authentication for connection from 10.0.2.2 to 10.0.2.15, pid = 2065
12:05:25.060 sshd[1164]: srclimit_penalise: ipv4: new 10.0.2.2/32 deferred penalty of 10 seconds for penalty: exceeded LoginGraceTime
```

- The `Ban` log line comes before the firewall rule is in place: the sixth login still finished and the seventh was still accepted 1.9 s later (emulated speed; each `nft` call is slow here).
- The seventh login was connected and had sent its user name when the rule landed. After that the server received nothing more from it: no `Connection closed` line (the six logins before it each had one within about 0.3 s), and sshd ended it itself at `LoginGraceTime 30`. The ban rule was the only change at that moment. **So the ban rule does cut a connection that is already established.** The same rule applies to an open shared connection from that address (same port, same source), but that case itself was not run.
- The client (`ssh -o BatchMode=yes -o ConnectTimeout=15 ...`, OpenSSH 9.6p1 on Ubuntu 24.04) did not exit: it was still waiting 431 s later, when it was killed by hand (its error output was discarded in this test). `ConnectTimeout` did not end it, because the connection had passed the banner exchange. The server's close at 12:05:25 did not reach the client; on this lab network that can be an artefact of QEMU's user-mode network, so the length of the hang on a real network is not known.
- The client's only remaining limit was `ServerAliveInterval`: `ssh -G` shows `serveraliveinterval 300` with `BatchMode=yes` and `0` without it on this Ubuntu client, and `serveralivecountmax 3`, that is 15 minutes. Round 1's alias sets 30 and 3 (about 90 s). That these values also end a wait before authentication is own knowledge of the client, not tested here. A hard timeout on every SSH subprocess is the safe answer.

Practical points: a pipeline on the client that starts the master keeps running until the master exits, because the background master holds the pipe open; start the master with its output sent to `/dev/null`, or with `ssh -fN`. `ssh -O exit <alias>` closes it.

### Takeaway

ufw and fail2ban behave on 26.04 as round 1 describes. New facts: `systemctl is-active ufw` is useless as a check, the status line says `disabled (routed)`, a `limit` block is kept alive by retries, a working shared connection is immune to `ufw limit` and to sshd's penalties, and the fail2ban ban rule also cuts connections that are already established on that port (seen on a login in progress; the client hung instead of failing).

## 5. Updates (phase 2)

State of the fresh image (read before any apt command ran):

- `apt 3.2.2` (package `3.2.2ubuntu0.1`), `dpkg 1.23.7ubuntu1`, `unattended-upgrades 2.12ubuntu9`, `needrestart 3.11-1ubuntu2.26.04.1`, `ubuntu-pro-client 38ubuntu0~26.04`. `apt-key` does not exist. No snaps are installed (`snap list`: `No snaps are installed yet.`).
- Sources: only `/etc/apt/sources.list.d/ubuntu.sources` (deb822, "written by cloud-init on first boot of an instance"): `http://archive.ubuntu.com/ubuntu` with `resolute resolute-updates resolute-backports`, and `http://security.ubuntu.com/ubuntu` with `resolute-security`, components `main universe restricted multiverse`, `Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg`. `/etc/apt/sources.list` is only a comment. The security archive is there (item 1.6: pass).
- `/var/lib/apt/lists` already holds the lists of the image build day (41 MB, `update-success-stamp` dated 2026-12-12).
- `/etc/apt/apt.conf.d/20auto-upgrades`: `Update-Package-Lists "1"`, `Unattended-Upgrade "1"`. `10periodic` adds `Download-Upgradeable-Packages "0"`, `AutocleanInterval "0"`.
- `apt-config dump Unattended-Upgrade`: `Allowed-Origins` = `${distro_id}:${distro_codename}`, `...-security`, `${distro_id}ESMApps:${distro_codename}-apps-security`, `${distro_id}ESM:${distro_codename}-infra-security`; `DevRelease "auto"`. Nothing else is set (no automatic reboot, no removal of unused kernels by option).
- Timers, all enabled: `apt-daily.timer` `OnCalendar=*-*-* 6,18:00`, `RandomizedDelaySec=12h`, `Persistent=true`; `apt-daily-upgrade.timer` `OnCalendar=*-*-* 6:00`, `RandomizedDelaySec=60m`, `Persistent=true`. `unattended-upgrades.service` enabled. Round 1's values are right.
- needrestart: installed. `/etc/apt/apt.conf.d/99needrestart` runs it after every dpkg run (`DPkg::Post-Invoke {"test -x /usr/lib/needrestart/apt-pinvoke && /usr/lib/needrestart/apt-pinvoke -m u || true"; };`). In `needrestart.conf` the line `#$nrconf{restart} = 'i';` is commented out; `conf.d/` holds only a README. `needrestart -b` prints `NEEDRESTART-VER: 3.11`, `NEEDRESTART-KCUR: 7.0.0-48-generic`, `NEEDRESTART-KEXP: 7.0.0-48-generic`, `NEEDRESTART-KSTA: 1`. `needrestart -r l` without a terminal first prints four lines of debconf fallback noise (`debconf: unable to initialize frontend: Dialog` ...).
- `/var/run/reboot-required` does not exist. `apt-mark showhold` is empty.

apt 3.x in scripts (lab artefacts for network access apart):

- `apt-get update`: exit 0, 161 s emulated, classic output (`Fetched 33.8 MB in 38s`, `Reading package lists...`).
- `DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -s -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade`: exit 0, 27 s. Output format as before (`The following NEW packages will be installed:`, `43 upgraded, 8 newly installed, 0 to remove and 0 not upgraded.`). Ten days after the image build the list held a new kernel (`linux-image-7.0.0-56-generic`), `dpkg`, `sudo`, `rust-coreutils`, `curl`, `perl`, `passwd`, `vim` and others. The real upgrade was **not** run (too slow under emulation).
- `apt-get install -y fail2ban python3-systemd` with the same environment: exit 0, no prompt. needrestart ran at the end and printed its summary (`No user sessions are running outdated binaries.` / `No VM guests are running outdated hypervisor (qemu) binaries on this host.`). No reboot flag afterwards.
- `unattended-upgrade --dry-run --debug`: exit 0, but **844 s** emulated (it checks every package and reads each `.deb` for conffile prompts). Useful lines: `Allowed origins are: o=Ubuntu,a=resolute, o=Ubuntu,a=resolute-security, o=UbuntuESMApps,a=resolute-apps-security, o=UbuntuESM,a=resolute-infra-security`, `pkgs that look like they should be upgraded: ...`, `check_conffile_prompt(...)`, `upgrade result: True All upgrades installed`, `InstCount=0 DelCount=0 BrokenCount=0` (dry run). It also printed `Running on the development release` on this 26.04.1 image and went on normally. Its candidate set (`left to upgrade {'rust-coreutils', 'wget', 'patch', 'dpkg', 'curl', 'libcurl4t64', 'login.defs', 'passwd', 'libcurl3t64-gnutls'}` at one point of the log) was smaller than the 43 packages of `full-upgrade`; `resolute-updates` is not among the allowed origins.

### Takeaway

apt 3.2 behaves like apt 2.x for `apt-get` with round 1's options. Everything round 1 says about the default state of unattended-upgrades, the timers and needrestart was confirmed on the image. Round 1 wrote "APT 3.1"; the image has 3.2.2.

### Gaps

- The first real `full-upgrade` and the reboot into a new kernel were not run. needrestart's behaviour when a library that running services use is upgraded was not observed (the test install upgraded nothing that runs).

## 6. System basics (phase 5)

- **Swap (item 5.1): pass.** None on the image. Round 1's commands ran unchanged with the Rust `dd`: `dd if=/dev/zero of=/swapfile bs=1M count=1024 status=none` (22 s emulated), `chmod 600`, `mkswap` (`Setting up swapspace version 1, size = 1024 MiB`), `swapon`, the `grep -q ... || echo '/swapfile none swap sw 0 0' >> /etc/fstab` line. `swapon --show`: `/swapfile file 1024M 0B -1`. `findmnt --verify` exits 0 but is **not silent**: `0 parse errors, 0 errors, 2 warnings` (`[W] non-bind mount source /swapfile is a directory or regular file`, `[W] your fstab has been modified, but systemd still uses the old version; use 'systemctl daemon-reload' to reload`). Check the exit status or the `0 errors` text, and run `systemctl daemon-reload` after editing fstab.
- **zswap:** off (`/sys/module/zswap/parameters/enabled` = `N`, compressor `lzo`, `max_pool_percent` 20). No zram device.
- **journald (item 5.10): pass.** `/var/log/journal` exists on the image (persistent already), 32 MB used. `/etc/systemd/journald.conf.d/` does not exist; the only shipped drop-in is `/usr/lib/systemd/journald.conf.d/syslog.conf` (`ForwardToSyslog=yes`). Round 1's `90-local.conf` plus `systemctl restart systemd-journald` (2 s): `System Journal (...) is 32M, max 300M, 267.9M free.`
- **Time daemon:** `chrony 4.8-2ubuntu1`, active and enabled; `systemd-timesyncd` is not installed. `timedatectl` still works with chrony (`NTP service: active`; `timedatectl show -p NTP --value` = `yes`; `-p NTPSynchronized` works). `timedatectl timesync-status` fails (`Command requires systemd-timesyncd.service, but it is not available`). Configuration: `/etc/chrony/chrony.conf` (`sourcedir /run/chrony-dhcp`, `sourcedir /etc/chrony/sources.d`, `confdir /etc/chrony/conf.d`, `makestep 1 3`, `rtcsync`, `ntsdumpdir /var/lib/chrony`), `/etc/chrony/sources.d/ubuntu-ntp-pools.sources` (`pool 1.ntp.ubuntu.com iburst maxsources 1 nts prefer`, the same for 2, 3 and 4, and `pool ntp-bootstrap.ubuntu.com iburst maxsources 1 nts certset 1`), `/etc/chrony/conf.d/ubuntu-nts.conf`, and two bootstrap certificates. `chronyc -N authdata` shows `Mode NTS` for every source. So NTS is on by default: outbound TCP 4460 and UDP 123 are needed. (No source was reachable in the lab.)
- **kdump:** not on the cloud image. No `crashkernel=` in `/proc/cmdline` (`BOOT_IMAGE=/vmlinuz-7.0.0-48-generic root=LABEL=cloudimg-rootfs ro console=tty1 console=ttyS0`), `/sys/kernel/kexec_crash_size` = `0`, `kdump-tools` not installed, `kdump-config` not found. `free -m` on the 2048 MB machine: total 1961, no memory held back. Round 1's warning (item 5.5) applies to ISO server installs, not to this image.
- **`/tmp`:** tmpfs from `/usr/lib/systemd/system/tmp.mount` (`Options=mode=1777,strictatime,nosuid,nodev,size=50%,nr_inodes=1m`), 981 MB on this machine, mounted `rw,nosuid,nodev,nr_inodes=1048576,inode64,usrquota`. No `noexec`.
- **rsyslog and cron:** both installed, enabled and active (`rsyslog 8.2512.0-1ubuntu4.5`, `cron 3.0pl1-200ubuntu1`), `logrotate` too. `/var/log/auth.log` and `/var/log/syslog` exist. With `LogLevel VERBOSE`, `auth.log` grew to 158 KB in the first 30 minutes of this test.
- **`last` and `lastlog` are gone, and nothing replaces them on the image.** `last`, `lastb`, `lastlog`, `lastlog2` and `wtmpdb` all give `command not found`. Only `who` and `w` exist. `/var/log/wtmp` is still written (1152 bytes), `/var/log/lastlog` is empty. Round 1's `last -n 20` (area 1 item 24) fails on 26.04. Use `journalctl -u ssh | grep Accepted`, or install the `wtmpdb` or `lastlog2` packages (not tested).
- **MOTD on non-interactive SSH:** yes, it runs on fresh connections. `/etc/pam.d/sshd` has `session optional pam_motd.so motd=/run/motd.dynamic`, and `/run/motd.dynamic` was rewritten during a run of purely non-interactive `ssh host cmd` calls (each a fresh connection). Thirteen scripts sit in `/etc/update-motd.d/` (among them `50-landscape-sysinfo`, `50-motd-news`, `90-updates-available`, `91-release-upgrade`). Commands sent through an open shared connection took 0.2 s with or without the scripts (section 4.5). How much of a fresh login's 7 to 13 s is MOTD was not measured.
- **Rust coreutils:** `rust-coreutils 0.10.0-1ubuntu2~26.04.1` through `coreutils-from-uutils`; `gnu-coreutils 9.7` is installed as well, with every tool as `/usr/bin/gnu<name>`. uutils: `install`, `dd`, `sort`, `date`, `ls`, `stat`, `sha256sum`, `base64`, `head`, `tail`, `chmod`, `chown`, `mktemp`, `timeout`, `cat`, `tr`, `cut`, `wc`, `tee`, `ln`, `mkdir`, `printf`, `sleep`. Still GNU: `cp` (`cp (GNU coreutils) 9.7`), `mv` (`/usr/bin/gnumv`), `rm` (`gnurm`), `df` (`gnudf`). `--version` prints `install (uutils coreutils) 0.10.0`. **No difference was hit** in any command of this run: `install -o -g -m`, `install -d`, `dd ... status=none`, `sort`, `ls -l --time-style=...`, `stat -c`, `date +%s`, `date -u`, `paste`, `cut`, `head`, `tail`, `tr`, `wc` all behaved as on GNU. Not exercised: `sort -V`, `date -d`, `numfmt`, `stat --printf`.
- Locale and time zone on the image: `LANG=C.UTF-8`, `Etc/UTC`.

### Takeaway

Round 1's phase 5 commands work on 26.04. Corrections: no kdump on the cloud image, `last`/`lastlog` are absent, `findmnt --verify` prints warnings after a correct swap setup.

## 7. Kernel settings (phase 6)

Before (kernel 7.0.0-48-generic, 2 GB): `tcp_congestion_control = cubic`, `tcp_available_congestion_control = reno cubic`, `default_qdisc = fq_codel`, but the interface runs **`qdisc pfifo_fast 0: root`**. `CONFIG_TCP_CONG_BBR=m`, `CONFIG_NET_SCH_FQ=m`, `CONFIG_DEFAULT_TCP_CONG="cubic"`. `/etc/sysctl.d/` holds only `99-cloudimg-ipv6.conf`; there is no `/etc/sysctl.conf` setting. Ubuntu's files are in `/usr/lib/sysctl.d/` under new names: `10-apparmor.conf`, `10-coredump-debian.conf`, `50-default.conf`, `50-pid-max.conf`, `55-bufferbloat.conf`, `55-console-messages.conf`, `55-ipv6-privacy.conf`, `55-kernel-hardening.conf`, `55-magic-sysrq.conf`, `55-map-count.conf`, `55-network-security.conf`, `55-ptrace.conf`, `55-zeropage.conf`.

- `modprobe tcp_bbr` and `modprobe sch_fq`: exit 0 on kernel 7.0. Afterwards `tcp_available_congestion_control = reno cubic bbr`.
- Round 1's `/etc/modules-load.d/bbr.conf` and `/etc/sysctl.d/99-zz-proxy-network.conf`, then `sysctl --system` (exit 0, no error line): `tcp_congestion_control = bbr`, `default_qdisc = fq`, `tcp_mtu_probing = 1`. `systemd-analyze cat-config sysctl.d` confirms that the `99-zz-` file is read after `50-default.conf` and `55-bufferbloat.conf` (both set `-net.core.default_qdisc = fq_codel`).
- The interface's qdisc did not change at apply time (`pfifo_fast` still), as round 1 says. After a reboot: see section 9.
- **Conntrack:** the `nf_conntrack` sysctls do not exist until the module loads. Right after `modprobe nf_conntrack` on this 2 GB machine: `nf_conntrack_max = 65536`, `nf_conntrack_buckets = 65536`. So on 2 GB round 1's `65536` equals the kernel default; the file only matters on machines with 1 GB or less (not tested here).
- **Security sysctls, real changes only.** `sysctl -a` before and after round 1's `99-zz-hardening.conf` (volatile counters filtered). Changed by the file:
  ```
  net.core.bpf_jit_harden                    0 -> 2
  net.ipv4.conf.all.accept_redirects         1 -> 0     net.ipv4.conf.default.accept_redirects   1 -> 0
  net.ipv6.conf.all.accept_redirects         1 -> 0     net.ipv6.conf.default.accept_redirects   1 -> 0
  net.ipv4.conf.all.secure_redirects         1 -> 0     net.ipv4.conf.default.secure_redirects   1 -> 0
  net.ipv4.conf.all.send_redirects           1 -> 0     net.ipv4.conf.default.send_redirects     1 -> 0
  ```
  Already at the wanted value on the stock image, so no change: `accept_source_route = 0`, `rp_filter = 2` (all, default and the interface), `tcp_syncookies = 1`, `icmp_echo_ignore_broadcasts = 1`, `icmp_ignore_bogus_error_responses = 1`, `kernel.kptr_restrict = 1`, `kernel.dmesg_restrict = 1`, `kernel.unprivileged_bpf_disabled = 2`, `kernel.yama.ptrace_scope = 1`, `fs.protected_hardlinks = 1`, `fs.protected_symlinks = 1`, `fs.protected_fifos = 1`, `fs.protected_regular = 2`. Other stock values: `ip_forward = 0`, `tcp_timestamps = 1`, `kernel.sysrq = 176`, `fs.suid_dumpable = 2`, `kernel.perf_event_paranoid = 4`, `log_martians = 0`.
- **Side effect of `sysctl --system`:** `kernel.core_pattern` changed from `|/usr/share/apport/apport -p%p ...` to `core`. `/usr/lib/sysctl.d/10-coredump-debian.conf` sets `kernel.core_pattern=core`; `apport.service` overrides it at boot; every later `sysctl --system` puts `core` back until apport restarts or the machine reboots. Not harmful for Part A (round 1 wants apport off anyway), but Jerry's drift check must expect it, and `systemctl restart systemd-sysctl` would do the same.

### Takeaway

BBR loads on kernel 7.0 and round 1's three sysctl files apply cleanly. Only twelve values really change (nine from the hardening file, three from the network file). Three things are new: `sysctl --system` resets apport's `core_pattern`; the interface runs `pfifo_fast` whatever `default_qdisc` says (section 9.3); and the redirect lines for `all` and `default` leave the existing interface at 1 (section 9.4, with a tested fix).

## 8. Phase 7 spot checks

- **AppArmor:** `aa-enabled` prints `Yes`, `/sys/module/apparmor/parameters/enabled` is `Y`, `apparmor.service` active and enabled, `apparmor 5.0.2-0ubuntu1~26.04.1`. `aa-status`: 179 profiles loaded, 103 in enforce mode, 2 in complain mode, 74 in "unconfined" mode, 3 processes confined (for example `chronyd`). `aa-status --json` works. `apparmor-utils` is not installed (no `aa-unconfined`, `aa-enforce`).
- **Core dumps:** `kernel.core_pattern` is the apport pipe, `fs.suid_dumpable = 2`, `kernel.core_uses_pid = 1`, `ulimit -Hc` unlimited and `ulimit -Sc` 0. `systemd-coredump` is not installed. `/etc/security/limits.d/10-coredump-debian.conf` exists on the image. `/var/crash` is empty.
- **Apport:** `apport 2.34.1-0ubuntu0.1` installed, `/etc/default/apport` has `enabled=1`, `apport.service` enabled and active (`ExecStart=/usr/share/apport/apport --start`); `apport-autoreport.timer`, `apport-autoreport.path` and `apport-forward.socket` are enabled and inactive. `whoopsie` is not installed.
- **Mount options:** `/dev/shm` is `rw,nosuid,nodev,inode64,usrquota` (no `noexec`). `/tmp` is `rw,nosuid,nodev,...` (no `noexec`). `/run` is `rw,nosuid,nodev,size=401696k,mode=755`. `/` is ext4 `rw,relatime,discard,errors=remount-ro,commit=30`.
- Accounts: only `root` has UID 0; no account has an empty password field.

Round 1's hardening steps for these four items (7.2, 7.3, 7.8) were not applied in this run; only the starting state was recorded.

## 9. Reboot tests and total time

### 9.1 Boot with a new cloud-init instance ID (what a provider "rebuild", restore or migration can cause)

Pre-reboot checks (round 1 area 4 item 20): `findmnt --verify` exit 0, `sshd -t` exit 0. `systemctl is-system-running` said `degraded` with two failed units: `fwupd-refresh.service` (no internet in the lab) and `user@0.service` (left over from the root sessions of the test). Then `systemctl poweroff`, a new seed with the **same user-data as boot (a)** and `instance-id: lab-23-a2`, and a cold start. sshd answered after 153 s; `systemd-analyze`: `6.2s (kernel) + 36.5s (initrd) + 2min 4.6s (userspace)`.

What cloud-init did again (`/var/lib/cloud/instances/` now holds both IDs):

| Thing | Result |
|---|---|
| **SSH host keys** | **All three were regenerated.** ED25519 went from `SHA256:1vlV/g6K...` to `SHA256:Smb510yV...`. A client that pins the key (`StrictHostKeyChecking yes`) now refuses to connect until the admin verifies the new fingerprint on the console. Round 1's item 3.1 (`ssh_deletekeys: false` in `/etc/cloud/cloud.cfg.d/99-local.cfg`) was **not** applied in this run; this is what happens without it. Whether 3.1 prevents it was not tested. |
| **Password login over SSH** | **Did not come back.** `50-cloud-init.conf` still says `PasswordAuthentication yes` (cloud-init log: `No need to restart SSH service, PasswordAuthentication not updated.`), but `sshd -T` says `passwordauthentication no`, `permitrootlogin no`, `allowusers keeper`, `authenticationmethods publickey`. `sshpass ssh root@host` with the provider password: `root@127.0.0.1: Permission denied (publickey).`, exit 255. `00-hardening.conf` wins. **Pass.** |
| **Root's password** | **Unlocked again.** cloud-init log: `cc_set_passwords.py: Changing password for ['root']`. `passwd -S root` went from `L` back to `P`, and a console login as root with the provider password worked again. `passwd -l root` (item 3.17) does not survive a new instance ID when the provider's user-data carries a root password. |
| `/root/.ssh/authorized_keys` | Recreated, empty. |
| `/etc/apt/sources.list.d/ubuntu.sources` | Rewritten to the stock content (the lab's `https://` edit was gone). Never edit that file in place. |
| Admin user, its sudoers file, `authorized_keys`, the sshd drop-ins, ufw rules, fail2ban, swap, sysctl files, hostname | Untouched. |

### 9.2 Round 1's check batch after that boot (area 4 item 20 and area 5 item 5.21)

| Check | Result |
|---|---|
| `cat /proc/sys/kernel/random/boot_id` | new value (`382d82ad-...`, before `1e2f99ed-...`): pass |
| `systemctl is-system-running --wait` | `running`; `systemctl --failed` empty: pass |
| `journalctl --list-boots \| tail -n 3` | two boots listed: persistent journal works |
| `swapon --show --noheadings` | `/swapfile file 1024M 0B -1`: pass |
| `sysctl vm.swappiness` | `60` (item 5.2 was not applied in this run) |
| `timedatectl show -p NTPSynchronized --value` | `no`: lab only (chronyd logs `Could not connect to 185.125.190.122:4460 (1.ntp.ubuntu.com)`; the lab blocks it). The command itself works with chrony. |
| `timedatectl show -p Timezone --value` | `Etc/UTC` |
| `cat /sys/module/zswap/parameters/enabled`, `cat /sys/kernel/kexec_crash_size` | `N`, `0` |
| `ss -tlnp` for 22 (and the lab's 2222) | listening on IPv4 and IPv6 after boot: the socket generator picked up `02-port.conf` at boot. `systemctl is-active ssh ssh.socket`: `active active`. |
| `sysctl -n net.ipv4.tcp_congestion_control net.core.default_qdisc` | `bbr`, `fq`; modules `tcp_bbr`, `sch_fq`, `nf_conntrack` loaded: pass |
| `tc qdisc show dev enp0s2` | **`qdisc pfifo_fast 0: root`: fail against round 1.** See 9.3. |
| `sysctl -n kernel.kptr_restrict net.ipv4.conf.all.accept_redirects`, `bpf_jit_harden`, `nf_conntrack_max` | `1`, `0`, `2`, `65536`: pass |
| `journalctl -b -u systemd-sysctl -u systemd-modules-load \| grep -iE 'fail\|error\|invalid'` | empty: pass |
| `kernel.core_pattern` | the apport pipe again (reset by the reboot, as predicted in section 7) |
| `ufw status verbose` | `Status: active`, same rules, `Default: deny (incoming), allow (outgoing), disabled (routed)`: pass |
| fail2ban | `active`, 0 banned. `table inet f2b-table` is absent until the first ban. |

The batch took 36 s in one SSH call.

### 9.3 Why the interface keeps `pfifo_fast` (new on 26.04)

Boot timeline (`journalctl -b -o short-monotonic`): at 27.8 s the kernel renames `eth0` to `enp0s2`; at 34.2 s **systemd-networkd inside the initrd** logs `enp0s2: Configuring with /run/systemd/network/zzzz-dracut-default.network` and `Link UP`; only at 60.8 s does `systemd-sysctl.service` of the real system finish. The 26.04 image uses a dracut initrd that brings the network up. The interface gets its queue discipline at that moment, before anything in `/etc/sysctl.d` is read. So `net.core.default_qdisc` never reaches the main interface, neither Ubuntu's own `fq_codel` nor round 1's `fq`.

- `tc qdisc replace dev enp0s2 root fq` works on kernel 7.0 (exit 0; `qdisc fq 8001: root refcnt 2 limit 10000p flow_limit 100p buckets 1024 ...`). It does not survive a reboot (see 9.4).
- For `fq` on 26.04, something must run that command at every boot (a oneshot unit ordered after the network, or a networkd setting). Not tested here. BBR itself was active after the reboot without `fq`.

### 9.4 Plain reboot (same instance ID): pass, with two findings

`sudo systemctl reboot`; sshd answered again after 265 s (the host was busier); `systemd-analyze`: `7.2s (kernel) + 45.7s (initrd) + 2min 20.8s (userspace)`.

- New boot ID, `systemctl is-system-running --wait` = `running`, 0 failed units, `cloud-init status` = `done` (no new instance).
- Host key unchanged (`SHA256:Smb510yV...`, the one from 9.1). Root's password state unchanged (`P`).
- `sshd -T`: `permitrootlogin no`, `passwordauthentication no`, `authenticationmethods publickey`. Listeners on 22 and 2222. `ufw status`: active. fail2ban active. Swap on.
- **Finding 1: the qdisc is `pfifo_fast` again.** The manual `tc qdisc replace ... fq` from 9.3 was lost, `default_qdisc = fq` is set, the interface ignores it.
- **Finding 2: round 1's redirect settings do not reach the real interface.** Values as `all / default / enp0s2 / lo` after the reboot:
  ```
  ipv4 accept_redirects:     0 0 1 1
  ipv4 secure_redirects:     0 0 1 1
  ipv4 send_redirects:       0 0 1 1
  ipv6 accept_redirects:     0 0 1 1
  ipv4 accept_source_route:  0 0 0 0
  ipv4 rp_filter:            2 2 2 2
  ```
  `conf.default` only seeds interfaces created later, and the interface exists before `/etc/sysctl.d` is applied. Ubuntu's own `50-default.conf` therefore uses the glob form (`net.ipv4.conf.*.rp_filter = 2`, `net.ipv4.conf.*.accept_source_route = 0`), and a udev rule (`99-systemd.rules`: `systemd-sysctl --prefix=/net/ipv4/conf/$name ...`) applies such lines to each device as it appears. Round 1's file uses the glob only for `rp_filter`. For IPv4 on a host that does not forward, the kernel accepts redirects when `all` **or** the interface value is 1 (own knowledge of the kernel's `ip-sysctl` documentation, not re-read here), so the interface value matters.
- **Fix, tested:** four more lines in `99-zz-hardening.conf`: `net.ipv4.conf.*.accept_redirects = 0`, `net.ipv4.conf.*.secure_redirects = 0`, `net.ipv4.conf.*.send_redirects = 0`, `net.ipv6.conf.*.accept_redirects = 0`. After `sysctl --system` (procps-ng 4.0.4, exit 0) all four columns were `0 0 0 0`. Not re-checked after another reboot (the udev rule should apply them; systemd 259.9).

The machine was then powered off (`systemctl poweroff`; QEMU exited).

### 9.5 Time

All emulated (TCG, 2 vCPU shared with two other machines). A real small VPS is much faster for CPU-bound steps (how much was not measured).

| Step | Wall time |
|---|---|
| Cold boot to first sshd answer | 139 s to 261 s (first boot), 153 s (second boot) |
| One fresh SSH login running `true` | 7 to 13 s |
| Inventory script (one call) | 19 s |
| Admin user, sudoers, authorized_keys (one call) | 31 s |
| `00-hardening.conf`, `sshd -t`, two `sshd -T` (one call) | 11 s; reload 1 s |
| Port change, three steps | 61 s |
| ufw rules and enable (one call) | 60 s, of which `ufw --force enable` 17 s |
| `apt-get update` | 161 s |
| `apt-get install fail2ban python3-systemd` | 170 s |
| Swap file 1 GiB (`dd`) | 22 s |
| sysctl files and `sysctl --system` | under 20 s |
| `unattended-upgrade --dry-run --debug` | 844 s |
| Reboot check batch (one call) | 36 s |
| Console login and one command (expect script) | 17 to 95 s |

The whole run, from the first QEMU start (10:41:45 UTC) to the end of the check batch after the second boot (11:47:05 UTC), took 65 minutes including every experiment (penalty tests, sudo matrix, ssh-audit, two lockouts on purpose). The Part A steps themselves (first contact, phase 3, firewall, fail2ban, swap, journald, sysctl, one reboot with checks) add up to about 15 minutes of emulated time; the first full upgrade is not included because it was not run.

## Not done

- The real `full-upgrade` with a kernel change, and the `reboot-required` flag after it.
- needrestart restarting a running service after a library update.
- Removing `Port 22` after the port move; the rollback timer for a port change; the rollback timer for ufw actually firing.
- Rescue and emergency shell with a locked root password.
- A command through an open shared connection during a fail2ban ban (the ban did cut a login in progress, section 4.5, but the master was closed before its own check). How long a cut client hangs on a real network.
- The cause of the lab's second forwarded SSH port timing out during a limit block or a ban (section 4.4).
- cloud-init's `99-local.cfg` settings from item 3.1 (`ssh_deletekeys: false` and the others) and whether they stop the host key change seen in 9.1.
- Removing the default user `ubuntu` (item 3.18); disabling cloud-init (5.13).
- The cost of the MOTD scripts per SSH call, measured separately.
- Applying the phase 7 items (core dumps off, apport off, `/dev/shm` noexec): only the starting state was recorded.
- A persistent way to get `fq` on the interface on 26.04.
- IPv6 reachability of the firewall rules from outside (the lab forwards IPv4 only).
- A 1 GB machine (conntrack default, memory pressure). All tests ran with 2 GB.
- Xray (topic 8).

## For other topics

- Topic 5 (cloud-init): a new instance ID regenerates host keys, re-applies `chpasswd` (unlocking root) and rewrites `ubuntu.sources`; it does not rewrite an existing `50-cloud-init.conf` whose value already matches.
- Topic 6 (sysctl): on 26.04 the files are `/usr/lib/sysctl.d/55-*.conf` and `10-coredump-debian.conf`; `sysctl --system` resets `kernel.core_pattern`; `default_qdisc` does not reach the main interface because the dracut initrd brings the link up first.
- Topic 14 and 15 (client side): penalty and limit symptoms on the client are `Connection closed by <ip> port <port>` (sshd penalty, MaxStartups) and, for a firewall reject, "Connection refused" on a real network. In `ssh_config` the first value wins: a `Host *` block with `ControlPath none` above the host block switches connection sharing off without any message (section 4.3). A connection cut by a fail2ban ban makes the client hang instead of fail; on an Ubuntu client `BatchMode=yes` sets `ServerAliveInterval 300` by itself (section 4.5).
- Topic 2: `systemctl is-active ufw` is `active` on an untouched image with the firewall off.
