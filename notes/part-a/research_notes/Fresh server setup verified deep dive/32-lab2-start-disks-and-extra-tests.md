# Second lab round, package F: start disks and the extra live tests of topics 10, 12 and 13 (topic 32)

Status: finished, with gaps (section 7). 2026-12-22. All results below are lab-tested on emulated virtual machines (QEMU without hardware support), unless a line says otherwise.

## Summary for the report

This topic built five start disks for the second lab round and ran live tests of topics 10 and 13 on one finished 24.04 server with real Xray clients. The lab machine was heavily overloaded, so times here say nothing about real servers.

**What the author's two statements mean here**
- *An open setup must give an attacker nothing:* what the server never writes down cannot be read after a break-in. The settings of topic 13 hold that promise in normal use. ufw's log is the exception.
- *Set up once, then forgotten:* nobody reads the firewall log on such a box, so it can go. A check that is run rarely must not cry wolf, and must see quiet faults.

**Results**
1. After 20 page loads by two users, no file and no journal line held their addresses or the site names.
2. ufw's shipped level `low` wrote 9 to 17 lines after an imitated hard reset, with the addresses of visited sites or of the decoy. No phone address was seen, but the case with many open connections was not valid. `ufw logging off` ends it and leaves the filter as it is.
3. `medium` writes both sides: the phone's address and the visited site.
4. `LimitCORE=0`, `MemorySwapMax=0` and `MemoryMax=75%` are in force and the VPN works.
5. The status check saw old lists, stopped updates and an unknown listener. It did **not** see Xray running as root without its sandbox, nor a switched-off automatic reboot. Two more read-only lines should close that (not run).
6. The status check called a healthy Xray and a healthy decoy dead, because one TLS handshake took longer than 10 s. Ask twice.
7. A link that was taken back stops working, and the server logs nothing about later attempts.
8. With plain HTTP sources, a clock that is only two days slow already stops `apt-get update`.

**Not proven:** HTTPS sources with a wrong clock (the control run failed too), site names in the journal through a `dns` section (not reproduced), an orderly reboot, 26.04, Debian, real phones, real providers. Section 7 has the list.

## Corrections to round 1

- Round 1 (00-checklist.md, item 4.10) said: keep `ufw logging low` | Correct: `ufw logging off`. `low` can write addresses of visited sites | Source: lab-tested, test L1

Corrections to round 2:

- Round 2 (13-privacy-abuse-teardown.md:115) said: `low` writes strangers "and in bursts VPN users too" | Incomplete: after a hard reset it also writes the visited sites | Source: lab-tested, test L1
- Round 2 (25-contradictions-and-live-test-plan.md:87) said: 4.10 opt, nothing | Correct: rec, `ufw logging off` | Source: lab-tested, test L1
- Round 2 (10-baselines-coverage-matrix.md:501) said: the status check names at least updates, reboot, list age and the unknown listener | Correct: not the reboot switch on the day of the fault | Source: lab-tested, section 3
- Round 2 (09-monitoring-alerts-backups.md, check 7) said: `xray_tls` with 0 as first number means trouble | Correct: on a starved server one timeout proves nothing | Source: lab-tested, section 3; the same in note 31, E4

Confirmed (24.04): note 13's L2 and L3; `medium` logs the addresses of proxy users (02:235); the old link is dead after a restart (13:413 to 416); the first new connection after an Xray restart can fail with `expired ticket` (08:283).

## Checklist rows

4.10 | ufw logging | rec | once | built-in | command: `ufw logging off` | lab-tested (24.04) | `low` can write visited sites after a hard reset, `medium` writes both sides.
7.2 | Core dumps | opt | once | built-in | value: `LimitCORE=0` in the Xray drop-in | lab-tested (24.04) | In force, VPN works.
8.10 | Xray logging | must | once | built-in | config: no `dns` section, `"access": "none"`, `"loglevel": "warning"` | lab-tested (24.04) | No address and no site name. `info` and a missing `"access": "none"` write names.
NEW | Status check: user and sandbox of Xray, reboot switch | rec | ongoing | script | two read-only lines (section 3) | gap lab-tested, lines not run | Both faults are invisible today.
NEW | Status check: ask twice before saying "dead" | rec | ongoing | script | second try after a timeout | false alarm lab-tested, remedy not run | One slow handshake is no proof.

## 1. Start disks

### Takeaway

All five disks are finished (23:42 UTC, two hours and 37 minutes after the start, instead of the planned 50 minutes). The reason is the host: up to ten machines shared four cores. Each disk was checked by booting an overlay of it. Four of them became the base of the next disk or of a test and worked there (the one of `r-std-0` needed Control-D once, see below). The overlay of `r-std-1` booted into kernel 7.0.0-56 and accepted the SSH key, but no command came back within four minutes: that machine got only 10 to 35 % of one core at the time. The disk itself was checked before: rebooted into the new kernel, cloud-init off, `sudo` works, `qemu-img check` without errors.

