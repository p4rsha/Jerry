# Addendum 1: Debian 13 passes, and twelve corrections to the steps

Date: 2026-12-23. This file belongs to the report `Fresh server setup verified deep dive.md` in the same folder.

> **Folded into the report on 2026-12-23.** Everything below is now part of [the report](Fresh%20server%20setup%20verified%20deep%20dive.md) itself, so the report is the one file to work from. This file stays as the record of what changed and why. Where the two files differ today, the report wins.

The report was written before Debian could be booted in the test lab, and before a part of the planned tests had run. Both happened on 2026-12-23, in two more rounds of live tests. This file says what those tests changed.

**How to read it.** This file was written against the first version of the report (commit `753b1dc`). Where it says "the report", "the report's block" or "report line 278", it means that first version, and the line numbers no longer fit the report of today. Every correction below names the step and the row that it replaced. The report was not edited while this file was written. The corrections were folded in afterwards, once it was clear that the tables of the report held no marks yet. The evidence is in the research notes 33 to 40, next to the other notes. Notes 37 to 40 tested a draft of this file. Where they say "the draft", they mean an earlier version of Part 1, and everything that they found wrong in it is corrected here.

Three things read differently in the report of today. It calls the corrections 1 to 12 and not C1 to C12, because C1 to C7 are also the names of tests of the second lab round. Row N-053 stays in its checklist as an option that is off, with the words "not needed on 13", where Part 3 below says "leave out". And the tables of Part 5 stand in its section "What was tested live, and what was not", together with the tests of the earlier rounds.

Proof labels as in the report: **lab 24**, **lab 26**, **lab 13** mean tested in a virtual machine with Ubuntu 24.04, Ubuntu 26.04 or Debian 13. Debian 13 always means the official cloud image `debian-13-genericcloud-amd64`. On Ubuntu, "standard image" and "minimal image" are Canonical's two cloud images. All machines were emulated and slow, so no time in this file is the time of a real server. Test names like T37-2 point into the notes: T37-2 is in note 37.

## The short version

- **Debian 13 works.** On the official image with 1 GB of memory the fourteen steps ran from start to end three times, with no failure and no lockout. In a simulated night (the clock was moved forward) a server with the report's files installed 40 waiting updates with a new kernel, restarted itself, and came back with SSH, the firewall and Xray. Both rollbacks fired for real and gave the login back.
- **The corrected steps then ran end to end on both Ubuntu releases too.** A fresh server made from the minimal image went from the first login to the last check in one go: no stop, no repair by hand, no lockout (34 emulated minutes on 24.04, 33 on 26.04). A second run of all steps changed one backup file. In a test night (nobody logged in, the two update services were started by hand) each server installed its waiting updates, restarted itself and came back clean.
- **The Ubuntu tests that were missing have run.** The kernel update with 512 MB of memory on 26.04 and 24.04, and all Xray service tests on both releases.
- **Twelve corrections to the steps (Part 1).** The ones that matter most:
  - **C1.** On a later run the firewall step can shut SSH before its rollback is armed. Seen on all three releases, and cured by a new order of the same lines.
  - **C3.** On 26.04 the boot image check gives a false alarm on every server that is made from a minimal image, so the setup stops there. On 24.04 the check is blind: it does not see a missing image, and none that was cut off late. Each release now has its own loop.
  - **C5.** The firewall repair forgets the rule against outgoing mail, and the check still prints `OK`.
  - **C4.** A second run leaves the old Xray process running, and every status command says that all is well.
  - **C7 and C10.** On 24.04 a restart cuts off an `apt-get` that the tool itself started. Afterwards the repair line for dpkg can end with 0 and heal nothing.
- **Swap is the cure for small servers.** With the report's swap file, a kernel update passed with 512 MB on all three releases. Without it, short memory froze the server on both Ubuntu releases.
- **Still not tested:** a real provider and a provider's own image, IPv6 from outside, arm64, Debian 12. Most tests ran once. Part 5 has a table that says which corrected text ran on which release.

### What this means for the two aims of the tool

- **The setup must not become a liability.** C1 and C5 count most here: one can lock the admin out, the other quietly drops a rule while the check says `OK`. None of the new lines holds a secret, and none marks the server from outside. A reader of the code can predict one weak moment: while step 7 runs again on a finished server, the firewall is open for some seconds. Only SSH with keys and port 443 listen then. Two servers that were made from the same text with the same admin keys differed only in the machine ID, the SSH host keys and Xray's keys, and all of these are made on the server (lab 24, T39-8).
- **Set up once, then forgotten.** For such a server a false alarm does the same harm as a fault: the tool stops, and nobody is there to judge it. The false alarm of C3 stops the tool at step 10 on every 26.04 minimal image, with a healthy server in front of it. All cures are one-time lines in the tool. None needs upkeep later.

## Part 1. Corrections to the steps

### C1. Step 7: arm the rollback first, then flush, then the rules

**The fault.** The report's block writes the `ufw` rules first and arms the rollback timer after them. On a first run that is harmless, because ufw is still off. On a later run it is not: `ufw default deny incoming` on a firewall that is switched on stops and starts the whole firewall, which is the same as the `ufw reload` that the report forbids. If the rules in the kernel were emptied before (the damaged state that a second run is meant to repair), that first line shuts SSH, and no rollback is armed yet.

What the report's block did on a server with emptied rules:

| Release | The block sent as one script | Only its first line, as an SSH call of its own |
|---|---|---|
| Debian 13 | SSH shut for six minutes. The timer was armed 70 s after the start, when the server was shut already | SSH shut, no timer at all |
| Ubuntu 24.04 | SSH shut. The timer was armed 74 s after that | SSH shut, no timer at all |
| Ubuntu 26.04 | SSH shut. The timer was armed 85 s after that | SSH shut, no timer at all |

