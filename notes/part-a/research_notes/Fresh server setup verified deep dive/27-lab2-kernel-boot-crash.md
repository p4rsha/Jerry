# LAB 2, package A: kernel update, boot image, swap, sysctl at boot, crash, reboot during apt

Tester A of the second lab round, 2026-12-22 21:05 to 2026-12-23 01:26 UTC. The limit for new tests was 00:50. Four runs began after it: a repeat of A4, A5 and the first half of A6 whose first try was lost to a dropped connection (00:52), the second half of A6 (01:07), a repeat of the image check (01:08), and the control machine for the image loop, the lock question and the GRUB menu (01:19). Plan: `25-contradictions-and-live-test-plan.md`, sections 3.1 to 3.4. All results come from booted virtual machines (QEMU 8.2.2, no hardware virtualisation, 1 processor each). Up to eleven machines shared four cores, so all times are far longer than on a real server and are given only where they matter.

## Summary for the report

**1. A cut-off boot image kills the server. Seen on a booted Ubuntu 26.04 (A2a).** The kernel stops after three seconds: "Unable to mount root fs". It stays dead, a reset repeats it, and the boot menu did not open in four tries. What is left is a rescue system or a new server.

**2. But the daily update did not write such an image on an idle server (A1).** One processor, nothing changed, one run each:

| Memory | Boot image | Lowest available memory |
|---|---|---|
| 1024 MB | whole | 568 MB |
| 512 MB | whole | 66 MB |

Topic 18's inference that 512 MB always ends in a cut-off image is wrong for an idle server. Its laboratory was stricter than a real machine.

**3. 512 MB is still too small.** With 100 MB more in use, the same update froze the machine. I stopped it after 40 minutes: no SSH, only disk reads. One run, on an overloaded host.

**4. Not seen on a booted machine:** a cut-off image that is reported as success. The evidence is still topic 18's laboratory, and a public bug report that shows the result. **Not reached:** the runs with swap, with the dracut line, and with both.

**Ratings**

- *Dracut line:* must below 1 GB, recommended from 1 GB on. Write it on every 26.04: one line, no cost, and the damage would be total.
- *Swap, 1 GB:* stays a must up to 1 GB.
- *Image check before a restart:* must. On 26.04 `zstd -tq /boot/initrd.img-<version>`, exit 0 means whole. The size check misses late cuts. `lsinitramfs` and `3cpio` never end on a cut-off image.
- *Smallest server (Q12):* 1 GB for 26.04, as proposed.
- *`kernel.panic = 10`:* recommended. After a crash the server comes back by itself, with 0 it stays dead (A6). No help against point 1.
- *Sysctl file:* active after a real boot: BBR without a modules file, MPTCP off, 65,536 connections, SSH fine (A5).
- *Restart while apt works, 26.04:* refused, exit 1. The delayed form returns 0 and hides it. So wait for apt, restart, compare the boot ID (A7).
- *Swap line glued to the root line:* the root file system stays read-only, and the responsible unit reports success (A4). `findmnt --verify` finds it before the restart.

**The author's two statements.** Nothing here helps an attacker who reads the code. The dracut line, swap and `kernel.panic` work without attention. The image check covers only restarts that the tool triggers. For the automatic ones there is an idea, a small kernel hook, not tested.

**Not reached:** A2b, A3, A8, everything on 24.04, the missing swap file, the deleted sysctl file. The fallback to the older kernel (Q14) stays off.

## Corrections to round 1

No new error in round 1 itself. Corrections to round-2 notes:

