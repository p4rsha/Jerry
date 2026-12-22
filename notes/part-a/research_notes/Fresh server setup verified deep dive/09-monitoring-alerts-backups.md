# Topic 9: Monitoring, alerts, self-healing and backups

Status: complete, 2026-12-22. Labels: **verified** (source read), **lab-tested** (run here in the rig of section 12), **own knowledge** (not checked). "Topic N" means the finished notes of that topic.

## Summary for the report

**Nothing on the server should report anything. The server repairs what it can. The tool asks the server when you ask the tool.**

**What the author's two statements mean here**
- *No liability:* an alert needs a token on the server and a third party that learns its address. A mail-based detection tool even installs a mail server. The status check leaves nothing behind.
- *Set up once, then forgotten:* a dead VPN reports itself. Mail alone did not change behaviour in a controlled trial. healthchecks.io deletes an account after a year without login (after a warning mail). So alerts die in the same silence as the server.

**Build**
1. `<tool> status <alias>`: one read-only SSH call, 15 checks, about 1.5 seconds in the lab. It saw all 21 faults that were injected on Ubuntu 24.04 and 26.04.
2. A TLS test through port 443 with the decoy's name, in the status check and at the end of the setup. It is the only cheap server-side test that shows a hanging Xray or a dead decoy. A port test, `is-active` and `ss` stay green in both cases.
3. A rebuild-by date, shown at the end of the setup (topics 3, 18, 24).
4. "Wipe and run again" as the recovery path. Default: new keys, new link. Option: keep one file, Xray's `config.json` (2 KB), so that old links work again at the same address.
5. One sentence for the user: make sure that you read the provider's mails.

**Leave out:** alert channel, heartbeat, uptime probe, login messages, disk and memory alerts, watchdog script, Monit, Netdata, node_exporter, AIDE, auditd, rkhunter, chkrootkit, Wazuh, CrowdSec, Falco, logwatch, paid backups, copies of `/etc`.

**Best evidence against more tools**
- On a clean Ubuntu 26.04, chkrootkit calls `date`, `echo`, `env`, `basename` and `dirname` INFECTED. The reason is a Coptic month name in the Rust coreutils.
- Monit with a TLS rule took a hanging Xray for healthy, and restarted a healthy Xray every 35 seconds when only the decoy was down.
- A login hook delayed each login by 10 seconds when the message service did not answer. A missing script behind a `required` line locked the admin out.

**A takeover** cannot be excluded by asking the server: root can fake every answer, and known malware pauses when someone logs in. The provider's graph and abuse mails are the signs it cannot fake. The honest answer to suspicion is: wipe, rebuild, new keys.

**New trap for topic 2:** after `iptables -F`, all of `ufw reload`, `ufw disable` + `enable` and `systemctl restart ufw` lock you out. `ufw status` says `active`, and topic 2's check prints `OK`.

**Not proven:** Debian was not run. No upstream report of an Xray that hangs without exiting was found, but the search was short.

## Corrections to round 1

- Round 1 (00-checklist.md, item 9.3; 06-monitoring-backup.md, item 2) said: a TCP monitor on 443 shows that Xray is up, must | Correct: it stays green when Xray hangs and when the decoy is dead. Not needed, because the user notices a dead VPN | Source: lab-tested, section 2
- Round 1 (06-monitoring-backup.md, item 2) said: an HTTP check on 443 measures the target, not your box | Correct: with the decoy's name it goes through Xray, so it tests both. That makes it the better test | Source: lab-tested, section 2
- Round 1 (00-checklist.md, item 9.4) said: heartbeat to healthchecks.io, must | Correct: overkill. An account without login for a year is deleted 30 days after a warning mail | Source: https://healthchecks.io/faq
- Round 1 (00-checklist.md, items 9.1, 9.6, 9.7, 9.9) said: alert channel, health framework, disk and unit alerts are must | Correct: overkill as alerts. The useful values are lines of the status check | Source: sections 1, 3 and 4
- Round 1 (06-monitoring-backup.md, item 10) said: a listener on 443 is the test for Xray | Correct: the listener is there while Xray hangs | Source: lab-tested, section 2
- Round 1 (06-monitoring-backup.md, item 13 B) said: a PAM hook cannot tell keys apart | Correct: it gets the full public key in `SSH_AUTH_INFO_0` | Source: lab-tested on 24.04 and 26.04; OpenSSH `auth-pam.c`, `expose_authinfo()`
- Round 1 (06-monitoring-backup.md, item 19) said: Monit is the fair alternative to the scripts | Correct: its plain TLS test misses a hanging Xray, and it restarts Xray in a loop when the decoy is down | Source: lab-tested, section 7
- Round 1 (06-monitoring-backup.md, item 19) named Netdata as a package | Correct: it is in 24.04 (1.43.2) and no longer in 26.04 | Source: `dists/resolute/universe/binary-amd64/Packages.xz`
- Round 1 (06-monitoring-backup.md, item 20) said: chkrootkit is known for false positives | Correct, and worse: on 26.04 it reports five clean commands as INFECTED | Source: lab-tested, section 5
- Round 1 (00-checklist.md, item 10.2; 06-monitoring-backup.md, item 23) said: pull `/etc`, `/usr/local`, `.ssh` and the vnStat data, must | Correct: the tool writes all of it again. Only `config.json` cannot be made again | Source: lab-tested, section 8
- Round 1 (06-monitoring-backup.md, item 24) said: with reused keys "clients only need the new address" | Correct: the address is part of the link, so every client needs a changed link anyway. Kept keys save work only at the same address or behind a DNS name | Source: link format of Jerry V1
- Confirmed: ntfy limits (60 requests at once, then one per 5 s; 250 messages a day on ntfy.sh; 4,096 bytes; 12 h cache; the topic works as a password) | Source: ntfy docs, `publish.md`, `config.md`
- Confirmed: UptimeRobot free has 50 monitors, every 5 minutes | Source: https://uptimerobot.com/pricing.md
- Confirmed: Hetzner backups cost 20 % of the server price, 7 slots | Source: https://docs.hetzner.com/cloud/billing/faq/
- Confirmed: a user can bypass `/etc/ssh/sshrc` with an own `~/.ssh/rc` | Source: lab-tested; OpenSSH `session.c`, `do_rc_files()`
- Confirmed: versions in 24.04 are Monit 5.33.0, Netdata 1.43.2, node_exporter 1.7.0, chkrootkit 0.58b, rkhunter 1.4.6, Lynis 3.0.9 | Source: Ubuntu package index

## Checklist rows

"opt" with "Overkill" in the note means: leave it out.