In the left column the late timer opened the server again after its five minutes, and then the server had no firewall. In the right column nothing opens it. Only the provider's panel is left: its console, or a restart, which should load the good rule files again (an inference, not tested). A tool that sends one command per SSH call gets the right column. The block also ends with exit status 0 while SSH is shut (lab 26). On a healthy server the old block passes (lab 26), so the fault shows only when the kernel's rules were emptied or damaged before.

**The new block for step 7.** Nothing is new but the place of the timer, the `|| exit 1` and the line with `flush-all`.

```sh
N=<tool>-rollback
( umask 077; cat > /root/$N.sh ) <<'END'
#!/bin/sh
touch /run/<tool>-rollback.fired
/usr/lib/ufw/ufw-init flush-all
ufw disable
/usr/lib/ufw/ufw-init flush-all
END
systemctl stop $N.timer 2>/dev/null; systemctl reset-failed $N.service 2>/dev/null; rm -f /run/$N.fired
systemd-run --unit=$N --timer-property=AccuracySec=1s --on-boot=$(( $(cut -d. -f1 /proc/uptime) + 300 ))s /bin/sh /root/$N.sh
systemctl is-active $N.timer || exit 1                    # prints: active. Not armed: the block ends here and no rule is touched
/usr/lib/ufw/ufw-init flush-all                           # opens everything for some seconds, open sessions go on
ufw default deny incoming; ufw default allow outgoing
ufw allow <ssh-port>/tcp comment 'ssh'; ufw allow 443/tcp comment 'https'
ufw reject out 25/tcp
ufw logging off
ufw --force enable                                        # its exit status proves nothing: run the check
```

Then, as in the report: a fresh login from the admin's machine, the firewall check script, and only then the timer is called off.

- **Send the block as one script on stdin**, the way the report's section "How one remote command runs" shows it. That is how it was tested, also with plain `sh` (lab 26, T38-16). It was not tested with one SSH call per line.
- **The line with `|| exit 1`.** In the report this line only prints `active`, and nothing stops the block when the timer is not armed. In one test an old rollback unit of the same name was still at work, `systemd-run` failed, and the next line would have opened the firewall with no timer. With `|| exit 1` the block ended with 1 after 14 s and touched no rule (lab 26, T38-12 and T38-19). The same change belongs in step 5 (report line 278). It ran in steps 5 and 7 of the full run on 26.04. On 24.04 and Debian 13 the block ran with the report's plain line.
- **The price.** While the block runs again on a finished server, the server has no firewall twice, for some seconds each time: 12 to 45 emulated seconds, and far less on a real server (an estimate, not measured). It listens on 22 and 443 only, so this costs little. In the middle of the block a new login can also time out once. The tool makes its fresh login after the block has ended, so nothing changes.
- **Time.** On a running firewall the block is slower than on a first run, because each `ufw default` line stops and starts the firewall: 83 to 172 emulated seconds against 25 to 89. The 300 seconds of the rollback now also cover the `ufw` lines. Twice, on an overloaded lab machine, the block needed more than 260 seconds. In one of these runs the rollback fired before it was called off (lab 24, T37-2).
- **Only the mark file decides.** In that run `systemctl stop <tool>-rollback.timer` ended with 0, six seconds after the rollback had fired. So the comment in step 5 of the report, "exit 0: cancelled in time", is not safe. The line after it is right: `test ! -e /run/<tool>-rollback.fired`. If the mark file is there, the firewall is off. The tool stops, says so (row L2-1), and step 7 runs again. The new block passed in exactly that state on all three releases.
- `flush-all` removes every iptables rule. Row 4.1 has already stopped the tool if the image had rules of its own (C12 has the form for a second run).
- With this order step 7 is also the repair for emptied rules. Only damage in ufw's own files still needs the longer repair block (C5).
- Row N-048 gets one more entry: `ufw default …` on a running firewall is a hidden `ufw reload`. It is safe only when `flush-all` came first.
- **Proof.** The new block ran in four states on each release: first run, rules emptied, ufw off after a rollback that had fired for real, healthy. Each time: a fresh login at once, check `OK`, timer called off. The rule text was compared too, and it was the same in both address families (on Debian 13 this was done in two of the four states). Lab 13: note 33, T33-10 and T33-14. Lab 24: T37-1, T37-2, T39-1, T39-4, T39-5, T39-8. Lab 26: T38-1 to T38-3, T38-12, T38-16, T38-18, T38-19, T38-21, T38-22, T40-1, T40-4, T40-5, T40-8.

### C2. Steps 6 and 9, row N-067: needrestart and the tool's own units

**The fault, on Debian 13 only.** Row N-067 runs long steps as a unit of their own (`systemd-run --unit=<tool>-…`), so that a dropped SSH connection cannot cut them off. Steps 6 and 9 set `NEEDRESTART_MODE=a`. On Debian 13 the two do not fit together. When an upgrade replaces `libc6`, needrestart restarts every service that uses the old library, and the tool's own unit is one of them. The job is stopped and started again and runs twice. Afterwards the unit shows `Result=success`, exit status 0 and `NRestarts=0`, all from the second run. dpkg had finished each time, so no package was harmed.

**Ubuntu is safer, but not fully.** Ubuntu's needrestart package carries a patch of its own that never restarts the unit that called it. So on 24.04 and 26.04 the job ran once, with mode `a` and without any file. Every **other** unit of the tool that was running at that moment was restarted there, whoever had started apt: another unit of the tool, a plain SSH session, or a stand-in for the daily update.

**The cure, on every release.** One line in a needrestart file. It tells needrestart never to restart a unit whose name begins with the tool's prefix. On Debian 13 it is needed. On Ubuntu it is a cheap reserve that closes the smaller hole.

```sh
# at the start of step 6, before anything is installed
mkdir -p /etc/needrestart/conf.d
echo '$nrconf{override_rc}{qr(^<tool>-)} = 0;' > /etc/needrestart/conf.d/50-<tool>.conf      # root:root 0644
perl -c /etc/needrestart/conf.d/50-<tool>.conf                                               # must say: syntax OK
```

On Debian 13 the same file also holds the line that row 2.9 already asks for there:

