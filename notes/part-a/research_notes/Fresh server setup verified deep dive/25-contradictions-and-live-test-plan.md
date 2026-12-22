# Contradictions between the topic notes, and one plan for all open live tests

Status: finished, 2026-12-22. Compared: the notes of topics 1 to 9, 11 and 14 to 24. Topics 10, 12 and 13 were still being written and are left out.

Lines are cited as `NN:line`. `09:381` is line 381 of `09-monitoring-alerts-backups.md` in this folder, `00:line` is round 1's `00-checklist.md`. R, F and S numbers are rulings and own checks (section 1), A1 to E10 are tests (section 3), Q numbers are questions for the author (section 4). Section 2 lists numbers that differ.

## Summary for the report

70 disagreements were compared: 19 known ones and 51 more. Most are settled. What remains is 45 live tests in five packages and 24 questions for the author, each with a default.

**Rulings that change the report**

1. **Leave out:** the SSH crypto file, `DebianBanner no`, fail2ban, alerts and heartbeats. None has a measured gain on this box, and each brings a mark, a risk or work for a reader (R1, R2, R19).
2. **Raise to must:** cloud-init off directly after the first boot, automatic reboot, a rollback for the sshd and the firewall step, the sandbox for Xray (R4, F5, R6, F23).
3. **Rollback:** a fixed point in time and a script file. `--on-active=` starts again at every `daemon-reload` (R6).
4. **Firewall:** `ufw status` proves nothing, and `ufw reload` can lock you out. Read the kernel's rules, including the jump into ufw's chain (R7).
5. **Order:** access, small apt run, firewall, files, full upgrade, boot image check, reboot, Xray (R8).
6. **Cut-off boot image on 26.04:** both sides were partly right. A minimal image gets a boot image with its first kernel update, but starts without it. Write the dracut line on every 26.04 (R16, S1, S6).
7. **Updates:** `-updates` on, both apt values `"always"` (R11). The fixed kernels of autumn came on 5 November, after 21 days, not 22 (S8).
8. **Xray:** nobody updates it on the server. The cure for age is a new server after six months (R10).
9. **Installing Xray:** own steps with one pinned hash, after test E1. Until then the pinned script (R9).
10. **Kernel settings:** single lines for BBR, `kernel.panic` and MPTCP. No `fq`, no modules file, nothing for `rp_filter` (R12, R13, F15).
11. **No DNS service** in Xray's config (R19).

**What the author's two statements mean here**

- *No liability:* a setting that can be seen from outside and has no measured gain goes out. So does any fixed value that ties the servers together, such as one restart time for all.
- *Set up once, then forgotten:* what heals itself goes in, what needs a reader goes out. Where a lockout costs only a new server, the report should say so instead of adding steps.

**Not proven yet**

- Nobody has run the whole setup in one go, or watched a server update and restart itself without help. Tests D2 and D5 do that.
- The dead server after a cut-off boot image was never booted. Tests A1, A2 and D3 do that.
- Own steps for Xray were only read, never run (E1).
- Nothing ran on Debian, and nothing at a real provider. This lab cannot do either.

**The author's answers that matter most:** the way back after a lockout (Q3), a copy of the keys (Q9), NextDNS (Q10), the dates (Q11), who downloads Xray (Q7), `-updates` (Q1).

## Corrections to round 1

Only corrections that follow from a ruling in this file. Errors on which all notes agree stand in the notes themselves. Pure changes of rating stand in the checklist rows below. "Source" names the ruling, and the ruling names the lines.

- Round 1 (00-checklist.md, order of phases 2 and 3) said: first full upgrade before the SSH lockdown and the firewall | Correct: access, a small apt run, firewall, needed files, then the upgrade. It is the longest step, and it can start programs that listen | Source: R8
- Round 1 (00-checklist.md, item 2.2) said: use `--no-install-recommends` | Correct: for single packages. Never for the full upgrade: on the minimal images it leaves out the program that builds the boot image. For fail2ban name `nftables` as well, or it bans nobody | Source: F1, S1, S2
- Round 1 (03-patching-vulns.md, item 4) said: `APT::Periodic::Unattended-Upgrade "1"` | Correct: `"always"`. With `"1"` every run depends on a stamp file. A broken check of that file stopped all updates on Ubuntu 25.10 in October 2025 | Source: R11, S7
- Round 1 (00-checklist.md, item 2.6) said: `AutocleanInterval` as one of three cleaning lines | Correct and needed: the minimal images do not have the file `20archive` that does this on the standard images | Source: F4, S4
- Round 1 (00-checklist.md, item 2.9) said: needrestart is "automatic on Ubuntu 24.04+" | Correct for the standard images only. Minimal images and Debian do not have it | Source: F7, S4
- Round 1 (00-checklist.md, item 3.7) said: fresh key login "plus a console login as the admin", must | Correct: two items. The fresh key login is a must, the console login is a question for the author | Source: R5, Q3
- Round 1 (00-checklist.md, item 3.8; 01-access-ssh.md, item 13; 02-firewall-bruteforce.md, item F2) said: `systemd-run --on-active=5min …` | Correct: a fixed point in time and a script file. Every `daemon-reload` starts the countdown again: 150 s became 247 s in the lab | Source: R6
- Round 1 (01-access-ssh.md, item 14) said: `DebianBanner no` | Correct: leave the line out. A banner without the usual ending is rarer than one with it | Source: R1
- Round 1 (00-checklist.md, item 3.9) said: `MaxAuthTries 3`, `LoginGraceTime 30` | Correct: leave both at the shipped values. They stop nobody when only keys are allowed, and they can lock out the owner. `PerSourceMaxStartups 5` has a measured use | Source: F32, F38
- Round 1 (00-checklist.md, item 3.13) said: the crypto file is "needed on OpenSSH 9.x" | Correct: not needed. No note names an attack that it stops, and it gives the server a fingerprint that no stock Ubuntu has | Source: R1
- Round 1 (02-firewall-bruteforce.md, item F10; 00-checklist.md, item 4.8) said: `ufw status verbose` shows that the firewall works | Correct: it prints ufw's own files. It said `active` while the kernel let everything in. Read the kernel's rules | Source: R7
- Round 1 (02-firewall-bruteforce.md, item F13) said: "To recover, run `ufw reload`" | Correct only when the chains are gone. When the chains are empty it closes every port, SSH included. Use `/usr/lib/ufw/ufw-init flush-all && ufw --force enable`, or reboot | Source: R7, S3
- Round 1 (00-checklist.md, item 4.13) said: LLMNR off, on every server | Correct: only on Debian 12 and 13 with `systemd-resolved`, there it is on as shipped. Ubuntu ships it off | Source: R14
- Round 1 (00-checklist.md, item 4.21) said: "block" outgoing port 25, optional | Correct: recommended, and with `reject`, so that a program fails at once | Source: R3
- Round 1 (00-checklist.md, item 5.11) said: autoclean, `/var/crash`, `/tmp` | Correct, but the two large files are others: `/var/log/btmp` on 24.04, and rsyslog's second copy of all messages on the standard images | Source: F12
- Round 1 (00-checklist.md, item 5.13) said: switch cloud-init off after the setup | Correct: directly after its first run has ended. Then the restarts of the setup are covered too. A start with a new instance ID would otherwise undo the lockdown | Source: R4
- Round 1 (00-checklist.md, item 6.1; 05-network-xray-runtime.md, item 5.03) said: BBR needs `/etc/modules-load.d/bbr.conf` and `fq` | Correct: one sysctl line is enough. It loads the module, and BBR spreads its packets by itself | Source: R12
- Round 1 (00-checklist.md, item 6.3; 05-network-xray-runtime.md, item 5.07) said: a modules file plus a sysctl file | Correct: one line in `/etc/modprobe.d/`, and only up to 1 GB of memory with a firewall | Source: F14
- Round 1 (00-checklist.md, item 6.8) said: "keep, fix or disable" IPv6 | Correct: never disable it. The usual switch does not last, and a failed test has cut servers off in another project | Source: F40
- Round 1 (00-checklist.md, item 8.3) said: install with the official script, must | Correct: the result is the must, not the script. Own steps with one pinned hash trust less. They need test E1 first | Source: R9
- Round 1 (05-network-xray-runtime.md, item 5.13) said: `StartLimitIntervalSec=0` and `RestartSec=5s` | Correct, but add `Restart=always`: with the shipped `on-failure` the VPN stays off after a clean exit, until the server restarts | Source: F21
- Round 1 (00-checklist.md, items 9.18 and 12.5) said: weekly check on the server, a person approves new versions, both must | Correct: nobody updates Xray on the server. A newer server can lock out older clients while every check stays green. The tool compares its pin when somebody runs it | Source: R10
- Round 1 (00-checklist.md, item 9.24) said: `kernel.panic=10`, optional, in one row with the watchdog | Correct: two items. `kernel.panic = 10` is recommended, one line. The watchdog stays optional | Source: R13
- Round 1 (00-checklist.md, item 12.3) said: "patch now" with `unattended-upgrade -v` | Correct: use `apt-get full-upgrade`, then restart | Source: F46

## Checklist rows

Every round-1 item whose rating or content is different now, with the final value. "Was" is round 1's rating. "All notes" means that no note disagrees, the other rows follow from a ruling in section 1. "opt … nothing" means: leave it out. Items that are not listed keep their rating.

