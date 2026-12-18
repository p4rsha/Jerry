# Area 4: System basics (Debian and Ubuntu VPS)

Researched 2026-12-18. Research only: nothing was run against a server.

## Summary

This part covers the plain operating-system setup of a small VPS (1 to 2 vCPU, 1 to 2 GB RAM) before Xray goes on it. First you check what you actually bought: the OS, the kernel, whether it is a real VM (KVM) or a container (OpenVZ/LXC), the RAM, the disk, and the IP addresses. Then you add a swap file, set swappiness, and decide how the box behaves when memory runs out. You make sure the clock is synced (TLS needs it, and REALITY can check it), set the time zone to UTC, set the hostname and locale, make the journal persistent and capped, and set up cleanup so the disk never fills. On Ubuntu you decide about snapd and MOTD noise. If the image uses cloud-init, you stop it from rewriting the hostname, SSH settings and network config on later boots. You install a small tool set. At the end you reboot once to prove that everything comes back. Most items are "set once, then built-in". The parts that keep needing attention are: time sync health, disk and journal growth, OOM events, and the reboot test after big changes. Those feed into monitoring (area 6).

### Items

1. Inventory: check what you actually got
2. Swap file
3. `vm.swappiness`
4. zswap or zram (optional)
5. OOM handling (what happens when memory runs out)
6. kdump / crashkernel memory reservation (Ubuntu)
7. Time sync
8. Time zone
9. Hostname and `/etc/hosts`
10. Locale
11. journald: persistent storage and a size cap
12. logrotate for file logs
13. Disk housekeeping (`apt autoremove`, `apt clean`, old kernels, `/tmp`, crash files)
14. snapd on Ubuntu: keep or remove
15. cloud-init: pin safe settings
16. cloud-init: disable after first boot
17. MOTD and other login noise
18. Basic tool set
19. Admin shell environment (optional)
20. Reboot test

---

## Version facts (verified 2026-12-18)

| Release | State on 2026-12-18 | Notes for this area |
|---|---|---|
| Ubuntu 26.04 LTS "Resolute Raccoon" | Released April 2026; 26.04.1 is out. Standard support until April 2031. | Changes since 24.04 that touch this area: chrony with NTS is the default time daemon on new installs (replaces systemd-timesyncd). `/tmp` is a tmpfs (since 24.10). sudo-rs is the default `sudo`. rust-coreutils (uutils) is the default coreutils (`cp`, `mv`, `rm` still GNU; GNU tools kept with a `gnu` prefix). systemd 255 to 259. Kernel 6.8 to 7.0. cgroup v1 removed. Dracut replaces initramfs-tools. Kdump enabled by default on server installs. OpenSSH 10.2. APT 3.1, `apt-key` removed. |
| Ubuntu 24.04 LTS "Noble" | Supported (point release 24.04.5 seen locally). | systemd-timesyncd, `/tmp` on disk, GNU coreutils, classic sudo. |
| Debian 13 "trixie" | Current stable. 13.8 released 2026-11-21. | `/tmp` is a tmpfs (up to 50 % of RAM). `systemd-tmpfiles` deletes files in `/tmp` after 10 days and in `/var/tmp` after 30 days. util-linux no longer provides `last`/`lastb`. sshd no longer reads `~/.pam_environment`. util-linux 2.41 (`mkswap --file` exists). |
| Debian 12 "bookworm" | Oldstable. Regular security support ended 12 July 2026. LTS until 30 June 2028 (amd64, i386, arm64, armhf, ppc64el). | Do not choose it for a new box. Use Debian 13. |

Recommendation for a new box: Ubuntu 26.04 LTS or Debian 13. Ubuntu 24.04 is still fine (supported to 2029), but Jerry should not assume GNU coreutils output or timesyncd on every target.

Sources:
- Ubuntu 26.04 release notes: https://documentation.ubuntu.com/release-notes/26.04/
- Ubuntu 26.04 summary for LTS users: https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/
- Release announcement: https://lists.ubuntu.com/archives/ubuntu-announce/2026-April/000323.html and https://canonical.com/blog/2026/04/23/canonical-releases-ubuntu-26-04-lts-resolute-raccoon/
- Debian 13.8: https://www.debian.org/News/2026/20261121
- Bookworm handed to LTS: https://www.debian.org/News/2026/20260712.en.html
- Debian 13 "Issues to be aware of": https://www.debian.org/releases/stable/release-notes/issues.en.html

---

## Run order (read this first)

The order matters. Some steps undo others if done in the wrong order, and a few can lock you out.

1. **Make sure you have a second way in.** Open the provider's web console (VNC/noVNC) once and log in, before you change anything. Keep it as the rescue path for the whole setup.
2. **Inventory** (item 1). Read-only. Stop here if the box is a container (OpenVZ/LXC) and you expected KVM: several later items will fail.
3. **cloud-init safe settings** (item 15). Do this before you change the hostname, `/etc/hosts`, or SSH settings (area 1). Otherwise cloud-init can undo them on the next boot.
4. **Hostname, `/etc/hosts`, time zone, locale** (items 8 to 10). Early, so logs and prompts are right from the start.
5. **Base tool set** (item 18). Later steps need `curl`, `unzip`, `jq`.
6. **Swap, swappiness, zswap, OOM, kdump** (items 2 to 6).
7. **Time sync check** (item 7). Before anything that uses TLS heavily (Xray download, apt over HTTPS).
8. **journald cap, logrotate, housekeeping** (items 11 to 13).
9. **snapd and MOTD** (items 14, 17). Optional.
10. **Shell environment** (item 19). Optional.
11. **cloud-init disable** (item 16). After the network config is known to be good.
12. **Reboot test** (item 20). After all of the above and after areas 1 and 2. Repeat it after any later change to `/etc/fstab`, GRUB, network, SSH or firewall.

Lockout risks in this area, in short:
- A bad line in `/etc/fstab` can stop a clean boot. Always run `findmnt --verify` before rebooting.
- Editing GRUB (only needed for zswap or kdump changes) can leave the box unbootable. Prefer the methods here that do not touch GRUB.
- `network: {config: disabled}` in cloud-init freezes the current network file. Safe for a static IP. Not safe if the provider changes your IP or gateway later.
- Disabling cloud-init can break the provider panel's "reset password", "add SSH key" and "resize disk" buttons. The web console still works.

---

## Notes for Jerry (apply to every item)

- **Stable output.** Run commands with `LC_ALL=C` so messages, number formats and sort order do not change with the locale. Example: `ssh vps 'LC_ALL=C free -b'`.
- **Prefer structured output over parsing text.** On Ubuntu 26.04 many coreutils are the Rust versions, and their text output may differ in small ways from GNU. Better sources: `ip -j addr` (JSON), `lsblk -J`, `findmnt -J`, `swapon --show --bytes --noheadings`, `timedatectl show` (key=value), `systemctl show -p <Prop> --value`, `hostnamectl --json=short` (newer systemd; check it exists on each target), files in `/proc` and `/sys`.
- **Non-interactive apt.** Use `DEBIAN_FRONTEND=noninteractive apt-get -y ...`. Use `apt-get`, not `apt`, in scripts (the `apt` CLI warns that its interface is not stable, and on APT 3.x it may open a pager).
- **Write drop-ins, not distro files.** Use `/etc/systemd/journald.conf.d/`, `/etc/sysctl.d/`, `/etc/cloud/cloud.cfg.d/`, `/etc/tmpfiles.d/`, `/etc/systemd/system/<unit>.d/`. Jerry can then overwrite its own file each run (idempotent), and package upgrades never conflict with it.
- **Check before you change.** Every item below has a check command. Jerry should run it first and skip the change if the state is already right.
- **Long jobs and dropped SSH.** If a step takes long (big apt runs), start it with `systemd-run --unit=jerry-<name> --collect ...` and poll `systemctl show jerry-<name> -p ActiveState,Result`. Then a dropped SSH link does not kill the job. (Own knowledge, not verified this session.)

---

## 1. Inventory: check what you actually got

**What and why.** Cheap VPS offers are sometimes OpenVZ or LXC containers sold as "VPS". A container shares the host's kernel. You cannot add swap, load kernel modules, change many sysctls (BBR, for example), or set the clock. Some cheap boxes are also behind NAT with only forwarded ports. You need to know this before you plan the rest.

**How.** One read-only batch (run with `LC_ALL=C`):

