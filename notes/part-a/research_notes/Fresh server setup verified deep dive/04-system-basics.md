# System basics: swap, memory, time, locale, host name, logs, disk, default packages, unattended commands (topic 4, round 2)

Finished 2026-12-22. Basis: the real Ubuntu 24.04 and 26.04 cloud images of December 2026, standard and minimal. Labels:

- **verified**: read in the image files, in the source code or in the manual page that is named.
- **lab-tested**: run by me in a copy of an image (a chroot: nothing was booted, no swap was switched on), or read from the disks and journals of the machines that topics 22 and 23 had booted ("lab data").
- **own knowledge**: not checked.

Debian was not tested. Debian facts come from topic 19 and from manual pages.

## Summary for the report

- **The defaults are right almost everywhere.** The only change this area needs is a 1 GB swap file: a must with 1 GB of memory or less, worth having with 2 GB. Leave alone: `vm.swappiness`, zram, zswap, earlyoom, systemd-oomd, the time server, the locale, the host name, `/tmp`, trim, file limits. Look once, write nothing.
- **Swap and topic 18's cut-off boot image (26.04).** Swap plausibly prevents it: the biggest memory user, `unattended-upgrade` with 270 MB, only waits while `zstd` works, so its pages can move to disk. This is not proven. The dracut line of topic 18 stays the cure. Section 1 has the live test.
- **New trap: the language of the client.** On 26.04 the Rust coreutils follow the client's `LC_*` variables even when the server does not have that locale. With `LC_TIME=de_DE.UTF-8` `date` prints `Di Dez 22 …`, and nothing warns. Every command a tool sends needs `LC_ALL=C.UTF-8` in front.
- **New trap: `/etc/fstab`.** If the last line has no line end, `echo … >> /etc/fstab` glues the swap line to the line of the root file system. After the next boot the root file system then stays read-only (all parts tested, the boot itself not). One `sed` line prevents it. `findmnt --verify` must give exit code 0, but it also accepts a missing swap file, so look at `swapon --show` too.
- **Unattended package runs:** `DEBIAN_FRONTEND=noninteractive`, `LC_ALL=C.UTF-8`, the two dpkg options `confdef` and `confold`, and a closed stdin answer every question that I could trigger.
- **Default daemons:** leave them. None listens on the network, all unneeded ones together hold about 50 MB, snapd stops itself 20 seconds after boot, and Xray in topic 8's sandbox cannot reach them. Worth doing: remove rsyslog (topic 18). Optional: stop `motd-news.timer`, which sends CPU model, kernel and provider name to Ubuntu twice a day.
- **Minimal images:** only `ufw` is needed (`unzip` for the official Xray installer). They build no boot image, so topic 18's fault cannot happen there.
- **Before the setup:** 3 GB free on `/` and a root partition that fills the disk. **At the end:** one `apt-get clean`.

**What the author's two statements mean here**

1. *No liability.* Defaults are the same on millions of servers, so they say nothing about Jerry. A host name chosen by Jerry would be a constant: do not set one. Nothing in this area is visible from outside, and nothing needs a download from a third party. One thing to know: a swap file can hold pieces of memory, keys included, so it is root-only (0600) and must go when the server goes.
2. *Throwaway box.* Of about 20 items in round 1, four remain: swap, the command prefix, the disk check, the one-time clean-up. The rest is a look at the start and a look after the reboot. Alerts for time, swap or disk are overkill.

## Corrections to round 1

