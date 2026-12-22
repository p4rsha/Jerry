# Firewall and brute-force protection (round 2, topic 2)

Status: written 2026-12-22. Covers phase 4 of round 1's `00-checklist.md` and `02-firewall-bruteforce.md`.

## Summary for the report

**Verdict for a throwaway proxy box:** a default-deny firewall with two open ports, on top of key-only SSH. Nothing else in this topic is needed.

- **Needs:** ufw with `deny incoming`, the SSH port and 443/tcp allowed, IPv6 on. Switch it on under a rollback timer and prove it with a *new* connection. Nothing listens publicly except sshd and Xray.
- **Nice to have:** `IPAddressDeny=` for private ranges on the Xray unit, `PerSourceMaxStartups 5` in sshd, `ufw reject out 25/tcp`, one temporary rule until the first reboot (section 10), fail2ban against log noise.
- **Overkill or harmful:** `ufw limit`, any limit on 443, `reject` as the default, blocking ping, the recidive jail, sshguard, CrowdSec.

**If the attacker has read the code** (statement 1)

- Default deny loses nothing. A closed port stays closed, and "22 and 443 open, the rest silent" is a very common pattern.
- Limits and bans lose most of their value: whoever knows the numbers stays below them. Do not count them as protection.
- Keep ufw's plain defaults. `reject`, a limit or a fixed unusual SSH port stand out more than they help.
- Predictable weak moments: the rollback leaves the firewall off when it fires, and `ufw reload` opens every port for about half a second. Neither exposes anything while only sshd and Xray listen.
- Trust: the firewall comes from the distribution's archive. On Ubuntu, fail2ban is in `universe`: security fixes are promised only with Ubuntu Pro.

**Set up once, then forget** (statement 2)

Static rules need no care. fail2ban does: it fails as shipped on Debian 12, it crashed in 24.04's first build, and without the `nft` command its bans fail silently. It does not react to a regreSSHion-type attack on any target release. OpenSSH 9.8 and later (Debian 13, 26.04) does that by itself.

**What the code must get right**

1. `ufw status` reads its own files. It said `active` and `deny (incoming)` while the kernel accepted everything. Check the kernel's rules, for IPv4 and IPv6. A tested check is in section 1.
2. `ufw --dry-run enable` is not dry: it writes `ENABLED=yes`. Without an SSH rule, the next boot locks you out.
3. An SSH session that survives `ufw enable` proves nothing. It survives without an SSH rule too.
4. A fail2ban ban freezes SSH connections that are already open, shared ones included: its rule has no connection-state condition. One option line fixes that.
5. Use one shared SSH connection and a time limit on every ssh call. A ban or a missing rule makes ssh hang, not fail.
6. ufw sets nine sysctl keys at each start and wins over `/etc/sysctl.d`. The values are harmless. Leave the file alone.

One generated nftables file gives the same protection. It loads atomically and can be checked before loading, but then you own the ICMPv6 and DHCPv6 rules. A complete tested file is in section 2.

Not tested: IPv6 traffic, and anything on Debian.

## Corrections to round 1