```perl
$nrconf{restart} = 'a';
```

- **`mkdir -p` first.** On a minimal Ubuntu image the folder does not exist before the package is installed. The package that comes later asks nothing and keeps the file (lab 24, lab 26). The file can also go in by the method of row N-120.
- **`perl -c` after writing.** A typing mistake in this file switches needrestart off, and apt still ends with 0: it printed `Error parsing /etc/needrestart/needrestart.conf` as its last lines and restarted nothing. `perl -c` finds the mistake with exit 255 (lab 24, T37-5).
- **The second line is for Debian only.** On Ubuntu it brings nothing, because `a` is the default there, and it switches off what Ubuntu calls its "Ubuntu mode". One look on 26.04 showed no harm from it, but nothing more was tested.
- A second cure also worked on all three releases: `NEEDRESTART_MODE=l` instead of `a` for a command that runs inside such a unit. Then nothing is restarted, and the restart of step 11 picks everything up. The file line is the better default, because it also covers a daily update that happens to run while the tool works.
- A command over a plain SSH session is not harmed by `NEEDRESTART_MODE=a`: a login session is never restarted, and Xray and the firewall were left alone (lab 26, T38-13). The daily update is not harmed either: it did not restart itself in any test night.
- **How to notice a restarted job:** compare the invocation ID of the unit at the end with the one at the start. Do not search the journal for it. In one run the journal no longer showed the stop and the second start, probably because `systemd-journald` was restarted by the same run (lab 26, T38-13).
- **One more rule for the code.** While `libc6` is replaced, systemd starts itself again, and for some seconds `systemctl` fails. Three different error texts were seen, up to eight times in a row. So the code tests for the good answers and asks again on everything else. It never looks for one error text.

The complete commands for one long step, as they ran in the full run on 26.04 (T40-3). On 24.04 and Debian 13 the same pattern ran with other time limits.

```sh
# the first line frees the name: a finished unit of an earlier run blocks it
systemctl stop <tool>-upgrade.service 2>/dev/null; systemctl reset-failed <tool>-upgrade.service 2>/dev/null
systemd-run --unit=<tool>-upgrade -p RemainAfterExit=yes -p RuntimeMaxSec=2h env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o DPkg::Lock::Timeout=600 -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade
systemctl show <tool>-upgrade -p InvocationID --value        # remember it

# from the admin's machine, every 15 s. "exited" or "failed" is the end. Any other answer, also an error: ask again
systemctl show <tool>-upgrade -p SubState --value

# after the end
systemctl show <tool>-upgrade -p Result -p ExecMainStatus -p InvocationID      # success, 0, the remembered ID
journalctl -b -u <tool>-upgrade -o cat --no-pager                              # what apt printed
systemctl stop <tool>-upgrade.service
```

- **Proof.** Lab 13, with a control: `a` with the old file ran the job twice, `a` with the new line once, `l` once (note 33, T33-9; note 34, T6.1, found independently). Lab 24: T37-5, T39-2, T39-7. Lab 26: T38-4 to T38-6, T40-3. In notes 39 and 40 seven jobs on each Ubuntu release ran exactly once, one of them with a new `libc6`.

### C3. Step 10: a new loop for each release

Both forms of the report go. Each release gets a loop of its own.

```sh
# Ubuntu 26.04, as root. Good = no output
bare=$(grep -hsE '^GRUB_FORCE_PARTUUID=.+' /etc/default/grub.d/*.cfg)      # a minimal image starts its kernel without a boot image
for k in /boot/vmlinuz-*; do i="/boot/initrd.img-${k#/boot/vmlinuz-}"
  [ -e "$i" ] || { [ -n "$bare" ] || echo "missing: $i"; continue; }
  timeout 300 /usr/lib/dracut/skipcpio "$i" 2>/dev/null | timeout 300 zstd -tq 2>/dev/null || echo "damaged: $i"
done

# Ubuntu 24.04, as root. Good = no output
bare=$(grep -hsE '^GRUB_FORCE_PARTUUID=.+' /etc/default/grub.d/*.cfg)
for k in /boot/vmlinuz-*; do i="/boot/initrd.img-${k#/boot/vmlinuz-}"
  [ -e "$i" ] || { [ -n "$bare" ] || echo "missing: $i"; continue; }
  o=$(LC_ALL=C grep -aobP 'TRAILER!!!\x00+\K\x28\xb5\x2f\xfd' "$i" | head -n 1 | cut -d: -f1)
  [ -n "$o" ] && tail -c +$((o + 1)) "$i" | timeout 300 zstd -tq 2>/dev/null || echo "damaged: $i"
done

# Debian 13, as root. Good = no output
for k in /boot/vmlinuz-*; do i="/boot/initrd.img-${k#/boot/vmlinuz-}"
  [ -e "$i" ] || { echo "missing: $i"; continue; }
  l=$(timeout 300 lsinitramfs "$i" 2>/dev/null) && printf '%s\n' "$l" | grep -qx init || echo "damaged: $i"
done
```