- Round 2 (18-long-term-failure-modes.md:196) said: with 200 to 400 MB of free memory every run wrote a damaged image, "and a server with 512 MB never has more than that (inference)" | Correct: an idle 26.04 with 512 MB and one processor wrote a whole image, with 66 MB to spare. The free memory in topic 18 was a limit for the whole run, which is stricter than a real machine | Source: lab-tested, test A1 run 3
- Round 2 (18-long-term-failure-modes.md:239) said: the cloud images use about 300 MB when idle, a 1 GB machine has about 600 MB for the update | Correct: about 165 MB used, 790 MB available on a machine with 1024 MB | Source: lab-tested, test A1 run 1
- Round 2 (04-system-basics.md:110) said: a kernel update on 26.04 has a reserve of 100 to 200 MB with 1 GB, and none with 512 MB | Correct: 568 MB and 66 MB, one processor, no Xray | Source: lab-tested, test A1 runs 1 and 3
- Round 2 (04-system-basics.md:199) said: at the moment of danger 730 to 820 MB are in memory | Correct: about 390 MB on the 1024 MB machine (955 MB in total, 568 MB available) | Source: lab-tested, test A1 run 1
- Round 2 (18-long-term-failure-modes.md:234) said: check the image with `find /boot -name 'initrd.img-*' -size -10M` | Correct but not complete: it misses an image that was cut at 20 MB. On 26.04 `zstd -tq <image>` finds every cut | Source: lab-tested, image check below
- Round 2 (25-contradictions-and-live-test-plan.md:512) predicted for run 3: cut off, exit 0, then a kernel panic | Correct: whole | Source: lab-tested, test A1 run 3
- Round 2 (25-contradictions-and-live-test-plan.md:530) predicted for the glued line: "no unit failed" | Correct on the 26.04 standard image: `systemd-networkd-persistent-storage.service` and `sysstat.service` fail, the state is `degraded`. The unit that should make the disk writable reports success | Source: lab-tested, test A4

Confirmed by test on a booted machine:

- 18:221-222 and 25:520: a cut-off boot image ends in "Unable to mount root fs" and the server stays dead (A2a)
- 18:220: `zstd -15` with one processor takes about 150 MB (157 MB there, 148 MB here, A1)
- 06:43, 06:73, 25:270 (R12): one sysctl line is enough for BBR, no modules file, no `fq` (A5)
- 06:119-123: `options nf_conntrack hashsize=8192` gives 65,536 connections and 8,192 buckets on a 1 GB machine (A5)
- 06:378-384: the redirect lines with `*` reach the real network card on 26.04 (A5)
- 06:156-161: a boot image built on the server contains the files of `/etc/sysctl.d` (A5)
- 24:749: SSH through `ssh.socket` works on a booted server with MPTCP off (A5)
- 25:273 (R13): `kernel.panic = 10` brings the server back after a crash, 0 does not (A6)
- 20:1214 and 20:1229: 26.04 refuses a restart while apt works, and the delayed form of 15:556 hides it (A7)
- 04:151 and 04:613: the glued line leaves the root file system read-only, and `systemd-remount-fs` reports success (A4)

## Checklist rows