```sh
cat /etc/os-release                      # ID, VERSION_ID, VERSION_CODENAME
uname -srm                               # kernel version and arch (x86_64 / aarch64)
hostnamectl                              # shows Virtualization, OS, Kernel, Architecture
systemd-detect-virt                      # e.g. kvm, qemu, microsoft, xen, vmware, openvz, lxc, none
systemd-detect-virt --container          # prints "none" (exit status non-zero) on a real VM
nproc; grep -m1 'model name' /proc/cpuinfo
grep -qw aes /proc/cpuinfo && echo AES-NI || echo no-AES-NI
free -m; swapon --show
df -hT -x tmpfs -x devtmpfs
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS,ROTA     # ROTA=1 means spinning disk
findmnt -no FSTYPE /                     # ext4, xfs, btrfs ...
ip -br addr; ip -4 route show default; ip -6 route show default
resolvectl status 2>/dev/null || cat /etc/resolv.conf
cat /proc/cmdline                        # look for crashkernel=, console=, zswap.
[ -d /sys/firmware/efi ] && echo UEFI || echo BIOS
cat /sys/kernel/kexec_crash_size 2>/dev/null    # bytes reserved for kdump (0 = none)
systemctl list-units --type=service --state=running --no-pager
systemctl list-timers --all --no-pager
cloud-init status --long 2>/dev/null; cloud-id 2>/dev/null
```

IPv6 test without a third-party IP-echo service: `curl -6 -sS -o /dev/null -w '%{http_code}\n' https://deb.debian.org/` (any 2xx or 3xx means IPv6 works).

What to look for:
- `systemd-detect-virt` says `openvz` or `lxc` (or `--container` is not `none`): this is a container. Swap (item 2), zswap/zram (item 4), kdump (item 6), time sync (item 7) and most kernel tuning (area 5) will not work. Decide: accept the limits or ask for a refund.
- Kernel version much older than the distro's own (for example 3.10 or 4.x on a "Debian 13"): you are not running the distro kernel. Same meaning as above.
- `ip -br addr` shows only a private IPv4 (10.x, 172.16-31.x, 192.168.x, 100.64.x): you are behind NAT. Port 443 may not reach you. Check with the provider panel.
- A global IPv6 address but no IPv6 default route, or the curl test fails: IPv6 is broken. apt and curl may hang on IPv6 first. Either fix it (area 5) or make apt use IPv4: `echo 'Acquire::ForceIPv4 "true";' > /etc/apt/apt.conf.d/99force-ipv4`.
- RAM: a "1 GB" VM shows about 950 to 990 MiB total in `free -m`. Much less means memory is reserved (check `kexec_crash_size`, item 6).
- `ROTA=1`: spinning disk. Swap will be slow; zswap (item 4) helps more.
- No AES-NI: TLS with AES-GCM is slower; ChaCha20 is used instead when the client offers it. Information only.
- Architecture (`x86_64` or `aarch64`): area 5 needs it to pick the Xray build.
- Running services you do not recognise: provider agents (monitoring, "security" agents, backup agents). `qemu-guest-agent` is normal and useful (snapshots, panel actions). Anything else needs a human decision.

**Kind.** One-time. Repeat after the provider migrates or rebuilds the box.
**Automation.** Script: Jerry runs the batch once, saves the output on the laptop (one file per server), and parses the key values (virt type, arch, RAM, disk, IPs) into its own record. Red flags stop the setup and ask the human.
**Priority.** Must. Every later item depends on these facts.
**Debian vs Ubuntu.** Same commands. `cloud-init` and `cloud-id` exist only if cloud-init is installed. Ubuntu 26.04 server installs may show `crashkernel=` in `/proc/cmdline` (item 6).
**Pitfalls.** None that lock you out (read-only). Do not use third-party "what is my IP" services by default; compare with the provider panel instead.
**Sources.**
- systemd-detect-virt(1): https://manpages.debian.org/trixie/systemd/systemd-detect-virt.1.en.html (lists `kvm`, `qemu`, `openvz`, `lxc`, `lxc-libvirt`, `docker`, ... and the `--vm`, `--container`, `--list` options)
- Container limits (no swap, no module loading, no clock setting): own knowledge, not verified this session.

---

## 2. Swap file

**What and why.** Many VPS images ship with no swap at all (most cloud images; Ubuntu ISO installs create `/swap.img`, Debian guided partitioning creates a swap partition: own knowledge, not verified). With 1 to 2 GB RAM and no swap, a short spike (apt and dpkg triggers, initramfs builds, a burst of Xray connections) goes straight to the kernel OOM killer, which may kill Xray. A swap file gives the kernel room to move idle pages out and buys time.

**How.** Check first:

```sh
swapon --show            # any output = swap already active; then stop
grep -v '^#' /etc/fstab | grep -w swap
findmnt -no FSTYPE /     # ext4 or xfs: fine. btrfs: see pitfalls
df -Pm / | awk 'NR==2{print $4}'   # free MiB on /
```

Size: about the size of RAM, at most 2 GiB. For 1 GB RAM use 1 GiB (disk under 20 GB) or 2 GiB. For 2 GB RAM use 1 to 2 GiB. The box should never live in swap. Swap is a buffer, not extra RAM. No hibernation on a server, so no need for more.

Create (portable; works on all four targets):

```sh
dd if=/dev/zero of=/swapfile bs=1M count=1024 status=none   # 1 GiB
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
grep -qE '^[[:space:]]*/swapfile[[:space:]]' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
findmnt --verify          # checks fstab syntax; must show no errors
swapon --show; free -h
```

On Debian 13 and newer util-linux (2.41+, check with `mkswap --help | grep -- --file`), one command does create, permissions and format: `mkswap --file /swapfile --size 1G`. Ubuntu 24.04 (util-linux 2.39.3) does not have `--file`.

`fallocate` vs `dd`: `fallocate -l 1G /swapfile` is instant and works on ext4 in practice. But swapon(8) says preallocated files can look like files with holes on some filesystems, and calls `dd` from `/dev/zero` "the most portable solution". For 1 to 2 GiB, `dd` takes a few seconds, so use `dd`.

**Kind.** One-time. Then built-in (fstab activates it at every boot).
**Automation.** Built-in after setup. Jerry's script: skip if swap is active, skip if a container, refuse if free disk is less than 3x the swap size, then the commands above.
**Priority.** Must on 1 GB RAM. Recommended on 2 GB RAM.
**Debian vs Ubuntu.** Same commands. Ubuntu ISO installs may already have `/swap.img` in fstab; then do not add a second file. Debian 13 can use `mkswap --file`.
**Pitfalls.**
- Containers (OpenVZ/LXC): `swapon` fails with "Operation not permitted". Skip.
- Btrfs root: a plain file does not work. Use `mkswap --file` (util-linux 2.41+, sets nocow) or `btrfs filesystem mkswapfile` (own knowledge). Rare on VPS images.
- Permissions must be 0600. swapon warns about insecure permissions otherwise, and other users could read swapped memory.
- A broken fstab line: run `findmnt --verify` before any reboot. A missing swap file alone should not stop boot (swap units are not required for local filesystems; own knowledge), but other syntax errors in fstab can.
- Do not put swap on `/tmp` (tmpfs on Debian 13 and Ubuntu 26.04).
- Swap on a VPS disk can be slow and some providers throttle I/O. Watch swap-in/out (area 6), not just "swap used".
**Sources.**
- swapon(8), notes on holes, `dd`, btrfs, `mkswap --file` since 2.41: https://manpages.debian.org/trixie/mount/swapon.8.en.html
- mkswap(8), `--file`, `--size`: https://manpages.debian.org/trixie/util-linux/mkswap.8.en.html
- Ubuntu 24.04 util-linux 2.39.3 has no `--file`: checked locally with `mkswap --help` on an Ubuntu 24.04 system.

---

## 3. `vm.swappiness`

**What and why.** `vm.swappiness` (default 60, range 0 to 200) sets how willing the kernel is to swap out anonymous memory compared with dropping file cache. With a plain disk swap file on a VPS, a lower value keeps the working set (Xray, sshd) in RAM and uses swap mainly under real pressure. With zswap (item 4), swapping is cheap, so the default is fine.

**How.**

```sh
cat > /etc/sysctl.d/60-memory.conf <<'EOF'
# Area 4: memory. Plain disk swap: low swappiness.
vm.swappiness = 10
EOF
sysctl -p /etc/sysctl.d/60-memory.conf
sysctl vm.swappiness        # check: 10
```