- **Why the report's forms had to go.** A minimal Ubuntu image ships its kernel without a boot image and starts it directly. Only the first kernel update brings one, for the new kernel. So the report's 26.04 loop prints `missing:` for the old kernel on every healthy minimal server. On 26.04 the minimal image also has the microcode packages. They put a small uncompressed part in front of the boot image, and `zstd -tq` on the whole file then says `damaged`. Both false alarms stopped the first full run on 26.04 at step 10. On 24.04 the report's `find` line is silent when an image is missing, and silent for every cut above 10 MB.
- **26.04.** `skipcpio` belongs to `dracut-core`, which is there whenever a boot image is there. It skips the uncompressed part, or nothing when there is none. The loop named 12 of 12 damaged copies and stayed quiet on two healthy servers, in the full run and after the test night (lab 26, T40-2, T40-7, T40-8).
- **24.04.** The image has two parts: an uncompressed archive, then one `zstd` stream. The loop finds the start of the stream and tests it. It named 12 of 12 cut-off copies, also one with only its last byte missing, in 3 to 13 seconds per image, and stayed quiet on healthy standard and minimal servers (lab 24, T37-3, T39-3). One limit of this proof: in the two full runs on 24.04 a simpler form stood at step 10. This loop ran on those servers before the upgrade, after the last restart and after the test night.
- **Minimal images.** There the kernel starts without its boot image, the new kernel too. GRUB takes the image only for a second try after a start has failed (read in `grub.cfg`, not tested). So on a minimal image a missing image is no fault, and the check guards the second try only. On a standard image it guards every start.
- **Debian 13.** The form needs both conditions, exit status 0 and the name `init` in the list. The exit status alone passes an empty file. It found nine of nine damaged files and passed the whole one, each in about 2 seconds (lab 13: note 33, T33-2; note 34, T2.2). The two Ubuntu forms of the report are both wrong there: `zstd -tq` calls every healthy Debian image damaged, and the size check misses an image that was cut off late.
- The repair `update-initramfs -u -k <version>` was tested on Debian 13: it rebuilds a cut-off image, and the check is quiet afterwards (note 34, T2.3).
- Debian 13 and 24.04 write a new image as `initrd.img-<version>.new` and rename it only after success. So a build that is killed leaves the old image or no image there, not a cut-off one (seen on both). The cut-off image with a "success" message is the 26.04 fault. It was now seen on a booted 26.04 server: the image had 0 bytes (note 35).
- **Limits.** The 24.04 loop needs `grep -P` and `zstd`, which the image has as soon as it has a boot image. An image that was built with another compressor would be called damaged by both Ubuntu loops. A provider's own image was not tested.

### C4. Step 12: three lines of the Xray install

```sh
# was: install -m 755 -o root -g root "$T/xray" /usr/local/bin/xray
install -m 755 -o root -g root "$T/xray" /usr/local/bin/xray.new && mv -f /usr/local/bin/xray.new /usr/local/bin/xray || { rm -f /usr/local/bin/xray.new; exit 1; }

# was: systemctl daemon-reload && systemctl enable --now xray
systemctl daemon-reload && systemctl enable xray && systemctl restart xray

# was: sleep 3, in front of the look at state and port
for i in $(seq 1 30); do ss -Hltn 'sport = :443' | grep -q . && break; sleep 1; done
```

- **The first line.** `install` straight onto the program file leaves a file of 0 bytes when the disk is full, and the next restart of Xray fails with `203/EXEC`. With a new name first and `mv` after it, the old program stays until the new one is complete. The piece at the end removes `xray.new` when there was too little room. Without it the half file stays and holds the last free room (lab 26, T38-15 and T38-20).
- **The second line.** `systemctl enable --now` does not touch an Xray that already runs. On a second run of the tool the old process stays, with the old program and the old sandbox, and every status command says that all is well. `restart` always starts the new one.
- **The third line.** On a slow machine port 443 opened 8.6 s after the restart, and the look after 3 s showed nothing on a healthy server (lab 26, T40-6).
- **Two effects of `restart`.** Every run of the tool now starts a new Xray process, so open VPN connections are cut once. And the first request of a client that used the server in the minutes before fails once, the next one works (lab 24, T39-4). So a test through the tunnel after a restart asks twice.
- **Proof.** The two faults: lab 24 and lab 26 (note 36, sections 7, 10 and 13). The first two lines without the piece at the end: lab 24 (note 36, T39-1, T39-4, T39-8) and lab 26 (T38-7, T40-1, T40-4, T40-8), on a new server and over a running Xray. The piece at the end and the third line: lab 26 only. None of the three was run on Debian 13.

### C5. The firewall repair block forgets one rule

The repair block of the report (in step S, row N-096) runs `ufw --force reset`, which empties ufw's rule files, and then writes the rules again. It does not write `ufw reject out 25/tcp` again. After a repair the rule against outgoing mail is gone, and the check script still prints `OK`, because it reads only the incoming side.

```sh
/usr/lib/ufw/ufw-init flush-all                  # opens everything for some seconds, SSH sessions go on
sed -i 's/^IPV6=.*/IPV6=yes/' /etc/default/ufw   # "ufw reset" does not touch this file
ufw --force reset                                # the package's own rule files again, ufw off
ufw default deny incoming
ufw default allow outgoing
ufw allow <ssh-port>/tcp
ufw allow 443/tcp
ufw reject out 25/tcp                            # new: this line was missing
ufw --force enable                               # never trust its exit status, run the check
rm -f /etc/ufw/*.rules.20*                       # copies left by "reset"
```

- This matters only if the tool wrote that rule (row 4.21). After a repair, also run the report's own check for it, from step 7: `iptables -S ufw-user-output | grep -- '--dport 25 '`, and the same line with `ip6tables` and `ufw6-user-output`. Each must print the rule.
- `ufw logging off` survives the repair: `reset` does not touch `ufw.conf`.
- The block writes the two `allow` rules without their comments. So ufw's rule files differ from those of step 7 in the comment text, and the rules in the kernel are the same.
- The rollback of step 7 is armed before the first line, as the report says.
- **Proof.** On all three releases the block as printed in the report lost the rule in both address families while the check printed `OK`. The block with the new line brought back the rule text of a first run: from nine damaged states on lab 13 (note 34, T3.2 and T3.3), after three kinds of damage at once on lab 24 (T37-4), from four damaged states on lab 26 (T38-9, T38-14).

### C6. Step 5: three small things

