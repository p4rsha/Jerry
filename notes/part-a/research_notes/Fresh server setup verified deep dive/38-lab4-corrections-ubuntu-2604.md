# Topic 38: fourth lab round, the corrections C1 to C8 on Ubuntu 26.04

Status: **finished**, 2026-12-23, tests from 11:01 to 13:06 UTC. Every point of the task was reached. Limits: section 8.

**Release and image.** Ubuntu 26.04.1 LTS, own overlay on the start disk `r-std-1` (standard cloud image of December 2026, fully upgraded on 2026-12-22, kernel 7.0.0-56). 2 GB of memory, 2 virtual processors, emulated (QEMU 8.2.2, no hardware virtualisation), three other testers on the same host. Times are not those of a real server.

**Words.** Lab-tested = seen in the booted machine, in the test with the number given (T38-1 to T38-23). Verified = read in the named file. The blocks of the report and of the draft were cut out by a script, word for word; only the placeholders were filled in (`<ssh-port>` = 22, `<tool>` = `vps`). Lab-only, never steps for a real server: the apt proxy, `https://` package sources, the lab's certificate, a second channel into the machine that works while the firewall is shut, a decoy site and an Xray client inside the same guest, one `allow` rule in Xray's config for the lab's web server.

## Summary for the report

Five of the six corrections hold on 26.04. **The text of C2 is wrong for Ubuntu and must be changed.**

| Correction | Fault on 26.04? | Does the cure work? | What the draft needs |
|---|---|---|---|
| C1, step 7 | **Yes, on emptied rules.** SSH dead 85 s before the timer was armed. If the first line is a call of its own, no timer comes at all | Yes, four states, same rule text | `systemctl is-active $N.timer \|\| exit 1`: the printed block does not stop by itself |
| C2, needrestart | **No.** The job ran once with mode `a` and no file. Ubuntu defers the unit that called needrestart | The file is read there and works | **Say that this fault is Debian's.** Keep the file everywhere as a cheap reserve |
| C4, Xray install | **Yes.** Old program, no sandbox, `systemctl` content | Yes, over a running Xray | remove `xray.new` on a failure, or it fills the disk |
| C5, repair | **Yes.** Rule gone in both families, check says `OK` | Yes, also from four damaged states | nothing |
| C8, status | Old sandbox line says "fine" for a process that runs as root. Old Multipath TCP line is right | Yes, one line fits both releases | print the `/proc` facts as `key=value`, with `grep -s` |
| C6, step 5 | Only with an empty folder; the image ships one file | Yes, exit codes as in the draft | nothing |

**New facts**

- C2, what is left on Ubuntu: a `<tool>-…` unit is restarted when **somebody else** replaces `libc6` at that moment, for example a daily update that was already running. The file prevents it.
- C2: `systemctl` fails five to eight times in a row during the replacement, with two different texts. "Ask again" is right.
- Plain SSH: Xray, the firewall and the session were left alone.
- C1: the old block ends with exit status 0 while SSH is shut. Only a fresh login, the check and the mark file show it.
- C1: in the middle of the new block a new login can time out for some seconds. The fresh login comes later, so nothing changes.
- With all corrections in place a restart changed nothing.

**The author's two statements**

- *No liability.* C1 and C5 count most: one can lock you out, the other quietly drops a rule while the check says `OK`. The new lines hold no secret and do not mark the server from outside. For some seconds of a second run there is no firewall. That costs little, because only SSH and 443 listen.
- *Set up once, then forgotten.* All cures are one-time lines in the tool. Nothing needs upkeep.

**Not covered:** a real provider, IPv6 from outside, arm64, real times. Most tests ran once.

## Corrections to round 1

Corrections to the draft of the addendum (`addendum-draft.md`), which is the text under test:

- Draft (C2) said: "When an upgrade replaces `libc6`, needrestart restarts every service that uses the old library, and the tool's own unit is one of them. … runs twice" | Correct: on Debian 13 only. On Ubuntu 26.04 the unit that called needrestart is deferred and the job runs once, with mode `a` and without any file. Ubuntu 24.04 has the same line of code | Source: lab-tested, tests T38-4 to T38-6; verified in `/usr/sbin/needrestart` of both releases
- Draft (overview at the top) said: "Three are faults that have nothing to do with Debian", and names C1, C2 and C5 | Correct: two, C1 and C5. C2 is a fault of Debian's needrestart | Source: lab-tested, tests T38-1, T38-4, T38-9
- Draft (Part 3, row N-067) said: "rec, only together with C2" | Correct for 26.04: rec, also without C2. The file is needed on Debian, on Ubuntu it is a cheap reserve (row 2.9 "on every release" can stay) | Source: lab-tested, tests T38-4 and T38-13
- Draft (C2) said: "On Debian the same file also holds" the line `$nrconf{restart} = 'a';` | Add: the same two lines may stand in the file on Ubuntu too. They load, and they only switch off what Ubuntu calls its "Ubuntu mode" | Source: lab-tested, 12:05 UTC (section 2)
- Draft (C1) said: `flush-all` "opens everything for some seconds, open sessions go on" | Correct, and add: on a server whose firewall is on, a new login can also time out for some seconds in the middle of the block, because each `ufw default …` line starts the firewall again | Source: lab-tested, test T38-3
- Draft (C1) said: `systemctl is-active $N.timer    # must print: active. If not, stop here` | The block as printed does not stop. When an old rollback with the same name was still running, `systemd-run` failed (`Unit vps-rollback.service was already loaded or has a fragment file.`), `is-active` printed `inactive` with exit status 4, and the next line of the block would have opened the firewall with no timer. Write `systemctl is-active $N.timer || exit 1`. With it the block ends with 1 and touches no rule. The same holds for step 5 | Source: lab-tested, tests T38-12, T38-19, T38-22
- Draft (C8) said: print the four lines of `/proc/<pid>/status` with `grep` | Correct: the script promises `key=value` lines. Use `p xray_process "$(grep -sE … | tr -s '\t' ' ')"`, see section 5. The report's own second extra line (`apt-config dump`) has the same fault | Source: lab-tested, test T38-8
- Draft (C4) said: `install … xray.new && mv -f …` | Add: when `install` fails for lack of room, `xray.new` stays behind and holds all the room that was left (11.7 MB in the test). End the line with `|| { rm -f /usr/local/bin/xray.new; exit 1; }` | Source: lab-tested on a small file system, tests T38-15 and T38-20

