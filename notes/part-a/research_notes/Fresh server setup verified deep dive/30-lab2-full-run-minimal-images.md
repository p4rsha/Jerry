# LAB 2, package D: the whole setup on untouched minimal images, and a night without anybody

**Status:** finished, 2026-12-23. Tests D1 to D7, D9 and D10 are done, D8 only for ssh-audit. The night ran on both releases.

## Summary for the report

- **The whole order works.** All 14 steps of ruling R8 ran once from start to end on untouched minimal images of 24.04 and 26.04 (1 processor, 1 GB). No failure, no hang, no question, no lockout. The complete command list stands at the end.
- **The promise of the tool holds.** On both releases a server with old packages installed everything by itself, restarted, and came back with the new kernel. Nobody logged in. The status check afterwards was good, except for one harmless unit that had hit its time limit on the slow host.
- **A cut-off boot image does not stop a minimal image**, in neither of GRUB's two starts. So the dracut line is "rec" there. On the standard images it stays a must (note 27).
- **New risk, met by accident on both releases:** when a disk answers later than 90 seconds, the server stops in emergency mode. No SSH, for ever, although nothing is broken. A file with two settings makes it restart itself after 15 minutes (tested on both releases). I would put it into the core.
- **The first look of note 16 gives false good answers on minimal images:** "0 foreign rules" instead of "tool missing". Corrected lines, tested, stand in D1.
- **An edited packaged file** raises no question. Your line stays, the new version lies next to it.
- **A second run changes nothing**, but the program needs two rules: never drop the restart lines, never make new keys when a config exists.
- **The status check was right in every run**, but took up to 99 s. Its time limit should be 120 s. A few lines need a rule.
- **A restart while apt works is refused**, for root too, also without `polkitd`. It is lost, not postponed: look at the exit code.
- **The console proof works.** The default stays "no password".

**What the author's two statements mean here**

- *The setup must not become a liability.* SSH and the firewall close before the long upgrade, and the secrets come after the first restart. This held on both releases: from outside only SSH with a key and the decoy answered. One thing the tool cannot promise: whoever has the hosting account can open a root shell on the console without a password, although root is locked. Say that in one sentence.
- *Fire once, forget about it.* The night proves the main point: updates and the restart need nobody. Two things can still end the VPN in silence: emergency mode (cure above), and Xray, which nobody updates. For the second the end date of the server stays the answer.

**Times:** 37 and 38 minutes, two thirds of it the full upgrade and two restarts. This is an emulated lab on an overloaded host. Do not quote the numbers as a promise.

## Corrections to round 1

Round 1: nothing new. The tests worked with the rulings of notes 25 and 26, I did not check the round-1 files line by line.

Round 2:

- Round 2 (16:753) said: `sudo -n iptables-save | grep -c …` and `sudo -n nft list ruleset | wc -l` find foreign firewall rules | Correct: on both minimal images neither tool exists, and the line prints `deny_rules=0 nft_lines=0`, a false "good". Ask `command -v` first and print `no-tool` | Source: lab-tested, test D1
- Round 2 (16:739-758) said: this script is the first look | Correct: it does not look for `ufw`, `needrestart` and `unzip`, which step 6 must install on minimal images | Source: lab-tested, test D1
- Round 2 (01:551) said: `pkill -KILL -u ubuntu ; userdel -r ubuntu` | Correct: it works, but leaves the failed unit `user@1000.service` until the next restart. `systemctl reset-failed user@1000.service` clears it (tested on 26.04). Ending the sessions with `loginctl terminate-user` was no cure: on the slow host the unit had already failed by itself | Source: lab-tested, test D2
- Round 2 (04:203) said: on a minimal image the question of the boot image does not exist | Correct: only until the first kernel update. That installs the tools and builds an image | Source: lab-tested, test D3
- Round 2 (25:166, 25:293) said: a cut-off boot image "should not stop" a minimal image, from source only | Correct: confirmed for both start choices of GRUB on 26.04 | Source: lab-tested, test D3
- Round 2 (25:276) said: the minimal images start with `panic=-1` | Correct for GRUB's first choice only. The second choice, with the boot image, has no `panic=-1` | Source: lab-tested, test D3
- Round 2 (18:402, 04:152) said: a missing disk ends in emergency mode, no SSH | Correct, and a disk that is only late (more than 90 s) does the same, with the unchanged `/etc/fstab` of the image. There is a cure: `RuntimeMaxSec=` and `FailureAction=reboot` for `emergency.service` | Source: lab-tested on both releases, extra test X2
- Round 2 (32:52) said: 24.04 did not stop in emergency mode on the same host | Correct: it can, for the same reason (late `/dev/disk/by-label/BOOT`) | Source: lab-tested, extra test X2
- Round 2 (09:214) said: cap the status check at 60 seconds | Correct: 120 seconds. With traffic on a slow processor it took 74 to 99 s | Source: lab-tested, tests D7 and D5
- Round 2 (09:236) said: UDP 68 is the only open UDP port | Correct: 24.04 also shows a random UDP port of `systemd-timesyn` shortly after a start | Source: lab-tested, test D7
- Round 2 (09:235) said: logins "only own fingerprints" | Correct, but the first check also lists the setup's own logins as the default user, whose key may be another one. Count from the end of the setup | Source: lab-tested, test D2
- Round 2 (09:348) said: harmless failed units are `fwupd-refresh.service` and `user@0.service` | Correct: also `snapd.seeded.service` after a slow start, and `user@1000.service` between step 5 and the first restart | Source: lab-tested, tests D2, D3, D5
- Round 2 (08:554, 24:761) said: the own steps for Xray were read in the script, but never run by hand | Correct: they have now run on both releases without a change | Source: lab-tested, test D2
- Round 2 (26:24) said: "Nobody has run the whole order in one go" | Correct: done, on both minimal images | Source: lab-tested, test D2

## Checklist rows

Evidence "lab both" = 24.04 and 26.04, minimal images, 1 GB.

1.4 | Read-only inventory | must | once | script | one read-only script, now with `missing=` and `no-tool` | lab: corrected lines on an untouched 26.04 and a finished 24.04 | Replace 16:753, see D1. A missing tool must never look like "0 found"
2.1 | Full upgrade | must | once | script | command (03:520-523) | lab both, real run | 26.04 was only simulated before. No question, SSH session survives
2.2 | Find out what is missing, one install | must | once | script | command | lab both | `ufw unzip needrestart`: 20 and 19 packages, 60 MB. needrestart brings Perl
2.3 | Automatic updates every day, both values `"always"` | must | once | built-in | file | lab both, one whole unattended run each | D5
2.5 | Own config files stay | must | once | built-in | lines | lab both, by hand and unattended | D4
2.7 | Automatic restart, last file, `now` | must | once | built-in | three lines | lab both, one whole unattended run each | D5. A second run must not drop the lines (new row below)
3.7b | Console password | opt | once | human | random password, random word | lab 26.04, serial console | D10. Default stays: none
3.18 | Remove the image's default user | rec | once | script | command | lab both | Leaves the failed unit `user@1000.service` until the next restart
3.15, 11.2 | ssh-audit, Lynis | leave out | | | | lab | D8: ssh-audit shows the same list before and after
4.13 | What listens? | must | ongoing | script | check | lab both | Accept `systemd-timesyn` with a random UDP port on 24.04
5.11 | `btmp` must not grow | must on 24.04 | once | built-in | file | lab 24.04 | The link is still there after two restarts
6.1, 6.2, N-060, 9.24a | BBR, packet size, MPTCP off, restart after a crash | rec | once | built-in | sysctl file | lab both, read back after real restarts | 
6.3 | Connection table on small servers | rec up to 1 GB | once | built-in | modprobe line | lab both, after real restarts | 65536 entries, 8192 buckets
8.3 | Xray by the tool's own steps | must | once | script | commands, unit | lab both | Was "verified". No installer script needed
9.9 | No failed units | rec | ongoing | script | check | lab both | Name the unit in the report. `snapd.seeded.service` alone is harmless
9.12 | Do updates really run? | must | ongoing | script | check | lab both | `unknown` is normal until the first daily run
11.1a, 11.1b | Two restarts with proof | must | once | script | commands | lab both, one run | 
N-038, N-042, 4.10, 5.10, N-050 | sulogin files, dpkg repair, ufw's log off, journal limits, LLMNR off | as before | once | built-in | files | lab both, on the finished servers, with a restart after it | Extra test X1
N-052 | dracut line on 26.04 | must, on minimal images rec | once | built-in | file | lab 26.04 | D3: a cut-off image does not stop a minimal image
N-068 | Is the boot image whole? | must | ongoing | script | check | lab both | Finds the cut-off file. Keep it for all images
N-069 | Wait for apt before every restart | must | ongoing | script | command | lab 26.04, also without `polkitd` | Look for a line that ends in `block`. Test the exit code: a refused restart is lost
N-086 | Leftover check | must | ongoing | script | check | lab both, as one script | `/tmp` and `/var/tmp` hold folders of systemd, snapd and cloud-init: compare names, do not ask for "empty"
N-092 | One read-only status command | must | ongoing | script | check | lab both: idle, after a restart, under load | D7
N-093 | Limits for the server's answer | must | ongoing | script | rule | lab both | Time limit 120 s instead of 60 s
N-111 | Order of the steps | must | ongoing | script | order | lab both, in one run | D2
N-124 | A second run changes nothing | must | ongoing | script | rule | lab 26.04 | D6, with the two rules below
NEW | A server in emergency mode restarts itself after 15 minutes | rec, core | once | built-in | file `/etc/systemd/system/emergency.service.d/95-restart.conf` | lab both | `FailureAction=reboot` and `RuntimeMaxSec=15min`. Without it a late disk means a dead server
NEW | Wait ten minutes for disks instead of 90 seconds | opt | once | built-in | file `/etc/systemd/system.conf.d/90-<tool>.conf` | lab 26.04 (accepted, not needed in the test) | `DefaultDeviceTimeoutSec=10min`. The row above covers the same case
NEW | A second run keeps the three restart lines when they are there | must | ongoing | script | rule for step 8 | inference from D6 | Otherwise a run that breaks off leaves a server without automatic restarts
NEW | A second run makes no new Xray keys when a config is there | must | ongoing | script | rule for step 12 | inference from D6 | Otherwise all links are dead