2.4 | Update sources: security and `-updates` | rec | once | human | file `52unattended-upgrades-local` | verified | Was must. The default already covers security. R11, F3, Q1
2.5 | Keep own config files (`confdef`, `confold`), change only through drop-ins | must | once | built-in | the same file | lab-tested | Was rec. All notes (03:64, 18:59)
2.7 | Automatic reboot, `now` | must | ongoing | built-in | the same file, written last | lab-tested | Was rec. F5, time: Q2
2.8 | Fixed times for the apt timers | opt | once | built-in | nothing | verified | Was rec. F6
2.9 | needrestart | rec | ongoing | built-in | command: install it on minimal images and Debian | verified | Was must. Present on the standard images. F7, S4
2.10 | Ubuntu Pro | opt | once | human | nothing | verified | Was rec. F41
3.1 | cloud-init settings in `99-local.cfg` | rec | once | built-in | file | lab-tested | Was must. Second layer behind 5.13. R4
3.7 | Fresh login with the key, then `sudo -n true` | must | once | script | command | lab-tested | First half of the old row. Gate before every step that closes a way in. R5
3.7 | Login on the provider's web console | opt | once | human | nothing | lab-tested | Second half, was must. Rating holds until Q3 is answered
3.8 | Rollback timer for the sshd and the firewall step | must | once | script | command and a script file | lab-tested | Was rec. `--on-boot=`, never `--on-active=`. R6
3.10 | Edit `50-cloud-init.conf` | opt | once | script | nothing | lab-tested | Was must. `00-` wins anyway. R4
3.13 | SSH crypto file | opt | once | built-in | nothing | lab-tested | Was rec. R1, option: Q5
3.15 | `ssh-audit` | opt | ongoing | script | nothing | lab-tested | Was rec. For the tests of the tool, not for the user. R1
3.19 | Wait and retry after a refused login | must | ongoing | script | value: wait times | lab-tested | Was rec. A rule for the tool, nothing on the server. F42
4.8 | Firewall on, checked in the kernel | must | once | script | command | lab-tested | Same rating, other check: policy `DROP` and the jump, not `ufw status`. R7
4.10 | ufw logging `low` | opt | once | built-in | nothing | verified | Was rec. As shipped. F43
4.12 | Provider firewall as a second layer | opt | once | human | nothing | own knowledge | Was rec. Only 02:86 so far, topic 12 may say more
4.13 | What listens | must | once | script | command. Debian with `systemd-resolved`: drop-in with `LLMNR=no` | verified | Was ongoing. Once per run of the tool. F8, R14
4.14 to 4.18 | fail2ban and its settings | opt | once | built-in | nothing | lab-tested | Was rec. R2, Q6
4.21 | Outgoing port 25 closed | rec | once | built-in | command: `ufw reject out 25/tcp` | lab-tested | Was opt. R3
5.1 | Swap, 1 GB | must up to 1 GB of memory, rec with 2 GB | once | built-in | file `/swapfile` and a line in `/etc/fstab` | lab-tested | Same rating, one rule for the size: `MemTotal` below 2 GiB. F30
5.2 | `vm.swappiness` | opt | once | built-in | nothing | verified | Was rec. All notes (04:61, 06:90)
5.4, 5.5 | Out of memory, kdump | opt | once | built-in | nothing | lab-tested | Was rec. F43
5.6 | Time sync | must | once | built-in | nothing | verified | Was ongoing. F9
5.8 | Host name and `/etc/hosts` | opt | once | built-in | nothing | lab-tested | Was rec. F10
5.9 | `LC_ALL=C.UTF-8` in front of every command | must | ongoing | script | value | lab-tested | Was rec, and `C`. A rule for the tool. R17, F44
5.10 | Journal limit | opt | once | built-in | nothing, or a file with 200M | verified | Was must. Capped as shipped. F11
5.11 | Files that grow: `btmp`, rsyslog | must on 24.04 and Debian 12, else rec | once | built-in | file in `/etc/tmpfiles.d/`, command `apt-get purge -y rsyslog` | lab-tested | Was rec. F12
5.13 | cloud-init off, directly after its first run | must | once | built-in | file `/etc/cloud/cloud-init.disabled` | lab-tested | Was rec, at the end. Where it exists. R4, test B4
6.1 | BBR, one line, no `fq`, no modules file | rec | once | built-in | line in the sysctl file | lab-tested | Same rating, less to write. R12, Q13
6.3 | Connection table | rec up to 1 GB of memory, else nothing | once | script | file in `/etc/modprobe.d/` | verified | One line instead of two files. F14, test A5
6.4 | Open-file limits | opt | once | built-in | nothing | verified | Was rec. All notes (04:73, 06:77)
6.5, 6.6 | Redirects, `rp_filter` and similar | opt | once | built-in | nothing | lab-tested | Was rec. R13
6.8 | IPv6: keep what the provider delivers | must | once | script | nothing | verified | Same rating. Never switch it off. F40
7.3 | Apport off | rec | once | script | command: `systemctl disable --now apport.service` | verified | Same rating. Do not edit the package's file. F18
7.5 | Rare network modules | opt | once | script | nothing | verified | Was rec. F19
8.3 | Xray installed by the tool's own steps, one pinned hash | must | once | script | files and commands | verified, needs test E1 | Until then the official script, pinned. R9, Q7
8.5 | Restart drop-in with `Restart=always` | must | once | built-in | file | lab-tested | Same rating, one more line. F21, test E2
8.6, 8.7 | Sandbox and fewer rights for Xray | must | once | built-in | file | lab-tested | Was rec and opt. Replaces a part of the missing updates. F23
8.8 | Memory limit for Xray | opt | once | built-in | nothing, or `MemoryMax=75%` with `MemorySwapMax=0` | verified, needs test E6 | Same rating, other values. F24
9.1, 9.3, 9.4 | Alerts, outside monitor, heartbeat | opt | ongoing | human | nothing | lab-tested | Was must. R19
9.2, 9.8, 9.13, 9.21 to 9.23, 9.25 | Mails, limits, digests, scans | opt | ongoing | script | nothing | verified | Was rec. All notes (09:57, 09:63, 09:68, 09:76-78, 09:80)
9.6, 9.7 | Health framework, disk alarm | opt | ongoing | script | nothing | verified | Was must. All notes (09:61-62, 18:67)
9.9 | Failed units, Xray answers | rec | ongoing | script | lines of the status command | lab-tested | Was must. All notes (09:64, 20:75)
9.10, 9.14, 9.16, 9.17, 9.19 | Alert units, login messages, lists | opt | ongoing | script | nothing | lab-tested | Was rec. F45
9.18, 12.5 | New Xray versions | opt | ongoing | human | nothing on the server | lab-tested | Was must. The tool compares its pin when somebody runs it. R10, Q8
9.24 | `kernel.panic = 10` | rec | once | built-in | line in the sysctl file | verified, needs test A6 | Was opt. The watchdog stays opt. R13
10.1 | Provider snapshot | opt | ongoing | human | nothing | verified | Was rec. F27, F48
10.2 | Copy of the config | opt | once | script | one file on the laptop, on request | lab-tested | Was must. R19, Q9
11.2 | Lynis before and after | opt | once | script | nothing | lab-tested | Was rec. All notes (09:86, 24:663)
12.1, 12.8 | Reviews, key rotation | opt | ongoing | human | nothing | own knowledge | Was must and rec. All notes (09:87, 09:91, 18:73)
12.3 | "Patch now" | opt | ongoing | human | command in the documentation | lab-tested | Was rec. `full-upgrade`. F46
12.9 | Release upgrade in place | opt | once | human | nothing | verified | Was rec. Rebuild instead. F47
NEW | One order for the setup, 14 steps | must | once | script | nothing (order) | lab-tested in parts | R8, tests D2 and D5
NEW | Dracut line `compress_level_zstd="1"` on every 26.04, before the first upgrade | must on the standard image, rec on the minimal one | once | built-in | file `/etc/dracut.conf.d/90-low-memory.conf` | lab-tested, needs tests A1 and D3 | Never decide by `command -v dracut`. R16
NEW | Boot image larger than 10 MB before every restart of the setup | must | once | script | command (18:77) | lab-tested | Ubuntu only. F31
NEW | Firewall check: policy, jump and open ports from the kernel, IPv4 and IPv6 | must | ongoing | script | command (09:293-296) | lab-tested | R7, test C1
NEW | Repair of an emptied firewall | rec | ongoing | script | command: `/usr/lib/ufw/ufw-init flush-all && ufw --force enable`, or a reboot | lab-tested on 24.04 | Never `ufw reload`. R7, test C1
NEW | Daily run that does not depend on a stamp file | must | once | built-in | value `"always"` for both apt settings | verified | R11, S7
NEW | No outside service in Xray's config except the REALITY target | must | once | script | config without a `dns` section | lab-tested | R19, Q10
NEW | MPTCP off for the whole server | rec | once | built-in | line in the sysctl file | lab-tested | F15
NEW | `PerSourceMaxStartups 5`, `PerSourceNetBlockSize 32:64` | opt | once | built-in | two lines in `00-hardening.conf` | lab-tested (IPv4) | F38, Q5
NEW | TCP packets with IP options dropped until the first restart | opt | once | script | temporary nftables table | lab-tested | Only for images older than the middle of November 2026. F17
NEW | One state file on the server, without secrets | rec | once | script | file `/root/<tool>-state`, 0600 | inference | No check may rely on it. F28
NEW | Never make a second server from a snapshot | must | ongoing | human | nothing | lab-tested (network), own knowledge (keys) | Both would share all secrets. F48

## 1. Register of contradictions

### 1.1 How to read it

- **Order of evidence.** A lab test beats source code or a package file, that beats a document, that beats memory. A lab result holds only for the release *and the image* it was made on. Two labs that measured different things do not contradict each other.
- **State.** *Settled*: ruled from the evidence. *Settled, test X*: the ruling stands, test X from section 3 confirms it. *Author*: both sides are defensible, see question Q-number in section 4.
- **Ratings** follow the author's two statements: nothing that marks a Jerry server without a gain, nothing that needs a person later.
- Lines are those of 2026-12-22, 20:00 UTC.

### 1.2 Overview

| # | Item | Ruling | State |
|---|---|---|---|
| R1 | 3.13 crypto file, `DebianBanner no`, 3.15 ssh-audit | opt, off by default. `DebianBanner no` never | settled; the option: Q5 |
| R2 | 4.15, 4.16 fail2ban | opt, default none | settled; the option: Q6 |
| R3 | 4.21 outgoing port 25 | rec, `ufw reject out 25/tcp` | settled |
| R4 | 5.13 cloud-init off | must where it is present, right after the first boot | settled, test B4 |
| R5 | 3.7 console password and console login | fresh key login: must. Console part: open | Q3 |
| R6 | 3.8 rollback timer | must for the sshd and the firewall step. Topic 20's form | settled, test B1 |
| R7 | Is `ufw status` a check, is `ufw reload` a repair | no and no | settled, test C1 |
| R8 | Order of the first upgrade | access, small apt run, firewall, files, upgrade, image check, reboot, Xray | settled, test D2 |
| R9 | 8.3 how Xray is installed | own steps with a pinned hash; until test E1 has passed, the pinned script | settled, test E1; place of the download: Q7 |
| R10 | 8.4, 9.18, 12.5 who updates Xray | nobody on the server | settled; upgrade command: Q8 |
| R11 | 2.4 `-updates`; `"always"` | rec, on; `"always"` for both values | settled; Q1 |
| R12 | 6.1 `fq` and a modules file for BBR | neither | settled, test A5 |
| R13 | 9.24 `kernel.panic`, 6.5, 6.6 | 9.24 rec, one line; 6.5 opt; 6.6 nothing | settled, test A6 |
| R14 | LLMNR on Debian | on as shipped, switch it off. Ubuntu: nothing to do | settled from source, no test possible here |
| R15 | Where the REALITY keys are made, copy or no copy | open | Q9 |
| R16 | Does topic 18's boot image fault exist on minimal images | the damaged file can appear, but the server does not need it to boot. Dracut line on every 26.04 | settled from source (S1, S6), test D3 |
| R17 | Login scripts, locale, ssh-audit counts | no real contradiction | settled |
| R18 | `is-active` or `is-enabled` for the socket; `reboot -i` | `is-enabled`; never `-i` | settled, test A7 |
| R19 | Encrypted DNS; 9.1, 9.3, 9.4, 10.2 | no DNS service in the config; the four are opt | settled; Q10 |

### 1.3 The nineteen known disagreements

#### R1. SSH crypto file (3.13), `DebianBanner no`, ssh-audit (3.15)
- **Side A, recommended:** 01:11, 01:82, 01:84, 01:130, 01:375, 21:59, 21:173, 22:80, 23:79. Lab-tested: ssh-audit goes from 6 `[fail]` lines to 0 (22:233-241 on 24.04, 23:282-291 on 26.04).
- **Side B, optional and off:** 24:27-28, 24:57-58, 24:189-208, 24:612, 24:733, 24:751, 11:67, 11:387, 16:77, 16:485, 17:689, 19:93, 19:683. Lab-tested: the file gives the server one constant fingerprint (HASSH) that no stock Ubuntu has, and a current client negotiates the same algorithms with and without it.
- **Same conditions?** Yes, same releases. The two labs measured different things: A a tool's rating, B what an outsider sees. No note names an attack that goes through the stock algorithms (11:387).
- **Ruling:** opt, off by default. No `DebianBanner no`: it hides the package version, but a banner without the suffix is itself rare (24:27). Ssh-audit is a tool for the tests of Jerry, not a step for the user.
- **If somebody wants the file:** topic 1's subtracting form (01:11), never a fixed list. No `RequiredRSASize 3072`: it locks out people with an RSA-2048 key (17:348).
- **Follow-up:** the gate "no `[fail]` line" (22:33, 01:84) can never pass with stock algorithms. Compare with the stock counts instead (6 on both releases).

#### R2. fail2ban (4.15, 4.16)
- **Side A, recommended:** 21:201, 21:203, 22:92-93, 23:95-96. The labs tested that it works, not that it is needed.
- **Side B, optional, default none:** 02:10, 02:23, 02:88-94, 02:411-417, 11:66, 11:386, 19:104-105, 09:71, 24:627.
- **Same conditions?** Yes. Side B adds what the labs did not look at: with key-only login there is nothing to guess, the program reads text from strangers as root, and as shipped it fails without a word where `nft` is missing.
- **Ruling:** opt, default none. If it is offered: name `nftables` in the install command (own check S2, 02:52, 19:104), and on Debian 12 add `backend = systemd`.

#### R3. Outgoing port 25 (4.21)
- **Side A, nice to have:** 02:10, 02:95, 24:628. **Side B, recommended:** 07:21, 07:55, 07:494-547, 11:65, 11:358.
- **Same conditions?** Yes, and both name the same command. Only the weight differs. Side B showed in the lab that the rule also covers the traffic of the proxy users.
- **Ruling:** rec, `ufw reject out 25/tcp`. One line, no upkeep, and it prevents the one abuse that gets an account closed. `reject`, not `deny`, so that a program fails at once (02:95).

#### R4. cloud-init off (5.13), and 3.1, 3.10
- **Side A, recommended, after the setup:** 21:229, 22:86, 17:227, 17:360, round 1. **Side B, must, right after the first boot:** 05:18, 05:38, 05:58, 11:61, 24:60, 24:632, 18:761.
- **Evidence:** a real boot with a new instance ID on 24.04 (22:525-533): the marker file held every setting. Without it a new ID unlocked root and brought the default user back (05:178-184).
- **Ruling:** must where cloud-init exists. Order: `timeout 600 cloud-init status --wait --long`, then `touch /etc/cloud/cloud-init.disabled` (05:241-249). Then the reboots of the setup are covered too.
- **3.1** (`99-local.cfg`): rec as a second layer (05:59), not must (01:67, 22:70, 21:157). **3.10** (editing `50-cloud-init.conf`): opt (01:77, 05:60, 22:77, 24:610), not must (19:90, 21:169, 23:76), because `00-hardening.conf` wins anyway.
- **Price, to be said in the report:** panel functions that go through cloud-init stop, the disk no longer grows by itself (05:280), and a copy of the server with another network card may have no network (05:282). Test C4.
- **Follow-up:** 26.04 with a real boot is still open. Test B4.

#### R5. Console password and console login (3.7)
- **Side A, must:** 01:69, 01:74, 22:74, 23:73. **Side B, split:** 17:59-60, 17:332, 17:529, 17:705, 17:720 (fresh key login must, console login a choice); 24:51 (a password only after the hardening, 20 or more characters); 16:101 (`--disabled-password`, no password at all).
- **Same conditions?** Yes. It is a question of taste about the way back, not of fact.
- **Facts that both sides need:** on Ubuntu the emergency shell opens without a password when root is locked (01:12, 01:28, 22:31). On Debian it refuses (01:88, 19:130). So on Ubuntu the locked root is no reason for a password.
- **Ruling:** the fresh login with the key is a must (settled). The console password goes to the author, question Q3.

#### R6. The rollback timer (3.8)
- **Rating, side A, rec:** 01:75, 15:50, 19:88, 20:65, 22:75, 23:74. **Side B, must for two steps:** 02:101, 16:74, 17:61, 24:608.
- **Form, side A, `--on-active=`:** 15:50, 16:270, 22:75, 22:286, 22:316, 23:315. **Side B, a fixed point in time:** 20:18, 20:33-34, 20:175-323, 02:55, 01:75, 22:112.
- **Evidence:** lab-tested on a booted 24.04: a countdown of 150 s fired after 247 s, because `daemon-reload` starts it again (22:40, 22:296). Topic 20 repeated it on four versions.
- **Ruling:** must for the sshd step and the firewall step, opt everywhere else. The undo commands go into a script file, not into the command line. Pattern (20:175-276):
  ```sh
  systemctl reset-failed '<tool>-rollback.*' 2>/dev/null
  up=$(cut -d. -f1 /proc/uptime)
  systemd-run --unit=<tool>-rollback --on-boot=$((up+300))s --timer-property=AccuracySec=1s /bin/sh /root/<tool>-rollback.sh
  systemctl is-active <tool>-rollback.timer      # must print: active
  ```
- **Overruled:** two limits in one timer (17:291-292): the script then runs twice (20:133). `--collect` (17:45): it hides a failed rollback (20:132). Commands with `;` in the `systemd-run` line (01:865-871, 22:286, 23:315): on Debian 12 they break after a reload (20:128). A timer that is `inactive` or gone as the proof that it was cancelled (02:776, 17:318): it looks the same after the rollback has fired. Read the mark file (20:127).
- **Follow-up:** tests B1 to B3. A rollback that fired is a failed run, and the tool has to say so (02:101, 20:1217).

