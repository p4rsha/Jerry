# LAB 3, topic 35: the kernel update on Ubuntu with little memory

Tester 35, 2026-12-23, 07:15 to about 11:05 UTC. **Images:** the official Ubuntu 26.04.1 standard cloud image (build 20261212, kernel 7.0.0-48, update to 7.0.0-56) and the 24.04.5 standard image of December 2026 (kernel 6.8.0-155, update to 6.8.0-163). Booted virtual machines, QEMU 8.2.2 without hardware virtualisation, one processor unless stated. All times are emulated and far longer than on a real server. Each run was done once unless stated.

## Summary for the report

**1. The swap file is the cure, and it is enough alone.** 26.04 with 512 MB and 100 MB more in use:

| Cure | Boot image | The whole daily update |
|---|---|---|
| none (second lab round) | none | machine frozen |
| swap file | whole | finished, exit 0 |
| dracut line | whole | **stuck** in the next program, `apt-check`, for more than 13 minutes |
| both | whole | finished, exit 0 |

The dracut line cuts the peak of `zstd` from 158 to 17 MB, but other programs of the update need memory too. Swap in use: at most 195 MB. With nothing else in use the line alone was enough.

**2. The fault exists on a booted server.** Without a cure and with 200 MB more in use the kernel killed the updater, then `zstd`. `dracut` still reported success, the new boot image had **0 bytes**, and the restart flag was set. It was not silent: the unit failed and `dpkg --audit` named the kernel. Step 10 found the image.

**3. More often the small server freezes.** Without swap, short memory froze the machine on both releases.

**4. 24.04 with 512 MB.** Building the image needs next to nothing (`zstd` 14 MB). Idle: whole, 173 MB to spare. With 200 MB more in use and no swap: image written, then the machine froze. With swap: finished. So 24.04 needs no dracut-like line, but it needs the swap file just as much.

**5. A restart during the daily update on 24.04 does not cut dpkg off.** `systemctl reboot` returned 0, the shutdown waited six minutes until the update was finished, and the server came back with the new kernel. `apt-get` started by hand was not tested.

**6. The other parts of package A on 24.04 behave like 26.04** (1 GB): a cut-off boot image stops the server for good, a swap line glued to the line of `/` makes `/` read-only, `kernel.panic = 10` brings the server back after a crash, and all sysctl values are active after a boot.

**What to change in the report**
- 5.1 (swap): keep "must up to 1 GB", now lab-tested as the cure. Check it with `swapon --show` before the first upgrade.
- N-052 (dracut line): "rec" everywhere. Still write it always.
- Q12 and 0.5: the hard reason against 26.04 on 512 MB is gone **if swap is on**. 1 GB stays the honest recommendation. 512 MB without swap is wrong on 24.04 too.
- Step 10: use the loop form on 24.04 too, because `find` says nothing about a missing image.

**The author's two statements.** Swap and the dracut line work without attention and give an attacker nothing.

## Corrections to round 1

Corrections to the report and to round-2 notes:

- Report (N-052) said: must on standard images below 1 GB | Correct: with the swap file it is not needed, and without swap it is not enough. "rec" fits better | Source: lab-tested, test A1 runs 4, 5b, 2
- Report (0.5, Q12) said: 512 MB only with 24.04 | Correct: 512 MB survived the kernel update on both releases with swap, and froze on both without swap when more memory was in use | Source: lab-tested, test A1 on 26.04 and 24.04
- Report (line 1801) said: 24.04 "packs its boot image lightly and fails loudly" | Correct: the first half is right. With little memory and no swap the booted 24.04 did not fail loudly, it froze after a finished image | Source: lab-tested, test A1 on 24.04
- Report (N-069) said: "24.04 would cut dpkg off" | Correct for the daily update: no, the shutdown waits for it (limit 30 minutes). For `apt-get` started by the tool: still open | Source: lab-tested, test A7
- Report (step 10, 24.04 form) said: no output means good | Correct but not complete: `find -size -10M` cannot name an image that is missing | Source: read in the command; not seen in a run
- Report (line 1431) said: a cut-off image comes with exit code 0 from every tool | Correct: from `dracut`, yes. When the updater is killed as well, the unit fails and the package stays half configured | Source: lab-tested, test A1 run 3e
- Round 2 (18-long-term-failure-modes.md, table at line 210) said: exit 0, state `ii`, flag set | Correct on a booted machine in one run: exit 1, state `iF`, flag set, image 0 bytes | Source: lab-tested, test A1 run 3e
- Round 2 (04-system-basics.md:199-204) said: swap prevents the cut-off image "plausibly", and the order is "the dracut line first, swap second" | Correct: swap prevents it, and swap comes first | Source: lab-tested, test A1 runs 4 and 5b

