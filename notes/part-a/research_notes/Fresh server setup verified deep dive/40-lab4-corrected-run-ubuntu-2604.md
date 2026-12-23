# LAB 4, topic 40: Ubuntu 26.04, the fourteen steps with all corrections in one go

**All tests ran on the untouched image `ubuntu-26.04-minimal-cloudimg-amd64.img` (SHA-256 `6276f470…`, the same file as in test D2 of note 30, kernel 7.0.0-48).** Emulated QEMU 8.2.2 machine without hardware acceleration, 1 processor, 1024 MB of memory, own overlay of 20 GB, NoCloud data with one public key and nothing else. One machine at a time, on a host with three other testers. All times are emulated and far above those of a real server. Date of all tests: 2026-12-23.

The scripts were cut out of the report and of the draft addendum by machine, by line number, and the placeholders were filled in (`<admin>` is `keeper`, `<tool>` is `vps`). Every change to a block is named below. Lab-only changes, never steps for a real server: a proxy line for apt, `https://` in the apt sources, the lab certificate, one `allow` rule and the address of the decoy in Xray's config, a decoy site with a test client inside the guest, and a trap that prints every exit status that is not 0.

**Status: finished (2026-12-23, 13:10 UTC).** Order of the tests: first server T40-1 to T40-6, second server T40-8 and then T40-7.

## Summary for the report

1. **The corrected order runs from start to end on an untouched Ubuntu 26.04 minimal image with 1 GB.** On the first server 12 of 14 steps ran as printed, step 6 needed one more command, and step 10 stopped the tool although the server was healthy (T40-1). A second untouched server ran the final text in one go, without a stop or a repair by hand, in 33 minutes (emulated, T40-8).
2. **Change before printing: the loop of step 10 (C3, N-068).** On every minimal image it prints two false alarms: `missing:` for the kernel that the image came with, and `damaged:` because of the microcode in front of the boot image. The loop in T40-2 stays quiet there and found all 12 damaged copies.
3. **Four smaller changes.** Step 6: `mkdir -p /etc/needrestart/conf.d` before the file of C2. Step 12: wait up to 30 s for port 443, not a fixed 3 s. Status check: the lines of C8 as `key=value` (T40-6). Step 13: `Origins` in the last `grep`.
4. **C1, C4, C6, C8 and C9 work on 26.04, and C2 does with the folder.** Both long steps ran as named units, each exactly once (same invocation ID at the start and at the end), also when `libc6` was replaced inside the unit. During the setup only `ssh.service` was restarted, and no session was cut. T40-3 has the complete commands.
5. **A second run** of the steps changes one backup file (T40-4). Row 4.1 must leave out ufw's own rules, or the tool refuses its own server. One line in T40-6 does it.
6. **Emptied kernel rules:** the new step 7 brings back the same rules, without a lockout (T40-5).
7. **The unattended night:** all 10 waiting packages went in, the server restarted by itself, and SSH, firewall and Xray came back as before (T40-7).

What the two statements of the tool's author mean here:

- **The setup must not become a liability.** A false alarm in step 10 would be one. The tool would stop before the restart and before step 13, and leave a server with the old kernel and no automatic restart, for good. The one weak moment that a reader of the code can predict is in step 7: the firewall is open while the block works. On a later run only SSH with a key and port 443 listen then, so nothing is exposed. Both rollbacks were armed before the first change.
- **Set up once, then forgotten.** After step 14 the server needs nobody: updates, restart, firewall and Xray come back by themselves. The status check is a help, not a duty. For such a box these tests are enough, more rounds on 26.04 would be overkill.

Not covered: a provider's own image, a real network, the repair block of C5, a rollback that fires. Each test ran once or twice.

## Corrections to round 1

- Report (step 10, N-068) and draft (C3) said: the 26.04 loop prints nothing on a healthy server (the row adds: "a false alarm is possible with a microcode package") | Correct: on a minimal image it always prints two false alarms, and the tool stops before the first restart. The loop that works on both kinds of image is in T40-2 | Source: lab-tested, tests T40-1 and T40-2
- Draft (C2) said: write `/etc/needrestart/conf.d/50-<tool>.conf` before the first long step | Correct: on a minimal image the folder does not exist yet. `mkdir -p /etc/needrestart/conf.d` first. The package that comes later keeps the file | Source: lab-tested, test T40-1
- Draft (C2) said: Ubuntu "TO BE FILLED" | Correct: works on 26.04. `libc6` was replaced inside the tool's unit, and the job ran once | Source: lab-tested, test T40-3
- Draft (C2) said: `systemctl` fails for a moment with `Failed to connect to system scope bus` | Correct: on 26.04 the words were `Failed to get properties: Message recipient disconnected from message bus without replying`. The code tests for the good answers, never for these words | Source: lab-tested, test T40-3
- Draft (C4) said: the corrected lines on 26.04 "TO BE FILLED" | Correct: both lines work, on an empty server and over a running Xray | Source: lab-tested, tests T40-1 and T40-4
- Report (step 12, N-082) said: look at state and port after 3 s | Correct: wait up to 30 s for the listener. On a slow machine port 443 opened after 8.6 s, and the look after 3 s showed nothing on a healthy server | Source: lab-tested, test T40-6
- Draft (C8) said: `pid=…; grep -E '^(Uid|CapEff|NoNewPrivs|Seccomp):' /proc/$pid/status` as a line of the status script | Correct: the script's form is `key=value`. Use the two `p …` lines of T40-6. The draft has no line for the second half of row L2-6, the switch of the automatic reboot | Source: lab-tested, test T40-6
- Report (step 13) said: the last `grep` shows the settings of the automatic updates | Correct: its pattern (`Automatic|Allowed`) does not show the `Origins-Pattern` line that C9 adds. Add `Origins` to the pattern | Source: lab-tested, test T40-1
- Report (row N-047) said: optional, one hash of the rule text | Correct: take it from `iptables -S` and `ip6tables -S`. The whole text of `iptables-save` differs before and after a restart on the same healthy server | Source: lab-tested, tests T40-4 and T40-5
- Report (row 4.1) said: stop when the image has own firewall rules | Correct: on a second run the check finds ufw's own six rules. Count only rules without `ufw` in their text (T40-6) | Source: lab-tested, tests T40-4 and T40-6
- Report (step S) said: `snapd.service` can show as failed on a healthy 24.04 server | Correct: on 26.04 too, on a slow machine (`start operation timed out`), gone after the next restart | Source: lab-tested, test T40-1

