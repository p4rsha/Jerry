# SSH server side and accounts: first contact, users, sudo, sshd (topic 1, round 2)

Written 2026-12-22 for Ubuntu Server 24.04 and 26.04, Debian 13, and Debian 12 where it differs. Labels: **verified** (source read), **lab-tested** (tested in this run with the programs of the official cloud images, in private copies, sshd on loopback, without systemd), **lab-tested (topic N notes)** (tested by a lab topic), **own knowledge** (not checked). Debian was never run live. OpenSSH 10.0p1 was run in Ubuntu 25.10's build (`1:10.0p1-5ubuntu5.4`, merged from Debian's `1:10.0p1-5`), as the closest stand-in for Debian 13. Placeholders: `<admin>` user name, `<server-ip>`, `<alias>`.

## Summary for the report

- **The plan of round 1 holds.** `00-hardening.conf` is valid on all four OpenSSH versions. Of its 20 lines, 6 repeat what the distribution already sets; the other 14 change something. (verified, lab-tested)
- **A `00-` file does not always win.** It loses to: a line above `Include` in `sshd_config`; a missing `Include` line; any matching `Match` block in any file; `-o` options in `SSHD_OPTS`; a file that sorts earlier (`00-Hard.conf`, `0-x.conf`). `AllowUsers` lines add up over all files. Plain `sshd -T` hides `Match User` blocks: check with `sshd -T -C user=root,host=x,addr=<ip>`. (lab-tested)
- **Reload, never restart.** On Ubuntu, sshd ignores `Port` and `ListenAddress` and uses the sockets systemd gives it. A reload keeps sessions and refuses a broken file. A restart with a broken file leaves no listener, and then `sshd -t` fails on 24.04 until you run `mkdir -p /run/sshd`. A broken or half-done drop-in also bites later: every openssh upgrade and every reboot starts sshd anew. (verified, lab-tested topic 22)
- **Penalties (OpenSSH 9.8+: Debian 13, Ubuntu 26.04).** A wrong key for an allowed user costs 5 s, most other connections without a login 1 s. With more than 15 s outstanding, the whole address is refused until the sum has run out, the right key included. So: at most 2 failing logins in a row, port polling at most once per second, then wait 30 to 60 s. The keyword `invaliduser` exists only from 10.3. (verified, lab-tested)
- **Crypto.** One drop-in that subtracts from the defaults works on every version and does not hide new algorithms after an upgrade. A fixed 9.x list left in place after the step to 26.04 switches off `mlkem768x25519-sha256`. Leave `/etc/ssh/moduli` alone. (lab-tested on 24.04 and 26.04)
- **Locked root.** On Ubuntu, rescue and emergency mode open a root shell without a password when root is locked. That is an Ubuntu patch. Debian refuses the shell instead, so on Debian add `SYSTEMD_SULOGIN_FORCE=1` drop-ins or keep a long root password. (verified)
- **Expired password.** After a forced change or by password ageing (`PASS_MAX_DAYS 365` in CIS), a key login is accepted and then every command is refused with exit 1 and `Password change required but no TTY available`. So never set an expiry on the admin's password. (lab-tested)
- **sudo.** `NOPASSWD: ALL` is the honest choice for a tool: the key is root either way. A sudo password that the tool stores next to the key adds little. sudo-rs on 26.04 skips a broken drop-in instead of failing. (verified, lab-tested topic 23)
- **Host key.** The console fingerprint is the only free out-of-band check. Terraform and provider command line tools do not do it for you. (verified)
- **Trap for every tool on 26.04.** `… | install /dev/stdin <file>` fails when `<file>` already exists, so a second run breaks. Write a temporary file and `mv` it. (lab-tested)

## Corrections to round 1

Errors and wrong expectations (those already written down in the notes of topics 21, 22 and 23 are not repeated, except where the source adds the reason):