Confirmed, not lab-tested before:

- Step 8, swap block: works word for word on 26.04 and 24.04 with 512 MB, also while an update is running
- Step 8, dracut line: gives `zstd -1`, a whole image, and a server that starts (26.04, standard image)
- Step 8 intro: a cut-off image that `dracut` reports as success exists on a booted machine
- Step 10: `zstd -tq` found the damaged image of these tests and passed every whole one. On 24.04 it calls healthy images damaged, so it must not be used there as it is
- N-052, Debian column and 24.04: no such line is needed on 24.04
- Step 8 intro (a cut-off image kills the server) and the 24.04 check of step 10: also on 24.04, image cut to 500 kB (A2a)
- N-051: also on 24.04. `findmnt --verify` returned 1 after the glued line (139 on 26.04) (A4)
- 9.24a, 6.1, N-060, 6.3: active after a real boot of the 24.04 standard image, and the restart after a crash (A5, A6)

## Checklist rows

0.5 | Release and memory: 1 GB recommended for both. 512 MB only with the swap file switched on, then both releases work | must | once | human | value: the release | lab-tested (A1, 512 MB, one processor) | Was: 512 MB only with 24.04. The author decides (Q12).
5.1 | Swap of 1 GB before the first upgrade, checked with `swapon --show` | must up to 1 GB of memory, rec with 2 GB | once | built-in | file `/swapfile`, one line in `/etc/fstab` | lab-tested (A1, both releases) | The one measure that is needed and enough. Without it the machine froze on both releases.
N-052 | Dracut line `compress_level_zstd="1"` on every 26.04 | rec (was must below 1 GB) | once | built-in | file `/etc/dracut.conf.d/90-low-memory.conf` | lab-tested (A1 runs 5, 5b, 2; restart) | Peak of `zstd` 17 instead of 158 MB. Not enough alone.
N-068 | Every boot image is there and whole. 26.04: `zstd -tq`. 24.04: exists, and not below 10 MB | must | ongoing | script | nothing (check) | lab-tested: a real damaged image found on 26.04 | Loop over `/boot/vmlinuz-*` on both releases, so that a missing image is named.
N-069 | No `block` line in `systemd-inhibit --list` before a restart | must | ongoing | script | nothing (check) | lab-tested on 24.04 (A7) | The list shows the block on 24.04, the restart is not refused, but the shutdown waits for the daily update.
L2-7 | Kernel hook that checks the image | opt, off | once | built-in | one hook file | premise lab-tested, the hook itself not | After a killed `zstd` the later hooks do run and set the restart flag. With swap on it is not needed.
N-051 | Safe edit of `/etc/fstab` | must | once | script | rule for the edit | lab-tested on 24.04 too (A4) | Test for "not 0", not for one number: 1 on 24.04, 139 on 26.04. A line for a missing swap file passes with 0, so the final check needs `swapon --show`.
9.24a | `kernel.panic = 10` | rec | once | built-in | line in the sysctl file | lab-tested on 24.04 too (A6) | Back by itself after a crash.
6.3 | Larger connection table | rec up to 1 GB | once | built-in | file `/etc/modprobe.d/<tool>.conf` | lab-tested on 24.04 too (A5) | `sysctl -w net.netfilter.nf_conntrack_max=65536` fails with exit 1 while the firewall has never been on. In the report's order it is on already (step 7).