Confirmed on 26.04, not lab-tested there before:

- C1, the new order of step 7: on a fresh server, on a second run and with emptied rules (T40-1, T40-4, T40-5, T40-8).
- C6: `grep -s` prints nothing on a clean image. Second run: `pkill` 2, `userdel` 6, `useradd` 9 mean "already done" (T40-4).
- C9: one update file for all releases, with the `Origins-Pattern` block, is read without an error on 26.04 (T40-1).
- N-043: the loop around `apt-get --error-on=any … update` healed a real broken connection (T40-4).
- N-067: `RuntimeMaxSec` stops a job that hangs and leaves a finished one alone. A finished unit blocks its name until `systemctl stop` (T40-6).
- C2, "the daily update is safe too": needrestart put `apt-daily-upgrade.service` on its list of deferred restarts, and the daily run ran once (T40-7).
- 2.3 and 2.7, the automatic update and restart: also on the server that the corrected order made (T40-7).

## Checklist rows

Only rows whose proof, rating or text changes. All tests: Ubuntu 26.04 minimal image, 1 GB, emulated.

- N-068 | Before every restart of the setup: each boot image is whole. 26.04: `skipcpio` into `zstd -tq`, and a missing image counts only without `GRUB_FORCE_PARTUUID` | must, core | ongoing: each run | script | nothing (check) | lab-tested (T40-1, T40-2): 12 damaged copies found, no false alarm on two servers | the loop of the report and the draft stops the setup of every 26.04 minimal image
- 2.9 | needrestart, with the file that leaves the tool's own units alone | rec, core | once | built-in | folder and file `/etc/needrestart/conf.d/50-<tool>.conf` | lab-tested (T40-1, T40-3) | write it, with `mkdir -p`, before the first long step
- N-067 | Long steps as a named unit | rec, only together with 2.9 | ongoing: each run | script | nothing (a transient unit) | lab-tested (T40-3, T40-6, T40-8): seven jobs, each ran once, one of them with a new `libc6` | the full command is in T40-3. Free the name first
- NEW (C1) | Step 7 in the order: timer, `flush-all`, rules, enable, check | must, core | ongoing: each run | script | ufw's rule files | lab-tested (T40-1, T40-4, T40-5, T40-8) | 27 s on a new server, about two minutes on a running firewall, emulated
- N-096 | Repair of a damaged firewall | rec, ext | ongoing: when needed | script | commands | lab-tested (T40-5) for emptied rules on 26.04 | the new step 7 is the repair for this state
- N-047 | Firewall check from the kernel | must, core | ongoing: each run | script | nothing (check) | lab-tested (T40-1, T40-5): `OK` nine times on healthy servers, 10 `DIFFERENT` lines with emptied rules | the optional hash: only from `iptables -S` and `ip6tables -S`
- 4.1 | Stop when the image has own firewall rules | must, core | once | script | nothing (check) | lab-tested (T40-6) | count rules without `ufw` in their text, or a second run stops here
- 8.3, 8.5 | Xray: new name first, then `mv -f`. `enable`, then `restart` (C4) | must, core | once | script, built-in | program, unit, `20-restart.conf` | lab-tested (T40-1, T40-4, T40-8) | also over a running Xray on 26.04
- N-082 | After every start of Xray: state, port, one TLS connection | must, core | ongoing: each change | script | nothing (check) | lab-tested (T40-6) | wait up to 30 s for the port, not a fixed 3 s
- L2-6 | Two more lines in the status check: the process of Xray, the switch of the automatic reboot | rec, ext | ongoing: each run | script | nothing (check) | lab-tested (T40-6) | in the form `key=value`
- N-124 | A second run changes nothing | must, core | ongoing: each run | script | nothing | lab-tested (T40-4): one backup file differs | now with steps 7 and 12 in it
- N-043 | Refresh the lists until the exit status is 0 | must, core | ongoing: each run | script | nothing (option) | lab-tested (T40-4) | a real broken connection, healed at the third try
- 2.3, 2.7 | Automatic updates every day, automatic restart | must, core | once | built-in | the update file and the three reboot lines | lab-tested (T40-7), one more unattended run | on the server of the corrected order, with C9's file