- Round 1 (01-access-ssh.md, item 25; checklist 3.19) said: the penalty defaults include `invaliduser` 5 s on Debian 13 and Ubuntu 26.04 | Correct: the keyword exists from OpenSSH 10.3 on. 10.0 and 10.2 stop with `unsupported PerSourcePenalties keyword`. A login as an unknown user costs only `noauth` 1 s there (lab-tested) | Source: `servconf.c` at tags V_10_0_P2 and V_10_2_P1 (absent) and V_10_3_P1 (present), https://github.com/openssh/openssh-portable ; the Debian 13 man page lists no such keyword, https://manpages.debian.org/trixie/openssh-server/sshd_config.5.en.html
- Round 1 (01-access-ssh.md, item 25) said: a source is refused "for up to `max` 10 min" once its penalty passes 15 s | Correct, more exact: the block starts when more than 15 s are outstanding and lasts until the whole sum has run out (four failures = 20 s). `max` only caps the sum. Refused connections add nothing, so a retry does not make it longer | Source: `srclimit.c`, https://github.com/openssh/openssh-portable/blob/V_10_2_P1/srclimit.c ; lab-tested (block of 20 s after 4 failures)
- Round 1 (01-access-ssh.md, item 14) said: the keywords that collect values are `Port`, `ListenAddress`, `HostKey`, `AcceptEnv` | Correct: also `AllowUsers`, `DenyUsers`, `AllowGroups`, `DenyGroups` and `HostCertificate`. An `AllowUsers` line in a provider's file adds its users to yours | Source: `servconf.c` ("appends to list; doesn't respect first-match-wins"), https://github.com/openssh/openssh-portable/blob/V_10_2_P1/servconf.c ; lab-tested on 9.6p1 and 10.2p1
- Round 1 (01-access-ssh.md, items 14 and 15; checklist 3.9) said: `00-hardening.conf` beats anything later | Correct: not a `Match` block. A matching `Match` in any file overrides the global value, wherever the file sorts | Source: `servconf.c`, `parse_server_match_config`; lab-tested
- Round 1 (01-access-ssh.md, item 24; item 14 table) said: `LogLevel VERBOSE` is needed to log the fingerprint of the key used at each login | Correct: the default `INFO` already logs `Accepted publickey for <user> from <ip> port <port> ssh2: ED25519 SHA256:…`. `VERBOSE` adds the fingerprints of refused keys, the file and line of the accepted key, and session start and end | Source: `auth_log()` in `auth.c`, https://github.com/openssh/openssh-portable/blob/V_10_2_P1/auth.c
- Round 1 (01-access-ssh.md, item 21) said: go back to the plain service with `systemctl disable --now ssh.socket`, `rm` of two files, `daemon-reload`, `systemctl enable --now ssh.service` | Correct: those files belong to 22.10 to 23.10. On 24.04 and 26.04 mask the generator first: `ln -s /dev/null /etc/systemd/system-generators/sshd-socket-generator` | Source: `debian/README.Debian` in the packages `1:9.6p1-3ubuntu13.20` and `1:10.2p1-2ubuntu3.8` (http://archive.ubuntu.com/ubuntu/pool/main/o/openssh/)
- Round 1 (01-access-ssh.md, item 22; checklist 3.17) said: with root locked the emergency and rescue shells refuse to start | Correct for Debian. Wrong for Ubuntu: a patch lets `sulogin` open the shell without a password | Source: `debian/patches/ubuntu/sulogin-lockedpwd.patch` in Ubuntu's util-linux 2.39.3 and 2.41.3 (http://archive.ubuntu.com/ubuntu/pool/main/u/util-linux/); lab-tested (topic 22 notes)
- Round 1 (01-access-ssh.md, item 18; item 32) said: use one fixed list per OpenSSH version and swap it after a release upgrade | Correct: works, but if the swap is forgotten the 9.x list silently switches off `mlkem768x25519-sha256`. Use the subtracting form, which needs no swap | Source: lab-tested (`sshd -T` on both releases); lists from `myproposal.h`
- Round 1 (01-access-ssh.md, item 4) said: the client learns extra host keys after login (`UpdateHostKeys`), "That is fine" | Correct: with round 1's own alias this is off. `UpdateHostKeys` defaults to `no` as soon as `UserKnownHostsFile` is set | Source: ssh_config(5), https://manpages.ubuntu.com/manpages/resolute/en/man5/ssh_config.5.html
- Round 1 (01-access-ssh.md, item 3; checklist 1.1) said: an expired password breaks non-interactive SSH "until a human logs in interactively and changes it" | Correct, more exact: it also breaks key logins (the account check runs after the key is accepted), and root can clear it without a dialogue with `chpasswd` or `chage -d <today>`, from the console or another root shell | Source: lab-tested on 9.6p1 and 10.2p1
- Round 1 (checklist 7.12) said: skip password ageing, it "would break Jerry's sudo" | Correct advice, but the key login itself breaks first, on every release: exit 1 with `Password change required but no TTY available` as soon as the limit is passed. sudo-rs then refuses too (`sudo: PAM error: Authentication token manipulation error`), classic sudo with NOPASSWD still works | Source: lab-tested with `chage -M 365` on 9.6p1 and 10.2p1
- Round 1 (01-access-ssh.md, item 8; checklist 3.3) said: avoid the name `admin` | Correct, but more names fail with exit 9 on both Ubuntu images: `operator`, `staff`, `sudo`, `users`, `adm`, `src`, `netdev`, `lxd` (groups) and `backup`, `proxy`, `mail`, `news`, `games`, `list`, `irc`, `syslog`, `landscape`, `tcpdump`, `nobody` (users) | Source: lab-tested with `useradd` on copies of the image's account files
- Round 1 (01-access-ssh.md, item 17; checklist 3.12) said: keep the negative tests few, failed logins earn penalties | Correct, but smaller than expected: with `AllowUsers <admin>` root counts as an unknown user, so both negative tests cost 1 s each. Only a wrong key for `<admin>` costs 5 s | Source: lab-tested on 10.2p1; `getpwnamallow()` in `auth.c`, `auth_attempted` in `monitor.c`
- Round 1 (01-access-ssh.md, item 23) said: `sudo userdel -r ubuntu 2>/dev/null` | Correct: the `2>/dev/null` hides the refusal when the user is still logged in. Check with `getent passwd ubuntu` afterwards | Source: own knowledge (`userdel(8)`, exit 8)
- Round 1 (checklist 1.3) said: put a bootstrap key on root first | Correct only where root may log in. On stock Ubuntu and Debian cloud images root's key carries a forced command that prints a message and exits with 142. Start as `ubuntu` or `debian` there | Source: `cc_ssh.py` of cloud-init 26.2 (`/home/user/lab/ubuntu-defaults/resolute/rootfs/usr/lib/python3/dist-packages/cloudinit/config/cc_ssh.py`)
- Round 1 (checklist 3.13) said: the crypto drop-in is "needed on OpenSSH 9.x only" | Correct: 10.x no longer has the finite-field Diffie-Hellman groups, but SHA-1 MACs, 64-bit MAC tags and the NIST curves are still in its defaults | Source: `myproposal.h` 9.2, 9.6, 10.0, 10.2; lab-tested (topic 23 notes)

Round-1 claims that were marked unverified or "own knowledge" and are now confirmed:

- Files are read in name order, first value wins, `50-cloud-init.conf` is written by `cc_set_passwords` from `ssh_pwauth` (01 items 14, 15). Source: `servconf.c`; `cc_set_passwords.py` in 22.4.2, 25.1.4 and 26.2.
- Ubuntu 26.04 behaves like 24.04 for `ssh.socket` (01 item 21). The generator's C source is the same in both packages. Source: `debian/patches/` of both packages.
- A `Match` block in an included file ends with that file and does not leak into the next one (01 item 14, "not verified"). Source: `servconf.c`; lab-tested.
- `/etc/ssh/moduli` is a conffile of `openssh-server`, so an edit can stop an unattended upgrade (01 item 18). Source: `Conffiles:` in `var/lib/dpkg/status` of both images. `/etc/ssh/sshd_config` is not a conffile: `ucf` manages it (`debian/openssh-server.postinst`).
- Once one `HostKey` line exists, sshd no longer loads the default three keys (01 item 19). Source: `fill_default_server_options` in `servconf.c`.
- `DebianBanner` works on all four; it is a Debian patch (01 item 14). Source: `debian/patches/debian-banner.patch`.
- A restart of `ssh.service` keeps open sessions (01 item 16). Source: `KillMode=process` in the unit file; lab-tested (topics 22 and 23 notes).
- The built-in ssh-audit policies fail although nothing is weak (01 item 20): they want exact lists in order and a 4096-bit RSA host key. Source: lab-tested with ssh-audit 3.9.0.
- `ssh_deletekeys` is on by default, so a new instance ID brings new host keys (01 item 19). Source: `cc_ssh.py` line 100; lab-tested (topic 23 notes).
- sudoers names with a dot or a trailing `~` are skipped, also by sudo-rs (01 item 9). Source: sudo-rs 0.2.13 source.
- `%admin ALL=(ALL) ALL` is in Ubuntu's `/etc/sudoers` on both releases (01 item 8). Source: `rootfs/etc/sudoers`.

## Checklist rows

0.1 | 2FA on the provider account | must | once | human | nothing | own knowledge | The web console is a root shell; no server setting protects it. Not re-checked here.
0.2 | Know web console, rescue mode, snapshots; log in on the console once | must | once | human | nothing | lab-tested (topics 22 and 23 notes) for the console login | On a stock cloud image no account has a password, so the console login fails until you set one.
0.3 | Laptop key pair ed25519 | must | once | script | command | verified (accepted by all lists below) | Client side: topic 14.
0.4 | Second, offline backup key | rec | once | human | value: its public key line | own knowledge | Put it into `authorized_keys` together with the main key (3.5).
0.5 | Pick the release | must | once | human | nothing | verified (topic 19) | Debian 12 left regular support on 2026-07-12 (LTS until 2028-06-30). Prefer 13, 24.04 or 26.04.
1.1 | First login; change or clear the provider password | must | once | human | command: `chpasswd` on stdin | lab-tested | Stock Ubuntu images refuse a root password over SSH (`PermitRootLogin prohibit-password`, topic 23). A forced change blocks every command, also with a key.
1.2 | Compare the host key with the console and pin it | must | once | human | value: `known_hosts` line | lab-tested (topics 22 and 23 notes) | cloud-init prints the fingerprints between BEGIN/END markers on the console.
1.3 | Bootstrap key for the first account | must | once | human | command: `ssh-copy-id` | verified | Stock cloud images: use `ubuntu` or `debian`. Root's key there only prints a message and exits 142.
1.4 | Read-only inventory, SSH part | must | once | script | command (section "Check and undo") | lab-tested | Add the scan from the first NEW row below.
NEW | Scan for everything that beats `00-hardening.conf` | must | ongoing | script | command | lab-tested | `Match` lines, `AllowUsers` lines, lines above `Include`, missing `Include`, `SSHD_OPTS`, earlier-sorting files. Run it before 3.9 and after every openssh upgrade.
NEW | Wait for a new server without tripping penalties | must | once | script | command | lab-tested | Poll port 22 at most once per second, better every 5 s. After the first login run `cloud-init status --wait`.
NEW | Detect a forced password change before the first real command | must | once | script | command: run `true`, look at exit status and text | lab-tested | Text: `Password change required but no TTY available.`, exit 1.
3.1 | cloud-init settings `ssh_pwauth: false`, `ssh_deletekeys: false`, `disable_root: true` | must if cloud-init is there | once | script | file `/etc/cloud/cloud.cfg.d/99-local.cfg` | verified; lab-tested (topic 22 notes) | User-data from the provider overrides this file. Details: topic 5.
3.2 | Install `sudo` if missing | must | once | script | command | own knowledge (Debian minimal); verified (present on both Ubuntu images) | 26.04: `sudo` is sudo-rs 0.2.13, the classic one is `sudo.ws`.
3.3 | Admin user with a console password | must | once | script | command: `useradd`, `chpasswd` | lab-tested | Check the name first with `getent passwd <admin>; getent group <admin>`: about 20 harmless-looking names are taken.
NEW | No expiry on `<admin>`'s password | must | ongoing | script | command: `chage -M 99999 <admin>` | lab-tested | A baseline that sets a maximum age locks the tool out on that day, also with a key. Check: `chage -l <admin>` shows `Password expires : never`.
3.4 | Sudo rule `/etc/sudoers.d/90-<admin>` | must | once | script | file | lab-tested (topics 22 and 23 notes) | One plain line, mode 0440, no dot in the name.
3.5 | `authorized_keys` with main and backup key | must | once | script | file | lab-tested | 0700 and 0600, owner `<admin>`. sshd also reads `authorized_keys2`.
3.6 | Laptop alias | must | once | script | file | verified (one point) | Topic 14. `UpdateHostKeys` is off with a per-server `UserKnownHostsFile`; `IdentitiesOnly yes` is a must with `MaxAuthTries 3`.
3.7 | Fresh-session test, plus console login as `<admin>` | must | once | human | command | lab-tested (topics 22 and 23 notes) | `ssh -o ControlPath=none <alias> 'sudo -n true'`.
3.8 | Rollback timer before each sshd change | rec | ongoing | script | command: `systemd-run --on-calendar=…` | lab-tested (topics 22 and 23 notes) | `--on-active` starts again at every `daemon-reload`.
3.9 | `00-hardening.conf` | must | once | script | file | verified, lab-tested | 6 of the 20 lines repeat defaults; keep them, they also guard against later files.
3.10 | Edit `50-cloud-init.conf` | opt | once | script | command | lab-tested (topic 22 notes) | Cosmetic: a new instance ID rewrites it, and `00-` wins anyway.
3.11 | `sshd -t`, `sshd -T -C …`, then `systemctl reload ssh` | must | ongoing | script | command | lab-tested | Never `restart`. Compare the values for `<admin>` and for `root`.
NEW | Rollback and repair commands that also work while sshd is down | rec | ongoing | script | command (section "The complete lockout-safe order") | lab-tested (the cause); topic 22 notes (the repair) | On 24.04 `sshd -t` needs `/run/sshd`, which exists only while `ssh.service` runs. `sshd -t && …` then never gets to the second half.
NEW | Leave no broken or half-done sshd file behind | must | ongoing | script | command: `sshd -t` at the end of every run | verified | An automatic openssh upgrade or a reboot starts sshd with whatever is on disk.
3.12 | Negative tests: root refused, password refused | must | once | script | command | lab-tested | Cost 1 s of penalty each with `AllowUsers` set. Four wrong keys for `<admin>` within seconds block your address (10.x).
3.13 | Crypto drop-in, subtracting form | rec | once | built-in | file `01-crypto.conf` | lab-tested (9.6p1, 10.0p1, 10.2p1); verified for the 9.2 lists | One file for all releases. Topic 23: 10.2 defaults still give 6 fail lines in ssh-audit.
3.14 | Host keys: regenerate only when shared or older than the server | rec | once | script | nothing | verified | The crypto file already hides ECDSA, so no `HostKey` lines are needed.
3.15 | `ssh-audit` from the laptop | rec | ongoing | script | command | lab-tested (topics 22 and 23 notes) | Gate on "no `[fail]` line", not on exit 0.
3.16 | Move SSH off port 22 | opt | once | script | file and command | lab-tested on Ubuntu (topics 22 and 23 notes); Debian: verified from source only | Ubuntu: `daemon-reload` and `restart ssh.socket`. Debian: `reload ssh`.
NEW | Go back to a plain `ssh.service` on Ubuntu | opt | once | script | command | verified (package README), not tested | Mask the generator, one command, rollback timer armed.
3.17 | Lock root's password, remove root's keys | rec | once | script | command | verified; lab-tested (topic 22 notes) | Do the next row first on Debian.
NEW | Emergency shell on Debian with a locked root | rec (Debian) | once | built-in | two drop-in files | verified, not tested | `Environment=SYSTEMD_SULOGIN_FORCE=1` for `emergency.service` and `rescue.service`, or keep a long root password.
3.18 | Remove the default user and `90-cloud-init-users` | rec | once | script | command | lab-tested (topic 22 notes) | Comes back on a new instance ID.
3.19 | Penalty-aware retry in the tool | must | ongoing | script | value: wait times | lab-tested | After 2 failures stop; wait 30 to 60 s; do not match on one error text.
NEW | Write server files through a temporary file, never by piping into `install /dev/stdin` | must | ongoing | script | command | lab-tested | On 26.04 the pipe form fails as soon as the target exists; the first run hides it.
NEW | `PerSourcePenaltyExemptList <admin-ip>` | opt | once | built-in | one line in a 9.8+ only file | lab-tested | Only with a fixed address. Makes sshd 9.6 refuse the file, so never put it in the shared drop-in.
NEW | Check for `/etc/sudoers-rs` on 26.04 | rec | ongoing | script | command: `test ! -e /etc/sudoers-rs` | verified | If it exists, sudo-rs reads it instead of `/etc/sudoers`.
NEW | Look for key sources outside `authorized_keys` | rec | ongoing | script | command | verified | `authorized_keys2`, `AuthorizedKeysCommand`, `AuthorizedKeysFile`, `TrustedUserCAKeys` in `sshd -T`.
NEW | Temporary NOPASSWD rule, removed after setup | opt | once | script | file, timer | own knowledge | Useful only if you later work by hand with a password. Remove it with a timer, not only at the end of the run.
NEW | Bring your own host key in user-data (`ssh_keys`) | opt | once | script | user-data block | verified, not tested | Fingerprint known before the first connection. The private key then sits in the provider's metadata.
3.20 | TOTP, FIDO2, certificates | opt | once | human | nothing | own knowledge | Not re-checked. TOTP needs a change of `AuthenticationMethods publickey`.

## Which sshd options change anything, and which exist where

### Takeaway

Round 1's file is valid on OpenSSH 9.6p1, 10.0p1 and 10.2p1 (lab-tested with `sshd -t`) and on 9.2p1 (all keywords exist in its source). The compiled defaults of all 20 options are the same in the four versions. Six lines repeat what is already set. Keep them anyway: first value wins, so they also protect against a later file. The penalty options are the only ones that must stay out of a shared file, because 9.2 and 9.6 do not know them.

### Cited Findings

Defaults come from `fill_default_server_options()` in `servconf.c` at the tags [V_9_2_P1](https://github.com/openssh/openssh-portable/blob/V_9_2_P1/servconf.c), [V_9_6_P1](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/servconf.c), [V_10_0_P2](https://github.com/openssh/openssh-portable/blob/V_10_0_P2/servconf.c) and [V_10_2_P1](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/servconf.c) (verified). "Distribution" = the active lines of the packaged `sshd_config` (`/home/user/lab/ubuntu-defaults/{noble,resolute}/rootfs/etc/ssh/sshd_config`; for Debian the list in [sshd_config(5) trixie](https://manpages.debian.org/trixie/openssh-server/sshd_config.5.en.html) and [bookworm](https://manpages.debian.org/bookworm/openssh-server/sshd_config.5.en.html)).

| Option | Our value | Compiled default (9.2, 9.6, 10.0, 10.2) | Distribution sets | Does our line change anything? |
|---|---|---|---|---|
| `PermitRootLogin` | `no` | `prohibit-password` | nothing (a comment); providers often add `yes` | **Yes** |
| `PubkeyAuthentication` | `yes` | `yes` | nothing | No |
| `PasswordAuthentication` | `no` | `yes` | Debian: nothing. Ubuntu cloud image: `no` in `60-cloudimg-settings.conf`. cloud-init: `yes` or `no` in `50-cloud-init.conf` | **Yes**, except on an untouched Ubuntu cloud image |
| `KbdInteractiveAuthentication` | `no` | `yes` | `no` | No |
| `AuthenticationMethods` | `publickey` | `any` | nothing | **Yes** |
| `PermitEmptyPasswords` | `no` | `no` | nothing | No |
| `AllowUsers` | `<admin>` | empty (all) | nothing | **Yes** |
| `MaxAuthTries` | `3` | `6` | nothing | **Yes** (the client then needs `IdentitiesOnly yes`) |
| `LoginGraceTime` | `30` | `120` | nothing | **Yes** |
| `X11Forwarding` | `no` | `no` | `yes` | **Yes** |
| `AllowAgentForwarding` | `no` | `yes` | nothing | **Yes** |
| `AllowTcpForwarding` | `no` | `yes` | nothing | **Yes** |
| `AllowStreamLocalForwarding` | `no` | `yes` | nothing | **Yes** |
| `PermitTunnel` | `no` | `no` | nothing | No |
| `GatewayPorts` | `no` | `no` | nothing | No |
| `PermitUserEnvironment` | `no` | `no` | nothing | No |
| `ClientAliveInterval` | `300` | `0` (off) | nothing | **Yes** |
| `ClientAliveCountMax` | `2` | `3` | nothing | **Yes** (only together with the interval) |
| `LogLevel` | `VERBOSE` | `INFO` | nothing | **Yes** |
| `DebianBanner` | `no` | `yes` (Debian patch) | nothing | **Yes**, cosmetic |

Other active lines of the distribution: `Include /etc/ssh/sshd_config.d/*.conf` (first line), `UsePAM yes`, `PrintMotd no`, `AcceptEnv LANG LC_*` (10.x adds `COLORTERM NO_COLOR`), `Subsystem sftp /usr/lib/openssh/sftp-server` (verified, same files).

Useful defaults that round 1's file leaves alone (verified, same source): `MaxStartups 10:30:100`, `PerSourceMaxStartups none`, `StrictModes yes`, `UseDNS no`, `RequiredRSASize 1024`, `ChannelTimeout none`, `UnusedConnectionTimeout 0`.

`sshd -T` prints `permitrootlogin without-password` on 9.6 for the value that 10.2 prints as `prohibit-password`. A comparison must accept both (verified and lab-tested; the name in the output changed in 10.1). `debianbanner` appears in the output only from the Debian package 9.5p1-1 on, so not on Debian 12 (verified, `debian/changelog`).

**Which keyword exists where** (verified: keyword table in `servconf.c` at each tag):

| Keyword | Debian 12 (9.2p1) | Ubuntu 24.04 (9.6p1) | Debian 13 (10.0p1) | Ubuntu 26.04 (10.2p1) | New in |
|---|---|---|---|---|---|
| `RequiredRSASize`, `ChannelTimeout`, `UnusedConnectionTimeout`, `PerSourceMaxStartups`, `PerSourceNetBlockSize` | yes | yes | yes | yes | 9.2 or earlier |
| `PerSourcePenalties`, `PerSourcePenaltyExemptList`, `PAMServiceName`, `SshdSessionPath` | no | no | yes | yes | 9.8 |
| `RefuseConnection` | no | no | yes | yes | 9.9 |
| `SshdAuthPath` | no | no | yes | yes | 10.0 |
| `GSSAPIDelegateCredentials` | no | no | no | no | 10.3 |
| `DebianBanner` | yes | yes | yes | yes | Debian patch |

**Keywords inside `PerSourcePenalties`** (verified):

| OpenSSH | Accepted | Defaults |
|---|---|---|
| 9.8 | `crash`, `authfail`, `noauth`, `grace-exceeded`, `max`, `min`, `max-sources4`, `max-sources6`, `overflow`, `overflow6` | `grace-exceeded` 20 s |
| 9.9 to 10.2 (Debian 13, Ubuntu 26.04) | the same plus `refuseconnection` | crash 90, authfail 5, noauth 1, grace-exceeded 10, refuseconnection 10, min 15, max 600 s, 65536 sources, overflow permissive |
| 10.3 and later (`trixie-backports` has 10.6p2) | the same plus `invaliduser` | the same plus invaliduser 5 s |

Any other word stops sshd with `unsupported PerSourcePenalties keyword` (verified; lab-tested in the topic 23 notes).

Not allowed inside a `Match` block: `LoginGraceTime`, `PermitUserEnvironment`, `DebianBanner`, `MaxStartups`, all `PerSource*`, `UsePAM`, `StrictModes`, `UseDNS`. Every other option of round 1's file can be overridden by a `Match` block (verified, `SSHCFG_GLOBAL` and `SSHCFG_ALL` flags in `servconf.c`).

### Inferences

- Two optional lines are safe everywhere and cheap: `MaxStartups 10:30:60` limits half-open logins, `DisableForwarding yes` replaces the forwarding lines. Neither is needed.
- `ChannelTimeout` and `UnusedConnectionTimeout` are not worth it for one admin. A wrong value cuts long runs of the tool.
- A file for 9.8 and later only (for example `05-penalties.conf`) is the right place for `PerSourcePenaltyExemptList`, never the shared file.

### Gaps

- Debian's `sshd_config` was read through its man page, not as a file.
- Whether the current Debian cloud images still write `PasswordAuthentication no` and `ClientAliveInterval 120` into `sshd_config` (own knowledge from older images) could not be checked. The scan below finds it on a real server.

## How sshd chooses a value, and when `00-hardening.conf` does not win

### Takeaway

For most keywords the first value read wins, and files in `sshd_config.d` are read in byte order of their names at the place of the `Include` line. That makes `00-` the winner in the normal case. Eight cases break it. A tool must check the result with `sshd -T -C` for `<admin>` and for `root`, not the files.

### Cited Findings

Rules (verified in `servconf.c`, [10.2](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/servconf.c); the same code in 9.2, 9.6 and 10.0):

1. Single-value keywords: first value wins.
2. These add up over all files: `Port`, `ListenAddress`, `HostKey`, `HostCertificate`, `AcceptEnv`, `AllowUsers`, `DenyUsers`, `AllowGroups`, `DenyGroups`. Source comment: "appends to list; doesn't respect first-match-wins".
3. `Match` blocks are evaluated per connection. Values from matching blocks replace the global values, wherever the file sorts (`parse_server_match_config`).
4. A `Match` block in an included file ends with that file ("Don't let included files clobber the containing file's Match state").
5. Relative `Include` paths are read below `/etc/ssh`.

Cases I ran with round 1's file as `00-hardening.conf` on the image binaries of both Ubuntu releases (lab-tested; same result on 9.6p1 and 10.2p1 unless noted):

| Case | Result |
|---|---|
| Setting **above** the `Include` line in `sshd_config` | It wins. `PasswordAuthentication yes` is live |
| `Include` line missing (an old or provider-made `sshd_config`) | All drop-ins are ignored without a message |
| `Match all` with `PermitRootLogin yes` in `99-x.conf` | It wins for everybody. Plain `sshd -T` shows it |
| `Match User root` with `PermitRootLogin yes` in `99-x.conf` | It wins for root. **Plain `sshd -T` still prints `no`.** Only `sshd -T -C user=root,host=x,addr=<ip>` shows it |
| `AllowUsers root backup` in `99-x.conf` | Added to your list |
| `SSHD_OPTS="-o PasswordAuthentication=yes"` in `/etc/default/ssh` | It wins (tested as a command line option; both units pass `$SSHD_OPTS`) |
| `00-Hard.conf`, `0-x.conf` | They sort **before** `00-hardening.conf` and win. `00.conf` sorts after it |
| `Include` placed after a `Match` line | sshd refuses to start: `Directive 'LoginGraceTime' is not allowed within a Match block`, exit 255 |
| File without `.conf`, or with a leading dot | Ignored |
| `AuthenticationMethods any` inside `Match all` | 9.6: error, exit 255. 10.2: accepted, and it removes the second lock |

Who writes what, and when (verified):

| File | Writer | When | Content |
|---|---|---|---|
| `/etc/ssh/sshd_config` | package script through `ucf` (`debian/openssh-server.postinst`) | install and upgrade; an edited file is kept or asked about | see above |
| `50-cloud-init.conf` (0600) | cloud-init `cc_set_passwords` | once per instance ID, if `ssh_pwauth` is `true` or `false` | `PasswordAuthentication yes` or `no` |
| `60-cloudimg-settings.conf` | Canonical's image build | at build time | `PasswordAuthentication no` |
| provider files | the provider's image or panel | unknown | usually `PermitRootLogin yes`, `PasswordAuthentication yes` (own knowledge) |

cloud-init writes the drop-in only if `sshd_config` has a line that starts with `Include /etc/ssh/sshd_config.d/*.conf`. Otherwise it edits `sshd_config` itself. The logic is the same in 22.4.2 (Debian 12), 25.1.4 (Debian 13) and 26.2 (both Ubuntu releases). It restarts ssh only if ssh is already active (verified: `/home/user/lab/ubuntu-defaults/resolute/rootfs/usr/lib/python3/dist-packages/cloudinit/config/cc_set_passwords.py` and `ssh_util.py`; upstream tags [22.4.2](https://github.com/canonical/cloud-init/blob/22.4.2/cloudinit/config/cc_set_passwords.py), [25.1.4](https://github.com/canonical/cloud-init/blob/25.1.4/cloudinit/config/cc_set_passwords.py)).

Scan before the hardening step (read-only). "Done" = no output from the first four commands, and the expected values from the last two:

```sh
cd /etc/ssh
grep -HniE '^[[:space:]]*(match|allowusers|denyusers|allowgroups|denygroups)\b' sshd_config sshd_config.d/*.conf | grep -v '00-hardening.conf'
sed -n '1,/^[[:space:]]*Include/p' sshd_config | grep -vE '^[[:space:]]*(#|$|Include)'   # settings above Include
grep -qE '^[[:space:]]*Include[[:space:]]+/etc/ssh/sshd_config\.d/\*\.conf' sshd_config || echo 'NO INCLUDE LINE'
grep -HE '^SSHD_OPTS=.+' /etc/default/ssh | grep -vE '=("")?$'
LC_ALL=C ls sshd_config.d/*.conf | head -n1       # must print sshd_config.d/00-hardening.conf
for u in <admin> root; do sshd -T -C user=$u,host=x,addr=<admin-ip> | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|authenticationmethods|allowusers) '; done
```

### Inferences

- If the scan finds a setting above `Include` or a `Match` block, the clean fix is to comment that line out in the provider's file, with a backup next to it. `ucf` will then treat `sshd_config` as edited by you, which it already was.
- `DenyUsers root` would be a third lock that also adds up. Not needed with `AllowUsers`.
- `Match` inside a drop-in is safe for the other files. Round 1's advice "no `Match` in drop-ins" is still good, because `sshd -T` without `-C` hides it.

### Gaps

- What individual providers write is not covered; the scan is the answer to that.

## Socket activation: ports, reload, restart, plain service, Debian

### Takeaway

On both Ubuntu releases systemd owns the listening socket. sshd takes it over and ignores `Port` and `ListenAddress`. A small generator turns those two options into a drop-in for `ssh.socket`, but only at boot and at `systemctl daemon-reload`. Everything else in the config follows a normal `systemctl reload ssh`. On Debian there is no generator and `ssh.service` listens itself.

### Cited Findings

**The parts on Ubuntu** (verified: `/home/user/lab/ubuntu-defaults/{noble,resolute}/rootfs/usr/lib/systemd/system/ssh.socket` and `ssh.service`; `debian/patches/` of `1:9.6p1-3ubuntu13.20` and `1:10.2p1-2ubuntu3.8`):

- `ssh.socket` (the same file in both): `ListenStream=0.0.0.0:22`, `ListenStream=[::]:22`, `BindIPv6Only=ipv6-only`, `Accept=no`, `FreeBind=yes`. It is enabled, and `ssh.service` requires it (`/etc/systemd/system/ssh.service.requires/ssh.socket`). So stopping or restarting the socket also stops or restarts the service.
- `ssh.service`: `ExecStartPre=/usr/sbin/sshd -t`, `ExecStart=/usr/sbin/sshd -D $SSHD_OPTS`, `ExecReload=/usr/sbin/sshd -t`, then `kill -HUP $MAINPID`, `KillMode=process`, `Restart=on-failure`, `RestartPreventExitStatus=255`, `Type=notify`. It is disabled and starts with the first connection.
- `sshd-socket-generator` (the same C source in both): reads the sshd config with sshd's own parser and writes `/run/systemd/generator/ssh.socket.d/addresses.conf` with an empty `ListenStream=` and one line per address and port. With only default values it writes nothing.
- In sshd: `if (systemd_num_listen_fds > 0) setup_systemd_socket(); else listen_on_addrs();`, and the sockets are kept across SIGHUP. That is why a reload never moves the port, and why `sshd -T | grep port` can show a port nobody listens on. Check with `ss`.

**What each command does** (lab-tested, topics 22 and 23 notes; the reason is verified in the unit files):

| Command | Open sessions | New config | Port and address | With a broken config |
|---|---|---|---|---|
| `systemctl reload ssh` | stay | applied | not moved on Ubuntu, moved on Debian (source) | refused, exit 1, old config stays live |
| `systemctl restart ssh.service` | stay (`KillMode=process`) | applied | not moved on Ubuntu | sshd stays down; on Ubuntu the socket then fails with `service-start-limit-hit` and nothing listens |
| `systemctl daemon-reload` | stay | no | only the generated file is written | no drop-in is written, so port 22 comes back at the next socket restart (inference from the generator code) |
| `systemctl restart ssh.socket` | stay | applied (it restarts the service too) | moved, if `daemon-reload` ran before | same danger as `restart ssh.service` (inference) |

Repair after a failed restart on Ubuntu, from the console (lab-tested, topic 22 notes): fix the file, then `systemctl reset-failed ssh.service ssh.socket; systemctl restart ssh.socket; systemctl start ssh.service`.

**`sshd -t` needs `/run/sshd`** (lab-tested on 9.6p1). The folder comes from `RuntimeDirectory=sshd` in `ssh.service`, so on 24.04 it exists only while the service runs. On the web console after a boot without any SSH login, or after a failed restart, `sshd -t` and `sshd -T` stop with `Missing privilege separation directory: /run/sshd`, exit 255. That looks like a broken config and is none. Run `mkdir -p /run/sshd` first. 26.04 has a `tmpfiles.d` entry that creates it at boot (verified, rootfs). Debian was not checked; the harmless `mkdir -p` covers it.

**Port change on Ubuntu** (lab-tested, topics 22 and 23 notes): both ports in `02-port.conf`, open the firewall, then

```sh
sshd -t && systemctl daemon-reload && systemctl restart ssh.socket
ss -Hltnp 'sport = :22 or sport = :<new-port>'      # both ports, IPv4 and IPv6
```

Why exactly these steps: `sshd -t` because the restart is the dangerous verb; `daemon-reload` because only then the generator runs; `restart ssh.socket` because only systemd can open the new port, and it pulls the service along.

**Port change on Debian** (verified from sshd source and unit file, not tested): `sshd -t && systemctl reload ssh`, then the same `ss` line. On SIGHUP sshd closes its own listeners, runs itself again and opens the ports of the new config. `ListenAddress` works the same way. If the new port is taken, sshd logs `Bind to port … failed` and keeps the others. If no port could be opened it exits (`Cannot bind any address`), so keep `Port 22` in the file during the test.

**Updates.** Ubuntu's package script runs `systemctl daemon-reload` and restarts `ssh.socket` (or `ssh.service` if that one is enabled) at every upgrade of `openssh-server` (verified, `debian/openssh-server.postinst`). So a broken or half-done file that you left behind becomes live, or takes sshd down, at the next unattended upgrade or at the next reboot.

**Back to a plain service on Ubuntu** (verified, `debian/README.Debian` of both packages; not tested). As one command, with the rollback timer armed:

```sh
mkdir -p /etc/systemd/system-generators && ln -sf /dev/null /etc/systemd/system-generators/sshd-socket-generator \
  && systemctl daemon-reload && systemctl disable --now ssh.socket && systemctl enable --now ssh.service
```

Undo: `rm /etc/systemd/system-generators/sshd-socket-generator; systemctl daemon-reload; systemctl disable --now ssh.service; systemctl enable --now ssh.socket`. There is little reason to do it. The one gain: the port then follows a normal reload, as on Debian.

**Debian.** "Make systemd socket activation the default" with all its parts (generator, changed `ssh.socket`, changed install rules) is listed as Ubuntu's difference from Debian in every merge entry of the Ubuntu changelog (verified, `debian/changelog` in `1:10.2p1-2ubuntu3.8`). Debian ships an `ssh.socket` too, as an option, and tests it (Debian entry 1:9.8p1-2).

**New units on 26.04** (verified, rootfs): `sshd-keygen.service` (creates missing host keys at boot), `ssh-access.target`, `sshd@.service` and systemd's `systemd-ssh-generator` (sockets for virtual machines, not for the network), and the alias `sshd.service`. On 24.04 the name `sshd.service` exists only while `ssh.service` is enabled. Always use the name `ssh`.

### Inferences

- Debian 12 and 13 enable `ssh.service` and leave `ssh.socket` off. This follows from the changelog; the Debian package itself could not be opened here.
- A tool can decide by one question: `systemctl is-active ssh.socket`. `active` means the Ubuntu sequence, `inactive` the Debian one. That also covers an Ubuntu server where somebody went back to the plain service.

### Gaps

- The Debian sequence needs a live test.

## OpenSSH 9.8 and later: split binaries and penalties per address

### Takeaway

Debian 13 and Ubuntu 26.04 count failures per address. Four failed logins within a few seconds block the whole address for about 20 s, and the right key is refused too. A tool stays clear of it with four habits: one shared connection, only the right key offered, at most two failing logins in a row, and slow polling.

### Cited Findings

**The split.** From 9.8 on, `sshd` is only the listener and starts `sshd-session` per connection. From 10.0 on, the code that handles a client before login is in a third program, `sshd-auth` (verified: release notes in `debian/changelog` 1:9.8p1-1 and 1:10.0p1-1; https://www.openssh.com/releasenotes.html). Practical effect: log lines about logins carry the name `sshd-session`, and "log messages may now come from sshd-auth". Read logs with `journalctl -u ssh`, not `-t sshd`.

**The arithmetic** (verified: [`srclimit.c`](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/srclimit.c), [`sshd.c`](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/sshd.c), [`monitor.c`](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/monitor.c)):

- One penalty per connection, set when the connection ends. A connection that ends in a login costs nothing, even after wrong keys in the same connection.
- The seconds add up per address (IPv4 /32, IPv6 /128 by default) and run down in real time. The sum is capped at `max` (10 min).
- The block starts when **more than** 15 s (`min`) are outstanding and lasts until the whole sum has run out.
- Refused connections are dropped before a login process exists. They add nothing, so retrying does not make the block longer.
- Just before it closes a refused connection, the server sends the plain line `Not allowed at this time`. The same line comes from a full `MaxStartups` queue. 9.2 and 9.6 send `Exceeded MaxStartups` there.

**What costs how much** (lab-tested on the 26.04 sshd with round 1's settings, a fresh server per case):

| Connection | Penalty |
|---|---|
| Wrong key for `<admin>` | 5 s (`authfail`) |
| Root with any key, while `AllowUsers <admin>` is set | 1 s (`noauth`): root is treated like an unknown user |
| Root with a wrong key, no `AllowUsers` line | 5 s |
| Unknown user name | 1 s |
| Client that only offers passwords, server is key-only | 1 s |
| `ssh-keyscan`, a TCP connect, a port scan | 1 s |
| Wrong key, then the right key, in one connection | 0 |

**Observed** (lab-tested, loopback, 26.04 sshd): failures at 0, 0.7, 0.9 and 1.1 s; blocked from 1.2 s; right key refused until 19.4 s, accepted at 21.9 s. Server log: `activating ipv4 penalty of 20 seconds` and `drop connection #0 … penalty: failed authentication`. This matches the arithmetic: 4 × 5 = 20 s; after three failures exactly 15 s or less are outstanding, which is not "more than 15".

The client text varies: `Connection closed by <ip> port <port>` (topic 23 notes), `kex_exchange_identification: read: Connection reset by peer`, or nothing with `LogLevel=ERROR`. The exit status is always 255.

**Bursts block too** (lab-tested): 5 × `ssh-keyscan` plus 20 plain TCP connects in one burst gave `activating … 16 seconds … connections without attempting authentication`. A loop that waits for port 22 must not connect more than once per second.

**`MaxAuthTries 3` with several keys in the agent** (lab-tested): three wrong keys offered before the right one gives `Too many authentication failures` on every connection, and a block after the fourth. `IdentitiesOnly yes` plus one `IdentityFile` solves it.

**Exempt list** (lab-tested): with `PerSourcePenaltyExemptList` covering the client, 8 failures gave no penalty. Takes addresses and CIDR ranges ([sshd_config(5) trixie](https://manpages.debian.org/trixie/openssh-server/sshd_config.5.en.html)). It is global only and unknown to 9.2 and 9.6, so it needs its own file, for example `/etc/ssh/sshd_config.d/05-penalties.conf`. Use it only with a fixed address of your own.

**Log level.** At `INFO` you see "activating" and "drop connection" lines. At `VERBOSE` also the first `deferred penalty` of an address. Later additions show only at `DEBUG` (verified, `srclimit_penalise()`).

### Inferences

What the tool should do:

1. Use one shared connection (`ControlMaster`) for all commands. Then one login serves hundreds of commands.
2. Offer exactly one key (`IdentitiesOnly yes`).
3. Treat exit status 255 without a running master as "connection problem", never as "command failed". Do not match on one text.
4. After two failures in a row, stop and look for the cause. If a retry makes sense, wait 30 s, then 60 s. 25 s is enough after four plain failures, but someone behind the same address (home NAT) may add to the sum.
5. To tell a penalty from a dead server, open the port once and read the first line. `SSH-2.0-…` = sshd talks to you. `Not allowed at this time` = penalty or full queue. No answer = firewall or network. The test itself costs 1 s, which can be the one second that starts a block.
6. Negative tests (3.12) are cheap: root and password-only cost 1 s each with round 1's file.

### Gaps

- 10.0p1 was run in Ubuntu 25.10's build, not in Debian's: same defaults in `sshd -T`, same refusal of `invaliduser`, same block (root test 1 s, three wrong keys 15 s, one port probe 1 s, then `activating ipv4 penalty of 16 seconds`). `srclimit.c` differs from 10.2 only in log calls.

## Crypto: default lists, what to trim, one file for all versions

### Takeaway

The ciphers need no change. Worth removing on every version: NIST-curve key exchange, the ECDSA host key, SHA-1 MACs, 64-bit MAC tags. On 9.2 and 9.6 also the finite-field Diffie-Hellman groups. Write the drop-in as "defaults minus these names". Then the same file is valid on all four versions, and a release upgrade adds its new algorithms by itself.

### Cited Findings

**Default lists of the server** (verified: `myproposal.h` at [V_9_2_P1](https://github.com/openssh/openssh-portable/blob/V_9_2_P1/myproposal.h), [V_9_6_P1](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/myproposal.h), [V_10_0_P2](https://github.com/openssh/openssh-portable/blob/V_10_0_P2/myproposal.h), [V_10_2_P1](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/myproposal.h); Debian man pages [bookworm](https://manpages.debian.org/bookworm/openssh-server/sshd_config.5.en.html), [trixie](https://manpages.debian.org/trixie/openssh-server/sshd_config.5.en.html)):

| | 9.2p1 (Debian 12) and 9.6p1 (Ubuntu 24.04) | 10.0p1 (Debian 13) and 10.2p1 (Ubuntu 26.04) |
|---|---|---|
| Key exchange | `sntrup761x25519-sha512@openssh.com`, `curve25519-sha256` (and `@libssh.org`), `ecdh-sha2-nistp256/384/521`, `diffie-hellman-group-exchange-sha256`, group16, group18, group14 | `mlkem768x25519-sha256`, `sntrup761x25519-sha512` (and `@openssh.com`), `curve25519-sha256` (and `@libssh.org`), `ecdh-sha2-nistp256/384/521`. No finite-field groups |
| Ciphers | ChaCha20-Poly1305, AES-CTR, AES-GCM | the same six, GCM before CTR |
| MACs | umac-64-etm, umac-128-etm, sha2-256-etm, sha2-512-etm, **sha1-etm**, umac-64, umac-128, sha2-256, sha2-512, **sha1** | the same |
| Host key and user key types | Ed25519, ECDSA, FIDO types, RSA with SHA-2. No `ssh-rsa` (SHA-1), no DSA by default | the same; DSA code is gone since 10.0 |

Debian 12's package also accepts the name `sntrup761x25519-sha512` without the suffix, which upstream 9.2 does not have (verified: its man page lists it first).

**Recommended file**, `/etc/ssh/sshd_config.d/01-crypto.conf` (root, 0644), the same for all four:

```sshd
# Defaults minus weak or old names. Valid on OpenSSH 9.2 to 10.x.
KexAlgorithms -ecdh-sha2-nistp*,diffie-hellman-*
MACs -hmac-sha1*,umac-64*,umac-128@openssh.com,hmac-sha2-256,hmac-sha2-512
HostKeyAlgorithms -ecdsa-*,sk-ecdsa-*
PubkeyAcceptedAlgorithms -ecdsa-*
RequiredRSASize 3072
```

Effective result (lab-tested, `sshd -t` exit 0 and `sshd -T` on both Ubuntu binaries):

| | 24.04 | 26.04 |
|---|---|---|
| `kexalgorithms` | `sntrup761x25519-sha512@openssh.com`, `curve25519-sha256`, `curve25519-sha256@libssh.org` | `mlkem768x25519-sha256`, `sntrup761x25519-sha512`, `sntrup761x25519-sha512@openssh.com`, `curve25519-sha256`, `curve25519-sha256@libssh.org` |
| `macs` | `umac-128-etm@openssh.com`, `hmac-sha2-256-etm@openssh.com`, `hmac-sha2-512-etm@openssh.com` | the same |
| host keys offered | Ed25519, RSA with SHA-2 | the same |

A fixed list is fragile in both directions. A name the version does not know stops sshd: `mlkem768x25519-sha256` on 9.6p1 gives `Bad SSH2 KexAlgorithms`, exit 255 (lab-tested). Round 1's fixed 9.x list, left in place on 10.2p1, gives only `sntrup761…@openssh.com` and `curve25519-sha256`: no `mlkem768x25519-sha256` (lab-tested, `sshd -T`).

**What ssh-audit 3.9.0 objects to** (lab-tested against the image binaries on loopback, `--skip-rate-test`; reasons read in its database):

| Setting | 24.04 | 26.04 | What the lines say |
|---|---|---|---|
| Defaults | 6 fail, exit 3 | 6 fail, exit 3 | three NIST curves in the key exchange and the ECDSA host key ("suspected as being backdoored by the U.S. National Security Agency"), two SHA-1 MACs. Warnings: 64-bit tags, encrypt-and-MAC modes, every key exchange that is not post-quantum, group14 (2048 bit) |
| File above | 0 fail, 2 warn, exit 2 | 0 fail, 2 warn, exit 2 | both warnings: `curve25519-sha256` "does not provide protection against post-quantum attacks" |
| File above with `KexAlgorithms -ecdh-sha2-nistp*,diffie-hellman-*,curve25519-*` | 0 and 0, **exit 0** | 0 and 0, **exit 0** | nothing; an OpenSSH 9.6 client still connects with sntrup761 |

- The built-in policies ("Hardened Ubuntu Server 24.04 LTS (version 2)", "… 26.04 LTS (version 1)") fail in all three cases. They compare exact lists **in order** (ciphers, key exchange, MACs) and want a 4096-bit RSA host key. A failed policy is not a weakness (lab-tested).
- The development version of ssh-audit no longer fails the NIST curves but warns about every host key that is not post-quantum. Exit 0 will then be out of reach for everybody (verified: `src/ssh_audit/ssh2_kexdb.py` on [master](https://github.com/jtesta/ssh-audit)). So the tool should gate on its own expected list from `sshd -T`, and use ssh-audit only as "no `[fail]` line".

**`/etc/ssh/moduli`.** It is a conffile of `openssh-server` (verified, `Conffiles:` in both `var/lib/dpkg/status`). Only `diffie-hellman-group-exchange-*` uses it. The file above removes that method, and 10.x servers do not offer it by default. So leave the file alone: an edit would make a later package update ask a question. The packaged file still has 2047-bit lines (71 of 454 on 24.04, 57 of 426 on 26.04).

**RSA sizes.** The default minimum is 1024 bits. The packages create a 3072-bit RSA host key (`ssh-keygen -t rsa` without `-b`, `debian/openssh-server.postinst`; lab-tested: ssh-audit reports 3072). With `RequiredRSASize 3072` a **2048-bit user key is refused**. If a provider or an old laptop key is RSA 2048, that is a lockout. Check first: `ssh-keygen -lf /home/<admin>/.ssh/authorized_keys` must show no RSA key below 3072.

### Inferences

- Do not use the post-quantum-only variant unless every client is OpenSSH 8.5 or later (9.9 or later for ML-KEM). Phone apps and Python SSH libraries may fail to connect. Which client libraries can do it belongs to topic 14.
- ECDSA from NIST curves is not known to be broken. Removing it is cleanup, and costs nothing with OpenSSH clients.
- Undo: delete the file, `sshd -t && systemctl reload ssh`. Open sessions are not affected.

### Gaps

- On 10.0p1 (Ubuntu 25.10's build) the file passes `sshd -t` and gives the same lists as on 26.04 (lab-tested). It was not run on 9.2p1. A pattern that matches nothing is no error (lab-tested: `diffie-hellman-*` on 10.x), and all patterns match names in the 9.2 list.

## sudo: which one, what differs, and how a tool should become root

### Takeaway

Ubuntu 26.04 is the only release here whose `sudo` is sudo-rs. The one line the tool needs, `<admin> ALL=(ALL:ALL) NOPASSWD: ALL`, works the same everywhere. For a tool that runs `ssh <alias> "sudo -n …"` this is the honest choice: whoever holds the key is root, and a password stored on the same laptop hardly changes that. The better protection is a passphrase on the key, no agent forwarding, and no service that runs as `<admin>`.

### Cited Findings

**Versions** (verified: `var/lib/dpkg/status` of both images; Debian from topic 19):

| Release | `sudo` | Also there |
|---|---|---|
| Ubuntu 24.04 | sudo 1.9.15p5 | – |
| Ubuntu 26.04 | sudo-rs 0.2.13 (`/usr/bin/sudo` → `/etc/alternatives/sudo` → `/usr/lib/cargo/bin/sudo`) | classic sudo 1.9.17p2 as `sudo.ws` and `visudo.ws` |
| Debian 13 | sudo 1.9.16p2 | package `sudo-rs` 0.2.5, optional |
| Debian 12 | sudo 1.9.13p3 | – |

**Shipped rules on both Ubuntu images** (verified, `rootfs/etc/sudoers`): `Defaults env_reset, mail_badpass, secure_path="…:/snap/bin", use_pty`; `root ALL=(ALL:ALL) ALL`; `%admin ALL=(ALL) ALL`; `%sudo ALL=(ALL:ALL) ALL`; `@includedir /etc/sudoers.d` at the end. `/etc/sudoers.d` holds only `README`. cloud-init adds `90-cloud-init-users` with `ubuntu ALL=(ALL) NOPASSWD:ALL` at first boot.

**Settings sudo-rs 0.2.13 knows** (verified: [`src/defaults/mod.rs`](https://github.com/trifectatechfoundation/sudo-rs/blob/v0.2.13/src/defaults/mod.rs) and its README):

- Works: `use_pty` (on), `pwfeedback` (on), `rootpw`, `targetpw`, `noexec`, `noninteractive_auth`, `setenv`, `apparmor_profile`, `umask`, `umask_override`, `passwd_tries` (3), `passwd_timeout` (5 min), `timestamp_timeout` (15 min), `secure_path`, `editor`, `env_editor`, `env_keep`, `env_check`.
- Accepted and ignored: `env_reset` (always on), `mail_badpass`, `mailerpath`, `lecture`, `insults`, `visiblepw`, `fqdn`, `ignore_dot`, `verifypw`, `env_delete`, `always_set_home`, `always_query_group_plugin`, `match_group_by_gid`.
- Everything else is an unknown setting: an error line at every call, the rest of the rules stays in force. That includes `!authenticate`, `logfile`, `log_input`, `log_output`, `requiretty`, `syslog` (lab-tested, topic 23 notes).
- `@include`, `@includedir` and the `#` forms work, in name order. Names with a dot or a trailing `~` are skipped. Wildcards only as the last argument. No `sudo -E`. Logs go to syslog only.
- **If `/etc/sudoers-rs` exists, sudo-rs reads it instead of `/etc/sudoers`.** Check: `test ! -e /etc/sudoers-rs`.

**Same call, two programs** (lab-tested in private overlays of the image files, as a normal user, without a terminal; classic = 1.9.15p5 on 24.04 and 1.9.17p2 on 26.04, both the same):

| Call | sudo-rs 0.2.13 | classic sudo |
|---|---|---|
| `sudo -n true`, password needed | `sudo: interactive authentication is required`, exit 1 | `sudo: a password is required`, exit 1 |
| `sudo true`, no terminal | `sudo: A terminal is required to authenticate`, exit 1 | `sudo: a terminal is required to read the password; either use …`, exit 1 |
| `sudo -S -p ''`, right password on stdin | works, but prints an empty line | works |
| password line on stdin, then more data | the command gets the rest | the same |
| `sudo -S -p 'X:'` | prompt is `[sudo: X:] Password: ` | prompt is `X:` |
| wrong password | `sudo: Authentication failed, try again.`, exit 1 | `Sorry, try again.`, `sudo: 1 incorrect password attempt`, exit 1 |
| `sudo -A` with `SUDO_ASKPASS=/path` | works | works |
| second `ssh` call after a good password | password needed again | the same |
| second `sudo` in the same shell | password needed again | cached for 15 min |
| `env_keep += "FOO"`, `secure_path=…`, `Defaults:<user> !use_pty`, nested `@includedir` | work | work |
| `Defaults:<user> timestamp_timeout=0` | accepted | works |
| `sudo FOO=bar cmd`, `--preserve-env=FOO` with `NOPASSWD: ALL` | work | work |

sudo's own failure and a failing command both give exit 1. So probe with `sudo -n true` once per run before the first real command.

**How other tools do it** (verified in their source):

| Tool | Method | Consequence |
|---|---|---|
| Ansible ([`become/sudo.py`](https://github.com/ansible/ansible/blob/devel/lib/ansible/plugins/become/sudo.py)) | default flags `-H -S -n`. With a password: drops `-n`, adds `-p "[sudo via ansible, key=<random>] password:"`, waits for that text, writes the password to stdin | never in a command line. The random text avoids mix-ups with program output |
| pyinfra ([`connectors/util.py`](https://github.com/pyinfra-dev/pyinfra)) | without a password `sudo -n`. With one: writes an askpass script to a temp folder and runs `env SUDO_ASKPASS=<script> PYINFRA_SUDO_PASSWORD=<password> sudo -A -k …` | the password is part of the remote command line, so local users can see it in `ps` while the command runs (inference) |
| Fabric, through Invoke ([`invoke/context.py`](https://github.com/pyinvoke/invoke/blob/main/invoke/context.py)) | `sudo -S -p '[sudo] password: ' …`, answers when the text appears, treats `Sorry, try again.` as "wrong password" | sudo-rs prints another text, so a wrong password ends as a plain failure there (inference from the table above) |

pyinfra looks for `sudo-rs: interactive authentication is required`. The 26.04 program prints `sudo: …` instead (verified in `src/sudo/diagnostic.rs`; lab-tested). Lesson: test the exit status and accept both prefixes.

**The options for this tool, honestly:**

| Option | What an attacker needs to become root | Weak point | Verdict |
|---|---|---|---|
| `NOPASSWD: ALL` for `<admin>` | the key plus its passphrase (or the unlocked agent), or any code running as `<admin>` on the server | none hidden; it is plain | **Recommended.** Works with `sudo -n`, unattended |
| Password through `sudo -S` | the same, plus the stored password | The password sits next to the key on the laptop. Code running as `<admin>` on the server can put a fake `sudo` first in `PATH` and catch it at the next run | Helps only if the key file leaks alone. More code, more failure texts |
| Password through askpass | the same | A script and an environment variable on the server; easy to leak through `ps` | Worse than `-S` |
| Root by key during setup only | the root key, while the setup runs | Root logins stay open if the run breaks off. Not possible on stock cloud images (forced command) | Fine for the first steps where the provider only gives root. Close it in 3.9 |
| Temporary `NOPASSWD` rule | key and password, or the key while the rule is active | If the run breaks off, the rule stays. Daily checks cannot use root | Only for people who also work by hand. Remove it with a server-side timer |

**The rule** (lab-tested on both releases, topics 22 and 23 notes):

```sh
umask 077; f=$(mktemp)
printf '%s ALL=(ALL:ALL) NOPASSWD: ALL\n' '<admin>' > "$f"
visudo -cf "$f" && install -o root -g root -m 0440 "$f" /etc/sudoers.d/90-<admin> && visudo -c
rm -f "$f"
```

- Check: `sudo -n -l -U <admin>` as root shows `NOPASSWD: ALL`; `ssh <alias> 'sudo -n true'; echo $?` gives 0.
- Undo: `rm /etc/sudoers.d/90-<admin>`. Not over SSH as `<admin>` without a password set: you would lose root until a console login.

A temporary rule with a server-side end (own knowledge; the timer form is lab-tested in the topic 22 notes):

```sh
systemd-run --unit=drop-tmp-sudo --on-calendar="$(date -u -d '+1 hour' '+%F %T') UTC" --timer-property=AccuracySec=1s rm -f /etc/sudoers.d/91-tmp-<admin>
```

Arm the timer first, then write the file. The timer does not survive a reboot, so also delete the file at the end of the run.

### Inferences

- Sending the password as the first stdin line and a file's content after it works with both programs in one call. Useful if you ever choose the `-S` way.
- Round 1's warning about 24.04 to 26.04 upgrades stays valid: run `visudo -c` right after the upgrade, before the reboot.

### Gaps

- Whether sudo-rs reuses a password within one shell was seen once, in a chroot. It does not matter for `ssh <alias> "sudo …"`, where nothing is reused with either program.
- `sudo-rs` 0.2.5 on Debian 13 was not looked at. Stay with the default `sudo` there.

## Accounts, root's password, console and emergency mode

### Takeaway

Create the admin user with `useradd`, which behaves the same on all four releases. About 20 harmless-looking names are already taken. Locking root's password closes password logins for root, nothing more. What happens in emergency mode then differs: Ubuntu opens a root shell without a password, Debian opens no shell at all.

### Cited Findings

**Create the user** (lab-tested on both Ubuntu images, in private overlays):

```sh
getent passwd <admin> ; getent group <admin>        # both must print nothing
useradd --create-home --shell /bin/bash --user-group --groups sudo <admin>
```

- Result: own group, group `sudo`, home directory mode 0750, shadow field `!` (no password yet). `--shell` is needed: the default is `/bin/sh` (verified, `etc/default/useradd` in both images).
- `adduser --disabled-password --comment '' <admin>` also works on both. It adds the user to the group `users` as well, and not to `sudo`. The old `--gecos` is still accepted by 3.137ubuntu1 (24.04) and 3.153ubuntu1 (26.04). 26.04 also allows upper-case letters in names (`NAME_REGEX`), 24.04 does not. Use `useradd` in scripts.
- Check: `id <admin>` lists `sudo`; `getent passwd <admin>` ends in `/bin/bash`. Undo: `userdel -r <admin>`.

**Names that are taken** (exit 9; lab-tested with `useradd` on copies of the account files, lists from `rootfs/etc/passwd` and `rootfs/etc/group`):

| Why | Names, both images |
|---|---|
| A group with this name exists | `admin`, `operator`, `staff`, `sudo`, `users`, `adm`, `src`, `netdev`, `lxd`, `audio`, `video`, `voice`, `input`, `render`, `kvm`, `crontab`, `disk` |
| A user with this name exists | `backup`, `proxy`, `mail`, `news`, `games`, `list`, `man`, `irc`, `sync`, `www-data`, `syslog`, `landscape`, `tcpdump`, `nobody`, `root` |
| Free, but guessed by bots or used by cloud-init | `user`, `test`, `ubuntu`, `debian`, `deploy` |

With `admin` there is a second reason: `%admin ALL=(ALL) ALL` in Ubuntu's `/etc/sudoers`. Debian's list was not read; `backup`, `operator`, `staff`, `proxy`, `sudo` come from Debian's base files and are taken there too (own knowledge).

**The default user.** Ubuntu: `ubuntu`, password locked, groups `adm, cdrom, dip, lxd, sudo`, rule `ALL=(ALL) NOPASSWD:ALL` in `/etc/sudoers.d/90-cloud-init-users` (verified, `rootfs/etc/cloud/cloud.cfg`). Debian: `debian`, with more groups (`adm, audio, cdrom, dialout, dip, floppy, netdev, plugdev, sudo, video`) and the same rule (verified, cloud-init 22.4.2 and 25.1.4 template). `lxd` membership alone is as good as root once LXD is installed.

Remove it, from a session of `<admin>`:

```sh
sudo pkill -KILL -u ubuntu ; sudo userdel -r ubuntu ; sudo rm -f /etc/sudoers.d/90-cloud-init-users && sudo visudo -c
getent passwd ubuntu || echo gone
```

Round 1 sends the error text of `userdel` to `/dev/null`. If the user is still logged in, `userdel` refuses (exit 8, own knowledge) and nobody notices. Always check with `getent`. cloud-init creates the user again on a new instance ID (lab-tested, topic 22 notes). To stop that at the source: a file in `/etc/cloud/cloud.cfg.d/` with `users: []` (own knowledge, topic 5), or disable cloud-init.

**Root's password by image type:**

| Image | Root's password at the start |
|---|---|
| Ubuntu cloud image, both releases | none, field `*` in `/etc/shadow` (verified, rootfs) |
| Debian cloud image | locked, work as `debian` (own knowledge for the field) |
| Provider image with a mailed root password | set by cloud-init's `chpasswd` or by the provider's agent, often marked as expired; usually with `PermitRootLogin yes` (own knowledge) |
| Ubuntu installer | locked (own knowledge) |
| Debian installer | set, or locked if you left it empty (own knowledge) |

**What locking root changes** (`passwd -l root`):

| Way in | Ubuntu 24.04 and 26.04 | Debian 12 and 13 |
|---|---|---|
| Root login on the web console, `su -` | refused | refused |
| Login as `<admin>` on the web console, then `sudo` | works | works |
| Root key over SSH, if sshd allowed it | still works, because `UsePAM yes` skips the "account is locked" test (verified, `auth.c`) | same |
| Emergency or rescue mode | **root shell after Enter, no password** (lab-tested, topic 22 notes) | **no shell**: `Cannot open access to console, the root account is locked.` (verified in source) |
| `init=/bin/bash` on the kernel line in GRUB | root shell, no password | same (own knowledge) |
| The provider's rescue system | not affected | not affected |

Where the Ubuntu behaviour comes from: `debian/patches/ubuntu/sulogin-lockedpwd.patch` in util-linux 2.39.3 (24.04) and 2.41.3 (26.04). It sets the "deny" default to 0 and points to [Debian bug 326678](https://bugs.debian.org/326678). It sits in the folder for Ubuntu-only patches; the folder for Debian's own patches has nothing like it. Upstream `sulogin` refuses unless it gets `--force` (verified: [`sulogin.c`](https://github.com/util-linux/util-linux/blob/v2.41.3/login-utils/sulogin.c) and Ubuntu's source packages in http://archive.ubuntu.com/ubuntu/pool/main/u/util-linux/).

So the console is root on both families, with or without a root password. Protect the provider account (0.1), not the console prompt.

**Debian: keep emergency mode usable.** `emergency.service` and `rescue.service` start `systemd-sulogin-shell`, which adds `--force` when `SYSTEMD_SULOGIN_FORCE=1` is in its environment (verified: `src/sulogin-shell/sulogin-shell.c` of systemd [252](https://github.com/systemd/systemd/blob/v252/src/sulogin-shell/sulogin-shell.c), [255](https://github.com/systemd/systemd/blob/v255/src/sulogin-shell/sulogin-shell.c), [257](https://github.com/systemd/systemd/blob/v257/src/sulogin-shell/sulogin-shell.c)):

```sh
for u in emergency rescue; do
  install -d /etc/systemd/system/$u.service.d
  printf '[Service]\nEnvironment=SYSTEMD_SULOGIN_FORCE=1\n' > /etc/systemd/system/$u.service.d/10-sulogin.conf
done
systemctl daemon-reload
```

- Check: `systemctl show -p Environment emergency.service rescue.service` prints the variable twice. Undo: remove the two files, `daemon-reload`.
- On Debian 13 the same setting also works on the kernel command line, on Debian 12 only as an environment variable (the 252 source does not read the command line).
- Alternative: do not lock root, but give it a long random password that you keep offline. `PermitRootLogin no` and `AllowUsers` keep SSH closed either way.

### Inferences

- On a small VPS the usual reason for emergency mode is a wrong line in `/etc/fstab`. On Debian with a locked root you would then need the provider's rescue system. That is the practical reason for the drop-ins.
- `usermod --expiredate 1` on root is not a substitute for `passwd -l`: it disables the whole account, not only the password. Do not use it (own knowledge, as in round 1).

### Gaps

- Debian's behaviour and the drop-ins come from the source and were not run. Whether a newer Debian installer already sets the variable could not be checked: `sources.debian.org`, `salsa.debian.org` and `lists.debian.org` answered with a check for human visitors, and `bugs.debian.org` does not allow automated reading.

## Passwords: hashing, setting, forced change at first login

### Takeaway

Set passwords with `chpasswd` on stdin. The hash is yescrypt on both Ubuntu releases. A forced change at first login breaks every non-interactive command, also with a key. The tool can detect it from one harmless command.

### Cited Findings

- `chpasswd` writes `$y$j9T$…` (yescrypt) on both releases, because it goes through PAM (`pam_unix.so obscure yescrypt` in `etc/pam.d/common-password`). On 24.04 `login.defs` still says `ENCRYPT_METHOD SHA512`; that line is not used here (lab-tested; verified in the rootfs). Debian 12 and 13 use yescrypt too (own knowledge).
- Send it without showing it in a process list: `printf '%s:%s\n' '<admin>' "$PW" | ssh <alias> 'sudo chpasswd'`. `printf` is a shell builtin, so it does not show up in `ps`. `chpasswd -e` takes a ready-made hash, if the plain password should never leave the laptop.
- A forced change is a `0` in the third field of `/etc/shadow` (`chage -d 0`, `passwd --expire`). cloud-init sets it by default: `chpasswd.expire` defaults to **true** (verified, `cc_set_passwords.py` in 22.4.2, 25.1.4 and 26.2). So a provider that sets the root password through cloud-init gives you an expired one unless it switched this off.

What happens (lab-tested on 9.6p1 and 10.2p1; the texts are in `do_pwchange()` in [`session.c`](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/session.c)):

| Login | Result |
|---|---|
| Key or password, with a command, no terminal | login accepted, then `WARNING: Your password has expired.` and `Password change required but no TTY available.`, exit **1** |
| Key or password, interactive | `You must change your password now and log in again!`, the `passwd` dialogue starts (it may ask for the old password first), then the connection closes |

**The same happens later through password ageing** (lab-tested on both releases): with `chage -M 365 <admin>`, or `PASS_MAX_DAYS 365` from a CIS profile at the time the user is created, everything works until day 365. Then every `ssh <alias> …` ends with exit 1 and the same two lines, although the login uses a key. The days before give no warning in non-interactive use. For the admin account: `chage -M 99999 <admin>`, check `LC_ALL=C chage -l <admin>` for `Password expires : never`. Both Ubuntu images ship `PASS_MAX_DAYS 99999` (verified, `etc/login.defs`).

sudo for a user with an expired password, with a NOPASSWD rule: sudo-rs refuses with `sudo: PAM error: Authentication token manipulation error`, exit 1; classic sudo 1.9.15p5 and 1.9.17p2 run the command (lab-tested in overlays, called without SSH).

Detect: run `ssh … true` once after the first login. Exit 1 plus the text `Password change required` = expired. Exit 1 alone would otherwise look like a failed command. As root elsewhere: `LC_ALL=C chage -l <user>` shows `password must be changed`.

Clear, from a root shell that works (web console, or another account with sudo): `chpasswd` with a new password, or `chage -d "$(date +%F)" <user>`. Undo is not needed. Without such a shell a person has to type the dialogue once with `ssh -t`.

Avoid: add your public key when you order the server; in your own user-data write `chpasswd: {expire: false}`.

### Inferences

- The tool should not try to drive the dialogue. Show the text, tell the person to run `ssh root@<server-ip>` once, then go on.
- Console keyboards of web consoles are often US layout: letters and digits only, 24 or more characters.

### Gaps

- None that matter here.

## Host key verification on first contact

### Takeaway

The only free check that does not trust the network is the provider's console: cloud-init prints the fingerprints there at first boot. Compare them with `ssh-keyscan`, then pin the key under the alias name. `accept-new` skips exactly this check. No tool looked at here does the comparison for you.

### Cited Findings

**Ways to get the fingerprint**

| Way | Trust | Works when |
|---|---|---|
| Console output at first boot: lines between `-----BEGIN SSH HOST KEY FINGERPRINTS-----` and `-----END …`, then the full public keys between `-----BEGIN SSH HOST KEY KEYS-----` and `-----END …` | as good as the provider login | the image runs cloud-init and the console keeps old output. No login needed. Both lab runs matched `ssh-keyscan` (lab-tested, topics 22 and 23 notes; the text comes from `/usr/lib/cloud-init/write-ssh-key-fingerprints`, verified in the rootfs) |
| Log in on the web console: `for f in /etc/ssh/ssh_host_*_key.pub; do ssh-keygen -lf "$f"; done` | the same | you have a password that works on the console |
| Provider API that returns the console log | the same | some providers have one (own knowledge) |
| Bring the host key yourself in user-data (`ssh_keys: {ed25519_private: …, ed25519_public: …}`); cloud-init installs it and then creates no others | you know it before the first connection | you can set user-data. The private key then lies in the provider's metadata and in `/var/lib/cloud` (verified, `cc_ssh.py`; not tested). Create new host keys later over the trusted session if that bothers you |
| `ssh-keyscan` alone, or `StrictHostKeyChecking=accept-new` | none on the first connection | always. `accept-new` stores an unknown key without a question and refuses a changed one ([ssh_config(5)](https://manpages.ubuntu.com/manpages/resolute/en/man5/ssh_config.5.html)) |

**Compare and pin** (commands lab-tested in the topic 22 and 23 notes):

```sh
ssh-keyscan -t ed25519 <server-ip> 2>/dev/null > <file>     # one connection, 1 s of penalty on 9.8+
ssh-keygen -lf <file>                                       # the person compares this with the console line (ED25519)
awk '{print "<alias>", $2, $3}' <file> > ~/.ssh/known_hosts.d/<alias>
```

The tool can ask for the fingerprint from the console and compare it itself. Compare the whole `SHA256:` value, not the first characters.

**What other tools do** (verified in their source, current main branches):

| Tool | First contact |
|---|---|
| Ansible ([`connection/ssh.py`](https://github.com/ansible/ansible/blob/devel/lib/ansible/plugins/connection/ssh.py)) | `host_key_checking` is on by default: ssh's normal question, which fails without a terminal. If you turn it off, it passes `StrictHostKeyChecking=no` |
| pyinfra (`sshuserclient/client.py`, https://github.com/pyinfra-dev/pyinfra) | follows `StrictHostKeyChecking` from the ssh config; default is a question; `no` only warns |
| Fabric ([`connection.py`](https://github.com/fabric/fabric/blob/main/fabric/connection.py)) | Paramiko's `AutoAddPolicy`: every unknown key is accepted without a word |
| Terraform provisioners ([`communicator/ssh/provisioner.go`](https://github.com/hashicorp/terraform/blob/main/internal/communicator/ssh/provisioner.go)) | `InsecureIgnoreHostKey()`: **no check at all** unless you set `host_key` in the `connection` block |
| `hcloud server ssh` ([source](https://github.com/hetznercloud/cli/blob/main/internal/cmd/server/ssh.go)), `doctl compute ssh` ([source](https://github.com/digitalocean/doctl/blob/main/pkg/ssh/ssh.go)) | start the normal `ssh` program without any host key option. The person gets the usual question; the tool does not fetch the fingerprint |

**When the key changes later**

- A new server on an old address, a reinstall, or a restore with a new instance ID all give `REMOTE HOST IDENTIFICATION HAS CHANGED!`, exit 255, also with `accept-new`. On a new instance ID cloud-init deletes and recreates the keys: `ssh_deletekeys` is `true` by default (verified, `cc_ssh.py`; lab-tested, topic 23 notes).
- With `HostKeyAlias <alias>` and one file per alias, an old entry for the same address cannot get in the way.
- `ssh_deletekeys: false` in `/etc/cloud/cloud.cfg.d/` keeps the keys, unless the provider's user-data says otherwise.
- `UpdateHostKeys` (learning new keys after login) is **off** as soon as `UserKnownHostsFile` is set, so a per-alias file never changes by itself ([ssh_config(5)](https://manpages.ubuntu.com/manpages/resolute/en/man5/ssh_config.5.html)). That is good for a pin. If you rotate host keys, write the new pin yourself through the old, trusted session.

### Inferences

- The tool's rule for a changed key: stop, show old and new fingerprint, ask the person to look at the console, replace the pin only after a yes. Never run `ssh-keygen -R` by itself.
- `accept-new` is acceptable for a throwaway test server. For a server that will hold secrets, the comparison costs one minute.
- Undo: delete the pin file. Check: `ssh -o BatchMode=yes <alias> true` with `StrictHostKeyChecking yes` gives exit 0.

### Gaps

- Which providers show the boot log, and for how long, was not researched.

## `authorized_keys`: options, permissions, and where keys come from

### Takeaway

Write the file with owner `<admin>` and mode 0600, in a 0700 folder. `restrict` works with a tool that only runs commands, but adds little when sshd already forbids forwarding. `from=` only with a fixed address. sshd also reads `authorized_keys2`, so look there too.

### Cited Findings

**Permissions** (lab-tested on 9.6p1 and 10.2p1, same result; rule verified in `safe_path()` and `secure_permissions()` in [`misc.c`](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/misc.c) plus Debian's `user-group-modes.patch`). sshd checks the file and every folder up to the home directory: owner is the user or root, not writable for others, and writable for a group only if that group has no other member (a Debian and Ubuntu addition).

| State | Login |
|---|---|
| home 0750, `.ssh` 0700, file 0600 | works |
| file 0644; file 0664 or home 0770 with the user's own group | works |
| file 0666, or home 0777 | refused, log: `Authentication refused: bad ownership or modes for file …` (or `directory …`) |
| file owned by root, 0644 | works |
| **file owned by root, 0600** | **refused, and nothing in the log at `INFO`**: sshd reads the file as the user and cannot open it. The typical mistake of a tool that writes with sudo and forgets `chown` |

**Options per key** (lab-tested; list in [sshd(8)](https://manpages.ubuntu.com/manpages/noble/en/man8/sshd.8.html)):

| Option | Effect seen |
|---|---|
| `restrict` | commands and sftp work, `ssh -tt` gives `PTY allocation request failed`. No forwarding, no `~/.ssh/rc` |
| `restrict,pty` | a terminal works again |
| `from="198.51.100.0/24"` | other addresses are refused; log at `INFO`: `… Refused by key options` |
| `expiry-time="YYYYMMDD"` | refused after that day, same log text. Good for a helper's temporary key |

Shared connections (`ControlMaster`) work with `restrict` (own knowledge: they are a client feature).

**Write it in one go** (root; lab-tested twice in a row on both releases):

```sh
umask 077; d=/home/<admin>/.ssh
install -d -m 0700 -o <admin> -g <admin> "$d" && f=$(mktemp "$d/.new.XXXXXX") && cat > "$f" <<'KEYS'
ssh-ed25519 AAAA… <alias>-laptop
ssh-ed25519 AAAA… <alias>-backup
KEYS
ssh-keygen -lf "$f" && chown <admin>:<admin> "$f" && chmod 0600 "$f" && mv -f "$f" "$d/authorized_keys"
```

`ssh-keygen -lf` is the check: it prints one fingerprint per key and fails on a file without a valid key, so a broken file never replaces a good one.

**Pitfall on 26.04: do not pipe into `install /dev/stdin`** (lab-tested). `… | install -m 0600 /dev/stdin <file>` works there only while `<file>` does not exist yet. Over an existing file it stops with `install: No such file or directory`, exit 1, and the old content stays. So the first run of a tool works and the second one fails. The reason is the Rust version of `install` (uutils coreutils 0.10.0). GNU `install` 9.4 on 24.04 and `gnuinstall` on 26.04 are fine, and so is a normal file as source. Use a temporary file and `mv` or `install` instead.

Undo: remove the line, not the file. Removing a key does not end open sessions.

**Where keys come from**

- cloud-init writes the provider's key for the default user, and for root with this prefix: `no-port-forwarding,no-agent-forwarding,no-X11-forwarding,command="echo 'Please login as the user \"ubuntu\" rather than the user \"root\".';echo;sleep 10;exit 142"`. A login as root then takes 10 s and ends with exit status **142**: a clear sign for the tool to use the default user (verified, `cc_ssh.py`; `disable_root: true` is the default in `rootfs/etc/cloud/cloud.cfg`).
- The default `AuthorizedKeysFile` is `.ssh/authorized_keys .ssh/authorized_keys2` (verified in `servconf.c` and Debian's `restore-authorized_keys2.patch`; lab-tested: a key only in `authorized_keys2` logs in).
- Provider agents can add keys through `AuthorizedKeysCommand` or by rewriting `authorized_keys` (own knowledge).

List every key on the server (read-only, as root):

```sh
sshd -T | grep -iE '^(authorizedkeysfile|authorizedkeyscommand|trustedusercakeys) '
getent passwd | while IFS=: read -r u _ uid _ _ h _; do for f in "$h/.ssh/authorized_keys" "$h/.ssh/authorized_keys2"; do [ -s "$f" ] && echo "== $u $f" && ssh-keygen -lf "$f"; done; done
```

### Inferences

- Do not add `authorizedkeysfile .ssh/authorized_keys` to the hardening file only to switch off `authorized_keys2`. It is cleaner, but a provider key in the second file would silently stop working. Look first, then decide.

### Gaps

- None that matter here.

## Logging: who logged in, with which key

### Takeaway

The default level already answers it. `VERBOSE` adds refused keys and session starts. Read with `journalctl -u ssh`, and compare the fingerprint with `ssh-keygen -lf authorized_keys`.

### Cited Findings

(verified: `auth_log()` in [`auth.c`](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/auth.c), `session.c`, `srclimit.c`, `sshd.c`; the same in 9.6; lines seen in my runs)

| Line | From level | Written by |
|---|---|---|
| `Accepted publickey for <admin> from <ip> port <port> ssh2: ED25519 SHA256:…` | INFO | `sshd` (9.2, 9.6), `sshd-session` (10.0, 10.2) |
| `Failed publickey for <admin> … SHA256:…` | VERBOSE; INFO from the second failure in one connection with `MaxAuthTries 3` (the fourth with the default 6). Unknown users get no such line for keys, only `Invalid user` | the same |
| `Invalid user <name> from <ip>`, `User root from <ip> not allowed because not listed in AllowUsers` | INFO | the same |
| `Authentication refused: bad ownership or modes for …`, `… Refused by key options` | INFO | the same |
| `Accepted key ED25519 SHA256:… found at <file>:<line>` | VERBOSE | the same |
| `Starting session: command for <admin> …`, `Close session: …` | VERBOSE. The text of the command is not logged | the same |
| `Server listening on …`, `drop connection #… penalty: …`, `activating … penalty of … seconds` | INFO | `sshd` |
| `… deferred penalty of … seconds …` | VERBOSE | `sshd` |

Read it:

```sh
journalctl -u ssh -o short-iso --since -7d | grep -F 'Accepted '                       # who, from where, which key
ssh-keygen -lf /home/<admin>/.ssh/authorized_keys                                      # fingerprint to name
journalctl -t sshd -t sshd-session -t sshd-auth --since today                          # every line, also after login
journalctl -t sudo --since today                                                       # what was done with sudo
```

The unit is `ssh.service` on all four releases, also under socket activation. After the login the session process moves to its own scope, so late lines such as `Close session` can be missing from `-u ssh`; the `-t` form has them (own knowledge). `last` and `lastlog` are on the 24.04 image and missing on 26.04 (verified, rootfs).

### Inferences

- Keep `VERBOSE`. The cost is a few lines per login, and the refused fingerprints show whether a stranger or your own second key was turned away.
- The comment at the end of a key line is never logged. Keep a small list "fingerprint = device" on the laptop.

### Gaps

- None that matter here.

## Check and undo for each item

### Takeaway

Every step has a read-only check that a tool can run again later (drift check). Run them as root or with `sudo -n`.

### Cited Findings

Checks are lab-tested on both Ubuntu images unless marked; `<admin-ip>` can be any address when no `Match Address` is in use.

| Item | Read-only check | "Done" looks like | Undo |
|---|---|---|---|
| 1.2 pin | laptop: `ssh -o BatchMode=yes <alias> true` | exit 0 with `StrictHostKeyChecking yes` | delete the pin file |
| 1.1 expired password | `ssh … true; echo $?` | `0`; not `1` with `Password change required` | – |
| 3.2 sudo | `sudo --version` | `Sudo version 1.9…` or `sudo-rs 0.2.13…` | – |
| 3.3 user | `id <admin>; passwd -S <admin>` | group `sudo`; second field `P` (has a password) | `userdel -r <admin>` |
| No expiry | `LC_ALL=C chage -l <admin> \| sed -n 2p` | `Password expires : never` | – |
| 3.4 rule | `visudo -c; sudo -n -l -U <admin>` | exit 0; a line `(ALL : ALL) NOPASSWD: ALL` | delete the file (first make sure you have another way to root) |
| 3.5 keys | `ssh-keygen -lf ~<admin>/.ssh/authorized_keys; stat -c '%a %U' …` | the two fingerprints you know; `700 <admin>`, `600 <admin>` | remove one line |
| 3.9 hardening | the scan and the `sshd -T -C` loop from "How sshd chooses a value" | `permitrootlogin no`, `passwordauthentication no`, `kbdinteractiveauthentication no`, `authenticationmethods publickey`, one line `allowusers <admin>`, for both users | move the file away, `sshd -t && systemctl reload ssh` |
| 3.11 live config | `find /etc/ssh/sshd_config /etc/ssh/sshd_config.d -newermt "$(systemctl show --timestamp=unix -p StateChangeTimestamp --value ssh)"` | no output: no file is newer than the last start or reload (own knowledge, not tested) | – |
| 3.12 negative tests | laptop, two commands below | both exit 255 with `Permission denied (publickey)` | – |
| 3.13 crypto | `sshd -T \| grep -E '^(kexalgorithms\|macs\|hostkeyalgorithms) '` | no `nistp`, no `sha1`, no `umac-64`, first name is a post-quantum one | delete the file, reload |
| 3.14 host keys | `ls -l --time-style=full-iso /etc/ssh/ssh_host_*_key` | dates not older than the server | – |
| 3.16 port | `ss -Hltnp 'sport = :<port>'` (not `sshd -T`) | one line for IPv4, one for IPv6 | remove `02-port.conf`, same commands as before |
| 3.17 root | `passwd -S root; test -s /root/.ssh/authorized_keys; echo $?` | `root L …`; `1` | `passwd -u root` (only if there was a password), or `passwd root` |
| Debian emergency shell | `systemctl show -p Environment emergency.service rescue.service` | `Environment=SYSTEMD_SULOGIN_FORCE=1` twice (not tested) | delete both files, `daemon-reload` |
| 3.18 default user | `getent passwd ubuntu debian; ls /etc/sudoers.d` | no output; only `README` and `90-<admin>` | create it again by hand |
| 26.04 sudo-rs file | `test ! -e /etc/sudoers-rs; echo $?` | `0` | – |

Negative tests with round 1's file (lab-tested on the 26.04 sshd: 1 s of penalty each):

```sh
o='-F none -o BatchMode=yes -o ControlPath=none -o UserKnownHostsFile=~/.ssh/known_hosts.d/<alias> -o HostKeyAlias=<alias> -o IdentitiesOnly=yes'
ssh $o -i ~/.ssh/<alias>_ed25519 root@<server-ip> true ; echo $?                                   # 255
ssh $o -o PubkeyAuthentication=no -o PreferredAuthentications=password,keyboard-interactive <admin>@<server-ip> true ; echo $?   # 255
```

### Inferences

- Exit 255 also means "network down". A negative test counts only if a normal login works directly before and after it.

### Gaps

- The Debian column was not run.

## The complete lockout-safe order, with the test after each step

### Takeaway

Three rules carry the whole sequence. Keep one session open until the end. Test every change from a fresh connection (`ssh -o ControlPath=none …`), because a shared connection hides sshd changes. Arm a rollback timer on the server before each step marked **T**, and disarm it after the test.

### Cited Findings

The order is round 1's, with the changes from this file. Steps 2 to 16 were run on both Ubuntu releases by topics 22 and 23 (lab-tested, topic 22 and 23 notes); the Debian parts were not run.

Rollback timer for a new drop-in (form lab-tested, topic 22 notes):

```sh
systemd-run --unit=ssh-rollback --timer-property=AccuracySec=1s \
  --on-calendar="$(date -u -d '+5 minutes' '+%F %T') UTC" \
  /bin/sh -c 'mv /etc/ssh/sshd_config.d/<file> /root/<file>.rolled-back; mkdir -p /run/sshd; sshd -t || exit 1;
    systemctl reload ssh && exit 0;
    systemctl reset-failed ssh.service ssh.socket;
    systemctl is-enabled -q ssh.socket && systemctl restart ssh.socket;
    systemctl start ssh.service'
# after the tests:
systemctl stop ssh-rollback.timer
```

The lines after `reload` matter when sshd is already down: a reload needs a running service. They are the repair sequence from the topic 22 notes; this exact combination was not run as a whole.

If the file existed before, copy the old version to `/root` first and let the timer put it back. For a port change on Ubuntu the last part is `systemctl daemon-reload; systemctl restart ssh.socket`. A failed rollback unit blocks the next arming until `systemctl reset-failed ssh-rollback.service`.

| # | Step (item) | Test before you go on |
|---|---|---|
| 1 | 2FA at the provider; find the web console and the rescue system; key pair and backup key (0.1 to 0.4) | You see a login prompt on the web console |
| 2 | Read the host key fingerprint on the console, scan, compare, pin (1.2) | The `SHA256:` values are equal |
| 3 | First login with the account the image allows: `root`, `ubuntu` or `debian` (1.1, 1.3) | `ssh … true` gives 0. Exit 142: use the default user. Exit 1 with `Password change required`: a person changes the password. `Permission denied` or a reset in the first minutes: wait 10 s, try again, at most twice in a row |
| 4 | `cloud-init status --wait` where cloud-init exists | It prints `status: done` |
| 5 | Inventory and the sshd scan (1.4, NEW). Nothing is changed | You know: release, `ssh.socket` active or not, which `sudo`, every `Match` and `AllowUsers` line, all keys |
| 6 | cloud-init settings (3.1) | The file is there; a later instance ID cannot be tested here |
| 7 | `sudo`, admin user with password, sudo rule, keys (3.2 to 3.5) | `id`, `visudo -c`, `ssh-keygen -lf` as in the table above |
| 8 | Alias on the laptop (3.6); fresh login (3.7) | `ssh -o ControlPath=none <alias> 'sudo -n true'` gives 0 **and** a person logs in as `<admin>` on the web console. **Stop here until both work** |
| 9 **T** | `00-hardening.conf` (3.9), `sshd -t`, `sshd -T -C` for `<admin>` and `root`, `systemctl reload ssh` (3.11) | Fresh login as `<admin>` works; the values are as in the table |
| 10 | Negative tests (3.12), then disarm the timer | Both 255, and one more normal login gives 0 |
| 11 **T** | Crypto file (3.13). First check that no key in `authorized_keys` is RSA below 3072 bits | Fresh login works; `sshd -T` shows the lists; `ssh-audit` has no `[fail]` line (3.15) |
| 12 **T** | Optional: port (3.16). Firewall first, both ports, test the new one, switch the alias, then remove 22 | `ss` shows both ports; a fresh login on the new port works before 22 goes |
| 13 | Debian only: `SYSTEMD_SULOGIN_FORCE` drop-ins | `systemctl show` prints the variable |
| 14 | Lock root, remove root's keys (3.17) | `passwd -S root` shows `L`; a fresh `sudo -n true` still gives 0 |
| 15 | Remove the default user and its rule (3.18) | `getent passwd ubuntu debian` prints nothing; `visudo -c` gives 0; fresh `sudo -n true` gives 0 |
| 16 | Reboot with the console open (item 26) | Login within two minutes; `sshd -t` gives 0; step 9's values again; `systemctl --failed` is empty |
| 17 | Snapshot. Then firewall and the rest (topics 2 to 9) | – |

Never swap: 8 before 9 (admin works before root is closed); 8's console login before 14; the firewall rule before 12; `sshd -t` before every reload; 13 before 14 on Debian.

If you are locked out: web console as `<admin>`, then `sudo mv /etc/ssh/sshd_config.d/00-hardening.conf /root/; sudo mkdir -p /run/sshd; sudo sshd -t && sudo systemctl reload ssh`. If nothing listens on Ubuntu after a failed restart (`reload` then says that the unit is not active): fix the file, then `systemctl reset-failed ssh.service ssh.socket; systemctl restart ssh.socket; systemctl start ssh.service` (lab-tested, topic 22 notes). If only your address is refused (`Not allowed at this time`): wait one minute. If `<admin>` cannot use sudo either: the provider's rescue system.

### Inferences

- On a server where only root exists at first, steps 3 to 8 run as root. On a stock cloud image they run as `ubuntu` or `debian` with `sudo`.

### Gaps

- Steps 13 and the Debian form of 9 and 12 need a live test.

## For other topics

- **Topic 15 (remote execution), 5, 6, 9 and everyone who writes files on the server:** on Ubuntu 26.04 `… | install /dev/stdin <file>` fails when `<file>` exists (`install: No such file or directory`, exit 1). It works the first time only. Use a temporary file plus `mv` or `install`. Details in the section on `authorized_keys`.
- **Topic 14 (client):** `UpdateHostKeys` is off as soon as `UserKnownHostsFile` is set. `IdentitiesOnly yes` is a must with `MaxAuthTries 3`. The client's text during a penalty block varies, the exit status is always 255.
- **Topic 15:** sudo-rs and classic sudo use different texts for "password needed" and "wrong password"; both exit with 1. `Password change required but no TTY available` also comes with exit 1. A probe (`true`, then `sudo -n true`) at the start of each run separates these from a failing command.
- **Topic 2 (firewall, fail2ban):** logins as unknown users, and as root while `AllowUsers` is set, cost only 1 s of penalty each. sshd's own brake hardly touches user name guessing; fail2ban does.
- **Topic 3 (updates):** an openssh upgrade on Ubuntu runs `daemon-reload` and restarts `ssh.socket`. Run `sshd -t` before `apt-get upgrade`.
- **Topic 5 (cloud-init):** `chpasswd.expire` is `true` by default; `ssh_keys` in user-data brings a known host key.
- **Topic 7 (baselines):** any rule that sets a maximum password age (CIS `PASS_MAX_DAYS 365`, dev-sec's 60 days on existing users) locks a key-only automation user out on that day. Exclude the admin account.
- **Topic 19 (Debian):** Debian 12's sshd knows `sntrup761x25519-sha512` without suffix (man page), unlike upstream 9.2. A locked root on Debian means no emergency shell.

## Not reached, and what needs a live test

- Everything marked Debian was read, not run: `reload` for a port change, the `sulogin` drop-ins, all files on 9.2p1. 10.0p1 was run only in Ubuntu 25.10's build.
- Debian's own package files could not be opened (the sites ask for a human visitor or forbid robots). Open: whether `ssh.socket` is really disabled after a fresh install, what the current Debian cloud image writes into `sshd_config`, whether the installer sets `SYSTEMD_SULOGIN_FORCE`.
- Going back to a plain `ssh.service` on Ubuntu, and a host key brought in user-data, were not tested.
- TOTP, FIDO2 and certificates (3.20) were not re-checked.
- Which providers force a password change, write `Match` blocks or show the boot log was not researched.
