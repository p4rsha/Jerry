# 06: Kernel and network stack: sysctl, modules, BBR, conntrack, limits, panic behaviour

Research date: 2026-12-22. Scope: a small VPS that runs only Xray on TCP 443, set up once, nobody looks after it. Releases: Ubuntu 24.04 (kernel 6.8), Ubuntu 26.04 (kernel 7.0), Debian 13 (6.12), Debian 12 (6.1).

How the facts were checked. **verified**: read in kernel, systemd, dracut, Go or Xray source, in the unpacked cloud images, or on the linked page. **lab-tested**: run here in private network and mount namespaces on the sandbox kernel 6.18.44 (no real server, no booted guest), or "lab-tested (topic N notes)" for the booted guests of other topics. "Live dump" means the full `sysctl -a` output of the booted 24.04 and 26.04 guests of topics 22 and 23 (2 GB RAM), read from copies of their disks. **own knowledge**: not checked. Debian kernel options were read for the normal kernel (`linux-image-amd64`). The `genericcloud` images use the smaller `linux-image-cloud-amd64`, whose options were not readable (topic 19 notes), so Debian needs one look at the real server: live tests 1 and 7.

## Summary for the report

**The whole job is one file with four lines, plus one line on servers with 1 GB of memory.** Everything else in the usual lists is already the default, does nothing on this box, or does harm (table at the end of section 0).

```
# /etc/sysctl.d/99-zz-<tool>.conf      root:root 0644, the same on all four releases
net.ipv4.tcp_congestion_control = bbr
net.ipv4.tcp_mtu_probing = 1
net.mptcp.enabled = 0
kernel.panic = 10
```

- **BBR** is the only tuning line with a large effect. In a test link (100 Mbit/s, 150 ms) with 0.1 % packet loss one connection reached 71 Mbit/s with BBR and 7 with the default. On a clean link the default is a little faster. The write loads the kernel module by itself.
- **`fq` is not needed.** BBR paces its packets without it. On 26.04 the setting never reaches the network card, because the card is already up when the file is read.
- **`tcp_mtu_probing`** repairs connections that would hang for ever on a path that swallows large packets (tested: 0 bytes in 25 s without it, everything after 6.6 s with it).
- **`kernel.panic`**: after a crash the default kernel stops and waits for ever. A crash inside the network receive code always ends like that. With 10 the server restarts.
- **1 GB servers with ufw or nftables** can track only about 7,600 connections. One modprobe line raises this to 65,536.

**What the author's two statements mean here**

1. *No liability.* The four lines hold no secret, need no download, and change nothing in how the server answers a connection attempt (tested with seven kinds of probe). The popular lists do the opposite: the buffer lines of Hiddify, Amnezia and hwdsl2 change two numbers in every answer (tested). One packet is enough to tell such a server from an untouched one. Never install a foreign kernel to get "BBRv3": that is one more trusted download, and automatic updates no longer cover it.
2. *Throwaway box.* Nothing here needs upkeep. No boot parameters, no lists of blocked modules, no memory tuning, no file limits. The classic hardening list changes almost nothing on a box with one admin, one service and one network card. Sandboxing the Xray unit (topic 8) does more than all of these lines together.

**Three traps for the tool**

- Redirect settings written with `all` and `default` do not reach the real network card on 26.04, and never for IPv6. Only the form with `*` works.
- `sysctl --system` changes settings that are not yours. Use `sysctl -p <own file>`.
- On 26.04 the first kernel update copies your file into the boot image (initrd). If you later delete the file, the old values come back at every boot until the boot image is rebuilt.

**Not proven:** no test on a real long-distance path; no crash test. Loading BBR without a module file and the modprobe line for connection tracking were read in the source, not tried on a booted server.

## Corrections to round 1

Files: 04 = `04-system-basics.md`, 05 = `05-network-xray-runtime.md`, 06 = `06-monitoring-backup.md`, 07 = `07-baselines-tools.md`.