### What was built

Folder `/home/user/lab/25/start/`, described in `MANIFEST.md` there.

| Disk | Backing file | Content | Ready (UTC) |
|---|---|---|---|
| `n-std-0` | 24.04 image | first boot finished, 48 packages downloaded (116 MB), nothing installed | 21:54 |
| `r-std-0` | 26.04 image | first boot finished, 52 packages downloaded (258 MB), nothing installed | 21:54 |
| `r-std-K` | `r-std-0` | 40 packages upgraded, the kernel (7.0.0-56) is waiting | 22:14 |
| `n-std-1` | `n-std-0` | fully upgraded, rebooted, kernels 6.8.0-163 and 6.8.0-155, cloud-init off, admin `keeper` | 22:23 |
| `r-std-1` | `r-std-K` | the same for 26.04, kernels 7.0.0-56 and 7.0.0-48 | 23:42 |

Commands: lists and downloads `apt-get update`, `apt-get -y -d full-upgrade`. Upgrade: `apt-get -y -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade` with `DEBIAN_FRONTEND=noninteractive`. For `r-std-K` before it `apt-mark hold linux-virtual linux-image-virtual linux-headers-virtual linux-headers-generic`, after it `apt-mark unhold` with the same names. cloud-init off: marker file and `99-local.cfg` as in note 05, section 5.1.

### Times (emulated, six to eight machines on four cores)

| Step | 24.04 | 26.04 | first lab round |
|---|---|---|---|
| power on to SSH, first boot | 607 s | 752 s | 130 to 261 s |
| `apt-get update` (with its hooks) | 541 s | about 600 s | 161 to 226 s |
| download of all updates | 94 s | 90 s | - |
| power off | 99 s | 195 s | - |
| second boot to SSH | 608 s | 647 s | 211 to 265 s |
| full upgrade | 1,602 s (with kernel) | 417 s (without kernel) + about 3,300 s (kernel alone) | 722 s |
| of that, building the boot image | about 420 s | about 2,000 s | - |
| reboot into the new kernel | 274 s | 989 s, of that 5 to 6 minutes for `apparmor.service` | 211 to 265 s |

### Found on the way

- **26.04 stops in emergency mode when the disk shows up late.** Two boots of 26.04 (`r-std-0`, first try, and `r-std-K`) did not come up. `/etc/fstab` of the cloud image mounts `/boot` and `/boot/efi` by label, without `nofail`. systemd waits 90 s for each device. On the overloaded host that was not enough: `Timed out waiting for device /dev/disk/by-label/UEFI`, `Dependency failed for local-fs.target`, `You are in emergency mode`. SSH never starts. Control-D on the console continued the boot without any other step. 24.04 on the same host did not show it. This is a lab effect (real disks answer in milliseconds), but it shows what a missing `/boot/efi` does to a server: no SSH, only the console helps.
- **The first boot into a new kernel compiles all AppArmor profiles again.** On 26.04 `apparmor.service` ran for more than five minutes and SSH had to wait for it (26.04 starts sshd after `sysinit.target`). On real hardware this is seconds (inference), but it is the reason why the first boot after a kernel update takes longer than the others.
- The new boot image of 26.04 (43.9 MB, 982 modules) is smaller than the one that Canonical built into the cloud image (72.3 MB) and still complete. So a smaller file after an update is no sign of a cut-off image.
- `nice` does not help between machines on this host: each daemonized QEMU is a scheduler group of its own (`/proc/<pid>/autogroup`). `echo 5 > /proc/<pid>/autogroup` does it.
- The host's memory limit (13.7 GB for all machines together) was reached once at 22:05. The kernel killed one QEMU of tester E. `tb-size=256` on the `-accel` line saves about 0.8 GB per machine.

## 2. What the server knows about its VPN users (tests L1, L2, L3 of topic 13)

### The state that was used

"Finished server, 24.04": an overlay of `n-std-1`, then one script (`/home/user/lab/25/F/s/fin.sh`) that writes the files of the plan's order (note 25, R8) in the form that tester D uses: sshd file, ufw with 22 and 443 and `reject out 25/tcp`, 1 GB swap file, sysctl file, journald file (200 MB, 14 days, one file per day), `btmp` link, update files, Xray v26.11.9 by own steps with the sandbox and restart files, plus topic 13's three lines (`LimitCORE=0`, `MemoryMax=75%`, `MemorySwapMax=0`). Two users with their own ID and short ID. rsyslog was left on for the first search. One virtual processor, 1.5 GB.

