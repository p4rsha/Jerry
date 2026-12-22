# LAB: live rehearsal of Part A on Ubuntu 24.04 (topic 22)

Status: finished. Restart run of 2026-12-22, 10:41 to 12:05 UTC, one guest. The main run (three boots) ended at 11:54 after 73 minutes; one extra test with two more boots followed (section 9f). Block 1 uses the results of the first attempt (06:32 to 06:42 UTC). What was not tested is listed at the end.

Test bed: the official Ubuntu 24.04 cloud image (`noble-server-cloudimg-amd64.img`, build of December 2026, Ubuntu 24.04.5, kernel 6.8.0-155-generic, OpenSSH 9.6p1-3ubuntu13.20, cloud-init 26.2-0ubuntu1~24.04.3, systemd 255.4-1ubuntu8.19) booted in QEMU 8.2.2 **without KVM** (TCG emulation, 2 vCPU, 2 GB RAM, NoCloud seed disk, user-mode network). All timings are **emulated** and much slower than a real VPS (no factor was measured); ratios between steps are still useful. Evidence label for everything below: **lab-tested** unless a line says otherwise. Lab artefacts (never part of Part A): the NoCloud seed, the port forward `127.0.0.1:2224 -> guest:22`, and for package work an HTTPS proxy, a lab CA and `https://` apt sources.

## Summary for the report

Round 1's phases 1 to 7 were carried out for real on the Ubuntu 24.04 cloud image, over SSH, starting like a new customer with a root password. The order and almost every command work as written. Followed in order, nothing in round 1's phase 3 locks the admin out.

- **First contact.** Only sshd listens (socket-activated, port 22). The console prints the host key fingerprints; they match `ssh-keyscan`. apt is not locked after first boot. Before cloud-init is done, SSH answers "connection reset" and then "Permission denied": retry, then run `cloud-init status --wait`.
- **SSH lockdown.** `useradd`, the sudoers file checked with `visudo -cf`, `authorized_keys`, `00-hardening.conf` and the 9.x crypto drop-in all pass. The lowest-numbered drop-in wins; a `99-` name would leave cloud-init's `PasswordAuthentication yes` in force. `systemctl reload ssh` refuses a broken config by itself, keeps open sessions and applies to new connections at once. A refusal reads `<user>@<host>: Permission denied (publickey).`, exit status 255.
- **Never `systemctl restart ssh` on a config change.** With a broken file it ends with no listener at all and `ssh.socket` in a failed state.
- **Port change.** `sshd -t && systemctl daemon-reload && systemctl restart ssh.socket`. Without `daemon-reload` the port does not move although `sshd -T` shows it. Check with `ss`.
- **Rollback timer.** It fires when left alone and `systemctl stop <unit>.timer` cancels it. But every `systemctl daemon-reload` restarts an `--on-active` countdown. An `--on-calendar` deadline does not move.
- **A new cloud-init instance ID** rewrites `50-cloud-init.conf` to `PasswordAuthentication yes`, unlocks root with the provider's password and recreates the default user with passwordless sudo. `00-hardening.conf` still wins, so SSH stays key-only and admin-only. Host keys and host name stay with `ssh_deletekeys: false` and `preserve_hostname: true`. With `/etc/cloud/cloud-init.disabled` none of it happens.
- **Firewall.** `ufw --force enable` does not cut the session. `ufw limit` rejects the 6th to 10th of ten fresh connections and nothing over a shared connection. fail2ban with round 1's jail bans after five failures; the ban also freezes open sessions from that address. The recidive and `nftables.service` warnings are true.
- **Updates.** unattended-upgrades is on; a dry run listed 35 security updates for a one-week-old image and skipped a kernel that was only in `noble-updates`. needrestart needs no setting. The full upgrade set the reboot flag.
- **Basics and kernel.** Time zone, locale, persistent journal, time sync and "no kdump" are already right. BBR works; fq reaches the interface after a reboot; the conntrack file order works at boot.

What must change in round 1: the checklist's upgrade command lacks `-y`; root lock and default-user removal are undone by cloud-init on a new instance; the redirect sysctls need `*` globs to reach an existing interface (IPv6 never gets them otherwise); ssh-audit exits 2 with round 1's own crypto list; every SSH session runs the MOTD scripts, which cost more than half of a fresh connection.

All timings are emulated. The whole run took 73 minutes; the steps Jerry would run once took about 28.

## Corrections to round 1