## T40-1. The whole corrected order

### Takeaway

Twelve of the fourteen steps ran as printed in the report and the draft. Step 6 needed one more command in front (`mkdir -p`). **Step 10 stopped the run:** the check of the boot image called a healthy server damaged. With a changed check (T40-2) the same machine went on to the end. No lockout, no question, no failed unit at the end.

### Cited Findings

One script on the host drove the run and stopped at the first gate that failed. Times are emulated. All **lab-tested**, 11:06 to 11:42 UTC.

| Step | What | Result | Time |
|---|---|---|---|
| 1, 2 | fingerprint compared with the console, first login, first look | as written: `missing=ufw iptables-save nft needrestart unzip`, `deny_rules=no-tool`, `nft_lines=no-tool` | 21 s |
| 3 | cloud-init: wait, own settings, off | as written | 11 s |
| 4 | admin user, sudo rule, two keys | as written, fresh login 0 | 12 s |
| 5 | scan with `grep -s` (C6), rollback, sshd file, tests, cancel, root locked, `ubuntu` gone | as written. The scan prints nothing. Fresh login 0. Root, `ubuntu` and a password: 255 with `Permission denied (publickey).`, with the pauses of row 3.19. `pkill`, `userdel` and `reset-failed` all 0 | 25 s of work, 147 s with the pauses |
| 6 | needrestart file (C2), lists, apt itself | **one change:** `mkdir -p /etc/needrestart/conf.d` first | 76 s |
| 6 | `ufw unzip needrestart` as the unit `vps-packages` | as written: one start, the same invocation ID, `Result=success`. No new listener, no service restarted | 142 s |
| 7 | the new block (C1) | as written: `active` before the first change, fresh login 0, check `OK`, rule against port 25 there, cancelled | 42 s |
| 8 | swap, dracut line, update file with the extra block of C9, unit files, journal, kernel settings | as written | 72 s |
| 9 | full upgrade as the unit `vps-upgrade`: 14 packages upgraded, 17 new, kernel 7.0.0-56 | as written: one start, the same invocation ID, `Result=success`, `dpkg --audit` empty, 0 left. needrestart restarted `ssh.service` and nothing else | 533 s |
| 10 | the 26.04 loop (C3) | **failed: two false alarms.** With the loop of T40-2: no output | 4 s and 6 s |
| 11 | first restart | as written: `systemctl reboot` returned 0, new boot ID, newest kernel, check `OK`, all kernel values there. `snapd.service` had failed (`start operation timed out`), see below | 206 s |
| 12 | Xray, with the two lines of C4 | as written: hash OK, `run -test` 0, `active`, `running`, `enabled`, exposure `1.4 OK` | 40 s with the upload |
| 13 | clean-up, reboot lines, leftover check | as written, nothing left | 8 s |
| 14 | last restart, status check, firewall check | as written: `running`, no failed unit, check `OK` | 229 s and 30 s |
| | **Sum without the lab's own parts** | | **about 26 min** |

**Prediction.** The draft: all steps run as printed. True for every step but two (6 and 10).

- **Image and versions:** build `20261215`, `Ubuntu 26.04.1 LTS`. After the full upgrade: systemd 259.9-0ubuntu0.1, openssh-server 1:10.2p1-2ubuntu3.8, ufw 0.36.2-9build1, needrestart 3.11-1ubuntu2.26.04.1, unattended-upgrades 2.12ubuntu9, dracut-core 110-11ubuntu0.1, Xray 26.11.9.
- **Step 6, the changed line:** `mkdir -p /etc/needrestart/conf.d`, before the file of C2 is written. `perl -c` on the file: `syntax OK`. The package that came minutes later kept it (0644, `root:root`).
- **Step 10, the changed loop:** see T40-2.
- **Step 11.** `systemctl reboot` returned 0 and no line of `systemd-inhibit --list` ended in `block`. `systemctl is-system-running --wait` ended with `degraded`, because `snapd.service` ran into its start limit while the slow machine was busy. It was started once more two minutes later and then ended as it should on a server without snaps. After the next restart: `running`, no failed unit. The step's gate must look at the units that matter and not at the word `degraded`, as the report says for 24.04.
- **Step 12.** The look after three seconds showed no listener on port 443. The state was `active`, and the port opened some seconds later (T40-6, d).
- **Step 13.** The three lines of the automatic reboot are there. The last command, `grep -E '^Unattended-Upgrade::(Automatic|Allowed)'`, does not show the `Origins-Pattern` line that C9 adds. Take `'^Unattended-Upgrade::(Automatic|Allowed|Origins)'`.
- **What the tool saw at the end:** listeners 22 (sshd) and 443 (xray) on TCP, 68 (DHCP) on UDP, no other one that is not from the lab. Root's password locked, `ubuntu` gone, `cloud-init` off.

