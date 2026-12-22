# Long-term failure modes of unattended servers (topic 18, round 2)

State: 2026-12-22. Question: what makes a small server stop working, stop updating itself, or become unsafe when nobody logs in for one to five years?

Labels: **verified** = read in source code, a package, an image file or a linked page. **lab-tested** = run here with the real programs in throw-away copies of the Ubuntu cloud images (chroot: no systemd, no boot, no internet). **own knowledge** = not checked. "Topic N" means the finished notes of that topic in this folder. `<tool>` stands for the prefix of your own files. 24.04 = Ubuntu noble, 26.04 = Ubuntu resolute.

## Summary for the report

A forgotten VPN box dies from a few silent faults, not from age. A setup tool can prevent most of them with about ten small files.

**What the author's two statements mean here**
- *No liability:* nothing in this set opens a port, holds a secret, or shows from outside. The hole that grows is time: the kernel and OpenSSH after the end of support, Xray from the first day on. So the tool must name two dates.
- *Set up once, then forgotten:* remove the causes, do not watch them. Alerts for disk, memory and time are overkill.

**What kills it first**
1. *Outside the server:* a blocked address, the bill, the provider.
2. *Ubuntu 26.04 with little memory* (512 MB: as good as certain, 1 GB: small reserve). A kernel update runs out of memory, writes a cut-off boot image, reports success and asks for a reboot (lab-tested with the real packages). The automatic reboot ends the server (bug reports). One line prevents it.
3. *Services of other people in the Xray config:* the DNS account (as in Jerry V1) and the REALITY target. When one disappears, every connection fails and every check on the server stays green. Lab-tested. Leave `dns` out.
4. *Updates that stop in silence:* interrupted dpkg, hung download, edited config files. Topic 3's two files and one time limit close this.
5. *Automatic Xray updates.* Two releases since July 2026 locked out older clients, although config test, process and port looked fine. An old server accepted every newer client, from January 2024 until today. So pin Xray and rebuild.
6. *A full disk.* SSH and Xray survive it. The updates can die for ever. Two settings prevent it.

**How good are automatic updates?** Ubuntu published 6,086 security notices since 2022. 192 of them (3.2 %) corrected an earlier one. Three of these faults could have cut off a small server, all on older releases. Automatic updates with reboot are the lower risk.

**Reboots.** Nothing goes back to the older kernel by itself. A wrong file system line in `/etc/fstab` leaves only the console. Write the swap line and no other. Reboot once inside the setup.

**Time.** Xray does not compare clocks. A clock that runs behind stops apt, a fast one does not. Nothing to set.

**The set.** Section 10 lists the ten needed pieces. New in these notes: the dracut line, `"always"` for the daily update, the `btmp` line on 24.04, no `dns` section, a check for a cut-off boot image, and a reboot after 30 days of uptime as a last resort (nice to have).

**For people:** five tasks. Pay and read the provider's mails. Rebuild by the date. Keep the apps updated. If the VPN is dead, restart once, then rebuild. Keep the SSH key and the provider login.

**Not proven:** no server was booted for this topic. The most important live test: a real kernel update on 26.04 with 1 GB (section 4, test A).

## Corrections to round 1