0.5 | Smallest server: 1 GB for Ubuntu 26.04 | must | once | human | nothing | lab-tested | With 512 MB the kernel update has 66 MB to spare when nothing else runs, and with 100 MB more in use the machine froze. The default of Q12 stands.
NEW | Dracut line `compress_level_zstd="1"` on every 26.04, before the first upgrade | must below 1 GB, rec from 1 GB | once | built-in | file `/etc/dracut.conf.d/90-low-memory.conf` | damage of a cut-off image lab-tested, the line itself not yet on a booted machine | Was must on the standard image. Write it always, it costs nothing.
NEW | Every boot image is whole before a restart | must | once | script | command: `zstd -tq /boot/initrd.img-<version>`, exit 0 (26.04, as root) | lab-tested | Replaces the size check on 26.04. A cut-off image kills the server for good. On 24.04 keep the size check.
5.1 | Swap, 1 GB | must up to 1 GB of memory, rec with 2 GB | once | built-in | file `/swapfile` and a line in `/etc/fstab` | lab-tested, its effect on the kernel update not reached | Without swap a full memory froze the machine for at least 40 minutes instead of ending one program (one run).
5.1 | Root file system is writable after the restart | must | once | script | command: `findmnt -no OPTIONS /` begins with `rw` | lab-tested | Part of the final check. No unit names this fault.
5.1 | `findmnt --verify` before and after the change of `/etc/fstab` | must | once | script | command | lab-tested | Exit 0 before, 139 after a glued line on 26.04. Then restore the file, do not restart.
6.1 | BBR, one line, no `fq`, no modules file | rec | once | built-in | line in the sysctl file | lab-tested (booted) | Active after the first restart, also for SSH connections.
6.3 | Connection table 65,536 on 1 GB with a firewall | rec | once | built-in | file `/etc/modprobe.d/<tool>.conf` | lab-tested (booted) | One line, no modules file.
6.5 | Redirects off, the form with `*` | opt | once | built-in | two lines in the sysctl file | lab-tested (booted) | 0 on the real card for IPv4 and IPv6.
NEW | MPTCP off for the whole server | rec | once | built-in | line in the sysctl file | lab-tested (booted) | `ssh.socket` works with it.
9.24 | `kernel.panic = 10` | rec | once | built-in | line in the sysctl file | lab-tested (booted) | With 0 the server stays dead after a crash. No help against a broken boot image.
NEW | Wait for apt before every restart, compare the boot ID after it | must | ongoing | script | command: `systemd-inhibit --list --no-legend \| grep ' block'` prints nothing | lab-tested on 26.04 | Refused with exit 1. The delayed form returns 0 all the same.
NEW | Fall back to the older kernel (two GRUB files) | opt | once | built-in | nothing | not tested | Test A2b not reached. Stays off.
NEW | Kernel hook that stops the automatic restart when the boot image is damaged | opt until tested | once | built-in | file `/etc/kernel/postinst.d/dracut-<tool>-check` | verified (reading), not tested | Idea of this file, section A2a.

## Tests: overview

| Test | Priority | State |
|---|---|---|
| A1 daily update and boot image, 26.04 | P1 | runs 1 (1024 MB) and 3 (512 MB), nothing changed: **whole**. Extra run on 512 MB with 100 MB more in use: **frozen**. Runs 2, 4, 5 (swap, dracut line, both): **not reached** |
| A2a cut-off boot image | P1 | done: **dead for good** |
| How to tell a whole image from a cut-off one | P1 | done |
| A4 mistakes in `/etc/fstab` | P2 | glued line on 26.04 done: **read-only**. Missing swap file, and 24.04: not reached |
| A5 sysctl file after a real boot | P2 | 26.04 done: **all values active**. Deleting the file, and 24.04: not reached |
| A6 kernel crash | P2 | done: 10 **comes back**, 0 **stays dead** |
| A7 restart while apt works | P2 | 26.04 done: **refused**. 24.04 (dpkg cut off, repair file): not reached |
| A2b fallback, A3 no boot image, A8 restart timer | P3 | not reached |

Why so little: the start disk for A1 was ready 75 minutes after the start, and with eight to eleven machines on four cores one SSH login took up to two and a half minutes and one kernel update more than an hour.

## A1. Does the daily update leave a whole boot image on a small 26.04? (P1)

### Takeaway
Yes on an idle server, with 1024 MB comfortably, with 512 MB only just. With a little more memory in use the 512 MB machine does not cut the image, it freezes. The protection by swap and by the dracut line was not tested on a booted machine.

### Findings

**Machine.** Overlay on the start disk `r-std-K`: Ubuntu 26.04.1 standard, everything installed except the kernel, running 7.0.0-48, update to 7.0.0-56 waiting. 1 processor. **Steps.** Topic 3's update file, both `APT::Periodic` values `"always"`, `Automatic-Reboot "false"`. Then `systemctl start apt-daily.service`, `systemctl start apt-daily-upgrade.service; echo $?`. A small script read `/proc/meminfo` every three seconds. All **lab-tested**.