- **The scan** for settings that beat the tool's file needs `-s`: `grep -sHniE …` instead of `grep -HniE …`. With an empty folder `sshd_config.d` the scan prints an error line without it. Debian 13 ships the folder empty. The Ubuntu standard images ship one file there, so the line shows on them only when that file is gone. The last scan line ends with exit status 1 when it found nothing. That is the good case: the output counts, not the status.
- **More good exit codes in the clean-up** of the image's default user. `pkill -KILL -u "$DEFUSER"`: 1 when the user exists but has no process, 2 when the user is gone. `userdel -r`: 6 when the user is gone. `systemctl reset-failed "user@<uid>.service"`: 1 when that unit never failed. `useradd` in step 4: 9 when the user exists. On a second run the number of the removed user is no longer known, so the tool skips the `reset-failed` line.
- **The timer line** gets `|| exit 1`, and only the mark file says whether the rollback has fired. Both as in C1.
- **Proof.** Lab 13 (note 33, T33-1, T33-4, T33-8; note 34, T4.2), lab 24 (T37-6, T39-1, T39-4), lab 26 (T38-10, T38-11, T40-1, T40-4).

### C7. Step 11: look and restart in one call

- **Test the exit status, not the words.** 26.04 refuses a restart while apt works with `Operation denied due to active block inhibitor`. Debian 13 refuses too, with other words: `Call to Reboot failed: Access denied`. The exit status is 1 on both, and the refused restart is lost, not postponed.
- **24.04 never refuses.** For the daily update that is harmless: `systemctl reboot` returned 0, the shutdown waited about six minutes until the update had finished, and the server came back with the new kernel (note 35, test A7). For an `apt-get` that the tool itself started it is not: dpkg was cut off within 11 seconds, over SSH and inside a unit of the tool. The server came back as `running` with no failed unit and a broken package (lab 24, T37-7). C10 says how to find and heal that.
- **So on 24.04 the look at the list is the only protection.** The option `systemctl reboot --check-inhibitors=yes` is no way out: it refused every time, also with no apt running, because the admin's own SSH session counts as a reason.

```sh
# as root. Exit 75 = apt is at work: wait and ask again
if systemd-inhibit --list --no-legend | grep " block"; then echo "busy: no restart"; exit 75; fi; systemctl reboot
```

- The tool reads the boot ID first, as in the report, and then sends this one line. While apt worked it printed apt's line and ended with 75, and apt went on. After apt had ended, the server restarted (lab 24, T37-7). The line is the report's two lines of step 11 joined into one call. In this joined form it ran on 24.04 only.
- A short gap stays between the look and the restart. An apt that starts in just that moment is not seen. This was not tested.
- **Proof.** Lab 13 (note 33, T33-11; note 34, T6.3), lab 24 (note 35, A7; note 37, T37-7).

### C8. Step S, the status check: three lines

```sh
# was: p mptcp_listeners "$(ss -M -H -l -n | grep -c .)"
p mptcp_listeners "$(ss -H -ltnie | grep -c tcp-ulp-mptcp)"

# new, in place of the two bare lines at the end of step S (report lines 1040 and 1041)
pid=$(systemctl show xray -p MainPID --value); p xray_process "$(grep -E '^(Uid|CapEff|NoNewPrivs|Seccomp):' "/proc/$pid/status" 2>/dev/null | tr -s '\t' ' ')"
p apt_switches "$(apt-config dump | sed -nE 's/^(APT::Periodic::[A-Za-z-]+|Unattended-Upgrade::Automatic-Reboot[A-Za-z-]*) "(.*)";$/\1 \2/p')"
# xray_process=Uid: 991 991 991 991;CapEff: 0000000000000400;NoNewPrivs: 1;Seccomp: 2          (Xray stopped: xray_process=)
# apt_switches=APT::Periodic::Update-Package-Lists always;APT::Periodic::Unattended-Upgrade always;APT::Periodic::AutocleanInterval 7;Unattended-Upgrade::Automatic-Reboot true;Unattended-Upgrade::Automatic-Reboot-WithUsers true;Unattended-Upgrade::Automatic-Reboot-Time now
```

- **Multipath TCP.** The old line always prints 0 on 24.04, even with such a listener open, because the kernel module that `ss -M` needs is not in a cloud image. The new line is right on 24.04 and on 26.04.
- **The process of Xray.** The report's line, `systemctl show xray -p User …`, prints what the unit files say, not what the running process has. With a weakened Xray whose files were repaired but which was not restarted, it said `xray`, `strict`, `yes`, and the process still ran as root without its filter (lab 26, T38-8). `/proc/<pid>/status` shows the process. Healthy: the numbers behind `Uid` are not 0 (the number itself differs from server to server), `CapEff` is `0000000000000400`, `NoNewPrivs` is 1, `Seccomp` is 2.
- **Judge it only when port 443 listens.** In the first seconds of a start the process is still a helper of systemd, and the line shows `Uid` 0 with all rights. A check that comes too early calls a healthy Xray "root without a sandbox" (lab 24, lab 26).
- **The form.** The script prints `key=value` lines and nothing else. The report's bare `apt-config` line breaks that: its lines have no `=`. A bare `grep` on `/proc/<pid>/status` breaks it too: it prints tab characters and no `=`, and an error when Xray is stopped. The two lines above keep the form.
- **Where they ran.** Both lines as printed: lab 24, with Xray running and stopped, and in the full run (T39-6, T39-8). On 26.04 the same facts ran with `grep -s` in place of `2>/dev/null`, and with a plain `grep -E` in place of the `sed`, which prints the values with their quote marks (T38-8, T40-6, T40-8). The `sed` form was checked against the saved output of that 26.04 server, not run on it.
- **One more verdict for the judge (row N-082).** When the TLS check through the own port fails and `decoy_tls` ends with curl's exit code 60, the decoy's certificate is not valid. The VPN still works. The report's rule calls this "the decoy is dead", which is wrong (lab 24 and lab 26, note 36; lab 26 once more, T38-8). A decoy that was really switched off gave 7 in that place, and then the VPN was dead too (lab 26, T38-8).
- **Units that can show as failed on a healthy server.** On 26.04 also `snapd.service`, and on an overloaded lab machine `networkd-dispatcher.service` and `user@<uid>.service`. All three were time-outs of a very slow machine. So a gate looks at the units that matter and not at the word `degraded`.

### C9. Debian 13: what step 8 writes there