- Round 1 (06-monitoring-backup.md, item 8; 00-checklist.md, item 9.7) said: a full root disk breaks "apt, journald, SSH logins and Xray logging", so alerts are a must | Correct: with a disk that is 100 % full, key login, `sudo` and Xray keep working on both releases. The lasting damage is an update that runs out of space half way: after that all updates are dead until `dpkg --configure -a` runs. Remove what grows, no alert needed | Source: section 1, lab-tested
- Round 1 (00-checklist.md, item 5.4; 04-system-basics.md, item 5) said: the kernel's OOM killer usually picks Xray | Correct: only while nothing else runs. During the daily update the largest process is `unattended-upgrade` (about 270 MB), in a kernel update on 26.04 it is `zstd` (157 to 383 MB). On 26.04 that kill leaves a boot image that cannot start, and everything reports success | Source: section 2, lab-tested; [LP #2157789](https://lists.ubuntu.com/archives/foundations-bugs/2026-July/550157.html)
- Round 1 (03-patching-vulns.md, item 8) said: a new kernel that fails to boot is "rare" | Correct: rare in general (one boot problem in 1,911 kernel notices since 2022), but as good as certain on 26.04 with 512 MB, unless one dracut line is set | Source: sections 2, 4 and 9
- Round 1 (06-monitoring-backup.md, item 21; 00-checklist.md, item 9.24) said: `kernel.panic = 10` in a sysctl file lets the box come back after a panic | Correct: not in the case that matters. A kernel that cannot mount its disk stops before any sysctl file is read. Only `panic=10` on the kernel command line works there, and without a second file that picks the older kernel it makes an endless reboot loop | Source: section 4; `CONFIG_PANIC_TIMEOUT=0` in both kernels, verified
- Round 1 (03-patching-vulns.md, item 12) said: unattended-upgrades repairs an interrupted dpkg by itself | Topic 3 has corrected this for today's versions. Addition: version 2.14 will not change it for the daily timer, because `apt.systemd.daily` runs `apt-get check` first and stops there | Source: section 9; [developer's comment of 8 December 2026](https://lists.ubuntu.com/archives/foundations-bugs/2026-December/555620.html), script lines 384 to 387, verified
- Round 1 (03-patching-vulns.md, item 4) said: `50unattended-upgrades` is a packaged config file, so edits can trigger prompts | Correct: `ucf` looks after it, and an edit does not block the daily run. The advice (do not edit it) stays right | Source: section 3, verified
- Round 1 (07-baselines-tools.md, B8) said: set `enabled=0` in `/etc/default/apport` | Correct: that edits a packaged config file of `apport`. `systemctl disable --now apport.service` is enough | Source: section 3, verified; topic 22 notes
- Round 1 (04-system-basics.md, item 12) said: `logrotate` is installed on Debian and Ubuntu and runs daily | Correct: not on Ubuntu's minimal images and not on Debian's cloud images. On 24.04 minimal `/var/log/btmp` therefore grows for ever | Source: section 1; topics 19 and 21
- Round 1 (00-checklist.md, item 5.10) said: a journal cap is a must | Correct: the journal is capped by default (10 % of the disk, at most 4 GB). A smaller cap is nice to have | Source: section 1, lab-tested on 26.04
- Round 1 (00-checklist.md, items 5.6 and 9.13) said: check the time sync all the time | Correct: once at the end of the setup is enough. REALITY does not compare clocks (verified), a clock that runs ahead does no harm to Ubuntu's updates (lab-tested), and each reboot sets it again (own knowledge) | Source: section 5
- Round 1 (00-checklist.md, item 12.5) said: test and approve new Xray versions on the server, must | Correct for this scope: do not update Xray on the server at all. Two releases since July 2026 locked out older clients, and no test on the server shows it | Source: section 7, lab-tested

Confirmed (own knowledge or not verified in round 1):
- 03, item 6: a package is skipped only if you edited a packaged config file **and** the new version changes that file. Source: `/usr/bin/unattended-upgrade`, lines 1225 to 1336. New: how often that happens (section 3).
- 04, item 7: REALITY checks the client's clock only with `maxTimeDiff`; apt refuses a list from the future, the limit is 10 seconds. Source: REALITY `tls.go`; lab-tested.
- 04, item 5: leave `OOMScoreAdjust` for Xray at 0. Source: section 2.
- 00, item 12.2: the end dates. Source: topic 3 notes.
- 04, item 13: `/tmp`, crash files and the apt cache are cleaned by built-in jobs on the standard image. Source: section 1.

## Checklist rows

2.3 | Automatic updates that do not depend on a stamp file | must | ongoing | built-in | value for topic 3's file: `APT::Periodic::Unattended-Upgrade "always";` | verified | With `"1"` a broken stamp check stopped all updates on Ubuntu 25.10 in October 2025.
2.5 | Change packaged config files only through drop-ins | must | once | built-in | nothing (rule for the tool, list in section 3) | verified | Together with `confold`. 12 of 81 updated packages on 24.04 changed a config file in 32 months.
2.7 | Automatic reboot | must | ongoing | built-in | topic 3's file | verified | It also cures hangs, leaks and a lost network. Evidence in section 9.
5.1 | Swap file, 1 GB | must up to 1 GB of memory, rec with 2 GB | once | built-in | file and one `/etc/fstab` line | lab-tested (memory need), swap itself not tested | The kernel update needs it more than Xray does.
5.4 | Out-of-memory handling | opt | once | built-in | nothing | lab-tested | No `OOMScoreAdjust`, no earlyoom: both move the kill to the running update.
5.6 | Time sync | must | once | built-in | nothing. Check: `timedatectl show -p NTPSynchronized --value` | verified | Never set `maxTimeDiff`. Never filter outgoing traffic (26.04 needs TCP 4460).
5.10 | Journal cap | opt | once | built-in | topic 20's file | lab-tested | Bounded by default.
5.11 | Remove what grows | must on 24.04 and Debian 12, rec on 26.04 | once | built-in | 24.04, Debian 12: file `/etc/tmpfiles.d/00-no-btmp.conf`. Ubuntu standard image: command `apt-get purge -y rsyslog` | lab-tested (Ubuntu) | At the highest measured scanning rate `btmp` alone takes 4.6 GB in two months.
8.8 | Memory limit for Xray | opt | once | built-in | topic 8's or 20's value | lab-tested | No growth in a soak test. Never a regular restart.
9.7 | Disk alerts | opt | ongoing | script | nothing | lab-tested | Overkill here. SSH and Xray survive a full disk.
9.8 | Memory alerts | opt | ongoing | script | nothing | own knowledge | Overkill here.
9.13 | Alert for lost time sync | opt | ongoing | script | nothing | verified | Overkill here.
9.18 | Watch for new Xray releases on the server | opt | ongoing | script | nothing | lab-tested | Nobody would act on it. Rebuild instead.
9.24 | `kernel.panic=10` | opt | once | built-in | nothing | verified | Does not cover a broken boot image.
11.1 | One reboot inside the setup, then check all effects | must | once | script | topic 20's commands plus the two checks below | lab-tested (topics 22 and 23) | The only reboot with a witness. 120 to 180 follow without one.
12.1 | Monthly and quarterly reviews | opt | ongoing | human | nothing | own knowledge | Overkill here. Five tasks are enough (section 10).
12.2 | Rebuild by a date | must | ongoing | human | two dates, shown at the end of the setup and on the laptop | verified (end dates) | Setup day plus six months, never after the end of support.
12.5 | Approve Xray upgrades | opt | ongoing | human | nothing | lab-tested | Do not upgrade on the server.
NEW | 26.04: boot image built with little memory | **must** (harmless on big servers) | once | built-in | file `/etc/dracut.conf.d/90-low-memory.conf`: `compress_level_zstd="1"` | lab-tested, needs a live test | Before the first upgrade. Without it a kernel update can end the server in silence. Debian: see topic 19.
NEW | No cut-off boot image before a reboot | must | once | script | command: `find /boot -name 'initrd.img-*' -size -10M` prints nothing | lab-tested | Exit codes and package states do not show the fault. Ubuntu only: Debian's cloud images may be smaller.
NEW | Time limit for `apt-daily.service` | must | once | built-in | topic 20's file, `TimeoutStartSec=1h` | verified (bug reports), needs a live test | A hung download stops all updates for months.
NEW | No outside service in the server's Xray config | must | once | script | Xray config without a `dns` section | lab-tested | A dead DNS account kills every connection. The server looks healthy.
NEW | A REALITY target that will exist for years | rec | once | human | value from topic 13 | lab-tested | Target down means VPN down. It heals when the target is back.
NEW | Pin Xray, no automatic update | must | once | built-in | nothing | lab-tested | An old server accepts all newer clients. A new server refuses old ones.
NEW | Fingerprint `chrome` in the client link | rec | once | script | value in the link | lab-tested | The only one that worked in every pair of versions.
NEW | Only the swap line in `/etc/fstab`, any other line with `nofail` | must | once | script | rule for the tool | lab-tested | A wrong line without `nofail` ends in emergency mode, without SSH.
NEW | No packaged config file was changed | rec | once | script | command of section 3 (`dpkg-query … md5sum -c`) prints nothing | lab-tested | Finds edits by the provider, too.
NEW | No third-party package source | must | once | script | nothing | verified | The hung downloads that I read about came from one.
NEW | Reboot when the last boot is 30 days ago | opt | once | built-in | timer and service of section 8 | lab-tested (load test), needs a live test | Last resort. Never fires on a healthy box. `enable` without `--now` (topic 20).
NEW | Fall back to the older kernel | opt | once | built-in | two small files of section 4 | lab-tested (syntax), needs a live test | Never `panic=10` alone.
NEW | Never clone a server from a snapshot | rec | ongoing | human | one sentence in the README | lab-tested | The network file is bound to the MAC address.
NEW | One sign that updates have stopped: the kernel is older than 60 days | rec | ongoing | script | check from the laptop: build date in `uname -v` | own knowledge (limit), lab-tested (output) | No root, no file on the server, covers most silent faults.


## 1. Disk

### Takeaway
On a VPN box with the right two settings the disk never fills. The two things that can fill it are an Xray access log and, on 24.04, the file that records failed logins. A full disk does not lock you out and does not stop Xray. What it does is worse: it can stop the updates for ever.

### What grows, and what holds it back

| What | 24.04 | 26.04 | Debian 13 | Bounded by default? | Setting |
|---|---|---|---|---|---|
| systemd journal | 10 % of the disk, at most 4 GB | same | same rule | yes | optional cap: `SystemMaxUse=300M` in a drop-in |
| `auth.log`, `syslog` (rsyslog) | weekly, 4 old files, **no size limit** | same | no rsyslog by default | no | purge `rsyslog` |
| `/var/log/btmp` (failed logins) | 384 bytes for each guess with an unknown user name; monthly rotation, 1 old file. **Minimal image: no logrotate, so never rotated** | sshd no longer writes it | sshd no longer writes it (Debian 12 does) | no | one tmpfiles line, below |
| Xray access log | off without a `log` object (topic 8) | same | same | only if it is off | `"access": "none"` |
| package lists and apt cache | 214 MB + 115 MB after the first update | 170 MB + 111 MB | not measured | yes, constant | nothing |
| downloaded packages | deleted by unattended-upgrades after the installation | same | same | yes | `AutocleanInterval "7"` (topic 3) |
| old kernels | the running, the previous and the newest one stay (topic 3) | same | same | yes | nothing |
| crash files `/var/crash` | `cron.daily/apport` deletes them after 7 days; no cron on minimal | same | no apport | yes, except minimal | nothing |
| `/tmp` | on the disk, cleaned after 30 days | in memory | in memory | yes | nothing |
| snap revisions | no snap is installed | same | no snapd | yes | nothing |
| `wtmp`, `lastlog` | only real logins and boots | same | same | in practice yes | nothing |
| fail2ban database | old entries are deleted after `dbpurgeage` (one day by default) | same | same | yes | nothing |

Sources: **lab-tested** (sizes, bytes per guess, journal caps on 26.04), **verified** in the image files (`etc/logrotate.d/*`, `usr/lib/tmpfiles.d/*`, `etc/cron.daily/apport`), minimal images from topic 21. `dbpurgeage`: topic 2. Debian: topic 19, for `btmp` the changelog of Debian's openssh 1:10.0p1-2 ("Stop writing /var/log/btmp", **verified**), the rest **own knowledge**.

### Findings: how fast the login logs grow
- One guess against a key-only server writes 1 line (124 bytes) for an existing user and 2 lines (212 bytes) for an unknown one into `auth.log` — **lab-tested**, both releases.
- On 24.04 each guess with an unknown name also adds 384 bytes to `/var/log/btmp`, even when passwords are off. The code is `getpwnamallow()` in [OpenSSH 9.6 auth.c](https://raw.githubusercontent.com/openssh/openssh-portable/V_9_6_P1/auth.c) — **verified** and **lab-tested**. The 26.04 programs contain no reference to `btmp` and wrote nothing — **lab-tested**.
- How many guesses come in? Two measured rates (topics 2 and 11): about 600 a day (500 servers over four years) and about 200,000 a day (one sensor in spring 2026, up to 300,000 on the worst day).

| Guesses a day | `auth.log` a day | `btmp` a day, if all names are unknown | `btmp` after two months (standard image) | `btmp` after two years (24.04 minimal) |
|---|---|---|---|---|
| 600 | 0.1 MB | 0.2 MB | 14 MB | 170 MB |
| 200,000 | 42 MB | 77 MB | 4.6 GB | 56 GB |

The table is arithmetic from the measured sizes. The second line is the worst case. Within two months it comes close to filling a 10 GB disk.

### The two settings
1. **24.04 (and Debian 12): stop `btmp`.** File `/etc/tmpfiles.d/00-no-btmp.conf`, root:root 0644:
   ```
   L+ /var/log/btmp - - - - /run/no-btmp
   ```
   The file becomes a link to nowhere at every boot. sshd then writes nothing and says nothing. Tested on 24.04: a second boot run keeps the link, exit code 0, logrotate exit code 0. The boot run prints one line, `Duplicate line for path "/var/log/btmp", ignoring.` The name must sort before `var.conf`. Apply without a reboot: `systemd-tmpfiles --create /etc/tmpfiles.d/00-no-btmp.conf`. Undo: delete the file and the link. **lab-tested**. You lose `lastb`, which nobody reads here.
2. **Ubuntu standard images: purge rsyslog.** `apt-get purge -y rsyslog`. Everything it writes is in the journal already, and the journal has a cap. No package depends on it (`ubuntu-minimal` only recommends it), so nothing else is removed. **lab-tested** (simulation on both releases). fail2ban must then read the journal (`backend = systemd`, topic 2).

Do not add a size limit to `/etc/logrotate.d/btmp` or `/etc/logrotate.d/rsyslog`: both are packaged config files. A second rule for the same log in a new file makes logrotate report a duplicate entry (**own knowledge**).

### What a full disk does

| Program | Disk 100 % full, also for root | Evidence |
|---|---|---|
| sshd, login with a key | works, also after a restart of sshd | **lab-tested**, both releases |
| `sudo` without a password | works | **lab-tested**, both releases |
| Xray 26.11.9 | works: starts, passes traffic, also with file logs (the log files stay empty) | **lab-tested**, both releases |
| updates | see the next table | **lab-tested**, both releases |
| journal | journald stops growing when less than 15 % of the disk is free (`SystemKeepFree=`), so from then on the box runs without a log. It does not make room for others | **verified** in the manual page ([journald.conf(5)](https://manpages.ubuntu.com/manpages/noble/man5/journald.conf.5.html)), needs a live test |

ext4 keeps 5 % of the blocks for root. A normal user or a service with its own user gets "No space left on device" first, and root can still write — **lab-tested** on a fresh ext4 file system.

### A full disk and the daily updates

Method: a throw-away copy of each cloud image on a real ext4 disk image, a small local package archive that calls itself `<codename>-security`, and the two real daily scripts (`/usr/lib/apt/apt.systemd.daily update` and `install`). Both releases gave the same results. **lab-tested**

| Free space when the daily run starts | What happens | Heals when space is back? |
|---|---|---|
| 0 | both daily steps end with exit code 0, no stamp, no log line | yes, the next day |
| 10 MB, update needs 30 MB | download fails, logged | yes, the next day |
| 1,500 kB, small update | works | not needed |
| 700 kB, small update | the package is installed, the run is logged as failed | yes, the next day |
| 300 kB and 40 kB, small update | dpkg stops in the middle, its journal stays dirty (state `iU` or `iHR`) | **no**. Updates stay dead for ever, until `dpkg --configure -a` runs |

With the repair line of topic 3 (`ExecStartPre=-… dpkg --configure -a`) the next run heals the last case as well — **lab-tested**.

### A full disk during a kernel update

| Release | Free space | Result |
|---|---|---|
| 24.04 | 10, 30, 60 MB | package state `iF`, no initrd, no reboot flag |
| 24.04 | 90, 120 MB | intact |
| 26.04 | 20 to 175 MB (8 steps) | package state `iF`, no initrd, no reboot flag |

**lab-tested** with `linux-modules` and `linux-image` 6.8.0-163 and 7.0.0-56. The server is not rebooted because of the unfinished kernel, so a full disk is less dangerous than too little memory on 26.04 (section 2). But a later step can still make the unfinished kernel the default one (section 4). The repair line of topic 3 finishes it as soon as there is space.

Size of one kernel, from the package lists of today (**verified**): image, modules and boot image take about 85 MB on 24.04 and 220 MB on 26.04. The standard images also install the headers, which makes it about 200 MB and 350 MB. The default cleanup keeps two or three kernels (topic 3), so plan 1 GB for them.

### Default cap of the journal

Measured with systemd 259.9 of 26.04 on ext4 disks of different sizes (**lab-tested**):

| Disk | 8 GB | 10 GB | 20 GB | 25 GB | 40 GB | 60 GB |
|---|---|---|---|---|---|---|
| journal may use at most | 796 MB | 998 MB | 1.9 GB | 2.4 GB | 3.9 GB | 4 GB |

This is the documented rule: 10 % of the file system, at most 4 GB ([journald.conf(5)](https://manpages.ubuntu.com/manpages/noble/man5/journald.conf.5.html)). On 24.04 the program did not start in the test copy. The rule comes from its manual page there.

### Inferences
- The journal needs no cap for safety. A cap (300 MB) is still sensible: it keeps less of who connected when.
- Disk checks with alerts (round 1, 9.7) are not needed on this box. Remove the sources of growth instead.

### Gaps
- Needs a live test: journald, logind and a cron or timer run on a full disk. Fill `/` with `dd` as root on a test server, reboot, log in by key, then run `journalctl -b`, `systemctl --failed`.

## 2. Memory on a 1 GB machine

### Takeaway
Xray is not the problem. The kernel update is. On 26.04 the step that builds the boot image needs a lot of memory, and when the kernel kills it, **nothing reports an error**. The server then reboots into a kernel that cannot start. In the lab every run with 200 to 400 MB of free memory wrote such a damaged image, and a server with 512 MB never has more than that (inference). A server with 1 GB has only a small reserve. One line in a config file cures it, and 1 GB of swap is the second safety. Xray itself needs neither a memory limit nor a regular restart.

### Findings: 26.04, a kernel update without enough memory breaks the next boot
**lab-tested. This is the most important find of this note.**

- 26.04 builds the boot image (initrd) with `dracut`. It calls `zstd -15 -T0` (`/usr/bin/dracut`, line 3254) through the program `3cpio` 0.14.0. When the kernel kills `zstd` for lack of memory, `3cpio` ends with exit code 0. So `dracut`, `dpkg` and `unattended-upgrades` all report success.
- First test, the real kernel 7.0.0-56 installed with `dpkg -i` under a memory limit:

| Memory limit | Result of `dpkg -i` | Package state | Reboot flag | initrd |
|---|---|---|---|---|
| none | exit 0 | `ii` | set | 43.6 MB, intact |
| 340, 260, 200 MB | exit 0 | `ii`, `dpkg --audit` is empty | **set** | 647, 442, 180 kB: **cut off, not usable** |

- Second test, closer to life: the real `unattended-upgrade` with the real package lists installs the same kernel. It stays in memory (about 270 MB) while the boot image is built.

| Free memory for the whole run | 1 virtual CPU | 2 virtual CPUs |
|---|---|---|
| 700, 600, 500 MB | intact | intact |
| 450 MB | fails loudly: state `iF`, no reboot flag | not tested |
| 400, 350, 300, 250, 200 MB | **every time: exit 0, "All upgrades installed", reboot flag set, initrd 0 to 688 kB: not usable** | not tested |
| **with the cure below:** 400, 350 MB | intact | intact |
| **with the cure below:** 300, 250, 200 MB | intact | not tested |
| **with the cure below:** 150 MB | fails loudly: state `iF`, no reboot flag | not tested |

- Memory of the largest process: `zstd -15` with 1, 2 and 4 threads takes 157, 249 and 383 MB. With level 3 it takes 96 MB, with level 1 29 MB.
- What the lab cannot show is the failed boot itself: nothing was booted here. That such an image does not boot comes from the bug reports (next point) and from the start line of the cloud images (section 4).
- It happens in the field. [LP #2157789](https://lists.ubuntu.com/archives/foundations-bugs/2026-July/550157.html) (June to November 2026, still open for 26.04 except on the Raspberry Pi): kernel panic "VFS: Unable to mount root fs" after an update; "with 512MB of RAM, zstd level 15 will simply never work" — **verified**. The fix in `3cpio` is version 0.14.1 of 2026-11-28; 26.04 still has 0.14.0 — **verified** in the package index of today.
- 24.04 is not affected in this way. It uses `zstd -1`. It works with 90 MB; with 45 MB it fails loudly (exit 1, no reboot flag) — **lab-tested**.
- Debian 12 and 13 use the same tool as 24.04 (`initramfs-tools`), with level 9. It needs more memory, but it fails loudly. Topic 19 has the numbers and the line for it.

### The cure
File `/etc/dracut.conf.d/90-low-memory.conf`, root:root 0644, 26.04 only:
```
compress_level_zstd="1"
```
- Ubuntu ships the same line for the Raspberry Pi (package `ubuntu-raspi-settings` 26.04.3) — **verified**.
- Cost: the image grows from 43.6 to 48.6 MB. It is also built faster.
- Write the file **before** the first full upgrade, root:root 0644. Undo: delete it. It does no harm on a big server.
- Check, read-only, no root needed: `find /boot -name 'initrd.img-*' -size -10M`. Done means: no output. Healthy images have 31 MB (24.04) and 44 to 49 MB (26.04), the cut-off ones had 0 to 0.7 MB. Run it after every full upgrade and **before** the reboot. (**lab-tested**. Do not use `zstd -t` for this: on 24.04 it calls a healthy image "unsupported format", because the file starts with an uncompressed part.)
- A swap file of 1 GB gives the same step more room and is worth having anyway (topics 4 and 22). That swap alone is enough was not tested: the lab has no swap.

### Findings: what the daily run needs
- `apt-get update`: 169 MB. `apt-check` (login message): 169 MB. `unattended-upgrade --dry-run --debug`: 268 MB on 24.04, 269 MB on 26.04. Peak of the largest process, with the full default lists — **lab-tested**.
- The booted cloud images use about 300 MB when idle (topics 22 and 23, on 2 GB machines). A 1 GB machine therefore has about 600 MB for the update run. That is enough, but the reserve is small.
- Bug reports of `unattended-upgrades` using up all memory on small machines: [LP #2029120](https://lists.ubuntu.com/archives/foundations-bugs/2025-November/543808.html), [LP #1979715](https://lists.ubuntu.com/archives/foundations-bugs/2022-June/477105.html) (22.04, 2022 to 2025) — **verified** in the list archive.

### Findings: who is protected
| Unit or program | `OOMScoreAdjust` | Source |
|---|---|---|
| systemd-udevd, dm-event | -1000 | unit files, **verified** |
| dbus, snapd | -900 | unit files, **verified** |
| systemd-journald | -250 | unit file, **verified** |
| sshd, the listening process | protects itself: the program writes to `/proc/self/oom_score_adj` | string in the program of both releases, **verified**; the value -1000 is **own knowledge** |
| `ssh.service`, cron, the two apt units, Xray | nothing | **verified** |
| `user@.service` (your login session) | +100: killed first | unit file, **verified** |

So your SSH access survives. The victim is the largest process: during an update that is `unattended-upgrade` or `zstd`, otherwise Xray, which systemd starts again.

### Findings: does Xray grow over months?
- Soak test, Xray 26.11.9 with a config like Jerry's, 24 minutes: 9,829 downloads through the tunnel and 3,346 scanner-like connections to port 443 (plain HTTP, random bytes, empty connections, TLS with a normal client). No download failed. **lab-tested**

| Minute | Resident memory | Own memory | Threads | Open files |
|---|---|---|---|---|
| 0 | 33 MB | 8 MB | 9 | 9 |
| 2 | 36 MB | 11 MB | 10 | 22 |
| 6 | 38 MB | 12 MB | 10 | 20 |
| 12 | 38 MB | 12 MB | 11 | 29 |
| 24 | 38 MB | 12 MB | 11 | 22 |
| 200 s after the end | 38 MB | 12 MB | 11 | 8 |

  It grows for six minutes and then stays flat. No connection is left over. The server wrote four log lines in all this time, so scanners do not fill the journal through Xray.
- The history of [Xray-core](https://github.com/XTLS/Xray-core/commits/main/) has real leak fixes: TCP connections (February 2024, commit `cae9457`), UDP (May 2024), a timer (June 2025). All of them are in the pinned version. **verified** (commit log)
- Issue [#4586](https://github.com/XTLS/Xray-core/issues/4586) (version 25.3.6): sockets pile up until the kernel kills Xray. It is about a router with a transparent proxy for UDP, not about a server like this one. **verified**
- With two or three automatic reboots a month (topic 3) Xray never runs longer than a few weeks.

### Inferences: what to set

| Measure | Verdict | Why |
|---|---|---|
| dracut line on 26.04 | **needed** | the only failure in this section that kills the box, and it is silent |
| swap file, 1 GB, with its `/etc/fstab` line | **needed** with 1 GB or less, nice with 2 GB | the daily run needs about 270 MB on top of everything else, a kernel update more |
| `MemoryMax=` for Xray | nice | puts a ceiling on a leak or a flood. Topic 8's 512 MB is far above everything seen. After a kill systemd starts Xray again |
| `OOMScoreAdjust=` for Xray | no | a protected Xray moves the kill to the update that is just running (topic 20) |
| a regular restart (`RuntimeMaxSec=`, cron) | overkill | nothing grows, and the reboots do it anyway |
| `earlyoom`, `systemd-oomd` | overkill | they kill the largest process as well, and that is the update |

- **If Jerry can choose the server size: 1 GB is the minimum for 26.04.** With 512 MB take 24.04 or Debian 13 (topic 19), and still add swap.
- An attacker can read in the code that the box has little memory. To use it he needs a way to make Xray grow from outside. The scanner-like connections of the soak test did not do that.

### Gaps
- Live test A in section 4 (26.04, 1 GB, no swap, real kernel update) is the test that matters. Here the memory was limited with a control group. A real small machine may behave a little better or worse.
- Not tested: many users at once, large UDP traffic, an uptime of weeks, swap.

## 3. Updates that stop without notice

### Takeaway
Topic 3's files close most silent gaps. Three things remain. (1) A download that hangs stops all updates for ever: one systemd line. (2) A clock that runs behind: section 5. (3) An edited config file: it blocks its package only if a later version changes that same file. This happened to 12 of 81 updated packages in 32 months. But then it is for ever. The cure is topic 3's `confold` line, plus drop-ins instead of edits.

### Findings: all the ways updates stop, in one table

| Cause | Silent? | Heals by itself? | What prevents it |
|---|---|---|---|
| dpkg was interrupted (power, disk full, kill) | yes | no | topic 3's repair drop-in |
| `apt-get update` hangs | yes | no, not even after days | `TimeoutStartSec=1h` for `apt-daily.service` (below) |
| `unattended-upgrade` itself hangs or loops | yes | only at the next reboot, and nothing causes one | second drop-in of topic 20, section 11. The 30-day reboot timer (section 8) helps too, but on 26.04 not when dpkg itself hangs |
| an edited config file | yes, the run counts as a success | no | `--force-confold`, never edit packaged files |
| dead mirror, DNS or network | yes by default | yes, when it is back | `APT::Update::Error-Mode "any"` makes it visible (topic 3) |
| clock behind | one error line in the journal | yes, when the clock is right | time sync (section 5) |
| the "once a day" stamp cannot be read | yes | no | `"always"` instead of `"1"` (below) |
| held package, dependency from a source that is not allowed | yes, counts as a success | only when the cause goes | never hold a package; topic 3's check |
| phased updates | no problem | yes | security updates are never phased (topic 3) |
| end of support | yes, everything stays green | no | the date (topic 3, section 7) |

### Findings: a hung download (new)
- `apt-daily.service` and `apt-daily-upgrade.service` have no time limit, and the second one waits for the first (`After=`). So one hung refresh stops the installation as well (unit files of the 24.04 image, **verified**).
- LP #2109495, "can (and regularly does) pause mid-update indefinitely with no error or feedback" (open). [October 2025](https://lists.ubuntu.com/archives/foundations-bugs/2025-October/542917.html): "Today we found a server stuck in this state -- again, from a non-Ubuntu HTTPS source". `Acquire::http::Timeout` did not help one reporter. [A 300 s limit in a drop-in did](https://lists.ubuntu.com/archives/foundations-bugs/2026-April/547653.html). **verified**
- The line, and what to do for the second unit, is in topic 20, section 11. It is needed. The hung downloads that I read about came from extra sources over HTTPS, so a box with only the standard sources is less at risk (inference). It is not free of risk: see the last point.
- A second kind: `unattended-upgrade` itself hangs. LP #2063094: [24.04, it runs for ever with 100 % CPU](https://lists.ubuntu.com/archives/foundations-bugs/2024-April/514479.html). LP #2147201: [a 24.04 VPS with the standard sources, after a name lookup for `esm.ubuntu.com` had failed; the whole server was stuck for four hours and had to be switched off](https://lists.ubuntu.com/archives/foundations-bugs/2026-April/547326.html). In September 2026 the maintainers [could not yet say where it blocked](https://lists.ubuntu.com/archives/foundations-bugs/2026-September/552900.html). **verified** (reports only, no cause known)

### Findings: the "once a day" stamp
- Before each step `apt.systemd.daily` asks whether the last run was long enough ago (`check_stamp()`). In October 2025 this broke on Ubuntu 25.10: the new `date` program gave today's date for every file. So the last run was always "today", and **automatic updates did not run at all**. The machines could not even fetch the correction by themselves. Users had to run apt once by hand. ([report](https://lists.ubuntu.com/archives/foundations-bugs/2025-October/543210.html), [Ubuntu's note](https://discourse.ubuntu.com/t/enabling-updates-on-ubuntu-25-10-systems/70773)) **verified**
- With the value `"always"` the function returns before it touches the stamp (`/usr/lib/apt/apt.systemd.daily`, line 87, both releases, **verified**). The timer fires once a day anyway, so `"always"` costs nothing.
- **Suggestion for topic 3's file:** `APT::Periodic::Unattended-Upgrade "always";` instead of `"1"`. A server with that value would not have been hit.

### Findings: an edited config file. Does it block updates for ever?
Yes, but only under two conditions at the same time. From `conffile_prompt()` in `/usr/bin/unattended-upgrade`, lines 1225 to 1324 on 24.04 (**verified**):
1. the file on the disk differs from the packaged one, **and**
2. the new version of the package brings a changed version of that file.

From then on that package is skipped every day, and later versions as well. With `--force-confold` or `--force-confnew` in `DPkg::Options` the check is not made and the package is installed (lines 1327 to 1336, **verified**; topic 3 tested it).

**How often do packages change such a file?** I compared the packages of today's images with those of release day (**verified**, computed from the `.deb` files):

| | 24.04, 32 months | 26.04, 8 months |
|---|---|---|
| packages with config files | 111 | 112 |
| of these updated since the release | 81 | 58 |
| of these with a changed config file | 12 | 7 |
| files among them that guides like to edit | `/etc/issue.net`, `/etc/needrestart/needrestart.conf`, `/etc/cloud/cloud.cfg` | `/etc/issue.net`, `/etc/systemd/resolved.conf`, `/etc/update-manager/release-upgrades` |

None of them was in `openssh-server`, `sudo`, `ufw` or `systemd`.

**Never edit these in place. Use the file on the right.** (lists from `/var/lib/dpkg/status` of both images, **verified**)

| Packaged config file | Package that would be blocked | Write this instead |
|---|---|---|
| `/etc/sudoers` | sudo (26.04: `sudo-common`) | `/etc/sudoers.d/<name>` |
| `/etc/pam.d/*`, `/etc/security/*.conf`, `/etc/login.defs` | openssh-server, sudo, libpam-*, passwd | nothing: leave PAM alone on this box. Limits: `/etc/security/limits.d/` |
| `/etc/ssh/ssh_config`, `/etc/ssh/moduli`, `/etc/default/ssh` | openssh-client, openssh-server | `/etc/ssh/ssh_config.d/`, `sshd_config.d/`; leave `moduli` alone (topic 1) |
| `/etc/sysctl.conf`, the packaged files in `/etc/sysctl.d/` | procps, systemd | own file in `/etc/sysctl.d/` |
| `/etc/systemd/journald.conf`, `logind.conf`, `resolved.conf`, `timesyncd.conf` | **systemd**, systemd-resolved, systemd-timesyncd | `/etc/systemd/<name>.conf.d/<file>.conf` |
| `/etc/default/ufw`, `/etc/ufw/sysctl.conf` | ufw | own sysctl file. The usual commands (`ufw default deny incoming`, `allow`, `logging off`) do not change a packaged file (**lab-tested**, both releases) |
| `/etc/logrotate.conf`, `/etc/logrotate.d/*`, `/etc/rsyslog.conf` | logrotate, rsyslog, ufw, dpkg, apt | remove the source of the log instead (section 1) |
| `/etc/default/apport`, `/etc/default/motd-news`, `/etc/update-motd.d/*` | apport, motd-news-config, base-files | disable the unit; leave the login text alone |
| `/etc/needrestart/needrestart.conf` | needrestart | `/etc/needrestart/conf.d/<name>.conf` |
| `/etc/cloud/cloud.cfg` | cloud-init | `/etc/cloud/cloud.cfg.d/` or the switch-off file (topic 5) |
| `/etc/issue`, `/etc/issue.net` | **base-files** | own banner file, named in the `sshd_config.d` drop-in |
| packaged files in `/etc/apt/apt.conf.d/` | apt, update-notifier-common | own file with a higher number |
| `/etc/fail2ban/*.conf` | fail2ban | `jail.d/*.local` (topic 2) |

- Not in this list, because another program (`ucf`) looks after them and an edit does not block the daily run: `/etc/ssh/sshd_config`, `20auto-upgrades`, `50unattended-upgrades`, the ufw rule files, on 26.04 the chrony files (package scripts, **verified**). A question can still come up when you upgrade by hand. So drop-ins are better here too.
- Read-only check: `dpkg-query -W -f='${Conffiles}\n' | awk 'NF==2{print $2"  "$1}' | md5sum -c --quiet 2>/dev/null`. Run it as root. Done means: no output. It names every packaged config file that differs from its package. (**lab-tested**: silent on both fresh images, about 700 files; after an edit of `/etc/issue.net` and `journald.conf` it named exactly these two)

### Findings: keys, dates and mirrors
- **Ubuntu's archive keys have no expiry date** (three keys, from 2012 and 2018; `gpg --show-keys` on both images, **verified**). They cannot stop your updates.
- **Debian's keys expire long after the release does**: the security key of 13 in March 2035, that of 12 in January 2031 (package `debian-archive-keyring` 2025.1, **verified**). New keys arrive through normal updates.
- **Ubuntu's lists never expire either**: there is no `Valid-Until` line. A mirror that stops being refreshed looks healthy for ever (topic 3). All LTS releases since 14.04 are still on the main server, and those from 16.04 on were signed on 21 December 2026 (`archive.ubuntu.com/ubuntu/dists/`, **verified**). So a forgotten Ubuntu box never sees an error.
- **Mirrors:** 609 of the 610 official mirrors were "up to date" today ([list](https://launchpad.net/ubuntu/+archivemirrors), **verified**). Mirrors of hosting companies that are not in the list are not watched by anybody.
- The security pocket comes from `security.ubuntu.com` on the standard image, the rest from `archive.ubuntu.com` or a mirror (topics 21 and 23). **Keep it that way**, whatever mirror the provider sets for the rest. Then a dead provider mirror cannot stop security updates.
- **Debian moves old releases away.** Debian 10 went to `archive.debian.org` on [29 March 2024](https://micronews.debian.org/2024/1711750968.html) (**verified**), about three months before its LTS ended (**own knowledge**). On that day the refresh starts to fail, with an error that nobody reads.
- Extra sources (Docker, Caddy, a VPN repository) are the weak ones: their keys expire, change, or no longer meet the rules of a newer apt. A box with only the standard sources has none of these problems. Verdict: **add no third-party source.**

### Inferences
- An attacker who wants to stop your updates must sit between the server and the archive. He can hold back new lists on Ubuntu without a trace, because nothing has an expiry date. This is an argument for `https` sources, a small one (topic 3).
- The table shows a pattern: almost nothing here is loud. One check from outside covers most rows: "is the running kernel older than 60 days?" (`uname -v` prints the build date). It needs no root and no file on the server.

### Gaps
- Live test: on a test server let `apt-get update` hang (a source line that points to a port which accepts and never answers), start `apt-daily.service` with `TimeoutStartSec=60`, look at `systemctl status` and at the next run.
- How long Debian signs a list after the end of LTS was not checked.

## 4. Reboots

### Takeaway
A reboot is the moment when hidden damage shows. Three things can keep the box from coming back: a boot image that is cut off (26.04 with little memory, section 2), a file system line in `/etc/fstab` that is wrong, and a kernel that does not start. The first is cured by one line. The second is avoided by writing no such line. The third is rare on a virtual server. Nothing on Ubuntu goes back to the older kernel by itself.

### Findings: what is lost at a reboot

| You did only this | After the reboot | Where it belongs |
|---|---|---|
| `sysctl -w` | old value | file in `/etc/sysctl.d/` (topic 20, section 11) |
| `modprobe` | module gone, and the sysctl keys that need it are not set | `/etc/modules-load.d/` (topic 20) |
| `swapon` | no swap | one line in `/etc/fstab` |
| `mount -o remount,…` | old options (**lab-tested**, topic 22) | `/etc/fstab` |
| `iptables` or `nft` rule by hand | gone | the firewall's own files (topic 2) |
| `systemctl start` without `enable` | service missing | `systemctl enable` |
| rollback timer made with `systemd-run` | gone | cancel it before the reboot (topics 20 and 23) |
| file in `/run`, on 26.04 also in `/tmp` | gone | any other folder |

The booted lab machines kept everything that was written into these files (topics 22 and 23). So one check after the first reboot is enough. It is the only moment when you are still there.

### Findings: `/etc/fstab`, which mistake is fatal
I gave the program that reads this file at boot (`systemd-fstab-generator`) different lines and looked at the units it writes. **lab-tested** on 24.04 and 26.04, except where noted.

| Line | Effect at boot |
|---|---|
| `/swapfile none swap sw 0 0`, file missing or broken | the boot goes on without swap: `sysinit.target` only *wants* `swap.target`. (Seen on 24.04. The 26.04 program skips swap lines in a container, and my test copy counts as one. A booted 26.04 machine used its swap after the reboot, topic 23) |
| a disk or a tmpfs (`/data`, `/tmp`) **without** `nofail`, device missing or option misspelled | `local-fs.target` *requires* it and has `OnFailure=emergency.target`: **no network, no SSH, only the console** |
| the same **with** `nofail` | the boot goes on |
| `/dev/shm` with a misspelled option | the boot goes on: no mount unit is made for it. `systemd-remount-fs.service` applies the options and ends as failed (the second half is **own knowledge**) |
| a line with too few fields | ignored, one message |

Rule: a setup tool writes at most the swap line. If it must write a file system line, it adds `nofail`. Test after every change, read-only: `findmnt --verify` must end with 0 (topics 22 and 23 saw 0 with 2 warnings on the untouched images).

### Findings: a new kernel that does not start

**How often?**
- Ubuntu published 1,911 kernel security notices from 2022 to today. Five were followed by a "regression" notice, none since 2024. Only one of the five was about booting: virtual machines with AMD memory encryption on 18.04 and 20.04 ([USN-5210-2](https://lists.ubuntu.com/archives/ubuntu-security-announce/2022-January/006346.html), January 2022). **verified** (own count of the subject lines of 60 monthly lists; section 9 has the method).
- The bug list of Ubuntu's base packages got 79 new reports with a title like "does not boot" in five years. I read the titles: almost all are desktops, dual boot, installers, or drivers built with DKMS. **verified** (own count)
- Two causes apply to a server without own drivers. Both are about the boot image, not about the kernel: too little memory (section 2) and an unfinished kernel package (next point).

**An unfinished kernel becomes the default one (new).**
- If the installation of a kernel stops half way (disk full, memory on 24.04, a failing driver build), the kernel file is in `/boot`, but its boot image is not. At first this is harmless. But the next step that rewrites the GRUB menu, for example the removal of an old kernel, makes the unfinished kernel the first entry. LP #2141741 (2026, open): ["making hundreds of client machines unbootable"](https://lists.ubuntu.com/archives/foundations-bugs/2026-September/551905.html), [cause and proposed fix for 24.04](https://lists.ubuntu.com/archives/foundations-bugs/2026-October/553626.html), [the same on 26.04](https://lists.ubuntu.com/archives/foundations-bugs/2026-November/554074.html). The GRUB packages of today (2.12-1ubuntu7.3 and 2.14-2ubuntu2.1) do not have the fix. **verified**
- I repeated it with the real menu scripts of both releases: the unfinished kernel becomes entry 0, without an `initrd` line and with `root=/dev/vda1`. **lab-tested**
- On a normal KVM server that kernel can probably still start, because the drivers for virtio disks and ext4 are built in (`CONFIG_VIRTIO_BLK=y`, `CONFIG_SCSI_VIRTIO=y`, `CONFIG_EXT4_FS=y`, both releases, **verified** in the kernel packages). With NVMe, Hyper-V or VMware disks (`=m`) it cannot. A cut-off boot image is worse: its entry says `root=LABEL=cloudimg-rootfs`, and only a working boot image understands that.
- Cure: the repair line of topic 3 (`dpkg --configure -a` before each daily run) finishes the kernel the next day. This is one more reason for that line.

**Does anything fall back by itself?** No. **verified** in the GRUB packages of both releases:
- GRUB sets the mark `recordfail=1` before it starts a kernel, and a service removes the mark after a good boot (`grub-common.service`, on 26.04 `grub2-common.service`). The mark changes only the waiting time of the menu, not the kernel. The cloud images set both waiting times to 0.
- The other mechanism (`initrdfail`, `grub-initrd-fallback.service`) is only for images that start without a boot image. The lab machines do not (`root=LABEL=…` on the kernel line, topics 22 and 23).
- A kernel that cannot find its disk stops and stays there: `CONFIG_PANIC_TIMEOUT=0`. Round 1's `kernel.panic=10` in `/etc/sysctl.d` does not help here. That file is read much later in the boot. Only `panic=10` on the kernel command line works this early.

**You could build the fallback with two small files (needs a live test).**
```
# /etc/default/grub.d/90-<tool>.cfg      then run: update-grub
GRUB_CMDLINE_LINUX_DEFAULT="$GRUB_CMDLINE_LINUX_DEFAULT panic=10 fsck.repair=yes"

# /boot/grub/custom.cfg                  GRUB's own hook for local settings, read at the end of the menu
if [ "${recordfail}" = 1 ]; then
  set default="1>2"
fi
```
- What it should do: the new kernel fails, the machine restarts after 10 seconds, GRUB sees the mark and starts entry `1>2`, which is the older kernel. After the good boot the mark is removed. The next reboot tries the new kernel once more.
- `fsck.repair=yes` lets the boot repair a damaged file system instead of waiting for a person. Without it the boot image of 24.04 stops with "requires a manual fsck" (`scripts/functions`, line 949, **verified**).
- Checked here: both files pass GRUB's own syntax check, and `1>2` is the normal entry of the older kernel in the generated menu of both releases (**lab-tested**). Not checked: a real failed boot.
- Never set `panic=10` alone. Without the second file it turns a server that hangs into a server that restarts for ever.
- Verdict: nice to have, and only after the live test. On this box "rebuild it" is the honest alternative.

### Findings: reboot loops
- The flag `/run/reboot-required` lives in memory, so it is gone after the reboot (**lab-tested**, topics 22 and 23). Automatic reboots cannot loop.
- Loops come from settings that you add: `StartLimitAction=reboot`, `FailureAction=reboot` (topic 20: never), or `panic=` without a fallback.

### Inferences
- With two or three automatic reboots a month (topic 3) a setting that is lost at reboot is lost within weeks. The first reboot belongs into the setup itself, while the admin is there.
- After five years the box has rebooted 120 to 180 times without a witness. That is why the boot is worth more care than the running system.

### Gaps
- **Live test A, the most important one.** 26.04 with 1 GB memory, no swap, 1 virtual CPU, topic 3's files, first with, then without the dracut line. Install the image of last month, start `apt-daily-upgrade.service`, let it reboot by itself. Expected: comes back with the line. Without it: `find /boot -name 'initrd.img-*' -size -10M` tells before the reboot whether the image is whole. Repeat with 512 MB.
- **Live test B.** On a test server cut a boot image off (`truncate -s 500k /boot/initrd.img-<newest>`), reboot, watch the console. Without the two files: the kernel stops. With them: the older kernel is running after about a minute (`uname -r`), and `grub-editenv list` is empty.
- **Live test C.** Remove the boot image of the newest kernel, run `update-grub`, reboot on a KVM server with a virtio disk. Expected: it boots without the image.

## 5. Time

### Takeaway
A wrong clock does not stop Xray. It can stop the updates, but only when the clock runs **behind**. Both Ubuntu releases set the clock by themselves. Check it once on the day of setup, then forget it.

### Findings: who compares clocks, and how much error is allowed

| Part | What it compares | Allowed error | Evidence |
|---|---|---|---|
| REALITY | the client's time against the server's | **none is checked** unless you set `maxTimeDiff`. The default 0 means "no limit" | **verified**: [`tls.go`](https://raw.githubusercontent.com/XTLS/REALITY/4bb46b2afd8b/tls.go), line 274, at the commit that v26.11.9 and v26.12.22 use, documentation "Optional" |
| VLESS Encryption | only its own clock, for the life of its tickets | no limit | **verified**: `proxy/vless/encryption/client.go` and `server.go` of v26.11.9 |
| websites inside the tunnel | the clock of your phone or PC | – | **own knowledge** |
| `apt-get update` | the date of the archive's list against the server's clock | the server may be **10 seconds behind** the list, not more. Ahead: no limit on Ubuntu | **lab-tested**, both releases |
| HTTPS from the server (a DNS-over-HTTPS entry in the Xray config, downloads) | the validity dates of the certificate | days to weeks | **own knowledge** |
| SSH keys, sudo, ufw | nothing | – | **own knowledge** |

- What apt says: `E: Release file for … is not valid yet (invalid for another 5h 59min 50s). Updates for this repository will not be applied.`, exit code 100. Nobody reads it on this box. With the list 8 seconds in the future it works, with 60 seconds it does not (**lab-tested**). The limit is `Acquire::Max-FutureTime`, default 10 (`debmetaindex.cc`, line 600 in apt 3.2.2, **verified**).
- Ubuntu writes new lists several times a day: today the lists were dated 12:06 and 14:03 UTC (**verified**). So a clock that is a day behind stops every update. A clock that is only minutes behind rarely matters.
- Do not raise `Acquire::Max-FutureTime`. A clock that is hours wrong needs a cure, not a tolerance.

### Findings: can time sync fail for years?
- 24.04 uses `systemd-timesyncd` with `ntp.ubuntu.com` (UDP 123). 26.04 uses `chrony` with five Ubuntu pools, **all of them with signed time (NTS)**, which needs outgoing TCP 4460 and UDP 123. There is no plain fallback, except servers that the provider hands out by DHCP (`/etc/chrony/sources.d/ubuntu-ntp-pools.sources` and `sourcedir /run/chrony-dhcp` in `chrony.conf`, **verified**). If your own outgoing filter or the provider blocks TCP 4460, 26.04 may have no time source at all.
- The usual trap of signed time (the clock is too wrong to accept the certificate) is solved: one pool uses its own certificate, valid from 1970 to 2100 (`nts-bootstrap-ubuntu.crt`, **verified**).
- A virtual server on KVM reads the time from its host at every boot. With two or three reboots a month the error stays at seconds, even with no time sync at all (**own knowledge**, needs a live test).
- chrony jumps only in its first three measurements (`makestep 1 3`, **verified**). A later big error, for example after a migration, is worked off slowly. It still heals (**own knowledge**).

### Inferences
- Verdict: built-in, nothing to generate. **Do not set `maxTimeDiff`**: it turns a harmless clock error, also one on your phone, into a dead VPN.
- **Do not filter outgoing traffic** (topic 2). It is the only likely way to kill the time sync of 26.04.
- Check once, read-only: `timedatectl show -p NTPSynchronized --value` prints `yes`.

### Gaps
- Live test: 26.04 with outgoing TCP 4460 blocked, one reboot, then `chronyc -n sources` and the clock error after a week.

## 6. Things that expire or change under the server

### Takeaway
Nothing on a well-built box expires, if you leave out four things: password ageing, certificates, tokens, and outside services in the Xray config. The last one is the real risk. When a DNS service or the REALITY target disappears, the VPN is dead, and every check on the server stays green.

### Findings: the list

| What | When it bites | What you see on the server | Heals by itself? | What to do |
|---|---|---|---|---|
| **DNS service named in the Xray config** | the service, plan or account ends | nothing: `active`, port 443 open | no | name no outside service |
| **REALITY target** | the site goes away, or blocks the server | nothing | yes, when it is back | choose a site that will exist for years (topic 13) |
| Password with ageing | day 365 after a rule like `PASS_MAX_DAYS 365` | key login refused: `Password change required but no TTY available` (topic 1, lab-tested) | no | never set ageing. `chage -M 99999 <admin>` |
| SSH keys, REALITY keys, VLESS Encryption keys, client IDs | never | – | – | nothing |
| SSH certificates, TLS certificates | on their end date | – | only with a renewal job | do not use any. REALITY needs none |
| API or alert tokens on the server | when they are revoked | – | no | none on the box |
| New MAC address (restore or migration to another machine) | next boot | **no network**, console only | no, when cloud-init is off | see below |
| New instance ID with cloud-init on (snapshot becomes a new server) | first boot | new host keys, root unlocked | no | cloud-init off (topic 5) |
| Renamed network card | – | nothing: the network file is bound to the MAC address | yes | nothing |
| New IPv6 prefix, other address by DHCP | when the provider changes it | the box takes it by itself | yes, with DHCP or router messages | listen on all addresses. Never write the server's own address into its config |
| The server's address gets blocked | any day | nothing | no | rebuild with a new address |
| Bill, card, price, end of the product | any day | server gone | no | read the provider's mails |

### Findings: outside services in the Xray config (new)
Jerry V1 sends all name lookups of the server to one NextDNS account (README, lines 149 to 156: `https+local://` and `quic+local://`, and `domainStrategy: ForceIPv4v6` for outgoing traffic). I tested the same form offline with v26.11.9. **lab-tested**

| `dns` in the config | DNS service refuses | DNS service never answers |
|---|---|---|
| only the outside service | **every site fails** (no answer in 30 s) | **every site fails** |
| the same plus `"localhost"` as the last entry | works, but 8 s for **each** connection | works, but 16 s for each connection |
| no `dns` section, or no `domainStrategy` | works, 5 ms | works, 5 ms |

- Traffic to a bare address still works in all cases. But with `sniffing` on, as in Jerry's config, almost all real traffic carries a name.
- So one closed account, one ended free plan or one outage kills the VPN, and nobody can see it on the server.
- **For a forgotten box: leave the `dns` section out** and let the system resolver do it. It takes the provider's servers from DHCP and follows changes. If the blocklist of the DNS service is wanted, say in the setup that the VPN now depends on that account.
- Check from outside: open one website through the tunnel. No check on the server replaces this.

**The REALITY target.** I stopped the target while server and client were running: every new connection failed after 2 seconds. I started it again: everything worked at once, without a restart. **lab-tested** So the target is a second place where somebody else can switch your VPN off. A target near the server and a big stable site are two different wishes. For a forgotten box the stable one counts more.

### Findings: network card and restore
- cloud-init writes a network file that is bound to the card's MAC address. `netplan generate` makes `PermanentMACAddress=…` out of it on both releases (**lab-tested**). On a machine with another MAC no file matches, so the network stays down.
- With cloud-init on, the file is written again for a new instance. With cloud-init off (topic 5) it is not. Rule: **a snapshot is for the same server only.** Before a snapshot becomes a new server, delete `/etc/cloud/cloud-init.disabled`. For Jerry: do not clone, run the setup again.
- A restore onto the same server keeps the MAC at the large providers (**own knowledge**). It brings back the old state of the packages, and the daily updates fix that within a day or two. It also brings back the old `/var/lib/apt` stamps, which does no harm.

### Findings: provider features that write into the server
- The official Ubuntu images have no `qemu-guest-agent` (topic 21). Some providers add it to their own images. With it the provider can set passwords and run commands as root. Password resets at Hetzner need it, those at Akamai and OVH work on the stopped disk (topic 5).
- Verdict: leave it. The provider owns the disk and the memory anyway. Removing the agent takes away your way back in, and gives no protection against the provider.

### Inferences
- Statement 1 of the author: an account ID of a DNS service on every server is also a mark that connects all servers of one user, and the service sees every name you look up. The outage risk is a second reason to drop it.
- The pattern of this section: **everything outside the server is a date you do not control.** The best config for a forgotten box names nobody but the REALITY target.

### Gaps
- Live test: with a real target, point the server's `/etc/hosts` for the target name to `192.0.2.1`, restart Xray, connect. Expected: no connection, no line in the journal at level `warning`.
- What happens when the target changes its TLS settings (other key exchange) was not tested. That is topic 13's question.

## 7. Ageing software: Xray

### Takeaway
A forgotten Xray server keeps working with new clients for years. An updated one can lock its users out over night, and no check on the server notices it. So leave the server's Xray alone, and rebuild the box by a date. Security bugs in the old binary are the price. So far topic 24 knows of none that hits this setup.

### Findings: does an old server work with a new client, and the other way round?
Method: ten official releases, checksums verified, in a network without internet. One server config as guides wrote it in January 2024 (VLESS, REALITY, Vision, raw TCP), one client config of the same age (or its flat form where the version needs it), fingerprint `chrome`. Each cell is one real download through the tunnel. **lab-tested**

| Server \ client | 1.8.7 (Jan 2024) | 1.8.24 | 24.12.31 | 25.6.8 | 25.12.8 | 26.3.27 | 26.7.11 | 26.9.30 | 26.11.9 | 26.12.22 (today) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.8.7, 1.8.24, 24.12.31, 25.6.8, 25.12.8, 26.3.27 (six rows, all the same) | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| 26.7.11 | **no** | **no** | **no** | **no** | **no** | ok | ok | ok | ok | ok |
| 26.9.30, 26.11.9, 26.12.22 (three rows, all the same) | **no** | **no** | **no** | ok | ok | ok | ok | ok | ok | ok |

- **An old server accepts every newer client.** The server of January 2024 works with the client of today.
- **An updated server refuses older clients.** The server treats them as strangers and hands them to the REALITY target. The user sees a dead connection.
- Reason 1: v26.7.11 and v26.7.28 set `minClientVer` to 26.3.27 when the config is silent ([commit af7eb68](https://github.com/XTLS/Xray-core/commit/af7eb68), withdrawn in v26.9.9). The config test of v26.7.28 prints a warning about it and still ends with 0.
- Reason 2: from v26.9.9 on the REALITY library refuses a client that offers X25519 without the newer key exchange X25519MLKEM768 in front of it (REALITY `tls.go`: [line 234 at the commit of v26.9.9](https://raw.githubusercontent.com/XTLS/REALITY/8cdf7bf9c7f0/tls.go), [line 235 at the commit of v26.11.9 and v26.12.22](https://raw.githubusercontent.com/XTLS/REALITY/4bb46b2afd8b/tls.go)). Clients up to 25.4.30 do not send it, 25.6.8 does. **verified** and **lab-tested**

**The fingerprint in the client link ages too.** Same test, other `fingerprint` values. **lab-tested**

| Server / client | works | fails |
|---|---|---|
| 26.3.27 / 26.11.9 | chrome, firefox, safari, ios, edge, qq, random, randomized | android, 360, unsafe |
| 26.11.9 / 26.11.9 | chrome, firefox, safari, random | ios, android, edge, 360, qq, randomized, unsafe |
| 26.12.22 / 26.12.22 | chrome, firefox, safari, random, randomized | ios, android, edge, 360, qq, unsafe |
| 26.11.9 / 25.6.8 | chrome | all others (random values: one run only) |

`chrome` worked in every pair that works at all. A generated link should use it.

**The server config ages well.** The config of January 2024 passes `run -test` on all ten versions, today with one deprecation warning (`blackhole`). A config like Jerry V1's passes on six versions from 25.12.8 to today's, with a warning for `finalRules` (now `firewall`). Client configs age faster: today's release refuses the nested `vnext` form, and releases up to 25.6.8 refuse the flat form that replaces it. **lab-tested**

### Findings: would an automatic update with a config test have been safe?
No. Take the usual steps: `run -test`, restart, `systemctl is-active`, listener on 443, roll back if one fails. With v26.7.11 and v26.9.9 **all four steps pass**, and older clients are locked out (**lab-tested**: test exit code 0, the process stays up and listens, the handshake is refused. `systemctl` itself was not part of the test). Only a test with the user's real client version would see it, and the server does not know that version. In addition three releases of October 2026 were pulled again (topic 24).

### Findings: breaking changes from 2024 until today
First release that contains the commit, from the history of [Xray-core](https://github.com/XTLS/Xray-core/commits/main/). **verified**. The project published 81 numbered releases in these three years (30, 25 and 26), so about one every two weeks.

| Release | Change | Hits a VLESS + REALITY + raw TCP box? |
|---|---|---|
| v24.9.7, v24.9.19 | global `transport`, QUIC, DomainSocket and old inbound and outbound names removed | no |
| v24.10.31, v24.12.15 | `gun` name and the HTTP transport removed | no |
| v25.5.16 | REALITY: ChaCha20-Poly1305 for the session ID removed | only very unusual clients |
| v25.8.29 | routing: `domainMatcher` and `type` removed | no error for an old config in the lab |
| v25.12.1 | a REALITY short ID that is too long is an error | only a wrong config |
| v26.1.18 | warnings for VMess, Shadowsocks, Trojan and VLESS without flow | no |
| v26.4.15, v26.5.3 | `freedom` blocks private addresses by default, `finalRules` | behaviour change, good for you |
| v26.6.22 | old TLS fields removed; `trustedXForwardedFor` required for XHTTP, WebSocket, gRPC | no |
| **v26.7.11** | default `minClientVer` 26.3.27; unencrypted VLESS and Trojan refused on the internet | **yes: locks out clients** |
| **v26.9.9** | REALITY needs the ML-KEM key exchange | **yes: locks out clients** |
| v26.10.31 | Multipath TCP off by default | no |
| v26.11.9 | new default fingerprint | client side |
| v26.12.22 | `finalRules` → `firewall`; nested `vnext` and `servers` removed | client configs and templates |

### Findings: what a pinned binary misses
- Go puts its own library into every program, so system updates never reach it. Go had security releases on 12 days in 2026 (topic 11). A binary that is two years old misses all of them.
- Topic 24 looked at the known hole in a library of v26.11.9 (CVE-2026-116591) and found that this setup does not reach the code. That is a snapshot of today, not a promise for 2028.
- The sandbox of topic 8 limits what a hole in Xray is worth: no root, no write access, no new privileges.

### Inferences: which is the lower risk?

| | Never update | Update by itself, with test and rollback |
|---|---|---|
| Keeps old and new clients working | yes, for three years in the lab | no, two cuts in the last six months |
| Security fixes for Xray and Go | none until you rebuild | yes |
| New trust | none | every future release of the project, with no human in between |
| Easy to recognise | the version grows old, and behaviour that newer servers have changed may show it (not tested) | behaves like the current release |
| Fails | slowly and on a date you chose | at any time, without a sign on the server |

- **Lower risk for a forgotten box: pin the version, sandbox it (topic 8), rebuild by a date (topic 24 suggests six months).** An automatic update is the better choice only if a remote hole in Xray itself becomes known. Then the box should be rebuilt that day, and the only one who can do that is the admin.
- Say it to the user in one sentence: "Update the apps on your phone and PC as you like. Never update Xray on the server by hand, rebuild it instead."
- A client app that is **older** than the server is the case that breaks. So a tool must not install the newest release blindly. A release that is 6 to 8 weeks old does not remove the problem, but by then most client apps have caught up (inference).
- An attacker learns nothing from a pinned version in public code that he cannot learn from the code itself. But a constant pin makes all Jerry servers of one release behave the same (topic 24).

### Gaps
- Only the `xray` program was used as a client. Phone apps carry their own copy, sometimes an old one or another core (sing-box, mihomo). Which app has which version is topic 13's or 14's question. **Not checked here.**
- What else on a box from today breaks in 2028 cannot be tested. The three years in the table are the best hint.

## 8. Service failures that nobody sees

### Takeaway
Topic 20 has the rule for Xray: never let systemd give up (`StartLimitIntervalSec=0`). For everything else a reboot is the general cure, and kernel updates bring two or three reboots a month. If a box has been up for more than 30 days, something in that chain is broken. One small timer can use this as the signal and as the cure at the same time.

### Findings

| Failure | How you would notice | Heals at the next reboot? |
|---|---|---|
| Xray reached the start limit | not at all (topic 8, lab-tested) | yes, but the drop-in avoids it |
| Xray ends with exit code 23 (broken config) | not at all | no. Only a bad edit or update can cause it. The pinned version avoids it |
| Xray runs but does not answer | only through the tunnel | often |
| `ssh.socket` failed after five failed starts of sshd | you cannot log in (topic 22, lab-tested) | yes, if the config is good |
| the daily job hangs | not at all | yes |
| a timer was never enabled, or was masked by an image or a guide | `systemctl is-enabled apt-daily.timer apt-daily-upgrade.timer` | no |
| the journal is full | cannot happen: it deletes its own old files at the cap (section 1) | – |

- `systemctl is-system-running` on healthy machines: `running` after the reboot on 24.04 and 26.04 (**lab-tested**, topics 22 and 23). Before the reboot 26.04 said `degraded` once, because `fwupd-refresh.service` had no internet in the lab and a leftover `user@0.service` had failed. Debian 13: not tested.
- So `degraded` alone is no alarm. One harmless failed job is enough, and it stays that way until the next reboot. Ask for the effect instead (topic 20, section 7).
- Timers that must be on: `apt-daily.timer` and `apt-daily-upgrade.timer`. Both images have them on (**verified**). Look once at the end of the setup, because some images and many guides switch them off "to avoid the lock" (**own knowledge**).

**A timer that reboots after 30 days (nice to have).**
```ini
# /etc/systemd/system/<tool>-reboot.timer
[Unit]
Description=Reboot when the last boot is 30 days ago
[Timer]
OnBootSec=30d
OnUnitInactiveSec=1d
AccuracySec=1h
[Install]
WantedBy=timers.target

# /etc/systemd/system/<tool>-reboot.service
[Unit]
Description=Reboot when the last boot is 30 days ago
[Service]
Type=oneshot
ExecStart=/usr/bin/systemctl reboot
```
- root:root 0644. Then `systemctl daemon-reload` and `systemctl enable <tool>-reboot.timer`, **without `--now`**: on a server that has been up for more than 30 days `--now` reboots at once, in the middle of the setup (topic 20, lab-tested). The timer starts with the reboot at the end of the setup. Undo: `disable --now`, delete both files. Time: one minute. `systemd-analyze --recursive-errors=no verify` is clean on both releases (**lab-tested**). The timer itself needs a live test.
- It never fires on a box whose automatic reboots work. It cures: an update job that hangs before or after dpkg, a slow memory leak, a dead `ssh.socket`, a network that did not come back, an update that was installed but never activated. A hang **inside** dpkg is different: on 26.04 and Debian 13 the reboot is then refused every day. Only topic 20's second drop-in (section 11 there) cures that.
- `OnBootSec=` counts from the boot, so a `daemon-reload` does not start it again. (`--on-active=` would, topic 20.) `OnUnitInactiveSec=1d` tries again every day. That is needed, because from systemd 257 on (26.04, Debian 13) a reboot is refused while apt works.
- It does not cure an interrupted dpkg. That is topic 3's repair line.
- Order of value: first the time limit for `apt-daily.service` (needed), then this timer (nice), then topic 20's second drop-in (nice).

### Inferences
- For statement 1: a fixed "reboots 30 days after boot" says nothing useful to an attacker. Do not add a fixed clock time that is the same on all Jerry servers.
- An alert channel is not needed for any row of the table (topic 9 decides). Every row has either a setting that prevents it or a reboot that cures it, except "runs but does not answer". That one is only visible from the client.

### Gaps
- Live test: set `OnBootSec=10min` and `OnUnitInactiveSec=5min` on a test server, start a long `apt-get` run before the tenth minute, and look whether the reboot is refused once and works at the next try.

## 9. How well do automatic updates work in practice?

### Takeaway
They break a small server rarely, about once in several years, and nearly always in a way that a reboot repairs. They stop without a word more often than they break something. For a box that nobody watches, automatic updates with an automatic reboot are clearly the lower risk.

### Findings: how many security updates had to be corrected?
Method: I counted the subject lines in the 60 monthly lists of [ubuntu-security-announce](https://lists.ubuntu.com/archives/ubuntu-security-announce/) from January 2022 to today. A notice with "regression" in its subject corrects an earlier one. **verified** (own count)

| Year | Notices | Corrections | Share | Kernel notices | Kernel corrections |
|---|---|---|---|---|---|
| 2022 | 654 | 21 | 3.2 % | 174 | 2 |
| 2023 | 973 | 49 | 5.0 % | 303 | 3 |
| 2024 | 884 | 26 | 2.9 % | 312 | 0 |
| 2025 | 1,174 | 32 | 2.7 % | 564 | 0 |
| 2026 (to 22 December) | 2,401 | 64 | 2.7 % | 558 | 0 |
| **all** | **6,086** | **192** | **3.2 %** | **1,911** | **5** |

- Most corrections are about Firefox, Apache, Git, PHP, X.Org and similar. I read the ones about base packages. **Only three could take a small server off the network or stop its boot**, and all three were for older releases: a kernel that did not boot on AMD machines with memory encryption ([January 2022](https://lists.ubuntu.com/archives/ubuntu-security-announce/2022-January/006346.html), 18.04 and 20.04), systemd with "netowrking problems for some users" ([September 2022](https://lists.ubuntu.com/archives/ubuntu-security-announce/2022-September/006783.html), 18.04), and cloud-init with "a possible loss of networking" ([May 2023](https://lists.ubuntu.com/archives/ubuntu-security-announce/2023-May/007382.html), 20.04). **verified**
- The count misses problems that were never called a regression, and updates outside the security pocket. The next table has those that I found.
- The number of notices doubled in 2026. So a server that stops updating falls behind faster than before (inference).

### Findings: incidents, and what each one means for this box

| When | Release | What happened | Back without a person? | What it means here |
|---|---|---|---|---|
| August 2022 | 18.04 | systemd security update: no DNS on many Azure servers ([LP #1988119](https://lists.ubuntu.com/archives/foundations-bugs/2022-August/480699.html)) | after a reboot | reboot soon after updates |
| 8 March 2023 | 22.04 | systemd update between 06:00 and 07:00 UTC restarted the network service, which deleted routing rules it did not know. Datadog lost "more than 60 percent of our instances" ([report](https://www.datadoghq.com/blog/engineering/2023-03-08-deep-dive-into-platform-level-impact/)) | after a restart through the provider | only with own routing rules. This box has none |
| May 2024 | 24.04 | network service and nginx restarted together; nginx listened on one address that was not back yet ([LP #2067057](https://lists.ubuntu.com/archives/foundations-bugs/2024-May/516151.html)) | no | Xray listens on **all** addresses and restarts without a limit |
| November 2024 | 24.04 | OpenSSH update in `-updates`: "connection refused" on some servers with an own SSH port. Withdrawn the same day, cause never found ([LP #2087551](https://lists.ubuntu.com/archives/foundations-bugs/2024-November/526989.html)) | not known | the default sources (security only) did not deliver it. See the inference below |
| September 2025 | 24.04 | a libc update restarted nginx at the moment when names could not be resolved; nginx stayed down ([forum](https://discourse.ubuntu.com/t/ubuntu-24-04-unattended-upgrades-failed-to-restart-nginx/67909)) | no | no name may be needed at the start of Xray; restart without a limit |
| October 2025 | 25.10 | automatic updates did not run ([Ubuntu's note](https://discourse.ubuntu.com/t/enabling-updates-on-ubuntu-25-10-systems/70773)) | no | LTS releases only; `"always"` (section 3) |
| 2026 | 26.04 | boot image cut off with little memory (section 2) | **no, the box is dead** | the dracut line |
| 2026 | 24.04, 26.04 | unfinished kernel becomes the default (section 4) | not on NVMe disks | topic 3's repair line |
| September 2026 | 26.04 | shutdown during an update: hundreds of packages unpacked, not configured ([LP #2167771](https://lists.ubuntu.com/archives/foundations-bugs/2026-September/552430.html)) | no | topic 3's repair line |

- A developer's comment of [8 December 2026](https://lists.ubuntu.com/archives/foundations-bugs/2026-December/555620.html) on the last bug matters for topic 3: the repair inside unattended-upgrades 2.14 works only when the program is started directly. The daily timer runs `apt-get check` first and stops there (`apt.systemd.daily`, lines 384 to 387, both releases). **verified** So the repair drop-in will still be needed when a release ships 2.14.

### Findings: how often do automatic updates stop silently?
Nobody measures it. What I can count: the bug list of Ubuntu's base packages has 19,872 bugs with activity since January 2022. 47 of them carry "unattended-upgrade" in the title, 33 of these are new since 2022. Seven are about a program that hangs. The largest ones: a hang without a message ([LP #2109495](https://lists.ubuntu.com/archives/foundations-bugs/2025-October/542917.html)), 100 % CPU for ever ([LP #2063094](https://lists.ubuntu.com/archives/foundations-bugs/2024-April/514479.html)), all memory used up in 30 seconds ([LP #2029120](https://lists.ubuntu.com/archives/foundations-bugs/2025-November/543808.html)), and a reboot flag that Livepatch hides, so that the automatic reboot never comes ([LP #2017401](https://lists.ubuntu.com/archives/foundations-bugs/2026-December/556012.html); not on this box, Livepatch needs Pro). **verified**

### Inferences
- The four rules that fall out of the table: (1) reboot after updates. (2) Xray listens on all addresses, needs no name at its start, and is restarted without a limit. (3) Keep the repair line. (4) Keep the network simple: no own routing rules, no second interface.
- Topic 3 adds `-updates` as a source because kernel fixes appear there 1 to 8 days earlier. The OpenSSH case is the price of that choice: with the default sources those servers would have been safe. Both are defensible. For SSH on port 22 with the packaged settings I see no case where an update from `-updates` locked somebody out.
- Two of the three people in the OpenSSH case had an own SSH port, the third did not say. That is one more small argument for port 22 on this box (topics 1 and 2).

### Gaps
- Debian was not counted. `lists.debian.org` does not serve automated readers.
- How many servers stop updating without a word is unknown. No study was found.

## 10. The result for the author

### 1. What kills a forgotten VPN box first

Order: what comes soonest and does the most damage. "Dead" means that the VPN is gone. "Unsafe" means that it works and nobody patches it.

| # | Killer | When | Silent on the server? | Result | Cure, and its price |
|---|---|---|---|---|---|
| 1 | The address is blocked, or the bill, the account or the product ends | any day | yes | dead | none on the server. Rebuild takes minutes |
| 2 | 26.04 with little memory: a kernel update writes a cut-off boot image | the first weeks with 512 MB, possible with 1 GB | **yes**, exit code 0 | dead, only the console helps | one line for dracut, plus swap |
| 3 | An outside service in the Xray config goes away: the DNS account, the REALITY target | any day | **yes**, all checks green | dead | leave the `dns` section out. Choose a target that will exist for years |
| 4 | Automatic updates stop: interrupted dpkg, hung download, blocked package | months | **yes** | unsafe | topic 3's two files, one time limit, no edits in packaged files |
| 5 | An automatic Xray update locks out older apps | twice in the last six months | **yes** | dead for some users | no automatic Xray update |
| 6 | The disk fills up: `btmp` on 24.04, access log, rsyslog | months to years | yes | unsafe (updates die), VPN and SSH go on | two small settings, access log off |
| 7 | End of support | 24.04: 31 May 2029. 26.04: 29 May 2031. Debian 13: 30 June 2030 (LTS) | **yes**, everything stays green | unsafe | a date that somebody sees |
| 8 | A setting that was only made live is lost, or a wrong `/etc/fstab` line | the first reboot | no | dead or half dead | one reboot inside the setup |
| 9 | Snapshot or migration to other hardware | rare | – | no network | clone by setup, not by snapshot |
| 10 | A bad update from Ubuntu | once in several years | no | mostly healed by a reboot | automatic reboot |
| 11 | The clock runs behind | very rare | yes | updates stop | nothing, time sync is built in |

Numbers 2 to 6 can be prevented by the setup, with about ten small files. Numbers 1 and 7 need a person.

### 2. The smallest set that lets the server heal itself

**Needed**

| # | What | File or command | From |
|---|---|---|---|
| 1 | Updates and reboot every day | `/etc/apt/apt.conf.d/52unattended-upgrades-local` of topic 3, with one change: `APT::Periodic::Unattended-Upgrade "always";` | topic 3, section 3 here |
| 2 | Repair an interrupted dpkg | `/etc/systemd/system/apt-daily-upgrade.service.d/10-repair.conf` | topic 3 |
| 3 | Time limit for the download | `/etc/systemd/system/apt-daily.service.d/20-<tool>.conf`: `[Service]`, `TimeoutStartSec=1h` | topic 20 |
| 4 | 26.04: boot image with little memory | `/etc/dracut.conf.d/90-low-memory.conf`: `compress_level_zstd="1"` | section 2 |
| 5 | Swap, 1 GB (needed up to 1 GB of memory, nice with 2 GB) | `/swapfile` and one line in `/etc/fstab` | topics 4 and 22 |
| 6 | Xray is always restarted | drop-in with `StartLimitIntervalSec=0` and `RestartSec=5s` | topics 8 and 20 |
| 7 | Xray config without outside dates | no `dns` section, listen on all addresses, access log off, no `maxTimeDiff` | sections 5 and 6, topic 8 |
| 8 | Nothing grows | 24.04: `/etc/tmpfiles.d/00-no-btmp.conf`. Ubuntu standard image: purge rsyslog | section 1 |
| 9 | cloud-init off after the first boot | `/etc/cloud/cloud-init.disabled` | topic 5 |
| 10 | One reboot and one check of all effects at the end of the setup | – | topic 20 |

**Nice to have:** reboot after 30 days of uptime (section 8), smaller journal cap, stop the proxy at the end of support (topic 3), `MemoryMax=` for Xray, topic 20's second time limit. **Only after a live test:** fallback to the older kernel (section 4).

**Leave out:** alerts for disk, memory and time; a regular restart of Xray; own mount lines in `/etc/fstab`; third-party package sources; package holds; password ageing; a filter for outgoing traffic; `panic=10` without a fallback; automatic Xray updates.

### 3. What only a human can do

| # | Task | How often |
|---|---|---|
| 1 | Pay, and read the provider's mails | when one comes |
| 2 | Rebuild the server by its date | every six to twelve months (topic 24 suggests six), and never after the end of support |
| 3 | Update the VPN apps on phone and PC | every few months. A forgotten server accepts new apps |
| 4 | If the VPN is dead: restart the server once in the provider's panel, then rebuild it | when it happens |
| 5 | Keep the SSH key and the login to the provider (with a second factor) | once, and look at it at each rebuild |

Round 1's monthly and quarterly reviews (checklist 12.1) are not needed for this box.

### 4. What the tool should say on the day of setup

Two dates, no more: the rebuild date (setup day plus six months, but at least one month before the end of support) and the end of support (from `/usr/share/distro-info/`, topic 3). Print them at the end, keep them in the state file on the laptop, and put the first one into the name of the client link (topic 24). The laptop tool repeats them each time it runs.

```
This server looks after itself. It installs security updates every day and
restarts itself when needed, about two or three times a month, for a minute or two.

It does not last for ever:
  Rebuild it by:          <date>   The VPN program is not updated, on purpose.
  Security updates end:   <date>   (Ubuntu 26.04). After that day the server
                                   looks healthy, but it is not safe any more.

If the VPN stops working:
  1. Try it from another network.
  2. Restart the server in your provider's panel and wait five minutes.
  3. Still dead? Run this tool on a new server and delete the old one.

Keep your VPN apps up to date. Do not update the VPN program on the server.
```

### What the author's first statement means here
- Nothing in this set is visible from outside, except short downtimes after updates. Their time differs from server to server, because the timers have random delays. Do not replace them with one fixed time for all servers.
- No file in this set holds a secret or opens a port. An attacker who reads them learns that the box updates itself.
- What becomes a hole when nobody updates: the kernel and OpenSSH after the end of support, and Xray with the Go code inside it from the first day on. That is the reason for the two dates.

## For other topics

- **Topic 3 (updates):** set `Unattended-Upgrade "always"` instead of `"1"` (section 3). The repair drop-in stays needed even with unattended-upgrades 2.14, because the daily timer stops earlier (section 9). On 26.04 the dracut line belongs next to your files. Your question "when does Debian move old releases": Debian 10 moved about three months before its LTS end. The OpenSSH case of November 2024 came only through `-updates`.
- **Topic 4 (basics):** swap is needed for the kernel update more than for Xray. Purge rsyslog, stop `btmp` on 24.04, no size rule in packaged logrotate files.
- **Topic 5 (cloud-init):** the network file is bound to the MAC address on both releases (lab-tested), which settles your inference about clones.
- **Topic 7 (baselines):** `/etc/default/apport`, `/etc/issue.net`, `/etc/login.defs`, `/etc/security/*.conf`, `/etc/pam.d/*` are packaged config files. A baseline that edits them can block a security update for ever, unless `confold` is set.
- **Topic 8 and 13 (Xray):** a dead DNS service or a dead target kills every connection with no sign on the server (section 6). Fingerprint `chrome` is the only one that worked in every pair of versions (section 7).
- **Topic 9 (monitoring):** the only check that sees the killers 1, 3 and 5 is a page load through the tunnel from the client side. On the server the best single sign is the age of the running kernel (`uname -v`): older than 60 days means that updates or reboots have stopped.
- **Topic 12 (providers):** ask for 1 GB of memory or more with 26.04. Does a restore keep the MAC address? Does the provider's image have `qemu-guest-agent`, own sources, or a changed `/etc/fstab`?
- **Topic 17 (testing):** live tests A, B and C of section 4 belong into the test plan of the tool. Test A can stop a release.
- **Topics 15 and 23:** LP #2150073: on 26.04 `sudo` (sudo-rs 0.2.13) can stop `apt-get` for ever. It needs two things at once: a terminal, and a pipe on the input or output of `sudo` (`sudo ./setup.sh | tee log`). The process then stands in state `T+`. [Cause and fix](https://lists.ubuntu.com/archives/foundations-bugs/2026-November/554248.html), [seen on a 26.04.1 cloud image on 8 December](https://lists.ubuntu.com/archives/foundations-bugs/2026-December/555604.html), correction for 26.04 not released on 11 December. **verified** (bug mails, not repeated by me). So on 26.04 never use `ssh -t` together with a pipe around `sudo`. Without a terminal the fault should not appear (inference from the cause).
- **Topic 19 (Debian):** the boot image check in these notes is now a size check (section 2), not `zstd -t`. It does not depend on how the file is packed.
- **Topic 24 (attack surface):** two hard cuts between Xray versions in the last six months (section 7) support your "pin and rebuild".
