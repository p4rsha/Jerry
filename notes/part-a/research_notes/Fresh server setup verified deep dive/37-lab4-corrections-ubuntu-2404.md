# LAB 4, topic 37: the corrections C1 to C7 on Ubuntu 24.04, one by one

**Status: finished, 2026-12-23. The last test ended at 13:04 UTC.**

All tests ran on Ubuntu 24.04.5 LTS (standard cloud image of December 2026, fully upgraded: start disk `n-std-1`, kernel 6.8.0-163, ufw 0.36.2-6, iptables 1.8.10, needrestart 3.6-7ubuntu4.6, systemd 255.4-1ubuntu8.19, initramfs-tools 0.142ubuntu25.8). One emulated machine (QEMU without hardware acceleration), 2 processors, 2 GB of memory. All times are emulated. The blocks under test were cut out of the report and out of the draft addendum by machine, with `<tool>` = `vps`, `<ssh-port>` = `22`, `<admin>` = `keeper`.

## Summary for the report

The new texts of the draft work on Ubuntu 24.04. Two statements must change (C2, C3), one open point is settled (C7), and one new fault showed up: the repair line for dpkg can say 0 and heal nothing.

| Correction | Fault on 24.04 | Cure on 24.04 | Change in the draft |
|---|---|---|---|
| C1, order of step 7 | **confirmed**: SSH shut 74 s before the timer was armed. With one call per line it is never armed (T37-1) | **works** in four states, same rule text (T37-2) | small: only the mark file tells whether the rollback has fired |
| C2, needrestart | **not there** for the unit that runs `apt-get`: Ubuntu's package protects it. **There** for every other running unit of the tool (T37-5) | the file line works, so does mode `l` | yes: "runs twice" holds for Debian 13, not for 24.04 |
| C3, 24.04 loop | **confirmed**: `find` is silent when an image is missing (T37-3) | works as written, but is **silent for a cut at 11 MB** | better loop, finds every cut (form of note 39, fits the minimal image too) |
| C5, repair block | **confirmed**: port 25 rule gone, check prints `OK` (T37-4) | **works**, same rule text as after a first run | none |
| C6, step 5 | only with an empty folder. 24.04 ships one file there (T37-6) | works, exit codes right | none |
| C7, restart while apt works | an `apt-get` of the tool's own is **cut off** within 11 s: no wait, no refusal, exit 0, over SSH and in a unit (T37-7) | `systemd-inhibit --list` shows apt with `block`. This look is the only protection | fill in the open point |

**New (T37-7).** When dpkg was cut off while it unpacked a package, `dpkg --configure -a`, the full upgrade and `apt-get -f install` all ended with 0 and healed nothing. Only `dpkg --audit` showed the damage, only `apt-get --reinstall install <package>` cured it. So the tool must read `dpkg --audit` after the repair line of step 6 too. The daily update went on for all other packages.

The author's two statements:

- *The setup must not become a liability.* Nothing in the new texts is visible from outside. A second run of step 7 opens the firewall twice for some seconds. Afterwards only 22 and 443 are let in (check `OK`).
- *Set up once, then forgotten.* A restart in the middle of an upgrade leaves a server that looks healthy (`running`, no failed unit) with a broken package. The look before every restart is a must.
- *In proportion.* The line of C2 is a small extra on 24.04. The risk behind C3 is small too, because 24.04 renames a new image only after success (now seen). Both cost nothing.

**Limits.** One machine, single runs, the standard image, emulated. No real provider, no login over IPv6 from outside.

## Corrections to round 1

**The report**

- Report (step 7) said: the `ufw` lines first, then the timer | Correct: the timer first, then `flush-all`, then the rules. On 24.04 the old order shut SSH 74 s before the timer was armed. With one SSH call per line the timer was never armed | Source: lab-tested, tests T37-1 and T37-2
- Report (step 5, line 324, used in step 7 too) said: `systemctl stop <tool>-rollback.timer`, "exit 0: cancelled in time" | Correct: it also ends with 0 when the rollback has just fired and is still working. Only the mark file `/run/<tool>-rollback.fired` decides | Source: lab-tested, test T37-2
- Report (step 10, row N-068) said for 24.04: `find /boot -name 'initrd.img-*' -size -10M` | Correct: it is silent when an image is missing, for an image of 9.8 MB, and for every later cut. Use the loop of T37-3 | Source: lab-tested, test T37-3
- Report (step S, row N-096) said: the repair block brings the firewall of step 7 back | Correct: it loses `ufw reject out 25/tcp` in both families, and the check script prints `OK` | Source: lab-tested, test T37-4
- Report (step 5, N-018) said: the scan prints "nothing" | Correct: with an empty `sshd_config.d` it prints an error line. On 24.04 as shipped the folder holds one file, so the line does not show there | Source: lab-tested, test T37-6
- Report (step 5, line 329) said: on a second run `pkill` 2, `userdel` 6 | Add: `pkill` 1 when the user exists without a process, and `reset-failed` 1 when no unit had failed. Both are good | Source: lab-tested, test T37-6
- Report (step 6 and rows N-042 and N-056) said: `dpkg --configure -a` repairs an interrupted package run | Correct: only when the run was cut off while it configured. Cut off while it unpacked, the line ends with 0 and heals nothing. Read `dpkg --audit` after it, then `apt-get --reinstall install <the named packages>` | Source: lab-tested, test T37-7