| Run | Memory (`MemTotal`) | Changed | Boot image 7.0.0-56 | Exit code, message | Lowest available memory | Memory killer |
|---|---|---|---|---|---|---|
| 1 | 1024 MB (955 MB) | nothing | **whole**, 43,901,861 bytes | 0, "All upgrades installed" | 568 MB | no |
| 3 | 512 MB (452 MB) | nothing | **whole**, 43,901,825 bytes | 0, "All upgrades installed" | **66 MB** | no |
| 3b (extra) | 512 MB | 100 MB of other memory in use | **none, the machine froze** | no end, stopped after 40 minutes | 121 MB in the last report, before `zstd` started | no message on the console |
| 2, 4, 5 | | swap and dracut line, swap, dracut line | **not reached** | | | |

- In runs 1 and 3 the reboot flag was set, `dpkg --audit` was empty, `find /boot -name 'initrd.img-*' -size -10M` printed nothing. After run 1 the machine started with the new kernel (`uname -r`: 7.0.0-56-generic).
- Memory while the image was built (512 MB, run 3): `zstd` 148 MB, `unattended-upgrade` about 60 MB in each of its two processes, 75 MB still available. On the 1024 MB machine: `zstd` 148 MB, `unattended-upgrade` 133 and 118 MB, 573 MB available.
- Idle before the update: 164 MB used and 287 MB available with 512 MB, 163 MB used and 792 MB available with 1024 MB.
- systemd's own number for the whole unit: "576.1M memory peak" with 1024 MB, "236.6M" with 512 MB. The unit takes what it can get, mostly file pages. So this number is no measure of the need.

**Run 3b, 512 MB with 100 MB more in use.** I restored the machine of run 3 to the moment when dracut had just begun, and filled a tmpfs with 100 MB. That stands for Xray under load, open sessions, or the second thread of `zstd` on a server with two processors (topic 18: 249 instead of 157 MB).
- 120 MB were available while dracut collected its files. The last report came at 00:44 UTC, before `zstd` showed up.
- After that: no report, no answer over SSH in three tries ("Connection timed out during banner exchange"), no line on the console. QEMU's counters: 13 to 22 MB read from the disk per second (measured from 00:52 on), 33 GB since the machine was started, and next to nothing written. That is what a server without swap does when its programs no longer fit: the kernel throws program code away and reads it again, over and over (inference from the numbers).
- The state had lasted for 40 minutes when I stopped the machine (01:23 UTC). The host was overloaded for most of that time (average load of the last 15 minutes: 8.8 on four cores) and calm only at the very end (3.1). On a real server with a fast disk the same shortage may end sooner. Whether it would have ended in a cut-off image, in a finished update or in neither, I cannot say.

**Predictions of the plan:** (1) "whole, with little reserve": whole, but with a large reserve. (3) "cut off, exit 0, no message, then a kernel panic": wrong for an idle server with one processor. (2), (4), (5): open.

### Inferences
- *Why topic 18's laboratory was stricter:* it put a limit on the update run as a whole. On a booted machine the kernel can also take pages from everybody else, and it drops the file pages of `unattended-upgrade`.
- *1 GB:* even with Xray (38 MB, topic 18) and two processors (92 MB more for `zstd`) more than 400 MB would remain. The fault is unlikely there, unless something else fills the memory.
- *512 MB:* the reserve of 66 MB is gone as soon as Xray serves people or a second processor is there. Offers with 512 MB exist (topic 12:588).
- *A contradiction that stays open:* the public bug report says "with 512MB of RAM, zstd level 15 will simply never work" (18:222). Here it worked, once, with one processor and nothing else running. Both fit together only if 512 MB is right at the edge. That is one more reason not to offer it.
- *Rating of the dracut line:* below 1 GB it is a must. From 1 GB on it is insurance: one line without a price against a total loss. The tool should write it everywhere and not ask.
- *Swap and the dracut line* only lower the need for memory. An image that is whole without them stays whole with them. What remains open is whether they are enough when the memory is really short.