- Round 1 (05, item 5.03) said: load `tcp_bbr` and `sch_fq` with `/etc/modules-load.d/bbr.conf` | Correct: not needed. Writing `net.ipv4.tcp_congestion_control = bbr` makes the kernel load the module itself, because `systemd-sysctl` runs as root with all rights | Source: `tcp_ca_find_autoload()` in [tcp_cong.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/net/ipv4/tcp_cong.c), same in 6.1, 6.12, 7.0 (verified; the reboot without the module file needs a live test)
- Round 1 (05, item 5.03) said: set `default_qdisc = fq`, it applies after a reboot | Correct: on 26.04 it never reaches the network card, also not after a reboot. And BBR does not need it | Source: section 1; lab-tested (topic 23 notes)
- Round 1 (05, items 5.03, 5.07, 5.08; 07, B10) said: apply with `sysctl --system` | Correct: `sysctl -p <own file>`. `--system` runs every file again. On 26.04 that resets `kernel.core_pattern`, which `apport` had set at boot, and it reads `/etc/sysctl.conf`, which nothing reads at boot on 26.04 and Debian 13 | Source: section 3; lab-tested (topics 21, 22, 23 notes)
- Round 1 (05, item 5.08) said: turn redirects off with the keys `all` and `default` | Correct: `all` changes no network card, `default` only cards that have no address yet. On 26.04, and for IPv6 everywhere, the real card keeps the value 1. Write `net.ipv4.conf.*.accept_redirects = 0` and the same for `ipv6` | Source: section 3, lab-tested here and in topics 22 and 23
- Round 1 (05, item 5.08) said: also set `secure_redirects` and `send_redirects` to 0 | Correct: both do nothing on a server that does not forward packets | Source: `__ip_do_redirect()` (looks at `secure_redirects` only when `shared_media` is off, it is on) and `__mkroute_input()` in [route.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/net/ipv4/route.c), `ip_forward()` in [ip_forward.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/net/ipv4/ip_forward.c) (verified)
- Round 1 (05, item 5.08) said: `kptr_restrict = 1` is a real change on Debian | Correct: it hides nothing new. With 0 the kernel prints only scrambled addresses, and the symbol list is closed to normal users anyway | Source: `restricted_pointer()` in [vsprintf.c](https://raw.githubusercontent.com/torvalds/linux/v6.12/lib/vsprintf.c), `kallsyms_show_value()` in [ksyms_common.c](https://raw.githubusercontent.com/torvalds/linux/v6.12/kernel/ksyms_common.c) (verified)
- Round 1 (05, items 5.08; 07, B11) said: set `rp_filter` to 2, or to 1 | Correct: on a server with one network card and one default route the values 0, 1 and 2 behave the same | Source: section 3, lab-tested
- Round 1 (05, item 5.05) said: systemd raises `fs.nr_open` to the maximum since version 240 | Correct: only on 26.04 and Debian 13. On 24.04 and Debian 12 the packages switch that off (`-Dbump-proc-sys-fs-nr-open=false`), the value stays 1,048,576. Still enough | Source: `debian/rules` of the systemd packages 252, 255, 257 and 259; live dumps of 24.04 and 26.04 (verified; Debian 13 not read on a running system)
- Round 1 (05, item 5.06) said: the maximum of `tcp_rmem` is "between 131072 and 32MB" | Correct: 32 MB is the ceiling of kernel 7.0 only. On 6.1, 6.8 and 6.12 it is 6 MB. Live on 2 GB: 6,291,456 (24.04) and 14,884,832 (26.04) | Source: `tcp_init()` in [tcp.c 6.12](https://raw.githubusercontent.com/torvalds/linux/v6.12/net/ipv4/tcp.c) and [7.0](https://raw.githubusercontent.com/torvalds/linux/v7.0/net/ipv4/tcp.c); live dumps
- Round 1 (05, item 5.06) said: `net.core.rmem_max` is 4 MB by default | Correct: 212,992 bytes on 6.1, 6.8 and 6.12. 4 MB only on 7.0 | Source: [sock.c](https://raw.githubusercontent.com/torvalds/linux/v6.12/net/core/sock.c); live dumps
- Round 1 (05, item 5.06) said: `tcp_slow_start_after_idle = 0` is a small gain | Correct: no effect at all with BBR. The function returns early for it | Source: `tcp_slow_start_after_idle_check()` in [tcp.h](https://raw.githubusercontent.com/torvalds/linux/v6.8/include/net/tcp.h) (verified)
- Round 1 (05, item 5.06) said: leave `tcp_max_syn_backlog`, SYN cookies cover floods | Stronger: with SYN cookies on (default) the kernel never reads this value | Source: `tcp_conn_request()` in [tcp_input.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/net/ipv4/tcp_input.c) (verified, all four)
- Round 1 (05, item 5.07) said: the connection tracking limit needs a modules-load.d file and a sysctl file | Correct: that works, but one line in `/etc/modprobe.d` does the same and cannot be skipped by the boot order | Source: section 6 (verified in source, needs a live test)
- Round 1 (07, B10) said: systemd's default for `fs.protected_regular` is 1, and for `kernel.sysrq` 16 | Correct: `protected_regular` is 2 on all four releases. The packages of Debian and Ubuntu ship `sysrq` 438, Ubuntu then sets 176 | Source: `/usr/lib/sysctl.d/50-default.conf` of the 26.04 image, live dumps, topic 19 notes
- Round 1 (07, B14; checklist 7.5) said: blocking dccp, sctp, rds, tipc, atm and can is recommended | Correct: optional. The Xray unit of topic 8 already blocks all of them except sctp and dccp | Source: section 5
- Round 1 (06, item 21) said: Ubuntu's `kernel.panic` "may already be non-zero on some images" | Correct: 0 on both official images, and `CONFIG_PANIC_TIMEOUT=0` in the kernels of all four releases | Source: live dumps; kernel configs (section 8)
- Round 1 (04, item 3; checklist 5.2) said: `vm.swappiness` 10 to 20 is recommended | Correct: no evidence that it helps here. Leave 60. Topic 4 has the last word | Source: section 9

Confirmed, with evidence (round 1 had marked these as unverified):

- The TCP settings under `net.ipv4` also apply to IPv6: "tcp_* settings under ipv4/ also apply to IPv6" ([ip-sysctl](https://raw.githubusercontent.com/torvalds/linux/v7.0/Documentation/networking/ip-sysctl.rst)).
- BBR version 3 is not in the main kernel. `tcp_bbr.c` is still the algorithm of 2016 in 6.1, 6.8, 6.12, 7.0 and today's master.
- Go takes its listen queue from `somaxconn` (`net/sock_linux.go` of Go 1.24.7).
- `tcp_tw_recycle` no longer exists (absent in both live dumps).
- A `-` in front of a key also works in the `sysctl` command: "any attempts to set the value that fail will be ignored" (sysctl.conf(5) of 24.04 and 26.04).
- `dmesg_restrict` is on in Debian 12 and 13 (`CONFIG_SECURITY_DMESG_RESTRICT=y`), `fs.protected_fifos`/`protected_regular` are 1 and 2 on both Ubuntu releases (live dumps).
- TCP timestamps use a random offset per connection ([ip-sysctl](https://raw.githubusercontent.com/torvalds/linux/v6.8/Documentation/networking/ip-sysctl.rst), `tcp_timestamps` = 1).
- systemd-networkd handles IPv6 router messages itself and sets the kernel's `accept_ra` to 0 for its cards (`networkd-sysctl.c`, 255, 257, 259).

## Checklist rows

6.1 | BBR | rec | once | built-in | file line `net.ipv4.tcp_congestion_control = bbr` | lab-tested (effect here; setting in topics 22, 23) | No modules-load.d file, no `fq`. The one tuning line that is worth it.
NEW | `net.core.default_qdisc = fq` | opt | once | – | nothing | verified, lab-tested (topic 23) | BBR paces without it. Has no effect on the network card on 26.04.
6.2 | `net.ipv4.tcp_mtu_probing = 1` | rec | once | built-in | file line | lab-tested | Acts only on a connection that is already stuck. Then it saves it.
6.3 | Connection tracking limit 65,536 | rec (only RAM up to 1 GiB and a firewall that tracks) | once | script | file `/etc/modprobe.d/<tool>.conf`: `options nf_conntrack hashsize=8192` | verified, needs a live test | Default about 7,600 on "1 GB". Above 1 GiB of RAM: write nothing.
6.4 | Open-file limits | opt | once | built-in | nothing | verified | Never set `fs.file-max` or `fs.nr_open`: the usual values lower them.
6.5 | Redirects off | opt | once | built-in | two file lines, only in the form with `*` | lab-tested | Little value: a neighbour who can fake them can do worse. Harmless.
6.5 | Other kernel hardening lines | opt | once | – | nothing on Ubuntu. Debian: `kernel.yama.ptrace_scope = 1` if you like | verified | The rest is already default or does nothing here (table in section 3).
6.6 | `rp_filter` | opt | once | – | nothing | lab-tested | 0, 1 and 2 behave the same with one network card.
6.7 | `log_martians`, `tcp_timestamps = 0` | opt | – | – | nothing | lab-tested | The first fills logs nobody reads. The second slows the server under a SYN flood and marks it.
7.5 | Block rare network modules | opt | once | script | nothing; or two lines for `sctp` and `dccp` | verified | The sandbox of the Xray unit blocks the other families.
7.6 | Block rare filesystem modules | opt | – | – | nothing | own knowledge | Mounting needs root. Who is root needs no such bug.
8.11 | `sockopt.tcpcongestion` in the Xray config | opt | once | – | nothing | verified | Not needed when the system default is `bbr`.
9.21 | Watch the connection table | opt | ongoing | – | nothing | verified | Solved by 6.3.
9.24 | `kernel.panic = 10` | rec | once | built-in | file line | verified, needs a live test | Default: hang for ever. Works for crashes after the start, not for a broken boot image (topic 18).
NEW | `kernel.panic_on_oops = 1` | opt | once | built-in | nothing | verified | Reboots also after smaller kernel faults. Can turn a limping server into a reboot loop.
NEW | `net.mptcp.enabled = 0` | rec | once | built-in | file line | lab-tested | Xray 25.3.6 to 26.9.30 opened Multipath TCP ports by default. Works for every program, whatever its config says.
NEW | Drop TCP packets with IP options (CVE-2026-98432) | opt | once | script | topic 2 decides | lab-tested | Only useful until the first kernel update and reboot.
5.2 | `vm.swappiness` and other memory settings | opt | – | – | nothing (topic 4 decides) | verified | No setting here is needed for 1 GB and Go.
NEW | Apply with `sysctl -p <own file>` | must | once | script | command | lab-tested (topics 22, 23) | Never `sysctl --system`.
NEW | 26.04: rebuild the boot image when the sysctl file changes or goes away | rec | once | script | command `update-initramfs -u -k all` | lab-tested (content of the image), needs a live test (effect) | Otherwise the old values come back at each boot.
NEW | Larger send buffer `net.ipv4.tcp_wmem = 4096 16384 16777216` | opt | once | built-in | nothing | lab-tested | Helps only one single large download over a fast and long path (section 2).
NEW | No "network optimisation" list | must | – | – | nothing | verified, lab-tested | Mostly defaults of today. Some lines lower limits. Big buffers mark the server.
NEW | No foreign kernel for BBRv3 | must | – | – | nothing | verified | One more trusted download, outside the automatic updates.
NEW | No boot parameters | opt | – | – | nothing | verified | `mitigations=off` and `lockdown=` bring nothing here.
NEW | Read the values back after the reboot | rec | once | script | command (section 0) | lab-tested (topics 22, 23) | The boot service ends with success even when a key was skipped.

## 0. The file: how to write, apply, check and undo it

**File.** `/etc/sysctl.d/99-zz-<tool>.conf`, owner `root:root`, mode 0644. No secrets, readable by everybody is fine.

```
# BBR: keeps its speed on long paths that lose packets
net.ipv4.tcp_congestion_control = bbr
# find a smaller packet size when a connection is stuck
net.ipv4.tcp_mtu_probing = 1
# no Multipath TCP
net.mptcp.enabled = 0
# restart 10 seconds after a kernel crash (default: hang for ever)
kernel.panic = 10
```

- Comments stay on their own lines. A comment behind a value becomes part of the value. The kernel then refuses the congestion control line, `systemd-sysctl` prints "ignoring" and ends with exit code 0, and the server stays on `cubic`. Lines with a number survive it (lab-tested here with the programs of 24.04 and 26.04).
- The name starts with `99-zz-` because the last file name wins. On 24.04 `99-sysctl.conf` is a link to `/etc/sysctl.conf`, where providers and guides add lines (topic 21 notes).
- Never write to `/etc/sysctl.conf`: nothing reads it at boot on 26.04 and Debian 13 (topics 19 and 21).
- The file is the same on all four releases. None of the four values is the default on any of them (live dumps; kernel configs of Debian, section 8).

**Second file, only if the server has at most 1 GiB of RAM (`MemTotal` in `/proc/meminfo` up to 1,048,576 kB) and a firewall that tracks connections** (ufw, or nftables with `ct state`): `/etc/modprobe.d/<tool>.conf`, `root:root`, 0644:

```
options nf_conntrack hashsize=8192
```

**Apply now** (as root): `sysctl -p /etc/sysctl.d/99-zz-<tool>.conf`. The second file works from the next boot on. For the running system: `sysctl -w net.netfilter.nf_conntrack_max=65536` (only after the firewall is on).

**Order.** After the preflight (a container cannot do most of this), before the final reboot. No risk of a lockout: open connections keep their settings.

**Read-only check** (no root needed; on Debian a normal user has no `/usr/sbin` in the path, so read the files):

```
cat /proc/sys/net/ipv4/tcp_congestion_control /proc/sys/net/ipv4/tcp_mtu_probing /proc/sys/net/mptcp/enabled /proc/sys/kernel/panic
# done when it prints:  bbr  1  0  10
cat /proc/sys/net/netfilter/nf_conntrack_max      # done when it prints 65536 or more (no such file = no tracking = fine)
```

Compare the values, not the exit code. For a key that does not exist, `systemd-sysctl` (the program that runs at boot) prints a warning and still ends with exit code 0. `sysctl -p` ends with 1. Both still write the other lines (lab-tested with the programs of 24.04 and 26.04).

**Undo.** Delete the file. On 26.04 also run `update-initramfs -u -k all` (next paragraph). Reboot. Without a reboot: `sysctl -w net.ipv4.tcp_congestion_control=cubic net.ipv4.tcp_mtu_probing=0 net.mptcp.enabled=1 kernel.panic=0`.

### When do settings take effect at boot?

| Step | What happens | Release |
|---|---|---|
| 1 | Kernel starts with its built-in defaults | all |
| 2 | The boot image (initrd) runs its own `systemd-sysctl` with the files that were packed into it. Then it brings the network up | 26.04 only |
| 3 | `systemd-modules-load` loads the modules listed in `modules-load.d` | all |
| 4 | `systemd-sysctl` reads all `sysctl.d` files. Same key twice: the last file name wins | all |
| 5 | For each network card udev runs `systemd-sysctl` again, only for lines that match this card. Lines with `*` reach the card here | all |
| 6 | ufw starts and writes the nine keys of `/etc/ufw/sysctl.conf` (redirects and `log_martians`, only as `all` and `default`, and three ICMP keys). It comes after step 4, so it wins | if ufw is on |
| 7 | networkd sets a few keys per card (for example `accept_ra = 0`) | where networkd is used |
| 8 | `apport` sets `kernel.core_pattern` | Ubuntu |

Sources: unit files and `99-systemd.rules` of systemd 252, 255, 257, 259 (verified); boot order in booted guests (topics 20, 22, 23 notes); networkd: [networkd-sysctl.c](https://raw.githubusercontent.com/systemd/systemd/v259/src/network/networkd-sysctl.c) (verified).

### New on 26.04: the boot image keeps a copy of your file

- The boot image of the 26.04 cloud image contains `systemd-sysctl.service` and the files of `/usr/lib/sysctl.d` (listed from the disk of topic 23, `initrd.img-7.0.0-48-generic`). It has no file from `/etc/sysctl.d`.
- When the server builds a new boot image, dracut runs in "host-only" mode, because no configuration file says otherwise (`/usr/bin/dracut`: "hostonly shell variable defaults to "-h" if not specified"). In this mode it also packs `/etc/sysctl.conf` and `/etc/sysctl.d/*.conf` (`/usr/lib/dracut/modules.d/11systemd-sysctl/module-setup.sh`).
- **lab-tested** here with the tree of the 26.04 image in a private overlay: `dracut --force --no-kernel` packed the test file `etc/sysctl.d/99-zz-test.conf`. With `--no-hostonly` it did not.
- A new boot image is built with every kernel update, so within weeks on a server that updates itself.
- Effect 1, harmless: the values are written twice. In the boot image the line for `bbr` fails, because `tcp_bbr` is not in there. `systemd-sysctl` treats a missing file as a warning, not as an error ([sysctl.c](https://raw.githubusercontent.com/systemd/systemd/v259/src/sysctl/sysctl.c), `sysctl_write_or_warn()`). The second run sets it.
- Effect 2, a trap: if the tool later deletes the file or drops a line, the copy still writes the old value at every boot. Keys that no other file sets keep that value. So after any change or removal: `update-initramfs -u -k all`.
- 24.04 and Debian use initramfs-tools, which packs no sysctl file (no match for `sysctl` under `/usr/share/initramfs-tools` in the 24.04 image; Debian: inference).
- **Needs a live test** (26.04): write the file, run `update-initramfs -u -k all`, delete the file, reboot, read `net.mptcp.enabled`. Expected: 0. Run `update-initramfs -u -k all` again, reboot. Expected: 1.

### The longer list: what the tool must not write

| Do not | Reason | Section |
|---|---|---|
| `net.core.default_qdisc = fq` | BBR does not need it. On 26.04 it never reaches the network card | 1 |
| A foreign kernel (XanMod and others) for "BBRv3" | One more trusted download, and the automatic updates no longer cover the kernel | 1 |
| `tcp_rmem`, `rmem_max`, `wmem_max` with 16 to 64 MB | No use for Xray. One packet is enough to see it from outside | 2, 11 |
| `fs.file-max`, `tcp_mem`, `tcp_max_tw_buckets`, `rmem_default` from the popular lists | The values are lower than today's defaults, or too big for 1 GB | 2 |
| `tcp_timestamps = 0`, `tcp_sack = 0`, `tcp_window_scaling = 0` | Slower, and visible from outside | 2, 11 |
| `ip_default_ttl`, `icmp_echo_ignore_all = 1` to "hide" the server | Hides nothing, makes it different | 11 |
| `tcp_fastopen = 3` together with `tcpFastOpen` in Xray | Visible cookie, no need | 2, 11 |
| Redirect lines with `all` and `default` only | They do not reach the real card on 26.04, and never for IPv6 | 3 |
| `nf_conntrack_max` in a sysctl file without a module line | Skipped at boot without an error | 6 |
| Conntrack limits in the millions, short conntrack timeouts | Memory for nothing, broken quiet connections | 6 |
| `log_martians = 1` | Fills a log that nobody reads | 3 |
| `kernel.modules_disabled = 1` | Blocks BBR, the firewall and network cards after a restart | 3 |
| Long lists of blocked modules | Break things (snap, EFI partition), protect from nothing here | 5 |
| `softlockup_panic`, `hung_task_panic`, `panic_on_oom` = 1 | A short pause at the provider becomes a restart | 8, 9 |
| `vm.overcommit_memory = 2`, a large `vm.min_free_kbytes` | Programs, even the login, can fail | 9 |
| `mitigations=off` or any other kernel parameter | Less protection, no gain, and a typo keeps the server from booting | 10 |
| `panic=10` on the kernel command line alone | A broken boot image then restarts for ever (topic 18) | 10 |
| `/etc/security/limits.conf` | Has no effect on services | 7 |
| `/etc/sysctl.conf` | Nothing reads it at boot on 26.04 and Debian 13 | 0 |
| `sysctl --system` | Also changes settings that are not yours | 3 |
| A line that only repeats a default | It freezes today's value for all later versions | 2 |

## 1. BBR and `fq`

### Takeaway

BBR (version 1) is a module on all four releases and off by default. One sysctl line switches it on and loads the module. `fq` is not needed. BBR is worth it for a server that is far from its user: on long paths with a little packet loss it is many times faster. On a clean path it brings nothing, and on links with very small buffers it sends about a fifth of the packets twice. Verdict: recommended, not a must. It is about speed only, not about security.

### Cited Findings

**Which BBR.**
- `net/ipv4/tcp_bbr.c` is byte for byte the same file in 6.12 and 7.0. 6.1 and 6.8 differ only in a few lines about registration. All are the algorithm of the 2016 paper ([6.12](https://raw.githubusercontent.com/torvalds/linux/v6.12/net/ipv4/tcp_bbr.c), [7.0](https://raw.githubusercontent.com/torvalds/linux/v7.0/net/ipv4/tcp_bbr.c), verified).
- BBR version 3 lives in a separate Google branch: "intended to enable research collaboration and wider testing" ([README](https://raw.githubusercontent.com/google/bbr/v3/README.md)). In September 2025 a developer of the project wrote that there are no "releases to announce or preview at the moment" ([bbr-dev list](https://groups.google.com/g/bbr-dev/c/kQzIeKgLzQ4)). Today's kernel master still has version 1 (verified).
- Kernels with version 3 exist outside the distributions (for example XanMod, own knowledge). Do not install one from a setup tool. It is a foreign package source with root rights, and `unattended-upgrades` does not update from it: its list has only the distribution's own archives (`/etc/apt/apt.conf.d/50unattended-upgrades` in both images, verified). A server that nobody looks at would keep an old kernel for ever.
- `CONFIG_TCP_CONG_BBR=m`, default `cubic`, on all four (Ubuntu: `linux-buildinfo` packages; Debian: [oracle/kconfigs](https://github.com/oracle/kconfigs), files for 6.1.176 and 6.12.117; verified).

**How the module gets loaded.**
- Writing the sysctl calls `tcp_set_default_congestion_control()`, which calls `tcp_ca_find_autoload()`: if the algorithm is unknown and the writer has CAP_NET_ADMIN, the kernel runs `request_module("tcp_bbr")` and tries again ([tcp_cong.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/net/ipv4/tcp_cong.c), verified, same in all four). `systemd-sysctl.service` runs as root without restrictions (unit files of 252 to 259, verified).
- So a line in `modules-load.d` is not needed. It does no harm.
- This also solves the trap of topic 8 (a sandboxed Xray unit without CAP_NET_ADMIN silently uses `cubic` when the module is not loaded): the module is loaded long before Xray starts, `bbr` is the default for every socket, and it is marked as allowed for everyone (`TCP_CONG_NON_RESTRICTED` in `tcp_bbr.c`, all four versions).
- If a kernel has no `tcp_bbr` module (possible only on Debian's small cloud kernel, not read), the line is skipped with a warning and the server stays on `cubic`. Nothing breaks. Look before: `modinfo -n tcp_bbr` prints a path.
- **Needs a live test**: fresh guest, only the sysctl file, no `modules-load.d` file, reboot. Expected: `bbr` in `/proc/sys/net/ipv4/tcp_congestion_control`, folder `/sys/module/tcp_bbr` exists, `ss -ltni 'sport = :443'` shows `bbr` with topic 8's unit. All earlier labs ran `modprobe` first.

**Is `fq` needed? No.**
- Comment in the source: BBR "might be used with the fq qdisc … with pacing enabled, otherwise TCP stack falls back to an internal pacing using one high resolution timer per TCP socket and may use more resources". The code asks for this pacing by itself (`cmpxchg(&sk->sk_pacing_status, SK_PACING_NONE, SK_PACING_NEEDED)`). If `fq` is on the card, it takes the pacing over (`sch_fq.c`, `SK_PACING_FQ`). "More resources" is one timer per connection, which a small server does not notice (inference).

**Why `fq` never reached the card on 26.04** (now explained from the sources)
1. A network card gets its queue once, when it is first switched on. `dev_activate()` gives it the default queue only while it still has the empty start queue (`noop_qdisc`) ([sch_generic.c](https://raw.githubusercontent.com/torvalds/linux/v7.0/net/sched/sch_generic.c), verified). Later changes of `net.core.default_qdisc` are ignored for this card, also when the link goes down and up.
2. On 26.04 the network is switched on inside the boot image. The boot image has the Ubuntu file `55-bufferbloat.conf` with `-net.core.default_qdisc = fq_codel`, but no queue modules at all (listed from the image; `fq_codel` is a module on Ubuntu, `CONFIG_NET_SCH_FQ_CODEL=m`). The write fails, the `-` hides it, and the card gets the built-in `pfifo_fast`.
3. The real system reads `/etc/sysctl.d` about 26 seconds later in the lab (topic 23 notes). Too late.
- So on 26.04 not even Ubuntu's own choice `fq_codel` reaches the card. On 24.04 and Debian the network starts after the sysctl files, so `fq` or `fq_codel` works there (24.04 lab-tested in topic 22, Debian: inference from topic 19).

**What a tool should do: nothing.** If somebody wants `fq` on the card anyway, `default_qdisc` is the wrong tool. A systemd-networkd drop-in with a `[FairQueueing]` section or a small unit with `tc qdisc replace dev <interface> root fq` works on 26.04 (the command is lab-tested in topic 23, the drop-in is not tested). That is one more file for no measured gain.

**How much does BBR bring?** Own test, two TCP stacks in private namespaces with a self-written link between them (random loss only towards the client, simple queue, kernel 6.18, BBR with its internal pacing). One connection, Mbit/s. Rows with 150 ms: mean of three runs of 30 s. Rows with 40 ms: mean of two runs of 20 s.

| Link | Loss | `cubic` | `bbr` |
|---|---|---|---|
| 100 Mbit/s, 150 ms, buffer 150 ms | 0 | 93.6 | 79.1 |
| same | 0.1 % | 7.0 | 71.1 |
| same | 1 % | 1.2 | 60.0 |
| same | 2 % | 0.7 | 54.0 |
| same | 5 % | 0.4 | 37.1 |
| 100 Mbit/s, 40 ms, buffer 40 ms | 0 | 95.7 | 94.4 |
| same | 0.1 % | 15.4 | 94.0 |

This fits the published numbers:
- Inventors, 100 Mbit/s and 100 ms: "CUBIC's throughput decreases by 10 times at 0.1% loss and totally stalls above 1%", BBR keeps the maximum "up to a 5% loss and is close up to 15%" ([ACM Queue paper, copy](https://www2.cs.arizona.edu/classes/cs525/papers/BBR.pdf)).
- Independent study with 640 tests (IMC 2019): BBR wins on fast long paths with small buffers (+115 % at 500 Mbit/s and 200 ms), CUBIC wins on short paths with large buffers ([APNIC blog of the authors](https://blog.apnic.net/2020/01/10/when-to-use-and-not-use-bbr/)).
- Spotify, real users: 6 to 10 % fewer interruptions, 10 to 15 % more speed for slow downloads, most in Asia-Pacific and Latin America: "We flipped one server flag and got more download bandwidth" ([Spotify](https://engineering.atspotify.com/2018/08/smoother-streaming-with-bbr/)).

**Known drawbacks**, all seen in the own test too:
- *Repeated packets on links with small buffers.* 100 Mbit/s, 150 ms, buffer only 10 or 30 ms, no random loss: BBR sent 21 % and 22 % of its packets again, CUBIC 0.2 to 0.3 %. If your provider counts traffic, that is traffic you pay for. Study: "BBR can cause 100x more packet retransmissions than Cubic" (APNIC blog above). Dropbox: BBRv1 has "(almost) total disregard for the packet loss" ([Dropbox](https://dropbox.tech/infrastructure/evaluating-bbrv2-on-the-dropbox-edge-network)).
- *Unfair to others.* One BBR and one CUBIC connection on the same 100 Mbit/s link, 60 ms: with a buffer of 15 ms BBR got 87 and CUBIC 6 Mbit/s. With 60 ms: 84 and 10. With a deep buffer (240 ms) it turns round: 17 and 78.
- *Direction.* BBR works only for data that the server sends (downloads of the user). Uploads are controlled by the user's own device ("it only needs to be enabled on the sender's side", Spotify).

### Inferences

- A proxy far from its user is the best case for BBR: long path, mobile or Wi-Fi at the end, a bit of loss. A server in the next city gains nothing and loses nothing.
- The server decides only about the data it sends itself: to the user (downloads) and to websites (uploads). The way from the website to the server is up to the website.

### Gaps

- No measurement on a real path. **Needs a live test**: real server, client far away, `curl -o /dev/null` of a 100 MB file five times with `bbr`, five times with `cubic` (`sysctl -w`), compare the median.
- The emulated link has random loss. Real loss comes in bursts.

## 2. The usual "network optimisation" list, line by line

### Takeaway

Of about 30 lines in the popular lists, one is worth it (BBR), one is useful insurance (`tcp_mtu_probing`), one can be useful for a fast and far server (`tcp_wmem`). The rest is the default of today, does nothing for Xray, or does harm. Four usual lines make the server worse than an untouched one: `fs.file-max`, `tcp_max_tw_buckets`, `tcp_mem`, `rmem_default`. A fifth, `tcp_rmem`, makes it recognisable with one packet (section 11).

### Cited Findings

**Where the lists come from.** The two that VPN tools use today are nearly the same list: Hiddify ([sysctl.conf](https://raw.githubusercontent.com/hiddify/Hiddify-Manager/dev/scripts/common/sysctl.conf)) and Amnezia ([setup_host_firewall.sh](https://raw.githubusercontent.com/amnezia-vpn/amnezia-client/dev/client/server_scripts/setup_host_firewall.sh), and the same block in its Xray container). It still sets `tcp_tw_recycle`, which was removed from the kernel years ago, so its age shows (it goes back to Shadowsocks guides of about 2014, own knowledge). 3x-ui and 233boy write only BBR and `fq`. hwdsl2 writes 16 MB buffers (tool notes: topic 16).

Defaults: live dumps of 24.04 and 26.04 with 2 GB RAM. Debian 12 and 13 use the same kernel code as 24.04 for all of these lines (6.1, 6.12; verified in the source, not read on a live system). "Lists" = what Hiddify and Amnezia write.

| Setting | Default (24.04, Debian) | 26.04 | Lists | What it really does here | Verdict |
|---|---|---|---|---|---|
| `tcp_congestion_control` | cubic | cubic | bbr, hybla | Section 1 | **write `bbr`** |
| `tcp_mtu_probing` | 0 | 0 | 1 | Section below | **write 1** |
| `default_qdisc` | fq_codel (Ubuntu: by file. Debian: built into the kernel, `CONFIG_DEFAULT_NET_SCH`) | fq_codel, but the card has pfifo_fast | fq | Section 1 | nothing |
| `tcp_wmem` maximum | 4 MB | 4 MB | 64 MB | Upper limit of the send buffer of one connection. Caps one connection at about 140 Mbit/s over 150 ms | optional, 16 MB |
| `tcp_rmem` maximum | 6 MB | up to 32 MB by RAM (14.9 MB at 2 GB) | 64 MB | Same for data the server receives. Changes the window scale in every answer. The middle values of the lists (87,380, 65,536) also change the window itself. Together they mark the server (table in section 11) | **harmful** |
| `rmem_max`, `wmem_max` | 212,992 | 4 MB | 64 MB | Only for programs that ask for a buffer size. Xray does not. `rmem_max` also changes the window scale | nothing |
| `rmem_default`, `wmem_default` | 212,992 | 212,992 | 65,536 | Buffers of UDP and other non-TCP sockets. The list lowers them | **harmful** |
| `tcp_mem` | by RAM: 4.7 / 6.3 / 9.4 % | same | 25600 51200 102400 pages | Memory for all TCP buffers together. 102,400 pages are 400 MB, on a 1 GB server | **harmful** |
| `tcp_fastopen` | 1 | 1 | 3 | 3 allows it for servers, but only for a port whose program asks for it. Xray asks only with `sockopt.tcpFastOpen` | does nothing |
| `tcp_tw_reuse` | 2 | 2 | 1 | Only for outgoing connections to the same address and port, thousands per minute | nothing |
| `tcp_tw_recycle` | gone | gone | 0 | The key does not exist | obsolete |
| `tcp_max_tw_buckets` | 8,192 (2 GB) | 8,192 | 5,000 | The list lowers it. Kernel text: "you _must_ not lower the limit artificially" | **harmful** |
| `tcp_fin_timeout` | 60 | 60 | 10 to 30 | Only half-closed connections that no program owns any more | nothing |
| `tcp_keepalive_time` and co. | 7200/75/9 | same | 600 to 1200 | Only for programs that switch keepalive on without own numbers. Xray switches it off on its listener and uses 45 s of its own for outgoing connections | does nothing |
| `somaxconn` | 4,096 | 4,096 | 4,096 | Already the default since Linux 5.4 | nothing |
| `tcp_max_syn_backlog` | 128 (2 GB) | 128 | 8,192 | Not even read while SYN cookies are on | does nothing |
| `tcp_syncookies` | 1 | 1 | 1 | Already the default | nothing |
| `netdev_max_backlog` | 1,000 | 1,000 | 250,000 | Queue between CPUs for old drivers or RPS. Virtual network cards do not use it | does nothing |
| `ip_local_port_range` | 32768 to 60999 | same | 10000 to 65000 | 28,000 connections to the same target. The wider range can grab the port of a service before it starts | nothing, small risk |
| `tcp_slow_start_after_idle` | 1 | 1 | – | No effect on BBR connections | does nothing |
| `tcp_notsent_lowat` | off | off | – | Less data waiting in the send buffer. No measured gain at this size | nothing |
| `tcp_ecn` | 2 | 2 (7.0 adds values 3 to 5) | – | Answers ECN if the client asks, never asks itself. 0 changes the answer to ECN clients (section 11) | nothing |
| `tcp_timestamps`, `tcp_sack`, `tcp_window_scaling` | 1 | 1 | – | Switching one off costs speed and marks the server | never touch |
| `fs.file-max` | 9.2 × 10^18 | same | 51,200 or 200,000 | The lists lower it by a factor of 10^13 | **harmful** |
| `ip_forward` | 0 | 0 | 1 | Only for WireGuard, Docker, TUN. Xray opens its own connections | nothing |
| `nf_conntrack_max` | by RAM | by RAM | 262,144 to 2 million | Section 6 | only at 1 GB |

Sources for the column "what it does": kernel documentation [ip-sysctl 6.8](https://raw.githubusercontent.com/torvalds/linux/v6.8/Documentation/networking/ip-sysctl.rst) and [7.0](https://raw.githubusercontent.com/torvalds/linux/v7.0/Documentation/networking/ip-sysctl.rst), [net.rst](https://raw.githubusercontent.com/torvalds/linux/v7.0/Documentation/admin-guide/sysctl/net.rst), and these functions: `tcp_init()` in `tcp.c` (buffer limits), `tcp_conn_request()` in `tcp_input.c` (backlog), `tcp_sndbuf_expand()` in `tcp_input.c` (send buffer), `tcp_slow_start_after_idle_check()` in `tcp.h`, `netif_receive_skb_internal()` in `net/core/dev.c` (backlog queue only when RPS is on). All verified in 6.1, 6.8, 6.12 and 7.0 unless the table says otherwise. Xray: [v26.11.9, transport/internet](https://github.com/XTLS/Xray-core/tree/v26.11.9/transport/internet), `system_listener.go`, `system_dialer.go`, `sockopt_linux.go` (verified).

**`tcp_mtu_probing = 1`: tested.** Setup: server, router, client in three private namespaces. The link behind the router carries only 1,400 bytes, and the router sends no error message (this happens with tunnels, PPPoE lines and strict firewalls). 2 MB from server to client:

| Value | Result |
|---|---|
| 0 (default) | 0 bytes in 25 seconds. The connection hangs |
| 1 | everything arrived after 6.6 s. The server lowered its packet size from 1,448 to 1,347 bytes |
| 2 | everything after 6.7 s |

With 1 the kernel starts to look for a smaller size only after several timeouts of the same connection (`tcp_write_timeout()` calls `tcp_mtu_probing()` after `tcp_retries1` = 3 attempts, [tcp_timer.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/net/ipv4/tcp_timer.c)). A healthy connection never notices it. The value 2 makes every connection start with small packets: not needed.

**Buffer sizes: tested.** One BBR connection, link of 300 Mbit/s, Mbit/s measured:

| Path | defaults (receive 6 MB, send 4 MB) | only send buffer 16 MB | only receive buffer 16 MB | both 16 MB |
|---|---|---|---|---|
| 150 ms, no loss | 139 | 194 | 140 | 261 |
| 150 ms, 0.1 % loss | 73 | 92 | – | 189 |
| 60 ms, no loss | 279 | – | – | 279 |
| 250 ms, no loss | 81 | 112 | – | – |
| 100 Mbit/s link, 150 ms, 0.1 % loss | 69 | 79 | – | 88 |

- The first limit is `tcp_wmem`, the send buffer of the server. `net.core.wmem_max` plays no role for it. With 16 MB the next limit is the receive buffer of the user's device (6 MB in the test, like a Linux PC). The server cannot change that one.
- Raising only the receive buffer of the other side brings nothing.
- Only a user with more than about 100 Mbit/s and a server more than about 100 ms away can notice it, and only on one single large download. Browsers open many connections, and each one has its own limit.
- If you want it: one more line, `net.ipv4.tcp_wmem = 4096 16384 16777216`. It does not change the answer to a connection attempt (lab-tested, section 11). Leave `tcp_rmem`, `rmem_max` and `wmem_max` alone.
- Memory: all TCP buffers together stay under `tcp_mem` (about 9 % of RAM), so the line cannot fill a 1 GB server. Do not touch `tcp_mem`.

### Inferences

- Every list that is "copied since 2014" was written for kernels with small defaults. The kernel has caught up: backlog 4,096, automatic buffers, unlimited open files.
- A line that is equal to the default is not harmless for ever: it freezes a value of today. `somaxconn = 1024` in old lists was an improvement once and is a step back now.

### Gaps

- `hybla` (Amnezia) was not tested, the sandbox kernel does not have it.
- `tcp_notsent_lowat` was not measured.

## 3. The hardening list of round 1

### Takeaway

On Ubuntu every useful line of the list is already set. On Debian one useful line is missing (`ptrace_scope`). The redirect lines are the only network lines that change anything, and only if they are written with `*`. None of this is needed on a server with one admin, one service and one network card. The sandbox of the Xray unit protects more. Verdict for the whole group: optional.

### Cited Findings

**What is already set, and what each line would do here.** Ubuntu: live dumps. Debian: topic 19 notes and the kernel configs in [oracle/kconfigs](https://github.com/oracle/kconfigs).

| Setting | 24.04 | 26.04 | Debian 12 / 13 | Effect on this box | Verdict |
|---|---|---|---|---|---|
| `accept_redirects` (IPv4, IPv6), per card | 1 | 1 | 1 / 1 | A machine in the same network can redirect single connections. See below | optional, two lines with `*` |
| `secure_redirects`, `send_redirects` | 1 | 1 | 1 / 1 | None: only read on servers that forward, or when `shared_media` is off | nothing |
| `accept_source_route` | off | off | off / off | Already dropped (tested below) | nothing |
| `rp_filter`, per card | 2 | 2 | 0 / 2 | None with one card and one default route (tested below) | nothing |
| `log_martians` | 0 | 0 | 0 / 0 | Only log lines | nothing |
| `tcp_syncookies` | 1 | 1 | 1 / 1 | Already on | nothing |
| `icmp_echo_ignore_broadcasts`, `icmp_ignore_bogus_error_responses` | 1 | 1 | 1 / 1 | Already on | nothing |
| `kernel.kptr_restrict` | 1 | 1 | 0 / 0 | 0 hides the same things (see below) | nothing |
| `kernel.dmesg_restrict` | 1 | 1 | 1 / 1 | Already on | nothing |
| `kernel.yama.ptrace_scope` | 1 | 1 | 0 / 0 | With 0 a program of the admin can read the memory of another program of the admin | Debian: optional |
| `kernel.unprivileged_bpf_disabled` | 2 | 2 | 2 / 2 | Already off for normal users. 1 = the same, but cannot be undone | nothing |
| `net.core.bpf_jit_harden` | 0 | 0 | 0 / 0 | 2 makes a rare kind of local attack harder, needs code on the server first | nothing |
| `kernel.perf_event_paranoid` | 4 | 4 | 3 / 3 | Already closed for normal users | nothing |
| `kernel.apparmor_restrict_unprivileged_userns` | 1 | 1 | not there | Closes the usual door for local root bugs on Ubuntu. On all four the Xray unit closes it with `RestrictNamespaces=yes` | nothing |
| `fs.protected_hardlinks`, `_symlinks`, `_fifos`, `_regular` | 1, 1, 1, 2 | same | same | Already on | nothing |
| `kernel.sysrq` | 176 | 176 | 438 / 438 | Only for somebody at the console | nothing |
| `fs.suid_dumpable` | 2 | 2 | 0 / 0 | Memory dumps of privileged programs, readable by root only. Ubuntu: set by `apport` at start (line 700 of `/usr/share/apport/apport` on 24.04) | nothing (topic 4) |
| `dev.tty.ldisc_autoload` | 1 | 0 | 1 / 1 | Rare terminal modules. Local attackers only | nothing |
| `kernel.kexec_load_disabled` | 0 | 0 | 0 / 0 | Only root can use it anyway | nothing |
| `kernel.randomize_va_space` | 2 | 2 | 2 / 2 | Already on | nothing |
| `net.ipv4.ip_forward`, IPv6 `forwarding` | 0 | 0 | 0 / 0 | Already off | nothing |
| `kernel.modules_disabled = 1` | 0 | 0 | 0 / 0 | Stops every later module: BBR, firewall rules, a new network card | **never** |

Debian's values come from its kernel configs, from the files of its packages (topic 19 notes) or from the default in the kernel source. No Debian kernel was booted.

**Why the redirect lines need `*`.** (Explains the finding of topics 22 and 23.)
- IPv4: on a server that does not forward, a redirect is accepted when `all` **or** the card's own value is 1 (`IN_DEV_RX_REDIRECTS` in [inetdevice.h](https://raw.githubusercontent.com/torvalds/linux/v6.8/include/linux/inetdevice.h), verified). So the card itself must have 0.
- Writing `default` is copied to a card only as long as this card has no address. After the first address the values of the card are frozen (`devinet_copy_dflt_conf()` and `ipv4_devconf_setall()` in [devinet.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/net/ipv4/devinet.c), verified). **lab-tested**: `default = 0` changed the card without an address, not the one with an address. `all = 0` changed neither.
- Therefore the old way works at boot on 24.04 (the file is read before the network starts), not when applied to a running server, and not on 26.04 (the boot image has already given the card an address).
- IPv6: there is no such copy, and the kernel asks only the card's own value (`net/ipv6/route.c`, verified). `net.ipv6.conf.all.accept_redirects = 0` alone does nothing at all.
- The line with `*` sets `all`, `default` and every card. **lab-tested** with `systemd-sysctl` and `sysctl -p` of 24.04 and 26.04: same result four times. The `sysctl` program of Debian 12 (4.0.2) knows the `*` as well (package changelog, "Support systemd glob patterns"). At boot, udev applies such lines again for every card that appears (table in section 0). If the kernel has no IPv6, the IPv6 line is skipped without an error (lab-tested).

```
# optional, in the same file
net.ipv4.conf.*.accept_redirects = 0
net.ipv6.conf.*.accept_redirects = 0
```
- Check: `cat /proc/sys/net/ipv4/conf/<interface>/accept_redirects` prints 0, the same under `ipv6`. Look at the real card, not at `all`.
- Undo: delete the two lines and reboot (on 26.04 also rebuild the boot image, section 0).

- **It is not complete for IPv6.** Since version 256, systemd-networkd handles IPv6 redirects itself: `UseRedirect=`, "When true (the default), Redirect message sent by the current first-hop router will be accepted" ([systemd.network 259](https://raw.githubusercontent.com/systemd/systemd/v259/man/systemd.network.xml), code in `networkd-ndisc.c` of 257 and 259, verified). So on 26.04, with automatic IPv6 addresses, the kernel line covers only half.
- *How much is it worth?* The kernel accepts a redirect only if it carries the address of the current gateway as sender, and the new gateway must answer ARP on the same card (`__ip_do_redirect()` in [route.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/net/ipv4/route.c), verified). So the attacker needs a machine in the same network. Who can do that can also fake ARP and take the traffic directly. SSH and Xray are encrypted. That is why this is optional (inference).

**`rp_filter`: tested.** Server with one card and a default route, packets with different sender addresses, values 0, 1 and 2:

| Sender address | 0 | 1 | 2 |
|---|---|---|---|
| internet address, private address (10.x) | answered | answered | answered |
| own address of the server, 127.0.0.1 | dropped | dropped | dropped |

With one card and a default route every sender "comes from the right side". The value matters only with a second network card or a tunnel, and there 1 can lock you out.

**Source routing: tested.** A packet with a source route gets no answer with default settings, although `default` and the card show 1. The rule is `all` **and** card, and `all` is 0.

**`ptrace_scope` on Debian (optional).** One more line in the same file: `kernel.yama.ptrace_scope = 1`. It stops a program from reading the memory of another program of the same user, for example an SSH agent. Side effect: a normal user can no longer attach a debugger to a running program, root still can. Check: `cat /proc/sys/kernel/yama/ptrace_scope` prints 1. Undo: delete the line, reboot. Little value here: the Xray user runs one program, and its unit has `SystemCallFilter` (topic 8).

**`kptr_restrict` on Debian.** With 0 the kernel prints hashed addresses: "Handle as %p, hash and do _not_ leak addresses" ([vsprintf.c 6.12](https://raw.githubusercontent.com/torvalds/linux/v6.12/lib/vsprintf.c)). The list of kernel symbols shows real addresses to normal users only if `perf_event_paranoid` is 1 or lower ([ksyms_common.c](https://raw.githubusercontent.com/torvalds/linux/v6.12/kernel/ksyms_common.c)). Debian has 3. So there is nothing to hide.

**`sysctl --system` and `core_pattern` on 26.04.** The systemd package has `/usr/lib/sysctl.d/10-coredump-debian.conf` with `kernel.core_pattern = core`. At boot `systemd-sysctl` sets that, then `apport` starts and puts its own program there. `sysctl --system` runs the files again without `apport`, so the value falls back to `core` until the next boot (lab-tested, topic 23 notes; file read in the image). `sysctl -p <own file>` avoids it.

**ufw's own file.** `/etc/ufw/sysctl.conf` has nine keys and the same content on both Ubuntu releases. It writes redirects only as `all` and `default`. So a server that relies on ufw for this still accepts redirects on 26.04 and for IPv6 everywhere (inference from the lab results above). ufw runs `sysctl -e -q -p` on its file at every start, after `systemd-sysctl`, so for the same key ufw wins (topics 2 and 20). None of our four keys is in that file.

### Inferences

- The classic list protects against local users and against machines that work as routers. This server has neither.
- The value of the list for a compliance score is real, for this server it is not.

### Gaps

- `ptrace_scope` on Debian 13 was not read on a live system (test in topic 19).
- Whether networkd really follows an IPv6 redirect on 26.04 with the kernel value 0: **needs a live test** (send a forged ICMPv6 type 137 packet from a second guest in the same network, look at `ip -6 route show proto redirect`).

## 4. Multipath TCP and TCP packets with IP options

### Takeaway

`net.mptcp.enabled = 0` is recommended: one line, no side effect, and it works for every program and every Xray version. A server with a Multipath TCP port answers differently on the wire, so the line also removes a visible difference. The firewall rule against IP options is useful only until the first kernel update and reboot. Topic 2 decides about it.

### Cited Findings

**The hole.** CVE-2026-98432 is a use-after-free in the code that accepts IPv4 TCP connections, with IP options in the first packets, "can lead to remote code execution" ([Ubuntu](https://ubuntu.com/security/CVE-2026-98432), verified). Fixed in Ubuntu 6.8.0-149.149 and 7.0.0-43.43, Debian 13 6.12.113-1, Debian 12 6.1.190-1. Topics 3 and 11 have the dates. The page names a second way into the same bug, `net.ipv4.tcp_migrate_req = 1`. The default is 0, leave it. Turning Multipath TCP off does not fix it. The kernel update and the reboot do.

**Who opens Multipath TCP ports?** Go programs do since Go 1.24, if the program is built for Go 1.24 or newer: "For Go 1.24, it now defaults to multipathtcp="2", thus enabled by default on listeners" ([godebug.md](https://raw.githubusercontent.com/golang/go/go1.24.7/doc/godebug.md), verified). **lab-tested**, each program in a private namespace, one connection attempt with the Multipath option:

| Program | Answers with Multipath TCP? |
|---|---|
| Go listener, `go 1.24` in go.mod | yes |
| same with `GODEBUG=multipathtcp=0` | no |
| Go listener, `go 1.23` in go.mod | no |
| Xray 1.8.24, 24.12.31 | no |
| Xray 25.3.6, 25.4.30, 25.6.8, 25.12.8, 26.3.27, 26.7.28, 26.9.30 | **yes, by default** |
| Xray 26.11.9, 26.12.22 | no |
| Xray 26.12.22 with `sockopt.tcpMptcp = true` | yes |

**Two ways to switch it off, compared** (lab-tested):

| | Xray 25.6.8 | Xray 26.12.22 with `tcpMptcp = true` |
|---|---|---|
| `Environment=GODEBUG=multipathtcp=0` in the unit | off | **still on**: the setting in the config wins |
| `net.mptcp.enabled = 0` | off | off |

- With the sysctl the kernel refuses to create the special socket (error "Protocol not available"). Go then opens a normal TCP port by itself (`listenMPTCP()` in [mptcpsock_linux.go](https://raw.githubusercontent.com/golang/go/go1.24.7/src/net/mptcpsock_linux.go), verified). The service starts and works as before.
- So the sysctl is better than the unit line: it covers the config, older versions and other programs. Side effect: none found. sshd does not use Multipath TCP (topic 24 notes).
- Order: the file must be active before Xray starts. At boot it is. After changing it on a running server: `systemctl restart xray`.
- Check: `cat /proc/sys/net/mptcp/enabled` prints 0, and `ss -HlnM` prints nothing (without `-t`: with it, normal TCP ports are listed too; lab-tested with both Ubuntu versions of `ss`).

**The rule against IP options: tested.** Normal TCP traffic never has IP options.

| | normal attempt | with IP options (padding or timestamp) | with source route |
|---|---|---|---|
| no rule | answer | answer | no answer |
| `iptables … -p tcp -m u32 --u32 "0>>24&0x0f=6:15" -j DROP` | answer | no answer | no answer |
| nftables `ip protocol tcp ip hdrlength > 5 counter drop` | answer | no answer | no answer |

- Both forms work. Topic 2 has the form that fits its rule set.
- It is visible from outside: an untouched server answers such a packet, a server with the rule does not. Many networks on the way drop these packets as well, so silence is not unusual (own knowledge).

### Inferences

- With a current kernel and a current Xray both measures are only insurance. The sysctl line stays because it costs nothing and also helps if somebody pins an older Xray version.

### Gaps

- Not tested on the four real kernels, only on 6.18.

## 5. Kernel modules that are never used

### Takeaway

Not needed. Unused network protocols are loaded only when a program on the server asks for them, never by a packet from the internet. The only network-facing service, Xray, is stopped by its own sandbox from asking for most of them. If the tool wants one small extra, two lines are enough: `sctp` and `dccp`, because the sandbox lets these two through. File system and USB blacklists do nothing useful on a VPS.

### Cited Findings

**What the images already do.**
- Ubuntu ships `/etc/modprobe.d/blacklist-rare-network.conf` (package `kmod`). It switches off the automatic loading of eight old protocol families (AX.25, NetROM, X.25, ROSE, DECnet, Econet, RDS, IEEE 802.15.4). 24.04 also has `disable-algif_aead.conf` with `install algif_aead /bin/false` against CVE-2026-31431. Its comment says: "Blacklisting the module isn't sufficient" (both files read in the images, verified). 26.04 has no such file, its kernel is fixed (topic 23).
- Debian ships neither file. Its kernel carries small patches with the same purpose for some of these protocols (own knowledge, the patch list was not reachable).

**Which modules exist?** (Kernel configs and package lists, verified.)

| Module | 24.04 | 26.04 | Debian 12 / 13 (normal kernel) |
|---|---|---|---|
| `dccp` | yes | removed from the kernel | yes / yes |
| `sctp` | yes | yes | yes / yes |
| `rds` | not in the image (only in `linux-modules-extra`) | yes, automatic loading off | yes / yes |
| `tipc` | yes | yes | yes / yes |
| `cramfs`, `hfs`, `udf`, `usb-storage` | partly | partly | yes / yes |

**How do they get loaded?** The kernel asks for a module when a local program opens a socket of that kind: `request_module("net-pf-%d", family)` in [net/socket.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/net/socket.c), and `net-pf-%d-proto-%d-type-%d` in [af_inet.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/net/ipv4/af_inet.c). There is no such call for arriving packets (verified). An SCTP packet from outside is answered or dropped, the module stays out.

**What the Xray unit already blocks.** Topic 8's unit has `RestrictAddressFamilies=AF_INET AF_INET6` and `RestrictNamespaces=yes`. That covers `rds`, `tipc`, `can`, `atm`, `algif_*`, `vsock`. It does not cover `sctp` and `dccp`: both are protocols **inside** AF_INET.

**`blacklist` or `install … /bin/false`?** [modprobe.d(5)](https://raw.githubusercontent.com/kmod-project/kmod/master/man/modprobe.d.5.scd):
- `blacklist x` only ignores the module's own aliases. That is enough against loading through a socket. `modprobe x` and other modules that need it still load it.
- `install x /bin/false` replaces the loading itself, also by name and as a dependency. This is the stronger form, and the one Ubuntu uses.

```
# optional: /etc/modprobe.d/<tool>.conf      root:root 0644
install sctp /bin/false
install dccp /bin/false
```
- Active at once, no reboot. Check: `modprobe -n -v sctp` prints `install /bin/false`. A line for a module that does not exist (`dccp` on 26.04) does no harm.
- Undo: delete the lines.

**What covers local root bugs better?** Most of them need one of two doors:
- *User namespaces.* Ubuntu restricts them with AppArmor (`apparmor_restrict_unprivileged_userns = 1` on both, live dumps). Debian does not. For Xray, `RestrictNamespaces=yes` closes this door on all four.
- *BPF programs from normal users.* Off by default on all four (`CONFIG_BPF_UNPRIV_DEFAULT_OFF=y`).

**What does harm.**
- Long blacklists from the CIS lists: `squashfs` breaks snap on Ubuntu, `vfat` breaks the EFI partition, `overlay` breaks containers (own knowledge).
- `kernel.modules_disabled = 1` (section 3).

### Inferences

- On this server only two users exist: root, and the Xray user inside its sandbox. An attacker who can open an SCTP socket has already broken Xray. The two lines remove one of many next steps. They cost nothing, and they also bring nothing on a normal day.

### Gaps

- None that change the verdict.

## 6. Connection tracking

### Takeaway

Only a server with 1 GB of memory or less has a small table: about 7,600 entries. From just above 1 GB it is 65,536, above 4 GB it is 262,144. One person with a browser cannot fill even the small table. A torrent client behind the proxy can. A sysctl line in `/etc/sysctl.d` may be skipped at boot, because the key does not exist before the module is loaded. The module option works without this problem. Verdict: write the option only on servers with 1 GB or less, and only if the firewall tracks connections (ufw does).

### Cited Findings

**How big is the table?** Same code in all four kernels (`nf_conntrack_init_start()` in [nf_conntrack_core.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/net/netfilter/nf_conntrack_core.c), verified in 6.1, 6.8, 6.12 and 7.0):

| Usable RAM | Buckets | Maximum of entries |
|---|---|---|
| 1 GB plan (about 950 MB) | about 7,600 | the same number |
| more than 1 GiB | 65,536 | 65,536 |
| more than 4 GiB | 262,144 | 262,144 |
| any, with module option `hashsize=8192` | 8,192 | 65,536 (8 per bucket) |

A "1 GB" server always has less than 1 GiB after the kernel has taken its part, so it falls into the first row. The kernel text says it too: the maximum is by default the number of buckets ([nf_conntrack-sysctl](https://raw.githubusercontent.com/torvalds/linux/v6.8/Documentation/networking/nf_conntrack-sysctl.rst)).

**Who switches tracking on?** The firewall: ufw always, nftables as soon as a rule contains `ct state`. A server without such a rule has no table at all, and then nothing here applies.

**Can one person fill it?** (Estimate, not measured.) One proxied connection costs two entries: you to the server, the server to the website. With XHTTP or multiplexing the first part is shared. A busy browser has 100 to 300 connections open. A closed connection stays in the table for 2 minutes at most (`TIME_WAIT`), DNS entries 30 to 120 seconds. That gives 500 to 2,000 entries. A torrent client opens thousands of UDP and TCP contacts per minute and can reach 7,600.

**What happens when it is full?** The kernel first throws out entries of connections that were never fully opened (`early_drop()`). If there are none, it writes `nf_conntrack: table full, dropping packet` and drops the packet. New connections fail, **SSH too**. Open connections go on (verified in the source).

**Why the sysctl line is skipped at boot.** `net.netfilter.*` appears only when the module `nf_conntrack` is loaded. `systemd-sysctl` runs early and is ordered after `systemd-modules-load`, not after the firewall. For a missing key it writes a warning, and the unit still ends with success ([sysctl.c](https://raw.githubusercontent.com/systemd/systemd/v255/src/sysctl/sysctl.c), verified; seen in the lab, topics 22 and 23). ufw loads the module later. So `systemctl --failed` shows nothing and the value is the default.

**The right way.**
```
# /etc/modprobe.d/<tool>.conf      root:root 0644      only if MemTotal in /proc/meminfo is 1048576 kB or less
options nf_conntrack hashsize=8192
```
- It works no matter who loads the module and when. It raises the maximum to 65,536 and costs 64 KB. An entry needs about 256 to 320 bytes: 65,536 entries would be about 20 MB, but only when they are used.
- It becomes active when the module is loaded, so at the next boot. On a running server with ufw, write the maximum directly for today: `sysctl -w net.netfilter.nf_conntrack_max=65536`.
- 26.04 packs `/etc/modprobe.d` into the boot image as well. That does no harm.
- Check: `cat /proc/sys/net/netfilter/nf_conntrack_max` prints 65536, `nf_conntrack_buckets` prints 8192. How full: `nf_conntrack_count`.
- Undo: delete the file, reboot.
- The other way that works: `modules-load.d` with `nf_conntrack` plus the sysctl line (lab-tested, topics 22 and 23). It needs two files and leaves the bucket number small.

**What not to do.**
- `nf_conntrack_max = 262144` to 2 million (popular lists) with 7,600 buckets: every packet then walks a long list. A full table of 2 million entries needs 600 MB.
- Shorter timeouts, for example `nf_conntrack_tcp_timeout_established = 600`: the firewall then forgets quiet connections. Quiet SSH sessions and phones in standby can lose their connection. The default is 5 days and costs nothing.
- `hashsize` with a huge number: this memory is taken at once.

### Inferences

- If the firewall had no `ct` rule for port 443 at all (a `notrack` rule), the table would never matter. That is more rules to get right, for no gain on a personal server. Topic 2 decides.

### Gaps

- **Needs a live test**: guest with 1 GB, firewall on, option file, reboot. Expected 65536 and 8192. Without the file: about 7,600 and the same number.
- The number of entries for a torrent client is an estimate.

## 7. Limits for open files

### Takeaway

Nothing to do. The vendor's service file sets `LimitNOFILE=1000000`, and that is below the kernel limit on all four releases. The popular `fs.file-max` line makes things worse, `/etc/security/limits.conf` has no effect on services.

### Cited Findings

| | 24.04 | 26.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| `fs.file-max` (whole system) | 9223372036854775807 | same | same (set by systemd) | same |
| `fs.nr_open` (highest possible value for one process) | 1,048,576 | 2,147,483,584 | 1,048,576 | 2,147,483,584 (from the build options, not read live) |
| Default for a service without `LimitNOFILE=` | 1,024 soft, 524,288 hard | same | same | same |

- systemd raises `fs.file-max` to the highest number at every boot. For `fs.nr_open` it depends on a build option: Ubuntu 24.04 and Debian 12 build with `-Dbump-proc-sys-fs-nr-open=false` (packaging files, verified).
- A value above `fs.nr_open` does not stop the service: systemd then takes the highest value the kernel accepts (`setrlimit_closest()`, topic 20 notes). So 1,000,000 works everywhere, and a larger number brings nothing.
- Go programs raise their own soft limit to the hard limit at start (own knowledge), so even without the line Xray would have 524,288.
- `limits.conf` is read by PAM at login. A systemd service does not log in. A line there changes only your own shell.
- Old lists write `fs.file-max = 51200` or `200000`. That lowers the limit for the whole server.
- Check: `systemctl show xray -p LimitNOFILE` prints `LimitNOFILE=1000000`.

### Inferences

- One person needs two open files per proxied connection. 5,000 connections are 10,000 files, far below every limit in the table.

### Gaps

- None that matter.

## 8. After a kernel crash

### Takeaway

By default a crashed server stays down until somebody restarts it in the provider's panel. That is the worst case for a server nobody looks at. `kernel.panic = 10` makes it restart after ten seconds. It is one line, has no side effect in normal operation, and is recommended. It covers crashes of a running system, not a boot that never gets far enough to read the file (topic 18 has that case).

### Cited Findings

**What happens by default?** "if zero, the kernel will loop forever" ([kernel.rst, `panic`](https://raw.githubusercontent.com/torvalds/linux/v6.8/Documentation/admin-guide/sysctl/kernel.rst)). The default is `CONFIG_PANIC_TIMEOUT=0` in the kernels of all four releases (configs, verified; both Ubuntu images also live). No image sets it on the kernel command line (images read).

| Setting | All four releases | Meaning | Change it? |
|---|---|---|---|
| `kernel.panic` | 0 | After a crash: wait for ever | **yes: 10** |
| `kernel.panic_on_oops` | 0 | A kernel error in one program kills only that program | no (see below) |
| `kernel.watchdog`, `watchdog_thresh` | 1, 10 s | Reports a stuck CPU in the log | no |
| `kernel.softlockup_panic`, `hardlockup_panic` | 0 | A stuck CPU is reported, not treated as a crash | **no, dangerous on a VPS** |
| `kernel.hung_task_panic`, timeout | 0, 120 s | Same for a program that waits too long for the disk | **no** |
| `kernel.oops_limit` | 10000 (Debian 12: own knowledge) | After so many errors the kernel stops anyway | no |

**Which crashes does the line catch?** An error inside the network receive code always ends in a full crash, also with `panic_on_oops = 0`: `if (in_interrupt()) panic("Fatal exception in interrupt")` in `oops_end()` ([dumpstack.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/arch/x86/kernel/dumpstack.c), same in all four, verified). This is the usual way for a bug that somebody triggers from the internet. With the line the server is back after about a minute (estimate) instead of never.

**`panic_on_oops = 1`: optional, left out.**
- *For:* after a smaller kernel error the system goes on in a damaged state. Kubernetes sets `kernel.panic = 10` and `kernel.panic_on_oops = 1` on its nodes ([source](https://raw.githubusercontent.com/kubernetes/component-helpers/master/node/util/sysctl/sysctl.go)). The kernels of AlmaLinux and Oracle Linux have it built in ([oracle/kconfigs](https://github.com/oracle/kconfigs)).
- *Against:* Debian and Ubuntu leave it off. A harmless bug in some driver then becomes a restart. Without somebody who reads logs, nobody learns why.

**Never on a VPS:** `softlockup_panic = 1`, `hung_task_panic = 1`. When the provider pauses or moves the virtual machine, the kernel sees a long gap. Comment in the source: "If a virtual machine is stopped by the host it can look to the watchdog like a soft lockup" ([watchdog.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/kernel/watchdog.c)). A slow disk at the provider looks like a hung program. Both would turn a short pause into a restart.

**Risk: a restart loop?** Only if the server crashes after every boot. Then it is down in both cases. A loop can end by itself, for example when the attack stops or `unattended-upgrades` installs a fixed kernel. A hang cannot.

- Check: `cat /proc/sys/kernel/panic` prints 10.
- Was there a crash? `journalctl -b -1 -n 5` shows the last lines before the restart. After a normal restart they are about the shutdown, after a crash they just stop. The reason itself is usually lost, because the crash message never reaches the disk (own knowledge). Do not use `last`: 26.04 no longer has it.
- Undo: delete the line, `sysctl -w kernel.panic=0`.
- 26.04: after the first kernel update the boot image contains a copy of the file (section 0), so the value counts a little earlier there.

### Inferences

- Some providers watch their machines from outside and restart them after a crash (virtual device `pvpanic`, or a check in the panel). Do not rely on it. The line works without it.
- A hardware or software watchdog would also catch a kernel that hangs without a crash. That is a different size of change (`RuntimeWatchdogSec=`, needs a watchdog device, Ubuntu blacklists the drivers). Topics 18 and 20 have it.

### Gaps

- **Needs a live test**: guest with the file, as root `echo c > /proc/sysrq-trigger`. Expected: back after 10 seconds plus boot time. Same with `kernel.panic = 0`: it stays dead. Do it on KVM, and once on a real VPS of the kind you use.

## 9. Memory settings for a 1 GB server

### Takeaway

Write nothing. The defaults fit a Go program on a small server. Two popular settings are dangerous: `vm.overcommit_memory = 2` and a large `vm.min_free_kbytes`. The useful measures against running out of memory are swap (topic 4) and limits in the service file (topic 8), not sysctl.

### Cited Findings

| Setting | Default on all four | What it means here | Verdict |
|---|---|---|---|
| `vm.swappiness` | 60 | How willingly the kernel moves unused program memory to swap. No effect without swap. With a small swap file and one program, 10 or 60 makes no difference anybody notices (own knowledge). "An optimal value will require experimentation" ([vm.rst](https://raw.githubusercontent.com/torvalds/linux/v6.8/Documentation/admin-guide/sysctl/vm.rst)) | nothing |
| `vm.overcommit_memory` | 0 | 0 refuses only absurd requests. 2 allows only swap plus half of the RAM **as reserved memory**. Go programs reserve far more than they use | nothing. **Never 2** |
| `vm.min_free_kbytes` | about 45 MB (also at 1 GB) | Reserve for the kernel. "Setting this too high will OOM your machine instantly" (vm.rst) | nothing |
| `vm.vfs_cache_pressure`, `vm.dirty_ratio`, `vm.dirty_background_ratio` | 100, 20, 10 | File cache. Xray writes almost nothing | nothing |
| Transparent huge pages | Ubuntu: `madvise`, Debian: `always` | Large memory pages. `always` can make a Go program look a bit bigger. Too small to matter here (own knowledge) | nothing |
| `vm.max_map_count` | 1,048,576 on Ubuntu | For databases and games | nothing |
| `vm.panic_on_oom` | 0 | 1 crashes the whole server when memory runs out | never 1 |

- Where the 45 MB come from: the kernel raises the reserve for huge pages, with a limit of 5 % of RAM (`set_recommended_min_free_kbytes()` in [khugepaged.c](https://raw.githubusercontent.com/torvalds/linux/v6.8/mm/khugepaged.c), verified; live value of both Ubuntu releases 45,056). 
- With value 2 the documentation itself warns: "root may not be able to log in to recover the system" (vm.rst, `admin_reserve_kbytes`).

### Inferences

- 45 MB on a 1 GB server is real memory, but lowering the reserve is not worth the risk.
- Every line of this kind needs a measurement before and after. Nobody will do that on a server that is set up once and forgotten.

### Gaps

- The transparent huge page effect on Xray was not measured. A test would compare `systemctl show xray -p MemoryCurrent` under load with `always` and `madvise`.

## 10. Kernel command line

### Takeaway

Touch nothing in GRUB. There is no parameter that such a server needs, and a mistake there is the one kind of mistake that keeps the server from booting.

### Cited Findings

- `mitigations=off`: the documentation says that it "improves system performance, but it may also expose users to several CPU vulnerabilities" ([kernel-parameters.txt](https://raw.githubusercontent.com/torvalds/linux/v6.8/Documentation/admin-guide/kernel-parameters.txt)). The default is `auto`, on all four (`CONFIG_CPU_MITIGATIONS=y`). **Never.** Some "speed-up" guides recommend it (own knowledge).
- `lockdown=integrity` or `confidentiality`: protects the kernel against root. Whoever is root on this server already has everything that is worth something. Ubuntu and Debian switch it on by themselves when the machine boots with Secure Boot (`CONFIG_LOCK_DOWN_IN_SECURE_BOOT`, `CONFIG_LOCK_DOWN_IN_EFI_SECURE_BOOT`). Nothing to write.
- `init_on_alloc=1`, `randomize_kstack_offset=on` (from hardening guides): already the build default on all four (configs, verified).
- `init_on_free=1`, `slab_nomerge`, `page_poison=1`: cost speed, against local attackers only (own knowledge). No.
- `ipv6.disable=1`: topic 7. It also makes programs fail that open IPv6 sockets (own knowledge).
- `net.ifnames=0`: renames the network card. **It can cut the network** when the network file uses the old name (own knowledge).
- `panic=10`: only together with topic 18's fallback to the older kernel.

### Inferences

- A small proxy spends its time with encryption and waiting for the network. There is no speed to win with `mitigations=off`.

### Gaps

- None.

## 11. What the server shows on the wire

### Takeaway

The four recommended lines do not change the answer to a connection attempt. Seven different attempts gave the same answers with and without them (lab-tested). BBR can be recognised only by somebody who measures the flow of a longer download. The usual lists do change the answer: larger receive buffers, `tcp_timestamps = 0`, an own TTL and TCP Fast Open are visible in one packet.

### Cited Findings

All tests: server and client in private namespaces, kernel 6.18, hand-made packets, no TLS. "Answer" is the SYN-ACK, the first packet of the server. Default answer: `TTL 64, window 65160, MSS 1460, SACK, timestamps, window scale N`.

**Not visible (same answer):**

| Changed setting | Tested with |
|---|---|
| `tcp_congestion_control = bbr` | normal Linux and Windows attempt, without options, ECN, Fast Open, Multipath TCP, closed port |
| `tcp_mtu_probing = 1` | same |
| `net.mptcp.enabled = 0`, server program opens a normal port | same |
| `accept_redirects = 0` | same |
| `tcp_wmem` maximum 16 MB and 128 MB | Linux and Windows attempt |
| `tcp_slow_start_after_idle`, `tcp_notsent_lowat`, `tcp_fin_timeout`, `tcp_tw_reuse`, `tcp_max_syn_backlog`, `tcp_max_tw_buckets`, `tcp_keepalive_time`, `tcp_adv_win_scale` | Linux and Windows attempt |
| `tcp_fastopen = 3`, program does not ask for it | with Fast Open request |
| `rp_filter` 0, 1, 2 | four sender addresses (section 3) |

**Visible in the first packet:**

| Changed setting | What changes |
|---|---|
| `tcp_rmem` maximum 16 / 32 / 64 MB | window scale 9 / 10 / 11 instead of 7 (more in the next table) |
| `tcp_rmem` middle value 87380 or 65536 | window 43440 or 31856 instead of 65160 |
| `tcp_timestamps = 0` | no timestamps |
| `tcp_sack = 0`, `tcp_window_scaling = 0` | option missing |
| `ip_default_ttl = 128` ("look like Windows") | TTL. All other values still say Linux, so the mix is rarer than either system |
| `tcp_ecn = 0` | no ECN answer to a client that asks for ECN |
| `tcp_fastopen = 3`, and the program asks for it (`tcpFastOpen` in Xray) | 8-byte cookie |
| Multipath TCP port (Xray 25.3.6 to 26.9.30 without our line) | Multipath TCP answer |
| `tcp_syncookies = 2` | Windows attempt (no timestamps): SACK and window scale missing |
| `icmp_echo_ignore_all = 1` | no answer to ping |
| Firewall rule against IP options (section 4) | no answer to packets with IP options |

**The buffer lines of known VPN tools in one packet** (lab-tested with the exact lines; the lines were read in the source of the tools, links in section 2, hwdsl2: [vpnsetup_ubuntu.sh](https://raw.githubusercontent.com/hwdsl2/setup-ipsec-vpn/master/vpnsetup_ubuntu.sh)):

| Server | `tcp_rmem` | Window | Window scale |
|---|---|---|---|
| untouched 24.04, Debian | `4096 131072 6291456` | 65160 | 7 |
| hwdsl2 | `4096 87380 16777216` | 43440 | 9 |
| Amnezia | `4096 87380 67108864` | 43440 | 11 |
| Hiddify | `4096 65536 67108864` | 31856 | 11 |

So each of these lists can be told from an untouched server with a single connection attempt, without any login or TLS. That is the best argument against such a list in an open-source tool.

- *Window scale is not a fixed sign of a release.* On 26.04 the kernel sets the receive buffer by memory: scale 7 with 1 GB, 8 with 2 GB, 9 with 4 GB, 10 with 8 GB (computed from `tcp_init()` in 7.0, the 2 GB value also from the live dump). 24.04 and Debian have 7 from 1 GB upwards.
- *BBR.* A study in 2019 found BBR on 17.75 % of the 20,000 most visited sites ([Gordon](https://www.comp.nus.edu.sg/~bleong/publications/sigmetrics2020-gordon.pdf)). The method needs many downloads with delayed confirmations. The congestion control is not a field in any packet.
- *Uptime.* Old guides turn timestamps off because they show how long the server has been running. That is no longer true: with the default value 1 every connection gets its own random offset ([ip-sysctl](https://raw.githubusercontent.com/torvalds/linux/v6.8/Documentation/networking/ip-sysctl.rst), `tcp_timestamps`).
- *Timing.* A single ping or the first round trip looks the same with BBR and CUBIC. The start of a longer download does not: BBR spreads its packets evenly, CUBIC sends them in groups (from the code, not measured).

### Inferences

- "The same on every server of this tool" is true for the four lines, but nobody can see them with a connection attempt. A list with 64 MB buffers would be both the same and visible.
- The best rule for this layer: change nothing that is not needed. An untouched Ubuntu server is the most common thing there is.

### Gaps

- The tests ran on 6.18, not on the four release kernels. The functions that build the answer (`tcp_make_synack()`, `tcp_synack_options()`, `tcp_select_initial_window()`) were compared between 6.1, 6.8, 6.12 and 7.0: the differences concern signed connections and a newer form of ECN that is off by default.
- IPv6 was not tested, the sandbox kernel has none.

## For other topics

- **Topic 2 (firewall).** ufw's own sysctl file turns redirects off only for `all` and `default`. On 26.04, and for IPv6 everywhere, the real card still accepts them. The rule against IP options works in both forms (`iptables` with `u32`, nftables with `ip hdrlength > 5`), and somebody who sends such a packet can see that the rule is there (section 4). Packets with a source route are dropped without any rule. The connection table is small only on servers with 1 GB (section 6).
- **Topic 4 (swap and basics).** `vm.swappiness` 60 can stay. About 45 MB of a 1 GB server are a fixed kernel reserve. `sysctl --system` resets `kernel.core_pattern` on 26.04 until the next boot.
- **Topic 7 (network).** On 26.04 and Debian 13, systemd-networkd handles IPv6 redirects itself where it handles router messages (`UseRedirect=`, default yes). The kernel setting does not cover that. Nothing in this file touches IPv6 addresses or DNS. IPv6 could not be tested here.
- **Topics 8 and 20 (Xray unit, systemd).** No `modules-load.d` file for `tcp_bbr` is needed when the sysctl file is written. `Environment=GODEBUG=multipathtcp=0` is not needed next to `net.mptcp.enabled = 0`, and it would lose against `tcpMptcp = true` in the Xray config. Which Xray versions open Multipath TCP ports: table in section 4.
- **Topic 17 (design and tests).** The tool should compare values after the reboot, not exit codes. In a container (LXC, OpenVZ) most of these keys are read-only or missing, so the preflight should have stopped before.
- **Topic 18 (long-term failures).** `kernel.panic = 10` in the sysctl file is a different thing from `panic=10` on the kernel command line. The first covers a crash of the running server. On 26.04 every new boot image takes a copy of the sysctl files with it.
- **Topic 19 (Debian).** Of the lines that round 1 wants on Debian (`kptr_restrict`, `ptrace_scope`, `rp_filter`, `accept_source_route`), only `ptrace_scope` changes anything, and only between programs of the same user.
- **Topic 24 (open source as attack surface).** The four lines are the same on every server of the tool, but not visible in the answer to a connection attempt (table in section 11).

## Live tests for a later lab round

Each one on a booted guest, as root.

1. **BBR by sysctl alone** (all four releases, on Debian with the `genericcloud` image and its small kernel). Before: `modinfo -n tcp_bbr nf_conntrack` prints two paths. Fresh guest, only `/etc/sysctl.d/99-zz-<tool>.conf`, no `modules-load.d` file, no `modprobe`. Reboot. Expected: `cat /proc/sys/net/ipv4/tcp_congestion_control` prints `bbr`, `/sys/module/tcp_bbr` exists. With the sandboxed Xray unit running: `ss -ltni 'sport = :443'` shows `bbr`.
2. **Connection table on 1 GB** (24.04 and one Debian). Guest with 1 GB, ufw on, `/etc/modprobe.d/<tool>.conf`. Reboot. Expected: `nf_conntrack_max` 65536, `nf_conntrack_buckets` 8192. Delete the file, reboot: both about 7,600.
3. **Crash.** File with `kernel.panic = 10`, then `echo c > /proc/sysrq-trigger`. Expected: the guest is back after 10 seconds plus boot time. Repeat with `kernel.panic = 0`: it stays dead.
4. **Copy in the boot image** (26.04). Steps and expected values: end of section 0.
5. **Redirects on 26.04.** With and without the two `*` lines: `cat /proc/sys/net/ipv{4,6}/conf/<interface>/accept_redirects` after a reboot. Expected 0 and 0 with the lines. With ufw alone: 1 and 1.
6. **BBR on a real path.** Real server, client far away, 100 MB download through the proxy, five times with `bbr`, five times with `cubic`. Compare the median and, on the server, `nstat -az TcpRetransSegs`.
7. **Debian 13.** Read `kernel.yama.ptrace_scope`, `fs.nr_open` and `net.ipv4.conf.<interface>.rp_filter` on the official cloud image. Expected: 0, 2147483584, 2.