- **Updates.** The same file as on Ubuntu, with the `Origins-Pattern` block that the report already names. It has now run: `Unattended-Upgrade::Origins-Pattern { "origin=Debian,codename=${distro_codename}-updates"; };`. Ubuntu's `Allowed-Origins` line matches nothing on Debian, and this block matches nothing on Ubuntu. Neither does harm, so one file fits all releases. That one file ran in the full runs and in the test nights on 24.04 and 26.04 too. On Debian the `-updates` archive holds little (time zone data). Kernel and library fixes come through the security archive, which is on as shipped.
- **needrestart.** Debian's package only lists the services. The file of C2 with both lines is needed there.
- **Not needed on Debian 13:** `logrotate` for `btmp` (row 5.11: Debian 13's sshd does not write that file), a lighter boot image (row N-053: more than 230 MB stayed free during a kernel update with 512 MB and no swap), a rebuilt boot image after the sysctl file (row N-061), and the dracut line (Debian 13 has no dracut).
- **Needed on Debian 13 and now proven:** the two files for the emergency shell (row N-038: without them a locked root gets no shell on the console), and the file that switches LLMNR off (row N-050: port 5355 is open to everybody as shipped, TCP and UDP, until this file and the firewall are there).
- **Proof.** Lab 13 (note 34, T1.2 to T1.4, T2.5, T6.2, T6.4, T6.7; note 33, T33-1, T33-3, T33-4, T33-12).

### C10. Step 6, rows N-042 and N-056: the repair of dpkg can say 0 and heal nothing

**The fault.** Step 6 repairs an interrupted package run with `dpkg --configure -a`. That heals a run that was cut off while a package was being **configured**. When dpkg was cut off while it **unpacked** a package, the line ended with 0 and healed nothing. So did `apt-get check`, the full upgrade of step 9 and `apt-get -y -f install`. The server looked healthy in every usual sign.

```sh
DPKG_FORCE=confdef,confold DEBIAN_FRONTEND=noninteractive dpkg --configure -a </dev/null      # as in the report
dpkg --audit                                              # new at this place: must print nothing
# if it names packages:
p=$(dpkg-query -W -f '${db:Status-Eflag} ${Package}\n' | awk '$1=="reinstreq"{print $2}')      # their names
[ -n "$p" ] && DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=l apt-get -y -o DPkg::Lock::Timeout=600 --reinstall install $p </dev/null
dpkg --audit                                              # prints nothing now
```

- `dpkg --audit` was the only check that saw the damage, and the reinstall was the only cure. The report asks for `dpkg --audit` in step 9. It must also stand behind the repair line of step 6.
- The daily update goes on all the same. With the file of row N-056 in place it upgraded the other waiting packages and left the damaged one as it was. So that file does not heal this case either.
- **Proof.** Lab 24 only, one case: the kernel headers package, cut off by a restart (T37-7). The lines ran there one after another, with other tries between them. In the test the package file was still in apt's store, so nothing was downloaded. Where it is gone, the reinstall needs fresh package lists, so it comes after the `update` line of step 6.

### C11. Step 6, row N-046: the listener check gave false alarms

The report compares two whole `ss -Hltnu` lists with `diff`. On 24.04 this printed lines although nothing new listened. There are two causes: `systemd-timesyncd` holds a UDP socket on a random port while it waits for an answer, and `ss` changes the width of its columns when a longer line goes away. A tool that takes any output as "new listener" stops a healthy run here.

```sh
ss -Hltnup | awk '!/"systemd-timesyn/{print $1, $5}' | sort -u > /run/listen.before
# ... the install line of step 6 ...
ss -Hltnup | awk '!/"systemd-timesyn/{print $1, $5}' | sort -u > /run/listen.after
comm -13 /run/listen.before /run/listen.after      # nothing = no new listener
rm -f /run/listen.before /run/listen.after
```

- It compares protocol and address only, looks only for new lines, and leaves that one service out.
- **Proof.** Lab 24: quiet in step 6 of the full run, it named a TCP and a UDP port that were opened by hand, and it said nothing when they went away. The report's form printed two lines in the same test although nothing had changed (T39-1, T39-8). Not run on 26.04 or Debian 13. On 26.04 the report's form gave no false alarm in the full runs.

### C12. Four small lines

**Step 1, row 4.1, on a second run.** The first look counts the `REJECT` and `DROP` rules and stops when there are any. On a finished server it prints `deny_rules=6`. These are ufw's own rules, so a tool that follows the row to the letter refuses its own server. This line counts only the rules that ufw did not make:

```sh
{ iptables-save; ip6tables-save; } | grep '^-A' | grep -vc ufw      # 0 = only ufw's own rules
```

Finished server: 0. With one foreign rule: 1. Rule gone: 0 (lab 26, T40-6). Read the number and not the exit status, which is 1 when the number is 0. Two limits: ufw rules of an earlier admin still count as ufw's own, and a bare policy without a rule is not seen. The number 6 was also seen on 24.04. The line itself ran on 26.04 only.

The other three:

- **Step 9.** `apt-get -s full-upgrade | grep -c '^Inst'` prints `0` and ends with exit status 1 when all is well. The code reads the number (lab 24).
- **Step 13.** The last line does not show the `Origins-Pattern` block of C9. Write `grep -E '^Unattended-Upgrade::(Automatic|Allowed|Origins)'` (lab 24, lab 26).
- **Row N-047, the optional hash of the rule text.** Take it from `iptables -S` and `ip6tables -S`. The text of `iptables-save` differs before and after a restart on the same healthy server, because `flush-all` leaves empty tables behind until the next restart (lab 24, lab 26).

## Part 2. Debian 13 beside Ubuntu: what differs for the tool

| Step | On Debian 13 (official image) | Proof |
|---|---|---|
| 1, read-only look | The default user is `debian`. `sshd_config.d` is empty. There is no `ssh.socket`: sshd holds port 22 itself. The apt sources point to `mirror+file:` lists, the real host names are in `/etc/apt/mirrors/*.list`, and they are `https://` as shipped | lab 13 |
| 5, SSH | Works as written, with `grep -s` (C6). `sshd -t` does not see a port that is taken, so the rollback matters more than on Ubuntu. The rollback fired five times in all and gave the login back each time | lab 13 |
| 6, small package run | Missing in the image: `ufw`, `unzip`, `needrestart`. `curl` and `sudo` are there | lab 13 |
| 7, firewall | ufw 0.36.2 on the nf_tables backend, the same paths, the check script unchanged. Use the order of C1 | lab 13 |
| 8, files | See C9. Swap and the sysctl file as on Ubuntu. `bbr` is in the cloud kernel | lab 13 |
| 9, full upgrade | As written, with both lines of C2 in the needrestart file. 40 packages and a new kernel on the image of November | lab 13 |
| 10, boot image | The Debian loop of C3 | lab 13 |
| 11, restart | Refuses while apt works, with other words than 26.04 (C7) | lab 13 |
| 12, Xray | The same three unit files. Score `1.4 OK`. The three `SocketBind…` lines are enforced. The new lines of C4 were not run there | lab 13 |
| 13, automatic reboot | The same three lines. The server restarted itself in the simulated night | lab 13 |
| 14 and S | As written. The new status lines of C8 were not run there. The values that they read were looked at by hand and were the healthy ones | lab 13 |

A second run of all steps on a finished Debian server changed nothing but the backup file `/etc/shadow-`.

## Part 3. Rows whose rating or text changes

| Row | The report said | Now | Proof |
|---|---|---|---|
| 0.5, Q12 | 512 MB only with 24.04 | With the swap file on, 512 MB passed the kernel update on all three releases. Without swap both Ubuntu releases froze. 1 GB stays the recommendation | lab 24, 26, 13 |
| 5.1 swap | must up to 1 GB | The same, and now proven as the one measure that is needed and enough on Ubuntu. Check with `swapon --show` before the first upgrade. On Debian 13 the kernel update did not need it in single runs: keep the one rule for all releases | lab 24, 26, 13 |
| N-052 dracut line (26.04) | must below 1 GB | rec. Still always written. It cuts the peak of the compressor from 158 MB to 17 MB, but alone it was not enough when memory was short | lab 26 |
| N-053 lighter boot image (Debian) | opt | Leave out | lab 13 |
| 5.11 `btmp` | Debian 13: install `logrotate` | Not needed on Debian 13. Unchanged on 24.04 | lab 13 |
| 2.2 packages | Debian lacks more, also `curl` and `sudo` | The official image lacks `ufw`, `unzip`, `needrestart` only | lab 13 |
| 2.4 `-updates` | rec | opt on Debian. Unchanged on Ubuntu | lab 13 |
| 2.9 needrestart | Debian: a file with one line | The file of C2 on every release, written with `mkdir -p` before the first long step and tested with `perl -c`. Needed on Debian 13, a cheap reserve on Ubuntu | lab 13, 24, 26 |
| N-067 long steps as a unit | rec; 24.04 not reached | rec, and now run on all three releases. On Debian 13 only together with the file of C2 | lab 13, 24, 26 |
| N-042, N-056 repair of dpkg | `dpkg --configure -a` repairs an interrupted run | Only a run that was cut off while it configured. Read `dpkg --audit` after it, and reinstall what it names (C10) | lab 24 |
| N-046 listener check | compare two `ss -Hltnu` lists | The form of C11 | lab 24 |
| 3.8 rollback timer | exit 0 of `systemctl stop`: cancelled in time | The timer line ends with `\|\| exit 1`. Only the mark file says whether the rollback has fired (C1) | lab 24, 26 |
| 4.8 firewall on under the rollback | rules, timer, enable | timer, stop if it is not armed, `flush-all`, rules, enable, check (C1) | lab 13, 24, 26 |
| N-048 never `ufw reload` as a repair | three forbidden commands | One more: `ufw default …` on a running firewall, unless `flush-all` came first | lab 13, 24, 26 |
| 4.1 own rules of the image | stop when there are any | On a second run count only rules that ufw did not make (C12) | lab 26 |
| N-047 firewall check | optional: a hash of the rule text | Take the hash from `iptables -S` and `ip6tables -S` (C12) | lab 24, 26 |
| N-068 boot image check | two forms | three new loops (C3) | lab 24, 26, 13 |
| N-069 no restart while apt works | 24.04 would cut dpkg off, not reached | True for an `apt-get` of the tool's own: cut off within 11 s. 24.04 waits for the daily update. Debian 13 and 26.04 refuse. Look and restart in one call, and test the exit status (C7) | lab 24, 26, 13 |
| N-094 age of the running kernel | Debian: `uname -r` hides the version | On Debian 13 `uname -r` shows it, and every kernel update has a name of its own. "Running kernel equals newest kernel" is enough there | lab 13 |
| N-096 firewall repair | four rules | plus `ufw reject out 25/tcp` (C5). The new step 7 (C1) already heals emptied rules | lab 13, 24, 26 |
| 8.3 install of Xray | `install` onto the program file. 24.04 might still need the pinned installer script | New name first, then `mv -f`, and the half file removed on a failure (C4). The tool's own steps work on 24.04 too, so no installer script on any release | lab 24, 26 |
| 8.5 restart policy | `enable --now` | `enable`, then `restart` (C4). Every run of the tool restarts Xray once | lab 24, 26 |
| 8.8 memory limit for Xray | opt, both lines together | Stays opt. Both lines or none: `MemoryMax=` alone fills the swap file first | lab 24, 26 |
| N-071 private addresses closed for Xray | four ranges | Stays. Optional: add `100.64.0.0/10 fc00::/7 fe80::/10`. A longer list with localhost in it breaks the health check | lab 24, 26 |
| N-072 bind rules | opt | Stays opt, with a warning: where the rules are enforced (26.04, Debian 13), a second port in Xray's config stops Xray completely, and `xray run -test` does not see it. Every port needs its own `SocketBindAllow=tcp:<port>` line | lab 26 |
| N-079 the server's own address through the tunnel | opt | Proven: the hole is real, and one entry at the top of `finalRules` closes it: `{ "action": "block", "ip": [ "<own address>/32" ], "port": "1-21,23-65535" }` | lab 24, 26 |
| N-082 TLS check after every start | look after 3 s, two verdicts | Wait up to 30 s for the port (C4). One more verdict for curl's exit code 60 (C8). A test through the tunnel asks twice after a restart | lab 24, 26 |
| L2-6 two more lines in the status check | two bare lines, not run | Two `key=value` lines (C8) | lab 24, 26 |
| N-092 status check | `ss -M` for Multipath TCP | The new command of C8 | lab 24, 26 |
| N-124 a second run changes nothing | lab 26; 24.04 only in part | A full second run on each of the three releases changed one backup file, `/etc/shadow-`. With the lines of C4 it also restarts Xray | lab 13, 24, 26 |
| N-043 refresh the lists until 0 | full run | Seen at work: a real broken connection was healed at the third try | lab 26 |
| N-051 safe edit of `/etc/fstab` | test the result of `findmnt --verify` | Test for "not 0", not for one number (1 on 24.04, 139 on 26.04). A line for a swap file that does not exist passes with 0, so the last check is `swapon --show` | lab 24, 26 |
| 6.3 larger connection table | | `sysctl -w net.netfilter.nf_conntrack_max=…` fails while the firewall has never been on. In the report's order it is on already | lab 24 |
| N-038, N-050, L2-2 | needed on Debian, not proven | Proven on Debian 13: need and effect | lab 13 |

## Part 4. Decisions that these tests touch

| Question | Default in the report | What the tests add |
|---|---|---|
| Q16, which releases | 26.04 and 24.04 now. Debian 13 after one test on a real server. No new server on Debian 12 | Debian 13 is now proven in the lab nearly as far as the two Ubuntu releases are: the official image, never a real provider. A few corrected lines did not run there, above all the Xray install lines of C4 and the new status lines of C8 (table in Part 5). Apart from them: if the lab is enough for Ubuntu, it is enough for Debian 13. Debian 12 was not tested and stays out |
| Q12, the smallest server | 512 MB only with 24.04 | With the swap file, 512 MB passed the kernel update on all three releases. 1 GB stays the honest recommendation |
| Q9, where Xray's secrets live | made on the server | A new server with the kept keys takes the old client links at once, also from 24.04 to 26.04. With new keys every old link is refused. So "keep keys" (row 10.2) works as described, if you want it |

## Part 5. What ran, and what is still open

| Note | What ran |
|---|---|
| 33 | Debian 13: what the official image ships, the fourteen steps in one go (three runs), both rollbacks fired, a second run, a kernel crash, emergency mode, an interrupted dpkg |
| 34 | Debian 13: the automatic update and restart, the kernel update with 1 GB and 512 MB, cut-off boot images, the firewall in nine damaged states, SSH and its rollback, the Xray sandbox |
| 35 | Ubuntu: the kernel update with 512 MB on 26.04 and 24.04 with and without the two cures, a restart during the daily update, and four tests of package A on 24.04 |
| 36 | Ubuntu: the Xray service on 24.04, and the six tests of package E that had not run on any release |
| 37 | Ubuntu 24.04, standard image: the corrections C1 to C7 one by one, each fault first and then its cure. A restart during an `apt-get` of the tool's own |
| 38 | Ubuntu 26.04, standard image: the corrections C1, C2, C4, C5, C6 and C8 one by one, and everything together after a restart |
| 39 | Ubuntu 24.04, minimal image: the fourteen corrected steps in one go on two fresh servers, a second run, emptied rules, the status check, a test night |
| 40 | Ubuntu 26.04, minimal image: the same |

**Which corrected text ran where.** "Full run" means inside the fourteen steps in one go. Every cell says what ran there.

| Correction | Debian 13 | Ubuntu 24.04 | Ubuntu 26.04 |
|---|---|---|---|
| C1, the new block of step 7 | four states, full run | four states, full run | four states, full run |
| C1, the piece `\|\| exit 1` | not run | not run | run, also in the full run |
| C2, the needrestart file | fault and cure, full run | no fault for the calling unit, the file protects other units, full run | the same as 24.04 |
| C3, the loop of the release | run, full run | run on both images, but a simpler form stood in the full run | run, full run |
| C4, new name and `restart` | not run | run, full run | run, full run |
| C4, removal of the half file, wait for the port | not run | not run | run. The wait also in the full run |
| C5, the repair block | nine damaged states | two states, one of them with three kinds of damage at once | five states |
| C6, `grep -s` and the exit codes | run, full run | run, full run | run, full run |
| C7, look and restart in one call | not run in this form. A restart is refused there | run | not run in this form. A restart is refused there |
| C8, the Multipath TCP line | not run | run, full run | run, full run |
| C8, the two `key=value` lines | not run | run as printed, full run | run in a slightly other form, full run |
| C9, one update file for all releases | run, full run, night | run, full run, night | run, full run, night |
| C10, `dpkg --audit` after the repair | not run | run, one case | not run |
| C11, the new listener check | not run | run, full run | not run |
| C12, the line for row 4.1 | not run | not run | run |

Still not tested:

- A real provider, and a provider's own image of any release. A first login with a root password on Debian.
- IPv6 from outside, arm64, Debian 12.
- Real waiting times. The Debian night was simulated by moving the clock. There the timers started the update services by themselves. In the two Ubuntu test nights of this round the services were started by hand. One timer ran with 45 or 90 seconds instead of 15 minutes.
- The new block of step 7 with one SSH call per line. A rollback that fires while the block is still in its `ufw` lines.
- An apt that starts in the moment between the look and the restart (C7).
- The kernel hook of row L2-7. Tests A2b, A3, A8 and the second part of A5 of the plan, and the parts of packages B and C that the second round did not reach.
- Most tests ran once.