- Round 1 (02-firewall-bruteforce.md, item F10, F28; checklist 4.8) said: verify with `ufw status verbose`, `ENABLED=yes` and `systemctl is-enabled ufw` | Correct: none of these looks at the kernel. `ufw status` prints ufw's own files as long as its chains exist. It said `active` and `deny (incoming)` with the kernel policy at `ACCEPT`, and listed all rules with the rule chain emptied. Use `iptables -S`, `ip6tables -S` and a probe from outside. This also refines the advice in the notes of topics 22 and 23 | Source: lab-tested; `get_status()` in `backend_iptables.py`, ufw 0.36.2 (24.04 and 26.04 images)
- Round 1 (02-firewall-bruteforce.md, item F7) said: "The SSH rule must exist before `ufw enable`, or the session is cut off" | Correct: the open session usually lives on without the rule, because the server's next packet re-opens the flow. Only new logins fail. So the mistake stays hidden until you log out | Source: lab-tested, section 1
- Round 1 (02-firewall-bruteforce.md, item F7) said: with both `allow 22/tcp` and `limit 22/tcp`, "the first match wins and the limit does nothing" | Correct: ufw keeps one rule per port, protocol and address. The second command replaces the first (`Rule updated`) | Source: lab-tested; lab-tested (topic 22 and 23 notes)
- Round 1 (02-firewall-bruteforce.md, item F7, F8) said: `ufw insert 1 allow …` puts a rule for the admin's address first | Correct: on an empty rule list it fails with `ERROR: Invalid position '1'`, exit 1. `ufw prepend allow …` works on an empty and on a filled list | Source: lab-tested
- Round 1 (02-firewall-bruteforce.md, item F10, F28) said: the status line reads `deny (routed)` | Correct: `disabled (routed)` while IP forwarding is off, the normal state of this box | Source: lab-tested; lab-tested (topic 22 and 23 notes); `_get_default_policy()` in `backend.py`
- Round 1 (02-firewall-bruteforce.md, item F5) said: "`reject` answers with a reset" | Correct: `ufw default reject incoming` answers TCP and UDP with ICMP port unreachable (type 3, code 3). Only a `ufw reject` rule for a TCP port sends a reset | Source: lab-tested, section 7
- Round 1 (02-firewall-bruteforce.md, item F6) said: with IPv6 disabled in the kernel, set `IPV6=no` to avoid ip6tables errors | Correct: not needed. ufw skips its IPv6 rules by itself when `/proc/sys/net/ipv6` does not exist. `ufw allow` and `ufw --force enable` ran without an error with `IPV6=yes` on a kernel without IPv6 | Source: lab-tested; `use_ipv6()` in `backend.py`
- Round 1 (02-firewall-bruteforce.md, item F8) said: the 6th new connection from one address in 30 s is refused | Correct, with three additions: all `limit` rules share **one** counter (`recent` list `DEFAULT`), so five connections to a limited 443 also block 22; the session that is open when you enable the firewall counts as one; each refused try counts twice, so retries keep the block alive | Source: lab-tested; `xt_recent.c`, Linux v6.8
- Round 1 (02-firewall-bruteforce.md, item F14) said: the nftables limit drops a source "that opens more than 10 new connections per minute" and is "looser than ufw's 6 per 30 s" | Correct: without a `burst` value the kernel uses `burst 5 packets`. Of ten fast connections five passed and five got no answer at all. So it is as tight as `ufw limit`, and the client hangs instead of getting a refusal | Source: lab-tested, section 2
- Round 1 (02-firewall-bruteforce.md, item F14) gave a "tested ruleset" without a DHCPv6 rule | Correct: the DHCPv6 answer comes from the router's `fe80::` address, but the request went to a multicast address, so connection tracking does not see it as an answer and the ruleset drops it. systemd-networkd uses a normal UDP socket for DHCPv6, so the firewall applies. A server with a DHCPv6 address could lose it. ufw has a rule for this | Source: `before6.rules`; `dhcp6-network.c`, systemd v255 (https://github.com/systemd/systemd/blob/v255/src/libsystemd-network/dhcp6-network.c). Needs a live test
- Round 1 (02-firewall-bruteforce.md, item F3, F14; checklist 4.3) said: nftables is installed on Ubuntu and Debian, and "Ubuntu has ufw, inactive" | Correct for the standard images only. Ubuntu's minimal cloud images have no ufw, no nftables and no iptables | Source: lab-tested (topic 21 notes)
- Round 1 (02-firewall-bruteforce.md, item F17) said: fail2ban gives "fewer attempts against pre-auth bugs", with regreSSHion as the example | Correct: the packaged filter counts no login-timeout line on any target release, and on 24.04 sshd does not even write one. fail2ban does nothing against that kind of attack | Source: `fail2ban-regex` runs, section 3; `CVE-2024-6387.patch` in Ubuntu's openssh 9.6p1-3ubuntu13.20
- Round 1 (checklist 2.2) said: install packages with `--no-install-recommends` | Correct for tools, but fail2ban only *recommends* `nftables`. Without the `nft` command "banning failed silently" (Debian changelog of 1.1.1-1, bugs #1121856, #1101769, #994511). Name `nftables` in the install command | Source: package metadata of fail2ban 1.0.2-3ubuntu0.1, 1.1.0-8, 1.1.0-9, 1.1.1-1
- Round 1 (02-firewall-bruteforce.md, item F18) said: install fail2ban only after key login is proven | Correct, but not enough: at its start it reads back `findtime` (10 minutes) of the journal. Failed logins from your own tests just before the install count | Source: `filtersystemd.py`, 1.1.0-9
- Round 1 (02-firewall-bruteforce.md, item F19) said: with `nftables[type=multiport]` only the SSH port is blocked for a banned address | Correct, but it leaves out that open SSH connections freeze as well | Source: lab-tested, section 3; lab-tested (topic 22 and 23 notes)
- Round 1 (02-firewall-bruteforce.md, item F2, F14; checklist 3.8) said: arm the rollback with `systemd-run --on-active=5m` | Correct: every `systemctl daemon-reload` restarts that countdown, and it can fire up to a minute late. Use a fixed time (`--on-calendar`) and `AccuracySec=1s` | Source: lab-tested (topic 22 and 23 notes)
- Round 1 (02-firewall-bruteforce.md, item F16; checklist 4.13) said: turn LLMNR and mDNS off | Correct: both are already off on Ubuntu 24.04, Ubuntu 26.04 and Debian 13. Only Debian 12 with `systemd-resolved` installed may need it | Source: `resolved.conf` in both images; Debian changelog of systemd (LLMNR default taken over by Debian before 256-1, mDNS off since 257.4-9) in the 26.04 image
- Round 1 (02-firewall-bruteforce.md, item F29) said: do not block the metadata address at the firewall, use Xray's routing rules | Correct for a rule that covers the whole box. But `IPAddressDeny=` on the Xray unit blocks it for Xray only and leaves cloud-init alone. Use it as a second wall | Source: lab-tested (topic 8 notes)
- Round 1 (02-firewall-bruteforce.md, item F12) said: to block ping, edit `/etc/ufw/before.rules` and run `ufw reload` | Correct: do not edit that file. One wrong line made `ufw reload` fail half-way: answers to the server's own connections dropped, `ENABLED=no` for the next boot, `ufw status` still `active` | Source: lab-tested, section 1
- Round 1 (02-firewall-bruteforce.md and 05-network-xray-runtime.md, no item) did not mention `/etc/ufw/sysctl.conf` | Correct: ufw writes nine sysctl keys from it at every start | Source: `ufw-init-functions` and `/etc/ufw/sysctl.conf` in both images, section 1
- Round 1 (02-firewall-bruteforce.md, version table and F25) said: CrowdSec on 24.04 "not checked" | Correct: 24.04 has 1.4.6-6ubuntu0.24.04.2, 26.04 has 1.4.6-10.1. Upstream is at 1.8.3 | Source: archive.ubuntu.com package indexes; https://github.com/crowdsecurity/crowdsec/releases

Unverified claims of round 1 that are now confirmed:

- F8: the kernel remembers 100 addresses per `recent` list. Confirmed (`ip_list_tot = 100`, https://github.com/torvalds/linux/blob/v6.8/net/netfilter/xt_recent.c).
- F2: `systemd-run` makes a transient timer that works over `ssh host "…"`. Confirmed (lab-tested, topic 22 and 23 notes).
- F13: starting `nftables.service` next to ufw wipes the rules of ufw and fail2ban; `ufw reload` brings ufw's back. Confirmed (lab-tested, topic 22 notes; repeated here).
- F18: fail2ban 1.1.0 matches the `sshd-session` lines of OpenSSH 10. Confirmed by a real ban (topic 23 notes) and by test here.
- F22: on 24.04 the recidive jail needs `backend = auto`. Confirmed (lab-tested, topic 22 notes).
- F20: the purge deletes a ban's history once `dbpurgeage` and three times the ban time have passed. Confirmed (`_purge_bips()` in `database.py`).
- F25: "tens of MB" for fail2ban. Measured: 17 MB (topic 23 notes).
- Version table: Debian 12 has nftables 1.0.6-2+deb12u2 and OpenSSH 9.2p1-2+deb12u10, Debian 13 has nftables 1.1.3-1 and OpenSSH 10.0p1-7+deb13u4. Confirmed (Debian's `rmadison` service, read by topic 19).

## Checklist rows

4.1 | Pre-flight: other firewall managers, existing rules | must | once | script | command | lab-tested (topic 22 and 23 notes) | A fresh Ubuntu image has an empty `nft list ruleset`, `nftables` disabled, no `netfilter-persistent`, no `firewalld`. Anything else: stop.
4.2 | One firewall manager only | must | once | human | nothing | lab-tested (topic 22 notes) | `systemctl start nftables` empties the ufw and fail2ban tables.
4.3 | Install ufw | must | once | built-in | command | verified | Missing on Debian and on Ubuntu's minimal images. Brings `iptables` with it. Not needed with the nftables file.
4.4 | Deny incoming, allow outgoing | must | once | built-in | command | lab-tested | Shipped values. `disabled (routed)` in the status is right.
4.5 | `IPV6=yes` in `/etc/default/ufw` | must | once | built-in | nothing (check only) | lab-tested | Shipped value. Leave it, also when IPv6 is off in the kernel.
4.6 | Allow the SSH port by number before enabling | must | once | built-in | command: `ufw allow <ssh-port>/tcp` | lab-tested | The `OpenSSH` profile holds `22/tcp` only.
4.7 | Allow 443/tcp | must | once | built-in | command | lab-tested | Until Xray runs, the port answers with a TCP reset.
4.8 | Enable under the rollback, test with a new connection, disarm, check again after a reboot | must | once | script | command | lab-tested | The surviving session proves nothing.
4.9 | `ufw limit` on SSH | opt | once | built-in | nothing | lab-tested | Skip it. Useless against an attacker who knows it, and it hits the tool.
4.10 | ufw logging `low` | opt | once | built-in | nothing | verified | Shipped default. `medium` would log the addresses of your proxy users.
4.11 | Keep ufw's ICMP and ICMPv6 rules | must | once | built-in | nothing | verified | Never edit `before.rules` or `before6.rules`.
4.12 | Provider firewall as a second layer | opt | once | human | nothing | own knowledge | Topic 12. Keep the host rules complete either way.
4.13 | Listening audit against a short allowlist | must | once | script | command | lab-tested (topic 22 and 23 notes) | Run it after the Xray install and after a release upgrade. No LLMNR work on Ubuntu and Debian 13.
4.14 | Choose a brute-force tool | opt | once | human | nothing | verified | Default: none, on every release.
4.15 | fail2ban `sshd` jail | opt | once | built-in | file | lab-tested | Only against log noise. Needs `nftables` named in the install command.
4.16 | Ban action for new connections only | opt | once | built-in | value (one `banaction` line) | lab-tested | Without `ct state new` a ban freezes open sessions.
4.17 | `bantime.increment`, `dbpurgeage` | opt | once | built-in | value | verified | Not needed on a throwaway box.
4.18 | `ignoreip` with loopback only | opt | once | built-in | value | verified | `ignoreself = true` already covers the server's own addresses.
4.19 | Recidive jail | opt | once | built-in | nothing | lab-tested (topic 22 notes) | Skip it. Bans on all ports, 443 included.
4.20 | sshguard or CrowdSec | opt | once | built-in | nothing | verified | Skip both. sshguard blocks 443 too; CrowdSec adds a third party.
4.21 | Block outbound port 25 | opt | once | built-in | command: `ufw reject out 25/tcp` | lab-tested | Limits spam if a client link leaks. `reject` instead of round 1's `deny`: fails at once.
4.22 | Docker bypasses ufw | opt | once | human | nothing | verified (round 1) | Only if Docker is ever installed.
NEW | Check the kernel's rules, not `ufw status` | must | ongoing | script | command (check in section 1) | lab-tested | Run it after the setup, after a reboot and at every later run of the tool.
NEW | Probe from outside: SSH and 443 answer, one other port stays silent | must | once | script | command | lab-tested | The only test that also sees the provider's firewall.
NEW | A time limit on every ssh call | must | ongoing | script | value: `ConnectTimeout`, `ServerAliveInterval`, own timeout | lab-tested | A ban or a missing rule makes the client hang, not fail.
NEW | Never use `ufw --dry-run` with `enable`, `disable`, `logging` or `reset` | must | ongoing | script | nothing (rule for the code) | lab-tested | They write their files anyway.
NEW | Rollback with a fixed deadline | must | once | script | command (section 9) | lab-tested (topic 22 and 23 notes) | After it fires, the firewall is off for good. Report that as a failure.
NEW | Do not call `ufw reload` in a normal run | rec | ongoing | script | nothing | lab-tested | It opens all ports for about 0.6 s. Use it only to repair, then check.
NEW | Leave `/etc/ufw/sysctl.conf` and `IPT_SYSCTL` alone | rec | once | built-in | nothing | verified | Consequence: do not set `log_martians=1` or `icmp_echo_ignore_all=1` in `/etc/sysctl.d`; ufw overwrites them at boot.
NEW | Connection table on 1 GB servers | rec | once | built-in | file (6.3) | verified | The firewall turns connection tracking on. Default on 1 GB: about 7,700 entries, two per proxied connection.
NEW | Install `nftables` together with fail2ban | must | once | built-in | command | verified | Only if you use fail2ban.
NEW | Install fail2ban last, with fewer than five failed logins in the ten minutes before | rec | once | script | nothing (order) | verified | Only if you use fail2ban.
NEW | `PerSourceMaxStartups 5` and `PerSourceNetBlockSize 32:64` | opt | once | built-in | value (two lines in the sshd file of topic 1) | lab-tested (IPv4) | Without it one address can keep everybody out of SSH. Section 4.
NEW | Drop TCP packets with IP options until the first reboot (CVE-2026-98432) | opt | once | script | command (one line, section 10) | lab-tested | Asked by topic 11. Not needed after the kernel update and the reboot. Never in ufw's `before.rules`.
NEW | Private and link-local ranges closed for Xray: `IPAddressDeny=` on its unit | rec | once | built-in | file (part of 8.6) | lab-tested (topic 8 notes) | Better place than the host firewall.
NEW | No unusual answers: no `default reject`, no ping block, no fixed odd SSH port | rec | once | human | nothing | lab-tested | Plain ufw defaults look like any cloud server.
NEW | vsock SSH listener on 26.04 | opt | once | script | command: `systemctl list-sockets` | verified | Reachable from the provider's host only. `ss -tulpn` does not show it.
NEW | One generated nftables file instead of ufw | opt | once | built-in | file (section 2) | lab-tested | Same protection. Better to generate and check, less known to people.
NEW | Trial firewall that opens again by itself | opt | once | built-in | file (section 2) | lab-tested | nftables only. A second rollback inside the ruleset.

How the evidence was made: "lab-tested" without a topic number means a test for this topic in isolated network namespaces on 2026-12-22. Two namespaces, one as server and one as client, linked by a virtual cable. The code was the unchanged ufw 0.36.2 of the 24.04 image (identical on 26.04), iptables 1.8.10 (nf_tables), nft 1.0.9 and 1.1.6, fail2ban unpacked from the packages, kernel 6.18. The sandbox kernel has no IPv6, so IPv6 rules were loaded and compared but no IPv6 packet was sent.

## 1. ufw: what does it ship, what does it really do, and which checks can a tool trust?

### Takeaway

ufw 0.36.2 is the same program with the same defaults on all four releases. The defaults are right for this box. Add two rules, switch it on, and check the kernel instead of `ufw status`.

### Cited Findings

**Do it** (as root, over one shared SSH connection; the order matters, see section 9 for the rollback):

```sh
command -v ufw >/dev/null || DEBIAN_FRONTEND=noninteractive apt-get install -y ufw
ufw default deny incoming
ufw default allow outgoing
ufw allow <ssh-port>/tcp comment 'ssh'
ufw allow 443/tcp comment 'https'
ufw show added                 # lists the two rules although the firewall is still off
# arm the rollback here (section 9)
ufw --force enable
```

**Undo:** `ufw delete allow <port>/tcp` removes one rule. `ufw disable` switches it off and keeps the rules. `ufw --force reset` switches it off, makes a dated backup of each rule file and restores the shipped files (lab-tested). Removing the package stops the firewall (`ufw.prerm`, verified). A package *upgrade* does not restart it, so it opens nothing (`ufw.postinst`, `ufw.prerm`, verified).

**Versions and what is installed**

| | Ubuntu 24.04 | Ubuntu 26.04 | Debian 12 | Debian 13 |
|---|---|---|---|---|
| ufw | 0.36.2-6, installed, off | 0.36.2-9build1, installed, off | 0.36.2-1, not installed | 0.36.2-9, not installed |
| `iptables` | 1.8.10, installed, `(nf_tables)` | 1.8.11, installed, `(nf_tables)` | comes with ufw | comes with ufw |
| `nft` | 1.0.9 | 1.1.6 | 1.0.6 | 1.1.3 |
| Minimal image | none of the three (topic 21 notes) | none of the three | topic 19 | topic 19 |

Ubuntu versions verified in `var/lib/dpkg/status` of both images, Debian versions through topic 19. In Debian, `nftables` has priority `important` and `iptables` only `optional`, so a standard Debian has `nft` but not `iptables` until ufw pulls it in (verified: `dpkg/status` priorities and the Debian changelogs of both packages in the 26.04 image; not seen on a real Debian). ufw depends on `iptables`, `procps`, `ucf`, `python3` and `debconf`. [0.36.2 is still the newest upstream release](https://launchpad.net/ufw). Between 0.36.2-1 and 0.36.2-9 the Debian changelog lists only packaging, tests, man page and path changes. So everything below also holds for Debian by reading, not by test.

**Shipped defaults** (verified, byte-identical in both images)

- `/etc/default/ufw`: `IPV6=yes`, `DEFAULT_INPUT_POLICY="DROP"`, `DEFAULT_OUTPUT_POLICY="ACCEPT"`, `DEFAULT_FORWARD_POLICY="DROP"`, `DEFAULT_APPLICATION_POLICY="SKIP"`, `MANAGE_BUILTINS=no`, `IPT_SYSCTL=/etc/ufw/sysctl.conf`, `IPT_MODULES=""`.
- `/etc/ufw/ufw.conf`: `ENABLED=no`, `LOGLEVEL=low`.
- `/etc/ufw/user.rules` and `user6.rules`: only the empty chains, plus the limit chain (log 3 per minute, then `REJECT`).
- `/etc/ufw/before.rules`: loopback; `RELATED,ESTABLISHED`; `INVALID` dropped; ICMP `destination-unreachable`, `time-exceeded`, `parameter-problem`, `echo-request`; DHCP answers (UDP 67 to 68); packets not addressed to this host dropped; multicast mDNS (224.0.0.251:5353) and SSDP (239.255.255.250:1900) accepted.
- `/etc/ufw/before6.rules`: routing header type 0 dropped; the ICMPv6 errors including `packet-too-big`; echo; router and neighbour discovery with hop limit 255; multicast listener messages from `fe80::/10`; DHCPv6 answers from `fe80::/10` port 547 to port 546; multicast mDNS and SSDP.
- `/etc/ufw/after.rules`: Windows name service noise, DHCP and broadcasts go to the policy without a log line.
- `/etc/default/ufw`, `/etc/ufw/sysctl.conf` and the rsyslog and logrotate files are package configuration files. If you edit one, a later package version can ask a question about it. The rule files are handled by `ucf`.

The mDNS and SSDP lines look odd on a server. They are harmless: nothing listens there (verified listeners, section 5).

**The file round 1 missed: `/etc/ufw/sysctl.conf`** (verified)

ufw applies nine keys with `sysctl -e -q -p` at the end of every start, that means at boot, at `ufw enable` and at `ufw reload`:

| Key | Value | Kernel default |
|---|---|---|
| `net/ipv4/conf/all/accept_redirects`, `…/default/accept_redirects` | 0 | 1 |
| `net/ipv6/conf/all/accept_redirects`, `…/default/accept_redirects` | 0 | 1 |
| `net/ipv4/icmp_echo_ignore_broadcasts` | 1 | 1 |
| `net/ipv4/icmp_ignore_bogus_error_responses` | 1 | 1 |
| `net/ipv4/icmp_echo_ignore_all` | 0 | 0 |
| `net/ipv4/conf/all/log_martians`, `…/default/log_martians` | 0 | 0 |

- **Who wins at boot?** ufw. No unit file orders `ufw.service` and `systemd-sysctl.service` against each other, but in every lab boot of topics 22 and 23 `systemd-sysctl` was finished first (read from their serial logs). [ufw-framework(8)](https://manpages.ubuntu.com/manpages/resolute/man8/ufw-framework.8.html) says the same: the file overrides the system's `sysctl.conf`. Later, `sysctl --system` wins until ufw starts again.
- **What to do?** Nothing. The values are the ones a hardening file would set anyway. Only `log_martians=1` and `icmp_echo_ignore_all=1` in `/etc/sysctl.d` would be undone, and this box needs neither.
- If you must change that: set `IPT_SYSCTL=""` in `/etc/default/ufw`, so that ufw touches no sysctl. That is one more edited package file, so avoid it.
- The `all` and `default` keys do not reach the network interface that already exists (topic 22 and 23 notes: use `net.ipv4.conf.*.accept_redirects`). Topic 6 owns this.
- **Check:** `sysctl net.ipv4.conf.all.log_martians net.ipv4.conf.all.accept_redirects` prints 0 for both.

**Boot order** (verified, `ufw.service`)

`Before=network-pre.target`, `After=local-fs.target`, `RemainAfterExit=yes`, `ExecStart=/usr/lib/ufw/ufw-init start quiet`. The rules are there before the network is configured. On 26.04 the initrd can bring the link up earlier (topic 23 notes), but no service listens at that time. With `ENABLED=no` the start command ends at once with status 0. That is why `systemctl is-active ufw` says `active` with the firewall off.

**The `OpenSSH` application profile** (verified, `/etc/ufw/applications.d/openssh-server`)

It holds a title, a description and `ports=22/tcp`. It does not follow a changed port. Use the number.

**Why `ufw --force enable` does not cut the session** (lab-tested, and read in `ufw-init-functions`)

1. All accept rules are loaded first. The `DROP` policy is set last.
2. `before.rules` accepts packets of known connections.
3. A connection that was open before connection tracking started is picked up in the middle ([`nf_conntrack_tcp_loose` is on by default](https://www.kernel.org/doc/html/latest/networking/nf_conntrack-sysctl.html)). Its next packet counts as new and matches the rule for the SSH port, which has no state condition.

**Without an SSH rule** the open session also goes on, as soon as the server sends something. `ufw enable` prints a line, so that happens at once. If the client talks first, the session hangs until the server sends data. New connections time out in both cases. So only a new connection is a test.

**`ufw limit`** (lab-tested, and read in `backend_iptables.py` and [`xt_recent.c`](https://github.com/torvalds/linux/blob/v6.8/net/netfilter/xt_recent.c))

```
-A ufw-user-input -p tcp --dport 22 -m conntrack --ctstate NEW -m recent --set
-A ufw-user-input -p tcp --dport 22 -m conntrack --ctstate NEW -m recent --update --seconds 30 --hitcount 6 -j ufw-user-limit
-A ufw-user-input -p tcp --dport 22 -j ufw-user-limit-accept
```

- The IPv6 file gets the same three rules. The address is compared in full, /32 and /128. An IPv6 attacker with a normal /64 never meets the limit.
- The sixth new connection within 30 s is refused (`Connection refused`; ICMP port unreachable on the wire). It counts connections, not failed logins.
- Every refused try sets two new time stamps. After 16 s of silence the address was still refused, after 31 s it was accepted.
- Open connections are never touched. That explains the results of topics 22 and 23: ten commands over one shared connection are one connection.
- All limited ports share the list `DEFAULT`, which holds 100 addresses. When it is full, the oldest entry goes. A large scan empties it.

**Commands a tool should know** (lab-tested)

| Command | What it really does |
|---|---|
| `ufw allow …` twice | `Skipping adding existing rule`, exit 0. Safe to repeat. |
| `ufw limit 22/tcp` after `allow 22/tcp` | Replaces it. One new connection failed during the change. |
| `ufw insert 1 …` on an empty list | Fails, exit 1. `ufw prepend …` works. |
| `ufw --force enable` on a running firewall | Changes nothing, no gap. Does not repair emptied chains. |
| `ufw reload` | `disable` plus `enable`. Of 1.65 s in the test, closed ports were open for about 0.6 s and port 22 was unreachable for about 0.4 s. An open connection survived. Repairs everything. |
| `ufw reload` with one wrong line in `before.rules` | Exit 1 and a half state: policy `DROP` and your two rules are there, the rule for answers to the server's own connections is missing, `ENABLED=no`, and `ufw status` says `active`. |
| `ufw show added` | Prints the rules as commands, also while the firewall is off. `ufw status` shows none then. |
| `ufw --dry-run enable`, `disable` | **Writes `ENABLED=` to `/etc/ufw/ufw.conf`.** |
| `ufw --dry-run logging <level>` | Writes `LOGLEVEL=`. |
| `ufw --dry-run reset` | Really replaces the rule files. |
| `ufw --dry-run allow`, `delete`, `default`, `reload` | Changes no file. |

**A `before.rules` that cannot be loaded is worst at boot** (lab-tested with a rule whose kernel module is missing). `ufw-init` ends with status 1. The policy is `DROP`, your two rules work, but answers to the server's own connections are dropped. So you can log in and clients can connect to 443, but Xray reaches nothing, and DNS and apt are dead too. `ufw status` says `active`. This is why no extra rule belongs into that file.

The dry-run fault is [a known open bug](https://bugs.launchpad.net/bugs/1808727) (reported against 0.35, status Triaged). It is dangerous in one case: `ufw --dry-run enable` before the SSH rule exists. Nothing seems to happen, but the next start of `ufw-init`, which is what the boot runs, sets the policy to `DROP` without one user rule (lab-tested).

**Log levels** (verified in the code; destinations lab-tested in the topic 22 notes)

- `low` (default): blocked packets, `[UFW BLOCK]`, at most 3 per minute after a burst of 10.
- `medium`: also allowed connections (`[UFW ALLOW]`), invalid packets and all new connections (`[UFW AUDIT]`), still limited. This would write the addresses of your proxy users to disk. Do not use it.
- `high` and `full`: no limit any more.
- The lines go to the kernel journal (`journalctl -k -g 'UFW'`). On Ubuntu, rsyslog writes them to `/var/log/ufw.log`, `kern.log` and `syslog` as well. Debian without rsyslog has the journal only.

**Checks a tool can trust**

| Check | Trust it? | Why |
|---|---|---|
| `systemctl is-active ufw`, `is-enabled ufw` | no | `active` and `enabled` on an untouched server (topic 21, 22, 23 notes) |
| `ufw status`, `ufw status verbose` | no, only as a hint | Reads its own files. Exit status is always 0. |
| `grep ENABLED /etc/ufw/ufw.conf` | for the next boot only | Says nothing about the kernel. |
| `iptables -S INPUT`, `iptables -S ufw-user-input` and the `ip6tables` twins | yes | The kernel's own answer. |
| A new connection from outside | yes, the final proof | Also covers the provider's firewall. |

This check needs root, changes nothing, prints `OK` and ends with 0 when the setup is as intended (lab-tested with nine wrong states: off, policy changed, chain emptied, port too many, `limit` instead of `allow`, flushed, rolled back, IPv6 rules missing, failed reload):

```sh
#!/bin/sh
ssh_port='<ssh-port>'; bad=0
say() { echo "NOT OK: $1"; bad=1; }
grep -qx 'ENABLED=yes' /etc/ufw/ufw.conf || say 'not enabled for the next boot'
for pair in iptables:ufw ip6tables:ufw6; do
  t=${pair%%:*}; c=${pair##*:}
  $t -S INPUT 2>/dev/null | grep -qx -- '-P INPUT DROP' || say "$t: INPUT policy is not DROP"
  $t -S "$c-before-input" 2>/dev/null | grep -q 'RELATED,ESTABLISHED -j ACCEPT' || say "$t: answers to own connections not accepted"
  want=$(printf '%s\n' "-A $c-user-input -p tcp -m tcp --dport $ssh_port -j ACCEPT" "-A $c-user-input -p tcp -m tcp --dport 443 -j ACCEPT" | sort)
  have=$($t -S "$c-user-input" 2>/dev/null | grep '^-A' | sort)
  [ "$have" = "$want" ] || say "$t: open ports differ: ${have:-none}"
done
[ $bad = 0 ] && echo OK
exit $bad
```

iptables 1.8.10 (24.04) and 1.8.11 (26.04) print the rules in the same words (lab-tested). On a server without any IPv6 in the kernel, the last IPv6 test reports missing rules. That is right: ufw skips them there. Leave out `ip6tables:ufw6` in that case.

### Inferences

- ufw is enough for this box. Its weak points (status, dry run, reload) matter to a tool, not to security.
- On an open, empty server the gap during `ufw reload` exposes nothing: only sshd and Xray listen. It would matter with a service that relies on the firewall alone. So never let one do that; bind it to 127.0.0.1.
- A firewall turns connection tracking on. On a server with 1 GB the kernel's default table has about 7,700 entries (memory divided by 16384 and by 8, [`nf_conntrack_core.c`](https://github.com/torvalds/linux/blob/v6.8/net/netfilter/nf_conntrack_core.c)), and 65,536 above 1 GB. A proxied connection needs two entries. When the table is full, new connections are dropped. That is the real reason for round 1's item 6.3 on 1 GB servers.

### Gaps

- Nothing was run on Debian. The IPv6 half of the check was tested with rules loaded by hand.
- The times for `ufw reload` are from fast hardware. Topic 22 and 23 measured 17 to 21 s for `ufw --force enable` under emulation.

## 2. nftables only: what is the minimal complete file, and is it better than ufw?

### Takeaway

One file, loaded in one step, checked before it is loaded. For a program that generates configuration it is the cleaner tool. For the person who logs in later, ufw is the better-known one. The protection is the same.

### Cited Findings

**The file** (`/etc/nftables.conf`, owner root, mode 0644). It passes `nft -c -f`, loads twice in a row and leaves foreign tables alone, with nft 1.0.9 and nft 1.1.6 (lab-tested):

```nft
#!/usr/sbin/nft -f
# Owns only "table inet host". Create, delete, create again: replaces the table in one step.
table inet host
delete table inet host
table inet host {
	chain input {
		type filter hook input priority filter; policy drop;
		iifname "lo" accept
		ct state vmap { established : accept, related : accept, invalid : drop }

		# ICMP: errors (path MTU) and ping
		icmp type { destination-unreachable, time-exceeded, parameter-problem, echo-request } accept

		# ICMPv6: errors, ping, neighbour discovery, multicast listener messages
		icmpv6 type { destination-unreachable, packet-too-big, time-exceeded, parameter-problem, echo-request, echo-reply } accept
		icmpv6 type { nd-router-solicit, nd-router-advert, nd-neighbor-solicit, nd-neighbor-advert } ip6 hoplimit 255 accept
		icmpv6 type { mld-listener-query, mld-listener-report, mld-listener-done, mld2-listener-report } ip6 saddr fe80::/10 accept

		# TCP packets with IP options: never normal, the way in for CVE-2026-98432 (section 10)
		ip protocol tcp ip hdrlength > 5 drop

		# answers to DHCP and DHCPv6 requests
		udp sport 67 udp dport 68 accept
		ip6 saddr fe80::/10 udp sport 547 udp dport 546 accept

		tcp dport { <ssh-port>, 443 } accept
	}
	chain forward {
		type filter hook forward priority filter; policy drop;
	}
}
```

Why each line is there:

- Neighbour discovery, router discovery and the multicast listener messages must be accepted by name. The kernel marks them as *untracked*, so the `ct state` line never covers them (verified, [`nf_conntrack_proto_icmpv6.c`](https://github.com/torvalds/linux/blob/v6.8/net/netfilter/nf_conntrack_proto_icmpv6.c)). Without them IPv6 stops when the neighbour entry expires.
- `packet-too-big` and `destination-unreachable` keep path MTU discovery alive.
- The list of types follows ufw's `before6.rules`, whose comments name sections 4.4.1 and 4.4.2 of [RFC 4890](https://www.rfc-editor.org/rfc/rfc4890) as the source (verified in the file; the RFC itself was not read again).
- DHCPv6: see the correction above. For DHCP over IPv4 systemd-networkd uses a raw socket for the first request, which the firewall does not see, and a normal socket for the renewal ([`dhcp-network.c`](https://github.com/systemd/systemd/blob/v255/src/libsystemd-network/dhcp-network.c)). The rule is only a safety line.
- The line on IP options is optional. It costs nothing here (section 10).
- No output chain: outbound stays open.

**Optional SSH limit.** Not recommended, see section 4. If you want one, put the sets into the table and the two rules in front of the accept line (lab-tested: 20 connections pass, the 21st is refused with a reset, 4 s later one more passes, open connections go on during the block and during a reload):

```nft
	set ssh4 { type ipv4_addr; size 65535; flags dynamic,timeout; timeout 2m; }
	set ssh6 { type ipv6_addr; size 65535; flags dynamic,timeout; timeout 2m; }
	# in chain input:
	tcp dport <ssh-port> ct state new add @ssh4 { ip saddr limit rate over 20/minute burst 20 packets } reject with tcp reset
	tcp dport <ssh-port> ct state new add @ssh6 { ip6 saddr & ffff:ffff:ffff:ffff:: limit rate over 20/minute burst 20 packets } reject with tcp reset
```

Always write the `burst`. Without it the kernel takes 5. The mask counts a whole IPv6 /64 as one source.

**Do it:**

```sh
DEBIAN_FRONTEND=noninteractive apt-get install -y nftables    # minimal images only
nft -c -f /root/nftables.conf.new                             # real check by the kernel, changes nothing
cp -a /etc/nftables.conf /etc/nftables.conf.before
install -m 0644 /root/nftables.conf.new /etc/nftables.conf
# arm the rollback (section 9) with: /usr/sbin/nft delete table inet host
nft -f /etc/nftables.conf
# test with a NEW ssh connection, then disarm the rollback, then make it permanent:
systemctl enable --now nftables.service
```

Enable the service last. If you enable it before the test, the rollback deletes the table, but the next boot loads it again.

- **Later changes:** `nft -c -f <file>` and `systemctl reload nftables`. A reload replaces the table in one step. A file with an error is refused as a whole and the old rules stay (lab-tested).
- **Never `systemctl restart nftables`.** Its stop command is `nft flush ruleset`. That empties fail2ban's table as well and leaves a moment without rules (verified, `nftables.service`).
- The shipped `/etc/nftables.conf` starts with `flush ruleset` and has three chains that accept everything (verified, both images). `nftables.service` is off by default and starts before the network (`Before=network-pre.target`).
- **Check** (lab-tested: same text after a reload, different after one added rule):

```sh
systemctl is-enabled nftables                                   # enabled
nft list chain inet host input | grep -c 'policy drop'          # 1
nft -s list chain inet host input | sha256sum                   # same as the value noted after the setup
```

- **Undo:** `systemctl disable nftables; nft delete table inet host; mv /etc/nftables.conf.before /etc/nftables.conf`.

**A trial firewall that opens again by itself** (lab-tested: port closed at 0 s, open again after the 8 s used in the test). The chain accepts by default and drops only while a set holds an entry:

```nft
	set armed { type inet_proto; flags timeout; elements = { tcp timeout 5m, udp timeout 5m }; }
	# in chain input: "policy accept" instead of "policy drop", and as the last line:
	meta l4proto @armed drop
```

If the test connection works, load the final file with `policy drop`. If not, wait five minutes. No timer, no process, nothing to disarm.

**Comparison for a tool that generates the configuration**

| | ufw | One nftables file |
|---|---|---|
| Already there | standard Ubuntu | standard Ubuntu; standard Debian by package priority (not seen live) |
| Apply | several commands | one file, one step |
| Gap during a change of rules | `allow`: none. `reload`: about 0.6 s | none |
| A failed change | half state, `ENABLED=no` | old rules stay |
| Trial without effect | broken (`--dry-run`) | `nft -c -f` |
| Current state | needs the check in section 1 | `nft list` is the kernel's state |
| Leftovers of earlier runs | stay until you delete them | impossible, the file is the whole state |
| ICMPv6 and DHCPv6 rules | shipped and maintained | yours to maintain |
| Side effects | nine sysctl keys, Python, up to four copies of each log line | none |
| Known to the admin | yes, every guide uses it | less |

**Why never both.** Every rule set on the input hook is asked, and one `drop` is final. So a port that one of them allows can still be closed by the other. And the two destroy each other: starting `nftables.service` with the shipped file wipes ufw (lab-tested, topic 22 notes).

### Inferences

- Take ufw as the default. The gain of the file is comfort for the tool, not security. If the tool ever supports minimal images or must change rules often, the file is worth it.
- With the file, a user who later runs `ufw enable` gets two firewalls. Say so in a comment at the top of the file.

### Gaps

- The IPv6 lines were only loaded, not tested with traffic. nft 1.0.6 (Debian 12) and 1.1.3 (Debian 13) were not run. The syntax is older than both (own knowledge).
- The nftables wiki was not read. The sources are the packages, the kernel and tests.

## 3. Brute force: is fail2ban still worth installing, which log lines does it match, and does an open connection survive a ban?

### Takeaway

No, not as protection. With key-only login there is no password to guess, and fail2ban does not see the attacks that would matter. It can make the logs shorter. On a box that nobody watches, one more root service that can break in silence is not worth that. If you install it, use the jail below.

An open shared SSH connection does **not** survive a ban with the shipped action. It freezes and goes on after the unban. With `ct state new` in the rule it survives.

### Cited Findings

**Evidence for a ban tool**

- Attack volume is real. A study of [four years of sshd logs from more than 500 servers](https://www.usenix.org/conference/nsdi24/presentation/singh-sachin) counted [about 427 million attempts from about 840,000 addresses](https://par.nsf.gov/servlets/purl/10545508). A week of APNIC's honeynet in September 2026 had [121 million SSH and Telnet events](https://blog.apnic.net/2026/10/26/one-week-on-the-apnic-honeynet-99000-ip-addresses-and-173-million-events/).
- OpenSSH's own penalties hardly slow down name guessing. A login as an unknown user costs one second (topic 1 notes). In the 26.04 test fail2ban was the layer that reacted (topic 23 notes).

**Evidence against it**

- A valid key cannot be guessed. The attempts cost log lines and a little CPU, nothing else (own knowledge; CPU not measured).
- The same study says that this kind of blocking covers [66.1% of the brute-force attacks](https://www.usenix.org/conference/nsdi24/presentation/singh-sachin), and that the fail2ban-like threshold blocked [two legitimate users](https://par.nsf.gov/servlets/purl/10545508). Slow attempts and attempts from many addresses pass. Whoever has read the jail file (5 failures in 10 minutes) stays below it.
- **It does not see regreSSHion-type attacks** (CVE-2024-6387: open a connection, do not log in, let it time out, repeat about [10,000 times](https://isc.sans.edu/diary/31046)).
  - On 24.04 the fix removes the log line itself. The text `Timeout before authentication` is not in the `sshd` binary (verified: `debian/patches/CVE-2024-6387.patch`, binary in the image).
  - On 26.04 and Debian 13 sshd logs `Timeout before authentication for connection from …`. The packaged filter does not match it in any mode. Upstream 1.1.1 does, in `aggressive` mode (tested with `fail2ban-regex`).
  - What does help: updates, `LoginGraceTime`, `MaxStartups`, and on OpenSSH 9.8+ `PerSourcePenalties` with `grace-exceeded:10` and `crash:90` (verified, `servconf.c`).
- It has a history of failing without a sign (table below).
- It runs as root and reads text that attackers write. The known hole of that kind, CVE-2021-32749, was in a mail action that this setup does not use (own knowledge).
- On Ubuntu it is in `universe`. Security fixes for that part are promised only with Ubuntu Pro (round 1, checklist 2.10; topic 3).
- It can lock out the admin and the tool. sshd penalties last seconds, a ban lasts an hour or more.
- It bans single IPv6 addresses (lab-tested: the set held `2001:db8::7`, no range). An attacker with a /64 has more than enough of them.

**State per release**

| | Debian 12 | Ubuntu 24.04 | Debian 13 | Ubuntu 26.04 |
|---|---|---|---|---|
| Version | 1.0.2-2 | 1.0.2-3ubuntu0.1 | 1.1.0-8 | 1.1.0-9 |
| Shipped backend | `auto`, reads the missing `/var/log/auth.log`; fails (bug #1037437) | `systemd` for **all** jails | `systemd` for `[sshd]` only | same as Debian 13 |
| Shipped ban action | `iptables-multiport`; needs `iptables`, which a standard install has only with ufw | `nftables` | `nftables` | `nftables` |
| Process names in the filter | `sshd` | `sshd` | `sshd` and `sshd-session` | same as Debian 13 |
| OpenSSH logs as | `sshd` (9.2) | `sshd` (9.6) | `sshd-session` (10.0) | `sshd-session` (10.2) |
| Python | no problem known (own knowledge) | 3.12: the first build 1.0.2-3 crashed (LP #2055114), fixed in 1.0.2-3ubuntu0.1 | old `distutils` calls removed in 1.1.0-8 (#1104790) | 3.14: starts and bans (topic 23 notes) |

Verified in the packages and their Debian changelogs. For Debian 12 from the changelog of 1.0.2-3, which lists what 1.0.2-2 lacks. Upstream 1.1.1 (15 August 2026) is in none of the four.

**`sshd-session` or `sshd-auth`?** Since 9.8 a session process writes the lines. From 10.0 a third program, `sshd-auth`, does the login. No fail2ban version matches a line tagged `sshd-auth`, and none has to: `sshd-auth` sends its messages to `sshd-session`, which writes them with `[preauth]` at the end (verified, [`sshd-auth.c`](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/sshd-auth.c) and [`monitor.c`](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/monitor.c), tags V_10_0_P2 and V_10_2_P1). The real log of topic 23 has 2,439 sshd lines and none of them is tagged `sshd-auth`. The hand-made line of the image inspection does not occur in practice.

**Which lines count as a failure** (`fail2ban-regex` with the filter of each package, real failures only)

| Log line | 24.04 (1.0.2) normal / aggressive | 26.04, Debian 13 (1.1.0) normal / aggressive | 1.1.1 aggressive |
|---|---|---|---|
| `Invalid user <name> from <ip>` | yes / yes | yes / yes | yes |
| `User root from <ip> not allowed because not listed in AllowUsers` | yes / yes | yes / yes | yes |
| `Connection closed by authenticating user root <ip> … [preauth]` | no / yes | no / yes | yes |
| `Connection closed by <ip> … [preauth]` (port scan, `ssh-keyscan`, uptime monitor) | no / yes | no / yes | yes |
| `Failed publickey for <admin> from <ip>` (your own wrong key) | no / no | no / no | no |
| `Unable to negotiate with <ip>` | no / yes | no / yes | yes |
| Login grace timeout | not logged | no / no | yes |
| `drop connection … penalty: …`, `… MaxStartups` | no / no | no / no | no |

Leave the mode at `normal`. In `aggressive` an uptime monitor or the tool's own port check can earn a ban.

**What happens to an open connection when its address is banned?** (lab-tested; this settles the open question of topics 22 and 23)

| Rule in the kernel | Open connection | New connection to SSH | 443 |
|---|---|---|---|
| Shipped action: `tcp dport 22 ip saddr @addr-set-sshd reject` | **freezes**; TCP stays up, sending times out; goes on after the unban | refused | works |
| With `ct state new` in front | works | refused | works |
| `reject with tcp reset` instead | dies at once | refused | works |
| `drop` instead | freezes | times out | works |

The shipped rule has no connection-state condition, so every packet to the port hits it. fail2ban's table has priority -1 and is asked before ufw's `ESTABLISHED` rule.

**The jail, if you want it** (`/etc/fail2ban/jail.d/90-jerry.local`, root, 0644). `<port>` in the `banaction` line is fail2ban's own tag; leave it as it is. `<ssh-port>` is yours to fill in.

```ini
[DEFAULT]
ignoreip = 127.0.0.1/8 ::1
bantime  = 1h
findtime = 10m
maxretry = 5

[sshd]
enabled   = true
backend   = systemd
port      = <ssh-port>
banaction = nftables[type=custom, rule_match-custom="ct state new tcp dport \{ $(echo '<port>' | sed s/:/-/g) \}"]
```

```sh
DEBIAN_FRONTEND=noninteractive apt-get install -y fail2ban nftables python3-systemd
fail2ban-client -t && systemctl restart fail2ban
```

- Lab-tested in a namespace with a made-up log file instead of the journal: 24.04's 1.0.2-3ubuntu0.1 (from `sshd` lines) and 26.04's 1.1.0-9 (from `sshd-session` lines) both banned an IPv4 and an IPv6 address. Both made the rule `ct state new tcp dport { 22, 2222 } ip saddr @addr-set-sshd reject …` and its IPv6 twin (two ports in this test).
- The condition only spares connections if connection tracking was on before. With ufw it is.
- **Order:** install it last. It starts with the package's defaults at once, and it reads the last ten minutes of the journal.
- **Check:** `fail2ban-client status sshd` must have a line `Journal matches:` with `_COMM=sshd` (24.04: `_SYSTEMD_UNIT=sshd.service + _COMM=sshd`, where the second half does the work; 26.04 and Debian 13: `_SYSTEMD_UNIT=ssh.service + _COMM=sshd`). A line `File list:` instead means that the backend is wrong. `command -v nft` must print a path. `fail2ban-client -t` is not enough. It only reads the files (verified, `fail2bancmdline.py`), so a jail with the wrong backend passes. The table `inet f2b-table` appears with the first ban (topic 23 notes).
- **Undo:** `fail2ban-client unban <ip>` for one address, `apt-get purge fail2ban` for all.
- If the configuration is broken, the service stays down. The unit restarts it on failure, but not after exit status 255 (verified, `fail2ban.service`).

**The other settings** (verified in `jail.conf` and the code)

- `bantime.increment`: off by default. When on, each new ban of an address doubles the time (`bantime * 2^count`).
- `dbpurgeage` (default one day) limits how long earlier bans are remembered. For `increment` to matter, set it higher. For a throwaway box leave both alone.
- `ignoreip`: loopback only. `ignoreself = true` is the default and covers the server's own addresses. A home address changes and then protects a stranger.
- Recidive: needs `backend = auto` on 24.04 (topic 22 notes). It bans on all ports, so it can also cut your own proxy access. Skip it.
- Issue [3929](https://github.com/fail2ban/fail2ban/issues/3929) (no more bans after the journal rotates) is reported for `systemd[journalfiles=…]`, not for the plain `systemd` backend. Fixed in 1.1.1.

**sshguard.** 2.4.2-1 on 24.04, 2.5.1-2 on 26.04. A small C program with almost no settings. Its rule is `ip saddr @attackers drop` on **all** ports, without a state condition (verified, package files). So a false alarm cuts the proxy as well, and an open session freezes. Not for this box.

**CrowdSec.** The archives hold 1.4.6 on both Ubuntu releases. Upstream is at [1.8.3 of 7 December 2026](https://github.com/crowdsecurity/crowdsec/releases), with fixes for two WAF bypasses and a possible authentication bypass. Its own documentation warns against the old package (round 1, F25). It needs a foreign repository and sends data about attacks to the vendor. Overkill here.

### Inferences

- 427 million attempts on 500 servers in four years are about 600 per server and day. That is a few hundred kilobytes of log, not a load problem. The journal's size limit (topic 4) deals with it.
- One rule for all four releases, "no brute-force tool", is simpler and more honest than one rule per release.
- A tool that offers fail2ban as an option should write the `ct state new` line. Otherwise its own failed test logins can freeze its own connection.

### Gaps

- The jail above was run with both Ubuntu packages, but only in a namespace and with a log file, not on a full system with the journal.
- CPU load of attacks with and without fail2ban was not measured.

## 4. Rate limits without extra software: what is there, and what does an automation client trip?

### Takeaway

Set none on the firewall. sshd has its own limits, and one of them is worth a line in its file: `PerSourceMaxStartups`. A tool that keeps one shared connection open meets none of them.

### Cited Findings

| Mechanism | What it counts | Limit | What the client sees | Does one shared connection avoid it? |
|---|---|---|---|---|
| `ufw limit` (off by default) | new connections per address | the 6th in 30 s | `Connection refused` | yes |
| nftables limit (section 2) | new connections per address or /64 | what you write; `burst` counts first | refusal or silence | yes |
| `PerSourcePenalties` (Debian 13, 26.04) | connections that end without a login: 1 s; wrong key: 5 s | more than 15 s outstanding | closed right after connecting | yes, successful logins cost nothing |
| `MaxStartups 10:30:100` | unfinished logins of **all** clients together | from 10 on, 30% of new ones are dropped, all at 100 | closed right after connecting | yes |
| `PerSourceMaxStartups` | unfinished logins per address | `none` by default | closed right after connecting | yes |
| `LoginGraceTime 120` | seconds without a finished login | 120 | closed | yes |
| `MaxSessions 10` | commands at the same time inside one connection | the 11th | session refused | no, this is the limit of sharing |
| fail2ban (if installed) | failed logins per address | 5 in 10 min | refused; open sessions freeze (section 3) | no |

Sources: `servconf.c` at tags V_9_2_P1, V_9_6_P1, V_10_0_P2 and V_10_2_P1 (defaults), topic 1 notes (penalties), tests above. Topic 23 measured: of 20 parallel logins 15 worked, and commands through one shared connection always worked.

**Without sharing**, a tool that sends ten short commands in a row trips `ufw limit` at the sixth. It does not trip the penalties, because each login succeeds. Started in parallel, more than ten of them meet `MaxStartups`.

**Rules for the tool**

1. One shared connection for all commands (`ControlMaster`, topics 14 and 15). Ten commands at the same time at most.
2. Test logins that are meant to fail: two in a row at most, then a pause (topic 1).
3. Test logins that must be new connections (`-o ControlMaster=no -o ControlPath=none`): fewer than six in 30 s, together with everything else.
4. A time limit on every call: `ConnectTimeout`, `ServerAliveInterval` and `ServerAliveCountMax` (values: topics 14 and 15), and an own limit around the process. A ban or a missing rule does not give an error. It gives silence.
5. After a refusal stop for 60 s. Fast retries make a `ufw limit` block longer.

**One address can block the SSH login for everybody** (lab-tested with the sshd of both images, one attacker address, one admin address, connections that never log in)

| Setting | 24.04 (9.6p1) | 26.04 (10.2p1) |
|---|---|---|
| Defaults: attacker holds | 70 unfinished logins | 71 |
| Defaults: the admin's 10 new connections | 2 got through | 1 got through |
| `PerSourceMaxStartups 5`: attacker holds | 5 | 5 |
| `PerSourceMaxStartups 5`: the admin's 10 new connections | 10 got through | 10 got through |
| Defaults, after the login time limit has run out | the attacker can start again at once | the attacker is refused (penalty) |

- The attacker needs no key, no name and no speed. Each connection lives for `LoginGraceTime` (120 s by default, up to 4 s more on 9.8 and later, `sshd-session.c`).
- The answer is two lines in the sshd file of topic 1. Both releases accept them (`sshd -t`), and both keywords are in the source of 9.2 and 10.0:

```
PerSourceMaxStartups 5
PerSourceNetBlockSize 32:64
```

- The second line counts an IPv6 /64 as one source. The default `32:128` counts every single IPv6 address. It also applies to the penalties (verified, `srclimit.c`; not tested with IPv6).
- Proxy traffic on 443 is not affected by any of this, and an open shared connection goes on.
- **Check:** `sshd -T | grep -i persource`. **Undo:** remove the lines, `systemctl reload ssh`.

### Inferences

- A firewall limit protects nothing here: key-only login does not care how often somebody tries. The attacker who knows the number stays below it.
- `PerSourceMaxStartups 5` is the only limit in this topic that still helps when the attacker knows it: he then needs more addresses. By the numbers of `MaxStartups 10:30:100`, two addresses reach the point where 30% of new logins are dropped, and twenty are needed to close the door. It protects the admin's access, not the proxy. The provider's console works in any case. So: nice to have. It costs the tool nothing as long as it opens at most five new connections at the same time.

### Gaps

- How long a client really hangs on a real network was not measured.

## 5. The listening-port audit: what should be there, and what has to go?

### Takeaway

On both Ubuntu images only sshd is reachable from outside. After the install Xray joins it. Everything else is on loopback. Nothing has to be removed. On a provider's own image, look before you trust that.

### Cited Findings

**Command** (read-only, root for the process names):

```sh
ss -H -tulpn                                # TCP and UDP
systemctl list-sockets --no-pager           # also shows unix and vsock listeners of systemd
ss -M -H -l -n                              # ports that speak Multipath TCP: must print nothing
```

The third line comes from topic 11: `ss -ltn` does not show whether a port accepts Multipath TCP, and the known exploit for CVE-2026-98432 used such ports.

**Expected on a fresh image** (lab-tested, topic 22 and 23 notes)

| Listener | 24.04 | 26.04 | Reachable from outside? |
|---|---|---|---|
| TCP 22 on `0.0.0.0` and `[::]`, owners `systemd` and `sshd` | yes | yes | yes |
| `127.0.0.53:53`, `127.0.0.54:53` (systemd-resolved) | yes | yes | no |
| UDP 68 on the server's address (DHCP client) | yes | yes | firewall: only answers from port 67 |
| `127.0.0.1:323`, `[::1]:323` UDP (chrony) | no | yes | no |
| vsock port 22 and a unix socket (systemd-ssh-generator) | no | if the VM has a vsock device | only from the provider's host |
| After the install: `*:443`, owner `xray`, one socket for both families (topic 8 notes) | yes | yes | yes |

**Done means:** every line is either on `127.0.0.0/8` or `[::1]`, or is `sshd`/`systemd` on the SSH port, `xray` on 443, or the DHCP client on UDP 68 or 546.

**The vsock listener on 26.04** (verified, [systemd-ssh-generator(8)](https://manpages.ubuntu.com/manpages/resolute/man8/systemd-ssh-generator.8.html)). vsock is a direct line between the virtual machine and its host. It is not IP, so ufw does not see it, and nobody on the internet can reach it. The provider controls the disk and the console anyway, so it adds no new power. `ss -l --vsock` or `systemctl list-sockets` shows it. To switch it off: kernel option `systemd.ssh_auto=no`. Not worth it.

**What to remove**

- Ubuntu 24.04 and 26.04 images: nothing. rpcbind, avahi, cups and an MTA are not installed (verified, `dpkg/status`).
- Debian or a provider's image: `rpcbind` (port 111), `exim4` if it is not on loopback, `avahi-daemon`, `cups` (own knowledge). `systemctl disable --now <unit>` and then `apt-get purge -y <package>`. Provider agents belong to topic 12.
- LLMNR (UDP and TCP 5355): off on Ubuntu 24.04, 26.04 and Debian 13. On Debian 12 with systemd-resolved, check for port 5355.

**When to run it:** after the Xray install, and after a release upgrade. A daily timer is overkill on this box: with default deny a new listener is not reachable anyway.

### Inferences

- The firewall is the second line here. On a fresh Ubuntu image it closes nothing that is open. Its worth is in what comes later: a panel, a test service, a package that starts a daemon. For a box that is set up once and forgotten that is exactly the right job, and it costs nothing.

### Gaps

- Debian's fresh listeners were not seen. Topic 19.
- Whether a given provider attaches a vsock device needs a look on a real server.

## 6. Outbound: should SMTP, private ranges and the metadata address be blocked at the host firewall?

### Takeaway

Leave outbound open on the host firewall. Close the private ranges on Xray's own unit. Block port 25 if you want one cheap line against spam.

### Cited Findings

| Target | Host firewall | Xray unit or Xray rules |
|---|---|---|
| TCP 25 | `ufw reject out 25/tcp comment 'no smtp'`: refused at once, 465 and 587 still open (lab-tested, IPv4) | a routing rule works too (topic 8) |
| Private ranges, 169.254.0.0/16 | **breaks cloud-init** at the next boot if it covers the whole box | `IPAddressDeny=` on the unit: hits only Xray (lab-tested, topic 8 notes) |

- **Who needs 169.254.169.254?** cloud-init asks it on Akamai, Azure, CloudCIX, DigitalOcean, EC2, Exoscale, Hetzner, NWCS, OpenStack, Oracle, UpCloud and Vultr. Scaleway uses 169.254.42.42, Alibaba 100.100.100.200, Azure also 168.63.129.16 (verified, `cloudinit/sources/` in the 26.04 image). On AWS and Google the DNS server or the clock is a link-local address too (own knowledge).
- **Why it matters.** Whoever has a client link can send requests from your server. The metadata address can hold the provider's user data, on some providers with a password or key in it (own knowledge). Xray v26.11.9 already refuses private ranges for VLESS inbounds by itself (topic 8 notes). The unit setting is a second wall behind it.
- **The setting** (topic 8 owns the unit): `IPAddressDeny=10.0.0.0/8 172.16.0.0/12 192.168.0.0/16 169.254.0.0/16`. Never add `127.0.0.0/8`: Xray looks up the target name through 127.0.0.53. First look at `/etc/resolv.conf`: a resolver in one of these ranges must stay reachable.
- **A firewall rule for one user only** also works: root still reached the metadata address, the test user was refused at once (lab-tested). nftables: `meta skuid <uid> ip daddr { 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16, 169.254.0.0/16 } reject` in an output chain. With ufw this means editing `before.rules`, because the `ufw` command has no owner option. The unit setting is the better place: it sits in one file with Xray and disappears with it.
- **Check:** `systemctl show xray -p IPAddressDeny` lists the ranges. `iptables -S ufw-user-output` shows `--dport 25 -j REJECT --reject-with tcp-reset`.
- **Undo:** `ufw delete reject out 25/tcp`.
- **`reject`, not `deny`.** Round 1's `ufw deny out 25/tcp` works too, but a program that tries port 25 then waits for its timeout (lab-tested).
- **What port 25 breaks:** only mail that the server itself sends straight to other mail servers. Ports 465 and 587 go on working. Many providers block 25 anyway (own knowledge, topic 13).

### Inferences

- `ufw default deny outgoing` with a list of allowed ports makes no sense for a proxy. Its users need every port.

### Gaps

- `IPAddressDeny=` with IPv6 ranges (`fc00::/7`, `fe80::/10`) was not tested (topic 8 notes).

## 7. What does a scanner see, and is drop or reject better?

### Takeaway

Use ufw's default, `deny` (drop). It looks like any cloud server behind a security group. `reject` would mark the box as one with a hand-made firewall and gains nothing.

### Cited Findings

Seen from a second network namespace (lab-tested):

| Probe | No firewall | `deny incoming` (default) | `default reject incoming` | `ufw limit` reached |
|---|---|---|---|---|
| Open port | SYN-ACK | SYN-ACK | SYN-ACK | ICMP type 3 code 3 |
| Closed TCP port | TCP reset | silence | ICMP type 3 code 3 | – |
| Closed UDP port | ICMP type 3 code 3 | silence | ICMP type 3 code 3 | – |
| 443 allowed, Xray not running | TCP reset | TCP reset | TCP reset | – |
| Ping | answer | answer | answer | answer |

- A server without a firewall refuses TCP with a reset. An ICMP "port unreachable" as the answer to a TCP probe comes from a firewall rule.
- fail2ban's ban also answers with ICMP port unreachable. Whoever makes five failed logins sees that a ban tool runs. sshd's own penalty closes the connection with a short text (topic 1 notes).
- Blocking ping hides nothing while 443 answers, and it breaks simple uptime checks.

**What is the same on every server that the tool sets up?** Ports 22 and 443 open, the rest silent, ping answered. That is a very common picture. Topic 24 comes to the same result from the other side: closed ports barely stand out, the SSH algorithm list does. Rule comments and file names are not visible from outside.

### Inferences

- An unusual fixed SSH port (the same on all servers) would be a real mark. Port 22 is not one. If the port moves, let the user choose it.
- Real web sites often also answer on TCP 80 and UDP 443. This box does not. That is a question of the REALITY disguise (topics 8 and 24), not of the firewall.
- Drop costs an honest client a few seconds of waiting when it hits a closed port. Nobody does that here.

### Gaps

- No real scan from the internet was made.

## 8. Docker

### Takeaway

Not planned, so nothing to do. If Docker is ever installed, its published ports are open to the world although `ufw status` looks fine.

### Cited Findings

- Docker's documentation: container traffic "gets diverted before it goes through the ufw firewall settings" ([Docker, packet filtering and firewalls](https://docs.docker.com/engine/network/packet-filtering-firewalls/), read in round 1, not read again).
- Reason: Docker rewrites the target address early, and the packet then takes the forward path. ufw's rules for open ports sit in the input path (own knowledge).
- Way out: publish on loopback only, `-p 127.0.0.1:<port>:<port>`.
- **Check:** `nft list tables` shows more than `ip filter`, `ip6 filter` and, with fail2ban, `inet f2b-table`.

### Inferences

- One more reason to run Xray as a plain service on this box.

### Gaps

- None that matter here.

## 9. In which order, and with which rollback, can the firewall be switched on over SSH?

### Takeaway

Allow, arm, enable, test with a new connection, disarm, check. The rollback is one `systemd-run` line with a fixed time.

### Cited Findings

**Order**

1. The provider's console works (topic 1, topic 12). It is the only way in after a real lockout.
2. Key login works and the final SSH port is set. Then the port appears in one place only.
3. Pre-flight: `nft list ruleset` prints nothing. If it prints rules, stop and show them.
4. If the provider has a firewall: SSH port and 443/tcp are open there too.
5. Rules while the firewall is off (section 1). `ufw show added` must list the SSH port.
6. Arm the rollback:

   ```sh
   systemctl stop fw-rollback.timer 2>/dev/null; systemctl reset-failed fw-rollback.service 2>/dev/null
   systemd-run --unit=fw-rollback \
     --on-calendar="$(date -u -d '+5 min' '+%Y-%m-%d %H:%M:%S UTC')" \
     --timer-property=AccuracySec=1s /usr/sbin/ufw disable
   ```

   Go on only if the exit status is 0. The `date` line gives the same format with GNU `date` of 24.04 and with the Rust `date` of 26.04 (both run from the images).
7. `ufw --force enable`.
8. Test from the laptop with a new connection: `ssh -o ControlMaster=no -o ControlPath=none -o ConnectTimeout=10 <alias> true`. Three tries at most, well inside the five minutes.
9. It worked: `systemctl stop fw-rollback.timer` over the shared connection. It failed: wait until the time is over, plus some seconds. Then the firewall is off.
10. Run the check of section 1. Then probe one closed port from the laptop, for example 8080: it must time out. A refusal means that no firewall is active. Silence alone is no proof for the host firewall, because a provider's firewall is silent too. So do both.
11. Reboot at the end of the setup, then check again.
12. fail2ban, if wanted, comes after all that. A later port change opens the new port first and closes the old one last (round 1, F26).

**Rollback patterns**

| Pattern | There on a fresh server? | Works without a terminal? | Result when it fires | Verdict |
|---|---|---|---|---|
| `systemd-run --on-calendar=…` | yes, all releases | yes (lab-tested, topic 22 notes) | runs your command | use this |
| `systemd-run --on-active=5m …` | yes | yes | same, but each `daemon-reload` restarts the countdown | no |
| `at now + 5 minutes` | no, not installed (verified, both images) | yes | runs your command | no |
| `iptables-apply` | with `iptables` | no: it asks a question and waits 10 s for a key (verified, `/usr/sbin/iptables-apply`) | restores the old rules of one address family, does not know ufw | no |
| nftables set with a timeout | nftables file only | yes (lab-tested) | the drop rule stops matching | good second net for section 2 |

**What the tool must know about the rollback**

- `ufw disable` also writes `ENABLED=no`. After it fired, the server has no firewall, today and after every boot. The tool must report a failure, not "done".
- A transient timer is gone after a reboot. Never reboot while it is armed.
- `Unit fw-rollback.timer was already loaded` means an old one is still armed. Stop it first.
- **Check that it is disarmed:** `systemctl is-active fw-rollback.timer` prints `inactive`.
- For the nftables file the command is `/usr/sbin/nft delete table inet host`.

**Beside a provider firewall:** configure the host as if the other one did not exist. If the check of section 1 says `OK` and the probe from outside fails, the provider's firewall is the first suspect.

### Inferences

- "Firewall off" is a safe state to fall back to on this box, because only sshd listens at that point. That is why the firewall step is less risky than the sshd step. An attacker who knows the script gains nothing from the five minutes.

### Gaps

- The rollback for ufw was armed and cancelled in topics 22 and 23, but it never fired there for ufw. `ufw disable` by itself works (lab-tested).

## 10. Should a rule against IP options go in? (asked by topic 11)

### Takeaway

Yes, if you want to close the time between the first login and the first reboot: one command, no file, gone after the reboot. After the kernel update and the reboot it is not needed. Never put it into ufw's `before.rules`.

### Cited Findings

- **Why.** CVE-2026-98432 is a remote hole in the kernel's IPv4 TCP code (October 2026, topic 11 notes). Ubuntu's page names a firewall rule as a mitigation: drop TCP packets that carry IP options ([Ubuntu, CVE-2026-98432](https://ubuntu.com/security/CVE-2026-98432), read by topic 11). An old provider image has the hole until its first upgrade and reboot, and port 22 is open during that time. That is a weak moment that anyone who reads the setup order can predict.
- **It works in every place that was tried** (lab-tested; the test connection carried harmless padding options, the exploit itself was not used):

| Placement | Normal connection to 443 | Connection with IP options | After `ufw reload` |
|---|---|---|---|
| No rule (ufw as shipped) | works | works | – |
| Own nftables table beside ufw | works | dropped | still there |
| Line in the nftables file of section 2 (nft 1.0.9 and 1.1.6) | works | dropped | – |
| Ubuntu's `u32` line in ufw's `before.rules` | works | dropped | reloaded with ufw |

- **The temporary rule**, as the first command after the pre-flight (accepted by nft 1.0.9 and 1.1.6):

```sh
nft 'add table ip noopts; add chain ip noopts input { type filter hook input priority -10; policy accept; }; add rule ip noopts input ip protocol tcp ip hdrlength > 5 drop'
```

- **Check:** `nft list table ip noopts`. **Undo:** `nft delete table ip noopts`, or the reboot.
- Ubuntu's own form for `before.rules` needs the kernel module `xt_u32`. If that module is ever missing, for example with another kernel, the whole file fails and the proxy is cut off from the internet at the next boot (section 1). An optional rule is not worth that risk.

### Inferences

- The real fix is the first upgrade with the reboot. The rule only covers the minutes before it. If the image is newer than the middle of November 2026, skip it.
- With the nftables file the line can stay for good: static, no upkeep, and it still works when the attacker knows it.

### Gaps

- Whether the rule stops every variant of the attack is Ubuntu's statement, not tested here.
- Not tried on a booted server.

## For other topics

- **Topic 1:** `PerSourceMaxStartups 5` and `PerSourceNetBlockSize 32:64` for the shared sshd file (section 4, with test results). For tests: the 24.04 sshd does not count unfinished logins when it is started by hand with `-e`; use `-E <file>`. The service does not use `-e`.
- **Topic 3:** fail2ban, sshguard and CrowdSec are in `universe`.
- **Topic 6:** ufw's nine sysctl keys win at boot over `/etc/sysctl.d`. `log_martians=1` in a sysctl file has no effect with ufw. On 1 GB the default connection table is about 7,700 entries (section 1), and it matters only because of the firewall.
- **Topic 8:** `IPAddressDeny=` belongs in the unit file. A routing rule for port 25 would do the same as the ufw line.
- **Topic 9:** a daily firewall check is overkill. An outside probe of SSH and 443 is worth more.
- **Topic 11:** the rule against IP options is answered in section 10. It loads with `iptables-nft`, survives `ufw reload` as an own table, and does not belong into `before.rules`.
- **Topic 13:** port 25; ufw `medium` logs user addresses.
- **Topic 17:** nine wrong firewall states for the test suite are listed in section 1. Its notes list `ufw --dry-run` among the usable dry runs. That holds only for `allow`, `delete` and `default`; with `enable`, `disable`, `logging` and `reset` it writes (section 1).
- **Topic 19:** does a Debian cloud image contain `nft` and `iptables`? Is systemd-resolved there on Debian 12, with LLMNR on?
- **Topic 24:** `default reject`, a limit and a ban tool can each be seen from outside (section 7).

## Not reached / needs a live test

- Anything on Debian 12 and 13. All Debian statements come from packages and changelogs.
- IPv6 traffic through both rule sets, above all neighbour discovery and a DHCPv6 renewal.
- The jail with `ct state new` on complete 24.04 and 26.04 systems, reading the journal.
- `PerSourceNetBlockSize 32:64` with real IPv6 clients.
- The firing of the rollback for ufw on a real server.
- How long a frozen ssh client hangs without `ServerAliveInterval`.
- CPU cost of brute-force traffic.
- Not read: the nftables wiki, RFC 4890, Docker's page (cited from round 1).

## Where the evidence is

- Packages: ufw, fail2ban and sshguard from http://archive.ubuntu.com/ubuntu/pool/ (`main/u/ufw/`, `universe/f/fail2ban/`, `universe/s/sshguard/`), and the installed files of the two cloud images of December 2026.
- Upstream source: OpenSSH (https://github.com/openssh/openssh-portable), Linux v6.8 (https://github.com/torvalds/linux), systemd v255 (https://github.com/systemd/systemd).
- Man pages: [ufw(8)](https://manpages.ubuntu.com/manpages/resolute/man8/ufw.8.html), [ufw-framework(8)](https://manpages.ubuntu.com/manpages/resolute/man8/ufw-framework.8.html), [systemd-ssh-generator(8)](https://manpages.ubuntu.com/manpages/resolute/man8/systemd-ssh-generator.8.html), [ss(8)](https://manpages.ubuntu.com/manpages/resolute/man8/ss.8.html).
- Lab notes of this round: topics 1, 8, 21, 22, 23.