### Gaps
- Runs 2, 4 and 5. Everything for them is ready, as long as the start disks `r-std-K` and `r-std-0` and the 26.04 base image stay: the machine file `/home/user/lab/25/A/run/k512.qcow2` holds the saved states `predracut` and `indracut`, the script is `/home/user/lab/25/A/g/a1-fill.sh <swap|dracut|both> <epoch> 100`. On a quiet host one run should take 10 to 15 minutes (estimate). For the dracut line use the state `predracut`, because dracut reads its settings at the start.
- A cut-off image that is reported as success has still been seen only in topic 18's laboratory. [LP #2157789](https://lists.ubuntu.com/archives/foundations-bugs/2026-July/550157.html) shows the result, a kernel panic after an update.
- Each run was done once.

## How to tell a whole boot image from a cut-off one

### Takeaway
On 26.04 let `zstd` read the whole file: `zstd -tq /boot/initrd.img-<version>`. Exit 0 means whole. The listing tools are a trap: on a damaged image they never end.

### Findings
**lab-tested** on 26.04 (kernel image 7.0.0-48, `3cpio` 0.14.0, `zstd` 1.5.7, `dracut` 110) with copies of the healthy image, never with the file in `/boot`:

| File | `zstd -tq` | `find -size -10M` | `lsinitramfs`, `3cpio -t` | `3cpio -e` |
|---|---|---|---|---|
| whole, 72,313,865 bytes | **exit 0**, 8.5 s | not found (good) | exit 0, 2,903 lines | exit 0, one line |
| 0 bytes | **exit 1** "unexpected end of file" | found | **exit 0, no output** | **exit 0, no line** |
| cut at 500 kB | **exit 1** "premature end" | found | never ends | never ends |
| cut at 20 MB | **exit 1** "premature end" | **missed** | never ends | never ends |
| last 100 bytes missing | **exit 1** "premature end" | **missed** (the file has 72 MB) | never ends | never ends |

- "Never ends" means: the message "Read error (39) : premature end", then one processor at 100 % without an end. I stopped it after 7 minutes, later with `timeout`. `lsinitrd` calls the same program (read in the script).
- On 26.04 the image is one single `zstd` part, both the one in the cloud image (72.3 MB) and the one that the server builds (43.9 MB). That is why `zstd -t` works on the file as it is. It would give a false alarm if a processor microcode package were installed, because then an uncompressed part comes first (topic 18:234). Neither `intel-microcode` nor `amd64-microcode` is installed on the image.
- On 24.04 topic 18 found that `zstd -t` calls a healthy image "unsupported format" (18:234). There a memory shortage fails loudly, so the size check is enough.
- Images that the server builds have mode 0600, so the check needs `sudo`. The one in the cloud image has 0644.

**The check before a restart, 26.04, as root:**
```sh
for k in /boot/vmlinuz-*; do i="/boot/initrd.img-${k#/boot/vmlinuz-}"
  [ -e "$i" ] || { echo "missing: $i"; continue; }
  timeout 300 zstd -tq "$i" 2>/dev/null || echo "damaged: $i"
done
```
Done means: no output. Cost on a real server: a few seconds (own knowledge). If it prints a name: do not restart. Write the dracut line, run `update-initramfs -u -k <version>`, check again. The loop is **lab-tested** on 26.04 with one damaged and one missing image: it named both, in 4 seconds, and printed nothing after they were gone. The repair is not tested.

## A2a. A cut-off boot image stops the server (P1)

### Takeaway
Yes, for good. No restart, no reset and no web console brings it back.