#### R7. `ufw status` as the check, `ufw reload` as the repair
- **Check, side A:** 22:41, 22:117, 23:87, 07:727, 23:540. **Side B:** 02:27, 02:40, 02:97, 09:29, 09:96, 17:389, 20:23, 20:760, 19:752 (first half).
- **Repair, side A:** 02:102, 02:220, 22:116, 22:494, 19:752. **Side B:** 09:97, 09:381.
- **Same conditions?** Yes for the check: `ufw status` prints its own files. It said `active` while the kernel accepted everything (02:40). Not quite for the repair: 22:494 used `flush ruleset`, which also removes the chains. Then `ufw reload` works. After `iptables -F` the chains are still there but empty, and ufw does not put the jumps back. Then `ufw reload` closes every port, SSH included (09:381). The files behind it are the same on 24.04 and 26.04 (own check S3).
- **Ruling, check:** read the kernel. `iptables -S INPUT` and `ip6tables -S INPUT` must show the policy `DROP` *and* the jump `-j ufw-before-input` (IPv6: `-j ufw6-before-input`), then compare `ufw-user-input`. Topic 2's script lacks the jump and printed `OK` in the broken state (09:602). Use topic 9's lines (09:293-296).
- **Ruling, repair:** never `ufw reload`. Use `/usr/lib/ufw/ufw-init flush-all && ufw --force enable`, with a rollback armed, or reboot.
- **Follow-up:** test C1 runs both scripts and all repairs on real machines.

#### R8. The order, above all the first upgrade
- **Side A:** upgrade before the firewall: 05:524, and topic 1's step table (01:897-898: reboot in step 16, firewall in step 17). **Side B:** firewall before the upgrade: 17:12, 17:41, 24:30, 24:50, 24:287, 16:50.
- **Same conditions?** Yes. Side B's reason: the upgrade can bring programs that open a port. On an image that is weeks old the first upgrade also brings the fixed kernel, so it must not wait long.
- **Ruling, one order for all notes:**
  1. read-only preflight (16:68), compare and pin the host key
  2. log in with a key
  3. wait for cloud-init, then switch it off (R4)
  4. admin user, sudo rule, `authorized_keys`, fresh login
  5. rollback, `00-hardening.conf`, fresh login, cancel the rollback
  6. small apt run: refresh the lists with `--error-on=any` and `-o Acquire::Retries=0`, upgrade `apt` itself first (03:79), install `ufw` where it is missing (minimal images, Debian)
  7. rollback, firewall, fresh login, cancel the rollback
  8. everything the upgrade needs: swap (16:83), the dracut line on 26.04 (18:76), update files, sysctl file
  9. full upgrade
  10. boot image check: `find /boot -name 'initrd.img-*' -size -10M` prints nothing (18:77)
  11. reboot, look at the new boot ID and the new kernel
  12. Xray with its secrets
  13. clean-up, automatic reboot on as the very last file (03:86, 03:196)
  14. last reboot, status check of topic 9
- **Note:** 17:623 says that topic 24 puts the firewall after the reboot. That was an earlier version of topic 24. It now says "before" (24:287).
- **Open detail:** one reboot (18:762) or two (24:287): question Q15. Follow-up: test D2.

#### R9. How Xray gets on the server (8.3)
- **Side A, the official script with a pinned hash and version:** 08:11, 08:57, 21:259. Lab-tested on 24.04 and 26.04. **Side B, own steps:** 24:31, 24:62, 24:646, 16:89, 11:54, 08:484-500. Read in the script, but never run by hand (08:554, 24:761).
- **Same conditions?** Same result on disk. Side A has the better test today, side B the better trust chain: no foreign script runs as root, and there is one hash instead of two pins.
- **Ruling:** own steps, once test E1 has passed on both releases. Until then the pinned script, with its SHA-256 *and* the version number. Never `bash -c "$(curl …)"`.
- **Open:** laptop or server as the place of the download: Q7.

#### R10. Who updates Xray (8.4, 9.18, 12.5)
- **Side A, somebody does:** an upgrade command (08:74), an optional timer (24:66), a weekly check (round 1, 9.18). **Side B, nobody on the server:** 03:75, 09:73, 18:47, 18:70, 18:75, 18:81, 24:67.
- **Evidence:** lab-tested by topic 18: an old server accepts all newer clients, a newer server refused older ones twice since July 2026. So an automatic update can cut off phones over night, while every check on the server stays green.
- **Ruling:** no timer and no check on the server. The tool on the laptop compares the installed hash with its own pin when somebody runs it (09:73, 24:67). The cure for age is a new server by a date (24:64). The sandbox is therefore a must, see F23.
- **Open:** whether the tool offers an upgrade command at all: Q8.

#### R11. Update sources (2.4) and `"always"`
- **`-updates`, side A, on:** 03:17, 03:63, 03:296-299, 11:47, 19:81, 22:68. **Side B, both are defensible:** 18:718, with the case of November 2024 (18:704): an OpenSSH update in `-updates` refused connections on servers with their own SSH port.
- **Same conditions?** The case needs a changed SSH port. Jerry leaves SSH on 22 by default, and then no note knows a lockout from `-updates` (18:718).
- **Ruling:** rec, on. A broken VPN is noticed and rebuilt, a taken-over server is not noticed (03:299). For a server with another SSH port the author may choose security only: Q1.
- **`"1"` or `"always"`:** 03:169 has `Unattended-Upgrade "1"`, 18:58 and 18:318 want `"always"`. **Ruling: `"always"`.** Nothing in topic 3 speaks against it, and with `"1"` a bug stopped all updates on Ubuntu 25.10 in October 2025 (18:58). Small addition from my own check (S7): `apt-daily.service` runs twice a day and uses the same value, so `"always"` also means one more download run a day. That is harmless.

#### R12. `fq` and a modules file for BBR (6.1)
- **Side A, both:** 08:67, 19:112, 21:233, 22:103, 23:103. **Side B, neither:** 06:42-43, 06:73-74, 06:212, 06:776.
- **Same conditions?** Side A repeats round 1's two files. Side B read the kernel source: writing the sysctl loads the module. Topic 8's module file has another reason: an Xray unit without `CAP_NET_ADMIN` cannot load the module itself (08:558). With the sysctl file the module is loaded at boot by root, so that reason falls away.
- **Ruling:** one line, `net.ipv4.tcp_congestion_control = bbr`. No modules file, no `default_qdisc`. BBR paces by itself, and on the 26.04 standard image `fq` never reaches the card (06:43, 23:31).
- **Follow-up:** test A5 (boot without the module file), test E5 (`ss` shows `bbr` for the sandboxed Xray).

#### R13. `kernel.panic` (9.24), redirect settings (6.5), `rp_filter` (6.6)
- **9.24, side A, opt:** 18:40, 18:71, 09:79, 21:275. **Side B, rec:** 06:22, 06:86.
- **Same conditions?** No, and that is the solution. Topic 18 talks about a kernel that cannot find its disk: the sysctl file is read too late for that. Topic 6 talks about a crash of the running server: there it works.
- **Ruling:** rec, one line `kernel.panic = 10` in the sysctl file that is written anyway. With it the server is back after a minute. Without it the server stays dead until somebody looks, and nobody looks. Never `panic=10` alone on the kernel command line (18:87, 18:440). On the minimal images the kernel already starts with `panic=-1`, which means restart at once (S6). There the line changes nothing that matters.
- **6.5:** rec in 19:113, 20:69, 21:235, 22:105, 23:105, opt in 06:78-79. **Ruling: opt.** Only the form with `*` reaches the real card (06:78). **6.6:** rec in 19:114, nothing in 06:48 and 06:80. **Ruling: nothing.** The values behave the same with one card (lab-tested).
- **Follow-up:** test A6.

#### R14. LLMNR on Debian
- **Side A, off on Debian 13:** 02:56, 02:87. **Side B, on:** 07:18, 07:36, 07:54, 19:26, 19:47, 19:103, 19:131, 19:783-799.
- **Same conditions?** Yes. Side A relied on the changelog, side B read the build rules of the package. Build rules win.
- **Ruling:** on Debian 12 and 13 with `systemd-resolved` installed, port 5355 is open as shipped. Write the drop-in with `LLMNR=no` and `MulticastDNS=no`. On Ubuntu do nothing (21:199, listeners of both images). The firewall hides the port anyway.
- **Not testable here:** no Debian.

#### R15. The REALITY keys: where made, and is there a copy
- **Side A, made on the server, no copy:** 24:33, 24:47. **Side B, a copy on the laptop as an option:** 09:17, 09:44-45, 09:83, 09:99, section 8 of topic 9 (rebuild with the same links). V1 makes them on the laptop.
- **Same conditions?** Yes. Both are defensible: a copy is one more place to lose the secret, and it is the only way to rebuild without new links for everybody.
- **Ruling:** question Q9. Test E9 shows whether the rebuild with old keys works.

#### R16. The cut-off boot image and the minimal images
- **Side A:** 18:76 and 18:756 want the dracut line on 26.04. **Side B:** 04:203, 04:487, 04:615: minimal images have no dracut, so the fault cannot happen, and the line is needed only where `command -v dracut` finds something.
- **Own checks S1 and S6** (section 1.5): both are partly right. The *untouched* minimal image has no dracut. But the first kernel update installs it as a recommended package and builds a boot image, with the same `zstd -15`. So the damaged file can appear there too. But the minimal images start the kernel without a boot image first and use it only when that fails. So on a disk that the kernel knows by itself (virtio) the damaged file should not stop the server.
- **Ruling:** write the dracut line on every 26.04, standard or minimal, before the first upgrade. Use `mkdir -p /etc/dracut.conf.d`, because the folder does not exist on the minimal image. Never decide by `command -v dracut`. Rating: must on the standard image, rec on the minimal one.
- **Follow-up:** test A1 (standard), test D3 (minimal).

#### R17. Three pairs that only look like contradictions
- **Login scripts:** 22:36 and 22:102 measured 5 to 9 s against 2.5 s per new connection, 04:40 and 04:71 measured 0.1 to 0.4 s. The first is an emulated machine, the second the host's own processor. **Ruling:** 5.14 is opt, nothing. Connection sharing saves the time anyway.
- **Locale:** 22:100 (24.04) found only noise, 14:68 suggests `LC_ALL=C`, 04:35 and 04:68 found that 26.04's `date` and `sort` change with the client's `LC_*` and want `C.UTF-8`. Different releases. **Ruling:** `LC_ALL=C.UTF-8` in every remote command. It works on both releases.
- **ssh-audit:** 6 `[fail]` lines on both releases as shipped. The warnings differ, 18 (22:237) and 7 (23:290), because the releases differ.

#### R18. Socket question, and forcing a reboot
- `systemctl is-active ssh.socket` (01:293) or `is-enabled` (20:1205, 19:95). **Ruling: `is-enabled`.** A socket that has failed on Ubuntu is not active either, and then the tool would take Debian's way, which repairs nothing.
- `systemctl reboot -i`: 20:89 says never. 19:385 and 19:995 use it only as a test on Debian. No contradiction. **Ruling:** the tool never forces a reboot. It waits for the apt lock and compares the boot ID afterwards (20:1214).

#### R19. DNS services, alerts, backup
- **DNS:** V1's server config has a `dns` section with a NextDNS account, and 17:582 and 17:594 still ask the user for its ID. 07:17, 07:60-61, 18:18, 18:79 and 09:607 want none: lab-tested by topic 18, a dead DNS account kills every connection while the server looks healthy. **Ruling:** no outside service in the server's config except the REALITY target. The author has to agree, because V1 does it differently: Q10.
- **9.1, 9.4, 10.2** opt (09:56, 09:59, 09:83, 16:92, 16:94-95). **9.3** is rec in 16:93 and opt in 09:58. **Ruling: opt.** The monitor stays green while the VPN is dead (lab-tested by topic 9), and nobody reads the mail.

### 1.4 Further disagreements found while reading

Same rules. "Lab" means lab-tested, "doc" a document or changelog, "ok" own knowledge.