Corrections to the report that these tests confirm on 26.04 for the first time:

- Report (step 7) said: first the `ufw` lines, then the timer | Correct: the order of C1 | Source: lab-tested, tests T38-1 and T38-2
- Report (step S, repair block, and row N-096) said: "the four rules" | Correct: plus `ufw reject out 25/tcp` | Source: lab-tested, test T38-9
- Report (row N-067) said: a long step as a named unit, with `NEEDRESTART_MODE=a` | Correct on 26.04 as it stands | Source: lab-tested, test T38-4

Confirmed, and not lab-tested on 26.04 before:

- Step 7: the rollback script with `flush-all` in front fired for real and opened SSH again (T38-1).
- Row N-048: `ufw default …` on a running firewall is a hidden `ufw reload`, and it does the same damage (T38-1, T38-2).
- Row L2-1: after a fired rollback `systemctl is-active ufw` still says `active` (T38-1).
- C4: the two corrected lines over a running Xray (T38-7).
- C8: curl's exit code 60 means a bad certificate at the decoy, and the VPN works (T38-8).

## Checklist rows

Only rows whose proof, rating or text changes.

- NEW | Step 7 in the order: timer, stop if it is not armed, `flush-all`, rules, enable, check | must | ongoing: each run | script | order of the commands, plus `\|\| exit 1` | lab 26 (T38-3 in four states, T38-19, T38-22) | with the old order a second run on emptied rules shuts SSH with no timer
- 4.8 | Switch the firewall on under the rollback | must | once | script | command | lab 26 (T38-3) | the new order
- N-048 | Never `ufw reload`, `disable` plus `enable`, or `restart` as a repair | must | ongoing: each run | script | nothing | lab 26 (T38-1, T38-2) | `ufw default …` on a running firewall belongs in this list, unless `flush-all` came first
- L2-1 | After a fired rollback of step 7: stop and say so | must | ongoing: each run | script | text | lab 26 (T38-1) | the block ends with 0 also when SSH is shut (T38-21), so read the mark file, not the exit status
- N-096 | Repair of a damaged firewall | rec | ongoing: when needed | script | commands, plus `ufw reject out 25/tcp` | lab 26 (T38-9; four damaged states: T38-14) | writes the rules without their comments
- 4.21 | Close outgoing port 25 | rec | once | built-in | command | lab 26 (T38-9) | gone after the report's repair block
- N-067 | Long steps as a named unit | rec | ongoing: each run | script | nothing | lab 26 (T38-4 to T38-6) | works on 26.04 as the report says; the file of C2 is needed on Debian only
- 2.9 | needrestart restarts services | rec | once | built-in | file `/etc/needrestart/conf.d/50-<tool>.conf` | lab 26 (T38-5) | must on Debian, a cheap reserve on Ubuntu
- 8.3 | Install Xray by the tool's own steps | must | once | script | the program goes in as `xray.new`, then `mv -f`, and `xray.new` is removed on a failure | lab 26 (T38-7 over a running Xray, T38-20) | the last piece is new
- 8.5 | Xray is always started again | must | once | built-in | file | lab 26 (T38-7) | start line `enable`, then `restart`
- L2-6 | Two more lines in the status check | rec | ongoing: each run | script | nothing (check) | lab 26 (T38-8) | print them as `key=value`
- N-082 | TLS check after every start | must | ongoing: each change | script | nothing (check) | lab 26 (T38-8) | exit code 60: bad certificate at the decoy, the VPN works
- N-092 | The status check | must | ongoing: each run | script | nothing | lab 26 (T38-8) | `mptcp_listeners` with the new command fits both releases

## 1. C1, step 7: is SSH shut before the rollback is armed, and does the new block cure it?

### Takeaway

The fault exists on 26.04 and the new block cures it. With the old block SSH was dead for six and a half minutes and the timer was armed only 130 seconds after the block began. The new block passed in all four states: login at once, check `OK`, the same rule text in both address families. One thing the draft does not say: on a server whose firewall is on, new logins time out for a few seconds in the middle of the new block. Nothing has to change for that.