The users are real Xray clients in a network namespace of the same machine. Their packets come in through a network card of their own (`198.51.100.11` and `.12`), pass the server's `INPUT` chain and leave through Xray to a web site, a decoy and a name server in the same namespace. So the firewall, the journal and the kernel see them like visitors from the internet.

### L2: search the whole server for a user (24.04, rsyslog on, ufw level `low`)

10 page loads by each of two users, to 20 different site names, one name that does not exist, one lookup without an answer, one private address, one stranger on port 443. Then:

```
grep -rlaF -e <client 1> -e <client 2> -e <stranger> -e <site domain> /var /etc /root /home      -> no file
journalctl since the start | grep the same                                                      -> 0 of 20 lines
grep -c '"(access|dns|show|xver)"' config.json   -> 1 (the line "access": "none")
```

**Prediction right:** no file, 0 lines. The search took 90 s. The visits here were quiet ones: the server never lost its connections. What happens then is test L1, and there the answer is a different one.

### L1: what ufw's log levels record about VPN users (24.04)

Real Xray clients, one level at a time, lines counted with `journalctl -k -g UFW`:

| What happens | `low` (as shipped) | `medium` | `off` |
|---|---|---|---|
| 15 page loads (12 for `medium`) | 0 lines | 36 lines: the phone's address for new connections (4 of 12, limit 3 per minute after 10), **and every outgoing connection of the server**: site address and port, decoy, DNS | not run |
| Xray restarts while 15 downloads run | 0 | not run | not run |
| bad line: 8 % loss and 60 ms delay each way, 25 page loads, 25 downloads cut off after 3 s | 0 | not run | not run |
| **the server forgets all connections** (like a power cut or a hard reset) while 15 downloads run | **17 lines in 45 s**, all from the *decoy's* address | not run | not run |
| the same with 4 downloads | **9 lines, all with the address of the visited site** | not run | **0** |
| the same with 3 downloads | 10 lines, all with the address of the visited site | not run | not run |
| the same, and the phone closes its app while the server is away | 11 lines, all with the address of the visited site | not run | not run |

One of the lines: `[UFW BLOCK] IN=vsrv OUT= ... SRC=203.0.113.50 DST=203.0.113.10 ... PROTO=TCP SPT=80 DPT=<high port> ... ACK URGP=0`.

- **Why.** After a hard reset the firewall's table of connections is empty. The visited site goes on sending for a while, because nobody told it that the connection is dead. The firewall takes its packets for strangers at a closed port, drops them and writes them down, up to 10 at once and then 3 per minute. Late data packets of the *phones* go to port 443, which is open, so they pass without a line.
- **So the shipped level can write site addresses.** Topic 13 found phone addresses with 40 artificial RST and FIN packets (13, section 1). None was seen here. **That does not refute topic 13:** its lines need more than ten such packets in a burst, and the run with 15 open connections and a closed app was not valid (0 connections were open). The valid run had three.
- **A normal restart is probably harmless (inference).** Then Xray stops first and closes its connections while the network is still up. The test "Xray restarts while 15 downloads run" gave 0 lines. The planned restarts of the tool are of this kind. Not tested with a real reboot.
- **`medium` is a diary:** time, phone, site address and port of new connections, only thinned out by the rate limit.
- **`ufw logging off`:** 0 lines in the same outage. `iptables -S INPUT` still begins with `-P INPUT DROP`, the two ACCEPT rules for 22 and 443 are there, no `LOG` rule is left in the kernel, the VPN works. Prediction of L1 ("expect 0") right.
- How the outage was made: outgoing packets blocked, all sockets of the server destroyed with `ss -K`, Xray killed, the connection table emptied over netlink, then everything started again. This imitates a hard reset, not an orderly reboot. The machine itself was not restarted, because the clients live inside it.
- Not measured: real phones over a day.

### L3: the three lines in the Xray drop-in

`systemctl show xray -p LimitCORE -p MemorySwapMax -p MemoryMax` prints `LimitCORE=0`, `MemorySwapMax=0`, `MemoryMax=1150255104` (75 % of 1.5 GB). `cat /sys/fs/cgroup/system.slice/xray.service/memory.swap.max` prints `0`. The VPN works. **Prediction right.**

## 3. Does the status check see what the audit tools missed? (topic 10, section 9, test 1)

State: the finished 24.04 server of section 2. Topic 9's `status.sh` ran healthy, broken and repaired. Lynis was not run again.