| # | Item | Side A | Side B | Ruling and reason |
|---|---|---|---|---|
| F1 | 2.2 `--no-install-recommends` | for everything: 16:70, 21:141 | not for fail2ban: 02:52 | For single packages yes, with `nftables` named where it is needed. **Not for the full upgrade:** on the minimal images it leaves out the boot image tools that the kernel package recommends (S1). |
| F2 | 2.3 unattended-upgrades in Debian's images | unknown: 03:212, 03:689 | in the images and on: 19:44, 19:80 (package lists) | Follow 19, and run the install command anyway. It is harmless when the package is there. |
| F3 | 2.4 rating | must: 21:145, 19:81 | rec: 03:63 | **rec.** The default (security only) already closes the holes, a few days later. |
| F4 | 2.6 `AutocleanInterval` | write it: 03:65, 03:170, 21:147 | nothing: 04:37, 04:69 | **Write it.** One line in a file that is written anyway. The minimal images do not have the file `20archive` that does this on the standard images (S4). |
| F5 | 2.7 automatic reboot | rec: 21:149 | must: 03:66, 18:60, 24:725, 19:82 | **must.** Without it a fixed kernel never starts to work, and nobody will reboot by hand. |
| F6 | 2.8 fixed times for the apt timers | rec: 21:151, 23:66 | opt, nothing: 03:67, 20:64 | **opt, nothing.** With `"always"` and `now` a fix waits 18 hours on average, with fixed timers 14 (03:247-248, calculated). Four hours are not worth two more files and one timetable for all servers (03:253). |
| F7 | 2.9 needrestart | must: 11:46, 21:153, 22:69, 23:67 | rec: 03:68; opt: 19:83 | **rec.** "Nothing to do" is true only for the standard images. Minimal images and Debian do not have it: install it there (S4). The reboots of 2.7 cover most of it. |
| F8 | 4.13 what listens | every now and then: 19:103, 21:199 | once per run: 02:87, 11:52, 24:626 | **Once per run**, and again whenever the tool is run. |
| F9 | 5.6 time sync | check it regularly: round 1 | once: 04:65, 18:63 | **Once.** Both releases do it by themselves. |
| F10 | 5.8 host name and `/etc/hosts` | rec: 05:63, 21:219, 22:99 | nothing: 04:34, 04:67, 07:35, 07:56 | **Nothing.** `sudo` finds the name without the line (lab, 04). Never use the tool's name as host name (24:669). |
| F11 | 5.10 journal limit | must: 19:110, 21:223, 23:101, 24:630 | rec: 20:68, 22:101; opt: 18:45, 18:64 | **opt.** The journal is capped as shipped, 10 % of the disk and at most 4 GB (verified, 20:1212). If written: 200M (20:68). A limit in days is a privacy question for topic 13. |
| F12 | 5.11 log files | purge rsyslog, rec: 04:80 | must on 24.04: 18:65 | **Both are right:** the tmpfiles line for `btmp` is a must on 24.04 (4.6 GB in two months at the highest rate seen, lab). Purging rsyslog on the Ubuntu standard image is rec: it keeps a second copy of everything. 20:92 names a file as the other way. The purge is one command and leaves nothing to maintain. |
| F13 | 5.14 login messages | opt with commands: 22:102, 22:114 | opt, nothing: 04:71 | **opt, nothing** (R17). |
| F14 | 6.3 connection table | two files: round 1, 22:104, 23:104 | one modprobe line, up to 1 GB only: 06:54, 06:76; nothing: 09:76 | **Follow 06**, rec up to 1 GB. The way with one line is read from source: test A5. |
| F15 | MPTCP off: which file | own file: 11:365 | the one sysctl file: 06:88 | **One file**, `99-zz-<tool>.conf`. Rating rec on all sides (06:88, 11:62, 24:55). |
| F16 | 6.1 BBR, core or not | rec, the one line worth it: 06:73 | "full" profile or never: 17:692 | **rec**, but it is comfort, not safety. The author sets the profile: Q13. |
| F17 | Rule against IP options | in `before.rules`: 11:370-377 (untested there) | temporary nft table until the first reboot: 02:793-819; may stay for good: 03:674 | **Follow 02** (lab): temporary, and only when the image is older than the middle of November 2026. Never in `before.rules`: if the module is missing, the whole file fails and the server has no way out. |
| F18 | 7.3 Apport off | edit `/etc/default/apport`: 21:245 | `systemctl disable --now apport.service`: 18:43 | **The command.** An edited package file asks questions at an upgrade. The rating stays rec (21:245, 22:108, 23:110, "nice" in 24:637): one command, and one root program less that reads crash data. |
| F19 | 7.5 rare network modules | rec: 21:249, 22:109 | opt, nothing: 06:56, 06:82, 11:68. "Helps only against somebody who already runs code here": 24:639 | **opt, nothing.** The sandbox allows Xray only the address families it needs. |
| F20 | `/etc/ufw/sysctl.conf` | edit it: 21:299 | leave it: 02:103, 18:320-372 (edited package files) | **Leave it.** ufw's nine values are good. |
| F21 | 8.5 restart delay | fixed 5 s: 08:62, 18:758 | growing delay: 20:71 | **Both work.** Take topic 20's growing delay after test E2, else 5 s. Debian 12 knows only the fixed delay, and one file for all releases must use it too (20:489). In both cases add `Restart=always` (20:482): it also brings Xray back after a clean stop from inside (08:560). |
| F22 | Wait after an Xray restart | state after 3 s: 08:62 | the first connection takes about 5 s: 07:742 | **Both:** ask the state after 3 s, then one TLS connection with a limit of 10 s. |
| F23 | 8.6 sandbox | rec: 08:63, 19:119, 20:72, 21:261 | must: 11:53, 24:63 | **must.** Xray is the one open program that nobody updates (R10). |
| F24 | 8.8 memory limit | `MemoryMax=75%`: 20:46, 20:73 | nothing: 08:68, 18:66, 24:649 | **opt.** If written: `MemoryMax=75%` together with `MemorySwapMax=0` (04:610), never `MemoryHigh=` (20:73). Test E6. |
| F25 | Blocked addresses for Xray | four ranges, never localhost: 08:64 | longer list with exceptions: 20:91, 20:591-604, 07:65 | **Topic 8's list now**, topic 20's list after test E3. Without its `IPAddressAllow=` line it breaks every client. |
| F26 | Bind rules, why 24.04 and 26.04 differ | the systemd version: 08:65, 08:315 | build option: 20:90, 20:130 | **Topic 20.** The rule does nothing on 24.04 and Debian 12. Write it anyway only if the text says so. |
| F27 | 10.1 snapshot | nice: 24:659 | opt: 09:82 | **opt.** Holds all secrets, brings old holes back. |
| F28 | Marks on the server | "setup not finished": 16:99 | opt: 17:71; state file without secrets: 24:74 | **One file**, `/root/<tool>-state`, mode 0600, without secrets: versions, dates, hashes, last finished step. Checks read the server, never the mark (17:24). |
| F29 | A sudo rule for an hour | with a timer: 01:502 | not needed: 17, 24; `r!` line if used: 20:302-309 | **Do not use it.** If you must: with the `r!` line, or a reboot leaves the rule for good. |
| F30 | 5.1 swap, from which size | must up to 1 GB: 18:61, 16:83 | below 1.5 GB: 16:702; below 2 GB: 17:568 | **One rule:** 1 GB of swap when `MemTotal` is below 2,097,152 kB (2 GiB). That covers servers sold with 1 GB (must) and with 2 GB (rec, 04:60), because the kernel always reports a little less than the machine has. Not where swap exists already, not in containers. |
| F31 | Is the boot image whole | a remark that topic 18 checks with `zstd -tq`: 19:852, 19:1043 | size: 18:234, 18:817 | **No contradiction any more:** 18 changed its check. Size on Ubuntu. On Debian `lsinitramfs` (19:852), because its images may be smaller than 10 MB (18:77). |
| F32 | `LoginGraceTime` | 30: 01:119 | 60: 14:606, 14:950 | **60**, if the line is written at all. 30 s are too short for somebody who has to approve the key in a window. |
| F33 | Stop the client's locale | `-o SendEnv=-LC_*`: 22 section 6 | has no effect: 14:35 (lab) | **14.** Set `LC_ALL` in the command. |
| F34 | What `ConnectTimeout` covers | the key exchange too: 15 (raw findings) | ends at the banner: 14:36 (source and test) | **14.** The tool needs its own time limit around ssh. |
| F35 | sshd after a new host key | restart, "needs a live test": 05:484-487 | the signal is the reload: 20:138 (source) | **20.** Use `sshd -t && systemctl try-reload-or-restart ssh`. |
| F36 | When may the server restart | fixed hour: round 1, 17:712 (`03:17 UTC`). A random minute between 02:00 and 05:00: 24:56 | `now`: 03:183 | **`now`** by default. A fixed time that is the same everywhere is a pattern (17:46). An hour before 07:00 server time, random or not, delays every fix by almost a day (03:254). Q2. |
| F37 | Size of the core | 49 items: 24 | 51 items: 17:697 | **No contradiction**, the lists overlap. 3.1, 3.17, 3.18 are core in 17 and nice in 24. Q13. |
| F38 | sshd limits that a stranger can measure with a few connections | `MaxAuthTries 3`, `LoginGraceTime 30`: 01:118-119; `PerSourceMaxStartups 5`: 02:107, 02:828 | "no mark without a gain": 24:733 | **No note weighs the two.** By topic 24's own rule (inference): `PerSourceMaxStartups 5` may stay, because its gain is measured: without it one address keeps the owner out of SSH (02:563-570, lab). `MaxAuthTries 3` and a short `LoginGraceTime` have no measured gain with key-only login, and both can lock out the owner (01:335, 14:950): leave them at the shipped values. Q5. |
| F39 | The other lines that topic 20 corrects | 02:744-776, 03:624, 05:103, 17:254, 17:630, 21:1822, 22:463, 22:473, 22:494, 23:527, 23:534, 23:538 | 20:122-165 | **Follow topic 20 in all of them.** Its side is lab-tested or read in the source. The main ones: one unit per `is-active` call, `timeout 300` in front of `is-system-running --wait`, `--recursive-errors=no` for `systemd-analyze verify`, and always `ssh`, never `sshd`, as the unit name. |
| F40 | IPv6 when the outside test fails | switch it off: 17:563 | never: 07:19, 07:58, 07:288 | **Never.** The usual switch does not last (07:19), a test can fail for other reasons, and another project cut off servers in exactly this way (07:367). |
| F41 | 2.10 Ubuntu Pro | rec: 21:155 | opt, nothing: 03:69, 19:84 | **opt, nothing.** The token is one more secret, the gain is small. |
| F42 | 3.19 wait and retry after refused logins | rec: 19:98, 21:183, 23:83 | must: 01:90 | **must in the tool, nothing on the server.** 26.04 blocks an address for a while after failed logins, and that can be the admin's own. |
| F43 | 4.10, 5.4, 5.5 (ufw logging, out of memory, kdump) | rec: 19:102, 21:197, 21:211, 22:91, 23:99 | opt: 02:84, 04:63-64, 18:62, 21:213 | **opt, nothing.** Both sides say that the shipped state is right. Only the word differs. |
| F44 | 5.9 language | rec: 21:221, 22:100 | must: 04:68 | **must in the tool** (the prefix of R17), nothing on the server. |
| F45 | 9.10, 9.14, 9.16, 9.17, 9.19 (messages and lists) | rec: 19:120, 19:122, 21:269-273, 03:76 | opt: 03:74, 09:65, 09:69-74, 11:69, 20:76 | **opt, nothing.** Without a reader a message does nothing. The status command stays rec (09:64, 20:75). |
| F46 | 12.3 "patch now" | rec: 03:78, 19:125 | opt: 09:88 | **opt** as a task. The automatic run needs nobody. Print the command in the documentation for people who have read the news. |
| F47 | 12.9 release upgrade in place | rec, check afterwards: 15:53, 21:277 | opt, rebuild instead: 19:127, 03:77 | **opt.** Rebuild instead. |
| F48 | A finished server copied through a snapshot | rec: 18:88; opt: 05:72 | must not: 24:78 | **must not.** Both servers would share the host keys and all secrets of Xray. Run the tool again instead. |
| F49 | Proxy users and private addresses, above all the metadata address | must, by a routing rule: 05:67 | rec, `IPAddressDeny=` on the unit: 02:109, 07:65, 08:64; opt: 20:91 | **rec, in the unit file of 8.6.** Xray blocks these ranges by itself (07:468), so the unit is the second wall. The must is: never write a rule that switches Xray's own block off. |
| F50 | Names of the files that the tool writes | each note has its own, for example journald `60-<tool>.conf`: 20:68, `90-local.conf`: 21:223 | fixed names inside the server are fine: 17:590 | **Any name, if the order is right:** sshd `00-…` (the first value wins), apt `52…` (after `50unattended-upgrades`), sysctl `99-zz-…` (the last name wins), tmpfiles `00-…` (the first name wins, 20:1037). |
| F51 | Audit mode, a read-only report | must: 17:65 | rec: 24:77 | **Build it.** The tool needs the same checks for itself, because it must not trust its own mark (F28). |

### 1.5 Own checks for this file

All on 2026-12-22. No virtual machine was booted, nothing was installed. apt ran only as `-s` inside private unpacked copies without network.

- **S1. Minimal images get a boot image with the first kernel update.** Unpacked copies of both minimal images, the packages of the bootable image added to dpkg's status file, the package lists of today, then `apt-get -s full-upgrade` with the image's own settings. 26.04 newly installs `dracut`, `dracut-core`, `zstd` and others with kernel 7.0.0-56. 24.04 newly installs `initramfs-tools` and `zstd` with 6.8.0-163. Cause: `Recommends: … dracut | linux-initramfs-tool`, and neither image switches recommended packages off. The Python library behind `unattended-upgrade` gives the same list when only `linux-image-virtual` is upgraded. With `--no-install-recommends` only the kernel packages come.
- **S2. fail2ban without `nft`.** `apt-get -s --no-install-recommends install ufw fail2ban` on both minimal images installs `iptables` and not `nftables`. The packaged default of fail2ban is `banaction = nftables` (read in 1.0.2-3ubuntu0.1 and 1.1.0-8), so it would ban nobody. These two and 1.1.0-9 say `Recommends: nftables | iptables`; only 1.1.1-1 says `nftables` alone.
- **S3. The trap of 09:381 is the same on both releases.** `ufw-init`, `ufw-init-functions` and `backend_iptables.py` are byte-identical in the 24.04 and the 26.04 image (SHA-256).
- **S4. What the minimal images lack.** No `10periodic` and no `20archive` in `/etc/apt/apt.conf.d`. No needrestart, polkitd, rsyslog, logrotate, cron, ufw, iptables, nftables, unzip, jq. Present: unattended-upgrades, chrony (26.04), snapd, apport.
- **S5. Package counts of the images** (manifests): minimal 284 (24.04) and 311 (26.04), standard 664 and 674, as in topic 21.
- **S6. Minimal images start without a boot image on purpose.** Read in the two official disk images (hashes in section 3.1), without mounting or booting them. `/etc/default/grub.d/40-force-partuuid.cfg` sets `GRUB_FORCE_PARTUUID`. GRUB then starts the kernel with `root=PARTUUID=…` and `panic=-1` and loads only the microcode file. If that start fails, the next one loads the full boot image, and `grub-initrd-fallback.service` clears the mark after a good boot. The menu script writes the same pair of starts when a boot image exists later (`/etc/grub.d/10_linux`, 26.04). So after S1 the boot image is only the second choice. Whether a cut-off one really does no harm needs test D3. Side effects of a start without boot image (inference): topic 23's findings about `fq` and redirects on 26.04, which come from the boot image, need not hold on the minimal image. No consequence for the tool.
- **S7. `"always"`.** In `apt.systemd.daily` of both releases the value is read in two places: before the upgrade (line 494) and in the download step of `apt-daily.service` (line 479), whose timer fires at 6 and 18 o'clock plus up to 12 hours. So `"always"` means at most two download runs and one upgrade run a day.
- **S8. When the fixed kernels arrived.** Launchpad's publishing history of [6.8.0-149 on 24.04](https://launchpad.net/ubuntu/noble/amd64/linux-image-6.8.0-149-generic) and [7.0.0-43 on 26.04](https://launchpad.net/ubuntu/resolute/amd64/linux-image-7.0.0-43-generic), read today: `-updates` on 2026-11-05 at 23:22 UTC for both, `-security` on 2026-11-11 at 21:12 UTC (24.04) and 2026-11-10 at 09:56 UTC (26.04).