## Tests: overview

| Test | State |
|---|---|
| A1 on 26.04, runs 4, 5, 5b, 2 (swap, dracut line, both) | done |
| A1 on 26.04, controls without a cure, 150 and 200 MB more in use | done: updater killed and frozen; `zstd` killed, image 0 bytes |
| A1 on 24.04, 512 MB, idle, and 200 MB more in use without and with swap | done |
| A7 on 24.04, restart during the daily update | done: the shutdown waits |
| A2a, A4 (both parts), A5 (first part), A6 on 24.04 | done |
| A1 on 24.04 with 1 GB, A7 with `apt-get`, A2b, A3, A8, second part of A5 | not reached |

## A1 on Ubuntu 26.04: the daily kernel update with 512 MB

### Method

- Machine: Ubuntu 26.04.1 standard image (build 20261212), everything installed except the kernel, running 7.0.0-48, update to 7.0.0-56 waiting. 512 MB of memory (`MemTotal` 452 MB), 1 processor. Start point: my own copy of the disk that the second lab round kept (`k512.qcow2`), saved state `predracut`: the real `apt-daily-upgrade.service` has unpacked the new kernel and is about to build the boot image. Restoring this state brings back memory and disk exactly, so all runs are equal up to that moment.
- Then the setting of the run was written, word for word from step 8 of the report: the swap block, or the dracut line, or both.
- For runs 5b, 2, 3c, 3d and 3e the machine was saved once more, right before `dracut` starts `3cpio` and `zstd`, and the setting was applied there. That state was made with the dracut line. For the control runs a lab wrapper put back the one word that the line changes (`#cpio: zstd -15` instead of `-1` in the list for `3cpio`). Run 4 had its swap from the unpacking on.
- 100 MB of random data in a tmpfs stand for other programs (Xray with users, open sessions). Without swap such pages cannot be moved anywhere. In the second lab round this load froze the machine without a cure.
- A small script (bash builtins only) wrote memory, swap, and the size of `zstd` every two seconds.
- After the end: the check of step 10 of the report, word for word, `dpkg --audit`, the restart flag, the kernel's log.

### Findings

| Run | Setting | More memory in use | Boot image | Unit | Lowest available memory while the image was built | Swap in use at the peak | `zstd` at its peak |
|---|---|---|---|---|---|---|---|
| 3 (second lab round) | nothing | nothing | whole, 43,901,825 bytes | exit 0 | 66 MB | no swap | 148 MB |
| 5 | dracut line only | nothing | **whole**, 48,992,763 bytes | exit 0, "All upgrades installed" | **210 MB** | no swap | (not sampled) |
| 4 | swap only | 100 MB | **whole**, 43,901,828 bytes | exit 0, "All upgrades installed" | 121 MB | 183 MB | 158 MB |
| 5b | dracut line only | 100 MB | **whole**, 48,992,109 bytes, but then the update got stuck in the next program (`apt-check`) for more than 13 minutes | no end within 15 minutes | about 110 MB (74 MB later, in `apt-check`) | no swap | under 20 MB |
| 2 | both | 100 MB | **whole**, 48,992,109 bytes | exit 0, "All upgrades installed" | 110 MB | 183 MB | 17 MB |
| 3c | nothing (control) | 150 MB | not finished: the kernel killed the updater, then the machine froze | exit 1, one minute after `zstd` began | not measured, no login possible | no swap | 75 MB when the updater was killed |
| 3d, 3e | nothing (control, two tries) | 200 MB | **damaged: 0 bytes** (3e). In 3d the machine froze before the image could be read | exit 1, `Result=oom-kill` | not measured | no swap | killed at 72 and 75 MB |