### Findings
**lab-tested**, untouched 26.04 cloud image (build 20261212), kernel 7.0.0-48-generic, 1024 MB, 21:47 UTC. In the guest:
```
truncate -s 500k /boot/initrd.img-7.0.0-48-generic; sync; systemctl reboot
```
Console, trimmed:
```
[    0.108884] Kernel command line: BOOT_IMAGE=/vmlinuz-7.0.0-48-generic root=LABEL=cloudimg-rootfs ro console=tty1 console=ttyS0
[    2.189054] Initramfs unpacking failed: ZSTD-compressed data is truncated
[    2.808442] VFS: Cannot open root device "LABEL=cloudimg-rootfs" or unknown-block(0,0): error -19
[    2.808554] Please append a correct "root=" boot option; here are the available partitions:
[    2.811864] Kernel panic - not syncing: VFS: Unable to mount root fs on unknown-block(0,0)
[    2.819210] ---[ end Kernel panic - not syncing: VFS: Unable to mount root fs on unknown-block(0,0) ]---
```
- Six minutes later: no new line, no restart. The prediction was right.
- The emulated screen shows only the end of the call trace and the last line above. That is what a user would see on the provider's web console.
- Two resets from outside gave the same panic again. During the first I pressed Escape many times, during the second I held Shift. No GRUB menu appeared.
- **Control on a healthy machine:** after a good start, Escape does open the GRUB menu. After a start that was broken off, it does not: two tries with 24 and 60 key presses, and the kernel started both times. So the menu is out of reach exactly when it is needed. **lab-tested**
- Reason, read in `/boot/grub/grub.cfg` of the 26.04 standard image: after a failed start the mark `recordfail` is 1, and then the menu file says `set timeout=0` without a hidden menu that listens to keys. The cloud images set this with `GRUB_RECORDFAIL_TIMEOUT=0` (`/etc/default/grub.d/50-cloudimg-settings.cfg`). **verified**
- After `update-grub` on the server itself the kernel line says `root=UUID=…` instead of `root=LABEL=cloudimg-rootfs` (seen after A1 run 1). Both need the boot image.

### Inferences
- `kernel.panic` in a sysctl file cannot help here: the kernel stops before any file is read (topic 18:425).
- An older kernel on the same disk does not help by itself either, because nobody can choose it.
- If the author wants a way back through the web console, `GRUB_RECORDFAIL_TIMEOUT=10` in a file under `/etc/default/grub.d/`, then `update-grub`, should show the menu for ten seconds after a failed start. Not tested, and it would make every start after a crash ten seconds longer.
- **Idea: a hook that stops the automatic restart.** The kernel package runs the files in `/etc/kernel/postinst.d` in name order with `run-parts --exit-on-error` (**verified**, postinst of `linux-image-7.0.0-56-generic`). First comes `dracut`, which builds the image, later `unattended-upgrades`, which sets the reboot flag. `unattended-upgrade` restarts only when that flag exists (**verified**, `/usr/bin/unattended-upgrade`, lines 2162 to 2186). A file whose name sorts between the two can stop the chain:
```sh
#!/bin/sh
# /etc/kernel/postinst.d/dracut-<tool>-check   root:root 0755, 26.04 only. No dot in the name.
i="/boot/initrd.img-$1"
[ -n "$1" ] && [ -e "$i" ] || exit 0
zstd -tq "$i" || exit 1
```
  Expected: the package stays half configured, no flag, no restart, and topic 3's repair line builds the image again on the next day. **Not tested.** It covers kernel updates only. Other packages can also have the image rebuilt (trigger `update-initramfs`, **verified** in `/usr/sbin/update-initramfs`). The dracut line covers both cases, so it comes first.

### Gaps
- Not repeated on the start disk with two kernels, and the hook above needs a live test.

## A4. A swap line glued to the root line (P2)

### Takeaway
The server starts, SSH works, and nothing can be written any more. The unit that is responsible reports success. `findmnt --verify` finds the mistake before the restart.