**Notes of round 2 and 3**

- Round 2 (33-lab3-debian-13-full-run.md, T33-9, and 34-lab3-debian-13-differences.md, T6.1) said: on Ubuntu "the trap is likely there as well" | Correct: on 24.04 needrestart puts off the unit that runs `apt-get`, by a patch of Ubuntu. The job runs once. Other units of the tool are restarted | Source: lab-tested, test T37-5
- Round 2 (35-lab3-kernel-update-small-memory.md, A7) said: "The restart is accepted at once, but the server first finishes the update" | Correct for the daily update only. An `apt-get` that the tool started is cut off within 11 s | Source: lab-tested, test T37-7
- Round 2 (35-lab3-kernel-update-small-memory.md, last table) said: a quicker check for late cuts "was not reached" | Correct: there is one, about 3 s per image | Source: lab-tested, test T37-3

**Confirmed, and not lab-tested on 24.04 before**

- The rollback of step 7 in the form with `flush-all` first ("was not fired itself"): it fired in the planned second and SSH answered again about 10 s later (T37-1).
- Row N-069, "24.04 would cut dpkg off": right for an `apt-get` over SSH (T37-7).
- Draft C1, C3, C5 and C6: each new text works on 24.04 as written (T37-2, T37-3, T37-4, T37-6).

## Checklist rows

- NEW | Step 7 in this order: timer, `flush-all`, rules, enable, check | must | ongoing: each run | script | order of the commands | lab 24, in four states (T37-2) | the old order shut SSH before the timer was armed (T37-1)
- 3.8 | Rollback timer | must | once | script | script file, timer, mark file | lab 24, fired for real once more (T37-1) | the mark file decides, never the exit status of `systemctl stop`
- N-096 | Repair of a damaged firewall | rec | ongoing: when needed | script | commands, plus `ufw reject out 25/tcp` | lab 24 (T37-4) | same rule text as after the first run
- N-068 | Before every restart: each boot image is whole. 24.04: the loop of T37-3, in the form of note 39 (T39-3) | must | ongoing: each run | script | nothing (check) | lab 24 (T37-3): 12 of 12 cuts found, no false alarm | the size loop of the draft misses cuts above 10 MB
- N-067 | Long steps as a named unit | rec | ongoing: each run | script | nothing (a transient unit) | lab 24 (T37-5) | on 24.04 safe with mode `a`. The file line protects a second unit of the tool
- 2.9 | needrestart | rec | once | built-in | file of the draft, one line on Ubuntu | lab 24 (T37-5): read at that path, works | `perl -c` after writing it
- N-018 | Look for everything that beats `00-hardening.conf` | must | ongoing | script | nothing (check) | lab 24 (T37-6) | `grep -s`
- 3.18 | Remove the default user | rec | once | script | commands | lab 24 (T37-6), three states | good exit codes: `pkill` 0, 1, 2; `userdel` 0, 6; `reset-failed` 0, 1
- N-042 | Repair an interrupted package run before anything else is installed: `dpkg --configure -a`, **then `dpkg --audit` must print nothing**, else reinstall the named packages | must | ongoing: each run | script | command | lab 24 (T37-7) | the exit status 0 of the repair proves nothing
- N-069 | No restart while apt works | must | ongoing: each run | script | nothing (check) | lab 24 (T37-7), over SSH and in a unit | on 24.04 the look at the list is the only protection. Look and restart in one call, line in T37-7. `--check-inhibitors=yes` is no way out

## What the draft addendum needs for 24.04, place by place