- Run 2 (08:43 to 08:48 UTC): from the start of `zstd` to the end of the unit 170 s. `zstd` needed about 25 s for the image, `apt-check` about 25 s. Nothing killed, `dpkg --audit` empty, restart flag set. systemd: "219.5M memory peak, 76.3M memory swap peak".
- Run 5b (08:25 to 08:43 UTC): `zstd` was done after less than half a minute and the update went on to the boot menu. Then `/usr/lib/update-notifier/apt-check` (the count for the login message, dpkg starts it after each run) found no room: 74 to 88 MB "available" are the program code of all running programs, and the kernel threw it out and read it again without an end. 41 GB were read from the disk in 15 minutes (50 MB per second), nothing was killed. The look script did not get through over SSH within 100 seconds.
- Run 5 (07:48 to 08:15 UTC): `zstd -tq` exit 0 for both images (5 s), nothing killed, `dpkg --audit` empty, restart flag set. Then `systemctl reboot`: a new boot ID after 336 s, `uname -r` = 7.0.0-56-generic, `/` is `rw`. So the image that the dracut line makes also starts the server.
- Run 4 (07:18 to 07:45 UTC): `zstd -tq` exit 0 for both images (9 s), nothing in the kernel's log about killed programs, `dpkg --audit` empty, restart flag set. The unit itself had at most 86 MB in swap (systemd: "229.7M memory peak, 86.2M memory swap peak"). The kernel moved the 100 MB of the test load and the two waiting `unattended-upgrade` processes (55 and 48 MB, then 10 and 3 MB) to swap before `zstd` started.
- Writing the image took 331 s with level 15 (run 4).
- Run 3c (08:49 to 08:58 UTC), the control without a cure: 63 MB were available when `zstd` began. 60 seconds later the kernel's memory killer took both `unattended-upgrade` processes, not `zstd`:
```
Out of memory: Killed process 2778 (unattended-upgr) total-vm:311992kB, anon-rss:56440kB, ...
Out of memory: Killed process 2862 (unattended-upgr) total-vm:313704kB, anon-rss:56808kB, ...
```
  `apt-daily-upgrade.service` ended with exit code 1. `dracut` and `zstd` went on. After that no SSH login worked for the next six minutes ("Connection timed out during banner exchange"), 27 MB per second were read from the disk and nothing was written. I stopped the machine. So the state of the boot image after it is not known.

- Run 5b, repeated at 10:04 UTC to look at the image at once: `zstd -tq` exit 0, 48,992,109 bytes, 30 seconds after the start.
- **Runs 3d and 3e (10:05 to 10:27 UTC): the fault itself, for the first time on a booted machine.** 200 MB more in use, no cure. The kernel killed both `unattended-upgrade` processes while I was still adding the load, before `zstd` had started, then `apport`, and then `zstd`. In 3d no login worked for more than five minutes after that. In 3e a lab script freed the extra 200 MB as soon as `zstd` was gone, so that the result could be read:
```
Out of memory: Killed process 8354 (zstd) total-vm:294540kB, anon-rss:75028kB, ...
-rw------- 1 root root        0 initrd.img-7.0.0-56-generic
/run/reboot-required exists
iF  linux-image-7.0.0-56-generic        (dpkg --audit: "only half configured")
apt-daily-upgrade.service: ActiveState=failed Result=oom-kill
step 10, 26.04 form:  damaged: /boot/initrd.img-7.0.0-56-generic
```
  `dracut` reported success: the kernel hooks after it ran, and the one that sets the restart flag had set it. But the fault was **not silent** here: the unit failed and the package was left half configured, most likely because the updater had been killed too (inference). Topic 18 saw exit code 0 and state `ii` in its laboratory, where only `zstd` was killed.

### Gaps
- The cures were tested with 100 MB more in use, not with 200 MB, so the limit of the swap file on 26.04 is not known. On 24.04 it held with 200 MB.
- Runs 3c, 3d and 3e had the compression level put back by the lab wrapper (see the method). A silent cut-off image (exit 0, state `ii`) has still not been seen on a booted machine.