## T40-2. The check of step 10 on a minimal image

### Takeaway

The loop of the draft (C3), which is also the one of the report, calls every healthy 26.04 minimal image damaged. The tool then stops before the first restart, on every such server. A loop with two small changes prints nothing on the healthy server and found all 12 damaged copies.

**Prediction.** The draft: `Good = no output (unchanged)`. Wrong on this image. Row N-068 of the report says that a false alarm is possible with a microcode package. That was right, and it is not rare: it comes with every minimal image.

### Cited Findings

The loop, word for word, right after step 9 on the healthy server. **lab-tested**

```
missing: /boot/initrd.img-7.0.0-48-generic
damaged: /boot/initrd.img-7.0.0-56-generic
```

- **Why `damaged`.** `zstd -tq` ends with 1 and says `unsupported format`. The minimal image brings the packages `amd64-microcode`, `intel-microcode` and `microcode-initrd`. dracut then writes a small uncompressed cpio archive with the processor's microcode in front of the compressed part (here 13,572 bytes). `zstd` looks at the first bytes only. The standard cloud image has none of these packages, so its boot image is one `zstd` part, and there the old loop is right (note 27, note 35). A server installed from an ISO image or a provider's own image can have the microcode packages too (inference). **lab-tested**, the package lists **verified** in `resolute-server-cloudimg-amd64.manifest` and with `dpkg-query` on the machine
- **Why `missing`.** A minimal image is shipped without any boot image. It starts the kernel directly (`GRUB_FORCE_PARTUUID=…` in `/etc/default/grub.d/40-force-partuuid.cfg`, `root=PARTUUID=… panic=-1` on the kernel's command line). Only the first kernel update brings dracut and one boot image, for the new kernel. The old kernel never gets one. The standard image does not have this setting. **lab-tested**, and **verified** in the unpacked standard image
- Test D2 did not see this, because it ran the older size check (`find … -size -10M`) on both releases. **verified** in `/home/user/lab/25/D/s/d3-facts.sh`

**The loop that works.** `skipcpio` belongs to `dracut-core`, which is there whenever a boot image is there. It leaves out the uncompressed part, or nothing if there is none. The standard image has it at the same path, has `zstd`, and has no GRUB file with that setting (**verified** in the root archive of the standard image). If the program were missing, `zstd` would get an empty input and the loop would say `damaged`, so it fails on the safe side (inference from the row "0 bytes" below).

```sh
# Ubuntu 26.04, as root. Good = no output
bare=$(grep -hsE '^GRUB_FORCE_PARTUUID=.+' /etc/default/grub.d/*.cfg)       # minimal images start without a boot image, and the kernel they come with has none
for k in /boot/vmlinuz-*; do i="/boot/initrd.img-${k#/boot/vmlinuz-}"
  [ -e "$i" ] || { [ -n "$bare" ] || echo "missing: $i"; continue; }
  timeout 300 /usr/lib/dracut/skipcpio "$i" 2>/dev/null | timeout 300 zstd -tq 2>/dev/null || echo "damaged: $i"
done
```

Copies of the real image (28,252,231 bytes), each cut off with `head -c`. 0 means whole. **lab-tested**

| File | `zstd -tq` (draft) | `skipcpio` into `zstd -tq` | Time |
|---|---|---|---|
| whole, with the microcode part | **1, false alarm** | 0 | 2.0 s |
| whole, without it (as on a standard image) | 0 | 0 | 2.1 s |
| cut at 25, 50, 75, 95 and 99 % | 1 | 1 | 1 to 3 s |
| the last 600 bytes missing, the last byte missing | 1 | 1 | 3 s |
| cut inside the microcode part (8,000 bytes), only the microcode part | 1 | 1 | 0.6 s |
| 0 bytes | 1 | 1 | 0.6 s |
| without the microcode part, cut at 50 %, last byte missing | 1 | 1 | 1.5 s |

The loop as a whole printed nothing on the server, before the first restart and in the second run.

### Inferences

- The 24.04 loop of the draft has the same first line (`missing:`). A 24.04 minimal image has the same GRUB setting and also no boot image for its first kernel (note 30, test D3). So the same false alarm is likely there. Not run here (tester 39).
- `missing` stays a real alarm on every image without that GRUB setting.
- On a minimal image the loop may stay quiet about a missing file. After all four restarts the new kernel's command line had `root=PARTUUID=… panic=-1`: GRUB started it without the boot image, although one was there. So a missing image does not stop such a server.

### Gaps

- The standard image was not booted here. The form without the microcode part was made from this image with `skipcpio`.

## T40-3. The two long steps as named units

### Takeaway

Both package jobs ran as units of their own with the needrestart file of C2 in place. Each job ran exactly once: one start in the journal, the same invocation ID at the start and at the end, `Result=success`, exit status 0, `NRestarts=0`. The commands below are complete and can be printed as they are. The draft names only the parameters.

**Prediction.** C2: with the file, needrestart leaves the tool's own unit alone, and the job runs once. Right.

### Cited Findings

```sh
# step 6, before anything else is installed. On a minimal image the folder does not exist yet
mkdir -p /etc/needrestart/conf.d
echo '$nrconf{override_rc}{qr(^<tool>-)} = 0;' > /etc/needrestart/conf.d/50-<tool>.conf      # root:root 0644

# start a long step. The first line frees the name: a finished unit of an earlier run blocks it
systemctl stop <tool>-upgrade.service 2>/dev/null; systemctl reset-failed <tool>-upgrade.service 2>/dev/null
systemd-run --unit=<tool>-upgrade -p RemainAfterExit=yes -p RuntimeMaxSec=2h env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o DPkg::Lock::Timeout=600 -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade
systemctl show <tool>-upgrade -p InvocationID --value        # remember it

# from the admin's machine, every 15 s, until the answer is "exited" or "failed". Any other answer than "running": ask again
systemctl show <tool>-upgrade -p SubState --value

# after the end
systemctl show <tool>-upgrade -p Result -p ExecMainStatus -p InvocationID      # success, 0, the remembered ID
journalctl -b -u <tool>-upgrade -o cat --no-pager                              # what apt printed
systemctl stop <tool>-upgrade.service
```

| Job | Polling | Invocation ID at the start and at the end | Result |
|---|---|---|---|
| step 6, `ufw unzip needrestart`, first run | 103 s | `e2b8a490…` and `e2b8a490…` | `success`, 0, `NRestarts=0`, one start |
| step 9, full upgrade with a new kernel, first run | 499 s | `eec7e83b…` and `eec7e83b…` | the same |
| step 6, second run | 15 s | `8e9d5e66…` and `8e9d5e66…` | the same, 0 packages |
| step 9, second run | 15 s | `96aec209…` and `96aec209…` | the same, 0 packages |
| **extra: `libc6` replaced inside the unit** | 165 s | `4dba6c00…` and `4dba6c00…` | the same, one more apt run in the history |

**lab-tested**

- **The extra job is the real test of C2.** On this day no update of `libc6` was waiting, so the first run alone does not prove the cure. In the extra job `apt-get --reinstall install libc6` ran as the unit `<tool>-upgrade`. systemd re-executed itself, and needrestart restarted `ssh`, `systemd-journald`, `systemd-networkd`, `systemd-resolved`, `systemd-udevd` and `chrony`, and put off `dbus`, `systemd-logind`, `unattended-upgrades` and two consoles. The tool's own unit was not in its list, and the job ran once to its end.
- **One poll got a strange answer in that job:** `Failed to get properties: Message recipient disconnected from message bus without replying`, with systemd busy re-executing itself. The next poll was right. The rule of the report (only `exited` and `failed` are an end, everything else means: ask again) is needed and works.
- **In the journal of one unit name, count the starts of this run only.** A second job of the same name in the same boot adds a second `Started …` line. The invocation ID is the safe proof.
- In the first run needrestart restarted `ssh.service` and nothing else (step 9), and nothing in step 6. The session of the tool was not cut.

### Gaps

- The control (the same job without the file of C2) was not run here. Note 33 has it for Debian 13, and the notes of testers 37 and 38 are to bring it for Ubuntu.

## T40-4. All steps a second time on the finished server

### Takeaway

The second run went through without a failure and changed one file, `/etc/shadow-`, the backup copy of the password tools. Xray kept its keys and was started anew. Two things are new against the second runs of the earlier rounds: step 12 ran too, and step 7 ran in the new order.

**Prediction.** Row N-124: a second run changes nothing. Right, apart from one backup file.

### Cited Findings

Steps 1, 3 to 10, 12 and 13 ran again, with the pauses and restarts left out. Compared before and after, 4,084 lines: checksums of all files in `/etc`, `/usr/local`, `/home`, `/root`, modes and owners (also in `/boot`), the firewall rules, all unit files, the active units, all packages with their versions, the listeners, five kernel values, apt's whole configuration, swap. 11:43 to 12:00 UTC. **lab-tested**

- The difference: `/etc/shadow-`, and empty `mangle` and `nat` tables in the kernel (they come from `ufw-init flush-all` and are gone after the next restart). The `filter` tables are the same, line by line.
- Every fresh login 0, root refused, the firewall check `OK`, both rollbacks armed and cancelled.
- **Exit codes that mean "already done":** `useradd` 9, `pkill` 2, `userdel` 6, `systemctl reset-failed "user@<uid>.service"` 1 (C6 is right). The user ID is no longer known then, so the tool skips the last command.
- **Step 1.** The preflight now says `deny_rules=6`. These are ufw's own rules. Row 4.1 ("stop when the image has own firewall rules") would stop every second run if the code only counts them. A line that tells them apart is in T40-6.
- **Step 6.** The package servers were cut off twice for a moment (`Connection reset by peer`, a fault of the lab's proxy). The loop of the report (`until apt-get --error-on=any … update; do … sleep 15`) tried again and passed at the third try. So row N-043 has now been seen at work with a real fault.
- **Steps 6 and 9 as units:** one start each, the same invocation ID, `0 upgraded, 0 newly installed`, no service restarted.
- **Step 8:** the three lines of the automatic reboot were there and stayed (L2-4).
- **Step 10:** the changed loop prints nothing.
- **Step 12 with C4:** `a config is there, no new keys` (L2-5). The new program file went in under a new name, then `enable` and `restart`: the main process changed from 547 to 5148, `active`, `running`, `NRestarts=0`, three requests through the tunnel 200.
- **Step 7 took 262 s** instead of 28 s, near the limit of 300 s of the rollback. Most of that was the lab's fault: a program of mine read the rules three times a second on the one emulated processor. Without it: see T40-5. What it saw: the server was open twice, from `flush-all` until the first `ufw default` line had loaded the rules again (45 s here), and once more during the second `ufw default` line (31 s here). The session in use went on.

## T40-5. The rules in the kernel were emptied, then the new block of step 7

### Takeaway

The new order (C1) heals this state on 26.04 without a lockout: fresh login 0, check `OK`, and the `filter` rules have the same text as after the very first run and after both restarts, for IPv4 and IPv6.

**Prediction.** C1: the new order also heals a server whose rules were emptied. Right.

### Cited Findings

On the finished server after its second run, 12:00 to 12:03 UTC. No safety net of the lab, only the rollback of the block itself. **lab-tested**

1. `iptables -P INPUT ACCEPT; iptables -F; ip6tables -P INPUT ACCEPT; ip6tables -F`. Then `ufw status` still says `active`, `ENABLED=yes` is in the file, a fresh login works, and the check script prints ten `DIFFERENT` lines (five for each family).
2. The block of the draft, word for word. `is-active` printed `active` before the first change. It ended after 118 s.
3. Fresh login from the host: **0**. Check script: **`OK`**. Rule against port 25 there for both families. `systemctl stop` of the timer: 0, no mark file.
4. Text of `iptables-save` and `ip6tables-save` without the counters, table `filter`: the same checksum in all six records (first run after step 7, after the first and the last restart, after the second run, before and after this test).

- **The block takes much longer on a running firewall than on the first run:** 118 s against 28 s here (emulated, four busy machines on the host). Each `ufw default` line stops and starts the whole firewall. In note 33 it was 83 to 86 s against 25 s. The rollback has 300 s. On a real server the block takes seconds, but on a very slow one the tool must not take the time for granted. It looks at the mark file and at the exit status of `systemctl stop <tool>-rollback.timer`, as the report says.
- **For the optional hash of row N-047** (one checksum of the rule text of this server): `flush-all` leaves empty `mangle` and `nat` tables in the kernel until the next restart, so the whole text of `iptables-save` is another one before and after a restart. Take the checksum of `iptables -S` and `ip6tables -S`, which show the table `filter` only.

## T40-6. The status script with the new lines, and four small tests

### Takeaway

The new lines of C8 show the right values on 26.04. The form of two lines must change before they go into the script. The process line of C8, and the line for the automatic reboot (the second half of row L2-6, missing in the draft), are bare text without a `key=`, so the judge on the admin's machine cannot read them. With a stopped Xray the process line also prints an error of `grep`. The two lines under b) fix this.

**Prediction.** C8: `Uid` is not 0, `CapEff` is `0000000000000400`, `NoNewPrivs` is 1, `Seccomp` is 2, no multipath listener. Right.

### Cited Findings

**a) What the script prints on the finished server** (1 GB, one emulated processor). 25 to 34 s here. **lab-tested**

```
security_list_age_days=0                  upgrade_run_age_days=unknown
dpkg_audit=0   dpkg_interrupted=0         reboot_waiting_days=no
kernel_running=7.0.0-56-generic           kernel_newest=7.0.0-56-generic
support_ends=2031-05-29                   xray_ActiveState=active  xray_UnitFileState=enabled  xray_NRestarts=0
xray_sha256=<equal to xray_running_sha256> xray_tls=1.015406 0 56
iptables_open=tcp/22 ACCEPT;tcp/443 ACCEPT (the same for ip6tables, both INPUT chains DROP)
cloud_init=off   uid0=root   password_set=   failed_units=   mptcp_listeners=0
listen=tcp/22 sshd   listen=tcp/443 xray   listen=udp/68 systemd-network
```

`upgrade_run_age_days=unknown` is normal until the first automatic run (T40-7). `ntp_synced=no` comes from the lab, which has no time server.

**b) The two new lines in the form of the script.** Also tested with a stopped Xray: the draft's line prints `grep: /proc/0/status: No such file or directory` and leaves exit status 2, this one prints `xray_process=`. **lab-tested**