### Cited Findings

All **lab-tested**, Ubuntu 26.04.1, ufw 0.36.2-9build1, iptables 1.8.11, 2026-12-23. The blocks were cut out of the report and the draft by a script (`<ssh-port>` = 22, `<tool>` = `vps`) and ran as one script in one SSH call. Every fresh login was a new connection. A probe outside asked port 22 every four seconds. A second channel into the machine (a virtio port, lab only) showed the inside while the firewall was shut.

**T38-1, the old block on emptied rules** (11:12 to 11:21 UTC)

- First run of the old block on a server that never had ufw on (11:10): login 0, check `OK`, timer called off. No fault, as the draft says.
- Then `iptables -P INPUT ACCEPT; iptables -F`, the same for `ip6tables`. The server is open, `ufw status` says `active`, the check prints ten `DIFFERENT` lines.
- Then the old block again:

| Seconds after the start | What happens |
|---|---|
| 0 | `ufw default deny incoming` starts |
| 44 | port 22 is silent from outside |
| 59 | `ufw default allow outgoing` starts. Port 22 answers for some seconds, because ufw opens everything while it restarts, then it is silent again |
| **129** | **`systemd-run` arms the timer** |
| 142 | the block ends, `ufw --force enable` prints `Firewall is active and enabled on system startup` |
| 192 | a fresh login: 255, `Connection timed out during banner exchange` |
| 430 | the timer fires as planned (11:20:21). Port 22 answers 8 s later, and after 450 s the frozen call comes back with the whole output |

- Afterwards: `ENABLED=no`, both families `ACCEPT`, `ufw status` `inactive`, `systemctl is-active ufw` still `active`. The mark file `/run/vps-rollback.fired` tells the truth. The exit status of the block does not, see T38-21.

**T38-2, only the first old line as a call of its own** (11:33 to 11:36 UTC). A tool that sends single commands does it like this.

- The rules were emptied, a fresh login still worked. Then `sudo -n ufw default deny incoming`: the call came back after 76 s, with the words `Default incoming policy changed to 'deny'` and no error. The next fresh login: 255, `Connection timed out during banner exchange`.
- `systemctl list-timers 'vps-*'` is empty: **no rollback at all**. Both families have `-P INPUT DROP` and no jump into ufw's chains. The server cannot even reach its own 127.0.0.1. `ufw status` says `active`.
- On a real server only a restart from the provider's panel would help (inference: the rule files are good). Here the lab channel ran `ufw-init flush-all`, and SSH answered at once.

**T38-3, the new block of the draft, word for word, in four states** (11:21 to 11:33 UTC)

| State before | Time of the block | Fresh login right after | Check script | Rule text against the first run | Timer called off |
|---|---|---|---|---|---|
| first run, ufw never on | 62 s | 0 | `OK` | same | 0 |
| rules emptied | 158 s | 0 | `OK` | same | 0 |
| ufw off after the fired rollback of T38-1 | 39 s | 0 | `OK` | same | 0 |
| healthy | 117 s | 0 | `OK` | same | 0 |

- The times are emulated. The exit status of the SSH call was not measured in these four runs, but later in T38-22: 0. The timer was armed 1.6 to 2.3 s after the start, before the first change.
- "Same rule text": `iptables -S` has 100 lines and `ip6tables -S` 139 lines, with the same hash in all five runs, the first run of the old block included. ufw's own files (`user.rules`, `user6.rules`, `ufw.conf`, `/etc/default/ufw`) are the same too.
- `iptables-save` is not the same after `flush-all`: three empty tables stay behind (`ip mangle`, `ip6 mangle`, `ip nat`), all policies `ACCEPT`. Harmless, known from note 29. A tool that stores a hash of the rule text must take it from `iptables -S` and `ip6tables -S`, not from `iptables-save` or `nft list tables`.
- `ufw reject out 25/tcp` is there in both families, `LOGLEVEL=off`, the port 25 rule is not doubled (`Skipping adding existing rule`).
- `/usr/lib/ufw/ufw-init flush-all` works on a server that never had ufw on: no message, and the block goes on.

**What happens in between** (a witness inside read the policy and the SSH rule about every second, the probe asked from outside)

- On a first run and after a fired rollback ufw is off, so the `ufw` lines only write files. The server is open until `ufw --force enable`, and port 22 answers all the time.
- On a server whose `ufw.conf` says `ENABLED=yes` (rules emptied, or healthy) each `ufw default …` line starts the whole firewall again. Healthy state, emulated: open for 31 s after `flush-all`, then right again after the first `ufw default` line, then the second line stops ufw once more: **8 s without the SSH rule while the policy is still `DROP`**, then 12 s open, then right for good. The probe outside saw port 22 silent once, for 5 s in the healthy state and for 8 s in the emptied one. The open session went on each time.
- So the comment in the draft, "opens everything for some seconds, open sessions go on", is right, and one thing comes on top: a **new** login can time out for a moment in the middle of the block. On a real server this is far shorter (inference). The tool makes its fresh login only after the block has ended, so it does not matter.

