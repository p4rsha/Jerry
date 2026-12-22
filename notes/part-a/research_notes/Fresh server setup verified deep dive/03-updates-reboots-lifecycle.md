# Updates, reboots and release life cycle (topic 3, round 2)

Status: finished on 2026-12-22. Tests ran on throw-away copies of the Ubuntu 24.04.5 and 26.04.1 cloud image file systems, without systemd and without network. Labels: **verified** (link or file), **lab-tested** (run here), **own knowledge** (not checked).

## Summary for the report

**Verdict.** Automatic updates plus an automatic reboot are the most important protection for a box that nobody touches. Ubuntu switches on the updates, but not the reboot. Jerry must add the reboot and close three silent gaps.

- **Why the reboot is a must.** CVE-2026-98432 (15 October 2026) is a remote hole in the kernel's IPv4 TCP code, reachable through any open TCP port. Fixed kernels reached `-updates` on 6 November and `-security` on 10 and 11 November. A box that installs but never restarts is still open today.
- **Price.** 24.04 had 20 main-kernel notices in 2026, 26.04 had 12 since June. With glibc, dbus and PAM that makes two to three short outages a month, and Ubuntu now publishes kernels faster.
- **Three silent gaps**, each lab-tested, each closed by one or two lines:
  - After one interrupted dpkg run (power cut) the daily script exits 0, logs nothing and never updates again. The repair inside unattended-upgrades works only from 2.14, which no target release has.
  - With a dead mirror, DNS or network the daily run still marks everything as done.
  - A busy apt costs the whole day.
- **"Success" is not proof.** Held, blocked or half-installed packages end in success too. Seven read-only checks tell the truth (section 10); the best one is the date of the security list. Logs, exit codes and `--dry-run` do not.
- **First minutes.** Old provider templates carry an apt with CVE-2026-109518: someone on the network path can slip in a false package. Update apt first, with `-o Acquire::Retries=0`.
- **Origins.** Security updates are never phased. Kernels reach `-updates` 1 to 8 days before `-security`. Recommended: add `-updates`. Price: unattended-upgrades ignores phasing.
- **Ubuntu Pro and Livepatch: overkill.** A secret, a third party and data about the box. The Livepatch notice for the October hole came 20 days after the fixed kernel, and the client deletes the reboot flag.
- **End of life.** 24.04: May 2029. 26.04: May 2031. Debian 13: August 2028, LTS June 2030. Debian 12: LTS since July 2026. After the end nothing fails and nothing warns. Rebuild, do not upgrade in place.
- **Xray** is outside apt, so nothing updates it. No timer on the server: Jerry compares versions on the laptop (same verdict as topic 24).

**What the author's statements mean here.**

1. *No liability.* A reader of Jerry's code learns the update schedule. It is Ubuntu's own, so it gives him nothing, as long as Jerry leaves the timers alone. One fixed reboot time for all servers would be visible from outside: use `now` or a random minute. The predictable weak moment is the first upgrade of an old template. What turns into a hole when nobody updates is Xray, and after the end date the whole box.
2. *Set up once, forget.* Reboot, dpkg repair, lock timeout, honest stamp and config-file rule work without a person: needed. Mail reports, Pro, Livepatch and fixed timers: overkill.

## Corrections to round 1

File names: `00` = `00-checklist.md`, `03` = `03-patching-vulns.md`.

- Round 1 (03, item 12) said: unattended-upgrades runs `dpkg --force-confold --configure -a` itself if a previous run was interrupted (`AutoFixInterruptedDpkg`, default true). | Correct: that code is never reached in 2.9.1 (Ubuntu 24.04) and 2.12 (Ubuntu 26.04). The program takes the apt lock first, and apt refuses the lock while the dpkg journal is dirty. Fixed upstream only in 2.14. The daily script gives up even earlier, for the same reason. An interrupted dpkg run therefore stops all automatic updates until somebody repairs it. | Source: lab-tested (section 1); upstream `debian/changelog` 2.14; `apt-pkg/deb/debsystem.cc` lines 150 to 166 in apt 2.8.4 and 3.2.2; `/usr/lib/apt/apt.systemd.daily` lines 383 to 387.
- Round 1 (00, item 9.12; 03, items 12 and 23) said: `apt.systemd.daily` ignores the exit code of unattended-upgrades. | Correct: half true. The script always exits 0, so `OnFailure=` never fires. But the exit code decides whether `/var/lib/apt/periodic/upgrade-stamp` is touched, so the age of that file is the signal. | Source: script lines 493 to 500; lab-tested (section 1).
- Round 1 (03, item 12) said: alert if `upgrade-stamp` (or `unattended-upgrades-stamp`) is older than 3 days. | Correct: only `upgrade-stamp`. `unattended-upgrades-stamp` is also touched by failed runs and by `--dry-run`. | Source: lab-tested (section 1).
- Round 1 (03, item 12) said: alert if `update-success-stamp` is older than 3 days. | Correct: the file comes from `update-notifier-common`, so minimal images do not have it (topic 21 notes), and it is touched as soon as one of several sources works. `update-stamp` is no replacement by itself: it was touched even with no network at all. With `APT::Update::Error-Mode "any";` it becomes honest. Better still, read the `Date:` line of the security list. | Source: lab-tested (sections 1 and 10); `apt-pkg/update.cc` lines 54 and 145.
- Round 1 (00, item 9.12; 03, items 12 and 23) said: alert if today's log contains `ERROR`, `failed` or `conffile prompt`. | Correct: not enough. A run that never starts writes no line at all, and a failed install is logged on one day only; the next day counts as a success. Read the state files listed in section 10. | Source: lab-tested (section 1).
- Round 1 (03, items 5 and 12) said: test with `unattended-upgrade --dry-run --debug`. | Correct: good once by hand, wrong in a timer. It downloads packages, touches `unattended-upgrades-stamp`, and before 2.14 it deletes the kept-back list. | Source: lab-tested; upstream changelog 2.14.
- Round 1 (03, item 5) said: Ubuntu phases some `-updates`, so a package may wait a few days before it is installed. | Correct for `apt` and `apt-get`, wrong for unattended-upgrades. It has no phasing code. With `-updates` in its origins it installed a package that was phased to 0 percent. | Source: lab-tested (section 3).
- Round 1 (00, item 2.1) said: `DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -o Dpkg::Options::=--force-confold full-upgrade`. | Correct: it lacks `-y` (topic 22 notes), the variables are lost when `sudo` stands behind them (topic 15 notes), it does not wait for a lock, and on an old template it runs an apt with a known hole. The full command is in section 8. | Source: topic 22 and 15 notes; lab-tested (section 8).
- Round 1 (03, item 3) said: wait for a busy apt with `systemd-run --wait -p After=apt-daily-upgrade.service true` or by polling `fuser`. | Correct: `apt-get -o DPkg::Lock::Timeout=600` waits by itself. It does not cover the lock of `apt-get update`, so repeat that one in a loop. | Source: lab-tested (section 8).
- Round 1 (00, item 2.8; 03, item 9) said: `OnCalendar=*-*-* 01:30,13:30`. | Correct: systemd reads this as something else than 01:30 and 13:30 (topic 21 notes). The whole item is also not needed: `APT::Periodic::Update-Package-Lists "always";` removes most of the delay without touching the timers. | Source: topic 21 notes; `apt.systemd.daily`, function `check_stamp`.
- Round 1 (03, item 4) said: write `/etc/apt/apt.conf.d/20auto-upgrades` yourself. | Correct: that file belongs to the package (managed with `ucf`), and a later package update can ask about it. Put the same two lines into `52unattended-upgrades-local`; the last file wins. On Debian a non-interactive install writes `20auto-upgrades` by itself. | Source: package scripts; lab-tested (section 2).
- Round 1 (00, item 9.11; 03, item 11) said: Debian sets the reboot flag only for kernel updates. | Correct: the `dbus` package writes the flag directly too. On minimal Ubuntu images `libc6` and `libpam0g` do not set it. | Source: maintainer scripts in the images; for Debian an inference from the shared `dbus` script.
- Round 1 (00, item 2.7) said: automatic reboot is recommended, "a must without Livepatch". | Correct: a must in every case. For the remote kernel hole of autumn 2026 the Livepatch notice came 20 days after the fixed kernel, and its client now deletes the reboot flag, so the automatic reboot stops working. | Source: sections 5 and 6.
- Round 1 (00, item 12.3; 03, item 24) said: patch now with `apt-get update && unattended-upgrade -v && needrestart -r a`. | Correct: this misses a kernel that is only in `-updates` (1 to 8 days), it does nothing on a dirty dpkg journal, and `needrestart` does not exist on minimal images. Use the four commands in section 10. | Source: section 3; lab-tested; topic 21 notes.
- Round 1 (03, item 15) said: ESM ends in April 2034 (24.04) and April 2036 (26.04). | Correct: the sources differ by a month. Ubuntu's page now says May 2034 and May 2036, the data file on the server says 2034-04-25 and 2036-04-23. | Source: https://ubuntu.com/about/release-cycle; `/usr/share/distro-info/ubuntu.csv`.
- Round 1 (03, item 16) said: Ubuntu 26.04 has APT 3.1. | Correct: 3.2.0 on release day, 3.2.2 in the 26.04.1 image. | Source: package index and package list of the image.

