# Area 5: Kernel and network tuning for a proxy box, and the Xray runtime

Researched 2026-12-18. Research only: nothing was run against any server.

## Summary

On a small KVM VPS that runs one Xray VLESS+REALITY inbound on TCP 443, only a few kernel changes are worth making. Turn on BBR with the `fq` qdisc through a file in `/etc/sysctl.d/` (not `/etc/sysctl.conf`, which Debian 13 no longer reads at boot). Raise the conntrack table on a 1 GB box if a stateful firewall is used. Add a short list of security sysctls that the distributions do not already set (mainly `accept_redirects`/`send_redirects`, plus `kptr_restrict` and `ptrace_scope` on Debian). Most other "proxy tuning" values (somaxconn, file-max, port range, fastopen) are already fine or useless at this scale. For Xray, use the official `XTLS/Xray-install` script with a pinned version (`--version v26.11.9`). Since its 2026-10-18 rewrite it creates a dedicated `xray` user, a root-owned config directory (`0750 root:xray`, config `0640`), and a unit with `LimitNOFILE=1000000`, `Restart=on-failure` and `RestartPreventExitStatus=23`. It does **not** install any update timer. Its geodata action is now `update-geodata`; `install-geodata` was renamed. Never edit the vendor unit. Add drop-ins for restart behaviour and sandboxing. Always run `xray run -test` as the `xray` user before a restart, swap the config atomically, and prove everything survives a reboot.

### Verified version facts used below