- **"The short version", third point.** C2 is no fault "that has nothing to do with Debian". The unit that runs the upgrade is restarted on Debian 13 only. On 24.04 Ubuntu's package prevents it (T37-5). Note 38 found the same on 26.04 (T38-4 to T38-6). On the standard image the folder of the file exists already, on the minimal image it needs `mkdir -p` first (note 39, T39-1).
- **C1, line "Ubuntu: TO BE FILLED".** Text that my tests support: "24.04: the old order shut SSH 74 seconds before the timer was armed. Sent line by line, the timer was never armed and only the console was left. The new order ran in four states (first run, rules emptied, ufw off after a fired rollback, healthy): fresh login at once, check `OK`, the same rules in both address families (note 37, T37-1 and T37-2)." Two small additions: the 300 seconds now also cover the `ufw` lines, and the mark file alone tells whether the rollback has fired.
- **C2, "The fault".** Say "on Debian 13" after "The job is stopped and started again and runs twice". Add: "On 24.04 the unit that runs `apt-get` is left alone, but every other running unit of the tool is restarted, by its own upgrades and by the daily update." Keep the file on every release: it costs nothing and it is read there.
- **C2, "One more rule for the code".** The words differ on 24.04: `Failed to get properties: Transport endpoint is not connected`. Test the exit status, not the words.
- **C3, the 24.04 loop.** It works as written for a missing image, an empty file and an image below 10 MB. Better: the loop of T37-3, which also finds a late cut, **in the form that note 39 prints (T39-3)**. That form has one condition more, because a healthy minimal image has no boot image for its first kernel. I ran it on the standard image too, with the right answers. So one loop fits both 24.04 images. The sentence "for 24.04 read in the script, not seen" can go: a build that was cut off left the old image and an empty `.new` file (T37-7).
- **C5, "Ubuntu: TO BE FILLED".** Text: "24.04: the block as printed lost the rule in both families and the check printed `OK`. The block with the new line brought back the same rule text as a first run, also after three kinds of damage at once (note 37, T37-4)."
- **C6.** Right on 24.04 too. As shipped the folder holds `60-cloudimg-settings.conf`, so the error line shows there only when that file is gone.
- **C7, second point, and row N-069 in Part 3.** "24.04 waits for the daily update" is right. New: "An `apt-get` that the tool started is cut off, over SSH and in a unit of its own. The server comes back without any visible sign, and dpkg must be repaired." The line that prevents it, look and restart in one call, is at the end of T37-7.
- **A new correction for step 6 (rows N-042 and N-056).** After `dpkg --configure -a` the tool must read `dpkg --audit`. When it still names packages, only `apt-get -y --reinstall install <these packages>` helps (T37-7).
- **Part 5, "Still not tested".** Take out: "A restart while an `apt-get` of the tool's own runs on 24.04."

## T37-1. C1: does the old step 7 lock a 24.04 server out?

**Takeaway.** Yes. On a server whose rules were emptied, the first line of the old block shuts SSH, and the rollback timer is armed about a minute later, or never.

State before: step 7 done as the report prints it (first run: 47 s, fresh login 0, check `OK`, timer cancelled). Then the state of test C1 in note 29: `iptables -P INPUT ACCEPT; iptables -F`, the same for `ip6tables`. A fresh login still works, `ufw status` says `active`. A watcher in the guest wrote the state of `INPUT` and of the timer about once a second. **lab-tested**, 11:20 to 11:34 UTC.

| What ran | SSH from outside | Rollback timer |
|---|---|---|
| Only the first line, `ufw default deny incoming; ufw default allow outgoing`, as a call of its own | silent 55 s after the start of the call. The call itself froze after two lines of output (exit 124, my limit). A fresh login 2 minutes later: no answer | **never armed.** On the serial console: `-P INPUT DROP`, no jump in `INPUT`, both families, `ufw status` `active`, name lookup dead. It stays like that |
| The whole old block as one script in one call | silent from second 50 on (the policy went to `DROP` in second 33), a short gap in second 75 to 90 (the second `ufw` line stops and starts the firewall again), then silent for 5 minutes and 37 s. The call froze, the script went on without it | armed in second 107, **74 s after the policy went to `DROP`**. It fired 300 s later in the planned second and opened SSH 10 s after that. Then there was no firewall (`ENABLED=no`) |

Time line of the second row (guest clock, watcher):

```
11:25:27 start of the call
11:26:00 v4 DROP jumps=0 | v6 ACCEPT          timer=inactive
11:26:12 v4 DROP jumps=0 | v6 DROP jumps=0    timer=inactive
11:27:18 v4 DROP jumps=0 | v6 DROP jumps=0    timer=active
11:32:15 the rollback fires
11:32:25 v4 ACCEPT                            port 22 answers again
```

## T37-2. C1: the new block of the draft in four states

**Takeaway.** It works on 24.04. In all four states: no lockout, a fresh login at once, the report's check script prints `OK`, and the rule text of both families is the same byte for byte, also the same as after the old block on a first run.