## Test machines

- QEMU 8.2.2 without KVM, `-smp 1`, 1024 MB, one overlay per machine on the untouched minimal images (Ubuntu 24.04 with kernel 6.8.0-155, 26.04 with 7.0.0-48). Up to ten machines of all testers shared four processors. **All times are emulated and far too long.** They only show proportions.
- First boot until cloud-init had finished: 338 s (24.04), 446 s (26.04).
- Missing on both images: `ufw iptables ip6tables nft needrestart unzip zstd jq logrotate cron rsyslogd update-initramfs dracut pkcheck fwupdmgr nano vim less file lsof`. 24.04 also lacks `chronyc nc`.
- Present on both: `curl wget openssl python3 pkill ss lslocks findmnt mkswap visudo useradd userdel systemd-sysusers systemd-run runuser update-ca-certificates linux-version sha256sum mktemp base64 snap`.
- 284 and 311 packages. The package lists are empty: nothing can be installed before `apt-get update`. No swap, no failed unit. Listeners: 22, the local resolver, the DHCP client, on 26.04 also chrony on 127.0.0.1:323.

## D1. Does the first look of note 16 work on a minimal image?

### Takeaway
It runs to the end, but two of its answers are wrong there. Prediction ("prints `missing` for the firewall tools and ends cleanly") half right. The corrected lines below give the right answer.

### Cited Findings
- `preflight.sh` (16:739-758) unchanged, as the default user: exit 0, last line `preflight=done`, 49 s and 29 s. **lab-tested**
- It prints `deny_rules=0 nft_lines=0`. That reads as "no foreign firewall rules". In fact `iptables-save` and `nft` do not exist, and the only trace is on stderr (`sudo: iptables-save: command not found`). **lab-tested, both**
- It does not look for `ufw`, `needrestart` or `unzip` at all. **lab-tested**
- **Corrected lines**, run on an untouched 26.04 image. **lab-tested**
  ```sh
  LC_ALL=C; PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin; export LC_ALL PATH
  have() { command -v "$1" >/dev/null 2>&1; }
  m=; for t in ufw iptables-save nft needrestart unzip; do have "$t" || m="$m $t"; done; echo "missing=${m# }"
  if have iptables-save; then r=$(sudo -n iptables-save) && echo "deny_rules=$(printf '%s\n' "$r" | grep -cE -- '-j (REJECT|DROP)')" || echo deny_rules=error; else echo deny_rules=no-tool; fi
  if have nft; then r=$(sudo -n nft list ruleset) && echo "nft_lines=$(printf '%s' "$r" | grep -c .)" || echo nft_lines=error; else echo nft_lines=no-tool; fi
  echo "firewall_modules=$(grep -oE '^(nf_tables|ip_tables|ip6_tables|iptable_filter|ip6table_filter) ' /proc/modules | sort | tr -d '\n')"
  ```
  Output: `missing=ufw iptables-save nft needrestart unzip`, `deny_rules=no-tool`, `nft_lines=no-tool`, `firewall_modules=` (empty). No firewall module loaded and no tool: there can hardly be rules (inference).

### Inferences
- The rule of row 1.4 ("three answers per check: good, bad, could not find out") is not met by the script of note 16. Every pipe that ends in `wc -l` or `grep -c` turns "tool missing" into `0`.

### Gaps
- Not tested on an image that brings foreign rules (Oracle, Vultr).

## D2. Does the whole order of ruling R8 work from start to end?

### Takeaway
Yes, on both releases, at the first try. No step failed, hung or asked a question, and there was no lockout. Prediction right.

### Cited Findings

All **lab-tested** on both releases. The exact commands stand in the two blocks at the end.

Defaults used for the open questions: Q1 `-updates` on, Q2 restart `now`, Q3 no console password, Q4 ufw, Q5 the `PerSource` pair, Q6 no fail2ban, Q7 upload from the laptop, Q9 keys made on the server, Q10 no `dns` section, Q15 two restarts, Q18 own admin user.

| Step | What | 24.04 | 26.04 |
|---|---|---|---|
| 1, 2 | first look (after key check and first login) | 49 s | 29 s |
| 3 | cloud-init: wait, own settings, off | 19 s | 11 s |
| 4 | admin user, sudo rule, two keys | 4 s | 4 s |
| 5 | rollback, sshd file, cancel, root locked, default user gone | 19 s | 14 s |
| 6 | package lists and apt itself | 164 s | 237 s |
| 6 | `ufw unzip needrestart` (20 and 19 packages, 12 MB to load, 60 MB on disk) | 193 s | 164 s |
| 7 | rollback, firewall, kernel check, cancel | 58 s | 57 s |
| 8 | swap file and all other files | 129 s | 167 s |
| 9 | full upgrade | 778 s | 921 s |
| 10, 11 | boot image check, first restart until settled | 226 s | 328 s |
| 12 | Xray: upload and install | 48 s | 101 s |
| 13 | clean-up, restart lines, leftover check | 15 s | 7 s |
| 14 | last restart until settled | 473 s | 219 s |
| 14 | status check | 24 s | 28 s |
| | **Sum** | **37 min** | **38 min** |

- Two thirds of the time are the full upgrade and the two restarts. SSH is closed after one to two minutes, the firewall is on after eight to nine minutes (emulated).
- **Gates:** after every change to sshd, the user or the firewall a new login with `ControlPath=none`. All returned 0. Refused, each with exit 255 and `Permission denied (publickey).`: root with the key that had worked before, the default user, a password login.
- **The rollback was armed twice, never fired, and was cancelled twice.** No mark file, no unit left.
- **Packages:** `apt` was already the newest. No new listener after the small package run. `needrestart` brings all of Perl (ten packages), ufw brings `iptables`. `needrestart` restarted `ssh.service` during the full upgrade, and the SSH session of the tool survived.
- **One failed unit after step 5:** `user@1000.service`, on both. Cause: `pkill -KILL -u ubuntu` (01:551) also kills the user's systemd manager. It is gone after the next restart. A check for failed units between step 5 and step 11 must ignore it.
- **After the first restart, read from the kernel:** new boot ID, newest kernel, `running`, no failed unit, `/` is `rw`, swap on, `bbr` without a modules file, `net.mptcp.enabled` 0, `kernel.panic` 10, `nf_conntrack_max` 65536 with 8192 buckets, cloud-init `disabled`, policy `DROP` with the jump to ufw for IPv4 and IPv6. 24.04: the `btmp` link is still there.
- **Xray by own steps** (no installer script): hash OK, `verify` 0, `run -test` as user `xray` 0, `active (running)`, listener `*:443` with `bbr`, exposure `1.4 OK`, only the right to bind low ports, 33 to 40 MB of memory. Three requests through the tunnel returned 200, `127.0.0.1` and a private address were refused, a stranger got the decoy with a valid certificate. The same again after the last restart.
- **Status check at the end:** every line as intended. Three lines need a rule for the program that judges them: see D7.

### Inferences
- The order of R8 holds. Both doors are closed long before the full upgrade starts.
- The first package run cannot come earlier: a minimal image has no package lists and no firewall program.

### Gaps
- No real hardware, no provider, no Debian. IPv6 only as rules, not with traffic.
- A closed port cannot be tested from outside here, because QEMU's port forward always accepts the connection. The rules were read from the kernel instead.

## D3. What does the first kernel update do to a minimal image, and is the dracut line a must there?

### Takeaway
The first kernel update installs the boot image tools and builds a boot image. The server still starts without it, and it also starts when that image is cut off. So the dracut line is "rec" on a minimal image, not "must". Prediction right.

### Cited Findings

| | 24.04 | 26.04 |
|---|---|---|
| Before | no boot image in `/boot`, only `microcode.cpio`; command line `root=PARTUUID=… panic=-1` | the same |
| New with the kernel | `initramfs-tools`, `busybox-initramfs`, `zstd` | `dracut`, `dracut-core`, `zstd`, `binutils` |
| New boot image | 36.7 MB | 28.2 MB with the dracut line |
| Lowest `MemAvailable`, highest swap during the upgrade | 558 MB, 0 | 503 MB, 96 MB |
| Killed for lack of memory | nothing | nothing |
| Next start | without the image (`panic=-1`, no `(initrd)` part in `systemd-analyze`) | the same |

- GRUB has two starts for the new kernel. First choice: only `microcode.cpio`, `panic=-1`. Second choice, used when the first one failed: with `initrd.img-…`, without `panic=-1`. The old kernel's entry still has no boot image. **lab-tested, read in `grub.cfg`**
- **Cut-off image, 26.04** (`truncate -s 512000`): `find /boot -name 'initrd.img-*' -size -10M` prints its name. Restart anyway: back after 239 s through the first choice. **lab-tested**
- **The same image through the second choice** (`grub-editenv /boot/grub/grubenv set initrdfail=1`): the kernel prints `Initramfs unpacking failed: ZSTD-compressed data is truncated`, then `VFS: Mounted root (ext4 filesystem) readonly on device 253:1`, and the server starts. **lab-tested**
- `apt-get install --reinstall linux-image-$(uname -r)` builds the image again (28.2 MB; 17 minutes here). **lab-tested**

### Inferences
- This holds for disks that the kernel knows by itself (here virtio) and `root=PARTUUID=…`. The standard images use `root=LABEL=…` and need the boot image. Note 27 shows that a cut-off image stops them for good.
- The check of step 10 stays right for all images: it costs nothing, and the tool cannot be sure which kind of image it has.