- Round 1 (04-system-basics.md, item 3; 00-checklist.md, item 5.2) said: set `vm.swappiness` to 10 to 20 | Correct: keep the default 60. The value describes "the rough relative IO cost of swapping and filesystem paging". On SSD storage the two cost about the same, so there is no reason for a low value | Source: [kernel vm.rst, v7.0](https://github.com/torvalds/linux/blob/v7.0/Documentation/admin-guide/sysctl/vm.rst), [In defence of swap](https://chrisdown.name/2018/01/02/in-defence-of-swap.html)
- Round 1 (04-system-basics.md, item 4; 00-checklist.md, item 5.3) said: swap file plus zswap, or zram without a disk swap | Correct: overkill. zswap saves disk writes, not memory. zram gives a 1 GB box about 240 MB, a swap file gives 1024 MB. On the 24.04 cloud images zram does not even load without `linux-modules-extra-<kernel>` (113 MB download) | Source: section 1
- Round 1 (04-system-basics.md, item 6; 00-checklist.md, item 5.5) said: 26.04 turns kdump on, the reserved memory hurts | Correct: that is the ISO installer. No cloud image has `kdump-tools` | Source: package lists of the images (topic 21)
- Round 1 (04-system-basics.md, item 2) said: append the swap line with `echo … >> /etc/fstab` | Correct: add a missing line end first (`sed -i -e '$a\' /etc/fstab`). Otherwise the swap line can end up on the root line, and the root file system stays read-only after the next boot | Source: lab-tested in parts, section 1
- Round 1 (04-system-basics.md, items 2 and 20) said: `findmnt --verify` "must show no errors", "fstab must be clean" | Correct: a weak check. Exit 0 with a missing swap file, exit 139 (crash) on 26.04 for a line with too few fields, exit 1 for faults that were there before you came. Run it before and after, ask for exit 0, and look at `swapon --show` as well | Source: lab-tested, section 1
- Round 1 (04-system-basics.md, item 9; 00-checklist.md, item 5.8) said: set a host name and a `127.0.1.1` line, or `sudo` "waits for DNS" | Correct: set neither. 26.04: sudo-rs does not look the name up at all. 24.04: it does, but systemd-resolved answers for the local name at once. A name chosen by the tool is a constant on every server | Source: lab-tested and verified, section 3
- Round 1 (04-system-basics.md, item 10) said: a foreign locale causes warnings, tools "may change their output" | Correct: on 24.04 it is mostly noise. On 26.04 it changes `date` and `sort` without a warning, even for a locale that the server does not have | Source: lab-tested, section 3
- Round 1 (04-system-basics.md, item 10) said: area 1 may remove `AcceptEnv` from sshd | Correct: a drop-in cannot do it, the lines add up. It would need an edit of the packaged `sshd_config` | Source: [servconf.c, OpenSSH 10.2](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/servconf.c)
- Round 1 (04-system-basics.md, item 13) said: add `APT::Periodic::AutocleanInterval "7"` | Correct: not needed. The standard images already delete `.deb` files after 30 days and above 500 MB, and unattended-upgrades deletes its own. What stays is what the setup itself downloaded: one `apt-get clean` | Source: section 5
- Round 1 (04-system-basics.md, item 14; 00-checklist.md, item 5.12) said: snapd uses memory, adds loop mounts and refreshes several times a day; purging it also removes `ubuntu-server-minimal` | Correct: without a snap (true for all four images) snapd stops itself 10 to 20 seconds after boot, and there are no loop mounts. `ubuntu-server-minimal` is not on the cloud images. A purge takes snapd and nothing else that is needed | Source: lab data and simulation, section 6
- Round 1 (04-system-basics.md, item 17) said: a package upgrade can bring a disabled login script back | Correct: no. dpkg keeps the mode of a changed config file, so `chmod -x` stays. Exception: `50-landscape-sysinfo` is a link to a file that is no config file | Source: lab-tested, section 8
- Round 1 (04-system-basics.md, item 17; 00-checklist.md, item 5.14) said: each command of the tool pays for the login scripts, switch the news off | Correct: each new *connection* pays, about 0.4 seconds on a normal processor, 0.1 when the last login was less than a minute ago. `50-motd-news` only prints a stored file at login, so switching the news off saves no time | Source: measured, section 8
- Round 1 (04-system-basics.md, item 18) said: `unzip`, `jq` and a dozen other tools are a must or recommended | Correct: on the standard images nothing is missing except `unzip`. On the minimal images only `ufw` is a must | Source: section 7
- Round 1 (04-system-basics.md, item 20) said: `last` is gone on Debian 13 | Correct: on Ubuntu 26.04 too, with `lastb` and `lastlog` | Source: image files
- Already corrected in other notes, not repeated here: the OOM killer usually picks Xray (topic 18), logrotate is everywhere (18, 19, 21), `enabled=0` in `/etc/default/apport` (18), `SendEnv -LC_*` (14), needrestart is always installed (21).

Confirmed, was unverified in round 1:

- 04, item 2: a missing swap file does not stop the boot. `sysinit.target` only *wants* `swap.target`. Source: lab-tested with the generator of both releases, section 1.
- 04, item 2: cloud images have no swap (topic 21), Ubuntu's ISO installer creates it ([curtin, swap.py](https://github.com/canonical/curtin/blob/main/curtin/swap.py)), 24.04 has no `mkswap --file` (lab-tested).
- 04, item 3: `vm.swappiness` has the default 60 and the range 0 to 200. Source: vm.rst.
- 04, item 5: systemd-oomd is not installed on the server images and wants swap. Source: package lists, [systemd-oomd(8)](https://manpages.ubuntu.com/manpages/resolute/man8/systemd-oomd.service.8.html).
- 04, item 7: chrony and systemd-timesyncd replace each other (both provide and conflict with `time-daemon`). Source: package data of the images.
- 04, item 8: `Automatic-Reboot-Time` and `OnCalendar=` use the server's time zone. Source: section 2.
- 04, item 10: `C.UTF-8` is always there. It belongs to `libc-bin`. Source: lab-tested on all four images.
- 04, item 11: 26.04 standard still has rsyslog, so it logs everything twice. Source: image files.
- 04, item 19: the default `.bashrc` returns at once in a shell without a terminal. Source: `/etc/skel/.bashrc`.
- 00, item 6.4: `limits.conf` does not apply to services. Source: the header of the file itself, section 9.

## Checklist rows

5.1 | Swap file of 1 GB | must | once | built-in | file `/swapfile` and one line in `/etc/fstab` | lab-tested (topics 22, 23: works and survives a reboot) | Must with 1 GB of memory or less, rec with 2 GB, not needed above. Skip when `swapon --show` already prints a line (Linode) and in containers. Needs 3 GB free.
5.2 | `vm.swappiness` | opt | once | built-in | nothing | verified | Leave it out. The default 60 is right for SSD storage.
5.3 | zswap or zram | opt | once | built-in | nothing | verified | Overkill, leave it out. zram needs a 113 MB package on 24.04.
5.4 | Memory runs out: earlyoom, systemd-oomd, `OOMScoreAdjust` | opt | once | built-in | nothing | verified | Leave them out. They kill the largest process, and that is the running update (topic 18).
5.5 | kdump check | opt | once | script | command: `cat /sys/kernel/kexec_crash_size`, done means `0` | verified (package lists), command: own knowledge | Only ISO installations have it.
5.6 | Time sync | must | once | built-in | nothing | verified | Check only: `timedatectl show -p NTPSynchronized --value` prints `yes`. 26.04 needs outgoing TCP 4460 and has no fallback.
5.7 | Time zone UTC | rec | once | built-in | command, only when it differs: `timedatectl set-timezone Etc/UTC` | verified | All four images have UTC. Timers and the reboot time follow it.
5.8 | Host name and `/etc/hosts` | opt | once | built-in | nothing. Only if `getent hosts "$(hostname)"` prints nothing: one line `127.0.1.1 <hostname>` | lab-tested | Leave it. Never set a name of your own: it would be a constant.
5.9 | Language: `LC_ALL=C.UTF-8` in front of every command | must | ongoing | script | command prefix | lab-tested | On 26.04 the client's language changes the output of `date` and `sort`. The server needs no setting.
5.11 | Clean-up after the setup | rec | once | script | command: `apt-get clean` | lab-tested | Frees 36 to 111 MB or more. No timer, no `21autoclean` file.
5.12 | snapd | opt | once | built-in | nothing | lab-tested | Leave it. Stops itself without a snap. A purge is possible and harmless.
5.14 | Login messages | opt | once | built-in | nothing | lab-tested | Leave them. 0.1 to 0.4 s per connection. Share one connection instead.
5.15 | Shell comfort for the admin | opt | once | built-in | nothing | verified | Leave it out. Nobody logs in here. A tool's commands do not read `.bashrc`.
6.4 | Open-file limit | opt | once | built-in | nothing | verified | `LimitNOFILE=` in the unit is what counts. `limits.conf` does nothing for services.
NEW | Disk check before the setup | must | once | script | command: `df -Pm / /boot` and `growpart --dry-run <disk> <number>` | lab-tested | At least 3 GB free on `/`. `NOCHANGE` with exit code 1 is the good answer.
NEW | Safe edit of `/etc/fstab` | must | once | script | commands of section 1 | lab-tested | Belongs to 5.1. Add a missing line end first, or the root file system can stay read-only after the reboot. Compare `findmnt --verify` before and after.
NEW | Unattended package runs: prefix, dpkg options, closed stdin | must | ongoing | script | command line of section 8 | lab-tested | `DEBIAN_FRONTEND` alone is not enough: dpkg stops at its config file question.
NEW | Repair after a stopped package run | must | ongoing | script | command: `DPKG_FORCE=confdef,confold dpkg --configure -a` | lab-tested | After it, one apt run skips needrestart. The reboot at the end covers that.
NEW | Package set for minimal images | must | once | script | command: install `ufw`, and `unzip` for the official Xray installer | lab-tested | Only there. 8 packages, 0.9 MB download, 4.4 MB on disk, a few seconds.
NEW | Other default daemons (multipathd, udisks2, ModemManager, networkd-dispatcher, packagekit, fwupd, open-iscsi, Pro client) | opt | once | built-in | nothing | lab-tested | Leave them. About 50 MB in all, no network port. Removing some of them takes `jq` and `ubuntu-server` along.
NEW | rsyslog on the standard Ubuntu images | rec | once | built-in | command: `apt-get purge -y rsyslog` | lab-tested | Topic 18 has the reasons. Everything is in the journal already.
NEW | `motd-news.timer`, `fwupd-refresh.timer` | opt | once | built-in | command: `systemctl disable --now motd-news.timer fwupd-refresh.timer` | lab-tested | The first reports CPU, kernel and provider twice a day (privacy). The second can fail and then marks a healthy box `degraded`. Standard images only.
NEW | Look after the reboot: root file system writable, swap, time, failed units | must | once | script | commands of sections 1 and 2 | lab-tested (topics 22, 23) | Part of the reboot test (11.1). New in it: `findmnt -no OPTIONS /` must begin with `rw`.

Not in this list: 5.10 (journald limits, topic 20) and 5.13 (cloud-init, topic 5).

## 1. Swap and memory

### Takeaway
Create one swap file of 1 GB when the server has 2 GB of memory or less and no swap. Use the same code path for every size. It costs 1 GB of disk and a few seconds. Do nothing else about memory.

### Cited Findings

**What needs the memory**

| What | Memory | Source |
|---|---|---|
| 24.04, idle, a machine with 2 GB | 1966 MB total, 296 to 306 used, about 1660 available | lab data (`free -m`, topic 22) |
| 26.04, during tests, a machine with 2 GB | 1961 MB total, 451 used, 1509 available | lab data (topic 23) |
| the daily `unattended-upgrade` | 270 MB | topic 18, lab-tested |
| `apt-get update`, `apt-check` | 169 MB each | topic 18, lab-tested |
| building the boot image on 26.04 (`zstd -15`, 1 / 2 / 4 threads) | 157 / 249 / 383 MB | topic 18, lab-tested |
| Xray | 38 MB, steady | topic 18, lab-tested |

None of the four Ubuntu cloud images has swap, zram, systemd-oomd or earlyoom (**verified**, topic 21).

**The options on a box with 1 GB**

| Option | Extra room | Price | Verdict |
|---|---|---|---|
| no swap | none | a kernel update on 26.04 has a reserve of 100 to 200 MB with 1 GB, and none with 512 MB | no |
| swap file, 1 GB | 1024 MB | 1 GB of disk, seconds | **take this** |
| zram, default size | about 240 MB: the default is `min(ram / 2, 4096)` MB, so 480 MB of pages that shrink to about 240 MB | a package from universe, processor time, on 24.04 also 113 MB of kernel modules | overkill |
| zswap | none, it only saves disk writes | a line that switches it on at each boot | overkill |

- zram: "we expect a 2:1 compression ratio. Note that zram uses about 0.1% of the size of the disk when not in use" — [kernel zram.rst](https://github.com/torvalds/linux/blob/v7.0/Documentation/admin-guide/blockdev/zram.rst) (**verified**). Default size: [zram-generator.conf](https://github.com/systemd/zram-generator/blob/main/man/zram-generator.conf.md) (**verified**). The 240 MB are my calculation from these two.
- The `zram` module is missing in the module tree of the 24.04 cloud image and present on 26.04 (**verified** in the images). `linux-modules-extra-<kernel>`: 113 MB download, 110 MB on disk. `systemd-zram-generator` 1.1.2-3 / 1.2.1-2 and `zram-tools` 0.3.3.1 / 0.3.7 are in universe (**verified**, package lists of today).
- What swap is for: without it, unused program memory has "nowhere to go", the kernel has less to choose from, and it kills sooner — [Chris Down, In defence of swap](https://chrisdown.name/2018/01/02/in-defence-of-swap.html) (**verified**, paraphrased).
- Ubuntu's own server installer creates swap: twice the memory up to 1 GB, 2 GB up to 2 GB, the size of the memory up to 4 GB, but at most a quarter of the free disk — [curtin, swap.py](https://github.com/canonical/curtin/blob/main/curtin/swap.py) (**verified**).

**Create it** (as root; tested by topics 22 and 23 on booted machines, the fstab part by me in copies of all four images)
```sh
swapon --show=NAME,SIZE --noheadings --bytes   # prints something? Then stop, there is swap already
systemd-detect-virt --quiet --container && exit 0          # a container cannot have its own swap
findmnt -no FSTYPE /                                       # go on only with ext4 or xfs
( umask 077; dd if=/dev/zero of=/swapfile bs=1M count=1024 status=none ) || { rm -f /swapfile; exit 1; }
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
sed -i -e '$a\' /etc/fstab                                 # adds a missing line end, changes nothing else
grep -qE '^/swapfile[[:space:]]' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
findmnt --verify                                           # exit code 0 wanted, see below
systemctl daemon-reload
```
- Owner and mode: root:root 0600. With 0644 `mkswap` warns "fix with: chmod 0600" (**lab-tested**).
- If the connection drops during `dd`, a half file stays. Before you reuse an existing `/swapfile`, compare its size: `stat -c %s /swapfile` must print `1073741824`.
- Time: `dd` took 31 s and 22 s on the emulated machines of topics 22 and 23. On a real server it is a few seconds (own knowledge).

**`fallocate` or `dd`?** Both work here. `dd` is the safe choice.
- swapon(8), both releases: "Preallocated files created by fallocate(1) may be interpreted as files with holes too depending of the filesystem. Preallocated swap files are supported on XFS since Linux 4.18. The most portable solution to create a swap file is to use dd(1) and /dev/zero." — [noble](https://manpages.ubuntu.com/manpages/noble/man8/swapon.8.html), [resolute](https://manpages.ubuntu.com/manpages/resolute/man8/swapon.8.html) (**verified**)
- ext4 in kernel 6.8 and 7.0 hands swap files to `iomap_swapfile_activate()`. That code takes "real or unwritten extents" and refuses holes, shared blocks and files that are not yet on disk — [ext4 inode.c](https://github.com/torvalds/linux/blob/v6.8/fs/ext4/inode.c), [iomap swapfile.c](https://github.com/torvalds/linux/blob/v6.8/fs/iomap/swapfile.c) (**verified**). So `fallocate` is fine on ext4.
- `mkswap` warns about a file made with `truncate` ("contains holes or other unsupported extents") and not about one made with `fallocate` (**lab-tested**).
- Btrfs: "supported since Linux 5.0 on files with nocow attribute" — swapon(8) of 26.04 (**verified**). Rare on a VPS: skip swap there and say so.
- `mkswap --file` makes the file in one step, with mode 0600. It exists on 26.04 (util-linux 2.41.3), not on 24.04 (2.39.3) (**lab-tested**). Do not use it: two code paths for nothing.

**What a wrong line in `/etc/fstab` does at boot**

| Fault | What happens | Evidence |
|---|---|---|
| swap line, file is missing or damaged | the server boots. `swapfile.swap` fails, `systemctl is-system-running` says `degraded` | generator and `sysinit.target` **lab-tested**, the boot itself needs a live test |
| swap line with fewer than three fields, or with a wrong type | ignored ("Mount point none is not a valid path, ignoring"), the server boots without swap | generator **lab-tested** on both releases |
| swap line glued to the root line | **the root file system stays read-only**, no swap. The unit that should make it writable reports success | see below, the boot itself needs a live test |
| a *mount* line for a device that is not there, without `nofail` | the boot stops in emergency mode, no SSH | `local-fs.target` has `OnFailure=emergency.target` (**verified**, unit file of both releases) |

- Why swap is harmless: the systemd generator turns the line into `swap.target.requires/swapfile.swap`, with `nofail` into `swap.target.wants/`. But `sysinit.target` has only `Wants=local-fs.target swap.target`. I ran the generator of both releases on test files (**lab-tested**; source: [fstab-generator.c](https://github.com/systemd/systemd/blob/v255/src/fstab-generator/fstab-generator.c), `add_swap()`).
- **The glued line, step by step.** The cloud images start the kernel with `ro` (lab data, kernel command line of both releases). Later systemd runs `mount -o remount /`, which takes `rw` from the root line in `/etc/fstab`. When that line is broken, `mount` says "parse error at line 1 -- ignored", ends with exit code 0, and the file system stays `ro`. With a good line it becomes `rw`. **lab-tested** with a small test file system and the `mount` of both releases. On 26.04 systemd does not even start that command, because its own parser skips the broken line too ([remount-fs.c](https://github.com/systemd/systemd/blob/v259/src/remount-fs/remount-fs.c), **verified**). A server like that has no updates and no logs. How often a provider's file has no line end at the end is not known. The four Ubuntu images have one (**verified**).
- `nofail` is allowed ("the boot will continue even if this swap device is not activated successfully", [systemd.swap(5)](https://manpages.ubuntu.com/manpages/noble/man5/systemd.swap.5.html), **verified**), but it changes nothing that matters.
- Fields: `/swapfile` (file) `none` (no mount point) `swap` (type) `sw` (options, a placeholder) `0 0` (no dump, no check).

**How far you can trust `findmnt --verify`** (**lab-tested**)

| Case | 24.04 | 26.04 |
|---|---|---|
| good line | exit 0, warning "non-bind mount source /swapfile is a directory or regular file" (normal) | same |
| swap file is missing | **exit 0**, only a warning | same |
| wrong type, wrong `pri=` | exit 1 | exit 1 |
| too few fields, or two lines glued together | exit 1, "1 parse error" | **crash**, exit 139 (util-linux 2.41.3-3ubuntu2.4) |
| another line that was wrong before | exit 1 | exit 1 |

So: run it once before you touch the file and once after. If the first run was 0, the second must be 0.

**Read-only check, "done" means**
```sh
swapon --show=NAME,SIZE --noheadings --bytes      # one line, for example: /swapfile 1073737728
findmnt --fstab -t swap -n -o SOURCE,OPTIONS      # one line, for example: /swapfile sw   (exit 1 = no permanent swap)
```
The first proves "active now", the second "active after the next boot". After the reboot also look at the root file system: `findmnt -no OPTIONS /` must begin with `rw`. Do not compare the full default output of `swapon --show`: the priority is `-2` on 24.04 and `-1` on 26.04 (lab data).

**Undo:** `swapoff /swapfile`, delete the line in `/etc/fstab`, `rm /swapfile`, `systemctl daemon-reload`. `swapoff` needs enough free memory to take the pages back.

**`vm.swappiness`: leave it.** It is "the rough relative IO cost of swapping and filesystem paging", from 0 to 200, default 60. "For in-memory swap, like zram or zswap […] values beyond 100 can be considered." — [vm.rst](https://github.com/torvalds/linux/blob/v7.0/Documentation/admin-guide/sysctl/vm.rst) (**verified**, the same text in 6.8 and 7.0). None of the images sets it (**verified**, `/usr/lib/sysctl.d`, `/etc/sysctl.d`).

**Providers**

| Provider | Swap | Source |
|---|---|---|
| Akamai (Linode) | is there: "There's also a much smaller swap disk, which is used if your Linode runs out of memory." | [Akamai docs](https://techdocs.akamai.com/cloud-computing/docs/manage-disks-on-a-compute-instance), **verified** |
| Azure | advises against swap on the system disk: "It isn't recommended to create SWAP partitions on OS disks or data disks that might impact the performance" | [Microsoft](https://learn.microsoft.com/en-gb/troubleshoot/azure/virtual-machines/linux/create-swap-file-linux-vm), **verified** |
| Vultr | unclear: servers "may include a default swap allocation". Its guide makes `/swapfile` with `fallocate` | [Vultr docs](https://docs.vultr.com/how-to-add-swap-memory-in-ubuntu-26-04.md), **verified** |
| DigitalOcean | older guides advised against swap on SSD storage | own knowledge, the page text could not be read |
| Hetzner, OVH, others | nothing found | open. The check above answers it on each server |

Azure's and DigitalOcean's advice is about their disks. For a file that is almost never used it does not matter (inference).

**earlyoom and systemd-oomd: no.** Neither is installed (**verified**). systemd-oomd acts only on units that ask for it, and it is "highly recommended for the system to have swap enabled" — [systemd-oomd(8)](https://manpages.ubuntu.com/manpages/resolute/man8/systemd-oomd.service.8.html) (**verified**). earlyoom kills the process with the highest `oom_score` when free memory *and* free swap are both under 10 % — [README](https://github.com/rfjakob/earlyoom) (**verified**). On this box that process is the running update (topic 18), so both would do the wrong thing.

### Inferences

**Does swap prevent the cut-off boot image of topic 18?** Plausibly yes.
- At the moment of danger these are in memory: the idle system (about 300 MB), `unattended-upgrade` (270 MB, it only waits for dpkg), and `zstd -15` (157 MB with one processor, 249 MB with two). Together 730 to 820 MB. A 1 GB machine has about 960 MB, a 512 MB machine about 460 MB.
- Topic 18 saw the fault with 200 to 400 MB for the whole run. With swap the kernel can move the 270 MB of the waiting program and part of the idle system to disk. Then `zstd` has the memory that it really works with.
- What could still go wrong: a very slow disk, or a memory limit on the unit. Swap does not help inside a limit that forbids it (`MemorySwapMax=0`).
- So the order stays: the dracut line first (it removes the need), swap second (it covers everything else that is large).
- On a minimal image the question does not exist: it has neither dracut nor initramfs-tools and builds no boot image (section 7).

**A low `vm.swappiness` can hurt.** It tells the kernel to throw away file pages first. Those are also the program code of Xray and sshd.

### Gaps

**Live test 1: swap against the cut-off boot image.** Ubuntu 26.04 standard, 1 virtual processor, once with 1024 MB and once with 512 MB. Use an image that is one kernel behind. Run `systemctl start apt-daily-upgrade.service` four times from a fresh copy: no swap; 1 GB swap; the dracut line; both. Before the reboot note `find /boot -name 'initrd.img-*' -size -10M` (nothing = good), `journalctl -k | grep -i 'out of memory'`, `grep pswp /proc/vmstat` and the time. Then reboot and see whether SSH comes back.

**Live test 2: the glued line.** On a machine that you can throw away: remove the last line end of `/etc/fstab` (`truncate -s -1 /etc/fstab`, with the root line as the last line), append the swap line with `echo`, reboot. Expected: `findmnt -no OPTIONS /` begins with `ro`. Repair: `mount -o remount,rw /`, then correct the file.

**Live test 3: a missing swap file.** On a machine with the line from above: `swapoff /swapfile; mv /swapfile /swapfile.off; reboot`. Expected: SSH works, `systemctl is-system-running` says `degraded`, `systemctl --failed` names `swapfile.swap`.

Not known: how fast the disks of cheap providers are when they swap.

## 2. Time and time zone

### Takeaway
Change nothing. Every image syncs its clock from the first boot. Check it once after the reboot. Only a provider that blocks the ports can break it: UDP 123 everywhere, on 26.04 also TCP 4460.

### Cited Findings

| | Ubuntu 24.04 | Ubuntu 26.04 | Debian 13 and 12 (topic 19) |
|---|---|---|---|
| Service | `systemd-timesyncd` | `chrony` 4.8 | `systemd-timesyncd` |
| Servers | `ntp.ubuntu.com` (compiled in) | pools `1.` to `4.ntp.ubuntu.com` and `ntp-bootstrap.ubuntu.com`, all with NTS | `0.` to `3.debian.pool.ntp.org` |
| Servers from the provider's DHCP | used first | **ignored**: the hooks that fill `/run/chrony-dhcp` exist only for dhclient and NetworkManager, the server images use systemd-networkd | used first |
| Needs from the firewall | outgoing UDP 123 | outgoing UDP 123 **and TCP 4460** | outgoing UDP 123 |
| Falls back to unprotected NTP | – | **no**, the plain pool lines are commented out | – |
| Listens on the network | no | no (topic 21) | no |

Sources: `/etc/systemd/timesyncd.conf`, `/etc/chrony/chrony.conf`, `/etc/chrony/sources.d/ubuntu-ntp-pools.sources` in the images (**verified**). DHCP servers "take precedence over" the built-in ones: [timesyncd.conf(5)](https://manpages.ubuntu.com/manpages/noble/man5/timesyncd.conf.5.html) (**verified**). ufw's default lets all of this out (topic 2).

**The check**
```sh
timedatectl show -p NTPSynchronized --value     # yes
timedatectl show -p Timezone --value            # Etc/UTC
```
- It works with both services (topics 22, 23). `timedatectl timesync-status` works only with timesyncd.
- What `yes` really means: the kernel's estimate of the largest possible error is below 16 seconds — [timedated.c](https://github.com/systemd/systemd/blob/v255/src/timedate/timedated.c), `ntp_synced()` (**verified**, the same in v259). The kernel adds 500 microseconds per second to that estimate — [ntp.c](https://github.com/torvalds/linux/blob/v6.8/kernel/time/ntp.c) (**verified**). So the answer stays `yes` for up to 32,000 seconds, almost nine hours, after the last contact. After a fresh boot it starts at `no`. That makes it a good check after a reboot and a slow alarm (for topic 9).
- Give it time: ask again for up to two minutes after a boot before you call it a fault (own estimate).
- When it says `no` on 26.04, `chronyc -n sources` shows why. A blocked port looks like this in the journal (lab data, the sandbox lets no NTP out): `Could not connect to <address>:4460 (1.ntp.ubuntu.com) : Connection refused` and `Can't synchronise: no selectable sources`. On 24.04: `Timed out waiting for reply from <address>:123 (ntp.ubuntu.com).`

**If a provider blocks TCP 4460** (rare, untested): one file with an unprotected source, `/etc/chrony/sources.d/90-plain.sources`, root:root 0644, with the line `pool ntp.ubuntu.com iburst maxsources 4`, then `chronyc reload sources`. The name and the options are those of Ubuntu's own commented-out line. Not by default.

**Is a wrong clock dangerous here?** Little. Xray's time check is off unless `maxTimeDiff` is set (topic 18). apt refuses package lists that are more than 10 seconds in the future (topic 18), so a clock that runs behind stops updates. A KVM guest gets a correct clock from the host at boot (own knowledge).

**Time zone.** All four images have `Etc/UTC` (**verified**, topic 21). Three things follow the time zone of the server:
- unattended-upgrades hands `Automatic-Reboot-Time` unchanged to `shutdown -r` (**verified**, `/usr/bin/unattended-upgrade`), and `shutdown -r HH:MM` counts in local time — [systemctl-compat-shutdown.c](https://github.com/systemd/systemd/blob/v255/src/systemctl/systemctl-compat-shutdown.c) (**verified**).
- `OnCalendar=` in timers uses local time unless the line names a zone, for example `daily UTC` — [systemd.time(7)](https://manpages.ubuntu.com/manpages/resolute/man7/systemd.time.7.html) (**verified**).
- the time stamps in the log files. journald stores UTC and converts when it prints (own knowledge).

If a provider's image has another zone: `sudo timedatectl set-timezone Etc/UTC`. Undo: the same command with the old name. Running services keep the old zone until they restart (own knowledge), the reboot at the end covers that.

### Inferences
- UTC has no daylight saving time, so no job runs twice or never. That is the whole reason to prefer it.
- NTS protects against a forged clock on the way. For this box it is a bonus, not a need. Installing chrony on 24.04 or Debian for it is overkill.
- A time server chosen by Jerry would be a constant that the provider can see. The default says only "this is Ubuntu".

### Gaps
- Live test: on 26.04 block outgoing TCP 4460 (`ufw deny out 4460/tcp`), reboot, look at `timedatectl` after ten minutes, then add the file from above and look again.

## 3. Locale and host name

### Takeaway
Do not touch the server's locale. Put `LC_ALL=C.UTF-8` in front of every command. Do not set a host name.

### Cited Findings: locale

**What happens.** Most SSH clients send `LANG` and `LC_*`. Both Ubuntu releases accept them: `AcceptEnv LANG LC_*`, on 26.04 also `COLORTERM NO_COLOR` (**verified**, `/etc/ssh/sshd_config`).

| | 24.04 | 26.04 |
|---|---|---|
| Locales on the standard image | `C`, `C.utf8`, `POSIX`, `en_US.utf8` | the same |
| Locales on the minimal image | `C`, `C.utf8`, `POSIX` | the same |
| `/etc/default/locale` | link to `/etc/locale.conf`, `LANG=C.UTF-8` | the same |
| Client sends `LC_ALL=de_DE.UTF-8` (not on the server): bash | `bash: warning: setlocale: LC_ALL: cannot change locale (de_DE.UTF-8)` | the same, plus `: No such file or directory` |
| perl and `locale` inside one `apt-get install` | 34 lines of warnings | 82 lines |
| `date` | `Tue Dec 22 18:45:02 UTC 2026` | **`Di Dez 22 18:45:02 UTC 2026`** |
| `sort` of b, A, a, B | `A B a b` | **`a A b B`** |

All **lab-tested** in copies of the images.

- 26.04 uses the Rust coreutils 0.10.0. They bring their own language data and do not ask whether the server has the locale. One variable is enough: `LC_TIME` changes `date`, `LC_COLLATE` changes `sort`. With only one of these set not even bash prints a warning. `date -R`, `df`, `ls -l`, `du` and error messages stayed the same.
- So a client with English messages and German date formats, a common desktop setting, gets German dates from a 26.04 server.
- Why `LANG` does no harm and the others do: sshd sets the client's variables first and PAM's variables after them — [session.c](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/session.c) (**verified**). PAM reads `LANG=C.UTF-8` from `/etc/default/locale`. The `LC_*` names are not in that file, so they pass.

**The fix: in the command.**
```sh
ssh -F <config> <alias> 'export LC_ALL=C.UTF-8; <commands>'
ssh -F <config> <alias> 'sudo env LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive <command>'
```
- `C.UTF-8` belongs to `libc-bin`, so it exists on every server (**lab-tested** on all four images). `C` works as well. Both give English text and byte order.
- Better still, do not send them at all: a config file of Jerry's own without `SendEnv`, used with `ssh -F` (topic 14). `SendEnv -LC_*` does not work (topic 14). Do both: another program may set the variables.
- Do not fix it on the server. `AcceptEnv` lines add up ("appends to list; doesn't respect first-match-wins", [servconf.c](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/servconf.c), **verified**), so no drop-in can switch the packaged line off. A line `LC_ALL=C.UTF-8` in `/etc/default/locale` would win over the client (**verified** in the source, not tested), but it is one more change for nothing.
- Prefer output that has no language: `date +%s`, `timedatectl show`, `systemctl show -p`, JSON.

Check: `ssh … 'LC_ALL=C.UTF-8 date +%b'` prints an English month name on every server.

### Cited Findings: host name

- The images ship the name `ubuntu`, cloud-init sets the provider's name at first boot. `/etc/hosts` has no line for the name (**verified**).
- **24.04:** classic sudo 1.9.15p5 is built with `--with-fqdn`. Every call looks the name up, first in `/etc/hosts`, then in DNS. Without an answer it prints `sudo: unable to resolve host <name>: Temporary failure in name resolution` and works on (**lab-tested**, strace).
- **26.04:** sudo-rs 0.2.13 does not look the name up and prints nothing (**lab-tested**). The classic program is still there as `sudo.ws` and behaves as on 24.04.
- On a running server systemd-resolved answers for the local name: such names "are never routed to the network and a reply is sent immediately" — [systemd-resolved(8)](https://manpages.ubuntu.com/manpages/noble/man8/systemd-resolved.service.8.html) (**verified**). Both Ubuntu images and the official Debian images use it (topics 7, 19, 21). So there is no delay.
- A server can stall only when it has no systemd-resolved, no line in `/etc/hosts`, and a slow DNS server. That can be a provider's own Debian image.

**Check and, rarely, fix**
```sh
getent hosts "$(hostname)"                       # any line = fine
# only when it prints nothing or takes seconds:
sudo sed -i -e '$a\' /etc/hosts                   # a missing line end, as in section 1
printf '127.0.1.1 %s\n' "$(hostname)" | sudo tee -a /etc/hosts
```
Undo: delete the line. cloud-init can rewrite `/etc/hosts` when the provider asks for it (topic 5), after `/etc/cloud/cloud-init.disabled` nothing does.

### Inferences
- **Should Jerry set a host name? No.** It gives no protection. The provider's name is already different on each server. The name can appear in DHCP requests, in mails and in logs that you paste into a public issue. A name such as `jerry` or `vpn` on every server would be the constant that topic 24 warns about.
- If you want a readable name, set it by hand: `sudo hostnamectl set-hostname <name>`.

### Gaps
- Live test: 24.04 with systemd-resolved stopped and DNS blocked, `time sudo -n true` with and without the `127.0.1.1` line. This gives the length of the stall.
- Debian: not tested. It has the GNU coreutils (own knowledge), so it should behave like 24.04.

## 4. Logs: what writes to disk

### Takeaway
Leave everything, with one exception on the standard Ubuntu images: remove rsyslog. The limits for the journal are in topic 20, the reasons and numbers in topic 18.

### Cited Findings

| Writer | File in `/var/log` | 24.04 | 26.04 | minimal images | Bounded by | Tool |
|---|---|---|---|---|---|---|
| systemd-journald | `journal/` | yes | yes | yes | its own limit, 10 % of the disk (topic 20) | optional limit, topic 20 |
| rsyslog | `syslog`, `auth.log`, `kern.log`, `ufw.log` | yes | yes | not installed | logrotate, weekly, 4 files | **purge** (topic 18) |
| sshd, `btmp` | `btmp` | yes, 384 bytes for each failed name | no longer | 24.04: yes, **never rotated** | logrotate on standard | one tmpfiles line, topic 18 |
| login records | `wtmp`, `lastlog` | yes | `wtmp` only grows with logins | yes | logrotate on standard, small | leave |
| kernel messages (`dmesg.service`, part of rsyslog) | `dmesg`, `dmesg.0`, `.1.gz` and so on | yes | yes | no | five boots | goes with rsyslog |
| cloud-init | `cloud-init.log`, `cloud-init-output.log` | 0.3 MB after four boots | 0.4 MB | yes | stops when cloud-init is off | leave |
| apt, dpkg, unattended-upgrades | `apt/`, `dpkg.log`, `alternatives.log`, `unattended-upgrades/` | under 1 MB | under 1 MB | yes, **not rotated** | logrotate on standard | leave |
| Ubuntu Pro client | `ubuntu-advantage.log` | 11 kB | 13 kB | yes | logrotate on standard | leave |
| sysstat | `sysstat/sa<day>` | about 220 kB a day | the same | not installed | deletes after 7 days (`HISTORY=7`) | leave |
| chrony | `chrony/` | – | empty by default | empty | – | leave |

Sources: the disks of the two rehearsal machines after 80 minutes and four boots (lab data), rule files in `/etc/logrotate.d` and package lists (**verified**). Together the machines had written 35 to 37 MB, almost all of it the journal, which starts with 8 MB per file.

- 26.04 has none of `last`, `lastb`, `lastlog`, `utmpdump`. Use `journalctl -u ssh` and `journalctl --list-boots` (**verified**, image files).
- The minimal images carry rule files in `/etc/logrotate.d` but no logrotate, so nothing runs them (**verified**). Only `btmp` on 24.04 can become large there (topic 18).
- Debian 13 has neither rsyslog nor logrotate (topic 19).

### Inferences
- Removing rsyslog saves the second copy of each line and about 5 MB of memory. Do it before you install anything that wants to read `/var/log/auth.log`.
- Installing logrotate on a minimal image is not worth it once `btmp` is off.

### Gaps
- None for this topic. The full-disk tests are in topic 18.

## 5. Disk

### Takeaway
Two checks before the setup, one command at the end. Nothing needs a setting.

### Cited Findings

**How much space it takes**

| | 24.04 | 26.04 |
|---|---|---|
| Content of the standard image | 1.6 GB | 1.9 GB |
| Content of the minimal image, without kernel | 0.4 GB | 0.4 GB |
| Used on `/` after the first boot | 1.6 GB | not recorded |
| Package lists after `apt-get update` | 214 MB | 170 MB |
| First full upgrade (topic 22) | 116 MB download, 193 MB on disk | similar |
| One more kernel (topic 18) | 85 MB, with headers 200 MB | 220 MB, with headers 350 MB |
| Used on `/` after a full rehearsal with 1 GB swap | 3.2 GB | 3.2 GB |
| `/boot`, a partition of its own | 913 MB, 64 MB used | 1023 MB |

Lab data and measured in the images, except where a topic is named.

**Preflight, read-only**
```sh
df -Pm / /boot                             # column 4 = free MB
disk=/dev/$(lsblk -no PKNAME "$(findmnt -no SOURCE /)"); echo "$disk"
sudo growpart --dry-run "$disk" 1          # for the root partition, number 1 on the Ubuntu images
```
- Ask for **3 GB free on `/`**: 1 GB swap, 0.5 GB for the first upgrade, 1 GB for kernels (topic 18), 0.5 GB for logs and the journal. Below 3 GB leave out the swap file and say so. Below 2 GB stop.
- `growpart` answers `NOCHANGE: … it cannot be grown` with exit code **1** when the partition already fills the disk: that is the good case. `CHANGE: …` with exit code 0 means that disk space is unused. Exit code 2 is an error (**lab-tested** on a test disk file; the 2 is **verified** in the script).
- cloud-init grows the root partition at the first boot: 2.5 GB became 19 GB on both releases (lab data, kernel message `EXT4-fs (vda1): resizing filesystem`). After `/etc/cloud/cloud-init.disabled` this no longer happens when you buy a larger disk (topic 5). Then by hand: `sudo growpart <disk> 1 && sudo resize2fs <partition>`.

**Per item: is a setting needed?**

| Item | Default | Setting needed? |
|---|---|---|
| Trim | `fstrim.timer` weekly, and `discard` in the mount options of the cloud images (**verified**) | no |
| Mount options of `/` | `discard,commit=30,errors=remount-ro` (**verified**, `/etc/fstab`) | no |
| Disk fault | ext4 makes `/` read-only. Xray and SSH go on (topic 18), updates stop. At the next boot fsck repairs what "can be safely fixed" (`fsck.repair=preen`), otherwise the boot ends in emergency mode — [systemd-fsck(8)](https://manpages.ubuntu.com/manpages/noble/man8/systemd-fsck@.service.8.html) (**verified**) | no. `fsck.repair=yes` is possible and overkill: rebuild the server |
| `/tmp` | 24.04 on disk, files deleted after 30 days. 26.04 in memory (up to half of it), 10 days, `/var/tmp` 30 days (**verified**). Debian 13 like 26.04, Debian 12 on disk (topic 19) | no. Put downloads over 50 MB into `/var/tmp` |
| Building a boot image | uses `/var/tmp`, so it needs disk and not memory, on 26.04 too (**verified**, `/usr/bin/dracut` line 1163, `/usr/sbin/mkinitramfs` line 299) | no |
| `noatime` | "Since Linux 2.6.30, the kernel defaults to the behavior provided by" `relatime` — [mount(8)](https://manpages.ubuntu.com/manpages/noble/man8/mount.8.html) (**verified**) | no |

**apt cache**
- `apt-get` keeps every `.deb` file that it downloads. After the rehearsals 111 MB (24.04) and 36 MB (26.04) lay in `/var/cache/apt/archives` (lab data).
- unattended-upgrades deletes what it downloaded (`Keep-Debs-After-Install` is off by default, **verified** in the program).
- The standard images have `/etc/apt/apt.conf.d/20archive` from `update-notifier-common`: files older than 30 days go, and the folder may hold 500 MB. The daily apt job does it (**verified**). The minimal images do not have this file.
- So one command at the end of the setup is enough on every system: `sudo apt-get clean`. Check: `du -sm /var/cache/apt/archives` prints 1 (**lab-tested**). Undo: not needed.

### Inferences
- A disk alert is overkill (topic 18 agrees): nothing here grows without a limit once rsyslog and `btmp` are dealt with.

### Gaps
- Which providers ship an image whose partition is smaller than the disk is not known. The check finds it.

## 6. Default packages, services and timers

### Takeaway
Leave them. They cost little, none listens on the network, and most stop by themselves. Removing them is overkill on a throwaway box and has side effects. Three steps are worth a thought on the standard Ubuntu images: remove rsyslog (recommended, topic 18), stop `motd-news.timer` (privacy) and stop `fwupd-refresh.timer` (it can turn a healthy box "degraded").

### Cited Findings

"Root" = runs as root. "Memory" = highest value in the rehearsals, 24.04 / 26.04, with file cache. "Removes" = what `apt-get purge` takes along, from a simulation with today's lists. All **lab-tested** or **verified** in the unit files, unless marked. From this list the minimal images have only snapd, ubuntu-pro-client, apport, lxd-installer, unattended-upgrades and, on 24.04, pollinate.

| Package | What it does here | Root | Memory (MB) | Contacts or timer | Removes | Verdict |
|---|---|---|---|---|---|---|
| snapd | starts at boot, finds no snap, stops after 10 to 20 s ("standby conditions met") | yes | 22 for 20 s | asks `api.snapcraft.io` at each start. `snapd.snap-repair.timer` runs only on Ubuntu Core | only itself | leave |
| ubuntu-pro-client | two jobs at each `apt-get update` | yes | 20 each, short | `contracts.canonical.com` gets release, kernel and virtualisation type, also without Pro. `ua-timer.timer` runs only when attached | `ubuntu-minimal`, `update-notifier-common`, the release upgrader | leave |
| motd-news-config | fetches a text for the login screen | yes | 35, short | twice a day to `motd.ubuntu.com` with kernel, CPU model and provider name | `ubuntu-server` | optional: `systemctl disable --now motd-news.timer` |
| fwupd | firmware updates, a VM has none | yes | 26, short | `fwupd-refresh.timer` every hour, `cdn.fwupd.org` | see below | optional: `systemctl disable --now fwupd-refresh.timer` |
| update-notifier-common | sets the reboot flag for libraries, cleans the apt cache | yes | – | release check once a week (`changelogs.ubuntu.com`), data download once a day | `ubuntu-server` | leave, it is useful |
| apport | sets where crash reports go, starts for each crash | yes | 20, short | none. `apport-autoreport` runs only if you switch it on | `ubuntu-server` | leave, or `systemctl disable --now apport.service` (topic 18) |
| multipath-tools | storage with several paths, not on a VPS | yes | 22 / 4 | none, a local socket | `ubuntu-server`, a few libraries | leave |
| udisks2 | disks for desktops | yes | 9 / 9 | none | see below | leave |
| modemmanager | mobile modems | yes | 8 / 14 | none | see below | leave |
| packagekit | package service for desktops, woken by apt | yes | 8 / 5, short | none | see below | leave |
| networkd-dispatcher | runs scripts when the network changes. Not started on 24.04, on 26.04 for chrony | yes | – / 19 | none | only itself | leave |
| open-iscsi, open-vm-tools | not started: no iSCSI disk, not VMware | – | 0 | none | only itself (open-iscsi) | leave |
| rsyslog | second copy of the logs | yes, then `syslog` | 5 / 6 | none | only itself | **remove** (topic 18) |
| landscape-common | one line block for the login screen, 0.3 s | yes | – | none | 14 to 16 Python packages | leave |
| sysstat | a sample every 10 minutes | yes | – | none, local | only itself | leave |
| lxd-installer | waits on a local socket, installs LXD when somebody calls it | yes | 0 | only when called. The socket is open to root and the group `lxd` | `ubuntu-server` | leave. Never put a user into the group `lxd` |
| pollinate (24.04) | random numbers at the first boot, once | no | – | `entropy.ubuntu.com`, one time, before you arrive | `ubuntu-server` | leave |
| polkitd, cron, unattended-upgrades | needed by others, or useful | no / yes / yes | 2 to 16 | – | others depend on it | leave |

- **Listeners.** After the first boot only sshd (22) and the local resolver (`127.0.0.53`, `127.0.0.54`) listen (**lab data**, topic 23's first contact; table of sockets in topic 21). So nobody outside can reach any of these daemons.
- **Memory.** All daemons that this box does not need held about 50 MB together (24.04: multipathd 22, udisks2 9, ModemManager 8, rsyslog 5; 26.04: networkd-dispatcher 19, ModemManager 14, udisks2 9, rsyslog 6, multipathd 4). Part of that is file cache that the kernel can take back.
- **Side effects of a removal.** `purge modemmanager udisks2 packagekit fwupd bolt` with automatic clean-up takes 62 (24.04) and 57 (26.04) packages, among them `ubuntu-server`, `software-properties-common` and **`jq`**. Removing the metapackage `ubuntu-server` alone does not make other packages "unused" (simulation: nothing but the libraries of the removed program goes).
- **A default unit that fails by itself.** `fwupd-refresh.service` ended with an error on both rehearsal machines, because `cdn.fwupd.org` was not reachable. A failed unit makes `systemctl is-system-running` say `degraded` (topics 18, 23). It is the only default unit that failed on its own there.
- **Security value.** Local root holes in such programs do exist: udisks CVE-2025-6019, snapd CVE-2026-3888 (topic 11). To use one, an attacker must already run code on the box and reach the program over a local socket or D-Bus. Xray in topic 8's sandbox (`RestrictAddressFamilies=AF_INET AF_INET6`, `NoNewPrivileges=yes`) cannot open such a socket. So the sandbox does this job better than a removal.

**Commands, standard Ubuntu images**
```sh
sudo env DEBIAN_FRONTEND=noninteractive apt-get purge -y rsyslog              # recommended, topic 18
sudo systemctl disable --now motd-news.timer fwupd-refresh.timer              # optional
```
Check: `systemctl is-enabled motd-news.timer` prints `disabled`. `dpkg -s rsyslog` reports that it is not installed. Undo: `systemctl enable --now …`, `apt-get install rsyslog`.

### Inferences
- "Remove everything I do not know" is a habit from servers with users. Here it adds steps that can fail and a state that nobody tested, for 50 MB.
- A short package list would also be a fingerprint, but only for somebody who is already on the box.

### Gaps
- Providers add their own agents (monitoring, backup, password reset). Topic 12 has to say which. Do not remove an unknown agent without asking the person.

## 7. The smallest package set for the minimal images

### Takeaway
`ufw`. Nothing else is a must. Add `unzip` if you use the official Xray installer.

### Cited Findings

| Package | Why | Download | On disk | Needed? |
|---|---|---|---|---|
| `ufw` (brings `iptables` and five small libraries) | the firewall of topic 2 | together with `unzip` 0.9 MB, 8 packages | 4.3 MB (24.04), 4.4 MB (26.04) | **must** |
| `unzip` | the official installer calls it and installs it itself when it is missing (topic 8) | | | only for that installer. It is missing on the standard images too |
| `nano`, `less`, `iputils-ping` | for a person at the console | with the two above 1.4 MB, 11 packages | 5.6 to 5.9 MB | nice |
| `needrestart` | restarts services after a library update | 11 MB, 13 packages | 56 MB | nice, topic 3: with regular reboots not needed |
| `cron`, `logrotate` | no job needs them: use timers, and nothing large is left to rotate | 0.1 MB each | 0.3 MB each | no |
| `rsyslog` | – | 0.55 MB | | no |
| `update-notifier-common` | reboot flag for libraries, apt cache | 1.1 MB (24.04), 0.4 MB (26.04) | | no, clean the cache once |

All sizes **lab-tested** (simulation with the package lists of 2026-12-22, `--no-install-recommends`).

- **Time:** the install of `ufw unzip` ran 2.6 s (24.04) and 4.5 s (26.04) on this host's processor. Approximate: the last step of ufw failed there because of an artefact of my copies.
- Present on the minimal images: `curl`, `wget`, `python3`, `openssl`, `ss`, `ip`, `tar`, `xz`, `sha256sum`, `flock`, `timeout`, `systemd-run`, `mkswap`, `swapon`, `findmnt`, `growpart` (**lab-tested**).
- Missing there: `jq less nano vim ping dig tcpdump lsof htop tmux rsync git gpg nft crontab logrotate needrestart zstd unzip ufw iptables` (**lab-tested**).
- **Without `unzip`:** `python3 -m zipfile -e <file>.zip <folder>` unpacks a zip file on all four images. It drops the execute bit, so follow with `chmod 755 <folder>/xray` (**lab-tested**). Then nothing has to be installed on the standard images.
- **No boot image.** Neither minimal image has `initramfs-tools`, `dracut` or `zstd` (**verified**, package lists). So a kernel update there builds no initrd, topic 18's fault cannot happen, and `find /boot -name 'initrd.img-*'` should print nothing at all (inference, not booted).
- Debian 13 (topic 19): `ufw` and `unzip` are missing in the official images, `curl` is there. Same line.

```sh
sudo env LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends ufw
```
Check: `dpkg-query -W -f '${db:Status-Abbrev}\n' ufw` prints `ii `. Undo: `apt-get purge ufw`, only after the firewall is off.

### Inferences
- Ask for the tool (`command -v ufw`), not for the image name. Then standard, minimal and Debian need one code path.

### Gaps
- An exact install time on a real minimal server.

## 8. Package runs without a terminal, and noise

### Takeaway
One command prefix and a closed stdin silence everything. Do not hide output with `-qq` or `2>/dev/null`: the exit code and the last lines are the only sign of a fault.

### Cited Findings

**The command line** (topics 3 and 15, plus the locale and quieter output)
```sh
sudo env LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a \
  apt-get -y -q -o DPkg::Lock::Timeout=600 -o Dpkg::Use-Pty=0 \
  -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold \
  full-upgrade </dev/null
```

**What can ask or make noise, one by one**

| Source | Without a setting, without a terminal | Setting | Result of my test |
|---|---|---|---|
| debconf questions | no hang with a closed stdin, but 12 (24.04) and 18 (26.04) lines "unable to initialize frontend". 24.04 ends at the Teletype frontend, 26.04 at Noninteractive | `DEBIAN_FRONTEND=noninteractive` | silent, the default answers are used |
| dpkg: changed config file | **stops**: exit 1, "end of file on stdin at conffile prompt", the package stays half configured (`iU`). `DEBIAN_FRONTEND` does not help | the two `Dpkg::Options` | keeps your file, the new one lies next to it as `<file>.dpkg-dist` |
| ucf: config files made by scripts (for example for chrony) | exit 0, noise, 24.04 prints the question | `DEBIAN_FRONTEND=noninteractive` is enough | keeps your file, new one as `<file>.ucf-dist`. `UCF_FORCE_CONFFOLD` is not needed |
| needrestart | Ubuntu: restarts services by itself (the hook calls it with `-m u`). Debian: only lists (topic 3) | nothing on Ubuntu, `NEEDRESTART_MODE=a` does no harm | about 10 lines of report, no question |
| locale | 34 to 82 lines of warnings | `LC_ALL=C.UTF-8` | silent |
| progress bars | long lines "(Reading database ... 5%" | `-o Dpkg::Use-Pty=0` | one line |
| boot loader question of `grub-pc` | does not appear: `grub-pc/cloud_style_installation` is `true` in all standard images | nothing | – |
| Ubuntu Pro messages | the hook is bound to the program `apt`, not to `apt-get` | use `apt-get` | no message |
| apt-listchanges (Debian images) | shows news, does not wait (topic 19) | `DEBIAN_FRONTEND=noninteractive` selects a silent way, `APT_LISTCHANGES_FRONTEND=none` switches it off — [apt-listchanges(1)](https://manpages.ubuntu.com/manpages/resolute/man1/apt-listchanges.1.html) | not tested |
| man-db trigger | runs after each install | nothing | 0.07 to 0.08 s. A full rebuild takes 1.8 to 2.6 s |
| PackageKit hook | a D-Bus call with a limit of 4 s | nothing | – |

Rows without another source: **lab-tested** in copies of both standard images, or **verified** in `/etc/apt/apt.conf.d/` and the programs.

Details that matter:
- `DEBIAN_FRONTEND=noninteractive`: "never interacts with you at all, and makes the default answers be used for all questions" — [debconf(7)](https://manpages.ubuntu.com/manpages/noble/man7/debconf.7.html) (**verified**).
- `confdef` first, then `confold`: take dpkg's default when there is one, otherwise keep the old file — [dpkg(1)](https://manpages.ubuntu.com/manpages/noble/man1/dpkg.1.html) (**verified**).
- **Do not use `-qq`.** apt-get(8): "you should never use -qq without a no-action modifier […] as APT may decide to do something you did not expect" — [apt-get(8)](https://manpages.ubuntu.com/manpages/noble/man8/apt-get.8.html) (**verified**). One `-q` is made for logs.
- **`--assume-no` is not a dry run.** `apt-get install --assume-no unzip` installed the package, because apt only asks when more than the named packages change (**lab-tested**). Use `-s`.
- Variables in front of `sudo` are lost, except `LC_*` (topic 15). Put them behind `sudo env`.
- Trap: never set `NEEDRESTART_UI`. It switches Ubuntu's mode off, and then needrestart only lists (**verified**, `/usr/sbin/needrestart`).

**Repair after a stopped run**
```sh
sudo env LC_ALL=C.UTF-8 DEBIAN_FRONTEND=noninteractive DPKG_FORCE=confdef,confold dpkg --configure -a </dev/null
```
- Repairs the half-configured package, exit 0 (**lab-tested**, both releases). `dpkg --audit` must print nothing afterwards.
- The next apt run says `needrestart is being skipped since dpkg has failed`, even when that run was fine: the marker `/run/needrestart/errored` is still there (**lab-tested**). A reboot removes it.

**Login scripts (MOTD)**
- PAM runs all scripts of `/etc/update-motd.d` once for each new SSH connection, also for `ssh <host> <command>` (topic 22; Ubuntu's patch of `pam_motd`, **verified**). A `~/.hushlogin` does not stop them. Sessions over a shared connection do not run them again: topic 22 measured 0.2 s.
- Measured on this host's processor, not emulated: all 13 scripts together 0.36 s (24.04) and 0.38 s (26.04). 0.3 s of that is `50-landscape-sysinfo`. It stores its answer for a minute, and a second login within that minute takes 0.06 to 0.10 s. The seconds in topic 22 came from emulation (**lab-tested**).
- One case is slower: when the package lists changed, the first login runs `apt-check`: 1.9 s and 169 MB of memory (**lab-tested**, memory from topic 18). That is about once a day.
- What to do: nothing on the server. Use one shared connection (topics 14, 15). If you want it anyway: `chmod -x /etc/update-motd.d/<script>`. It survives package upgrades (**lab-tested** with my own test package on both releases), except for `50-landscape-sysinfo`, which is a link. Do not edit `/etc/pam.d/sshd`.

**`.bashrc`**: the default file starts with "If not running interactively, don't do anything" (**verified**, `/etc/skel/.bashrc`). Aliases and `PATH` lines there do not reach a tool. On Debian a normal user has no `/usr/sbin` in `PATH` (topic 19): use `sudo` or full paths.

### Inferences
- `</dev/null` is the most important part. It turns every question that I did not think of into an error or a default instead of a hang. A time limit around the call (topic 15) covers the rest.

### Gaps
- Live test: the first full upgrade with an edited config file, `sshd_config` for example, on both releases. Here only my own test packages were used.

## 9. File limits

### Takeaway
Round 1 was right. The unit's `LimitNOFILE=` counts. `/etc/security/limits.conf` does not apply. Nothing to do.

### Cited Findings
- `/etc/security/limits.conf` says in its first lines, on both releases: "This file sets the resource limits for the users logged in via PAM. It does not affect resource limits of the system services." (**verified**)
- It is read by `pam_limits`, which only these files load: `sshd`, `login`, `su`, `sudo`, `sudo-i`, `runuser`, `cron` (26.04 also `remote`) in `/etc/pam.d` (**verified**). So it applies to a job started by cron or `runuser`, not to a systemd service.
- systemd: "`DefaultLimitNOFILE=` defaults to 1024:524288" (soft : hard), a unit overrides it with `LimitNOFILE=` — [systemd-system.conf(5)](https://manpages.ubuntu.com/manpages/noble/man5/systemd-system.conf.5.html) (**verified**).
- Go programs raise their own soft limit to the hard limit at the start — [Go, syscall/rlimit.go](https://github.com/golang/go/blob/release-branch.go1.26/src/syscall/rlimit.go) (**verified**). So Xray would get 524287 even without a line in its unit. The official unit sets `LimitNOFILE=1000000` (topic 8).
- One user needs far less: topic 18 counted 8 to 29 open files under load.

Check: `systemctl show xray -p LimitNOFILE` prints `LimitNOFILE=1000000`, and `grep 'open files' /proc/$(systemctl show xray -p MainPID --value)/limits` shows what the process has.

### Inferences
- Advice to edit `limits.conf`, `DefaultLimitNOFILE=` or `fs.file-max` for a proxy is copied from old guides. It has no effect here.

### Gaps
- None.

## 10. Tools that guides recommend and this box does not need

| Tool or setting | Verdict | Why | Source |
|---|---|---|---|
| haveged | obsolete | "Starting from Linux kernel v5.4, the HAVEGED inspired algorithm has been included in the Linux kernel", and since 5.6 `/dev/random` no longer blocks. All four systems have 6.1 or newer | [haveged README](https://github.com/jirka-h/haveged/blob/master/README.md), **verified** |
| rng-tools | not needed | the same reason | own knowledge |
| irqbalance | pointless on one processor, not worth it on two | it ends itself: "Balancing is ineffective on systems with a single cpu. Shutting down". Ubuntu dropped it from the default in 24.04: it does "usually not make as much sense for virtual guests" | [irqbalance.c](https://github.com/Irqbalance/irqbalance/blob/master/irqbalance.c), [24.04 release notes](https://documentation.ubuntu.com/release-notes/24.04/), **verified** |
| tuned | overkill | a Python service that needs polkit. Its `virtual-guest` profile sets little more than `vm.dirty_bytes` and `vm.swappiness = 30` | [tuned.conf](https://github.com/redhat-performance/tuned/blob/master/profiles/virtual-guest/tuned.conf), **verified** |
| preload | wrong tool | "adaptive readahead daemon": loads often used programs early. This box runs one | package description, **verified** |
| ntpdate, a cron job for the time | obsolete | section 2 | **verified** |
| `echo 3 > /proc/sys/vm/drop_caches` in cron | harmful | "Use of this file can cause performance problems […] use outside of a testing or debugging environment is not recommended" | [vm.rst](https://github.com/torvalds/linux/blob/v7.0/Documentation/admin-guide/sysctl/vm.rst), **verified** |
| `vm.vfs_cache_pressure=50` | no effect worth having | a small box with one program has few files to cache | vm.rst for the meaning (**verified**), the verdict is an inference |
| `noatime` in fstab | no effect worth having | section 5 | **verified** |
| zram "because memory is small" | overkill | section 1 | |
| `limits.conf` with `nofile 1000000` | no effect | section 9 | |

## Live tests for a later lab round

1. **Swap against the cut-off boot image, 26.04** (section 1). The most important one.
2. **The swap line glued to the root line, both releases** (section 1): does `/` stay read-only?
3. A missing swap file at boot (section 1).
4. TCP 4460 blocked on 26.04 (section 2).
5. How long `sudo` stalls on 24.04 without a resolver (section 3).
6. A real full upgrade with an edited packaged config file and the command line of section 8.

## For other topics

- **Topics 8 and 20 (Xray unit):** once a swap file exists, `MemoryMax=` alone no longer makes a leaking Xray restart soon. Its pages go to swap first. `MemorySwapMax=0` next to it keeps Xray out of swap: it restarts at the limit, and its keys are not written to the swap file. [systemd.resource-control(5)](https://github.com/systemd/systemd/blob/v255/man/systemd.resource-control.xml) (**verified** that the two limits are separate), the effect needs a live test.
- **Topic 9 (alarms):** `NTPSynchronized` stays `yes` for up to nine hours after the time servers are gone. `fwupd-refresh.service` can turn a healthy box `degraded`: stop its timer or put it on the list of harmless units.
- **Topic 13 (privacy, teardown):** contacts of an untouched standard image: `motd.ubuntu.com`, `contracts.canonical.com`, `api.snapcraft.io`, `cdn.fwupd.org`, `changelogs.ubuntu.com`, the time servers, the package mirror. The swap file can hold pieces of memory: when the server goes, delete `/swapfile` too, or let the provider wipe the disk.
- **Topics 17 and 18 (checks after a reboot):** add "the root file system is writable": `findmnt -no OPTIONS /` begins with `rw`. The unit that remounts the root reports success even when nothing changed (section 1), so ask directly.
- **Topic 17 (checks):** `findmnt --verify` crashes on 26.04 for a line that is too short (exit 139). A check must treat every exit code other than 0 as "not clean", and compare with the run before the change. `growpart --dry-run` is the opposite: exit code 1 is good.
- **Topic 18 (boot image):** minimal images have no dracut, no initramfs-tools and no `zstd`, so the fault does not exist there. The dracut line is needed only where `command -v dracut` finds something.
- **Topic 15 (parsing):** 26.04's coreutils translate `date` and change `sort` with the client's `LC_*` variables. `LC_ALL=C.UTF-8` in every call, not only in calls with `sudo`.
- **Topic 12 (providers):** Linode has a swap disk, Azure advises against swap on the system disk. Open: Hetzner, OVH, Contabo, Oracle.
- **Topic 5 (cloud-init):** with cloud-init off, a larger disk no longer grows by itself: `growpart` and `resize2fs` by hand.

## How this was tested, and what was not

- Copies of the four root file systems as overlay folders, commands run with `chroot`. The machine images of topic 21, the disks and journals of topics 22 and 23, read-only. Kernel, systemd, OpenSSH, util-linux and Go source from GitHub, manual pages from manpages.ubuntu.com.
- Nothing was booted and no swap was switched on in this topic. "Survives a reboot" comes from topics 22 and 23.
- Not reachable: `bugs.launchpad.net` (the proposal to put systemd-oomd on Ubuntu Server, LP #2139289, could not be read), the text of DigitalOcean's guides, all Debian sites.
- The install time on the minimal images is approximate. The copies lacked some links of `/etc/alternatives`, so the last step of ufw failed.