The block of the draft, word for word, as one call over SSH. Rule text = the first 16 digits of the SHA-256 of `iptables -S` (100 lines) and of `ip6tables -S` (139 lines). **lab-tested**, 11:33 to 11:57 UTC.

| State before | Time of the block (emulated) | Fresh login | Check script | Rule text IPv4, IPv6 | Timer called off |
|---|---|---|---|---|---|
| first run, ufw never on before | 89 s | 0 | `OK` | `004471b7d44a1b76`, `42e1d0e5a5aa7b2e` | yes |
| rules emptied (`-P INPUT ACCEPT`, `-F`, both families) | 105 s | 0 | `OK` | the same two | yes |
| ufw off after a rollback that had fired for real | 47 s | 0 | `OK` | the same two | yes |
| healthy | 138 s | 0 | `OK` | the same two | yes |
| for comparison: first run of the **old** block | 47 s | 0 | `OK` | the same two | yes |

- The timer was `active` 1 to 3 seconds after the start, before the first change, in every run.
- On emptied rules the watcher never saw `DROP` without the six jumps. That was the state that shut SSH with the old block.
- **How long is the server open while the block runs again?** Twice, for 17 to 26 s each, emulated: from `flush-all` to the start of the firewall in the first `ufw default` line, and once more in the second `ufw default` line, which stops and starts the firewall again. A real server needs a few seconds for the whole block (my estimate, not measured). On a first run nothing changes, because there was no firewall before.
- **The 300 seconds now also cover the five `ufw` lines.** In one more run on the healthy server another test of mine kept the same machine busy: the block took 268 s, the login and the check were good, and then the rollback fired before the timer was called off. A real server is far away from that, but the tool must be ready for it. The next point is about that run.
- **`systemctl stop <tool>-rollback.timer` ended with 0 in that run, although the rollback had fired 6 seconds before.** Its service was still working (`ufw disable` waited for its turn). Only the mark file `/run/<tool>-rollback.fired` told the truth. So the comment in step 5 of the report, "exit 0: cancelled in time. Exit 5 or a mark file: it has fired", is not safe: the mark file decides alone, the exit status does not. The second line of the report (`test ! -e … && echo cancelled`) was right.

## T37-3. C3: which quick check finds a cut-off boot image on 24.04?

**Takeaway.** The loop of the draft does what it says: a healthy image passes, a missing image, an empty file and an image of 500 kB are named. It is blind for every cut above its size limit. A loop that tests the last, compressed part of the image finds every cut, also one missing byte, in 3 to 13 seconds per image (emulated).

**The three forms against real damage in `/boot`** (image of 6.8.0-163, 31,095,444 bytes, healthy image of 6.8.0-155 beside it; the machine was not restarted in between). **lab-tested**, 11:36 to 11:39 UTC.

| State of the image | Report's old line, `find … -size -10M` | Loop of the draft, 10,485,760 bytes | Loop below, `zstd` on the last part |
|---|---|---|---|
| healthy | nothing | nothing | nothing |
| missing | **nothing** | `missing: …` | `missing: …` |
| 0 bytes | named | `damaged: …` | `damaged: …` |
| cut to 512,000 bytes | named | `damaged: …` | `damaged: …` |
| cut to 9,800,000 bytes | **nothing** (`find` rounds up to whole megabytes) | `damaged: …` | `damaged: …` |
| cut at 11 MB, in the unpacked part | **nothing** | **nothing** | `damaged: …` |
| cut at 15 MB, in the compressed part | **nothing** | **nothing** | `damaged: …` |
| the last byte missing | **nothing** | **nothing** | `damaged: …` |
| healthy, and a left-over `initrd.img-….new` of 1 byte beside it | names the `.new` file | nothing | nothing |

The 26.04 loop calls both healthy images damaged, as the report says.

**The loop that also finds a late cut on 24.04:**

```sh
# Ubuntu 24.04, as root. Good = no output
for k in /boot/vmlinuz-*; do i="/boot/initrd.img-${k#/boot/vmlinuz-}"
  [ -e "$i" ] || { echo "missing: $i"; continue; }
  o=$(LC_ALL=C grep -aobP 'TRAILER!!!\x00+\K\x28\xb5\x2f\xfd' "$i" | head -n 1 | cut -d: -f1)
  [ -n "$o" ] && tail -c +$((o + 1)) "$i" | timeout 300 zstd -tq 2>/dev/null || echo "damaged: $i"
done
```