### Gaps
- Not tested: a minimal image on a disk that needs a driver from the boot image.

## D5. Does the server update and restart itself with nobody watching?

### Takeaway
Yes, on both releases. The server installed every update, restarted by itself, came back with the new kernel, and Xray worked. Prediction right.

### Cited Findings (26.04)
- Machine: a copy of the 26.04 disk from before step 9 (kernel 7.0.0-48), with all files, Xray and the three restart lines. `apt-daily.service` and `apt-daily-upgrade.service` started once, connection closed, nobody logged in until the server was back. All **lab-tested**.
- `apt-daily.service`: 9 min 27 s. `apt-daily-upgrade.service`: 50 min 21 s, 38 min of it processor time. The same upgrade by hand took 15 min: the daily run installs in small steps, eight here, and apt's hooks run after each.
- Log: `All upgrades installed`, then `Found /var/run/reboot-required, rebooting`. The console showed the restart one hour after the start and the login prompt 5 minutes later.
- Ten minutes after that: kernel 7.0.0-56, started without the boot image, `kept-back` empty, `dpkg --audit` empty, `0 upgraded, 0 newly installed`, boot image whole (28.2 MB), old kernel still installed. The edited `/etc/wgetrc` kept its line, no question.
- Lowest `MemAvailable` 492 MB, swap at most 80 MB, nothing killed.
- Status check: the same good lines as after the upgrade by hand, `upgrade_run_age_days=0`, Xray `active`, `NRestarts=0`. Three requests through the tunnel 200. Only `failed_units=snapd.seeded.service` was not clean (start limit of 90 s, overloaded host).
- `apt-daily-upgrade.service` ends in the journal with `code=killed, status=15/TERM` and `Failed with result 'signal'`: its own restart stops it. After the restart it is not on the list of failed units.
- **An overdue timer does not start at once.** The clock was set almost 20 hours ahead. systemd then planned the upgrade for 57 minutes and the package lists for 115 minutes after the start of the server (random delay up to 60 minutes and up to 12 hours, as 20:392 says). So after a downtime the upgrade can run before the lists are new.

### Cited Findings (24.04)
- The same test with a copy of the 24.04 disk from before step 9 (kernel 6.8.0-155), clock set to 24 December 18:01. All **lab-tested**.
- `apt-daily.service` about 14 min, `apt-daily-upgrade.service` about 47 min (38 min processor time), in 12 small steps. `All upgrades installed`, `Found /var/run/reboot-required, rebooting`. The console showed the restart 62 minutes after the start and the login prompt 4 minutes later.
- Ten minutes later: kernel 6.8.0-163, started without the boot image, boot image whole (36.7 MB), `kept-back` and `dpkg --audit` empty, nothing left to upgrade, `/etc/wgetrc` kept with `/etc/wgetrc.dpkg-dist` beside it. Lowest `MemAvailable` 531 MB, no swap used, nothing killed.
- Status check good, tunnel 200 three times. One line was not clean: `failed_units=snapd.service`.

### Inferences
- The time limit of 6 hours for the upgrade (N-058) is far away, even with this slow processor. The limit of 1 hour for the lists too (9 min 27 s).
- Old lists after a downtime do no harm: the next night comes with new lists. The server is one day later, not more.

### Gaps
- The timers did not start the services in this test, I did (as planned). The timers themselves were `active` with a next date.
- Only one night per release. A night with a dead mirror or a full disk is package B's and E's subject.

## D4. What happens to an edited packaged file?

### Takeaway
No question, your line stays, the new version lies next to it. Prediction right on both releases, by hand and in the unattended night.

### Cited Findings
- `/etc/login.defs`: a comment line added, the maintainer did not change the file: nothing happens, no message. **lab-tested**
- `/etc/wgetrc`: a comment line added, and the checksum in dpkg's record changed, so that dpkg sees "changed by you and by the maintainer" (lab trick): `Configuration file '/etc/wgetrc'` … `==> Keeping old config file as default.` No question, the own line stays, `/etc/wgetrc.dpkg-dist` appears. **lab-tested**, `apt-get full-upgrade` and `unattended-upgrade`, both releases

### Inferences
- `confdef` and `confold` do their work. The price: the server never gets the maintainer's new version of an edited file. So change packaged files only through drop-ins (row 2.5).

### Gaps
- No package changed a config file for real in this week's updates, so the second case was made by hand.

## D6. Does a second run change anything, and is something left over?

### Takeaway
Nothing changes except one backup file, and nothing is left over. Prediction right. Two steps need care in the program: step 8 and step 12.

### Cited Findings
- 26.04, steps 3, 4, 5, 7, 8 and 13 run again on the finished server. Checksums and modes of `/etc`, `/usr/local`, `/home`, `/root`, the firewall rules and the state of all units, before and after: only `/etc/shadow-` differs (backup file of the password tools). Login after steps 5 and 7: 0. **lab-tested**
- Exit codes that mean "already done": `useradd` 9, `userdel` 6, `pkill` 2. ufw prints `Skipping adding existing rule`. `cloud-init status --wait` returns at once with `status: disabled`, exit 0. **lab-tested**
- Leftover check (17:625-656) on both releases: no timer, no unit, no rollback script, no upload folder, only SSH and 443 open, root `L`. An empty `/root/.ssh` stays. The other names it prints in `/tmp` and `/var/tmp` belong to systemd, snapd and cloud-init. **lab-tested**

### Inferences
- Step 8 writes the update file without the three restart lines. Until step 13 has run again, the server does not restart by itself. A second run that breaks off in between leaves a server that never gets its new kernel. So: when the file already has the three lines, step 8 must keep them.
- Step 12 makes new secrets. A second run must skip it when a config is there, or all links are dead.

### Gaps
- 24.04: only the leftover check and the status check, not the second run.

## D7. Is the status check right when idle, after a restart and under load?

### Takeaway
Yes. The same facts in all runs, no wrong "bad" line. But it can take longer than the 60 s that note 09 plans, and four lines need a rule.

### Cited Findings

| Wall time (processor time) | 24.04 | 26.04 |
|---|---|---|
| right after the last restart | 24 s (18 s) | 28 s (23 s) |
| idle | 17 s (14 s) | 21 s (18 s) |
| three downloads through the VPN | not run | 74 s (28 s) and 82 s (30 s) |
| after the unattended night, host overloaded | | 99 s (81 s) |

All **lab-tested**. Lines that are not "good" on a healthy server:

- `upgrade_run_age_days=unknown` until the first daily run. On the first day this is normal.
- `xray_tls=<seconds> 0 <number>`: the third number was 16, 55 and 56 with a good handshake. Only the second one (0 = the certificate check passed) says something.
- 24.04, just after a start: a line `listen=udp/<random port> systemd-timesyn`. It is the time client's question, gone 90 s later.
- `failed_units=snapd.seeded.service` (once `snapd.service` itself, on 24.04): seen after several restarts on this slow host, although no snap is installed.
- `ntp_synced=no` is a lab effect (no time server).

### Inferences
- On real hardware the check should need one to two seconds, as note 09 says. The limit in the tool should still be 120 s, because a small server under load is slow, and a check that breaks off says nothing.

### Gaps
- Not measured on real hardware.

## D8. What do ssh-audit and Lynis say before and after?

### Takeaway
ssh-audit: the same findings before and after. Prediction right. Lynis did not finish.

### Cited Findings
- ssh-audit on 26.04, before and after: exit 3, 6 `[fail]`, 13 `[warn]`, the same list. On 24.04, before and after: exit 3, 6 `[fail]`, 18 `[warn]`, the same list. **lab-tested**
- Lynis 3.1.7 on the finished 26.04: I stopped it after 22 minutes on the overloaded host, still in its first group of tests. No result, and no run on the untouched image.

### Inferences
- Neither tool sees what this setup is about. ssh-audit judges only the crypto list, which stays as shipped on purpose (R1).

### Gaps
- One run each.

## D9. Is a restart refused while apt works, without polkitd?

### Takeaway
Yes, exit 1, for root too. Prediction right.

### Cited Findings (26.04 minimal, `polkitd` not installed, all **lab-tested**)
- `systemd-inhibit --list` during `apt-get install --reinstall linux-image-…`: `APT … shutdown:sleep … APT is installing or removing packages … block`.
- `sudo systemctl reboot`, `systemctl reboot` as the admin without sudo, `sudo shutdown -r now`: each time `Call to Reboot failed: Operation denied due to active block inhibitor`, exit 1. The boot ID stays the same.
- `systemd-run --on-active=2s systemctl reboot`: the unit fails with the same line, exit 1. **The restart is lost, not postponed.**
- One line is always on the list: `Unattended Upgrades Shutdown … delay`. It blocks nothing. My first try looked for any line with "apt" or "unattended" in it, took this one for the lock, and the server restarted.

### Inferences
- Test for a line that ends in `block`, and test the exit code of the restart command. Both are needed.

### Gaps
- 24.04 was not tested here (package A, test A7).

## D10. Can the person prove the web console with a word?

### Takeaway
Yes. Pass, on the serial console of 26.04.

### Cited Findings (all **lab-tested**)
- A random password of 20 characters for the admin (`chpasswd`), a random word in `~/console-word`, 0600. Login on the serial console works, the word is read correctly, `sudo -n id -u` prints 0. 57 s.
- SSH with the same password stays refused: `Permission denied (publickey).`, exit 255.
- After `passwd -l <admin>` the second field is `L` again, and the login with the key still works.

### Inferences
- The default stays "no console password" (Q3). If the author wants one, this is the proof to ask for.

### Gaps
- A graphical console was not tested. There the keyboard layout can turn a password into another one (own knowledge).

## Extra test X2. A finished server that stops in emergency mode

### Takeaway
A restart can end in emergency mode: no SSH, for ever, although nothing is broken. I met it three times on the finished 26.04, on an untouched 26.04, and once on 24.04. One small file makes the server try again by itself. Note 32 met the same stop on the standard image.

