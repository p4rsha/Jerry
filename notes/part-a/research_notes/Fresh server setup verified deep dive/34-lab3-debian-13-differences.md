# Topic 34: third lab round, where Debian 13 differs from Ubuntu

**Tests ran on the official Debian 13 cloud image `debian-13-genericcloud-amd64`. "Old image" is build `20261103-2651` of 2026-11-03 (Debian 13.7, kernel 6.12.115-2), and nearly every test ran on it. "Debian 13.8 after T1.3" is the same machine after it had updated itself in test T1.3 (kernel 6.12.122-1), not a fresh image. "New image" is build `20261217-2695` of 2026-12-17 (Debian 13.8), used untouched for the comparison and the user data test (T6.8) and for the full disk (T2.6).** The machines were emulated without hardware acceleration, one at a time, on a host with three other testers. So all times are far above those of a real server. The official `genericcloud` image is what Debian publishes. A provider's own Debian image can differ in the default user, the SSH files, the apt sources and the settings of cloud-init. Date of all tests: 2026-12-23.

The scripts are the code blocks of the report, copied by machine, with the placeholders filled in (`<admin>` is `keeper`, `<tool>` is `vps`). Lab-only changes on Debian were two, not three: a proxy line for apt and the lab certificate. The apt sources of the official image are `https://` already.

## Summary for the report

Debian 13 can stand beside the two Ubuntu releases. On the official cloud image steps 3 to 8, 12 and 13 ran as written, the server updated and restarted itself in a night without anybody, and SSH, firewall and Xray came back. **One line of the report breaks on Debian (the boot image check), one block must be added (updates), and one row that was "needed there, not proven" is proven (emergency shell).**

What the addendum must say:

