# systemd for a set-and-forget server: a verified reference (topic 20)

State: 2026-12-22. Versions: Debian 12 = systemd 252.39, Ubuntu 24.04 = 255.4 (`255.4-1ubuntu8.19`), Debian 13 = 257.13, Ubuntu 26.04 = 259.9 (`259.9-0ubuntu0.1`).

Labels: **verified** = read in the source, the unit files of the images, or the man page. **lab-tested here** or "tested here" = run here with the real programs of 252.5, 255.4, 257.9 and 259.9: on files, or live in user-level service managers (the last section says how, and what that does not prove). No server was booted for this topic. "lab-tested (topic N notes)" = from a booted lab machine. **own knowledge** = not checked. `<tool>` stands for the prefix of all your file and unit names.

## Summary for the report

systemd can run this box for years without a person. All four releases have what is needed. The danger is silence: most mistakes give no error.

**What the author's two statements mean here**

- *No liability:* units, timers and drop-ins open no port and hold no secret. Reading them gives an attacker nothing. Three things can still become a hole: a temporary sudo rule whose removal timer dies with a reboot (one `tmpfiles.d` line fixes it), a rollback that fires unnoticed and reopens the server, and a protection that is reported but not active.
- *Set up once, then forgotten:* prefer settings that heal by themselves to alerts that nobody reads. Alerts, watchdogs and reboots after a failure are overkill.

**What the report must say**

1. *Rollback.* An `--on-active=` countdown starts again at every `daemon-reload`. No version has a fix. Use a fixed deadline and a script file, check `is-active` after arming, and let the script leave a mark, so that "fired" and "cancelled" can be told apart.
2. *Typing mistakes.* `systemd-analyze verify` ends with 0 for an unknown setting, and the protection is simply missing. `systemd-analyze --recursive-errors=no verify <unit>` ends with 1, on all four releases.
3. *Xray must never stay down.* `StartLimitIntervalSec=0` is needed. Round 1's limit of five starts in ten minutes leaves the proxy dead for good. Never use `WatchdogSec=`, `MemoryHigh=` or `FailureAction=reboot`.
4. *`OnFailure=`* fires at every crash since 254. Only Debian 12 waits until systemd gives up.
5. *Bind rules* (`SocketBindDeny=`) do nothing on Ubuntu 24.04 and Debian 12, without a message. `IPAddressDeny=` works everywhere.
6. *Checks.* `active` proves nothing for ufw, nftables, chrony and unattended-upgrades. For `ssh.service` on Ubuntu `inactive` is healthy. Ask for the effect: a listener, a rule, a value. Two units in one `is-active` call give 0 when one is active.
7. *SSH.* On Ubuntu one busy port closes all SSH ports. On Debian a `ListenAddress` with a specific address can leave SSH dead after a boot. (Both tested with the real sshd.)
8. *Boot.* The firewall is loaded before the network on all four releases. But a broken rules file means "network without a filter", so look at the kernel's rules after the reboot.
9. *Updates.* The apt services have no time limit. One line cures the download step; the installation step needs a second line. Since 257 a running apt blocks a reboot, also for root.
10. *Logs.* The journal is capped at 4 GB by default. A retention below a month works only together with `MaxFileSec=1day`, and rsyslog keeps a second copy on Ubuntu.

**Verdicts.** Needed: strict test of unit files, endless restart, time limits, effect checks after the first reboot, and a proof for every rollback that is used. Nice to have: sandbox (topic 8), growing restart delay, a random but fixed time per server, log retention. Overkill: rollback that survives a reboot, `RuntimeMaxSec=`, log namespaces, alert units.

## Corrections to round 1

Round 1 (00-checklist.md, item 3.8; 01-access-ssh.md, item 13; 02-firewall-bruteforce.md, F2 and F14) said: arm the rollback with `systemd-run --on-active=5min` | Correct: every `daemon-reload` starts the countdown again. The cause is a gap in `timer_coldplug()` that no release has fixed. Use a fixed deadline and check `is-active` after arming | Source: section 2; lab-tested here on all four versions and in the topics 22 and 23 notes; systemd source
Round 1 (01-access-ssh.md, item 13) said: rollback as `/bin/sh -c 'mv …; systemctl reload ssh'` | Correct: on Debian 12 this text breaks after a `daemon-reload` (`;` becomes `\;`), and the second command never runs. Use a script file | Source: section 2; lab-tested here with 252.5; same code in 252.39
Round 1 (00-checklist.md, item 2.8; 03-patching-vulns.md, item 9) said: `OnCalendar=*-*-* 01:30,13:30` | Correct: that means 01:13:30 and 01:30:30. Write `*-*-* 01,13:30` | Source: lab-tested with all four versions
Round 1 (00-checklist.md, item 9.10; 06-monitoring-backup.md, item 5) said: `OnFailure=` fires only after the automatic restarts have stopped | Correct: only on Debian 12. Since 254 it fires at every crash, unless `RestartMode=direct` is set | Source: section 4; lab-tested here on all four versions; NEWS 254
Round 1 (06-monitoring-backup.md, item 4) said: `StartLimitIntervalSec=10min`, `StartLimitBurst=5` | Correct: after five crashes in ten minutes the proxy stays down until a person comes or the box reboots. Use `StartLimitIntervalSec=0` | Source: section 4; lab-tested (topic 8 notes)
Round 1 (06-monitoring-backup.md, item 4) said: with `StartLimitIntervalSec=0` `OnFailure=` never fires | Correct: true on 252 and with `RestartMode=direct`. On 255, 257 and 259 it fires at every crash | Source: section 4; lab-tested here
Round 1 (06-monitoring-backup.md, item 4) said: after the start limit the unit stays failed until `systemctl reset-failed` | Correct: a manual start works again as soon as the interval is over | Source: lab-tested (topic 8 notes, and here on all four versions)
Round 1 (06-monitoring-backup.md, item 5) said: optional drop-in for all services in `service.d/` | Correct: do not. It changes sshd, networkd and journald as well | Source: systemd.unit(5)
Round 1 (04-system-basics.md, general rules) said: run long jobs with `systemd-run --collect` and poll `ActiveState,Result` | Correct: with `--collect` the unit is gone at the end, and the answer is `inactive` and `success` even after a failure. Use `-p RemainAfterExit=yes` without `--collect` | Source: section 11; lab-tested here on all four versions; topic 15 notes
Round 1 (04-system-basics.md, item 11) said: `MaxRetentionSec=3month` limits the age | Correct: for months it works roughly. For a shorter time you also need `MaxFileSec=1day`, because only whole archived files are deleted | Source: section 10; lab-tested here on all four versions; `journal-vacuum.c`
Round 1 (05-network-xray-runtime.md, item 5.05) said: systemd 240 and later raises `fs.nr_open` to the maximum | Correct: not on Ubuntu 24.04, it is built with that switched off. The value stays 1048576, which is enough | Source: `debian/rules` of 255.4-1ubuntu8.19
Round 1 (05-network-xray-runtime.md, item 5.05) said: `LimitNOFILE=` above `fs.nr_open` makes the service fail | Correct: systemd takes the highest value that the kernel accepts, and the service starts | Source: `setrlimit_closest()`
Round 1 (05-network-xray-runtime.md, item 5.12) said: list settings such as `ExecStart=` merge with the vendor's value | Correct: true for the others. A second `ExecStart=` without an empty one before it is a fatal error, and the unit no longer loads | Source: lab-tested with all four versions
Round 1 (00-checklist.md, item 8.8; 05-network-xray-runtime.md, item 5.16) said: `MemoryHigh=384M` with `MemoryMax=512M` | Correct: no `MemoryHigh=` on a box that nobody watches. Above it the service is slowed down and never restarted. `MemoryMax=` alone | Source: systemd.resource-control(5)
Round 1 (07-baselines-tools.md, A9) said: validate units with `systemd-analyze verify` | Correct: it ends with 0 for unknown names and wrong values. Add `--recursive-errors=no` | Source: lab-tested with all four versions
Round 1 (00-checklist.md, item 5.10) said: a journal cap is a must | Correct: there is a cap by default, 10 % of the disk and at most 4 GB. A smaller one is nice to have | Source: journald.conf(5); lab-tested (topic 18 notes, still unfinished)

Confirmed (marked as own knowledge or unverified in round 1):

- 05, item 5.13: start limit 5 in 10 seconds, `RestartSec=100ms`. Source: `system.conf` in both images.
- 05, item 5.13 and 06, item 4: `RestartSteps=` and `RestartMaxDelaySec=` are ignored with a warning on 252. Source: lab-tested.
- 06, item 4: `StartLimitIntervalSec=` belongs into `[Unit]`. Source: lab-tested. (Only the old names `StartLimitInterval=` and `StartLimitBurst=` still work in `[Service]`.)
- 06, item 6: `Persistent=` counts only for `OnCalendar=`; a oneshot that hangs blocks the next run. Source: systemd.timer(5); the second part lab-tested here.
- 04, item 11: journald's default limits. Source: journald.conf(5), all four versions.
- 03, item 3: `systemd-run --wait -p After=<unit> true` is valid. Source: lab-tested here. But it waits only for a job that is just starting or running as a oneshot, not for a running service.
- 05, item 5.13: `network-online.target` matters only when `listen` is a specific address. Source: systemd.special(7).
- 05, item 5.14: all sandbox directives exist on Debian 12. Source: parser table of 252.39. Not all take effect there (section 5).
- 07, B16: `/usr/share/systemd/tmp.mount` exists on Ubuntu 24.04. Source: image.

## Checklist rows

