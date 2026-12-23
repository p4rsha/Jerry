# Lab 4, topic 39: the fourteen steps with all corrections, in one go on Ubuntu 24.04

**Status: finished, last saved 2026-12-23 13:04 UTC.**

**Image: `ubuntu-24.04-minimal-cloudimg-amd64.img` (Canonical's minimal cloud image, build of 2026-12-11, Ubuntu 24.04.5, kernel 6.8.0-155), untouched, own overlay. 1 GB of memory, 1 virtual processor (2 in T39-9), QEMU 8.2.2 without hardware acceleration, one machine at a time on a host with three other testers. All times are emulated. Date of all tests: 2026-12-23.**

The scripts were cut out of the report and of the draft addendum (`addendum-draft.md`, Part 1) by a program, word for word, with the placeholders filled in (`<admin>` is `keeper`, `<tool>` is `vps`). Added was only a trace that prints each command and its exit status. Files for which the report shows only the content were written the way rule N-120 asks for: temporary file in the same folder, then `mv`. Lab-only changes, never steps for a real server: a proxy line for apt, `https://` in the apt sources, the lab certificate, one `allow` rule in Xray's config, and a decoy site with a test client inside the guest.

## Summary for the report

**The corrected steps are proven on Ubuntu 24.04, with one more change: the check of step 10.** On the first untouched server every correction worked at its place, but the new 24.04 loop of C3 stopped the run with a false alarm. With that loop changed, a second untouched server went from the first login to the last check without a stop (T39-8). No lockout, no question, no failed unit.

What the addendum must say (all **lab-tested** on the 24.04 minimal image with 1 GB):

1. **C3, 24.04 loop: replace it by the loop in T39-3.** The draft's loop prints `missing: …` on every healthy server made from Canonical's minimal image, and it misses images that were cut off late. The new loop was quiet in all five looks. In the one-go run itself a simpler form of it stood at step 10.
2. **C1 is proven on 24.04** in three states: first run, healthy server, emptied rules. Login at once, check `OK`, the same 170 rules each time.
3. **C2 is proven on 24.04.** Each long job ran exactly once, also while `libc6` was replaced, and nothing was restarted that should not be. Add to the text: `mkdir -p /etc/needrestart/conf.d` first, because a minimal image lacks the folder, and write the file before the first long step.
4. **C4 works in the full order.** One side effect: after `systemctl restart xray` the first request of a client that was connected shortly before fails once. A test through the tunnel asks twice.
5. **C6, C7 and C9** ran as written. **C8** reads the right values, but not in the script's form `key=value`. Use the two lines in T39-6.
6. **The listener check of step 6 (N-046) gives false alarms**, even when nothing has changed. Use the form in T39-1.
7. **A second run** changes one backup file, `/etc/shadow-`.
8. **The unattended night** works on the server that the corrected order made: all updates in 12 small steps, its own restart after 24 minutes, everything clean afterwards (T39-9).

**What the author's two statements mean here**

- *Set up once, then forgotten.* Here a false alarm does the same harm as a fault: the tool stops, and nobody is there to judge it. Items 1 and 6 are such cases, so they are worth a fix although no server was damaged. None of the changes needs attention later.
- *The setup must not become a liability.* Two servers made from the same text, with the same admin keys, differ only in `machine-id`, the SSH host keys and Xray's keys (T39-8). All of these are made on the server. So whoever reads the public code learns how the server is built, but none of its secrets.

**Not reached:** the repair block of C5 (see note 37), the standard image in one go, a provider's own image, IPv6 from outside, arm64, a restart while an `apt-get` of the tool itself runs, GRUB's second try with a damaged boot image.

## Corrections to round 1

- Draft addendum (C3, the 24.04 loop) said: good = no output | Correct: a healthy minimal image prints `missing: /boot/initrd.img-<first kernel>`, because Canonical ships that kernel without a boot image. The loop in T39-3 is quiet there | Source: lab-tested, tests T39-1 and T39-3
- Draft addendum (C3, the 24.04 loop) said: an image of 10 MB or more is whole | Correct: an image cut off at 15 MB, or without its last byte, passes. Test the last, compressed part (T39-3) | Source: lab-tested, test T39-3 (and note 37)
- Report (step 6, row N-046) said: compare two `ss -Hltnu` lists, anything new stops the run | Correct: the comparison of whole lines gives a false alarm when `systemd-timesyncd` takes or leaves its random UDP port, and when a longer line goes away. Compare protocol and address only, look only for new lines, leave out that service (T39-1) | Source: lab-tested, tests T39-1 and T39-8
- Draft addendum (C2) said: the file is `/etc/needrestart/conf.d/50-<tool>.conf` | Correct: on a minimal image the folder does not exist before step 6. `mkdir -p` first. The package that comes later asks nothing and keeps the file | Source: lab-tested, test T39-1
- Draft addendum (C8) said: "three lines", and the sandbox line as a bare `grep` | Correct: the block holds two lines, the third new line of the script is the one with `apt-config` (row L2-6). The bare `grep` prints four lines with tab characters and without `=`, and an error when Xray is stopped. Use the forms in T39-6 | Source: lab-tested, test T39-6
- Draft addendum (C4) said nothing about running clients | Correct: the first request of a client that was connected in the last minutes fails once after the restart, the next one works | Source: lab-tested, test T39-4
- Report (step 13) said: the last line shows "both lists of origins" | Correct: the pattern `(Automatic|Allowed)` does not show the `Origins-Pattern` list that C9 adds. Write `(Automatic|Allowed|Origins)` | Source: lab-tested, test T39-1
- Report (step 9) said: count the packages that are left with `grep -c '^Inst'` | Correct: with 0 left the line ends with exit status 1. Read the number, not the status | Source: lab-tested, test T39-1
- Report (step 1, row 4.1) said: stop when the image has own firewall rules | Correct: on a second run the line prints `deny_rules=6`. These are ufw's own rules. Count only on a server without ufw's chains | Source: lab-tested, test T39-4 (the same on 26.04, note 40)

Confirmed, and not lab-tested on 24.04 before this round:

- C1: the new block of step 7 in three states (T39-1, T39-4, T39-5).
- C2 and N-067: named units with a limit, polled over SSH, the same invocation ID at the end, one run each (T39-2, T39-7, T39-8).
- C4: both lines, on a new server and over a running Xray (T39-1, T39-4).
- C6: `grep -s` prints nothing on a clean image. `pkill` 2 and `userdel` 6 on a second run mean "already done" (T39-1, T39-4).
- C7: `systemctl reboot` returns 0 on a server where apt is quiet, four restarts (T39-1, T39-8).
- C9: one update file with both lists of origins is read without an error (T39-1, T39-8).
- N-120: all files written as a temporary file and moved, on the first and on the second run (T39-1, T39-4).
- N-124, L2-4, L2-5: the full second run on 24.04. The reboot lines stay, no new Xray keys (T39-4).
- All blocks run in `bash` and in `sh` (dash) (T39-1, T39-4).
- 2.3 and 2.7 with the files of C2 and C9 in place: a whole unattended night with its own restart (T39-9).

## Checklist rows

Only rows whose proof, rating or text changes. All tests: Ubuntu 24.04 minimal image, 1 GB, emulated.

- N-068 | Before every restart of the setup: each boot image is whole. 24.04: the last, compressed part passes `zstd -tq`. A missing image counts only without `GRUB_FORCE_PARTUUID` | must, core, on all images | ongoing: each run | script | nothing (check) | lab-tested (T39-3): two late cuts found, no false alarm in five looks | on a minimal image the kernel starts without the image, so there the check guards the second try only
- NEW (C1) | Step 7 in the order: timer, `flush-all`, rules, enable, check | must, core | ongoing: each run | script | ufw's rule files | lab-tested (T39-1, T39-4, T39-5, T39-8) | also the repair for emptied rules
- 2.9 | needrestart restarts services after library updates, with the file that leaves the tool's own units alone | rec, core | once | built-in | folder and file `/etc/needrestart/conf.d/50-<tool>.conf` | lab-tested (T39-1, T39-7) | `mkdir -p` first, before the first long step
- N-067 | Long steps as a named unit | rec, ext, together with 2.9 | ongoing: each run | script | nothing (a transient unit) | lab-tested (T39-2, T39-7, T39-8): seven jobs, each ran once, one of them with a new `libc6` | one poll of four failed for a moment while `libc6` was replaced: ask again
- N-046 | Compare the listening ports before and after each package step, in the form of T39-1. Anything new stops the run | rec, ext | ongoing: each run | script | nothing (check) | lab-tested (T39-1, T39-8) | the old form gave a false alarm in a full run
- 8.3 | Install of Xray: new name first, then `mv -f` | must, core | once | script | program, unit, folder, user | lab-tested (T39-1, T39-4, T39-8) | C4, also over a running Xray
- 8.5 | Xray is always started again: `enable`, then `restart` | must, core | once | built-in | file `20-restart.conf` | lab-tested (T39-1, T39-4) | known clients fail once after a restart
- L2-6 | Two more lines in the status check: the process of Xray, the switch of the automatic reboot | rec, ext | ongoing: each run | script | nothing (check) | lab-tested (T39-6, T39-8), Xray running and stopped | in the form `key=value`
- N-124 | A second run changes nothing | must, core | ongoing: each run | script | nothing | lab-tested (T39-4), the full second run on 24.04 | one backup file differs, Xray is restarted
- L2-4, L2-5 | A second run keeps the reboot lines and Xray's keys | must, core | ongoing: each run | script | nothing (rule for the code) | lab-tested (T39-4), now also on 24.04 |
- N-120 | Write server files as a temporary file in the same folder, check, then `mv` | must, core | ongoing: each call | script | nothing (method) | lab-tested (T39-1, T39-4), first and second run on 24.04 |
- 4.1 | Stop when the image has own firewall rules | must, core | once | script | nothing (check) | lab-tested (T39-4): `deny_rules=6` on a second run | only on a server where ufw is not yet on
- 2.3, 2.7 | Automatic updates every day, automatic restart | must, core | once | built-in | file `52unattended-upgrades-local` | lab-tested (T39-9), with both lists of origins in the one file and the needrestart file of 2.9 | a second whole night on 24.04, clean

## T39-1. The whole corrected order in one go, first try

**Takeaway.** Every correction worked at its place, but the run did not go through in one go: the new 24.04 loop of C3 stopped it at step 10 with a false alarm. With a changed loop the rest ran without a repair.

11:06:03 to 11:33:42 UTC, one script that stops at the first failed gate. The scripts went to `bash -s` on stdin. **lab-tested**

| Step | As written (report plus draft)? | Emulated time |
|---|---|---|
| 1, 2 | yes. Missing in the image: `ufw iptables-save nft needrestart unzip`. No conffile changed by the image, no hold, `growpart` says `NOCHANGE` | 51 s |
| 3 | yes. `cloud-init status --wait` 0, `Valid schema` | 11 s |
| 4 | yes. Gate 0 | 2 s |
| 5 | yes, with C6. The four scans print nothing. Root, `ubuntu` and a password are refused with `Permission denied (publickey).`, without a pause between them, and the admin gets in right after. `pkill` 0, `userdel` 0 | 29 s |
| 6 | yes, with C2, as a unit. **The listener check gave a false alarm** (below) | 219 s |
| 7 | yes, with C1. Gate 0, firewall check `OK`, both port-25 rules there, rollback called off | 56 s |
| 8 | yes, with the one update file for all releases (C9). `findmnt --verify` 0 before and after, swap on | 68 s |
| 9 | yes, as a unit. 22 packages, 10 new ones, new kernel. `dpkg --audit` empty, 0 left | 434 s |
| 10 | **no: C3 stopped the run** with `missing: /boot/initrd.img-6.8.0-155-generic`. With a changed loop (the simpler form named in T39-3): no output, and the run went on | 2 s |
| 11 | yes. No line that ends in `block`, `systemctl reboot` 0, new boot ID after 131 s, new kernel, `running`, no failed unit, check `OK` | 135 s |
| 12 | yes, with both lines of C4. `verify` 0, `run -test` 0, `active`, `running`, `enabled`, one listener | 28 s |
| 13 | yes. Leftover check clean | 6 s |
| 14 | yes. Restart, status script, check `OK`, three requests through the tunnel 200, exposure `1.4 OK` | 162 s, status 20 s |

- SSH was closed 1 min 42 s after the start, the firewall was on and checked after 7 min 14 s.
- **What C2 leaves open:** when and how to write the file. On a minimal image `/etc/needrestart/conf.d` does not exist before step 6, so the code needs `mkdir -p` first. I wrote the file at the start of step 6, before the package. The package then came without a question, kept the file, and `perl -c` says `syntax OK`. One place is right for minimal and standard images.
- **The listener check of step 6 (N-046).** `ss -Hltnu` before and after, then `diff`: every line was printed as different, although nothing new listened. Two causes: `systemd-timesyncd` held a UDP socket on a random port while it waited for an answer about the time (`0.0.0.0:48490`), and `ss` changes the width of its columns when a longer line goes away. A tool that takes "any output" as "new listener" stops here. On the second run the same line was quiet. The form below was quiet in step 6 of the second machine, and it names a new listener (T39-8):

```sh
ss -Hltnup | awk '!/"systemd-timesyn/{print $1, $5}' | sort -u > /run/listen.before
# ... install ...
ss -Hltnup | awk '!/"systemd-timesyn/{print $1, $5}' | sort -u > /run/listen.after
comm -13 /run/listen.before /run/listen.after      # nothing = no new listener
```

- `grep -c '^Inst'` in step 9 prints `0` and ends with exit status 1 when all is well. The code must read the number.
- The last line of step 13 does not show the `Origins-Pattern` list that C9 adds: write `(Automatic|Allowed|Origins)`.

## T39-2. The long steps as named units, with the file of C2

**Takeaway.** Both jobs ran exactly once. Nothing was restarted that should not be.

`systemd-run --unit=<name> -p RemainAfterExit=yes -p RuntimeMaxSec=1h …`, as row N-067 says, asked every 20 seconds over SSH. **lab-tested**

| Unit | Job | Time | Invocation ID start and end | Runs in the journal | Restarted by needrestart |
|---|---|---|---|---|---|
| `vps-packages` | the whole block of step 6, as a script for `/bin/sh` | 201 s | the same | 1 | nothing (it is not yet installed when apt starts) |
| `vps-upgrade` | the one line of step 9, `env … apt-get … full-upgrade` | 425 s | the same | 1 | `ssh.service`. Put off: `unattended-upgrades.service` |

- One more service has a new start time after step 9, on both machines: `systemd-binfmt.service`, a job that runs once and ends. needrestart does not name it. Probably the update of Python started it (inference). Harmless.
- Lowest free memory during step 9: 638 MB. Swap was not touched.
- This week's updates hold no new `libc6`. So step 9 alone does not prove C2. T39-7 does.
- A unit does not get the `LC_ALL` of the call that starts it. No warning came of it.

## T39-3. The boot image check on a minimal image

**Takeaway.** On a minimal image the 24.04 loop of C3 calls a healthy server damaged, for as long as the first kernel is installed. It also does not see an image that was cut off late. The loop below cures both. It printed nothing on the healthy server and named every cut-off image.

**Why.** Canonical's minimal image starts its kernel without a boot image (`GRUB_FORCE_PARTUUID=…` in `/etc/default/grub.d/40-force-partuuid.cfg`). In `/boot` there is `vmlinuz-6.8.0-155-generic` and no `initrd.img` for it. The kernel that step 9 installs brings `initramfs-tools` along and gets an image (36.7 MB). The old kernel stays installed and never gets one. **lab-tested**

**The loop for the addendum.** The test of the last part comes from note 37, the first line and the condition for "missing" from topic 40. Here both ran together for the first time, on this image.

```sh
# Ubuntu 24.04, as root. Good = no output
bare=$(grep -hsE '^GRUB_FORCE_PARTUUID=.+' /etc/default/grub.d/*.cfg)      # a minimal image starts without a boot image, and its first kernel has none
for k in /boot/vmlinuz-*; do i="/boot/initrd.img-${k#/boot/vmlinuz-}"
  [ -e "$i" ] || { [ -n "$bare" ] || echo "missing: $i"; continue; }
  o=$(LC_ALL=C grep -aobP 'TRAILER!!!\x00+\K\x28\xb5\x2f\xfd' "$i" | head -n 1 | cut -d: -f1)
  [ -n "$o" ] && tail -c +$((o + 1)) "$i" | timeout 300 zstd -tq 2>/dev/null || echo "damaged: $i"
done
```

| State of the finished server | Loop of the draft | Loop above |
|---|---|---|
| healthy | `missing: …6.8.0-155-generic` | nothing (2 s) |
| newest image cut off at 15 MB | only the same false line | `damaged: …163…` |
| newest image, last byte missing | only the same false line | `damaged: …163…` |
| newest image gone | the false line, and `missing: …163…` | nothing |
| healthy again | `missing: …6.8.0-155-generic` | nothing |

- Before the upgrade (old kernel only, no image at all) the loop above also prints nothing, and the loop of the draft its false line. **lab-tested**
- **"Gone" is no fault on a minimal image.** The new kernel, too, started without its boot image: `panic=-1` on its command line, and the kernel freed 14,752 kB of boot data, which is exactly the size of `microcode.cpio`. GRUB takes the real image only for a second try, after a start without it has failed (`initrdfail` in `grub.cfg`). So on this image N-068 guards the second try only. On a standard image it guards every start. **lab-tested**, the second try only read in `grub.cfg`
- In the runs of T39-1 and T39-8, step 10 used a simpler form of mine (a missing image counts only for the newest kernel while it has not run yet, and the size limit of the draft). It printed nothing on the untouched image and before and after the restart, and named an image cut at 5 MB, an empty one and a missing one before the restart. It is blind for a late cut, so take the loop above. The loop above ran before the upgrade, after the last restart and after the night (T39-9), and not between step 9 and the first restart. It does not look at the running kernel, so the same result is likely there (inference).

## T39-4. What does a second run change?

**Takeaway.** One backup file, `/etc/shadow-`, and nothing else on the disk. Xray is restarted, and that is new.

All steps but the two restarts, 11:33:48 to 11:42:28 UTC (8 min 40 s). This time the scripts went to `sh -s` (dash) and not to `bash -s`: every block of the report and of the draft also works there. 2,489 lines compared before and after (checksums, owners and modes of all files in `/etc`, `/usr/local`, `/home`, `/root`, the state of all units). **lab-tested**

- Exit codes that mean "already done": `useradd` 9, `pkill` 2, `userdel` 6. `reset-failed` says `not loaded`. `cloud-init status --wait` 0 at once, `status: disabled`. ufw: `Skipping adding existing rule`. All logins 0, all refusals right.
- The three reboot lines stayed (rule L2-4), and no new Xray keys were made (rule L2-5).
- The look of step 1 now prints `deny_rules=6` (first run: `no-tool`). All six are ufw's own rules, one of them the rule against port 25. A tool that follows row 4.1 to the letter stops here. So this check belongs to a server where ufw is not on yet.
- In the kernel: the same 170 firewall rules. `flush-all` leaves empty tables `mangle` and `nat` behind until the next restart, so compare `iptables -S` and not `iptables-save`.
- Restarted: `systemd-journald` (step 8), `systemd-resolved` (step 7) and `xray` (step 12). Nothing else.
- Step 7 took 89 s, because ufw is on and starts the firewall again for each `ufw default`. The firewall was open for a part of that time.
- **The new `systemctl restart xray` has one visible effect.** The first request of a client that used the server in the last minutes failed after about 6 seconds. The next one worked. Repeated twice: `000 200 200` each time. A client that was started new: `200 200 200`. A likely reason (inference): the client keeps a ticket for fast reconnects for ten minutes (`600s` in the decryption value), and a restarted Xray does not know it. So a test through the tunnel after a restart must ask twice. The TLS check of row 9.20 is not touched by this.

## T39-5. The kernel's rules are emptied, then the new block of step 7

**Takeaway.** C1 works on Ubuntu 24.04 as on Debian 13. No lockout, and the same rules as before.

`iptables -P INPUT ACCEPT; iptables -F`, the same for `ip6tables`, on the finished server with ufw on. `ufw status` still said `active`, the firewall check printed ten `DIFFERENT` lines. Then the block of C1. **lab-tested**

- The block took 86 s, the fresh login after it 0 at the first try, check `OK`, rollback called off.
- The rules are the same as before the damage and the same as after the first run: 170 rules, IPv4 and IPv6, and the same `user.rules` files (checksum).

So the block of C1 has now run on 24.04 in three states: first run, healthy, emptied.

## T39-6. What the status script prints on the finished server

**Takeaway.** Every line is good. The new `mptcp_listeners` line prints 0. The sandbox line of C8 is right in what it reads, but not in the form that the script promises.

The script of step S with C8 ran with `sh -s` after the last restart, 20 s. All lines as wanted: `xray_tls=1.97 0 56`, both kernels `6.8.0-163-generic`, `support_days_left=889`, the policy `DROP` with ufw's six jumps in both families, `tcp/22` and `tcp/443` open, no failed unit, `cloud_init=off`. Lines that need a rule for the judge, all known: `upgrade_run_age_days=unknown` before the first daily run, `listen=udp/39470 systemd-timesyn` (random port). `ntp_synced=no` is an effect of the lab. **lab-tested**

The new lines print this:

```text
mptcp_listeners=0
Uid:	991	991	991	991
CapEff:	0000000000000400
NoNewPrivs:	1
Seccomp:	2
APT::Periodic::Update-Package-Lists "always";      (and six more lines of apt)
```

- **The form.** The report says that the script prints `key=value` lines, and that the tool keeps printable ASCII only. The four lines of C8 have no `=` and hold tab characters. A tool that drops the tabs reads `Uid:991991991991`.
- **Xray stopped:** the line prints an error, `grep: /proc/0/status: No such file or directory`.
- **Right after a start** it shows `Uid: 0 0 0 0`, all rights, `Seccomp: 0`. Four seconds later the right values. So the warning in C8 is right.

The same facts in the script's own form, tested with Xray running and stopped:

```sh
pid=$(systemctl show xray -p MainPID --value); p xray_process "$(grep -E '^(Uid|CapEff|NoNewPrivs|Seccomp):' "/proc/$pid/status" 2>/dev/null | tr -s '\t' ' ')"
p apt_switches "$(apt-config dump | sed -nE 's/^(APT::Periodic::[A-Za-z-]+|Unattended-Upgrade::Automatic-Reboot[A-Za-z-]*) "(.*)";$/\1 \2/p')"
# xray_process=Uid: 991 991 991 991;CapEff: 0000000000000400;NoNewPrivs: 1;Seccomp: 2       (stopped: xray_process=)
# apt_switches=APT::Periodic::Update-Package-Lists always;…;Unattended-Upgrade::Automatic-Reboot true;…
```

The draft calls C8 "three lines", but its block has two. The third new line of the script is the `apt-config` line of row L2-6. It worked too.

## T39-7. A new `libc6` while the tool works

**Takeaway.** The line of C2 does its work on Ubuntu 24.04. A unit without the tool's prefix was restarted, a unit with the prefix was not.

On the finished server: two idle units, `labctl` (control) and `vps-ctl` (with the tool's prefix), both `/bin/sleep`. Then `apt-get --reinstall install libc6` with `NEEDRESTART_MODE=a` as the unit `vps-libc`. **lab-tested**

| Unit | needrestart 3.6 said | Invocation ID |
|---|---|---|
| `labctl` | `systemctl restart … labctl.service …` | another one |
| `vps-ctl` | `Service restarts being deferred: … systemctl restart vps-ctl.service` | the same |
| `vps-libc` (the job) | not named at all | the same, 1 run |

- Also restarted: `ssh`, `systemd-journald`, `systemd-networkd`, `systemd-resolved`, `systemd-timesyncd`, `systemd-udevd`. Not restarted: `xray`, `dbus`, `systemd-logind`, `unattended-upgrades`. The fresh login right after it: 0.
- **Why the job itself is not even named.** Two things on Ubuntu protect it already: needrestart leaves out every process whose program is `/usr/bin/apt-get` (its list `$nrconf{blacklist}`, read on the server), and Ubuntu's package has a protection of its own for the unit that calls it (note 37). The control shows that any other unit is hit. The line of C2 costs nothing and covers every form of the job, so keep it.
- While `libc6` was replaced, one of four polls got `Failed to get properties: Message recipient disconnected from message bus without replying`. The next one worked. So "ask again and do not give up" (C2) holds on 24.04.

## T39-8. The final text in one go, on a second untouched server

**Takeaway.** With the changed check in step 10 the whole order ran from the first login to the last check without a stop and without a repair. The result is the same server: in `/etc`, `/usr/local`, `/home` and `/root` only its machine ID and its keys differ.

A new overlay of the untouched image, one script that stops at the first failed gate, 11:53:04 (first login) to 12:27:06 UTC: 34 minutes. The host was busier than in T39-1. Changed against the draft: the listener check (T39-1), the check of step 10, the last `grep` of step 13, and the two status lines of T39-6. **lab-tested**

| Step | Result | Time |
|---|---|---|
| 1 to 4 | as before | 107 s |
| 5 | all three refusals, the admin gets in after each, SSH closed 157 s after the first login | 50 s |
| 6 | unit `vps-packages`, same invocation ID. The changed listener check prints nothing | 257 s |
| 7 | gate 0, check `OK`, rollback called off. Firewall on and checked 9 min 30 s after the first login | 58 s |
| 8 | swap on | 98 s |
| 9 | unit `vps-upgrade`, 22 upgraded and 10 new packages, same invocation ID, lowest free memory 631 MB | 655 s |
| 10 | **no output** (the simpler form named in T39-3) | 5 s |
| 11 | new kernel, `running`, no failed unit, check `OK` | 226 s |
| 12 | one listener, exposure `1.4 OK`, three requests through the tunnel 200, `private` addresses and the server's own SSH closed through the tunnel | 35 s and the lab's own tests |
| 13 | leftover check clean | 6 s |
| 14 | restart, status script (17 s, every line in the form `key=value`), check `OK`, tunnel 200 200 200 | 258 s |

- **The two finished servers compared.** 2,489 lines each (checksums, owners and modes in `/etc`, `/usr/local`, `/home`, `/root`, the firewall rules, the state of all units). Different are only: `machine-id`, the SSH host keys, Xray's config with its keys, and three files of the lab. The 170 firewall rules are the same.
- **The listener check, form of the report and changed form.** I opened a TCP and a UDP port by hand and closed them again. The changed form named both new ones and said nothing when they went away. The form of the report printed 2 lines for them, 4 lines when they went away, and **2 lines although nothing had changed**, because `systemd-timesyncd` had taken another random port.

## T39-9. The unattended night on the server of the corrected order

**Takeaway.** It works as in test D5 of note 30. The server installed every update, restarted itself and came back clean. Nobody logged in.

The machine: a copy of the second server's disk from before step 9 (old packages, old kernel, firewall on), then steps 12 and 13. 2 virtual processors this time. I started `apt-daily.service` and `apt-daily-upgrade.service` once by hand and closed all connections. The next login came after the console had shown the login prompt again. **lab-tested**

| Time (UTC) | What |
|---|---|
| 12:34:00 | `apt-daily.service` starts, 4 min 31 s |
| 12:38:31 | `apt-daily-upgrade.service` starts by itself after it: 19 min, 12 small steps, `All upgrades installed`, `Found /var/run/reboot-required, rebooting` |
| 12:57:43 | restart. The login prompt is there 2 minutes later |

- **Afterwards:** new kernel, `running`, no failed unit, firewall check `OK`, the same 170 rules and rule files as on the server of T39-8, tunnel `200 200 200`, nothing left to upgrade, `kept-back` and `dpkg --audit` empty, `upgrade_run_age_days=0`. The loop of T39-3 prints nothing.
- Lowest free memory 522 MB, no swap used, nothing killed.
- **The one update file of C9.** The log names both lists: `o=Ubuntu,a=noble-updates` and `origin=Debian,codename=noble-updates`. The second one matches nothing on Ubuntu and does no harm.
- **needrestart during the night.** In at least ten of the twelve steps it named `apt-daily-upgrade.service` under `Service restarts being deferred`, and the journal shows one start of it. So the daily update does not restart itself.
- As in D5, the restart ends the update service with `Failed with result 'signal'` in the old journal. After the restart it is not on the list of failed units.
- Not shown: the timers did not start the services, I did. Both timers were `active` with a next date.