**T38-12, the timer cannot be armed** (12:28 UTC). The first part of the new block, up to `systemctl is-active $N.timer`, was run while a service named `vps-rollback.service` was still working, as after a rollback that has just fired.

- `Failed to start transient timer unit: Unit vps-rollback.service was already loaded or has a fragment file.` Then `inactive`, exit status 4, and no timer in the list. As printed, the block goes on with `flush-all` after that. The comment "If not, stop here" must become code: `systemctl is-active $N.timer || exit 1`.
- As soon as the old service had ended, the same lines armed the timer.

**T38-16, the new block sent on stdin to plain `sh`** (12:37 to 12:40 UTC): `ssh … 'sudo -n sh -s' < block`, on a healthy server. `/bin/sh` is `dash` there. No line of the block ate the rest of the script from stdin. Done after 153 s, fresh login 0, check `OK`, the same rule text as in the first run.

**T38-18, the control: the report's old block on a healthy server** (12:50 to 12:53 UTC). Firewall on, check `OK`, then the old block as a second run.

- It passes: fresh login 0, check `OK`, the same rule text. The timer was armed only 121 s after the start, but port 22 was silent just twice, for 5 s and for 4 s.
- So the draft names the cause rightly: the old order shuts SSH only when the rules in the kernel were emptied or damaged before. A second run on a healthy server gets away with it.

**T38-19, the line `systemctl is-active $N.timer || exit 1`** (12:54 and 12:56 UTC). The whole new block with this line in place of the printed one, over SSH, while an old `vps-rollback.service` was still running. Two runs: the first for the rules, the second for the exit status.

- The block stopped at that line: exit status 1 after 14 s, no `ufw` line ran, `iptables -S` and `ip6tables -S` were untouched, check `OK`.

**T38-21, the exit status of every line of the old block on emptied rules** (12:57 to 13:00 UTC, run inside through the lab channel).

- All `ufw` lines ended with 0, the first one and the last one (`ufw --force enable`) too, and so did the block. At that moment both families had `-P INPUT DROP` and nothing else in `INPUT`, and a fresh login got 255.
- So a tool that reads only exit statuses takes a server without SSH for a success. The comment in the report and in the draft, "its exit status proves nothing: run the check", is right.
- My trace broke the `systemd-run` line in this run, so it says nothing about the timer.

**T38-22, the new block with `|| exit 1`, on stdin to `sudo -n sh -s`** (13:00 to 13:04 UTC), on a server with emptied rules: the SSH call ended with 0 after 172 s, fresh login 0, check `OK`, the same rule text, the port 25 rule in both families, timer called off with 0.

## 2. C2, steps 6 and 9, row N-067: does needrestart restart the tool's own unit?

### Takeaway

Not on 26.04. Ubuntu's needrestart puts off the restart of "the service that called needrestart", so a long step in a unit of its own runs once, also with `NEEDRESTART_MODE=a` and without any file. Debian's package lacks this line of code. The file line of the draft still has a use on Ubuntu: it protects the tool's unit when **another** program replaces `libc6` at that moment. It works there, at the path of the draft.

### Cited Findings

- **Verified in the program.** `/usr/sbin/needrestart` of 26.04 (package 3.11-1ubuntu2.26.04.1), lines 1155 to 1157: "Default to defer restarting the service that called needrestart, as it could result in needrestart committing suicide", `$restart = 0 if ($self_unit =~ /${rc}$/);`. The Ubuntu changelog calls it "Prevent needrestart restarting itself (LP #2067482)". 24.04's program has the same line (1091). Debian 13's package 3.11-1.1~deb13u2 does not have it (searched, no hit).

**The job:** `systemd-run --unit=vps-up -p RemainAfterExit=yes -p RuntimeMaxSec=1800 /bin/sh nr.sh`, as in row N-067. The script writes a line at its start and at its end and installs `libc6` once more (`apt-get -y --reinstall install libc6`), as in test T33-9. All **lab-tested** on 26.04.

| Test | Mode | File | The job ran | needrestart about the unit |
|---|---|---|---|---|
| T38-4 (11:38) | `a` | none | **once**. One `Started` in the journal, the same invocation ID, `Result=success` | under `Service restarts being deferred` |
| T38-5 (11:48) | `a` | the draft's | **once**, the same | the same |
| T38-6 (11:59) | `l` | none | **once**, the same | only listed, nothing on the server was restarted |

- **The file at the path of the draft is read.** `/etc/needrestart/conf.d/50-vps.conf`, `perl -c` says `syntax OK`. In T38-5 two more units ran beside the job, with the same endless loop as their program: `vps-job.service` and `other-job.service`. needrestart deferred `vps-job` and **stopped and started `other-job`** (11:52:55). So a unit that is not the caller is restarted when nothing protects it, and the line protects it. The counter-check is T38-6, without the file: there `vps-job.service` stands in the list `Services to be restarted`.
- What was restarted in both runs with mode `a`: `chrony`, `cron`, `fwupd`, `multipathd`, `polkit`, `rsyslog`, `ssh`, `systemd-journald`, `systemd-networkd`, `systemd-resolved`, `systemd-udevd`, `udisks2`, and my own lab unit. Deferred by Ubuntu's own list: `dbus`, `systemd-logind`, the two `getty` units, `ModemManager`, `networkd-dispatcher`. No failed unit.
- **While `libc6` is replaced, `systemctl` fails for a while**, as the draft says. A poll of `systemctl show vps-up` got `Failed to connect to system scope bus via local transport: Connection refused` five times in T38-4 (19 s, emulated), seven times in T38-5 and eight times in T38-6, once with other words: `Failed to get properties: Transport endpoint is not connected`. So the code must not look for one text. The rule "ask again" holds on 26.04.