9.1 | Alert channel and notify script | opt | once | script | nothing | verified | Overkill. Token on the server, third party, nobody reads it.
9.2 | Mail from unattended-upgrades | opt | ongoing | built-in | nothing | verified (topic 3) | Overkill. Needs a mail program, says nothing when the run did not start.
9.3 | Outside uptime monitor | opt | ongoing | built-in | nothing | lab-tested | Overkill. Green while the VPN is dead.
9.4 | Heartbeat | opt | ongoing | built-in | nothing | verified | Overkill. The account expires before the server does.
9.5 | systemd timers instead of cron | must | once | built-in | nothing new | lab-tested (topic 20) | Only for jobs of topics 3 and 18.
9.6 | Health framework with state | opt | ongoing | script | nothing | verified | Overkill. Replaced by the status command.
9.7 | Disk and inodes | opt | ongoing | script | line in the status check | lab-tested (topic 18) | No alert. Topic 18 removes the cause.
9.8 | Memory, swap, OOM kills | opt | ongoing | script | line in the status check | lab-tested | No alert.
9.9 | Failed units, Xray running | rec | ongoing | script | lines in the status check | lab-tested | With the TLS test, not with `is-active`.
9.10 | `OnFailure=` alert | opt | once | built-in | nothing | lab-tested (topic 20) | Overkill without a channel.
9.11 | Pending reboot | rec | ongoing | script | line in the status check | lab-tested | Wrong only when older than 2 days.
9.12 | Updates really run | must | ongoing | script | lines in the status check | lab-tested | The most useful part of the check.
9.13 | Time sync | opt | ongoing | script | line in the status check | verified (topic 18) | Compare with the laptop's clock.
9.14 | Login messages | opt | ongoing | script | list of logins in the status check | lab-tested | Overkill as a message. A slow or broken hook hits the admin.
9.15 | Drift check | rec | ongoing | script | lines in the status check | lab-tested | Compare with what the tool wrote, not with a stored picture.
9.16 | fail2ban health | opt | ongoing | script | nothing | own knowledge | Only if fail2ban is installed at all (topic 2).
9.17 | Vulnerability summary | opt | ongoing | script | nothing | own knowledge | Overkill (topic 3).
9.18 | New Xray release | opt | ongoing | script | the tool compares the running hash with its own pin | lab-tested | On the laptop, no timer on the server (topics 3, 8, 18).
9.19 | List of software without apt | opt | once | script | nothing | own knowledge | It is Xray only.
9.20 | REALITY target health | rec | ongoing | script | TLS test in the status check | lab-tested | Not daily. Plus once at the end of the setup.
9.21 | Conntrack table | opt | ongoing | script | nothing | own knowledge | Overkill for a few users.
9.22 | vnStat and traffic cap | opt | ongoing | script | nothing | verified | Overkill. The provider counts, Hetzner mails at 75 % and 100 %.
9.23 | Weekly digest | opt | ongoing | script | nothing | verified | Overkill.
9.24 | `kernel.panic`, hardware watchdog | opt | once | built-in | nothing | verified (topic 18) | Overkill.
9.25 | Lynis monthly, `debsums`, `dpkg --verify` | opt | ongoing | script | nothing | lab-tested | Overkill. `dpkg --verify` is clean and quick, but root can fake it.
9.26 | Netdata, node_exporter, Monit | opt | ongoing | built-in | nothing | lab-tested (Monit) | Overkill. Monit makes it worse.
10.1 | Provider snapshot | opt | ongoing | human | nothing | verified | Overkill. Holds all secrets. Use only for tests on setup day, then delete.
10.2 | Config backup | opt | once | script | one file, `config.json`, mode 0600, on the laptop, only on request | lab-tested | Nice when several people hold links. No copy of `/etc`.
10.3 | Rebuild with the tool | must | ongoing | script | nothing | lab-tested (parts); timings emulated | The recovery path. No drill every 6 months: the rebuild by date is the drill.
11.1 | Reboot test | must | once | script | the status check after the reboot | lab-tested (check) | Same code for setup and status.
11.2 | Lynis before and after | opt | once | script | nothing | lab-tested | For the tool's own tests, not for each user.
12.1 | Monthly and quarterly review | opt | ongoing | human | nothing | own knowledge | Overkill. Nobody will do it.
12.3 | "Patch now" | opt | ongoing | human | command of topic 3 | lab-tested (topic 3) | Or switch the box off until the fix is there.
12.6 | Notice a blocked address | must | ongoing | human | nothing | own knowledge | The user notices it. If `status` is all fine and the VPN is dead: blocked address, old client or wrong link.
12.7 | Billing and abuse mail | must | ongoing | human | one sentence at the end of the setup | verified | The only alert channel that needs nothing on the server.
12.8 | Access review and rotation | opt | ongoing | human | nothing | own knowledge | Overkill. A rebuild rotates everything.
NEW | Read-only status command | rec | ongoing | script | script of section 4, sent on standard input | lab-tested | Nothing stays on the server. No third party.
NEW | TLS test through the own port with the decoy's name | must | once | script | `curl` line of section 4 | lab-tested | Last step of the setup, and part of the status check.
NEW | Second TLS test directly to the decoy, only if the first fails | rec | ongoing | script | `curl` line of section 4 | lab-tested on 26.04 | Tells "Xray hangs" from "decoy dead".
NEW | Treat the server's answers as hostile input | must | ongoing | script | nothing | own knowledge | Printable ASCII only, size limit, time limit, never run anything from it.
NEW | Compare the whole `INPUT` chain, not only policy and ports | must | ongoing | script | line of section 4 | lab-tested | Finds missing jumps and rules in front of ufw's.
NEW | Never offer `ufw reload` as a repair after a flush | must | ongoing | script | `/usr/lib/ufw/ufw-init flush-all && ufw --force enable`, or a reboot | lab-tested on 24.04 | Lockout.
NEW | No watchdog that restarts Xray | must | once | built-in | nothing | lab-tested | A dead decoy turns it into a restart loop.
NEW | Keep-keys option for a rebuild | opt | once | script | reuse `config.json` | lab-tested | Never after a suspected break-in.
NEW | Read the provider's mails; if there is a free CPU alert, switch it on | rec | once | human | one sentence | verified | One minute. The only outside sign of a takeover.

## 1. Which failures does the user notice, and which stay invisible?

### Takeaway

The user notices everything that stops the VPN. Four things stay silent: updates, reboot, end of support, takeover. The server can cure the first two alone.

### Cited Findings