### Cited Findings (minimal images, all **lab-tested**, 26.04 unless named)
- Console: `Timed out waiting for device /dev/disk/by-label/BOOT` after 90 s → `Dependency failed for boot.mount` → `Dependency failed for local-fs.target` → `You are in emergency mode`. SSH never starts. Nothing ends this state, `kernel.panic` does not help, because the kernel is healthy.
- Cause here: the overloaded host. A minute later all disks were there. The running server does not even need `/boot`.
- **Way back by hand:** Enter on the console. A root shell opens **without a password, although root is locked**. `exit` continued the start and SSH came.
- **`systemctl reboot`, which the screen itself suggests, did not restart the server** (two tries on two machines). It asks `systemd-logind`, and the start of that program ends the emergency mode: the journal shows `Activating … org.freedesktop.login1`, then `Stopped target emergency.target`. After that the server stood there half started, without SSH and without a login prompt. So use `exit`, or a reset in the panel.
- **Way back by itself**, tested with a mount line for a missing disk and with 90 s instead of 15 minutes:
  ```ini
  # /etc/systemd/system/emergency.service.d/95-restart.conf   root:root 0644
  [Unit]
  FailureAction=reboot
  [Service]
  RuntimeMaxSec=15min
  ```
  **24.04** (missing disk, 90 s): emergency mode, then `reboot: Restarting system` by itself, then a second stop because of the real `/dev/disk/by-label/BOOT`, a second restart by itself, and after that a normal start with SSH and Xray. Nobody touched it (23 minutes, two failed starts on an overloaded host). LAB: a helper line in the same unit removed the false mount line at the first stop, so that a later start could succeed. State at the end `degraded`, only because of `snapd.seeded.service`.
  26.04: `systemd-analyze --recursive-errors=no verify emergency.service` 0. Console after the time is up: `Rebooting: unit emergency.service failed`, then `reboot: Restarting system`. It worked twice in a row. A server with a lasting fault tries again every 15 minutes.
- **A longer wait for slow disks:** `/etc/systemd/system.conf.d/90-vps.conf` with `[Manager]` and `DefaultDeviceTimeoutSec=10min`. The console then counts `… / 10min 1s` instead of `1min 30s`. In the next start the disks came after about 75 s, so the new limit was accepted, but not needed.

### Inferences
- On real hardware disks answer within a second or two, so this is rare. But the box restarts itself many times a year with nobody watching, and the result is a dead VPN until somebody opens the panel. Two lines are a fair price.
- Do not use `nofail` for `/boot` instead: the server would run without `/boot`, and the next kernel update would write into the wrong folder (own knowledge).
- A person who works in the emergency shell has 15 minutes. That is one sentence for the documentation.

### Gaps
- `DefaultDeviceTimeoutSec=` was tried on 26.04 only.
- Not tested: the file on a server whose root file system needs a repair by hand.

## Extra test X1. The core rows that were not in the run

### Takeaway
They fit on the finished server and survive a restart.

### Cited Findings (both minimal images, all **lab-tested**)
As root, 52 s (26.04) and 95 s (24.04) together:

```sh
DPKG_FORCE=confdef,confold DEBIAN_FRONTEND=noninteractive dpkg --configure -a </dev/null          # N-042, exit 0
for u in emergency rescue; do                                                                       # N-038
  mkdir -p /etc/systemd/system/$u.service.d
  printf '[Service]\nEnvironment=SYSTEMD_SULOGIN_FORCE=1\n' > /etc/systemd/system/$u.service.d/90-local.conf
done
systemd-analyze --recursive-errors=no verify emergency.service rescue.service                       # exit 0
ufw logging off                                                                                     # 4.10, exit 0
mkdir -p /etc/systemd/journald.conf.d                                                               # 5.10
printf '[Journal]\nSystemMaxUse=200M\nMaxRetentionSec=14day\nMaxFileSec=1day\n' > /etc/systemd/journald.conf.d/60-vps.conf
systemctl restart systemd-journald                                                                  # exit 0
mkdir -p /etc/systemd/resolved.conf.d                                                               # N-050
printf '[Resolve]\nLLMNR=no\nMulticastDNS=no\n' > /etc/systemd/resolved.conf.d/90-local.conf
systemctl restart systemd-resolved                                                                  # exit 0
```

- At once and again after a restart, on both: `LOGLEVEL=off`, no `LOG` rule in the kernel, policy `DROP`, journal `max 200M`, `-LLMNR -mDNS`, Xray `active`, SSH login 0. The open ports (only 22 and 443) were read before the restart, not again after it.

### Gaps
- In the final order these lines belong into step 5 (`sulogin`), step 6 (`dpkg`), step 7 (ufw) and step 8 (the rest). That order was not run.

## Extra test X3. The sshd file without `LogLevel`, and the newer reload command

- Finished 26.04 server: the line `LogLevel VERBOSE` deleted, `sshd -t` 0, `systemctl try-reload-or-restart ssh` 0, `sshd -T` says `loglevel INFO`. New login 0, root still refused. The journal still shows which key came in: `Accepted publickey for <admin> … ED25519 SHA256:…`. So the status check of note 09 works without the line, and K28 (leave it out) is right. **lab-tested**

## For other topics

- **Topic 3 (updates):** on a slow server the unattended run takes three times as long as the same upgrade by hand, because it goes in small steps. After a downtime the upgrade can run before the package lists are new.
- **Topic 9 (status check):** the rules for the judge in D7 and D2, and the time limit of 120 s.
- **Topic 16 (first look):** the corrected lines in D1.
- **Topic 17 (tool design):** three rules from D6 and D9: keep the restart lines in a second run, never make new keys when a config exists, test the exit code of every restart command.
- **Topic 18 (long-term faults):** emergency mode after a slow disk is one more way to a dead server. The cure is in X2.
- **Note 32** saw the same stop on the standard image of 26.04 and says that 24.04 did not show it. Here 24.04 showed it too.

## Tests that were not reached, or only in part

- **D8, Lynis:** no result before or after (host too slow).
- **D6 on 24.04:** only the leftover check. **D7 under load:** only 26.04. **D9, D10:** only 26.04 (as planned for D9).
- D4 with a package that really changes its config file in this week's updates: there was none.
- Nothing ran on real hardware, at a provider or on Debian.

## The complete sequence, as it was run

This is the first tested end-to-end sequence. Both blocks come from the scripts that ran (a program compared each line with them). Lines that only print something (`echo`, `date`, `ls`) are left out.

**How to read the blocks**