### Findings
**lab-tested** on 26.04 (kernel 7.0.0-56, 1024 MB). In the guest: root line moved to the end of `/etc/fstab`, its line end removed, then `echo '/swapfile none swap sw 0 0' >> /etc/fstab`:
```
LABEL=cloudimg-rootfs	/	 ext4	discard,commit=30,errors=remount-ro	0 1/swapfile none swap sw 0 0
```
- `findmnt --verify`: exit 0 before, **exit 139** after ("parse error at line 3 -- ignored", then a segmentation fault).
- After the restart:
```
# findmnt -no OPTIONS /
ro,relatime
# touch /root/x
touch: cannot touch '/root/x': Read-only file system
# systemctl show systemd-remount-fs.service -p ActiveState,Result,ExecMainStatus
ActiveState=active  Result=success  ExecMainStatus=0
# systemctl is-system-running
degraded
```
- Failed units: `systemd-networkd-persistent-storage` ("StorageReadOnly"), `sysstat`, `dmesg`, `networkd-dispatcher`. The last two had failed in the boot before as well, because of the overloaded host.
- ufw's rules, `ssh.socket` and the sysctl values were in place.
- Predictions: "`ro`" right, "no unit failed" wrong on the 26.04 standard image.
- Repair (topic 04:211, not run here): `mount -o remount,rw /`, then correct the file.

### Gaps
- 24.04, and part (b), the missing swap file: not reached. In the cloud images the last line of `/etc/fstab` is the one for `/boot/efi`, not the root line, so a glued line there would hit another file system.

## A5. The sysctl file after a real boot (P2)

### Takeaway
On 26.04 every line of topic 6's file is active after the restart, without a modules file.

### Findings
**lab-tested**, 26.04, 1024 MB (`MemTotal` 978,160 kB), ufw on, kernel 7.0.0-56. Written before the restart: topic 6's four lines, the two redirect lines with `*`, `options nf_conntrack hashsize=8192` in `/etc/modprobe.d/`. No file names `bbr` in `/etc/modules`, `/etc/modules-load.d` or `/usr/lib/modules-load.d`. Read afterwards:
```
tcp_congestion_control bbr     tcp_mtu_probing 1     mptcp.enabled 0     kernel.panic 10     kernel.panic_on_oops 0
/sys/module/tcp_bbr exists
nf_conntrack_max 65536     nf_conntrack_buckets 8192
accept_redirects: all, default and enp0s2 are 0, IPv4 and IPv6
qdisc on the card: pfifo_fast     net.core.default_qdisc: fq_codel
ssh.socket enabled and active, port 22 listens on IPv4 and IPv6, ss shows "bbr" for the open SSH connection
```
- Predictions "bbr, 0, 10, 65536 and 8192, 0 and 0, SSH works": all right.
- **Check after the restart** (these are the files I read): `/proc/sys/net/ipv4/tcp_congestion_control`, `/proc/sys/net/mptcp/enabled`, `/proc/sys/kernel/panic`, `/proc/sys/net/netfilter/nf_conntrack_max` and `nf_conntrack_buckets`, `/proc/sys/net/ipv4/conf/<card>/accept_redirects` and the same under `ipv6`. `kernel.panic` can be read before the restart as well, once the file is applied.
- `kernel.panic_on_oops` is 0: a kernel fault that hits only one program ("oops") does not restart the server. Only a full panic does.
- `3cpio -t /boot/initrd.img-7.0.0-56-generic` lists `etc/sysctl.d/99-cloudimg-ipv6.conf`. So the image that the daily update built contains the files that lay in `/etc/sysctl.d` at that moment. Topic 6's warning is right: after deleting or changing the file, rebuild the image.

### Gaps
- What the copy does after the file is deleted, and the run on 24.04: not reached.

## A6. A kernel crash (P2)

### Takeaway
With `kernel.panic = 10` the server comes back by itself, with 0 it stays dead.

### Findings
**lab-tested**, 26.04, kernel 7.0.0-56. In the guest: `echo 1 > /proc/sys/kernel/sysrq; echo c > /proc/sysrq-trigger`.