Marked unverified in round 1, now confirmed:

- Security updates are never phased: confirmed (Ubuntu docs, apt source, lab-tested; section 3).
- `/run/nologin` appears 5 minutes before a planned shutdown and blocks logins: confirmed, for every user except root (section 5).
- `do-release-upgrade` starts an extra sshd on port 1022 over SSH: confirmed, after a question, and it does not open the firewall (section 7).
- Debian 12's normal support has ended: confirmed (Debian news of 2026-07-12).
- The automatic reboot time is in the server's local time zone: confirmed (systemd source; section 5).
- Still open from round 1's list: whether Debian's official cloud images ship unattended-upgrades enabled.

## Checklist rows

1.5 | Kernel metapackage present, nothing on hold | must | once | script | nothing (check only) | verified | A held package also counts as "success" in the daily run and shows up only in `kept-back`.
1.6 | Sources contain the security pocket, never `-proposed` | must | once | script | nothing (check only) | verified | cloud-init rewrites the sources on a new instance ID (topics 5 and 22).
2.1 | First full upgrade, non-interactive, then reboot | must | once | script | command (section 8) | lab-tested | `sudo env …`, `-y`, both dpkg options, lock timeout, stdin from `/dev/null`.
2.3 | unattended-upgrades installed and on | must | ongoing | built-in | file `52unattended-upgrades-local` (the two `APT::Periodic` lines) | lab-tested | On by default in all Ubuntu images. Debian: install it.
2.4 | Origins: keep the default, add `-updates` on Ubuntu | rec | once | human | file `52unattended-upgrades-local` | verified | Kernel fixes arrive 1 to 8 days earlier. Price: no phasing, so the box is in the first wave.
2.5 | `Dpkg::Options` confdef and confold, changes only as drop-ins | must | once | built-in | file `52unattended-upgrades-local` | lab-tested | Without it one edited conffile blocks that package for ever, and the run still counts as a success.
2.6 | Automatic cleanup | rec | ongoing | built-in | file `52unattended-upgrades-local` (`Remove-Unused-Dependencies`, `AutocleanInterval`) | verified | Old kernels are removed by default.
2.7 | Automatic reboot, also with users logged in | must | ongoing | built-in | file `52unattended-upgrades-local` | lab-tested | Needed. About two to three reboots a month. Without it no kernel fix ever takes effect.
2.8 | Fixed times for the apt timers | opt | once | built-in | nothing | verified | Overkill. Drop it and use `Update-Package-Lists "always"`. Fixed times on every server would be a pattern.
2.9 | needrestart restarts services after library updates | rec | ongoing | built-in | package on minimal images and Debian; Debian also a file in `/etc/needrestart/conf.d/` | verified | Automatic on Ubuntu. With a reboot every two weeks it is nice, not needed.
2.10 | Ubuntu Pro (ESM for universe) | opt | once | human | nothing | verified | Overkill for this box: a token as one more secret, data to Canonical, little gain.
2.11 | Canonical Livepatch | opt | ongoing | human | nothing | verified | Overkill. Hides the reboot flag. 20 days late in the one case that mattered in 2026.
9.2 | Mail from unattended-upgrades | opt | ongoing | built-in | nothing | verified | It never reports a run that did not start.
9.11 | Pending reboot | rec | ongoing | script | check (section 10) | verified | With automatic reboot: warn when the flag is older than 2 days, because then the reboot itself is broken.
9.12 | Updates really run | must | ongoing | script | check (section 10) | lab-tested | Seven read-only checks. No log parsing, no exit codes, no `--dry-run`.
9.17 | Vulnerability summary (`pro cves`, `debsecan`) | opt | ongoing | script | nothing | own knowledge | Overkill: nobody reads it on a forgotten box.
9.18 | New Xray release | rec | ongoing | script | check on the laptop when Jerry runs | verified | 26 tags in 2026, but only two normal releases from May to early November, both urgent. No timer on the server (section 9, topic 24).
9.19 | List of software that apt does not update | rec | once | script | nothing | own knowledge | Keep it at Xray only.
12.2 | Rebuild before the end of the release | must | ongoing | human | end date, shown by Jerry on the laptop | verified | 24.04: May 2029, 26.04: May 2031, Debian 13: 2028-08-09 (LTS 2030-06-30). Rebuild, do not upgrade in place.
12.3 | "Patch now" | rec | ongoing | human | command (section 10) | lab-tested | `full-upgrade`, not `unattended-upgrade`.
NEW | Update `apt` itself first, with `-o Acquire::Retries=0` | must | once | script | command (section 8) | verified | Old templates carry an apt that can be tricked into installing a false package over plain HTTP (CVE-2026-109518).
NEW | `DPkg::Lock::Timeout "600";` for every apt run | rec | once | built-in | file `52unattended-upgrades-local` | lab-tested | A lock that is held for a moment no longer costs a day.
NEW | `APT::Update::Error-Mode "any";` | must | once | built-in | file `52unattended-upgrades-local` | lab-tested | Without it a dead mirror, DNS or network looks like a successful update every day.
NEW | Age of the security list (`Date:` line in `/var/lib/apt/lists/*-security_InRelease`) | must | ongoing | script | check (section 10) | lab-tested | The best single check. In five samples Ubuntu's list was never older than a day. Alarm after 7 days.
NEW | Repair an interrupted dpkg before the daily run | must | ongoing | built-in | file `/etc/systemd/system/apt-daily-upgrade.service.d/10-repair.conf` | lab-tested (needs a live test under systemd) | Without it one power cut during an update can stop all updates for ever, in silence.
NEW | `APT::Periodic::Update-Package-Lists "always";` | rec | once | built-in | file `52unattended-upgrades-local` | lab-tested | From publication to installation: 18 instead of 25 hours on average, 37 instead of 55 at worst (computed, section 2).
NEW | Reboot at `now`, or in an hour that the admin picks with a random minute | rec | once | built-in | file `52unattended-upgrades-local` | lab-tested | One fixed time for all servers can be seen from outside.
NEW | Switch the automatic reboot on as the last step of the setup | rec | once | script | order of steps | own knowledge | Otherwise the server can restart in the middle of the setup.
NEW | `kept-back` must not exist, `dpkg --audit` must print nothing | must | ongoing | script | check (section 10) | lab-tested | The exit code of `dpkg --audit` is always 0: look at the output.
NEW | Never use `unattended-upgrade --dry-run` in a health check | must | ongoing | script | nothing | lab-tested | It changes the stamps that the check reads.
NEW | Warn 180 days before the release ends | rec | ongoing | script | date from `/usr/share/distro-info/` | verified | After the end the updates keep "succeeding". No built-in warning reaches a person who does not log in.
NEW | Close the proxy at the end of the release | opt | once | built-in | timer unit with a date (section 7) | own knowledge | Nice. The one warning that a VPN user always notices. The author decides.
NEW | HTTPS addresses in the Ubuntu sources | opt | once | script | `sed` command (section 10) | verified | Nice. Would have stopped the apt hole of 2026 on the network path.
NEW | Stay on the GA kernel, no HWE kernel | rec | once | human | nothing | verified | The HWE kernel of 24.04 got its fixes later in December 2026, and it changes version every six months.

## 1. The daily update chain: what runs, when, and how it fails

### Takeaway
Ubuntu's default chain works. It has four silent failure modes that matter for a box nobody watches: a lock held by another program, an interrupted dpkg run, a dead mirror or network that still counts as "success", and a package that is skipped or left half-configured while the run counts as "success". Two config lines and one small systemd file close the first three. The fourth needs a check.