```sh
# in the status script, in place of the bare lines of C8
pid=$(systemctl show xray -p MainPID --value)
p xray_process "$(grep -sE '^(Uid|CapEff|NoNewPrivs|Seccomp):' "/proc/$pid/status" | tr '\t' ' ')"
p apt_switches "$(apt-config dump | grep -E '^(APT::Periodic|Unattended-Upgrade::Automatic-Reboot)')"      # second half of row L2-6
```

```
xray_process=Uid: 987 987 987 987;CapEff: 0000000000000400;NoNewPrivs: 1;Seccomp: 2
apt_switches=APT::Periodic "";;APT::Periodic::Update-Package-Lists "always";;APT::Periodic::Unattended-Upgrade "always";;(...);;Unattended-Upgrade::Automatic-Reboot "true";;(...);;Unattended-Upgrade::Automatic-Reboot-Time "now";
```

**c) The multipath line sees a listener on 26.04.** Multipath TCP switched on for a moment (`sysctl -q net.mptcp.enabled=1`), one such listener opened: the new line prints 1, the old line of the report also prints 1 on this release. After it is gone: 0. As step 8 leaves the server (`net.mptcp.enabled=0`), nobody can open one: `Protocol not available`. **lab-tested**

**d) When port 443 opens.** After `systemctl restart xray` the process has its final user, its one capability and its filter at once, but the port opened only after 8.6 s here. The pause of three seconds in step 12 was too short on this slow machine: the first listener check printed nothing, although all was well. Wait for the listener, not for a fixed time (T40-8 uses this). **lab-tested**