- Round 1 (00-checklist.md, item 2.1) said: `DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -o Dpkg::Options::=--force-confold full-upgrade` | Correct: without `-y` apt prints `Do you want to continue? [Y/n] Abort.` and exits 1 when stdin is at end-of-file, and waits forever when stdin is open. Use the area-file form with `-y` (and `--force-confdef`). | Source: lab-tested, section 5.
- Round 1 (00-checklist.md, item 3.3; 01-access-ssh.md item 8) said: don't call the user `admin` because sudoers grants `%admin` | Correct: true (`%admin ALL=(ALL) ALL` is in `/etc/sudoers`), and the command also fails outright: `useradd: group admin exists - if you want to add this user to that group, use -g.`, exit 9. | Source: lab-tested, section 2a; `/home/user/lab/ubuntu-defaults/noble/rootfs/etc/sudoers`.
- Round 1 (00-checklist.md, item 3.10; 01-access-ssh.md item 15) said: neutralise `50-cloud-init.conf` with `sed`, and set `ssh_pwauth: false` in `/etc/cloud/cloud.cfg.d/` | Correct: both are undone on a new instance ID when the provider's user-data has `ssh_pwauth: true`; the file is rewritten to `PasswordAuthentication yes`. Only `00-hardening.conf` holds. Treat 3.10 as cosmetic. | Source: lab-tested, section 2k.
- Round 1 (00-checklist.md, items 3.17 and 3.18) said: lock root's password and remove the default user, once | Correct: on a new instance ID cloud-init unlocks root (provider `chpasswd`), recreates `ubuntu` and `/etc/sudoers.d/90-cloud-init-users`. These two need a recurring check, or cloud-init must be disabled after setup (5.13): with `/etc/cloud/cloud-init.disabled` in place a further new instance ID changed nothing. | Source: lab-tested, sections 2k and 9f.
- Round 1 (01-access-ssh.md, item 22) said: "A locked password cannot be guessed on the console either." | Correct: true for the login prompt (`Login incorrect`), but with root locked `sulogin` (the program behind rescue and emergency mode) gives a root shell after Enter, with no password. | Source: lab-tested, section 2h.
- Round 1 (00-checklist.md, item 3.11) said: never reload after a failed `sshd -t` | Correct: still good practice, but on Ubuntu 24.04 `systemctl reload ssh` runs `sshd -t` itself (`ExecReload=/usr/sbin/sshd -t`), fails with exit 1 and keeps the old config. The dangerous verb is `restart`. | Source: lab-tested, section 2d.
- Round 1 (01-access-ssh.md, item 20) said: use the plain ssh-audit run as the gate | Correct: with round 1's own 9.x list ssh-audit 3.9.0 still exits 2 (two warnings about `curve25519-sha256` not being post-quantum). Gate on "no `[fail]` line" (exit status below 3), not on exit 0. | Source: lab-tested, section 2g.
- Round 1 (02-firewall-bruteforce.md, F10 sample output) said: `Default: deny (incoming), allow (outgoing), deny (routed)` | Correct: `Default: deny (incoming), allow (outgoing), disabled (routed)` while IP forwarding is off. | Source: lab-tested, section 4a.
- Round 1 (04-system-basics.md, item 2) said: `findmnt --verify` "must show no errors" | Correct: it returns 0 and prints `0 parse errors, 0 errors, 2 warnings` (swap file source is a regular file; fstab changed without `systemctl daemon-reload`). Test the exit status. | Source: lab-tested, section 6.
- Round 1 (00-checklist.md, item 5.14; 04-system-basics.md item 17) lists "MOTD noise off" as optional and gives the news-off commands | Correct: it is also a speed item. `pam_motd` runs every script in `/etc/update-motd.d` at every SSH session, also for `ssh <alias> true`. The news-off commands did not change the connection time; taking the execute bit off all scripts cut a fresh connection from 5 to 9 s down to 2.5 s (emulated). Connection sharing avoids the cost altogether (0.2 s per command). | Source: lab-tested, sections 6 and 9c.
- Round 1 (05-network-xray-runtime.md, 5.08; checklist 6.5) said: the file sets "no redirects, no source routing" | Correct: after `sysctl --system` only the `all` and `default` keys change. The existing interface keeps `accept_redirects=1`, `send_redirects=1`, `secure_redirects=1`, `accept_source_route=1` until a reboot, and `net.ipv6.conf.<if>.accept_redirects` stays 1 even after a reboot. Written with a glob (`net.ipv4.conf.*.accept_redirects = 0`, `net.ipv6.conf.*.accept_redirects = 0`, and so on) they apply at once. 13 of the 24 lines are already the 24.04 default. | Source: lab-tested, sections 7 and 9.
- Round 1 (07-baselines-tools.md, core dumps) said: `fs.suid_dumpable=2` comes from systemd-coredump when installed | Correct: on 24.04 it is already 2 without systemd-coredump (apport writes it: `/usr/share/apport/apport` line 700), and the core pattern is an apport pipe. | Source: lab-tested, section 8.
- Round 1 (00-checklist.md, item 7.5) lists `rds`, `atm`, `can` | Correct: harmless but inert on the 24.04 cloud kernel; only `dccp`, `sctp`, `tipc` exist without `linux-modules-extra`. | Source: lab-tested, section 8; also lab-tested (topic 21 notes).
- Round 1 (00-checklist.md, item 3.8; 01-access-ssh.md item 13; 02-firewall-bruteforce.md F2) said: `systemd-run --on-active=5min …` undoes the change after five minutes | Correct: it does, but the countdown starts again at every `systemctl daemon-reload` (round 1's own port-change sequence has one, and package installs run it): a 150 s timer fired after 247 s. For a fixed deadline use `--on-calendar="<absolute time> UTC" --timer-property=AccuracySec=1s`. The sshd rollback script should also run `systemctl reset-failed ssh.service ssh.socket; systemctl restart ssh.socket; systemctl start ssh.service`, because a reload cannot revive a failed socket. | Source: lab-tested, section 3.
- Round 1 (02-firewall-bruteforce.md, F10) said: after enabling, check `ENABLED=yes` and `systemctl is-enabled ufw` | Correct: these (and `systemctl is-active ufw`) stay true when another tool flushes the rules. Check `ufw status` (`Status: active`) or the rule count. | Source: lab-tested, section 9c.
- Round 1 (00-checklist.md, item 7.8) lists `/dev/shm` with `nosuid,nodev,noexec` | Detail to add (the area file's own method was not re-read): `nosuid,nodev` are already there; a live remount adds `noexec` but it is gone after a reboot, so the step needs an `/etc/fstab` line. | Source: lab-tested, sections 8 and 9b.

Round-1 claims that were marked unverified or "own knowledge" and are now confirmed on 24.04 (lab-tested):
- Starting `nftables.service` next to ufw flushes the ufw and fail2ban rules (02 F13, checklist 4.2).
- `nf_conntrack` in `modules-load.d` plus the value in `sysctl.d` is applied in the right order at boot (05 5.07).
- `/var/run/reboot-required` and `.pkgs` appear after a kernel upgrade and vanish after the reboot (03 item 11).
- sshd takes the first value it reads; `00-` beats `50-cloud-init.conf`; `60-cloudimg-settings.conf` exists with `PasswordAuthentication no` (01 items 14, 15).
- cloud-init writes `PasswordAuthentication yes` to `50-cloud-init.conf` when `ssh_pwauth: true`, and again on a new instance ID (01 item 15).
- User-data overrides `/etc/cloud/cloud.cfg.d/` for the same key (01 item 15).
- The `systemd-run --on-active` rollback and its cancel (01 item 13, 02 F2).
- Port change on 24.04 needs `daemon-reload` plus `restart ssh.socket`; `reload` alone or `restart ssh.socket` alone does nothing (01 item 21).
- `passwd -l root` shows `L`; root sessions that are already open are unaffected (01 item 22).
- `ufw limit` = 6th new connection in 30 s, reject, log tag `[UFW LIMIT BLOCK]`; ufw sits on `iptables-nft` (02 F8, F13).
- Noble's fail2ban sets `backend = systemd` for all jails, so recidive needs `backend = auto` (02 F22).
- The qdisc changes only after a reboot (05 5.03). `nf_conntrack_max` is 65536 on 2 GB (05 5.07).
- needrestart is automatic in non-interactive mode on 24.04 (checklist 2.9), on the standard image.
- SSH forwards the client's locale and it changes output (checklist 5.9).

## Checklist rows

1.1 | First login as root with the provider password | must | once | human | nothing | lab-tested | Works after cloud-init is done; before that SSH answers reset or "Permission denied". Wait with `cloud-init status --wait`.
1.2 | Verify and pin the host key | must | once | human | value: `known_hosts` line | lab-tested | Console prints `BEGIN SSH HOST KEY FINGERPRINTS`; it matched `ssh-keyscan`.
1.4 | Read-only inventory | must | once | script | command | lab-tested | Round 1's batch runs clean as root; output in section 1.
NEW | Wait for cloud-init and for the apt lock before the first change | must | once | script | command: `cloud-init status --wait`, apt `-o DPkg::Lock::Timeout=…` | lab-tested (the cloud-init wait); own knowledge (the lock option) | apt was free at first boot here; the wait is for providers that install packages.
2.1 | First full upgrade, non-interactive | must | once | script | command (with `-y`) | lab-tested | Checklist form without `-y` aborts. With `-y`: exit 0, 722 s emulated (section 9a).
2.3 | unattended-upgrades on | must | ongoing | built-in | nothing | lab-tested | Already on; origins are release, security, ESM.
2.4 | Decide on `noble-updates` as an origin | rec | once | human | file: `52unattended-upgrades-local` | lab-tested | A kernel that is only in `-updates` is not installed by default.
2.9 | needrestart | must | ongoing | built-in | nothing | lab-tested | Silent and automatic in a non-interactive install on the standard image.
3.1 | cloud-init settings in `cloud.cfg.d/99-local.cfg` | must | once | built-in | file | lab-tested | `ssh_deletekeys: false` and `preserve_hostname: true` held on a new instance; `ssh_pwauth: false` lost to user-data.
3.3 | Admin user | must | once | script | command | lab-tested | `useradd --create-home --shell /bin/bash --user-group --groups sudo <name>`; `admin` fails (group exists).
3.4 | Sudo rule checked with `visudo -cf` | must | once | script | file | lab-tested | A bad file gives exit 1 and nothing is installed.
3.5 | `authorized_keys` 700/600 | must | once | script | file | lab-tested | Home is `drwxr-x---` by default.
3.7 | Fresh-session test plus console login | must | once | human | command | lab-tested | `ssh -o ControlPath=none -o BatchMode=yes <alias> 'sudo -n true'`.
3.8 | Rollback timer | rec | ongoing | script | command | lab-tested | Fires after 2 min 3 s; `systemctl stop <unit>.timer` cancels; same name twice fails with exit 1.
3.9 | `00-hardening.conf` | must | once | built-in | file | lab-tested | Wins before and after a new cloud-init instance. A `99-` name loses `PasswordAuthentication`.
3.10 | Neutralise `50-cloud-init.conf` | opt | once | script | command | lab-tested | Cosmetic: cloud-init rewrites the file on a new instance.
3.11 | `sshd -t`, `sshd -T`, `systemctl reload ssh` | must | ongoing | script | command | lab-tested | Reload refuses a broken config; sessions survive; new connections get the new config.
3.12 | Negative tests | must | once | script | command | lab-tested | Assert the text `Permission denied (publickey).`; exit 255 alone is ambiguous.
3.13 | Crypto drop-in for 9.x | rec | once | built-in | file | lab-tested | `sshd -t` accepts it on 9.6; the 10.x list fails there.
3.15 | ssh-audit | rec | ongoing | script | command | lab-tested | 6 fails before, 0 after; exit 2 remains (warnings).
3.16 | Move the SSH port | opt | once | script | file + command | lab-tested | `sshd -t && systemctl daemon-reload && systemctl restart ssh.socket`; verify with `ss`, not `sshd -T`.
3.17 | Lock root's password | rec | ongoing | script | command | lab-tested | cloud-init unlocks it on a new instance; `sulogin` then needs no password.
3.18 | Remove the default user | rec | ongoing | script | command | lab-tested | cloud-init recreates it on a new instance.
NEW | Drift check after any provider restore or migration: root locked, default user absent, `sshd -T` values | rec | ongoing | script | command | lab-tested | Or disable cloud-init after setup (5.13).
5.13 | Disable cloud-init after setup (`touch /etc/cloud/cloud-init.disabled`) | rec | once | built-in | command | lab-tested | A new instance ID then changed nothing: root stayed locked, no default user, network and SSH came up. The provider panel's password reset and key injection stop working too (not tested).
4.4 | ufw defaults | must | once | built-in | command | lab-tested | Status line says `disabled (routed)`.
4.6 | `ufw allow <ssh port>/tcp` before enabling | must | once | built-in | command | lab-tested | v6 twin is added by itself.
4.8 | `ufw --force enable` under the rollback timer | must | once | script | command | lab-tested | Session survived; 20.8 s emulated; active after reboot.
4.9 | `ufw limit` on SSH | opt | once | built-in | command | lab-tested | 5 of 10 fresh connections fail; 0 of 10 over a shared connection.
4.10 | ufw logging low | rec | once | built-in | nothing | lab-tested | Default. Lines go to the kernel journal and to three rsyslog files.
4.15 | fail2ban sshd jail, `backend = systemd` | rec | once | built-in | file | lab-tested | Already the package default on noble; bans after 5 failures within seconds.
4.16 | `nftables[type=multiport]` | rec | once | built-in | file | lab-tested | Only the SSH port is cut; open sessions from the banned address freeze too.
4.18 | Unban | rec | ongoing | human | command: `fail2ban-client unban <ip>` | lab-tested | Prints `1`; frozen sessions recover.
4.19 | Recidive with `backend = auto` | opt | once | built-in | file | lab-tested | Without it the jail watches the journal and never counts.
5.1 | Swap file | rec on 2 GB | once | built-in | command + fstab line | lab-tested | `dd` 1 GiB took 31 s emulated; `findmnt --verify` prints two warnings.
5.6 | Time sync | must | ongoing | built-in | nothing | lab-tested | timesyncd active by default.
5.7 | Time zone UTC | rec | once | built-in | nothing | lab-tested | Already `Etc/UTC`.
5.8 | Host name and `/etc/hosts` | rec | once | built-in | command | lab-tested | Survives a new instance with `preserve_hostname: true`.
5.9 | Locale; `LC_ALL=C` prefix | rec | once | built-in | nothing | lab-tested | Already `C.UTF-8`; forwarded `LC_*` values still arrive.
5.10 | journald drop-in | rec | once | built-in | file | lab-tested | Journal is already persistent; the drop-in adds the 300M cap.
5.14 | MOTD | opt | once | built-in | command | lab-tested | Scripts run at every SSH session; news-off gave no speed-up.
6.1 | BBR and fq | rec | once | built-in | files | lab-tested | fq on the interface only after a reboot.
6.3 | Conntrack maximum | opt on 2 GB | once | built-in | files | lab-tested | Default is already 65536 on 2 GB.
6.5 | Security sysctls | rec | once | built-in | file | lab-tested | Use `*` globs for the redirect and source-route keys; 13 of 24 lines are already default.
7.1 | AppArmor | must | ongoing | built-in | nothing | lab-tested | 117 profiles loaded, 23 enforcing.
7.2 | Core dumps off | rec | once | script | files | lab-tested | `fs.suid_dumpable` is 2 by default (apport).
7.3 | Apport off | rec | once | script | command | lab-tested | Core pattern falls back to `core`.
7.5 | Module blacklist | rec | once | script | file | lab-tested | `modprobe sctp` then fails with exit 1.
7.8 | `/dev/shm` noexec | rec | once | script | fstab line | lab-tested | A live remount works but is not persistent.
NEW | Apply sshd changes with `reload` (or the socket sequence for a port); never `systemctl restart ssh` | must | ongoing | script | command | lab-tested | A restart with a broken file ends with no listener and a failed `ssh.socket`.
NEW | Rollback with a fixed deadline (`systemd-run --on-calendar=… --timer-property=AccuracySec=1s`) and a repair script | rec | ongoing | script | command + file | lab-tested | `--on-active` restarts its countdown on every `daemon-reload`.
NEW | Connection sharing for all of Jerry's commands | rec | ongoing | built-in | file: ssh client config | lab-tested | 0.2 s per command against 2.5 to 12 s fresh (emulated); avoids `ufw limit` and repeated MOTD runs. Test sshd changes with `ControlPath=none`.
NEW | Remove the execute bit from slow `/etc/update-motd.d` scripts | opt | once | script | command | lab-tested | They run at every SSH session: 2.5 s against 5 to 9 s per fresh connection (emulated).
NEW | Reboot-pending check: `[ -f /var/run/reboot-required ] && cat /var/run/reboot-required.pkgs` | rec | ongoing | script | command | lab-tested | Set by the kernel upgrade, cleared by the reboot.
4.2 | One firewall manager only | must | once | human | nothing | lab-tested | `systemctl start nftables` emptied the ufw and fail2ban tables; `ufw reload` and a fail2ban restart repair it.
NEW | Firewall health check by `ufw status`, not by unit state | must | ongoing | script | command | lab-tested | `systemctl is-active ufw` stayed `active` with all rules gone.

## 1. First contact (two boot variants)

### Takeaway
A fresh 24.04 cloud image exposes only sshd (socket-activated, port 22, both address families). apt was not locked at first contact. With a provider-style root password, SSH answers "Permission denied" for a while before cloud-init has finished: wait for `cloud-init status --wait` before judging the password.

### Findings (lab-tested, first attempt of this topic, 2026-12-22 06:32 to 06:42 UTC; files `out-A-firstcontact.txt`, `out-B-firstcontact.txt`, `serial-A.log`, `serial-B.log`)

Variant A imitates a budget provider. Its user-data: `ssh_pwauth: true`, `disable_root: false`, a `chpasswd` entry for root (`type: text`, `expire: false`), and a `runcmd` that sets `PermitRootLogin yes` in `/etc/ssh/sshd_config` and reloads ssh. Variant B injects one key for the default user (`ssh_authorized_keys:`).

| Measure (seconds after power-on, emulated) | A: root password | B: key for `ubuntu` |
| --- | --- | --- |
| SSH port answers but resets the connection (`kex_exchange_identification: read: Connection reset by peer`) | 98 to 116 | not logged |
| SSH up, login refused (`root@127.0.0.1: Permission denied (publickey,password).`) | 134 to 149 | - |
| First successful login | 156 | 194 |
| `cloud-init status --wait` returns (`status: done`, exit 0) | 177 | 209 |
| `systemd-analyze` total | 2 min 29 s | 3 min 17 s |

- The console (serial log, the "provider web console") prints the host key fingerprints once, from cloud-init, about 147 s after power-on:
  ```
  <14>Dec 22 06:41:17 cloud-init: -----BEGIN SSH HOST KEY FINGERPRINTS-----
  <14>Dec 22 06:41:17 cloud-init: 256 SHA256:x1su...OFFc root@lab22a (ECDSA)
  <14>Dec 22 06:41:17 cloud-init: 256 SHA256:c/lT...ksj0 root@lab22a (ED25519)
  <14>Dec 22 06:41:18 cloud-init: 3072 SHA256:GQs7...gIEs root@lab22a (RSA)
  <14>Dec 22 06:41:18 cloud-init: -----END SSH HOST KEY FINGERPRINTS-----
  ```
  It is followed by a `-----BEGIN SSH HOST KEY KEYS-----` block with the three public keys in `known_hosts` form. The ED25519 line of that block was identical to what `ssh-keyscan -p 2224 -t ed25519 127.0.0.1` returned, and the fingerprints matched `ssh-keygen -lf /etc/ssh/ssh_host_*_key.pub` inside the guest. Round 1 item 1.2 (compare console and keyscan) works as written: **pass**. The login prompt appears before these lines, so they scroll past it; a human has to scroll up in the web console.
- apt locks right after boot: all four lock files were free in both variants at 206 s uptime (`fcntl` probe on `/var/lib/dpkg/lock-frontend`, `/var/lib/dpkg/lock`, `/var/lib/apt/lists/lock`, `/var/cache/apt/archives/lock`). The only apt-related process was `unattended-upgrade-shutdown --wait-for-signal` (the idle helper of `unattended-upgrades.service`; it holds no lock). `apt-daily.timer` was due 15 to 19 h later and `apt-daily-upgrade.timer` about 23 h later. So with this image nothing runs apt at first boot unless the provider's user-data asks for packages. `update-notifier-download.timer` fires about 5 min after boot.
- Listeners (`ss -H -tulpn`), same in both variants: `0.0.0.0:22` and `[::]:22` (held by both `sshd` and `systemd` pid 1, which is socket activation), `systemd-resolved` on `127.0.0.53:53` and `127.0.0.54:53` (loopback only), `systemd-networkd` DHCP client on UDP 68. Nothing else.
- SSH units: `systemctl is-enabled ssh.socket ssh.service` prints `enabled disabled`; both are `active` once the first connection came in. The packaged `ssh.socket` has `ListenStream=0.0.0.0:22`, `ListenStream=[::]:22`, `BindIPv6Only=ipv6-only`, `Accept=no`, `FreeBind=yes`. With the default port there is no generator drop-in (`/run/systemd/generator/ssh.socket.d/` does not exist).
- `sshd_config`: the `Include /etc/ssh/sshd_config.d/*.conf` line is the first active line (line 12). Other active lines: `KbdInteractiveAuthentication no`, `UsePAM yes`, `X11Forwarding yes`, `PrintMotd no`, `AcceptEnv LANG LC_*`, `Subsystem sftp`.
- Drop-ins: variant B has only `60-cloudimg-settings.conf` (`PasswordAuthentication no`, mode 644). There is **no** `50-cloud-init.conf` unless user-data sets `ssh_pwauth`. Variant A has `50-cloud-init.conf` (mode 600, `PasswordAuthentication yes`) next to `60-cloudimg-settings.conf`, and `sshd -T` says `passwordauthentication yes`: the lower number wins. Round 1's "first value wins": **pass**.
- `sshd -T` defaults on 9.6p1: `permitrootlogin without-password`, `maxauthtries 6`, `logingracetime 120`, `x11forwarding yes`, `loglevel INFO`, `maxstartups 10:30:100`, host keys RSA + ECDSA + ED25519, KEX list starts with `sntrup761x25519-sha512@openssh.com` and still holds `diffie-hellman-group14-sha256`, MACs still hold `hmac-sha1` and `umac-64`. There is no `persourcepenalties` line (9.6 does not have it).
- Accounts: `ubuntu` (uid 1000, group `sudo`), `/etc/sudoers.d/90-cloud-init-users` = `ubuntu ALL=(ALL) NOPASSWD:ALL`. `passwd -S ubuntu` is `L` (locked) in both variants. `passwd -S root` is `L` in B and `P` in A. A group `admin` (gid 110) exists and is empty. In B, root's `authorized_keys` holds the injected key behind a forced command (`echo 'Please login as the user "ubuntu" rather than the user "root".';echo;sleep 10;exit 142`). In A nobody has an `authorized_keys` file, so the default user cannot log in at all: root with the password is the only way in.
- Firewall: `ufw status verbose` prints `Status: inactive`; `/etc/ufw/ufw.conf` has `ENABLED=no`, `LOGLEVEL=low`; `/etc/default/ufw` has `IPV6=yes`. `systemctl is-enabled ufw nftables netfilter-persistent firewalld` prints `enabled disabled not-found not-found` (the ufw unit is enabled although the firewall is off). `nft list ruleset` is empty. The iptables alternative is `/usr/sbin/iptables-nft`.
- Memory and disk: 1966 MB RAM, about 300 MB used, no swap. `/` is ext4 and was grown to the 20 GB disk at first boot (1.6 GB used). `/boot` is a separate 881 MB ext4 partition, `/boot/efi` 105 MB vfat. `/tmp` is not a mount (a directory on `/`). `/dev/shm` is `tmpfs rw,nosuid,nodev,inode64` (no `noexec`). `/proc/cmdline` has no `crashkernel=`, `/sys/kernel/kexec_crash_size` is `0`, `kdump-tools` is not installed. `fail2ban` is not installed.
- Host name: taken from the seed (`lab22a`). `/etc/hosts` has no `127.0.1.1` line. `cloud.cfg` has `disable_root: true` and `preserve_hostname: false`.
- `cloud-init status --long`: `status: done`, `boot_status_code: enabled-by-generator`, `detail: DataSourceNoCloud [seed=/dev/vdb]`, no errors. `systemctl is-system-running`: `running`, no failed units.

### Inferences
- Jerry's first-contact probe should treat "connection reset" and an early "Permission denied" as "not ready yet" and retry for a few minutes, then run `cloud-init status --wait` before anything else.
- An apt lock at first contact is not the normal case on this image, but a provider whose user-data installs packages (or a first boot more than a day after image build with a network) can still hold it. A lock wait (`-o DPkg::Lock::Timeout=<seconds>`) stays the right default.

### Gaps
- Real providers were not tested. A real datasource (not NoCloud) can add vendor-data that changes users, keys and sshd settings.

## 2. Lockout-critical SSH steps (phase 3)

Run on variant A (root password, password login on), second boot of this topic at 10:41 UTC. Root password login worked 215 s after power-on, `cloud-init status --wait` returned at 242 s (emulated, three guests on 4 cores). A fresh password login took 15 s right after boot and 3 to 9 s later; a command over an already open (multiplexed) connection took 0.2 s.

### Takeaway
Round 1's phase 3 commands work as written on 24.04. `00-hardening.conf` wins, a `99-` name would lose `PasswordAuthentication` to cloud-init's file. `systemctl reload ssh` is safe: it refuses a broken config, keeps open sessions and gives new connections the new config at once.

### Findings (lab-tested)

**2a. Admin user, sudoers, keys (round 1 items 3.3, 3.4, 3.5): pass.** Commands exactly as in `01-access-ssh.md` items 8 to 10, sent as root over SSH (`ssh <alias> 'bash -s' < script`), 4.2 s in total:
```
useradd --create-home --shell /bin/bash --user-group --groups sudo keeper     # rc=0
chpasswd <<< "keeper:<password>"                                              # rc=0 (needs bash: root's shell is bash)
id keeper        -> uid=1001(keeper) gid=1001(keeper) groups=1001(keeper),27(sudo)
visudo -cf /root/sudoers-keeper && install -o root -g root -m 0440 ... /etc/sudoers.d/90-keeper && visudo -c
                 -> /root/sudoers-keeper: parsed OK ... /etc/sudoers.d/90-keeper: parsed OK   (rc=0)
install -d -m 0700 -o keeper -g keeper /home/keeper/.ssh ; authorized_keys 0600 ; chmod go-w /home/keeper
ls -ld           -> drwxr-x--- keeper keeper /home/keeper ; drwx------ .ssh ; -rw------- authorized_keys
```
- The name `admin` fails for a different reason than round 1 gives: `useradd: group admin exists - if you want to add this user to that group, use -g.` (rc=9). The image ships an empty group `admin` (gid 110).
- A broken sudoers file is caught: `visudo -cf` prints `/root/sudoers-bad:1:31: syntax error` and returns 1, so the `&&` chain installs nothing.
- Fresh-session test (item 3.7), from the "laptop": `ssh -o ControlPath=none -o BatchMode=yes <alias> 'id; sudo -n true && echo SUDO_OK'` printed `uid=1001(keeper) ... SUDO_OK`, exit 0. Console login as `keeper` with the password worked, `sudo -n true` worked there too.

**2b. `00-hardening.conf` (item 3.9): pass.** File content exactly as round 1 item 14, written with `cat >` (mode 644). `sshd -t` returned 0. Real changes in `sshd -T` (sorted diff, before -> after), nothing else changed:
```
allowagentforwarding yes -> no        allowstreamlocalforwarding yes -> no    allowtcpforwarding yes -> no
authenticationmethods any -> publickey          (new) allowusers keeper
clientalivecountmax 3 -> 2            clientaliveinterval 0 -> 300            debianbanner yes -> no
logingracetime 120 -> 30              loglevel INFO -> VERBOSE                maxauthtries 6 -> 3
passwordauthentication yes -> no      permitrootlogin yes -> no               x11forwarding yes -> no
```
`PermitTunnel`, `GatewayPorts`, `PermitUserEnvironment`, `PermitEmptyPasswords`, `PubkeyAuthentication` and `KbdInteractiveAuthentication` in the file change nothing: they equal the defaults.

**2c. Which file wins.** Tested with `sshd -T` after renaming the file (no reload needed for this):

| Files present | `passwordauthentication` | `permitrootlogin` |
| --- | --- | --- |
| `50-cloud-init.conf` (yes) + `60-cloudimg-settings.conf` (no), main file has `PermitRootLogin yes` below the Include | yes | yes |
| plus `00-hardening.conf` | **no** | **no** |
| plus the same content as `99-hardening.conf` | **yes** (50 wins) | no (a drop-in still beats the main file, because `Include` is the first line) |

So: lowest number wins, `00-` is right, and a `99-` file silently leaves password login to cloud-init's file. With `99-`, `authenticationmethods publickey` and `allowusers keeper` still came from the file, because no earlier file sets them.

**2d. `sshd -t` on a bad file.** Exit status 255 each time, message on stderr:
```
PermitRootLogin maybe      -> /etc/ssh/sshd_config.d/zz-bad.conf line 1: unsupported option "maybe".
NoSuchKeyword yes          -> ...zz-bad.conf: line 1: Bad configuration option: NoSuchKeyword
                              ...zz-bad.conf: terminating, 1 bad configuration options
KexAlgorithms mlkem768x25519-sha256,curve25519-sha256
                           -> Unsupported KEX algorithm "mlkem768x25519-sha256"
                              ...zz-bad.conf line 1: Bad SSH2 KexAlgorithms 'mlkem768x25519-sha256,curve25519-sha256'.
AllowUsers                 -> ...zz-bad.conf line 1: no argument after keyword "AllowUsers"
```
`systemctl reload ssh` with a bad file present: `Job for ssh.service failed.`, exit 1, `systemctl is-active ssh` still `active`, the old config stays in use. Reason: the unit has `ExecReload=/usr/sbin/sshd -t` before `ExecReload=/bin/kill -HUP $MAINPID` (and `ExecStartPre=/usr/sbin/sshd -t`, `KillMode=process`, `Restart=on-failure`, `RestartPreventExitStatus=255`). So on Ubuntu a reload cannot apply a file that `sshd -t` rejects. A *restart* is the dangerous one (not tested here: `ExecStartPre` would fail and leave no listener process).

**2e. Reload with `ssh.socket` (item 3.11): pass.** `sudo sshd -t && sudo systemctl reload ssh` returned 0 in about 2 s. Journal: `sshd[976]: Received SIGHUP; restarting.` then `Server listening on 0.0.0.0 port 22.` and `Server listening on :: port 22.` The same PID 976 keeps running.
- Open sessions survive: a root session opened with the password before the change (as an SSH master connection) still ran commands as root after the reload, although root login was now forbidden. The admin's master connection also stayed up. This is also the proof of round 1's warning that a shared connection hides sshd changes.
- New connections get the new config at once: the negative tests below were refused seconds after the reload.

**2f. Negative tests (item 3.12): pass.** All four print one line on stderr and exit with status 255:
```
sshpass -p <rootpw> ssh <root alias, password only> true           -> root@127.0.0.1: Permission denied (publickey).    exit=255
ssh -o ControlPath=none -o BatchMode=yes -l root <alias> true      -> root@127.0.0.1: Permission denied (publickey).    exit=255
ssh -o ControlPath=none -o PubkeyAuthentication=no -o PreferredAuthentications=password,keyboard-interactive \
    -o BatchMode=yes <alias> true                                  -> keeper@127.0.0.1: Permission denied (publickey).  exit=255
sshpass -p <adminpw> ssh ... -o PubkeyAuthentication=no <alias> true -> keeper@127.0.0.1: Permission denied (publickey). exit=255
```
The server log for root: `sshd[1843]: User root from 10.0.2.2 not allowed because not listed in AllowUsers`. The method list in the message, `(publickey)`, is the thing to assert: before the hardening the same failure read `Permission denied (publickey,password).` Exit 255 alone does not tell a refusal from a network error.

**2g. Crypto drop-in (item 3.13) and ssh-audit (item 3.15): pass, with one nuance.** Round 1's five lines for OpenSSH 9.x as `01-crypto.conf`: `sshd -t` returns 0 on 9.6p1, reload works, the laptop key still logs in. The 10.x list fails on 9.6 (see 2d). `ssh-audit` 3.9.0 from the host (`pip install --user ssh-audit`; 7 s per scan under emulation):

| | exit status | `[fail]` lines | `[warn]` lines |
| --- | --- | --- | --- |
| image defaults plus `00-hardening.conf` | 3 | 6 (NIST ECDH x3, ECDSA host key, `hmac-sha1` x2) | 18 |
| plus `01-crypto.conf` | 2 | 0 | 2 (`curve25519-sha256` and its libssh alias: "does not provide protection against post-quantum attacks") |

- ssh-audit exits 2 when only warnings are left. A gate on "exit 0" would never pass with round 1's own list. Gate on "no `[fail]` line" or on exit status below 3.
- With `DebianBanner no` the banner is `SSH-2.0-OpenSSH_9.6p1` (no Ubuntu suffix).
- `ssh-audit -P "Hardened Ubuntu Server 24.04 LTS (version 2)"` fails (exit 3) against round 1's list, as round 1 predicted: it expects another cipher and MAC order, RSA 4096 host keys, and the DH group 16/18/GEX key exchanges.

**2h. Lock root's password (item 3.17): pass, with a new finding.** `sudo passwd -l root` prints `passwd: password changed.`; `passwd -S root` shows `root L ...`. The root session that was already open kept working. On the serial console, root with the old password gets `Login incorrect`; `keeper` with its password gets a shell and `sudo -n` works. New: `sudo sulogin` on the console printed `Press Enter for maintenance (or press Control-D to continue):` and gave a root shell (`id -u` = 0) after Enter, with **no password**. So on Ubuntu 24.04 a locked root does not block rescue or emergency mode; it makes that mode password-free for whoever holds the console. That is fine for this threat model (the console is behind the provider login) and it means a locked root cannot lock the admin out of emergency mode.

**2i. Remove the default user (item 3.18): pass.** As the admin: `sudo userdel -r ubuntu` returned 0 (no process of that user was running), `sudo rm -f /etc/sudoers.d/90-cloud-init-users`, `sudo visudo -c` parsed OK. Afterwards `getent passwd ubuntu` is empty, the group `ubuntu` is gone, `getent group sudo` is `sudo:x:27:keeper`, `/home` holds only `keeper`. Round 1's extra `userdel -r debian` returns 6 (no such user) on Ubuntu: harmless, but do not let that exit status stop a script.

**2j. SSH port with socket activation (item 3.16): pass, and the claim about `daemon-reload` is confirmed.** `/etc/ssh/sshd_config.d/02-port.conf` with `Port 22` and `Port 2222`:

| Step | Kernel listeners (`ss -tlnp`) | Note |
| --- | --- | --- |
| `sshd -t && systemctl reload ssh` | 22 only | `sshd -T` already prints `port 22` and `port 2222`: it reads the files, not the sockets, so it misleads here |
| `systemctl restart ssh.socket` (no `daemon-reload`) | 22 only | returns 0, sshd gets a new PID (976 -> 4088), the SSH session that ran it survived |
| `systemctl daemon-reload` | 22 only | the generator now wrote `/run/systemd/generator/ssh.socket.d/addresses.conf` (`ListenStream=` reset, then `0.0.0.0:2222`, `[::]:2222`, `0.0.0.0:22`, `[::]:22`); `systemctl show ssh.socket -p Listen` lists the new ports, but nothing listens on them yet |
| `systemctl restart ssh.socket` | 22 and 2222, IPv4 and IPv6 | returns 0, new sshd PID, the session survived, a new login on 2222 worked (`$SSH_CONNECTION` ends in `2222`) |

The sequence that works, in one line: `sshd -t && systemctl daemon-reload && systemctl restart ssh.socket`. The check must be `ss -H -tln` (or a real login on the new port), never `sshd -T`. With `Port 2222` alone and the same sequence, port 22 closed at once and new logins there failed; the running session stayed up. `ssh.service` has `Requires=ssh.socket`, which is why restarting the socket also restarts the service. The generator is `/usr/lib/systemd/system-generators/sshd-socket-generator`.

**2k. Reboot with a new cloud-init instance ID (items 3.1, 3.9, 3.10, 3.17, 3.18).** Before the reboot the guest had: `00-hardening.conf`, `01-crypto.conf`, `02-port.conf`; round 1's `/etc/cloud/cloud.cfg.d/99-local.cfg` (`ssh_pwauth: false`, `preserve_hostname: true`, `manage_etc_hosts: false`, `ssh_deletekeys: false`) and `99-jerry-ssh.cfg` (`ssh_pwauth: false`, `disable_root: true`); `50-cloud-init.conf` edited to `no` with round 1's `sed`; root locked; user `ubuntu` removed; host name `web1`. Then the guest was powered off and started with a new seed: `instance-id: lab-22-A2`, `local-hostname: lab22a-moved`, and the **same provider-style user-data** as at first boot (`ssh_pwauth: true`, `chpasswd` for root, `runcmd`). The admin's key login worked 211 s after power-on, with strict host key checking. What cloud-init redid and what held:

| Item | After the new-instance boot | Verdict |
| --- | --- | --- |
| `50-cloud-init.conf` | rewritten at boot: `PasswordAuthentication yes` again (log: `Writing to /etc/ssh/sshd_config.d/50-cloud-init.conf`) | round 1's `sed` (3.10) and the `ssh_pwauth: false` in `cloud.cfg.d` were both overridden by the user-data |
| `sshd -T` | `passwordauthentication no`, `permitrootlogin no`, `allowusers keeper`, `authenticationmethods publickey`, ports 22 and 2222 | **`00-hardening.conf` still wins** |
| SSH negative tests | root + provider password, admin + password, user `ubuntu`: all `Permission denied (publickey).`, exit 255 | pass |
| Root password | `passwd -S root` = `P`: `chpasswd` from the user-data **unlocked root and set the provider password again**; an empty `/root/.ssh/authorized_keys` was recreated | the lock (3.17) does not survive |
| Console | root with the provider password logs in again | password login came back on the console, not over SSH |
| Default user | `ubuntu` exists again (now uid 1002, password locked) and `/etc/sudoers.d/90-cloud-init-users` (`ubuntu ALL=(ALL) NOPASSWD:ALL`) is back | the removal (3.18) does not survive |
| Host keys | unchanged (same ED25519 fingerprint, files dated first boot): `ssh_deletekeys: false` worked | pass (3.1) |
| Host name | still `web1`; log: `Configuration option 'preserve_hostname' is set, not setting the hostname`; the `127.0.1.1` line is intact | pass (3.1, 5.8) |
| `/etc/netplan/50-cloud-init.yaml` | written again at boot (new file time; content not compared) | expected |
| `/etc/apt/sources.list.d/ubuntu.sources` | written again at boot: the lab's `https://` edit was gone and the file time was the boot time (cloud-init's apt module is the likely writer; its log line was not captured) | new: edits to this file are lost on a new instance |
| `runcmd` of the user-data | ran again (once per instance) | a provider script runs again as root |
| ufw, fail2ban, swap, sysctl files, journald drop-in, sshd drop-ins | all still there and active | pass |

Lessons: (1) `00-hardening.conf` is the control that holds; "neutralising" `50-cloud-init.conf` is cosmetic and gets undone. (2) Settings in `/etc/cloud/cloud.cfg.d/` lose against user-data for the same key (`ssh_pwauth`), and win where the user-data is silent (`ssh_deletekeys`, `preserve_hostname`). (3) On a new instance ID cloud-init recreates the default user with passwordless sudo and re-applies the provider's root password. `AllowUsers` keeps both out of SSH, but the console accepts root again. Only disabling cloud-init after setup (item 5.13, `touch /etc/cloud/cloud-init.disabled`) or a drift check that repeats 3.17 and 3.18 closes that. Disabling was tested afterwards: section 9f.

## 3. Dead-man rollback

### Takeaway
Round 1's `systemd-run` rollback works on 24.04, through `ssh <alias> "..."` with the outer string in double quotes and the `/bin/sh -c` script in single quotes. It fired 3 s late, the units clean themselves up, and `systemctl stop <unit>.timer` cancels it.

### Findings (lab-tested)
- Arm, sent from the "laptop" as the admin (works as typed; the remote shell sees one single-quoted argument for `sh -c`):
  ```
  ssh <alias> "sudo systemd-run --unit=jerry-ssh-rollback --on-active=2min /bin/sh -c 'mv /etc/ssh/sshd_config.d/00-hardening.conf /root/00-hardening.conf.rolledback; systemctl reload ssh'"
  -> Running timer as unit: jerry-ssh-rollback.timer
     Will run service as unit: jerry-ssh-rollback.service        (rc=0)
  ```
  `systemctl list-timers jerry-ssh-rollback.timer` showed `LEFT 1min 54s`. The transient units live in `/run/systemd/transient/` (gone after a reboot, as round 1 says).
- Fires when not disarmed: armed 10:47:25, hardening applied 10:47:33, root refused 10:47:46. Journal: `10:49:28.59 Started jerry-ssh-rollback.service`, `Reloaded ssh.service`, `jerry-ssh-rollback.service: Deactivated successfully`, `sshd[976]: Received SIGHUP; restarting.` At 10:49:49 the file was in `/root/00-hardening.conf.rolledback`, root password login worked again, and both units were gone (`Unit jerry-ssh-rollback.timer could not be found.`). Delay: 2 min 3 s. Round 1 item 3.8: **pass**.
- Cancel: re-armed at 10:50:24, `sudo systemctl stop jerry-ssh-rollback.timer` at 10:50:40 returned 0; `systemctl is-active` printed `inactive` for both units and the timer unit no longer existed. At 10:53:24 the hardening file was still in place. **Pass.**
- Arming twice under one name fails and returns 1: `Failed to start transient timer unit: Unit jerry-ssh-rollback.timer was already loaded or has a fragment file.` So Jerry must stop the old timer first (or pick a new name per change) and must check the exit status of the arm command before it applies the change.
- The rollback only helps if the admin session that will be lost is not needed to run it. It ran from systemd, with no SSH session involved.

- **New: `systemctl daemon-reload` restarts the countdown.** Direct test: `systemd-run --unit=lab-t1 --on-active=120s /bin/true` at uptime 1234 s gave `NextElapseUSecMonotonic=22min 34s`; after one `systemctl daemon-reload` 30 s later it read `23min 4s` (reload time plus the full 120 s). It also happened for real: a rollback armed with `--on-active=150s` at 11:38:42 fired at 11:42:49, because a package upgrade in the background ran `systemctl daemon-reload` twice (last one finished 11:40:15, plus 150 s = 11:42:45). Round 1's own port-change sequence contains a `daemon-reload`, and so does every package install. The timer still fires, but later than the number says, and never if reloads keep coming.
- **A deadline that does not move:** `systemd-run --unit=<name> --on-calendar="<YYYY-MM-DD HH:MM:SS> UTC" --timer-property=AccuracySec=1s <command>`, with the time computed on the server (`date -u -d '+3 min' '+%Y-%m-%d %H:%M:%S'`). Tested: `NextElapseUSecRealtime` was identical before and after a `daemon-reload`, and `systemctl stop <name>.timer` cancels it the same way.
- **The dangerous case, tested under the rollback: `systemctl restart ssh` with a broken drop-in** (`AllowUsers` with no argument). `Job for ssh.service failed because the control process exited with error code.`, exit 1. The session that ran it and the shared connection stayed up (`KillMode=process`). `ssh.service` went into its restart loop; a new connection got `Connection closed by 127.0.0.1 port 2224` (exit 255); after five tries: `ssh.service: Start request repeated too quickly.` and **`ssh.socket: Failed with result 'service-start-limit-hit'`**, `ss` shows no listener on 22 or 2222 at all. Removing the bad file is then not enough: the units must be reset. The rollback that repaired it: `rm -f <bad file>; systemctl reset-failed ssh.service ssh.socket; systemctl restart ssh.socket; systemctl start ssh.service`. After it ran, both units were `active` and a new login worked.

### Inferences
- For anything with `$`, double quotes or more than one step, put the rollback into a root-owned script file first and arm `systemd-run ... /bin/sh /root/<script>`: then no quoting passes through two shells.
- The default timer accuracy is 1 min, so the action may also run up to a minute late for that reason. `--timer-property=AccuracySec=1s` was used in the `--on-calendar` test above.
- Every sshd rollback script should end with the four repair commands above, not only with `systemctl reload ssh`: a reload cannot revive a failed socket.
- Jerry should never use `systemctl restart ssh` to apply a config change. `reload` is enough for everything except a port change, and that one goes through `ssh.socket`.

## 4. Firewall and fail2ban (phase 4)

### Takeaway
`ufw --force enable` over a live SSH session is safe once the SSH port is allowed. `ufw limit` rejects exactly the 6th to 10th of ten fresh connections and none of ten commands over a shared connection. fail2ban with round 1's jail bans after five failures, and the ban also freezes SSH sessions that are already open from that address. Round 1's recidive warning is true.

### Findings (lab-tested)

**4a. ufw (items 4.3 to 4.10).**
- Initial state: `ufw status verbose` prints `Status: inactive`; `ufw show added` prints `(None)`.
- Commands, as the admin with sudo: `ufw default deny incoming`, `ufw default allow outgoing`, `ufw default deny routed`, `ufw allow 22/tcp comment 'ssh'`, `ufw allow 443/tcp comment 'xray vless-reality'` (and 2222/tcp for the port test). Each prints `Rules updated` and `Rules updated (v6)`. `ufw show added` lists them before the firewall is on.
- Rollback armed with round 1's F2 line: `systemd-run --unit=fw-rollback --on-active=5m /usr/sbin/ufw disable` (rc 0).
- `ufw --force enable`: `Firewall is active and enabled on system startup`, rc 0, **20.8 s** (emulated). The SSH session that ran it survived, a fresh connection worked, the shared connection worked. `systemctl stop fw-rollback.timer` returned 0. Item 4.8: **pass**.
- `ufw status verbose` after that:
  ```
  Status: active
  Logging: on (low)
  Default: deny (incoming), allow (outgoing), disabled (routed)
  22/tcp   ALLOW IN  Anywhere   # ssh            22/tcp (v6)   ALLOW IN  Anywhere (v6)   # ssh
  443/tcp  ALLOW IN  Anywhere   # xray ...       443/tcp (v6)  ALLOW IN  Anywhere (v6)   # xray ...
  ```
  The third default reads `disabled (routed)`, not `deny (routed)` as in round 1's sample output (`02-firewall-bruteforce.md` F10): ufw prints `disabled` while IP forwarding is off. A check that compares the whole line must accept it.
- `/etc/ufw/ufw.conf` now has `ENABLED=yes`; `systemctl is-enabled ufw` = `enabled`, `is-active` = `active`.
- IPv6: every rule got a `(v6)` twin by itself. `ip6tables -S ufw6-user-input` shows `--dport 22 -j ACCEPT`, `--dport 443 -j ACCEPT`; the IPv6 `INPUT` policy is `DROP`.
- Backend: `nft list tables` shows `table ip filter` and `table ip6 filter` with the warning `managed by iptables-nft, do not touch!` (391 lines of rules). Enabling ufw loaded `nf_conntrack` and `xt_recent`; `nf_conntrack_max` was 65536.
- **`ufw limit 22/tcp` (item 4.9): pass.** It replaces the allow rule (`Rule updated`); `ufw status` shows `22/tcp LIMIT Anywhere`. Rules: `-m recent --set`, then `--update --seconds 30 --hitcount 6 -j ufw-user-limit`, and `ufw-user-limit` ends in `REJECT --reject-with icmp-port-unreachable`.
  - Ten fresh `ssh` connections started at the same moment: **5 worked, 5 failed** (exit 255).
  - Ten commands over one shared connection (`ControlMaster`), right after: **10 of 10 worked.**
  - One more fresh connection about 30 s after the burst: failed again. Retries inside the window keep the block alive, as round 1 says.
  - Client message in this lab: `Connection timed out during banner exchange` (QEMU's port forward hides the reject). On a real server a REJECT shows as `Connection refused`. Ten *sequential* connections could not trip the limit here because one emulated SSH login takes 3 to 9 s; on real hardware they would.
- **Where the log lines go (item 4.10).** `journalctl -k -g 'UFW'` has them: `kernel: [UFW LIMIT BLOCK] IN=enp0s2 ... SRC=10.0.2.2 DST=10.0.2.15 ... PROTO=TCP SPT=39664 DPT=22 ... SYN` and `[UFW BLOCK] ... DPT=2222` (after deleting the 2222 rule and connecting to it). Because rsyslog runs on Ubuntu, the same 11 lines were also in **three** files: `/var/log/ufw.log`, `/var/log/kern.log` and `/var/log/syslog` (`/etc/rsyslog.d/20-ufw.conf` has `:msg,contains,"[UFW " /var/log/ufw.log` and its `& stop` line is commented out). So each blocked packet is stored four times.

**4b. fail2ban (items 4.15 to 4.19).** Lab-only: installed through the lab proxy.
- `DEBIAN_FRONTEND=noninteractive apt-get install -y fail2ban python3-systemd`: 158 s (emulated), pulls `fail2ban 1.0.2-3ubuntu0.1`, `python3-pyasyncore`, `python3-pyinotify`, `whois`; `python3-systemd 235-1build4` was already there. The service is enabled and started by the package, with the `sshd` jail on. Shipped `/etc/fail2ban/jail.d/defaults-debian.conf`:
  ```
  [DEFAULT]
  banaction = nftables
  banaction_allports = nftables[type=allports]
  backend = systemd

  [sshd]
  enabled = true
  ```
- Round 1's jail as `/etc/fail2ban/jail.d/90-jerry.local` and `dbpurgeage = 30d` in `/etc/fail2ban/fail2ban.d/90-jerry.local`: `fail2ban-client -t` says `OK: configuration test is successful` (plus a harmless `WARNING 'allowipv6' not defined`), `systemctl restart fail2ban` works (7 s idle, 63 s while apt was busy). `fail2ban-client get sshd bantime` = 3600, `get dbpurgeage` = 2592000 seconds. The sshd jail's journal match is `_SYSTEMD_UNIT=sshd.service + _COMM=sshd`; it works on Ubuntu (unit `ssh.service`) through the `_COMM=sshd` half.
- **Does it ban? Yes.** Six parallel logins as a user that does not exist (`ssh -l nosuchuser ...`, each `Permission denied (publickey).`, exit 255) gave six `Invalid user nosuchuser from 10.0.2.2 port ...` journal lines. `fail2ban.log`: six `[sshd] Found 10.0.2.2` and, 1 to 3 s after the failures, `NOTICE [sshd] Ban 10.0.2.2`. `fail2ban-client status sshd`: `Total failed: 6`, `Currently banned: 1`, `Banned IP list: 10.0.2.2`.
  ```
  table inet f2b-table {
      set addr-set-sshd { type ipv4_addr; elements = { 10.0.2.2 } }
      chain f2b-chain {
          type filter hook input priority filter - 1; policy accept;
          tcp dport 22 ip saddr @addr-set-sshd reject with icmp port-unreachable
      }
  }
  ```
- **Effect of a ban:** a fresh connection to port 22 failed, and the shared connection that was open before the ban **stopped answering** (the rule matches every packet to port 22, not only new connections). Port 2222, which the jail does not list, kept working, and so would 443: round 1's point about `nftables[type=multiport]` (item 4.16) holds.
- **Unban:** `sudo fail2ban-client unban 10.0.2.2` printed `1`, rc 0, 3 s. Port 22 answered again and the frozen shared connection recovered by itself. From a banned laptop the ways in are the console, another source address, or a second SSH port that is not in the jail.
- **Recidive (item 4.19): round 1's claim is confirmed.** With `[recidive] enabled = true` and `logpath = /var/log/fail2ban.log` but no `backend` line, `fail2ban-client status recidive` shows `Journal matches: _SYSTEMD_UNIT=fail2ban.service PRIORITY=5` and `get recidive logpath` says `No file is currently monitored`. Three `Ban` lines for a test address in `fail2ban.log` (made with `fail2ban-client set sshd banip 198.51.100.7` and `unbanip`, three times) left recidive at `Total failed: 0`. After adding `backend = auto` and restarting: `File list: /var/log/fail2ban.log`, `Total failed: 7`, `Banned IP list: 198.51.100.7`.

### Gaps
- IPv6 traffic was not sent through the firewall (the lab forward is IPv4 only); only the rules were read.
- The state after a reboot is in section 9b (active, rules intact) and `nftables.service` next to ufw in section 9c.

## 5. Updates (phase 2)

Lab-only plumbing for this block: the guest reached the archive through the sandbox proxy (a lab CA, `https://` sources, a proxy line in `apt.conf.d`). None of that is a default or a step of Part A.

### Takeaway
unattended-upgrades is on by default and would have installed 35 security updates on a one-week-old image; the kernel update was not among them because it sat in `noble-updates` only. Round 1's checklist form of the upgrade command lacks `-y` and aborts. needrestart stays silent and automatic in a non-interactive install.

### Findings (lab-tested)
- **State of unattended-upgrades (2.3):** `/etc/apt/apt.conf.d/20auto-upgrades` has `APT::Periodic::Update-Package-Lists "1";` and `APT::Periodic::Unattended-Upgrade "1";`. `apt-config dump` adds `Download-Upgradeable-Packages "0"` and `AutocleanInterval "0"`. `unattended-upgrades.service`, `apt-daily.timer` and `apt-daily-upgrade.timer` are enabled. Allowed origins in `50unattended-upgrades`: `${distro_id}:${distro_codename}`, `...-security`, `ESMApps ...-apps-security`, `ESM ...-infra-security`. No other active line: no automatic reboot, no kernel cleanup settings.
- **Timers (2.8):** `apt-daily.timer`: `OnCalendar=*-*-* 6,18:00`, `RandomizedDelaySec=12h`, `Persistent=true`. `apt-daily-upgrade.timer`: `OnCalendar=*-*-* 6:00`, `RandomizedDelaySec=60m`, `Persistent=true`. On this first boot at 10:42 the next runs were 23:06 (12 h later) and 06:41 next day (19 h later). Round 1's "a fix can take 1 to 2 days" fits.
- **Sources (1.5, 1.6):** `ubuntu.sources` lists `noble noble-updates noble-backports` from `archive.ubuntu.com` and `noble-security` from `security.ubuntu.com`. `linux-virtual` and `linux-image-virtual` 6.8.0-155.155 are installed, `apt-mark showhold` is empty. `pro status` cannot run without network.
- **`apt-get update`:** 226 s (emulated, through the proxy).
- **`unattended-upgrade --dry-run --debug` (2.4):** exit 0 after **942 s** (emulated; it simulates each package on its own and forks for each). It prints `Allowed origins are: o=Ubuntu,a=noble, o=Ubuntu,a=noble-security, o=UbuntuESMApps,a=noble-apps-security, o=UbuntuESM,a=noble-infra-security`, marks every `noble-updates` and `noble-backports` list as `Marking not allowed`, checks each package for conffile prompts, and ends with `Option --dry-run given, *not* performing real actions` and `Packages that will be upgraded: curl dpkg jq krb5-locales libbpf1 libcurl3t64-gnutls libcurl4t64 libgd3 ... login passwd patch perl ... python3.12 ... rsync vim ... wget xxd` (35 packages). The dry run **downloads the packages for real**: 39 files, 35 MB in `/var/cache/apt/archives`.
- At the same time `apt list --upgradable` had 41 entries. The six that unattended-upgrades left out are the kernel set (`linux-image-virtual`, `linux-virtual`, `linux-headers-*`, `linux-tools-common`, `linux-libc-dev` 6.8.0-155 -> 6.8.0-163), which was in `noble-updates` only on that day. With the default origins such a kernel arrives only when it also reaches `noble-security`, or with a manual `full-upgrade`.
- **needrestart during a non-interactive install (2.9): pass.** `DEBIAN_FRONTEND=noninteractive apt-get install -y fail2ban python3-systemd` over SSH without a terminal and **without** `NEEDRESTART_MODE`: no prompt, no hang. The log ends with needrestart's plain text: `Running kernel seems to be up-to-date.` / `No services need to be restarted.` / `No containers need to be restarted.` / `No user sessions are running outdated binaries.` / `No VM guests are running outdated hypervisor (qemu) binaries on this host.` In `/etc/needrestart/needrestart.conf` the line is still the comment `#$nrconf{restart} = 'i';` and `conf.d/` holds only a README, so the automatic mode comes from the package's own logic, not from a config file.
- **The full upgrade command (2.1).**
  - The checklist form, `DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -o Dpkg::Options::=--force-confold full-upgrade` (no `-y`): with stdin at end-of-file it prints `41 upgraded, 6 newly installed, 0 to remove and 0 not upgraded.` ... `Do you want to continue? [Y/n] Abort.` and exits 1 after 13 s. With stdin left open it sat at that prompt (no output for 100 s, killed by the test's timeout). `DEBIAN_FRONTEND=noninteractive` does not answer apt's own question.
  - The area-file form (`03-patching-vulns.md`), `apt-get -y -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade` with both variables exported: started in the background with `nohup`: exit 0 after 722 s, details in section 9a.
- **Reboot flag (2.7):** `/var/run/reboot-required` did not exist after first boot nor after the fail2ban install. After the upgrade it existed, with `linux-image-6.8.0-163-generic` in the `.pkgs` file (section 9a), and it was gone after the reboot.

### Gaps
- The real nightly run of `apt-daily-upgrade.service` was not waited for.
- `pro attach`, Livepatch and the reboot settings were not tested (no network, no token).

## 6. System basics (phase 5)

### Takeaway
Round 1's commands work. Several items are already done by the image (time zone UTC, locale `C.UTF-8`, persistent journal, timesyncd, no kdump). New: every SSH session, also a non-interactive `ssh <alias> true`, runs all `/etc/update-motd.d` scripts on the server and throws the output away.

### Findings (lab-tested; commands from `04-system-basics.md`, run as `ssh <alias> 'sudo bash -s' < script`)
- **Swap file (5.1): pass.** Before: no swap, 16.9 GB free on ext4. `dd if=/dev/zero of=/swapfile bs=1M count=1024 status=none` took 30.9 s (emulated), `mkswap` 1.1 s, `swapon` 0.4 s. `swapon --show`: `/swapfile file 1024M 0B -2`. `findmnt --verify` returns 0 but is not silent: `0 parse errors, 0 errors, 2 warnings`: `[W] non-bind mount source /swapfile is a directory or regular file` and `[W] your fstab has been modified, but systemd still uses the old version; use 'systemctl daemon-reload' to reload`. So test the exit status or "0 errors", not for empty output, and run `systemctl daemon-reload` after editing fstab.
- **Swappiness (5.2):** default 60, `sysctl -p /etc/sysctl.d/60-memory.conf` sets 10. zswap is off (`/sys/module/zswap/parameters/enabled` = `N`).
- **journald (5.10): pass.** The image already stores the journal on disk: `/var/log/journal` exists (`drwxr-sr-x+ root systemd-journal`), 16 MB used, and `rsyslog` is active too (`ForwardToSyslog=yes`). After round 1's drop-in and `systemctl restart systemd-journald` (1.5 s): `System Journal (/var/log/journal/<id>) is 16.0M, max 300.0M, 283.9M free.` The SSH session survived the journald restart.
- **Time (5.6, 5.7):** `Timezone=Etc/UTC` by default. `systemd-timesyncd` is enabled and active, chrony is not installed, server `ntp.ubuntu.com`. `NTPSynchronized=no` here only because the lab network has no NTP.
- **Host name (5.8): pass so far.** `hostnamectl set-hostname web1` plus the `127.0.1.1` line: `getent hosts web1` gives `127.0.1.1 web1`, `sudo -n true` still works right after the rename. Whether cloud-init leaves it alone on a new instance: see section 9.
- **Locale (5.9):** already `LANG=C.UTF-8` in `/etc/default/locale`; `locale -a` has `C`, `C.utf8`, `POSIX`, `en_US.utf8`. `localectl set-locale LANG=C.UTF-8` returns 0 and changes nothing.
- **kdump (5.5):** no `crashkernel=` on the command line, `kexec_crash_size` 0, `kdump-tools` not installed. Nothing to do on 24.04.
- **`/tmp`:** on the root file system (`/dev/vda1 ext4`), `tmp.mount` does not exist as a unit. `/dev/shm`: `tmpfs rw,nosuid,nodev,inode64`.
- **MOTD (5.14).** `ssh <alias> true` prints 0 bytes. But a marker script in `/etc/update-motd.d/` ran once per SSH session, with or without a terminal (4 sessions, 4 runs): `pam_motd` (`session optional pam_motd.so motd=/run/motd.dynamic` in `/etc/pam.d/sshd`) runs the whole directory at every session open. The 13 stock scripts include `50-landscape-sysinfo`, `90-updates-available`, `91-release-upgrade`.
  - Connection time for `ssh <alias> true`, fresh connection, emulated and with apt busy in the background: 6.8 / 9.0 / 12.8 / 10.6 s before and 6.9 / 8.7 / 11.7 / 12.6 s after round 1's "news off" commands (`ENABLED=0` in `/etc/default/motd-news`, `systemctl disable --now motd-news.timer`, `chmod -x 10-help-text`). No measurable gain: the news script only prints a cached file. Over an already open shared connection the same command took 0.23 s. Connection sharing is what saves time, not MOTD tuning. A clean measurement on an idle guest is in section 9c: the scripts cost more than half of each fresh connection.
- **Locale forwarding (5.9): the warning is real.** With a client that sends its locale (`SendEnv LANG LC_*`, the Debian, Ubuntu and macOS client default) and `LC_ALL=fa_IR.UTF-8`, which the server does not have, every command prints on stderr `bash: warning: setlocale: LC_ALL: cannot change locale (fa_IR.UTF-8)`, `locale` prints `Cannot set LC_ALL to default locale`, and perl prints `perl: warning: Setting locale failed.` `LANG` stays `C.UTF-8` (PAM sets it from `/etc/default/locale`), but `LC_*` values arrive. With `LC_ALL=en_US.UTF-8`, which the server has, there is no warning but output changes: `sort` gives `a A b B` instead of `A B a b`. Round 1's rule "Jerry prefixes commands with `LC_ALL=C`" is needed. Jerry can also pass `-o SendEnv=-LC_* -o SendEnv=-LANG` (own knowledge, not tested).

## 7. Kernel settings (phase 6)

### Takeaway
BBR, fq and the conntrack file work as written. Of the 24 setting lines in round 1's security sysctl file only 11 change anything on 24.04, and the redirect settings do not reach the network interface that already exists: its own values stay at 1 until a reboot, and the IPv6 one stays at 1 even then (section 9b).

### Findings (lab-tested; files exactly as in `05-network-xray-runtime.md` 5.03, 5.07, 5.08)
- Before: `tcp_congestion_control = cubic`, `default_qdisc = fq_codel` (set by Ubuntu's `/etc/sysctl.d/10-bufferbloat.conf`), `tcp_mtu_probing = 0`, available: `reno cubic`, interface qdisc `fq_codel`. `tcp_bbr`, `sch_fq` and `nf_conntrack` not loaded.
- `modprobe tcp_bbr` and `modprobe sch_fq`: rc 0. `sysctl --system`: rc 0, no error lines. After: `bbr`, `fq`, `1`, available `reno cubic bbr`. The interface qdisc is still `fq_codel` right after `sysctl --system`, as round 1 says. After a reboot it is `fq` (sections 2k and 9b).
- `sysctl --system` (procps) applies `/etc/sysctl.conf` **last**, after `99-zz-*.conf`. At boot `systemd-sysctl` reads it only through the `99-sysctl.conf` symlink, which sorts before `99-zz-`. On the stock image `/etc/sysctl.conf` holds only comments, so both orders give the same result. If a provider puts values there, `sysctl --system` and a reboot can disagree.
- **Conntrack (6.3):** with the module loaded by hand on this 2 GB guest, the default is already `net.netfilter.nf_conntrack_max = 65536` (buckets 65536). Round 1's figure for 2 GB is right; the 1 GB figure was not tested. Round 1's two files were written. The order works at boot: with the value changed to 131072 the guest came up with 131072 (section 9b).
- **Security sysctls (6.5): only the real changes** (full `sysctl -a` dump before and after, volatile counters removed):
  ```
  net.core.bpf_jit_harden                      0 -> 2
  net.ipv4.conf.all.accept_redirects           1 -> 0      net.ipv4.conf.default.accept_redirects     1 -> 0
  net.ipv4.conf.all.secure_redirects           1 -> 0      net.ipv4.conf.default.secure_redirects     1 -> 0
  net.ipv4.conf.all.send_redirects             1 -> 0      net.ipv4.conf.default.send_redirects       1 -> 0
  net.ipv4.conf.default.accept_source_route    1 -> 0
  net.ipv6.conf.all.accept_redirects           1 -> 0      net.ipv6.conf.default.accept_redirects     1 -> 0
  net.ipv4.conf.lo.rp_filter                   0 -> 2      (from the line net.ipv4.conf.*.rp_filter = 2)
  ```
  Already at the wanted value before the file (so these lines are documentation only on 24.04): `kernel.kptr_restrict=1`, `kernel.dmesg_restrict=1`, `kernel.unprivileged_bpf_disabled=2`, `kernel.yama.ptrace_scope=1`, `fs.protected_hardlinks=1`, `fs.protected_symlinks=1`, `fs.protected_fifos=1`, `fs.protected_regular=2`, `net.ipv4.tcp_syncookies=1`, `net.ipv4.icmp_echo_ignore_broadcasts=1`, `net.ipv4.icmp_ignore_bogus_error_responses=1`, `net.ipv4.conf.all.accept_source_route=0`, `net.ipv4.conf.{all,default}.rp_filter=2` (Ubuntu's `10-network-security.conf`), `net.ipv4.ip_forward=0`.
- **Gap in round 1's file:** after `sysctl --system` the existing interface still had `net.ipv4.conf.enp0s2.accept_redirects = 1`, `send_redirects = 1`, `secure_redirects = 1`, `accept_source_route = 1` and `net.ipv6.conf.enp0s2.accept_redirects = 1`. The `default` keys only shape interfaces created later, and for IPv4 redirects the kernel uses "all OR interface" on a host that does not forward. Only `rp_filter` reached the interface, because round 1 wrote that one line with a `*` glob. To be sure, write the redirect and source-route lines with the same glob (`net.ipv4.conf.*.accept_redirects = 0` and so on). Tested in section 8 and 9b: with the five glob lines `sysctl --system` set the interface values to 0 at once, and they were 0 after the next reboot.

## 8. Phase 7 spot checks

### Takeaway
AppArmor is already on. Core dumps and apport need the three small changes round 1 lists, and they work. The `/dev/shm` remount and three of the six module names need a second look.

### Findings (lab-tested)
- **AppArmor (7.1): done by the image.** `aa-enabled` = `Yes`; `aa-status`: `117 profiles are loaded`, `23 profiles are in enforce mode`; `apparmor.service` enabled.
- **Core dumps (7.2):** before: `kernel.core_pattern` = `|/usr/share/apport/apport -p%p -s%s -c%c -d%d -P%P -u%u -g%g -F%F -- %E`, **`fs.suid_dumpable = 2`**, `ulimit -Sc` 0 and `ulimit -Hc` unlimited for the admin, `systemd-coredump` not installed. After `* hard core 0` in `/etc/security/limits.d/10-hardcore.conf` a new login shows `hard=0`; `sysctl -p` on a file with `fs.suid_dumpable = 0` sets 0. No `Storage=none` file is needed on 24.04 as long as `systemd-coredump` is absent.
- **Apport (7.3):** before: `apport.service` enabled and active, `/etc/default/apport` `enabled=1`. `systemctl disable --now apport.service` returns 0 and the core pattern falls back to plain `core`. Then `sed -i 's/^enabled=1/enabled=0/' /etc/default/apport`. `apport-autoreport.path`, `apport-autoreport.timer` and `apport-forward.socket` stay enabled; round 1 does not mention them.
- **`/dev/shm` (7.8):** `mount -o remount,nosuid,nodev,noexec /dev/shm` works (`rw,nosuid,nodev,noexec,inode64`). It is not in `/etc/fstab`, so this alone is lost at reboot (confirmed in section 9b).
- **Module blacklist (7.5):** `/etc/modprobe.d/90-jerry-blacklist.conf` with `install <mod> /bin/false` and `blacklist <mod>` pairs. Before: `modprobe -n -v sctp` lists `insmod .../sctp.ko.zst`. After: `modprobe sctp` fails with `Error running install command '/bin/false' for module sctp: retcode 1`, exit 1; the same for `dccp`. On the cloud kernel only `dccp`, `sctp` and `tipc` exist as files; `rds`, `atm` and `can` are in `linux-modules-extra`, which is not installed, so those lines are inert.

## 9. Final reboot test and totals

### Takeaway
After the last reboot every round-1 check passed on the new kernel, with no failed unit and no error in the journal. The only setting that did not come back was the live `/dev/shm` remount. The whole rehearsal fits in about 28 emulated minutes of real setup work.

### 9a. Full upgrade result (belongs to section 5; lab-tested)
- `export DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a; apt-get -y -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade`, started with `nohup` in the background: exit 0 after **722 s** (emulated), `41 upgraded, 6 newly installed, 0 to remove`, 116 MB of archives, 193 MB more disk. It installed kernel 6.8.0-163 next to 6.8.0-155 (`/boot` went from 64 MB to 117 MB of 881 MB) and ran `update-grub`. No prompt, no conffile question.
- needrestart at the end, in mode `a`: `Restarting services... systemctl restart fail2ban.service`; `Service restarts being deferred: systemctl restart unattended-upgrades.service`; `User sessions running outdated binaries: keeper @ session #8: sshd[1472]`. So it restarts by itself, names what it leaves alone, and does not touch the admin's SSH session.
- Reboot flag: `/var/run/reboot-required` (32 bytes) and `/var/run/reboot-required.pkgs` with `linux-image-6.8.0-163-generic` and `linux-base` appeared at the end of the run. Round 1's check `[ -f /var/run/reboot-required ] && cat /var/run/reboot-required.pkgs` works. `apt list --upgradable` was empty afterwards.
- During the upgrade the package scripts ran `systemctl daemon-reload` twice, which is what moved the rollback timer in section 3.
- `run-parts --lsbsysinit /etc/update-motd.d` alone, right after the upgrade: 9.97 s (emulated). That is work each new SSH session triggers (section 6).

### 9b. Final reboot with round 1's check batch (lab-tested)

`sudo systemctl reboot` at 11:45:48, same instance ID, first boot of kernel 6.8.0-163. The admin's key login worked again after 232 s; `systemd-analyze`: 43 s kernel + 2 min 10 s userspace (emulated). Then the three round-1 batches (`04-system-basics.md` item 20, `01-access-ssh.md` item 26, `05-network-xray-runtime.md` 5.21) as one script:

| Check | Result | Verdict |
| --- | --- | --- |
| `cat /proc/sys/kernel/random/boot_id` | new value | pass |
| `systemctl is-system-running --wait` | `running` | pass |
| `systemctl --failed --no-legend` | empty | pass |
| `journalctl -b -p err` | `-- No entries --` | pass |
| `journalctl --list-boots` | three boots listed (-2, -1, 0) | pass: journal is persistent |
| `swapon --show --noheadings` | `/swapfile file 1024M 0B -2` | pass |
| `sysctl vm.swappiness` | 10 | pass |
| `timedatectl show -p NTPSynchronized --value` | `no` | lab artefact (no NTP reachable) |
| `timedatectl show -p Timezone --value` | `Etc/UTC` | pass |
| `hostname; getent hosts "$(hostname)"` | `web1`, `127.0.1.1 web1` | pass |
| `cloud-init status` | `status: done` | pass |
| `systemctl is-active ssh ssh.socket` | `active active` | pass |
| `sshd -T` subset | `port 22`, `port 2222`, `permitrootlogin no`, `passwordauthentication no` | pass |
| `sysctl -n net.ipv4.tcp_congestion_control net.core.default_qdisc` | `bbr fq` | pass |
| `tc qdisc show dev enp0s2` | contains ` fq ` | pass: fq is on the interface after a reboot |
| `sysctl -n kernel.kptr_restrict net.ipv4.conf.all.accept_redirects` | `1 0` | pass |
| errors of `systemd-sysctl`, `systemd-modules-load` | none | pass |
| `uname -r` | `6.8.0-163-generic`; `/var/run/reboot-required` gone | pass |
| `net.netfilter.nf_conntrack_max` | **131072**, the non-default value put into `99-zz-conntrack.conf` before this reboot | pass: `modules-load.d` then `sysctl.d` works at boot (6.3) |
| `net.ipv6.conf.enp0s2.accept_redirects`, `net.ipv4.conf.enp0s2.accept_redirects`, `...send_redirects` | 0, 0, 0 with the glob lines added in section 8 | pass. Without the glob lines the IPv6 value was 1 after the previous reboot |
| `fs.suid_dumpable`, core pattern, apport | 0, `core`, inactive | pass |
| `/dev/shm` options | `rw,nosuid,nodev,inode64`: `noexec` is gone | as predicted: 7.8 needs an fstab line |
| `ufw status verbose`, rule count | active, `deny (incoming)`, 6 rules | pass (4.8) |
| `fail2ban-client status` | jails `recidive, sshd` | pass |
| `nft list tables` | `ip filter`, `ip6 filter` (the fail2ban table appears with the first ban) | pass |
| root, default user | `root P`, `ubuntu` present | left as cloud-init had recreated them in 2k |
| memory, disk | 310 MB used of 1966 MB; 3.2 GB used of 19 GB | - |

Without the glob lines, after the earlier reboot (section 2k): the interface's four IPv4 values were 0 (the kernel copies a changed `default` to interfaces that have no address yet, and at boot the file is applied before the address arrives; own knowledge for the mechanism) but `net.ipv6.conf.enp0s2.accept_redirects` was still 1.

### 9c. Two late tests (lab-tested)
- **MOTD cost, idle guest.** Fresh `ssh <alias> true` with all `/etc/update-motd.d` scripts executable: 9.2 / 5.4 / 6.0 s. With all of them `chmod -x`: 2.50 / 2.51 / 2.48 s. So the scripts are more than half of every fresh connection (emulated; the ratio is the point). Round 1's "news off" alone did nothing. For a tool that opens many connections either share the connection or remove the execute bit from the slow scripts.
- **`nftables.service` next to ufw (item 4.2): round 1's warning is confirmed.** `/etc/nftables.conf` as shipped starts with `flush ruleset`. Before: tables `ip filter`, `ip6 filter`, `inet f2b-table`; 103 iptables rule lines. `systemctl start nftables` (rc 0): only an empty `table inet filter` is left, `iptables -S` shows three `ACCEPT` policies, the fail2ban table is gone. The box is then wide open while `systemctl is-active ufw fail2ban` still prints `active active`, and fail2ban still reports the address as banned. Only `ufw status` tells the truth (`Status: inactive`). Repair: `ufw reload` (103 lines back) and `systemctl restart fail2ban` (`Restore Ban 198.51.100.9`, table back). So the firewall check must be `ufw status` or a rule count, not `systemctl is-active ufw`.

### 9d. Time for the whole run (emulated, no KVM, 2 vCPU shared with two other guests)

| Step | Seconds |
| --- | --- |
| Power-on to first root password login / to `cloud-init status --wait` done | 215 / 242 |
| Admin user, sudoers, keys (one script) | 4 |
| `00-hardening.conf`, `sshd -t`, reload, four negative tests | about 30 |
| One ssh-audit scan | 7 |
| `apt-get update` | 226 |
| Install fail2ban (4 packages) | 158 |
| `unattended-upgrade --dry-run --debug` | 942 |
| Swap file (`dd` 1 GiB + `mkswap` + `swapon`) | 32 |
| `ufw --force enable` | 21 |
| Full upgrade (41 packages, new kernel) | 722 |
| Reboot to admin login (new instance / plain, new kernel) | 211 / 232 |
| Power-off | about 60 |

Wall clock from power-on to the last power-off, with all tests, three boots and two rollback waits: 72 minutes (10:41 to 11:53 UTC). The steps Jerry would run once (boot wait, phase 3, `apt-get update`, full upgrade, fail2ban, ufw, swap, sysctl, one reboot) add up to about 28 minutes under emulation; the upgrade and the two boots are most of it.

### 9e. What would have locked the admin out (all seen in this run unless marked)
1. `systemctl restart ssh` with a config that `sshd -t` rejects: no listener at all after five restart tries, socket in `failed` state (section 3).
2. Removing `Port 22` and restarting the socket closes port 22 at once (section 2j). If the firewall does not already allow the new port, that is a lockout (the firewall half was not tested).
3. A fail2ban ban of the admin's own address: new and already open SSH sessions on the jailed port stop (section 4b). Default ban here 1 h, growing with `bantime.increment`.
4. `ufw limit` plus a tool that opens a fresh connection per command: the 6th within 30 s is rejected and retries keep the block alive (section 4a).
5. Trusting a shared connection: it kept working as root after root login was forbidden (section 2e). Test with `-o ControlPath=none`.
6. A rollback timer armed with `--on-active` while package work or a `daemon-reload` happens: it fires late (section 3).
7. Judging the first "Permission denied" as a wrong password before cloud-init is done (section 1).
8. Not tested, by design of the order: `AllowUsers` with a wrong name (valid for `sshd -t`), `ufw enable` before the SSH rule, a changed host key after a new instance without `ssh_deletekeys: false`.

### 9f. Extra test: cloud-init disabled, then another new instance ID (lab-tested, 11:57 to 12:05 UTC)

On the same disk: `sudo touch /etc/cloud/cloud-init.disabled`, root locked again, user `ubuntu` and its sudoers file removed again, `50-cloud-init.conf` set to `no` again. `cloud-init status` then prints `status: disabled`. Power-off, new seed (`instance-id: lab-22-A3`, a new `local-hostname`, the same provider-style user-data), boot. The admin's key login worked after 191 s with the pinned host key. Result:

- `cloud-init status`: `status: disabled`; `/var/lib/cloud/instances/` has no entry for the new ID; `cloud-init.target`, `cloud-init.service`, `cloud-final.service` are `inactive`; the console shows no cloud-init line.
- `passwd -S root`: `L` (still locked). `getent passwd ubuntu`: nothing. `50-cloud-init.conf`: still `PasswordAuthentication no`. Host name still `web1`.
- The network came up from the netplan file that the earlier boot had left (`enp0s2 UP 10.0.2.15/24`), `sshd -T` showed the hardened values, `ufw status` was `active`, `systemctl is-system-running` was `running` with no failed unit. Boot time 2 min 53 s (emulated).

So item 5.13 does what round 1 says and it is the one step that makes 3.17 and 3.18 durable. The price was not tested here: anything the provider does through cloud-init later (password reset from the panel, key injection, disk growth, a network change after a migration) will not happen either. On this lab's NoCloud seed the network kept working because the address did not change.

## For other topics
- Topic 5 (cloud-init): the list in section 2k of what a new instance ID redoes; `cloud.cfg.d` loses to user-data per key; `cloud-init query merged_system_cfg` showed boot-time values, not the files just written.
- Topic 15 (remote commands from Python): give ssh no stdin (`-n` or `stdin=DEVNULL`), because apt's confirmation prompt waits on an open stdin. `ssh <alias> "… pkill -f <pattern> …"` killed its own remote shell twice in this lab (the pattern is part of the shell's command line; the call returns 255): send such scripts on stdin with `bash -s`. `chpasswd <<< …` needs bash. Exit 255 covers refusals, resets and timeouts alike. One command over a shared connection took 0.2 s against 2.5 to 12 s fresh (emulated).
- Topic 14 (client): a ControlMaster connection survives sshd reloads, socket restarts and failed restarts, and it freezes under a fail2ban ban and recovers after the unban.
- Topic 3 (updates): default origins leave out `noble-updates`; a dry run downloads the packages; cloud-init rewrites `ubuntu.sources` on a new instance.
- Topic 20 (systemd): transient `--on-active` timers restart their countdown on `daemon-reload`; `--on-calendar` with an absolute time does not.
- Topic 6 (sysctl): `sysctl --system` applies `/etc/sysctl.conf` last; ufw applies `/etc/ufw/sysctl.conf` at start (lab-tested, topic 21 notes), which sets `log_martians=0` and the redirect keys for `all` and `default`.
- Topic 2 (firewall): `disabled (routed)`; four copies of each ufw log line; `systemctl is-active ufw` stays `active` after the rules are flushed.

## Not done

- Variant B (a key injected for the default user) was only taken through first contact. Phase 3 was run on variant A. Removing root's forced-command `authorized_keys` line (part of item 3.17) was therefore not exercised.
- No real provider and no real datasource: vendor-data, provider agents and provider firewalls were not in play.
- The 1 GB case: the conntrack default and swap pressure on 1 GB RAM.
- Ten sequential fresh SSH connections against `ufw limit` at real-hardware speed; any IPv6 traffic (only the IPv6 rules were read).
- The lockouts listed under 9e point 8 (wrong `AllowUsers`, `ufw enable` without the SSH rule, a changed host key).
- A real emergency-mode boot (`systemd.unit=emergency.target`); `sulogin` was run by hand on the console instead.
- The nightly `apt-daily-upgrade.service` run, automatic reboot, Ubuntu Pro and Livepatch.
- A rollback script for the port change; the journald size cap in action; any traffic test of BBR or `tcp_mtu_probing`.
- Xray (topic 8), Ubuntu 26.04 (topic 23) and Debian.
- Timings on real hardware.
