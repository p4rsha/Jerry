# Area 2: Firewall and brute-force protection

Researched 2026-12-18 for a small Debian or Ubuntu VPS that runs Xray (VLESS + REALITY on TCP 443) and is set up by Jerry over `ssh <alias> "<command>"`.

## Summary

The box needs only two inbound openings: TCP 22 (or your SSH port) and TCP 443 for Xray. It needs no inbound UDP. Everything else is dropped by a host firewall. The firewall allows all outbound traffic, because Xray's outbound must reach any address. Use **ufw** (already on Ubuntu, inactive; `apt install ufw` on Debian). The alternative is a single generated `/etc/nftables.conf`. Never run both. The main lockout risks are enabling the firewall before SSH is allowed, a provider firewall that does not match the host firewall, `ufw limit` rejecting Jerry's own bursts of SSH connections, and changing the SSH port in one place but not the others. A 5-minute automatic rollback timer (`systemd-run ... ufw disable`) plus the provider's web console make every firewall step safe to try. Brute-force protection is no longer a real security control once SSH is key-only. It cuts log noise and adds a little defence in depth. OpenSSH 9.8 and later (Debian 13, Ubuntu 26.04) has a built-in per-source penalty that does part of what fail2ban does. If you add a tool, use **fail2ban** with the systemd journal backend and the nftables ban action. **sshguard** is the lighter alternative. **CrowdSec** is too heavy for this box and shares data with a third party, so it is not recommended here. Finally, audit what listens (`ss -tulpn`) and remove anything that should not be exposed. Re-check this on a timer.

### Items (short list)

- F1 Pre-flight: check existing firewall rules and managers
- F2 Rollback timer and console fallback before any firewall change
- F3 Choose one firewall manager: ufw (default) or nftables
- F4 Install or confirm ufw
- F5 Default policies: deny incoming, allow outgoing, deny routed
- F6 IPv6 in `/etc/default/ufw`
- F7 Allow SSH by port number before enabling
- F8 `ufw limit`: what it really does and the Jerry trap
- F9 Open TCP 443 for Xray (no UDP, no port 80)
- F10 Enable ufw, verify with a fresh connection, disarm rollback, test after reboot
- F11 ufw logging level
- F12 ICMP policy (ping, PMTU, IPv6 neighbour discovery)
- F13 How ufw sits on nftables, and not mixing managers
- F14 nftables directly (alternative), with a tested ruleset
- F15 Provider cloud firewall as a second layer
- F16 Audit listening sockets and remove exposed services
- F17 Decision: does brute-force protection still matter?
- F18 fail2ban: install and the sshd jail on the systemd journal
- F19 fail2ban: ban action (nftables, not ufw)
- F20 fail2ban: `bantime.increment` and `dbpurgeage`
- F21 fail2ban: `ignoreip`
- F22 fail2ban: recidive jail
- F23 fail2ban: verify and keep working
- F24 sshguard as the lightweight alternative
- F25 CrowdSec: an honest comparison for one small box
- F26 SSH port change: everything to re-check
- F27 Docker publishes ports around ufw (known trap)
- F28 Ongoing firewall drift check (script and timer)
- F29 Optional outbound restriction (SMTP)

---

## Versions and defaults checked (as of 2026-12-18)

Method: package versions come from the Debian tracker and from the Ubuntu archive indexes. Default config files were read by downloading and extracting the real `.deb` files from `archive.ubuntu.com` (`dpkg-deb -x`; nothing was installed or run). The Debian trixie fail2ban (1.1.0-8) and sshguard (2.4.3-1) builds are also in the Ubuntu pool, so their files were checked byte for byte.

| | Debian 12 bookworm | Debian 13 trixie | Ubuntu 24.04 noble | Ubuntu 26.04 resolute |
|---|---|---|---|---|
| Status | oldstable. Regular security support ended 2026-07-12. LTS until 2028-06-30 [S6] | stable, point release 13.8 of 2026-11-21 [S5] | LTS, 5 years standard support (to 2029, own knowledge) | LTS, released 2026-04-23, supported to April 2031 [S1]. 26.04.1 is out |
| ufw | 0.36.2-1, not installed | 0.36.2-9, not installed [S4] | 0.36.2-6, installed (Recommends of `ubuntu-standard`), inactive | 0.36.2-9build1, installed, inactive [S18] |
| fail2ban | 1.0.2-2. The sshd jail reads `/var/log/auth.log`, which does not exist. The service fails to start [S7] | 1.1.0-8. `[sshd] backend = systemd`, `banaction = nftables` [S8] | 1.0.2-3ubuntu0.1. `[DEFAULT] backend = systemd` for all jails, `banaction = nftables` | 1.1.0-9, same defaults as trixie |
| sshguard | 2.4.2-1 | 2.4.3-1. Reads the journal by syslog facility 4 and 10 | 2.4.2-1. Reads the journal with `-t sshd` | 2.5.1-2. Facility-based, like trixie |
| OpenSSH server | 9.2p1 (own knowledge) | 10.0p1 (own knowledge. The fail2ban changelog has a fix for OpenSSH 10.0 for trixie) | 9.6p1 | 10.2p1 |
| sshd `PerSourcePenalties` (built-in brute-force penalty, OpenSSH 9.8+) | no | yes | no | yes (read in the 10.2p1 `sshd_config(5)`) |
| rsyslog, `/var/log/auth.log` | not installed by default since Debian 12 [S16] | not installed by default | installed (`ubuntu-minimal` Recommends `rsyslog`), so `auth.log` exists on standard images | same as noble |
| nftables | 1.0.6 (own knowledge) | 1.1.3 (own knowledge) | 1.0.9 | 1.1.6 |
| `iptables` command backend | iptables-nft | iptables-nft | iptables-nft (checked: `iptables -V` shows `(nf_tables)`) | iptables-nft |
| CrowdSec in the distro archive | old (own knowledge) | not checked | not checked | 1.4.6 in universe. The vendor docs warn against 1.4.6 [S10] |

Correction to the brief: on **Ubuntu** 24.04 and 26.04, standard server and cloud images still install rsyslog and write `/var/log/auth.log`. "Minimized" images or `--no-install-recommends` builds may not. On **Debian** 12 and 13 there is no `auth.log` by default. Either way, the fix is the same: the sshd jail should read the journal (`backend = systemd`). The Ubuntu and trixie packages already set this. Only bookworm needs it added by hand.

Ubuntu 26.04 vs 24.04 for this area: same ufw (0.36.2) and the same `/etc/default/ufw` (diffed). fail2ban moves from 1.0.2 to 1.1.0. Only the `[sshd]` jail uses the journal now, which fixes the recidive trap in F22. OpenSSH 10.2 brings `PerSourcePenalties`, and the per-connection process is now named `sshd-session`. The packaged fail2ban filter already matches `sshd(?:-session)?`. The 26.04 release notes say nothing about firewall changes [S1].

---

## Lockout-safe order

Run the steps in this order. Steps marked (area N) belong to another researcher. They are listed here only because the order matters.

1. **Console first.** Log in once through the provider's web console (VNC or serial) and confirm it works. The console needs a password for some user (area 1). The console is the only way back if the firewall or sshd is wrong.
2. **Key login works** for the admin user, and the final SSH port is decided (area 1). Decide the port before the firewall exists so you do not have to change rules twice.
3. **Pre-flight** (F1): look for existing rules and other firewall managers.
4. **Provider firewall** (F15), if you use one: add allow rules for the SSH port, TCP 443 and ICMP *before* you attach or enable it.
5. **Install and configure ufw without enabling it** (F4 to F9): defaults, IPv6, the SSH rule, the 443 rule. Confirm with `ufw show added`.
6. **Arm the rollback timer** (F2).
7. **Enable** with `ufw --force enable` (F10).
8. **Test with a brand-new SSH connection** from the laptop, bypassing any multiplexed master (F8, F10). If it works, **disarm the rollback**. If it fails, wait 5 minutes for the rollback, or run `ufw disable` from the console.
9. **Brute-force tool** (F17 to F24), after key login is proven, so you cannot ban yourself while testing keys.
10. **Listening audit** (F16). This can run at any point, but run it again after Xray is installed.
11. **Reboot test** (with area 4 and 6): after the reboot, ufw is active, fail2ban is active, SSH works, and 443 is open.
12. **Xray install** (area 5). The listener must match the 443 rule.
13. **Later SSH port change**: follow F26 exactly. Open the new port first and close the old one last.