- `L$` is a command on your computer. Everything else ran on the server as root, one script per step, sent like this: `ssh -F <config> <vps> 'sudo -n env LC_ALL=C.UTF-8 ADMIN=… bash -s' < step.sh`. The variables were passed in this way: `ADMIN` (the new user), `DEFUSER` (the image's user, here `ubuntu`), `KEY1` and `KEY2` (public key lines in base64), `SHA` (the hash of 08:514), `DECOY` and `DECOYADDR` (name of the decoy site, and the same with its port).
- `<config>` is the tool's own SSH file: `BatchMode yes`, `IdentitiesOnly yes`, `StrictHostKeyChecking yes`, `ControlMaster auto`.
- `vps` stands for the tool's name in all file and unit names.
- `GATE` = go on only when this new login returns 0.
- `LAB ONLY` = needed only because of the lab's proxy and lab sites. Not a step of the setup.

**Deviations from the notes (`DEV`)**

1. The two apt timers are stopped at the start of step 6 and started again in step 13 (03:557, row N-041). R8 does not name this.
2. The rollback script is the pattern of 20:226-262 with the repair lines of note 01 for a sleeping sshd.
3. The sshd file is note 01's list (01:111-128) without `MaxAuthTries`, `LoginGraceTime` and `DebianBanner`, plus the `PerSource` pair (Q5). It still has `LogLevel VERBOSE`. Note 26 leaves that line out (K28). Tested later: it works without the line (extra test X3).
4. `systemctl reload ssh`. Row 3.11 now wants `systemctl try-reload-or-restart ssh`. Tested later on 26.04: exit 0, session survives (X3).
5. Step 8 holds three things that the plan of D2 did not list: the connection table (row 6.3), `btmp` on 24.04 (5.11), Apport off (7.3).
6. Xray's config points to the lab's decoy and has one `allow` rule for the lab's web server. Leave that rule out.
7. `20-restart.conf` has the growing delay of 20:476-487. Row 8.5 wants it only after test E2.
8. The plan wanted a power-off before step 9. The disks were copied while the machines were paused for two seconds instead.
9. **Core rows of note 26 that were not in this run:** the two `sulogin` files (N-038), `dpkg --configure -a` before the first package (N-042), the look at both apt locks (N-041), ufw's log off (4.10), the journal limits (5.10), LLMNR off (N-050). I added all but the lock check to both finished servers later. All returned 0 (see extra test X1).
10. The probe of a closed port from outside (N-087) is not possible through QEMU's port forward.

### Ubuntu 24.04 minimal (kernel 6.8.0-155 → 6.8.0-163)

````sh
# ================= STEP 1 and 2: host key, first login, read-only look =================
L$ ssh-keyscan -T 60 -t ed25519 <address>                 # print its SHA256 fingerprint, compare it with the block that cloud-init
                                                          # printed on the serial console, write it to the tool's own known_hosts file
L$ ssh -F <config> <default-user>@<vps> true              # exit 0
L$ ssh -F <config> <default-user>@<vps> 'bash -s' < preflight.sh          # 16:739-758, unchanged. It calls `sudo -n` itself

# ================= STEP 3: cloud-init (as the default user, sudo -n) =================
timeout 600 cloud-init status --wait --long </dev/null    # exit 0
cat > /etc/cloud/cloud.cfg.d/99-local.cfg <<'EOC'
#cloud-config
ssh_pwauth: false
preserve_hostname: true
manage_etc_hosts: false
ssh_deletekeys: false
EOC
cloud-init schema -c /etc/cloud/cloud.cfg.d/99-local.cfg  # Valid schema, exit 0
printf '%s\n' \
  'cloud-init has done its work and is switched off on purpose.' \
  'Delete this file to switch it on again at the next boot.' \
  > /etc/cloud/cloud-init.disabled

# ================= STEP 4: admin user, sudo rule, keys (as the default user, sudo -n) =================
getent passwd "$ADMIN"; getent group "$ADMIN"             # both print nothing: the name is free
useradd --create-home --shell /bin/bash --user-group --groups sudo "$ADMIN"
chage -M 99999 "$ADMIN"
( umask 077; f=$(mktemp)
  printf '%s ALL=(ALL:ALL) NOPASSWD: ALL\n' "$ADMIN" > "$f"
  visudo -cf "$f" && install -o root -g root -m 0440 "$f" "/etc/sudoers.d/90-$ADMIN" && visudo -c
  rm -f "$f" )
( umask 077; d=/home/$ADMIN/.ssh
  install -d -m 0700 -o "$ADMIN" -g "$ADMIN" "$d" && f=$(mktemp "$d/.new.XXXXXX") &&
    printf '%s\n' "$(echo "$KEY1" | base64 -d)" "$(echo "$KEY2" | base64 -d)" > "$f"
  ssh-keygen -lf "$f" && chown "$ADMIN:$ADMIN" "$f" && chmod 0600 "$f" && mv -f "$f" "$d/authorized_keys" )
id "$ADMIN"; passwd -S "$ADMIN"                           # field 2 is L: no password
stat -c '%a %U:%G %n' "/home/$ADMIN" "/home/$ADMIN/.ssh" "/home/$ADMIN/.ssh/authorized_keys" "/etc/sudoers.d/90-$ADMIN"
L$ ssh -F <config> -o ControlMaster=no -o ControlPath=none <admin>@<vps> 'sudo -n true'      # GATE: exit 0

# ================= STEP 5: close SSH (as the default user, sudo -n) =================
cd /etc/ssh
grep -HniE '^[[:space:]]*(match|allowusers|denyusers|allowgroups|denygroups)\b' sshd_config sshd_config.d/*.conf | grep -v '00-hardening.conf'   # nothing
sed -n '1,/^[[:space:]]*Include/p' sshd_config | grep -vE '^[[:space:]]*(#|$|Include)'                                                       # nothing
grep -qE '^[[:space:]]*Include[[:space:]]+/etc/ssh/sshd_config\.d/\*\.conf' sshd_config || echo 'NO INCLUDE LINE'
grep -HE '^SSHD_OPTS=.+' /etc/default/ssh | grep -vE '=("")?$'                                                                               # nothing
N=vps-rollback
( umask 077; cat > /root/$N.sh ) <<END                    # DEV 2
#!/bin/sh
touch /run/$N.fired
mv /etc/ssh/sshd_config.d/00-hardening.conf /root/00-hardening.conf.rolled-back
mkdir -p /run/sshd
sshd -t || exit 1
systemctl reload ssh && exit 0
systemctl reset-failed ssh.service ssh.socket
systemctl is-enabled -q ssh.socket && systemctl restart ssh.socket
systemctl start ssh.service
END
systemctl stop $N.timer 2>/dev/null; systemctl reset-failed $N.service 2>/dev/null; rm -f /run/$N.fired
systemd-run --unit=$N --timer-property=AccuracySec=1s --on-boot=$(( $(cut -d. -f1 /proc/uptime) + 300 ))s /bin/sh /root/$N.sh
systemctl is-active $N.timer                              # active
f=$(mktemp); cat > "$f" <<END                             # DEV 3
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
AuthenticationMethods publickey
PermitEmptyPasswords no
AllowUsers $ADMIN
X11Forwarding no
AllowAgentForwarding no
AllowTcpForwarding no
AllowStreamLocalForwarding no
PermitTunnel no
GatewayPorts no
PermitUserEnvironment no
ClientAliveInterval 300
ClientAliveCountMax 2
LogLevel VERBOSE
PerSourceMaxStartups 5
PerSourceNetBlockSize 32:64
END
install -o root -g root -m 0644 "$f" /etc/ssh/sshd_config.d/00-hardening.conf; rm -f "$f"
sshd -t                                                   # exit 0
for u in $ADMIN root; do sshd -T -C user=$u,host=x,addr=192.0.2.1 | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|authenticationmethods|allowusers|maxauthtries|logingracetime|persourcemaxstartups|persourcenetblocksize) '; done
sshd -t && systemctl reload ssh                           # exit 0. DEV 4
L$ ssh … -o ControlPath=none <admin>@<vps> true           # GATE: 0
L$ ssh … -o ControlPath=none root@<vps> true              # 255, with the key that worked before
L$ ssh … -o ControlPath=none <default-user>@<vps> true    # 255
L$ ssh … -o ControlPath=none -o PubkeyAuthentication=no -o PreferredAuthentications=password,keyboard-interactive <admin>@<vps> true   # 255
L$ ssh … -o ControlPath=none <admin>@<vps> true           # GATE: 0. From here on every script runs as the new admin with `sudo -n`
systemctl stop $N.timer                                   # exit 0
test ! -e /run/$N.fired && echo cancelled
rm -f /root/$N.sh
systemctl list-timers --all --no-legend 'vps-*'; systemctl list-units --all --no-legend 'vps-*'      # nothing
passwd -l root; passwd -S root                            # field 2 is L
rm -f /root/.ssh/authorized_keys
pkill -KILL -u "$DEFUSER"; userdel -r "$DEFUSER"          # leaves the failed unit user@1000.service until the next restart
rm -f /etc/sudoers.d/90-cloud-init-users && visudo -c
getent passwd "$DEFUSER" || echo gone
L$ ssh … -o ControlPath=none <admin>@<vps> 'sudo -n true' # GATE: 0

# ----------------- LAB ONLY, never on a real server -----------------
printf 'Acquire::https::Proxy "http://10.0.2.2:%s";\n' "$LABPORT" > /etc/apt/apt.conf.d/99lab-proxy
sed -i 's#http://#https://#g' /etc/apt/sources.list.d/*.sources
install -m 0644 /tmp/lab-proxy.crt /usr/local/share/ca-certificates/lab-proxy.crt && update-ca-certificates
# ----------------- end of the lab lines -----------------

# ================= STEP 6: small package run =================
systemctl stop apt-daily.timer apt-daily-upgrade.timer    # DEV 1
n=0; until apt-get --error-on=any -o Acquire::Retries=0 update </dev/null; do n=$((n+1)); [ $n -ge 20 ] && exit 1; sleep 15; done       # first try
env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o Acquire::Retries=0 -o DPkg::Lock::Timeout=600 --only-upgrade install apt </dev/null
apt-get -s full-upgrade | grep -c '^Inst'                 # read-only
ss -Hltnu > /run/listen.before
env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o DPkg::Lock::Timeout=600 --no-install-recommends install ufw unzip needrestart </dev/null
ss -Hltnu > /run/listen.after; diff /run/listen.before /run/listen.after; rm -f /run/listen.before /run/listen.after      # no new listener
command -v ufw iptables ip6tables nft needrestart unzip   # all six are there now

# ================= STEP 7: firewall =================
ufw default deny incoming; ufw default allow outgoing
ufw allow 22/tcp comment 'ssh'; ufw allow 443/tcp comment 'https'
ufw reject out 25/tcp
N=vps-rollback
( umask 077; cat > /root/$N.sh ) <<END
#!/bin/sh
touch /run/$N.fired
/usr/sbin/ufw disable
END
systemctl stop $N.timer 2>/dev/null; systemctl reset-failed $N.service 2>/dev/null; rm -f /run/$N.fired
systemd-run --unit=$N --timer-property=AccuracySec=1s --on-boot=$(( $(cut -d. -f1 /proc/uptime) + 300 ))s /bin/sh /root/$N.sh
systemctl is-active $N.timer                              # active
ufw --force enable                                        # exit 0
L$ ssh … -o ControlPath=none <admin>@<vps> true           # GATE: 0
for t in iptables:ufw ip6tables:ufw6; do i=${t%%:*}; u=${t##*:}          # 09:293-296, the kernel's own rules
  $i -S INPUT                                             # first line -P INPUT DROP, then the jumps to ufw's chains
  $i -S "$u-user-input" | sed -n 's/^-A [^ ]* -p \([a-z]*\) .*--dport \([0-9:]*\) -j \(.*\)$/\1\/\2 \3/p'            # tcp/22 ACCEPT, tcp/443 ACCEPT
  $i -S "$u-user-output" | grep 25
done
systemctl stop $N.timer; test ! -e /run/$N.fired && echo cancelled; rm -f /root/$N.sh

# ================= STEP 8: files before the upgrade =================
mem=$(awk '/^MemTotal/{print $2}' /proc/meminfo); have=$(swapon --show=NAME,SIZE --noheadings --bytes)
if [ -z "$have" ] && [ "$mem" -lt 2097152 ] && ! systemd-detect-virt --quiet --container; then      # true here
  findmnt --verify                                        # 0 before
  ( umask 077; dd if=/dev/zero of=/swapfile bs=1M count=1024 status=none ) || { rm -f /swapfile; exit 1; }
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  sed -i -e '$a\' /etc/fstab
  grep -qE '^/swapfile[[:space:]]' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
  findmnt --verify                                        # 0 after
  systemctl daemon-reload
fi
cat > /etc/apt/apt.conf.d/52unattended-upgrades-local <<'END'            # 03:166-184 with "always", without the three reboot lines
APT::Periodic::Update-Package-Lists "always";
APT::Periodic::Unattended-Upgrade "always";
APT::Periodic::AutocleanInterval "7";
DPkg::Lock::Timeout "600";
APT::Update::Error-Mode "any";
Dpkg::Options {
   "--force-confdef";
   "--force-confold";
};
Unattended-Upgrade::Allowed-Origins {
   "${distro_id}:${distro_codename}-updates";
};
Unattended-Upgrade::Remove-Unused-Dependencies "true";
END
mkdir -p /etc/systemd/system/apt-daily.service.d /etc/systemd/system/apt-daily-upgrade.service.d
cat > /etc/systemd/system/apt-daily-upgrade.service.d/10-repair.conf <<'END'      # 03:144-148
[Service]
ExecStartPre=-/usr/bin/env DEBIAN_FRONTEND=noninteractive /usr/bin/dpkg --force-confdef --force-confold --configure -a
END
cat > /etc/systemd/system/apt-daily.service.d/20-vps.conf <<'END'            # 20:1085-1092
[Service]
TimeoutStartSec=1h
END
cat > /etc/systemd/system/apt-daily-upgrade.service.d/20-vps.conf <<'END'
[Service]
TimeoutStartSec=6h
ExecStopPost=-/bin/sh -c 'if [ "$$SERVICE_RESULT" = timeout ]; then systemctl kill --signal=KILL apt-daily-upgrade.service; fi'
END
systemd-analyze --recursive-errors=no verify apt-daily.service apt-daily-upgrade.service      # 0
systemctl daemon-reload
cat > /etc/sysctl.d/99-zz-vps.conf <<'END'                 # 06:11-17
net.ipv4.tcp_congestion_control = bbr
net.ipv4.tcp_mtu_probing = 1
net.mptcp.enabled = 0
kernel.panic = 10
END
sysctl -p /etc/sysctl.d/99-zz-vps.conf                    # 0
[ "$mem" -le 1048576 ] && echo 'options nf_conntrack hashsize=8192' > /etc/modprobe.d/vps.conf && sysctl -w net.netfilter.nf_conntrack_max=65536      # DEV 5
echo 'L+ /var/log/btmp - - - - /run/no-btmp' > /etc/tmpfiles.d/00-no-btmp.conf      # 24.04 only. DEV 5
systemd-tmpfiles --create /etc/tmpfiles.d/00-no-btmp.conf
systemctl disable --now apport.service                    # DEV 5, row 7.3 (opt)
systemctl --failed --no-legend --plain                    # only user@1000.service, see step 5

# ----------------- LAB ONLY: test D4 (a comment line in /etc/login.defs and /etc/wgetrc), memory log, disk copy -----------------

# ================= STEP 9: full upgrade =================
env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o DPkg::Lock::Timeout=600 -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade </dev/null      # exit 0
dpkg --audit                                              # nothing
apt-get -s full-upgrade | grep -c '^Inst'                 # 0

# ================= STEP 10 and 11: boot image, first restart =================
find /boot -name 'initrd.img-*' -size -10M                # nothing
cat /proc/sys/kernel/random/boot_id
systemctl reboot
L$ ssh … -o ControlPath=none -o ConnectTimeout=20 <admin>@<vps> cat /proc/sys/kernel/random/boot_id      # every 20 s until the value is a new one
timeout 300 systemctl is-system-running --wait            # running
uname -r                                                  # 6.8.0-163-generic
systemctl --failed --no-legend --plain                    # nothing

# ================= STEP 12: Xray =================
L$ ssh … <vps> 'sudo -n sh -c "umask 077; mkdir -p /root/vps-upload; cat > /root/vps-upload/xray.zip"' < Xray-linux-64-v26.11.9.zip
L$ tar -C <folder with the three unit files> -cf - . | ssh … <vps> 'sudo -n tar -C /root/vps-upload --no-same-owner -xf -'
U=/root/vps-upload
echo "$SHA  $U/xray.zip" | sha256sum -c -                 # OK. The hash of 08:514
printf 'u xray - "Xray" /var/empty\n' | systemd-sysusers -
T=$(mktemp -d) && unzip -q $U/xray.zip -d "$T"
install -m 755 -o root -g root "$T/xray" /usr/local/bin/xray
install -d -m 755 -o xray -g xray /usr/local/share/xray
install -m 644 -o xray -g xray "$T/geoip.dat" "$T/geosite.dat" /usr/local/share/xray/
install -d -m 750 -o root -g xray /usr/local/etc/xray
rm -rf "$T"
X=/usr/local/bin/xray
( umask 077
  id=$($X uuid); $X x25519 > $U/k; priv=$(sed -n 's/^PrivateKey: *//p' $U/k); pub=$(sed -n 's/^\(Password\|PublicKey\)[^:]*: *//p' $U/k | head -1)
  sid=$(od -An -N8 -tx1 /dev/urandom | tr -d ' \n')
  $X vlessenc > $U/v
  dec=$(sed -n 's/.*"decryption": *"\([^"]*\)".*/\1/p' $U/v | head -1); enc=$(sed -n 's/.*"encryption": *"\([^"]*\)".*/\1/p' $U/v | head -1)
  cat > $U/config.json <<END                              # DEV 6
{
  "log": { "access": "none", "loglevel": "warning" },
  "inbounds": [ {
    "port": 443, "protocol": "vless",
    "settings": { "users": [ { "id": "$id" } ], "flow": "xtls-rprx-vision", "decryption": "$dec" },
    "streamSettings": {
      "security": "reality",
      "realitySettings": { "target": "$DECOYADDR", "serverNames": [ "$DECOY" ], "privateKey": "$priv", "shortIds": [ "$sid" ] }
    },
    "sniffing": { "enabled": true, "destOverride": [ "http", "tls", "quic" ] }
  } ],
  "outbounds": [ {
    "protocol": "freedom",
    "settings": { "finalRules": [
      { "action": "allow", "network": "tcp", "ip": [ "203.0.113.10/32" ], "port": "18080" },      <- LAB ONLY, leave this line out
      { "action": "block", "ip": [ "geoip:ir" ] }
    ] }
  } ]
}
END
  install -m 640 -o root -g xray $U/config.json /usr/local/etc/xray/config.json )