| Thing | Fact (checked 2026-12-18) | Source |
|---|---|---|
| Ubuntu 26.04 LTS "Resolute Raccoon" | Released 23 April 2026. Supported until April 2031. GA kernel 7.0 (24.04 had 6.8). `sudo-rs` is the default sudo, `rust-coreutils` provides the core utilities, chrony replaces systemd-timesyncd, and kdump is on by default. 26.04.1 is out. | [26.04 release notes](https://documentation.ubuntu.com/release-notes/26.04/), [LTS-to-LTS summary](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/) |
| Debian 13 "trixie" | Current stable. Kernel 6.12. `systemd-sysctl` no longer reads `/etc/sysctl.conf`. The defaults file `/usr/lib/sysctl.d/50-default.conf` now comes from the `linux-sysctl-defaults` package, which systemd only *recommends*. | [trixie release notes, ch. 5](https://www.debian.org/releases/trixie/release-notes/issues.html), [release-notes text](https://www.debian.org/releases/trixie/release-notes.en.txt) |
| Debian 12 "bookworm" | Kernel 6.1. Security support was handed to the LTS team in July 2026. LTS runs to about June 2028 (own knowledge, not checked). Prefer 13 for new boxes. | [Debian news 2026-07-12](https://www.debian.org/News/2026/20260712) (title seen in search) |
| Xray-core | v26.11.9 is a stable release dated 2026-11-09, the newest listed when checked. Several October 2026 releases were pulled (v26.10.10, v26.10.17, v26.10.29). v26.10.31 was an emergency security release that turns MPTCP off by default. | [releasealert.dev](https://releasealert.dev/github/XTLS/Xray-core), [GitHub releases (copy from 2026-11-07)](https://github.com/XTLS/Xray-core/releases) |
| Xray-install | Breaking changes since 2026-10-18: dedicated `xray` user (was `nobody`), tighter permissions, `install-geodata` renamed to `update-geodata`, geodata now from `XTLS/Xray-rules-dat`. | [README](https://raw.githubusercontent.com/XTLS/Xray-install/main/README.md), [install-release.sh](https://raw.githubusercontent.com/XTLS/Xray-install/main/install-release.sh) (read in full; sha256 prefix `91fd40e9b6f222b5` on 2026-12-18) |

Note: xtls.github.io was not used. All Xray manual quotes come from the manual's source repo `XTLS/Xray-docs-next` on raw.githubusercontent.com.

### Items

1. 5.01 Pre-flight: virtualisation type, kernel, distro, main interface
2. 5.02 Check that TCP 443 is free (and stays free)
3. 5.03 BBR congestion control with the `fq` qdisc
4. 5.04 Xray `sockopt.tcpcongestion`: when it matters
5. 5.05 Open-file limits: verify only
6. 5.06 Other proxy sysctl knobs: small set, honest verdicts
7. 5.07 Conntrack table size (1 GB boxes with a stateful firewall)
8. 5.08 Security sysctls: what is already default, what to add
9. 5.09 IPv6: keep, fix or disable, and what Xray does with it
10. 5.10 Get, review and pin the installer and the Xray version
11. 5.11 Install Xray: what the script does and where files go
12. 5.12 Leave the vendor unit alone; customise with drop-ins
13. 5.13 Restart policy drop-in (self-healing at unit level)
14. 5.14 Sandboxing drop-in
15. 5.15 Optional: drop the capabilities Xray does not need
16. 5.16 Optional: memory guard for a 1 GB box
17. 5.17 Config deploy workflow: permissions, `-test`, atomic swap, restart, verify
18. 5.18 Xray logging: journald by default, access log off
19. 5.19 Xray upgrades: pinned and approved by a human, checked by a timer
20. 5.20 Geodata updates (only if routing uses geoip/geosite)
21. 5.21 Reboot test: prove that everything persists
22. 5.22 Removal and rollback

### Global order of steps (lockout-aware)

1. Areas 1 and 2 first: key login works, a sudo user exists, and the firewall allows SSH. Allow 443/tcp before clients need it, on IPv4 and on IPv6 if kept.
2. 5.01 pre-flight. Then decide on IPv6 (5.09) **before** writing IPv6 firewall rules and before disabling anything.
3. Write the sysctl files (5.03, 5.06, 5.07, 5.08) and the modules-load files, apply them, verify.
4. 5.02 port check, then 5.10/5.11 install, then 5.12–5.16 drop-ins, then `systemctl daemon-reload`.
5. 5.17 deploy the real config, test, restart, verify.
6. 5.21 reboot test. Keep the provider web console open during the first reboot.

---

## 5.01 Pre-flight: virtualisation type, kernel, distro, main interface

**What and why.** Several later items depend on these facts. BBR and `default_qdisc` cannot be set inside an LXC or OpenVZ container. Module names and default sysctl files differ between Ubuntu and Debian. The qdisc is set per network interface.

**How.**
```sh
systemd-detect-virt                 # kvm, qemu, xen, vmware, microsoft = full VM (good)
                                    # lxc, lxc-libvirt, openvz = container (see 5.03 pitfalls)
uname -r                            # kernel; BBR needs >= 4.9
. /etc/os-release; echo "$ID $VERSION_ID $VERSION_CODENAME"
IF=$(ip -o -4 route show to default | awk '{print $5; exit}'); echo "$IF"   # e.g. eth0, ens3
ip -6 route show default            # empty = no IPv6 default route
echo "$SSH_CONNECTION"              # shows whether *this* SSH session uses IPv4 or IPv6
modinfo -n tcp_bbr sch_fq           # prints module paths; "not found" = see 5.03
grep -E 'CONFIG_TCP_CONG_BBR=|CONFIG_NET_SCH_FQ=' /boot/config-"$(uname -r)"   # =m module, =y built in
```
- Kind: one-time (run it again after a kernel or plan change).
- Automation: script. Jerry runs these and stores the results (virt type, IF name, IPv6 yes/no) as facts for later steps.
- Priority: must. Every later item branches on these values.
- Debian vs Ubuntu: same commands. On Ubuntu 26.04 the core utilities are `rust-coreutils` (GNU versions are available as `gnu*`). awk, grep and ip are not affected.
- Pitfalls: on IPv6-only boxes the IPv4 default route is empty, so use `ip -6 route` for `IF` there. `$SSH_CONNECTION` matters for 5.09: never disable the address family your SSH session is using.
- Sources: own knowledge for the commands. Kernel version for BBR: [tcp_bbr.c in v4.9](https://gem5.googlesource.com/arm/linux/+/gem5/v4.9/net/ipv4/tcp_bbr.c) (search result, not opened).

## 5.02 Check that TCP 443 is free (and stays free)

**What and why.** REALITY must own TCP 443. Some provider images ship nginx, apache2 or a panel that already listens there. Xray then fails at start with a bind error, which `xray run -test` does **not** catch because `-test` never binds sockets.

**How.**
```sh
ss -H -ltnp 'sport = :443'          # empty output = free (needs root to show process names)
ss -H -lunp 'sport = :443'          # only matters if UDP/QUIC transports are added later
systemctl list-sockets --all --no-pager | grep -w 443   # socket-activated units
# if busy: identify, then a human decides, e.g.
#   systemctl disable --now nginx   or   apt-get purge nginx apache2
```
After Xray is running, the same command should show `users:(("xray",pid=...))` with local address `*:443` (dual-stack) or `0.0.0.0:443`.
- Kind: one-time before install, plus a check after every reboot (5.21).
- Automation: script (Jerry treats non-empty output as a blocker). Removing the other service is human.
- Priority: must.
- Debian vs Ubuntu: same. `ss` is in `iproute2` on both.
- Pitfalls: `ss` exits 0 whether or not something is listening, so test that the output is empty. Check again after the first reboot, because a package or panel agent may start late. Port 80 is not needed for REALITY.
- Sources: own knowledge (ss(8)). `-test` does not bind: [Xray-core main/run.go](https://raw.githubusercontent.com/XTLS/Xray-core/main/main/run.go) (config is built, then "Configuration OK." and exit 0 before `server.Start()`).

## 5.03 BBR congestion control with the `fq` qdisc

**What and why.** BBR sets the send rate from measured bandwidth and RTT, not from packet loss. On long or lossy paths, which is typical for a proxy far from its users, throughput is usually much better than with the default `cubic`. Kernel source says BBR "might be used with the fq qdisc … with pacing enabled, otherwise TCP stack falls back to an internal pacing using one high resolution timer per TCP socket and may use more resources." So `fq` is not strictly required on modern kernels, but it is the cheaper and intended pairing. The congestion control sysctl also covers IPv6 TCP, because IPv4 and IPv6 share one TCP stack (own knowledge).

**How.**
```sh
# 1) Load the modules at every boot (systemd-modules-load runs before systemd-sysctl)
printf 'tcp_bbr\nsch_fq\n' > /etc/modules-load.d/bbr.conf

# 2) Sysctl file; the name must sort AFTER 50-default.conf, Ubuntu's 10-*.conf and 99-sysctl.conf
cat > /etc/sysctl.d/99-zz-proxy-network.conf <<'EOF'
# BBR + fq for a proxy VPS (managed by Jerry)
net.core.default_qdisc = fq
net.ipv4.tcp_congestion_control = bbr
# see 5.06 for the reasoning on this one
net.ipv4.tcp_mtu_probing = 1
EOF

# 3) Apply now
modprobe tcp_bbr; modprobe sch_fq
sysctl --system                       # procps; or: systemctl restart systemd-sysctl.service
# default_qdisc only applies to NEW qdiscs; existing interface keeps its qdisc until reboot, or:
tc qdisc replace dev "$IF" root fq    # optional; or just reboot (see 5.21)

# 4) Verify
sysctl -n net.ipv4.tcp_congestion_control             # bbr
sysctl -n net.core.default_qdisc                      # fq
cat /proc/sys/net/ipv4/tcp_available_congestion_control   # contains bbr
tc qdisc show dev "$IF"                               # "qdisc fq" (or "mq" root with fq children)
ss -tin state established '( sport = :443 )' | grep -c bbr   # >0 once clients use Xray
systemd-analyze cat-config sysctl.d | grep -E 'default_qdisc|congestion'   # who sets what, in order
```
- Kind: one-time.
- Automation: built-in after setup. systemd-modules-load and systemd-sysctl apply it at every boot. Jerry only writes the two files and verifies.
- Priority: recommended (strongly). Big gain on long or lossy paths, no security effect, very low risk on a KVM box.
- Debian vs Ubuntu:
  - Debian 13: `/etc/sysctl.conf` is **ignored at boot**. Old BBR guides that do `echo … >> /etc/sysctl.conf && sysctl -p` work until the next reboot, then silently stop working. Use `/etc/sysctl.d/*.conf`.
  - Debian 13: `linux-sysctl-defaults` ships `/usr/lib/sysctl.d/50-default.conf`, which sets `default_qdisc = fq_codel`. Our `99-zz-…` file sorts later and wins. Minimal images may not have the package at all (it is only Recommended). Check with `dpkg -s linux-sysctl-defaults`.
  - Ubuntu: the default qdisc story moved between files (systemd 50-default.conf, later a new procps `10-bufferbloat.conf`; still "in progress" for Noble in LP #2003027). Our explicit file makes this irrelevant.
  - The `bbr` in all current kernels (Debian 6.1/6.12, Ubuntu 6.8/7.0) is the mainline algorithm, whose source still describes the original BBR. BBRv3 is not in mainline as far as checked in current master `tcp_bbr.c`.
- Pitfalls:
  - **Containers.** In LXC, `net.core.default_qdisc` cannot be set: the kernel checks `capable(CAP_NET_ADMIN)` in the initial user namespace. Modules cannot be loaded from inside either. `tcp_congestion_control` is per network namespace, but a container can only pick an algorithm the host already loaded and marked non-restricted. OpenVZ 7 runs a RHEL7-based 3.10 kernel (own knowledge), and BBR needs 4.9+, so no BBR at all. In these cases, skip this item and see 5.04.
  - **Missing module.** Ubuntu's minimal `linux-kvm` kernel flavour has had bugs about missing qdisc/TCP-CC modules (LP #1916869, #1993814; titles seen, status not checked). If `modinfo tcp_bbr` fails, install `linux-modules-extra-$(uname -r)` or switch to the `linux-virtual`/`linux-generic` kernel. Kernel changes are a human decision; reboot needed.
  - `sysctl --system` prints errors and carries on. Verify by reading the values back, not by the exit code.
  - File order: all sysctl.d directories are merged and sorted by file name, and the last file wins. A provider file such as `/etc/sysctl.d/99-cloudimg-*.conf` sorts before `99-zz-*`, but anything named later than ours would override us. Run `systemd-analyze cat-config sysctl.d` once.
  - `tc qdisc replace … root fq` on a multiqueue virtio NIC swaps `mq` for a single `fq`. That is fine on 1–2 vCPUs. A reboot gives the cleaner `mq`+`fq` layout.
  - No lockout risk. Changing congestion control does not touch existing connections.
- Sources: [kernel net/ipv4/tcp_bbr.c](https://raw.githubusercontent.com/torvalds/linux/master/net/ipv4/tcp_bbr.c); [tcp_cong.c (autoload, netns restriction, NON_RESTRICTED flag)](https://raw.githubusercontent.com/torvalds/linux/master/net/ipv4/tcp_cong.c); [sch_api.c qdisc_set_default](https://raw.githubusercontent.com/torvalds/linux/master/net/sched/sch_api.c); [Documentation/admin-guide/sysctl/net.rst (default_qdisc)](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/admin-guide/sysctl/net.rst); [ip-sysctl.rst](https://docs.kernel.org/networking/ip-sysctl.html); [sysctl.d(5) v255](https://raw.githubusercontent.com/systemd/systemd/v255/man/sysctl.d.xml) and [ordering rules](https://raw.githubusercontent.com/systemd/systemd/v255/man/standard-conf.xml); [systemd 50-default.conf](https://raw.githubusercontent.com/systemd/systemd/v257/sysctl.d/50-default.conf); [Debian 13 release notes 5.1.15](https://www.debian.org/releases/trixie/release-notes/issues.html); [LP #2003027](https://bugs.launchpad.net/ubuntu/+source/procps/+bug/2003027); [LP #1916869](https://bugs.launchpad.net/bugs/1916869); [LP #1993814](https://bugs.launchpad.net/ubuntu/+source/linux-kvm/+bug/1993814).

## 5.04 Xray `sockopt.tcpcongestion`: when it matters

**What and why.** Xray can set the congestion control on its own sockets (`setsockopt TCP_CONGESTION`). The manual: "TCP congestion-control algorithm. Linux only. When unset, the operating-system default is used." If the system default is already `bbr` (5.03), this option changes nothing. It helps in two cases. (a) In a container where the host has `tcp_bbr` loaded but you cannot change the system default. (b) If you want a different algorithm per inbound or outbound.

**How (only if needed).** In the inbound's and/or the freedom outbound's `streamSettings`:
```json
"sockopt": { "tcpcongestion": "bbr" }
```
On the inbound it is set on the listening socket. Accepted connections inherit the listener's choice (ip-sysctl: "For passive connections, the listener congestion control choice is inherited").
- Kind: one-time (config).
- Automation: built-in once in the config.
- Priority: optional. Redundant on a KVM box with 5.03 done.
- Debian vs Ubuntu: none.
- Pitfalls: the kernel allows a per-socket algorithm if the algorithm is "non-restricted" or the process has `CAP_NET_ADMIN` in the socket's namespace. Setting the system default to `bbr` marks it non-restricted. The vendor unit gives Xray `CAP_NET_ADMIN`; if you drop it (5.15), per-socket `bbr` still works as long as `bbr` is the system default. Loading a missing module from a socket needs `CAP_NET_ADMIN` in the initial namespace, so inside a container it can never load `tcp_bbr`. How Xray reports a failed setsockopt was not checked: look at `journalctl -u xray` after a restart.
- Sources: [Xray sockopt manual source](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/transports/sockopt.md); [kernel tcp.c TCP_CONGESTION](https://raw.githubusercontent.com/torvalds/linux/master/net/ipv4/tcp.c); [tcp_cong.c](https://raw.githubusercontent.com/torvalds/linux/master/net/ipv4/tcp_cong.c); [ip-sysctl.rst tcp_allowed_congestion_control](https://docs.kernel.org/networking/ip-sysctl.html).

## 5.05 Open-file limits: verify only

**What and why.** Every proxied TCP connection uses about two file descriptors (client side and target side). The limits are already high enough. Nothing needs changing, but Jerry should check once so a broken image cannot surprise you.

The four layers, and the real state:
| Layer | Applies to Xray? | Value on a fresh box |
|---|---|---|
| `LimitNOFILE=` in the unit | **Yes, this is the one that counts** | Vendor unit sets `LimitNOFILE=1000000` (soft = hard = 1,000,000) |
| Go runtime | Yes | Go ≥ 1.19 raises the soft limit to the hard limit at start, so even without the unit line Xray would get systemd's default hard limit (524288) |
| `/etc/security/limits.conf` (pam_limits) | **No.** Only PAM login sessions (SSH, su). systemd services take `DefaultLimit*` from systemd-system.conf | Irrelevant for Xray. Do not edit it for this purpose |
| `fs.nr_open` / `fs.file-max` | Upper bounds | systemd ≥ 240 raises both to the highest possible values at boot. Kernel default `nr_open` is 1048576, which is still ≥ 1000000 |

**How.**
```sh
systemctl show xray -p LimitNOFILE -p LimitNPROC     # LimitNOFILE=1000000, LimitNPROC=10000
grep 'open files' /proc/"$(systemctl show -p MainPID --value xray)"/limits   # 1000000 1000000
cat /proc/sys/fs/nr_open /proc/sys/fs/file-max       # both very large
```
- Kind: one-time check.
- Automation: built-in (vendor unit + systemd + Go). Jerry only verifies.
- Priority: recommended (verify only). No change expected.
- Debian vs Ubuntu: same. Both use systemd ≥ 252.
- Pitfalls: raising `LimitNOFILE` above `fs.nr_open` makes the service fail to start. Not an issue with the defaults above. `LimitNPROC=10000` counts all processes and threads of the `xray` UID. That is fine because the user is dedicated.
- Sources: [installer unit text](https://raw.githubusercontent.com/XTLS/Xray-install/main/install-release.sh); [Go 1.19 release notes](https://go.dev/doc/go1.19); [systemd NEWS (v240: nr_open/file-max bump, 512K hard limit)](https://raw.githubusercontent.com/systemd/systemd/main/NEWS); [systemd.exec resource limits](https://raw.githubusercontent.com/systemd/systemd/v255/man/systemd.exec.xml); [kernel fs.rst nr_open](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/admin-guide/sysctl/fs.rst).

## 5.06 Other proxy sysctl knobs: small set, honest verdicts

**What and why.** Copy-paste "VPS optimisation" scripts set dozens of values. On a 1–2 vCPU, 1–2 GB box serving a few users, almost all of them are either already the default or do nothing measurable. A few are risky. Keep the file short so that it is easy to reason about.

| Knob | Kernel default today | Verdict for this box |
|---|---|---|
| `net.core.somaxconn` | 4096 since Linux 5.4 | **Leave.** Already high. Go reads it for its listen backlog (own knowledge). |
| `net.ipv4.tcp_max_syn_backlog` | auto-scaled by RAM | **Leave.** SYN cookies cover floods. |
| `net.ipv4.tcp_fastopen` | 1 (client only) | **Leave.** Server TFO also needs `sockopt.tcpFastOpen` in Xray. Few clients use it. Answering TFO differently from the REALITY target site is a needless difference (own reasoning, not tested). |
| `net.ipv4.ip_local_port_range` | 32768–60999 | **Leave.** Outbound ports can be reused across different destinations (own knowledge), so a few users never run out. Widening it can collide with later services on high ports. |
| `net.ipv4.tcp_mtu_probing` | 0 | **Set 1** (in 5.03 file). Mode 1 only acts after a PMTU black hole is detected. That helps clients behind PPPoE, tunnels or ICMP-filtering networks. Low risk. |
| `net.ipv4.tcp_rmem` / `tcp_wmem` max, `net.core.rmem_max`/`wmem_max` | rmem max "between 131072 and 32MB, depending on RAM"; wmem max "between 64K and 4MB" | **Optional.** Helps only if one flow needs more data in flight than the current max (bandwidth × RTT > roughly 4–6 MB, e.g. ≥300 Mbit/s at ≥150 ms). If wanted: `net.ipv4.tcp_rmem = 4096 131072 16777216`, `net.ipv4.tcp_wmem = 4096 16384 16777216`, `net.core.rmem_max = net.core.wmem_max = 16777216`. Do not set `rmem_default`/`wmem_default`. Do not copy 64–128 MB values from 10 Gbit guides. Total TCP memory stays capped by the auto-sized `tcp_mem`. |
| `net.ipv4.tcp_slow_start_after_idle` | 1 | **Optional 0.** Keeps the congestion window on idle-then-busy connections. Small gain, low risk. |
| `net.ipv4.tcp_notsent_lowat` | UINT_MAX | **Optional** (e.g. 131072). Can lower latency for multiplexed streams. No evidence it matters at this scale. |
| `net.ipv4.tcp_tw_reuse` | 2 (loopback only) | **Leave.** Kernel doc: "should not be changed without advice/request of technical experts". |
| `net.ipv4.tcp_tw_recycle` | removed from Linux in 4.12 (own knowledge) | **Never.** The key no longer exists, so `sysctl --system` prints an error. |
| `net.ipv4.tcp_max_tw_buckets` | auto | **Never lower.** Kernel doc: "you _must_ not lower the limit artificially". |
| `net.ipv4.tcp_fin_timeout`, `tcp_keepalive_*` | 60 s / 7200 s | **Leave.** Xray has its own idle timeouts (policy `connIdle`) and keepalive settings per socket. |
| `net.core.netdev_max_backlog`, `rps_*` | defaults | **Leave.** Not a bottleneck on 1–2 vCPU virtio. |
| `fs.file-max`, `fs.nr_open` | already maximal (5.05) | **Leave.** |
| `net.netfilter.nf_conntrack_max` | about 7.5k on 1 GB, 65,536 on 2 GB | **See 5.07.** The one value that can actually bite on 1 GB. |
| `net.core.rmem_max` for UDP/QUIC | 4 MB doc default | Only if QUIC-based transports (XHTTP/H3, Hysteria) are added later. quic-go asks for about 7.5 MB (own knowledge). Not needed for REALITY over TCP. |

- Kind: one-time.
- Automation: built-in once written (same sysctl.d mechanism as 5.03).
- Priority: `tcp_mtu_probing=1` recommended. Buffers, slow-start and lowat optional. Everything else: do not set.
- Debian vs Ubuntu: same kernel defaults. Only the kernel version differs.
- Pitfalls: unknown or removed keys make `sysctl --system` report errors. In sysctl.d files, a leading `-` (e.g. `-net.ipv4.foo = 1`) tells systemd-sysctl to ignore failures (procps supports the same prefix, own knowledge). Do not change `tcp_timestamps`: Ubuntu recommends leaving it at 1.
- Sources: [ip-sysctl.rst](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/networking/ip-sysctl.rst) (somaxconn, tcp_fastopen, ip_local_port_range, tcp_rmem/wmem, tcp_mtu_probing, tcp_tw_reuse, tcp_max_tw_buckets, tcp_slow_start_after_idle, tcp_notsent_lowat); [net.rst](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/admin-guide/sysctl/net.rst) (rmem_max/wmem_max); [Xray sockopt (TFO)](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/transports/sockopt.md); [Ubuntu "Dangerous sysctls"](https://documentation.ubuntu.com/security/common-mistakes/dangerous-sysctls/).

## 5.07 Conntrack table size (1 GB boxes with a stateful firewall)

**What and why.** If the firewall from area 2 uses connection tracking, the `nf_conntrack` module is loaded. This includes UFW and nftables/iptables rules with `ct state`/`state` matches. Each proxied connection then uses about two entries (client→VPS and VPS→target). In current kernel source, the default table size is RAM / 16384 / 8 buckets, and `nf_conntrack_max` equals the bucket count. Above 1 GiB of RAM it is a flat 65,536. So a "1 GB" VPS, which sees a bit under 1 GiB, gets only about 7,500 entries. A busy browser session, P2P or several users can fill that. When full, the kernel logs `nf_conntrack: table full, dropping packet` and **drops new connections, SSH included**.

**How.**
```sh
# check
lsmod | grep -q '^nf_conntrack ' && sysctl net.netfilter.nf_conntrack_max net.netfilter.nf_conntrack_count
# fix (1 GB box with a stateful firewall)
echo nf_conntrack > /etc/modules-load.d/conntrack.conf
cat > /etc/sysctl.d/99-zz-conntrack.conf <<'EOF'
# leading '-' = do not fail if the module is not loaded
-net.netfilter.nf_conntrack_max = 65536
EOF
modprobe nf_conntrack && sysctl --system
sysctl -n net.netfilter.nf_conntrack_max     # 65536
```
65,536 entries cost roughly 20 MB if the table is actually full (own estimate, about 300 bytes per entry). Memory is used only as entries exist. With 65,536 entries and about 7.5k buckets, hash chains get longer. That is harmless at this traffic level. Optionally also set `-net.netfilter.nf_conntrack_buckets = 16384` (writable only in the initial namespace).
- Kind: one-time, plus ongoing awareness.
- Automation: built-in once written. Monitoring `nf_conntrack_count` against `_max` belongs to area 6.
- Priority: recommended on 1 GB boxes with a conntrack-based firewall. Optional on 2 GB (already 65,536). Not needed if no conntrack firewall is used.
- Debian vs Ubuntu: same kernel logic. UFW (Ubuntu's default firewall tool) loads conntrack.
- Pitfalls: sysctl keys under `net.netfilter.` only exist after the module is loaded. systemd-sysctl runs early at boot, so without the modules-load.d line the value is silently not applied (sysctl.d(5) warns about exactly this). Never *lower* the table. Lowering `nf_conntrack_tcp_timeout_established` (5 days by default) frees entries faster, but long idle proxied connections may then be dropped as `ct state invalid`. Leave it unless monitoring shows a full table.
- Sources: [kernel nf_conntrack_core.c (sizing)](https://raw.githubusercontent.com/torvalds/linux/master/net/netfilter/nf_conntrack_core.c); [nf_conntrack-sysctl.rst](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/networking/nf_conntrack-sysctl.rst); [sysctl.d(5) module note](https://raw.githubusercontent.com/systemd/systemd/v255/man/sysctl.d.xml).

## 5.08 Security sysctls: what is already default, what to add

**What and why.** Most well-known hardening sysctls are already set on current Ubuntu and Debian. Add only the missing ones, and set the important ones explicitly so the box does not depend on whether a defaults package is installed (Debian 13 minimal images may lack `linux-sysctl-defaults`).

Current defaults (verify on the box with `sysctl <key>`):
| Key | Kernel default | Ubuntu 24.04 / 26.04 | Debian 12 | Debian 13 | Action |
|---|---|---|---|---|---|
| `net.ipv4.conf.*.rp_filter` | 0 | 2 (loose), stated as default in Ubuntu docs | not verified: check | 2 via `linux-sysctl-defaults` 50-default.conf | Keep/set **2** |
| `net.ipv4.conf.*.accept_redirects`, `net.ipv6.conf.*.accept_redirects` | 1 on hosts | 1 | 1 | 1 | Set **0** |
| `net.ipv4.conf.*.secure_redirects` | 1 | 1 | 1 | 1 | Set **0** (only matters if redirects are accepted) |
| `net.ipv4.conf.*.send_redirects` | 1 | 1 | 1 | 1 | Set **0** (host is not a router) |
| `net.ipv4.conf.*.accept_source_route` | 0 on hosts | 0 (also in 50-default.conf) | 0 | 0 | Already fine. Setting 0 explicitly is harmless |
| `net.ipv4.tcp_syncookies` | 1 | 1 (since 9.04) | 1 | 1 | Already fine |
| `net.ipv4.conf.*.log_martians` | 0 | 0 | 0 | 0 | Optional 1 (CIS wants it; can be noisy) |
| `kernel.kptr_restrict` | 0 | 1 (since 11.04) | 0 | 0 | Set **1** (2 is also fine on a server) |
| `kernel.dmesg_restrict` | from kernel config | 1 (since 20.10) | 1 (Debian kernel config; own knowledge, supported by 2018/2020 Debian list threads) | 1 (same) | Already fine. Set 1 explicitly anyway |
| `kernel.unprivileged_bpf_disabled` | from kernel config | 2 (`BPF_UNPRIV_DEFAULT_OFF`) | 2 (since bullseye) | 2 | Already fine. Optional 1 (locks until reboot) |
| `kernel.yama.ptrace_scope` | 1 when Yama is active | 1 | 0 (Debian kernel patch "yama: Disable by default"; a 2026 Debian MR proposes dropping it, not checked for trixie) | 0 (same caveat) | Set **1** (or 2 = root-only) |
| `fs.protected_hardlinks/symlinks` | 0 | 1 | 1 | 1 | Already fine |
| `fs.protected_fifos` / `fs.protected_regular` | 0 | 1 / (check) | (check) | 1 / 2 | Optional: set 1 / 2 |

**How.**
```sh
cat > /etc/sysctl.d/99-zz-hardening.conf <<'EOF'
# Host is not a router: ignore and do not send ICMP redirects
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.default.accept_redirects = 0
net.ipv6.conf.all.accept_redirects = 0
net.ipv6.conf.default.accept_redirects = 0
net.ipv4.conf.all.secure_redirects = 0
net.ipv4.conf.default.secure_redirects = 0
net.ipv4.conf.all.send_redirects = 0
net.ipv4.conf.default.send_redirects = 0
net.ipv4.conf.all.accept_source_route = 0
net.ipv4.conf.default.accept_source_route = 0
# Loose reverse-path filter (distribution default; strict can break asymmetric routing)
net.ipv4.conf.default.rp_filter = 2
net.ipv4.conf.*.rp_filter = 2
net.ipv4.tcp_syncookies = 1
net.ipv4.icmp_echo_ignore_broadcasts = 1
net.ipv4.icmp_ignore_bogus_error_responses = 1
# Kernel info leaks and attack surface
kernel.kptr_restrict = 1
kernel.dmesg_restrict = 1
kernel.unprivileged_bpf_disabled = 2
-kernel.yama.ptrace_scope = 1
net.core.bpf_jit_harden = 2
fs.protected_hardlinks = 1
fs.protected_symlinks = 1
fs.protected_fifos = 1
fs.protected_regular = 2
# Optional, can flood the journal on some provider networks:
# net.ipv4.conf.all.log_martians = 1
# net.ipv4.conf.default.log_martians = 1
EOF
sysctl --system
sysctl kernel.kptr_restrict kernel.dmesg_restrict kernel.unprivileged_bpf_disabled \
       kernel.yama.ptrace_scope net.ipv4.conf.all.accept_redirects net.ipv4.conf.all.rp_filter
```
- Kind: one-time.
- Automation: built-in after setup (sysctl.d at every boot).
- Priority: recommended. Most of it is already default. The real deltas are redirects (both distros) and `kptr_restrict` + `ptrace_scope` (Debian).
- Debian vs Ubuntu: see table. Ubuntu ships `/etc/sysctl.d/10-*.conf` from procps (e.g. kptr_restrict, ptrace) (own knowledge of the file names). Debian 13 relies on `linux-sysctl-defaults`.
- Pitfalls:
  - **rp_filter = 1 (strict) can cut you off** on boxes with a second NIC, a private network, policy routing or WireGuard. Keep 2. A wildcard `net.ipv4.conf.*.rp_filter` line from 50-default.conf overrides your `default` value per interface. To change the mode, write the `*` line too, as above.
  - Do **not** add `kernel.modules_disabled = 1` (some hardening lists do). It stops later loading of `tcp_bbr`, `nf_conntrack` and nftables modules, and the firewall can break at runtime. Do not add `kernel.kexec_load_disabled = 1` on Ubuntu 26.04, where kdump is enabled by default (own reasoning).
  - Do not set `net.ipv4.ip_forward = 1` (Xray is a userspace proxy and needs no forwarding). For IPv6, `forwarding = 1` also stops Router Advertisements being accepted (`accept_ra = 1` means "if forwarding is disabled"). A SLAAC-configured VPS then loses its IPv6 default route.
  - `unprivileged_bpf_disabled = 1` cannot be undone without a reboot. That is fine, but know it.
  - `log_martians` is wanted by CIS (area 7). On some provider networks it fills the kernel log. Treat it as optional.
- Sources: [ip-sysctl.rst (rp_filter, accept_redirects, send_redirects, log_martians, tcp_syncookies, accept_ra)](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/networking/ip-sysctl.rst); [kernel.rst (kptr_restrict, dmesg_restrict, unprivileged_bpf_disabled)](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/admin-guide/sysctl/kernel.rst); [Yama.rst](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/admin-guide/LSM/Yama.rst); [Ubuntu kernel protections](https://documentation.ubuntu.com/security/security-features/kernel-protections/); [Ubuntu dangerous sysctls](https://documentation.ubuntu.com/security/common-mistakes/dangerous-sysctls/); [Ubuntu SYN cookies](https://documentation.ubuntu.com/security/security-features/network/syn-cookies/); [Ubuntu Security/Features](https://wiki.ubuntu.com/Security/Features); [systemd 50-default.conf](https://raw.githubusercontent.com/systemd/systemd/v257/sysctl.d/50-default.conf); [Debian 13 release notes](https://www.debian.org/releases/trixie/release-notes/issues.html); [origin-linux issue listing Debian 13 sysctl defaults (secondary)](https://github.com/origincloudhq/origin-linux/issues/12); [Proxmox forum: wildcard rp_filter override on Debian 13](https://forum.proxmox.com/threads/rp_filter-changes-in-pve-9.181436/); [Debian bullseye release-notes bug on unprivileged bpf (title seen)](https://lists.debian.org/debian-doc/2021/08/msg00006.html); [Debian kernel MR "Drop yama: Disable by default" (title seen, not opened)](https://salsa.debian.org/kernel-team/linux/-/merge_requests/1507); [Debian bug 908570, dmesg readable (title seen)](https://lists.debian.org/debian-kernel/2018/09/msg00129.html).

## 5.09 IPv6: keep, fix or disable, and what Xray does with it

**What and why.** A half-working IPv6 setup is worse than none. The address is present but routing is broken or flaky, which is common on cheap VPSes. Xray's freedom outbound with the default `domainStrategy: "AsIs"` hands names to Go. Go prefers IPv6 for TCP and only tries IPv4 after 300 ms, and it ignores `/etc/gai.conf`. So broken IPv6 shows up as slow or failing websites through the proxy. On the inbound side, Xray's default `listen` is `0.0.0.0`, and the manual says `"::"` and `"0.0.0.0"` both "listen on IPv6 and IPv4 simultaneously". Port 443 is therefore open on both families, and the firewall must treat both the same (area 2).

**How.**
```sh
ip -6 addr show scope global; ip -6 route show default
ping -6 -c 3 2606:4700:4700::1111          # basic reachability
curl -6 -sS -o /dev/null -w '%{http_code}\n' https://deb.debian.org/   # real TCP+TLS over IPv6
```
Decision (human, once):
1. **Works:** keep it. Firewall IPv6 like IPv4 (area 2). Optionally give clients the IPv6 address too.
2. **Present but broken:** first try to fix it with the provider (missing gateway or netplan config). If that fails, choose one:
   - App-level, OS untouched: freedom outbound `"streamSettings": {"sockopt": {"domainStrategy": "UseIPv4"}}` (the manual says freedom's resolution is controlled by `sockopt.domainStrategy`; `ForceIPv4` fails hard instead of falling back). This does not cover every internal dial Xray might make (not verified for the REALITY target connection).
   - OS-level: `/etc/sysctl.d/99-zz-ipv6-off.conf` with
     ```
     net.ipv6.conf.all.disable_ipv6 = 1
     net.ipv6.conf.default.disable_ipv6 = 1
     net.ipv6.conf.lo.disable_ipv6 = 0
     ```
     Keeping `lo` on preserves `::1` for local software (own advice).
3. **Absent:** nothing to do. Do not add IPv6 firewall complexity.
- Kind: one-time decision, then re-check after provider maintenance.
- Automation: script for the tests. Human for the decision.
- Priority: must (decide). Disabling is optional and only for the broken case.
- Debian vs Ubuntu: Ubuntu configures addresses with netplan/cloud-init, Debian with ifupdown or cloud-init, depending on the image (area 4/1). Ubuntu ships IPv6 privacy settings (`use_tempaddr`). Cloud images may override them in `/etc/sysctl.d/99-cloudimg-ipv6.conf` (own knowledge).
- Pitfalls:
  - **Lockout:** if the SSH alias or the current session uses an IPv6 address (`echo $SSH_CONNECTION`), disabling IPv6 kills the session and the alias stops working. Kernel doc: setting `disable_ipv6` to 1 "will dynamically delete all addresses and routes". Switch the alias to IPv4 first.
  - Prefer the sysctl over the boot parameter `ipv6.disable=1`. The boot parameter removes the whole stack and breaks software that opens IPv6 sockets.
  - If IPv6 stays, remember the client config may use it. The REALITY target domain must also be reachable over the family Xray will use.
- Sources: [Xray inbound `listen`](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/inbound.md); [Xray sockopt domainStrategy + AsIs/Go behaviour](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/transports/sockopt.md); [Xray freedom outbound](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/outbounds/freedom.md); [ip-sysctl.rst disable_ipv6, accept_ra](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/networking/ip-sysctl.rst).

## 5.10 Get, review and pin the installer and the Xray version

**What and why.** The usual one-liner `bash -c "$(curl -L …/main/install-release.sh)" @ install` runs whatever is on `main` today, and installs whatever Xray release is "latest" today. Both change: the installer had breaking changes on 2026-10-18, and several Xray releases in October 2026 were pulled. For a set-and-forget box, Jerry should run a known script with a known Xray version.

**How.**
```sh
apt-get update                                   # the script apt-installs curl/unzip; stale lists make that fail
apt-get install -y --no-install-recommends curl unzip ca-certificates
command -v systemd-sysusers                      # the script needs it to create the xray user
install -d -m 0755 /usr/local/lib/xray-install
curl -fsSL -o /usr/local/lib/xray-install/install-release.sh \
  https://raw.githubusercontent.com/XTLS/Xray-install/main/install-release.sh
sha256sum /usr/local/lib/xray-install/install-release.sh   # compare with the hash Jerry stored after review
```
Better for reproducibility: Jerry downloads the script on the laptop, a human reviews it once, and Jerry stores its sha256 (or uses a commit-pinned raw URL `…/XTLS/Xray-install/<commit>/install-release.sh`) and uploads that exact file. For a fully offline install, Jerry can also download `Xray-linux-64.zip` (x86_64) or `Xray-linux-arm64-v8a.zip` (aarch64) plus its `.dgst` for v26.11.9 and check the SHA256. Then upload it and run `install --local <zip>`, which makes no GitHub calls.
- Kind: one-time per installer version.
- Automation: script (download + hash compare). Human (review the script when the hash changes).
- Priority: must (pinning the Xray version). Recommended (pinning the script).
- Debian vs Ubuntu: same. The script uses `apt -y --no-install-recommends install` on both. On Ubuntu 26.04, coreutils are uutils (`rust-coreutils`), and the script relies on `install -m/-o/-g`, `mktemp`, `sha256sum`. Test once on 26.04 (not tested here).
- Pitfalls: GitHub must be reachable from the VPS (api.github.com for version lookup without `--version`, github.com for downloads), unless `--local` is used. Unauthenticated GitHub API calls are rate-limited; the script prints "github API rate limit exceeded". The script must run as root.
- Sources: [install-release.sh](https://raw.githubusercontent.com/XTLS/Xray-install/main/install-release.sh); [README (breaking changes, `--local`)](https://raw.githubusercontent.com/XTLS/Xray-install/main/README.md); [Xray-core releases](https://github.com/XTLS/Xray-core/releases).

## 5.11 Install Xray: what the script does and where files go

**What and why.** Jerry needs to know exactly what the official script touches, so it can check results and so later steps do not fight it. Everything below comes from reading the whole script.

**How.**
```sh
bash /usr/local/lib/xray-install/install-release.sh install --version v26.11.9
# with file logs + rotation (see 5.18):  … install --version v26.11.9 --logrotate 03:30:00
/usr/local/bin/xray version | head -1           # "Xray 26.11.9 …"
systemctl is-enabled xray; systemctl is-active xray
```

**What it does, in order** (`install` action):
1. Checks root, maps `uname -m` to a zip name (`x86_64`→`64`, `aarch64`→`arm64-v8a`, …), and requires `/etc/os-release`, systemd and a known package manager.
2. Picks the version: `--version vX` → that tag. If that version is already installed, it exits with "current version is same" unless `-f`, which makes it idempotent. Without `--version` it asks the GitHub API for the latest release (`--beta`: newest pre-release) and only installs if newer.
3. Installs `curl`/`unzip` if missing. Downloads `https://github.com/XTLS/Xray-core/releases/download/<ver>/Xray-linux-<arch>.zip` plus `.dgst` and **verifies SHA256**. Unzips to a temp dir that is removed on exit.
4. With `--logrotate HH:MM:SS`, installs the `logrotate` package, `/etc/systemd/system/logrotate@.service`, `logrotate@.timer` and `/etc/logrotate.d/xray` (daily, rotate 7, compress, delaycompress, notifempty, copytruncate), and enables `logrotate@xray.timer`.
5. If Xray is running, stops it (unless `--manually-restart-later`).
6. Creates the system user with `systemd-sysusers`: `u xray - "Xray" /var/empty`. Aborts if uid or gid is 0. Warns if an `xray` user already existed before a first install.
7. Installs files:

| Path | Owner:group | Mode | Notes |
|---|---|---|---|
| `/usr/local/bin/xray` | root:root | 0755 | binary |
| `/usr/local/share/xray/` | xray:xray | 0755 | `DAT_PATH`; ownership and mode re-applied recursively on every run |
| `/usr/local/share/xray/geoip.dat`, `geosite.dat` | xray:xray | 0644 | from the release zip ("GeoIP lite" and "GeoSite standard"); skipped with `--without-geodata` |
| `/usr/local/etc/xray/` | root:xray | 0750 | `JSON_PATH`. If it already exists, every `*.json` inside is re-chowned `0:xray` and chmod `640` on every run |
| `/usr/local/etc/xray/config.json` | root:xray | 0640 | created with `{}` only if the directory did not exist |
| `/var/log/xray/` | xray:xray | 0700 | skipped with `--without-logfiles`. Xray does **not** log here unless the config says so |
| `/etc/systemd/system/xray.service`, `xray@.service` | root | 0644 | always rewritten, unless `--no-update-service` and the file exists |
| `/etc/systemd/system/xray.service.d/10-donot_touch_single_conf.conf` (and `xray@.service.d/…`) | root | — | sets `ExecStart=/usr/local/bin/xray run -config /usr/local/etc/xray/config.json` (or `%i.json`); multi-file mode writes `10-donot_touch_multi_conf.conf` with `-confdir` instead |

8. `systemctl daemon-reload`. On a fresh install: `systemctl start xray; systemctl enable xray`. It starts with the `{}` config, which does nothing. On an upgrade it only starts Xray again if it was running before.

**The vendor unit** (`/etc/systemd/system/xray.service`, verbatim from the script):
```ini
[Unit]
Description=Xray Service
Documentation=https://xtls.github.io/
After=network.target nss-lookup.target

[Service]
User=xray
Group=xray
CapabilityBoundingSet=CAP_NET_ADMIN CAP_NET_BIND_SERVICE CAP_NET_RAW
AmbientCapabilities=CAP_NET_ADMIN CAP_NET_BIND_SERVICE CAP_NET_RAW
NoNewPrivileges=yes
UMask=0077
ExecStart=/usr/local/bin/xray run -config /usr/local/etc/xray/config.json
Restart=on-failure
RestartPreventExitStatus=23
LimitNPROC=10000
LimitNOFILE=1000000
RuntimeDirectory=xray
RuntimeDirectoryMode=0755

[Install]
WantedBy=multi-user.target
```
There is no `RestartSec`, no `StartLimit*` and no filesystem sandboxing. Those are added in 5.13/5.14. Exit code 23 is what Xray returns for a configuration error ("Exit with a special value to prevent systemd from restarting"), so a bad config leaves the service down on purpose.

**All actions and options** (from `help` in the script):
- Actions: `install` (default), `update-geodata` (renamed from `install-geodata`), `remove [--purge]`, `check`, `help`.
- `install` options: `--version <vX>`, `-f/--force`, `--beta`, `-l/--local <zip>`, `--geoip <file>`/`--geosite <file>` (only with `--local`), `-p/--proxy <url>`, `--reinstall`, `--no-update-service`, `--without-geodata`, `--without-logfiles`, `--logrotate HH:MM:SS`, `--manually-restart-later`.
- Environment variables: `DAT_PATH`, `JSON_PATH`, `JSONS_PATH` (switches to multi-file `-confdir` mode), `check_all_service_files`.
- **No update timer.** The only systemd timer the script can create is `logrotate@.timer` (with `--logrotate`). Nothing updates Xray or geodata on its own. Verified by reading every `cat >/etc/systemd/system/…` in the script.

- Kind: one-time (and again for each deliberate upgrade, 5.19).
- Automation: script (Jerry runs one command and checks the outputs listed above).
- Priority: must.
- Debian vs Ubuntu: identical.
- Pitfalls: "Custom runtime users are no longer supported" (README). Do not try to run as `nobody` or another user. The script's `remove` deletes the whole `xray.service.d/` directory, including your own drop-ins (5.12). If SSH ever goes through Xray, upgrade with `--manually-restart-later` (README). Not the plan here.
- Sources: [install-release.sh](https://raw.githubusercontent.com/XTLS/Xray-install/main/install-release.sh); [README](https://raw.githubusercontent.com/XTLS/Xray-install/main/README.md); [Xray-core main/run.go (exit 23)](https://raw.githubusercontent.com/XTLS/Xray-core/main/main/run.go).

## 5.12 Leave the vendor unit alone; customise with drop-ins

**What and why.** `install` rewrites `xray.service` and the `10-donot_touch_*` drop-in on every run. The script's own comment says: "duplicate this file in the same directory and make your customizes there. Or all changes you made will be lost!". Other files in `/etc/systemd/system/xray.service.d/` survive upgrades.

**How.** Put each concern in its own file, with names that sort after `10-`:
```
/etc/systemd/system/xray.service.d/20-restart.conf     (5.13)
/etc/systemd/system/xray.service.d/30-hardening.conf   (5.14)
/etc/systemd/system/xray.service.d/40-caps.conf        (5.15, optional)
/etc/systemd/system/xray.service.d/50-memory.conf      (5.16, optional)
```
Then `systemctl daemon-reload && systemctl restart xray`. Check the merged result with `systemctl cat xray` and `systemd-analyze verify /etc/systemd/system/xray.service`.
- Kind: one-time, re-checked after upgrades.
- Automation: built-in once written. Jerry keeps the canonical copies and re-deploys them if missing (e.g. after `remove`).
- Priority: must (as a rule for any unit change).
- Debian vs Ubuntu: same (systemd 252 on Debian 12, 255 on Ubuntu 24.04, 257 on Debian 13; 26.04 is newer).
- Pitfalls: list-type directives (`CapabilityBoundingSet=`, `AmbientCapabilities=`, `RestrictAddressFamilies=`, `ExecStart=`) **merge** with the vendor values. To replace them, first assign an empty value in the drop-in. `script remove` deletes the drop-in directory.
- Sources: [install-release.sh (drop-in comment, remove list)](https://raw.githubusercontent.com/XTLS/Xray-install/main/install-release.sh); [systemd.exec (CapabilityBoundingSet "merged by OR")](https://raw.githubusercontent.com/systemd/systemd/v255/man/systemd.exec.xml).

## 5.13 Restart policy drop-in (self-healing at unit level)

**What and why.** The vendor unit restarts on failure, but with systemd's default 100 ms restart delay and default start limit (5 starts within 10 s). A crash loop, such as port 443 briefly taken at boot (exit code 255, which *is* restarted), hits the start limit within a second, and the unit then stays `failed` for good. A delay plus "never give up" fixes that. Exit code 23 (bad config) is still not restarted, on purpose.

**How.**
```ini
# /etc/systemd/system/xray.service.d/20-restart.conf
[Unit]
StartLimitIntervalSec=0

[Service]
RestartSec=5s
```
Optionally, on systemd ≥ 254 (Ubuntu 24.04+, Debian 13; **not** Debian 12): `RestartSteps=5` and `RestartMaxDelaySec=60s` for back-off.
Verify: `systemctl show xray -p Restart -p RestartUSec -p StartLimitIntervalUSec`.
- Kind: one-time.
- Automation: built-in.
- Priority: recommended.
- Debian vs Ubuntu: `RestartSteps`/`RestartMaxDelaySec` are not known to Debian 12's systemd 252, which logs "Unknown key" and ignores them.
- Pitfalls: exit 23 means the service stays down until a human fixes the config. Area 6 must alert on `systemctl is-active xray` ≠ active. A boot-time race with `network-online` only matters if `listen` is a specific IP. Then add `Wants=network-online.target` and `After=network-online.target` in `[Unit]`.
- Sources: [installer unit](https://raw.githubusercontent.com/XTLS/Xray-install/main/install-release.sh); [Xray run.go exit codes](https://raw.githubusercontent.com/XTLS/Xray-core/main/main/run.go); systemd.unit/systemd.service defaults are own knowledge (DefaultStartLimitIntervalSec=10s, Burst=5, RestartSec=100ms).

## 5.14 Sandboxing drop-in

**What and why.** The vendor unit already runs Xray as a non-root user with `NoNewPrivileges` and a small capability set. Xray is an internet-facing parser of hostile input, so it is worth also hiding the rest of the filesystem and kernel interfaces from it. These settings are safe for a REALITY server that logs to journald, or to `/var/log/xray`.

**How.**
```ini
# /etc/systemd/system/xray.service.d/30-hardening.conf
[Service]
ProtectSystem=strict
ReadWritePaths=/var/log/xray
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectKernelLogs=yes
ProtectControlGroups=yes
ProtectClock=yes
ProtectHostname=yes
ProtectProc=invisible
RestrictNamespaces=yes
RestrictRealtime=yes
RestrictSUIDSGID=yes
LockPersonality=yes
MemoryDenyWriteExecute=yes
RemoveIPC=yes
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX AF_NETLINK
SystemCallArchitectures=native
SystemCallFilter=@system-service
SystemCallErrorNumber=EPERM
```
Then:
```sh
systemctl daemon-reload && systemctl restart xray && systemctl is-active xray
systemd-analyze security xray.service --no-pager     # exposure score should drop clearly
journalctl -u xray -n 50 --no-pager                  # look for "operation not permitted"
```
Then do a real client connection test from the laptop.

Do **not** use:
- `PrivateUsers=yes`: the man page says the process gets "zero process capabilities on the host's user namespace", so binding TCP 443 fails.
- `PrivateNetwork=yes`: no network at all.
- `ProcSubset=pid`: hides `/proc/sys`. systemd itself says it is "not suitable for most non-trivial programs". Go reads `/proc/sys/net/core/somaxconn` for its listen backlog (own knowledge).
- `DynamicUser=yes`: the installer owns the `xray` user and file ownership.
- `IPAddressDeny=`: it would block the proxying itself.
- An empty `CapabilityBoundingSet=` without re-adding `CAP_NET_BIND_SERVICE`: Xray could no longer bind 443.

- Kind: one-time.
- Automation: built-in.
- Priority: recommended.
- Debian vs Ubuntu: all directives exist in systemd 252+ (Debian 12) and newer.
- Pitfalls: if the config logs to another path, add it to `ReadWritePaths=`. If you later use certificate files (not needed for REALITY), they must be readable by `xray`, and their paths must not be under `/home` or `/root` (`ProtectHome`). `SystemCallFilter=@system-service` is the item most likely to break a future Xray build. With `SystemCallErrorNumber=EPERM`, the symptom is an EPERM error in the log, not a crash; drop that line first if something odd happens. `ProtectKernelModules=yes` stops Xray from loading modules explicitly. Load `tcp_bbr` at boot instead (5.03). `MemoryDenyWriteExecute=yes` is fine for Go binaries, which have no JIT (own knowledge).
- Sources: [systemd.exec(5) v255](https://raw.githubusercontent.com/systemd/systemd/v255/man/systemd.exec.xml) (ProtectSystem, ProtectKernelModules, ProcSubset, PrivateUsers, MemoryDenyWriteExecute; HTML: [freedesktop.org](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)); [installer unit](https://raw.githubusercontent.com/XTLS/Xray-install/main/install-release.sh).

## 5.15 Optional: drop the capabilities Xray does not need

**What and why.** The vendor unit grants `CAP_NET_ADMIN` and `CAP_NET_RAW` besides `CAP_NET_BIND_SERVICE`. A plain VLESS+REALITY server on 443 only needs `CAP_NET_BIND_SERVICE`. The other two are for features like `sockopt.mark` (SO_MARK), `tproxy`, and per-socket restricted congestion control. Dropping them limits what a compromised Xray could do to routing and firewall state.

**How.**
```ini
# /etc/systemd/system/xray.service.d/40-caps.conf
[Service]
CapabilityBoundingSet=
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
AmbientCapabilities=
AmbientCapabilities=CAP_NET_BIND_SERVICE
```
Verify: `grep Cap /proc/"$(systemctl show -p MainPID --value xray)"/status` (decode with `capsh --decode=<hex>`), then a client test.
- Kind: one-time.
- Automation: built-in.
- Priority: optional. Small gain. It can surprise you later if the config grows `mark`, `tproxy` or `interface` options.
- Debian vs Ubuntu: same.
- Pitfalls: the empty assignment lines are required, because these directives merge. `sockopt.tcpcongestion: "bbr"` keeps working only while `bbr` is the system default (5.03/5.04).
- Sources: [Xray sockopt (`mark` requires CAP_NET_ADMIN; tproxy needs root or CAP_NET_ADMIN)](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/transports/sockopt.md); [systemd.exec](https://raw.githubusercontent.com/systemd/systemd/v255/man/systemd.exec.xml).

## 5.16 Optional: memory guard for a 1 GB box

**What and why.** Xray is a Go program. Under a burst its heap can grow, and on 1 GB the kernel OOM killer might then pick sshd or Xray at random. A Go soft limit plus a cgroup ceiling keeps Xray contained, and 5.13 restarts it if it is killed. The Xray manual lists `GOMEMLIMIT` among the variables that must be set "through a shell or service manager before Xray starts".

**How.**
```ini
# /etc/systemd/system/xray.service.d/50-memory.conf
[Service]
Environment=GOMEMLIMIT=256MiB
MemoryHigh=384M
MemoryMax=512M
```
Check usage over time with `systemctl status xray` (Memory line) or `systemd-cgtop`.
- Kind: one-time, tune after observing.
- Automation: built-in.
- Priority: optional. Only for 1 GB boxes or many users. The numbers are a starting guess, not measured.
- Debian vs Ubuntu: both use cgroup v2, so `MemoryHigh`/`MemoryMax` work.
- Pitfalls: if the limits are too tight, Xray gets slow under `MemoryHigh` reclaim or is killed at `MemoryMax`. Watch first. Switching to "full" geodata (5.20) raises memory use.
- Sources: [Xray env vars](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/env.md); systemd.resource-control `MemoryHigh`/`MemoryMax` (own knowledge).

## 5.17 Config deploy workflow: permissions, `-test`, atomic swap, restart, verify

**What and why.** The config holds the REALITY private key and the client UUIDs. A broken config makes Xray exit with code 23, and the unit will not restart it. So every config change must be tested *before* the swap, as the `xray` user (which also tests file permissions), and must be applied atomically.

**How.** Jerry generates `config.json` on the laptop (values from `xray uuid`, `xray x25519`, short IDs, serverNames, target: area of Jerry's config builder).
```sh
# 1) upload via stdin to a staging file with safe permissions (never via the command line)
ssh vps 'sudo sh -c "umask 027; cat > /usr/local/etc/xray/config.json.new \
  && chown root:xray /usr/local/etc/xray/config.json.new \
  && chmod 0640 /usr/local/etc/xray/config.json.new"' < config.json

# 2) test as the service user; -format is needed because ".new" is not a known extension
ssh vps 'sudo runuser -u xray -- /usr/local/bin/xray run -test -format json \
  -config /usr/local/etc/xray/config.json.new'
#    expect exit 0 and "Configuration OK."; exit 23 = config error -> stop here

# 3) keep a backup, swap atomically (same directory = atomic rename), restart
ssh vps 'sudo cp -p /usr/local/etc/xray/config.json /usr/local/etc/xray/config.json.bak \
  && sudo mv -f /usr/local/etc/xray/config.json.new /usr/local/etc/xray/config.json \
  && sudo systemctl restart xray'

# 4) verify
ssh vps 'systemctl is-active xray; sudo ss -H -ltnp "sport = :443"; \
  sudo journalctl -u xray -n 30 --no-pager'
#    on failure: mv config.json.bak back, restart, alert
```
Target permissions (installer defaults, also from the README table): dir `/usr/local/etc/xray` `0750 root:xray`, files `0640 root:xray`, so root writes and `xray` only reads. Xray only handles SIGINT/SIGTERM, so there is no reload: a config change is always a restart, which drops live connections for a moment.
- Kind: ongoing (every config change).
- Automation: script (this is Jerry's core deploy routine). Generating the values is a "Jerry must generate a value" item.
- Priority: must.
- Debian vs Ubuntu: same. On Ubuntu 26.04, `sudo` is `sudo-rs`; `sudo sh -c` and `runuser` work the same for this use (own knowledge, not tested).
- Pitfalls:
  - `sudo tee file` creates the file 0644, **world-readable**, because root's umask is 022. Always set umask/chmod as above.
  - Never put the private key or the whole config into the remote command string. It ends up in `ps` output and possibly in logs. Use stdin.
  - `-test` checks parsing and building, including loading geodata named in rules. It does **not** bind ports, so step 4 is still needed.
  - In multi-file mode (`-confdir`), every `*.json` in the directory is merged. There, stage outside the directory. In single-file mode a `.new`/`.bak` file next to `config.json` is ignored.
  - The installer re-applies `0:xray 640` to `*.json` on every upgrade. Other files (`.bak`) keep their own permissions, and `cp -p` keeps 0640.
  - The freedom outbound blocks "private and reserved IP ranges" for traffic from VLESS inbounds by default. Do not add `allow` rules for `127.0.0.0/8` or private ranges, or proxy users can reach services bound to localhost.
- Sources: [Xray command line (`run -test`, `-format`, `-config stdin:`)](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/document/command.md); [run.go (exit 23, signals)](https://raw.githubusercontent.com/XTLS/Xray-core/main/main/run.go); [README permission table](https://raw.githubusercontent.com/XTLS/Xray-install/main/README.md); [freedom default safety policy](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/outbounds/freedom.md).

## 5.18 Xray logging: journald by default, access log off

**What and why.** If `log.access` and `log.error` are unset, Xray logs to stdout, and under systemd that goes to journald. journald rotation is already handled (area 4). The access log records every client IP and destination. On a personal proxy that is a privacy liability and creates disk writes for little use.

**How (in config.json).**
```json
"log": { "logLevel": "warning", "access": "none", "dnsLog": false }
```
Read logs with `journalctl -u xray --since today`. If file logs are really wanted: `"error": "/var/log/xray/error.log"`, install or upgrade with `--logrotate 03:30:00`, keep `ReadWritePaths=/var/log/xray` (5.14), and optionally set `"maskAddress": "half"` to mask IPs in logs.
- Kind: one-time (config).
- Automation: built-in (journald, or the installer's `logrotate@xray.timer`).
- Priority: recommended.
- Debian vs Ubuntu: same.
- Pitfalls: the README says to use only the installer's `--logrotate` and "Do not configure additional rotation tasks, as they may cause permission or log writing issues". `/var/log/xray` is `0700 xray:xray`, so reading needs sudo. The manual now spells the key `logLevel`. Older examples use `loglevel`; use the manual's spelling for v26.
- Sources: [Xray log config](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/log.md); [README](https://raw.githubusercontent.com/XTLS/Xray-install/main/README.md); [install-release.sh logrotate section](https://raw.githubusercontent.com/XTLS/Xray-install/main/install-release.sh).

## 5.19 Xray upgrades: pinned and approved by a human, checked by a timer

**What and why.** Xray ships often, and some releases are security fixes (v26.10.31 "emergency security release" turning MPTCP off by default; v26.10.21 removing root CAs). Others were pulled (v26.10.10, v26.10.17, v26.10.29), and config formats change. Nothing in the installer updates Xray. Blind auto-update to "latest" can break a working box; no updates at all leaves known bugs. The middle way: a timer that *checks* and alerts, and a human-approved, pinned upgrade.

**How.**
```sh
# check (weekly, via a systemd timer; area 6 sends the alert)
bash /usr/local/lib/xray-install/install-release.sh check
#   prints "info: The current version of Xray is vA." and "info: The latest release version of Xray is vB."

# safe upgrade, after a human sets the new pinned version in Jerry:
#  a) fetch the new zip (+ .dgst) and test the CURRENT config with the NEW binary first
#  b) install exactly that zip
bash /usr/local/lib/xray-install/install-release.sh install --local /root/Xray-linux-64.zip
#     or: install --version vNEW
#  c) if full geodata is used, re-run update-geodata (install overwrites it with the bundled lite files)
#  d) verify as in 5.17 step 4, keep the old zip for rollback: install --version vOLD -f
```
Timer sketch (check only): `xray-update-check.service` (Type=oneshot, runs the `check` command, a small wrapper compares A and B and alerts if different) plus `xray-update-check.timer` (`OnCalendar=weekly`, `RandomizedDelaySec=6h`, `Persistent=true`).
- Kind: ongoing.
- Automation: script or timer for checking (weekly). Human for approving the version (about monthly, or right away when a release is marked as a security fix).
- Priority: must (someone has to own updates).
- Debian vs Ubuntu: same. Not covered by `unattended-upgrades`, because Xray is not an apt package.
- Pitfalls: `install` stops Xray and starts it again, so there is a short outage. Upgrades re-apply the permissions from 5.11 and rewrite the vendor unit, but keep your drop-ins. The installer script itself changes over time; re-review it when its hash changes. Keep client apps compatible with the server version.
- Sources: [install-release.sh (`check`, `--local`, geodata overwrite in install_xray)](https://raw.githubusercontent.com/XTLS/Xray-install/main/install-release.sh); [Xray-core releases](https://github.com/XTLS/Xray-core/releases); [releasealert.dev](https://releasealert.dev/github/XTLS/Xray-core).

## 5.20 Geodata updates (only if routing uses geoip/geosite)

**What and why.** `geoip.dat`/`geosite.dat` are only read if the config uses `geoip:`/`geosite:` matchers (routing or DNS). A minimal REALITY server may use none. The freedom outbound's built-in policy already blocks private IP ranges, so the classic `geoip:private` block rule is no longer needed for that purpose. If they are used (e.g. blocking ads or some countries), they should be refreshed now and then. Xray loads them at start, so a restart is needed after an update.

**How.**
```sh
bash /usr/local/lib/xray-install/install-release.sh update-geodata
#  downloads geoip-full.dat + geosite-expand.dat from github.com/XTLS/Xray-rules-dat (latest),
#  checks .sha256sum, installs as geoip.dat / geosite.dat (0644 xray:xray); does NOT restart Xray
```
Weekly timer script, what it should do: (1) copy the current `.dat` files to `*.prev`. (2) Run `update-geodata`; stop on non-zero exit. (3) `runuser -u xray -- xray run -test -config /usr/local/etc/xray/config.json`. (4) If OK: `systemctl try-restart xray`. Otherwise restore the `*.prev` files and alert. Timer: `OnCalendar=Sun 04:00`, `RandomizedDelaySec=1h`, `Persistent=true`.
- Kind: ongoing.
- Automation: script or timer (weekly). Nothing built in.
- Priority: optional (only if geo matchers are in the config).
- Debian vs Ubuntu: same.
- Pitfalls: the action was renamed. `install-geodata` no longer exists and the script errors on unknown options. The data source changed to XTLS/Xray-rules-dat on 2026-10-18; Loyalsoldier-only categories such as `gfw` need a separate file (README). Every `install` (upgrade) silently swaps the full files back to the bundled lite ones, unless you use `--without-geodata`. Without the `-test` step, a removed category would only break Xray at the next restart.
- Sources: [install-release.sh update_geodata()](https://raw.githubusercontent.com/XTLS/Xray-install/main/install-release.sh); [README breaking changes](https://raw.githubusercontent.com/XTLS/Xray-install/main/README.md); [freedom outbound default policy](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/outbounds/freedom.md).

## 5.21 Reboot test: prove that everything persists

**What and why.** Most "set once" failures show up only at the next reboot: a sysctl in the wrong file, a module that loads too late, a unit not enabled, port 443 taken by something that starts later. Do one controlled reboot right after setup, with the web console ready.

**How.**
```sh
systemctl reboot
# after it is back (Jerry polls ssh):
sysctl -n net.ipv4.tcp_congestion_control net.core.default_qdisc   # bbr / fq
tc qdisc show dev "$IF" | grep -q ' fq ' && echo fq-ok
sysctl -n kernel.kptr_restrict net.ipv4.conf.all.accept_redirects  # 1 / 0
systemctl is-enabled xray; systemctl is-active xray                # enabled / active
ss -H -ltnp 'sport = :443' | grep -q xray && echo 443-ok
systemctl --failed --no-pager
journalctl -b -u systemd-sysctl -u systemd-modules-load --no-pager | grep -iE 'fail|error|invalid'
```
- Kind: one-time after setup. Repeat after kernel updates (area 3 handles reboots).
- Automation: script. The same checks double as a post-reboot health check for area 6.
- Priority: must.
- Debian vs Ubuntu: same.
- Pitfalls: if SSH does not come back, use the provider console. The usual causes are the firewall (area 2) or IPv6 changes (5.09).
- Sources: own procedure, built on the sources above.

## 5.22 Removal and rollback

**What and why.** Know how to undo cleanly before you need to.

**How.**
```sh
bash /usr/local/lib/xray-install/install-release.sh remove          # keeps /usr/local/etc/xray and /var/log/xray
bash /usr/local/lib/xray-install/install-release.sh remove --purge  # also config, logs, logrotate units
# script removes: binary, xray.service, xray@.service, both .service.d dirs (incl. your drop-ins),
# /usr/local/share/xray, /etc/logrotate.d/xray. It does NOT remove the xray user: userdel xray if wanted.
rm /etc/sysctl.d/99-zz-*.conf /etc/modules-load.d/{bbr,conntrack}.conf && reboot   # undo kernel tuning
```
- Kind: one-time (only when needed).
- Automation: script.
- Priority: optional.
- Debian vs Ubuntu: same.
- Pitfalls: `--purge` deletes the config with the private key. Jerry should hold the master copy. Also close 443 in the firewall afterwards (area 2).
- Sources: [install-release.sh remove_xray()](https://raw.githubusercontent.com/XTLS/Xray-install/main/install-release.sh).

---

## Cross-area notes

- Area 2 (firewall): allow 443/tcp on both IPv4 and IPv6 if IPv6 is kept (Xray listens dual-stack by default). The conntrack size (5.07) depends on whether the firewall uses conntrack. IPv6 reverse-path filtering is only possible in nftables (`fib`), not by sysctl.
- Area 4 (system basics): Ubuntu 26.04 enables kdump by default. The crashkernel reservation costs RAM on 1–2 GB boxes; decide there. Xray logs go to journald, so journald size limits matter.
- Area 6 (monitoring): alert on `xray` not active (exit 23 stays down by design), on `nf_conntrack_count` near `_max`, on 443 not listening, and on "new Xray release available" (5.19 check timer).
- Area 3 (patching): Xray and geodata are outside apt and `unattended-upgrades`. Kernel updates need reboots, and the 5.21 checks should run after each one.
- Area 7 (baselines): CIS wants `log_martians=1` and strict `rp_filter=1`. Both are deliberately softened here (noise, lockout risk). Lynis will flag them; document as accepted.