| Failure | Noticed without monitoring? | Can the server cure it alone? | Cheapest signal if not |
|---|---|---|---|
| Xray crashed | yes | yes: `Restart=` with no start limit (topics 8, 20) | – |
| Xray hangs | yes | no, until the next reboot. No evidence that it happens (section 7) | TLS test in the status check |
| Address blocked, bill unpaid, provider gone | yes | no | the VPN itself |
| Decoy site or DNS service gone | yes, but every usual check stays green (topic 18, lab-tested here) | no | TLS test in the status check |
| Updates stopped | **no** | mostly: topic 3's repair line, topic 20's time limit | date of the security list |
| Reboot pending for months | **no** | yes: automatic reboot (topic 3), 30-day timer (topic 18) | age of the reboot flag |
| End of support | **no**, all stays green (topic 3) | no, but it can switch the proxy off on that date (topic 3) | a date in the final report and in the link's name |
| Firewall rules gone, password login back | **no** | no; cause removed by switching cloud-init off (topic 5) | status check |
| Server taken over and abused | **no** | no | provider mail, provider's CPU and traffic graph |

### Inferences

- A signal is worth something only if the reader acts. For the date, the action is a rebuild. For all others it is the same rebuild. So one date replaces most of round 1's alerts.
- Switching the proxy off at the end of support is the only alert that a VPN user cannot miss. The author decides (topic 3).

### Gaps

- How often each fault happens on small VPN servers is unknown.

## 2. What a dead VPN looks like (lab-tested, same result on 24.04 and 26.04)

### Takeaway

Test the TLS handshake through the own port. Everything cheaper lies in two of three cases.

### Cited Findings

| State | `is-active`, SubState, NRestarts | Listener on 443 | TCP connection from outside (what an uptime probe does) | TLS handshake with the decoy's name | Page through the VPN |
|---|---|---|---|---|---|
| healthy | active, running, 0 | yes | ok | done, certificate valid | 200 |
| Xray hangs (stopped with SIGSTOP) | active, running, 0 | yes | **ok** | timeout | fails |
| decoy site down | active, running, 0 | yes | **ok** | fails at once | fails |
| Xray stopped | inactive, dead | no | refused | refused | fails |
| Xray started again | active, running | yes | ok | done | first request fails, then 200 (known, topic 8) |

Why it works: a normal TLS client that asks port 443 for the decoy's name gets the decoy's real certificate, passed through by Xray. So a finished handshake with a valid certificate proves that Xray answers and that the decoy is reachable from the server.

"From outside" means: from another address inside the lab. All addresses were on the loopback device, so the provider's network and firewall were not part of the test.

### Inferences

- The test does not prove that a client with the link gets through. Only a page loaded through the VPN does.
- The first real request after a restart of Xray fails once (topic 8). A tool that tests with a real client must try twice.
- Uptime services normally cannot set another server name than the address in the monitor (own knowledge), so they cannot run this test.

## 3. Three ways to report

### Takeaway

Model (c): nothing runs on the server, the tool asks over SSH.

### Cited Findings

| | (a) Server pushes alerts | (b) Heartbeat to a watcher | (c) Tool asks over SSH |
|---|---|---|---|
| Third party learns the address | yes, with every message | yes, all day, as a regular pattern | no |
| Secret on the server | topic, bot token or mail password | ping URL | none |
| What someone with that secret can do | ntfy: read and write the topic, "the topic is essentially a password". Telegram: control the bot (own knowledge). Mail: send as you (own knowledge) | keep the check green after a takeover | – |
| What someone who has read the tool's code can do | nothing, if the secret is random. With a fixed or derived topic: read all servers | the same | nothing. The script is public and has no secret |
| Works when the server is dead | no | yes | yes, the tool gets no answer |
| Works when nobody asks | yes | yes | **no** |
| Upkeep | service rules, app on the phone, mail filters | an account | none |
| After two years of neglect | messages arrive in a muted or removed app, or not at all | account deleted: "no log-ins … for over a year", then 30 days | works as on the first day |