```sh
for i in $(seq 1 30); do ss -Hltn 'sport = :443' | grep -q . && break; sleep 1; done      # step 12, in place of sleep 3
```

**e) A check for foreign firewall rules, without nft.** On 26.04 `nft` is not installed, and after step 7 the preflight's `deny_rules` counts ufw's own six rules. This line counts the rules that ufw did not make. Finished server: 0. With one foreign rule: 1. Rule gone: 0. **lab-tested**

```sh
{ iptables-save; ip6tables-save; } | grep '^-A' | grep -vc ufw      # 0 = only ufw's own rules
```

**f) Names and time limit of the units** (T40-3): a second `systemd-run` under the name of a unit that has finished is refused with exit 1 (`Unit vps-t1.service was already loaded or has a fragment file.`). After `systemctl stop` it is accepted. A failed unit needs `systemctl reset-failed` as well. `RuntimeMaxSec` ends a job that runs too long (`Result=timeout`, exit status 15) and does not touch a job that has ended. **lab-tested**

### Inferences

- The line of e) can tell "own second run" from "a firewall of somebody else" in row 4.1. ufw rules of an earlier admin still count as ufw's, and a bare policy without a rule is not seen.

### Gaps

- The process line was read on a healthy server and with a stopped Xray, not with a weakened unit file. Lab 24 did that on another release.