### Findings

How I tested: a throw-away overlay copy of the two unpacked cloud images (24.04.5: apt 2.8.4, unattended-upgrades 2.9.1+nmu4ubuntu1; 26.04.1: apt 3.2.2, unattended-upgrades 2.12ubuntu9), chroot with its own mount, process and network namespace, no network, a local test archive that calls itself `Ubuntu <codename>-security`. No systemd was running in it. All results were the same on both releases.

**The parts** (**verified**, files in both images):

1. `apt-daily.timer` (`*-*-* 6,18:00` + up to 12 h) starts `apt.systemd.daily update`: refreshes the lists, touches `/var/lib/apt/periodic/update-stamp` when `apt-get update` returned 0 (which it also does when the download failed, see the table), then runs `unattended-upgrade --download-only`.
2. `apt-daily-upgrade.timer` (`*-*-* 6:00` + up to 60 min) starts `apt.systemd.daily install`: runs `unattended-upgrade`, touches `upgrade-stamp` only when it returned 0 (script lines 493 to 500), then `autoclean` if set.
3. `unattended-upgrade` installs, restarts nothing itself, writes `unattended-upgrades-stamp`, then calls `shutdown -r <time>` if the reboot flag exists and `Automatic-Reboot` is on.
4. needrestart runs from apt's `DPkg::Post-Invoke` hook after each dpkg run.

`apt.systemd.daily` is the same file (same checksum) on Ubuntu 24.04 and 26.04 and in Debian's apt 2.6.1 (Debian 12) and 3.0.3 (Debian 13), and so are the two timers ([Debian/apt on GitHub](https://github.com/Debian/apt), tags `2.6.1` and `3.0.3`, **verified**). Debian also uses the same unattended-upgrades versions. So everything below holds for Debian too (inference, not run there). Both timers have `Persistent=true`. The two services have `ConditionACPower=true` (harmless on a VPS).

**With the default interval `"1"`** the script does each step at most once per calendar day, by comparing midnights (function `check_stamp`, lines 82 to 145, **verified**). `"always"` means every time the timer fires. `s`, `m`, `h`, `d` suffixes are allowed.

**Exit code.** Round 1 said `apt.systemd.daily` ignores the exit code of unattended-upgrades. Half true (**lab-tested**): the script itself always ended with 0, so systemd never marks the unit as failed and `OnFailure=` never fires. But the exit code decides whether `upgrade-stamp` is touched. So the age of that file is the signal.

**What ends in silence** (**lab-tested**, both releases):

| Situation | Exit of the daily script | `upgrade-stamp` | Log line | Trace that stays |
| --------- | ------------------------ | --------------- | -------- | ---------------- |
| Another program holds the dpkg lock when the run starts | 0, no output | not touched | none | only the old stamp |
| dpkg was interrupted earlier (a file is left in `/var/lib/dpkg/updates/`) | 0, no output | not touched, every day from now on | none | only the old stamp |
| No network, broken DNS or dead mirror | 0, no output | **touched**, and `update-stamp` too | `No packages found that can be upgraded unattended` | only the old `Date:` line in the list files |
| Admin edited a conffile and the update changes it; no other update that day | 0 | **touched** | `Package <x> has conffile prompt and needs to be upgraded manually` | `/var/lib/unattended-upgrades/kept-back` holds the name |
| The same, plus another package that installs fine | 0 | not touched that day | the same | the same file |
| Package on hold | 0 | **touched** | `Package <x> is marked to be held back.` | the same file |
| A package's postinst fails | 0 | not touched that day, **touched the next day** | `Installing the upgrades failed!` (that day only) | the package stays `iF`; only `dpkg --audit` shows it. It heals when a newer version arrives |