Suggested values: 10 to 20 with disk swap only. 60 (default) or higher when zswap is on. This is a judgment call, not a hard rule (own knowledge).

**Kind.** One-time. Built-in (systemd-sysctl applies `/etc/sysctl.d/*.conf` at boot).
**Automation.** Built-in.
**Priority.** Recommended. Low risk, small benefit on a box with slow disk swap.
**Debian vs Ubuntu.** Same. Use `/etc/sysctl.d/*.conf` on both. Do not rely on `/etc/sysctl.conf`; newer releases may not ship or read it (own knowledge, not verified).
**Pitfalls.** Area 5 also writes sysctl files. Agree on names so files do not override each other (later file name wins for the same key). `vm.swappiness = 0` does not disable swap but makes the kernel avoid it until very late; do not use it here. In a container, `sysctl -p` fails for `vm.*`.
**Sources.** Kernel documentation on vm sysctls (default 60, range 0 to 200): own knowledge, not re-read this session.

---

## 4. zswap or zram (optional)

**What and why.**
- **zswap** is a compressed cache in RAM that sits in front of a real swap device. Pages that would go to disk are compressed and kept in RAM first. Only when the pool is full do they go to disk. It needs a swap device (item 2). It cuts disk I/O on a small box.
- **zram** is a compressed block device in RAM that you use as swap. No disk needed. Useful only when you cannot have disk swap.

Do not use both at once (zswap would compress pages again before they go to zram).

**How (zswap, without touching GRUB).** Check the current state:

```sh
cat /sys/module/zswap/parameters/enabled      # Y or N
grep -r . /sys/module/zswap/parameters/
```

Turn it on at every boot with a tmpfiles.d rule (no bootloader edit, no reboot needed):

```sh
cat > /etc/tmpfiles.d/zswap.conf <<'EOF'
w- /sys/module/zswap/parameters/compressor - - - - zstd
w- /sys/module/zswap/parameters/enabled    - - - - Y
EOF
systemd-tmpfiles --create /etc/tmpfiles.d/zswap.conf
cat /sys/module/zswap/parameters/enabled /sys/module/zswap/parameters/compressor
```

The kernel-parameter way is `zswap.enabled=1 zswap.compressor=zstd` on the kernel command line. See pitfalls before you edit GRUB.

**How (zram, only if there is no disk swap).**

```sh
apt-get install -y systemd-zram-generator
cat > /etc/systemd/zram-generator.conf <<'EOF'
[zram0]
zram-size = ram / 2
compression-algorithm = zstd
EOF
systemctl daemon-reload && systemctl start systemd-zram-setup@zram0.service
swapon --show
```

Alternative package: `zram-tools` (config in `/etc/default/zramswap`).

**Recommendation.** On a KVM box: disk swap file (item 2) plus zswap. zram only if the disk is too small for a swap file. Neither works in a container.

**Kind.** One-time. Built-in.
**Automation.** Built-in.
**Priority.** Optional. It helps most on 1 GB RAM with slow disks.
**Debian vs Ubuntu.** zswap is built into the stock kernels of both. Whether it is on by default depends on the kernel config (`CONFIG_ZSWAP_DEFAULT_ON`); I believe both Debian and Ubuntu generic kernels leave it off (own knowledge; always check the sysfs file). Ubuntu's own images: Pi desktop images use zswap with zstd; server images do not (Canonical's Dave Jones, Ubuntu Discourse). `systemd-zram-generator` 1.1.2 and `zram-tools` are in Ubuntu 24.04 universe (checked in the noble archive) and in Debian.
**Pitfalls.**
- Editing the kernel command line on Ubuntu cloud images: `/etc/default/grub.d/50-cloudimg-settings.cfg` sets `GRUB_CMDLINE_LINUX_DEFAULT` and is read after `/etc/default/grub`, so an edit in `/etc/default/grub` can be silently overridden. If you must, append to `GRUB_CMDLINE_LINUX` in a later file such as `/etc/default/grub.d/90-local.cfg`, then `update-grub` (own knowledge). A GRUB mistake can make the box unbootable; the tmpfiles method avoids that.
- Some VPS boot with a provider-supplied kernel or direct kernel boot. Then GRUB changes do nothing. The tmpfiles method still works if the kernel has zswap.
- If `zstd` is not available as a compressor, the write fails (the `-` in `w-` ignores the error) and zswap keeps its default compressor. Check the sysfs value after boot.
**Sources.**
- zswap kernel docs (boot via `CONFIG_ZSWAP_DEFAULT_ON` or `zswap.enabled=`, runtime via `/sys/module/zswap/parameters/enabled`, pages evicted to the backing swap device): https://docs.kernel.org/admin-guide/mm/zswap.html
- Ubuntu zram/zswap defaults discussion: https://discourse.ubuntu.com/t/will-zram-be-enabled-by-default-in-26-04/73070/9
- tmpfiles.d `w` lines for sysfs: own knowledge (tmpfiles.d(5)), not re-read this session.

---

## 5. OOM handling (what happens when memory runs out)

**What and why.** When RAM and swap are both used up, the kernel OOM killer kills the process with the highest `oom_score` (roughly the biggest, adjusted by `oom_score_adj`). On a proxy box that is often Xray itself, so all tunnels drop. The box itself usually survives. What matters is that (a) it happens rarely (swap, item 2), (b) Xray comes back by itself, and (c) someone notices if it keeps happening.

**How.**

(a) Swap and zswap (items 2 and 4).

(b) Make sure Xray restarts. The official Xray install script writes `/etc/systemd/system/xray.service` with `Restart=on-failure` and `RestartPreventExitStatus=23`, and creates `/etc/systemd/system/xray.service.d/`. A SIGKILL from the OOM killer counts as a failure, so it restarts. But the default `RestartSec` is 100 ms, so repeated quick failures can hit systemd's start limit (5 starts in 10 s by default) and the unit then stays dead. A drop-in fixes that:

```sh
mkdir -p /etc/systemd/system/xray.service.d
cat > /etc/systemd/system/xray.service.d/20-memory.conf <<'EOF'
[Service]
Restart=always
RestartSec=5
# Optional: cap Xray so a leak kills and restarts Xray, not the rest of the box.
#MemoryHigh=60%
#MemoryMax=75%
# Optional: make the kernel prefer other victims (see trade-off below).
#OOMScoreAdjust=-300
EOF
systemctl daemon-reload
systemctl restart xray
systemctl show xray -p Restart,RestartUSec,OOMScoreAdjust,MemoryMax
```

Trade-off for `OOMScoreAdjust`: a negative value protects Xray, but then the kernel kills something else, for example `dpkg` in the middle of an unattended upgrade. I would leave it at 0 and rely on swap plus restart. `MemoryMax` is the cleaner way to contain a leak.

(c) See OOM events:

```sh
journalctl -k -g 'Out of memory|oom-kill' --since '-7d' --no-pager
systemctl show xray -p NRestarts,Result
```

Area 6 should alert on these.