---

## F1. Pre-flight: check existing firewall rules and managers

**What and why.** Some provider images come with firewall rules or a manager already active. Adding ufw on top of them gives confusing, double-layered results. Look before you change anything.

**How.**
```sh
ufw status verbose 2>/dev/null || echo "ufw not installed"
nft list ruleset                       # everything, incl. rules made by iptables-nft
iptables-save; ip6tables-save          # same rules, iptables view
command -v iptables-legacy-save >/dev/null && iptables-legacy-save   # legacy rules also apply
update-alternatives --query iptables | grep '^Value'                 # expect .../iptables-nft
systemctl is-enabled nftables netfilter-persistent firewalld ufw 2>/dev/null
ss -tulpn
```
Expected on a fresh Debian or Ubuntu image: an empty ruleset, or only `table inet filter` with empty accept chains (Debian's stock `/etc/nftables.conf`). `nftables` should be `disabled` and `netfilter-persistent` and `firewalld` should not exist. The nftables package does not enable its service on install; its postinst only re-enables it if it was enabled before (checked in the noble package).

**Kind:** one-time (and part of F28 later). **Automation:** script. Jerry runs the commands and refuses to continue if it finds unexpected rules or managers. **Priority:** must. This is cheap and prevents the "two firewalls" confusion.

**Debian vs Ubuntu.** Same tools. Ubuntu has ufw installed but inactive. Debian has no ufw.

**Pitfalls.** Oracle Cloud's Ubuntu images are known to ship their own iptables rules (`/etc/iptables/rules.v4` loaded by `netfilter-persistent`) that reject everything except SSH (own knowledge, not re-checked). Opening 443 in the provider panel is not enough there. Remove or replace that layer before using ufw. If `iptables-legacy` rules exist, they apply as well as the nft rules, and ufw will not show them.

**Sources:** [S3], [S13]. Package postinst read locally.

## F2. Rollback timer and console fallback before any firewall change

**What and why.** A firewall mistake over SSH can lock you out. A timer that turns the firewall off after 5 minutes, unless you cancel it, makes every change safe to try. The provider console is the second fallback.

**How.**
```sh
# clean up a leftover from an earlier run (ignore errors)
systemctl stop fw-rollback.timer 2>/dev/null; systemctl reset-failed fw-rollback.service 2>/dev/null
# arm: in 5 minutes, turn the firewall off
systemd-run --unit=fw-rollback --on-active=5m /usr/sbin/ufw disable
#   (nftables variant: systemd-run --unit=fw-rollback --on-active=5m /usr/sbin/nft flush ruleset)
# ... make the change, then test a NEW ssh connection from the laptop (F10) ...
# disarm:
systemctl stop fw-rollback.timer
```
`systemd-run` exists on every systemd system, so `at` is not needed. With `--on-active`, it creates a transient `fw-rollback.timer` and `fw-rollback.service` (own knowledge of `systemd-run(1)`).

**Kind:** one-time per risky change. **Automation:** script. Jerry arms the timer, makes the change, tests from the laptop, then disarms. If the test fails, Jerry stops and tells the human to wait 5 minutes. **Priority:** must. It is the cheapest lockout insurance there is.

**Debian vs Ubuntu.** Same.

**Pitfalls.** If the rollback fires, the box is left with **no** firewall. Jerry must notice this (`ufw status` shows `inactive`) and must not report success. Do not arm the timer and then reboot, because transient timers do not survive a reboot. Test the console login *before* you start (lockout-safe order, step 1).

**Sources:** own knowledge (systemd-run). No vendor page needed.

## F3. Choose one firewall manager: ufw (default) or nftables

**What and why.** Use exactly one tool to manage the main ruleset. ufw is the simple, well-known choice and is already on Ubuntu. A generated `/etc/nftables.conf` is the declarative alternative (F14).

**How (decision).**
- **ufw** if you want short commands, rules that can be read with `ufw status`, idempotent rule adds, and the guides most people follow. Rules persist in `/etc/ufw/user.rules` and `/etc/ufw/user6.rules`.
- **nftables file** if you want one file that Jerry generates, checks with `nft -c -f`, diffs and loads atomically. Also if you want features ufw lacks (dynamic sets with timeouts, per-source rate limits you can tune, address sets), or no Python dependency on a minimal Debian.

For this box, either works. Recommendation: ufw, unless you prefer a generated file. fail2ban and sshguard add their own nftables tables with either choice.

**Kind:** one-time. **Automation:** human (decide once). **Priority:** must. Running two managers is the classic way to end up with rules nobody understands.

**Debian vs Ubuntu.** ufw is installed on Ubuntu, needs `apt install` on Debian. nftables is installed on both.

**Pitfalls.** See F13 (the `flush ruleset` in the stock nftables.conf wipes ufw's rules).

**Sources:** [S2], [S3], [S13], [S14].

## F4. Install or confirm ufw

**What and why.** Debian does not ship ufw. Ubuntu normally does (minimized images may not). Installing it does not enable it.

**How.**
```sh
dpkg -s ufw >/dev/null 2>&1 || DEBIAN_FRONTEND=noninteractive apt-get install -y ufw
grep '^ENABLED' /etc/ufw/ufw.conf      # ENABLED=no right after install
```
The package has debconf questions (it depends on debconf). With `noninteractive`, the defaults apply and the firewall stays off.

**Kind:** one-time. **Automation:** built-in after install. `ufw.service` loads the rules at boot (`Before=network-pre.target`, checked in the unit file). **Priority:** must (if ufw is the chosen manager).

**Debian vs Ubuntu.** Debian 12 has 0.36.2-1, Debian 13 has 0.36.2-9, Ubuntu 24.04 has 0.36.2-6, Ubuntu 26.04 has 0.36.2-9build1. Defaults are identical (the noble and resolute files were diffed). On Debian, ufw pulls in `iptables`, which uses the nft backend.

**Pitfalls.** Do not install `firewalld` or `iptables-persistent` as well.

**Sources:** [S4], [S18]. `ufw.conf` and `ufw.service` read from the packages.

## F5. Default policies: deny incoming, allow outgoing, deny routed

**What and why.** Drop everything inbound that no rule allows. Allow all outbound, because Xray's `freedom` outbound and the REALITY target lookups need arbitrary outbound connections. The box does not route packets.

**How.**
```sh
ufw default deny incoming
ufw default allow outgoing
ufw default deny routed
```
These write `DEFAULT_INPUT_POLICY="DROP"`, `DEFAULT_OUTPUT_POLICY="ACCEPT"` and `DEFAULT_FORWARD_POLICY="DROP"` in `/etc/default/ufw`. Those are already the shipped values (checked), but running the commands makes Jerry's run explicit and idempotent.

**Kind:** one-time. **Automation:** built-in after setup. **Priority:** must.

**Debian vs Ubuntu.** Same.

**Pitfalls.** `deny outgoing` would break apt, DNS, NTP and Xray. `deny` drops silently. `reject` answers with a reset, which makes scans faster but adds no security. Xray is a userspace proxy, so it needs no forwarding and no `ip_forward` (area 5).

**Sources:** [S3]. `/etc/default/ufw` read from the package.

## F6. IPv6 in `/etc/default/ufw`

**What and why.** With `IPV6=yes` (the default), every rule without an address applies to both IPv4 and IPv6. You need that when the VPS has IPv6.

**How.**
```sh
grep '^IPV6=' /etc/default/ufw          # expect IPV6=yes
# only if you change it after enabling:
ufw disable && ufw enable               # the file itself says a disable/enable is needed
```
`ufw status` then shows each rule twice, once with `(v6)`.

**Kind:** one-time. **Automation:** built-in. **Priority:** must (check it).

**Debian vs Ubuntu.** Same default.

**Pitfalls.** `IPV6=no` means only loopback IPv6 is accepted. SSH and Xray over IPv6 are then dropped, and an alias that resolves to an AAAA record will fail. If IPv6 is disabled in the kernel (area 5), set `IPV6=no` to avoid ip6tables errors (own knowledge). ufw's default IPv6 rules already accept router advertisements and neighbour discovery (F12), so SLAAC keeps working.

**Sources:** [S3]. `/etc/default/ufw` and the ufw manpage NOTES section read from the package.

## F7. Allow SSH by port number before enabling

**What and why.** The SSH rule must exist before `ufw enable`, or the session is cut off. ufw lets you add rules while it is inactive.

**How.**
```sh
ufw allow 22/tcp comment 'ssh'          # use the real SSH port; or "ufw limit" (see F8), never both
ufw show added                          # lists rules added while inactive
```
Optional, only with a static admin IP and a working console:
`ufw insert 1 allow proto tcp from 198.51.100.7 to any port 22 comment 'admin'`.

**Kind:** one-time. **Automation:** built-in after setup. Jerry generates the port from its config. **Priority:** must.

**Debian vs Ubuntu.** Same.

**Pitfalls.**
- Do **not** use `ufw allow OpenSSH`. That app profile (`/etc/ufw/applications.d/openssh-server`, shipped by `openssh-server`) hard-codes `ports=22/tcp`, so after a port change it still opens 22. `ufw allow ssh` also means 22 (from `/etc/services`).
- If you add both `allow 22/tcp` and `limit 22/tcp`, the first match wins and the limit does nothing.
- Order: add this rule, then arm the rollback (F2), then enable (F10).

**Sources:** [S3]. The profile file was read from the openssh-server 10.2p1 package.

## F8. `ufw limit`: what it really does and the Jerry trap

**What and why.** `ufw limit` is a connection-rate limit, not real brute-force protection. Know its limits before you rely on it, because it can block Jerry.

**What it does (read in ufw's source, `backend_iptables.py`).** It adds three rules for the port:
1. `-m conntrack --ctstate NEW -m recent --set`
2. `-m conntrack --ctstate NEW -m recent --update --seconds 30 --hitcount 6 -j ufw-user-limit`
3. `-j ufw-user-limit-accept`

The `ufw-user-limit` chain logs `[UFW LIMIT BLOCK]` (at most 3 per minute) and then `REJECT`s. So the 6th new TCP connection from the **same source address** within 30 seconds is refused. The block lasts while the source keeps retrying inside that window. The manpage says the same: "deny connections if an IP address attempts to initiate 6 or more connections within 30 seconds".

**What it does not do.** It never looks at whether a login failed. It counts per single address (/32 or /128), so an IPv6 attacker who rotates through a /64 is never counted. A slow attacker (5 connections per 30 s) is never limited. Each connection can still try `MaxAuthTries` times. The kernel's `xt_recent` list holds 100 addresses by default (own knowledge), so a large distributed scan pushes entries out. It is a burst limiter.

**The Jerry trap.** Every `ssh <alias> "<command>"` is a new TCP connection. If Jerry runs 6 commands within 30 seconds, the 6th fails with "Connection refused". Fixes, best first:
1. SSH connection multiplexing on the laptop, so all commands share one TCP connection:
   ```
   Host myvps
       HostName 203.0.113.10
       Port 22
       User admin
       IdentityFile ~/.ssh/id_ed25519_myvps
       IdentitiesOnly yes
       ControlMaster auto
       ControlPath ~/.ssh/cm-%C
       ControlPersist 10m
   ```
   `IdentitiesOnly yes` also stops the agent from offering many keys. Many offered keys can trigger "Too many authentication failures", which fail2ban counts (F18).
2. Do not use `limit`. Use `ufw allow` plus fail2ban or sshguard (or OpenSSH's built-in penalties on 9.8+).
3. Allow the admin IP above the limit rule (`ufw insert 1 ...`). This only works with a static IP.

**How (if used).** `ufw limit 22/tcp comment 'ssh'` (instead of `allow`).

**Kind:** one-time. **Automation:** built-in. **Priority:** optional. It is useful against bursts only, and it conflicts with Jerry unless multiplexing is on.

**Debian vs Ubuntu.** Same.

**Pitfalls.**
- With multiplexing on, a "new connection" test reuses the old one and proves nothing. Test with `ssh -o ControlMaster=no -o ControlPath=none myvps true` (F10).
- Windows' built-in OpenSSH client does not support `ControlMaster` (own knowledge, not re-checked). If Jerry runs on Windows, choose fix 2.
- **Never** put `limit` on 443. Browsers and proxy clients open many connections at once.

**Sources:** [S3]. ufw 0.36.2 source and manpage read from the package.

## F9. Open TCP 443 for Xray (no UDP, no port 80)

**What and why.** VLESS + REALITY on raw TCP needs only inbound **TCP 443**. Client UDP traffic (DNS, QUIC, games) is carried inside the VLESS TCP stream (UDP-over-TCP / XUDP). The server then sends that UDP outward itself, and the replies come back as conntrack ESTABLISHED, which ufw accepts. REALITY is TLS 1.3 over TCP and does not run over QUIC (own knowledge of Xray and REALITY, not re-checked against the current docs). Port 80 is not needed: REALITY borrows the target site's certificate, so there is no ACME challenge.

**How.**
```sh
ufw allow 443/tcp comment 'xray vless-reality'
```

**Kind:** one-time. **Automation:** built-in. **Priority:** must.

**Debian vs Ubuntu.** Same.

**Pitfalls.**
- Do not `limit` 443 (F8).
- Any Xray API, stats or metrics listener must bind to `127.0.0.1` and must not be opened (area 5).
- The REALITY server makes outbound TCP 443 connections to its `target` for probes it cannot authenticate. Outbound is allowed by F5.
- If a provider firewall exists, open 443 there too (F15).
- A real HTTPS site often also answers on UDP 443 (HTTP/3) and this box will not. That is a fingerprinting question for area 5, not a firewall need.

**Sources:** own knowledge (Xray and REALITY) [S20].

## F10. Enable ufw, verify with a fresh connection, disarm rollback, test after reboot

**What and why.** Enabling is the risky moment. Verify from outside with a *new* connection before you cancel the rollback.

**How.**
```sh
ufw show added                     # must list the SSH port and 443/tcp
# arm F2 rollback, then:
ufw --force enable                 # --force skips the "may disrupt existing ssh connections" prompt
ufw status verbose
```
Expected `ufw status verbose`:
```
Status: active
Logging: on (low)
Default: deny (incoming), allow (outgoing), deny (routed)
22/tcp    ALLOW IN  Anywhere      # ssh
443/tcp   ALLOW IN  Anywhere      # xray vless-reality
22/tcp (v6)  ALLOW IN  Anywhere (v6) ...
443/tcp (v6) ALLOW IN  Anywhere (v6) ...
```
From the laptop: `ssh -o ControlMaster=no -o ControlPath=none myvps true`. If that works, run `systemctl stop fw-rollback.timer` on the server. Then check `grep ^ENABLED /etc/ufw/ufw.conf` (should be `yes`) and `systemctl is-enabled ufw` (should be `enabled`). After the reboot test (lockout-safe order, step 11), check `ufw status` again.

**Kind:** one-time. Ongoing persistence is built-in. **Automation:** script (Jerry parses `ufw status verbose`). **Priority:** must.

**Debian vs Ubuntu.** Same.

**Pitfalls.**
- The manpage warns that enabling flushes the chains and "may drop existing connections (eg ssh)". The rule from F7 and the rollback timer cover this.
- `ufw reset` turns the firewall **off** and resets the rules. Never use it in automation by accident.
- Re-adding an existing rule is harmless ("Skipping adding existing rule"), so Jerry can re-run the steps.

**Sources:** [S2], [S3].

## F11. ufw logging level

**What and why.** Logging blocked packets helps debugging, but a public IPv4 address is scanned all day. Keep the level at `low` or turn it off.

**How.**
```sh
ufw logging low          # default when logging is on; LOGLEVEL=low in /etc/ufw/ufw.conf
# where to read it:
journalctl -k -g 'UFW BLOCK' --since today       # all systems (kernel log)
tail /var/log/ufw.log                             # only where rsyslog is installed (Ubuntu default)
```
Levels (from the manpage): `low` logs blocked packets that do not match the policy, rate-limited. `medium` adds allowed packets, INVALID packets and new connections. `high` and `full` drop the rate limit. The manpage warns that levels above medium "may quickly fill up your disk".

**Kind:** one-time. **Automation:** built-in. ufw ships `/etc/rsyslog.d/20-ufw.conf` and `/etc/logrotate.d/ufw`. Journal size limits belong to area 4. **Priority:** recommended (`low`). `off` is fine if journal space is tight.

**Debian vs Ubuntu.** On Ubuntu, rsyslog writes `/var/log/ufw.log`. On Debian 12 and 13 without rsyslog, the logs exist only in the journal.

**Pitfalls.** Never leave `medium` or higher on.

**Sources:** [S3]. ufw manpage and package files.

## F12. ICMP policy (ping, PMTU, IPv6 neighbour discovery)

**What and why.** Do not block all ICMP. IPv6 does not work without ICMPv6 neighbour discovery (RFC 4890). Path-MTU discovery needs "fragmentation needed" (ICMPv4 type 3 code 4) and "packet too big" (ICMPv6 type 2). Without them, TCP can stall for clients behind PPPoE, mobile or tunnel links. That matters for proxy users. Ping is useful for monitoring (area 6), and hiding it gives no real stealth while TCP 443 is open.

**How.** With ufw, do nothing: the defaults are right. `/etc/ufw/before.rules` accepts ICMPv4 `destination-unreachable`, `time-exceeded`, `parameter-problem` and `echo-request`. `/etc/ufw/before6.rules` accepts `destination-unreachable`, `packet-too-big`, `time-exceeded`, `parameter-problem`, `echo-request` and `echo-reply`, plus router and neighbour solicitation and advertisement with hop limit 255, and MLD from `fe80::/10` (checked in the package). ICMP errors for existing flows are also accepted as conntrack RELATED. For nftables, see the ruleset in F14.

If you insist on no ping, edit only the IPv4 line `-A ufw-before-input -p icmp --icmp-type echo-request -j ACCEPT` in `/etc/ufw/before.rules` (change it to DROP), then run `ufw reload`. Never touch the ICMPv6 neighbour discovery lines.

**Kind:** one-time. **Automation:** built-in. **Priority:** must (do not break it). Disabling ping is optional and not recommended.

**Debian vs Ubuntu.** Same ufw rules.

**Pitfalls.**
- Provider firewalls often drop ICMP unless you add a rule. On Hetzner Cloud, any firewall with no matching inbound rule drops ping (F15, [S17]).
- A hand-written nftables ruleset that forgets ICMPv6 neighbour discovery breaks IPv6 a few minutes later, when the neighbour cache expires. This is easy to miss in a quick test.
- ICMP rate limits (`net.ipv4.icmp_ratelimit`) belong to area 5.

**Sources:** [S3], [S15]. `before.rules` and `before6.rules` read from the package.

## F13. How ufw sits on nftables, and not mixing managers

**What and why.** On Debian 10+ and current Ubuntu, `iptables` is `iptables-nft`. When ufw runs `iptables-restore`, its rules land in nftables tables `ip filter` and `ip6 filter`, in chains named `ufw-*`. fail2ban (nftables action) adds `table inet f2b-table` (input hook, priority -1). sshguard adds `table ip sshguard` and `table ip6 sshguard` (priority -10). Docker would add more. Every base chain on the input hook runs. A drop in any of them is final, and an accept in one does not skip the others. So ban tables work alongside ufw without any integration.

**How (check).**
```sh
update-alternatives --query iptables | grep '^Value'   # /usr/sbin/iptables-nft
nft list tables          # expect: ip filter, ip6 filter (ufw) [+ inet f2b-table] [+ ip/ip6 sshguard]
systemctl is-enabled nftables    # expect: disabled when ufw is the manager
```

**Kind:** one-time check, then part of F28. **Automation:** script. **Priority:** recommended. This is understanding plus one check.

**Debian vs Ubuntu.** Same.

**Pitfalls.**
- **Do not enable `nftables.service` next to ufw.** The stock `/etc/nftables.conf` starts with `flush ruleset`. Every time that service starts, it deletes ufw's, fail2ban's and sshguard's rules, and its stock ruleset accepts everything.
- Never run `nft flush ruleset` by hand on a ufw box. To recover, run `ufw reload`, then `systemctl restart fail2ban` (or `sshguard`).
- Edit ufw's rules only through ufw. `nft list ruleset` shows them with `xt` compat matches, and editing them there breaks ufw's state.
- Do not switch the alternative to `iptables-legacy`. Rules would then be split across two systems.

**Sources:** [S3], [S13]. The fail2ban nftables action and the sshguard `sshg-fw-nft-sets` backend were read from the packages. Local system checked.

## F14. nftables directly (alternative), with a tested ruleset

**What and why.** This is one declarative file instead of ufw. It is better when Jerry should generate, check and diff a single file, when you want tunable per-source rate limits or address sets, or when you want no Python and iptables-compat layer. It is worse when you have to maintain the ICMPv6 details yourself, and most guides assume ufw.

**How.** `/etc/nftables.conf`:
```nft
#!/usr/sbin/nft -f
# Generated by Jerry. Owns only "table inet filter".
# The next two lines replace the whole table on reload WITHOUT touching
# fail2ban/sshguard tables (no global "flush ruleset").
table inet filter
delete table inet filter

table inet filter {
    set ssh_rate4 { type ipv4_addr; flags dynamic; timeout 1m; size 65536; }
    set ssh_rate6 { type ipv6_addr; flags dynamic; timeout 1m; size 65536; }

    chain input {
        type filter hook input priority filter; policy drop;

        iif "lo" accept
        ct state established,related accept
        ct state invalid drop

        # ICMPv4: errors (PMTU = destination-unreachable code 4) and ping
        icmp type { destination-unreachable, time-exceeded, parameter-problem } accept
        icmp type echo-request limit rate 10/second accept

        # ICMPv6: errors, ping, neighbour discovery, MLD (RFC 4890). IPv6 breaks without ND.
        icmpv6 type { destination-unreachable, packet-too-big, time-exceeded, parameter-problem } accept
        icmpv6 type echo-request limit rate 10/second accept
        icmpv6 type { nd-router-solicit, nd-router-advert, nd-neighbor-solicit, nd-neighbor-advert } ip6 hoplimit 255 accept
        icmpv6 type { mld-listener-query, mld-listener-report, mld2-listener-report } ip6 saddr fe80::/10 accept

        # SSH: drop a source that opens more than 10 new connections per minute
        tcp dport 22 ct state new add @ssh_rate4 { ip saddr limit rate over 10/minute } drop
        tcp dport 22 ct state new add @ssh_rate6 { ip6 saddr limit rate over 10/minute } drop
        tcp dport 22 accept

        # Xray VLESS + REALITY
        tcp dport 443 accept

        # sample of dropped packets (optional; remove to log nothing)
        limit rate 5/minute burst 10 packets log prefix "nft-drop: " level info
    }
    chain forward { type filter hook forward priority filter; policy drop; }
    chain output  { type filter hook output priority filter; policy accept; }
}
```
Apply:
```sh
nft -c -f /etc/nftables.conf                       # syntax and kernel check, changes nothing
systemd-run --unit=fw-rollback --on-active=5m /usr/sbin/nft flush ruleset
nft -f /etc/nftables.conf                          # atomic load
# new SSH connection from the laptop works -> 
systemctl stop fw-rollback.timer
systemctl enable nftables.service                  # load at boot
```
Testing done for this report: the file passed `nft -c -f`, and it was loaded twice inside a throwaway network namespace (`unshare -rn`, nft 1.0.9). An unrelated `inet f2b-table` table survived the reload. The dynamic-set syntax follows the "SET STATEMENT" example in `nft(8)`.

**Kind:** one-time. **Automation:** built-in after setup (`nftables.service` loads the file at boot). Jerry generates the file. **Priority:** optional. It replaces F4 to F11, so do not run it together with ufw.

**Debian vs Ubuntu.** nftables is installed on both, with the service disabled. Debian 12 has 1.0.6, Debian 13 has 1.1.3 (own knowledge), Ubuntu 24.04 has 1.0.9 and Ubuntu 26.04 has 1.1.6. The `priority filter` keyword and dynamic sets work in all of them.

**Pitfalls.**
- Rate limits here are per address. The 10-per-minute limit can still hit Jerry without multiplexing, though it is looser than ufw's 6 per 30 s.
- Jerry should change `22` everywhere when the port changes (F26).
- If you keep a `flush ruleset` line, restart fail2ban or sshguard after every reload, because their tables are deleted.

**Sources:** [S13], [S14], [S15].

## F15. Provider cloud firewall as a second layer

**What and why.** Many providers offer a firewall in front of the VM (Hetzner Cloud Firewalls, DigitalOcean Cloud Firewalls, Vultr Firewall, AWS security groups or Lightsail, Oracle security lists). It filters traffic before it reaches the server. It still protects you if the host firewall is disabled (for example by F2's rollback), and root on a compromised box cannot change it. Keep the host firewall anyway. It travels with the box, and it also covers private networks.

**How.** Mirror the host rules:
- Inbound TCP to the SSH port, from `0.0.0.0/0` and `::/0` (or the admin IP only, if it is static).
- Inbound TCP 443 from `0.0.0.0/0` and `::/0`.
- ICMP and ICMPv6 (at least echo and errors).
- **No outbound rules.** Leave outbound fully open.

Hetzner Cloud, as an example (checked in its FAQ [S17]):
- The firewall is stateful.
- "If you don't define any rules here, all inbound traffic will be dropped." So ping needs its own ICMP rule. Hetzner advises against blocking echo requests.
- With no outbound rules, all outbound is allowed. Once you define **any** outbound rule, everything else outbound is dropped, which would break Xray.
- The ICMPv6 types needed for neighbour discovery are not affected.
- It can be managed through the API or the `hcloud` CLI from the laptop (own knowledge).

**Interaction with the host firewall.** Traffic must pass both. Traffic the provider blocks never reaches the server, so fail2ban and ufw logs do not see it. When a port seems dead, run `tcpdump -ni eth0 'tcp port 443'` on the server. If SYN packets arrive, the problem is the host firewall or the app. If none arrive, it is the provider firewall or something upstream.

**Kind:** one-time. **Automation:** human (panel), or optional provider-specific API calls from the laptop. Jerry should at least print a checklist and probe from outside (connect to 22 and 443). **Priority:** recommended where the provider offers it for free.

**Debian vs Ubuntu.** Not OS dependent.

**Pitfalls.**
- Changing the SSH port in one layer but not the other locks you out (F26).
- Some security lists are stateless (Oracle can be). Those need explicit return-traffic rules.
- Budget providers may have no firewall at all, or an anti-DDoS filter you cannot configure.
- Attach the provider firewall only after its rules exist.

**Sources:** [S17]. Other providers' details are own knowledge.

## F16. Audit listening sockets and remove exposed services

**What and why.** The firewall is the second line. The first is not running network services you do not need. Check what listens on a public address and remove what should not be there. Re-check after every install, especially Xray, and on a timer (F28).

**How.**
```sh
ss -H -tulpn                  # all TCP/UDP listeners with process names
ufw show listening            # listeners plus the ufw rules that apply to each
```
Acceptable listeners: sshd on the SSH port, xray on 443, anything on `127.0.0.0/8` or `::1` (for example systemd-resolved on `127.0.0.53:53` and `127.0.0.54:53`, chrony on `127.0.0.1:323`, exim4 on `127.0.0.1:25`), and the DHCP client on UDP 68. On Ubuntu with socket activation, `ss` may list `systemd` (pid 1) as well as `sshd` on the SSH port.

Remove anything else that is bound to `0.0.0.0`, `[::]`, `*` or the public IP:
```sh
systemctl disable --now rpcbind.socket rpcbind.service && apt-get purge -y rpcbind   # port 111, pulled in by nfs-common
systemctl disable --now avahi-daemon.socket avahi-daemon.service && apt-get purge -y avahi-daemon  # UDP 5353
systemctl disable --now cups.socket cups.service cups-browsed.service 2>/dev/null; apt-get purge -y cups cups-browsed  # 631
# systemd-resolved LLMNR (5355) / mDNS, if seen on a public address:
mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nLLMNR=no\nMulticastDNS=no\n' > /etc/systemd/resolved.conf.d/90-no-llmnr.conf
systemctl restart systemd-resolved
```
exim4 (Debian with the "standard" task) listens on loopback only by default (own knowledge: `dc_local_interfaces='127.0.0.1 ; ::1'`). Leave it if area 6 uses local mail. Otherwise purge it.

**Kind:** one-time, plus ongoing re-checks. **Automation:** script or timer (F28). Jerry parses `ss -H -tulpn`, compares against an allowlist (`sshd:<port>/tcp`, `xray:443/tcp`, loopback anything) and reports anything else. **Priority:** must.

**Debian vs Ubuntu.** What you find depends on the provider image. rpcbind, avahi and cups are uncommon on server and cloud images, but some providers ship them. exim4 appears on Debian installs that include "standard system utilities". Ubuntu runs systemd-resolved by default. Debian usually does not.

**Pitfalls.** Purge, do not just stop, so an upgrade cannot bring a service back. Use `mask` if something depends on the package. Do not remove `openssh-server`, `systemd-resolved` (on Ubuntu, unless area 4 replaces it) or the DHCP client.

**Sources:** [S3]. The ufw manpage REPORTS section and default listener addresses are own knowledge.

## F17. Decision: does brute-force protection still matter?

**What and why.** This is an honest assessment for the decision.
- With `PasswordAuthentication no` and `KbdInteractiveAuthentication no` (area 1), nobody can guess an Ed25519 key. fail2ban and its relatives are **not** what keeps attackers out.
- What they still give: less log noise (journal size, and real events are easier to see), a little less CPU, and fewer attempts against pre-auth bugs. regreSSHion (CVE-2024-6387) needed thousands of connection attempts. A small amount of defence in depth.
- OpenSSH 9.8 and later already has `PerSourcePenalties`, on by default. It refuses a source for a while after failed auth (`authfail:5s`), after a disconnect without auth (`noauth:1s`), after a crash (`crash:90s`), and so on (read in the 10.2p1 `sshd_config(5)` and the 9.8 release notes [S12]). Debian 13 and Ubuntu 26.04 have it. Debian 12 and Ubuntu 24.04 do not.
- Each tool is also a moving part. Real examples: Ubuntu 24.04's first fail2ban build crashed on Python 3.12 (fixed in 1.0.2-3ubuntu0.1, LP #2055114), and bookworm's sshd jail does not start without `auth.log`.

**Decision for this box.** Recommended: one tool. Use fail2ban (F18 to F23) for the most documentation, or sshguard (F24) for the smallest footprint. On Debian 13 and Ubuntu 26.04 you could rely on `PerSourcePenalties` alone, so a tool is optional there. Using the same tool on every distro keeps Jerry simpler. CrowdSec: no (F25).

**Kind:** one-time. **Automation:** human (decide once). **Priority:** recommended.

**Debian vs Ubuntu.** See the version table.

**Pitfalls.** Moving the SSH port to a high number removes most of the noise as well (area 1 decides). It is not a security control.

**Sources:** [S12], [S19], [S7].

## F18. fail2ban: install and the sshd jail on the systemd journal

**What and why.** fail2ban watches for failed SSH logins and bans the source address in nftables. On systems without `auth.log`, the jail must read the journal. Configure it in a `.local` file so package upgrades never touch your settings.

**How.**
```sh
DEBIAN_FRONTEND=noninteractive apt-get install -y fail2ban python3-systemd
# python3-systemd is already a Depends on trixie/noble/resolute; on bookworm it is only Recommended.
```
`/etc/fail2ban/jail.d/90-jerry.local`. The read order is `jail.conf`, `jail.d/*.conf`, `jail.local`, `jail.d/*.local`, and later files win, so this file overrides `defaults-debian.conf`:
```ini
[DEFAULT]
ignoreip  = 127.0.0.1/8 ::1
bantime   = 1h
findtime  = 10m
maxretry  = 5
banaction = nftables[type=multiport]
banaction_allports = nftables[type=allports]
bantime.increment   = true
bantime.factor      = 1
bantime.maxtime     = 4w
bantime.overalljails = true

[sshd]
enabled = true
backend = systemd
port    = 22            ; the real SSH port(s), e.g. "22,2222" during a move
; mode  = normal        ; "aggressive" also catches scanners that never try to log in
```
`/etc/fail2ban/fail2ban.d/90-jerry.local` (see F20):
```ini
[DEFAULT]
dbpurgeage = 30d
```
Then:
```sh
fail2ban-client -t && systemctl enable fail2ban && systemctl restart fail2ban
```

**Kind:** one-time. **Automation:** built-in after setup. **Priority:** recommended (F17).

**Debian vs Ubuntu.**
- **Debian 12 (1.0.2-2):** the shipped default is `backend = auto` with `logpath = /var/log/auth.log`. Without rsyslog the jail finds no log and fail2ban fails to start (Debian bug #1037437). `backend = systemd` and `python3-systemd` are **required**. The default banaction is `iptables-multiport`, so set `nftables`.
- **Debian 13 (1.1.0-8) and Ubuntu 26.04 (1.1.0-9):** `defaults-debian.conf` already sets `[sshd] backend = systemd`, `journalmatch = _SYSTEMD_UNIT=ssh.service + _COMM=sshd` and `banaction = nftables`. The filter matches `sshd(?:-session)?`, so OpenSSH 10's `sshd-session` lines are caught.
- **Ubuntu 24.04 (1.0.2-3ubuntu0.1):** `defaults-debian.conf` sets `backend = systemd` in `[DEFAULT]`, so it applies to **all** jails (see F22). Make sure the noble-updates build is installed. The release build 1.0.2-3 crashed on Python 3.12.

**Pitfalls.**
- With the default `publickey = nofail`, a rejected key is not counted. But "Disconnecting: Too many authentication failures" is counted. That happens when an agent offers too many keys, so set `IdentitiesOnly yes` in Jerry's SSH config (F8).
- `port = ssh` (the shipped value) means 22. After a port change, update it, or bans will apply to the wrong port (F26).
- Install fail2ban only after key login is proven (lockout-safe order).

**Sources:** [S7], [S8], [S19], [S21]. `jail.conf`, `jail.d/defaults-debian.conf`, `paths-debian.conf` and `filter.d/sshd.conf` read from the 1.0.2-3ubuntu0.1, 1.1.0-8 and 1.1.0-9 packages.

## F19. fail2ban: ban action (nftables, not ufw)

**What and why.** The `nftables` action keeps bans in its own table (`table inet f2b-table`, sets `addr-set-<jail>` and `addr6-set-<jail>`, input hook priority -1). Bans are in-memory sets that disappear cleanly when fail2ban stops. The `ufw` action (`action.d/ufw.conf`) instead runs `ufw prepend reject from <ip>` for each ban. That writes into ufw's persistent rule files, is slow with many bans, and can leave stale rules behind after a crash.

**How.** `banaction = nftables[type=multiport]` as in F18. Check after the first ban:
```sh
nft list table inet f2b-table
```
Use `multiport` (only the SSH port is blocked for the banned address), not `allports`. If the admin ever bans himself, the proxy on 443 still works, so there is a way back.

**Kind:** one-time. **Automation:** built-in. **Priority:** recommended.

**Debian vs Ubuntu.** The packaged default is already `nftables` everywhere except bookworm, where it is `iptables-multiport`.

**Pitfalls.** `nftables.service` with `flush ruleset` deletes the f2b table (F13). fail2ban's `actioncheck` re-creates it on the next ban, but existing bans are gone until then. Run `systemctl restart fail2ban` after any nft reload.

**Sources:** `action.d/nftables.conf` and `action.d/ufw.conf` read from fail2ban 1.1.0-8.

## F20. fail2ban: `bantime.increment` and `dbpurgeage`

**What and why.** `bantime.increment = true` multiplies the ban time for repeat offenders: `bantime * 1, 2, 4, 8, ...`, capped by `bantime.maxtime`. With `bantime.overalljails = true`, a ban in one jail counts for all jails. The history lives in the SQLite database `/var/lib/fail2ban/fail2ban.sqlite3`. The default `dbpurgeage = 1d` deletes that history quickly, so increments reset after about a day. fail2ban's code deletes `bips` rows older than `dbpurgeage` once `timeofban + 3*bantime` has also passed. Set `dbpurgeage = 30d` so repeat offenders are remembered.

**How.** See the F18 files.

**Kind:** one-time. **Automation:** built-in. **Priority:** recommended. It is cheap, and it makes the recidive jail mostly unnecessary.

**Debian vs Ubuntu.** Supported in all four (fail2ban 0.11+). It is commented out by default in `jail.conf`.

**Pitfalls.** The database grows a little. That is negligible for one SSH jail. Do not set `bantime = -1` (permanent): addresses get reused, and the sets only grow.

**Sources:** `jail.conf` comments and `fail2ban/server/database.py` (`_purge_bips`, `getBan`) read from 1.1.0-8.

## F21. fail2ban: `ignoreip`

**What and why.** These addresses are never banned. Loopback and the server's own addresses (`ignoreself = true`, the default) are always safe. Adding the admin's home IP sounds safe, but home IPs change. A stale entry could also whitelist an unrelated stranger.

**How.** Keep `ignoreip = 127.0.0.1/8 ::1`. Add only addresses that really are static, such as a fixed VPN exit or office IP:
`ignoreip = 127.0.0.1/8 ::1 198.51.100.7/32`. If the admin is banned anyway: from the provider console, run `fail2ban-client unban <ip>` (all jails and the database). With the `multiport` ban action, Xray still works in the meantime.

**Kind:** one-time. **Automation:** built-in. **Priority:** recommended (keep the minimal list).

**Debian vs Ubuntu.** Same.

**Pitfalls.** Never add `0.0.0.0/0` or a whole provider range "to be safe". That turns fail2ban off.

**Sources:** `jail.conf` comments, `fail2ban-client(1)` read from the package.

## F22. fail2ban: recidive jail

**What and why.** The recidive jail reads fail2ban's own log (`/var/log/fail2ban.log`, the default `logtarget`). It bans addresses that were banned repeatedly, on **all** ports, for a week (shipped defaults: `bantime = 1w`, `findtime = 1d`, `banaction = %(banaction_allports)s`). With `bantime.increment` (F20) it adds little. Use it only if you want an extra week-long block for persistent sources.

**How.** Add to `/etc/fail2ban/jail.d/90-jerry.local`:
```ini
[recidive]
enabled  = true
backend  = auto          ; MUST NOT be systemd: fail2ban logs to a file, not the journal
logpath  = /var/log/fail2ban.log
maxretry = 3
```

**Kind:** one-time. **Automation:** built-in. `/etc/logrotate.d/fail2ban` rotates the log weekly. **Priority:** optional.

**Debian vs Ubuntu.** **Ubuntu 24.04 trap:** its `defaults-debian.conf` sets `backend = systemd` in `[DEFAULT]`, so recidive inherits it. It would then search the journal (`journalmatch = _SYSTEMD_UNIT=fail2ban.service PRIORITY=5`), where fail2ban writes nothing, and it would never fire. Set `backend = auto` explicitly. On Debian 13 and Ubuntu 26.04, only `[sshd]` uses systemd, so recidive works as shipped. Debian 12 has the old default (`auto`).

**Pitfalls.** It bans all ports, including 443 for that address. That is fine for scanners, but an admin who bans himself repeatedly loses the proxy too.

**Sources:** `jail.conf`, `filter.d/recidive.conf`, `fail2ban.conf` and `logrotate.d/fail2ban` read from the packages.

## F23. fail2ban: verify and keep working

**What and why.** A fail2ban that is broken but still "running" is worse than none, because you believe you are protected. Check after setup and on a timer.

**How.**
```sh
fail2ban-client -t                         # config test
systemctl is-active fail2ban
fail2ban-client status                     # list of jails
fail2ban-client status sshd                # "Currently failed", "Total banned", "Banned IP list"
fail2ban-client get sshd banip --with-time
fail2ban-regex systemd-journal sshd        # does the filter match recent journal lines?
nft list table inet f2b-table
```
On a public IPv4 address, `Total failed` normally grows every day. If it stays at 0 for days while `journalctl -u ssh` shows failures, the jail is not reading the logs.

**Kind:** ongoing. **Automation:** script or timer. A daily check runs the commands above and alerts (area 6) if the service is inactive, the sshd jail is missing, or nothing has matched for 7 days while sshd logged failures. **Priority:** recommended.

**Debian vs Ubuntu.** Same commands. On Ubuntu, `journalctl -u ssh` covers socket-activated sshd too, because `ssh.socket` has `Accept=no`, so `ssh.service` is still the unit.

**Pitfalls.** Package upgrades can change the defaults (as 1.0.2 to 1.1.0 did). Keep all custom settings in `90-jerry.local` and re-run this check after upgrades.

**Sources:** `fail2ban-client(1)` and `fail2ban-regex(1)` read from the package. Ubuntu `ssh.socket` read from openssh-server 10.2p1.

## F24. sshguard as the lightweight alternative

**What and why.** sshguard is a small C daemon that reads the journal and blocks attackers through nftables sets. It uses far less memory than fail2ban (own knowledge, no measurement) and needs almost no configuration. It blocks the attacker on **all** ports (`table ip sshguard`, chain `blacklist` at priority -10, `ip saddr @attackers drop`).

**How.**
```sh
DEBIAN_FRONTEND=noninteractive apt-get install -y sshguard
cat /etc/sshguard/sshguard.conf     # BACKEND=/usr/libexec/sshguard/sshg-fw-nft-sets
echo '198.51.100.7/32' >> /etc/sshguard/whitelist   # only for static admin IPs
systemctl enable --now sshguard
nft list table ip sshguard
```
Shipped defaults: `THRESHOLD=30`, `BLOCK_TIME=120` seconds, `DETECTION_TIME=1800`. Own knowledge, not re-checked: each attack usually scores 10, so about 3 failures trigger a block, and block time grows for repeat offenders. sshguard does not care which port SSH uses.

**Kind:** one-time. **Automation:** built-in. **Priority:** optional (instead of fail2ban, never together).

**Debian vs Ubuntu.**
- Debian 13 (2.4.3-1) and Ubuntu 26.04 (2.5.1-2) read the journal by syslog facility: `LOGREADER="LANG=C journalctl -afb -p info -n1 -o cat SYSLOG_FACILITY=4 SYSLOG_FACILITY=10"`. That catches OpenSSH 10's `sshd-session` lines.
- Debian 12 and Ubuntu 24.04 (2.4.2-1) use `journalctl ... -t sshd`. That is fine with OpenSSH 9.x. If you ever run OpenSSH 10 with that config, change it to the facility form.

**Pitfalls.** If the admin trips it, both SSH and 443 are blocked from that address until the block expires. Short blocks make this mild.

**Sources:** [S4], [S22]. `sshguard.conf`, `whitelist`, `sshguard.service` and `sshg-fw-nft-sets` read from the 2.4.2-1, 2.4.3-1 and 2.5.1-2 packages.

## F25. CrowdSec: an honest comparison for one small box

**What and why.** CrowdSec is a log-parsing agent (Go) with a local API and separate "bouncers" that enforce bans (`crowdsec-firewall-bouncer-nftables` or `-iptables`). Its selling point is the community blocklist. According to its docs: free users who contribute signals get about 15 thousand addresses. Non-contributors get "Lite", capped at 3 thousand. Paying users get up to 60 thousand. Contribution means sending signals from unmodified Hub scenarios to the CrowdSec central API [S11].

**How (if chosen anyway).** The vendor's install path is `curl -s https://install.crowdsec.net | sudo sh`, then `apt install crowdsec` and a firewall bouncer [S10]. The docs warn against the distro's 1.4.6 package (Ubuntu 26.04 universe has exactly 1.4.6-10.1) and explain how to pin their repository.

| | fail2ban | sshguard | CrowdSec |
|---|---|---|---|
| Footprint on 1 to 2 GB RAM | Python daemon, tens of MB (own estimate) | C, a few MB (own estimate) | agent plus bouncer, roughly 100 MB or more (own estimate) |
| Source | Debian and Ubuntu archive | Debian and Ubuntu archive | vendor repo via curl script (distro version too old) |
| Updates | normal apt and security updates | normal apt | third-party repo. unattended-upgrades does not cover it by default (area 3) |
| Data leaves the box | no | no | yes: signals (attacking IPs, scenarios, times) go to the vendor's central API to get the full blocklist |
| Value on this box | SSH noise reduction | same, smaller | same, plus blocklists aimed mostly at web and SSH scanners. Little extra value when only key-only SSH and Xray are exposed |
| Moving parts | 1 service | 1 service | engine, local API, bouncer, Hub content, account enrollment |

**Verdict.** Not recommended for this box. It is more resident memory, another repository, a third-party account, and data sharing about the server, for little gain where only key-only SSH and a proxy are exposed. On a censorship-circumvention proxy, registering the server with an outside service is a metadata cost.

**Kind:** one-time plus ongoing vendor updates. **Automation:** built-in, but it needs the vendor repo. **Priority:** optional (and not recommended).

**Debian vs Ubuntu.** The vendor repo supports both. The distro packages are outdated.

**Pitfalls.** Running CrowdSec and fail2ban together means double bans and confusion. Pick one.

**Sources:** [S10], [S11]. Ubuntu 26.04 archive index.

## F26. SSH port change: everything to re-check

**What and why.** A port change has to be applied in several places in the right order. One missed place either locks you out or leaves protection pointing at the old port. Area 1 owns the sshd change itself.

**How (order).**
1. Host firewall: `ufw allow 2222/tcp comment 'ssh-new'` (or the nftables `tcp dport` lines). Keep 22 open for now.
2. Provider firewall: allow 2222/tcp (F15).
3. fail2ban: `port = 22,2222` in `[sshd]`, then `fail2ban-client reload sshd`. Check with `nft list table inet f2b-table`. sshguard and CrowdSec block all ports and need no change.
4. Arm the rollback (F2). Change sshd (area 1):
   - Debian: `Port 2222` in `/etc/ssh/sshd_config.d/*.conf`, then `sshd -t && systemctl restart ssh`.
   - Ubuntu 24.04 and 26.04 (socket activated, `ssh.socket` with `ListenStream=0.0.0.0:22` and `[::]:22`): after editing `Port`, run `systemctl daemon-reload && systemctl restart ssh.socket`. The `sshd-socket-generator` turns `Port` into socket settings.
5. Check `ss -tlnp | grep 2222`. Test from the laptop: `ssh -o ControlPath=none -p 2222 admin@host true`. Then update `Port` in Jerry's `~/.ssh/config` alias. Disarm the rollback.
6. Clean up: `ufw delete allow 22/tcp` (or `ufw delete limit 22/tcp`), remove 22 at the provider, set fail2ban `port = 2222`, and remove 22 from any nftables file.
7. Re-check external port probes in monitoring (area 6), and re-run F16 and F28 with the new allowlist.

**Kind:** one-time per change. **Automation:** script (Jerry can do all host-side steps). The provider firewall is human, or API. **Priority:** recommended (only if the port changes).

**Debian vs Ubuntu.** Step 4 differs (socket activation on Ubuntu).

**Pitfalls.**
- The `OpenSSH` ufw app profile always means 22 (F7).
- A multiplexed master connection hides failures (F8).
- Closing 22 before 2222 is proven is the classic lockout.

**Sources:** [S3]. `ssh.socket` and `sshd-socket-generator` from openssh-server 10.2p1 (Ubuntu). fail2ban `jail.conf`.

## F27. Docker publishes ports around ufw (known trap)

**What and why.** Docker is not planned, but if it is ever installed, its published ports (`-p 8080:80`) bypass ufw. Docker's docs say: "traffic to and from that container gets diverted before it goes through the ufw firewall settings", and "Packets are routed before the firewall rules can be applied, effectively ignoring your firewall configuration" [S9]. Docker DNATs in the nat table and forwards the traffic. ufw's rules sit in the INPUT path, so they never see it.

**How (if Docker ever appears).** Publish only on loopback (`-p 127.0.0.1:8080:80`). Filter in the `DOCKER-USER` chain if a port must be public (own knowledge; not on the page that was fetched). Re-run F16 and `nft list ruleset` after installing Docker. Docker's nftables backend is still experimental according to the same docs page. Docker also changes the FORWARD policy and enables `ip_forward` (own knowledge).

**Kind:** one-time (only if Docker is installed). **Automation:** human awareness, plus F28 flags new nft tables or listeners. **Priority:** optional (not applicable now).

**Debian vs Ubuntu.** Same.

**Pitfalls.** `ufw status` looks fine while a container port is open to the world. Only an outside port scan or F16 shows it.

**Sources:** [S9].

## F28. Ongoing firewall drift check (script and timer)

**What and why.** Nothing standard checks that the firewall is still what you set up. An accidental rollback, a package that enables a service, Docker, or a manual `nft flush` can all change it silently.

**How.** A script, for example `/usr/local/sbin/fw-check`, run by a daily systemd timer and on demand by Jerry. It exits non-zero and prints the reason if:
- `ufw status verbose` is not `Status: active`, or the defaults are not `deny (incoming), allow (outgoing), deny (routed)`, or the rule list is not exactly the expected set (SSH port and 443/tcp, v4 and v6).
- `nft list tables` contains tables other than the expected ones (`ip filter`, `ip6 filter`, `inet f2b-table` or `ip/ip6 sshguard`).
- `systemctl is-enabled nftables` is `enabled` on a ufw box.
- `ss -H -tulpn` shows a non-loopback listener outside the allowlist (F16).
- the F23 fail2ban checks fail.

The alert path belongs to area 6. Optionally, an outside probe from the laptop (Jerry) checks that 22 and 443 are open and that a random port like 8080 is closed.

**Kind:** ongoing. **Automation:** script or timer (daily). **Priority:** recommended.

**Debian vs Ubuntu.** Same, except that `/var/log/ufw.log` exists only on Ubuntu, so the script should use the journal.

**Pitfalls.** Keep the allowlist in one place (Jerry's config) so a port change updates both the firewall and the checker.

**Sources:** own design. The commands are from [S3] and [S13].

## F29. Optional outbound restriction (SMTP)

**What and why.** Outbound stays open for Xray (F5). One narrow exception some people add: block outbound TCP 25, so that a leaked proxy credential cannot be used to send spam from your IP. Many providers already block port 25 by default (own knowledge).

**How.** `ufw deny out 25/tcp comment 'no outbound smtp'`. Do this only if area 6 does not send mail directly over port 25. Submission ports 465 and 587 to a relay still work.

**Kind:** one-time. **Automation:** built-in. **Priority:** optional.

**Debian vs Ubuntu.** Same.

**Pitfalls.** It breaks alert mail sent directly to MX servers. Blocking the cloud metadata address (`169.254.169.254`) at the firewall can break cloud-init on some providers. Use Xray routing rules for private ranges instead (area 5).

**Sources:** own knowledge.

---

## Debian vs Ubuntu: quick differences for this area

- ufw: Ubuntu has it installed and inactive. Debian needs `apt install ufw`. The version (0.36.2) and the defaults are the same.
- `auth.log`: exists on standard Ubuntu 24.04 and 26.04 (rsyslog is recommended by `ubuntu-minimal`). It is absent on Debian 12 and 13. Use `backend = systemd` everywhere anyway.
- fail2ban defaults: bookworm needs `backend = systemd`, `python3-systemd` and `banaction = nftables` added by hand. Noble applies `backend = systemd` to all jails, which breaks recidive unless you set `backend = auto`. Trixie and resolute set it for `[sshd]` only.
- OpenSSH `PerSourcePenalties`: present on Debian 13 and Ubuntu 26.04 only.
- sshd on Ubuntu is socket-activated (`ssh.socket`). Port changes need `daemon-reload` and `restart ssh.socket`.
- ufw logs: on Ubuntu also in `/var/log/ufw.log`. On Debian, only in the journal.

## Cross-area notes (for the other researchers)

- Area 1: the console fallback needs a password for some user. Jerry's `~/.ssh/config` should use `IdentitiesOnly yes` and `ControlMaster`/`ControlPersist`, and the verification steps must bypass the master (`-o ControlPath=none`). Ubuntu's socket-activated sshd needs `systemctl daemon-reload && systemctl restart ssh.socket` after a port change. `PerSourcePenalties` defaults exist on OpenSSH 9.8 and later.
- Area 4: on Debian, ufw and fail2ban logs live only in the journal, so journald size limits matter. fail2ban keeps `/var/log/fail2ban.log` and `/var/lib/fail2ban/fail2ban.sqlite3`.
- Area 5: Xray needs only TCP 443 inbound and unrestricted outbound. No `ip_forward` is needed. API and stats ports must stay on loopback. The missing UDP 443 (HTTP/3) is a fingerprint question, not a firewall one. Block private and metadata ranges in Xray routing, not in the firewall.
- Area 6: alert on F23 and F28 failures. Probe 22 and 443 from outside. Ping must stay allowed for ICMP checks.
- Area 3: CrowdSec would add a third-party repository that unattended-upgrades skips by default. Keep fail2ban and ufw settings in `.local` and drop-in files so conffile prompts never block upgrades.

## Sources

- [S1] Ubuntu 26.04 LTS release notes: https://documentation.ubuntu.com/release-notes/26.04/ (release 2026-04-23, support to April 2031). Also https://discourse.ubuntu.com/t/ubuntu-26-04-1-lts-released/86808
- [S2] Ubuntu Server docs, Firewalls: https://ubuntu.com/server/docs/how-to/security/firewalls/ ("ufw by default is initially disabled")
- [S3] ufw(8) manpage: https://manpages.ubuntu.com/manpages/resolute/man8/ufw.8.html. Also verified from `ufw_0.36.2-6_all.deb` (noble) and `ufw_0.36.2-9build1_all.deb` (resolute) downloaded from http://archive.ubuntu.com/ubuntu/pool/main/u/ufw/: `/etc/default/ufw`, `ufw.conf`, `before.rules`, `before6.rules`, `user.rules`, `backend_iptables.py`, `ufw.service`
- [S4] Debian package tracker: https://tracker.debian.org/pkg/ufw, https://tracker.debian.org/pkg/fail2ban, https://tracker.debian.org/pkg/sshguard
- [S5] Debian stable release info: https://www.debian.org/releases/stable (13.8, 2026-11-21). Trixie announcement: https://www.debian.org/News/2025/20250809
- [S6] Bookworm security support handed to LTS: https://www.debian.org/News/2026/20260712.en.html (regular support ended 2026-07-12, LTS until 2028-06-30)
- [S7] Debian bug #1037437, sshd jail broken without rsyslog on bookworm: https://groups.google.com/g/linux.debian.bugs.dist/c/nOsQs2RW1bA (bugs.debian.org/1037437)
- [S8] fail2ban Debian changelog: https://metadata.ftp-master.debian.org/changelogs//main/f/fail2ban/fail2ban_1.1.0-8_changelog. Package files verified from `fail2ban_1.0.2-3ubuntu0.1_all.deb`, `fail2ban_1.1.0-8_all.deb` and `fail2ban_1.1.0-9_all.deb` (http://archive.ubuntu.com/ubuntu/pool/universe/f/fail2ban/)
- [S9] Docker docs, Packet filtering and firewalls: https://docs.docker.com/engine/network/packet-filtering-firewalls/
- [S10] CrowdSec, Install on Linux: https://docs.crowdsec.net/u/getting_started/installation/linux
- [S11] CrowdSec, Community Blocklist: https://docs.crowdsec.net/docs/central_api/community_blocklist
- [S12] OpenSSH 9.8 release notes (PerSourcePenalties): https://openssh.com/txt/release-9.8. `sshd_config(5)` verified from `openssh-server_10.2p1-2ubuntu3.8_amd64.deb`
- [S13] nft(8) manpage: https://manpages.debian.org/trixie/nftables/nft.8.en.html. Verified locally from nftables 1.0.9. The F14 ruleset was syntax-checked and loaded in a throwaway network namespace
- [S14] Debian wiki, nftables: https://wiki.debian.org/nftables (not re-fetched)
- [S15] RFC 4890, ICMPv6 filtering recommendations: https://www.rfc-editor.org/rfc/rfc4890. RFC 8201 (IPv6 PMTUD): https://www.rfc-editor.org/rfc/rfc8201
- [S16] Debian 12 release notes, chapter 5 (system logging, rsyslog no longer installed by default): https://www.debian.org/releases/bookworm/amd64/release-notes/ch-information.en.html (not re-checked during this research; stated from own knowledge)
- [S17] Hetzner Cloud Firewalls FAQ: https://docs.hetzner.com/cloud/firewalls/faq/ (stateful; no inbound rules means drop all inbound; any outbound rule turns on implicit deny for outbound; NDP ICMPv6 not affected)
- [S18] Ubuntu archive package indexes for resolute (`dists/resolute*/{main,universe}/binary-amd64/Packages.xz` on http://archive.ubuntu.com/ubuntu/). Metapackage relations: `ubuntu-minimal` Recommends `rsyslog`; `ubuntu-standard` Recommends `ufw` and Depends `nftables`
- [S19] Launchpad bug 2055114, fail2ban on Python 3.12 (noble): https://bugs.launchpad.net/ubuntu/+source/fail2ban/+bug/2055114 (cited from the package changelog)
- [S20] XTLS REALITY: https://github.com/XTLS/REALITY (own knowledge, not re-checked)
- [S21] jail.conf(5) and fail2ban-client(1), read from the fail2ban 1.1.0-8 package
- [S22] sshguard documentation: https://www.sshguard.net/docs/ (not fetched). Package files verified from `sshguard_2.4.2-1`, `2.4.3-1` and `2.5.1-2` (http://archive.ubuntu.com/ubuntu/pool/universe/s/sshguard/)