### 1.6 Lines in the topic notes that must not be copied into the report

The notes stay as they are. These lines are overruled by a ruling above.

| Line | It says | Use instead |
|---|---|---|
| 01:82, 21:173, 22:80, 23:79 | crypto file recommended | R1: optional, off |
| 01:130 | `DebianBanner no` | R1: leave it out |
| 01:293 | `is-active ssh.socket` | R18: `is-enabled` |
| 01:502 | sudo rule for an hour | F29 |
| 01:865-871, 22:286, 22:316, 23:315, 15:50, 16:270 | rollback with `--on-active=` or with `;` in the command | R6 |
| 02:102, 02:220, 19:752, 22:116 | `ufw reload` repairs | R7 |
| 02, check script in section 1 | prints `OK` after `iptables -F` | R7: topic 9's lines |
| 02:56, 02:87 | no LLMNR work on Debian 13 | R14 |
| 03:169 | `Unattended-Upgrade "1"` | R11: `"always"` |
| 03:9, 03:279, 03:285, 03:339, 19:922 | fixed kernels on 6 November, 22 days | S8: 5 November, 21 days |
| 04:203, 04:487, 04:615 | no boot image on minimal images | R16 |
| 05:67 | routing rule against the metadata address, must | F49: rec, in the unit file |
| 05:524 | firewall last | R8 |
| 08:65, 08:315, 08:539, 08:561 | 24.04 and 26.04 treat the bind rules differently because of their version | F26: a build option |
| 24:695 | the bind rules protect | F26: not on 24.04 and Debian 12, there they do nothing |
| 08:67, 19:112, 21:233, 22:103, 23:103 | `fq` and a modules file | R12 |
| 11:370-377 | rule in `before.rules` | F17 |
| 15:556 | `systemd-run … systemctl reboot` | the refusal of 26.04 stays hidden (20:1214). Test the apt lock first, compare the boot ID afterwards |
| 17:45, 17:291-292, 17:318, 02:776 | `--collect`, two limits, `inactive` as a proof | R6 |
| 17:563 | switch IPv6 off when the test fails | F40: never |
| 17:582, 17:594 | ask for a NextDNS ID | R19 |
| 17:623 | "topic 24 puts it after the reboot" | R8 |
| 17:712, 24:56 | restart at 03:17 UTC, or between 02:00 and 05:00 | F36: `now`, or after 07:00 |
| 19:778 | `ufw limit` as an idea | 02:83: skip it |
| 19:852, 19:1043 | remark about topic 18's old check | F31 |
| 21:245 | edit `/etc/default/apport` | F18 |
| 21:299 | edit `/etc/ufw/sysctl.conf` | F20 |
| 21:201, 22:92-93, 23:95-96 | fail2ban recommended | R2 |
| 22:117, 23:87 | check with `ufw status` or `ENABLED=` | R7 |


## 2. Numbers and facts that differ between the notes

"Best value" is the one for the report. Rows marked (=) only look different: the notes measured different things.

| Fact | Values in the notes | Best value and reason |
|---|---|---|
| Fixed kernels for CVE-2026-98432 in `-updates` | 6 November, 22 days: 03:9, 03:279, 03:285, 03:339, 19:922. 5 November, 21 days: 11:8, 11:107. "5 or 6 November": 24:311 | **5 November 2026, 23:22 UTC, 21 days** after 15 October, for both releases (own check S8, Launchpad). The packages came 38 minutes before midnight, so topic 3's date is one day late |
| The same in `-security` | 26 to 27 days: 11:8. "21 to 26 days": 24:725 | **10 November (26.04), 11 November (24.04): 26 and 27 days** (S8) |
| How much earlier `-updates` is | 1 to 8 days: 03:63. 5 to 6 days: 11:47 | Both. 1 to 8 days over the kernels of this autumn, **5 days (26.04) and 6 days (24.04) in the case that counted** (S8) |
| End of normal support for Debian 12 | 11 July 2026: 00:42, 03:446. 12 July: 01:59, 03:53 | **11 July 2026** is the last day (`debian.csv` in both images). The news about the handover is of 12 July |
| Ends of support | "May 2029", "May 2031": 03:77 | 24.04 **31 May 2029**, 26.04 **29 May 2031**, Debian 13 **9 August 2028**, LTS 30 June 2030 (`ubuntu.csv` and `debian.csv` in the 26.04 image) |
| Fixed `apt` on 26.04 (CVE-2026-109518) | 3.2.1ubuntu0.1: 03:548, 19:407. 3.2.2ubuntu0.1: 03:210, 21:465 (=) | The hole is closed **from 3.2.1ubuntu0.1 on**, the current image has 3.2.2ubuntu0.1. 24.04: 2.8.4ubuntu0.1 in both cases |
| Automatic restarts | two to three a month: 03:66. 2.4 to 2.7: 09:499. 120 to 180 in five years: 18:449 (=) | **Two to three a month.** The third number is the same rate over five years |
| Connection table on a 1 GB server | about 7,500: 00:174. 7,600: 06:23. 7,700: 02:104 (=) | **About 7,600.** It is memory divided by 131,072 (02:274), so it depends on what the kernel sees. Not measured on a 1 GB guest: test A5 |
| Memory of Xray | 39 MB: 08:17. 38 MB: 04:102, 18:261. "About 80 MB": 08:17 (=) | **38 to 39 MB resident**, about 12 MB of it Go memory. The 80 MB are the group's count with the kernel's network buffers |
| Sandbox score before and after | 6.9 to 1.4: 08:63. 6.7 to 1.7: 21:1722. 1.6: 20:573 (=) | **6.9 to 1.4** on a running system on both releases. 21 calculated round 1's older files offline, 20 calculated for systemd 252 |
| AppArmor profiles, 24.04 | 102 files, 11 enforced: 21:353. 117 loaded, 23 enforced: 22:438 (=) | **117 loaded, 23 enforced** on the booted server. The first pair counts files in the image |
| AppArmor profiles, 26.04 | 154 files, 79 enforced: 21:353. 179 loaded, 103 enforced: 23:497 (=) | **179 loaded, 103 enforced** |
| ssh-audit with stock settings | 6 `[fail]` on both; `[warn]` 18: 22:237, 7: 23:290 (=) | As stated, one per release |
| New SSH connection | 2.5 to 9 s: 22:36. 12.5 s: 23:266. 0.1 to 0.4 s: 04:71 (=) | **0.1 to 0.4 s** for the login scripts on a normal processor. The large values belong to the emulated lab |
| Size of a healthy boot image | 31 MB on 24.04, 44 to 49 MB on 26.04: 18:234. Maybe under 10 MB on Debian: 18:77 | As stated. The limit of 10 MB is for Ubuntu only |
| Journal limit, if written | 300M: 21:223, 22:101. 200M: 20:68 | **200M** (F11) |
| Memory size up to which the tool adds swap | 1 GB: 18:61. 1.5 GB: 16:702. 2 GB: 17:568 | **`MemTotal` below 2 GiB** (F30). A guest with 2 GB shows 1966 MB (04:97) |
| Newest Xray | v26.11.9: 00:205. v26.12.22: 24:35, 11:136 | **v26.12.22 is the newest (22 December 2026), v26.11.9 stays the pinned one.** Whether v26.11.9 is a normal release or a pre-release is unknown (03:690) |
| Xray's rhythm | "26 tags in 2026": 03:580. "two normal releases from May to early November": 03:581 (=) | Both. Most tags are pre-releases |
| Size of the core list | 49: 24:571. 51: 17:697 (=) | Both count from round 1's 151 items. The lists overlap but are not the same: F37, Q13 |
| Rebuild by | six months: 24:64. Six to twelve: 18:773 | **Six months**, question Q11 |
| Time from a published fix to the fixed server | "1 to 2 days": 00:89. 21 hours more with a reboot at 04:00: 03:254 (=) | **18 hours on average, 37 at worst** with `"always"` and `now`. As shipped, with a reboot at 04:00: 46 and 76 (03:241-248, calculated) |

Checked and equal in all notes: kernels of the images (6.8.0-155, 7.0.0-48) and of the archive (6.8.0-163, 7.0.0-56), OpenSSH 9.6p1 and 10.2p1, systemd 255.4 and 259.9, sudo-rs 0.2.13, package counts 284, 311, 664 and 674, the timers of apt (06:00 and 18:00 plus up to 12 hours, 06:00 plus up to 60 minutes), 722 s for the first upgrade in the lab, SHA-256 of the pinned Xray.

## 3. Plan for the second lab round

### 3.1 Read this first

**Which tests.** Every request for a live test in the notes was collected, merged and put into five packages (A to E). Table 3.9 shows where each request went, table 3.10 lists what this lab cannot do.

**Priority.** *P1*: a wrong assumption means lockout, a server that does not boot, updates that stop in silence, or a check that lies. Do these before the report calls the measure "tested". *P2*: the report makes a claim that nobody has seen on a booted machine. *P3*: only if time is left.

**Lab facts** (lab manual `/home/user/lab/README-lab.md`, checked again today):

- Host: 4 cores, 15 GB memory, 32 GB free disk, QEMU 8.2.2, no KVM. Everything is emulated. Do not install anything on the host.
- Standard images: `/home/user/lab/images/{noble,resolute}-server-cloudimg-amd64.img`. Never write to them, always use an overlay.
- Minimal images: downloaded today into `/home/user/work/25/img/`, hashes compared with the published list.

| File | Size | SHA-256 | Source |
|---|---|---|---|
| `ubuntu-24.04-minimal-cloudimg-amd64.img` (2026-12-11) | 233 MB | `998917f30f02a11770923b651ee0b8526b54096b375981b4b3d1fbf232e59b60` | `https://cloud-images.ubuntu.com/minimal/releases/noble/release/` |
| `ubuntu-26.04-minimal-cloudimg-amd64.img` (2026-12-15) | 385 MB | `6276f470cea9c21de7398fddc0bc4fece670cded8b054792a797e5f80586fd2b` | `https://cloud-images.ubuntu.com/minimal/releases/resolute/release/` |

- The disk of a minimal image is only 3.5 GB. Make the overlay larger (`qemu-img create -q -f qcow2 -F qcow2 -b <image> disk.qcow2 10G`). cloud-init grows the file system at the first boot.
- A real kernel update is possible: the images have 6.8.0-155 and 7.0.0-48, the archive has 6.8.0-163 and 7.0.0-56, but on 2026-12-22 only in `-updates`. So use topic 3's update file, which allows `-updates` (03:166-184), with `"always"` instead of `"1"` (R11).
- Guests reach only the HTTPS proxy of the host. Three lab-only changes are needed: the lab certificate, `https://` in the apt sources, and the proxy. For services such as `apt-daily-upgrade.service` the proxy has to stand in a file: `/etc/apt/apt.conf.d/99lab-proxy` with `Acquire::https::Proxy "http://10.0.2.2:<port>";`. The port can change during the session. Never report these three as steps for real servers.
- Guests have no time servers and no outside DNS. `NTPSynchronized=no` is normal here.
- Guests do get an IPv6 address from QEMU's network (`fec0::…`, seen in the logs of topics 22 and 23), but nothing outside answers over IPv6.
- Console: `-serial unix:console.sock,server,nowait`, driven by `/home/user/lab/22/console.exp` and `/home/user/lab/22/sulogin.exp`.
- Xray zip, configs and test scripts: `/home/user/lab/08/stage/`.
- Every command in this plan is meant for a guest, never for the host. Some of them crash or lock the machine on purpose. The only host commands are `qemu-img`, QEMU itself, `ssh` and the console scripts.
- Work in `/home/user/lab/25/<package>/`. SSH ports on the host: A 2231, B 2232, C 2233 and 2234, D 2235 and 2236, E 2237. Other forwards: 31xxx to 35xxx.

**Times measured in this lab** (emulated): SSH answers after 130 to 261 s, reboot 211 to 265 s, `apt-get update` 161 to 226 s, full upgrade 722 s, `ufw enable` 17 to 21 s, new SSH login 3 to 13 s, 1 GB swap file 22 to 31 s. The estimates below use these numbers. Building a boot image on 26.04 with one virtual processor is my guess: about 5 minutes.

**How many machines at a time.** Four cores carry about four busy virtual processors. Five packages at once make every test about twice as slow. Better: first A, B and D (the worst damage), then C and E. One machine per package, except where the text says two. Use `-smp 1` unless the test says otherwise.

**Report for every test:** ID, release, image, exact commands, trimmed output, time, and which prediction was right.

### 3.2 Start disks (once, about 50 minutes with two machines side by side)

| Disk | Content | Used by |
|---|---|---|
| `n-std-0`, `r-std-0` | 24.04 and 26.04 standard: first boot finished, lab key for `ubuntu`, lab changes, lists refreshed, all updates downloaded (`apt-get -y -d full-upgrade`), nothing installed, powered off | B4, and as the base of the next two rows |
| `r-std-K` | `r-std-0`, everything upgraded *except* the kernel (`apt-mark hold` on the `linux-*` meta packages, full upgrade, `apt-mark unhold`) | A1 |
| `n-std-1`, `r-std-1` | fully upgraded and rebooted, two kernels installed, cloud-init switched off, admin user with key and sudo rule | A2 to A8, B (without B4), C, E |

Make each one an overlay on the one before. Then every test starts from its own fresh overlay. Package D uses the untouched minimal images. If the start disks are missing, each package has to make its own: 35 minutes more.