| `kernel.panic` | Console | Result |
|---|---|---|
| 10, set by the sysctl file at boot | `Kernel panic - not syncing: sysrq triggered crash`, `Rebooting in 10 seconds..`, then the start of the kernel | back by itself, new boot ID, SSH works |
| 0, the shipped value | `Kernel panic - not syncing: sysrq triggered crash`, `---[ end Kernel panic … ]---` | no further line, watched for 50 seconds, then switched off. In A2a the same shipped value stayed dead for six minutes |

- Both predictions were right.

### Inferences
- R13 stands: recommended. The line is free, the sysctl file is written anyway, and a proxy that nobody watches has no other way back after a crash.

## A7. A restart while apt works (P2)

### Takeaway
26.04 refuses every form of restart while dpkg runs. Two of the three forms say so with an exit code, the delayed one does not.

### Findings, 26.04
**lab-tested** on a booted server. While `apt-get install -y --reinstall linux-headers-7.0.0-56 linux-headers-7.0.0-56-generic` was unpacking (I used the header packages instead of the kernel image, so that no second boot image had to be built):
```
# systemd-inhibit --list
APT                          0 root 9761 apt-get         shutdown:sleep APT is installing or removing packages  block
Unattended Upgrades Shutdown 0 root 1098 unattended-upgr shutdown       Stop ongoing upgrades …                 delay
# systemctl reboot; echo $?
Call to Reboot failed: Operation denied due to active block inhibitor
1
# systemd-run --on-active=2 --timer-property=AccuracySec=100ms systemctl reboot; echo $?
0
# shutdown -r +60; echo $?
Failed to schedule shutdown: Operation denied due to active block inhibitor
1
```
- Seven seconds after the delayed form the journal says `Call to Reboot failed: Operation denied due to active block inhibitor`. The server also keeps a failed unit `run-p….service`.
- After apt had ended, `systemctl reboot` returned 0 and the server restarted with a new boot ID.
- Predictions: right.

**The rule for the tool:** before a restart ask whether somebody holds a lock: `systemd-inhibit --list --no-legend | grep ' block'` must print nothing (**lab-tested** on 26.04: exit 1 when idle, exit 0 with a lock; the lines with `delay` are normal). On 24.04 the same list shows apt's lock, but the restart is not refused (topic 20, section 11), so there this question is the only protection. After the restart compare `/proc/sys/kernel/random/boot_id`. Never take the exit code 0 of a delayed restart as proof.

### Gaps
- 24.04: whether the restart cuts dpkg off and whether topic 3's repair file heals it was not reached. The scripts are ready (`/home/user/lab/25/A/g/a7-*.sh`).

## Not reached, in the order of their value

1. A1 runs 4, 5 and 2: swap alone, dracut line alone, both, each with the memory really short (see the gaps of A1).
2. A7 on 24.04: dpkg cut off by a restart, then the repair file.
3. A5: the copy of the sysctl file in the boot image after the file is deleted. A5 on 24.04.
4. A4: the missing swap file. The glued line on 24.04.
5. A2b: the two GRUB files. With what A2a showed about the menu, this is the only automatic way back from a bad kernel.
6. A3 and A8.

## For other topics

- **Any script that looks into a boot image on 26.04** (topics 9, 17, 18, 26): `timeout` in front, or `zstd -tq` instead of the listing tools.
- **Topic 25, Q12:** the default (26.04 from 1 GB on) is now supported by a test. **Q14:** stays off, not tested.
- **Topic 26 (merged list):** the dracut line is a must only below 1 GB. The image check changes from a size to `zstd -tq` on 26.04.
- **Lab only:** on the overloaded host a 26.04 machine missed systemd's 90 seconds for `/boot` twice and ended in emergency mode. The emergency shell opened on the console after Enter, without a password, with root locked. That confirms topic 1:12 for a booted machine. A real server finds its disks in a second or two (own knowledge).