| Fault (topic 10, section 7) | Seen? | Lines |
|---|---|---|
| updates off, both apt timers masked | yes | `failed_units` names both timers. `upgrade_run_age_days=90` came from the stamps that I dated back; without that it grows day by day |
| automatic reboot switched off | **no** | shows only when a reboot has been waiting for days (`reboot_waiting_days`) |
| package lists 90 days old | yes | `security_list_age_days=90` |
| web panel as root on port 2053, port open in ufw | yes | `listen=tcp/2053 python3`, `iptables_open`, `ip6tables_open` |
| Xray as root, without its sandbox | **no** | no line changes |
| changed Xray binary | **not created** | writing to the running file fails with `Text file busy`. Topic 9 tested this fault itself: `xray_sha256` |

- **Prediction partly right.** Updates, list age and listener: yes. Reboot: not on the day of the fault.
- Two more read-only questions would close both gaps (proposal, not run): `systemctl show xray -p User -p NoNewPrivileges -p ProtectSystem`, and `apt-config dump | grep -E '^(APT::Periodic|Unattended-Upgrade::Automatic-Reboot)'`.
- After the repair the healthy values came back. A restart by hand sets `xray_NRestarts` to 0.
- **False alarm.** The healthy run said `xray_tls=0.000000 1 28` and `decoy_tls=0.000000 1 28`: both hit curl's limit of 10 s. Later runs on the same machine took 4.8 and 5.1 s and were fine. The likely cause is the starved processor (inference). Tester E saw the same on 26.04 (note 31, E4). One timeout is no proof: ask again before saying "dead".
- Run times 178, 96 and 139 s on this starved machine. Tester D's limit of 120 s (note 30, D7) would have cut off two of the three.

## 4. Package sources and a wrong clock (topic 10, section 9, test 6)

State: the same 24.04 server. `apt-get update` with its own list folder and one source, once over HTTP from a small copy inside the guest, once over HTTPS from `security.ubuntu.com`. Time limit 120 s.

| Clock | HTTP | HTTPS |
|---|---|---|
| correct | time limit | failed |
| 2 days slow | `Release file ... is not valid yet (invalid for another 1d 21h ...)`, exit 100 | failed |
| 60 days slow | the same, 59d 21h | failed |
| 2 years slow | time limit | failed |
| 60 days and 2 years fast | time limit | failed |
| corrected again | not run | time limit |

- **HTTP:** the "not valid yet" error is clear. The time limits say nothing: they also came with the correct clock.
- **HTTPS: no result.** It failed with the correct clock too, before and after. The script did not keep the reason; the lab's network path is a suspect. The prediction is neither right nor wrong.
- So a slow clock already stops updates without HTTPS. This removes part of the argument that HTTPS adds a new way to fail.

## 5. Xray's log with other settings (topic 13, table "Xray's default log")

State: the same server. Per setting: three good sites, one name that does not exist, one private address, one stranger.

| Setting | Lines | with a site name | with a client address |
|---|---|---|---|
| `dns` section with an outside service, no `log` object | 1 | 0 | 0 |
| no `dns` section, no `log` object | 1 | 0 | 0 |
| `"access": "none"`, `warning` | 1 | 0 | 0 |
| `"access": "none"`, `info` | 34 | 24 | 1 |
| `log` object without `"access": "none"` | 5 | 3 | 4 (with the user's label) |

- The one line is the refused private address, without a user, as topic 13 says.
- **`dns` section: topic 13's ten lines were not reproduced.** All three pages loaded, so my configuration probably did not use that DNS service at all (inference). This is no evidence against topic 13.
- In four of five settings the first page after the restart failed. The `info` log names a reason: `expired ticket`, known from 08:283.

## 6. Taking a link back (test L5)

State: the same server, two users. The configuration without user 2 was tested, put in place, Xray restarted. Core clients, no phone apps.

| | ID and short ID removed | only the ID removed |
|---|---|---|
| `systemctl restart xray` | 2.3 s | 1.2 s |
| user 1: first good page after the restart command | 16.3 s | 16.7 s (3 failed requests each) |
| removed user, three tries | reset after 2.6 to 4.0 s | closed after 0.17 to 0.23 s |
| lines in the server's journal about it | 0 | 0 |

- **Prediction right** for the removed link and the silent journal. Caveat: in the second case user 2 had no good page just before the removal either.
- The client made no log line in 60 s when nobody asked for a page. Phone apps may differ.
- How fast open downloads are cut was not measured: curl went on receiving at its slow rate until its own limit, probably from buffers.
- The 16 seconds belong to this slow machine.

## 7. Not reached

- Topic 13: L1 with real phones and with a real reboot, L3 after a reboot, L4 (teardown), L5 with phone apps, L6 (relay).
- Topic 10: Lynis on the broken server and with network, OpenSCAP on a real machine, both Debian tests.
- Topic 12: none, neither its lab tests (firewall rules of providers' images, password reset through the guest agent) nor those at real providers.
- Journal limits over several days. All extra tests on 26.04.