### 3.3 Overview of the packages

| Package | Machine | P1 | P2 | P1 + P2 | P3 |
|---|---|---|---|---|---|
| **A** Kernel update, boot, crash | 26.04 standard, 1 processor, 1024 and 512 MB, some 24.04 | A1, A2a | A4, A5, A6, A7 | about 4 h, or 3¼ h with two machines in A1 | A2b, A3, A8 |
| **B** Rollback, SSH, services | both standard, 2 GB | B1, B2, B3, B4, B6 | B5, B7 | about 3 h | B8, B9, B10 |
| **C** Firewall, checks, network | both standard, 1 GB, two machines in C3 | C1, C2 | C3, C4, C5 | about 3 h | C6, C7 |
| **D** The whole setup on minimal images | both minimal, 1 processor, 1 GB, side by side | D1, D2, D3, D5 | D4, D6, D7 | about 3¾ h | D8, D9, D10 |
| **E** Xray as a service | both standard, 2 processors, 2 GB | E1, E2, E4 | E3, E5, E6, E7, E8 | about 3 h | E9, E10 |

**If time is short, this order over all packages:** A1, D2 with D3, D5, C1, B2, B3, B6, A2a, C2, E1, E2, B4, E4, A5.

### 3.4 Package A: kernel update, boot, crash

**A1. Does the daily update leave a whole boot image on a small 26.04? (P1)**
- *Damage:* the server does not come back after an automatic reboot, and nothing said so before.
- *Machine:* `r-std-K`, 1 processor. Runs 1 and 2 with 1024 MB, runs 3 to 5 with 512 MB.
- *Steps* (18:452, 04:209): a fresh overlay per run. Topic 3's update file, but `Automatic-Reboot "false"` so that you can look first. Then per run: (1) nothing; (2) the tool's setting: 1 GB swap (04:121-133) *and* the dracut line (18:227-230); (3) nothing; (4) swap only; (5) dracut line only. Then `free -m`, `systemctl start apt-daily.service`, `systemctl start apt-daily-upgrade.service; echo $?`. Read `ls -l /boot`, `find /boot -name 'initrd.img-*' -size -10M`, `journalctl -k | grep -i 'out of memory'`, `grep pswp /proc/vmstat`, `dpkg --audit`, `ls /run/reboot-required`. Then `systemctl reboot` and wait six minutes, else read the console.
- *Predictions:* (1) whole, with little reserve. (2) whole. (3) cut off, exit 0, no message, then a kernel panic "Unable to mount root fs" (18:215, 18:222). (4) whole if topic 4 is right that the waiting program moves to swap (04:199-201), cut off if not. (5) whole (18:217).
- *Decides:* whether 1 GB without the line is already dangerous, whether swap alone is enough, and Q12 (512 MB).
- *Time:* about 25 minutes per run. Two runs side by side are fine.

**A2. Does a cut-off boot image stop the server, and do two files help? (a: P1, b: P3)**
- *Damage:* the "must" for the dracut line stands on this. So far it comes from bug reports only (18:221).
- *Machine:* `r-std-1`, 2 GB. Part b also on `n-std-1`.
- *Steps:* (a) `truncate -s 500k /boot/initrd.img-$(uname -r)`, reboot, watch the console for six minutes (18:453). (b) On a fresh overlay first write the two files of 18:427-436, `update-grub`, then the same.
- *Predictions:* (a) the kernel stops and waits for ever. (b) it restarts after 10 s and starts the older kernel. `uname -r` shows it, and `grub-editenv list` is empty afterwards.
- *Decides:* (a) if the server starts anyway, the dracut line drops to "rec". (b) Q14.
- *Time:* a 15 minutes, b 30.

**A3. No boot image at all (P3).** `mv` the newest image out of `/boot`, `update-grub`, reboot (18:454). *Prediction:* it starts, because the drivers for virtio disks and ext4 are in the kernel (18:419). *Decides:* whether an unfinished kernel is harmless on KVM. 10 minutes, 26.04.

**A4. Two mistakes in `/etc/fstab` (P2)**
- *Damage:* a root file system that stays read-only: no updates, no logs, no config change.
- *Machine:* `r-std-1`; the first part also on `n-std-1`.
- *Steps:* (a) the swap line glued to the root line (04:211). (b) the swap file is missing (04:213).
- *Predictions:* (a) `findmnt -no OPTIONS /` begins with `ro`, and no unit failed. (b) SSH works, `is-system-running` says `degraded`.
- *Decides:* whether the final check needs the line "root file system is writable" (04:613). 25 minutes.

**A5. The sysctl file after a real boot (P2)**
- *Damage:* settings that the report calls active are not.
- *Machine:* `r-std-1` with 1024 MB and ufw on; short run on `n-std-1`.
- *Steps:* the file of 06:11-17, the two lines with `*` (06:380-384), the modprobe line for the connection table (06:119-123), and *no* modules file. Reboot. Read `/proc/sys/net/ipv4/tcp_congestion_control`, `sysctl -n net.mptcp.enabled kernel.panic`, `nf_conntrack_max` and `nf_conntrack_buckets`, `/proc/sys/net/ipv{4,6}/conf/<interface>/accept_redirects`. Log in over SSH, because `ssh.socket` with MPTCP off was never booted (24:749). Then on 26.04 the copy in the boot image: `update-initramfs -u -k all`, delete the file, reboot, read `net.mptcp.enabled`; `update-initramfs -u -k all`, reboot, read again (06:165).
- *Predictions:* `bbr`, 0, 10, 65536 and 8192, 0 and 0, SSH works. After deleting the file still 0, after the rebuild 1. Without the modprobe line about 7,600 entries (06:787).
- *Decides:* R12, R13, F14, and whether "undo" needs the rebuild step. 45 minutes.

**A6. A kernel crash (P2).** `r-std-1`: with `kernel.panic = 10`, then with 0, run `echo 1 > /proc/sys/kernel/sysrq; echo c > /proc/sysrq-trigger` (06:788). *Predictions:* with 10 the server is back after 10 s plus the boot time, with 0 it stays dead. *Decides:* R13. 15 minutes.

**A7. A reboot while apt works (P2)**
- *Damage:* a reboot that silently does not happen (26.04), or a cut-off dpkg that stops all later updates (24.04).
- *Steps:* start `apt-get install -y --reinstall linux-modules-$(uname -r) linux-image-$(uname -r)`. While dpkg runs, in a second session `systemctl reboot; echo $?` (20:1229), then the delayed form of 15:556. On 24.04 afterwards `ls /var/lib/dpkg/updates`, `dpkg --audit`, then start `apt-daily-upgrade.service` with topic 3's repair file (03:144-148).
- *Predictions:* 26.04 refuses with exit 1, and the delayed form fails with one line in the journal only. 24.04 restarts in the middle, and the repair file heals it.
- *Decides:* R18, and the rule "wait for apt before every reboot". 20 minutes, both releases.

**A8. The reboot after 30 days of uptime, in short form (P3).** 18:674, with 10 and 5 minutes. *Prediction:* refused once while apt runs, then it works. *Decides:* Q14. 15 minutes, 26.04.

### 3.5 Package B: rollback, SSH, services

**B1. The rollback timer as root on a booted machine (P1)**
- *Damage:* the safety net does not open. Topic 20 tested it with user-level managers only (20:1221-1223).
- *Steps* (20:320, pattern 20:236-257): undo script that only writes the mark file, 120 s. After arming: `date -s '-1 hour'`, `systemctl daemon-reload` twice. Then a second round that is cancelled. Then the same with `--on-calendar=@<epoch>` for comparison.
- *Predictions:* with `--on-boot=` it fires once, 120 to 122 s after arming. Cancelling gives exit 0 and no mark file. With `--on-calendar=` it comes an hour late after the clock was set back.
- *Decides:* R6. 20 minutes, both releases.

**B2. sshd changes that go wrong (P1)**
- *Damage:* lockout.
- *Steps*, each with the rollback armed: (a) `AllowUsers` with a wrong name, which `sshd -t` accepts (22:523). (b) A second port: firewall first, both ports, test, take 22 away, reboot; then the same again with a rollback that is allowed to fire (01:893, 22:553, 23:601). (c) A busy port: `systemd-run --unit=blocker python3 -m http.server 2222`, then `Port 2222` next to 22, `systemctl daemon-reload`, `systemctl restart ssh.socket` (20:1206). (d) The undo command while sshd sleeps: `systemctl stop ssh.service`, then `mkdir -p /run/sshd; sshd -t && systemctl try-reload-or-restart ssh` (20:66, 01:79).
- *Predictions:* (a) new logins fail, and work again after the rollback. (b) works, also after the reboot. (c) **all** ports close, 22 too, until the rollback. (d) exit 0, and the next login works.
- *Decides:* R6, and the check whether the new port is free before every port change. 40 minutes, both releases.

**B3. The firewall without the SSH rule (P1).** `ufw --force enable` with only 443 allowed, rollback `ufw disable` in 120 s (02:845, 22:550). *Predictions:* the open session lives, new logins time out, after the rollback they work. Then `ENABLED=no` and the mark file is there. *Decides:* R6, and how the tool words "it fired". 15 minutes, both releases.

**B4. cloud-init off early, then a new instance ID, on 26.04 (P1)**
- *Damage:* the whole hardening undone at a later boot: root unlocked, default user back.
- *Machine:* `r-std-0`, so that the first boot is done and the setup is not.
- *Steps* (05:219-239, 22:525-533): wait, `99-local.cfg`, marker file. Then admin user, `00-hardening.conf`, root locked, `ubuntu` removed. Reboot. Power off, new seed with another `instance-id`, another host name and a root password, boot. If time is left: the same with `99-local.cfg` alone (23:605).
- *Predictions:* `cloud-init status` says `disabled`, network and SSH come up, nothing changed. With `99-local.cfg` alone some settings come back.
- *Decides:* R4. 20 minutes (30 with the second part).

**B5. The emergency shell with a locked root (P2)**
- *Damage:* the report says the console is a way back on Ubuntu. So far `sulogin` was only started by hand (22:551, 23:602).
- *Steps:* `passwd -l root`. Write `systemd.unit=emergency.target` into a file in `/etc/default/grub.d/`, `update-grub`, reboot, use the console. In the shell: `mount -o remount,rw /`, delete the file, `update-grub`, reboot. Then the same with `rescue.target`.
- *Prediction:* Enter opens a root shell without a password, on both releases (01:12).
- *Decides:* Q3. 25 minutes.

**B6. Updates that were interrupted or that hang (P1)**
- *Damage:* updates stop for ever, and nothing says so.
- *Steps:* (a) Interrupted dpkg as in 03:116-131. Start `apt-daily-upgrade.service` without and with `10-repair.conf` (03:144-148). (b) Hung download: a source line that points to a port which accepts and never answers, time limit 60 s for the test, start `apt-daily.service` (18:373, 20:1230). (c) Hung installation: topic 20's second file (20:1089-1092) with 60 s; start `apt-daily-upgrade.service` and stop the Python process with `kill -STOP`.
- *Predictions:* (a) without: exit 0 and nothing installed; with: repaired and updated. (b) `Result=timeout`, no process left, the next run works. (c) without the last line the stopped process lives on and keeps the lock; with it everything is gone, and the next run repairs dpkg.
- *Decides:* whether three small files are enough to call the updates "self-healing". 45 minutes, both releases.

**B7. Remote commands that the tool depends on (P2).** On 26.04: `printf x | sudo install -m 0600 /dev/stdin /root/t` twice (15:902, expected: the second one fails). A long job with `RemainAfterExit=yes`, for success, failure and timeout (15:577-595, 15:624). End the local `ssh` during a long command, then `timeout 3 ssh … sudo sleep 60`, and look at what still runs on the server. *Decides:* the wording for long steps in topic 15. 20 minutes.

**B8. First contact (P3).** The askpass recipe of 14:461-505 with a root password on both releases. A host key brought by user data (14:435). A connection that freezes during the login, for example with `set_link` in the QEMU monitor (14:776, 17:773): expected 45 s, exit 255. 25 minutes.

**B9. Timers with a date, and a file that must not outlive a reboot (P3).** Topic 3's end-of-support timer with a date in five minutes (03:485). The `r!` line of 20:302-309 with a reboot. 15 minutes.

**B10. Back to a plain `ssh.service` on Ubuntu (P3).** 01:277-284, with the rollback armed, then a reboot and an `openssh-server` upgrade. 15 minutes.

### 3.6 Package C: firewall, checks, network

**C1. Which check sees every broken firewall, and which repair works? (P1)**
- *Damage:* a check that says "fine" while the server is open, or a repair that locks the owner out.
- *Machine:* `n-std-1` in full, `r-std-1` for the states marked with a star. Console ready, rollback armed before each repair.
- *Steps:* the healthy state first. Then one state at a time, and after each one topic 2's script (02:251-266), topic 9's lines (09:293-297), `ufw status`, and a connection from outside to 22 and to a closed port: switched off, policy changed, chain emptied, one port too many, `limit` instead of `allow`, `nft flush ruleset`*, rolled back, IPv6 rules missing, failed start (02:249), `iptables -P INPUT ACCEPT; iptables -F`* (09:360), a foreign rule in front of ufw's own* (09:361). Repairs from the state after `iptables -F`*: `ufw reload`; `ufw disable` and `ufw --force enable`; `/usr/lib/ufw/ufw-init flush-all && ufw --force enable`; a reboot.
- *Predictions:* topic 9's lines change in every state. Topic 2's script says `OK` after `iptables -F` (known, 09:602) and probably also with the foreign rule. The first two repairs close port 22, the last two heal. After `nft flush ruleset` a plain `ufw reload` heals.
- *Decides:* R7. 60 minutes.