install -m 0644 $U/xray.service /etc/systemd/system/xray.service                                  # 08:153-177
install -d -m 0755 /etc/systemd/system/xray.service.d
install -m 0644 $U/20-restart.conf $U/30-hardening.conf /etc/systemd/system/xray.service.d/       # 20:476-487 (DEV 7), 08:319-365
systemd-analyze --recursive-errors=no verify /etc/systemd/system/xray.service                     # 0
runuser -u xray -- $X run -test -config /usr/local/etc/xray/config.json                           # 0
systemctl daemon-reload && systemctl enable --now xray                                            # 0
sleep 3; systemctl show xray -p ActiveState -p SubState -p NRestarts -p UnitFileState; ss -Hltnp 'sport = :443'      # active, running, 0, enabled, one listener
rm -rf $U
# ----------------- LAB ONLY: a decoy site, a target web server and an Xray client in network namespaces, one test through the tunnel -----------------

# ================= STEP 13: clean up, automatic restart on =================
rm -rf /root/vps-upload /root/vps-rollback.sh; ls -A /root
systemctl start apt-daily.timer apt-daily-upgrade.timer   # DEV 1
( umask 077; printf 'done=%s\nxray_sha256=%s\n' "$(date +%F)" "$(sha256sum /usr/local/bin/xray | cut -d' ' -f1)" > /root/vps-state )
f=/etc/apt/apt.conf.d/52unattended-upgrades-local
grep -q Automatic-Reboot $f || { t=$(mktemp); cat $f - > "$t" <<'END'
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-WithUsers "true";
Unattended-Upgrade::Automatic-Reboot-Time "now";
END
install -o root -g root -m 0644 "$t" $f; rm -f "$t"; }
apt-config dump | grep -E '^Unattended-Upgrade::(Automatic|Allowed)'      # the three lines, and both lists
# then the leftover check of 17:625-656 with `vps` for `jerry`: only what belongs there

# ================= STEP 14: last restart, status check =================
systemctl reboot                                          # wait as in step 11: running, no failed unit
L$ ssh … <vps> 'sudo -n env LC_ALL=C.UTF-8 … bash -s' < status.sh         # 09:253-329, last line `end=1`
````

### Ubuntu 26.04 minimal (kernel 7.0.0-48 → 7.0.0-56)

````sh
# ================= STEP 1 and 2: host key, first login, read-only look =================
L$ ssh-keyscan -T 60 -t ed25519 <address>                 # print its SHA256 fingerprint, compare it with the block that cloud-init
                                                          # printed on the serial console, write it to the tool's own known_hosts file
L$ ssh -F <config> <default-user>@<vps> true              # exit 0
L$ ssh -F <config> <default-user>@<vps> 'bash -s' < preflight.sh          # 16:739-758, unchanged. It calls `sudo -n` itself

# ================= STEP 3: cloud-init (as the default user, sudo -n) =================
timeout 600 cloud-init status --wait --long </dev/null    # exit 0
cat > /etc/cloud/cloud.cfg.d/99-local.cfg <<'EOC'
#cloud-config
ssh_pwauth: false
preserve_hostname: true
manage_etc_hosts: false
ssh_deletekeys: false
EOC
cloud-init schema -c /etc/cloud/cloud.cfg.d/99-local.cfg  # Valid schema, exit 0
printf '%s\n' \
  'cloud-init has done its work and is switched off on purpose.' \
  'Delete this file to switch it on again at the next boot.' \
  > /etc/cloud/cloud-init.disabled

# ================= STEP 4: admin user, sudo rule, keys (as the default user, sudo -n) =================
getent passwd "$ADMIN"; getent group "$ADMIN"             # both print nothing: the name is free
useradd --create-home --shell /bin/bash --user-group --groups sudo "$ADMIN"
chage -M 99999 "$ADMIN"
( umask 077; f=$(mktemp)
  printf '%s ALL=(ALL:ALL) NOPASSWD: ALL\n' "$ADMIN" > "$f"
  visudo -cf "$f" && install -o root -g root -m 0440 "$f" "/etc/sudoers.d/90-$ADMIN" && visudo -c
  rm -f "$f" )