## T40-7. The unattended night on the finished server

### Takeaway

Yes. With nobody logged in the server installed all 10 waiting packages, restarted by itself, and came back with SSH, firewall and Xray as before. The status check was good afterwards. Only the lab's own lines were not as on a real server (`ntp_synced=no`, two helper ports).

**Prediction.** D5 of note 30: the server installs every update, restarts by itself, and Xray works afterwards. Right.

### Cited Findings

On the server of the clean run (T40-8), right after its last step. Two things were made ready by hand, because no update was waiting on this day. Both are lab-only:

- `libc6`, `libc-bin`, `libc-gconv-modules-extra`, six `dbus` packages and `wget` went back to the versions of the release day (`apt-get install --allow-downgrades …`, 177 s). Afterwards `apt-get -s full-upgrade` showed 10 waiting packages, and the restart flag was gone. apt took `snapd`, `dbus-user-session` and the metapackage `ubuntu-cloud-minimal` off the server for this, a side effect of the trick.
- `systemctl start --no-block apt-daily.service apt-daily-upgrade.service`, once, in place of the timers. Then the connection was closed, and nobody logged in. The host only read the serial console.

All **lab-tested**, times emulated:

| Time (UTC) | What |
|---|---|
| 12:54:21 to 12:56:12 | `apt-daily.service`: lists and downloads |
| 12:56:12 to 13:01:18 | `apt-daily-upgrade.service`, three small steps: `dbus`, `libc6`, `wget` |
| 13:01:06 | log: `All upgrades installed` |
| 13:01:11 | log: `Found /var/run/reboot-required, rebooting`. journal: `The system will reboot now!` |
| 13:01:43 | the console shows the restart |
| 13:03:41 | Xray is `active` again, about two and a half minutes away in all |
| 13:04:03 | the console shows the login prompt |

- **Afterwards:** a new boot ID, `running`, no failed unit, fresh login 0, `0 upgraded, 0 newly installed`, `dpkg --audit` empty, nothing kept back, the changed check of step 10 quiet, no process killed for memory, swap in place and unused.
- **Status script:** `upgrade_run_age_days=0` (it was `unknown` before), `reboot_waiting_days=no`, `kernel_running` equal to `kernel_newest`, `xray_ActiveState=active`, `xray_NRestarts=0`, `xray_tls=1.065428 0 16`, `failed_units=` empty.
- **Firewall:** check `OK`, the rules have the same checksum as before the night and as on the first server.
- **Tunnel:** three requests 200, private address and `localhost` refused, a stranger sees the decoy.
- **needrestart and the daily run:** it restarted `ssh`, `chrony`, `systemd-journald`, `systemd-networkd`, `systemd-resolved` and `systemd-udevd`, and put `apt-daily-upgrade.service` itself on its list of deferred restarts. The daily run was started once. So the sentence of C2 that the daily update is safe holds on 26.04.
- In the journal `apt-daily-upgrade.service` ends with `code=killed, status=15/TERM` and `Failed with result 'signal'`, because its own restart stops it. This is normal (also in D5), and after the restart it is not a failed unit.