- Why: before anything else the script runs `apt-get check` and exits 0 if that fails (lines 383 to 387, **verified**). `apt-get check` takes the dpkg lock and does not wait, because `DPkg::Lock::Timeout` is 0 for `apt-get` in apt 2.8.4 and 3.2.2 (`apt-pkg/deb/debsystem.cc` line 130, **verified**; only the `apt` command gets 120 s or an endless wait).
- Why a dead network looks fine: `apt-get update` prints warnings and returns 0 when a download fails. Only with `--error-on=any`, or the setting `APT::Update::Error-Mode "any";`, it returns 100 (**lab-tested**; option in apt-get(8), setting in `apt-pkg/update.cc` line 54).
- The refresh of the package lists (`apt.systemd.daily update`) starts with the same `apt-get check`, so an interrupted dpkg run stops that step too (**verified**, script).
- `unattended-upgrade` called by hand on a dirty journal prints `Lock could not be acquired (another package manager running?)` and returns 1 (**lab-tested**). That message is misleading: no other package manager runs.
- Upstream fixed the order in 2.14 (2026-11-15): "Run the AutoFixInterruptedDpkg fix before taking the apt lock, apt refuses the lock while dpkg is interrupted so the fix was never run". 2.14 also turns "conffile prompt and nothing else to do" into an error, and stops `--dry-run` from deleting the kept-back list ([changelog](https://github.com/mvo5/unattended-upgrades/blob/master/debian/changelog), **verified**). No target release has 2.14: Ubuntu 24.04 has 2.9.1, Ubuntu 26.04 has 2.12, Debian 12 has 2.9.1+nmu3, Debian 13 has 2.12 ([Debian tracker](https://tracker.debian.org/pkg/unattended-upgrades), **verified**).

**The three fixes** (all **lab-tested** as building blocks; the systemd drop-in itself was not run under systemd, so that line needs a live test):

```
# /etc/apt/apt.conf.d/52unattended-upgrades-local   (two lines among the others)
DPkg::Lock::Timeout "600";
APT::Update::Error-Mode "any";
```
- First line: with 60 seconds the daily run waited 8 seconds for the lock and then did its work. Without the line the day was lost.
- Second line: without a network `update-stamp` was no longer touched, with a working source it was. The next timer run tries again. So the age of `update-stamp` now tells the truth. The line also covers `apt-get update` by hand and by a tool.

```
# /etc/systemd/system/apt-daily-upgrade.service.d/10-repair.conf
[Service]
ExecStartPre=-/usr/bin/env DEBIAN_FRONTEND=noninteractive /usr/bin/dpkg --force-confdef --force-confold --configure -a
```
On a healthy system `dpkg --configure -a` does nothing and returns 0. On the dirty journal it repaired the state and the next daily run installed the pending update. On a half-configured package it ran the postinst again and finished it. The `-` lets the unit go on if dpkg fails.

The repair runs once a day, before the installation. That day still uses the old lists; the next refresh works again. `systemd-analyze verify` accepts the unit with the drop-in (**lab-tested**).

Owner and mode: root:root, 0644. After writing the drop-in run `sudo systemctl daemon-reload`.

Check: `systemctl cat apt-daily-upgrade.service` shows the drop-in, `ls -A /var/lib/dpkg/updates` prints nothing and `dpkg --audit` prints nothing. Undo: delete the file and run `sudo systemctl daemon-reload`.

## 2. The configuration file that Jerry writes, and every option that matters

### Takeaway
One file, `/etc/apt/apt.conf.d/52unattended-upgrades-local`, holds everything. The packaged files stay untouched. The file below was run on copies of both Ubuntu images and does what it says.

### Findings

**Ubuntu 24.04 and 26.04** (root:root, 0644, **lab-tested**: parsed as shown, both releases gave the same result):

```
// /etc/apt/apt.conf.d/52unattended-upgrades-local
APT::Periodic::Update-Package-Lists "always";
APT::Periodic::Unattended-Upgrade "1";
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
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-WithUsers "true";
Unattended-Upgrade::Automatic-Reboot-Time "now";
```

**Debian 13 and 12**: first `apt-get install unattended-upgrades needrestart`, then the same file with this block in place of `Allowed-Origins` (**verified** in the packaged file, not run on Debian):

```
Unattended-Upgrade::Origins-Pattern {
   "origin=Debian,codename=${distro_codename}-updates";
};
```

- **Check:** `apt-config dump | grep -E '^(APT::Periodic|APT::Update|DPkg::Lock|DPkg::Options|Unattended-Upgrade::)'` shows each line, and `Allowed-Origins::` has five entries on Ubuntu. No root needed.
- **Undo:** delete the file. The package defaults apply again at the next run.
- **Order:** write the three `Automatic-Reboot` lines as the last step of the setup. With `now` the server can restart in the middle of a setup that runs between 06:00 and 07:00 server time.

**How the files combine** (**lab-tested**):

- apt reads `/etc/apt/apt.conf.d/` in name order. For a single value the last file wins. Lists grow: a later file adds entries.
- `#clear Unattended-Upgrade::Allowed-Origins;` empties a list. It is "the only way to delete a list" (apt.conf(5), **verified** by round 1).
- apt reads only names without an extension or ending in `.conf`. A file called `52x.bak`, `52x.disabled` or `52x@y` is ignored, so a typo in the name switches the whole policy off without an error.
- `20auto-upgrades` and `50unattended-upgrades` are managed by the package with `ucf`. If you change them, a later package update can stop with a question or keep an old file. Do not touch them.

**What each release ships** (Ubuntu: topic 21 notes; Debian: tag 2.12, `data/50unattended-upgrades.Debian`, and the [Debian tracker](https://tracker.debian.org/pkg/unattended-upgrades), **verified**):

| | Ubuntu 24.04 | Ubuntu 26.04 | Debian 13 | Debian 12 |
|---|---|---|---|---|
| unattended-upgrades | 2.9.1+nmu4ubuntu1 | 2.12ubuntu9 | 2.12 | 2.9.1+nmu3 |
| apt | 2.8.4ubuntu0.1 | 3.2.2ubuntu0.1 | 3.0.4 | 2.6.1 |
| needrestart | 3.6-7ubuntu4.6 | 3.11-1ubuntu2.26.04.1 | 3.11-1 (security: 3.11-1.1~deb13u2) | 3.6-4+deb12u3 (security: deb12u4) |
| On in the cloud image | yes, standard and minimal | yes, standard and minimal | package must be installed (cloud image: not verified) | same |
| Default origins | release, security, ESM | same | main archive (changes at point releases) and security | same |
| `-updates` | commented out | commented out | commented out | commented out |
| Automatic reboot | off | off | off | off |

On Debian the package asks one debconf question whose default is "yes" since version 0.90, so a non-interactive install writes `20auto-upgrades` and switches itself on (**verified**, changelog and templates).

**Options** (defaults read from the program code of both versions, **verified**):

| Option | Default | For this box |
|---|---|---|
| `Automatic-Reboot` | false | **true** |
| `Automatic-Reboot-WithUsers` | true | true. With false, one forgotten SSH session blocks every reboot |
| `Automatic-Reboot-Time` | `now` | `now`, or `HH:MM` with a random minute (section 5) |
| `Remove-Unused-Kernel-Packages` | true | leave. The running kernel is never removed |
| `Remove-New-Unused-Dependencies` | true | leave |
| `Remove-Unused-Dependencies` | false | true. Install the tools you want by name, so that they count as wanted |
| `MinimalSteps` | true | leave. The run can be stopped between small steps |
| `InstallOnShutdown` | false | leave |
| `OnlyOnACPower`, `Skip-Updates-On-Metered-Connections` | true | leave. Harmless on a VPS (own knowledge) |
| `Mail`, `MailReport` | none, `on-change` | leave empty. It needs a mail program, and it cannot report a run that never started |
| `SyslogEnable` | false | optional. Puts the lines into the journal, which every admin reads anyway |
| `Package-Blacklist` | empty | leave empty. Never block `linux-` |
| `Allow-APT-Mark-Fallback` | true (false on Debian sid) | leave |
| `Allow-downgrade` | false | leave |
| `Postpone-For-Days` (26.04 only) | 0 | leave |

New in versions that no target release has yet: 2.13 `Automatic-Reboot-WithSystemUsers`, 2.14 `MailReport "on-new-change"` and the working dpkg repair. A plugin folder `/etc/unattended-upgrades/plugins/` exists since 2.11 (26.04 and Debian 13). A plugin gets the result of each run, but not of a run that never started.

**How long a fix waits.** Computed with 200,000 random publication times and the timer definitions of the images (own calculation, script not in the repository). Hours from publication in the archive to "active", with a reboot:

| Setting | Average | 95 percent | Worst |
|---|---|---|---|
| Ubuntu default, reboot at 04:00 | 46 | 68 | 76 |
| Ubuntu default, reboot `now` | 25 | 47 | 55 |
| `"always"`, reboot `now` (proposal) | 18 | 31 | 37 |
| Round 1's fixed timers, meant as 01:30 and 13:30, install 03:00, reboot 04:00 | 14 | 25 | 27 |

Reason: with `"1"` the lists are refreshed only once per calendar day, although the timer fires twice. `"always"` was tested on both releases: the second call on the same day refreshed the lists, with `"1"` it did not.

### Inferences
- Round 1's fixed timers would save another 4 hours on average. That is not worth two more files and a schedule that is the same on every Jerry server.
- A reboot at 04:00 with the stock timers is the worst choice: the run ends after 06:00, so the fix waits 21 hours more. If you want a fixed hour, take one after 07:00 server time.

### Gaps
- Not run on Debian. The three apt settings (`"always"`, `DPkg::Lock::Timeout`, `APT::Update::Error-Mode`) exist in Debian's apt 2.6.1 and 3.0.3 (**verified**, source).
- Whether Debian's official cloud images ship unattended-upgrades today is open. Install it anyway; the command does no harm if it is there.

## 3. Origins, phased updates and the two pockets

### Takeaway
Security updates are never delayed by phasing. The security pocket itself is the slower one for kernels: the same kernel appears in `-updates` first and in `-security` 1 to 8 days later. Adding `-updates` closes that gap. The price is that unattended-upgrades does not know phasing at all.

### Findings

**Phasing.**
- "security updates are never phased" ([Ubuntu Server docs](https://ubuntu.com/server/docs/explanation/software/about-apt-upgrade-and-phased-updates/), **verified**).
- apt skips the phasing rule for a version that is also in a security pocket (`apt-pkg/depcache.cc`, function `PhasingApplied`, **verified**; **lab-tested**: a version phased to 0 percent in `-updates` was offered as soon as it was in `-security` too).
- unattended-upgrades has no phasing code. With `-updates` allowed it installed a package at 0 percent, while `apt-get full-upgrade` deferred the same package (**lab-tested**, both releases).

**Kernels: which pocket gets the fix first** (Launchpad publishing history, for example https://launchpad.net/ubuntu/+source/linux/6.8.0-149.149/+publishinghistory, **verified**):

| Kernel | `-updates` | `-security` | Days |
|---|---|---|---|
| 6.8.0-142 (24.04) | 22 Sep | 23 Sep | 1 |
| 6.8.0-146 | 30 Sep | 8 Oct | 8 |
| 6.8.0-147 | 12 Oct | 13 Oct | 1 |
| **6.8.0-149** | **6 Nov** | **11 Nov** | **5** |
| 6.8.0-151 | 19 Nov | 24 Nov | 5 |
| 6.8.0-155 | 5 Dec | 8 Dec | 3 |
| 6.8.0-163 | 22 Dec | not yet | |
| 7.0.0-38 (26.04) | 1 Oct | 6 Oct | 5 |
| 7.0.0-42 | 28 Oct | 2 Nov | 5 |
| **7.0.0-43** | **6 Nov** | **10 Nov** | **4** |
| 7.0.0-44 | 19 Nov | 23 Nov | 4 |
| 7.0.0-48 | 6 Dec | 8 Dec | 2 |
| 7.0.0-56 | 22 Dec | not yet | |

- The two bold kernels carry the fix for CVE-2026-98432 (section 5).
- The waiting kernel 6.8.0-163 also contains security fixes (CVE-2026-99422 and CVE-2026-99353 in its changelog).
- A security notice can be older than the package in the security pocket: USN-9173-1 is dated 19 November, the kernel arrived there on 24 November.

**Does a security fix ever need `-updates`?** Not by design: packages for the security pocket are built against release and security only (**own knowledge**). A fix that cannot be installed is listed in `kept-back`, so the check in section 10 catches the case.

**Verdict.** Round 1 recommended `-updates` on Ubuntu and called both choices defensible. That stands, with better reasons:
- For: the kernel is the one part that strangers reach before any login, and it gets its fix some days earlier. The daily run then installs the same set as the first full upgrade.
- Against: ordinary bug-fix updates arrive on their first day, before phasing could stop a bad one.
- Weighing for this scope: a bad update breaks the VPN, which the owner notices, and a rebuild solves it. A taken-over box is not noticed. So the earlier fix wins. The author decides.

- **Check:** `apt-config dump Unattended-Upgrade::Allowed-Origins`. **Undo:** remove the block.
- **Never** add `-proposed`. During the October hole Ubuntu pointed to it for early kernels ([Ubuntu blog](https://ubuntu.com/blog/fixes-available-in-proposed-pocket-for-cve-2026-98432), **verified**), but as a standing setting it brings untested packages.

### Gaps
- How often bug-fix updates in `-updates` break servers was not measured.
- Debian: the fix for CVE-2026-98432 came through the security archive, which is in the default origins (section 5). The dates were not on the tracker page.

## 4. needrestart

### Takeaway
On Ubuntu standard images it is installed, runs after every apt run and restarts services by itself. Minimal images and Debian do not have it. On a box that reboots about every two weeks it is nice, not needed.

### Findings
- **Mode.** On Ubuntu the apt hook restarts services automatically, also in unattended runs and in `apt-get` over SSH (package files, **verified**; 24.04 run: topic 22 notes). `NEEDRESTART_MODE=a` therefore changes nothing on Ubuntu. On Debian the default is interactive, and without a terminal it only lists. Set it there:
  ```
  # /etc/needrestart/conf.d/50-jerry.conf   (root:root 0644, Debian only)
  $nrconf{restart} = 'a';
  1;
  ```
  Syntax checked with `perl -c` (**lab-tested**). Check: `perl -c` on the file says `syntax OK`. Undo: delete the file.
- **`NEEDRESTART_SUSPEND=1`** skips the check for one run. The next apt run catches up.
- **Never restarted automatically** (default configuration, **verified**): `dbus`, network services, `systemd-logind`, `getty@`, `user@`, `docker`, `cloud-init`, `unattended-upgrades`, `apt-daily*` and some VPN daemons (`openvpn`, `*swan`). For these only a reboot helps.
- **Xray** is one static Go program. It has no libraries that needrestart could find outdated.
- **Security history.** The 2024 holes (CVE-2024-48990, 48991, 48992 and 11003) let a local user become root. Fixed in 24.04 with 3.6-7ubuntu4.3 on 2024-11-14, upstream in 3.8. A new one, CVE-2026-124757, was fixed on 2026-11-16 in 3.6-7ubuntu4.6 and 3.11-1ubuntu2.26.04.1 (changelogs in the images, **verified**). All of them need code on the box first.

### Inferences: is it needed?
- What only needrestart covers: a library fix without a reboot flag. In 2026 that was mainly OpenSSL, with 7 notices on each release. Without needrestart a running daemon keeps the old library until the next reboot, about two weeks.
- Verdict: leave it on where it is. On Ubuntu minimal and on Debian install it if you like. If it is missing, the automatic reboot does the same job a little later.

## 5. Reboots: who asks for one, what it costs, how to do it

### Takeaway
An installed kernel protects nobody until the server restarts. No Ubuntu or Debian release restarts by default. The automatic reboot is therefore a must on a box that nobody watches. It costs two to three short outages a month.

### Findings

**The case that settles it: CVE-2026-98432** ([Ubuntu](https://ubuntu.com/security/CVE-2026-98432), **verified**; background in topic 24, section 5):
- Published 15 October 2026, rated critical, CVSS 9.8. A memory error in the kernel's IPv4 TCP connection handling, "can lead to remote code execution".
- Fixed kernels: 6.8.0-149 (24.04) and 7.0.0-43 (26.04). In `-updates` on 6 November, in `-security` on 11 and 10 November.
- Debian 13: fixed in 6.12.113-1 (DSA-6568-1). Debian 12: 6.1.190-1 (DLA-4841-1). Both came through the security archive. The kernel in Debian 12's main archive is still open ([Debian tracker](https://security-tracker.debian.org/tracker/CVE-2026-98432), **verified**), so a Debian box without the security archive in its sources stays vulnerable.
- Between 15 October and 6 November only a firewall rule (drop IPv4 TCP packets with IP options) or the `-proposed` pocket helped on Ubuntu.
- With the settings of section 2 a box was safe on 7 or 8 November without a person (computed from the timers). With updates but without a reboot it still runs the old kernel.

**Who sets the flag `/run/reboot-required`** (maintainer scripts in the images, **verified**; `/var/run` is a link to `/run`):

| Package | Standard images | Minimal images |
|---|---|---|
| kernel, through the hook of `unattended-upgrades` | yes | yes |
| `dbus` | yes | yes |
| `apparmor` (24.04), `polkitd` (26.04) | yes | yes, if installed |
| `libc6`, `libpam0g` | yes | no, because `update-notifier-common` is missing |
| `openssl`, `openssh-server`, `systemd` | no | no |

On Debian the kernel hook comes with `unattended-upgrades` too, and `dbus` uses the same script (inference, not run on Debian). `/run/reboot-required.pkgs` names the packages.

**How often** ([Ubuntu notices API](https://ubuntu.com/security/notices.json?release=noble&details=linux%20kernel), notices that contain the package `linux`, counted on 22 December 2026, **verified**):

| Notices in 2026 | 24.04 (whole year) | 26.04 (since 2 June) |
|---|---|---|
| Main kernel | 20 | 12 |
| glibc | 5 | 4 |
| dbus | 1 | 1 |
| PAM | 2 | 1 |
| Sum per month | about 2.4 | about 2.7 |

- Kernel notices per month, 24.04: Jan 0, Feb 3, Mar 1, Apr 2, May 2, Jun 1, Jul 2, Aug 2, Sep 2, Oct 2, Nov 2, Dec 1.
- Several notices can fall into one night, so the real number of reboots is a little lower.
- Since September 2026 Ubuntu works in a two-week cycle with weekly publication ([Canonical blog, 2026-09-23](https://canonical.com/blog/accelerating-delivery-of-cve-fixes-with-a-new-kernel-release-strategy), [kernel docs](https://ubuntu.com/kernel/docs/explanation/stable-release-updates/), **verified**). Expect up to one reboot a week.

**How the automatic reboot works** (program code, systemd source and **lab-tested** on both releases):
- After a run, if the flag exists, unattended-upgrades calls `shutdown -r <time>`. It does this also when nothing was installed in this run. It does not when the run ended early (busy lock, dirty dpkg) or in a dry run.
- `<time>` is the server's local time. A time that has passed today means tomorrow. With the stock timers the run ends after 06:00, so `"04:00"` waits until the next day.
- With `HH:MM`, five minutes before the reboot `/run/nologin` appears and `sshd` refuses every user except root. Jerry's admin user cannot log in for these five minutes. With `now` there is no such window.
- Check for a planned reboot: `shutdown --show`. Cancel it: `sudo shutdown -c`.

**Which time to use.** Two good choices:

| | `now` (proposal) | A chosen hour with a random minute |
|---|---|---|
| When | right after the run, somewhere between 06:00 and about 07:15 server time | for example `"09:37"` |
| Delay for the fix | none | up to a day, depending on the hour |
| Visible from outside | looks like any Ubuntu server with automatic reboot | the same minute each time, but different per server |
| Good for | everybody who does not care | people who use the VPN at 06:00 to 07:00 server time |

One fixed time in Jerry's code would make all Jerry servers go away at the same minute. That is the only thing in this topic that an outsider could use to recognise them.

**Risks and what limits them:**
- *The server does not come back.* A bad kernel or a full `/boot`. The provider's web console or a rebuild helps. Ubuntu keeps the previous kernel for a manual choice in GRUB (own knowledge). For a throwaway box a rebuild is the answer.
- *A service does not start again.* Everything must be `enabled`. Jerry must reboot once at the end of the setup and test the VPN afterwards. That one test proves all later reboots.
- *Reboot loop.* Not possible through the flag: `/run` is empty after a boot.

**How a tool reboots a server and knows that it is back:** topic 15 notes, section 9. In short: read `/proc/sys/kernel/random/boot_id`, run `sudo systemctl reboot`, accept exit code 0 or 255, connect anew without a shared connection until `boot_id` differs, then check `uname -r`, `systemctl is-system-running` and the proxy.

- **Check** (no root): `test -e /run/reboot-required && echo waiting`; `uname -r` against the newest `/boot/vmlinuz-*`.
- **Undo:** set `Automatic-Reboot "false"`.

### Gaps
- Outage per reboot on real hardware: needs a live test. The rehearsals ran under emulation.
- The exact line in systemd 255 that parses the time was not located; the behaviour was read in version 259 and in the manual page of 255.

## 6. Livepatch and Ubuntu Pro

### Takeaway
Overkill for a throwaway proxy box, both of them. The automatic reboot does the same job, sooner, without a token, an account or data for a third party. If somebody uses Livepatch anyway, one setting must be changed or the automatic reboot stops working.

### Findings

**Livepatch.**
- Covers: 26.04 with kernel 7.0 (x86 and arm64) for 13 months per kernel, 24.04 with kernel 6.8 on x86 for 13 months, the HWE kernels of 24.04 for 9 or 13 months ([supported kernels](https://ubuntu.com/security/livepatch/docs/client/reference/platform/supported-kernels/), **verified**). High and critical holes only. After that time a reboot into a newer kernel is needed anyway.
- Speed: for CVE-2026-98432 the fixed kernels were in the security pocket on 10 and 11 November, the Livepatch notice LSN-0123-1 is dated 30 November (**verified**, Ubuntu notices).
- **Trap:** since client 11.1.0 the default is `livepatch-aware`. When Livepatch covers the pending kernel, it deletes `/run/reboot-required`, so `Automatic-Reboot` never fires (**verified**, Livepatch documentation). Undo: `sudo canonical-livepatch config reboot-notification-policy=livepatch-agnostic`.
- Needs `snapd` and the `canonical-livepatch` snap. `snapd` is in all four Ubuntu images, the snap is not (topic 21 notes).
- Free users get a patch before paying users, in phases (**verified**, documentation). So the free tier is also the test group.

**Ubuntu Pro.**
- Free for personal use. Canonical's [blog](https://ubuntu.com/blog/fixes-available-in-proposed-pocket-for-cve-2026-98432) says "free for up to 5 machines, or up to 50 machines for community members", the documentation is more exact: "5 physical machines with unlimited VMs on these machines" ([documentation](https://ubuntu.com/pro-client/docs/en/latest/explanations/pro_token_and_machine_usage/), **verified**). A rented VPS does not run on a machine of yours, so count each one (inference).
- What it would add here: security fixes for packages from `universe`. Of this setup these are `fail2ban`, `msmtp` and `crowdsec` (none of them is in the `main` index of either release, **verified**). None of them listens on a public port. Without Pro they still get some fixes through the normal pockets, but nobody promises it: on 24.04 `fail2ban` had one update in `-updates`, `crowdsec` one in `-security`; on 26.04 neither had any. `openssh-server`, the kernel, `openssl`, `nftables`, `ufw` and `sudo` are in `main` and get their fixes without Pro.
- What it costs:
  - A token that works like a password. It must reach the server and must not appear in a command line or a log.
  - Attaching switches on Livepatch by itself (see the trap above) unless an attach file limits the services.
  - Data to Canonical every 6 hours: release, kernel, architecture, processor, type of virtualization, enabled services, time of attachment, client version ([data collection](https://ubuntu.com/pro-client/docs/en/latest/explanations/data_collection/), **verified**). Livepatch adds, every hour, uptime and an ID made from `/etc/machine-id`. All boxes of one owner hang on one account.

**Silence the advertising** (optional, **verified** in the package files and the documentation):
- `sudo pro config set apt_news=false`. Undo: the same with `true`. Check: `pro config show apt_news`.
- The hint about more updates with ESM appears only with the `apt` command, never with `apt-get`. A script never sees it.
- The rest is the login message. Topic 4 decides about that.

### Inferences
- Verdict for statement 1: a Pro token on the box is one more thing worth stealing, and one more party that must be trusted. The gain is close to zero.
- If fail2ban worries you: with key-only SSH it is not needed at all (topic 2).

## 7. Life cycle: what happens when the release ends

### Takeaway
On the last day nothing happens, and that is the problem. The updates keep "succeeding" with nothing to install. Only a date can warn. For a box that Jerry can build in minutes, rebuild it; do not upgrade it in place.

### Findings

**End dates** (`/usr/share/distro-info/ubuntu.csv` and `debian.csv`, version 2026.10.12, read in both images, **verified**):

| Release | Normal security support until | Then |
|---|---|---|
| Ubuntu 24.04 | 2029-05-31 | ESM with Pro until 2034, legacy add-on until 2039 |
| Ubuntu 26.04 | 2031-05-29 | ESM with Pro until 2036, legacy add-on until 2041 |
| Debian 13 | 2028-08-09 | LTS until 2030-06-30, paid ELTS until 2035 |
| Debian 12 | **ended 2026-07-11** | LTS until 2028-06-30 for amd64, i386, arm64, armhf and ppc64el, ELTS until 2033 |

- [Ubuntu's release page](https://ubuntu.com/about/release-cycle) says the same months, with May instead of April for the ESM dates (**verified**).
- Debian 12: "regular" support ended in July 2026, the LTS team took over ([Debian news](https://www.debian.org/News/2026/20260712), **verified**). A new box should not start on Debian 12.

**A forgotten box on the day after:**
- Ubuntu's archive keeps signing the old release files, and they carry no `Valid-Until` field. The security pockets of 16.04, 18.04 and 20.04 still had a fresh date in December 2026 (**verified**, `InRelease` files). So `apt-get update` works, the stamps are fresh, `kept-back` is empty, and every check in section 10 except the date stays green.
- The only built-in warnings are lines in the login message (`91-release-upgrade`, `95-hwe-eol`). Nobody who does not log in sees them.
- Debian moves old releases to another server after some time, so there the list refresh fails one day and `update-stamp` gets old (**own knowledge**).

**What can warn without a person looking:**

1. *Jerry on the laptop (needed).* It knows the release and today's date. Each time it runs, it prints the days left. Nothing is needed on the server.
2. *A line in the health check (nice).* Read-only, no root, **lab-tested** on both images:
   ```sh
   . /etc/os-release
   e=$(awk -F, -v c="$VERSION_CODENAME" '$3==c{print $6}' /usr/share/distro-info/$ID.csv)
   echo "$(( ( $(date -d "$e" +%s) - $(date +%s) ) / 86400 )) days left, until $e"
   ```
   On 22 December 2026 it gave 890 days for 24.04 and 1618 for 26.04. On Debian take column 7 for the LTS date. `distro-info-data` is in the security pocket too, so the dates stay current. Warn below 180 days.
3. *Close the proxy on that day (nice, the author decides).* A box without security updates takes its own VPN off the network. SSH stays open. The VPN user is sure to notice this one.
   ```
   # /etc/systemd/system/jerry-eol.timer
   [Unit]
   Description=Stop the proxy when this release has ended
   [Timer]
   # 26.04; for 24.04 use 2029-05-31, for Debian 13 use 2030-06-30
   OnCalendar=2031-05-29 12:00
   Persistent=true
   [Install]
   WantedBy=timers.target

   # /etc/systemd/system/jerry-eol.service
   [Unit]
   Description=Stop the proxy when this release has ended
   [Service]
   Type=oneshot
   ExecStart=/usr/bin/systemctl disable --now xray.service
   ```
   `systemd-analyze verify` accepts both files, `systemd-analyze calendar` gives the right day (**lab-tested**; the timer itself needs a live test). Undo: `systemctl disable --now jerry-eol.timer`, delete both files. Topic 24 suggests an even earlier "rebuild by" date, because Xray ages faster than the system.

**Kernel flavours.** Server images start with the GA kernel (24.04: 6.8, 26.04: 7.0), which stays for the whole life of the release. The HWE kernel changes version about every six months. In December 2026 the 24.04 HWE kernel in the security pocket was 7.0.0-44, while 26.04 had 7.0.0-48 of the same kernel (**verified**, package indexes). So the HWE way gets fixes later. Stay on GA. Check: `uname -r` shows `6.8.0-…` on 24.04.

**Upgrade in place, if somebody insists:**
- Ubuntu 24.04 to 26.04: open since 26.04.1 (`meta-release-lts`, **verified**). `Prompt=lts` is the default.
- `do-release-upgrade` over SSH: it says that this is not recommended, asks whether to go on, and starts a second `sshd` on port 1022 (`DistUpgradeController.py`, line 340 on 24.04 and 391 on 26.04, **verified**). It does not open the firewall; it only prints a command. On a box from Jerry port 1022 is closed, so the spare way in does not work unless you open it first. Work in `tmux` and keep the provider's console open.
- Debian 12 to 13: round 1's steps (03, item 16) come from the release notes. Not checked again here (topic 19 has Debian).

### Inferences: rebuild or upgrade
Rebuild. The upgrade replaces the SSH server, sudo, apt and the boot tools of a machine you can only reach over SSH, and it needs a person for an hour. A rebuild gives a clean system, new keys and a new address, and tests itself while the old box still works.

### Gaps
- A non-interactive `do-release-upgrade` was not tried.
- When Debian moves an old release off its main servers was not looked up.

## 8. The first full upgrade

### Takeaway
Three steps: update apt itself first, then everything, then restart. One form of the command works on all four releases. The first step is new and matters on old provider templates.

### Findings

**The commands** (over SSH as the admin user; as root leave out `sudo env` and set the variables with `env` only):

```sh
# 0. wait for cloud-init; exit code 0 and 2 are fine, 1 is a real error
cloud-init status --wait >/dev/null; echo $?

# 1. refresh the lists; repeat up to 20 times with 15 s pause until it returns 0
sudo apt-get --error-on=any -o Acquire::Retries=0 update

# 2. apt itself first, without retries
sudo env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o Acquire::Retries=0 \
  -o DPkg::Lock::Timeout=600 --only-upgrade install apt </dev/null

# 3. everything
sudo env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y \
  -o DPkg::Lock::Timeout=600 -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold \
  full-upgrade </dev/null

# 4. restart when the flag is there (topic 15 notes, section 9, for the way back)
test -e /run/reboot-required && sudo systemctl reboot
```

**Why each part is there:**

| Part | Without it | Evidence |
|---|---|---|
| step 2, `Acquire::Retries=0` | see below | verified |
| `sudo env VAR=…` | `VAR=… sudo apt-get` loses the variable, with classic sudo and with sudo-rs | lab-tested |
| `-y` | aborts, or waits for ever when stdin is open | topic 22 notes |
| `</dev/null` | a question can wait for ever on an open SSH channel | topic 22 notes |
| `DPkg::Lock::Timeout=600` | `apt-get` fails at once when another program holds the lock. With the option it waited and then worked | lab-tested |
| `--error-on=any` | `apt-get update` returns 0 although nothing could be downloaded, and the upgrade then works with old lists | lab-tested, also topic 15 |
| the loop around `update` | the lock timeout does not cover the lock of the package lists: `apt-get update` failed at once with code 100 | lab-tested |
| `confdef` and `confold` | a changed config file stops the run or blocks the package. With both, your file stays and the new one lies next to it as `*.dpkg-dist` | lab-tested |
| `full-upgrade`, not `upgrade` | new kernels have new package names, so `apt-get upgrade` leaves them out | own knowledge |
| `NEEDRESTART_MODE=a` | nothing on Ubuntu; on Debian with needrestart it only lists | verified |

**Update apt first: CVE-2026-109518** ([Ubuntu](https://ubuntu.com/security/CVE-2026-109518), [advice](https://ubuntu.com/blog/apt-vulnerability-fixes-available), USN-8996-1, **verified**):
- Published 4 November 2026. Someone who can change the HTTP traffic, or a bad mirror, "can trick the client into installing an attacker-controlled unverified package" as root. The normal signature check does not help, because the bug goes around it.
- Affected: Ubuntu 22.04 and later and Debian 12 and later, because they repeat failed downloads (`Acquire::Retries` is 3 by default).
- Fixed: 2.8.4ubuntu0.1 (24.04), 3.2.1ubuntu0.1 (26.04), upstream 3.3.6.
- Both images use plain `http://` addresses. An image built before November 2026 therefore does its very first install with the hole open. That is a predictable weak moment in every setup tool that starts with `apt-get upgrade`.
- Ubuntu's advice is `-o Acquire::Retries=0` for this one step. On a current image step 2 does nothing and costs a second (**lab-tested**: exit code 0).
- `apt` depends on its own library in the same version, so step 2 brings the fixed library too (**verified**, package index).
- Check: `dpkg-query -W apt` shows at least the fixed version. `apt-get --version` leaves out the Ubuntu part of the number and is no proof.

**Waiting at first boot.**
- `cloud-init status --wait`: 0 is fine, 1 is a hard error, 2 means "done, with something recoverable" (`cloudinit/cmd/status.py`, **verified**). Do not stop on 2. Without cloud-init the command does not exist; skip it then.
- On a fresh cloud image no timer has run yet, so apt is free after cloud-init. A provider's own template may have old timer stamps. Then a missed run can start right after boot (inference). The lock timeout covers it.
- While the setup works, keep the timers quiet: `sudo systemctl stop apt-daily.timer apt-daily-upgrade.timer`, and at the end `sudo systemctl start apt-daily.timer apt-daily-upgrade.timer`. A reboot starts them again by itself, because they stay enabled.

**Prompts that can still come:**
- *Config files:* covered by the two options.
- *Questions of single packages:* `DEBIAN_FRONTEND=noninteractive` takes the default answer.
- *GRUB and a changed disk name:* seen in older releases (own knowledge). Not seen in the tests of topics 22 and 23.
- *needrestart's dialog:* does not appear with the settings above.

**Time.** 722 seconds under emulation on 24.04 (topic 22 notes). Topic 15 says how to survive a lost connection during that time.

- **Check afterwards:** `apt-get -s full-upgrade | grep -c '^Inst'` prints 0, or only packages that are being phased. `dpkg --audit` prints nothing. After the restart `uname -r` shows the new kernel.
- **Undo:** none. An upgrade cannot be taken back; rebuild instead.

### Gaps
- Not run on Debian. The lock timeout and `--error-on=any` exist in Debian's apt 2.6.1 and 3.0.3 (**verified**, source).

## 9. Software outside apt: Xray

### Takeaway
unattended-upgrades never touches Xray, because it does not come from apt. For a forgotten box the honest choice is: pin the version, put it into the sandbox, set no timer on the server, and let Jerry compare versions on the laptop each time it runs.

### Findings
- **Nothing updates Xray today.** The installer sets up no update timer (topic 8 notes, D2 and D12). An upgrade is one command, takes about 14 seconds of downtime under emulation, keeps own drop-ins, and resets the vendor unit and the file permissions.
- **Release rhythm** (`git ls-remote --tags https://github.com/XTLS/Xray-core`, 22 December 2026, **verified**): 26 version tags in 2026. Jan 4, Feb 3, Mar 2, Apr 4, May 2, Jun 3, Jul 2, Aug 0, Sep 2, Oct 2, Nov 1, Dec 1. The newest is `v26.12.22`, from today.
- **A tag is not a recommendation.** The [releases page](https://github.com/XTLS/Xray-core/releases) (stored copy of 7 November 2026, **verified**) shows ten releases since May. Eight are marked "pre-release". Only v26.10.21 and v26.10.31 are normal releases, and both are emergency security updates: the first removes three bundled root certificates, the second switches MPTCP off. Three versions of October were withdrawn (v26.10.10, v26.10.17, v26.10.29). The status of v26.11.9 and v26.12.22 was not seen.
- So a check for normal releases only would have reported two updates in six months, both urgent. A check for tags would have reported about two a month.
- v26.10.31 names a kernel hole with remote root as its reason and asks people to update the kernel too (release notes, **verified**; details in topic 24).

**The options for a box that nobody touches** (supply-chain side: topic 24, section 5):

| | Timer that installs the newest release | Pinned, laptop compares versions | Pinned, nothing else |
|---|---|---|---|
| A hole in Xray | closed in days | closed when the user runs Jerry | stays open |
| A bad, withdrawn or taken-over release | installed by itself | not installed | not installed |
| Changed config format | can stop the VPN at night | tested first with `xray run -test` | no effect |
| Attention needed | none | a little | none |
| Work in Jerry | much: age rule, hash check, test, way back | little | none |

### Inferences
- Verdict: the middle column. It agrees with topic 24. On a box whose owner never runs Jerry again it is the same as the third column, and Jerry's documentation should say so.
- Why not the timer: it gives an unsigned third party a standing right to run code as root, and in October 2026 three releases were withdrawn.
- What carries the risk in the meantime: the sandbox of topic 8, and a "rebuild by" date (topic 24 suggests six months).
- Round 1's row 9.18 ("must, weekly check") should become: "rec, check on the laptop when Jerry runs". It should look at normal releases first and show pre-releases only on request.
- **Check:** `xray version` against the version in Jerry. **Undo of an upgrade:** install the former version by its number (topic 8 notes, D12).

### Gaps
- An update timer with an age rule was not built or tested.

## 10. Checks, "patch now", and the package sources

### Takeaway
Seven read-only checks show whether the box is really kept up to date. They need no root. Logs, exit codes and dry runs are not needed, and they mislead. "Patch now" is four commands, and `unattended-upgrade` is not one of them.

### Findings

**What a health check must read** (for topic 9; run on both images, healthy and with faults, **lab-tested**; no root needed):

| Check | Command | Done means | Alarm means |
|---|---|---|---|
| **Security list is fresh** | `grep -h -m1 '^Date:' /var/lib/apt/lists/*-security_*Release` | a date not older than 7 days | no updates arrive: network, DNS, mirror or timer broken |
| The run took place | `find /var/lib/apt/periodic/upgrade-stamp -mtime -3` | prints the path | no successful run for 3 days |
| The refresh worked | `find /var/lib/apt/periodic/update-stamp -mtime -3` | prints the path | the same as line 1, but earlier. Honest only with `Error-Mode "any"` |
| Nothing left out | `cat /var/lib/unattended-upgrades/kept-back` | file missing or empty | these packages were not updated |
| Nothing half-installed | `dpkg --audit` | prints nothing (the exit code is 0 in both cases) | a package is broken |
| dpkg not interrupted | `ls -A /var/lib/dpkg/updates` | prints nothing | automatic updates are dead until `dpkg --configure -a` |
| Reboot really happens | `find /run/reboot-required -mtime +1 2>/dev/null` | prints nothing | the flag is older than 2 days: the automatic reboot does not work |

Plus, once after the setup: `systemctl is-enabled apt-daily.timer apt-daily-upgrade.timer` prints `enabled` twice, `apt-mark showhold` prints nothing. And the days to the end of the release (section 7).

- If only one check is wanted, take the first. It is the only one that also sees a mirror that stopped being updated. Ubuntu's archive signed a new list on 22 December 2026 for both releases, and on 21 December even for 16.04, which has ended (**verified**, `security.ubuntu.com`). Debian signs its security list at least weekly (**own knowledge**).
- Three days for the stamps, because one lost day is normal and the times move by up to a day.
- `dpkg --audit` does not show an interrupted dpkg run, and `ls` does not show a half-installed package. Both lines are needed.
- Not usable: `unattended-upgrades-stamp` (also touched by failures and dry runs), `update-success-stamp` (missing on minimal images), `systemctl status` of the two services (always success), today's log (silent when the run did not start; also not readable without root).
- A box that stops because dpkg is dirty repairs itself with the drop-in of section 1. Then the line about `/var/lib/dpkg/updates` is only a second net.
- On 26.04 and Debian 13 a plugin in `/etc/unattended-upgrades/plugins/` could send the result of each run. Not needed: it is silent in exactly the bad case.

**Patch now** (for a hole in the kernel, OpenSSH or apt that is being used; **lab-tested** as single steps):

```sh
sudo env DEBIAN_FRONTEND=noninteractive dpkg --force-confdef --force-confold --configure -a
sudo apt-get --error-on=any update                         # repeat until it returns 0
sudo env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o DPkg::Lock::Timeout=600 \
  -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade </dev/null
test -e /run/reboot-required && sudo systemctl reboot
```
- `full-upgrade` takes a kernel from `-updates` on the first day. With the default origins `unattended-upgrade` would wait up to 8 days more.
- Afterwards compare `uname -r` with the version in Ubuntu's page for the CVE: `https://ubuntu.com/security/<CVE-id>`.
- If there is no fixed package yet, that page often names a mitigation. For CVE-2026-98432 it was one firewall rule, three weeks before the kernel.
- For a throwaway box there is a second answer: turn it off until the fix is there.

**Package sources.**
- Ubuntu 24.04 and 26.04 use `/etc/apt/sources.list.d/ubuntu.sources` (deb822) with two blocks: the archive (release, `-updates`, `-backports`) and `security.ubuntu.com` (`-security`), each with `Signed-By:` (topic 21 notes). Check: `apt-get indextargets --format '$(SITE) $(RELEASE)' | sort -u` lists `<codename>-security` (**lab-tested** on both images).
- cloud-init rewrites these files when the server gets a new instance ID (topics 5 and 22). Do not edit them by hand and expect the edit to live. Provider mirrors can replace the archive address; the signature still protects the packages.
- *HTTPS (nice):* Ubuntu's servers offer it. Ubuntu's own command, tested on sample lines:
  ```sh
  sudo sed -Ei 's!http://((([a-z]+\.)?archive|security|ports)\.ubuntu\.com)!https://\1!' /etc/apt/sources.list.d/ubuntu.sources
  ```
  It hides the package names from the network path and would have closed CVE-2026-109518 there. It leaves other mirrors alone. Price: a wrong clock then stops all updates. Undo: the same command the other way round.
- *Third-party repositories:* add none. Each one can install anything as root, unattended-upgrades ignores it unless its origin is allowed, and it must follow every release. Jerry V1 needs none.

### Gaps
- How often Debian signs its security list was not looked up. If the 7 days give false alarms there, use 10.

## 11. apt 3.x (Ubuntu 26.04 and Debian 13)

### Takeaway
Nothing in this topic must change for apt 3.x. All commands above gave the same results with apt 2.8.4 and 3.2.2.

### Findings (**verified** in the NEWS file and the source of 3.2.2)
- A new dependency solver is the default since 3.1.10, also for `apt-get`. Debian 13 has 3.0.4, which is older, so the old solver is still the default there (inference).
- `apt-get` keeps its plain output. The new layout with columns and colours is only in `apt`. Scripts use `apt-get`.
- `apt` waits for a lock by itself, `apt-get` still does not.
- `apt-key` is gone, `/etc/apt/trusted.gpg` is no longer read, and a source without `Signed-By` gives a warning. The files in the images are already correct.
- 26.04 uses OpenSSL instead of GnuTLS for HTTPS in apt (package dependencies).

## For other topics

- **Topic 2 (firewall):** Ubuntu's mitigation for CVE-2026-98432 drops IPv4 TCP packets that carry IP options. Normal traffic never has them. One nftables line, `ip protocol tcp ip hdrlength > 5 drop`, could stay for good. Not tested here. Outgoing rules must allow DNS and TCP 80 and 443 to the package servers. If they do not, updates stop and everything still looks fine.
- **Topic 4 (basics):** time zone of the server decides when the updates and reboots happen (06:00 to 07:00 local time). UTC is the default.
- **Topic 5 (cloud-init):** the apt sources are rewritten on a new instance ID. Files in `apt.conf.d` are not touched.
- **Topic 9 (alerts):** the table in section 10, above all the age of the security list, the days to the end of the release, and the reason why mail from unattended-upgrades is not enough.
- **Topic 11 (threats):** CVE-2026-98432 (remote, kernel) and CVE-2026-109518 (apt, network path) both date from autumn 2026. Debian's tracker links a Project Zero write-up on the first one from December 2026 ("linux-ip-concurrency"), not read here.
- **Topic 15 (remote execution):** stop the two timers during the setup, switch on the automatic reboot last.
- **Topic 17 (testing):** the repair drop-in and the end-of-life timer need one test under a real systemd: put an empty file into `/var/lib/dpkg/updates/`, start `apt-daily-upgrade.service`, look for a fresh `upgrade-stamp`.
- **Topic 18 (long-term failures):** the silent stop after an interrupted dpkg run, and the dead mirror that looks like success (section 1).
- **Topic 19 (Debian):** open points are the cloud image question, the reboot flag of `dbus`, and the steps from Debian 12 to 13. Settled: the daily script and the timers of Debian 12 and 13 are the same files as on Ubuntu 24.04.
- **Topic 24 (open source as a risk):** same verdict on Xray. New facts for its table: dates per pocket, and that a fixed reboot time would be a visible pattern.

## Not done

- No test under a running systemd and no test on Debian. All chroot tests ran without network.
- The outage per reboot on real hardware.
- Whether Debian's cloud images ship unattended-upgrades. The wiki and the package page answered with a bot check, and I did not try to get around it.
- The status (release or pre-release) of Xray v26.11.9 and v26.12.22. The stored copy of the page is older.
- The date of Debian's fixed kernel (DSA-6568-1).
- How often updates from `-updates` cause trouble, compared with `-security`.
- Memory use of `snapd` with Livepatch.
- A non-interactive `do-release-upgrade`.