**C2. A firewall file that cannot be loaded, at boot (P1)**
- *Damage:* the server answers, but its updates and the VPN are dead, or it is open. The notes predict different things.
- *Steps:* add the line `-A ufw-before-input -m nosuchmatch -j ACCEPT` to `/etc/ufw/before.rules`, reboot (20:1228, 02:228). Look at `systemctl status ufw`, both rule sets, topic 9's lines, a connection from outside, `apt-get update`. Repair: delete the line, then the repair that won in C1.
- *Predictions:* topic 2: policy `DROP`, your two rules work, the server's own connections are dead (02:228). Topic 20: SSH works, the unit is `failed`, the rule set is not complete (20:1228).
- *Decides:* the rule "never edit `before.rules`" (F17). 25 minutes, both releases.

**C3. IPv6 between two machines (P2)**
- *Damage:* an open door that nobody tested. No firewall rule was ever tried over IPv6 (02:842, 22:549, 23:610).
- *Setup* (own knowledge, not tried, 30 minutes): machine R plays the router. Second network card on both, `-netdev socket,id=n1,listen=127.0.0.1:<port>` on R and `connect=127.0.0.1:<port>` on S. On R a systemd-networkd file with `Address=2001:db8:25::1/64`, `IPv6SendRA=yes`, a `[IPv6Prefix]` section with `Prefix=2001:db8:25::/64` and `RouterLifetimeSec=120` in `[IPv6SendRA]`. S takes its address from the router messages. If the setup fails, do only part (b) with QEMU's own `fec0::` network.
- *Steps:* (a) from R to S over IPv6: 22 and 443 answer, 8080 stays silent; topic 9's IPv6 lines are full (09:385). (b) `net.ipv6.conf.all.disable_ipv6 = 1` in a file, `sysctl --system`, reboot (07:753). (c) ufw on for ten minutes with the short router lifetime: is the default route still there (07:759)? (d) If time is left: a forged redirect message (06:418), and `PerSourceNetBlockSize 32:64` (02:844).
- *Predictions:* (a) as listed. (b) IPv6 is gone at once and *back* after the reboot. (c) the route stays.
- *Decides:* the IPv6 half of R7, and topic 7's advice never to switch IPv6 off with this sysctl. 75 minutes with the setup.

**C4. A copy of the server gets another network card (P2).** Start a copy of `r-std-1` and `n-std-1` (marker file in place) with `-device virtio-net-pci,netdev=n0,mac=52:54:00:aa:bb:cc` (05:282). *Prediction:* no network, only the console. Then without the marker file: network works. *Decides:* the sentence "never clone, run the setup again". 15 minutes.

**C5. The two extra rules (P2).** `ufw reject out 25/tcp` and the temporary table against IP options (02:809-813). Check both after `ufw reload` and after a reboot (02:824). *Predictions:* both survive the reload. After the reboot only the ufw rule is there. `timeout 5 bash -c '</dev/tcp/192.0.2.1/25'` fails at once. 10 minutes, 26.04.

**C6. fail2ban, in case it is offered (P3).** Installed with `--no-install-recommends` and without `nftables`: does a ban do anything (S2)? With `nftables` and topic 2's `ct state new` line: does an open session survive (02:843)? Does the filter of 1.1.0 see the lines of OpenSSH 10.2 (21:269)? 25 minutes.

**C7. Small ones (P3).** The vsock listener on 26.04 (21:293). `sudo` on 24.04 without a name server, with and without the `127.0.1.1` line (04:323). `PerSourceMaxStartups 5` with the real service (02:563-570). 20 minutes.

### 3.7 Package D: the whole setup on minimal images

**D1. The preflight on an untouched minimal image (P1).** The script of 16:739-758 as the default user with `sudo -n`. *Prediction:* it ends with `preflight=done` and says "missing", not "error", for `ufw`, `iptables`, `needrestart`. *Decides:* whether one script fits all images. 10 minutes, both releases.

**D2. The revised order, once from start to end (P1)**
- *Damage:* the order in the report has never been run as a whole, and never on a minimal image or with 1 GB.
- *Machine:* both minimal images side by side, 1 processor, 1024 MB, untouched. Write down the time of each step.
- *Steps:* the 14 steps of R8. Before step 9 power off once and keep a copy of both disks for D5. Access part: topic 1's table (01:880-896), without the crypto file and with `LoginGraceTime` as shipped. cloud-init: 05:219-239. Small apt run: `apt` itself first (03:79), then `ufw`, `unzip`, `needrestart`. Files before the upgrade: swap (04:121-133), dracut line on 26.04 with `mkdir -p /etc/dracut.conf.d` (18:227-230), topic 3's update file with `"always"` and without the three reboot lines (03:166-184, 03:196), repair file (03:144-148), time limits (20:1085-1092), sysctl file (06:11-17). Xray as in E1. At the end the reboot lines, a reboot, then the status check of topic 9 (09:253-329).
- *Predictions:* no step fails, no failed unit, every line of the status check is as intended.
- *Decides:* R8, and the time that the report promises. About 130 minutes for both.

**D3. What the first kernel update does to a minimal image (P1)**
- *Damage:* topic 4 says that a minimal image has no boot image (04:203). The new answer comes from sources only (R16, S1, S6).
- *Steps,* inside D2: before the upgrade `ls /boot`, `cat /proc/cmdline`, `cat /proc/sys/kernel/panic`. After it `dpkg -l | grep -E 'dracut|initramfs|zstd'`, `ls -l /boot`. After the reboot `cat /proc/cmdline` and `systemd-analyze` (it prints an `(initrd)` part only when a boot image was used). Then on a copy of the 26.04 disk `truncate -s 500k` on the newest image and reboot.
- *Predictions:* before: no boot image, `panic` is -1. After: a boot image exists, the server still starts without it (`root=PARTUUID=… panic=-1`), and the copy with the cut-off image starts normally.
- *Decides:* R16: "rec" or "must" for the dracut line on minimal images. 15 minutes more.

**D4. An edited packaged file during the upgrade (P2).** Inside D2: before the upgrade add a comment line to a config file of a package that is about to be upgraded (04:561). *Prediction:* no question, your line stays, a file `*.dpkg-dist` appears. 5 minutes.

**D5. One night without anybody (P1)**
- *Damage:* this is the promise of the tool: it updates itself and restarts itself. Nobody has seen it as a whole (22:552, 23:599).
- *Machine:* a copy of the D2 disk of 26.04 from *before* the full upgrade, with all files in place and the reboot lines on.
- *Steps:* start `apt-daily.service`, then `apt-daily-upgrade.service`, and touch nothing. Look at the server ten minutes after it is back.
- *Predictions:* it installs everything, restarts by itself, comes back with the new kernel, the status check is fine. *Failure looks like:* no restart, a cut-off image, a kept-back package.
- *Decides:* 2.7 and the last screen of the tool. 35 minutes. 24.04 if time is left.

**D6. The second run (P2).** Run all checks of D2 again, and the leftover check of 17:625-656. *Prediction:* nothing to change, nothing left over. 15 minutes.

**D7. The status check under load (P2).** Topic 9's script three times on 1 GB: idle, right after the reboot, and during a large download through the proxy (09:385-386). *Predictions:* 1 to 2 s of processor time on real hardware, a few times more here; no wrong "bad" line. 15 minutes.

**D8. Audit tools (P3).** Lynis and ssh-audit before and after D2. *Prediction:* ssh-audit shows the same 6 `[fail]` lines before and after, because the crypto file is left out (R1). 20 minutes.

**D9. A reboot while apt works, without polkitd (P3).** As A7 on the minimal 26.04, which has no `polkitd` (S4). Is it still refused? 5 minutes.

**D10. The word from the console (P3).** The proof of 17:529 with a console password, if Q3 keeps one. 5 minutes.

### 3.8 Package E: Xray as a service

**E1. Install Xray by own steps (P1)**
- *Damage:* the recommended way has never been run (08:554, 24:761).
- *Machine:* `r-std-1` and `n-std-1`.
- *Steps:* the commands of 08:486-502 with the hash `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` (zip of v26.11.9), the unit of 08:153-177, restart file (20:476-487), sandbox (08:319-365), config from `/home/user/lab/08/stage/`. `xray run -test` as the user `xray`, start, `t-smoke.sh`. Compare owners and modes with 08:130-145. Reboot, also on 26.04, where it was never done (08:547). Then change one byte of the zip and run the hash step again.
- *Predictions:* same files as with the script, `systemd-analyze security xray` 1.4, everything works after the reboot, the changed zip is refused.
- *Decides:* R9. 45 minutes.

**E2. Restart when port 443 is busy, and after kills (P1).** Another program holds port 443 for five minutes (20:530). Then `kill -9`, `kill -TERM`, and a config with an error. *Predictions:* tries after about 2, 4, 8, 15 and 30 s, then every 60 s; back within a minute after the port is free. Both kills: back. The broken config: stays `failed` with exit 23. *Decides:* F21. 25 minutes, 26.04; the kills also on 24.04.

**E3. The longer address list, and the bind rules (P2)**
- *Damage:* a list that breaks every client, or one that protects less than the text says.
- *Steps:* the lines of 20:593-598 in place of topic 8's. An Xray rule that allows private addresses, so that only the unit protects. Ask through the tunnel for `127.0.0.1:22`, `[::1]:22`, `169.254.169.254`, `10.0.2.2` (20:641), then for a site by name (`fakedns.py`, `decoy.py` in the stage folder). Then a second inbound on TCP 8443.
- *Predictions:* all four fail, the site by name works. 8443 opens on 24.04 and is refused on 26.04 (20:90).
- *Decides:* F25, F26. 30 minutes, both releases.

**E4. Does the health check tell the truth? (P1).** Topic 9's TLS line (09:290-291) with Xray healthy, stopped with `kill -STOP`, and with a dead decoy. *Predictions:* as in 09:363-364, while `is-active` says `active` in all three. *Decides:* the only check that sees a dead VPN. 15 minutes, both releases.

**E5. BBR and MPTCP on the running service (P2).** With the sandbox and without a modules file: `ss -ltni 'sport = :443'` shows `bbr` (06:786), `ss -M -H -l -n` prints nothing (09:312). *Decides:* R12. 5 minutes, inside E1.

**E6. A memory limit with swap (P2).** `MemoryMax=60M` for the test, many downloads at once, first without and then with `MemorySwapMax=0`, swap file on (04:610). *Predictions:* without the second line Xray grows into the swap and becomes slow. With it: killed, `Result=oom-kill`, back after the restart delay. *Decides:* F24. 20 minutes, 26.04, 1 GB.

**E7. Two faults on the day of the setup (P2).** (a) A broken config with a fresh install (08:549). (b) The target's name points to `192.0.2.1` (18:542). *Predictions:* (a) `run -test` stops it with exit 23 before anything starts. (b) no connection, nothing in the journal at level `warning`, but E4's check shows it. 15 minutes.

**E8. A full disk and a reboot (P2).** Fill `/` as root with `dd`, reboot, log in with the key, use the VPN, run `journalctl -b`, `systemctl --failed`, `apt-get update` (18:191). Then free the space and start the daily update. *Predictions:* SSH and Xray work, updates fail, afterwards they heal. *Decides:* whether disk alerts are really not needed (18:67). 20 minutes, 24.04.

**E9. A new server with the old keys (P3).** Copy `config.json` to a second fresh server and use the old link (09:581). Then new keys: the old link must fail. *Decides:* Q9. 25 minutes.

**E10. The server's own public address through the tunnel (P3).** A test listener on a closed port, asked for through the tunnel, with and without the own address in `IPAddressDeny=` (07:756). In the lab the own address is `10.0.2.15`. 10 minutes.

### 3.9 Where each request from the notes went

| Note, lines | Request | Here |
|---|---|---|
| 01:925-927 | plain `ssh.service`; host key by user data; Debian | B10, B8, not here |
| 02:841-847 | IPv6 and firewall; `ct state new`; IPv6 `/64`; rollback fires; frozen client; Debian | C3, C6, C3d, B3, B8, not here |
| 02:824 | temporary table on a booted server | C5 |
| 03:134, 03:687-694 | repair file under systemd; full run; reboot on real hardware | B6, D5, not here |
| 03:485 | end-of-support timer | B9 |
| 04:209-213, 04:599-606 | swap and boot image; glued line; missing swap file; TCP 4460; `sudo` without DNS; edited config file | A1, A4, A4, not here, C7, D4 |
| 04:610 | `MemorySwapMax=0` | E6 |
| 05:539-546 | marker early, 26.04; clone; providers | B4, C4, not here |
| 06:165, 06:786-792 | BBR; connection table; crash; copy in the boot image; redirects; real path; Debian | A5 and E5, A5, A6, A5, A5, not here, not here |
| 06:418 | forged IPv6 redirect | C3d |
| 07:753-763 | 1; 2; 3; 4; 5; 6; 7; 8, 9; 10; 11 | C3b; not here; E3 (IPv4 and `::1` only); E10; not here; not here; C3c (short); not here; not here; not here |
| 08:544-554 | reboot on 26.04; own steps; broken config; limits; IPv6 ranges; BitTorrent rule | E1, E1, E7, E6, E3, not here (topic 13 decides whether the rule is wanted) |
| 09:385-387, 09:581 | status check on real machines; under load; Debian; keep keys | D2 and D7, D7, not here, E9 |
| 14:435, 14:523, 14:776 | host key by user data; askpass; freeze | B8 |
| 15:624, 15:902, 15:910 | long jobs; `install /dev/stdin`; delayed reboot | B7, B7, A7 |
| 16:1377 | nothing to test | nowhere |
| 17:326, 17:625, 17:773, 17:963 | leftover check; pull the cable; two limits and `--collect` | D6, B8, dropped (R6) |
| 18:191, 18:286, 18:373, 18:452-454 | full disk; memory; hung download; boot images | E8, A1, B6, A1 to A3 |
| 18:542, 18:674 | dead target; 30-day reboot | E7, A8 |
| 19:978-1003 | all 26 points | not here |
| 20:320-322, 20:530, 20:641-642, 20:1227-1230 | tests 1 to 10 | B1; 2 dropped (20:313 calls it overkill); 3 and 4 not here; 5 = C2; 6 = A7; 7 = B6; 8 = E2; 9 = E3; 10 not here |
| 21:269, 21:293 | log tags for fail2ban; vsock listener | C6, C7 |
| 22:546-555 | IPv6; lockouts; emergency boot; daily run and reboot; rollback of a port change; 1 GB; Pro and Livepatch; real hardware | C3, B2 and B3, B5, D5, B2, A1 and D2, not here, not here |
| 23:599-612 | real upgrade; needrestart; port 22 away; ufw rollback; emergency shell; `99-local.cfg`; default user; IPv6; 1 GB | D2, D2, B2, B3, B5, B4, B4, C3, A1 and D2 |
| 24:756-766 | own steps; MPTCP on a booted server; update timer | E1, A5, dropped (R10) |