( umask 077; d=/home/$ADMIN/.ssh
  install -d -m 0700 -o "$ADMIN" -g "$ADMIN" "$d" && f=$(mktemp "$d/.new.XXXXXX") &&
    printf '%s\n' "$(echo "$KEY1" | base64 -d)" "$(echo "$KEY2" | base64 -d)" > "$f"
  ssh-keygen -lf "$f" && chown "$ADMIN:$ADMIN" "$f" && chmod 0600 "$f" && mv -f "$f" "$d/authorized_keys" )
id "$ADMIN"; passwd -S "$ADMIN"                           # field 2 is L: no password
stat -c '%a %U:%G %n' "/home/$ADMIN" "/home/$ADMIN/.ssh" "/home/$ADMIN/.ssh/authorized_keys" "/etc/sudoers.d/90-$ADMIN"
L$ ssh -F <config> -o ControlMaster=no -o ControlPath=none <admin>@<vps> 'sudo -n true'      # GATE: exit 0

# ================= STEP 5: close SSH (as the default user, sudo -n) =================
cd /etc/ssh
grep -HniE '^[[:space:]]*(match|allowusers|denyusers|allowgroups|denygroups)\b' sshd_config sshd_config.d/*.conf | grep -v '00-hardening.conf'   # nothing
sed -n '1,/^[[:space:]]*Include/p' sshd_config | grep -vE '^[[:space:]]*(#|$|Include)'                                                       # nothing
grep -qE '^[[:space:]]*Include[[:space:]]+/etc/ssh/sshd_config\.d/\*\.conf' sshd_config || echo 'NO INCLUDE LINE'
grep -HE '^SSHD_OPTS=.+' /etc/default/ssh | grep -vE '=("")?$'                                                                               # nothing
N=vps-rollback
( umask 077; cat > /root/$N.sh ) <<END                    # DEV 2
#!/bin/sh
touch /run/$N.fired
mv /etc/ssh/sshd_config.d/00-hardening.conf /root/00-hardening.conf.rolled-back
mkdir -p /run/sshd
sshd -t || exit 1
systemctl reload ssh && exit 0
systemctl reset-failed ssh.service ssh.socket
systemctl is-enabled -q ssh.socket && systemctl restart ssh.socket
systemctl start ssh.service
END
systemctl stop $N.timer 2>/dev/null; systemctl reset-failed $N.service 2>/dev/null; rm -f /run/$N.fired
systemd-run --unit=$N --timer-property=AccuracySec=1s --on-boot=$(( $(cut -d. -f1 /proc/uptime) + 300 ))s /bin/sh /root/$N.sh
systemctl is-active $N.timer                              # active
f=$(mktemp); cat > "$f" <<END                             # DEV 3
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
AuthenticationMethods publickey
PermitEmptyPasswords no
AllowUsers $ADMIN
X11Forwarding no
AllowAgentForwarding no
AllowTcpForwarding no
AllowStreamLocalForwarding no
PermitTunnel no
GatewayPorts no
PermitUserEnvironment no
ClientAliveInterval 300
ClientAliveCountMax 2
LogLevel VERBOSE
PerSourceMaxStartups 5
PerSourceNetBlockSize 32:64
END
install -o root -g root -m 0644 "$f" /etc/ssh/sshd_config.d/00-hardening.conf; rm -f "$f"
sshd -t                                                   # exit 0
for u in $ADMIN root; do sshd -T -C user=$u,host=x,addr=192.0.2.1 | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|authenticationmethods|allowusers|maxauthtries|logingracetime|persourcemaxstartups|persourcenetblocksize) '; done
sshd -t && systemctl reload ssh                           # exit 0. DEV 4
L$ ssh … -o ControlPath=none <admin>@<vps> true           # GATE: 0
L$ ssh … -o ControlPath=none root@<vps> true              # 255, with the key that worked before
L$ ssh … -o ControlPath=none <default-user>@<vps> true    # 255
L$ ssh … -o ControlPath=none -o PubkeyAuthentication=no -o PreferredAuthentications=password,keyboard-interactive <admin>@<vps> true   # 255
L$ ssh … -o ControlPath=none <admin>@<vps> true           # GATE: 0. From here on every script runs as the new admin with `sudo -n`
systemctl stop $N.timer                                   # exit 0
test ! -e /run/$N.fired && echo cancelled
rm -f /root/$N.sh
systemctl list-timers --all --no-legend 'vps-*'; systemctl list-units --all --no-legend 'vps-*'      # nothing
passwd -l root; passwd -S root                            # field 2 is L
rm -f /root/.ssh/authorized_keys
pkill -KILL -u "$DEFUSER"; userdel -r "$DEFUSER"          # leaves the failed unit user@1000.service until the next restart
rm -f /etc/sudoers.d/90-cloud-init-users && visudo -c
getent passwd "$DEFUSER" || echo gone
L$ ssh … -o ControlPath=none <admin>@<vps> 'sudo -n true' # GATE: 0

# ----------------- LAB ONLY, never on a real server -----------------
printf 'Acquire::https::Proxy "http://10.0.2.2:%s";\n' "$LABPORT" > /etc/apt/apt.conf.d/99lab-proxy
sed -i 's#http://#https://#g' /etc/apt/sources.list.d/*.sources
install -m 0644 /tmp/lab-proxy.crt /usr/local/share/ca-certificates/lab-proxy.crt && update-ca-certificates
# ----------------- end of the lab lines -----------------

# ================= STEP 6: small package run =================
systemctl stop apt-daily.timer apt-daily-upgrade.timer    # DEV 1
n=0; until apt-get --error-on=any -o Acquire::Retries=0 update </dev/null; do n=$((n+1)); [ $n -ge 20 ] && exit 1; sleep 15; done       # first try
env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o Acquire::Retries=0 -o DPkg::Lock::Timeout=600 --only-upgrade install apt </dev/null
apt-get -s full-upgrade | grep -c '^Inst'                 # read-only
ss -Hltnu > /run/listen.before
env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o DPkg::Lock::Timeout=600 --no-install-recommends install ufw unzip needrestart </dev/null
ss -Hltnu > /run/listen.after; diff /run/listen.before /run/listen.after; rm -f /run/listen.before /run/listen.after      # no new listener
command -v ufw iptables ip6tables nft needrestart unzip   # all six are there now

# ================= STEP 7: firewall =================
ufw default deny incoming; ufw default allow outgoing
ufw allow 22/tcp comment 'ssh'; ufw allow 443/tcp comment 'https'
ufw reject out 25/tcp
N=vps-rollback
( umask 077; cat > /root/$N.sh ) <<END
#!/bin/sh
touch /run/$N.fired
/usr/sbin/ufw disable
END
systemctl stop $N.timer 2>/dev/null; systemctl reset-failed $N.service 2>/dev/null; rm -f /run/$N.fired
systemd-run --unit=$N --timer-property=AccuracySec=1s --on-boot=$(( $(cut -d. -f1 /proc/uptime) + 300 ))s /bin/sh /root/$N.sh
systemctl is-active $N.timer                              # active
ufw --force enable                                        # exit 0
L$ ssh … -o ControlPath=none <admin>@<vps> true           # GATE: 0
for t in iptables:ufw ip6tables:ufw6; do i=${t%%:*}; u=${t##*:}          # 09:293-296, the kernel's own rules
  $i -S INPUT                                             # first line -P INPUT DROP, then the jumps to ufw's chains
  $i -S "$u-user-input" | sed -n 's/^-A [^ ]* -p \([a-z]*\) .*--dport \([0-9:]*\) -j \(.*\)$/\1\/\2 \3/p'            # tcp/22 ACCEPT, tcp/443 ACCEPT
  $i -S "$u-user-output" | grep 25
done
systemctl stop $N.timer; test ! -e /run/$N.fired && echo cancelled; rm -f /root/$N.sh

# ================= STEP 8: files before the upgrade =================
mem=$(awk '/^MemTotal/{print $2}' /proc/meminfo); have=$(swapon --show=NAME,SIZE --noheadings --bytes)
if [ -z "$have" ] && [ "$mem" -lt 2097152 ] && ! systemd-detect-virt --quiet --container; then      # true here
  findmnt --verify                                        # 0 before
  ( umask 077; dd if=/dev/zero of=/swapfile bs=1M count=1024 status=none ) || { rm -f /swapfile; exit 1; }
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  sed -i -e '$a\' /etc/fstab
  grep -qE '^/swapfile[[:space:]]' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
  findmnt --verify                                        # 0 after
  systemctl daemon-reload
fi
mkdir -p /etc/dracut.conf.d; echo 'compress_level_zstd="1"' > /etc/dracut.conf.d/90-low-memory.conf      # 26.04 only. `dracut` is not installed yet: the kernel update brings it
cat > /etc/apt/apt.conf.d/52unattended-upgrades-local <<'END'            # 03:166-184 with "always", without the three reboot lines
APT::Periodic::Update-Package-Lists "always";
APT::Periodic::Unattended-Upgrade "always";
APT::Periodic::AutocleanInterval "7";
DPkg::Lock::Timeout "600";
APT::Update::Error-Mode "any";
Dpkg::Options {
   "--force-confdef";
   "--force-confold";
};
Unattended-Upgrade::Allowed-Origins {
   "${distro_id}:${distro_codename}-updates";
};
Unattended-Upgrade::Remove-Unused-Dependencies "true";
END
mkdir -p /etc/systemd/system/apt-daily.service.d /etc/systemd/system/apt-daily-upgrade.service.d
cat > /etc/systemd/system/apt-daily-upgrade.service.d/10-repair.conf <<'END'      # 03:144-148
[Service]
ExecStartPre=-/usr/bin/env DEBIAN_FRONTEND=noninteractive /usr/bin/dpkg --force-confdef --force-confold --configure -a
END
cat > /etc/systemd/system/apt-daily.service.d/20-vps.conf <<'END'            # 20:1085-1092
[Service]
TimeoutStartSec=1h
END
cat > /etc/systemd/system/apt-daily-upgrade.service.d/20-vps.conf <<'END'
[Service]
TimeoutStartSec=6h
ExecStopPost=-/bin/sh -c 'if [ "$$SERVICE_RESULT" = timeout ]; then systemctl kill --signal=KILL apt-daily-upgrade.service; fi'
END
systemd-analyze --recursive-errors=no verify apt-daily.service apt-daily-upgrade.service      # 0
systemctl daemon-reload
cat > /etc/sysctl.d/99-zz-vps.conf <<'END'                 # 06:11-17
net.ipv4.tcp_congestion_control = bbr
net.ipv4.tcp_mtu_probing = 1
net.mptcp.enabled = 0
kernel.panic = 10
END
sysctl -p /etc/sysctl.d/99-zz-vps.conf                    # 0
[ "$mem" -le 1048576 ] && echo 'options nf_conntrack hashsize=8192' > /etc/modprobe.d/vps.conf && sysctl -w net.netfilter.nf_conntrack_max=65536      # DEV 5
systemctl disable --now apport.service                    # DEV 5, row 7.3 (opt)
systemctl --failed --no-legend --plain                    # only user@1000.service, see step 5

# ----------------- LAB ONLY: test D4 (a comment line in /etc/login.defs and /etc/wgetrc), memory log, disk copy -----------------

# ================= STEP 9: full upgrade =================
env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o DPkg::Lock::Timeout=600 -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade </dev/null      # exit 0
dpkg --audit                                              # nothing
apt-get -s full-upgrade | grep -c '^Inst'                 # 0

# ================= STEP 10 and 11: boot image, first restart =================
find /boot -name 'initrd.img-*' -size -10M                # nothing
cat /proc/sys/kernel/random/boot_id
systemctl reboot
L$ ssh … -o ControlPath=none -o ConnectTimeout=20 <admin>@<vps> cat /proc/sys/kernel/random/boot_id      # every 20 s until the value is a new one
timeout 300 systemctl is-system-running --wait            # running
uname -r                                                  # 7.0.0-56-generic
systemctl --failed --no-legend --plain                    # nothing

# ================= STEP 12: Xray =================
L$ ssh … <vps> 'sudo -n sh -c "umask 077; mkdir -p /root/vps-upload; cat > /root/vps-upload/xray.zip"' < Xray-linux-64-v26.11.9.zip
L$ tar -C <folder with the three unit files> -cf - . | ssh … <vps> 'sudo -n tar -C /root/vps-upload --no-same-owner -xf -'
U=/root/vps-upload
echo "$SHA  $U/xray.zip" | sha256sum -c -                 # OK. The hash of 08:514
printf 'u xray - "Xray" /var/empty\n' | systemd-sysusers -
T=$(mktemp -d) && unzip -q $U/xray.zip -d "$T"
install -m 755 -o root -g root "$T/xray" /usr/local/bin/xray
install -d -m 755 -o xray -g xray /usr/local/share/xray
install -m 644 -o xray -g xray "$T/geoip.dat" "$T/geosite.dat" /usr/local/share/xray/
install -d -m 750 -o root -g xray /usr/local/etc/xray
rm -rf "$T"
X=/usr/local/bin/xray
( umask 077
  id=$($X uuid); $X x25519 > $U/k; priv=$(sed -n 's/^PrivateKey: *//p' $U/k); pub=$(sed -n 's/^\(Password\|PublicKey\)[^:]*: *//p' $U/k | head -1)
  sid=$(od -An -N8 -tx1 /dev/urandom | tr -d ' \n')
  $X vlessenc > $U/v
  dec=$(sed -n 's/.*"decryption": *"\([^"]*\)".*/\1/p' $U/v | head -1); enc=$(sed -n 's/.*"encryption": *"\([^"]*\)".*/\1/p' $U/v | head -1)
  cat > $U/config.json <<END                              # DEV 6
{
  "log": { "access": "none", "loglevel": "warning" },
  "inbounds": [ {
    "port": 443, "protocol": "vless",
    "settings": { "users": [ { "id": "$id" } ], "flow": "xtls-rprx-vision", "decryption": "$dec" },
    "streamSettings": {
      "security": "reality",
      "realitySettings": { "target": "$DECOYADDR", "serverNames": [ "$DECOY" ], "privateKey": "$priv", "shortIds": [ "$sid" ] }
    },
    "sniffing": { "enabled": true, "destOverride": [ "http", "tls", "quic" ] }
  } ],
  "outbounds": [ {
    "protocol": "freedom",
    "settings": { "finalRules": [
      { "action": "allow", "network": "tcp", "ip": [ "203.0.113.10/32" ], "port": "18080" },      <- LAB ONLY, leave this line out
      { "action": "block", "ip": [ "geoip:ir" ] }
    ] }
  } ]
}
END
  install -m 640 -o root -g xray $U/config.json /usr/local/etc/xray/config.json )