**T38-13, the same command over a plain SSH session** (12:23 to 12:27 UTC, **lab-tested**), on a server with the firewall on and Xray running, no file: `sudo -n env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y … --reinstall install libc6`.

- `apt` reported no error, the SSH session went through, a fresh login afterwards worked at once. The same again at 13:04 (T38-23, after the restart of T38-17), for the exit status: `apt-get` 0, the SSH call 0 after 107 s, fresh login 0, firewall check `OK`, `dpkg --audit` silent, and `vps-job.service` in the `systemctl restart` line once more.
- **Nothing was restarted that should not be.** Restarted: the 12 system services named above, and the four Python helpers of the lab. Not restarted: `xray` (same process, `NRestarts=0`, a page through the VPN came), the Xray client of the lab, `dbus`, `systemd-logind`, `user@1001.service`, the session itself. The firewall check still said `OK`.
- **The tool's own unit beside it was restarted.** `vps-job.service` stood in the `systemctl restart` line, and afterwards it had another invocation ID and another main process. This is the hole that the file of the draft closes on Ubuntu.
- The journal shows only the first `Started` line of `vps-job`, not its stop and its second start. `systemd-journald` was restarted by the same command, so the lines were probably lost (inference). So a tool that wants to know must compare the invocation ID and must not search the journal.

- **Both lines in one file on Ubuntu** (the form that the draft gives for Debian), 12:05 UTC: `perl -c` says `syntax OK`. `NEEDRESTART_MODE=l needrestart -v -m u`, which is how Ubuntu's apt hook calls it, prints `eval /etc/needrestart/conf.d/50-vps.conf`, then `Disabling Ubuntu mode, explicit restart mode configured`, and still defers `vps-job` and lists `other-job`. So one file for all releases does no harm. On Ubuntu the line `$nrconf{restart} = 'a';` brings nothing, because `a` is the default of the apt hook there (**verified** in the program, line 261).

### Inferences

- The text of C2 must name the release. "When an upgrade replaces `libc6`, needrestart restarts … the tool's own unit" is true for Debian 13 and wrong for both Ubuntu releases (24.04 by its source only, see note 37 for the live test).
- Keep the file on every release all the same. It costs one line. On Ubuntu it closes a smaller hole: step 6 stops the two apt **timers**, but a daily update that is already running goes on. The tool's unit then waits for the apt lock, and the needrestart of the daily update would restart it.
- `NEEDRESTART_MODE=l` is not needed on Ubuntu.
- Comparing the invocation ID stays a good last check on every release.

## 3. C4, step 12: the two corrected lines over an Xray that already runs

### Takeaway

Both lines work on 26.04. After them the new program runs with the whole sandbox. With the report's old lines the old program went on, without the sandbox, while every status command called the server healthy.

### Cited Findings

