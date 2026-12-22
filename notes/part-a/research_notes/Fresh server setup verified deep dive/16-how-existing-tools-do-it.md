# How existing tools set up a server (source reading) (topic 16)

Status: finished, 2026-12-22. 44 repositories read at the commits listed at the end (40 tools and guides, 4 for evidence), plus the full commit history of 13 of them.

Labels: **verified** = read in the source file or page that is named. **own knowledge** = not checked. **inference** = my conclusion. Nothing was run. No installer was started, not even in a container.

## Summary for the report

**The field.** VPN and proxy installers set up their service and leave the operating system alone. Hardening tools set up the operating system and know nothing about a proxy. Only Algo does both. A server made with 3x-ui, Marzban, Amnezia or Outline has no SSH hardening, no closed firewall, and with one exception no automatic reboot. That gap is the reason for Jerry.

**Statement 1, "the setup must not become a liability", means here:**

- Most past incidents came from things Jerry does not have: a panel on a public port and a fixed first password. Keep it that way.
- What Jerry shares with these tools is the download. Four popular scripts still switch the TLS check off for files that run as root. Only four tools carry their own hashes. Keep the hash in Jerry's repository, not next to the file.
- Constants that can be seen before a login identify a tool: Algo's port 4160, a certificate for 36,500 days, a set of panel ports. Public scanners search for such signs. So: distribution default, or random per server.
- Leave nothing on the server that asks a third party for new code. An hourly updater with root rights is a hole that opens when the project changes hands.

**Statement 2, "fire once and forget", means here:**

- Only Outline on DigitalOcean and the dead Streisand turn the automatic reboot on. Every other tool leaves a forgotten server with an old kernel. For Jerry it is a must.
- Things that work until the first reboot are the most common late failure. End the setup with a reboot and test again. No tool does it.
- No tool watches the server from outside, sends a sign of life, or tests a restore. For a box that can be rebuilt, these are nice to have, not a must.

**Copy:**