install -m 0644 $U/xray.service /etc/systemd/system/xray.service                                  # 08:153-177
install -d -m 0755 /etc/systemd/system/xray.service.d
install -m 0644 $U/20-restart.conf $U/30-hardening.conf /etc/systemd/system/xray.service.d/       # 20:476-487 (DEV 7), 08:319-365
systemd-analyze --recursive-errors=no verify /etc/systemd/system/xray.service                     # 0
runuser -u xray -- $X run -test -config /usr/local/etc/xray/config.json                           # 0
systemctl daemon-reload && systemctl enable --now xray                                            # 0
sleep 3; systemctl show xray -p ActiveState -p SubState -p NRestarts -p UnitFileState; ss -Hltnp 'sport = :443'      # active, running, 0, enabled, one listener
rm -rf $U
# ----------------- LAB ONLY: a decoy site, a target web server and an Xray client in network namespaces, one test through the tunnel -----------------

# ================= STEP 13: clean up, automatic restart on =================
rm -rf /root/vps-upload /root/vps-rollback.sh; ls -A /root
systemctl start apt-daily.timer apt-daily-upgrade.timer   # DEV 1
( umask 077; printf 'done=%s\nxray_sha256=%s\n' "$(date +%F)" "$(sha256sum /usr/local/bin/xray | cut -d' ' -f1)" > /root/vps-state )
f=/etc/apt/apt.conf.d/52unattended-upgrades-local
grep -q Automatic-Reboot $f || { t=$(mktemp); cat $f - > "$t" <<'END'
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-WithUsers "true";
Unattended-Upgrade::Automatic-Reboot-Time "now";
END
install -o root -g root -m 0644 "$t" $f; rm -f "$t"; }
apt-config dump | grep -E '^Unattended-Upgrade::(Automatic|Allowed)'      # the three lines, and both lists
# then the leftover check of 17:625-656 with `vps` for `jerry`: only what belongs there

# ================= STEP 14: last restart, status check =================
systemctl reboot                                          # wait as in step 11: running, no failed unit
L$ ssh … <vps> 'sudo -n env LC_ALL=C.UTF-8 … bash -s' < status.sh         # 09:253-329, last line `end=1`
````

### The three unit files of step 12 (the same on both releases)

````ini
# ===== xray.service (08:153-177) =====
[Unit]
Description=Xray Service
Documentation=https://xtls.github.io/
After=network.target nss-lookup.target

[Service]
User=xray
Group=xray
CapabilityBoundingSet=CAP_NET_ADMIN CAP_NET_BIND_SERVICE CAP_NET_RAW
AmbientCapabilities=CAP_NET_ADMIN CAP_NET_BIND_SERVICE CAP_NET_RAW
NoNewPrivileges=yes
UMask=0077
ExecStart=/usr/local/bin/xray run -config /usr/local/etc/xray/config.json
Restart=on-failure
RestartPreventExitStatus=23
LimitNPROC=10000
LimitNOFILE=1000000
RuntimeDirectory=xray
RuntimeDirectoryMode=0755

[Install]
WantedBy=multi-user.target

# ===== 20-restart.conf (20:476-487, DEV 7) =====
[Unit]
StartLimitIntervalSec=0

[Service]
Restart=always
RestartSec=2s
# systemd 254 and later; leave these two lines out on Debian 12
RestartSteps=5
RestartMaxDelaySec=1min

# ===== 30-hardening.conf (08:319-365) =====
[Service]
# File system: everything read-only, no /home or /root, private /tmp and /dev
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
DevicePolicy=closed
ReadWritePaths=-/var/log/xray
NoExecPaths=/
ExecPaths=/usr/local/bin/xray
# Kernel interfaces
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectKernelLogs=yes
ProtectControlGroups=yes
ProtectClock=yes
ProtectHostname=yes
ProtectProc=invisible
# Process
RestrictNamespaces=yes
RestrictRealtime=yes
RestrictSUIDSGID=yes
LockPersonality=yes
MemoryDenyWriteExecute=yes
RemoveIPC=yes
PrivateIPC=yes
# Network: IP sockets only, the only TCP port it may bind is 443,
# no traffic to or from private and link-local IPv4 ranges
RestrictAddressFamilies=
RestrictAddressFamilies=AF_INET AF_INET6
SocketBindAllow=tcp:443
SocketBindAllow=udp
SocketBindDeny=any
IPAddressDeny=10.0.0.0/8 172.16.0.0/12 192.168.0.0/16 169.254.0.0/16
# System calls
SystemCallArchitectures=native
SystemCallFilter=@system-service
SystemCallFilter=~@privileged @resources
SystemCallErrorNumber=EPERM
# Capabilities: only "bind a port below 1024"
CapabilityBoundingSet=
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
AmbientCapabilities=
AmbientCapabilities=CAP_NET_BIND_SERVICE
````