### 3.10 Tests that cannot run in this lab

| Test | Why not here | Where it could run |
|---|---|---|
| Everything on Debian 12 and 13: 19:978-1003, 20:322, 20:642, 20:1227, 06:792, 07:757, 09:387, 01:925, 02:841, 08:550 | the Debian mirrors and image servers cannot be reached | one hour on a rented Debian 13 server, in the order of 19:972 |
| New address after a change in the panel, NAT, metadata address, `/128` addresses, vendor data, password reset: 07:754, 07:758, 07:760-761, 05:139, 05:539-546, 22:547 | needs a real provider | a rented server, per provider |
| User-data at a provider: 05:69-70 | the same | the same |
| BBR against the default on a real path, MTU, outage per reboot, times on real hardware: 06:791, 07:765, 03:688, 22:555 | no real network, everything is emulated | any rented server |
| Boot with NVMe or other disks that need a boot image (18:419) | possible in QEMU, but the images would first need another setup; low value | a provider with NVMe disks |
| Time servers over TCP 4460, a clock that runs for a week: 04:262, 18:479, 18:488 | guests have no time servers | a rented 26.04 server |
| Windows, macOS, WSL, password managers: 14:956-958, 14:173, 14:610, 14:927 | no such machines | the author's own machines |
| VPN apps that carry their own SSH: 07:763 | no phones, no desktops | the author's own machines |
| A run of weeks: 18:287, 07:759 in full | time | the author's own server |
| Ubuntu Pro and Livepatch: 22:389, 22:552 | no token, and the notes advise against them (11:391) | not needed |
| arm64: 08:553 | no image, slower still | a rented arm64 server |
| Broken IPv6 with a site that has both: 07:762 | no outside IPv6 | a server with IPv6 |

**Dropped because of a ruling:** two limits in one timer and `--collect` (R6), `netplan try` (no step changes netplan), a rollback that survives a reboot (20:313), the update timer for Xray (R10), the rule in `before.rules` (F17, 11:409), `fq` at every boot (R12, 23:609), the installer without a network (08:548, R9), Xray's own DNS (08:545, if Q10 stays "none"). The exploit for CVE-2026-98432 itself is not to be tested.


## 4. Questions for the author

### 4.1 How to use this list

- Everything here has two or more defensible answers, or it is about taste, effort or the project itself. All other disagreements are ruled in section 1.
- Each question has a default. If nobody answers, the report can use the default as it is.
- Answer these six first, because they change what the tool writes or what the user sees: **Q3, Q9, Q10, Q11, Q7, Q1**.
- "Inference" marks my own weighing. The facts behind it stand in the cited lines.
- Topics 10, 12 and 13 are not included. They can add questions, above all about providers and about how long logs are kept.

### 4.2 The main questions

**Q1. May the server take all updates, or only security updates?** (2.4)
- *Options:* (a) security and `-updates`; (b) security only.
- *Evidence:* with (a) kernel fixes come 1 to 8 days earlier (03:63, 03:297), 5 to 6 days in the case of October 2026 (S8). The price: ordinary updates arrive on their first day (03:298). In November 2024 such an OpenSSH update refused connections on some servers with their own SSH port (18:704). On port 22 no such case is known (18:718).
- *Default:* **(a)**. On a server whose SSH port was changed: (b).

**Q2. When may the server restart by itself?** (2.7)
- *Options:* (a) `now`, directly after the daily update run between 06:00 and 07:00 server time (03:183, 03:196); (b) an hour that suits the users, with a random minute per server (03:85, 17:46); (c) one fixed time for all servers.
- *Evidence:* (c) is out: a group of servers that go away in the same minute can be recognised (17:46), so 17:712 is not a model. If (b), then after 07:00 server time. An earlier hour, such as the 02:00 to 05:00 of 24:56, delays every fix by almost a day (03:254).
- *Default:* **(a)**, with (b) as a setting.

**Q3. What is the way back when SSH no longer lets you in?** (3.7, 0.2)
- *Options:* (a) the tool makes a random password of 20 or more characters for the admin after the hardening, shows it once, and asks for one login on the provider's web console (24:51, 17:549, 17:529); (b) no password: the answer to a lockout is a new server (17:705, 16:101); (c) no console password, but root's password from the provider stays valid on the console (17:704).
- *Evidence:* nobody can test the console from outside (17:529). For a box without data (b) is "a fair answer, and it saves a secret" (17:705). On Ubuntu the emergency shell opens even when root is locked (01:12), on Debian it does not (01:88). With (c) a password stays valid that the provider chose and perhaps sent by mail (own knowledge).
- *Default (inference):* **(b)**, said in one clear sentence before the start: "If you lock yourself out, you order a new server." (a) as an option for people who want to keep the server. Test B5.

**Q7. Who downloads Xray?** (8.3)
- *Options:* (a) the laptop downloads, checks and uploads (16:89, 08:487); (b) the server downloads, the tool's hash is checked there (24:401).
- *Evidence:* with the hash in the tool's source both are equally safe (24:401). (a) works where the server cannot reach GitHub (16:89), and the server then needs only the distribution's mirror. (b) spares the upload of about 16 MB (08:123).
- *Default:* **(a)**. Test E1 covers both.

**Q9. Where are the secrets of Xray made, and does the laptop keep a copy?** (8.9, 10.2)
- *Options:* (a) made on the server, no copy (24:47); (b) as (a), plus the option "keep keys": one file, `config.json`, mode 0600, on the laptop (09:17, 09:83, 09:99); (c) made on the laptop, as in V1.
- *Evidence:* old links work again only with every old value and the same address (09:515, lab). With a new address every link changes anyway (09:45). A copy is one more place to lose the keys. After a suspected break-in the old keys must never be used again (09:99).
- *Default:* **(b)**, the option switched off. Test E9.

**Q10. Does the `dns` section with a NextDNS account stay in the server's config?** (V1 has it)
- *Options:* (a) no `dns` section, Xray uses the server's own resolver (07:60, 18:79); (b) keep it as an option that the user has to switch on.
- *Evidence:* lab: when the account ends, every connection dies and the server still looks healthy (18:79, 09:607). The account number on every server also ties all servers of one user together (18:538).
- *Default:* **(a)**. If (b): the status check needs one connection by name through the proxy.

**Q11. Which dates does the user get, and what happens on them?** (12.2)
- *Rebuild date:* six months (24:64, 18:782) or up to twelve (18:773). *Default:* **six months**, at the latest one month before the end of support.
- *The month in the name of the client link* (24:65). *Default:* **yes**. It is the only place where the user of a forgotten box still looks. Do not write the tool's name there.
- *Close the proxy by itself at the end of support* (03:90, 03:466, 09:125). *For:* the only warning that a VPN user cannot miss, and no forgotten box without updates. *Against:* the user loses the VPN without an explanation, perhaps at a bad moment. All three notes call it "nice". *Default (inference):* **an option, off**.

**Q12. How small may the server be?** (0.5)
- *Options:* (a) 26.04 from 1 GB on, 512 MB only with 24.04, always with swap (18:282); (b) 1 GB for everything; (c) no limit.
- *Evidence:* on 26.04 the step that builds the boot image can be killed for lack of memory, without any error, and the next restart fails (18:196).
- *Default:* **(a)**, checked before the first change. Test A1 can move the limit.

**Q13. How large is the core, and is there a second profile?**
- *Options:* (a) one profile of about 50 items; (b) two, "months" and "full" (17:662).
- *Evidence:* topic 17 counts 51 items (17:697), topic 24 counts 49 (24:571). They differ in 3.1, 3.17 and 3.18 (17:689 against 24:602, 24:616-617) and in BBR (17:692 against 06:73).
- *Default (inference):* **(a)**, with 3.1, 3.17, 3.18 and BBR inside: all four are one command or one line and need nobody later. A second profile doubles the tests.

**Q15. One restart during the setup, or two?** (11.1)
- *Options:* (a) two: after the first upgrade, and at the very end (24:287); (b) one at the end (18:762).
- *Evidence:* the first one proves that the new kernel and the boot image work before any secret is on the server. The last one is the only one with a witness (18:72).
- *Default:* **(a)**.

### 4.3 Smaller questions

| # | Question | Options and evidence | Default |
|---|---|---|---|
| Q4 | ufw, or one generated nftables file? (4.2) | Same protection (02:34, 02:112, lab). ufw is known to more people, but its status command proves nothing (R7). With nftables the tool owns the rules for ICMPv6 and DHCPv6 | ufw |
| Q5 | What may the sshd file change besides the locks? (3.9, 3.13) | Crypto file of topic 1: no attack is known that it stops, and it marks the server (R1). `PerSourceMaxStartups 5` with `PerSourceNetBlockSize 32:64`: measured gain (02:107). `MaxAuthTries`, `LoginGraceTime`: none (F38, F32) | the locks and the `PerSource` pair. Crypto file as an option, off |
| Q6 | Does the tool offer fail2ban at all? (4.14) | Default none on every release (02:88). One more program that reads text from strangers as root (R2) | not offered. One paragraph in the documentation |
| Q8 | Is there a command that upgrades Xray on a running server? (12.5) | None, build a new server (18:75). Or a command that a person starts (08:74: a short outage, permissions are reset). Or a timer, at least 7 days late (24:66). The checks on the server cannot see locked-out clients (18:578) | none. Never a timer |
| Q14 | Fallback to the older kernel, and a restart after 30 days? | Both "nice" and never tested on a booted machine (18:86-87, 18:441, 18:764) | off until tests A2b and A8 have passed |
| Q16 | Which releases? (0.5) | Nothing ran on Debian, 26 points are open (19:16). Debian 12 is in long-term support only | 26.04 and 24.04 now. Debian 13 after a test on a real server. No new server on Debian 12 |
| Q17 | Another SSH port? (3.16) | No protection, and a fixed one marks the server (11:385, 24:615). It adds a socket step on Ubuntu (20:67) and the case of 18:704 | not offered |
| Q18 | An own admin user, or the image's `ubuntu`? (3.3) | The image's user saves four steps, but some images have only root, the name is known to everybody, and cloud-init resets that account (17:703) | own user, the name is asked, with a neutral suggestion (17:548) |
| Q19 | Remove rsyslog, and how long do logs stay? (5.10, 5.11) | A second copy of everything for up to five weeks (20:1213). Lab: removing it is harmless (04:80, 18:65) | remove it on the Ubuntu standard images. The number of days: topic 13 |
| Q21 | When does the pin move to the next Xray? | v26.12.22 is from today and renames `finalRules` to `firewall` (24:750). Wait seven days (24:70). The hole in a library of v26.11.9 is not reached by this setup, read in the source only (24:332-333). Nobody knows whether v26.11.9 is a normal release (03:690) | stay on v26.11.9 for this lab round. Look at the releases page once by hand, then repeat tests E1 to E5 with the new version |
| Q22 | One user ID per person? | V1 writes one for everybody. With one per person a leaked link can be withdrawn alone (11:64, 24:691) | yes: ask for the number of people, the default is 1 |
| Q23 | Native Windows, or only WSL 2? | Native Windows has no shared connection (14:107), and nothing could be tested there (14:173) | WSL 2 first, native Windows after a test on a real machine |
| Q24 | Ask for a second, offline key? (0.4) | rec: 01:58, 14:52. Not needed when a lost laptop simply means a new server (17:687, 24:587) | ask once, "none" is a valid answer |

**Q20. The project itself** (no step on the server, all from topic 24, default yes for each):
- Drop the scheduled download of lists to running servers from the roadmap (24:68).
- Protect the project account: second factor with a passkey, rules for `main` and for tags, releases that cannot be changed later, no long-lived tokens (24:69). About one hour.
- Register the name on PyPI or write in the README that the tool is not there (24:71). The name was free today.
- Keep the list of dependencies empty (24:72).

### 4.4 Round 1's fourteen decisions (00:42-55), as they stand now

17:47 says that this list is incomplete for a tool. The new entries are in 4.2 and 4.3.

| Decision in round 1 | Now |
|---|---|
| Release (0.5) | Q16, Q12 |
| Sudo without a password, or with one (3.4) | settled: `NOPASSWD`. Must in 01:71, 21:163, 22:72, 23:70. The key equals root, so the key needs a passphrase (14:51) |
| Lock root's password (3.17) | settled: lock it, after a fresh login as the admin has worked (16:79). On Debian first the two files of 01:88 |
| SSH port (3.16) | Q17 |
| ufw or nftables (4.2) | Q4 |
| Tool against password guessing (4.14) | settled: none (R2). Offer it at all: Q6 |
| `ufw limit` (4.9) | settled: off (02:83, 17:560) |
| Update sources (2.4) | settled: with `-updates` (R11). Veto: Q1 |
| Automatic reboot or Livepatch (2.7, 2.11) | settled: reboot, must (F5). Livepatch came 20 days after the kernel (03:43). Time: Q2 |
| IPv6: keep, repair or switch off (6.8) | settled: keep, never switch off (F40) |
| `rp_filter` 2 or 1 (6.6) | settled: write nothing (R13) |
| `Restart=` of Xray (8.5) | settled: `Restart=always` with `StartLimitIntervalSec=0` (F21) |
| Channel for alerts (9.1) | settled: none (R19). The status command replaces it (09:64) |
| snapd, cloud-init (5.12, 5.13) | settled: leave snapd (04:70), switch cloud-init off after the first boot (R4) |