**T38-7** (12:08 to 12:14 UTC, **lab-tested**). To make the difference visible, the program that ran before was an older release: v26.10.31, started without `30-hardening.conf`. Then came v26.11.9 (the zip with the report's hash) and the sandbox file, first with the old lines, then, from the same start, with the lines of the draft.

| | Before | After the report's old lines | After the draft's lines |
|---|---|---|---|
| exit codes | | `install` 0, `enable --now` 0 | 0 and 0 |
| main process | started 12:09:14 | **the same process** | a new one |
| program of the process (`/proc/<pid>/exe`) | v26.10.31 | **v26.10.31**, `/usr/local/bin/xray (deleted)` | v26.11.9 |
| program on the disk | v26.10.31 | v26.11.9 | v26.11.9, `755 root:root` |
| `CapEff` | `0000000000003400` | **`0000000000003400`** | `0000000000000400` |
| `Seccomp` | 0 | **0** | 2 |
| `/` for the process | writable | **writable** | read-only |
| what `systemctl show` and `systemd-analyze security` say | `ProtectSystem=no`, `6.9 MEDIUM` | `ProtectSystem=strict`, `NeedDaemonReload=no`, `1.4 OK` | the same as in the column before |

- After `install … xray.new && mv -f …` no `xray.new` is left in `/usr/local/bin`.
- `systemd-analyze --recursive-errors=no verify`: exit 0.
- The first moments of the start: the `restart` line returned after 33 s (emulated), and at that moment port 443 was not open yet, but the process had its rights already (`Uid` 982, `CapEff` 400, `Seccomp` 2). Port 443 was open 3 s later. The state "still a helper of systemd" was not seen in this run.
- **A second run over the new program** (the same two lines again): exit 0, another process than before, the same good values. Every run of the tool therefore cuts the open VPN connections once (inference). A tool that wants to avoid this can compare the hash of the running program and the unit files first.

**T38-15, the new first line when there is not enough room** (12:36 UTC, **lab-tested**, on a small file system in memory that stood for `/usr/local/bin`). 12 MB were free, the program needs 35 MB.

- `install: cannot install … No space left on device (os error 28)`, exit 1. The `mv` did not run, and the old program is whole. That is what the draft promises.
- **`xray.new` stays behind** with 11.7 MB and mode 600, and the file system is full to the last byte. On a real server that would hold the last free room until somebody looks. The cure is one more piece at the end of the line, see T38-20.

**T38-20, the same line with a clean-up at its end** (12:54 UTC, **lab-tested**, with the exact paths, in a mount namespace of its own so that the real `/usr/local/bin` stayed as it was).

```sh
install -m 755 -o root -g root "$T/xray" /usr/local/bin/xray.new && mv -f /usr/local/bin/xray.new /usr/local/bin/xray || { rm -f /usr/local/bin/xray.new; exit 1; }
```

| Free room | Exit status | Afterwards |
|---|---|---|
| 12 MB, too little | 1 | only `xray`, still the old file, and the 12 MB are free again |
| 57 MB, enough | 0 | only `xray`, a new file |

## 4. C5, step S: the repair block and the rule against port 25

### Takeaway

The fault exists on 26.04 and the new line cures it. The report's block loses the rule in both address families, and the check script still prints `OK`.

### Cited Findings

**T38-9** (12:18 to 12:23 UTC, **lab-tested**). Before: step 7 done with the new block, check `OK`, the rule against port 25 in both families. The rollback of step 7 was armed before each repair and called off after it (exit 0).

| | After the report's block | After the draft's block |
|---|---|---|
| time (emulated), last exit status | 38 s, 0 | 55 s, 0 |
| check script of step 7 | **`OK`** | `OK` |
| `iptables -S ufw-user-output \| grep -- '--dport 25 '` | **nothing, exit 1** | `-A ufw-user-output -p tcp -m tcp --dport 25 -j REJECT --reject-with tcp-reset` |
| the same with `ip6tables` and `ufw6-user-output` | **nothing, exit 1** | `-A ufw6-user-output -p tcp -m tcp --dport 25 -j REJECT --reject-with tcp-reset` |
| `iptables -S` and `ip6tables -S` against the first run of step 7 | each one line shorter: the rule for port 25 | the same, line for line |
| `ENABLED`, `LOGLEVEL` | `yes`, `off` | `yes`, `off` |
| copies left by `reset` in `/etc/ufw/` | none | none |

- `ufw logging off` survives the repair on 26.04 too.
- One small difference stays after a repair: the block writes the two `allow` rules without `comment 'ssh'` and `comment 'https'`, so `user.rules` and `user6.rules` are not the same files as after step 7. The rules in the kernel are the same. Whoever compares the files byte by byte sees a difference that means nothing. Writing the two comments in the repair block as well would end that.

**T38-14, the draft's repair block against four damaged states on 26.04** (12:29 to 12:36 UTC, **lab-tested**). The report had only the short form for 26.04 (row N-096). The rollback was armed before each repair.

| Damage | The check says | After the draft's block |
|---|---|---|
| rules emptied, then `ufw reload`: SSH shut, the server cannot reach its own 127.0.0.1 | `INPUT: -P INPUT DROP` in both families | `OK`, same rule text, port 25 rule there, 49 s |
| one port too many (`ufw allow 8080/tcp`) | four lines, kernel and next boot, both families | `OK`, same rule text, port 25 rule there, 57 s |
| a line in `before.rules` that cannot be loaded | `13 rules instead of 14`, `next boot: before.rules cannot be loaded` | `OK`, same rule text, port 25 rule there, 45 s |
| a foreign rule in front of `INPUT` | the whole chain | `OK`, same rule text, port 25 rule there, 65 s |

`ufw status` said `active` in all four states, as before.

## 5. C8, step S: the new lines of the status check with a running Xray

### Takeaway

All of them work on 26.04 and tell the truth where the old sandbox line does not. One change of form is needed: the `/proc` line does not print `key=value`, so it breaks the format of the script. A form that fits is below.

### Cited Findings

**T38-8** (12:14 to 12:20 UTC, **lab-tested**, Xray v26.11.9 with the report's three unit files).

**Multipath TCP**

| State | Old line, `ss -M -H -l -n \| grep -c .` | New line, `ss -H -ltnie \| grep -c tcp-ulp-mptcp` |
|---|---|---|
| Xray runs, nothing else | 0 | 0 |
| one Multipath TCP listener open on port 9191 | 1 | 1 |
| `net.mptcp.enabled = 0`, the same program | 0, the program ends with `Protocol not available` | 0 |

On 26.04 the old line is not blind (only 24.04 lacks the kernel module, note 36). The new line is right on 26.04 too, so one line fits both releases.

**The process of Xray**

| State | New line, `/proc/<pid>/status` | Old line, `systemctl show` |
|---|---|---|
| healthy | `Uid` 982, `CapEff` `0000000000000400`, `NoNewPrivs` 1, `Seccomp` 2 | `xray`, `strict`, `yes` |
| injected fault: `User=root` and no sandbox file | **`Uid` 0**, `CapEff` `0000000000003400`, `NoNewPrivs` 1, **`Seccomp` 0** | `root`, `no`, `yes` |
| the files are repaired, Xray is not restarted | **still 0**, `3400`, 1, 0 | **`xray`, `strict`, `yes`**: wrong |
| restarted | 982, `0000000000000400`, 1, 2 | `xray`, `strict`, `yes` |
| Xray stopped | `grep: /proc/0/status: No such file or directory` | `xray`, `strict`, `yes`: says nothing about it |

**The whole script** (`status.sh` of the report with the draft's lines in the places that the draft names, sent as `sh -s`): exit 0, first line `status_format=1`, last line `end=1`, nothing on stderr, `xray_tls=2.63 0 16`, `mptcp_listeners=0`.

- **Nine of its 68 lines are not `key=value`.** The four lines from `/proc` look like `CapEff:<tab>0000000000000400`, and the five lines of the report's second extra line (`apt-config dump`) look like `APT::Periodic::Unattended-Upgrade "1";`. The report says that the script prints `key=value` and nothing else. A reader that splits at `=` loses them. This form was run and fits:

```sh
pid=$(systemctl show xray -p MainPID --value)
p xray_process "$(grep -sE '^(Uid|CapEff|NoNewPrivs|Seccomp):' /proc/$pid/status | tr -s '\t' ' ')"
# prints: xray_process=Uid: 982 982 982 982;CapEff: 0000000000000400;NoNewPrivs: 1;Seccomp: 2
```

With Xray stopped the value is empty (`grep -s` keeps the error line away). `pid` is already set by the group "5 Xray runs" of the script. The user number (982 here) is not the same on every server: test only that it is not 0.

**The new verdict for the judge** (curl's exit code 60)

| State of the decoy | Own port | Decoy itself | A page through the VPN |
|---|---|---|---|
| good certificate | `0.707532 0 55` | `0.784888 0 55` | 200 |
| **certificate expired** (2026-01-01) | `0.000000 10 60`, twice | `0.000000 10 60` | **200** |
| decoy switched off | `0.000000 1 35` | `0.000000 0 7` | none |

So the verdict of the draft is right on 26.04: 60 means that the certificate is not valid, and the VPN works. A decoy that is really dead gives another number (7), and the VPN is dead too.

**The first moments of a start** (12:36 UTC, two restarts with `systemctl restart --no-block xray`, `/proc` read as fast as it went; seconds are emulated)

| Seconds, run 1 / run 2 | Name of the main process | `Uid` | `CapEff` | `NoNewPrivs` | `Seccomp` | Port 443 |
|---|---|---|---|---|---|---|
| 3.4 / 2.0 | `systemd`, `16`, `(xray)` | **0** | **`000001ffffffffff`** | 0 | 0 | closed |
| 6.9 / 3.8 | `(xray)` | 982 | `0000000000000100` | 1 | 2 | closed |
| 7.4 / 4.1 | `xray` | 982 | `0000000000000400` | 1 | 2 | closed |
| 10.9 / 5.8 | `xray` | 982 | `0000000000000400` | 1 | 2 | listens |

So the sentence of the draft holds on 26.04: "Ask only when port 443 listens: in the first seconds of a start the process is still a helper of systemd". A check that comes too early calls a healthy Xray "root without a sandbox".

## 6. C6, step 5: `grep -s` in the scan, and the exit codes of the clean-up lines

### Takeaway

On the 26.04 standard image the old scan prints nothing, because the folder holds one file. With an empty folder it prints the error line of Debian, and `-s` cures it. The exit codes of the draft are right on 26.04.

### Cited Findings

**T38-10, the scan** (12:27 UTC, **lab-tested**). The whole block of step 5, once with `grep -HniE`, once with `grep -sHniE`.

| `/etc/ssh/sshd_config.d` | Old form | New form |
|---|---|---|
| as shipped (one file, `60-cloudimg-settings.conf`) | no output | no output |
| emptied | `grep: sshd_config.d/*.conf: No such file or directory` | no output |
| with a foreign file (`Match User x`, `AllowUsers y`) | not run | finds both lines with file name and line number |

So `-s` hides only the missing file and still finds what it must find.

**T38-11, the clean-up of the default user `ubuntu`** (12:27 to 12:29 UTC, **lab-tested**)

| State before | `pkill -KILL -u ubuntu` | `userdel -r ubuntu` | `visudo -c` | `systemctl reset-failed user@1000.service` |
|---|---|---|---|---|
| the user is logged in over SSH | 0, the session ends at once | 0 | 0 | **0**: the unit was `failed` (`Result=signal`), afterwards it is not |
| the user exists, no process | **1** | 0 | 0 | **1**, `Unit user@1000.service not loaded.` |
| the user is gone (second run) | **2**, `invalid user name: ubuntu` | **6** | 0 | **1**, the same text |

- `userdel -r` prints `ubuntu mail spool (/var/mail/ubuntu) not found` and still ends with 0. This is no fault.
- `userdel` did not stumble over the killed processes: with four processes of the user before `pkill`, the next command worked at once. One run.
- In the first state `/home/ubuntu` and the lines in `/etc/subuid`, `/etc/group` and `/etc/shadow` were gone too.

## 7. Everything together after a restart

**T38-17** (12:40 to 12:50 UTC, **lab-tested**). Before: step 7 with the new block, the repair block with the port 25 rule, Xray v26.11.9 installed with the new lines, the file of C2 in place. Then `systemctl reboot`.

- The boot ID changed, and SSH answered after about 460 s (emulated, the host was overloaded). A fresh login worked, the check script said `OK`.
- `iptables -S` and `ip6tables -S` were the same as before the restart, line for line. The three empty tables that `flush-all` leaves behind were gone. The port 25 rule was there in both families, `LOGLEVEL=off`.
- Xray ran and listened on 443: `Uid` 982, `CapEff` `0000000000000400`, `NoNewPrivs` 1, `Seccomp` 2. A page through the VPN: 200. Multipath TCP listeners: 0.
- `systemctl is-system-running` said `degraded`: `networkd-dispatcher.service` (`start operation timed out`) and `user@1001.service` (`State 'stop-sigterm' timed out`). Both are time-outs on a very slow machine, not effects of the corrections (inference).

## 8. Not reached, and limits

Every point of the task was reached. What these tests do not show:

- Emulated and overloaded host: the order of events is real, the lengths of time are not. The gaps of some seconds in C1 will be shorter on a real server, but they are not zero (inference).
- Most tests ran once. Twice or more: the new block of C1 (six full runs: four states, then twice on stdin), the lines of C4 (twice), the start of Xray (twice), the `libc6` run over plain SSH (twice).
- No real provider, no provider firewall, no IPv6 from outside (the IPv6 rules were compared as text only), no arm64, no 26.04 image of a provider. Such an image can have other files in `/etc/ssh/sshd_config.d`.
- Ubuntu 24.04: only the source of its needrestart was read here. The live tests are in note 37.
- "Somebody else replaces `libc6`" was a plain SSH session (T38-13, T38-23), not the real daily update.
- **A fault in my own helper.** Until 12:56 the script that made the SSH calls printed the exit status of `date` in place of the status of `ssh`, so it always said 0. No statement in this file rests on it any more: those that need an exit status were measured again (T38-19, T38-21, T38-22, T38-23), the others were taken out. The fresh logins, the exit statuses measured inside the server and all other results were not affected.

## 9. Test log

"Expected" is what the draft or the notes 33 and 34 say. For the extra tests (T38-12 to T38-23) it is what I expected before the run. All on Ubuntu 26.04.1, emulated, 2026-12-23, times in UTC.

| Test | Time | What | Expected | Seen |
|---|---|---|---|---|
| T38-1 | 11:12 to 11:21 | old block of step 7 on emptied rules | SSH shut before the timer is armed | as expected |
| T38-2 | 11:33 to 11:36 | only its first line, as a call of its own | SSH shut, no timer | as expected |
| T38-3 | 11:21 to 11:33 | new block in four states | login, `OK`, same rule text | as expected |
| T38-4 | 11:38 to 11:42 | `libc6` in a unit, mode `a`, no file | the job runs twice, as on Debian 13 | **once** |
| T38-5 | 11:48 to 11:58 | the same with the draft's file | file is read, once | as expected |
| T38-6 | 11:59 to 12:05 | the same with mode `l`, no file | once, nothing restarted | as expected |
| T38-7 | 12:08 to 12:15 | old and new lines of step 12 over a running Xray | old process goes on, new lines cure it | as expected |
| T38-8 | 12:14 to 12:20 | the three status lines | they tell the truth | as expected, but not in the form `key=value` |
| T38-9 | 12:18 to 12:23 | old and new repair block | port 25 rule lost, then kept | as expected |
| T38-10 | 12:27 | scan of step 5, old and new | old form prints an error line | only when the folder is empty |
| T38-11 | 12:27 to 12:29 | exit codes of the clean-up | as in the draft | as expected |
| T38-12 | 12:28 | the timer cannot be armed | the printed block goes on | as expected |
| T38-13 | 12:23 to 12:27 | `libc6` over plain SSH, no file | session and Xray stay | as expected, `vps-job` was restarted |
| T38-14 | 12:29 to 12:36 | new repair block, four damaged states | `OK`, same rule text | as expected |
| T38-15 | 12:36 | new install line, too little room | old program whole | as expected, but `xray.new` stays |
| T38-16 | 12:37 to 12:40 | new block on stdin to `sh`, healthy server | passes | as expected |
| T38-17 | 12:40 to 12:50 | restart with everything in place | nothing changes | as expected |
| T38-18 | 12:50 to 12:53 | old block on a healthy server | passes | as expected |
| T38-19 | 12:54, 12:56 | new block with `\|\| exit 1`, old rollback still running | stops with 1, no rule touched | as expected |
| T38-20 | 12:54 | install line with the clean-up at its end | 1, nothing left behind | as expected |
| T38-21 | 12:57 to 13:00 | exit status of every line of the old block, emptied rules | 0 everywhere | as expected |
| T38-22 | 13:00 to 13:04 | new block with `\|\| exit 1` on stdin, emptied rules | passes with 0 | as expected |
| T38-23 | 13:04 to 13:06 | T38-13 once more, for the real exit status | 0 | as expected |