1. **Boot image check (step 10).** Debian needs its own form: `lsinitramfs` ends with 0 **and** lists `init`. `zstd -tq` calls every healthy Debian image damaged, the size check misses late cuts. The form found 9 of 9 damaged files. `update-initramfs -u -k <version>` repairs. A cut image ends in an `(initramfs)` prompt for ever. But a killed compressor leaves no cut image here: apt ends with 100 and the old image stays.
2. **Little memory.** A kernel update passed with 512 MB, one processor and no swap: 233 MB stayed free, and 138 MB with 100 MB more in use. Swap was never touched. Debian 13 fits the smallest servers, like 24.04. `COMPRESSLEVEL=1` is not needed.
3. **Updates (step 8).** The same file works, plus the `Origins-Pattern` block for `-updates`. Ubuntu's line matches nothing there and does no harm. The exact file is in T1.4. The three reboot lines and all drop-in files are unchanged.
4. **needrestart.** Debian's version only lists services. The file with `$nrconf{restart} = 'a';` is needed and works. Trap: with mode `a`, needrestart restarts a long step that the tool runs as its own unit, and the script runs twice. Use `NEEDRESTART_MODE=l` there.
5. **SSH.** No socket unit: sshd holds the port. Step 5 works as written. The rollback fired three times for real and brought the login back each time. `sshd -t` does not see a port that is taken, so the rollback matters more here. The scan prints one harmless line, because the drop-in folder is empty.
6. **Emergency shell.** With a locked root, Debian gives no shell. With the two files of N-038 it does, and L2-2 restarts the server by itself.
7. **Firewall.** `ufw` 0.36.2 on the `nf_tables` backend, same paths, check script unchanged. Nine damaged states were named and repaired. The rollback form with `flush-all` first fired for the first time and works. **The repair block forgets `ufw reject out 25/tcp`, and the check does not see it.** This is no Debian matter.
8. **Xray.** Score `1.4 OK`, the three `SocketBind…` lines are enforced, the TLS health check works.
9. **Not needed on Debian 13:** `logrotate` for `btmp` (Debian's sshd does not write it), a comparison of `uname -v` with the package (every kernel update has its own name).

"Born ready" user data with an own host key (N-006, N-007) also works.

Not covered: a real provider's Debian image, arm64, a debian.org ISO installation, Debian 12.

## Corrections to round 1

- Report (step 10, line 611, and row N-068) said: the check is `zstd -tq` on 26.04 and "no image below 10 MB" on 24.04; for Debian "another check is needed there" | Correct: on Debian 13 `zstd -tq` calls every healthy image damaged, and the size check misses a cut above 10 MB. The right form is `lsinitramfs` with exit status 0 **and** a line `init` in its list. It found 9 of 9 damaged files and passed the whole one | Source: lab-tested, test T2.2
- Report (step 10, line 611) said: "The repair `update-initramfs -u -k <version>` was not tested" | Correct: on Debian 13 it rebuilds a cut-off image, exit 0, and the check is quiet afterwards | Source: lab-tested, test T2.3
- Report (line 611) said: "the listing tools never end on a damaged image" | Correct: that is dracut's tool on 26.04. Debian 13's `lsinitramfs` ended after at most 1.7 s on every damaged file | Source: lab-tested, test T2.2
- Report (status check, line 1033) said: "On Debian the two kernel lines are not enough, because a new build can keep the same name" | Correct: not on Debian 13. Every kernel update has its own name there, also a second build of the same version (`6.12.115+deb13.1` is package version 6.12.115-2). `kernel_running` equal to `kernel_newest` is enough | Source: lab-tested, T1.3 (before and after the update), and the package lists of `trixie` and `trixie-security`
- Report (row N-094) said for Debian: "`uname -r` hides the version" | Correct: on Debian 13 `uname -r` shows it, for example `6.12.122+deb13-cloud-amd64`. `uname -v` adds the package version and the date | Source: lab-tested, T1.3
- Report (row N-067) said: "Long steps as a named unit", and steps 6 and 9 set `NEEDRESTART_MODE=a` | Correct: do not combine the two. needrestart restarts the tool's own unit after a library update, and the script runs a second time. In a unit use `NEEDRESTART_MODE=l` | Source: lab-tested by accident, test T6.1
- Report (step 5, scan) said: the scan for foreign SSH settings prints nothing on a clean server | Correct: on Debian 13 it prints `grep: sshd_config.d/*.conf: No such file or directory`, because the folder is empty. Use `grep -s` | Source: lab-tested, test T4.2
- Report (step 5, last line of the clean-up) said: `systemctl reset-failed "user@<uid>.service"` | Correct: on Debian 13 it ends with 1 and "not loaded", because the unit had not failed. Ignore the exit status | Source: lab-tested, test T4.2
- Report (row 2.4) said: take packages from `-updates` too | Correct, but on Debian this is time zone data only: three packages on the day of the test. Kernel and library fixes come through the security archive | Source: lab-tested, test T1.2
- Round 2 (19-debian-ground-truth.md:852) said: `lsinitramfs /boot/initrd.img-<version> >/dev/null && echo ok` shows that the image is complete | Correct: not enough. It ends with 0 for an empty file and for an image that was cut between its two parts. Look for `init` in the list as well | Source: lab-tested, test T2.2
- Round 2 (19-debian-ground-truth.md:475) said: the user `debian` is in the group `netdev` | Correct: not in the official Debian 13 image, the group list lacks it. No effect on the setup | Source: lab-tested, test T4.1
- Round 2 (19-debian-ground-truth.md:134) said: "On Debian `uname -r` shows an ABI name" | Correct for 12, wrong for 13, see N-094 above | Source: lab-tested, T1.3
- Report (repair of a damaged firewall, lines 1046 to 1055, and row N-096: "the four rules") said: this block brings back the firewall of step 7 | Correct: it loses `ufw reject out 25/tcp`, and the check script still prints `OK`. Add the line before `ufw --force enable`, and run the separate check for port 25 after a repair. No Debian matter by its cause (inference), seen on Debian | Source: lab-tested, test T3.3
- Report (row 5.11) said for Debian 13: install `logrotate` against a growing `btmp` | Correct: not needed. sshd of Debian 13 does not write `btmp` | Source: lab-tested, test T6.7
- Report (row N-164) says "on 26.04" | Correct: Debian 13 has the same generator for SSH sockets. Without a vsock card only a local socket exists | Source: lab-tested, test T6.7
- Note 19 (19-debian-ground-truth.md:995) said: the refused restart prints "Access denied due to active block inhibitor" | Correct: `Call to Reboot failed: Access denied`, exit 1. Test the exit status, not the text | Source: lab-tested, test T6.3

Confirmed, and not lab-tested on Debian before:

- The `Origins-Pattern` line of step 8 (line 505, "never run"): works, test T1.2.
- The rollback of the firewall step with `flush-all` first (line 402, "was not fired itself"): fired and works, test T3.3.
- The rollback of step 5 with a script file, a mark file and `--on-boot=`: test T4.3.
- N-037, N-039: test T4.4. N-038, L2-2: test T6.2. N-069: test T6.3. Row 2.9: test T6.4. N-056: test T6.5. N-072: test T5.2.
- 2.3, 2.7: test T1.3. 4.8, N-047, N-048, N-096: tests T3.1 to T3.3. 3.9: test T4.2. 8.6, 9.20: test T5.1.

## Checklist rows

Only rows whose proof, rating or text changes for Debian 13. "Lab" means the official cloud image, emulated.

- N-068 | Before every restart: each boot image is whole. Debian 13: for each `/boot/vmlinuz-*`, `lsinitramfs <image>` ends with 0 and lists `init` | must | ongoing: each run | script | nothing (check) | lab 13 (T2.2: 9 of 9 damaged files found, no false alarm) | never `zstd -tq` and never the size check on Debian
- 2.3 | Automatic updates every day | must | once | built-in | the same file | lab 13: a night without anybody, 40 packages, own restart (T1.3) | in the image and on
- 2.4 | Take packages from `-updates` too | opt on Debian (was rec) | once | built-in | one more block in the same file: `Unattended-Upgrade::Origins-Pattern { "origin=Debian,codename=${distro_codename}-updates"; };` | lab 13 (T1.2, T1.4) | the `Allowed-Origins` line matches nothing there and does no harm. On Debian this archive holds time zone data and the like
- 2.7 | Automatic reboot, three lines | must | once | built-in | the same three lines | lab 13: restarted by itself, came back with SSH, firewall and Xray (T1.3, T2.5) | no change
- N-053 | `COMPRESSLEVEL=1` for Debian's boot image | leave out (was opt) | - | - | nothing | lab 13: a kernel update with 512 MB, one processor and no swap left 233 MB free, `zstd` took 57 MB (T2.5) | not needed
- 5.1 | Swap of 1 GB below 2 GB of memory | rec on Debian 13 (was must up to 1 GB) | once | built-in | same file and line | lab 13: works as written; the kernel update did not need it (T2.5) | a proposal from single runs. Keep it as a reserve
- N-006, N-007 | "Born ready" user data, own host key | opt | once | script, human | file: user data | lab 13 (T6.8), not at a provider | same keys as on Ubuntu
- 0.5 | Pick the release | must | once | human | value: the release | lab 13 (T2.5) | Debian 13 also fits 512 MB, like 24.04
- N-067 | Long steps as a named unit | rec | ongoing: each run | script | nothing | lab 13 (T6.1) | with `NEEDRESTART_MODE=l`, never `a`: needrestart restarts the tool's own unit
- N-094 | The running kernel is not older than 60 days | rec | ongoing | script | nothing (check) | lab 13 (T1.3) | on Debian 13 `uname -r` already shows the version
- 6.1 | BBR, one line | rec | once | built-in | same line | lab 13: `tcp_bbr` is in the reduced cloud kernel, `bbr` on Xray's listener, also after the restart | no change
- N-050 | LLMNR and mDNS off | rec, needed on Debian | once | built-in | same file | lab 13: port 5355 open as shipped (TCP and UDP, both families), closed after the file | no change
- L2-6 | Two more lines in the status check | rec | ongoing | script | nothing (check) | lab 13: both lines ran for the first time and were right (`xray`, `strict`, `yes`) | no change
- N-037 | No `ListenAddress` with a specific address | must, Debian | once | script | nothing (check) | lab 13 (T4.4): sshd ended and stayed dead after the address was there | no change
- N-038 | The two sulogin files | must on Debian | once | built-in | the same two files | lab 13 (T6.2): no shell without them, a root shell with them | no change
- N-039 | sshd that comes back by itself | opt, Debian | once | built-in | the same drop-in | lab 13 (T4.4) | no change
- L2-2 | Emergency mode restarts the server | rec | once | built-in | the same file | lab 13 (T6.2, with 45 s in place of 15 min) | was "not looked at"
- N-056 | The daily run repairs an interrupted dpkg | must | once | built-in | the same file | lab 13 (T6.5) | no change
- N-069 | No restart while apt works | must | ongoing: each run | script | nothing (check) | lab 13 (T6.3): refused with exit 1 | no change
- N-072 | Xray may open only TCP 443 and UDP | opt | once | built-in | the same three lines | lab 13 (T5.2): enforced | no change
- N-096 | Repair of a damaged firewall | rec | ongoing: when needed | script | commands, **plus `ufw reject out 25/tcp`** | lab 13 (T3.2, T3.3): nine states | a missing line on every release
- 2.9 | needrestart restarts services | rec | once | built-in | Debian needs the file `/etc/needrestart/conf.d/90-local.conf` with `$nrconf{restart} = 'a';` | lab 13 (T6.4) | without it services keep the old library
- 5.11 | `btmp` must not grow | leave out on Debian 13 | - | - | nothing | lab 13 (T6.7) | sshd does not write the file there
- 8.6 | Sandbox for Xray | must, unchanged | once | built-in | the same files | lab 13 (T5.1): score `1.4 OK` | no change

## 1. Automatic updates and the automatic restart

### Takeaway

**Yes to both.** A Debian 13 server with the report's files installed 40 waiting updates in the night, among them a new kernel, restarted itself, and came back with SSH, firewall, Xray, swap and kernel values. The timers and the drop-in files behave as on Ubuntu, because apt's unit files are the same bytes. Only one block must be added to `52unattended-upgrades-local`, and it matters little: on Debian it brings time zone data.

### T1.1 What the image ships (old image, lab-tested)

- `unattended-upgrades` 2.12 and `apt` 3.0.3 are installed. `/etc/apt/apt.conf.d/20auto-upgrades` has both lines with `"1"`. Both apt timers are `enabled` and `active`. So the image updates itself from the first day, but it never restarts: no `Automatic-Reboot` line.
- `apt-daily.service`, `apt-daily.timer`, `apt-daily-upgrade.service`, `apt-daily-upgrade.timer` and `/usr/lib/apt/apt.systemd.daily` have the same SHA-256 as on Ubuntu 24.04 and 26.04.
- `needrestart`, `ufw`, `unzip`, `nftables`, `logrotate`, `cron` and `rsyslog` are not installed. `iptables` 1.8.11 (nf_tables), `polkitd`, `zstd`, `curl`, `apt-listchanges` are.
- Sources: `/etc/apt/sources.list.d/debian.sources` with `mirror+file:///etc/apt/mirrors/debian.list` and `debian-security.list`. The two list files hold `https://deb.debian.org/debian` and `https://deb.debian.org/debian-security`. Suites `trixie`, `trixie-updates`, `trixie-backports`, `trixie-security`.

### T1.2 Which origin lines match (old image after `apt-get update`, lab-tested)

The program's own functions `get_allowed_origins()` and `is_allowed_origin()` were called with three states of the configuration.

| Archive | Origin, suite, codename, label in the release file | As shipped | Report's file with `Allowed-Origins` only | With the `Origins-Pattern` line |
|---|---|---|---|---|
| main archive (point releases) | `Debian`, `stable`, `trixie`, `Debian` | allowed | allowed | allowed |
| security | `Debian`, `stable-security`, `trixie-security`, `Debian-Security` | allowed | allowed | allowed |
| `-updates` | `Debian`, `stable-updates`, `trixie-updates`, `Debian` | **not** | **not** | allowed |
| backports | `Debian Backports`, `stable-backports`, `trixie-backports`, `Debian Backports` | not | not | not |

- Ubuntu's line becomes the rule `o=Debian,a=trixie-updates`. Debian's archive name is `stable-updates`, so the rule matches nothing. It does no harm.
- `apt-config dump` shows both lists side by side: the three shipped `Origins-Pattern` lines stay, ours is added.
- On the day of the test `trixie-updates` held three packages: `tzdata`, `tzdata-legacy`, `libdatetime-timezone-perl`. So on Debian this line is about time zone data. Kernel and library fixes come through the security archive.

### T1.3 The unattended night (old image, 2048 MB, 2 processors, lab-tested, 07:57 to 08:18 UTC)

**State before:** all files of steps 3 to 8, 12 and 13, no full upgrade. Kernel 6.12.115-2, 40 updates waiting, one of them a new kernel. The machine was restarted once. Then only the clock was moved. Nobody started an apt service and nobody was logged in while the updates ran.

**The timers did it alone:**

```
05:42:53 apt-daily.timer          fired at once, because it was overdue and the lab had set its random delay to 0
05:42:53 to 05:45:18 apt-daily.service          Result=success   TriggeredBy=apt-daily.timer
06:00:08 both timers fired at their calendar time
06:00:08 to 06:02:07 apt-daily.service          (lists again)
06:02:07 to 06:15:54 apt-daily-upgrade.service  waited for the first one, then installed
```

`/var/log/unattended-upgrades/unattended-upgrades.log`:

```
06:02:20 INFO Allowed origins are: o=Debian,a=trixie-updates, origin=Debian,codename=trixie,label=Debian, origin=Debian,codename=trixie,label=Debian-Security, origin=Debian,codename=trixie-security,label=Debian-Security, origin=Debian,codename=trixie-updates
06:03:58 INFO Packages that will be upgraded: base-files dbus ... linux-image-cloud-amd64 ... zstd
06:15:43 INFO All upgrades installed
06:15:48 WARNING Found /var/run/reboot-required, rebooting
```

- 40 packages in 18 small steps, 13 minutes 47 seconds of processor time, lowest available memory 1,520 MB, no swap used, no question, nothing killed.
- The console showed the restart, and 70 seconds later the login prompt.
- **After the restart:** kernel 6.12.122-1, `running`, no failed unit, SSH by key, the report's firewall check printed `OK` (IPv4 and IPv6), Xray `active` and `running` with `NRestarts=0`, swap on, all four kernel values there, three requests through the tunnel answered 200. `kept-back` empty, `dpkg --audit` empty, `0 upgraded, 0 newly installed`. The old kernel stays installed.
- `apt-daily-upgrade.service` ends in the journal with `code=killed, status=15/TERM` and `Failed with result 'signal'`, as on Ubuntu: its own restart stops it.
- One harmless pair of lines at the start of the unit: `Found left-over process ... (sh) in control group`. They come after the repair line of N-056 has run `dpkg`. Probably needrestart's status logger for dpkg (inference).

**The only lab change to the timers** was a drop-in with `RandomizedDelaySec=0`, to keep the test short. The first try without it showed the random delay at work, on Debian's systemd 257 as on Ubuntu: after the clock was moved 11.5 hours ahead, the overdue upgrade was planned for 75 minutes later and the lists for almost 12 hours later. A new detail: **every `systemctl daemon-reload` throws the dice again.** One package script reloaded systemd, and the two dates moved from 06:45 and 17:19 to 06:19 and 09:02. Harmless, but a tool must not store these times.

### T1.4 The file that works on Debian 13

`/etc/apt/apt.conf.d/52unattended-upgrades-local`, root:root, 0644, complete, after step 13. This text ran in T1.3:

```
APT::Periodic::Update-Package-Lists "always";
APT::Periodic::Unattended-Upgrade "always";
APT::Periodic::AutocleanInterval "7";
DPkg::Lock::Timeout "600";
APT::Update::Error-Mode "any";
Dpkg::Options {
   "--force-confdef";
   "--force-confold";
};
Unattended-Upgrade::Allowed-Origins {
   "${distro_id}:${distro_codename}-updates";
};
Unattended-Upgrade::Remove-Unused-Dependencies "true";
Unattended-Upgrade::Origins-Pattern {
   "origin=Debian,codename=${distro_codename}-updates";
};
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-WithUsers "true";
Unattended-Upgrade::Automatic-Reboot-Time "now";
```

- Only the `Origins-Pattern` block is Debian's. It must stand in the file before step 13 adds the three last lines, or be added in any order: apt joins all lines.
- The three drop-in files for the apt services (`10-repair.conf`, two times `20-<tool>.conf`) are unchanged.
- Everything else in the file has the same name and the same effect as on Ubuntu.

### Gaps

- The random delay of the timers was set to 0 in the lab. That the night also starts with the delay was only seen in the planned times.
- One night only, one image. The clock was moved, the server did not wait for real hours.

## 2. The kernel update and the boot image

### Takeaway

Debian 13 builds the boot image with `initramfs-tools` and `zstd` level 9. The report's two checks do not fit: use `lsinitramfs` with exit status 0 **and** `init` in the list. A kernel update passed with 512 MB and no swap. A cut-off image is as deadly as on 26.04, but Debian's builder makes one far less likely.

### T2.1 How Debian 13 builds the boot image (verified: [initramfs-tools 0.148.4](https://sources.debian.org/src/initramfs-tools/0.148.4/); the settings read on the old image)

- The builder is `initramfs-tools` 0.148.4 with `mkinitramfs`. `dracut` is not installed. A kernel package runs the files in `/etc/kernel/postinst.d` in this order: `initramfs-tools` (builds the image), `unattended-upgrades` (writes the restart flag), `zz-update-grub`.
- Compression: `COMPRESS=zstd` in `/etc/initramfs-tools/initramfs.conf`, no level set. `mkinitramfs` then uses level 9 on all processors: `zstd -q -9 -T0`. `COMPRESSLEVEL=1` in a file under `/etc/initramfs-tools/conf.d/` changes the level.
- The image has **two parts**: first an uncompressed archive with everything that is packed already (the kernel modules, `*.ko.xz`), then the rest as one `zstd` stream. This is why `zstd -t` does not know the file.
- A failure is passed on. Every stage of the pipe writes its error to the exit status. `update-initramfs` builds `initrd.img-<version>.new`, renames it only after success, and syncs the file system. After a failure it deletes the `.new` file, prints `update-initramfs: failed for ...` and ends with an error.

### T2.2 Which form of the step 10 check is right for Debian 13 (Debian 13.8 after T1.3, lab-tested)

Copies of the healthy image `initrd.img-6.12.122+deb13-cloud-amd64`, 18,691,794 bytes: the uncompressed part ends at byte 7,591,936, the `zstd` part is 11,099,858 bytes long.

| File | Bytes | 26.04 form: `zstd -tq` | 24.04 form: `find -size -10M` | `lsinitramfs`: exit status, `init` in the list | Exit status 0 **and** `init` in the list |
|---|---|---|---|---|---|
| **whole** | 18,691,794 | **"unsupported format"** (false alarm) | good | 0, yes | **good** |
| empty | 0 | error | found | **0**, no | **damaged** |
| cut at 500 kB | 512,000 | error | found | 1, no | **damaged** |
| cut in the first part | 3,795,968 | error | found | 1, no | **damaged** |
| cut exactly between the parts | 7,591,936 | error | found | **0**, no | **damaged** |
| cut 100 kB into the second part | 7,694,336 | error | found | 1, no | **damaged** |
| cut in the middle of the second part | 13,141,865 | error | **missed** | 1, no | **damaged** |
| last 100 bytes missing | 18,691,694 | error | **missed** | 1, **yes** | **damaged** |
| last byte missing | 18,691,793 | error | **missed** | 1, **yes** | **damaged** |
| 64 kB of zeros in the middle, same size | 18,691,794 | error | **missed** | not noted | **damaged** |

- The 26.04 form calls every healthy Debian image damaged. In the finished server it named both images in `/boot`.
- The 24.04 form is quiet on a healthy image, because the cloud kernel's image has 18 MB. It misses every cut above 10 MB.
- `lsinitramfs` does **not** hang on Debian 13, other than on 26.04: 0.3 to 1.7 seconds for each file, emulated. But its exit status alone is not enough (empty file, cut between the parts), and the list alone is not enough (cut near the end). Both together saw every case.

**The check for Debian 13**, as root. Good means no output:

```sh
for k in /boot/vmlinuz-*; do i="/boot/initrd.img-${k#/boot/vmlinuz-}"
  [ -e "$i" ] || { echo "missing: $i"; continue; }
  l=$(timeout 300 lsinitramfs "$i" 2>/dev/null) && printf '%s\n' "$l" | grep -qx init || echo "damaged: $i"
done
```

- `lsinitramfs` belongs to `initramfs-tools-core`, so it is there whenever Debian builds an image. On a server where it is missing, the loop says `damaged`: the tool must look with `command -v lsinitramfs` first.

### T2.3 The repair `update-initramfs -u -k <version>` (lab-tested)

The image of the running kernel was cut by 1,500,000 bytes. The 24.04 form printed nothing, the new check named the file. `update-initramfs -u -k 6.12.122+deb13-cloud-amd64` ended with 0 after 148 s (emulated, 2 processors), the image had 18,691,817 bytes, the check printed nothing. The report says that this repair was not tested: on Debian 13 it works.

### T2.4 A cut-off boot image at the next start (lab-tested, the counterpart of test A2a)

`truncate` by 1,500,000 bytes (8 percent missing), `sync`, `systemctl reboot`. Console:

```
Initramfs unpacking failed: ZSTD-compressed data is truncated
Begin: Running /scripts/local-block ... done.
/init: 540: /init: blkid: not found                     (about 30 times)
Gave up waiting for root file system device.  Common problems: ...
ALERT!  PARTUUID=<cut> does not exist.  Dropping to a shell!
(initramfs)
```

- The server stays there for ever: no SSH, no restart. This is not the kernel panic of 26.04 (test A2a), because the kernel had already unpacked the first 92 percent, `init` among them. The result is the same: the server is dead. A cut near the front would lack `init` and should end in the panic (inference).
- `kernel.panic = 10` cannot help here: there is no panic.
- The shell on the web console is no way back: `modprobe`, `blkid`, `grep` were missing, so the disk could not be reached.
- The boot menu cannot be opened. 60 times Escape after a reset, on the serial console and on the keyboard: the same kernel started again.
- **So the step 10 check is as important on Debian 13 as on 26.04, and it needs its own form.** The chance of such an image is smaller, see T2.5 and T2.6.

### T2.5 A kernel update with little memory, through the real daily unit (old image, lab-tested)

State before: the finished server with everything updated except the kernel (`linux-image-cloud-amd64` 6.12.115-2 to 6.12.122-1 waiting), Xray running, the report's files of steps 8 and 13. Then `systemctl start apt-daily-upgrade.service` and no further action. Memory was sampled every 2 to 3 seconds.

| Memory | Swap | Processors | Result | Lowest available memory | Largest `zstd` | Time |
|---|---|---|---|---|---|---|
| 512 MB (`MemTotal` 474,828 kB) | none | 1 | **finished, restarted by itself, new kernel, both images whole, Xray and the firewall there** | **233 MB** | 57 MB | 12 min with the restart |
| 512 MB | the report's file, 1 GB | 1 | **the same good result**, swap was never used | 240 MB | 57 MB | 12 min with the restart |
| 512 MB, 100 MB of it filled by a file in memory | none | 1 | **the same good result** | 138 MB | 57 MB | 10 min with the restart |
| 1024 MB | none | 2 | **the same good result** | 563 MB | 73 MB | 9 min with the restart |

- No out-of-memory message, `dpkg --audit` empty, `0 upgraded`. The unit's own memory peak was 258 MB and 398 MB. The biggest program was `unattended-upgrade` itself with 220 MB (two processes, counted twice where they share memory), not `zstd`.
- `zstd` needs far less than on Ubuntu 26.04, where note 27 measured 148 MB with one processor (test A1). Here it was 57 MB with one and 73 MB with two. The case with 100 MB filled froze 26.04 (note 27, run 3b); Debian 13 passed it.
- Each line of the table is one run, on the 18 MB image of the reduced cloud kernel.

### T2.6 The compressor is killed while it builds the boot image (Debian 13.8 after T1.3, lab-tested, a simulation)

`/usr/bin/zstd` was replaced by a script that writes 3 MB and then kills itself with `SIGKILL`, as the kernel does when memory runs out. A real shortage of memory was not produced.

- `update-initramfs -u -k <version>`: `Killed`, `E: mkinitramfs failure zstd -q -9 -T0 137`, `update-initramfs: failed for ... with 1.`, **exit 1**. The image in `/boot` was the same file as before (SHA-256), no `.new` file was left.
- The same through apt (`install --reinstall` of the kernel package): **apt ends with 100**, the package is `iF`, `dpkg --audit` names it, the old image is untouched.
- After the real `zstd` was back, `dpkg --configure -a`, which is the line of `10-repair.conf`, built the image: exit 0, `dpkg --audit` empty, the check quiet.
- **So on Debian 13 a killed compressor is reported and does not leave a cut-off image.** Ubuntu 26.04 hides this fault (note 27).
- A trap: `lsinitramfs` needs a working `zstd` itself. While the stand-in was there, the check called both healthy images damaged. The check must not run while the tools are broken.
- A full disk (new image, 16 MB free for root): `mktemp: failed to create directory ... No space left on device`, `update-initramfs: failed for ...`, exit 1, the old image stayed the same file and whole. The builder stopped at its first step. A disk that fills up in the middle of the writing was not produced.

### Gaps

- A real out-of-memory kill during the build, and a disk that fills up in the middle of the build.
- Kernel updates on arm64 and with the full kernel `linux-image-amd64`, whose boot image is bigger.

## 3. The firewall

### Takeaway

Everything of step 7, the check script and the repair work unchanged on Debian 13, at the same paths, in both address families, and after every restart. The rollback with `flush-all` first has now fired for real. One fault of the report showed up that is no Debian matter: the repair block drops the rule against port 25.

### T3.1 Step 7 as written (old image, cloud kernel, lab-tested)

- `ufw` 0.36.2-9, `iptables` 1.8.11 with the backend `nf_tables` (`/usr/sbin/iptables` leads to `xtables-nft-multi`). Kernel modules in use: `nf_tables`, `nft_compat`, `nft_limit`, `xt_conntrack`, `xt_recent`, `xt_hl`, `xt_addrtype`, `xt_limit`, `xt_tcpudp`, `xt_LOG`. The reduced cloud kernel has them all.
- `ufw-init` is at `/usr/lib/ufw/ufw-init`, the path of the report. `/lib/ufw/ufw-init` is the same file through the link `/lib`.
- All commands of step 7 returned what the report shows. `ufw logging off`: `LOGLEVEL=off`, no `LOG` rule in the kernel, in both families. `ufw reject out 25/tcp` stands in both families.
- The report's check script, unchanged: `OK`, exit 0.
- **After three restarts, one of them the unattended one with a new kernel, the rules were in the kernel each time**, in both families, and the check printed `OK` again.
- `net.ipv4.conf.*.rp_filter` is 2 on Debian 13, `ufw` does not change it.

### T3.2 The report's check and repair against nine damaged states (Debian 13.8 after T1.3, lab-tested, the counterpart of test C1)

Seen from a second network namespace over IPv4 and IPv6. Port 8080 had a listener without a rule. The repair was the report's block (`ufw-init flush-all`, `ufw --force reset`, the rules, `ufw --force enable`) plus `ufw reject out 25/tcp`, unchanged paths.

| Damage | The check says | From outside | The server's own connections | After the repair |
|---|---|---|---|---|
| none | `OK`, exit 0 | 22 and 443 open, 8080 silent | work | |
| policy of `INPUT` to `ACCEPT` | the whole chain, exit 1 | **8080 open** (IPv4) | work | `OK`, same text |
| open ports emptied | `iptables open ports: none` | 22 and 443 silent (IPv4) | work | `OK`, same text |
| all rules flushed, policy `ACCEPT` | ten lines | everything open | work | `OK`, same text |
| the same, then `ufw reload` | `INPUT: -P INPUT DROP` | **IPv4 dead**, IPv6 good | **dead**, also to `127.0.0.1` | `OK`, same text |
| a foreign rule in front | the whole chain | 8080 open | work | `OK`, same text |
| a foreign rule inside ufw's chain | `14 rules instead of 13` | 8080 open | work | `OK`, same text |
| ufw's basic rules emptied | three lines | IPv4 silent | **dead** | `OK`, same text |
| one port too many (`ufw allow 8080/tcp`) | four lines, kernel and next boot | 8080 open | work | `OK`, same text |
| a line in `before.rules` that cannot be loaded | `13 rules instead of 14` and `next boot: before.rules cannot be loaded` | good until the restart | work | `OK`, same text |

- "Same text" means that `iptables -S` and `ip6tables -S`, 239 lines, were the same as after the first start.
- In every state `ufw status` said `active` and `systemctl is-active ufw` said `active`. Neither shows any damage, as on Ubuntu.
- One repair took 32 to 54 s, emulated. `ufw reset` keeps no old files, because the block deletes them.
- `ufw reload` on emptied rules cuts the server off on Debian 13 too. So row N-048 holds.

### T3.3 Two more facts about the repair and the rollback (lab-tested)

- **The report's repair block loses one rule of step 7.** Run alone, as printed (lines 1046 to 1055 of the report), it removes `ufw reject out 25/tcp`, because `ufw --force reset` empties the rule files and the block does not write the line again. Before: one `REJECT OUT` line for port 25 in each family. After: none. **The check script still printed `OK`**, because it reads only the incoming side. The same commands run on Ubuntu, so this is not a Debian matter (inference, seen on Debian only). Cure: put `ufw reject out 25/tcp` before `ufw --force enable`. `LOGLEVEL=off` stays, `reset` does not touch `ufw.conf`.
- **The rollback of step 7 in the report's form, with `flush-all` first, fired for real.** The report calls this form a conclusion. State before: IPv4 emptied and `ufw reload`, so SSH was dead from outside. It fired in the planned second, ran 20 s, `Result=success`. Afterwards both families had `-P INPUT ACCEPT`, `ENABLED=no`, `Status: inactive`, and SSH answered again. `systemctl is-active ufw` still said `active`, so row L2-1 holds on Debian 13 too.
- The report's repair block then brought the firewall back: `OK`.

### Gaps

- `ufw limit` was not tried. The report does not use it.
- The nft table against packets with IP options (row N-049) was not run on Debian by this topic.

## 4. SSH

### Takeaway

No socket activation: sshd holds port 22 itself. Step 5 works as written. The image ships no drop-in file, and every drop-in wins over the main file. The rollback fired three times for real and brought the login back each time.

### T4.1 What the image ships (old image, untouched, lab-tested)

- `openssh-server` 1:10.0p1-7+deb13u4. `ssh.service` is `enabled` and `active`, `ssh.socket` is `disabled` and `inactive`. sshd itself holds port 22 on IPv4 and IPv6. `sshd.service` is an alias.
- `/etc/ssh/sshd_config.d/` is **empty**. cloud-init wrote no `50-cloud-init.conf`, because the user data of the lab had no `ssh_pwauth`.
- Active lines of `/etc/ssh/sshd_config`, with their line numbers: `12 Include /etc/ssh/sshd_config.d/*.conf`, `57 PasswordAuthentication no`, `64 KbdInteractiveAuthentication no`, `87 UsePAM yes`, `92 X11Forwarding yes`, `96 PrintMotd no`, `114 AcceptEnv LANG LC_* COLORTERM NO_COLOR`, `117 Subsystem sftp`, `125 ClientAliveInterval 120`. The image build added the lines 57 and 125. `Include` is the first active line, so **every drop-in file wins over the main file**.
- `sshd -T`: `permitrootlogin without-password`, `passwordauthentication no`, `kbdinteractiveauthentication no`, `x11forwarding yes`, `persourcepenalties` on with OpenSSH's defaults.
- Root is locked (`L`). `/root/.ssh/authorized_keys` holds the key with a command that prints `Please login as the user "debian" rather than the user "root".`
- `/run/sshd` exists while the service runs.
- The search path of a normal user over SSH is `/usr/local/bin:/usr/bin:/bin:/usr/games`. `ufw`, `sysctl`, `swapon`, `tc`, `modinfo`, `sshd` and `iptables` were all "not found" for the user `debian`. With `sudo` or a full `PATH` they are there.

### T4.2 Step 5 as written (old image, lab-tested)

- The scan before the change printed one line that is no finding: `grep: sshd_config.d/*.conf: No such file or directory`, because the folder is empty. The report's comment says "nothing". A tool that takes any output for a problem stops here. Cure: `grep -s`, or `2>/dev/null`.
- The rollback was armed (`active`), the drop-in written, `sshd -t` 0, `allowusers keeper` and `port 22`, `systemctl try-reload-or-restart ssh` 0. The main process stayed the same (a real reload), both listeners stayed.
- From outside: `keeper` 0; `root`, `debian` and a password login each 255 with `Permission denied (publickey).`; `keeper` again 0. No pause was needed between the tries.
- `systemctl stop vps-rollback.timer` 0, no mark file. `passwd -l root`, `userdel -r debian`, the removal of `90-cloud-init-users` and `visudo -c` worked. The last line of the block, `systemctl reset-failed "user@1000.service"`, printed `Unit user@1000.service not loaded` and ended with 1. That is the good case on Debian: no unit had failed. A tool must not take this exit status for an error.

### T4.3 The rollback of step 5 fired for real, three times (Debian 13.8 after T1.3, lab-tested)

The report's script file and the mark file, armed with `systemd-run --unit=vps-rollback --timer-property=AccuracySec=1s --on-boot=<uptime + 60>s`. After arming came the damage and one `systemctl daemon-reload`. The login was tried from outside every 2 seconds, one other session stayed open all the time.

| Damage | `sshd -t` | What happened | New logins fail | Back after the rollback |
|---|---|---|---|---|
| a wrong name in `AllowUsers`, reload | 0 | sshd runs with the new settings | yes, `Permission denied (publickey)` | **yes**, 74 s after the start of the test |
| a wrong value, then `systemctl try-reload-or-restart ssh`, then `restart` | 255 | the reload is **refused** with exit 1, sshd goes on with the old settings. Only the `restart` kills it: `failed` after five tries | yes, connection reset | **yes**, 73 s |
| a port that another program holds, reload | **0** | the reload ends with exit 1, sshd ends with 255, `NRestarts=0`, `failed` | yes, connection reset | **yes**, 75 s |

- The timer fired in the planned second. The service ran for 7 seconds, `Result=success`, and the mark file was there. `systemctl daemon-reload` did not disturb it. The open session lived through all three.
- After the rollback, `systemctl is-active vps-rollback.timer` is `inactive`, and the old settings were back (`port 22`, `allowusers keeper`).
- The third row is the reason for the rollback on Debian: `sshd -t` does not see a used port, and Debian's sshd holds its port itself. On Ubuntu the port belongs to `ssh.socket`.
- `systemctl try-reload-or-restart ssh` ends with 1 in both bad cases. A tool that reads this exit status knows at once.
- One harmless line in the journal after the rollback: `Failed to open /run/systemd/transient/vps-rollback.service: No such file or directory`.

### T4.4 A listen address that does not exist yet, rows N-037 and N-039 (lab-tested)

`ListenAddress 198.51.100.7` in a drop-in, while no interface has this address:

- `sshd -t` says 0. `systemctl restart ssh` ends with 1. The journal: `error: Bind to port 22 on 198.51.100.7 failed: Cannot assign requested address`, `fatal: Cannot bind any address`, exit status 255, `failed`, `NRestarts=0`, no listener.
- Then the address was added. 45 seconds later sshd was still dead. **So N-037 is confirmed on Debian 13: sshd ends and nobody starts it again.** The shipped unit has `Restart=on-failure` and `RestartPreventExitStatus=255`.
- With a drop-in for `ssh.service` (`StartLimitIntervalSec=0`, an empty `RestartPreventExitStatus=`, `RestartSec=30s`): `auto-restart`, and after the address was added sshd was `active` by itself at the next try. **N-039 works on Debian 13.**

### T4.5 A second port with a reload only (note 19, live test 1, lab-tested)

`Port 22` and `Port 2222` in the drop-in, `sshd -t && systemctl reload ssh`: exit 0, four listeners (22 and 2222, both families), the same main process, the session lives. Taking the line away and a second reload closed 2222 again. No socket unit is involved, so no `daemon-reload` is needed. The main process has the same number before and after.

### Gaps

- A provider's own Debian image can have `ssh.socket` on, a line `PermitRootLogin yes` in the main file, or its own drop-in files. This was not tested.
- The rollback was not tested over a restart of the server: the timer lives in memory only, on Debian as on Ubuntu.

## 5. The Xray service

### Takeaway

The unit file and its two drop-in files work unchanged. Score `1.4 OK`, the three `SocketBind…` lines are enforced as on 26.04, and the TLS health check tells the truth.

### T5.1 The report's files on Debian 13 (old image, lab-tested)

- The three unit files of the report, unchanged. `systemd-analyze --recursive-errors=no verify` 0, `run -test` as user `xray` 0, `systemctl enable --now` 0. `ActiveState=active`, `SubState=running`, `NRestarts=0`, `UnitFileState=enabled`, one listener on 443 with `bbr`.
- `systemd-analyze security xray`: **`1.4 OK`**, the same number as on 26.04.
- The running process has one capability (`CapEff 0000000000000400`, bind to low ports), `NoNewPrivs 1` and a system call filter. 42 MB of memory.
- It came back by itself after all restarts of this topic.
- The health check of the status script: `xray_tls=0.613872 0 16` after the unattended night, `1.715048 0 16` right after the installation. The first value above 0 and the second value 0 mean healthy. The third value was 16, one of the numbers that the report names as harmless.
- With a real Xray client on the same machine: three requests through the tunnel 200, a private address and `localhost` through the tunnel blocked, a stranger's browser gets the decoy site (200, certificate valid).
- systemd 257.13 on Debian 13 is built with `+BPF_FRAMEWORK`, and `libbpf1` 1.5.0 is installed. The `SocketBind…` lines need both.

### T5.2 The sandbox lines, enforced or not (Debian 13.8 after T1.3, lab-tested)

- **The three `SocketBind…` lines are enforced on Debian 13**, as on 26.04. A second inbound on TCP 9443 in Xray's config: Xray ended with 255 and `failed to listen tcp on 0.0.0.0:9443 ... bind: operation not permitted`, and systemd tried again and again. The same config without the three lines (control): it listened on 443 and 9443. With the report's file and the report's config again: 443 only.
- The three lines alone, with a small test program: TCP 9443 and a random TCP port refused on IPv4 and IPv6, UDP allowed on every port, outgoing TCP works.
- `IPAddressDeny=` with the report's four ranges alone: `10.0.2.2` timed out, a public address was reached. The health check through `127.0.0.1` works with the lines in place (T5.1).
- One trap for the tool: `systemctl restart xray` ended with **0** although Xray could not start, because the unit has no `Type=` line (so `simple`) and Xray fails a moment later. So row N-082 (state and port after 3 s) is needed on Debian as well.
- Kills: `SIGTERM` to the process 4.9 s, first `SIGKILL` 7.3 s, second `SIGKILL` 11 s until port 443 listened again (emulated). `NRestarts` counted 1, 2, 3. `RestartSteps=5` and `RestartMaxDelaySec=1min` are accepted by systemd 257 without a message.
- Running process: `CapEff` and `CapBnd` `0000000000000400`, `NoNewPrivs 1`, `Seccomp 2`.

### Gaps

- The traffic tests used IPv4 addresses inside the guest, no foreign network and no arm64.

## 6. Statements of the report and of note 19, settled on the running system

### Takeaway

Of note 19's 26 live-test points, 23 are settled for Debian 13 and all but two details were right. Wrong or outdated were: the `lsinitramfs` check without a look at the list, `uname -r` "hides the version", `logrotate` for `btmp`, the group `netdev`.

### T6.1 A new trap: needrestart restarts the tool's own unit (old image, lab-tested by accident, 08:42 UTC)

I ran a full upgrade as a named unit, the way row N-067 proposes: `systemd-run --unit=kprep sh -c "bash ... apt-get -y full-upgrade ..."` with `DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a`. The upgrade brought a new `libc6`. The journal:

```
08:42:09 (apt) End-Date
08:42:23 Stopping kprep.service - [systemd-run] ...
08:42:24 kprep.service: Consumed 9min 28.018s CPU time
08:42:24 Started kprep.service - [systemd-run] ...
08:43:47 kprep.service: Deactivated successfully.
```

- needrestart runs as a hook at the end of apt. In mode `a` it restarts every service whose processes still use old libraries. The shell and the `apt-get` of the tool's own unit are such processes. So it stopped the unit and started it again, and **the whole script ran a second time**.
- Its list of exceptions (`$nrconf{override_rc}` in `/etc/needrestart/needrestart.conf`, 3.11) names `apt-daily.service`, `apt-daily-upgrade.service` and `unattended-upgrades.service`, but no foreign unit. The daily updates are safe (T1.3). **verified** in the file. The list of Ubuntu 24.04 has the same three names, so the same trap is likely there (inference, not run).
- dpkg was finished when it happened, so nothing broke. But the tool loses the exit status and the log of the first run, and a script that is not safe to run twice does harm.
- Cure for a long step in a unit: do not set `NEEDRESTART_MODE=a` there. Use `NEEDRESTART_MODE=l` (list only), because step 11 restarts the server anyway. Or run the step over plain SSH, as the end-to-end run did.
- The variable wins over the file: `needrestart` reads `NEEDRESTART_MODE` first and its config second (verified in the program, lines 239 and 240). So `NEEDRESTART_MODE=l` protects a unit also when `90-local.conf` says `a`.

### T6.2 The emergency shell with a locked root, rows N-038 and L2-2 (Debian 13.8 after T1.3, serial console, lab-tested)

| State | What the console shows | After Enter |
|---|---|---|
| `systemctl rescue`, without the two `90-local.conf` files | `Cannot open access to console, the root account is locked.` `Press Enter to continue.` | the normal system starts again. **No shell** |
| `systemctl rescue`, with the two files | `Press Enter for system maintenance` | **a root shell without a password**, `passwd -S root` still `L`. `exit` starts the normal system again |
| `systemctl emergency`, with the report's files, nobody at the console (lab-only: `RuntimeMaxSec` 45 s in place of 15 min) | the same question | not pressed. **The server restarted by itself** after the limit |

- So N-038 is confirmed: Debian 13 needs the files, and they work. The shipped units have only `Environment=HOME=/root`. `/usr/lib/systemd/systemd-sulogin-shell` knows the variable.
- **L2-2 works on Debian 13**: `FailureAction=reboot` with `RuntimeMaxSec=`. The two files `90-local.conf` and `95-restart.conf` live side by side.

### T6.3 Restart while apt works, row N-069 (lab-tested)

- While `apt-get` installs, `systemd-inhibit --list --no-legend` has the line `APT 0 root ... apt-get shutdown APT is installing or removing packages block`.
- `systemctl reboot` then printed `Call to Reboot failed: Access denied` and ended with **1**, for root in a unit and for the admin with `sudo`. apt finished with exit 0, `dpkg --audit` was empty, the line was gone. Nothing restarts later by itself: the wish is lost, as on 26.04.
- Without apt the list still has one line, `Unattended Upgrades Shutdown ... delay`. So the tool must look for lines that end in `block`, as the row says.

### T6.4 needrestart, row 2.9 (lab-tested)

- Debian's needrestart 3.11 comes with `#$nrconf{restart} = 'i';`. Without a file and without `NEEDRESTART_MODE`, a reinstallation of `libssl3t64` only **listed** `ssh.service` and others. All process numbers stayed: the old library stays in use.
- With `/etc/needrestart/conf.d/90-local.conf` and the line `$nrconf{restart} = 'a';` the same command restarted `ssh`, `systemd-resolved`, `systemd-timesyncd` and others. The open SSH session lived on. `systemd-logind` and `unattended-upgrades` were put off. Nothing failed.
- So **the file is needed on Debian**, because the daily run sets no variable. The report's step 8 does not show this file in its code, only row 2.9 names it.

### T6.5 An interrupted dpkg run, row N-056 (lab-tested)

`tzdata` was unpacked but not configured (`iU`). `systemctl start apt-daily-upgrade.service` without the report's `10-repair.conf`: exit 0, `No packages found that can be upgraded unattended`, state still `iU`. With the file: exit 0, state `ii`, `dpkg --audit` empty.

### T6.6 The live-test list of note 19 (26 points), on the official Debian 13 image

| # | Statement | Result on Debian 13 |
|---|---|---|
| 1 | a second SSH port with `reload` only | **confirmed** (T4.5) |
| 2 | `Include` is the first active line, the drop-in wins | **confirmed** (T4.1) |
| 3 | the whole `00-hardening.conf`: `sshd -t` 0 | **confirmed** (T4.2) |
| 4 | the admin works after `debian` and `90-cloud-init-users` are gone | **confirmed** (T4.2) |
| 5 | the rollback timer runs after a `daemon-reload` (the point was about 12) | **works on 13** (T4.3). 12 was not tested |
| 6 | ufw with the reduced cloud kernel, also after a restart | **confirmed**, the full kernel is not needed (T3.1). `ufw limit` was not tried |
| 7, 9 | a provider's own firewall; name lookup on templates with ifupdown | cannot be settled on this image. It uses netplan and systemd-networkd, and names resolve |
| 8 | the emergency shell with a locked root | **confirmed**: refused without the files, a root shell with them (T6.2) |
| 10 | restart flag and automatic restart | **confirmed** (T1.3). `dbus` alone also sets the flag: reinstalled, and `/run/reboot-required.pkgs` held the line `dbus` |
| 11 | automatic updates are in the image and on | **confirmed** (T1.1, T1.3) |
| 12 | one update file for all releases, with both lists | **confirmed** (T1.2, T1.4) |
| 13 | repair after an interrupted dpkg run | **confirmed** in both halves (T6.5) |
| 14 | port 5355 open as shipped, closed after the drop-in | **confirmed**: TCP and UDP, both families. mDNS was off already through `/usr/lib/systemd/resolved.conf.d/00-disable-mdns.conf` |
| 15 | Xray's sandbox | **confirmed**, `nameserver 127.0.0.53` as shipped (T5.1, T5.2) |
| 16 | the modules are in the cloud kernel | **confirmed** for all 13 names of the list |
| 17 | `fq` after a restart | **confirmed**: with `net.core.default_qdisc = fq` in `/etc/sysctl.d/` the network card had `fq` after the restart. The trouble of 26.04 does not exist here |
| 18 | a restart is refused while apt works | **confirmed**, but the text is `Call to Reboot failed: Access denied` (T6.3). `-i` was not tried |
| 19 | exit codes of `cloud-init status --wait` | 0 on the untouched image; 0 and `disabled` after step 3 |
| 20 | fail2ban | not tested, it is not in the report's setup |
| 21 | needrestart with `a` | **confirmed**, and needed (T6.4) |
| 22 | `ptrace_scope` is 0 | **confirmed** |
| 23 | no `auth.log`, no rsyslog, no logrotate, no cron | **confirmed**. ufw logs nothing outside the journal |
| 24 | `/tmp` is tmpfs, no swap | **confirmed**. `/tmp` may take half of the memory |
| 25 | a user's `PATH` has no `sbin` | **confirmed** (T4.1). `tc`, `sysctl`, `ufw` and others are "not found" without `sudo` |
| 26 | `i6300esb`, `softdog`, `zram` in the cloud kernel | **there** (was "unknown"). `iTCO_wdt` is missing |

### T6.7 Other statements marked as own knowledge, inference or "needs a live test" (lab-tested)

| Where | Statement | Result |
|---|---|---|
| report, row 5.11 | on 13 install `logrotate`, so that `btmp` does not grow | **not needed**: Debian's sshd does not write `btmp`. Four refused logins, three of them with unknown names: `btmp` still 0 bytes. The path is not even in the program |
| report, row 1.5 | `linux-image-cloud-amd64` is the metapackage | **confirmed** |
| report, row 1.6 | the sources can be `mirror+file:` | **confirmed**. List files have names like `_etc_apt_mirrors_debian-security.list_dists_trixie-security_InRelease`, and the status check found them |
| report, row 4.3 | `ufw` is never installed | **confirmed** |
| report, rows N-018, N-020, N-021, N-022, N-024, N-034, N-035, N-040 | "same (o)" | **confirmed** by running the commands: no packaged config file changed after the whole setup, `growpart --dry-run` says `NOCHANGE`, `networkctl` says `configured`, the admin is `L` with `99999` days |
| report, row N-017 | `systemd-detect-virt --container` prints `none` | **confirmed**. It ends with **1**, so a tool must compare the text |
| report, row N-019 | no `sudo-rs` | **confirmed** |
| report, row N-116 | users get a path without `sbin` | **confirmed** |
| report, row N-127 | `/tmp` is in memory | **confirmed** |
| report, row N-134 | logins with `journalctl -u ssh` | **confirmed** |
| report, step 1 | the look block on an image with few tools | works: `missing=nft`, `nft_lines=no-tool`, on the untouched image also `ufw needrestart unzip` missing (T1.1) |
| report, row N-164 (vsock listener) | only on 26.04 | Debian 13 has the same generator. Without a vsock card there is no network listener, only `/run/ssh-unix-local/socket` for local users. It writes `systemd-ssh-generator: Failed to query local AF_VSOCK CID` to the console at every `daemon-reload`: harmless |
| note 19, line 268 | kdump is not installed | **confirmed** |
| note 19, line 349 and 907 | `fq` at every start: unknown | works, see point 17 |
| note 19, line 486 | timers `man-db`, `dpkg-db-backup`, `e2scrub_all` | **confirmed**, all enabled. `apt-listchanges.timer` had switched itself off |
| note 19, line 550 | `-updates` holds only few urgent things | **confirmed** (T1.2) |
| note 19, line 593 | apt 3.0 checks signatures with `sqv` | **confirmed**: `sqv` 1.3.0 is installed, `gpgv` is not |
| note 19, line 902 | core dumps: soft limit 0, no `systemd-coredump` | **confirmed** |
| note 19, line 1041 | Ubuntu's file `disable-algif_aead.conf` does not exist | **confirmed** |

### T6.8 The new image, untouched (build `20261217-2695`, 1024 MB, lab-tested)

- The same packages and settings that were read on the old image were read again. Only versions differ: Debian 13.8, kernel 6.12.122-1, `apt` **3.0.4** (the fixed one), `sudo`, `zstd`, `dbus`, `grub`. SSH files, open ports, kernel values, modules, accounts and apt settings are the same. So the findings from the old image also describe the new one.
- The block "to paste on a fresh Debian server" of note 19 ("never run on Debian") ran as root without a fault, exit 0. It prints two harmless "No such file" lines (`resolved.conf.d`, `auth.log`).
- **"Born ready", rows N-006 and N-007:** the small user-data file of note 05, sections 10.3 and 10.4, with a throwaway host key. The first login passed with `StrictHostKeyChecking=yes` and the key pinned before the server existed. `sudo -n true` 0. No user `debian`, `cloud-init status --wait` 0, `Valid schema`, only the ed25519 host key exists, `50-cloud-init.conf` holds `PasswordAuthentication no`, `root` and `debian` refused. The admin has no group `sudo`; its right stands in `90-cloud-init-users`, so step 5 must not delete that file before an own rule exists.

### Not reached or not possible here

- Points 7, 9 and 20 of note 19 (a provider's firewall, ifupdown templates, fail2ban), `systemctl reboot -i`, `ufw limit`.
- A real provider's image, arm64, a server installed from the ISO, the full kernel `linux-image-amd64`.
- A real out-of-memory kill during the build of the boot image. It was only simulated (T2.6), because memory never ran out with 512 MB.
- The exact wait of 15 minutes of L2-2 (45 s were used).

## 7. The report's steps 3 to 8, 12 and 13 on Debian 13, on the way to the update test

Old image, 2048 MB, 2 processors, first boot at 07:15 UTC, all **lab-tested**. Each step ran once, in the report's order, before any upgrade. Topic 33 runs the whole order on the new image. Emulated times.

| Step | Result on Debian 13 | Time |
|---|---|---|
| Boot to the first login | about 2 minutes, `cloud-init status --wait` 0, `systemctl is-system-running` `running` | 2 min |
| 3 cloud-init | works as written: exit 0, `Valid schema`, marker file written. No `50-cloud-init.conf` was there | 21 s |
| 4 admin user | works as written. The new user has the group `sudo` only | 6 s |
| 5 SSH | works as written: `sshd -t` 0, `allowusers keeper`, `port 22`, reload 0, same main process, admin in, `root`, `debian` and a password refused with `Permission denied (publickey).`, timer cancelled with exit 0. Two lines of noise, see section 4 | 23 s |
| 6 small package run | works as written: `apt` 3.0.3 to 3.0.4, then 12 new packages (`ufw`, `unzip`, `needrestart`, `perl` and its libraries, 8.9 MB). No new listener | 277 s |
| 7 firewall | works as written, `ufw-init` is at `/usr/lib/ufw/ufw-init`, the check script printed `OK`, IPv6 rules are there | 56 s |
| 8 files | works as written, with the extra `Origins-Pattern` lines. Swap file made, `findmnt --verify` 0, `verify` of the units 0, `sysctl -p` 0, `bbr` active and its module loaded, port 5355 closed | 78 s |
| 12 Xray | works as written: hash OK, nine paths with the report's owners and modes, `run -test` 0, `active`, `running`, `NRestarts=0`, one listener on 443 with `bbr`, score `1.4 OK` | 34 s |
| 13 clean-up, automatic restart on | works as written | 10 s |
| Restart, 2048 MB | SSH after 111 s, `running`, no failed unit, the check script printed `OK`, Xray, swap and all four kernel values there | 2 min |

- `apport.service`, `motd-news.timer` and `fwupd-refresh.timer` do not exist, as the report says.
- The `Dpkg::Options` lines of `52unattended-upgrades-local` show up in `apt-config dump` as on Ubuntu.
- `systemctl is-active ufw` says `inactive` after `ufw --force enable` on this first day, while the firewall is on. After the first restart it says `active`. One more reason to read the kernel and not this word.
- A trap that I made myself: `iptables-legacy -S`, called once to look, loaded the old tables into the kernel. From then on every `iptables` call printed `# Warning: iptables-legacy tables present` until the next restart. A read-only look must never call the `-legacy` programs.