### Checked beside the tests
- No fix is on the way in the archive. On 2026-12-23 every pocket of 26.04, also `-proposed`, still has `3cpio` 0.14.0. The next `dracut` in `-proposed` (110-11ubuntu0.2) changes nothing about `zstd` or memory (**verified**: package indexes on `archive.ubuntu.com`, [changelog](https://changelogs.ubuntu.com/changelogs/pool/main/d/dracut/dracut_110-11ubuntu0.2/changelog)).

## A1 on Ubuntu 24.04: the same questions with initramfs-tools

### Method
- Machine: Ubuntu 24.04.5 standard image, everything installed except the kernel, running 6.8.0-155, update to 6.8.0-163 waiting, its packages already downloaded. 1 processor. I made this state from the start disk `n-std-0`: full upgrade, then the metapackages back to 6.8.0-155 and the new kernel purged.
- The report's update file, then the real `apt-daily-upgrade.service`. A lab hook that sorts before `initramfs-tools` stopped the run right before the boot image is built, and the machine was saved there. Each run started from that state.

### Findings

| Setting | More memory in use | Boot image | Unit | Lowest available memory while the image was built | Lowest available memory in the whole run | `zstd` at its peak |
|---|---|---|---|---|---|---|
| nothing | nothing | **whole**, 31,095,473 bytes | exit 0, "All upgrades installed" | 225 MB | 173 MB | 13 MB |
| nothing | 200 MB | written in full size, 31,095,461 bytes, then the machine froze | no end within 7 minutes, no login within 100 s | 25 MB | not measured | not sampled |
| swap | 200 MB | **whole** (size; 24.04 check prints nothing), 31,095,484 bytes | exit 0, "All upgrades installed" | 207 MB, 184 MB in swap | 87 MB, at most 238 MB in swap | 14 MB |

- 512 MB (`MemTotal` 457 MB), idle before the update: 139 MB used, 317 MB available.
- 24.04 compresses only the small last part of the image, with `zstd -1`. That took 3 seconds. Collecting the files took five minutes on the emulated machine and needs next to no memory. The largest program of the whole update is `unattended-upgrade` itself (two processes with 146 and 127 MB, most of it shared).
- After the run: restart flag set, `dpkg --audit` empty, nothing killed. The 24.04 form of the check of step 10 printed nothing (right). The 26.04 form called both healthy images "damaged" (false alarm, as the report says).

### Inferences and gaps
- 1 GB on 24.04 was not run on the standard image. With 512 MB and nothing else in use 173 MB were to spare, so 1 GB is far from the edge. The full run on the minimal image with 1 GB had at least 531 MB available (note 30, line 207).
- The state of the disk after the frozen run was not read. "Whole" there rests on the size that a lab hook wrote right after the build.

## A7 on Ubuntu 24.04: a restart while the daily update builds the boot image

### Takeaway
The restart is accepted at once, but the server first finishes the update. Nothing was cut off.

### Findings
**lab-tested**, 512 MB, no swap, 10:27 to 10:39 UTC. The real `apt-daily-upgrade.service` was building the image (`initrd.img-6.8.0-163-generic.new`, 0 bytes) when I asked:
```
# systemd-inhibit --list --no-legend
APT                          0 root 1520 unattended-upgr shutdown APT is installing or removing packages  block
Unattended Upgrades Shutdown 0 root 753  unattended-upgr shutdown Stop ongoing upgrades or perform ...    delay
# systemctl reboot; echo $?
0
```
- Console: `Job unattended-upgrades.service/stop running (6min 9s / 30min 1s)`, then `Reached target reboot.target`.
- Afterwards: kernel 6.8.0-163, new boot ID, image 31,095,453 bytes, `dpkg --audit` empty, no entry in `/var/lib/dpkg/updates`, all kernel packages `ii`.
- Reason: `unattended-upgrades.service` has `TimeoutStopSec=1800` and its stop waits for a running update (**verified** in the unit file). It knows only the daily update, not an `apt-get` started by somebody else.
- SSH was gone for eleven minutes here. A tool that waits ten minutes for the server (step 11) could give up too early, so the question before the restart stays a must.
- Prediction of the plan ("24.04 restarts in the middle"): wrong for the daily update.

### Gaps
- `apt-get` started by the tool, and topic 3's repair file after it: not reached. Test B6 showed the repair with an interrupted dpkg run.

## A2a, A4, A5, A6 on Ubuntu 24.04

### Takeaway
24.04 behaves like 26.04 in all four tests.

### Findings
**lab-tested**, start disk `n-std-1` (24.04.5 standard, kernel 6.8.0-163, `MemTotal` 983,168 kB), 2 processors, 10:39 to 10:51 UTC. The swap block, the sysctl file and the line for the connection table came word for word from step 8, then ufw was switched on.

| Test | What I did | Result |
|---|---|---|
| A5 | restart, values read back | `bbr` (also on the SSH connection), `tcp_mtu_probing` 1, `mptcp.enabled` 0, `kernel.panic` 10, connection table 65,536 with 8,192 buckets. No file for modules |
| A6 | `echo c > /proc/sysrq-trigger` with `kernel.panic = 10` | back by itself, SSH after about two minutes, new boot ID |
| A4, glued line | line of `/` last and without a line end, then `echo '/swapfile none swap sw 0 0' >> /etc/fstab` | `findmnt --verify` 0 before, **1 after**. After the restart `/` is `ro`, `touch` fails, `systemd-remount-fs` reports `Result=success`. Failed units: `dmesg`, `sysstat`, `unattended-upgrades` |
| A4, repair | `mount -o remount,rw /`, then the good file back | exit 0, works. This also proves topic 4's repair |
| A4, swap file gone | file renamed, line kept, restart | SSH works, `/` is `rw`, state `degraded`, failed unit `swapfile.swap`. `findmnt --verify` returned **0** with only a warning |
| A2a | `truncate -s 500k` on the image of the running kernel, restart | `Kernel panic - not syncing: VFS: Unable to mount root fs on unknown-block(0,0)`. No restart in the following minute. The 24.04 check had named the image before |

- The crash of A6 happened in the same restart in which A4's glued line took effect.
- In A2a `kernel.panic = 10` was in the sysctl file and did not help, as the report says.

### Gaps
- A2a was watched for one minute only, not six. `kernel.panic = 0` was not repeated on 24.04.

## How to tell a whole boot image from a cut-off one on 24.04

**lab-tested** with copies of the image of 6.8.0-155 (30,736,325 bytes), `zstd` 1.5.5, `initramfs-tools-core` 0.142ubuntu25.8:

| File | `find -size -10M` | `zstd -tq` | `lsinitramfs` |
|---|---|---|---|
| whole | not found (good) | **exit 1, "unsupported format"** | no end within 300 s |
| 0 bytes | found | exit 1 "unexpected end of file" | exit 2 "premature end of archive" |
| cut at 500 kB | found | exit 1 "unsupported format" | exit 2 "premature end of file", 77 s |

- `lsinitramfs` reads the first, uncompressed part of the image entry by entry with small programs (`dd`, `grep`). On the emulated machine that took more than five minutes for a healthy image, so it is no quick check.
- The other cut sizes, and a quicker check that reads only the `zstd` part, were not reached. 24.04 writes to a `.new` file and renames it only after success (**verified**, `/usr/sbin/update-initramfs`), so a shortage of memory leads to a missing image, not to a cut-off one (inference).

## Not reached

1. `update-initramfs -u -k <version>` as the repair of a damaged image (step 10), and what the next daily update makes of the half configured kernel of run 3e.
2. A7 on 24.04 with `apt-get` started by hand.
3. The kernel hook and `GRUB_RECORDFAIL_TIMEOUT` (L2-7), the fallback to the older kernel (N-064), A3, A8.
4. The copy of a deleted sysctl file in the boot image of 26.04 (N-061).
5. 24.04 with 1 GB on the standard image. Two processors with 512 MB on either release.
6. The first full upgrade (step 9) with 512 MB. These tests had only the kernel waiting.