2.8 | Fixed times for the apt timers | opt | once | built-in | nothing | lab-tested | Not needed (topic 3 notes). If wanted: `OnCalendar=` empty, then `*-*-* 01,13:30`.
3.8 | Rollback timer for the sshd and firewall steps | rec | ongoing | script | file `/root/<tool>-rollback.sh` and the `systemd-run` command of section 2 | lab-tested | Script file, fixed deadline, `is-active` after arming, mark file as proof.
3.11 | Reload sshd | must | ongoing | script | command: `mkdir -p /run/sshd`, `sshd -t`, `systemctl try-reload-or-restart ssh` | lab-tested (exit codes) | Gives 0 also when sshd sleeps behind the socket (Ubuntu).
3.16 | Move SSH off port 22 | opt | once | script | commands of section 8, chosen by `systemctl is-enabled ssh.socket` | lab-tested on Ubuntu (topics 22, 23 notes), verified for Debian | First prove that the new port is free.
5.10 | journald limits | rec | once | built-in | file `/etc/systemd/journald.conf.d/60-<tool>.conf` | lab-tested (retention), verified (cap) | Down from "must". Cap 200M; retention 14 days only with `MaxFileSec=1day`.
6.5 | Security sysctls in one file | rec | once | built-in | file `/etc/sysctl.d/99-zz-<tool>.conf` | verified | The last file name wins. Read each value back; a missing key is only a warning.
8.4 | Changes to Xray only as drop-ins | must | once | built-in | folder `/etc/systemd/system/xray.service.d/` | verified | One file per purpose. Undo means: delete exactly this file.
8.5 | Restart drop-in | must | once | built-in | file `20-restart.conf`, section 4 | lab-tested (topic 8 notes; the growing delay here) | `StartLimitIntervalSec=0`. Growing delay is optional and not for Debian 12.
8.6 | Sandbox drop-in | rec | once | built-in | file of the topic 8 notes | lab-tested (topic 8 notes) | Loads cleanly on all four versions. Bind rules have no effect on 24.04 and Debian 12.
8.8 | Memory guard | opt | once | built-in | value: `MemoryMax=75%` | verified | Never `MemoryHigh=`.
9.5 | systemd timers instead of cron | must | once | built-in | file pair of section 3 | lab-tested (load test) | Only for jobs that are really needed.
9.9 | Units that failed, Xray running and listening | rec | ongoing | script | commands of section 7 | verified | One unit per call. The effect, not the word `active`.
9.10 | `OnFailure=` alert unit | opt | once | built-in | nothing | lab-tested | Without an alert channel useless. With one: add `RestartMode=direct`.
11.1 | Reboot test | must | once | script | command: boot ID, `timeout 300 systemctl is-system-running --wait`, then the effects | lab-tested (topics 22, 23 notes) | Also read the kernel's firewall rules: a broken file leaves the network open.
NEW | Strict test of every unit and drop-in before `daemon-reload` | must | ongoing | script | command: `systemd-analyze --recursive-errors=no verify <unit>` | lab-tested | The plain form ends with 0 for typing mistakes.
NEW | Prove that the running process has the new settings | rec | ongoing | script | command: file in `DropInPaths`, `NeedDaemonReload=no`, start time later than the file (section 6) | lab-tested | `show` prints the new values before the restart. On 24.04 and Debian 12 `NeedDaemonReload` misses a new drop-in folder.
NEW | Ask one unit per call, `LoadState` first | must | ongoing | script | nothing | lab-tested | `is-active A B` gives 0 when one is active. A missing unit says `Result=success`.
NEW | Time limit on your own oneshot jobs | must | once | built-in | value: `TimeoutStartSec=15min` | lab-tested | Without it one hang stops the job for ever.
NEW | Time limit on `apt-daily.service` | must | once | built-in | file of section 11 | lab-tested (test units) | A hung download stops all updates (public reports in the topic 18 notes, still unfinished).
NEW | Time limit with clean-up on `apt-daily-upgrade.service` | rec | once | built-in | file of section 11 | lab-tested (test units) | The limit alone kills only the shell script.
NEW | A time of its own for each server | rec | once | built-in | values: `RandomizedDelaySec=`, `FixedRandomDelay=yes` | lab-tested | No constant hour in the source code, and the hour stays the same after a reboot.
NEW | Boot removes temporary files | must if a temporary sudo rule is used | once | built-in | file `/etc/tmpfiles.d/00-<tool>.conf` with an `r!` line | lab-tested | The removal timer dies with a reboot.
NEW | Repair lines for sshd in the rollback script | must with 3.8 | once | script | lines of section 8 | lab-tested on 24.04 (topic 22 notes) | Restoring the file does not revive a failed socket.
NEW | No `ListenAddress` with a specific address on Debian | must | once | script | nothing, a check | lab-tested with sshd 9.6 and 10.2, not on Debian | sshd starts before the address exists, ends with 255, and is never restarted.
NEW | sshd that heals itself on Debian | opt | once | built-in | file of section 8 | lab-tested with sshd 9.6 and 10.2, not on Debian | Status 255 is never restarted by default.
NEW | Wait for apt before every reboot | must | ongoing | script | command (topics 3 and 15 notes) | lab-tested (logind's check) | 26.04 and Debian 13 refuse the reboot, 24.04 and Debian 12 cut dpkg off. Never `-i` or `--force`.
NEW | Report the bind rules as "not enforced" on 24.04 and Debian 12 | rec | once | script | nothing | verified | A build option, systemd says nothing.
NEW | Longer `IPAddressDeny=` list with localhost and IPv6 | opt | once | built-in | lines of section 5 | verified, needs a live test | Second wall behind Xray's own rules.
NEW | One log instead of two on Ubuntu | opt | once | built-in | command: purge rsyslog, or the file `/etc/systemd/journald.conf.d/syslog.conf` with `ForwardToSyslog=no` | lab-tested | rsyslog keeps five weeks, without a size limit. In a numbered file the line has no effect.
NEW | Never use `systemctl revert` in the tool | must | ongoing | script | nothing | lab-tested | It also deletes the installer's and the provider's drop-ins.
NEW | Never set `WatchdogSec=`, `FailureAction=reboot`, `StartLimitAction=reboot` on Xray | must | once | built-in | nothing | lab-tested (`WatchdogSec=`), verified | Each one turns a small fault into a loop.

## 1. Cross-check of the finished notes 01, 02, 03, 05, 08, 17, 21, 22, 23, 24

### Takeaway

The syntax is sound. All directives that the ten notes put into unit files exist in all four versions, and every unit and drop-in they propose loads on 252 without a warning. The mistakes are in what a command is taken to *prove*. Thirteen places need a change. Three of them can hurt: a rollback text that breaks on Debian 12, a temporary sudo rule that survives a reboot, and a check that calls a rollback "armed" or "cancelled" without proof.

### Cited Findings

**How it was checked** (lab-tested unless marked)

- A script pulled every `Name=value` pair and every command line out of the ten files: 87 unit directives, 31 settings of other systemd config files (journald, resolved, timesyncd, system.conf), 166 different commands.
- Directives: compared with the parser tables in the source of 252.39, 255.4, 257.13 and 259.9.
- Units and drop-ins: topic 8's `xray.service` with `10-donot_touch…`, `20-restart.conf` and `30-hardening.conf`, topic 3's `10-repair.conf` and the two end-of-life units went through `systemd-analyze --recursive-errors=no verify` with the real programs of 252.5, 255.4, 257.9 and 259.9. All clean, exit 0.
- Timer expressions: all of them through `systemd-analyze calendar` of the same four programs. Same answer from each:

| Expression | Read as | Verdict |
|---|---|---|
| `*-*-* 6,18:00`, `*-*-* 6:00` | 06:00 and 18:00; 06:00 | right |
| `*-*-* 01,13:30` | 01:30 and 13:30 | right |
| `*-*-* 01:30,13:30` (round 1) | **01:13:30 and 01:30:30** | wrong, as topic 21 says |
| `2031-05-29 12:00` | that day, once | right |
| `<YYYY-MM-DD HH:MM:SS> UTC` | that moment, once | right |
| the same with a time in the past | `Next elapse: never`, **exit 0** | the check by exit code does not catch it |

- Commands: options compared with the man pages and option tables of the four versions. All options that the ten notes use exist in 252.

**Places that need a change**

| Note, line | It says | Finding | Better |
|---|---|---|---|
| **02**, 744-776 (firewall rollback) | "Go on only if the exit status is 0" | **Not enough.** `systemd-run` also ends with 0 when the time is already past, and then the timer never fires (section 2, lab-tested here). With the line as printed this cannot happen. It can as soon as a tool computes the time on the laptop, or somebody drops the `UTC` | after arming: `systemctl is-active fw-rollback.timer` must print `active` |
| **02**, 776; **17**, 318 | "check that it is disarmed: `is-active` prints `inactive`" | not a proof. It prints `inactive` as well after the rollback has *fired* | the mark file of section 2, or the exit status of `stop`: 0 or 5 |
| **01**, 865-871; **22**, 286; **23**, 315 | rollback as `/bin/sh -c '…; …'` | **Breaks on Debian 12** after a `daemon-reload`: `;` turns into `\;`, and the second command never runs (section 2, lab-tested here with 252.5). Fine on the other three | a script file on every release |
| **01**, 502 (temporary sudo rule) | the timer removes it after an hour; "does not survive a reboot, so also delete the file at the end" | **A hole that can stay.** If the tool dies and the box reboots, free sudo remains | one `r!` line in `tmpfiles.d` (section 2) |
| **08**, 65, 315, 539, 561; **24**, 695 | on 24.04 "`any` matches any port with a positive value", so UDP kept working | wrong reason. Ubuntu 24.04 and Debian 12 are built without the BPF part, so `SocketBindDeny=` is **not enforced at all** there, and nothing says so (section 5). The comment "the only TCP port it may bind is 443" is true on 26.04 and Debian 13 only, and so is "they break UDP" in note 24 | keep the lines, they do no harm. Report them as "not enforced" on 24.04 and Debian 12 |
| **17**, 254 | `systemd-analyze verify` "finds unknown options" | it prints them but **ends with 0**. A tool that looks at the exit code sees nothing | `systemd-analyze --recursive-errors=no verify <unit>` ends with 1 on every warning, also in drop-ins (since 250) |
| **17**, 45 and 963 | `--collect` "should not block the next arming" | true, but it also hides the failure: `systemctl --failed` is empty, and `show` says `Result=success` (sections 2 and 11, lab-tested here) | leave it out, run `reset-failed` before arming |
| **17**, 291 and 963 | two limits in one timer (`--on-active` and `--on-calendar`) as a safety net | both are kept, but the script then runs **twice** (section 2, lab-tested here) | one limit on the uptime clock (`--on-boot=`) |
| **17**, 630 | `systemctl list-units --all '<tool>-*'` must print nothing | not true once the tool installs its own timer (topic 3's end-of-life timer) | use a name of its own for rollbacks: `<tool>-rollback*` |
| **22**, 473 and 494; **23**, 534 | `systemctl is-active A B` | the exit code is 0 as soon as **one** of them is active (section 7, lab-tested here). The notes read the words, which is right; a script would read the code | one call per unit |
| **03**, 624 | `is-enabled apt-daily.timer apt-daily-upgrade.timer` prints `enabled` twice | says nothing about "running". Line 557 stops both timers during the setup. If the tool dies in between, they stay stopped until the next reboot, and this check still says `enabled` | add `systemctl is-active` for each. Start them again in the clean-up path of the tool |
| **23**, 538 | `journalctl -b -u systemd-sysctl … \| grep -iE 'fail\|error\|invalid'` finds nothing: pass | misses the most common case. A key that does not exist gives `Couldn't write '1' to '…', ignoring: No such file or directory` (lab-tested, three versions) | `journalctl -b -p warning -u systemd-sysctl -u systemd-modules-load` must print `-- No entries --` |
| **05**, 484-487 | `sshd -t && systemctl restart ssh` after a new host key; "needs a live test" because the lab used a reload signal | the signal *is* the reload: sshd starts itself again and reads the keys (verified, `sighup_restart()`). So the tested way is also the safer one | `sshd -t && systemctl try-reload-or-restart ssh` |

**What a mistake in a unit file does** (lab-tested with `verify` of 252.5, 255.4, 257.9 and 259.9; the same on all four)

| Mistake | Effect | `verify` | `--recursive-errors=no verify` |
|---|---|---|---|
| unknown name, name in the wrong section (`StartLimitIntervalSec=` in `[Service]`) | this line is ignored, the unit runs without it | 0, prints a warning | **1** |
| wrong value (`ProtectSystem=strickt`) | the same | 0, prints a warning | **1** |
| a value that this version does not know yet: 252 and 255 `ProtectControlGroups=strict`, `PrivateTmp=disconnected`, `PrivateUsers=full`, `ProtectHostname=private`; 257 the last two | the setting falls back to **off**, not to the old "yes". Write the old value first and the new one on the next line | 0, prints a warning | 1 |
| second `ExecStart=` without an empty one before it, no `ExecStart=` at all, relative `WorkingDirectory=`, `Type=oneshot` with `Restart=always`, a `%` before a letter that systemd does not know (`date +%F`) | **the unit does not load**, `LoadState=bad-setting`. After the next stop or reboot it does not come back | 1 | 1 |
| a `%` before a letter that systemd does know (`date +%s`, `%H`, `%M`, `%d`) | **silently replaced** by something else (`%s` is the user's shell, `%H` the host name). Always write `%%` in unit files | 0 | 0 |
| program does not exist | loads, fails at the start | 1 | 1 |

So a typing mistake in the sandbox file costs protection and nobody notices, and a mistake in `ExecStart=` costs the service. Run the strict form before every `daemon-reload`. It works on a file that is not installed yet: `systemd-analyze --recursive-errors=no verify /path/to/xray.service`, with the drop-in folder next to it.

**Small remarks**

- **22**, 463; **23**, 527: `systemctl is-system-running --wait` waits for ever if one job hangs (lab-tested here). Put `timeout 300` in front of it.
- **21**, 1822: `systemctl reload sshd`. On 24.04 the name `sshd` exists only while `ssh.service` is enabled, and it is not (topic 1 notes). Always `ssh`.
- **05**, 103: "the network stage has `Before=sshd.service`". On Ubuntu 24.04 this line has no effect, for the same reason. The result is right anyway, because of `Before=sysinit.target`: `ssh.socket` starts after that.
- **24**, 277: "is the network up before the firewall? No." Right for networkd. Section 9 has the two harmless exceptions.
- **03**, 39: `systemd-run --wait -p After=apt-daily-upgrade.service true` is valid on all versions, but it waits only for a job that is *starting* (lab-tested here: 5 seconds for a starting oneshot, none for a running service). `apt-daily-upgrade.service` is a oneshot, so that covers its whole run. It does not cover an `apt` that somebody started by hand. The note's own way is better.

**Answers to open points in these notes**

- **23**, 318 ("keep `$` and `%` out of the command text … not tested"): `%` is safe. `$` is not: it even changes its meaning at a `daemon-reload` (section 2, lab-tested here).
- **01**, 826 (`StateChangeTimestamp`, "own knowledge, not tested"): right. systemd sets it at every change of state, and a reload is one (verified, `unit_notify()` in 252 and 259). `--timestamp=unix` works since 251.
- **21**, 1716 (several drop-ins contradict each other): the later file name wins, per setting. One file for restart settings, one for the sandbox, no more.

### Inferences

- None of the notes uses a directive that is dangerous by itself. If only one thing is taken over from this section, take the check after arming a rollback.

### Gaps

- The line numbers are those of 2026-12-22, 17:15 UTC. Notes 15, 16, 18 and 19 were not part of the task; what I saw in passing is under "For other topics".

## 2. Rollback timers: "undo this in N minutes unless cancelled"

### Takeaway

A `daemon-reload` restarts an `--on-active=` countdown because of a known, unfixed gap in systemd. Use a deadline that is a fixed point: the uptime (`--on-boot=`) or an absolute time. Both hold on all four versions (lab-tested here). Put the undo commands into a script file. Check that the timer is `active` after you armed it.

### Cited Findings

**Why the countdown starts again** (verified: `src/core/timer.c` in 252.39, 255.4, 257.13 and 259.9; upstream [`main`](https://github.com/systemd/systemd/blob/main/src/core/timer.c), read on 2026-12-22, still has the same lines)

- A reload writes the state of all units to memory, throws every unit away and loads it again. After that, `timer_coldplug()` calls `timer_enter_waiting()` for each timer that was waiting. At that moment the new object still has the state `TIMER_DEAD`.
- For `OnActiveSec=`, `timer_enter_waiting()` counts from the start time of the timer only if the timer is active, and else from "now":

  ```c
  case TIMER_ACTIVE:
          if (state_translation_table[t->state] == UNIT_ACTIVE)
                  base = UNIT(t)->inactive_exit_timestamp.monotonic;
          else
                  base = ts.monotonic;          /* after a reload it always lands here */
  ```

- The start time was saved and restored correctly. The code just does not look at it here.
- For `OnCalendar=` the same mistake was fixed in May 2023 (upstream commit `6546045f`, in 254, also in Debian's 252.39). Its message says that a timer could be pushed into the future for ever by frequent reloads ([copy of the patch](https://git.almalinux.org/rpms/systemd/src/branch/c9s/0293-core-timer-Always-use-inactive_exit_timestamp-if-it-.patch)). Nobody did the same for `OnActiveSec=`.
- Upstream reports: [issue 31914](https://github.com/systemd/systemd/issues/31914) ("`daemon-reload` causes `OnActiveSec` timers to fire again", seen on Ubuntu 22.04; it also says that `OnBootSec=` and `OnStartupSec=` are not affected) and [issue 31945](https://github.com/systemd/systemd/issues/31945) (a timer with `OnActiveSec=` and `OnCalendar=` fires again after a reload).

**What else can disturb a transient timer**

| Event | `--on-active=300` | `--on-calendar=<absolute time>` | `--on-boot=<uptime + 300>` | Evidence |
|---|---|---|---|---|
| `systemctl daemon-reload` (41 and 43 packages of the two images run it in their install script) | starts again from zero | does not move | does not move | lab-tested here on all four versions; the first two also in the topic 22 notes |
| `systemctl daemon-reexec` (every upgrade of `systemd` and of `libc6` runs it) | starts again from zero | does not move | does not move | effect lab-tested here on all four versions; who runs it: `systemd.postinst` and `libc6:amd64.postinst` in both images |
| The clock is set forward past the deadline | no effect | fires at once | no effect | source, `timer_time_change()` |
| The clock is set back by an hour | no effect | fires an hour late | no effect | source |
| The time is already past when you arm it | – | **never fires**, exit 0, only a warning | fires at once | lab-tested here on all four versions, see below |
| End of the SSH session | no effect: the units run in `system.slice`, not in the session | the same | the same | lab-tested (topic 22 notes) |
| Reboot | gone: the unit files live in `/run/systemd/transient` | gone | gone | lab-tested (topic 22 notes) |
| `needrestart` after a library update | no effect: a waiting timer has no process | the same | the same | inference |

- *Time already past.* `systemd-run` only prints `Specified calendar expression is in the past, proceeding anyway.` and ends with 0. The timer is then `inactive` and never fires, on all four versions (lab-tested here). A comment in `src/run/run.c` promises that the job starts right away. It does not. Causes in practice: `UTC` forgotten on a server with another time zone, or a clock that jumped.
- With `--on-boot=` this case is safe: a deadline that lay 60 seconds back fired at once, on all four versions (lab-tested here). The man page: "If a timer configured with `OnBootSec=` or `OnStartupSec=` is already in the past when the timer unit is activated, it will immediately elapse […]. This is not the case for timers defined in the other directives." (verified: [systemd.timer(5)](https://manpages.ubuntu.com/manpages/noble/en/man5/systemd.timer.5.html))
- `OnBootSec=` counts from 0 on the kernel's uptime clock on every machine that is **not a container** (verified: `case TIMER_BOOT`, "CLOCK_MONOTONIC equals the uptime on Linux"). In a container it counts from the start of systemd, and the deadline can lie hours away (seen here in a test in which 257 and 259 took themselves for a container). So `systemd-detect-virt --container` must print `none`. On a KVM server it does. Otherwise use the absolute time.

**The command text can change after a reload on Debian 12.** systemd 252 stores a transient command with a backslash before `$` and `;`. When it reads the file again at the next `daemon-reload`, it keeps the backslash. So `/bin/sh -c 'mv a b; systemctl reload ssh'` turns into `mv a b\; systemctl reload ssh`. The second command becomes an argument of the first and never runs. Worse: the unit can still end with `Result=success` (lab-tested here with 252.5: `echo first; echo second` printed `first echo second`; the same code is in Debian's 252.39). 255 and later leave `;` alone.

- `$` in a `systemd-run` command changes its meaning at a reload too, on every version (lab-tested here; this answers the open point in the topic 23 notes). `%` is safe: `date +%F` works before and after.

  | You write | Before a reload the shell gets | After a reload: 252 | After a reload: 255 and later |
  |---|---|---|---|
  | `$x` inside a longer text | `$x` | `\$x`, so the plain text `$x` | `$x` |
  | `${x}` | **nothing**: systemd replaces it by its own (empty) variable | broken like `$x` | `${x}` |
  | `$$x` | `$x` | broken | `$$x`: the process number and an `x` |
- With a script file none of this matters. That is the reason to use one on every release.

**`--collect` and two limits in one timer** (both questions came from the topic 17 notes; lab-tested here on all four versions)

- `--collect` sets `CollectMode=inactive-or-failed` on the timer and on the service. A rollback that failed is then unloaded like one that worked, and the name is free again. The price: `systemctl --failed` no longer shows it, only the journal does. Without it, arming the same name after a failed rollback ends with 1 (`Unit … was already loaded or has a fragment file`). With `reset-failed` before arming it works, and you keep the trace. Better leave `--collect` out.
- `--on-active=` and `--on-calendar=` in one call are both kept, and the first one that comes fires. But the second one can fire too. After the service has ended, systemd computes the next time again. A deadline that is still ahead starts the rollback a second time: with limits at 8 and 14 seconds the script ran twice on every version. So with two limits the script must stop its own timer in its first line. With `--on-boot=` one limit is enough.

**The pattern**

```sh
# on the server, as root; N is the name, the same for arm and disarm
N=<tool>-rollback

# 1. the undo script (only root can read or change it), each line safe to run twice
( umask 077; cat > /root/$N.sh ) <<'END'
#!/bin/sh
touch /run/<tool>-rollback.fired
<undo commands>
END

# 2. arm: 300 seconds from now, counted on the uptime clock
systemctl stop $N.timer 2>/dev/null; systemctl reset-failed $N.service 2>/dev/null; rm -f /run/$N.fired
systemd-run --unit=$N --timer-property=AccuracySec=1s \
  --on-boot=$(( $(cut -d. -f1 /proc/uptime) + 300 ))s /bin/sh /root/$N.sh

# 3. go on only if this prints "active"
systemctl is-active $N.timer

# 4. cancel after the test over a fresh connection
systemctl stop $N.timer; echo $?          # 0: it was still loaded. 5: it was gone, so it has fired
test ! -e /run/$N.fired && echo cancelled  # this line is the proof
```

- Lab-tested here on all four versions (with `systemctl --user`, see "Not done" at the end): arm, cancel, arm again with the same name, fire, cancel too late. It fired once, on the second, in spite of two reloads and a `daemon-reexec`.
- The other good form is `--on-calendar=@$(( $(date +%s) + 300 ))`: seconds since 1970, no time zone, no space, no quotes. It passed the same tests. Use it when `systemd-detect-virt --container` does not print `none`. Topics 22 and 23 tested the longer way to write it, `--on-calendar="$(date -u -d '+5 minutes' '+%F %T') UTC"`, on booted servers.
- `stop` ends with 5 when the timer has fired and is gone. Exit 0 alone is no proof: while the undo script runs the timer is still loaded, `stop` ends with 0, and the script goes on to its end (all lab-tested here). That is why the script leaves a mark in `/run`.
- `AccuracySec=` is 1 minute by default. Without the `1s` the rollback may come up to a minute late.
- A `systemctl daemon-reload` in the undo script itself is harmless: the script ran once (lab-tested here).
- Arming a name that is already armed ends with 1 and changes nothing. So the `stop` in step 2 is needed.

**The alternatives and their weak points**

| Way | Good | Weak |
|---|---|---|
| `systemd-run --on-active=300` | simple | restarts at every reload; a package upgrade in the background is enough |
| `--on-calendar=` with an absolute time | no reload problem | wrong clock or time zone: never fires, and nothing says so except the check in step 3 |
| `--on-boot=` with uptime plus delay | no clock, no reload problem, fails towards "fires now" | wrong inside a container |
| A service that sleeps: `systemd-run --unit=$N /bin/sh -c 'sleep 300; exec /bin/sh /root/<tool>-rollback.sh'`, cancel with `systemctl stop $N.service` | no timer at all, so no reload and no clock problem (lab-tested here: a reload and a `daemon-reexec` did not disturb it); `is-active` tells the truth | a stop in the wrong second kills the undo half-way; `needrestart` may restart the service after a libc upgrade, and the sleep with it; not in `list-timers`; on Debian 12 this text breaks at a reload only after it has started, which does no harm |
| `nohup sh -c 'sleep 300; …' &` in the SSH session | needs nothing | lives in the scope of the session. It survives a logout only because `KillUserProcesses=no` is the default (verified, `logind.conf` in both images). No name, no state, no log. Cancelling needs the process number |
| `at` | made for this | not installed (topic 2 and 17 notes) |

**Surviving a reboot.** A transient unit cannot. A real unit file can. Both files pass `systemd-analyze verify` on all four versions (tested here); the behaviour needs a live test:

```ini
# /etc/systemd/system/<tool>-rollback.timer
[Unit]
Description=Deadline for the last change
[Timer]
OnActiveSec=5min
OnCalendar=@<epoch seconds of the deadline>
AccuracySec=1s
[Install]
WantedBy=timers.target

# /etc/systemd/system/<tool>-rollback.service
[Unit]
Description=Undo the last change unless it was confirmed
[Service]
Type=oneshot
ExecStart=/bin/sh /var/lib/<tool>/rollback.sh
```

- Arm with `systemctl daemon-reload && systemctl enable --now <tool>-rollback.timer`. After a reboot `OnActiveSec=` counts five minutes from the start of the timer at boot.
- `is-active` proves nothing for a timer from a unit file: when its only date is over, it stays `active` and never fires (lab-tested here). Ask `systemctl show -p NextElapseUSecRealtime -p NextElapseUSecMonotonic <name>.timer` instead.
- The danger is larger than the gain: a file that is left behind undoes your setup five minutes after every boot. The script must end with `systemctl disable --now <tool>-rollback.timer`, and the final check of the setup must prove that no such file exists.

**A temporary file that must not outlive a reboot.** Topic 1 adds a sudo rule without a password for one hour and removes it with a timer. If the server reboots within that hour, the timer is gone and the rule stays for good. One line closes that hole:

```
# /etc/tmpfiles.d/00-<tool>.conf
r! /etc/sudoers.d/91-tmp-<admin>
```

`r!` deletes the file at boot and at no other time, before `sysinit.target`, so before anybody can log in (verified: `systemd-tmpfiles-setup.service` of all four versions; lab-tested with the real `systemd-tmpfiles` of 252, 255, 257 and 259 in a test folder: without `--boot` the file stays, with it the file is gone). Leave the line there for good. Use it only for files that must never exist after a boot. Never point it at the hardening file of sshd: a line that you forget would open the server again at the next reboot. Undo: delete the line.

### Inferences

- For a throwaway VPN box: one transient timer for the sshd change and one for the firewall are enough. Whether they are a must or only recommended is for topics 1 and 2 to say. The variant that survives a reboot is overkill. "Never reboot while a rollback is armed" is one line in the tool.
- What an attacker gains from knowing the pattern: nothing on the server. Somebody who can block your connection for five minutes can make the rollback fire. Then the server is as open as before the step, and the tool has to report "not done" (topics 17 and 24 say the same).

### Gaps: live tests 1 to 3

What is left after the tests here:

1. On a booted 24.04 and 26.04, as root and without `--user`: arm with uptime + 120, set the clock back with `date -s '-1 hour'`, run `daemon-reload`. Pass: it fires 120 to 122 s after arming.
2. The unit files that survive a reboot, if somebody wants them after all: arm, reboot at once, wait. Expected: it fires five minutes after the timer has started at boot, once.
3. On a real Debian 12 (252.39): arm `/bin/sh -c 'touch /run/a; touch /run/b'`, `daemon-reload`, wait. Expected as here with 252.5: no `/run/b`.

## 3. Timers for recurring jobs

### Takeaway

A timer plus a `Type=oneshot` service is the right tool for every job on this box. Four settings decide whether it is reliable without attention: `Persistent=yes`, a time limit on the service, a per-server time (`RandomizedDelaySec=` with `FixedRandomDelay=yes`), and a check of the expression with `systemd-analyze calendar`. The best news: this box needs few timers of its own. Ubuntu's update timers can stay as they are (topic 3 notes).

### Cited Findings

**A pair that works on all four versions** (passes `systemd-analyze --recursive-errors=no verify` on 252.5, 255.4, 257.9 and 259.9, tested here)

```ini
# /etc/systemd/system/<tool>-<job>.timer
[Unit]
Description=<what it does>
[Timer]
OnCalendar=*-*-* 03:00
RandomizedDelaySec=3h
FixedRandomDelay=yes
AccuracySec=1s
Persistent=yes
[Install]
WantedBy=timers.target

# /etc/systemd/system/<tool>-<job>.service
[Unit]
Description=<what it does>
[Service]
Type=oneshot
TimeoutStartSec=15min
ExecStart=<absolute path>
```

`systemctl daemon-reload && systemctl enable --now <tool>-<job>.timer`. Enable the timer, not the service: an enabled service runs at every boot instead.

**`OnCalendar=`: how to write it, how to check it** (all tested here with the real `systemd-analyze` of 252.5, 255.4, 257.9 and 259.9; same results)

| Expression | Means |
|---|---|
| `*-*-* 04:30` | every day at 04:30:00 |
| `*-*-* 01,13:30` | 01:30 and 13:30 |
| `*-*-* 01:30,13:30` | **01:13:30 and 01:30:30**. The comma list belongs to the minutes. For two unrelated times write two `OnCalendar=` lines |
| `Mon *-*-* 03:00` | every Monday |
| `*-*~01 03:00` | last day of the month |
| `*:0/15` | every 15 minutes |
| `2026-12-23 10:00:00 UTC`, `@1798000000` | once |
| `Tue 2026-12-23` (that day is a Wednesday) | never. Only 259 prints a warning |
| `25:00`, `every day` | error, exit 1 |

- `systemd-analyze calendar --iterations=3 '<expression>'` shows the next runs. **Exit 0 does not mean "good"**: a date in the past or an impossible weekday also exits 0 and prints `Next elapse: never`. So test for the exit code *and* for the word `never`.
- Without a zone the time is local time. In a zone with daylight saving a job at 02:30 is skipped once a year (tested: `*-*-* 02:30 Europe/Berlin` jumps from 27 to 29 March 2027). UTC, the default on servers, has no such day.
- In a drop-in, `OnCalendar=` adds to the old value. An empty `OnCalendar=` first removes all old expressions, the monotonic ones such as `OnBootSec=` too ([systemd.timer(5)](https://manpages.ubuntu.com/manpages/noble/en/man5/systemd.timer.5.html), lab-tested here).

**What each setting does** (verified: systemd.timer(5) of 252 and 259, `src/core/timer.c`; the first three lines also lab-tested here on all four versions)

| Setting | Since | Meaning | Default |
|---|---|---|---|
| `Persistent=` | 212 | Remembers the last run in `/var/lib/systemd/timers/stamp-<name>.timer`. A run that was missed while the box was off is made up once after the boot. Works with `OnCalendar=` only | no |
| `RandomizedDelaySec=` | 229 | Adds 0 to N at random, drawn again for every run, and again at every `daemon-reload` | 0 |
| `FixedRandomDelay=` | 247 | The same extra delay every time. It is computed from the machine ID, the user and the name of the timer | no |
| `RandomizedOffsetSec=` | 258 | Like the two above together, but it also holds when the box was off. Only on Ubuntu 26.04 | 0 |
| `AccuracySec=` | 209 | How late systemd may be, to bundle wake-ups | 1 min |
| `OnBootSec=`, `OnUnitActiveSec=` | – | "15 minutes after boot", "one day after the last run". No clock needed, nothing is remembered over a reboot | – |
| `DeferReactivation=` | 257 | If a run takes longer than the interval, wait for the next regular time instead of starting again at once | no |

**After a long downtime, and when the clock jumps** (the behaviour at a jump of the clock comes from the source, `timer_time_change()`; the rest is lab-tested here on all four versions)

- However many runs were missed, a timer makes up exactly one, and only with `Persistent=yes`. Without it, it waits for the next regular time. This also holds for a date that lies in the past: topic 3's end-of-life timer (`OnCalendar=<one date>`, `Persistent=true`) fires once after a downtime over that date.
- `active` proves nothing here either: a timer whose only date is over, and that has nothing to make up, stays `active` and never fires.
- The made-up run comes at boot plus the random delay, not at once. With `RandomizedDelaySec=12h` (Ubuntu's `apt-daily.timer`) that can be half a day after the boot.
- The clock jumps forward over a planned time: the timer fires once, at once. The clock jumps back: the timer waits for the new clock to reach the planned time. A stamp file from the future is ignored with a warning.
- `OnCalendar=` timers are ordered after `time-sync.target`. By default nothing delays that target, because `systemd-time-wait-sync.service` (24.04) and `chrony-wait.service` (26.04) are not enabled (verified: unit files and `*.wants` folders of both images). So right after a boot a timer can act on a wrong clock. On a KVM guest the clock comes from the host and is close enough.
- A timer never starts a service that is still running. A job that hangs for ever therefore stops all later runs, with no message. `Type=oneshot` has no time limit by default, so **set `TimeoutStartSec=`**: in the test the hanging job ran once in 14 seconds, the same job with `TimeoutStartSec=2` came back every 3 seconds. (`RuntimeMaxSec=` has no effect there.)
- Do not set `RemainAfterExit=yes` on a job of a timer. It runs once and then never again.
- A timer with only `OnUnitActiveSec=` never starts, because there is no first run to count from. It is `active` all the same. Add `OnBootSec=`.

**A different but stable time for every server**

| Way | Works on | Can a reader of the code compute the time? | Remark |
|---|---|---|---|
| `RandomizedDelaySec=<window>` + `FixedRandomDelay=yes` | all four | no, only with the machine ID | The file is the same on every server, which makes the check easy. Two servers cloned from one snapshot share the time (lab-tested here: four managers with the same, empty machine ID all chose 05:51:14) |
| `RandomizedOffsetSec=<window>` | 26.04 only | no | elsewhere it is ignored with a warning, and then all servers run at the same minute |
| The tool draws a random time once and writes it into `OnCalendar=` | all four | no | The check must compare with the value kept for this server, not with a constant |
| Leave `AccuracySec=1min` | all four | – | spreads over one minute only |

- See the real next run: `systemctl list-timers <tool>-<job>.timer`.
- For the automatic reboot this does not apply: the time is an option of unattended-upgrades. Topic 3 proposes `now` or a random minute.

**Is it done? Read-only checks**

```sh
systemctl is-enabled <name>.timer        # enabled
systemctl is-active <name>.timer         # active
systemctl show <name>.timer -p NextElapseUSecRealtime -p LastTriggerUSec -p Result
systemctl show <name>.service -p Result -p ExecMainStatus -p ExecMainExitTimestamp
```

An active timer says nothing about the job. `Result=success` of the *service* with a recent date does. Undo, in this order: `systemctl disable --now <name>.timer`, `systemctl clean --what=state <name>.timer` (deletes the stamp file; verified: systemd.timer(5) of all four versions), delete both files, `systemctl daemon-reload`. A stamp that stays behind makes a timer of the same name fire at once when you install it again a day later.

### Inferences

- Needed on this box: `Persistent=yes` where a missed run matters, `TimeoutStartSec=`. Nice: a time per server. Overkill: `AccuracySec=1us`, `WakeSystem=`, `DeferReactivation=`.
- A fixed time in open code is a weak moment only if the job makes the server weaker or visible. A reboot is visible from outside. A log clean-up is not.
- cron adds nothing here and is missing on the minimal images (topic 21 notes).

### Gaps

- Jumps of the clock were not tested, because the clock of the sandbox belongs to everybody. Live test 1 covers one case.

## 4. Restart policy for a service that nobody watches

### Takeaway

The rule for a forgotten box: never let systemd give up. `StartLimitIntervalSec=0` does that. A growing delay keeps an endless crash loop cheap. Exit 23 of Xray (broken config) stays the one deliberate stop. And `OnFailure=` works differently from what round 1 said: since systemd 254 it fires at every crash.

### Cited Findings

**How a unit ends up dead for ever**

| Cause | What you see | Does it heal by itself? |
|---|---|---|
| Start limit reached: more than 5 starts within 10 s (the default) | `Start request repeated too quickly.`, `failed`, `Result=start-limit-hit` or the last error | No. Not even when the cause is gone (lab-tested, topic 8 notes). A manual start works again after the 10 s, or at once after `reset-failed`. A reboot clears it |
| The exit status is in `RestartPreventExitStatus=` (Xray: 23) | `failed`, `NRestarts=0` (lab-tested here, also with `Restart=always`) | No, on purpose |
| Clean exit with `Restart=on-failure` (Xray ends with 0 on SIGTERM; lab-tested, topic 8 notes) | `inactive`, `Result=success` | No |
| A unit in `Requires=` or `BindsTo=` failed | `inactive`, `Result=success`, `NRestarts=0` (lab-tested here) | No. `Restart=always` is not used, because the service never ran |
| A fatal mistake in a drop-in (section 1) | at first nothing: the running service goes on, only `LoadState=bad-setting` tells. After the next crash `Failed to schedule restart job: Unit … has a bad unit file setting.` and `failed`, also with `Restart=always` (lab-tested here, all four versions) | No |
| Never enabled, or masked | fine until the next reboot | No |
| `ssh.socket` on Ubuntu after five failed starts of sshd | nothing listens on the SSH port | No (lab-tested, topic 22 notes) |

Defaults, verified in `system.conf` of both images: `DefaultRestartSec=100ms`, `DefaultStartLimitIntervalSec=10s`, `DefaultStartLimitBurst=5`, `DefaultOOMPolicy=stop`. The limit counts every start, also your own `systemctl restart`. A tool that restarts a service six times within ten seconds locks itself out: the sixth `restart` stops the running service and is then refused, exit 1, `Result=start-limit-hit`. After the ten seconds a plain `start` works again, without `reset-failed` (lab-tested here, all four versions).

**The settings and their price**

| Setting | Since | What it does | What it costs | For this box |
|---|---|---|---|---|
| `Restart=on-failure` | – | restarts after a bad exit status, a signal, a timeout, an OOM kill | nothing | needed; Xray's unit has it |
| `Restart=always` | – | also after a clean exit. Not after `systemctl stop`. `RestartPreventExitStatus=` still counts | nothing | nice: it closes the gap "somebody sent SIGTERM" |
| `RestartSec=` | – | pause before the restart | the pause is downtime at every crash | 1 to 5 s |
| `StartLimitIntervalSec=0` in `[Unit]` | 229 | switches the limit off | a broken service loops for ever: CPU and log lines | needed |
| `RestartSteps=`, `RestartMaxDelaySec=` | 254 | the pause grows with every restart, up to the maximum | see below; ignored with a warning on Debian 12 | nice |
| `StartLimitAction=reboot` | 229 | reboots the box when the limit is reached | a service that cannot start then reboots the box again and again | no |
| `FailureAction=reboot` | 236 | reboots at the **first** failure, before any restart | worse | never |
| `RuntimeMaxSec=` | 229 | ends the service after a time, counts as failure | cuts all connections | overkill: the kernel reboots two or three times a month do the same (topic 3 notes) |
| `WatchdogSec=` | – | kills the service when it does not report in | Xray never reports in (no `sd_notify` in v26.11.9, verified by a search in its source), so systemd kills it with SIGABRT every time the limit is over (lab-tested here with a program that is silent in the same way) | never |
| `OnFailure=` | 201 | starts another unit | see below | only with an alert channel (topic 9) |

**Growing delay.** Formula in `service_restart_usec_next()`: `RestartSec × (RestartMaxDelaySec / RestartSec)^((n−1)/RestartSteps)`. With 2 s, 5 steps and 1 min the pauses are 2, 3.9, 7.8, 15.4, 30.4 and then always 60 s (computed; a run with 1 s, 3 steps and 8 s gave 1, 2, 4, 8, 8 on 255, 257 and 259, and always 1 on 252, lab-tested here). Two traps:

- The counter (`NRestarts`) goes back to zero only when the unit stops for good, at `reset-failed`, or at a reboot. It does not matter how long the service ran in between. After the sixth crash in the life of the unit every later one costs the full maximum. So keep the maximum small: one minute, not one hour. (verified in the source; a service can reset it with `RESTART_RESET=1` from 258 on, Xray does not)
- `RestartSec=5s` alone already keeps a service below the default limit: five starts then take more than 10 s. `StartLimitIntervalSec=0` is the clearer statement, and it also covers a tool that restarts often.

**Suggested drop-in.** Topic 8 tested `StartLimitIntervalSec=0` and `RestartSec=5s` with the real Xray. The growing delay was tested here with a dummy service on 255, 257 and 259:

```ini
# /etc/systemd/system/xray.service.d/20-restart.conf
[Unit]
StartLimitIntervalSec=0

[Service]
Restart=always
RestartSec=2s
# systemd 254 and later; leave these two lines out on Debian 12
RestartSteps=5
RestartMaxDelaySec=1min
```

If the author wants one file for all releases, topic 8's two lines are enough.

- Check (read-only): `systemctl show xray -p Restart -p RestartUSec -p RestartSteps -p RestartMaxDelayUSec -p StartLimitIntervalUSec -p NeedDaemonReload`. Done means `always`, `2s`, `5`, `1min`, `0` and `no`. Debian 12 does not print the two growth values (property names verified in `dbus-service.c` of all four versions).
- Apply: `daemon-reload`. Xray need not be restarted for this file: systemd itself reads these values when the process ends (lab-tested here: a running service got the file and a `daemon-reload`, then `kill -9`, and it came back; without the reload it stayed dead). Undo: delete the file, `daemon-reload`. Time: seconds.

- Why `[Unit]`: `StartLimitIntervalSec=` in `[Service]` is unknown and ignored, on all four versions (tested here).
- Cost of an endless loop at 60 s: about 1,440 starts and a few thousand log lines a day. At a fixed 5 s it is up to 17,000 starts (inference).

**`OnFailure=` changed in 254.** Round 1 says it fires only after the automatic restarts have stopped. Lab-tested here with a service that crashes every 2 seconds:

| | 252 | 255, 257, 259 |
|---|---|---|
| no start limit, 12 seconds | no alert | **6 alerts**, one for each crash |
| the same with `RestartMode=direct` | no alert (the setting is unknown there) | no alert |
| start limit after 3 starts | 1 alert | 4 alerts: three crashes and the end |

The reasons, from the source:

- 252: the code skips `OnFailure=` when a restart follows (`UNIT_NOTIFY_WILL_AUTO_RESTART`, `src/core/unit.c`).
- 255, 257, 259: before each automatic restart the unit passes through the state `failed` (sub-state `failed-before-auto-restart`), and every step into `failed` starts the `OnFailure=` unit. In a crash loop with 5 s that is an alert every 5 s. `OnSuccess=` behaves the same with `Restart=always`.
- `RestartMode=direct` (since 254) brings the old behaviour back. NEWS 254: with it "OnSuccess=/OnFailure= units will not be triggered until the service state has converged" (verified: [NEWS](https://github.com/systemd/systemd/blob/v259/NEWS)).
- With `StartLimitIntervalSec=0` and `RestartMode=direct` it never fires, because the unit never gives up. Then watch `NRestarts` instead: `systemctl show -p NRestarts --value xray`.

**"Active" is not "works".** `Restart=` sees only that the process ended. If Xray is alive but deaf, nothing happens. What limits the damage without a person: the reboot after kernel updates. A timer that looks for the listener and restarts the unit is topic 9's subject.

**Out of memory.** The kernel kills with SIGKILL, systemd marks the unit `Result=oom-kill`, and both `on-failure` and `always` restart it (verified: table in systemd.service(5), 259). `OOMPolicy=` needs no change for a single process. Leave `OOMScoreAdjust=` alone. A negative value makes the kernel pick another victim, and that is likely to be a package update that is just running (sshd protects itself with -1000, verified in its source). Topic 18 (notes still unfinished) shows what that can do: on 26.04 a kernel update that is killed this way leaves a broken boot image and reports success. Xray may die, because it comes back by itself.

**Read the result**

```sh
systemctl show xray -p ActiveState -p SubState -p Result -p ExecMainStatus -p NRestarts -p RestartUSec -p StartLimitIntervalUSec
```

Status 200 to 245 in `ExecMainStatus` comes from systemd, not from Xray. `226` = the sandbox could not be set up, `217` = the user does not exist, `203` = the program could not be started. The list: `systemd-analyze exit-status`.

### Inferences

- An attacker who knows the policy gains nothing. If he can crash Xray from outside, the growing delay helps him a little: the service is then away for up to a minute per crash. That is the reason for a small maximum.

### Gaps

- The growing delay was not tried with the real Xray. Live test 8: use the suggested drop-in, let another program hold port 443 for five minutes, and read the times from `journalctl -u xray -o short-monotonic`.

## 5. Sandboxing and resource control: what to know beyond topic 8's drop-in

### Takeaway

Topic 8's `30-hardening.conf` is good and complete enough. It loads without a warning on all four versions. Three things to know: (1) `SocketBindAllow=`/`SocketBindDeny=` do nothing on Ubuntu 24.04 and Debian 12, because systemd is built without BPF support there. (2) The number of `systemd-analyze security` is a checklist, not a measure. It ignores half of what matters here. (3) The one useful addition is a longer `IPAddressDeny=` list (IPv6, carrier NAT, and optionally the server's own localhost). Memory and task limits are not needed.

### Cited Findings

**Every directive of topic 8's file and the usual ones it leaves out**

"Points" is the share of the 10-point scale: weight divided by the sum of all weights, from `src/analyze/analyze-security.c`. The table of weights is identical in 252, 255, 257 and 259 (verified, all 81 rows compared).

| Directive | Since | Points | Remark for this box |
|---|---|---|---|
| `CapabilityBoundingSet=` (all but `NET_BIND_SERVICE`) | – | up to 2.4 | The biggest single gain. Several lines are **added together**, so a drop-in must start with an empty `CapabilityBoundingSet=` |
| `SystemCallFilter=` | 187 | up to 1.6 | see "system calls" below |
| `RestrictNamespaces=yes` | 233 | 0.7 | keep |
| `RestrictAddressFamilies=` | 211 | 0.4 of 0.7 | the rest needs a service without internet |
| `User=` (not root) | – | 0.35 | in the vendor unit |
| `PrivateNetwork=yes` | – | 0.44 | impossible for a proxy |
| `ProtectSystem=strict`, `ProtectHome=yes` | 214 (`strict` 232) | 0.18 each | keep |
| `PrivateTmp=yes`, `PrivateDevices=yes`, `DevicePolicy=closed` | –, 209, 208 | 0.18 each | keep |
| `ProtectKernelTunables=`, `ProtectKernelModules=`, `ProtectControlGroups=` | 232 | 0.18 each | keep. `ProtectControlGroups=strict` (257) is refused by older versions, see section 1 |
| `ProtectKernelLogs=`, `ProtectClock=` | 244, 245 | 0.18 each | keep |
| `NoNewPrivileges=yes` | 187 | 0.18 | in the vendor unit |
| `ProtectProc=invisible` | 247 | 0.18 | needs Linux 5.8, all four releases have it |
| `RestrictSUIDSGID=yes`, `SystemCallArchitectures=native` | 242, 209 | 0.18 each | keep |
| `PrivateUsers=yes` | 232 | 0.18 | breaks the bind on 443 (lab-tested, topic 8 notes) |
| `RestrictRealtime=yes`, no `AmbientCapabilities=` | 231, 229 | 0.09 each | |
| `LockPersonality=`, `MemoryDenyWriteExecute=`, `RemoveIPC=` | 235, 231, 232 | 0.02 each | keep |
| `ProtectHostname=yes` | 242 | 0.01 | |
| `ProcSubset=pid` | 247 | 0.002 | lowers the listen backlog (lab-tested, topic 8 notes). Leave out |
| `IPAddressDeny=` with a list of ranges | 235 | **0** | only `IPAddressDeny=any` counts for the score (tested here). Very useful all the same |
| `NoExecPaths=/` + `ExecPaths=` | 231 | 0 | very useful: a hijacked Xray cannot start a shell. The path must be the real one, otherwise status 203 |
| `SocketBindAllow=`, `SocketBindDeny=` | 249 | 0 | needs `+BPF_FRAMEWORK`, see below |
| `PrivateIPC=yes` | 248 | 0 | harmless |
| `RestrictNetworkInterfaces=` | 250 | 0 | needs `+BPF_FRAMEWORK`; no use with one network card. Overkill |
| `RestrictFileSystems=` | 250 | 0 | needs `+BPF_FRAMEWORK` and `bpf` in `/sys/kernel/security/lsm`. That is so on 26.04, not on 24.04. Overkill |
| `PrivatePIDs=yes` | 257 | 0 | unknown on 252 and 255. `ProtectProc=invisible` is enough |
| `RootDirectory=`, `DynamicUser=` | –, 232 | 0.04, – | overkill, and more that can break |

- Scores of topic 8's unit, computed here with `systemd-analyze security --offline=yes` (no server needed): 1.4 on 255, 257 and 259. On 252 the same file gives 1.6, because 252 does not count the private mount namespace. The protection is the same. So a check that compares the score with a fixed number must allow for the version.
- A test for the tool's own build pipeline: `systemd-analyze security --offline=yes --threshold=20 <unit file>` exits 1 when the score is above 2.0 (tested: 14 passes and 13 fails for this file). Since 250.

**Why `SocketBindDeny=` behaves differently on 24.04 and 26.04**

Topic 8 saw UDP work on 24.04 and fail on 26.04 with the same two lines, and thought the reason was the wording of the manual ("any port with a positive value"). The real reason is the build:

| | 24.04 | 26.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| `systemctl --version` | `-BPF_FRAMEWORK` | `+BPF_FRAMEWORK` | off | on |
| `SocketBind…=`, `RestrictNetworkInterfaces=`, `RestrictFileSystems=` | accepted, **not enforced**, for TCP too | enforced | not enforced | enforced |
| `IPAddressDeny=`, `IPAddressAllow=` | enforced | enforced | enforced | enforced |

- Verified for Ubuntu: the feature string inside `libsystemd-shared` of both images. Debian: the packaging changelog switched it on with 256~rc1. In the code `bpf_socket_bind_supported()` is a plain `return false` without the framework, and the refusal is logged at debug level only (`src/core/bpf-socket-bind.c`, 255).
- `IPAddressDeny=` uses another, older mechanism (`bpf-firewall.c`) that needs no build option. Topic 8 showed it working on both Ubuntu releases.
- What follows: keep the three lines, **with** `SocketBindAllow=udp`. On 24.04 they are only decoration. In a report say "not enforced on this release" instead of "done".
- Check: `systemctl --version | grep -o '[+-]BPF_FRAMEWORK'`.

**Longer address list (new, optional).** Topic 8's list has four IPv4 ranges. A client of the proxy, or a hijacked Xray, can still try the server's own localhost and IPv6. This passes `verify` on all four versions. It needs a live test:

```ini
[Service]
IPAddressAllow=127.0.0.53 127.0.0.54
IPAddressDeny=localhost link-local multicast
IPAddressDeny=10.0.0.0/8 172.16.0.0/12 192.168.0.0/16 100.64.0.0/10 fc00::/7
```

- `IPAddressAllow=` is looked at first, then `IPAddressDeny=`, everything else is allowed (verified: systemd.resource-control(5)). So the two addresses of the local DNS stub stay reachable while the rest of `127.0.0.0/8` is closed. Topic 8 found that closing localhost without this exception breaks every client.
- Why close localhost: a connection from Xray to `127.0.0.1:<SSH port>` passes the firewall and carries an address that fail2ban ignores by default. Xray's own rules block it already (topic 8). This is the second wall, for a bug or a wrong rule.
- `100.64.0.0/10` holds the metadata address of at least one large cloud (`100.100.100.200`, own knowledge).
- `localhost` means `127.0.0.0/8 ::1`, `link-local` means `169.254.0.0/16 fe80::/64` (verified, same page).
- Check: `systemctl show xray -p IPAddressAllow -p IPAddressDeny` lists the ranges. Then the client test (live test 9). Undo: delete the lines, `daemon-reload`, restart Xray. Time: a minute.
- Read `grep ^nameserver /etc/resolv.conf` first. If it names anything but `127.0.0.53`, add that address to `IPAddressAllow=`. Debian systems from the installer often ask the provider's resolver directly, and its address can lie in one of the closed ranges (topics 8 and 19 notes). Without the exception Xray cannot look up its target, and every client fails.
- Do not use the `localhost` line if the config has a fall-back, an API or a statistics port on `127.0.0.1`.
- Neighbour discovery for IPv6 is done by the kernel, not by a socket of the service, so `fe80::/64` should not hurt it (own reasoning).

**System calls: does the filter age?** The groups `@system-service`, `@privileged` and `@resources` are filled at build time.

- Compared with `systemd-analyze syscall-filter` of all four builds: no call that topic 8's filter allows on 252 is missing later. 255 adds 4 names, 257 adds 21 and 259 adds 24, all of them newer kernel calls. So a program that works under the filter on the older release also works on the newer one.
- A newer Xray (newer Go) may use a call that the old systemd does not know. Since 247 such calls get `ENOSYS` ("not implemented"), not `EPERM`, and programs then fall back (verified: NEWS 247). `SystemCallErrorNumber=EPERM` does not change that.
- After every Xray update: is the service up, and does `journalctl -k -g seccomp` stay empty?

**Where sandboxing is dropped without a message.** If the service manager may not create mount namespaces (container-type VPS: LXC, OpenVZ), it starts the service without `ProtectSystem=`, `ProtectHome=`, `PrivateTmp=` and so on, and says so at debug level only (verified: comment and code at `ENOANO` in `exec-invoke.c`, 252 to 259). On KVM this does not happen. Check the real state, not the setting:

```sh
pid=$(systemctl show -p MainPID --value xray)
findmnt -N "$pid" -no OPTIONS /     # must start with "ro"
grep -E 'CapEff|NoNewPrivs|Seccomp:' /proc/$pid/status
```

**Memory, tasks and open files**

| Setting | Default | Verdict |
|---|---|---|
| `MemoryMax=` (231, also in percent) | none | Optional. When memory runs out, the kernel picks the largest process, and that is most likely Xray anyway. A cap of `75%` makes that certain. The limit counts socket buffers too (topic 8) |
| `MemoryHigh=` (231) | none | **Do not use.** Above the limit the service is "heavily slowed down" (systemd.resource-control(5)), not restarted. On a box that nobody watches, slow and half dead is worse than a quick restart |
| `TasksMax=` (227) | 15 % of the smallest of three kernel limits. The packages raise `kernel.pid_max` to 4194304 on all four releases, so `kernel.threads-max` decides, about 8 per MB of memory: some 1,200 on a box with 1 GB (verified: `system_tasks_max()`, `50-pid-max.conf`; the number is computed). The 4915 of the man page belongs to the old `pid_max` | Leave. Xray used about ten threads (topic 8) |
| `LimitNOFILE=1000000` | `1024:524288` for other services | In the vendor unit. If a sysctl lowers `fs.nr_open`, systemd takes the highest value the kernel accepts and starts the service all the same (verified: `setrlimit_closest()`) |
| `CPUQuota=`, `IOWeight=` | none | Overkill |

### Inferences

- Verdict for this box: topic 8's file is "nice to have, cheap, once". What protects the server most is that Xray runs as its own user without extra rights. The first two lines worth having after that are `CapabilityBoundingSet=` and `NoExecPaths=`.
- The sandbox contains nothing secret and needs no updates. A reader of the code learns only which doors are closed.
- A drop-in that is too strict is the bigger risk: the service then fails at a restart months later. That is why the file has to be tested with a real client before the tool ships it.

### Gaps: live tests 9 and 10

9. Longer address list on 24.04 and 26.04: with an Xray rule that allows private addresses, ask the proxy for `127.0.0.1:22`, `[::1]:22`, `169.254.169.254`. All must fail. A normal website by name must work, over IPv4 and IPv6.
10. Debian 12: apply topic 8's file, bind a second TCP port in the config. Expected: it works, because the rule is not enforced. On Debian 13 the same must fail.

## 6. Drop-ins: order, resetting, undo, upgrades

### Takeaway

One drop-in file per purpose, with a number in front and the tool's name in it, in `/etc/systemd/system/<unit>.d/`. Undo is: delete exactly that file, `daemon-reload`, restart. Never use `systemctl revert` in a tool: it deletes the drop-ins of others too. And after every write check three things: the file is in `DropInPaths`, `NeedDaemonReload=no`, and the service started after the file was written. `systemctl show` prints the new values while the old process is still running.

### Cited Findings

**Where units and drop-ins are looked up** (verified: systemd.unit(5); the text is the same in 252 and 259). Earlier wins over later, for files with the same name:

`/etc/systemd/system.control` (written by `systemctl set-property`) → `/run/systemd/system.control` → `/run/systemd/transient` (`systemd-run`) → `/run/systemd/generator.early` → **`/etc/systemd/system`** → `/run/systemd/system` → `/run/systemd/generator` → `/usr/local/lib/systemd/system` → **`/usr/lib/systemd/system`** (packages) → `/run/systemd/generator.late`

**Which drop-in wins.** All `*.conf` files for a unit are collected from all these folders, sorted by **file name**, and read in that order after the unit itself. The folder counts only when two files have the same name. So:

- The last file name wins for single values. `50-<tool>.conf` beats `10-…`. Letters sort after digits: a file called `override.conf` (the name `systemctl edit` uses) beats `50-<tool>.conf`. That is good, the admin has the last word. It also means that the tool's check must read the final value, not its own file.
- `addresses.conf`, which Ubuntu's sshd generator writes under `/run`, sorts after every numbered file as well. A `ListenStream=` in your own numbered drop-in for `ssh.socket` therefore loses against the port in `sshd_config`, once one is set there. Use one of the two places only (topic 1 notes recommend `sshd_config`).
- The same trap in `journald.conf.d`: the package's `syslog.conf` beats a numbered file (section 10). It is the only packaged file in the two images that gets in the way of this setup (all of them listed here).
- `service.d/10-x.conf` applies to **every** service (since 244). Do not use it: it would hit sshd as well.
- An empty file or a link to `/dev/null` with the same name in `/etc` switches off a drop-in of a package.

**Single value or list**

| Kind | Examples | To replace the old value |
|---|---|---|
| single value | `Restart=`, `RestartSec=`, `ProtectSystem=`, `MemoryMax=`, `User=` | write the new one |
| list | `ExecStart=`, `ExecStartPre=`, `Environment=`, `OnCalendar=`, `ListenStream=`, `ReadWritePaths=`, `IPAddressDeny=`, `SocketBindAllow=`, `RestrictAddressFamilies=`, `SystemCallFilter=`, `CapabilityBoundingSet=`, `AmbientCapabilities=` | first an empty line `Name=`, then the new values |
| dependency | `After=`, `Wants=`, `Requires=`, `OnFailure=` | **cannot be reset in a drop-in**. "If you want to remove dependencies, you have to override the entire unit" (systemd.unit(5)) |

A second `ExecStart=` without the empty line is a fatal error for a normal service: the unit no longer loads (tested here on all four versions, section 1). An unknown name or a wrong value is only a warning.

**`systemctl revert`: a trap** (tested here with `systemctl --root=<folder> revert`, all four versions). For `xray.service` it removed the tool's drop-in **and** the installer's `10-donot_touch_single_conf.conf`, and kept the unit, because Xray's unit lies in `/etc` and has no vendor copy. For `ssh.service` it removed a drop-in of the provider. It also unmasks. Use it by hand only, after reading `systemctl cat`.

**`systemctl mask` does not work for Xray** (tested here, exit 1): "Failed to mask unit: File '/etc/systemd/system/xray.service' already exists". For units that lie in `/etc`, use `systemctl disable --now`.

**Look at the result**

| Question | Command |
|---|---|
| Which files make up this unit, in which order? | `systemctl cat <unit>` |
| Short, for a script | `systemctl show <unit> -p FragmentPath -p DropInPaths -p NeedDaemonReload` |
| What did anybody change on this server? | `systemd-delta --type=extended,overridden,masked --no-pager` |
| Final value | `systemctl show <unit> -p <Name>` |
| The same for `journald.conf`, `sysctl.d`, `tmpfiles.d` | `systemd-analyze cat-config systemd/journald.conf`, `… sysctl.d`, `… tmpfiles.d` |
| Any mistake in it? | `systemd-analyze --recursive-errors=no verify <unit>` |

**`systemctl show` can be ahead of the truth** (lab-tested here, all four versions). After a drop-in with `LimitNOFILE=555` and a `daemon-reload`, `show` said 555, and `/proc/<pid>/limits` of the running process still had the old value. It changes at the restart.

**`NeedDaemonReload=no` can be behind it.** On 252 and 255 it stays `no` when the drop-in *folder* is new, although the file in it has not been read (lab-tested here; 257 and 259 say `yes`). In a folder that systemd already knows, a new or changed file gives `yes` on all four. For Xray the folder exists already, for ssh or apt-daily it does not.

So "done" means: the file is listed in `DropInPaths`, the value is right, `NeedDaemonReload=no`, and, for settings of the process, the service started after the file was written:

```sh
systemctl show -p DropInPaths -p NeedDaemonReload xray
systemctl show -p ActiveEnterTimestamp --timestamp=unix --value xray    # @<seconds>, since 251
stat -c %Y /etc/systemd/system/xray.service.d/*.conf                    # all must be smaller
```

**What survives a package upgrade**

- Everything in `/etc/systemd/system` stays. Packages write to `/usr/lib/systemd/system` only.
- A drop-in keeps working with the new vendor unit under it. A full copy in `/etc` hides all later fixes of the vendor. So: drop-ins, no copies.
- Security updates do not change a unit much within one release. The weak point is a drop-in with a hard-coded `ExecStart=`. Do not write one.
- Xray's installer is not a package. On every run it writes its unit and `10-donot_touch_single_conf.conf` again, and leaves other drop-ins alone (topic 8 notes).
- `systemctl disable` and `mask` are links in `/etc` and stay too.

**Order of writing, for an unattended tool:** write to a temporary name that does not end in `.conf` in the same folder → `mv` → `systemd-analyze --recursive-errors=no verify` → on failure delete the file again → `daemon-reload` → `restart` → check. A half-written file that ends in `.conf` would be read by the `daemon-reload` that any package upgrade runs at any time.

### Inferences

- A drop-in left over from an older version of the tool is a silent liability. The tool should know all names it ever used and delete old ones.
- File names with the tool's name are no fingerprint for the outside. They are visible only on the server.

### Gaps

- `systemd-delta` was not run against a live manager here.

## 7. Truthful checks: what `systemctl` says and what it does not say

### Takeaway

Do not build a check on the exit code of one `systemctl is-active`. Read properties with `systemctl show -p …`, ask about one unit at a time, and check the *effect*: a listener, a rule, a value in `/proc`. For at least eight units that this setup touches, `active` says nothing about whether the thing works, and for `ssh.service` on Ubuntu `inactive` is the healthy state.

### Cited Findings

**Exit codes** (lab-tested here with real managers of 252, 255, 257 and 259; `4 not allowed` from the source)

| Command | 0 | Not 0 | Trap |
|---|---|---|---|
| `is-active A B` | **at least one** is `active` or `reloading` | 3; unit does not exist: 4 on 255 and later, 3 on 252 | Two names in one call prove nothing. `activating` is not active |
| `is-enabled A B` | at least one is `enabled`, `static`, `alias`, `indirect` or `generated` | 1 for `disabled`, `masked`, `linked`, `transient`; missing: `not-found` and 4 on 255 and later, an error and 1 on 252 | `static` gives 0, although nobody enabled anything. On 252 one missing name spoils the whole call (1) |
| `is-failed A B` | at least one has **failed** | 1; none exists: 4 on 255 and later | The meaning is turned round. Without a name (255 and later) it reports the whole system; on 252 that is an error |
| `is-system-running` | `running` only | 1 for `degraded`, `starting`, `maintenance` … | One harmless failed unit makes it `degraded` for good |
| `status` | running | 3 not running, 4 no such unit | For people, not for scripts |
| `show` | always | – | A unit that does not exist answers with `LoadState=not-found`, `ActiveState=inactive`, `Result=success`. An unknown property prints nothing |
| `start`, `restart` | the job is done | 1 the job failed, the unit file has a fatal mistake (`has a bad unit file setting`), or the unit is masked; 5 no such unit; 4 not allowed | 0 also when a `Condition…=` was not met and nothing ran. 0 for `Type=simple` although the program dies a second later |
| `stop` | stopped, or it did not run | 5 the unit is not loaded | |
| `reload` | the service was told | 1 when it does not run, 3 when it has no `ExecReload=` | in timers and rollback scripts use `try-reload-or-restart` (section 8) |
| `reset-failed X` | | 1 when X is not loaded | normal case after a clean run: add `\|\| true` |

**Reading a oneshot**

| State | `ActiveState` / `SubState` | `Result` | How to tell |
|---|---|---|---|
| ran well, `RemainAfterExit=yes` | `active` / `exited` | `success` | stays so until stop or reboot, whatever happens afterwards |
| ran well, without it | `inactive` / `dead` | `success` | `ExecMainExitTimestamp` has a date |
| never ran since the boot | `inactive` / `dead` | `success` | `ExecMainExitTimestamp` is empty. `ConditionResult=no` stands here too |
| skipped because of a condition | `inactive` / `dead` | `success` | `ConditionResult=no` **with a date** in `ConditionTimestamp`, as long as the unit stays loaded |
| failed | `failed` / `failed` | `exit-code`, `timeout`, `signal` … | `ExecMainStatus` |
| does not exist | `inactive` / `dead` | `success` | `LoadState=not-found` |

Four of the six look the same if you only read `ActiveState` and `Result`. All of this is lost at a reboot. And systemd forgets a unit right after a good or a skipped run when no loaded unit refers to it (its timer does, a hand-started one has none): then "ran well" and "skipped" both look like "never ran", without any date (lab-tested here, all four versions). For a job that you start by hand and want to ask about later, set `RemainAfterExit=yes`. Good order for a check: `LoadState` first, then `ActiveState`, then `Result`, then the time.

**Units where the state misleads**

| Unit | What it says | What is true | Ask this instead |
|---|---|---|---|
| `ufw.service` | `active (exited)` with the firewall switched off, on every Ubuntu (`ENABLED=no` ends the start script with 0; verified, `ufw-init`) | nothing | `iptables -S INPUT` starts with `-P INPUT DROP`, the same for `ip6tables`. `ufw status` reads its own files and can be wrong too (topic 2 notes, with a complete script) |
| `nftables.service` | `active (exited)` after somebody flushed the rules; `inactive` next to rules that were loaded by hand | that the file was loaded once | `nft list ruleset`, and `is-enabled` for the next boot |
| `systemd-sysctl.service` | `active` although a key does not exist. The journal has one warning, `Couldn't write '…' to '…', ignoring` (lab-tested with the binaries of 252, 255 and 259; the man page says "debug level"). A value that the kernel refuses makes the unit `failed` | | `sysctl -n <key>` |
| `systemd-modules-load.service` | `failed` if one of many modules is missing (verified in the source); `active` although you added a file later | | `test -d /sys/module/<name>` |
| `ssh.service` on Ubuntu | `inactive`, `disabled` before the first login after a boot | SSH works | `systemctl is-active ssh.socket`, `ss -Hltn 'sport = :<port>'`, a real login |
| `ssh.socket` on Ubuntu | `active` with a broken sshd config | the next login fails | `sshd -t` as well |
| `unattended-upgrades.service` | `active` | only the helper for a shutdown runs (`unattended-upgrade-shutdown --wait-for-signal`, verified in both images) | the two apt timers, the stamps and the log (topic 3 notes) |
| `apt-daily.timer`, `apt-daily-upgrade.timer` | `active` with `APT::Periodic::Enable "0"` | the script ends at once with 0 (verified: `apt.systemd.daily`) | `apt-config dump \| grep Periodic` |
| `chrony.service`, `systemd-timesyncd.service` | `active` without any reachable server | | `timedatectl show -p NTPSynchronized --value` → `yes` |
| `apparmor.service` | `active (exited)` | profiles were loaded once | `aa-status --enabled; echo $?` |
| `fail2ban.service` | `active` without the sshd jail | | `fail2ban-client status sshd` (topic 2 notes) |
| `xray.service` | `active`: for `Type=simple` that means "a process was started" | | the listener on 443, `NRestarts` twice with a pause, a real client |
| a rollback timer | `inactive`: it fired, was cancelled, or never existed | | the mark file of section 2 |
| cloud-init's units | `active (exited)` with errors in a module | | `cloud-init status --format json` (topic 5 notes) |

**A check that tells the truth about a long-running service**

```sh
systemctl show xray -p LoadState -p ActiveState -p SubState -p Result \
  -p ExecMainStatus -p NRestarts -p NeedDaemonReload -p UnitFileState -p MainPID
```

Done means: `LoadState=loaded`, `ActiveState=active`, `SubState=running`, `NeedDaemonReload=no`, `UnitFileState=enabled`. (`LoadState=bad-setting` next to `active` is the early warning of a unit that will not survive its next crash, section 4.) Then wait 6 seconds, read `NRestarts` and `MainPID` again: both must be the same. Then `ss -Hltnp 'sport = :443'` must name the same PID.

**All units at once.** `systemctl list-units --state=failed --plain --no-legend --no-pager` prints one line for each failed unit and always exits 0, so count the lines. Compare the names with a short list of known harmless ones. Topic 23 saw `fwupd-refresh.service` and `user@0.service` fail on a healthy 26.04.

**Enabled for the next boot.** `active` now and `disabled` is the classic trap: fine today, gone after the reboot. Check both for `xray`, `ufw`, `fail2ban`, the timers. On Ubuntu `ssh.service` is meant to be `disabled`, and `ssh.socket` `enabled`.

### Inferences

- For three-way answers (topic 17: done, not done, could not tell), an empty property and `LoadState=not-found` belong to "could not tell" or "not applicable", never to "done".
- No permission problem: `show`, `is-active`, `is-enabled` and `cat` work without root. `sshd -t`, `nft list ruleset` and `ufw status` need it.

### Gaps

- The table "Units where the state misleads" comes from unit files, sources and the lab notes named in it. Those services were not run here.

## 8. sshd under systemd

### Takeaway

On both Ubuntu releases systemd holds the port, on Debian sshd does. So the same change needs different commands. Ask `systemctl is-enabled ssh.socket` and pick the sequence by the answer, not by the name of the distribution. (`is-active` is the wrong question: a socket that has *failed* on Ubuntu would look like Debian, and the repair would take the wrong path.) Topic 1 (section "Socket activation") has the full story, topics 22 and 23 tested it. This section gives the short form and adds what systemd itself brings in: four ways in which SSH stays dead until somebody uses the console.

### Cited Findings

**Short form**

| | Ubuntu 24.04, 26.04 | Debian 12, 13 |
|---|---|---|
| Who listens | `ssh.socket` (enabled, required by `ssh.service`) | `ssh.service` (enabled); `ssh.socket` is shipped but off (topic 19 notes) |
| Service before the first login | `inactive`, `disabled`: normal | `active`, `enabled` |
| Change the port | `mkdir -p /run/sshd && sshd -t && systemctl daemon-reload && systemctl restart ssh.socket` | `sshd -t && systemctl reload ssh` |
| Change anything else | `mkdir -p /run/sshd && sshd -t && systemctl try-reload-or-restart ssh` | the same |
| Check | `ss -Hltn 'sport = :<port>'` and a new login from outside | the same |
| Evidence | lab-tested (topics 22, 23 notes), except `try-reload-or-restart` | verified in the sources, **not tested** |

**Why `try-reload-or-restart` and not `reload`.** `systemctl reload ssh` ends with 1 when the service does not run (`ssh.service is not active, cannot reload.`). On Ubuntu that is the normal state after a boot on which nobody has logged in yet. `try-reload-or-restart` reloads a running sshd and does nothing, with exit 0, when it does not run; the next connection then starts sshd with the new config (verified: systemctl(1), `job_type_collapse()` in all versions). During your own SSH session the service always runs. So this matters for timers and for the rollback script.

**`/run/sshd`.** sshd and `sshd -t` need this folder.

| | Who makes it | When it is missing |
|---|---|---|
| Debian 12, Ubuntu 24.04 | only `RuntimeDirectory=sshd` in `ssh.service` | whenever the service does not run: on Ubuntu after each boot until the first login, and after `systemctl stop ssh` |
| Debian 13, Ubuntu 26.04 | also `/usr/lib/tmpfiles.d/20-systemd-ssh-generator.conf`: `d /run/sshd 0755`, at boot | after the service was stopped once: systemd removes a `RuntimeDirectory=` when the unit stops, and there is no `RuntimeDirectoryPreserve=` (inference, live test 4) |

(Verified: unit files and `tmpfiles.d` of both images; Debian packaging of systemd 257.13, `debian/systemd.install`; Debian's openssh changelog: "Create /run/sshd under systemd using RuntimeDirectory rather than tmpfiles.d".) So every script runs `mkdir -p /run/sshd` before `sshd -t`. It costs nothing and removes a false alarm.

**What keeps an SSH session alive while sshd restarts**

1. `pam_systemd.so` is in `/etc/pam.d/common-session` of both images. At login it asks logind to move the session's processes out of `ssh.service` into their own `session-<n>.scope`. A stop of the service does not reach them any more.
2. `KillMode=process` in `ssh.service`: only the main process gets the signal, never its children. This also covers logins without PAM and logins that are not finished.
3. `KillUserProcesses=no` is the default in logind of both images, so work that you left in the background stays after the logout.

(Verified in both images.) Nothing needs to be generated. Do not set `UsePAM no`, and do not put `KillMode=control-group` in a drop-in: then point 1 or 2 falls away. Session processes count for the limits of `user-<uid>.slice`, not for a limit that you set on `ssh.service`.

**Four ways to a dead SSH that systemd does not repair**

| What happens | Why it stays dead | Where |
|---|---|---|
| **The new port is taken** | *Ubuntu:* systemd opens the ports one by one, gives up at the first error and closes the others. One busy port takes away all of them, 22 included. `restart ssh.socket` ends with 1, the socket is `failed`, `Result=resources`, and the journal says `Failed to receive listening socket (0.0.0.0:<port>)`. *Debian:* sshd keeps the ports that it can open and ends only when none is left (next line) | all |
| **`ListenAddress` names an address that the interface does not have yet** | sshd ends with status 255 (`Cannot bind any address.`), and the unit says `RestartPreventExitStatus=255`. systemd does not even try again. The unit is ordered after `network.target`, which promises no address (section 9) | Debian. On Ubuntu systemd opens the port, with `FreeBind=yes` |
| **A broken config at a restart or at a connection** | `ExecStartPre=sshd -t` fails, five tries within 10 seconds are used up, then `start-limit-hit`. On Ubuntu the socket fails too, with `service-start-limit-hit` (lab-tested, topic 22 notes) | all |
| **The socket is restarted more than 5 times within 10 seconds** | `start-limit-hit` on the socket itself. A tool that applies its steps one by one and fast can do this alone | Ubuntu |

(All but the fourth line are lab-tested here, on all four systemd versions, in a private network: a socket unit with two ports, and the real sshd 9.6p1 and 10.2p1 as a plain service the way Debian runs it. OpenSSH 9.2p1 and 10.0p1 of Debian have the same code, `listen_on_addr()` and `fatal()` → `cleanup_exit(255)`, but were not run.)

What this means for the setup:

- Before a port change on Ubuntu: `ss -Hltn 'sport = :<new-port>'` must print nothing. Otherwise stop. If it happened all the same: once the port is free or the line is gone, `systemctl start ssh.socket` is enough.
- Never write `ListenAddress` with a specific address on Debian. On a box with one public address it gains nothing.
- IPv6 switched off on the kernel command line (`ipv6.disable=1`) is **not** one of the ways. `ssh.socket` has a line `ListenStream=[::]:22`, but systemd leaves it out when the kernel has no IPv6, with the warning `Binding to IPv6 address not available since kernel does not support IPv6.`, and opens the IPv4 line (tested here: this sandbox has no IPv6, and the programs of all four versions load Ubuntu's `ssh.socket` that way; `config_parse_socket_listen()`). With the sysctl `disable_ipv6=1` the kernel still knows IPv6, so both lines should open (own knowledge).
- One `restart ssh.socket` per step, never in a loop.

A flood of connections does **not** kill the socket. With `Accept=no` it hands over once, after that sshd takes the connections itself. Lab-tested here with 300 connections at once against the real sshd behind a socket: one start, socket and sshd stay `active`, on all four versions. OpenSSH 10.2 then locked the flooding address out for a while (`Not allowed at this time`). Do not trust the poll limit that came with 255: systemd.socket(5) says that it slows a socket down before the fatal trigger limit is reached, but a service that ends at once still brought its socket to `trigger-limit-hit` after 20 starts, on all four versions (lab-tested here).

**Repair, from the console or from the rollback script** (the order is lab-tested on 24.04, topic 22 notes; the `if` for Debian is new):

```sh
mkdir -p /run/sshd
systemctl daemon-reload
systemctl reset-failed ssh.service ssh.socket 2>/dev/null || true
if systemctl is-enabled --quiet ssh.socket; then systemctl restart ssh.socket; fi
systemctl restart ssh.service
```

The rollback script of section 2 must contain these lines. Putting the old file back does not revive a unit in the state `failed`. A reboot does. So on a box that reboots by itself after updates, a bad *moment* heals at the next reboot; a bad *file* does not.

**Optional: let sshd heal itself on Debian**

```ini
# /etc/systemd/system/ssh.service.d/50-<tool>.conf
[Unit]
StartLimitIntervalSec=0

[Service]
RestartPreventExitStatus=
RestartSec=30s
```

It tries again every 30 seconds for ever, also after status 255. Lab-tested here with the real sshd: without the file one attempt, status 255, `NRestarts=0`, dead; with it new attempts, and a working sshd within seconds after the address had appeared. Price: with a broken config the journal gets a few lines every 30 seconds. Verdict: nice to have on Debian, no use on Ubuntu (there the socket is the part that fails), and no reason to use `ListenAddress`. Undo: delete the file, `daemon-reload`.

### Inferences

- `RestartPreventExitStatus=255` was made for a wrong config, so that systemd does not loop. It looks only at the main process. A failing `ExecStartPre=` also ends with 255, but for it the normal restart rules apply (verified: `service_shall_restart()`), hence the five tries.
- After every step, check the effect: the listener with `ss`, and a second login. The state of `ssh.service` says nothing on Ubuntu (section 7).

### Gaps

- The Debian column has never been run on a real Debian (live test 4).

## 9. Boot order: network, firewall, services

### Takeaway

There is no moment at which networkd has configured the network and the firewall rules are still missing, on any of the four releases, for ufw and for `nftables.service`. The real risk is a different one. The order is only an order: if the rules file is broken, the network comes up anyway, without a firewall and without a message. Do not try to change that (you would lock yourself out). Check the loaded rules after every reboot instead.

### Cited Findings

**What the unit files say** (verified: both images; Debian packaging of ufw 0.36.2-1 and 0.36.2-9, nftables 1.0.6-2 and 1.1.0-2, fetched from Ubuntu's archives; the text is the same everywhere, only `/lib` and `/usr/lib` differ)

| | `ufw.service` | `nftables.service` |
|---|---|---|
| Order | `Before=network-pre.target`, `After=local-fs.target`, `DefaultDependencies=no` | `Before=network-pre.target shutdown.target`, `DefaultDependencies=no` |
| Pulled in by | `multi-user.target` | `sysinit.target` |
| Start | `ufw-init start quiet` | `nft -f /etc/nftables.conf` |
| Stop | `ufw-init stop`, but no `Conflicts=shutdown.target`: the rules stay until the machine is off | `nft flush ruleset`, also at shutdown, after the network services |

`systemd-networkd.service` has `After=network-pre.target systemd-sysctl.service` and `Before=network.target`. So the chain is firewall → `network-pre.target` → network → `network.target` → Xray and Debian's `ssh.service`.

**What happened in real boots** (read from the serial logs of topics 22 and 23)

| Boot | Order seen |
|---|---|
| 24.04, first boot with cloud-init | kernel modules → sysctl → **ufw** → cloud-init (local stage) → `network-pre` → networkd → `network.target` → `network-online` → `sysinit` → `ssh.socket` listens |
| 24.04, later boot without cloud-init | kernel modules → sysctl → `sysinit` → **`ssh.socket` listens** → **ufw finished** → `network-pre` → networkd → `network-online` → sshd at the first login |
| 26.04, last boot of the rehearsal | kernel modules → sysctl → ufw and cloud-init (local stage) side by side → `network-pre` → `network.target` → `network-online` → `sysinit` → `ssh.socket` listens |

**The small exceptions**, none of them worth a change:

- In the second line, port 22 listens a moment before ufw is ready. But no network is configured then, and SSH is open in the firewall anyway.
- cloud-init's local stage can bring the card up for a short DHCP of its own, to ask the provider for data. It has no order against ufw. Nothing listens yet at that time.
- On 26.04 the initrd can bring the link up earlier (topic 23 notes). Same answer: nothing listens yet.
- `ufw enable` on a running system loads rules in one go; there is no boot involved (topic 2 notes).

**Fail-open.** Neither unit is *required* by the network. A typing mistake in `/etc/nftables.conf` or `/etc/ufw/before.rules` gives a server with network, SSH and Xray, and with no filter or half of one. The only trace is a failed unit. Two checks after the reboot find it: `iptables -S INPUT` must start with `-P INPUT DROP` (for a pure nftables setup: `nft list ruleset` must show your table), and `systemctl --failed` must be empty. Verdict for a throwaway box: accept it. A box without a firewall that runs only sshd and Xray exposes nothing new; a box that keeps its network down because of a rules file is lost. What is **needed** is the test before the reload: `nft -c -f /etc/nftables.conf`.

**`nftables.service` has a second weak moment.** `systemctl restart nftables` and every upgrade of the package on both families (`try-restart` in Ubuntu's script, `--restart-after-upgrade` in Debian's; verified) run `flush ruleset` first and load the file second. Rules that another program added (fail2ban, Docker) are gone, and a file that does not parse leaves nothing. Use `systemctl reload nftables` or `nft -f`: that is one transaction, all or nothing. An upgrade of ufw does not touch the loaded rules (verified, both packages).

**What the targets promise** (verified: systemd.special(7) of all four versions)

| Target | It means | It does not mean | Use it for |
|---|---|---|---|
| `network-pre.target` | nothing is configured yet | | firewalls: `Before=` and `Wants=` |
| `network.target` | the network *management* was started. The man page calls it very weakly defined. Its main use is the way down: a service ordered after it stops before the network does | an address, a route, a link | every normal server: `After=network.target` |
| `network-online.target` | the network service itself calls the network set up; what that takes is left to that service. Once, at boot | that it still is; that the internet can be reached | clients that cannot retry, and services that bind to one specific address. Needs `Wants=` **and** `After=` |
| `nss-lookup.target` | a local name service was started | that DNS answers | `After=`, never `Wants=` |

For Xray the shipped `After=network.target nss-lookup.target` is right as long as `listen` is not a specific address: `0.0.0.0` and `::` can be bound without a network. With a specific address Xray fails with 255 and `Restart=on-failure` tries again (topic 8 notes), so even that heals. `network-online.target` would only make the start slower and add one more thing that can hang (a wait of up to 2 minutes).

### Inferences

- Do not add `Requires=ufw.service` to anything. On a box that nobody watches, "no firewall" is a smaller loss than "no server".
- A service that must see the final firewall (fail2ban) is started by `multi-user.target`, long after ufw. No change needed.
- ufw loads its own `/etc/ufw/sysctl.conf` when it starts, and has no order against `systemd-sysctl.service`. In all three boots sysctl came first, so ufw's values win if both set the same key. Topic 2 has the way out (`IPT_SYSCTL`).

### Gaps

- Debian 12 and 13 were judged by their unit files only. A classic Debian installation uses `ifupdown`; its `networking.service` is also ordered after `network-pre.target` (own knowledge).
- Live test 5: break the rules file on purpose, reboot, and look at the result.

## 10. journald

### Takeaway

Set two things in one drop-in: a size cap, and a retention time **together with** `MaxFileSec=1day`. A retention alone does not do what its name says. To keep one service quiet, switch the log off in the program itself. On Ubuntu a second copy of everything goes to rsyslog's files, and journald's limits do not reach those.

### Cited Findings

**Defaults** (verified: journald.conf(5) and `journal-file.c` of all four versions, both images; Debian: topic 19 notes)

| | Default | Same on all four? |
|---|---|---|
| Where | on disk. 24.04: `Storage=auto` and `/var/log/journal` exists. 26.04: `Storage=persistent` is the built-in default (new in 259). Debian: the package creates the folder on a new installation | yes, in effect |
| `SystemMaxUse=` | 10 % of the file system, at most 4 GB | yes |
| `SystemKeepFree=` | 15 % of the file system, at most 4 GB | yes |
| One file | an eighth of the limit, at most 128 MB; at most 100 files; a new one after `MaxFileSec=1month` | yes |
| `MaxRetentionSec=` | 0: no limit by age | yes |
| Written to the disk | every 5 minutes, at once for `crit` and worse | yes |
| Rate limit | 10000 lines in 30 seconds per service, times 4 to 5 with 4 to 64 GB free | yes |
| Copy to syslog | `ForwardToSyslog=yes`, from the package's own drop-in `/usr/lib/systemd/journald.conf.d/syslog.conf` (Debian 12: built in by a patch) | yes, in effect. rsyslog is installed in both standard Ubuntu images; not in the minimal ones (topic 21 notes), not on Debian by default (topic 2 notes) |

So nothing must be done against a full disk: the cap of 4 GB is there. On a disk of 10 GB it is 1 GB. A smaller cap is nice to have.

**The retention trap** (verified: `journal-vacuum.c`, `journal_file_rotate_suggested()`, `journald.c`; lab-tested here with the real journald of all four versions)

`MaxRetentionSec=` deletes whole *archived* files, by the age of their first line. The file in use is never touched. On a quiet box it is only archived after `MaxFileSec=`, one month. So with `MaxRetentionSec=14day` alone you keep up to a month of lines. Then the file is archived, its first line is older than 14 days, and the whole month disappears at once. For privacy that is too long, and after an incident too short. With `MaxFileSec=1day` you get what you expect: always the last 13 to 14 days.

The test used minutes instead of days, with one line every 5 seconds:

| Settings | Oldest line after 8 minutes | Files |
|---|---|---|
| `MaxRetentionSec=3min` and `MaxFileSec=1min` | 2 minutes old, and never more than 3 | 3 or 4 |
| `MaxRetentionSec=3min` alone | 8 minutes old: nothing was deleted | 1 |

**Drop-in**

```ini
# /etc/systemd/journald.conf.d/60-<tool>.conf
[Journal]
SystemMaxUse=200M
MaxRetentionSec=14day
MaxFileSec=1day
```

- Apply: `systemctl restart systemd-journald`. Running services keep their connection: systemd holds it for them during the restart (verified: `FileDescriptorStoreMax=4224` in the unit; topics 22 and 23 ran the restart without trouble). `systemctl reload` works only on 26.04 (`Type=notify-reload`, verified in the unit files).
- Read-only check: `systemd-analyze cat-config systemd/journald.conf | grep -v '^#'` shows the merged settings, `journalctl --disk-usage` the size. Done means: your three lines are there, and no later file sets one of the three again. There is no checker for this file; journald only logs a warning about unknown keys.
- Undo: delete the file, restart journald. Deleted lines do not come back.
- Pitfall: the first start with a shorter retention deletes at once what is older.
- Time: 2 seconds. Verdict: the cap is nice to have, the retention is a privacy choice (topic 8 notes on the Xray side).

**The second copy on Ubuntu.** rsyslog writes the same lines to `/var/log/syslog`, `auth.log`, `kern.log`. logrotate keeps five weeks of them (`weekly`, `rotate 4`) and has **no size limit** (verified, both images). So a retention of 14 days in journald is worth nothing while these files stay for a month, and this is also the only log that a flood can grow without a cap. Two ways out, both nice to have:

- `apt-get purge rsyslog`. fail2ban reads the journal on every release here (topic 2 notes; on Debian 12 only after the fix given there), so it does not need the files. The recidive jail reads its own log file.
- or switch the copy off, in a file of its own. **In `60-<tool>.conf` the line has no effect**: the package's `syslog.conf` sorts later and wins. A file with the same name replaces the package's file (lab-tested here with the real journald of all four versions: with the numbered file the copies still arrived, with this one they stopped):

  ```ini
  # /etc/systemd/journald.conf.d/syslog.conf
  [Journal]
  ForwardToSyslog=no
  ```

  rsyslog then only gets the kernel's lines, which it reads by itself (`imklog`).

**One service that logs nothing.** From best to worst:

| Way | Effect | Price |
|---|---|---|
| In the program: Xray `"access": "none"`, `"loglevel": "warning"` (topic 8 notes) | no lines about users; errors stay | none |
| `LogLevelMax=warning` in the unit (since 236) | drops everything below `warning`, also **systemd's own** lines about this unit: "Started", "Main process exited, code=…" (notice) and "Scheduled restart job" (info) are gone, "Failed with result" (warning) stays (verified: systemd.exec(5), `unit.c`, `service.c`) | It works by the level that the program gives. Xray writes plain text without a level, and such lines count as `info`, so its errors vanish as well |
| `StandardOutput=null`, `StandardError=null` | nothing from the program, systemd's lines stay | the reason for a crash is lost: Go prints it to standard error |
| `LogNamespace=<name>` (since 245) | own journal with its own limits | one more daemon. Overkill |
| `LogFilterPatterns=~<regex>` (since 253) | drops matching lines | not on Debian 12, the key is ignored there |

### Inferences

- Do not switch the journal to memory only (`Storage=volatile`). On a box that reboots by itself, the lines from before the reboot are the ones you need. Verdict: a loss, no gain.
- A flood of failed logins cannot fill the disk through the journal: rate limit and cap both hold. It can only push the older lines out.
- A key misspelled in this file is ignored with a warning in the journal of `systemd-journald` itself. The read-only check above does not find it, it only shows your text. Compare the effect: after a day, `journalctl --header | grep -c 'File path'` grows.

### Gaps

- The tests ran with minutes instead of days, and with a journald that was started by hand and not at boot. Debian 12's own package has no `syslog.conf`, the copy is built in there. The file above should work there all the same (inference; rsyslog is not on Debian by default anyway).

## 11. Other pieces: sysctl.d, modules, tmpfiles, one-off jobs, reboots

### Takeaway

Four facts that a setup tool trips over. (1) In `sysctl.d` the last file name wins, in `tmpfiles.d` the first one. (2) Load kernel modules through `modules-load.d`, because it runs before the sysctl files. (3) Since systemd 257 a running package installation blocks a reboot, also for root; before 257 the reboot cuts through it. (4) A start timeout on `apt-daily-upgrade.service` alone does not end a hung update, because only its shell script is stopped.

### Cited Findings

**Folders that look alike and behave differently** (verified: sysctl.d(5), modules-load.d(5), tmpfiles.d(5) of 252 and 259; both images)

| | `sysctl.d` | `modules-load.d` | `tmpfiles.d` |
|---|---|---|---|
| Same file name in several folders | `/etc` beats `/run` beats `/usr/local/lib` beats `/usr/lib` | same | same |
| Different files, same key or path | the **last** name in the alphabet wins | all are loaded | the **first** name wins, the later line is ignored with a warning |
| Switch a vendor file off | link of the same name in `/etc` to `/dev/null` | same | same |
| Name for your file | `99-zz-<tool>.conf`: on 24.04 `99-sysctl.conf` (a link to `/etc/sysctl.conf`, where providers and guides add lines) and `99-protect-links.conf` come late (topic 21 notes) | `<tool>.conf` | `00-<tool>.conf`, if you must override something |
| Runs | early at boot, after the modules, before the network; once more for each new network card | very early | at boot, then the clean-up daily |
| Unit when an entry is wrong | unknown key: `active`, one warning in the journal. Refused value: `failed`, the other lines are still applied | **`failed`** when one module is missing | `active`; bad lines are logged |
| Apply now | `sysctl -p <your file>` | `modprobe <name>` | `systemd-tmpfiles --create <file>` |
| Check | `sysctl -n <key>` | `test -d /sys/module/<name>` | `stat <path>` |
| See all in order | `systemd-analyze cat-config sysctl.d` | `… cat-config modules-load.d` | `… cat-config tmpfiles.d` |
| Undo | delete the file. The value in the kernel stays until the reboot, or until you set the old one | delete the file, reboot | delete the file |

- **Do not use `sysctl --system`.** `sysctl -p <your file>` applies your values and nothing else. `sysctl --system` applies every file again: on 26.04 it also resets `kernel.core_pattern` (topic 23 notes), and it reads `/etc/sysctl.conf` at the end (lab-tested, topic 21 notes), which nothing reads at boot on 26.04 and Debian 13. So a value there looks fine after `sysctl --system` and is gone after the reboot. To see what a boot will do, use `systemctl restart systemd-sysctl`: it is the same program.
- **Keys that come with a module** (`net.netfilter.nf_conntrack_*`) exist only after the module is loaded. List the module in `modules-load.d`: it runs first (verified: `After=systemd-modules-load.service`; order at boot lab-tested, topic 22 notes). `tcp_bbr` belongs there too when the Xray unit is cut down to one capability (topic 8 notes). Module options do not go here but into `/etc/modprobe.d`.
- **The sysctl files are applied again** at every upgrade of the systemd package on 26.04 and Debian 13 (verified: `systemd.postinst` restarts the service). A value set by hand is then overwritten by the file. Good for you, as long as your values are in a file.
- **tmpfiles clean-up:** `systemd-tmpfiles-clean.timer` runs 15 minutes after boot, then daily.

| | `/tmp` | `/var/tmp` |
|---|---|---|
| Ubuntu 24.04 | emptied at boot, files older than 30 days removed | never cleaned |
| Ubuntu 26.04 | in memory (tmpfs), 10 days | 30 days |

  The age is the newest of the three file times, so a file that is read stays. What it means for a tool: never leave a script for a timer, a rollback script or a backup in `/tmp` or `/var/tmp`. Use `/usr/local/sbin`, `/etc/<tool>` and `/var/backups/<tool>`.

**One-off jobs that outlive the SSH session.** Topic 15 (section 10) has the right form: `systemd-run --unit=<name> -p RemainAfterExit=yes -p RuntimeMaxSec=3600 …`, then poll `systemctl show`. Two additions:

- With `--collect` the unit disappears at the end, also after a failure. `systemctl show` then answers `LoadState=not-found`, `ActiveState=inactive`, `Result=success`, `ExecMainStatus=0` for `/bin/false` (lab-tested here, all four versions). A poll that reads only `Result` reports success for a failed job. So: no `--collect`, and read `LoadState` first.
- `RuntimeMaxSec=` works here because `systemd-run` makes a `Type=simple` unit. It has **no** effect with `--service-type=oneshot`; there you need `-p TimeoutStartSec=` (lab-tested here, all four versions).

**A hung update: what one timeout line does and does not do** (new detail for topics 3 and 18)

Both apt services are `Type=oneshot` without a time limit, so a download that hangs blocks all later updates and the automatic reboot. Topic 18 found public reports of this (its notes are still unfinished). The obvious cure is `TimeoutStartSec=`. It works for one of the two units only:

| Unit | `KillMode=` | At the timeout |
|---|---|---|
| `apt-daily.service` (lists, download) | default, `control-group` | all its processes are stopped. **Cured** |
| `apt-daily-upgrade.service` (installation) | `process` | only the shell script `apt.systemd.daily` is stopped. The hung `unattended-upgrade` lives on and keeps the dpkg lock. The next runs see the lock and end in silence with 0 (topic 3 notes). **Not cured** |

(Unit files of both images, verified. The effect is lab-tested here on all four versions with test units that have the same settings: after the timeout the child process lives on with `KillMode=process`, and the journal says `Unit process … remains running after unit stopped`. With the default all processes are gone.) Do not "fix" this with `KillMode=control-group`: then a normal shutdown would hit dpkg in the middle of its work. Clean up only after a timeout:

```ini
# /etc/systemd/system/apt-daily.service.d/20-<tool>.conf
[Service]
TimeoutStartSec=1h

# /etc/systemd/system/apt-daily-upgrade.service.d/20-<tool>.conf
[Service]
TimeoutStartSec=6h
ExecStopPost=-/bin/sh -c 'if [ "$$SERVICE_RESULT" = timeout ]; then systemctl kill --signal=KILL apt-daily-upgrade.service; fi'
```

The clean-up line did its work in the same test, on all four versions. After such a kill dpkg may need a repair. Topic 3's drop-in `10-repair.conf` does it before the next run, so use both. Load test: clean on all four versions, also with `--recursive-errors=no`. Verdict: the first file is needed on a box that nobody watches, the second is nice to have, because the downloads normally happen in the first unit (verified: `apt.systemd.daily update` calls `unattended-upgrade --download-only`). Check: `systemctl show apt-daily.service -p TimeoutStartUSec` prints `1h`. Undo: delete the files, `daemon-reload`. Time: 1 minute. Live test 7 tries it with the real units.

**Reboots**

| | Debian 12 (252) | 24.04 (255) | Debian 13 (257) | 26.04 (259) |
|---|---|---|---|---|
| Root runs `systemctl reboot` while apt installs something | reboots, dpkg is cut off | the same | **refused**, exit 1: `Access denied due to active block inhibitor` | **refused**, exit 1: `Operation denied due to active block inhibitor` |
| `systemctl reboot --when=<time>` | no | yes | yes | yes |
| `systemctl soft-reboot` | no | yes | yes | yes |

- Why refused: apt takes a `block` lock while dpkg runs (`DPkg::Inhibit-Shutdown`, on by default), and since 257 logind "always obeys block inhibitor locks", also for root (NEWS 257). Lab-tested here with the real logind of all four versions and the real apt of both images: `systemd-inhibit --list` shows `APT is installing or removing packages`, root's request passes on 252 and 255 and is refused on 257 and 259, and it passes again when apt is done. (The test used logind's dry-run type `dry-reboot`, which goes through the same check, `verify_shutdown_creds()`, and never acts.) Planning a reboot with `shutdown -r <time>` is refused in the same way. This also holds without a terminal, so for a command sent over SSH: the default `--check-inhibitors=auto` leaves the decision to logind there (verified: systemctl(1) and `logind_reboot()` of 257). systemctl does not go around a refusal (verified: `systemctl-start-special.c`). `systemd-inhibit --list` shows who holds a lock. So on 26.04 and Debian 13 a tool must expect that its reboot command fails, and on 24.04 and Debian 12 it must check by itself. The same code for all: wait until apt is done (topic 3 and 15 notes have the lock test), then reboot. Never use `-i` or `--force` to get past the lock. (On Debian 13 `-i` may not even work for root: topic 19 notes.)
- A reboot that was *planned* earlier with `shutdown -r <time>` does not ask again when its time comes (verified: `manager_scheduled_shutdown_handler()`), so it can still hit a running dpkg. unattended-upgrades plans its reboot at the end of its own run, which is fine. Do not plan a second one of your own.
- **A timer that reboots after 30 days of uptime** (idea of the topic 18 notes, which are still unfinished): `OnBootSec=30d` with `OnUnitInactiveSec=1d`. The form is right. It cannot loop, because every boot starts the 30 days again, and it tries again after a refused reboot (lab-tested here with seconds instead of days: a run that failed came back after the second value, on all four versions). Two traps. On a box that has been up for longer than 30 days, `enable --now` reboots at once, in the middle of your setup (lab-tested here: a limit that is already over fires at the start). Use `enable` without `--now`: then the timer starts with the next boot. And a dpkg that hangs keeps its lock, so on 26.04 and Debian 13 this timer is refused every day. Only the clean-up line above cures that case.
- `shutdown -r <hh:mm>`, `shutdown -c` to cancel, `shutdown --show` to see a planned one (since 250). Five minutes before the time `/run/nologin` appears and only root can log in (topic 3 notes).
- **Proof of a reboot:** `/proc/sys/kernel/random/boot_id` has changed. Uptime is not a proof, `last reboot` neither. A `soft-reboot` keeps the boot ID and the old kernel, so never use it after a kernel update.
- After the reboot wait with `timeout 300 systemctl is-system-running --wait` before you check anything. Without the `timeout` one job that hangs holds the check for ever (lab-tested here). `degraded` is a result, not a reason to wait longer.

### Inferences

- Everything in this section is quiet when it goes wrong. So each step needs its own check of the effect, right after the change and again after the first reboot. That second check is the only one that finds a wrong order.

### Gaps

- `systemctl reboot` itself was not run here, only logind's check behind it. Live test 6 does it on a booted server.
- The Debian images were not available here for the tmpfiles defaults.

## 12. Version table and behaviour changes

### Takeaway

Everything that a set-up-once proxy box needs exists since systemd 252 or longer: timers, start limits, drop-ins, the whole sandbox, transient units. Only comfort is newer. The dangerous differences are not missing options. They are the same text with a different effect: bind rules that are ignored without a message, `OnFailure=` that fires at another moment, `is-active` with another exit code, a reboot that is refused.

### Cited Findings

(verified: the version tags in the man pages of 259.9 and the parser tables of all four versions; "ignored" means: a warning at load time, the unit works without the setting. Package versions: 252.39-1~deb12u2, 255.4-1ubuntu8.19, 257.13-1~deb13u1, 259.9-0ubuntu0.1.)

**In all four versions, safe to use everywhere**

- Timers: `OnCalendar=`, `OnBootSec=`, `OnUnitActiveSec=`, `Persistent=`, `RandomizedDelaySec=`, `FixedRandomDelay=` (247), `AccuracySec=`.
- Services: `Restart=`, `RestartSec=`, `StartLimitIntervalSec=`, `StartLimitBurst=`, `StartLimitAction=`, `RuntimeMaxSec=`, `TimeoutStartSec=`, `OnFailure=`, `OnSuccess=` (249), `ExecCondition=`, `ExecStopPost=` with `$SERVICE_RESULT`, `ExitType=` (250), `OOMPolicy=`.
- Sandbox: every directive of topic 8's drop-in, `IPAddressDeny=`, `RestrictNetworkInterfaces=` (250), `SocketBindDeny=` (249, but see the next table), `LoadCredential=` (247).
- Limits: `MemoryMax=`, `MemorySwapMax=`, `TasksMax=`, `LimitNOFILE=`.
- Commands: `systemctl show -P` (246), `revert`, `--value`, `--now`, `try-reload-or-restart`; `systemd-run --on-boot=`, `--collect` (236), `--wait`, `--pipe`; `systemd-analyze calendar`, `security --threshold=`, `verify --recursive-errors=no` (all 250 or older), `cat-config`.

**Not in all four**

| Feature | Since | 252 Debian 12 | 255 Ubuntu 24.04 | 257 Debian 13 | 259 Ubuntu 26.04 | Needed here? |
|---|---|---|---|---|---|---|
| `RestartSteps=`, `RestartMaxDelaySec=` | 254 | ignored | yes | yes | yes | nice to have |
| `RestartMode=direct` | 254 | ignored | yes | yes | yes | only together with `OnFailure=` |
| `Type=notify-reload` | 253 | becomes `simple` | yes | yes | yes | no |
| `PollLimitIntervalSec=` (sockets) | 255 | ignored | yes, on by default | yes | yes | no, and it does not replace the trigger limit (section 8) |
| `LogFilterPatterns=`, `OpenFile=` | 253 | ignored | yes | yes | yes | no |
| `ImportCredential=`, `MemoryKSM=` | 254 | ignored | yes | yes | yes | no |
| `NFTSet=` | 255 | ignored | yes | yes | yes | no |
| `DeferReactivation=` (timers) | 257 | ignored | ignored | yes | yes | no |
| `PrivatePIDs=`; `PrivateTmp=disconnected`; `ProtectControlGroups=strict` | 257 | ignored | ignored | yes | yes | no. Old value first, new one on the next line |
| `PrivateUsers=full`, `ProtectHostname=private`, `PrivateBPF=`, `DelegateNamespaces=` | 258 | ignored | ignored | ignored | yes | no |
| `RandomizedOffsetSec=` (timers), `StateDirectoryQuota=` | 258 | ignored | ignored | ignored | yes | no |
| `ExecReloadPost=` | 259 | ignored | ignored | ignored | yes | no |
| `SocketBindDeny=`/`Allow=`, `RestrictFileSystems=`, `RestrictNetworkInterfaces=` take effect | build option | **no, without a message** | **no, without a message** | yes | yes | see section 5 |
| `systemd-run --expand-environment=no` | 254 | error | yes | yes | yes | write `$$` instead |
| `systemd-run --ignore-failure`, `--job-mode=` | 256, 258 | error | error | error (`--job-mode`) | yes | no |
| `systemctl edit --drop-in=` / `--stdin` | 253 / 256 | error | `--drop-in=` only | yes | yes | write the file yourself |
| `systemctl reboot --when=`, `soft-reboot` | 254 | error | yes | yes | yes | `shutdown -r <time>` works everywhere |

**Same command, different effect** (the first six rows are lab-tested here with the real programs; the last three are verified in the source and the unit files)

| What | 252 | 255 | 257 | 259 |
|---|---|---|---|---|
| `is-active`, `is-enabled` for a unit that does not exist | 3 and 1 | 4 | 4 | 4 |
| `is-enabled A B`, where B does not exist | 1 | 0, when A is enabled | as 255 | as 255 |
| `NeedDaemonReload` after you add the first drop-in of a unit (new folder) | `no`, which is wrong | `no`, which is wrong | `yes` | `yes` |
| `OnFailure=` with automatic restarts | fires once, when systemd gives up | fires at every crash (unless `RestartMode=direct`) | as 255 | as 255 |
| Reboot by root while apt runs | goes ahead | goes ahead | refused | refused |
| `systemd-run … sh -c 'a; b'` after a `daemon-reload` | only `a` runs, the rest becomes its arguments | both run | both run | both run |
| Journal on disk by default | needs `/var/log/journal` | the same | the same | built in |
| `systemctl reload systemd-journald` | not possible | not possible | not possible | works |
| Machine in cgroup v1 mode | works | works | does not boot without a special option | removed |

**Behaviour changes from 256 to 259 that a server can notice** (verified: `NEWS` of 259.9)

| Version | Change | What it means here |
|---|---|---|
| 256 | refuses to boot in cgroup v1 mode | only matters for old containers and for old kernel options in `/etc/default/grub`. Never add `systemd.unified_cgroup_hierarchy=0` |
| 256 | `systemd-ssh-generator` opens sshd on local sockets (virtual machine channel, unix socket) | not reachable from the network. Topics 2 and 21 have the details |
| 256 | main config files may live in `/usr/lib/systemd/` | an empty `/etc/systemd/` is normal. Write drop-ins, never a whole file |
| 257 | `block` locks bind root as well | section 11 |
| 257 | `DesignatedMaintenanceTime=` in `logind.conf`: planned shutdowns go to that time | tempting for nightly reboots, but not on 24.04 and Debian 12. `Automatic-Reboot-Time` does it everywhere |
| 258 | cgroup v1 is gone, kernel 5.4 is the minimum | a cheap container VPS with an old host kernel cannot run 26.04. Check `uname -r` first |
| 258 | `runlevel`, `telinit`, `init 3`, `/forcefsck` removed | old guides fail. Use `systemctl`, `fsck.mode=force` on the kernel line |
| 258 | terminals are created with mode 0600 | `wall` and `write` from other users do not show up |
| 258 | the end of the session's main process ends the session at once | a program that you left running with `&` should still survive, because `KillUserProcesses=no` is unchanged; only its session is closed (inference) |
| 258 | user quota on `/tmp` (when in memory) and `/dev/shm` | a normal user cannot fill the memory through `/tmp` |
| 259 | the journal is on disk by default | nothing to do |
| 259 | SysV start scripts work for the last time, support ends with 260 | never write `/etc/init.d/…` or `rc.local` files. An old panel installer that does will break at the next release |
| 259 | `CPUAccounting=` has no effect any more | leave it out |

### Inferences

- One set of unit files can serve all four releases. Write the text for 252, add the newer lines, and test with `systemd-analyze --recursive-errors=no verify` on each release. On Debian 12 this strict test fails because of the unknown newer lines, although the unit works. So leave them out there, or accept exactly these warnings.
- Do not decide by the version number when you can ask for the effect. Example: after the start, `systemctl show xray -p RestartSteps` prints nothing on 252.

### Gaps

- 253, 254, 256 and 258 were not tested as binaries, because no target release ships them.
- Ubuntu 26.04's archive already has 259.11. Its changes against 259.9 were not read.

## For other topics

- **Topic 1 (which SSH sequence):** line 293 asks `systemctl is-active ssh.socket`. Ask `is-enabled` instead. A socket that has *failed* on Ubuntu is not `active` either, and then the tool would take Debian's way (`reload ssh`), which repairs nothing. Topics 17 and 19 already use `is-enabled`.
- **Topic 1 (SSH):** (a) On Ubuntu one busy port in the config closes *all* SSH ports, 22 included, so test that the new port is free. (b) On Debian a `ListenAddress` with a specific address can leave SSH dead after a boot, because status 255 is never restarted. (c) Use `try-reload-or-restart` in scripts. (d) The temporary sudo rule needs an `r!` line in `tmpfiles.d`. (e) `ipv6.disable=1` does not hurt `ssh.socket`. Sections 2 and 8.
- **Topic 2 (firewall):** after arming the rollback ask `is-active`, not only the exit status. Every nftables upgrade flushes and reloads the whole rule set. A broken rules file means "network without a filter" at the next boot. Sections 2 and 9.
- **Topics 3 and 18 (updates):** `TimeoutStartSec=` alone does not cure a hung `apt-daily-upgrade.service`, because of its `KillMode=process`. The drop-in with `ExecStopPost=` is in section 11. A reboot by root is refused on 26.04 and Debian 13 while dpkg runs. Topic 18's timer that reboots after 30 days of uptime is sound; use `enable` without `--now`, otherwise a box that is already older than that reboots in the middle of the setup (section 11).
- **Topic 6 (sysctl):** a key that does not exist leaves one *warning* in the journal and the unit stays `active`. The man page says "debug level", which is wrong. File name `99-zz-<tool>.conf`. Apply with `sysctl -p <file>`, not with `sysctl --system`. Section 11.
- **Topic 8 (Xray):** the difference in `SocketBindDeny=` between 24.04 and 26.04 is a build option, not a change of behaviour. Longer `IPAddressDeny=` list and the growing restart delay: sections 4 and 5.
- **Topic 9 (monitoring):** `OnFailure=` fires at every crash since 254. Which state words lie, and what to ask instead: section 7. Never `is-active` for ufw, nftables, chrony, unattended-upgrades.
- **Topic 4 (basics):** the journal is capped by default (10 % of the disk, at most 4 GB), so a cap is not a must. Never leave a script that a timer needs in `/tmp`. Sections 10 and 11.
- **Topic 13 (privacy):** `MaxRetentionSec=` needs `MaxFileSec=1day`. rsyslog keeps a second copy for up to five weeks. `ForwardToSyslog=no` works only in a file called `syslog.conf`. Section 10.
- **Topics 15 and 16 (Python, existing tools):** line 50 of topic 15 and line 270 of topic 16 still name `--on-active=` for the rollback. That form restarts at every `daemon-reload`. Topic 15's section 10 on long jobs is right. Its delayed reboot (line 556, `systemd-run --on-active=2 … systemctl reboot`) hides a refusal: on 26.04 and Debian 13 the reboot is refused while apt runs, and only the journal shows it. Test the apt lock first, and compare the boot ID afterwards.
- **Topic 17 (design):** `verify` with `--recursive-errors=no`. A name of its own for rollback units, so that the leftover check stays empty. The mark file tells "fired" from "cancelled".
- **Topic 19 (Debian):** on Debian 12 five things differ silently: bind rules are not enforced, `OnFailure=` waits for the end, `;` and `$` in a transient command break after a reload, `RestartSteps=` is ignored, exit code 3 instead of 4 for a missing unit.
- **Topic 24 (attack surface):** nothing in this file gives an outsider anything. Fixed names (`<tool>-rollback`, drop-in names) are visible only from inside. The one predictable weak moment is the rollback itself: whoever can block your line for five minutes makes it fire. Keep it short, and treat "fired" as a failed run.

## How the live results were made, and what is still open

**What was live here.** No server was booted for this topic. For the behaviour of timers, restarts, states, exit codes and sockets I ran real *user-level* service managers (`systemd --user`) of 252.5, 255.4, 257.9 and 259.9, each in a private copy of the images with its own mounts, processes and network. journald, logind with dbus, apt and sshd ran as the real programs in the same way. Timers, jobs and restarts are the same code in PID 1 (`src/core/`).

**What that does not prove.** Boot order, sandbox settings, limits by cgroup, `needrestart`, anything that depends on root's real system manager, and changes of the clock. 252.5 and 257.9 are Ubuntu builds close to Debian's 252.39 and 257.13; where it matters I compared the source. Not checked at all: Debian's own packages of `openssh-server` (Ubuntu packages of the same versions were read instead), systemd 259.11, arm64.

**Live tests for a later lab round.** Tests 1 to 3 (rollback) are described in section 2, test 8 (Xray and a busy port) in section 4, tests 9 and 10 (sandbox) in section 5. The rest:

4. **sshd on a real Debian 12 and 13.** (a) `sshd -t && systemctl reload ssh` with a second `Port` line: both ports listen, the session stays. (b) `ListenAddress 192.0.2.1` alone, then `systemctl restart ssh`: expected `failed`, status 255, no further try. With the drop-in of section 8: a new try every 30 seconds. (c) `systemctl stop ssh; ls -d /run/sshd`: expected missing.
5. **Firewall fails open.** Add a broken line to `/etc/ufw/before.rules`, reboot. Expected: SSH works, `ufw.service` is `failed`, `iptables -S INPUT` does not show the full rule set.
6. **Reboot against apt.** On 26.04 and Debian 13: start a long `apt-get install`, then `systemctl reboot; echo $?` in a second session. Expected: refused, 1. On 24.04: it reboots.
7. **Hung update with the real units.** With both files of section 11 and `TimeoutStartSec=2min` for the test: block the archive with a firewall rule that drops the packets, start `apt-daily.service`. Expected: `Result=timeout` after two minutes, no process left, and the next run works.