Userspace early killers:
- **systemd-oomd**: kills whole cgroups based on memory pressure (PSI) and swap use. It only acts on units with `ManagedOOMSwap=` or `ManagedOOMMemoryPressure=` set. It strongly wants swap. Ubuntu Desktop has used it since 22.04. On Ubuntu Server it is a separate package (`systemd-oomd`) that is not installed by default; a 2026 Launchpad proposal (LP: #2139289) asks to enable it on Server too. Debian does not install it. On a single-purpose proxy it adds little. Do not install it.
- **earlyoom** (`apt-get install earlyoom`, config `/etc/default/earlyoom`, variable `EARLYOOM_ARGS`): by default sends SIGTERM to the biggest process when available memory and free swap are both under 10 %, SIGKILL under 5 %. You can steer it with `--avoid` and `--prefer` regexes, for example `EARLYOOM_ARGS="-r 3600 --avoid '(^|/)(sshd|systemd|journald)$'"`. Optional. On a box that only runs Xray, the kernel OOM killer plus restart is enough.

**Kind.** One-time config. Ongoing: someone must look when OOM kills happen.
**Automation.** Built-in (kernel OOM killer and systemd restart). Watching is area 6 (script or timer that greps the kernel log for OOM kills and checks `NRestarts`). Human: if OOM kills repeat, decide on more RAM or fewer users.
**Priority.** Recommended. Swap is the must; the restart drop-in is cheap insurance.
**Debian vs Ubuntu.** Same, except Ubuntu Desktop (not Server) ships systemd-oomd. Both use cgroup v2 (Ubuntu 26.04 has removed v1), so `MemoryMax=` works.
**Pitfalls.** Setting `OOMScoreAdjust=-1000` on Xray means it can never be chosen; then the kernel will kill something important or, in the worst case, panic. The drop-in for `xray.service` belongs with area 5's Xray install; agree on one file. The OpenSSH listener protects itself from the OOM killer on Linux (own knowledge, not verified), so SSH access usually survives.
**Sources.**
- systemd-oomd(8): https://manpages.debian.org/trixie/systemd-oomd/systemd-oomd.service.8.en.html
- Proposal to enable systemd-oomd on Ubuntu Desktop and Server (title only seen): https://lists.snapcraft.io/archives/foundations-bugs/2026-January/545238.html
- earlyoom README (defaults 10 %/5 %, `/etc/default/earlyoom`, `--avoid`/`--prefer`): https://github.com/rfjakob/earlyoom
- Xray install script, service unit and drop-in directory: https://github.com/XTLS/Xray-install/blob/main/install-release.sh
- `Restart=on-failure` covers signals; start limit 5 in 10 s; default `RestartSec=100ms`: own knowledge of systemd.service(5)/systemd.unit(5), not re-read this session.

---

## 6. kdump / crashkernel memory reservation (Ubuntu)

**What and why.** kdump reserves a block of RAM at boot for a crash kernel. Ubuntu 26.04 enables kdump by default on server installs. On Ubuntu 24.04 the `kdump-tools` package adds `crashkernel=2G-4G:320M,4G-32G:512M,...` to the kernel command line. On a VM with 2 GB or more, that can take 320 MB, which is a large slice of a small VPS. Nobody reads crash dumps on a personal proxy box.

**How.**

```sh
grep -o 'crashkernel=[^ ]*' /proc/cmdline
cat /sys/kernel/kexec_crash_size          # bytes reserved; 0 = nothing
dpkg -l kdump-tools 2>/dev/null | grep ^ii
```

If memory is reserved and you do not want dumps:

```sh
apt-get purge -y kdump-tools          # removes /etc/default/grub.d/kdump-tools.cfg
update-grub
# reboot later (item 20), then check kexec_crash_size again
```

**Kind.** One-time.
**Automation.** Human decides once. Jerry can do the check in the inventory.
**Priority.** Recommended to check on Ubuntu; optional to remove.
**Debian vs Ubuntu.** Debian does not install kdump-tools by default. Ubuntu 26.04 server installs enable it; cloud images may not (not verified).
**Pitfalls.** This touches the boot command line through `update-grub`. Do it before the reboot test, and have the web console ready. Whether a "2 GB" VM crosses the 2G threshold depends on the exact memory the kernel sees; check the sysfs value instead of guessing.
**Sources.**
- Ubuntu 26.04 summary ("Kdump crash dumps are enabled by default on server installs"): https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/
- `crashkernel=` default: read from `/etc/default/grub.d/kdump-tools.cfg` in the Ubuntu 24.04 package `kdump-tools 1:1.10.3ubuntu2` (noble archive). The 26.04 values were not checked.

---

## 7. Time sync

**What and why.** A wrong clock breaks TLS certificate checks (apt over HTTPS, downloading Xray from GitHub), makes apt reject repository metadata ("Release file ... is not valid yet"), and makes logs useless for matching events. For Xray REALITY: the client puts the current Unix time (seconds) into the TLS session ID. The server checks it only if `maxTimeDiff` (milliseconds) is set: the check in REALITY's `tls.go` is `config.MaxTimeDiff == 0 || time.Since(clientTime).Abs() <= config.MaxTimeDiff`. So `0` (or unset) means no check. Jerry V1 does not write `maxTimeDiff` (from the Jerry project notes), so the check is off today. If it is ever set, both the server and every client device (phones too) need correct clocks. A failed check does not log an error to the client; the server treats the client as a stranger and forwards it to the decoy site, so it looks like "the proxy just doesn't work".

**How.** Check:

```sh
timedatectl                                   # "System clock synchronized: yes", "NTP service: active"
timedatectl show -p NTPSynchronized --value   # yes   (Jerry-friendly)
systemctl is-active systemd-timesyncd chrony 2>/dev/null
timedatectl timesync-status                   # only with systemd-timesyncd
chronyc tracking; chronyc sources -v          # only with chrony
chronyc -N authdata                           # chrony: shows NTS state per source
```

Turn on if off: `timedatectl set-ntp true`.

Which daemon:
- Ubuntu 24.04: systemd-timesyncd (config `/etc/systemd/timesyncd.conf`, drop-ins in `/etc/systemd/timesyncd.conf.d/`). Fine for this use.
- Ubuntu 26.04 (and 25.10): chrony is the default on new installs, with NTS on by default against Ubuntu's time servers. Sources are in `/etc/chrony/sources.d/ubuntu-ntp-pools.sources`. Upgraded systems may still run timesyncd.
- Debian 12/13: usually systemd-timesyncd (package `systemd-timesyncd`). Some provider images use chrony. Check which one is active. (Own knowledge; the Debian default was not re-checked.)

Optional: chrony with NTS on Debian or Ubuntu 24.04 (authenticated time):

```sh
apt-get install -y chrony        # replaces systemd-timesyncd
cat > /etc/chrony/sources.d/nts.sources <<'EOF'
server time.cloudflare.com iburst nts
server nts.netnod.se iburst nts
EOF
chronyc reload sources
chronyc -N authdata
```

(Ubuntu's documented migration on 24.04 is `apt-mark auto systemd-timesyncd && apt install chrony`. The NTS server names are own knowledge.)

Keep the hardware clock in UTC: `timedatectl` should show `RTC in local TZ: no`. If not: `timedatectl set-local-rtc 0`.

**Kind.** One-time setup. Ongoing health check.
**Automation.** Built-in (the daemon). Area 6 should alert when `NTPSynchronized` is `no` for more than an hour.
**Priority.** Must (verify it is active and synced). Switching to chrony/NTS is optional.
**Debian vs Ubuntu.** See "Which daemon". In a container, timesyncd does not start (the host sets the clock) and `timedatectl set-ntp` fails; that is expected.
**Pitfalls.**
- Run only one NTP daemon. Installing chrony removes timesyncd on Debian/Ubuntu (they conflict; own knowledge).
- NTP needs outbound UDP 123. NTS key exchange needs outbound TCP 4460. If area 2 filters outbound traffic, allow both.
- If you edit `chrony.conf` on 26.04, do not list the same servers again; they are already in `sources.d`.
**Sources.**
- Ubuntu 26.04 summary (chrony default, NTS on, `sources.d` file, migration commands): https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/
- Ubuntu Server docs, about time synchronisation ("Since Ubuntu 25.10 chrony is used ... by default"): https://ubuntu.com/server/docs/explanation/networking/about-time-synchronisation/
- REALITY server check, `tls.go` line 274: https://github.com/XTLS/REALITY/blob/main/tls.go
- Xray REALITY docs (`maxTimeDiff` optional, milliseconds): https://xtls.github.io/config/transports/reality.html

---

## 8. Time zone

**What and why.** Use UTC on the server. Logs then line up with Xray logs, provider logs and Jerry's own logs without conversion. UTC has no daylight saving time, so timers at 02:30 never run twice or get skipped. Timestamps Jerry parses are not ambiguous. To read logs in local time, use `TZ=<Area/City> journalctl ...` on the server or convert on the laptop.

**How.**

```sh
timedatectl show -p Timezone --value      # check
timedatectl set-timezone Etc/UTC
```

**Kind.** One-time.
**Automation.** Built-in.
**Priority.** Recommended.
**Debian vs Ubuntu.** Same. Cloud images are usually UTC already; the Debian installer asks for a zone.
**Pitfalls.** systemd timers (`OnCalendar=`), cron, and unattended-upgrades' `Automatic-Reboot-Time` use the system time zone. With UTC, pick the UTC hour that is night for you (area 3). Use `timedatectl` and do not edit `/etc/localtime` or `/etc/timezone` by hand.
**Sources.** timedatectl(1): own knowledge, not re-read.

---

## 9. Hostname and `/etc/hosts`

**What and why.** Provider names are often random (`vps-12345`) or generic (`ubuntu`, `debian`). A short, clear name shows in your prompt and logs, so you know which box you are on. The hostname must also resolve locally, or `sudo` prints "unable to resolve host" and waits for DNS. Use a neutral name (for example `web1` or `ams1`) rather than "vpn" or "xray": the name can show up in DHCP requests to the provider and in any mail the box sends.

**How.** First stop cloud-init from resetting it (item 15: `preserve_hostname: true`, `manage_etc_hosts: false`). Then:

```sh
NEW=web1
hostnamectl set-hostname "$NEW"
if grep -q '^127\.0\.1\.1[[:space:]]' /etc/hosts; then
  sed -i "s/^127\.0\.1\.1[[:space:]].*/127.0.1.1\t$NEW/" /etc/hosts
else
  printf '127.0.1.1\t%s\n' "$NEW" >> /etc/hosts
fi
hostname; getent hosts "$NEW"
```

Expected `/etc/hosts` (Debian/Ubuntu convention):

```
127.0.0.1   localhost
127.0.1.1   web1
::1         localhost ip6-localhost ip6-loopback
ff02::1     ip6-allnodes
ff02::2     ip6-allrouters
```

**Kind.** One-time.
**Automation.** Built-in after setup.
**Priority.** Recommended.
**Debian vs Ubuntu.** Same. The `127.0.1.1` line is the Debian convention for hosts without a fixed DNS name (own knowledge).
**Pitfalls.** If cloud-init has `manage_etc_hosts: true`, it rewrites `/etc/hosts` from `/etc/cloud/templates/hosts.debian.tmpl` on every boot. Its `update_hostname` module runs on every boot and resets the hostname unless `preserve_hostname: true`. Do item 15 first. Changing the hostname does not affect Jerry's SSH alias (that uses the IP).
**Sources.**
- cloud-init `cc_update_hostname.py` (frequency PER_ALWAYS, honours `preserve_hostname`), `cc_update_etc_hosts.py` (PER_ALWAYS, `manage_etc_hosts`), `cc_set_hostname.py` (PER_INSTANCE): https://github.com/canonical/cloud-init/tree/main/cloudinit/config
- cloud-init default `preserve_hostname: false`: https://github.com/canonical/cloud-init/blob/main/config/cloud.cfg.tmpl

---

## 10. Locale

**What and why.** Minimal images often have only `C`/`C.UTF-8`. Debian and Ubuntu SSH clients send `LANG` and `LC_*` by default, and their sshd accepts them (`SendEnv LANG LC_*` / `AcceptEnv LANG LC_*`; own knowledge). If your laptop's locale is not generated on the server, perl, apt and others print "Setting locale failed" warnings, and tools may change their output.

**How.**

```sh
locale; locale -a; cat /etc/default/locale 2>/dev/null
localectl set-locale LANG=C.UTF-8          # or: update-locale LANG=C.UTF-8
```

`C.UTF-8` is always present in current glibc, so nothing needs generating (own knowledge). If you want `en_US.UTF-8`:
- Ubuntu: `locale-gen en_US.UTF-8 && update-locale LANG=en_US.UTF-8`
- Debian: `apt-get install -y locales && sed -i 's/^# *\(en_US.UTF-8 UTF-8\)/\1/' /etc/locale.gen && locale-gen && update-locale LANG=en_US.UTF-8` (Debian's `locale-gen` reads `/etc/locale.gen` and ignores arguments; own knowledge). Avoid `dpkg-reconfigure locales` in scripts; it is interactive.

Stop the laptop's locale from being sent to this host (laptop side, in the host's block of `~/.ssh/config`): `SendEnv -LANG -LC_*` (own knowledge: removing names with `-` works in current OpenSSH). Or let Jerry prefix commands with `LC_ALL=C`.

**Kind.** One-time.
**Automation.** Built-in.
**Priority.** Recommended. It removes noise and makes Jerry's parsing predictable.
**Debian vs Ubuntu.** Ubuntu's `locale-gen` takes locale names as arguments; Debian's does not. Debian minimal may lack the `locales` package (then only `C.UTF-8` exists, which is fine).
**Pitfalls.** None that lock you out. Area 1 may remove `AcceptEnv` from sshd; then the server ignores the laptop's locale anyway.
**Sources.** Own knowledge (locale(1), localectl(1), update-locale(8)); not re-read this session.

---

## 11. journald: persistent storage and a size cap

**What and why.** After a crash or reboot you need the previous boot's logs (`journalctl -b -1`). That needs persistent storage in `/var/log/journal`. By default journald may use up to 10 % of the filesystem (capped at 4 GiB) and keeps 15 % free. On a 20 GB disk that is up to 2 GB of logs. A fixed cap is easier to reason about.

**How.**

```sh
mkdir -p /var/log/journal
systemd-tmpfiles --create --prefix /var/log/journal    # correct owner/ACLs
mkdir -p /etc/systemd/journald.conf.d
cat > /etc/systemd/journald.conf.d/90-local.conf <<'EOF'
[Journal]
Storage=persistent
SystemMaxUse=300M
SystemKeepFree=1G
MaxRetentionSec=3month
EOF
systemctl restart systemd-journald
journalctl --disk-usage
journalctl --vacuum-size=300M        # one-time trim if already larger
```

Check after a reboot: `journalctl --list-boots | tail -3` shows more than one boot.

Defaults (journald.conf(5)): `Storage=auto` (persistent only if `/var/log/journal` exists), `SystemMaxUse` 10 % and `SystemKeepFree` 15 % of the filesystem, each capped at 4G, `SystemMaxFileSize` one eighth of `SystemMaxUse` (max 128M), `MaxRetentionSec=0` (no time limit). Drop-ins in `/etc/systemd/journald.conf.d/*.conf`; for single values the file sorted last wins.

**Kind.** One-time. Built-in afterwards.
**Automation.** Built-in. Area 6 can watch `journalctl --disk-usage`.
**Priority.** Must for persistence. Recommended for the cap (defaults are bounded but large).
**Debian vs Ubuntu.**
- Ubuntu 24.04: `/var/log/journal` exists (persistent), and rsyslog is also installed, so logs also go to `/var/log/syslog` and `/var/log/auth.log`. For 26.04, check `systemctl is-active rsyslog` (not verified whether it is still installed by default).
- Debian 12/13: new installs have no rsyslog, and the journal is persistent; there is no `/var/log/auth.log` or `/var/log/syslog` (own knowledge, from the bookworm release notes; not re-read this session). Use `journalctl -u ssh`, `journalctl -t sshd`.
- Removing rsyslog on Ubuntu saves duplicate writes. Only do it if nothing reads the text files (for example fail2ban with a file backend; area 2).
**Pitfalls.** `Storage=volatile` loses all logs at reboot; do not use it. A very small cap (under about 100M) loses the trail of an attack or an OOM event.
**Sources.**
- journald.conf(5): https://manpages.debian.org/trixie/systemd/journald.conf.5.en.html
- Debian 12 release notes, chapter 5 (system logging changes): https://www.debian.org/releases/bookworm/i386/release-notes/ch-information.en.html (not re-read during this research)

---

## 12. logrotate for file logs

**What and why.** Anything that writes plain log files needs rotation or it grows until the disk is full. `logrotate` is installed on Debian and Ubuntu and runs daily from `logrotate.timer` (own knowledge). Distro packages ship their own rules in `/etc/logrotate.d/`. The one thing you add is Xray, if it writes to files.

**How.** Check:

```sh
systemctl status logrotate.timer --no-pager
ls /etc/logrotate.d/
```

Xray: the official install script creates `/var/log/xray/` (owner `xray`, mode 700) unless run with `--without-logfiles`. With `--logrotate [time]` it writes this rule and its own `logrotate@.timer`:

```
/var/log/xray/*.log {
    daily
    missingok
    rotate 7
    compress
    delaycompress
    notifempty
    copytruncate
}
```

If Jerry writes the rule itself, use the same content in `/etc/logrotate.d/xray`. `copytruncate` is used because Xray does not reopen its log files on a signal (own knowledge). Test with `logrotate -d /etc/logrotate.d/xray` (dry run) and `logrotate -f /etc/logrotate.d/xray`.

Simpler option: leave Xray's `log.access` and `log.error` paths empty so Xray logs to stdout, which goes to journald and falls under item 11's cap. Set access logging to `none` unless you need it (privacy and disk).

**Kind.** One-time.
**Automation.** Built-in.
**Priority.** Recommended (must only if Xray writes file logs).
**Debian vs Ubuntu.** Same.
**Pitfalls.** logrotate skips a directory that is world-writable or group-writable by a non-root group, unless the rule has a `su` line ("parent directory has insecure permissions"). `/var/log/xray` (mode 700, owner `xray`) passes that check. If you change its mode and see that error, add `su xray xray` to the rule (own knowledge).
**Sources.**
- Xray install script (`/var/log/xray`, `--without-logfiles`, `--logrotate`, the rule above): https://github.com/XTLS/Xray-install/blob/main/install-release.sh

---

## 13. Disk housekeeping

**What and why.** On a 10 to 25 GB disk, old kernels, apt caches, crash files and temp files add up. Most of this can be automatic.

**How.** One-time cleanup:

```sh
apt-get autoremove --purge -y     # unused deps and old kernels
apt-get clean                     # empty /var/cache/apt/archives
journalctl --vacuum-size=300M
dpkg -l 'linux-image-*' | awk '/^ii/{print $2}'; uname -r
du -xh --max-depth=1 / 2>/dev/null | sort -h | tail -n 12
```

Make it automatic:
- **Old kernels.** APT protects the running kernel and the newest ones (`APT::NeverAutoRemove` and `VersionedKernelPackages` in `/etc/apt/apt.conf.d/01autoremove`). unattended-upgrades removes unused kernels by default (`Unattended-Upgrade::Remove-Unused-Kernel-Packages "true"`); `Remove-Unused-Dependencies` is `false` by default. Area 3 owns that file.
- **apt cache.** Add a small file:
  ```sh
  echo 'APT::Periodic::AutocleanInterval "7";' > /etc/apt/apt.conf.d/21autoclean
  ```
  This runs `apt-get autoclean` weekly from `apt-daily.timer` (removes only .debs that can no longer be downloaded; own knowledge).
- **Temp files.** `systemd-tmpfiles-clean.timer` runs daily.
  - Ubuntu 24.04: `/usr/lib/tmpfiles.d/tmp.conf` has `D /tmp 1777 root root 30d` (cleared at boot and after 30 days); the `/var/tmp` line is commented out (no age cleanup).
  - Debian 13: `/tmp` is a tmpfs (up to 50 % of RAM), files in `/tmp` are deleted after 10 days unused, `/var/tmp` after 30 days.
  - Ubuntu 26.04: `/tmp` is a tmpfs (since 24.10).
  - Override with your own `/etc/tmpfiles.d/tmp.conf`. Revert Debian's tmpfs `/tmp` with `systemctl mask tmp.mount` and a reboot.
- **Crash reports (Ubuntu).** `apport` (a dependency of `ubuntu-server`) writes to `/var/crash`. On a headless box nobody reads them. Optional: `systemctl disable --now apport.service` and set `enabled=0` in `/etc/default/apport` (own knowledge).
- **Snap revisions** (if snapd stays): `snap set system refresh.retain=2`.

**Kind.** Ongoing, but automatic after setup.
**Automation.** Built-in (unattended-upgrades, apt-daily, tmpfiles timer, journald cap). A human glance at `df -h /` monthly, or an alert at 80 % from area 6.
**Priority.** Recommended.
**Debian vs Ubuntu.** See the temp files list. Apport and snaps are Ubuntu only.
**Pitfalls.**
- On 1 GB RAM with a tmpfs `/tmp` (Debian 13, Ubuntu 26.04), a large file in `/tmp` uses RAM and then swap. Download big files to `/var/tmp` or a disk directory. (The Xray zip is small, so its installer's `mktemp -d` in `/tmp` is fine.)
- Read the list that `apt-get autoremove` prints before confirming when running by hand. Removing a metapackage earlier (items 14, 15) does not make its dependencies auto-removable, because Debian/Ubuntu set `Never-MarkAuto-Sections` for `metapackages` (seen in `01autoremove`; behaviour is own knowledge).
**Sources.**
- Debian 13 issues (tmpfs `/tmp`, 50 % of RAM, `systemctl mask tmp.mount`, 10 and 30 day cleanup): https://www.debian.org/releases/stable/release-notes/issues.en.html
- Ubuntu 26.04 summary (`/tmp` tmpfs since 24.10): https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/
- Ubuntu 24.04 `tmp.conf` and `01autoremove`: read from an Ubuntu 24.04 system and from the noble `apt 2.8.4ubuntu0.1` package.
- unattended-upgrades defaults: from `/usr/share/unattended-upgrades/50unattended-upgrades` in noble's `unattended-upgrades 2.9.1+nmu4ubuntu1`.

---

## 14. snapd on Ubuntu: keep or remove

**What and why.** snapd is a daemon that installs and auto-refreshes snap packages. It uses some RAM, adds loop mounts, and refreshes several times a day. On a 1 GB proxy box that runs no snaps, it is dead weight. But some things need it.

What needs snapd:
- **Ubuntu Pro Livepatch** (the `canonical-livepatch` snap). If area 3 wants Livepatch, keep snapd.
- LXD (Ubuntu 24.04's `ubuntu-server` depends on `lxd-installer`, a stub that installs the LXD snap on first use).
- Some cloud agents on some providers are snaps (own knowledge).
- Certbot's recommended install method is a snap (not needed for REALITY).

Package facts on Ubuntu 24.04 (checked in the noble archive): `ubuntu-server-minimal` **Depends** on `snapd` (and on `cloud-init`). `ubuntu-server` only **Recommends** `snapd`.

**How.** Check:

```sh
snap list 2>/dev/null          # "No snaps are installed yet" or a list
systemctl is-active snapd
apt-cache rdepends --installed snapd
```

Remove (only if nothing above applies):

```sh
# remove snaps: apps first, then core/base snaps, snapd last
snap list | awk 'NR>1{print $1}'
snap remove --purge <app-snaps...>
snap remove --purge <core22 core24 ...>
snap remove --purge snapd 2>/dev/null || true
apt-get purge -y snapd            # also removes the ubuntu-server-minimal metapackage
rm -rf /var/cache/snapd /root/snap
cat > /etc/apt/preferences.d/no-snapd.pref <<'EOF'
Package: snapd
Pin: release a=*
Pin-Priority: -10
EOF
apt-cache policy snapd           # candidate should show (none)
```

If you keep it, set a refresh window and fewer old revisions: `snap set system refresh.timer=4:00-6:00` and `snap set system refresh.retain=2` (syntax own knowledge).

**Kind.** One-time.
**Automation.** Human decides once (depends on area 3's Livepatch choice). Then Jerry runs the removal script.
**Priority.** Optional. Recommended on 1 GB RAM if Livepatch is not wanted.
**Debian vs Ubuntu.** Debian does not install snapd. Nothing to do.
**Pitfalls.**
- `apt-get purge snapd` also removes `ubuntu-server-minimal`. That is fine for daily use. Without the metapackage, a later release upgrade may not pull in new default packages (own knowledge).
- `apt-mark hold` does not stop installation of a package that is not installed; the negative pin does.
- Without the pin, a future `apt install` of something that depends on snapd brings it back silently.
**Sources.**
- `ubuntu-server` and `ubuntu-server-minimal` dependency lists: `apt-cache show` against the Ubuntu 24.04 archive (https://packages.ubuntu.com/noble/ubuntu-server-minimal).
- Livepatch needs snapd: own knowledge, not re-checked this session.

---

## 15. cloud-init: pin safe settings

**What and why.** Most VPS images use cloud-init. It configures the box from provider metadata. Many modules run once per **instance**, and the instance is identified by the provider's instance ID. If that ID changes (rebuild from a snapshot, some migrations, some panel actions), those modules run again. Other modules run on **every boot**. Things it can change behind your back:

| What | Module and when | Effect |
|---|---|---|
| Hostname | `set_hostname` (per instance), `update_hostname` (every boot) | Resets the hostname unless `preserve_hostname: true`. The default is `false`. |
| `/etc/hosts` | `update_etc_hosts` (every boot) | Rewrites from `/etc/cloud/templates/hosts.debian.tmpl` if `manage_etc_hosts` is set. |
| SSH password login | `set_passwords` (per instance) | With `ssh_pwauth`, writes `PasswordAuthentication yes/no` into `/etc/ssh/sshd_config.d/50-cloud-init.conf` when `sshd_config` includes `sshd_config.d`. sshd uses the first value it reads, and the include comes first, so this file beats your edits in `sshd_config`. |
| SSH host keys | `ssh` (per instance) | `ssh_deletekeys` defaults to true: new host keys on a new instance. Jerry's `known_hosts` then fails with "REMOTE HOST IDENTIFICATION HAS CHANGED". |
| Root SSH | `ssh` (per instance) | `disable_root: true` (default on Debian/Ubuntu) puts a "please log in as ..." command in front of root's authorized keys. |
| Network | rendered on a new instance; on **every boot** for some datasources | The default update event is "boot on a new instance". The Hetzner, Scaleway, GCE, EC2 and Azure datasources also re-render on every boot. Output goes to the distro's network files (on Ubuntu, `/etc/netplan/50-cloud-init.yaml`; own knowledge for the path). |
| Others | `apt_configure`, `ntp`, `timezone`, `locale`, `users_groups`, `mounts`, `growpart`/`resizefs` (every boot) | Mostly harmless after first boot. `growpart`/`resizefs` are useful if you resize the disk in the panel. |

**How.** Check:

```sh
cloud-init status --long          # status, boot stage, datasource
cloud-id                          # e.g. nocloud, hetzner, configdrive
ls /etc/cloud/cloud.cfg.d/ /etc/ssh/sshd_config.d/
cat /etc/ssh/sshd_config.d/50-cloud-init.conf 2>/dev/null
sshd -T | grep -i '^passwordauthentication'
```

Pin safe settings (before hostname and SSH work):

```sh
cat > /etc/cloud/cloud.cfg.d/99-local.cfg <<'EOF'
# Area 4: stop cloud-init from undoing manual setup.
preserve_hostname: true
manage_etc_hosts: false
ssh_pwauth: false
ssh_deletekeys: false
# Freeze the current network config. Only for a static IP that you have checked.
network: {config: disabled}
EOF
cloud-init schema --system 2>/dev/null | tail -n 3   # validates config (newer cloud-init)
```

If `50-cloud-init.conf` exists and says `PasswordAuthentication yes`, change it to `no` or delete it as part of area 1's SSH work (`ssh_pwauth: false` stops cloud-init from writing `yes` again).

**Kind.** One-time.
**Automation.** Built-in after the file is written.
**Priority.** Must if cloud-init is installed.
**Debian vs Ubuntu.** Both. On Ubuntu 24.04, `cloud-init` is a dependency of `ubuntu-server-minimal`. Debian's upstream default sets `apt: preserve_sources_list: true`. Debian images may render the network with ifupdown (`/etc/network/interfaces.d/50-cloud-init`) or netplan; check what exists.
**Pitfalls.**
- Order: write this file before you change the hostname (item 9) and before area 1 changes SSH.
- `network: {config: disabled}` keeps the last rendered file. If the provider later changes your IP, gateway or IPv6 prefix, you must edit the network file by hand through the web console. If your network comes from DHCP (check the netplan/ifupdown file for `dhcp4: true`), it keeps working.
- Do not delete `/etc/netplan/50-cloud-init.yaml` (or the Debian equivalent). It is your network config.
**Sources.**
- cloud-init default config template (module lists, `preserve_hostname: false`, `disable_root: true`, Debian `preserve_sources_list`): https://github.com/canonical/cloud-init/blob/main/config/cloud.cfg.tmpl
- `ssh_pwauth` handling: https://github.com/canonical/cloud-init/blob/main/cloudinit/config/cc_set_passwords.py and `50-cloud-init.conf` path logic in https://github.com/canonical/cloud-init/blob/main/cloudinit/ssh_util.py
- Related bug "cloud-init enables ssh password auth in an unexpected config file" (LP: #2088207): https://lists.snapcraft.io/archives/foundations-bugs/2024-November/527737.html
- `ssh_deletekeys` default true, `disable_root`: https://github.com/canonical/cloud-init/blob/main/cloudinit/config/cc_ssh.py
- Network update events (default `BOOT_NEW_INSTANCE`; Hetzner/Scaleway/GCE add `BOOT`): https://github.com/canonical/cloud-init/blob/main/cloudinit/sources/__init__.py and `DataSourceHetzner.py`, `DataSourceScaleway.py`, `DataSourceGCE.py` in the same folder
- `network: {config: disabled}`: https://github.com/canonical/cloud-init/blob/main/doc/rtd/reference/network-config.rst

---

## 16. cloud-init: disable after first boot

**What and why.** After the box is set up, cloud-init has nothing left to do. Disabling it makes later boots fully predictable: nothing runs again even if the instance ID changes.

**How.** After item 15, after the network is checked, and before the reboot test:

```sh
touch /etc/cloud/cloud-init.disabled
# after the next reboot:
cloud-init status          # should report that cloud-init is disabled
```

Other documented ways: `cloud-init=disabled` on the kernel command line, or `KERNEL_CMDLINE=cloud-init=disabled` in systemd's environment. The file is the simplest. To undo: delete the file.

Purging (`apt-get purge cloud-init`) also works, but on Ubuntu 24.04 it removes the `ubuntu-server-minimal` metapackage, and it gains nothing over the file.

**Kind.** One-time.
**Automation.** Built-in.
**Priority.** Recommended.
**Debian vs Ubuntu.** Same.
**Pitfalls.**
- Provider panel features that work through cloud-init stop working: "reset root password", "add SSH key", automatic disk growth after a resize. Many providers do password reset through `qemu-guest-agent` instead; that keeps working. The web console always works. Know how you would get in before you do this.
- If you ever resize the disk, grow it by hand (`growpart /dev/vda 1 && resize2fs /dev/vda1`; device names vary; own knowledge).
**Sources.**
- How to disable cloud-init (three methods): https://docs.cloud-init.io/en/latest/howto/disable_cloud_init.html (read from the source file https://github.com/canonical/cloud-init/blob/main/doc/rtd/howto/disable_cloud_init.rst)

---

## 17. MOTD and other login noise

**What and why.** Ubuntu runs the scripts in `/etc/update-motd.d/` through `pam_motd` at SSH login (`session optional pam_motd.so motd=/run/motd.dynamic` in `/etc/pam.d/sshd`). Some of them are ads or fetch news from the internet (`50-motd-news` from `https://motd.ubuntu.com`). They add noise and a little delay. For Jerry: a non-interactive `ssh vps "cmd"` has no terminal, so nothing is shown. But I believe the PAM session still runs the scripts on every connection, so each Jerry command pays for them (own knowledge, not verified; measure with `time ssh vps true` before and after).

**How (Ubuntu).**

```sh
sed -i 's/^ENABLED=1/ENABLED=0/' /etc/default/motd-news
systemctl disable --now motd-news.timer
chmod -x /etc/update-motd.d/10-help-text /etc/update-motd.d/60-unminimize 2>/dev/null || true
apt-get purge -y landscape-common      # removes 50-landscape-sysinfo (optional)
pro config set apt_news=false 2>/dev/null || true   # no "news" in apt output
```

Keep the useful ones: updates available, reboot required, unattended-upgrades status.

**How (Debian).** Debian shows a static `/etc/motd` (license text) plus `/etc/update-motd.d/10-uname`. Replace it: `printf '%s\n' "$(hostname)" > /etc/motd` or empty it with `: > /etc/motd`.

**Kind.** One-time.
**Automation.** Built-in.
**Priority.** Optional.
**Debian vs Ubuntu.** See above. `motd-news`, `landscape-common` and the `pro` client are Ubuntu only.
**Pitfalls.** Files in `/etc/update-motd.d/` are package conffiles. A package upgrade can bring a script back (own knowledge). For `motd-news`, the `ENABLED=0` switch in `/etc/default/motd-news` is the supported way and survives upgrades. Do not edit `/etc/pam.d/sshd` to drop `pam_motd`; a PAM mistake can block logins.
**Sources.**
- `/etc/default/motd-news` (`ENABLED=1`, `URLS="https://motd.ubuntu.com"`): from noble's `motd-news-config 13ubuntu10.5` package.
- `/etc/update-motd.d/50-motd-news` (exits unless `ENABLED=1`) and `/etc/pam.d/sshd` pam_motd lines: read on an Ubuntu 24.04 system.
- `ubuntu-server` recommends `landscape-common` and depends on `motd-news-config`: noble archive (`apt-cache show ubuntu-server`).

---

## 18. Basic tool set

**What and why.** The later steps and day-to-day debugging need a few tools. Ubuntu Server already has most of them (`ubuntu-server` depends on `curl`, `gnupg`, `htop`, `tmux`, `vim`, `git` and more). Debian minimal and cloud images can lack `sudo` (when a root password was set in the installer), `curl`, `unzip`, `dig`, `ping`, `less`, and others. The Xray install script installs `curl` and `unzip` itself if missing, but install them up front so failures happen early.

**How.**

```sh
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends \
  ca-certificates curl gnupg unzip jq \
  sudo less nano vim-tiny bash-completion man-db \
  htop lsof psmisc ncdu tmux \
  iproute2 iputils-ping bind9-dnsutils mtr-tiny tcpdump \
  rsync file
```

| Package | Why |
|---|---|
| `ca-certificates`, `curl` | HTTPS downloads (Xray release, scripts). Must. |
| `unzip` | Xray releases are zip files. Must before area 5. |
| `jq` | Read and check JSON (Xray config, Jerry outputs). |
| `gnupg` | Verify signatures of third-party repos (area 3). |
| `sudo` | Admin user (area 1). Debian minimal may lack it. On Ubuntu 26.04, `sudo` is sudo-rs. |
| `less`, `nano`/`vim-tiny`, `bash-completion`, `man-db` | Human comfort. |
| `htop`, `lsof`, `psmisc` (`fuser`, `killall`), `ncdu` | Find memory hogs, open ports and files, disk use. |
| `tmux` | Keep a human session alive across SSH drops during long work. |
| `iputils-ping`, `bind9-dnsutils` (`dig`), `mtr-tiny`, `tcpdump` | Network debugging. `tcpdump` is optional. |
| `rsync`, `file` | Copy files, identify files. |

All names exist on Ubuntu 24.04 (checked in the noble archive). `dnsutils` is an older name for `bind9-dnsutils`; use the new name. Skip `net-tools` (`ifconfig`, `netstat`); use `ip` and `ss`.

**Kind.** One-time.
**Automation.** Built-in (patching keeps them updated, area 3).
**Priority.** Must: `ca-certificates`, `curl`, `unzip`, `sudo`. Recommended: `jq`, `less`, `htop`, `lsof`, `iputils-ping`, `bind9-dnsutils`, `tmux`. Optional: the rest.
**Debian vs Ubuntu.** Ubuntu Server has most already; the command is a no-op for those. Debian needs more of them. Ubuntu minimal cloud images lack man pages and docs (`unminimize` restores them).
**Pitfalls.** Use `--no-install-recommends` to keep the box small, but then check that what you need still works. Every extra tool is a little more to patch; keep the list short.
**Sources.**
- `ubuntu-server` dependency list and package names: noble archive (`apt-cache show`, `apt-cache policy`).
- Xray install script installs `curl` and `unzip` when missing: https://github.com/XTLS/Xray-install/blob/main/install-release.sh
- Ubuntu 26.04 sudo-rs: https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/

---

## 19. Admin shell environment (optional)

**What and why.** Small comforts for the human admin: longer history with timestamps, a default editor, and a prompt that makes it obvious you are on the server.

**How.** Put them in `~/.bash_aliases` of the admin user (Debian and Ubuntu's default `~/.bashrc` sources it; own knowledge). Jerry owns this one file and can overwrite it.

```sh
cat > ~/.bash_aliases <<'EOF'
HISTSIZE=10000
HISTFILESIZE=20000
HISTTIMEFORMAT='%F %T '
HISTCONTROL=ignoreboth
shopt -s histappend
export EDITOR=nano
alias ll='ls -alF'
alias jx='journalctl -u xray -n 100 --no-pager'
PS1='\[\e[1;31m\]\u@\h\[\e[0m\]:\w\$ '
EOF
```

System-wide editor for `visudo`, `crontab -e`: `update-alternatives --set editor /bin/nano`.

**Kind.** One-time.
**Automation.** Built-in.
**Priority.** Optional.
**Debian vs Ubuntu.** Ubuntu's `.bashrc` already has `ll` and a colour prompt option; Debian's is plainer.
**Pitfalls.** Jerry's `ssh vps "cmd"` is a non-interactive shell. The default `~/.bashrc` returns early for non-interactive shells, so aliases and PATH changes there do not apply to Jerry. Jerry should use absolute paths (for example `/usr/local/bin/xray`) and set any variables in the command itself (own knowledge).
**Sources.** Own knowledge (bash(1), Debian `/etc/skel/.bashrc`).

---

## 20. Reboot test

**What and why.** Many settings above only take effect, or only fail, at boot: fstab swap, sysctl files, tmpfiles rules, cloud-init settings, kernel command line, journald persistence, and (from other areas) SSH, firewall and the Xray service. One planned reboot while you are watching is much better than finding a problem during an unattended kernel-update reboot at night.

**How.** Before:

```sh
findmnt --verify                          # fstab must be clean
sshd -t                                   # SSH config must parse (area 1)
systemctl --failed --no-legend
cat /proc/sys/kernel/random/boot_id       # save this
```

Have the web console open. Then reboot:

```sh
systemctl reboot
```

Jerry: the SSH command returns exit code 255 when the link drops. Then poll `ssh -o ConnectTimeout=5 -o BatchMode=yes vps true` every 10 seconds for up to 5 minutes.

After:

```sh
cat /proc/sys/kernel/random/boot_id       # must differ from the saved value
systemctl is-system-running --wait        # "running"; "degraded" means a unit failed
systemctl --failed --no-legend
journalctl -b -p err --no-pager | tail -n 50
journalctl --list-boots | tail -n 3       # previous boot listed = persistent journal works
swapon --show --noheadings
sysctl vm.swappiness
timedatectl show -p NTPSynchronized --value
timedatectl show -p Timezone --value
hostname; getent hosts "$(hostname)"
cloud-init status 2>/dev/null
cat /sys/module/zswap/parameters/enabled 2>/dev/null
cat /sys/kernel/kexec_crash_size 2>/dev/null
ss -tlnp | grep -E ':(22|443)[[:space:]]'  # SSH and Xray listening (after area 5)
systemctl is-active xray 2>/dev/null
```

**Kind.** One-time after setup, and again after any change to fstab, GRUB/kernel command line, network config, SSH, firewall, or the Xray unit.
**Automation.** Script: Jerry's "reboot and verify" routine runs the checks above, compares with the expected values from setup, and reports differences. Area 6 covers the ongoing side (alert if the box does not come back after an automatic reboot).
**Priority.** Must.
**Debian vs Ubuntu.** Same commands. On Debian 13, `last reboot` is gone (util-linux no longer ships `last`); use `journalctl --list-boots`.
**Pitfalls.**
- If the box does not come back: use the web console, then read `journalctl -b -1 -p warning` after you fix it. Common causes: a bad fstab line (emergency mode), a network file change (no IP), a firewall rule that blocks SSH at boot (area 2).
- `systemctl is-system-running` can show `degraded` for a harmless provider unit. Read `systemctl --failed` before you decide.
- Run the test once more after area 2 and area 5 finish; their boot-time behaviour matters too.
**Sources.**
- Debian 13 drops `last`/`lastb`: https://www.debian.org/releases/stable/release-notes/issues.en.html
- `systemctl is-system-running --wait`, `boot_id`: own knowledge (systemctl(1), proc(5)).

---

## Set once vs keeps needing attention

| Set once, then built-in | Keeps needing attention |
|---|---|
| Swap file, swappiness, zswap | OOM kills (watch the kernel log; area 6) |
| Time zone, hostname, `/etc/hosts`, locale | Time sync health (`NTPSynchronized`; area 6) |
| journald cap, logrotate rules | Disk use, journal size (area 6; human check monthly) |
| cloud-init pinned or disabled | Reboot test after big changes |
| snapd removed or pinned, MOTD trimmed | Provider changes (migration, new instance ID): rerun the inventory |
| Tool set, shell environment | Release support windows (area 3): Debian 12 is already on LTS |

## Verification notes

- Verified this session (sources linked above): Ubuntu 26.04 changes; Debian 13.8 and bookworm LTS dates; Debian 13 `/tmp` and cleanup; systemd-detect-virt values; swapon and mkswap notes; journald defaults; zswap kernel docs; chrony default on Ubuntu 25.10+; REALITY time check code; cloud-init module frequencies, `ssh_pwauth`, network update events and disable methods (from source on GitHub); Xray install script details; Ubuntu 24.04 package metadata (noble archive and local files).
- Marked "own knowledge" in the items: container limits, swap on ISO installs, systemd restart defaults, the GRUB cloud-image override, NTS server names, Debian 12 rsyslog change, locale details, apport, snap refresh syntax, `.bashrc` behaviour, and whether pam_motd runs for non-interactive SSH.
- From the Jerry project notes (not from the web): Jerry V1 does not write REALITY `maxTimeDiff`.