- Second login before the old way closes (du_setup), but opened by Jerry itself, with the way back on a timer on the server. Nobody has the timer.
- New config next to the old one, test, swap, look, put the old one back (Amnezia).
- Wait for cloud-init (Algo) and for both apt locks (angristan's OpenVPN script).
- One line per step, the log only on failure (Outline).
- Hash list in the own repository (Hiddify).

**Avoid:**

- A failed check that changes something, an empty answer that means yes, a mark "installed" before the end.
- `/etc/sysctl.conf`: Debian 13 and Ubuntu 26.04 ignore it at boot. Seven tools still write it.
- `passwd -d`: it makes an empty password, not a locked one.

**Preflight.** Nearly all failures on a first run can be seen in five seconds with read-only commands: container, release, locks, sudo, memory, port 443, existing firewall rules, IPv6, DNS. Section 9 has one script for all of them.

**Wording.** Take Algo's question before the first change and geerlingguy's first sentence as models. The licence already excludes the warranty. Section 10 has drafts.

## Corrections to round 1

- Round 1 (07-baselines-tools.md, A10, 3x-ui column, "Runs as") said: the unit has "`NoNewPrivileges=yes`, `ProtectSystem=full`, no `PrivateTmp`" | Correct: since 2026-10-05 it also has `ProtectKernelTunables`, `ProtectHome=read-only`, `RestrictAddressFamilies`, `UMask=0077`, four capabilities and, from the installer, a system call filter. It still runs as root | Source: `x-ui.service.debian` at `78741a4`, commit `b42a1c0` in [3x-ui](https://github.com/MHSanaei/3x-ui)
- Round 1 (07-baselines-tools.md, A10, 3x-ui column, "Extra system changes") said: "panel served over plain HTTP if TLS is skipped" | Correct but too mild: an install **without a terminal** gives plain HTTP on all interfaces by default ("Cloud images must stay reachable on their public interface."). With a terminal the default is a certificate for the address, and after "skip" the installer asks if it should listen on loopback only, default no | Source: `install.sh`, around line 1703
- Round 1 (07-baselines-tools.md, A10, 3x-ui column, "Skips") said: the ufw menu can lock you out of SSH on a custom port | Correct, and it locks you out of the panel as well: the menu opens 2053 and 2096, but the installer gave the panel a random port | Source: `x-ui.sh`, lines 1861 to 1868; `install.sh`, line 757
- Round 1 (07-baselines-tools.md, A10, 3x-ui column) did not mention download checks | Correct: SHA-256 of its own archive since 2026-09-03, and a missing hash stops the install since 2026-12-21. The hash comes from the same release as the file | Source: commits `f294e18`, `2789cae`
- Round 1 (07-baselines-tools.md, A3) said: use dev-sec's code as "the reference for *what* to set" | Correct for the values, not for the method: the SSH role replaces the whole `sshd_config`, and its template has no `Include` line. After that role, drop-ins such as `00-hardening.conf` (3.9) are dead. The role also masks `ssh.socket` | Source: `roles/ssh_hardening/templates/opensshd.conf.j2`, `tasks/disable-systemd-socket.yml` at `184fb41` in [dev-sec](https://github.com/dev-sec/ansible-collection-hardening)
- Round 1 (07-baselines-tools.md, A9) said: pyinfra is "the upgrade path" for Jerry | Correct, with a catch: for an unknown host key its default is `accept-new`, and this default wins over `StrictHostKeyChecking yes` in the user's `~/.ssh/config` | Source: `connectors/ssh.py`, `sshuserclient/client.py` at `b416f5f` in [pyinfra](https://github.com/pyinfra-dev/pyinfra)
- Round 1 (07-baselines-tools.md, A7, suggested order) said: upgrade before the user, SSH and the firewall | Already corrected in the topic 17 notes. Support from the field: both konstruktoid projects close the firewall before the upgrade, and Algo does the access part in cloud-init before anybody logs in | Source: section 2
- Round 1 (07-baselines-tools.md, A10, "Gotchas") said: scripts that append to `/etc/sysctl.conf` lose their settings on Debian 13 | Correct, and the same on Ubuntu 26.04 (topic 21 notes). Affected today: Outline's cloud scripts, hwdsl2 (partly repaired by its own boot job), 233boy, Hiddify's BBR script, jasonheecs, konstruktoid's script. Algo writes there as well, through the [default of its Ansible module](https://github.com/ansible-collections/ansible.posix/blob/main/plugins/modules/sysctl.py), but uses Ubuntu 22.04 | Source: section 9, table 9b
- Round 1 (00-checklist.md, 9.1, 9.4 and 10.2) said: alert channel, heartbeat and config backup are "must" | For this scope: opt. No setup tool read here has a heartbeat or an outside check, and a rebuild replaces the backup | Source: section 1; the priority is an inference

Round-1 claims that were marked "own knowledge" or unverified and are now confirmed:

- Marzban's development "has slowed" (07, A10): last commit 2025-01-09, installer 2025-03-09. PasarGuard is active (2026-11-17). Source: the repositories.
- "Many one-click scripts append to `/etc/sysctl.conf`" (07, A10): seven named above. Source: search over all clones.
- "`ufw allow ssh` means port 22 only" (07, A10) and "never the `OpenSSH` profile" (00, 4.6): four tools have this trap. Source: section 2.
- The panel of 3x-ui "runs as root (the unit comment says so on purpose)" (07, A10): still true. Source: `x-ui.service.debian`.
- Emitting a `#cloud-config` file "cuts the window during which root/password SSH is open" (07, A8): Algo does exactly this for all its cloud servers. The first line must be exactly `#cloud-config`. Source: `files/cloud-init/base.yml`, issue 14800.
- The pattern in 8.9 (test, backup, atomic move, restart, check): Amnezia has the same sequence plus the way back. Source: `xrayConfigurator.cpp`.

## Checklist rows

Existing items first, then 11 new ones. For existing items the note says what the field adds.

1.2 | Compare the host key fingerprint | must | once | human | value: the fingerprint, shown for comparison | verified | nobody does it; Amnezia, Algo and Streisand switch the check off. It matters most when the first login sends a password
1.4 | Read-only preflight, one script, last line `preflight=done` | must | once | script | command: section 9 | verified | three answers per check: good, bad, could not find out. The last one never starts a change
2.1 | Wait for `/var/lib/dpkg/lock-frontend` **and** `/var/lib/apt/lists/lock` before the first apt call | must | once | script | command: `lslocks -n -o COMMAND,PID,PATH` | verified | six tools wait or retry; Hiddify waits up to 900 s. Show who holds the lock
2.2 | `--no-install-recommends` for every package of the whole setup | must | once | script | command | verified | on Debian 13 `cron` brought the mail server exim4 (3x-ui, 2026-12-17)
2.3 | Small drop-in instead of an own copy of `50unattended-upgrades` | must | once | built-in | file | verified | Algo's own copy missed the ESM sources until 2026-11-12
2.7 | Automatic reboot on | must | ongoing | built-in | file: drop-in after `50unattended-upgrades` | verified | only Outline on DigitalOcean and Streisand do it; it is the biggest gap of the field
3.7 | Second, new login as the admin before the old way closes, opened by the tool | must | once | script | command | verified | du_setup asks the human to do it; nobody automates it
3.8 | Rollback timer on the server | must for SSH and firewall | once | script | command: `systemd-run` | verified | no tool has it. du_setup's way back dies with the terminal
3.9 | Drop-in, never the whole `sshd_config`, never a line at the end | must | once | script | file | verified | Algo and dev-sec replace the file and lose `Include`
3.12 | Refused logins tested from outside | must | once | script | command | verified | du_setup tests `root@localhost`, which always fails: a test that cannot fail
3.13 | SSH algorithm list | opt | once | built-in | nothing | verified | a fixed list makes all servers of a tool look alike; the default does not
3.16 | Other SSH port | opt | once | script | value: random per server, stored on your machine | verified | a fixed odd port names the tool (4160 is Algo, 141 is lockdown.sh). 22 says nothing
3.17 | Before root is locked: new login as the admin, then `sudo -n true` | must | once | script | command | verified | UBUNTU24-CIS has the same guard for sudo
4.1 | Stop when the image has own `REJECT` or `DROP` rules | must | once | script | command: `iptables-save`, `nft list ruleset` | verified | on Oracle images new rules landed behind the old `REJECT` and did nothing
4.6 | Open the real SSH port by number | must | once | built-in | command | verified | four tools have port 22 fixed in the code
4.8 | Test 443 from your machine; when it listens but does not answer, name the provider's firewall | must | once | script | command | verified | Algo's own help page explains its best known timeout with this
5.1 | Swap before the first upgrade on 1 GB | must on 1 GB | once | built-in | file | verified | builds were killed on small servers (Hiddify)
5.7 | Time zone UTC | rec | once | built-in | command | verified | Hiddify sets one country's zone, which says something about the admin
6.1 | Kernel settings only in `/etc/sysctl.d/` | must | once | built-in | file | verified | `systemd-analyze cat-config sysctl.d` shows what is read at boot
7.10 | No third-party apt source | must | once | script | nothing | verified | unattended-upgrades ignores it, so it gets old in silence (OpenVPN, Docker)
8.1 | Port 443 is free | must | once | script | command | verified | a taken port means the server is not new: stop and name the program
8.2 | Version and SHA-256 in Jerry's repository | must | ongoing | script | value | verified | a hash from the same release finds broken files, not attackers
8.3 | Download on your machine, check, upload over SSH | rec | once | script | command | verified | the server then needs only the distribution's mirror. GitHub is not reachable from every server
8.6 | Test the service under its final sandbox, with every feature you offer | must | once | script | command | verified | 3x-ui and Algo both had to repair a sandbox that stopped their own service (October and November 2026)
8.9 | Config change with a way back and three clear results: nothing changed, old one restored, needs you | must | ongoing | script | command | verified | Amnezia's sequence, see section 3. Add: does 443 answer?
9.1 | Alert channel | opt | once | human | nothing | verified | no setup tool has one by default. Not needed for a box that is rebuilt
9.3 | One outside check on 443 | rec | ongoing | human | nothing | verified | cheapest sign that the box is gone
9.4 | Heartbeat | opt | ongoing | built-in | nothing | verified | nobody does it
10.2 | Config backup from the server | opt | ongoing | script | nothing | verified | keep your client list and settings on your machine instead
11.1 | Reboot as the last step, then all checks again | must | once | script | command | verified | at least four tools had bugs that only the first reboot showed (table 9b)
NEW | Say what will be replaced, that there is no undo, and let the admin type the server's address | must | once | human | command | verified | model: Algo's question before a local install. "No" must leave the server untouched
NEW | No question on the server: every answer is collected before the first change; an empty answer or a closed terminal means stop | must | once | script | nothing | verified | 3x-ui deleted certificates after an empty answer, angristan's menu loops at full load
NEW | A mark "setup not finished" as the first change, removed as the last | rec | once | script | file: root only | verified | angristan marks "installed" before the service starts. A person who logs in later sees the truth
NEW | Lock on the server while Jerry works: `mkdir` under `/run`, with name and start time | rec | once | script | command | verified | Kamal's pattern. A reboot clears it
NEW | Never `passwd -d`. Use `adduser --disabled-password`, check with `passwd -S <admin>` (must show `L`) | must | once | script | command | verified | an empty password lets everybody in on the console: Ubuntu has `nullok` in `common-auth`
NEW | List of listening ports before and after each package step; anything new stops the run | rec | once | script | command: `ss -Hltnup` | verified | packages brought exim4 and firewalld with them
NEW | No container runtime and no updater that fetches foreign code as root | must | ongoing | script | nothing | verified | Watchtower, `latest` and nightly scripts turn one lost account into all servers
NEW | After every stop, one of two sentences: "Nothing was changed." or "Half done: run again, or delete the server." | rec | once | script | nothing | verified | Algo and Amnezia do the first
NEW | README: a list of lines that start with "Does not" | rec | once | human | nothing | verified | Algo's "Anti-features". Draft in section 10
NEW | README: the one address of the project, and what Jerry never does (panel, passwords on, foreign key) | rec | once | human | nothing | verified | FirewallFalcon Manager was a hostile "free tool" on at least 650 servers
NEW | No code from hwdsl2 or from repositories without a licence; a file `THIRD_PARTY.md` for everything else | must | ongoing | human | file | verified | CC BY-SA 3.0 does not fit the AGPL

## 1. Comparison: what each tool does, what nearly all do, what nobody does

### Takeaway

There are two kinds of tools, and they hardly overlap. **VPN and proxy installers** set up their own service and leave the operating system alone. **Hardening tools** set up the operating system and know nothing about a VPN. Only Algo (and the dead Streisand) does both. A box that was set up with one of the popular panels has no SSH hardening, no closed firewall and no automatic reboot. That gap is Jerry's reason to exist.

### Cited Findings

Everything in this section is **verified** in the source at the commits in "Repositories read". Details per tool are in section 12.

How to read the two tables: "–" means the tool does nothing there. "own rule" means it only opens its own port. "menu" means it happens only when the admin picks it later.

**Table 1a. VPN and proxy installers**

| Tool | SSH | Users | Firewall | OS updates | Reboot | Kernel settings | Time | Swap | Logging | Download check | Lockout protection | Second run |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Amnezia | – | checks sudo | own rules, no default policy | button | button | ~20 values, gone after a reboot | – | – | – | none, `latest` images | – (touches no SSH) | replaces the container, keeps the keys |
| Algo (new cloud server) | whole `sshd_config`, port 4160, keys only | `algo`, sudo without password | input DROP, IPv4 and IPv6 | upgrade at once, then automatic | after setup if needed. Later: off by default | forwarding | – | – | 7 days, VPN lines filtered | apt only, lock file for its own Python packages | waits for the new port, no way back | made for it (Ansible) |
| Outline, script | – | – | prints what to open | container updates every hour | – | – | – | – | Docker `local` driver | none, tag `stable` | – | stops: the name is in use (the older copy asks "replace?") |
| Outline, DigitalOcean | **password login on** | – | **`ufw disable`** | as above, plus what the image does | automatic: on | BBR in `/etc/sysctl.conf` | – | – | as above | none | – | – |
| Kamal | – | adds the user to group `docker` | – | – | – | – | – | – | – | `get.docker.com`, unchecked | – | "docker is there" ends it |
| angristan WireGuard | – | – | own rule in whatever is active | – | – | forwarding | – | – | – | apt only | – | menu: add, remove, uninstall |
| angristan OpenVPN | – | – | same | – | – | forwarding | – | – | – | **SHA-256 in the script**, apt key with `signed-by` | – | menu |
| hwdsl2 IPsec | – | – | own rules, fail2ban for SSH | – | – | forwarding, BBR, buffers in `/etc/sysctl.conf` | – | – | adds rsyslog | none, compiles source as root | fail2ban with its defaults | writes again, keeps `.old-<date>` |
| Nyr WireGuard | – | – | own rule | – | – | forwarding | – | – | – | apt only (none in containers) | – | menu |
| PiVPN | – | asks who keeps the files | own rule in ufw or iptables | **asks, default yes** | asks | forwarding | – | – | – | partly (key from its own clone) | – | update, repair, reconfigure |
| 3x-ui | – | – | menu: ufw with fixed ports | – | – | menu: BBR in `sysctl.d` | – | – | – | SHA-256 from the same release | – | staging folder, old version comes back on failure |
| Marzban, PasarGuard | – | – | – | – | – | – | – | – | – | none, `latest` | – | asks "override?" |
| Hiddify | warns about passwords | panel user, sudo for one script | own rules, no default policy | removes needrestart | – | 24 values, BBR | sets a **country's** time zone | temporary, for its own build | journal cap, logrotate | **SHA-256 list in the repository** | – | whole installer runs at every boot |
| v2ray-agent | – | – | own rule | – | – | menu: third party's kernel script | – | – | – | none, README switches TLS checking off | – | menu |
| 233boy Xray, sing-box | – | – | – | – | – | BBR in `/etc/sysctl.conf` | **NTP on** | – | – | **TLS check off**, no hash | – | "already installed" |
| fscarmen sing-box | – | – | own rule before the first REJECT | – | – | – | – | – | – | **TLS check off**, mirrors, no hash | – | menu |
| Xray-install | – | service user `xray` | – | – | – | – | – | – | log folder | SHA-256 from the same release | – | update in place |
| Streisand (dead) | keys only, ciphers | – | ufw, default deny | upgrade, automatic | automatic: on, 00:00 | yes | – | – | off for privacy | **GPG keyring in the repository** | – | "make a new server" |

**Table 1b. Hardening tools and setup scripts**

| Tool | SSH | Users | Firewall | OS updates | Reboot | Kernel settings | Time | Swap | Logging | Lockout protection | Second run |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dev-sec | whole file, checked first | expiry, system accounts | writes defaults, does not turn ufw on | "will not" | – | ~50 values | – | – | auditd | syntax check, a warning in the README | yes, except after a port change |
| konstruktoid role | drop-in, checked first | removes, locks | ufw, in **and** out | automatic, security | off | yes | yes | – | journald, auditd | only listed networks may use SSH (default: private ones) | yes |
| konstruktoid script | `sed`, not checked | locks root | ufw first | one upgrade | prints a hint | yes | yes | – | journald, auditd | "Read the code" | "*not* idempotent" |
| geerlingguy.security | lines, checked one by one | sudoers | separate role | automatic, security | off (03:00 if on) | – | – | – | – | syntax check | yes |
| UBUNTU24-CIS | checked first | many rules | ufw, SSH rule first | – | skipped, with a warning | yes | chrony | – | auditd, rsyslog or journald | **checks the sudo password before sudo asks for one** | yes |
| debian-cis | per check | per check | per check | a check | – | yes | a check | – | yes | audit first, backup of each file | yes |
| du_setup | drop-in, checked | asks | ufw | upgrades twice. Automatic: asks, **default no** | asks | asks | chrony | yes | journal | **second terminal, two ports, rollback** | says so in the README |
| DigitalOcean script (2018) | root by key only, checked | `sammy` | ufw | – | – | – | – | – | – | syntax check | – |
| jasonheecs | `sed`, not checked | asks | ufw | – | – | swappiness | yes | 2 × RAM | – | – | – |

**Download check in this group.** Nearly everything comes from the distribution through apt. Three exceptions: UBUNTU24-CIS loads its audit program with a pinned SHA-256 (section 4), konstruktoid's role can load a `moduli` file from a `main` branch without a check (off by default), and du_setup runs the install scripts of CrowdSec and Tailscale as root when the admin picks them.

### Inferences

**The consensus core of the VPN installers.** Most of them do most of these steps, in this order, and little else:

1. Stop if not root, and if the release is unknown.
2. Ask a third-party website for the public address. Fourteen of the tools do, Nyr's script over plain HTTP.
3. `apt-get update`, then install a handful of packages.
4. Create fresh keys or a random secret on the server.
5. Open their own port in the firewall that is already there. Only Algo and Streisand set a default policy.
6. Turn on forwarding or BBR.
7. Enable a unit or a container with automatic restart, create the first user, print a link or a QR code.

Jerry does not need step 2: it already knows the address, because it connects to it.

**The consensus core of the hardening tools.** No root login (the DigitalOcean script still allows it with a key), no password login, a syntax check with `sshd -t` or `sshd -T` before the restart (missing in konstruktoid's script and jasonheecs), an SSH rule before the firewall is turned on, sysctl values against redirects and source routing.

**What both groups leave out.** No tool watches the server from outside or sends a sign of life. No living VPN installer touches SSH, with two exceptions: Algo hardens it, and Outline's DigitalOcean script turns password login on.

**Steps that only one tool does, and why**

| Step | Who | Reason they give, or that the code shows | For Jerry |
| --- | --- | --- | --- |
| Second terminal, up to three tries, then back to the old settings | du_setup | "Maintain out-of-band console access in case of SSH lockout" | Copy, but let Jerry open the second connection itself, and put the way back on the server |
| Put the access part into cloud-init user data | Algo | The first login is already the hardened one: no weak minutes | Best answer for the first minutes, where the provider has a user-data field. Optional |
| Checks that sudo has a password before it makes sudo ask for one | UBUNTU24-CIS | "It can break access" | Copy the idea: test the end state before you remove the old state |
| The user has to change the config file first | konstruktoid script | Proof that somebody looked | Copy in a better form: show the plan, then ask |
| Wait for cloud-init (`result.json`) | Algo | The image is still busy when SSH answers | Copy (topic 05 has the details) |
| Test the port through the public name | Outline, v2ray-agent | The provider's firewall is the usual cause | Copy, from the admin's machine, where it is a real test |
| Raw table rule against one kernel bug | Amnezia | CVE-2026-98432, for people who do not update | Do not copy: install the fixed kernel and reboot |
| Random private network that avoids popular ones | PiVPN | Clash with the client's home network | Not needed for a proxy |
| Bind to loopback when no certificate is set | Marzban | A forgotten setting must fail closed | Copy as a rule |
| Hash list of all downloads in the repository | Hiddify | – | Copy |
| Reads the version to install from its repository | fscarmen, hwdsl2 | The author can hold back a broken release | Only with a hash next to the version |
| Lock on the server while it works | Kamal | Two admins at once | Copy (`mkdir` is atomic) |
| Whole installer again at every boot | Hiddify | Repairs itself | Do not copy. See section 3 for what it broke |
| Fixed SSH key of the developers | Hiddify | Remote help | Never |

**Checklist items that no VPN or proxy installer read here does**

| Round 1 item | Status in the hardening tools | Verdict for a throwaway proxy box |
| --- | --- | --- |
| 1.2 compare the host key fingerprint | nobody | Keep. It costs one line in the README and one question |
| 3.7 log in anew before the old way is closed | du_setup only, by hand | Keep, and automate |
| 3.8 rollback timer on the server | **nobody at all** | Keep. It is cheap and Jerry would be the first |
| 3.12 try the forbidden logins | du_setup, with a test that cannot fail | Keep, from the admin's machine |
| 5.1 swap | du_setup, jasonheecs | Keep for 1 GB machines |
| 9.3, 9.4 outside monitor, heartbeat | nobody. The Telegram bot of 3x-ui is off by default and dies with the server | Nice to have. One outside check on port 443 is enough |
| 10.x backup of the server's setup | du_setup (rsync). The panels save only their own database: Marzban and 3x-ui to Telegram, Hiddify in a local folder | Overkill for a box that can be rebuilt. Keep the client list on the admin's machine |
| 11.1 reboot test as the last step | nobody. Algo reboots in the middle and waits for the connection. PiVPN and du_setup only offer a reboot | Keep. It finds what works only until the first automatic reboot |
| 12.x reviews | nobody | Drop for this scope |

### Gaps

- Hiddify's rule file is written by the panel from its database. "No default policy" comes from the helper functions and a search for `-P`, not from a rendered file.
- `du_setup` was read in the parts for SSH, firewall and order. Its backup, mesh VPN and CrowdSec parts were only skimmed.
- The CIS roles were read for access, firewall, reboot and preflight tasks, not for all 333 controls.

## 2. Order and lockout safety: when do they touch SSH, the firewall, updates and reboots?

### Takeaway

Only konstruktoid's two projects close the firewall before the long upgrade, and only Algo hardens the login before the first login happens. For the lockout itself, one tool of about thirty asks for a second login, and **none has a timer on the server that undoes a bad change**. Everything else is a syntax check, which does not catch the usual lockouts.

### Cited Findings

**Order, where a tool does more than one of the steps. verified**

| Tool | Order |
| --- | --- |
| Algo, new server | cloud-init: upgrade, user, key, sshd with new port, old firewall off, sshd restart. Then over the new login: upgrade again, reboot if needed, automatic updates, packages, firewall, sysctl, VPN |
| Outline on DigitalOcean | password login on, `ufw disable`, automatic reboot on, BBR, VPN |
| Streisand | upgrade, automatic updates, sshd, most services, then the firewall |
| konstruktoid script | **firewall first**, then upgrade, then everything else, sshd near the end, no reboot |
| konstruktoid role | firewall early, sshd in the middle, automatic updates, reboot off |
| du_setup | packages and upgrade, user, firewall, fail2ban, sshd with test, automatic updates, second upgrade, reboot offered at the end |
| DigitalOcean script | user and key, sshd, firewall |
| jasonheecs | user and key, sshd file, firewall, swap, time, **sshd restart last** |
| UBUNTU24-CIS | in the order of the CIS sections: firewall (4) before sshd (5) |
| Amnezia, Outline script, angristan, Nyr, PiVPN, hwdsl2, 3x-ui, Marzban | none of the four steps |

**How they protect the admin from a lockout. verified**

| Protection | Who | What it catches | What it misses |
| --- | --- | --- | --- |
| `sshd -t` or `sshd -T` before the restart | dev-sec, konstruktoid role, geerlingguy, UBUNTU24-CIS, du_setup, DigitalOcean script. Not Algo: a mistake in its template would only show up as a timeout | typing errors in the file | wrong user name in `AllowUsers`, missing key, wrong rights on the home folder, closed port, a drop-in that wins |
| SSH rule before "enable" | all that enable a firewall | the plain mistake | a different SSH port: `ufw allow ssh`, `OpenSSH` and "22" are fixed in 3x-ui, jasonheecs, the DigitalOcean script and geerlingguy.firewall |
| Wait for the new port before going on | Algo | user data that did not run | the server stays half set up |
| Check that sudo can work before it needs a password | UBUNTU24-CIS | sudo lockout | – |
| Ask for a second terminal, keep the old port open, go back after three failed tries | du_setup | nearly everything | a session that dies in between |
| Remove the old way only after the new one worked | nobody | – | – |
| Timer on the server that puts the old state back | nobody | – | – |

**Real lockouts and near misses caused by the tools themselves. verified**

- Algo, [issue 14800](https://github.com/trailofbits/algo/pull/14801) (2025-08-03): DigitalOcean's cloud-init reported "Unhandled non-multipart (text/x-not-multipart) userdata" and skipped the file that sets port 4160. SSH stayed on port 22 while Algo waited on 4160. The fix logs in on port 22 and applies the setting by hand. Commit `c495307`.
- du_setup changed the firewall only for the new port at first. Commit `1651ad6` (2025-10-19) "add ufw rule for current ssh port", commits `060cbce` and `1edb75d` (2025-10-17) teach the rollback which port was used before and that `ssh.socket` needs its own override. So even the only tool with a rollback had to learn these three things after the first release.
- 3x-ui, commit `4aa9a38` (2026-10-03, #6688): on CentOS 7 `fail2ban` brings `firewalld` along, which starts at the next boot and would block the panel's port. The script now switches it off. A package that arrives with another one can bring its own firewall.
- konstruktoid role: with the default `sshd_admin_net` (two private networks) and a rented server, SSH is closed for everybody. The README names the default in its table, the first example in it sets the value.
- vps-harden (2020): the test "is there a key?" is `[ -n "/root/.ssh/authorized_keys" ]`, which is always true.

**Reboot. verified**

- Automatic reboots after the setup: on in Outline's DigitalOcean script (no time set, so at once after the update) and in Streisand (00:00). Off by default in Algo (06:00 when on), geerlingguy.security (03:00), konstruktoid's role (2:00 plus up to 20 random minutes). PiVPN says it in a dialog: "It will NOT automatically reboot the server".
- Only Algo reboots inside the setup when the upgrade asks for it, and continues afterwards. pyinfra shows how to start a reboot over SSH without a false error: `( sleep 1 && reboot ) </dev/null >/dev/null 2>&1 &`, then compare the uptime.
- In 2025 Algo had to take the upgrade and reboot out of its "add a user" command again. Commit `a7b9b61` (2025-11-28): it "caused unexpected disconnections for all VPN clients". A command for one small thing must not trigger the big steps.

### Inferences

- The syntax check gives a false feeling of safety. Of the lockouts listed here, `sshd -t` would have caught none.
- The safe order for Jerry, from all of this: preflight, wait for cloud-init and apt, user and key, **new login as that user from the admin's machine**, SSH file with a timer behind it, second new login, firewall with the same timer, then the long upgrade, reboot, and all checks again. Topics 01, 02 and 17 came to the same order from other sides.
- A rollback that lives in the admin's shell protects from a wrong answer, not from a lost connection. The timer has to run on the server (`systemd-run --on-active=…`), and Jerry has to stop it only after the new login worked.
- The second login has to be a real new connection, without the shared control socket (round 1 item 3.7).

### Gaps

- No tool gives numbers on how often its users lock themselves out.
- I read the order from the code. Handlers in Ansible run at the end of a play, so the real moment of an sshd restart in the roles can be later than the task list suggests.

## 3. When a step fails halfway, and what a second run does

### Takeaway

Nearly all tools stop where they are and leave the server half done. A few go on and say "finished" although a step failed. The good patterns are small: a clear step name, one log file that stays only when something went wrong, a mark that is written **last**, and a second run that finds what is already there. The worst bugs of this group came from second runs, not from first ones.

### Cited Findings

**A step fails. verified**

| Tool | What happens |
| --- | --- |
| Outline script | `set -euo pipefail`. Each step runs through `run_step`, which prints the name and then "OK". The full log is deleted when all went well and kept with its path printed when not. No undo. A TODO in the code admits: "if the script fails after docker run, it will continue to fail as the names shadowbox and watchtower will already be in use" |
| Algo | Ansible stops. `rescue` blocks print a hint for the likely cause. No undo. The README calls the servers "disposable" |
| Kamal, pyinfra | Run on all hosts, collect the errors, print all of them at the end |
| 3x-ui (since 2026-12-21) | Unpacks into a staging folder, checks the content, only then stops the old version. A trap on EXIT starts the old service again. Before that change the script "removed the running installation before they extracted the new archive, so a corrupt or truncated download left the server without a panel" (commit `2789cae`) |
| Hiddify | Goes on and collects names in `FAILED_STEPS`. Until 2026-12-03 only the parallel steps were counted: "a panel that failed to install … left a blank panel behind a successful install" (commit `ce4abd7`) |
| v2ray-agent | A trap puts the old configuration back when a reinstall fails. Output of `apt` goes to `/dev/null`, so the reason is gone |
| angristan | No `set -e`. OpenVPN version: `run_cmd_fatal` stops and prints the log path. WireGuard version: the mark "installed" (`/etc/wireguard/params`) is written before the service starts, so a later failure leaves a server that says "already installed" |
| hwdsl2 | No `set -e`, but `exiterr` after each important command. Every apt command gets a second try |
| Amnezia, install | Reads no exit codes. It searches the output for words such as `lock`, `not found` or `password is required`, and decides from that |
| Amnezia, **changing the proxy's settings later** | The best sequence of all tools, see below |
| du_setup | `set -euo pipefail` and a trap on ERR. Only the SSH and firewall part has an undo |
| dolegi/lockdown.sh | Goes on after every error |
| get.docker.com | `set -e`, no undo |

Of 21 shell installers read, 9 start with `set -e` or stricter (Outline, Marzban, Xray-install, du_setup, jasonheecs, DigitalOcean's script, get.docker.com, Dokku, and v2ray-agent in one part). The others go on after an error unless a line checks it.

**A config change with a way back. verified** (`client/core/configurators/xrayConfigurator.cpp`, function `uploadServerConfigAtomically`). Amnezia does this when the admin changes the settings of a running Xray server:

1. Upload the new file under another name (`server.new.json`).
2. `xray -test -config <new file>`. If it fails: delete the new file, change nothing, and say so: "Nothing was changed, the server keeps running with the previous settings."
3. Copy the old file to `.bak`, move the new one into its place with `mv`.
4. Restart, then look up to six seconds for the process.
5. Not running: put the `.bak` back, restart, look again. The user reads one of two clear messages: "The previous settings were restored and the server is running again", or "The server needs attention: check it over SSH".

Each script prints its own marker (`amnezia_apply=swapped`, `amnezia_restore=done`), and the app decides by the marker, not by the text of another program. Two weak spots: it only checks that the process exists, not that the port answers, and the first installation does not use this path.

**A second run. verified**

| How it is detected | Tools | Weak spot |
| --- | --- | --- |
| A file or a program is there | angristan (`params`), PiVPN (`setupVars.conf`), 233boy, Kamal (`docker -v`), Nyr (`wg0.conf`) | A half install counts as an install |
| A marker text in a changed file | hwdsl2 (`# Added by hwdsl2 VPN script` in `/etc/sysctl.conf`) | Also a constant that identifies the tool |
| A comment on each firewall rule | PiVPN, v2ray-agent, konstruktoid role | none: rules can be found, counted and removed exactly |
| `iptables -C … \|\| iptables -I …` | angristan, Hiddify | Operator order. Hiddify wrote `A \|\| B && C` and got a second copy on every run |
| State in a database | 3x-ui, Marzban, Hiddify | Old values win over new defaults |
| Ansible modules | Algo, dev-sec, geerlingguy, CIS | Shell steps inside the roles |
| Audit, then change | debian-cis | none |

**What second runs broke in the field. verified**

- Hiddify runs its whole installer at every boot and every update. One commit of 2026-12-16 (`85c65df`, "a re-run on a working server … disturbs nothing") lists what that did before: an interrupted update "wiped the database, keys and backups"; at boot, before the network was up, the DNS check failed and the script rewrote the network configuration; it killed the database server that systemd was just starting. A second commit of the same day (`bf2fa9a`): the installer ran `pkill -9 redis-server` to stop the distribution's Redis and killed its own as well, on every boot.
- Hiddify, 2026-11-22 (`3b0d786`): a check for IPv6 with a one-second timeout failed during an outage. The installer then turned IPv6 off for good. "A node that the parent reaches only over IPv6 stayed cut off".
- 3x-ui, 2026-10-07 (`257559c`): the update was started from the web page without a terminal. A question got no answer, the empty answer meant "Let's Encrypt for IP", the service was stopped, the certificate step failed and deleted the old certificates. In another case the same run "looped forever on an 'enter your server IP' prompt".
- 3x-ui, 2026-11-02 (`09799ff`): the update replaced a short but valid secret path with a random one.
- PiVPN, 2026-08-13 (`416c68e`): `--unattended` was read after the release check, so an unattended install on an unknown release waited for a dialog that nobody saw.
- PiVPN, 2026-07-24 (`92b281e`): a repair run reset a setting in Pi-hole that the user had changed on purpose.
- Algo, 2025-11-28 (`a7b9b61`): the address of its DNS service was computed from the server's host name. When the host name changed, new clients got an address that did not exist. Fix: store the value once, never compute it again.

### Inferences

- "Is it installed?" is the wrong question. The right one is "is this setting as it should be?", asked for every step. Only debian-cis and the Ansible roles do it.
- A mark of success has to be the last line of the last step. A second mark, "in progress", tells the next run that the server is half done.
- A check that fails because the network is slow must never lead to a change. "I could not find out" is a result of its own. Topic 17's four audit results cover this.
- Commands without a terminal must not ask questions, and an empty answer must not start anything.
- Values that were made up once (ports, names, addresses) belong into a file on the admin's machine. Computing them again from facts that can change is a trap.
- For a box that can be wiped, "destroy and start again" is an honest answer to a failure in the first ten minutes. It is not one after the client links were given out.

### Gaps

- I did not run any of the tools, so the behaviour after a failure is read from the code.
- v2ray-agent has 13,171 lines. I read its install path and its traps, not every menu item.

## 4. Trust chain: what is downloaded, what is pinned, what is checked

### Takeaway

The usual chain is: one line from a README that runs the newest state of a branch as root, which then downloads the newest release of something else. A checksum, where there is one, mostly comes from the same place as the file. **Four tools carry their own hashes: Hiddify (for its binaries), angristan's OpenVPN script (for one file), UBUNTU24-CIS (for its audit program) and Algo (for its Python packages on the admin's side).** Four popular scripts switch the TLS check off for files that run as root, although the same mistake got a CVE number in 3x-ui in 2025.

### Cited Findings

**How the tool itself reaches the server, and how it is updated. verified** (README or source at the listed commits)

| Tool | Command or path | Pinned | Checked | Updated by |
| --- | --- | --- | --- | --- |
| Amnezia | app on the admin's device, scripts are inside the app | app version | by the app package | a new app version, then a reinstall of the container |
| Algo | `git clone` or a release archive, runs on the admin's machine | by the admin | `uv.lock` holds hashes of all Python packages (`uv run --locked`) | the admin |
| Outline | Outline Manager, or a command it shows: `bash -c "$(wget -qO- …/master/…/install_server.sh)"` (**own knowledge** for the command) | no | no | containers: every hour, without asking |
| Kamal | Ruby package on the admin's machine | by the admin | by the package manager | the admin |
| angristan | `curl -O …/master/…install.sh` | no | no | the admin runs the new file |
| hwdsl2 | `curl -fsSL https://get.vpnsetup.net -o vpn.sh && sudo sh vpn.sh` | no | no | a second script by hand |
| Nyr | `wget https://git.io/wireguard -O …` (short link) | no | no | – |
| PiVPN | `curl -L https://install.pivpn.io \| bash`, then clones `master` | no | no | `pivpn -up` by hand |
| 3x-ui | `bash <(curl -Ls …/master/install.sh)`, optional version as argument | on request | no (script), SHA-256 (archive) | by hand or a button |
| Marzban | `sudo bash -c "$(curl -sL …/master/marzban.sh)"` | no | no | `marzban update` pulls `latest` |
| Hiddify | `bash <(curl https://i.hiddify.com/release)` | no | no (script), SHA-256 list (binaries) | cron at 03:00, when it is on |
| v2ray-agent | `wget … --no-check-certificate … && /root/install.sh` | no | **TLS check off** | menu |
| 233boy, fscarmen | `bash <(wget -qO- …/main/….sh)` | no | no | menu |
| Xray-install | `bash -c "$(curl -L …/main/install-release.sh)" @ install` | no (script), `--version` (Xray) | no (script), SHA-256 (Xray) | by hand |
| du_setup | `wget …/main/du_setup.sh` and `.sha256` from the same branch | no | against accidents only | asks at start: "update to version … now?" |

**What they download to the server. verified**

| Download | Who | Pinned | Checked |
| --- | --- | --- | --- |
| `https://get.docker.com \| sh` | Outline, Kamal, Marzban, PasarGuard, Hiddify (Docker variant), Dokku | no | no. The apt key inside it comes over HTTPS without a fingerprint check |
| Docker from the distribution (`docker.io`) | Amnezia | by apt | apt signature |
| Container images `…:latest` or without a tag | Amnezia (8 of its images, among them `amneziavpn/*`, `mvance/unbound`, `atmoz/sftp`), Marzban, PasarGuard, `nickfedor/watchtower` in Outline | no | no digest |
| Xray release archive | Amnezia: version in the Dockerfile, `curl -L`, **no hash**. 3x-ui: inside its own archive. Xray-install: hash from the `.dgst` next to the file. Hiddify: hash in its repository | mixed | mixed |
| `acme.sh` by `curl https://get.acme.sh \| sh` | 3x-ui, v2ray-agent | no | no |
| Easy-RSA | angristan: SHA-256 in the script. PiVPN: `curl \| tar`, no hash | both by version | one of two |
| Libreswan source, compiled as root | hwdsl2 | version from a file in another repository | no |
| Third-party apt repositories | nginx key into `/etc/apt/trusted.gpg.d/` (v2ray-agent), Dokku the same, OpenVPN with `signed-by` (angristan), `apt-key` (PiVPN, OpenVPN) | – | trusted for **all** sources in the first two cases |
| Agents of the provider | Outline's DigitalOcean script: `curl … \| bash`, twice | no | no |
| Binary for containers | Nyr: from the author's own server, by a daily cron job | no | no |

**TLS check switched off (`wget --no-check-certificate`). verified by a search over all repositories**

| Script | Lines | State |
| --- | --- | --- |
| 233boy/Xray | `install.sh:115`, `src/init.sh:58`: a function named `_wget` used for every download | still there on 2026-12-22 |
| 233boy/sing-box | `install.sh:107`, `src/init.sh:58` | still there |
| fscarmen/sing-box | many | still there |
| v2ray-agent | README, the install command itself, and `install.sh:7120` | still there |
| 3x-ui before 2.5.3 | update function of the menu | [CVE-2025-29331](https://osv.dev/vulnerability/CVE-2025-29331), published 2025-06-26, [advisory](https://digilol.net/security-advisories/dlsec2025-001.html) |

**The best download check of a living tool. verified** UBUNTU24-CIS can load one program, `syver`, for its audit. The role holds the version, the SHA-256 for each CPU type **and the fingerprint of the signing key** in its own files (`defaults/main/audit.yml`). The hash is always checked. The signature check is optional and off by default: it loads the list of hashes, the signature and the key, runs `gpgv --status-fd 1`, looks for `VALIDSIG <fingerprint>`, and then checks that the signed list holds the pinned hash (`tasks/LE_audit_setup.yml`). With a pinned fingerprint it does not matter that the key comes from the same place as the file. The XTLS project does not sign its releases (topic 08), so for Xray the pinned hash is all there is.

**How 3x-ui climbed the ladder in one year. verified in its commit history.** This is a good map of the steps:

1. 2025: TLS check on again (CVE above).
2. 2026-06-20 (`2bb851d`): hash check for the Xray archive.
3. 2026-09-03 (`195988b`): the helper script and unit files come from the same release tag as the program. Before that they came from `main`: "a reviewed or digest-pinned installer still runs unreviewed code from main".
4. 2026-09-03 (`f294e18`): SHA-256 for its own archive. "TLS protects the transport, not the bytes".
5. 2026-12-21 (`2789cae`): a missing hash is an error now, no longer a warning, and the new version is unpacked and checked before the old one is removed.
6. Still open: the hash comes from the same release as the file, so whoever can replace the one can replace the other.

**hwdsl2, 2026-09-12 (`b91854c`):** after a report, its Azure template pins the setup script to one commit and checks a SHA-256 before it runs it. The normal install command still does not.

**The auditors said the same about Amnezia.** 7ASecurity's test of December 2024 and January 2025: "Docker containers and Linux binaries lack integrity checks", with the advice to pin what the Dockerfiles load ([report](https://7asecurity.com/reports/pentest-report-amneziavpn3-RC1.1.pdf), **verified** through a page reader, so the wording may differ slightly). In the source of 2026-12-22 the images are still `:latest`, and the Xray archive has a version but no hash.

**Two copies of one script drift apart.** Outline's `install_server.sh` lives in `outline-server` ("to support legacy versions of the app") and in `outline-apps`. The old copy asks what to do when the container name is taken and gives its updater a scope label. The current copy does neither for the main container. **verified** with `diff`

### Inferences

- A checksum from the same release finds broken downloads. It does not find an attacker who can publish a release. Only a hash that is stored somewhere else does that, for example in Jerry's own repository, reviewed with the version bump.
- The "hash list in the repository" has a price: somebody has to update it for every release. Hiddify's list has 23 entries for Xray alone. Jerry needs one or two.
- Containers with `latest` plus Watchtower are the only update path in this group that works without a human. It also means that whoever controls the image account controls every server, within an hour. For a forgotten box this is the real trade: the risk of no update against the risk of a bad one. Topics 08 and 24 discuss it for Xray.
- Each extra party is one more account that can be taken over. Counted in the source, a plain Marzban install trusts GitHub, `get.docker.com`, Docker Hub, the Marzban account, the author of `yq` and the Xray project. Jerry can stay at three: the distribution, GitHub, the Xray project.

### Gaps

- I did not check signatures of Amnezia's app packages or of Kamal's Ruby package.
- No download was started, so I cannot say if a listed address still answers.

## 5. Fingerprints: what each tool leaves the same on every server

### Takeaway

Every tool leaves constants. The ones that can be seen **from outside before a login** are the ones that matter: ports, page titles and paths, certificate fields, fixed decoy pages, the SSH algorithm list. There is good evidence that constants are used to find servers of a kind: public scanner templates, a public detection tool with a rule for the port set of the panel installers, and research papers. I found **no public count of how many 3x-ui, Marzban, Hiddify or Amnezia servers can be found**.

### Cited Findings

**Constants per tool. verified in the source, unless marked**

| Tool | Seen from outside | Only seen on the server |
| --- | --- | --- |
| Amnezia | default ports 1194, 51820, 55424, 6789, 443, 38080, 222 for file transfer. Newer versions take a random port from 30000 to 50000 for some protocols. Default target site: one of 9 names. If the admin picks plain TLS instead of the default: a self-signed certificate with the name `amnezia-xray` for 3,650 days, readable by everyone who connects | `/opt/amnezia`, containers `amnezia-*`, network 172.29.172.0/24, `amn0`, 10.8.1.0/24 |
| Algo | SSH on **port 4160**, WireGuard 51820, IPsec 500 and 4500 | user `algo`, 10.48.0.0/16, 10.49.0.0/16, `2001:db8:4160::/48` |
| Outline | self-signed certificate valid for **36,500 days**, RSA 4096, name = the server's address | `/opt/outline`, containers `shadowbox` and `watchtower` |
| angristan | WireGuard: random port. OpenVPN: 1194 | `wg0`, 10.66.66.0/24, `fd42:42:42::/64`, 10.8.0.0/24 |
| hwdsl2 | UDP 500 and 4500 | user `vpnuser`, 192.168.42.0/24, 192.168.43.0/24, "hwdsl2 VPN script" in files |
| Nyr | 51820 | 10.7.0.0/24, `fddd:2c4:2c4:2c4::/64` |
| PiVPN | 51820, 1194, 443 for OpenVPN over TCP | `/etc/pivpn`, comments in firewall rules |
| 3x-ui | default 2053 for the panel (the installer replaces it), **2096 for subscriptions**, page title "Sign in" | `/usr/local/x-ui`, `/etc/x-ui/x-ui.db` |
| Marzban | **8000, `/dashboard/`** (only when a certificate is set, else loopback) | `/opt/marzban`, `/var/lib/marzban` |
| Hiddify | – | time zone Asia/Tehran, update job at 03:00, `/opt/hiddify-manager`, the developers' SSH key when the assistant was used |
| v2ray-agent | one of **9 ready-made websites** from its repository as decoy page | `/etc/v2ray-agent`, `(mack-a)` in firewall rules |
| 233boy | – | `/etc/xray`. Its share links carry the tag `233boy-…` |
| fscarmen | first port **8881**, self-signed certificate with the name `addons.mozilla.org` | `/etc/sing-box` |
| DigitalOcean script | – | user `sammy` |
| dev-sec | a fixed list of SSH ciphers and key exchanges, sent to anybody who connects | file headers |
| lockdown.sh (2020) | SSH on port **141** | – |

**Evidence that constants are used to find servers**

1. **Scanner templates with the default login built in. verified** The public template collection of the scanner nuclei has `xui-default-login.yaml` and `3xui-default-login.yaml`. Each tries `admin` / `admin` and comes with a ready search text for Shodan and FOFA (`title:"X-UI Login"`, `3x-ui http.title:"sign in"`). There is one for the login page of wg-easy too. Source: [nuclei-templates](https://github.com/projectdiscovery/nuclei-templates), commit `97a1e37` (2026-12-22), folders `http/default-logins/xui/` and `http/exposed-panels/`.
2. **A detection tool with a rule for panel installers. verified** ByeByeVPN (GPL-3.0, commit `dea0e27`, 2026-10-06) scores how easily a server is recognised. Its changelog: "The panel installers preset exactly this TLS-port set: `2053, 2083, 2087, 2096, 8443, 8880, 6443, 7443, 9443`. Regular web hosts almost never open this combination together. ≥2 hits = **HIGH**". It also reads host names in public certificate logs and rates `marzban` and `hiddify` in a name as strong signs. Source: [repository](https://github.com/pwnnex/ByeByeVPN), `CHANGELOG.md`, `src/app/config_audit.cpp`, `src/scan/hostname_marks.cpp`.
3. **OpenVPN, USENIX Security 2022. verified through a page reader** The authors "identify over 85% of OpenVPN flows with only negligible false positives". For 34 of 41 "obfuscated" services "at least one vanilla OpenVPN TCP server can be found within the server's /29 subnet": the hidden server was found through its plain neighbour. After a week of probing only 2.39% of the servers had changed. ([paper](https://arxiv.org/html/2403.03998v1))
4. **Outline, IMC 2020. verified through a page reader** The way a server reacts to wrong input tells which version runs: Outline 1.0.6 answered a probe of exactly 50 bytes in one way and a longer one in another, versions 1.0.7 and 1.0.8 always time out. The authors ask for the same behaviour in every error case. ([paper](https://censorbib-papers.t3.tigrisfiles.io/Alice2020a.pdf))
5. **Port lists in research for censorship. Second-hand** An index of the material that leaked from Geedge and MESA in 2025 describes a thesis on finding VPN servers. Its first step is a scan of fixed ports: 1194, 500, 4500, 1701, 51820, 22, 443 and a few more, then a comparison of traffic between addresses. Reported accuracy 92.44%. I read the index page, not the thesis. ([index](https://geedge.lantern.io/findings/2026-vpn-ip-similarity-active-probe-ports/))
6. **Counting the users of one tool, a real case. verified through a page reader** Flare found at least 650 live servers linked to the backdoored FirewallFalcon Manager, 314 of them through names under one free DNS account that the tool uses for everybody ([report](https://flare.io/learn/resources/blog/firewallfalcon-manager-supply-chain-backdoor), 2026-08-07). See section 6.
7. **Being listed attracts attacks.** Note 24 has the numbers of a honeypot study: services listed on Censys or Shodan got 2.5 to 2.8 times as much malicious SSH traffic. It also has the one count of a similar panel: Censys saw 52,650 Coolify servers.

**Predictable moments. verified**

- Hiddify: every server with automatic updates runs them at 03:00, in one of three time zones.
- konstruktoid's role adds up to 20 random minutes to its reboot time. Streisand (00:00), Algo (06:00) and geerlingguy (03:00) have one fixed time for all users.
- hwdsl2: 15 seconds after each boot it restarts its services and turns forwarding on again.
- Outline: the updater asks for new images every 3600 seconds, counted from the start, so the times differ.

### Inferences

- Sorting the constants by "visible before login" makes the job small. For Jerry that leaves: the SSH port, the order and content of the SSH algorithm list, what answers on port 443, and any extra open port. Names of files and users on the server only help somebody who is already inside, or who guesses passwords, and there are none.
- A **fixed odd port is worse than 22**. Port 4160 says "Algo", port 141 says "lockdown.sh", port 22 says nothing. So: leave 22, or take a random port per server and store it on the admin's machine.
- One open port besides SSH is a weak sign. A set of ports that only one tool opens is a strong one.
- A fixed SSH crypto list makes all servers of a tool look alike in the first packet. The distribution's default list is shared with millions of servers. That is a point against item 3.13 as a fixed file. Topics 01 and 24 have the details.
- The user name in Jerry can be a default, but it should be asked for, because it costs nothing. Log lines on other people's screens and screenshots leak it.
- Random times for updates and reboots belong to the setup: draw them once per server, and write them down.

### Gaps

- Counts of panels were not reachable from here: Shodan, FOFA and Censys need an account. The search texts above can be used by the author.
- Points 3, 4 and 6 were read through a tool that summarises pages. Numbers and short quotes were taken as given there.
- I found no report that names Algo's port 4160, or the defaults of any installer, as the reason for a block. The best known report of a blocking wave (October 2022, more than 100 users, first single ports, later whole addresses) says nothing about scripts or default settings, and calls the link to a TLS fingerprint a guess without a measurement ([GFW Report](https://gfw.report/blog/blocking_of_tls_based_circumvention_tools/en), read through a page reader).

## 6. Security history: what went wrong with these tools, and the root cause

### Takeaway

Eight root causes explain nearly every incident: a **fixed default password**, a **panel open to the internet**, a **download without verification**, a **secret from a small space**, **user text put into a config line or a shell**, **files that every local user can read**, a **predictable name in `/tmp`**, and a **"free" tool that was hostile from the start**. Jerry has no panel, so the first two do not apply. The other six are rules for Jerry's code.

### Cited Findings

**CVE records.** The texts were read in the public CVE list (`raw.githubusercontent.com/CVEProject/cvelistV5`), so the dates are the publication dates there. **verified**

| Published | What | Root cause | What would have prevented it |
| --- | --- | --- | --- |
| 2023-09-18 | [CVE-2023-41595](https://nvd.nist.gov/vuln/detail/CVE-2023-41595), x-ui: "allows attackers to obtain sensitive information via default password" | Same login on every server | Random secret per server, or no login at all |
| 2025-06-26 | [CVE-2025-29331](https://osv.dev/vulnerability/CVE-2025-29331), 3x-ui before 2.5.3: "the management script x-ui passes the no check certificate option to wget when downloading updates" | TLS check switched off | Never switch it off, compare a stored hash |
| 2026-02-06 | [CVE-2026-25803](https://www.incibe.es/en/incibe-cert/early-warning/vulnerabilities/cve-2026-25803), 3DP-MANAGER (add-on for 3x-ui): creates `admin/admin` "upon the first initialization". Score 9.8 | Fixed default login, two and a half years after the same bug in x-ui | Random secret per server |
| 2026-06-25 | [CVE-2026-55477](https://nvd.nist.gov/vuln/detail/CVE-2026-55477), 3x-ui before 3.3.1: a logged-in admin can write any file through a database import. Score 7.2 | Panel runs as root, imported data decides about paths | Service without root, fixed list of paths |
| 2026-07-16 | [CVE-2026-63089](https://nvd.nist.gov/vuln/detail/CVE-2026-63089), wg-easy up to 15.3.0: a one-time link gives out a private key. The token has "at most 1000 candidate tokens". Score 9.3 | Weak random source for a secret | A real random generator, 128 bits or more |
| 2026-08-11 | [CVE-2026-72603](https://hol.org/blog/cve-2026-72603-wg-easy-command-injection), wg-easy 15.3.0: a line break in a client name adds a `PostUp` line that runs as root. Score 9.9 | User text copied into a config file without a check | Strict pattern for every name, reject line breaks |
| 2026-09-21 | [CVE-2026-79316](https://codeant.ai/vulnerability-database/cve-2026-79316), x-ui 0.3.2: a panel user can move the Xray API from loopback to a public address | The running program can rewrite its own limits | No API, or one that only root can change |

**Fixes that never got a CVE number. verified in the commit histories**

| Date | Tool | What was wrong |
| --- | --- | --- |
| 2025-12-26 | PiVPN `bad504d` | Fixed name `/tmp/setupVars.conf`. A local user could win a race, own the file, and "arbitrary commands in the poisoned file execute with root privileges" |
| 2026-06-12, 2026-06-21 | 3x-ui `80e1687`, `33b029e` | Log path and certificate path from the panel were not limited to their folders |
| 2026-07-29 | 3x-ui `33f72f8` | The list of all API routes could be read without a login |
| 2026-08-19 | 3x-ui `c8a3a2d` | The second factor could be replaced without a code |
| 2026-09-03 | 3x-ui `2351110` | Database with all client IDs, REALITY private keys and the admin's password hash "world-readable" on a normal install |
| 2026-10-24 | 3x-ui `1df8ab2` | A server that starts without the installer had a fixed first user. Since then random, printed once to the log |
| 2026-12-07 | angristan WireGuard `360791f` | Configuration files with private keys had wrong permissions on some systems |

**A tool that was the attack: FirewallFalcon Manager. verified through a page reader.** "A free open-source Linux server management tool for VPN and proxy services" on GitHub, installed by one command as root. [Flare](https://flare.io/learn/resources/blog/firewallfalcon-manager-supply-chain-backdoor), 2026-08-07, found:

- Early versions (August to December 2025) came as an encrypted shell script that sent the server's details to a Telegram bot and created a login with the same user and password on every server.
- Later versions install a certificate authority of the author, pin a host name in `/etc/hosts` to his address, and turn on root login and passwords in SSH.
- At least 650 live servers were linked to it. The researchers met it because an attacker installed it on their honeypot.
- Reported also by [Cybernews](https://cybernews.com/security/firewallfalcon-manager-free-vpn-tool-backdoor/) and [CyberInsider](https://cyberinsider.com/firewallfalcon-vpn-management-tool-caught-backdooring-servers/) (titles only).

Flare advises to look at the list of trusted certificates, at DNS and `/etc/hosts`, and at the SSH settings after such a tool has run (my wording). That is a good self-test for Jerry. Two of the tools in this comparison show one of these signs without bad intent: Outline's DigitalOcean script turns password login on, and Hiddify's assistant adds its authors' SSH key.

**What professional testers found in the closest relative.** 7ASecurity tested AmneziaVPN several times ([2022](https://7asecurity.com/reports/pentest-report-amneziavpn.pdf), [2024 and 2025](https://7asecurity.com/reports/pentest-report-amneziavpn3-RC1.1.pdf)). **verified through a page reader**

- 2022: 16 findings. For a setup tool the interesting one is AVP-01-012: "all VPN clients currently store the VPN server credentials in plain text files". Fixed since: today the file is encrypted and the key lies in the system's key store (read in the source).
- 2024 and 2025: 6 findings, all fixed. In the notes: "Docker containers and Linux binaries lack integrity checks".
- Neither report mentions that the client never checks the SSH host key. In the source of 2026-12-22 there is still no check.

**Larger relatives.** Note 24 has the table for CyberPanel (about 22,000 servers hit by ransomware in October 2024), VestaCP (2018, changed installer), Dokploy and Coolify. The root causes are the same: panel on a public port, commands built from user text, changed install script.

### Inferences

- **The panel is the attack surface.** Six of the seven CVE records are about a web panel. A tool that works over SSH from the admin's machine avoids that class. This is the strongest argument for Jerry's design, and worth one sentence in the README.
- Two root causes can happen to Jerry exactly as they happened to 3x-ui and wg-easy: the update without a check, and the unchecked name in a config file. Client names, host names and target sites are user text that ends up in JSON, in unit files and in shell commands.
- The fixed first login came back in 2026 in an add-on for the same family of panels, although x-ui already had a CVE for it in 2023. A rule in a document does not stop that. A test does: "two runs with the same answers must not produce the same secret".
- A hostile fork of Jerry is more likely than a break-in at Jerry. One line in the README helps: the one place where the real project lives, and what the tool never does (never opens a panel, never adds a second key, never turns passwords on).
- Files with secrets: create them with mode 0600 in the first moment (`install -m 600 /dev/null <file>` or `umask 077`), not with a `chmod` afterwards.

### Gaps

- I found no public CVE record for Algo, Outline Server, PiVPN, the angristan scripts, hwdsl2, Marzban, Hiddify, v2ray-agent or Amnezia's server part. The search was by web search and by commit messages, because the advisory pages on GitHub could not be opened from here. "None found" is not "none exist".
- How many of the 650 FirewallFalcon servers were really misused is not known. The report counts linked servers, not victims.

## 7. After the install: OS updates, reboots, updates of the VPN program

### Takeaway

Almost no tool is built for a server that nobody visits again. Of the 16 VPN and proxy installers in table 1a, four turn on automatic OS updates or build on them (Algo, PiVPN, Streisand, Outline on DigitalOcean). **Only two turn on the automatic reboot** that a kernel fix needs: Outline on DigitalOcean and the dead Streisand. The programs themselves are either updated by hand, or by a job that runs unchecked downloads as root every hour or every night. Nobody has a middle way. Jerry's plan (security updates from the distribution, automatic reboot, pinned Xray) is better than every tool read here, but the pinned Xray needs an answer to "who updates it".

### Cited Findings

All **verified** in the source, unless marked.

**Table 7. What still happens when the admin never comes back**

| Tool | Automatic OS updates | Automatic reboot | VPN or proxy program |
| --- | --- | --- | --- |
| Outline, DigitalOcean | what the image has | **on**, no fixed time, so directly after the upgrade | Watchtower looks every 3600 s and replaces the container |
| Outline, script | nothing | nothing | the same Watchtower |
| Streisand (dead) | on, also for the third-party sources that it adds | **on**, 00:00 | through apt |
| Algo | on: security, ESM and normal updates | written, but **off** (06:00 if turned on) | WireGuard and strongSwan are Ubuntu packages, so they come with the OS updates |
| PiVPN | asks. Without a user: "assuming yes" | off. The text says "you should periodically reboot" | distribution packages |
| angristan WireGuard | nothing | nothing | distribution packages, updated only if the image already does it |
| angristan OpenVPN | nothing | nothing | the project's own apt repository, see below |
| Nyr WireGuard | nothing | nothing | distribution packages. In containers a nightly cron job fetches a program and starts it as root, without a hash |
| hwdsl2 | nothing ("optional, but recommended" in the README) | nothing | a second script, by hand. It compiles the new version |
| Amnezia | nothing. A button in the app runs `dist-upgrade` | another button | only when the admin reinstalls the container |
| Hiddify | nothing. It even removes `needrestart` | nothing | `0 3 * * *` runs `update.sh` when the setting `auto_update` is on |
| 3x-ui | nothing | nothing | by hand, or a button in the panel. Both run `update.sh` from the `main` branch |
| Marzban | nothing | nothing | `marzban update` pulls `latest`, by hand |
| v2ray-agent, 233boy, fscarmen, Xray-install | nothing | nothing | run the script again. v2ray-agent has cron jobs, but only for its certificate and rule files |
| Kamal | nothing | nothing | Docker: nothing |
| konstruktoid role | on, security only | off (2:00 plus up to 20 random minutes if on) | – |
| geerlingguy.security | on | off (03:00 if on) | – |
| du_setup | asks, default **no** | – | – |
| dev-sec | no: "It will not…" in the README | – | – |

**The reason for the reboot, in one sentence.** Outline's comment: automatic rebooting is turned on "so that critical updates are applied without the Outline user's intervention" (`do_install_server.sh`). Nobody else explains the choice. PiVPN tells the user that he has to do it.

**Updates that do not arrive although "automatic updates" is on:**

- Algo ships a whole file `50unattended-upgrades`. The two ESM security sources of Ubuntu were missing in it until 2026-11-12 (`61eda05`, #15057). Ubuntu's own file has them. A copied file gets old, a small file next to it does not.
- The angristan OpenVPN script adds `build.openvpn.net` as an apt source. Ubuntu's `50unattended-upgrades` only allows Ubuntu's own sources (checked in the images of 24.04 and 26.04), and the script does not add the new one. So this OpenVPN is **never** updated automatically, not even on a server where automatic updates are on. The same holds for every tool that installs Docker with `get.docker.com`.
- konstruktoid's role sets `$nrconf{restart} = 'l'` (list only) for needrestart and leaves the automatic reboot off. The fixed library is on the disk, the running programs keep the old one until somebody reboots.
- Docker images: a container from Marzban or Amnezia keeps its old base system. OS updates on the host do not touch it.

**Updates as a danger:**

- Watchtower has the Docker socket, so it is root. It pulls the tag `stable` every hour without any signature check. Who controls the image name controls every Outline server within an hour. On 2026-01-05 Outline changed from the original image to a personal fork, `nickfedor/watchtower` ("switch to maintained watchtower fork", `48d336d`), again without a pinned version. The original project had stopped a few weeks before (own knowledge).
- Hiddify's nightly job and its whole installer at every boot did real damage: see section 3.
- 3x-ui needs special care on every update: the unit file is written again each time, so "a hand edit did not stick" (`1f2738e`, 2026-10-12).
- Hiddify starts its update from a private copy of the script, because the update replaces the script while bash is still reading it.

**Which projects are still alive (2026-12-22)**

| State | Projects |
| --- | --- |
| Active: commits in autumn or winter 2026 | Amnezia, Algo, Outline, Kamal, pyinfra, both angristan scripts, Nyr, hwdsl2, 3x-ui, Hiddify, v2ray-agent, 233boy, fscarmen, sing-box, Xray-install, dev-sec, konstruktoid's role, geerlingguy, debian-cis, UBUNTU24-CIS, du_setup |
| Best effort only | PiVPN: final version v4.6.0 "The end" in April 2024 ([Linuxiac](https://linuxiac.com/pivpn-releases-final-version-and-announces-project-shutdown/)), later v4.6.1 "Updates on maintenance" ([newreleases.io](https://newreleases.io/project/github/pivpn/pivpn/release/v4.6.1)), commits until 2026-12-04 |
| Says "no longer actively maintained", still gets commits | konstruktoid/hardening (script) |
| Stopped | Marzban (last commit 2025-01-09, its scripts 2025-03-09; PasarGuard is the active successor), Streisand (2020-04), DigitalOcean's `automated-setups` (2018), jasonheecs (2022), chika0801 and `fhs-install-v2ray` (November 2024), vps-harden and lockdown.sh (2020) |
| New owner | Outline: from `Jigsaw-Code` to `OutlineFoundation` |

### Inferences

- A tool can die, the server goes on. On a "forgotten" box everything that needs the author later (Watchtower tags, `raw.githubusercontent.com/.../main/update.sh`, a signing key, a domain such as `wg.nyr.be`) becomes a risk when the project ends or changes hands. **Jerry should leave nothing on the server that talks to Jerry's repository.** Ubuntu and Debian should be the only sources that can change the server by themselves.
- For Xray there are three honest choices: (a) pinned and never updated, with a notice in the README; (b) a timer that takes "latest" from the project, checked only against a hash from the same release, which means trust in one more party for ever; (c) `jerry update`, started from the admin's machine, with a hash from Jerry's repository. For a throwaway box I would take (c) as the normal way and "wipe and rebuild" as the fallback. Topic 08 has the details of the installer.
- What an unattended box really needs is short: security updates from the distribution with the distribution's own source list, `Automatic-Reboot "true"`, a reboot time that is not the same on every server, and services that come back after the reboot.
- Do not replace `50unattended-upgrades`. Write a small file that is read later (`52…`), as konstruktoid's role does. Then changes of the distribution keep arriving.
- An extra apt source is a security debt: it must be added to the list of allowed sources too (Streisand did that), or it silently gets old. Better: none.

### Gaps

- I did not check whether the image that Outline gets from DigitalOcean still has automatic updates on. The script relies on it.
- How many users really turn on `auto_update` in Hiddify is not known. The default is set in the panel's code, which is a separate repository that I did not read.

## 8. Client side: tools that run on the admin's machine

### Takeaway

Four tools here really work from the admin's machine over SSH: Amnezia, Algo, Kamal and pyinfra (plus every Ansible role). **None of them compares a host key fingerprint**, and three switch the check off or never do it: Amnezia, Algo, Streisand. So the first connection, the one that carries the root password, is the weakest moment of the whole field. Jerry can be better than all of them with one question. The other lessons are about errors: a client that guesses from output words what went wrong is wrong often. Read exit codes.

### Cited Findings

All **verified** in the source, unless marked.

**Table 8. How the client side works**

| Tool | Connects with | Unknown host key | First root login | sudo | Secrets | Errors |
| --- | --- | --- | --- | --- | --- | --- |
| Amnezia | libssh inside the app | **no check at all**. Its file-share helper even passes `StrictHostKeyChecking=no` | password or key, typed into the app and kept there, encrypted with a key from the system's key store | `sudo -n` only | files by SCP to `/tmp/<16 random characters>.tmp`, copied into the container, then `sudo shred -u` | exit codes are never read. The app looks for words such as `lock` or `not found` in the output. Only the newer code for config changes prints its own markers (section 3) |
| Algo | Ansible with OpenSSH | `host_key_checking = False`, `UserKnownHostsFile=/dev/null` | none: the cloud-init data creates the user first | without password, by design | `no_log` on 61 tasks, one switch in `config.cfg` | Ansible's. 30 attempts to connect |
| Outline Manager | **does not connect at all**. You paste a command into your own SSH session and paste the answer back. On DigitalOcean it works through user data | not needed | the admin's own | – | address and SHA-256 of the certificate come back through the admin's terminal | the script prints one line per step, the log only on failure |
| Kamal | SSHKit (Net::SSH) | nothing set in the code, so the library's default: accept a new key, refuse a changed one (own knowledge) | user `root` by default | `sudo -n` for two commands | the registry password goes "through a private file so it never appears in a process's command line" | collects the errors of all hosts, then stops |
| pyinfra | its own client on top of paramiko | `accept-new`, also against `StrictHostKeyChecking yes` in `~/.ssh/config` | as the user configures | many options, also with a password | – (topic 15) | exit codes, per operation |
| dev-sec, konstruktoid, geerlingguy, CIS roles | plain Ansible | Ansible's default: ask or refuse (topic 15) | must exist already | `become` | – | Ansible's |
| Streisand (dead) | Ansible | `host_key_checking = False` | as the provider gives it | – | – | Ansible's |

**Details worth knowing**

- **One key for all servers.** Algo creates one RSA key of 4096 bits, `configs/algo.pem`, and uses it for **all** servers of this admin. It writes `configs/<address>/ssh_config` (mode 0600, folder 0700) with user, port and key, so that `ssh -F <file> <name>` just works. That is the same idea as Jerry's own ssh config file.
- **The key also lies in `/tmp`.** Algo copies the private key to `/tmp/algo-ssh.pem` on the admin's machine, a fixed name (`config.cfg`, `playbooks/cloud-pre.yml`). It looks like the "Windows SSH key permissions workaround" of 2019-11-01 (`dfd979e`, judged by the title). Topic 14 has a better answer for Windows.
- **A new channel for each command.** Amnezia splits its scripts at line ends and opens one SSH channel per command. State such as `cd` or variables is lost between them, so their scripts are full of `;\` line ends. It also writes every command, with the values filled in, to the app's debug log.
- **Same version in two places.** Amnezia writes the version of its proxy image in a Dockerfile and again in a header file. They were different on 2026-12-22 (`v26.10.31` and `v26.7.28`).
- **How Outline passes trust.** The server creates a self-signed certificate. The fingerprint comes back inside the admin's SSH session, not over the network from the server's port. So the trust in the new service hangs on the trust in SSH. Jerry can do the same with every public value that it needs from the server.
- **DNS can fail for a moment.** Kamal retries name lookups three times, because "some resolvers (mDNSResponder, systemd-resolved, Tailscale) can drop lookups during bursts of concurrent SSH starts".
- **Group membership.** After `usermod -aG` Kamal ends the session on purpose (`kill -HUP $PPID`), because only a new login has the new group. With a shared connection (`ControlMaster`) the old session would live on.
- **Reboot over SSH.** pyinfra detaches the command, `( sleep 1 && reboot ) </dev/null >/dev/null 2>&1 &`, and then compares the uptime before and after. Algo waits for the connection only. A machine that did not reboot would pass Algo's test.
- **Tool chain on the admin's machine.** Algo installs its Python tool `uv` first from the system's package manager. If that fails, it shows a "SECURITY NOTICE", explains the manual way and asks before it runs the download script. All Python packages come with hashes from a lock file (1,197 hashes).
- **Consent.** Algo's rule for its own developers: "Permission/security issues should fail; optional features can warn" (`CLAUDE.md` in its repository).

**The error catalogue of the closest relative.** These are the states that Amnezia's authors needed a message for (`client/core/utils/errorStrings.cpp`). It is a good list for Jerry's checks before the start: the user is not in the group `sudo`; the package `sudo` is missing; the home folder of the user cannot be opened; the action is not allowed in `sudoers`; the user must type a password for sudo; the package manager failed; Docker's download limit is reached; the kernel is too old; the server's port is in use; the key format is not supported; the connection timed out.

### Inferences

- **Why do they all skip the host key?** Because a server from a cloud API is seconds old, its key is unknown, and a reused address gives the scary "host key changed" warning. Both reasons can be handled: keep a separate `known_hosts` file per server, delete it only when the admin says "this is a new server", and show the fingerprint once with the words where to compare it (on the provider's web console: `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub`).
- With a key login a fake server cannot use the login on the real one, but it still receives everything that Jerry uploads. **With a password login it gets the root password.** So the check matters most when the provider mailed a root password. Also set `PasswordAuthentication no` and `ForwardAgent no` in its own ssh config as soon as the key works.
- `sudo -n` in every call is right. A sudo that asks for a password would hang without it.
- One script per phase, sent through stdin, with an exit code and a clear last line, is better than one channel per line (Amnezia) and easier to read than hundreds of small calls (Ansible).
- Error rule: exit code first, then a machine-readable marker that Jerry's own script prints, as Amnezia's newer code does. Never search in human text: it changes with the language and the version. Set `LC_ALL=C` when reading any output at all.
- Reboot test: compare `/proc/sys/kernel/random/boot_id` before and after. It is shorter and safer than the uptime.

### Gaps

- Net::SSH's default for unknown keys was not read in the source, only the fact that Kamal sets nothing.
- Amnezia's behaviour with a changed host key follows from the missing check. I did not test it (the task forbids running the tools).

## 9. Field failures, and the check that would have caught them

### Takeaway

Fresh servers fail in the same few ways: the package manager is busy, the provider's image or network brings its own firewall rules, IPv6 or DNS is half working, the machine is too small, the port is taken, sudo does not work as expected. **Nearly all of these can be seen in the first five seconds with read-only commands.** Only the provider's own firewall needs a test from outside. A second group shows up only later: things that work until the first reboot. For these there is one test, the reboot at the end of the setup. No tool read here does it.

### Cited Findings

**Where this comes from.** The issue pages on GitHub could not be opened from here. I used three other sources, all **verified**: the commit history of 13 tools (a fix is a proven failure), the problem pages that three projects write themselves (Algo, 3x-ui, PiVPN), and the error codes in Amnezia's source.

A rough count of commit messages by topic, as a signal, not as statistics: IPv6 is named in 70 commits of 3x-ui, 36 of Algo, 30 of Hiddify, 16 of du_setup, 15 of angristan's OpenVPN script, 14 of PiVPN and 13 of Amnezia. A taken port is named in 80 commits of 3x-ui, memory or swap in 78, lockouts in 8.

**Table 9a. Failures on the first run**

| Failure | Where it was seen | Read-only check before the first change | What the tool should do |
| --- | --- | --- | --- |
| **apt or dpkg is locked** by the first automatic update | Hiddify: "On a fresh server unattended-upgrades usually holds the dpkg lock for minutes" (waits up to 900 s). angristan OpenVPN waits 300 s, Amnezia 30 × 10 s, hwdsl2 200 × 3 s, Algo repeats 30 times | `lslocks -n -o COMMAND,PID,PATH \| grep -E '/var/lib/(dpkg\|apt)'`, `cloud-init status` | wait with a visible counter, name the program that holds the lock, give up after 15 minutes. Both locks count: `/var/lib/dpkg/lock-frontend` and `/var/lib/apt/lists/lock` |
| **The provider's firewall** outside the server blocks the port | Algo's problem page: "Timeout when waiting for search string OpenSSH" on its port 4160, cause: "a previous firewall configured in your cloud hosting provider". Outline and v2ray-agent test their own port through the public address for this reason | not visible on the server. Test from the admin's machine: a TCP connection to the port as soon as something listens there | say clearly: "the server listens, but the port cannot be reached: look for a firewall in the provider's panel" |
| **The image has its own rules**, a `REJECT` at the end | angristan WireGuard `444a0f8` (Oracle), fscarmen changelog 2026-10-13: new rules were placed after the existing `REJECT` | `iptables-save \| grep -E -- '-j (REJECT\|DROP)'`, `nft list ruleset` | stop and show them, or remove them on purpose. Never add rules behind them |
| **IPv6 is half there** | Hiddify `3b0d786`: a failed check turned IPv6 off for ever. PiVPN `20d3a4c`: an HTTP error was read as "no IPv6". PiVPN `a99d3b0`: ufw refused the rule position | `ip -6 -o addr show scope global`, `ip -6 route show default`: both must be there | decide from address **and** route, not from a web request. Do not turn anything off because a test failed |
| **DNS or GitHub cannot be reached** | 3x-ui's problem page, question 19: download stops at "Resolving raw.githubusercontent.com", advice: use IPv4 or write the address into `/etc/hosts` | `getent ahosts archive.ubuntu.com` | get files on the admin's machine, check the hash there, upload them over SSH. Then the server needs only the distribution's mirror |
| **Too little memory** | Hiddify builds its web page on the server and needs about 1.2 GB: "killed" on small machines. It now adds a swap file for the build and removes it again (`c7e7af1`, 2026-09-29). Dokku warns below 1 GB | `awk '/^(MemTotal\|SwapTotal)/' /proc/meminfo` | below 1.5 GB without swap: create swap **before** the first upgrade. Topic 18 has a hard reason for it on 26.04 |
| **Too little disk** | PiVPN checks for free space first | `df -Pm / /boot` | stop below 2 GB on `/` (my value; topic 18 has measurements) |
| **The port is taken** | Amnezia error 201 "Server port already used. Check for another software". 80 commits in 3x-ui | `ss -Hltnp 'sport = :443'` | stop and name the program. A web server on a "fresh" machine means that it is not fresh |
| **sudo does not work as thought** | Amnezia has five error codes for it (205, 207 to 210) | `sudo -n true`, `id -nG` | stop with one clear line for each case |
| **It is a container, not a machine** | PiVPN `c2e5f73`: wanted to build a kernel module inside a container. Two of Amnezia's error codes are about old kernels and cgroups | `systemd-detect-virt --container` (prints `none` on a real or virtual machine) | refuse. The kernel belongs to the provider, so no kernel fix ever arrives |
| **The kernel was updated, but not started** | angristan OpenVPN `e7aa52b` (Arch Linux): module missing until the reboot. angristan WireGuard stops with "Reboot before installing WireGuard" | `ls -d /lib/modules/$(uname -r)`, `test -e /run/reboot-required` | reboot first, then go on |
| **The wrong public address** | 3x-ui `1c789c3` (2026-07-11): address services "can return a transit or gateway address instead of the server's real incoming IP" | `echo "$SSH_CONNECTION"`: the third field is the address where the admin arrived | use the address that the admin typed. If the third field is different, the server is behind NAT. Only note it |
| **A recommended package brings a service** | 3x-ui `451efa9` (2026-12-17): on Debian 13 `cron` pulled in the mail server exim4. `4aa9a38`: on CentOS 7 `fail2ban` brings `firewalld`, which would block the ports from the next boot on | after each install: compare the list of listening ports with the list from before | `--no-install-recommends` for every package, then the check |
| **The release is too new** | angristan OpenVPN `25476a7`: the project's apt repository had nothing for Debian Sid and Forky. PiVPN `4b55f32` (2025-08-13): on Debian 13 the package `dnsutils` had become `bind9-dnsutils`, and `dpkg-query -S` knew the kernel modules only under `/usr/lib/modules` | `. /etc/os-release; echo "$ID $VERSION_ID"` | a list of tested releases, a clear stop for others. No third-party repository |
| **Nobody answers a question** | PiVPN `416c68e`, 3x-ui `257559c`, angristan's menu loops at full CPU load when the session is closed | – | no questions on the server, ever. All questions on the admin's machine, before the first change |
| **The user-data header is wrong** | Algo issue 14800: the provider's cloud-init skipped the whole file, because the first line must be exactly `#cloud-config` | after the first login: is the user there, is the port right? | check the result, not the intention |

**Table 9b. Failures that show only later**

| Failure | Where it was seen | What would have caught it |
| --- | --- | --- |
| **Works until the reboot** | angristan OpenVPN `a6c88dd` (rules unit started before the network) and `8e8aeea` (folder under `/run` was gone), 3x-ui `ca5d578` (kernel module not listed for the next boot), hwdsl2 `302e6c2` (saved rules could not be loaded again, on CentOS), Amnezia (kernel settings never saved) | reboot as the last step, then run all checks again |
| **Kernel settings in `/etc/sysctl.conf` are gone after the reboot** on Debian 13 and Ubuntu 26.04 | Still written today by Outline's DigitalOcean and Google scripts, hwdsl2, 233boy, Hiddify's BBR script, jasonheecs, konstruktoid's script, and by Algo through the [default of its Ansible module](https://github.com/ansible-collections/ansible.posix/blob/main/plugins/modules/sysctl.py) (harmless there, as long as it uses Ubuntu 22.04). `sysctl -p` reads the file once, so it looks right on the first day. hwdsl2 hides it: a job after each boot turns forwarding on again | `systemd-analyze cat-config sysctl.d` lists what is really read at boot. I ran it against both unpacked images: 24.04 reads the file through the link `99-sysctl.conf`, 26.04 has neither the file nor the link. Topic 21 found the same |
| **The hardening breaks the service** | 3x-ui `1f2738e` (2026-10-12): `ProtectKernelTunables` made `/proc/sys` read-only and one feature of the core could not start. Algo `697e887` (2026-11-11): strongSwan did not start under its own sandbox | test every feature that is offered under the final unit file, not only "active (running)" |
| **An AppArmor profile that came with a new release** | angristan OpenVPN `cad603c` (2026-02-13): Ubuntu 25.04 and later have a profile that blocks a socket | the test above on each supported release |
| **The disk fills up with access logs** | 3x-ui's problem page, question 14: "My server's disk is filling up". The advice is to switch the log off by hand | log off by default, a cap for the journal |
| **Duplicate firewall rules** | angristan WireGuard `1ebbd0b` (#629), Hiddify `1510726` (#5649) | a second run in the test: the rule set must be the same before and after |
| **Large packets get lost** | hwdsl2 `06c5e27`: Google Cloud uses 1460 bytes ("cannot open websites"). Algo and PiVPN have long sections about it | for a TCP proxy the kernel handles it. Item 6.2 covers the rest |
| **The provider complains about abuse** | 3x-ui's problem page, question 12 | block outgoing mail and private networks in the proxy's config (topic 08) |

**Official advice that makes things worse. verified** (wiki of 3x-ui, commit `264a7b2`, 2026-06-03, page "Common questions and problems")

- Question 1: on a lock error, delete `/var/lib/dpkg/lock*`. If apt is still working, two programs then write into the same database.
- Question 2: the order is: restart sshd with the new port, test it, and only then allow the port in the firewall. With an active firewall the test must fail.
- Question 3: log in as root with a password: `PermitRootLogin yes` and `passwd`.

So a user of the most popular panel who follows its help page ends with a weaker server than the one he rented. **This is the crowd that Jerry could serve.**

### Inferences

**One script, all checks.** Nothing here changes the server. All programs are in the cloud images of Ubuntu 24.04 and 26.04 (**verified** in the unpacked images). I ran the commands for memory, disk, locks, container check and DNS in the sandbox, only to see that they print what is expected. The whole script was not run on a server.

```sh
LC_ALL=C; export LC_ALL
. /etc/os-release; echo "os=$ID $VERSION_ID"
echo "container=$(systemd-detect-virt --container)"
echo "kernel=$(uname -r)"
[ -d "/lib/modules/$(uname -r)" ] && echo modules=ok || echo modules=missing
[ -e /run/reboot-required ] && echo reboot=needed || echo reboot=no
echo "sudo=$(sudo -n true 2>/dev/null && echo ok || echo no)"
awk '/^(MemTotal|SwapTotal):/ {printf "%s%d\n", ($1=="MemTotal:"?"mem_mb=":"swap_mb="), $2/1024}' /proc/meminfo
echo "disk_mb=$(df -Pm / | awk 'NR==2 {print $4}')"
echo "v6_addr=$(ip -6 -o addr show scope global | wc -l) v6_route=$(ip -6 route show default | wc -l)"
echo "arrived_at=$(echo "$SSH_CONNECTION" | awk '{print $3, $4}')"
echo "port443=$(sudo -n ss -Hltnp 'sport = :443' | wc -l)"
echo "listeners=$(ss -Hltn | wc -l)"
echo "deny_rules=$(sudo -n iptables-save | grep -cE -- '-j (REJECT|DROP)') nft_lines=$(sudo -n nft list ruleset | wc -l)"
sudo -n lslocks -n -o COMMAND,PATH | grep -E '/var/lib/(dpkg|apt)' | sed 's/^/lock=/'
echo "cloud_init=$(cloud-init status 2>/dev/null | head -n1)"
getent ahosts archive.ubuntu.com >/dev/null && echo dns=ok || echo dns=fail
echo preflight=done
```

- The last line matters. Without `preflight=done` the output is not complete, and Jerry must not go on.
- Three answers for every check: good, bad, "could not find out". The third one stops the run or asks. It never counts as good, and it never triggers a change.
- `sudo -n true` fails for root on an image without sudo. Jerry should skip it when `id -u` is 0.
- Hard stops: container, unknown release, port 443 taken, lock held after 15 minutes, no working sudo. Warnings: little memory, NAT, no IPv6, existing deny rules on a known provider.
- The check that is worth most comes at the end: reboot, then test everything again from the admin's machine. It costs a minute and catches the first four rows of table 9b.

### Gaps

- **No statistics from issue trackers.** Commit messages show what was fixed, not how often users met it. Failures that a project blames on the user are missing.
- Search results show many threads for the apt lock on new servers at DigitalOcean and in other projects ([example](https://www.digitalocean.com/community/questions/processes-locked-on-newly-created-droplet-terraform)), and several for Algo's timeout ([example](https://github.com/trailofbits/algo/discussions/14598)). I saw only the titles.
- Amnezia has an own help page for error 203 "Docker failed" ([link](https://docs.amnezia.org/troubleshooting/error-203)), which suggests that it is common. I did not open it. Jerry has no container, so the whole class is gone.

## 10. What the READMEs say about scope, threat model and responsibility

### Takeaway

Hardening tools warn loudly. Proxy panels promise ease and say nearly nothing. Two texts are worth copying in spirit: **Algo's question before a local install** (what will be replaced, no way back, type `yes`) and **geerlingguy's first sentence** ("the security of your servers is YOUR responsibility"). The legal part is already in Jerry's licence: sections 15 and 16 of the AGPL. The README only needs plain words about the scope.

### Cited Findings

All quotes are **verified** in the repositories at the listed commits.

**Responsibility**

| Tool | Quote | Where |
| --- | --- | --- |
| geerlingguy.security | "First, a major, MAJOR caveat: the security of your servers is YOUR responsibility. If you think simply including this role and adding a firewall makes a server secure, then you're mistaken." | README, first lines |
| debian-cis (OVHcloud) | "we can not guarantee that it will work for you. It will not magically secure any random host." | README, "Disclaimer" |
| Algo | "Use Algo at your own risk." and "once your Algo server has been deployed, it is yours to maintain" | `docs/faq.md` |
| konstruktoid/hardening | "The code is *not* idempotent and no longer actively maintained." | README, first lines |
| UBUNTU24-CIS | "This role **will make changes to the system** which may have unintended consequences." and "Testing is the most important thing you can do. Did we mention testing?" | README |
| How-To-Secure-A-Linux-Server | "As much as I hate to admit it, I do not know what all of these settings do." | README, kernel section |
| fscarmen sing-box | in Chinese: for study only, delete within 24 hours, the author is not responsible for users' misconduct | README, section 15 |

**Scope**

| Tool | Quote |
| --- | --- |
| Algo, before a local install | "Algo is designed for DEDICATED VPN servers only. … THERE IS NO UNINSTALL OPTION. If this server runs other services (web, database, mail, etc.), they will likely become inaccessible. … Type 'yes' to confirm you understand the risks and want to proceed". After "no": "Installation aborted by user. Your server was not modified." (`roles/local/tasks/prompts.yml`) |
| Algo, "Anti-features" in the README | "Does not claim to provide anonymity or censorship avoidance", "Does not install Tor, OpenVPN, or other risky servers" |
| Algo, README | "treat your Algo servers as disposable. Spin up a new instance when you need it, use it for your specific purpose, then destroy it completely." The reason given is privacy |
| 3x-ui | "This project is intended for personal use only. Please do not use it for illegal purposes or in a production environment." |
| get.docker.com | "It is not recommended to depend on this script for deployment to production systems." Yet six tools read here do exactly that |
| hwdsl2 | "Do not run them on your personal PC or Mac." |
| dev-sec, SSH role | "Warning: This role disables root-login on the target server! Please make sure you have another user with su or sudo permissions that can login into the server." |
| PiVPN | "PiVPN is maintained on a best-effort basis" |
| du_setup | "It is **idempotent**, **safe**, and suitable for **production environments**", and 220 lines later "Maintain out-of-band console access in case of SSH lockout." |

**Threat model.** Only Algo and angristan say who they do not protect from. Algo names three secret services in its "Anti-features". angristan: "Please review your threat models. Even if this script has security in mind and uses state-of-the-art encryption, you shouldn't be using a VPN if you want to hide from the NSA."

**No warning at all:** Amnezia ("Very easy to use - enter your IP address, SSH login, password and Amnezia will automatically install VPN docker containers to your server and connect to the VPN"), Marzban, Hiddify, v2ray-agent, 233boy. Amnezia in particular is made for people who never had a server before.

**Reporting a hole.** 3x-ui's `SECURITY.md` is short and good: do not open a public issue, use GitHub's private report, no bug bounty, "Only the latest release receives security fixes."

**The licence already limits the liability.** AGPL v3, section 15: "THERE IS NO WARRANTY FOR THE PROGRAM, TO THE EXTENT PERMITTED BY APPLICABLE LAW. … THE ENTIRE RISK AS TO THE QUALITY AND PERFORMANCE OF THE PROGRAM IS WITH YOU." Section 16 excludes damages. Read in Algo's copy of the licence. This is a statement about the text, not legal advice.

### Inferences

- A disclaimer that hides a known problem is worth nothing. "I did the best I could" is honest only when the README also lists what the tool does **not** do. Algo's list of anti-features is the best form: short lines that all start with "Does not".
- The consent has to come before the first change, on the admin's machine, and "no" must leave the server as it was.
- The strongest promise Jerry can make is a negative one: "Jerry never opens a panel, never turns passwords on, never adds a key that is not yours, leaves no program on the server that talks to this repository." Each of these is something that a tool in this list does.

**A draft for the README.** My wording, free to change:

> **What Jerry is for.** A new, empty server that will do one thing: run your proxy. Do not use it on a server with data or services that you care about. Jerry replaces the firewall rules and the SSH settings.
>
> **What you get.** The settings in `<list>`, tested with Ubuntu `<versions>` and Debian `<versions>` on `<date>`. Security updates and reboots happen by themselves. Nothing else does.
>
> **What Jerry does not do.** It does not hide that you run a server. It does not protect you from your provider. It does not watch the server. It does not update Xray by itself. It does not make backups: if something breaks, delete the server and run Jerry again.
>
> **Your part.** The server is yours. What you install on it later, who you give access to, and how you keep your key is up to you. There is no warranty (see the licence, sections 15 and 16).

**A draft for the question before the first change:**

> `<address>` (Ubuntu `<version>`, `<n>` MB RAM, up for `<days>` days)
> Jerry will now: create the user `<name>`, switch off root and password logins, replace the firewall rules, install updates, reboot.
> There is no undo. If this fails halfway: delete the server and start again.
> Type the address of the server to go on:

Typing the address, not `yes`, protects from the wrong terminal and the wrong server.

### Gaps

- I read READMEs and FAQs, not the web sites of the projects or their app stores.
- How courts see such texts differs by country. Not researched.

## 11. Licences

### Takeaway

Jerry is AGPL v3. It may take code from the GPL-3.0 and AGPL-3.0 tools and from the MIT and Apache-2.0 tools, if the notices stay. It must **not** take code from hwdsl2 (CC BY-SA 3.0) or from the four repositories without a licence file. In practice Jerry needs ideas from these tools, and ideas are free.

### Cited Findings

Licence of each repository: table "Repositories read" at the end. **verified** from the licence files.

| Group | Tools | May Jerry copy code? |
| --- | --- | --- |
| AGPL-3.0 | Algo, v2ray-agent, Marzban | yes, keep the copyright lines |
| GPL-3.0 | Amnezia, 3x-ui, Hiddify, XTLS/Xray-install, 233boy, fscarmen, Streisand, vps-harden, lockdown.sh, `fhs-install-v2ray`, ByeByeVPN | yes. Section 13 of both licences allows to "link or combine" them (**verified** in the texts). The copied part stays GPL-3.0 |
| MIT | Kamal, pyinfra, both angristan scripts, Nyr, PiVPN, geerlingguy, UBUNTU24-CIS, du_setup, jasonheecs, Dokku, nuclei-templates | yes, keep the copyright line and the licence text |
| Apache-2.0 | Outline, dev-sec, both konstruktoid projects, debian-cis, docker-install | yes, keep the notices, mark changes. Works with version 3 of the GPL family (own knowledge) |
| CC BY-SA 3.0 | hwdsl2 | **no**. Only version 4.0 has a one-way path to the GPL v3 (own knowledge). Do not copy lines |
| CC BY-SA 4.0 | How-To-Secure-A-Linux-Server | text and ideas with a source line. It is a guide, not code |
| No licence file | DigitalOcean's `automated-setups`, `Marzban-scripts`, chika0801, `PasarGuard/scripts` (its README points to a file that is not there) | **no**. Without a licence nobody has the right to copy |
| GPL-3.0 with an extra line | sing-box | code yes. "no derivative work may use the name or imply association with this application without prior consent": do not put the name into Jerry's name or logo |

### Inferences

- Short facts are not protected: a sysctl name, a path, one option of a command. A whole function or a config file with comments is. When in doubt, write it anew from the manual page and name the source of the idea in a comment.
- A file `THIRD_PARTY.md` with project, commit, licence and what was taken costs five minutes and keeps the question closed.
- The CIS roles are free software. The CIS benchmark document has its own terms (own knowledge). Take the setting, not the text.

### Gaps

- This is a reading of licence files by a researcher, not legal advice.

## 12. Tool by tool: what runs on the server, in order

Numbers in brackets are the items of round 1's checklist.

### Amnezia VPN client (desktop and phone app, sets the server up over SSH)

Source: `amnezia-vpn/amnezia-client`, branch `dev`, commit `e99f13b` (2026-12-22). Files: `client/core/controllers/selfhosted/installController.cpp`, `client/core/utils/selfhosted/sshClient.cpp`, `sshSession.cpp`, `client/server_scripts/*.sh`. All verified.

1. Connect with libssh, with a password or a pasted private key. No host key check at all (1.2 missing).
2. `check_user_in_sudo.sh`: is the user root, or in group `sudo` or `wheel`, and does `sudo -n` work (3.4).
3. `check_server_is_busy.sh`: `fuser /var/lib/dpkg/lock-frontend`, up to 30 tries with 10 s between them (preflight for 2.1).
4. `install_docker.sh`: `apt-get update`, then `docker.io`, `psmisc`, `lsof`, `sudo`, `apparmor` from the distribution. No `curl | sh`.
5. Is the port free (`lsof -i -P -n`)? Skipped on an update (8.1).
6. `prepare_host.sh`: folder `/opt/amnezia/<name>`, Docker network `amnezia-dns-net` 172.29.172.0/24, bridge `amn0`.
7. Remove an old container of the same name, upload a Dockerfile, `docker build --no-cache --pull`, `docker run --privileged --restart always`.
8. Create keys inside the container, only those that are missing (`xray/configure_container.sh`).
9. `setup_host_firewall.sh`: `sysctl -w net.ipv4.ip_forward=1`, drop ping, Docker forward rules, about 20 network sysctls (`tcp_congestion_control=hybla`), and a raw table rule against CVE-2026-98432 for kernels in the affected range. Nothing here is written to a file, so a reboot removes it (6.1, 6.5 only until the next boot).
10. Start the service in the container.

Not done: 2.1 to 2.9 (a button "Update server packages" runs `dist-upgrade`, another one reboots), 3.x, 4.x, 5.x, 9.x.

### Algo

Source: `trailofbits/algo`, commit `f7fc946` (2026-12-11). Files: `files/cloud-init/base.yml`, `server.yml`, `roles/common/`, `roles/privacy/`, `config.cfg`, `ansible.cfg`. All verified.

1. New cloud server: cloud-init user data does the access part before the first login: package upgrade (2.1), user `algo` with a locked password and `NOPASSWD` (3.3, 3.4), its key (3.5), a whole new `/etc/ssh/sshd_config` with port 4160, `PermitRootLogin no`, `PasswordAuthentication no`, `AllowGroups algo` (3.9, 3.16), `ufw --force reset`, removal of `sshguard`, restart of sshd.
2. Existing server ("local"): none of that. A warning, then the user types `yes`.
3. Wait for SSH, then for `/var/lib/cloud/data/result.json` (up to 480 s) (cloud-init has ended).
4. `apt` dist-upgrade, repeated up to 30 times with 10 s between tries (2.1).
5. Reboot when `/var/run/reboot-required` exists, wait for the connection up to 320 s.
6. unattended-upgrades: `50unattended-upgrades` with `-security`, ESM and `-updates`, `--force-confold`, unused kernels removed, automatic reboot written as `"false"` by default (2.3 to 2.7).
7. MOTD off (5.14), fallback DNS, a loopback address for the DNS service.
8. sysctl: forwarding on (needed by a VPN).
9. Packages: `iptables-persistent`, `apparmor-utils`, `wireguard`, `strongswan`, `dnscrypt-proxy`, all from Ubuntu.
10. Firewall as whole files `/etc/iptables/rules.v4` and `rules.v6`: input DROP, SSH port, VPN ports, limited ping (4.4 to 4.7, 4.11).
11. WireGuard, strongSwan and dnscrypt-proxy, each with a systemd sandbox drop-in, dnscrypt-proxy also with an enforced AppArmor profile (7.1, idea of 8.6).
12. Privacy role: log rotation of 7 days, VPN lines filtered out of rsyslog, shell history deleted, daily cleanup by cron (5.10 in another form).

Not done: 1.2 (host key check is switched off), 3.8, 4.15, 5.1, 9.x, 10.x, 11.1.

### Outline Server and Outline Manager

Source: `Jigsaw-Code/outline-server` (now `OutlineFoundation/outline-server`), commit `fccab3f` (2026-12-16), `src/server_manager/install_scripts/install_server.sh`. Outline Manager: `OutlineFoundation/outline-apps`, commit `b0b76b2` (2026-12-21), `server_manager/install_scripts/do_install_server.sh` and a second, slightly different copy of `install_server.sh`. All verified.

`install_server.sh`, started by hand on any Linux server:

1. CPU type check, `umask 0007`.
2. Docker missing: asks, then `curl https://get.docker.com/ | sh`.
3. Ask three web services for the public address (`icanhazip.com`, `ipinfo.io`, `domains.google.com`).
4. State folder `/opt/outline`, 16 random bytes as path of the management address, a random port, a self-signed certificate for 100 years with the server's address as name.
5. Start `quay.io/outline/shadowbox:stable` with `--net host --restart always` (8.3 in container form).
6. Start `nickfedor/watchtower` with the Docker socket: it looks for new images every 3600 s and installs them without asking (after the install: updates).
7. Wait until the service answers, create the first user, test its own public address, print which ports the firewall must let through. The script itself opens nothing.

`do_install_server.sh`, run by the Manager as DigitalOcean user data, does more:

1. **Turns password login back on** in `/etc/ssh/sshd_config` (the opposite of 3.9).
2. **`ufw disable`** (the opposite of 4.8).
3. Appends `Unattended-Upgrade::Automatic-Reboot "true";` to `50unattended-upgrades` (2.7). The comment gives the best short reason found anywhere: "so that critical updates are applied without the Outline user's intervention".
4. Appends BBR and fq to `/etc/sysctl.conf` (6.1).
5. Runs `install_server.sh`, writes the result into the server's tags at the provider.
6. Pipes two more scripts into `bash`: DigitalOcean's metrics agent and web console agent.

### Kamal (`kamal server bootstrap`)

Source: `basecamp/kamal`, version 2.13.0, commit `a60ddb0` (2026-12-18), `lib/kamal/cli/server.rb`, `lib/kamal/commands/docker.rb`. All verified.

1. Take a lock on the server (`mkdir` of a lock folder, with name, time and version inside).
2. `docker -v`: is it there? Then stop here.
3. Root, or `sudo -nl usermod`? If not, the host goes on a list and the run ends with one clear message.
4. `curl -fsSL https://get.docker.com || wget -O - … || echo "exit 1"`, piped into `sh`.
5. Not root and not in group `docker`: `sudo -n usermod -aG docker`, then `kill -HUP $PPID` to end the session, so that the next connection has the new group.
6. Run the user's own `docker-setup` hook.

Nothing else: no user, no SSH setting, no firewall, no updates.

### pyinfra (library and command line, runs on the admin's machine)

Source: `pyinfra-dev/pyinfra`, branch `3.x`, commit `b416f5f` (2026-12-22), version 3.11.3. It has no ready-made server setup. Topics 15 and 17 describe how it works. New here, all verified:

- The default for unknown host keys is `accept-new` (`connectors/ssh.py`), and this default also wins over `StrictHostKeyChecking yes` in the user's `~/.ssh/config`: the config file is only asked when the value is empty (`sshuserclient/client.py`, `parse_config`).
- `apt` operations take `wait_for_lock`, but the default is not to wait.
- `server.reboot` detaches the reboot from the session: `( sleep 1 && reboot ) </dev/null >/dev/null 2>&1 &`. It then compares the uptime before and after.

### angristan/wireguard-install and angristan/openvpn-install

Sources: commits `76c22c1` and `b330a02` (both 2026-12-08), one Bash file each (3,146 and 5,447 lines). MIT. All verified.

`wireguard-install.sh`:

1. Root check, release check (Debian 12+, Ubuntu 22.04+), refuses OpenVZ and LXC (1.4).
2. Asks, or takes defaults: port random from 49152 to 65535, network `10.66.66.1/24`, DNS 1.1.1.1.
3. `apt-get update`, `apt-get install wireguard iproute2 iptables procps qrencode curl ca-certificates` (2.2).
4. New key pair, `/etc/wireguard/params` (0600), rule scripts `add-wg0-rules.sh` and `rm-wg0-rules.sh`.
5. Uses the firewall that is already active: firewalld, nftables or plain iptables. Adds only its own rules, does not change the default policy (part of 4.1).
6. `/etc/sysctl.d/99-wireguard.conf`: forwarding, plus `accept_ra = 2` where the kernel learned its IPv6 route from the router (6.8).
7. AppArmor: Ubuntu 26.04 ships a profile for `wg-quick`. The script adds a line in `/etc/apparmor.d/local/wg-quick`.
8. Start and enable the unit, create the first client, check `is-active`.

`openvpn-install.sh` does the same and adds:

- Waits up to 300 s for apt. It reads both locks in `/proc/locks`: `/var/lib/dpkg/lock-frontend` and `/var/lib/apt/lists/lock`. Reason in its comment: `apt-get update` "fails at once when another process holds the package lists lock", `DPkg::Lock::Timeout` helps only `install` and `remove`.
- Deletes its own apt source file from an earlier broken run before the first `apt-get update`.
- Adds the OpenVPN apt repository with `signed-by`. If the repository has no packages for this release (HTTP 404), it falls back to the distribution's package.
- Easy-RSA 3.2.7 with a SHA-256 in the script. The only VPN installer read here that carries a hash of its download in its own source.
- Copies the vendor unit to `/etc/systemd/system/` and edits the copy, so later unit updates from the package do not arrive.

Not done by either: 2.1, 2.3 to 2.9, 3.x, 4.4 to 4.8, 5.x, 6.1, 9.x.

### hwdsl2/setup-ipsec-vpn

Source: commit `ab2c429` (2026-12-13), `vpnsetup.sh` and `vpnsetup_ubuntu.sh`. Licence CC BY-SA 3.0. All verified.

1. Checks: root, no OpenVZ, `/dev/ppp` in containers, release (Debian 10+, Ubuntu 20.04+), no wireless interface ("DO NOT run this script on your PC or Mac!"), form of all given values (1.4).
2. Waits for apt: `fuser` and `lsof` on both lock files, 200 times 3 s, then stops. Every apt command runs a second time when it fails.
3. Installs build tools, `libnss3-dev`, `xl2tpd`, and so on (2.2). Installs **fail2ban** "to protect SSH" (4.15), plus rsyslog on Debian 12 and later so that fail2ban has a log file.
4. Downloads three helper scripts from the `master` branch into `/opt/src`, no check.
5. Asks a file in another of his repositories which Libreswan version to use, downloads the source archive from GitHub, compiles it as root. No checksum, no signature (against 8.2).
6. Writes `/etc/ipsec.conf`, `/etc/ppp/chap-secrets` and others. Keeps the old file as `<file>.old-<date>`.
7. Appends to `/etc/sysctl.conf`: forwarding, redirects off, `rp_filter = 0`, 16 MB buffers, BBR (6.1, 6.5 in part). Debian 13 and Ubuntu 26.04 have no such file by default. `sysctl -p` reads it anyway, `systemd-sysctl` does not at the next boot (table 9b).
8. Puts its iptables rules at the top of INPUT and FORWARD. No default policy for INPUT, so the box stays open otherwise. Saves to `/etc/iptables.rules` and loads that at boot with its own unit.
9. Writes `/etc/rc.local`: 15 s after boot it restarts the two services and sets forwarding once more.
10. Prints server address, key, user name and password on the terminal.

Updates later: a second script that the admin must start by hand. The README says about OS updates: "This is optional, but recommended" (update and reboot before the install).

### Nyr/wireguard-install

Source: commit `775238b` (2026-09-16), one Bash file of 660 lines. MIT. All verified.

1. Checks: bash, release, root, `sbin` in `PATH`, TUN device in containers (1.4).
2. Asks: address, public address (looked up over plain HTTP at `ip1.dynupdate.no-ip.com`), port with default 51820, client name, DNS.
3. `apt-get update`, `apt-get install wireguard qrencode` and `iptables` if missing (2.2).
4. `/etc/wireguard/wg0.conf` with mode 0600, fixed network `10.7.0.0/24`, fixed IPv6 network `fddd:2c4:2c4:2c4::/64`.
5. `/etc/sysctl.d/99-wireguard-forward.conf`: forwarding only.
6. firewalld: opens its port. Else a unit `wg-iptables.service` that adds four rules at start and removes them at stop.
7. In containers without the kernel module: pipes a binary from the author's own server into `tar` as root, and a daily cron job replaces that binary from the same server. No checksum. The question about updates has the default "yes".

The smallest set of changes of all installers read: four files, no change to anything it did not create.

### Streisand (history)

Source: commit `af5eb7d`, last change 2020-04-11, for Ubuntu 16.04 only. GPL-3.0. Do not use it. All verified.

1. Local: new SSH key, provider API, new server. `host_key_checking = False` in `ansible.cfg` (against 1.2).
2. `common`: apt cache, packages, purge of unneeded packages, `upgrade: safe` (2.1), `unattended-upgrades` with `Automatic-Reboot "true"` at `00:00`, also for its third-party sources (2.3 to 2.7), sysctl.
3. `gpg`: a keyring from the repository. Every download is checked against it, also the ID of the signer. The strictest download check of all tools read.
4. `ssh`: a complete `sshd_config`: keys only, fixed list of ciphers, `LogLevel QUIET`, new RSA host key (3.9, 3.13).
5. Seven services on one box.
6. `ufw`: after the services. First the rule for SSH, then `state=enabled policy=deny` (4.4 to 4.8). Logging off.
7. A web page behind a password, with all client files on the server itself.

Lesson: it did most of the checklist in 2016, and it still became a liability. It was tied to one release (16.04), and nobody carried it to the next one.

### PiVPN

Source: commit `dc449df` (2026-12-04), `auto_install/install.sh` (3,950 lines). MIT. The README opens with "PiVPN is maintained on a best-effort basis". All verified.

1. Checks: release, root, existing install, host name (at most 28 characters), **75 MB free disk space**, IPv6 way out (1.4).
2. `apt-get update`, counts waiting updates and says: "We recommend you update your OS after installing PiVPN!" It does not update.
3. Asks for the interface and the Linux user that keeps the client files (at least one user with UID 1000 or higher must exist).
4. Clones its own repository, branch `master`, not pinned.
5. Installs WireGuard or OpenVPN from the distribution. OpenVPN apt key from the clone, Easy-RSA 3.2.3 by `curl | tar` without a checksum.
6. **Random private network** for the VPN: it takes a random /24 and skips the ones in use and twelve popular ones.
7. `/etc/sysctl.d/99-pivpn.conf`: forwarding, `accept_ra=2` (6.8).
8. Firewall: if ufw is active, it inserts its rules in ufw. If not, plain iptables plus `iptables-persistent`. It counts the existing rules first and adds an INPUT rule only when it is needed. Every rule carries a comment (`wireguard-input-rule`), and the uninstaller removes exactly those.
9. **unattended-upgrades** (2.3, 2.4): asks, and takes "yes" when it runs without questions. The text says honestly: "It will NOT automatically reboot the server so to fully apply some updates you should periodically reboot."
10. Asks for a reboot at the end (default "no").

A second run finds `/etc/pivpn/<vpn>/setupVars.conf` and offers three ways: Update (scripts only), Repair (reinstall with the old answers), Reconfigure (new answers).

### 3x-ui

Source: commit `78741a4` (2026-12-22), `install.sh` (2,830 lines), `x-ui.sh` (4,751 lines), `x-ui.service.debian`. GPL-3.0. All verified.

What `install.sh` does:

1. Root and release check. Nothing about memory, disk or a proxy that is already there.
2. `apt-get update`, `apt-get install curl tar tzdata socat ca-certificates openssl cron` (2.2).
3. Downloads the panel with its own Xray inside. Since version 3.8.0 the SHA-256 file next to the release is **required**: the script stops when it is missing or wrong. This finds a broken download. It does not help when the release itself is replaced, because both files come from the same place.
4. Unpacks in a staging folder and checks the content before it stops the old version. When something fails, an EXIT trap starts the old service again.
5. Random user name (10), password (10), path (18), port (1024 to 62000).
6. Certificate: domain, or a six-day certificate for the bare address (default), own files, or none. Installs `acme.sh` with `curl -s https://get.acme.sh | sh`, not pinned.
7. Without a terminal (`curl | bash`, cloud-init) the default is **no TLS, all interfaces**: "Cloud images must stay reachable on their public interface."
8. Writes user, password, port, path and API token to `/etc/x-ui/install-result.env` (0600), and prints them.
9. Asks about fail2ban, but only to limit the addresses per client. Default "no".
10. Unit with a real sandbox: `NoNewPrivileges`, `ProtectSystem=full`, `ProtectHome=read-only`, four capabilities, `SystemCallFilter=@system-service` where systemd is new enough (8.6). The panel still runs as root.

What only the menu (`x-ui`) does, when the admin chooses it:

- BBR in `/etc/sysctl.d/99-bbr-x-ui.conf`, with the old values in the first line for the way back (6.1).
- ufw: `allow ssh, http, https, 2053/tcp, 2096/tcp`, then `ufw --force enable`. Two traps. The panel port is random since long, so this step cuts the admin off from the panel. And `allow ssh` means port 22, whatever port sshd uses.
- fail2ban on Ubuntu 24.04 and later: `python3 -m pip install pyasynchat --break-system-packages`, a package from PyPI as root, not pinned.
- The list of ports that the ban must never cover comes from `Port` lines in `/etc/ssh/sshd_config`. A port that is set in a drop-in file is not seen.
- Update: `bash <(curl … main/update.sh)`, started by hand or from the web page. No timer.

### Marzban, and its successor PasarGuard

Sources: `Gozargah/Marzban` commit `7f396db` (**last change 2025-01-09**), `Gozargah/Marzban-scripts` commit `24a772d` (2025-03-09), `PasarGuard/scripts` commit `95845c7` (2026-11-17). All verified.

`marzban.sh install`:

1. Root and release check.
2. `curl -fsSL https://get.docker.com | sh` when Docker is missing. `yq` as a binary from GitHub, no checksum.
3. Installs itself to `/usr/local/bin/marzban` from the `master` branch.
4. Compose file, `.env` and Xray config are fetched from the `master` branch into `/opt/marzban` and `/var/lib/marzban`.
5. Starts `gozargah/marzban:latest` with `network_mode: host` and `restart: always`. Fixed port 8000, fixed path `/dashboard/`.
6. The admin account does not exist until you create it with `marzban cli admin create --sudo`. No default password.

**Worth copying:** when no certificate is set, the program binds to `127.0.0.1` only and prints the `ssh -L` command for the admin (`main.py`). A forgotten setting fails closed. 3x-ui does the opposite in its unattended mode.

Nothing about SSH, firewall, updates, time or swap. Update: `marzban update` by hand, which pulls `latest`.

PasarGuard keeps the same layout (`/opt/pasarguard`, `pasarguard/panel:latest`, `get.docker.com`). New: checks whether the port is free before it starts, certificates for bare addresses, tests for its scripts.

### Hiddify-Manager

Source: branch `dev`, commit `247329c` (2026-12-16). GPL-3.0. Ubuntu 22.04, 24.04, 26.04 only. All verified.

1. Root and release check. The README asks for 1 GB memory and 10 GB disk, the script does not test it.
2. `apt-get update`. The progress window says "Upgrading Linux Packages for extra security...", but the upgrade lines are commented out (against 2.1).
3. **Removes needrestart** and apache2 (the opposite of 2.9).
4. Waits up to 900 s for the package lock (`DPkg::Lock::Timeout=900`). Comment: "On a fresh server unattended-upgrades usually holds the dpkg lock for minutes".
5. Downloads binaries listed in `packages.lock`: name, version, architecture, URL, **SHA-256**. Stops on a mismatch. The best form of pinning found in the panel group.
6. DNS repair: if the system resolver fails but 8.8.8.8 answers, it rewrites netplan. The comment explains why it must not do this at boot.
7. `/etc/sysctl.d/hiddify.conf`: 24 values, BBR by a second script, also in `/etc/sysctl.conf` (6.1 to 6.3).
8. Journal cap in `/etc/systemd/journald.conf.d/hiddify.conf`, log rotation (5.10).
9. **Time zone: Asia/Tehran for everybody**, except Asia/Shanghai and Europe/Moscow by panel setting (against 5.7).
10. If password login over SSH is on, it writes a warning into `/etc/motd` and into its menu. It changes nothing (3.9 as advice only).
11. Services in parallel. Failed steps are collected, the run goes on, and the end says which ones failed.
12. Sudo rule for the panel user: exactly one script, no wildcard (`/etc/sudoers.d/hiddify`).
13. A cron job runs the **whole installer again at every boot** and one more job updates the panel daily at 03:00 when the panel setting is on.

The menu has a "Remote Assistant": it appends a fixed SSH key of the developers to `/root/.ssh/authorized_keys` and asks the admin to send the server address to a Telegram bot. It stays until the admin runs the second menu item that removes it.

### mack-a/v2ray-agent

Source: commit `b66eb9b` (2026-12-15), one Bash file of 13,171 lines. AGPL-3.0. All verified.

1. Root and release check. `dpkg --configure -a` on Ubuntu, `apt update`, many packages, output sent to `/dev/null`.
2. Downloads `acme.sh` by `curl | sh`, nginx from the nginx apt source. The nginx key goes to `/etc/apt/trusted.gpg.d/`, so apt trusts it for every source (against 7.10).
3. **Checks the domain:** asks public DNS servers for the address and compares it with the server's own address. Stops when they differ.
4. **Checks the port from outside in:** starts a small nginx page on the port and fetches it through the public name. When the answer does not come back, it names the cloud provider's firewall as the likely cause and stops. Outline does the same with its management address. Weak spot of both (**inference**): the request starts on the server itself. If the public address sits on its own network card, the packet never leaves the machine and the provider's firewall is not tested. Jerry runs on the admin's machine and can do the real test.
5. Opens its port in ufw, firewalld or saved iptables, whatever is active. Every iptables rule carries the comment `(mack-a)`.
6. Core programs from GitHub "latest", no checksum. It does run `<binary> version` before it replaces the old file.
7. Units run as root, without a sandbox.
8. Own cron job for certificate renewal, daily. A second one for the geo files when the admin chooses it.
9. BBR through a menu item: downloads and runs a third person's kernel script from its `master` branch as root.

The README's install command is `wget … --no-check-certificate …` followed by running the file as root: TLS checking is switched off for the very file that gets root.

### 233boy/Xray and 233boy/sing-box

Sources: commits `66e0422` and `6082f1b` (both 2026-11-02). GPL-3.0. Verified for Xray, the sing-box version has the same `_wget` function.

1. Root, package manager, systemd check.
2. Turns time synchronisation on: `timedatectl set-ntp true` (5.6). The only panel or one-click script that does it.
3. Downloads the program, its own scripts and `jq`, in parallel. All of them through a function named `_wget`, which is `wget --no-check-certificate`. **No certificate check and no checksum:** whoever sits on the path can replace a program that runs as root.
4. Tests the archive (`unzip -tq`) and looks for the expected file names.
5. Unit file in `/lib/systemd/system/`, the folder that belongs to packages.
6. BBR lines in `/etc/sysctl.conf`.
7. Creates one configuration with random port and random values, prints the link.

A second run stops with "already installed" and names the command for a reinstall.

### fscarmen/sing-box

Source: commit `dfd84d7` (2026-12-13), 8,311 lines. GPL-3.0. All verified.

1. Tests whether two GitHub hosts answer. If one of them fails, **every download goes through a private mirror** (`ghproxy.lvedong.eu.org` or `accel.cloudflare.nyc.mn`), with `wget --no-check-certificate`, no checksum, as root.
2. The version comes from a file `force_version` in the repository, which can hold a release back when it is broken. Good idea: the author can steer every new install away from a bad version within minutes. Bad detail: no hash comes with it.
3. Fixed values: first port 8881, server name `addons.mozilla.org` in its self-signed certificate, folder `/etc/sing-box`.
4. Firewall: finds the first `REJECT` or `DROP` rule in INPUT and inserts its own rule **before** it. Changelog of 2026-10-13: before that, ports were unreachable "on images such as Oracle OCI and OpenVZ".
5. Reports every run to a counter: `stat.cloudflare.now.cc/updateStats?script=…`.

### XTLS/Xray-install and v2fly/fhs-install-v2ray

Topic 08 covers Xray-install (commit `9d3ad49`) in full. For the comparison: both download the `.dgst` file from the same release and compare SHA-256. fhs-install-v2ray had its last change on 2024-11-05. Neither touches anything on the server besides its own files.

### SagerNet/sing-box itself, and chika0801/sing-box-install

Sources: commits `3a4e9ab` (2026-12-21) and `77c7fa6` (2024-11-08). Verified.

The project has no one-line installer in its repository. Its unit file `release/config/sing-box.service` has no `User=` and no sandbox lines. The chika0801 README sends readers to `bash -c "$(curl -L sing-box.vercel.app)" @ install`: a script of another person on a short address, run as root, with no checksum. The licence of sing-box is GPL-3.0 with an extra clause: no derived work may use the name or suggest a link with the project without consent.

### dev-sec/ansible-collection-hardening

Source: commit `184fb41` (2026-12-03). Apache-2.0. Verified.

1. `os_hardening`, in this order: auditd, cron, Ctrl-Alt-Del, limits, `login.defs`, file rights, PAM, module blacklist, profile, securetty, SUID files, sysctl, accounts, `.rhosts`, `.netrc`, apt, SELinux.
2. The README says what it leaves out: "It will not: Update system packages / Install security patches".
3. `ssh_hardening` replaces the whole `sshd_config`. The template has no `Include` line, so files in `sshd_config.d` stop working. Ansible checks the new file with `sshd -T -C user=root -C host=localhost -C addr=localhost -C lport=22 -f %s` before it is put in place (3.9).
4. It **masks `ssh.socket`** on Ubuntu 22.04 and later and on Debian 12 and later (issue 763).
5. Defaults: root login off, passwords off, TCP forwarding off, `MaxAuthTries 2`, `LoginGraceTime 30s`, `LogLevel VERBOSE`, `DebianBanner no`, port 22. Removes short DH moduli (3.13).
6. Sets `ip_forward` to 0. Docker and every VPN need an override (6.x).

Lockout notes from its own README: "Warning: This role disables root-login on the target server! Please make sure you have another user with su or sudo permissions that can login into the server." And: "With default PAM configuration setting a password expiry for users will also block SSH key logins after the password has expired". No firewall, no login test, no rollback. When the port was changed, the next run fails until the inventory is changed too.

### konstruktoid/hardening (script)

Source: commit `ae66e9a` (2026-12-14). Apache-2.0. Verified. The README says: "The code is *not* idempotent and no longer actively maintained."

1. Refuses to run until the admin has put any text into `CHANGEME=''` in the config file: "Add something just to verify that you actually glanced the code".
2. ufw on, SSH open only for `FW_ADMIN`. The automatic value comes from `who`, so it is the address the admin has at that moment. A new address at home means a lockout (4.4 to 4.8).
3. Unused protocols, file systems and modules off (7.5). Limits for systemd, resolved, logind, journald, timesyncd (5.6, 5.10).
4. Then `apt-get … --force-confdef --force-confold --with-new-pkgs upgrade` (2.1): firewall before upgrade.
5. sudo, `login.defs`, sysctl (into `/etc/sysctl.conf`), limits, users, packages, psad, core dumps, USBGuard, Postfix, rkhunter.
6. `sshd_config` by `sed`, no `sshd -t`, then a restart (against 3.9).
7. PAM, cron, auditd, AIDE, SUID bits, compilers, umask, AppArmor to enforce, `/tmp` noexec with an apt hook.
8. Prints that a reboot is needed. It does not reboot.

### konstruktoid/ansible-role-hardening

Source: commit `e4cee5c` (2026-12-14). Apache-2.0. Verified.

1. ufw with default deny **in and out**. SSH only from `sshd_admin_net`, default `192.168.0.0/24` and `192.168.1.0/24`. Run with the defaults against a rented server, it closes SSH for every public address.
2. Sets `nf_conntrack_tcp_be_liberal=1` before it turns the firewall on, "to keep connections alive" (Ansible issue 45446).
3. Gives each of its ufw rules the comment "ansible managed" and deletes every rule without it. So a second run cleans up without `ufw reset`.
4. `unattended-upgrades` on, security only, `reboot: false` (2.3 to 2.7).
5. Puts its SSH settings into `sshd_config.d` and clears other files there. Checked with `sshd -T -C …`.
6. Sets `net.mptcp.enabled=0`. The README says it takes away the path of the public exploit for CVE-2026-98432, but that "a patched kernel is still required".

### geerlingguy.security and geerlingguy.firewall

Sources: commits `7a1fe0e` (2026-10-31) and `39abac5` (2026-12-09). MIT. Verified.

1. fail2ban (4.15).
2. SSH: single lines in `/etc/ssh/sshd_config`, each checked with `sshd -T -f %s`. Root login off, passwords off. It creates no user: with root as the only account that is a lockout (3.3, 3.9).
3. Sudoers lines.
4. `unattended-upgrades` with security origins. `Automatic-Reboot` default "false", time 03:00 (2.3 to 2.7).
5. The firewall role is separate. It writes an iptables script, opens 22, 25, 80 and 443 by default, and handles IPv4 and IPv6. While it reloads, the policy is ACCEPT: open for a moment, but never locked out.

**Inference:** it edits only the main file. On an image where cloud-init wrote `PasswordAuthentication yes` into `sshd_config.d`, that file is read first and wins. Passwords stay on, and the role reports success. Topic 01 has the rule.

### ansible-lockdown/UBUNTU24-CIS

Source: commit `adabadb` (2026-12-10), CIS benchmark 2.0.0, 333 controls. MIT. Verified.

1. Checks before it changes anything: release, Ansible version, **that the sudo user has a password and is not locked** before sudo starts to ask for one ("It can break access"), that root has a password, that the default boot loader hash was changed.
2. All CIS sections in order. In the firewall section it allows OpenSSH first, then sets deny for in, out and routed.
3. `sshd_config` changes with `validate: 'sshd -t -f %s'`.
4. `skip_reboot: true`: it warns that a reboot is needed.
5. Its optional audit program is loaded with a pinned version and SHA-256, and on request with a signature check against a pinned key fingerprint (8.2 in its best form, see section 4).

### ovh/debian-cis

Source: commit `7e29954` (2026-10-28), Debian 11, 12 and 13. Apache-2.0. Verified.

One script per check. Each has a status in its own config file: `disabled`, `audit` or `enabled`. `--audit` only reads, `--apply` changes what is `enabled`. The default is not to change. It copies a file with a time stamp before it edits it. The audit can run as a normal user through `sudo -n`. Its own test suite uses one shape for every check: audit must fail, apply, audit must pass. This is the best model for Jerry's audit mode.

### buildplan/du_setup

Source: commit `1f8dc97` (2026-12-08), version 0.82.3, one Bash file for Debian and Ubuntu. MIT. Verified. **The only tool in this list that has the new login tested and that can go back.**

1. Checks, questions, packages, user, system settings.
2. ufw, fail2ban or CrowdSec.
3. SSH:
   1. checks the key and the file rights, as `StrictModes` would;
   2. asks the admin to log in from a **second terminal** before anything is changed. The question is "Can you successfully log in using your SSH key?", the default is no, and it turns to no after 300 seconds;
   3. writes `10-hardening.conf`, and an override for the socket or the service, whichever is in use;
   4. `sshd -t`, then a look at the effective values;
   5. keeps the old port open in ufw as "Temporary SSH for transition";
   6. restarts, checks with `ss` that the port listens, asks for a second test. After three failed tries it calls `rollback_ssh_changes`.
4. Two-factor login (optional), automatic updates (**the default answer is "n"**), chrony, DNS, sysctl, Docker, mesh VPN, backup, swap, audit, removal of provider packages.

Weak spots:

- The rollback lives in the shell of the admin. There is no `HUP` trap and no systemd timer (searched). When the session dies, nobody rolls back (**inference**).
- Its test for "root login is off" is `ssh -o BatchMode=yes root@localhost true`. Root has no key for itself, so this fails on every server, also when root login is on. A negative test that cannot fail (**inference** from the code).
- It is loaded from the `main` branch. The `.sha256` file lies in the same repository: it finds a broken download, not a changed repository.

### do-community/automated-setups (DigitalOcean)

Source: commit `df282c1` (2018-04-24), for Ubuntu 18.04. No licence file. Verified. Archived in practice: no change for eight years.

1. Fixed user name `sammy` with sudo (3.3). Moves the password hash of root to that user and locks root's password. If there is none: deletes the user's password and forces a new one at first login.
2. Copies root's `authorized_keys` (3.5).
3. `PermitRootLogin prohibit-password`, restart only if `sshd -t -q` passes (3.9).
4. `ufw allow OpenSSH`, `ufw --force enable` (4.4 to 4.8).

No upgrade, no automatic updates, no login test.

### jasonheecs/ubuntu-server-setup

Source: commit `6fc7579` (2022-04-18). MIT. Verified.

1. Asks for user name and public key. Gives the user sudo without a password **for the run only** and takes it back in a trap on EXIT, HUP, INT and TERM (3.4).
2. `sed` on `sshd_config`, no `sshd -t`.
3. `ufw allow OpenSSH`, enable.
4. Swap of twice the memory, at most 4 GB (5.1). `vm.swappiness` into `/etc/sysctl.conf`.
5. Time zone (default Asia/Singapore), time synchronisation.
6. Restarts SSH as the last step. No upgrade.

### Older one-click hardening scripts (akcryptoguy/vps-harden 2020, dolegi/lockdown.sh 2020)

Commits `363130a` and `2839ac8`. Both GPL-3.0, both without changes since 2020. Verified. Read only for their mistakes:

- vps-harden tests `[ -n "/root/.ssh/authorized_keys" ]` before it offers to turn passwords off. That tests a piece of text, not a file: it is always true. An admin without a key gets the same offer and locks himself out.
- lockdown.sh opens only port 141 in iptables in step 2. `sshd` moves to port 141 only in step 9, which the admin can refuse. Yes to the first and no to the second is a lockout. IPv6 is not filtered at all: the script saves the empty `ip6tables` rules.
- lockdown.sh turns on `UsePAM no` and `AllowUsers <user>` by adding lines to the end of `sshd_config`. The first value wins there, so lines at the end may do nothing.

### Two server bootstraps from the container world: get.docker.com and Dokku

Sources: docker-install commit `8ad27bd` (2026-11-06), Apache-2.0. Dokku commit `6f3ed62` (2026-12-21), MIT. Verified.

`get.docker.com`: apt repository with `signed-by=/etc/apt/keyrings/docker.asc` (7.10), but the key itself comes over HTTPS without a fingerprint check. Prints the commit of the script that runs. Has `--dry-run`. Warns and waits 20 seconds when Docker is already there. Its own words: "This script is not recommended for production environments."

Dokku: release check, host name check, warning below 1 GB of memory, then `curl https://get.docker.com/ | sh`, then its own apt repository from packagecloud with the key in `/etc/apt/trusted.gpg.d/`, so apt trusts that key for every source. Answers of the installer go in through `debconf-set-selections`.

## 13. What Jerry should copy, and what it should avoid

### Takeaway

Copy small habits, not whole tools. The best ones are cheap: test the new way in before closing the old one, check a config before and after the swap, write the "done" mark last, keep hashes in your own repository, print nothing that a person has to interpret. The mistakes are cheap as well: a missing TLS check, an empty answer that means yes, a fixed port that names the tool.

### Cited Findings

**Copy.** Each row is **verified** in the source of the tool named. Details are in the sections named.

| Pattern | Seen in | Why it is good | How it fits Jerry |
| --- | --- | --- | --- |
| New config next to the old one, test, swap with `mv`, restart, look, put the old one back, tell the user which of the three results it was | Amnezia (section 3) | the only complete sequence in the field | for `sshd`, for Xray's config, for the unit file. Add: does the port answer? |
| A step has a name. Its log is shown only when it failed | Outline `run_step` | the admin sees 15 short lines, not 3,000 | one script per phase, one line per step |
| Unpack and check the new version, then stop the old one. A trap starts the old one again | 3x-ui since 2026-12-21 | a broken download costs nothing | for the Xray update |
| Version and SHA-256 in the tool's own repository, and the fingerprint of the signing key where there is one | Hiddify, angristan OpenVPN, UBUNTU24-CIS | the hash and the file come from two different places | one or two entries, changed together with the version, by a reviewed commit |
| Second login before the old way closes, both ports open meanwhile, way back | du_setup | the only tool that saw the lockout coming | open the second connection from Jerry itself, and let a timer on the **server** do the way back |
| Test the end state before the old state goes | UBUNTU24-CIS (sudo) | catches the "I am still root, so it seems to work" error | before root is locked: new login as the user, then `sudo -n true` |
| Access part in cloud-init user data | Algo | there is no weak first minute | print a user-data text for people whose provider has the field |
| Wait for cloud-init, read its result, not only the end | Algo (`result.json`) | the image still works on itself when SSH answers | topic 05 |
| Wait for both apt locks, name the holder, with a limit | angristan OpenVPN | covers `apt-get update` too, which apt's own lock option does not | section 9 |
| Comment on each firewall rule | PiVPN, konstruktoid, v2ray-agent | rules can be counted, found and removed exactly | `comment '<text>'` in ufw. Local file, so the name of the tool is no problem |
| Lock on the server by `mkdir`, with name and time inside | Kamal | two runs at once cannot mix | under `/run`, so a reboot clears it |
| Print the commit of the script and offer a dry run | get.docker.com | a bug report says what really ran | `jerry --version` in every log, `--dry-run` prints the scripts |
| Fail closed when a setting is missing | Marzban: without a certificate the panel listens on loopback only | a forgotten setting is safe | no default that opens something |
| Audit, apply, audit again, and test in that shape | debian-cis | proves that the change did what it says | Jerry's `check` command is the same code before and after |
| Secrets through a file or stdin, never on the command line | Kamal | `ps` shows command lines to every user | stdin of the SSH channel |
| Draw a value once and store it | Algo, after its bug of 2025-11-28 (section 3) | a second run gives the same server | port, reboot time, names: in the server's file on the admin's machine |
| Write only your own files | Nyr, 3x-ui | undo is "delete the file" | drop-ins with Jerry's file names |
| "Permission/security issues should fail; optional features can warn" | Algo's rule for its developers | one clear line between stop and go on | the same rule |
| "Nothing was changed" as a message | Algo, Amnezia | the most useful sentence after an error | say it whenever it is true |

**Avoid.** Again all **verified**.

| Mistake | Seen in | What it caused, or can cause |
| --- | --- | --- |
| TLS check off for files that run as root | 233boy, fscarmen, v2ray-agent, 3x-ui before 2.5.3 | anybody on the path gets root. CVE-2025-29331 |
| `latest`, `main`, `master` as version | nearly all | tomorrow's run is a different tool than today's test |
| An updater with root rights that asks a foreign server every hour or night | Outline (Watchtower), Nyr in containers, Hiddify | one lost account opens every server |
| The mark "installed" before the end | angristan WireGuard | half a server that says "already installed" |
| An empty answer or a closed terminal starts an action | 3x-ui, PiVPN, angristan | certificates deleted, endless loops |
| A failed test leads to a change | Hiddify (IPv6 off for ever, network files rewritten) | a slow minute becomes a permanent fault |
| `A \|\| B && C` | Hiddify | one more firewall rule on every run |
| `pkill` by name | Hiddify | killed its own database at every boot |
| The whole installer at every boot | Hiddify | every bug of the installer runs again on a working server |
| Decide by words in the output | Amnezia, older code | breaks with the language and the version |
| The same version number in two files | Amnezia | they were different on the day of reading |
| Password logins on, for convenience | Outline on DigitalOcean, the wiki of 3x-ui | the opposite of the goal |
| An own fixed SSH port | Algo 4160, lockdown.sh 141 | tells every scanner which tool it was |
| `/etc/sysctl.conf` | Outline, hwdsl2, 233boy, jasonheecs, and Hiddify's extra script | on Debian 13 and Ubuntu 26.04 the file is not read at boot, so the setting is gone after the first reboot (table 9b) |
| Appending to the end of `sshd_config` | several | the first value wins, so the added line can be dead |
| Replacing the whole `sshd_config` without `Include` | dev-sec, Algo | drop-ins of the distribution and of the admin stop working |
| `passwd -d` for "this user has no password" | DigitalOcean script, jasonheecs | that is an **empty** password, not a locked one. Ubuntu's `common-auth` has `nullok` (24.04 and 26.04), so the console lets this user in without one. SSH refuses only because `PermitEmptyPasswords` is off by default. Right: `adduser --disabled-password` or `passwd -l`. Check: `passwd -S <admin>` shows `L`, not `NP` or `P` (`L` for a `*` field was seen in the sandbox) |
| A test that cannot fail | du_setup (`ssh root@localhost`), vps-harden (`[ -n "/path" ]`) | a green tick without meaning |
| Packages that bring other packages | 3x-ui: `cron` brought a mail server on Debian 13, `fail2ban` brought a second firewall on CentOS 7 | new open ports, closed panel |
| The developers' key on the server | Hiddify's assistant | a hole by design |
| Time zone of one country | Hiddify | tells where the admin is. Use UTC |
| "Read the code" as the only safety | konstruktoid script | nobody does |

### Inferences

**Seven rules that cover nearly everything above:**

1. Nothing on the server may trust a third party after Jerry has left. Only the distribution's signed packages change the server.
2. Every value that can be seen before a login is either the distribution's default or random per server. Nothing in between.
3. Every change has the shape: check, write next to it, test, swap, look, undo.
4. Three results for every check: yes, no, unknown. Unknown stops.
5. No question and no waiting for a key on the server.
6. The way back does not depend on the admin's connection.
7. The last step is a reboot, and the final report comes from tests after it, made from the admin's machine.

### Gaps

- Rules 3, 6 and 7 together exist in no tool I read, so there is no field experience with them. The lab notes 22 and 23 are the first test.

## For other topics

Short notes for the author of the final report. Each is **verified** in the source named, unless marked.

- **Topics 01 and 15 (host keys):** pyinfra's default is `accept-new`, and it also wins over `StrictHostKeyChecking yes` in the user's `~/.ssh/config`. The config file is asked only when the value is empty (`sshuserclient/client.py`).
- **Topic 01 (accounts):** an expired password can block a login with a key. dev-sec adds `no_pass_expiry` to `pam_unix` for that reason. Do not set password expiry on a server with key logins. `passwd -d` makes an empty password (section 13).
- **Topic 01 (socket):** dev-sec masks `ssh.socket` on Ubuntu 22.04 and later and on Debian 12 and later, and uses the service. du_setup writes an override for whichever is active.
- **Topic 02 (firewall):** konstruktoid's role sets `net.netfilter.nf_conntrack_tcp_be_liberal=1` before it turns the firewall on, "to keep connections alive" (it names Ansible issue 45446). An existing `REJECT` at the end of the image's rules makes later rules useless (Oracle images).
- **Topic 03 (updates):** Algo's own copy of `50unattended-upgrades` missed the ESM sources until 2026-11-12. `DPkg::Lock::Timeout` does not cover `/var/lib/apt/lists/lock`, the lock of `apt-get update`. On Debian 13, installing `cron` with recommended packages brings the mail server exim4.
- **Topic 03 and 24 (CVE-2026-98432):** Amnezia ships a firewall rule against it for people who do not update, and corrected the list of affected kernels a month later. konstruktoid turns MPTCP off (`net.mptcp.enabled=0`), which removes the public way to use the hole. Neither replaces the fixed kernel and the reboot.
- **Topic 05 (cloud-init):** the first line of the user data must be exactly `#cloud-config`. Algo lost its whole SSH setup on DigitalOcean over this in August 2025.
- **Topics 08 and 20 (sandbox):** `ProtectKernelTunables=yes` broke one feature of Xray in 3x-ui (a WireGuard output that writes `rp_filter`). Their fix keeps the option and opens `/proc/sys/net` only. A plain REALITY server does not need that.
- **Topic 08 (config change):** `xray -test -config <file>` before the swap, and the way back, are in Amnezia's code (section 3).
- **Topic 19 (Debian):** hwdsl2, dev-sec, PiVPN and debian-cis support Debian 13. What PiVPN had to change for it (`4b55f32`, 2025-08-13): the package `dnsutils` is called `bind9-dnsutils`, and `dpkg-query -S` finds kernel modules only under `/usr/lib/modules/…`, no longer under `/lib/modules/…`.
- **Topic 24 (attack surface):** new material for its table of incidents: FirewallFalcon Manager (section 6), the three wg-easy and x-ui CVEs of summer 2026, and the wiki of 3x-ui that tells people to turn root logins with a password on (section 9).

## Not done

- **Issue trackers, release pages and advisory pages on GitHub** could not be opened from the sandbox. Sections 6 and 9 use commit histories, the public CVE list, the projects' own help pages and web search instead.
- **No count of installed panels.** The scanner databases need an account.
- **No tool was run**, as the task says. What happens after a failure is read from the code.
- **The guides of DigitalOcean and Linode** that round 1 lists from memory could not be read: one page came back empty, the other was not in the public repository. DigitalOcean's old script confirms the order user, SSH, firewall.
- **Server parts not read:** the panel code of Hiddify (separate repository), the web part of 3x-ui and Marzban beyond defaults and security commits, the backup and mesh parts of du_setup, most single controls of the CIS roles.
- The second audit report on Amnezia (2023 or 2024) exists and was not read.

## Repositories read

All read from a shallow `git clone` of the default branch on 2026-12-22. Commit and commit date as cloned. "Licence" is the licence file in the repository.

| Repository | Branch | Commit | Commit date | Licence |
| --- | --- | --- | --- | --- |
| `amnezia-vpn/amnezia-client` | `dev` | `e99f13bfb700` | 2026-12-22 | GPL-3.0 |
| `trailofbits/algo` | `main` | `f7fc946b6eca` | 2026-12-11 | AGPL-3.0 |
| `Jigsaw-Code/outline-server` (now `OutlineFoundation`) | `master` | `fccab3f426c5` | 2026-12-16 | Apache-2.0 |
| `OutlineFoundation/outline-apps` | `master` | `b0b76b2cf9dc` | 2026-12-21 | Apache-2.0 |
| `basecamp/kamal` | `main` | `a60ddb0813e0` | 2026-12-18 | MIT |
| `pyinfra-dev/pyinfra` | `3.x` | `b416f5febdf1` | 2026-12-22 | MIT |
| `angristan/wireguard-install` | `master` | `76c22c1f7cbd` | 2026-12-08 | MIT |
| `angristan/openvpn-install` | `master` | `b330a02a1a30` | 2026-12-08 | MIT |
| `Nyr/wireguard-install` | `master` | `775238b7f71b` | 2026-09-16 | MIT |
| `hwdsl2/setup-ipsec-vpn` | `master` | `ab2c4290e41f` | 2026-12-13 | CC BY-SA 3.0 |
| `pivpn/pivpn` | `master` | `dc449dff210d` | 2026-12-04 | MIT |
| `StreisandEffect/streisand` | `master` | `af5eb7dac157` | 2020-04-11 | GPL-3.0 |
| `XTLS/Xray-install` | `main` | `9d3ad49a3294` | 2026-11-17 | GPL-3.0 |
| `MHSanaei/3x-ui` | `main` | `78741a436c0b` | 2026-12-22 | GPL-3.0 |
| `Gozargah/Marzban` | `master` | `7f396db3e703` | 2025-01-09 | AGPL-3.0 |
| `Gozargah/Marzban-scripts` | `master` | `24a772d297c7` | 2025-03-09 | no licence file |
| `PasarGuard/scripts` | `main` | `95845c7638dd` | 2026-11-17 | README points to a licence file that is not there |
| `hiddify/Hiddify-Manager` | `dev` | `247329cc9f18` | 2026-12-16 | GPL-3.0 |
| `mack-a/v2ray-agent` | `master` | `b66eb9bb8d68` | 2026-12-15 | AGPL-3.0 |
| `233boy/Xray` | `main` | `66e04223735b` | 2026-11-02 | GPL-3.0 |
| `233boy/sing-box` | `main` | `6082f1bf70ed` | 2026-11-02 | GPL-3.0 |
| `fscarmen/sing-box` | `main` | `dfd84d72decd` | 2026-12-13 | GPL-3.0 |
| `chika0801/sing-box-install` | `main` | `77c7fa68fb08` | 2024-11-08 | no licence file |
| `SagerNet/sing-box` | `testing` | `3a4e9abdceb7` | 2026-12-21 | GPL-3.0 with a naming clause |
| `v2fly/fhs-install-v2ray` | `master` | `cb39ee88249d` | 2024-11-05 | GPL-3.0 |
| `dev-sec/ansible-collection-hardening` | `master` | `184fb414d836` | 2026-12-03 | Apache-2.0 |
| `konstruktoid/ansible-role-hardening` | `master` | `e4cee5c182c6` | 2026-12-14 | Apache-2.0 |
| `konstruktoid/hardening` | `master` | `ae66e9ac875e` | 2026-12-14 | Apache-2.0 |
| `ovh/debian-cis` | `master` | `7e29954ff92e` | 2026-10-28 | Apache-2.0 |
| `ansible-lockdown/UBUNTU24-CIS` | `devel` | `adabadb62e57` | 2026-12-10 | MIT |
| `geerlingguy/ansible-role-security` | `master` | `7a1fe0ef8d1c` | 2026-10-31 | MIT |
| `geerlingguy/ansible-role-firewall` | `master` | `39abac594b45` | 2026-12-09 | MIT |
| `do-community/automated-setups` | `master` | `df282c19f2e7` | 2018-04-24 | no licence file |
| `jasonheecs/ubuntu-server-setup` | `master` | `6fc75796a3b5` | 2022-04-18 | MIT |
| `buildplan/du_setup` | `main` | `1f8dc970cf46` | 2026-12-08 | MIT |
| `akcryptoguy/vps-harden` | `master` | `363130a8c2c0` | 2020-12-06 | GPL-3.0 |
| `dolegi/lockdown.sh` | `master` | `2839ac8e7fbd` | 2020-05-25 | GPL-3.0 |
| `imthenachoman/How-To-Secure-A-Linux-Server` | `master` | `2b58e49a893d` | 2026-09-07 | CC BY-SA 4.0 |
| `docker/docker-install` | `master` | `8ad27bd3ac87` | 2026-11-06 | Apache-2.0 |
| `dokku/dokku` | `master` | `6f3ed622c9a6` | 2026-12-21 | MIT |
| `projectdiscovery/nuclei-templates` (only the login and panel templates) | `main` | `97a1e37` | 2026-12-22 | MIT |
| `pwnnex/ByeByeVPN` | `main` | `dea0e27` | 2026-10-06 | GPL-3.0 |
| `pivpn/docs` | `master` | `558c78e` | 2026-12-12 | MIT (text without a name in it) |
| `MHSanaei/3x-ui.wiki` | `master` | `264a7b2` | 2026-06-03 | not checked |

The commit messages quoted in sections 3, 4, 6, 7 and 9 come from separate clones with the full history of 13 of these repositories.