### Gaps

- The timers did not start the two services, I did. Both timers were `active` with a next date (21:05 and 06:04).
- A small night without a new kernel. D5 of note 30 has the large one.

## T40-8. The final text of the steps, in one go, on a second untouched server

### Takeaway

All fourteen steps went through in one go, without a stop and without a repair by hand: 33 minutes from the first login to the end, 24 of them for the steps themselves (emulated). The final text of the steps is proven on this release and image.

**Prediction.** With the changes from T40-1, T40-2 and T40-6 nothing stops the run. Right.

### Cited Findings

A second own overlay on the untouched image, first boot 12:12 UTC, steps 1 to 14 from 12:18 to 12:51 UTC. One script on the host, which stops at the first gate that fails. It did not stop. The text of the steps was the report with C1, C2, C3, C4, C6, C8 and C9, and with these changes:

| Step | Change against the report and the draft |
|---|---|
| 5 and 7 | `systemctl is-active <tool>-rollback.timer \|\| exit 1`: the block itself stops before the first change when the rollback is not armed. The draft leaves that to the reader of the output |
| 6 | `mkdir -p /etc/needrestart/conf.d` in front of the file of C2 |
| 10 | the loop of T40-2 |
| 12 | the loop that waits for port 443 (T40-6, d) in place of `sleep 3` |
| 13 | `Origins` added to the pattern of the last `grep` |
| 14, S | the two lines of T40-6, b |

| Step | First run | Clean run |
|---|---|---|
| 1 preflight | 4 s | 6 s |
| 3 cloud-init | 11 s | 15 s |
| 4 admin user, two keys | 4 s | 6 s |
| 5 SSH: the file, then the clean-up | 25 s | 32 s |
| 6 needrestart file, lists, apt | 76 s | 82 s |
| 6 `ufw unzip needrestart` as a unit | 142 s | 135 s |
| 7 firewall, check, cancel | 37 s | 37 s |
| 8 files, swap, kernel settings | 72 s | 69 s |
| 9 full upgrade as a unit | 532 s | 546 s |
| 10 boot image | 6 s | 6 s |
| 11 first restart, settled | 206 s | 221 s |
| 12 upload and Xray | 40 s | 48 s |
| 13 clean-up, leftovers | 8 s | 8 s |
| 14 last restart, settled | 229 s | 223 s |
| 14 status, firewall check | 30 s | 37 s |
| **Sum** | **24 min** | **24 min** |

(The sums leave out the logins between the steps, the pauses of step 5 and the lab's own parts.)

- **Gates.** A fresh login after steps 4, 5 (three times), 7, 9, 11 and 14: 0 each time. Root, `ubuntu` and a password in step 5: 255. Firewall check after steps 7, 11 and 14: `OK`. Both rollbacks `active` before the first change, both cancelled in time.
- **Units.** `<tool>-packages`: `2c1ac15d…` at the start and at the end. `<tool>-upgrade`: `90afa733…` at the start and at the end. Each `success`, 0, `NRestarts=0`, one start. In step 9 only `ssh.service` was restarted.
- **Step 10.** No output, 6 s, with the new kernel's boot image (28,252,480 bytes) and the old kernel without one.
- **Both restarts** ended with `running` and no failed unit, so `snapd.service` is not always slow enough to fail.
- **Step 12.** `port 443 listens after 3 s`.
- **The firewall rules are the same as on the first server**, line by line (table `filter`, IPv4 and IPv6, after steps 7, 11 and 14).
- **Status script at the end:** the same values as in T40-6. `xray_tls=1.120405 0 16`. Three requests through the tunnel 200, private address and `localhost` refused, a stranger sees the decoy.
- **Exit codes that are not 0 and are normal on a new server:** `systemctl stop` of a unit that does not exist 5, `systemctl reset-failed` of such a unit 1, `getent passwd` and `getent group` for a new name 2, `systemctl is-active ufw` before step 7 3, the `curl` of the TLS check 16 or 55 after a good handshake (the report names both).

### Gaps

- One clean run. The first run was the same up to step 9.

## Limits, and what was not reached

- Everything ran in emulated machines without hardware acceleration, on a host with three other testers. No time in this note is a time of a real server.
- A provider's own image of 26.04 can differ from Canonical's minimal image (default user, SSH files, apt sources, own firewall). The standard cloud image is the subject of tester 38.
- **Not tested here:** the firewall repair block with the missing line (C5), a restart that is refused while apt works (C7), both rollbacks firing for real, IPv6 from outside, 512 MB of memory, arm64. In this note both rollback timers were armed, were `active` before the first change, and were cancelled in time, in every run.
- The Xray part ran with a decoy, a client and a certificate inside the lab. The one `allow` rule for the decoy's address and the decoy's port 8443 are lab-only.
- The lab proxy needs one apt setting and `https://` sources, which a real server does not need.