- Why it works: 24.04 writes the image in two parts, first an uncompressed archive with the kernel modules (which are packed already), then one `zstd` stream with everything else (**verified** in `/usr/sbin/mkinitramfs`, lines 546 to 565). The first archive ends with the name `TRAILER!!!` and zero bytes. The next four bytes are the mark of a `zstd` stream. A file that was cut in the first part has no second part. A file that was cut in the second part fails the checksum test of `zstd`.
- Here the first part has 13,766,144 bytes (433 entries), the second 17,329,300 bytes.
- Tried on 15 damaged copies. Twelve cuts: 0 bytes, 500 kB, 9 MiB, 11 MiB, 20 MiB, exactly at the border, 4 bytes and 100 kB behind it, the middle of the second part, 1 MiB, 1,000 bytes and 1 byte before the end. Three with the right size: 80 kB of zeros at the end, a hole of 4 kB in the second part, a hole of 4 kB in the first part. It named all twelve cuts and the first two of the others. It missed only the hole in the first part, which is no cut. The healthy image passed. **lab-tested**
- Time on a quiet guest: 1.1 s for `grep`, 2.8 s for `zstd`. While another test ran: up to 13 s per image.
- An image with a third part in front, as a microcode package makes it (put together by hand here, the way `mkinitramfs` does it: `cat` of the early part, then the rest): the healthy one passes, a cut one is named. **lab-tested**
- **The minimal image needs one condition more.** Its first kernel has no boot image, so this loop and the loop of the draft both print `missing: …` on a healthy minimal server (note 39, T39-3, tested there). Note 39 prints a form that skips "missing" where `/etc/default/grub.d/` holds `GRUB_FORCE_PARTUUID`. The standard image has no such line. That form ran here on the standard image: healthy: nothing. Newest image gone: `missing: …`. Last byte missing: `damaged: …`. Healthy again: nothing. All four looks in 26 s. **lab-tested**, 13:04 UTC. So take the form of note 39 for every 24.04.
- Limits: it needs `grep` 3.11 and `zstd` 1.5.5, both in the standard image. The minimal image gets `zstd` together with its first boot image (note 30). An image that was built with another compressor (`COMPRESS=` in `/etc/initramfs-tools/`) would be called damaged. 24.04 ships `zstd`.

## T37-4. C5: does the repair block of the report lose the rule against port 25?

**Takeaway.** Yes, on 24.04 too, and the check script does not see it. The block of the draft keeps the rule and brings back the whole rule text of the first run.

Both blocks ran word for word, each as one call over SSH, on the server of T37-2. The rule text is compared as in T37-2. **lab-tested**, 11:46 to 11:53 UTC.

| What ran | Time | Fresh login | Check script | Report's own check for port 25 (two `grep` lines) | Rule text |
|---|---|---|---|---|---|
| Block as printed in the report, on the healthy server | 51 s | 0 | **`OK`** | **prints nothing, exit 1, both families** | one line less in each family (99 and 138 instead of 100 and 139) |
| Block of the draft, right after it | 83 s | 0 | `OK` | prints the rule in both families: `-A ufw-user-output -p tcp -m tcp --dport 25 -j REJECT --reject-with tcp-reset` (IPv6: `ufw6-user-output`) | the same as after the first run |
| Block of the draft, after three kinds of damage at once: rules emptied in both families, one port too many (`ufw allow 8080/tcp`), a line in `before.rules` that cannot be loaded (the check printed 13 lines `DIFFERENT`) | 96 s | 0 | `OK` | prints the rule in both families | the same as after the first run |

- `LOGLEVEL=off` stayed in every run, and no `LOG` rule came back. `/etc/ufw` holds no left-over copies.

## T37-5. C2: does needrestart restart the tool's own unit on 24.04?

**Takeaway.** Not the unit that runs `apt-get` itself: Ubuntu's needrestart puts that one off by its own rule, so the job runs once with the report's old text. Every other unit of the tool that runs at that moment is restarted. The line of the draft protects those too.

Why 24.04 differs from Debian 13: Ubuntu's package has a patch, "Prevent needrestart restarting itself" (Launchpad bug 2067482), since 3.6-7ubuntu4.1 of June 2024 (**verified** in the [changelog of the package](https://changelogs.ubuntu.com/changelogs/pool/main/n/needrestart/needrestart_3.6-7ubuntu4.6/changelog) and in the program `/usr/sbin/needrestart`: `$restart = 0 if ($self_unit =~ /${rc}$/);`, with the comment that a restart of the calling service "could result in needrestart committing suicide"). The upstream program has no such line, neither [3.6](https://raw.githubusercontent.com/liske/needrestart/v3.6/needrestart) nor [3.11](https://raw.githubusercontent.com/liske/needrestart/v3.11/needrestart) (**verified**), and 3.11 is Debian 13's version (note 34, T6.4). A 24.04 image from before June 2024 gets the patch with its first full upgrade (inference).