Sources:
- ntfy: [publish.md](https://github.com/binwiederhier/ntfy/blob/main/docs/publish.md), [config.md](https://github.com/binwiederhier/ntfy/blob/main/docs/config.md) (verified). Limits identify a visitor by address. Access rules and tokens exist for accounts and own servers.
- healthchecks.io: [FAQ](https://healthchecks.io/faq) (verified): one person runs it, "multi-hour or even multi-day outages are possible".
- Pushover, Gotify: not read. Pushover is again a third party with a token. Gotify needs a second server that itself must be watched (own knowledge).

### Do people react to alerts?

- **Mail alone changed nothing.** Randomised trial with 220 customers of an internet provider with infected devices: "Email-only notifications have no observable impact compared to a control group where no notifications were sent." Cutting the connection until the fault was fixed cured 92 % in 14 days. [NDSS 2019](https://ndss-symposium.org/ndss-paper/cleaning-up-the-internet-of-evil-things-real-world-evidence-on-isp-and-consumer-efforts-to-remove-mirai) (verified, abstract)
- **Alerts break in silence too.** GitLab 2017: the mails about failed backup jobs were rejected by the receiver. "This means we were never aware of the backups failing, until it was too late." [Postmortem](https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/) (verified)
- **Even companies learn it from others.** In Mandiant's cases of 2025 the victim found the break-in itself in 52 %, in 2024 in 43 %. [M-Trends 2026](https://cloud.google.com/blog/topics/threat-intelligence/m-trends-2026) (verified)
- **Other setup tools** have no heartbeat and no outside check. The Telegram bot of 3x-ui is off by default and dies with the server (topic 16).

### Inferences

- The trial was about home devices, not servers. But the reader is the same kind of person: no duty, no routine, no sign that anything is broken.
- The weakness of (c) is honest: it runs only when someone runs it. For a throwaway box that is right. It is there for the moment when the user already has a question.
- A tool that ships alerts makes a promise about other people's services. When they change, the tool gets the blame.
- Never let the tool phone home "to help" (topic 24 has the case).

### Gaps

- No study on unread root mail on small servers was found or searched for in depth.

## 4. The status check

### Takeaway

One SSH call, script on standard input, facts back as `key=value`. The laptop judges. Lab: 1.1 to 1.6 seconds, about 55 lines, all 21 injected faults visible.

### Design

- `ssh <alias> 'sudo -n sh -s' < status.sh`. Nothing is stored on the server, nothing is changed (exception: sshd writes its normal login line).
- The server prints facts, the laptop holds limits and expected values. So a better limit needs no change on the server.
- `status_format=1` at the start, `end=1` at the end. No `end=1` means: cut off, "could not finish".
- Three results per check: fine, look at this, could not check. A failed command is never "fine".
- Exit codes as in topic 17: 0 all fine, 2 something is wrong, 1 could not finish.
- Expected values come from the tool's local state for this server (admin user, key fingerprint, decoy, Xray hash, ports). The state file has mode 0600 and holds no key.
- The first check is the login itself, with the pinned host key. A changed host key without a rebuild: stop, send nothing. It means a reinstalled server, cloud-init with a new instance ID (topic 5), or someone in between.
- **The answers can come from an attacker.** Keep printable ASCII only (terminal control codes), cap the size at 64 KB and the time at 60 seconds, never build a command from an answer. Never forward the SSH agent.
- The check reports. It repairs nothing. The advice is short: reboot once, else rebuild.
- It is a check for accidents and ageing. **It is no proof against a takeover**: root can fake every line.

### The fifteen checks

The commands are in the script below. Limits are proposals.

| # | Check | Fine | Else |
|---|---|---|---|
| 1 | Login works, host key is the pinned one | yes | no answer: provider panel. Other key: stop |
| 2 | Security list (`security_list_age_days`) | up to 7 | no updates arrive |
| 3 | Updates get installed (`upgrade_run_age_days`, `kept_back`, `dpkg_audit`, `dpkg_interrupted`) | up to 3, empty, 0, 0 | updates stopped |
| 4 | Reboots happen (`reboot_waiting_days`, `uptime_days`, `kernel_running` = `kernel_newest`) | `no` or up to 2; up to 40; equal | the automatic reboot is broken |
| 5 | Support (`support_days_left`) and the tool's own rebuild-by date | above 180, date not passed | rebuild |
| 6 | Xray unit | `loaded`, `active`, `running`, `enabled`, `NeedDaemonReload=no`, `NRestarts` 0 or small | read `journalctl -u xray` |
| 7 | Xray answers (`xray_tls`) | first number above 0, second 0 | see below |
| 8 | Xray's version (`xray_sha256`, `xray_running_sha256`) | both equal the tool's pin | other binary, or restart missing |
| 9 | Firewall in the kernel (`iptables_input`, `iptables_open`, the IPv6 pair, `ufw_next_boot`) | exact text of the example, `yes` | open, closed, or foreign rule |
| 10 | sshd's effective settings (`sshd_<user>`, `sshd_root`), `cloud_init` | as the tool set them; `off` or `absent` | password login back |
| 11 | Who can get in (`uid0`, `password_set`, `sudo_rules`, `key`, `preload`) | `root`; empty; own file; own fingerprint; empty | unknown access |
| 12 | Logins since the last check (`login`) | only own fingerprints | unknown key or address |
| 13 | Open ports (`listen`, `mptcp_listeners`) | 22 sshd, 443 xray, udp 68 systemd-networkd; 0 | unknown program |
| 14 | Room (`disk_used`, `inodes_used`, `mem_available_mb`, `oom_kills`) | under 90 %, under 90 %, above 50, 0 | hint, no alarm |
| 15 | Rest (`failed_units`, `now`, `ntp_synced`, `load`, `busiest`, `traffic_gb`) | empty; within 60 s of the laptop; `yes`; load below CPU count | hint, no alarm |

Reading `xray_tls` (three values: seconds until the handshake is done, certificate result, curl's exit code):
- First value above 0 and second value 0: fine. Ignore the exit code: some decoys end the page request with an error after a good handshake (the lab's decoy did).
- `0.000000 … 7`: nobody listens. Xray is down.
- `0.000000 … 28` with `decoy_tls` fine: Xray hangs. Restart it.
- `0.000000` and `decoy_tls` fails too: the decoy or the server's own internet access is dead. A restart does not help.
- A decoy that swallows packets also gives 28 for `xray_tls`. Only `decoy_tls` tells the two apart.

Reading logins: the tool's own logins are in the list. `log_starts` is the oldest line in the journal. When it is younger than the last check, say so: older logins are not visible.

In the lab, an attacker's login from another address with a second key showed up twice, as `key` and as `login`. Someone who becomes root can delete both.

### Script (lab-tested on 24.04 and 26.04)

```sh
# status.sh: read-only. Prints facts as key=value, judges nothing. Needs root.
# usage from the admin's machine:  ssh <alias> 'sudo -n sh -s' < status.sh
admin='<admin-user>'; decoy='<decoy-name>'; target='<decoy-name>:443'; since='@<time of last check>'   # <- filled in by the tool
export LC_ALL=C PATH=/usr/sbin:/usr/bin:/sbin:/bin
p() { printf '%s=%s\n' "$1" "$(printf '%s' "$2" | tr '\n' ';')"; }
now=$(date +%s); days() { [ -n "$1" ] && echo $(( (now - $1) / 86400 )) || echo unknown; }
mt() { stat -c %Y "$1" 2>/dev/null; }
. /etc/os-release
p status_format 1
p now "$now"
p release "$ID $VERSION_ID"
# 1 updates arrive
l=$(for f in /var/lib/apt/lists/*-security_*Release; do d=$(grep -m1 '^Date:' "$f" 2>/dev/null | cut -d' ' -f2-); [ -n "$d" ] && date -d "$d" +%s; done | sort -n | tail -n1)
p security_list_age_days "$(days "$l")"
# 2 updates get installed
p upgrade_run_age_days "$(days "$(mt /var/lib/apt/periodic/upgrade-stamp)")"
p kept_back "$(cat /var/lib/unattended-upgrades/kept-back 2>/dev/null)"
p dpkg_audit "$(dpkg --audit 2>&1 | grep -c .)"
p dpkg_interrupted "$(ls -A /var/lib/dpkg/updates | grep -c .)"
# 3 reboots happen
p reboot_waiting_days "$([ -e /run/reboot-required ] && days "$(mt /run/reboot-required)" || echo no)"
p uptime_days "$(( $(cut -d. -f1 /proc/uptime) / 86400 ))"
p kernel_running "$(uname -r)"
p kernel_newest "$(linux-version list | linux-version sort | tail -n1)"
# 4 end of support
c=6; [ "$ID" = debian ] && c=7
e=$(awk -F, -v c="$VERSION_CODENAME" -v k=$c '$3==c{print $k}' "/usr/share/distro-info/$ID.csv" 2>/dev/null)
p support_ends "$e"
p support_days_left "$([ -n "$e" ] && echo $(( ($(date -d "$e" +%s) - now) / 86400 )) || echo unknown)"
# 5 Xray runs
systemctl show xray -p LoadState -p ActiveState -p SubState -p UnitFileState -p NeedDaemonReload -p NRestarts | sed 's/^/xray_/'
pid=$(systemctl show xray -p MainPID --value); [ "$pid" -gt 0 ] 2>/dev/null && run=/proc/$pid/exe || run=
p xray_sha256 "$(sha256sum /usr/local/bin/xray 2>/dev/null | cut -d" " -f1)"
p xray_running_sha256 "$([ -n "$run" ] && sha256sum "$run" | cut -d" " -f1)"
# 6 Xray answers: TLS through the own port with the decoy's name
tls() { curl -s -o /dev/null --max-time 10 "$@" -w '%{time_appconnect} %{ssl_verify_result} %{exitcode}'; }
a=$(tls --resolve "$decoy:443:127.0.0.1" "https://$decoy/"); p xray_tls "$a"
case $a in 0.000000*) p decoy_tls "$(tls --connect-to "$decoy:443:$target" "https://$decoy/")";; esac
# 7 firewall, as the kernel has it
for t in iptables:ufw ip6tables:ufw6; do i=${t%%:*}; u=${t##*:}
  p "${i}_input" "$($i -S INPUT 2>/dev/null)"
  p "${i}_open" "$($i -S "$u-user-input" 2>/dev/null | sed -n 's/^-A [^ ]* -p \([a-z]*\) .*--dport \([0-9:]*\) -j \(.*\)$/\1\/\2 \3/p' | sort)"
done
p ufw_next_boot "$(sed -n 's/^ENABLED=//p' /etc/ufw/ufw.conf)"
# 8 sshd, effective
for u in "$admin" root; do p "sshd_$u" "$(timeout 10 sshd -T -C "user=$u,host=x,addr=192.0.2.1" 2>&1 | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|authenticationmethods|allowusers|authorizedkeysfile|authorizedkeyscommand|trustedusercakeys|permitemptypasswords) ' | sort)"; done
p cloud_init "$(command -v cloud-init >/dev/null || { echo absent; exit; }; [ -e /etc/cloud/cloud-init.disabled ] && echo off || echo ON)"
# 9 who can get in
p uid0 "$(awk -F: '$3==0{print $1}' /etc/passwd)"
p password_set "$(awk -F: '$2 !~ /^[!*]/{print $1}' /etc/shadow)"
p sudo_rules "$(ls -A /etc/sudoers.d)"
getent passwd | while IFS=: read -r n _ _ _ _ h s; do for k in "$h/.ssh/authorized_keys" "$h/.ssh/authorized_keys2"; do [ -s "$k" ] && ssh-keygen -lf "$k" | while read -r _ f _; do echo "key=$n $f"; done; done; done
p preload "$(cat /etc/ld.so.preload 2>/dev/null)"
# 10 logins since the last check
journalctl -q --no-pager -o cat -u ssh.service --since "$since" -g '^Accepted [a-z/-]+ for ' | awk '{print $2,$4,$6,$NF}' | sort | uniq -c | sed 's/^ */login=/'
p log_starts "$(journalctl -q --no-pager -o short-unix 2>/dev/null | head -n1 | cut -d. -f1)"
# 11 listeners that are not on loopback
ss -H -tulpn | awk '$5 !~ /^(127\.|\[::1\])/ {n=$5; sub(/.*:/,"",n); u=$7; sub(/^users:\(\("/,"",u); sub(/".*/,"",u); print "listen=" $1 "/" n " " u}' | sort -u
p mptcp_listeners "$(ss -M -H -l -n | grep -c .)"
# 12 room
p disk_used "$(df -P / | awk 'NR==2{print $5}')"
p inodes_used "$(df -Pi / | awk 'NR==2{print $5}')"
p mem_available_mb "$(awk '/^MemAvailable/{print int($2/1024)}' /proc/meminfo)"
p swap_total_mb "$(awk '/^SwapTotal/{print int($2/1024)}' /proc/meminfo)"
p oom_kills "$(awk '/^oom_kill /{print $2}' /proc/vmstat)"
# 13 clock
p ntp_synced "$(timedatectl show -p NTPSynchronized --value)"
# 14 failed units
p failed_units "$(systemctl list-units --state=failed --plain --no-legend --no-pager | awk '{print $1}')"
# 15 odd signs: load, busiest programs, traffic since boot
p load "$(cut -d' ' -f1-3 /proc/loadavg) cpus $(nproc)"
p busiest "$(ps -eo times=,user=,comm= --sort=-times | head -n3 | awk '{print $1"s "$2" "$3}')"
i=$(ip -o route show default | awk '{print $5; exit}')
p traffic_gb "$([ -n "$i" ] && awk '{printf "%.1f ", $1/1e9}' "/sys/class/net/$i/statistics/rx_bytes" "/sys/class/net/$i/statistics/tx_bytes")"
p end 1
```

Example of the firewall and sshd lines in the healthy state (24.04 and 26.04 print the same):

```
iptables_input=-P INPUT DROP;-A INPUT -j ufw-before-logging-input;-A INPUT -j ufw-before-input;-A INPUT -j ufw-after-input;-A INPUT -j ufw-after-logging-input;-A INPUT -j ufw-reject-input;-A INPUT -j ufw-track-input
iptables_open=tcp/22 ACCEPT;tcp/443 ACCEPT
sshd_<user>=allowusers <user>;authenticationmethods publickey;authorizedkeyscommand none;authorizedkeysfile .ssh/authorized_keys .ssh/authorized_keys2;kbdinteractiveauthentication no;passwordauthentication no;permitemptypasswords no;permitrootlogin no;trustedusercakeys none
```

### Differences between the releases

| Point | Ubuntu 24.04 | Ubuntu 26.04 | Debian 13 (12) – not run, from the topic 3 and 19 notes |
|---|---|---|---|
| Order of `systemctl show` lines | other than on 26.04 | other than on 24.04 | read by name, never by position |
| `/run/reboot-required` | many packages set it | the same | kernel and `dbus` set it |
| `kernel_running` = `kernel_newest` | reliable | reliable | **not enough**: a new build can keep the same name. Compare `uname -v` with the version of the installed kernel package |
| End of support column | 6 | 6 | 7 (LTS) |
| Port 22 in `ss` | `systemd` before the first login after a boot (socket start), then `sshd` | the same | always `sshd` |
| Harmless failed units | – | `fwupd-refresh.service`, `user@0.service` (topic 23) | unknown |
| `curl` | in the image | in the image | in cloud images, can be missing in ISO installs. The setup installs it |
| `PATH` without `sbin` | – | – | the script sets its own |

Without root these lines are missing or incomplete: firewall, sshd, passwords, sudo files, keys of others, logins, program names. Checks 2 to 5 need no root (topic 3). So the tool needs `sudo -n`. If it does not work, it says "could not check" and not "fine".

### What each fault changed (lab-tested, one fault at a time)

21 faults, 24.04 and 26.04, same result. Each fault changed only its own lines. After the repair the healthy output came back.

| Fault | Lines that change | What the usual commands say |
|---|---|---|
| rules flushed (`iptables -P INPUT ACCEPT; iptables -F`) | `iptables_input`, `iptables_open` | `ufw status` = `active`, `is-active ufw` = `active` |
| a foreign rule before ufw's own | `iptables_input` | `ufw status` does not show it |
| one port too many | `iptables_open` | |
| Xray hangs | `xray_tls=0.000000 1 28`, and `decoy_tls` fine (26.04 run) | `is-active xray` = `active` |
| decoy site down | `xray_tls=0.000000 1 35`, `decoy_tls=0.000000 0 7` (26.04 run) | `is-active xray` = `active` |
| broken `config.json` | state `failed`, `xray_tls` exit 7, no listener, `failed_units` | |
| Xray crashed twice and came back | `xray_NRestarts=2` | `active` |
| other Xray binary on disk | `xray_sha256` (the running one still the old one) | |
| password login back through a drop-in that sorts first | `sshd_<user>`, `sshd_root` | |
| `AuthorizedKeysCommand` set | `sshd_<user>`, `sshd_root` | |
| cloud-init active again | `cloud_init=ON` | |
| second user with UID 0, with password and sudo file | `uid0`, `password_set`, `sudo_rules` | |
| new listener on 4444 | `listen` | |
| `/etc/ld.so.preload` used | `preload` | |
| interrupted dpkg, half-configured package | `dpkg_interrupted`, `dpkg_audit` | |
| package held back | `kept_back` | |
| updates stopped 20 to 40 days ago | `security_list_age_days`, `upgrade_run_age_days` | timers `active` |
| reboot waiting for 5 days, newer kernel installed | `reboot_waiting_days`, `kernel_newest` | |
| failed unit | `failed_units` | |
| second key in `authorized_keys`, login from another address | `key`, `login` | |

**Lockout trap.** Lab-tested on 24.04, and visible in `/usr/lib/ufw/ufw-init-functions`: `iptables -F` empties ufw's chains but keeps them. ufw adds the jumps from `INPUT` only when it creates the chains. So after a flush, `ufw reload`, `ufw disable` + `ufw enable` and `systemctl restart ufw` all set the policy `DROP`, fill the chains, and leave `INPUT` without one rule. New SSH and VPN connections die. What works: `/usr/lib/ufw/ufw-init flush-all`, then `ufw --force enable` (lab-tested); `iptables -X` before the reload (lab-tested); a reboot (inference). Have a rollback timer or the console ready.

### Gaps

- **Live test A:** run the script on a real 24.04, 26.04 and Debian 13 server with IPv6, right after setup and after one automatic reboot. Expected: every line fine, both firewall halves full, `traffic_gb` and `ntp_synced` filled.
- **Live test B:** the same on a 1 GB server while a video runs through the VPN. Measure time and memory.
- **Live test C:** on Debian 13, install a new kernel build with the same name. Expected: check 4 stays "fine" without the `uname -v` comparison.
- In the lab the IPv6 user rules were loaded by hand. `oom_kills` and `ntp_synced` showed the host's state.
- `decoy_tls`, `xray_running_sha256` and `log_starts` came later. The first two went through the fault run on 26.04 only, `log_starts` only through a healthy run on both.

## 5. Intrusion detection

### Takeaway

Nothing here is proportionate. "Wipe and rebuild on suspicion" is the honest answer.

### Cited Findings

Runs on a clean, freshly set up box, packages from the Ubuntu archive (lab-tested). Fast host with four shared cores; a small VPS needs longer. "False alarm" means: nothing was wrong.

| Tool | Version 24.04 / 26.04 | Time for one run | Largest process (26.04; AIDE both) | False alarms on the clean box |
|---|---|---|---|---|
| chkrootkit | 0.58b / 0.58b | 13 s / 16 s | 11 MB | 24.04: "suspicious files" (six `.gitignore` files of the package python3-twisted), "sniffer" warning. **26.04: `basename`, `date`, `dirname`, `echo`, `env` = `INFECTED`.** |
| rkhunter | 1.4.6 / 1.4.6 | 136 s / 177 s | 20 MB | `PermitRootLogin` "has not been set" although a drop-in sets it to `no`; hidden files `/etc/.updated` and `/etc/.resolv.conf.systemd-resolved.bak`; on 26.04 also user and group `_aide`, made by the package installed next to it |
| Lynis | 3.0.9 / 3.1.6 | 62 s / 101 s | 155 MB | no alarms, a list: 43 / 40 suggestions, score 65 / 71 |
| AIDE | 0.18.6 / 0.19.2 | first database 58 s / 76 s; each check 78 to 135 s | 84 to 115 MB | after setting up one small package: 65 new and 31 to 33 changed entries, a report of about 360 lines |
| debsums | 3.0.2 | 10 s / 16 s | 15 MB | none |
| `dpkg --verify` (built in) | | 2 s / 4.5 s | 16 MB | none |

Two more rkhunter warnings and one of chkrootkit ("Possible LKM Trojan") come from the lab (no kernel modules, overlay file system) and do not count.

Why 26.04 looks "infected": `date` and the others are now the Rust coreutils, one program under many names. It contains month names in many languages. The Coptic month "Bashans" contains `bash`, and chkrootkit takes any `bash` inside `basename` or `date` for a trojan (lab-tested: `strings` output against the pattern in `/usr/sbin/chkrootkit`, line 48).

What a plain `apt-get install` brings along (lab-tested with apt's own resolver, recommended packages on as by default): rkhunter, chkrootkit, AIDE, logwatch and logcheck all pull in the mail server **postfix**. rkhunter also brings Ruby, on 24.04 chkrootkit also brings mailutils with a MySQL library. auditd and Monit bring no mail server.

On both releases Postfix's install default is "Internet Site", and its install script then sets `inet_interfaces=all` (verified, package scripts). So the detection tool adds a mail server that listens on every address, behind the firewall.

| Tool | Needs | Verdict |
|---|---|---|
| chkrootkit, rkhunter | a reader who knows which alarms are false | overkill, and harmful through false alarms |
| AIDE | a new database after every update, a copy off the box, a reader | overkill. Automatic updates change files every week |
| auditd | rules, disk, a reader | overkill. Logs sit on the attacked box |
| debsums, `dpkg --verify` | nothing | no false alarm, but the checksums lie on the same box. Overkill as a routine |
| Lynis on a timer | a reader | overkill. Useful once in the tool's own tests |
| logwatch, logcheck | a mail server (verified, package data), a daily reader | overkill |
| CrowdSec | an agent with 112 MB (24.04) or 137 MB (26.04) on disk; the archive has 1.4.6 in both (verified, package data); shares attack data with its operator (own knowledge) | overkill. There is no password login to protect |
| Wazuh, OSSEC, osquery, Falco | an own repository (not in the Ubuntu archive, verified), a central server or a log reader | overkill by far. Resource needs not looked up |

**Cheap signs of a takeover**
- Mail from the provider about abuse, or a locked server.
- The provider's CPU and traffic graphs. A proxy sends about as much as it receives. Much more out than in, or a busy CPU at night, is odd (inference).
- A changed host key without a rebuild.
- In the status check: unknown key, login, listener or `ld.so.preload`.

**Why asking the server is weak.** [perfctl](https://www.aquasec.com/blog/perfctl-a-stealthy-malware-targeting-millions-of-linux-servers/) (verified) goes quiet when a user logs in and works again when the server is idle. It replaces `top`, `lsof`, `crontab` and `ldd` and uses `LD_PRELOAD`. Admins noticed it by the CPU load. The graph in the provider's panel is outside its reach.

### Inferences

- The setup removes the common ways in: no password, two open ports, updates. What is left are holes in sshd, the kernel and Xray, and a stolen key. A tool that finds changed files stops none of them.
- Each of these tools runs as root and must be updated. That is more attack surface on a box with two services.

## 6. Provider alerts and login messages

### Takeaway

Read the provider's mails. Switch on a free CPU alert if there is one. No login messages.

### Cited Findings

| Provider | What exists |
|---|---|
| Hetzner Cloud | Mail to the project owner at 75 % and 100 % of the included traffic, without any setup. It does "not cap or stop it", more traffic is billed. [Billing FAQ](https://docs.hetzner.com/cloud/billing/faq/) (verified) |
| Akamai (Linode) | CPU 90 %, disk, network in and out 10 Mb/s, by mail. For the older alerts: "When you create a new Linode, various new event alerts are automatically added to it, with default settings." [Docs](https://techdocs.akamai.com/cloud-computing/docs/configure-email-alerts-for-resource-usage-on-compute-instances) (verified) |
| DigitalOcean | Alert rules by mail, Slack or webhook. None is described as set from the start. [Docs](https://docs.digitalocean.com/products/monitoring/how-to/set-up-alerts) (verified). CPU alerts exist (the page's example); which metrics need the agent was not clear |
| Vultr, OVH, others | not looked up |

**Login hooks (lab-tested on 24.04 and 26.04, same result)**

| Case | Result |
|---|---|
| `session optional pam_exec.so <script>` in `/etc/pam.d/sshd`, normal login | The script sees `PAM_USER`, `PAM_RHOST` and the full public key in `SSH_AUTH_INFO_0`. So a PAM hook can tell keys apart. |
| the same with `ssh -N` (forwarding only, no command) | runs as well |
| `/etc/ssh/sshrc`, normal login | runs |
| `/etc/ssh/sshrc` with `ssh -N` | does **not** run |
| `/etc/ssh/sshrc` when the user has an own `~/.ssh/rc` | does **not** run, the user's file runs in its place |
| message service does not answer, `curl --max-time 10` | every login takes 10 s longer |
| message service does not answer, no time limit | login hangs (given up after 40 s) |
| message sent in the background | no delay (0.3 s) |
| `session required` and the script is missing | login ends with exit 254, no command runs: locked out |
| `account required` and the script is missing | connection refused, exit 255: locked out |

### Inferences

- One manual alert is worth a sentence, not a step: CPU above 80 to 90 % for a longer time. One minute of work.
- A network alert at 10 Mb/s would fire at every video through the VPN. Raise it or turn it off.
- Install no provider agent for this. It is one more root program from a third party.
- A login message has the key, the user and the address. But it goes out after the login. Root can then remove the hook. The status check shows the same list later, without a token.
- If someone wants it anyway: `session optional`, `open_session` only, sent in the background with a time limit, and never `required`.

## 7. Self-healing

### Takeaway

systemd's restart, topic 3's repair line and the reboots are enough. No watchdog.

### Cited Findings

- **Does Xray hang without exiting?** No upstream report found in three searches. The closest one read, [issue 3027](https://github.com/XTLS/Xray-core/issues/3027) (2024), is about restarts and memory and was closed without a cause. One fork has a pull request with the title "a silent client no longer holds the server after the fallback target resets" ([title only](https://github.com/Jolymmiles/Xray-core/pull/82), page not readable).
- **What the big panels do:** 3x-ui's own watchdog acts only when the process has crashed (`internal/web/job/check_xray_running_job.go`). Marzban restarts the main core only when it is not started (`app/jobs/0_xray_core.py`). So neither tests whether a running main core answers (verified, source copies of topic 16).
- **Monit** (5.33.0 on 24.04, 5.35.2 on 26.04, lab-tested), rule `if failed host 127.0.0.1 port 443 type tcpssl for 2 cycles then restart`, cycle 5 s, 80 s per fault:
  - Xray hangs: Monit waits 5 s, logs "succeeded testing protocol", never restarts.
  - Decoy down: Monit restarts the healthy Xray about every 35 s.
  - About 10 MB of memory. Other rules of Monit were not tried.
- A plain port test in a timer would never fire on a hang, because the kernel accepts the connection (lab-tested, section 2).

### Inferences

- A correct watchdog needs two TLS tests, a counter and a pause. That is more code than the fault deserves, and each mistake cuts live connections.
- Reboots come 2.4 to 2.7 times a month on Ubuntu (topic 3). Each one restarts Xray. That already limits a hang or a leak to about two weeks. Topic 18's 30-day timer covers a box without kernel updates.
- The user who sees a dead VPN can restart the server in the panel. That is the watchdog with the best judgement.
- Over systemd, Monit adds tests of ports and files, a web page and mail. None is needed here.

### Gaps

- **Live test D:** let Xray run for 30 days with daily use and automatic reboots off. Record memory, open files and the TLS test once an hour. Expected: flat.

## 8. Backups

### Takeaway

One file matters, and only if old links must survive: `/usr/local/etc/xray/config.json`.

### Cited Findings

**What an old link depends on (lab-tested on 26.04).** One value changed at a time on the server, client unchanged. A new user ID, a new REALITY private key, a new decryption key, a new short ID, or another decoy name: each one alone breaks the link. The old file put back: works again.

**The link can be made from the file (lab-tested).** `xray x25519 -i <privateKey>` prints `pbk`. `xray x25519 -i <last part of "decryption">` prints the last part of `encryption`. The rest is in the file as it is. Only the server's address is missing. (This is for the X25519 form that `xray vlessenc` prints first and Jerry V1 uses. The ML-KEM form needs `xray mlkem768 -i`, not tested.)

| On the server | Can it be made again? | Keep? |
|---|---|---|
| Xray `config.json` | no | only for the option "keep keys" |
| SSH host keys | yes, new ones | no. The tool pins the new one at the rebuild |
| `authorized_keys`, sshd, ufw, units, apt files | yes, by the tool | no |
| Logs, traffic history | – | no |

**What must be on the laptop anyway:** the SSH key, the provider login, the tool's version, and the link itself in the client apps.

**Three cases**

| Case | Keys | Client links |
|---|---|---|
| Same server wiped, same address, no suspicion | keep, if several people hold links | go on working |
| New server, new address | new | must change anyway. With a DNS name in the link they could stay |
| Suspected break-in, lost laptop, date reached | **always new** | all new |

**Protecting the local file:** mode 0600 in a folder with 0700, outside the repository and outside synchronised folders. Disk encryption of the laptop is the real protection. An extra password (for example with `age`) is worth it only for a copy that leaves the laptop. If the file is gone: nothing breaks today; after the next wipe everyone gets a new link.

**What a thief can do with it:** use the VPN, and pretend to be the server for clients whose traffic he controls. Recorded traffic is protected by fresh keys per connection (own knowledge; topic 8 and 24 cover the protocol).

**Provider snapshots and backups**
- Hetzner: 20 % of the server price, 7 slots; snapshots per GB and month (verified). DigitalOcean: 20 % weekly, 30 % daily (round 1, not read again).
- They hold every secret of the box: host keys, `config.json`, password hashes.
- Restored to the same server: probably the same instance ID, so cloud-init stays quiet. A new server from the image: a new ID, so cloud-init runs its first-boot work again unless it is switched off (topic 5). It also shares host keys and Xray keys with the first one (topic 24).
- A restore brings back the old state: missing updates, and a break-in if there was one.

### Inferences

- **Contradiction with other notes.** Topic 24 wants the private keys made on the server and never moved. Topic 17 sees no use in a backup. Jerry V1 makes them on the laptop and leaves `output/config.json` there. My proposal: new keys by default and no copy; an explicit option to keep them, with one sentence about the risk. Jerry V1's leftover file should then be deleted or named as a secret.
- Ratings: 10.1 overkill, 10.2 nice and only as one file, 10.3 needed.

## 9. Rebuild instead of repair

### Takeaway

Plan 10 to 30 minutes. That is faster than finding a fault.

### Cited Findings

All timings are from emulated machines without hardware support (topics 8, 22, 23), so real servers should be faster:

| Step | Time |
|---|---|
| First SSH answer of a new server | 139 to 261 s |
| `apt-get update` | 161 to 226 s |
| Full upgrade (24.04) | 722 s |
| Xray install | 71 to 85 s |
| Reboot | 232 to 265 s |
| All setup steps | about 28 min (24.04, with upgrade), about 15 min (26.04, without upgrade) |

**What the tool needs for it**
1. One command that starts from an empty server and ends with a tested link.
2. The settings of this server in a local file (address, user, decoy, ports), without secrets.
3. A clean step for the new host key: remove the old pin only because the user said "this server was wiped".
4. No step that needs the old server.
5. The link and the rebuild-by date at the end, and the same status check as proof.
6. Pinned versions that still download after two years, or a clear message. A two-year-old tool installs a two-year-old Xray: tell the user to update the tool first.
7. New keys unless "keep keys" was chosen.

### Gaps

- **Live test E:** set up, wipe in the panel, run again with "keep keys". Expected: the old link works without a change. Repeat with new keys: the old link fails. Measure the time.

## 10. Metrics and outside probes

### Takeaway

Overkill. Nobody looks at the graph, and the provider already draws one.

### Cited Findings

- **node_exporter:** 14 MB (24.04, 1.7.0) or 16 MB (26.04, 1.10.2) on disk (verified, package data). Useless without a second server that collects. Opens a port with system data (round 1).
- **Netdata:** 1.43.2 in 24.04, gone from the 26.04 archive (verified, package index). So on 26.04 it means a third-party source that runs as a service.
- **UptimeRobot:** free, 50 monitors, every 5 minutes, port and ping (verified). Shows "port open", which is not the question (section 2). A third party keeps your address, and one more regular visitor connects to the VPN port.
- **Uptime Kuma, Gatus, Beszel:** need a second machine that is always on (own knowledge).

### Inferences

- An open metrics port tells everybody that this is a managed server. It breaks the rule of two open ports.

## 11. For other topics

- **Topic 2:** the lockout trap in section 4. Topic 2's check script printed `OK` in that state (lab-tested), because it does not look for the jumps. Add: `iptables -S INPUT` must contain `-j ufw-before-input`.
- **Topic 13:** the login list needs the journal to go back to the last check. A short retention makes it shorter. That is acceptable. The local report file holds addresses: mode 0600, one file per server, overwritten.
- **Topic 12:** Hetzner's traffic mails, Akamai's defaults. Vultr and OVH are open. How a provider announces an abuse case is open.
- **Topic 17:** use the same script for the end of the setup and for `status`.
- **Topic 21/23:** `date` and others on 26.04 are Rust programs. Signature scanners raise false alarms there. Worth one line in a FAQ: users will run chkrootkit and get a fright.
- **Jerry V1:** the `dns` section with a third-party account is a silent fault (topic 18). The status check would show "fine" with it.

## 12. Lab rig and limits

Two boxes, Ubuntu 24.04 (systemd 255.4-1ubuntu8.19) and 26.04 (systemd 259.9-0ubuntu0.1). Each is a writable copy of the cloud image's files in its own namespaces, with the real systemd as first process. Set up as the finished notes say: admin user, key-only sshd, ufw with 22 and 443, Xray v26.11.9 with REALITY and restart settings, topic 3's update settings. Real SSH logins, a real Xray client.

Limits: kernel of the host (6.18), all addresses on the loopback device, no internet, no real kernel package, IPv6 only for loading rules. The decoy was a small local web server. The hang was made with SIGSTOP. No Debian. Stopped and removed at the end.

Sources of the tools' defaults: Ubuntu package indexes and packages from `archive.ubuntu.com` (2026-12-22), OpenSSH `auth-pam.c` and `session.c` (10.2), documentation as linked.