The job: a script with a start line, `apt-get -y --reinstall install libc6` and an end line, started as in row N-067 with `systemd-run --unit=vps-up -p RemainAfterExit=yes -p RuntimeMaxSec=1800`. A second unit of the tool, `vps-other`, only waits. needrestart 3.6-7ubuntu4.6. **lab-tested**, from 11:57 UTC.

| Run | The job in `vps-up` (it calls `apt-get`) | The second unit `vps-other` | needrestart about the two |
|---|---|---|---|
| `NEEDRESTART_MODE=a`, no file (the report's old text) | **once**, one start line, one end line, same invocation ID | **restarted**: two start lines, another invocation ID | `vps-up.service` under `Service restarts being deferred`, `vps-other.service` in the list of `systemctl restart …` |
| `a`, with the file of the draft | once, same ID | **left alone**, same ID | both under `Service restarts being deferred` |
| `NEEDRESTART_MODE=l`, no file | once, same ID | left alone, same ID | only listed. Nothing at all was restarted, all services keep the old library |
| `a`, `apt-get` over a **plain SSH session**, no file | (no unit) once, exit 0 | **restarted** | `vps-other.service` in the list of restarts |
| `apt-get` in a **foreign unit** and without the variable, as a stand-in for the daily update, no file | (`lab-daily`) once, same ID | **restarted** | Ubuntu's apt hook restarts services by default. `lab-daily.service` put off, `vps-other.service` restarted |

What was restarted in mode `a`: `cron multipathd polkit rsyslog ssh systemd-journald systemd-networkd systemd-resolved systemd-timesyncd systemd-udevd udisks2`, and `packagekit` when it ran. Put off: `dbus`, `getty@tty1`, `serial-getty@ttyS0`, `systemd-logind`, `unattended-upgrades`, `ModemManager`. No unit failed. `Result=success`, `ExecMainStatus=0` in every run.

- `perl -c` on the file of the draft: `syntax OK`. Owner and mode `root:root 644`.
- **systemd starts itself again while `libc6` is replaced**, also on 24.04. A loop that asked for the state of the unit three times a second failed twice in each run, with other words than in the draft: `Failed to get properties: Transport endpoint is not connected`, and a few seconds later `Failed to get properties: Message recipient disconnected from message bus without replying`. So the rule "ask again" is right, and the code must look at the exit status, not at the text.
- **Ubuntu's needrestart reads the file at the path of the draft.** `needrestart -v` prints `[main] eval /etc/needrestart/conf.d/50-vps.conf` right after its main file. The file does not switch off Ubuntu's own mode: the apt hook calls `needrestart -m u`, and the message `Disabling Ubuntu mode …` did not come. The second line that Debian needs, `$nrconf{restart} = 'a';`, would switch that mode off on Ubuntu (**verified** in the program, not run). So it belongs in Debian's file only, as the draft says.
- **A typing mistake in that file switches needrestart off, and apt still ends with 0.** With a broken file at that path, `apt-get --reinstall install libssl3t64` printed `Error parsing /etc/needrestart/needrestart.conf: …` as its last lines, ended with 0 and restarted nothing (the apt hook ends in `|| true`). `perl -c <file>` finds the mistake with exit 255. So the tool runs `perl -c` right after writing the file.
- **Over a plain SSH session nothing was restarted that should not be, apart from the tool's second unit.** The session that ran `apt-get` and a second idle session both stayed open, a fresh login worked at once, no unit was missing or failed afterwards. `ssh.service` and `systemd-networkd` were restarted without a cut. Sessions are only listed (`User sessions running outdated binaries`). `ModemManager` was put off by needrestart and got a new invocation ID all the same, in every run in which `polkit` was restarted. `libc6` also writes `/run/reboot-required`.
- So on 24.04 the file line has one real use: a long job of the tool that is running while the daily update, or another call of the tool, replaces a library. The last run of the table shows the harm, the second run shows that the line prevents it. The run "daily update with the file" itself was left out for lack of time.

## T37-6. C6: the scan and the clean-up lines of step 5

**Takeaway.** `grep -s` cures the error line, but on 24.04 as shipped the line does not appear, because the folder holds one file. The exit codes of the draft are right on 24.04 too.

**The scan** (five lines of the report, standard error shown). **lab-tested**, 11:56 UTC.

| State of `/etc/ssh/sshd_config.d/` | Report, `grep -HniE` | Draft, `grep -sHniE` |
|---|---|---|
| as shipped, one file `60-cloudimg-settings.conf` | prints nothing | prints nothing |
| empty | **`grep: sshd_config.d/*.conf: No such file or directory`** | prints nothing |
| a foreign file with `AllowUsers somebody` beside the tool's own file | `sshd_config.d/50-x.conf:1:AllowUsers somebody` | the same line |

The last line of the block ends with exit 1 when nothing was found. That is the good case, so the output counts and not the exit status.

**The clean-up lines** (report lines 327 to 331, word for word, `DEFUSER=ubuntu`, uid 1000). **lab-tested**, 12:15 to 12:18 UTC.

| State of the default user | `pkill -KILL -u` | `userdel -r` | failed unit before the last line | `systemctl reset-failed` |
|---|---|---|---|---|
| exists, no process | **1** | 0 | none | **1**, `Unit user@1000.service not loaded` |
| exists, with an open SSH session | 0 | 0 | `user@1000.service` | 0, afterwards no failed unit |
| gone (second run) | 2, `invalid user name` | 6 | none | **1**, the same text |

`userdel -r` also prints `ubuntu mail spool (/var/mail/ubuntu) not found` on standard error and still ends with 0. `rm -f … && visudo -c` ended with 0 each time.

## T37-7. C7: a restart while an `apt-get` of the tool's own runs

**Takeaway.** 24.04 neither waits nor refuses. `systemctl reboot` returns 0 and dpkg is cut off within 11 seconds. So the report was right for this case: "24.04 would cut dpkg off". The wait of six minutes in note 35 (test A7) belongs to the daily update alone.

**Run 1, `apt-get` over a plain SSH session.** `apt-get -y --reinstall install linux-image-6.8.0-163-generic`, asked for the restart while `mkinitramfs` was writing `/boot/initrd.img-6.8.0-163-generic.new`. **lab-tested**, 12:19 to 12:26 UTC.

What `systemd-inhibit --list` shows at that moment (as root, `--no-legend`):

```
APT                          0 root 1885 apt-get         shutdown APT is installing or removing packages                    block
ModemManager                 0 root 805  ModemManager    sleep    ModemManager needs to reset devices                       delay
Unattended Upgrades Shutdown 0 root 748  unattended-upgr shutdown Stop ongoing upgrades or perform upgrades before shutdown delay
```

So the report's look, `systemd-inhibit --list --no-legend | grep ' block'`, prints the line of apt. It is the only thing that protects dpkg on 24.04.

```
12:21:28  systemctl reboot            exit 0, "The system will reboot now!"
12:21:32  Stopping session-12.scope   (the SSH session with apt-get and dpkg in it)
12:21:40  session-12.scope: Deactivated
12:22:10  Reached target reboot.target
```

On the laptop the call that ran apt ended with `Connection to 127.0.0.1 closed by remote host.` After the restart (login back after 246 s, emulated):

- State `running`, no failed unit, old boot image in place. Nothing in the usual signs shows the damage.
- `dpkg --audit`: `linux-image-6.8.0-163-generic` is half configured (`iF`). Six files in `/var/lib/dpkg/updates`. `apt-get check`: `E: dpkg was interrupted, you must manually run 'sudo dpkg --configure -a' to correct the problem.`
- An empty `/boot/initrd.img-6.8.0-163-generic.new` is left behind. The real image is the old whole one, because 24.04 writes to `.new` first and renames after success. This part of C3 is now seen on 24.04, not only read.
- **The repair line of step 6 heals it**: `DPKG_FORCE=confdef,confold DEBIAN_FRONTEND=noninteractive dpkg --configure -a` ended with 0 after 292 s (it built the image again), `dpkg --audit` empty, the `.new` file gone, a new image of 31,095,329 bytes. Both loops of T37-3 were quiet on it.

**Run 2, `apt-get` in a unit of the tool's own** (`systemd-run --unit=vps-up -p RemainAfterExit=yes -p RuntimeMaxSec=3600 env … apt-get … --reinstall install linux-headers-6.8.0-163 linux-modules-6.8.0-163-generic linux-image-6.8.0-163-generic`), asked for the restart while dpkg was unpacking the first package. **lab-tested**, 12:32 to 12:38 UTC.

- `systemctl reboot` returned 0 after a look that showed the line of apt with `block`. The unit was stopped with the rest, nothing waited. Login back after 263 s (emulated), state `running`, no failed unit.
- `dpkg --audit`: `The following packages are in a mess due to serious problems during installation. They must be reinstalled …: linux-headers-6.8.0-163`. Status `iHR`, "reinst-required".
- **The repair line of step 6 does not heal this one, and says 0.** What was tried on the same damaged state, in this order:

| Command | Exit | `dpkg --audit` afterwards |
|---|---|---|
| `dpkg --configure -a` (step 6, and the file `10-repair.conf` of row N-056). Before it `apt-get check` said `E: dpkg was interrupted …` | **0**, no message | still names the package |
| `apt-get check` | **0**, no message | still names it |
| the full upgrade of step 9, word for word | **0**, `0 upgraded …`, `1 not fully installed or removed` | still names it. `apt-get -s full-upgrade \| grep -c '^Inst'` prints 0 |
| `apt-get -y -f install` | **0** | still names it |
| `apt-get -y --reinstall install <the package>` | 0 after 287 s | **empty**, package `ii` |

- So `dpkg --audit` is the only check that sees the damage. The report asks for it in step 9. It must also stand behind the repair line of step 6. The names for the cure come from `dpkg-query -W -f '${db:Status-Eflag} ${Package}\n' | awk '$1=="reinstreq"{print $2}'`.
- **The daily update goes on all the same.** With the real `apt-daily-upgrade.service`, the file `10-repair.conf` and an old version of `jq` as waiting work, the unit upgraded `jq` and `libjq1` (`All upgrades installed`, `Result=success`, 124 s). The cut-off package itself stayed as it was. Inference: it is healed by its own next update, not before.

**Can 24.04 be told to refuse, like 26.04?** There is an option, `systemctl reboot --check-inhibitors=yes`. The [man page of 24.04](https://manpages.ubuntu.com/manpages/noble/man1/systemctl.1.html) says that "yes" "lets the request respect inhibitor locks", and that the default `auto` behaves like "no" when there is no terminal. **lab-tested**, as root through `sudo` over SSH:

| Moment | Answer | Exit |
|---|---|---|
| while apt worked (run 1) | `Operation inhibited by "APT" (PID 1885 "apt-get", user root), reason is "APT is installing or removing packages".` and three lines `User keeper is logged in on sshd.` The server stayed up | 1 |
| no apt running, no line with `block` | **also refused**: `User keeper is logged in on sshd.`, `Please retry operation after closing inhibitors and logging out other users.` | 1 |

So the option is of no use for the tool: the admin's own SSH session counts as "another user", and the restart is refused every time. The [source of systemd 255](https://raw.githubusercontent.com/systemd/systemd/v255/src/systemctl/systemctl-logind.c) shows both (`logind_check_inhibitors`): sessions of any other user ID are counted, and root is never asked in the default mode, with a terminal or without one (**verified**). So the look at the list stays the way to do it on 24.04. I found no other protection, and tested no other.

**The look and the restart in one call.** This line ran as root through `sudo -n sh -c '…'` over SSH, 12:55 to 13:03 UTC. **lab-tested**

```sh
# Ubuntu 24.04, as root. Exit 75 = apt is at work, ask again later
if systemd-inhibit --list --no-legend | grep " block"; then echo "busy: no restart"; exit 75; fi; systemctl reboot
```

| Moment | Answer | What happened |
|---|---|---|
| while `apt-get --reinstall install linux-headers-6.8.0-163` worked | the line of apt, `busy: no restart`, exit 75 | no restart, apt went on and ended with 0 |
| after apt had ended | exit 0 | the server restarted, login back after 248 s (emulated), `dpkg --audit` empty, state `running` |

A short gap stays between the look and the restart: an apt that starts in just that moment is not seen. I did not try to hit it.

## Not reached, and limits

- needrestart with the file of the draft while a **foreign** unit runs apt (the daily update). Both halves were run apart (T37-5).
- What happens when the rollback fires while the new block of step 7 is still running its `ufw` lines.
- An apt that starts between the look and the restart (T37-7).
- Which services listen while a second run of step 7 has the firewall open for some seconds. I looked at the rules, not at the listening ports.
- The effect of a cut-off `libc6`, `systemd` or `openssh-server`. Only the kernel image and the kernel headers were cut off.
- The minimal image (topic 39 has it), a real provider, a login over IPv6 from outside, arm64. Every test ran once, except the failed login after the first line of the old block (twice).

## Where the evidence is

Lab scripts and raw output: `/home/user/lab/37/s/` (the blocks under test, cut out by machine) and `/home/user/lab/37/out/`. Upstream source files that were read: `/home/user/lab/37/dl/`. The snapshots of the machine were removed after the write-up. Lab-only changes, never steps for a real server: the proxy line for apt, `https://` in the apt sources, the lab certificate, a console password for the admin.
