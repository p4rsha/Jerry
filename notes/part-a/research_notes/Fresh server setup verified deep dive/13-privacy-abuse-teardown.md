# Topic 13: Privacy, data minimisation, abuse control and teardown

Status: complete, 2026-12-22.

**Labels.** **lab-tested**: run here, or in another topic (then the topic is named). **verified**: read in the source named next to it. **own knowledge**: not checked. **inference**: my conclusion. "Title only" means that only the title of a page was seen, not its text.

**The lab.** Xray v26.11.9 (server and client) on one machine, in a network namespace without a way out, with made-up keys and documentation addresses. A small web server played the decoy site, a small DNS server and two echo servers played the internet. ufw 0.36.2 from the Ubuntu 24.04 image ran in its own namespace. Whether it would write a line was read from the counters of its log rules, because the kernel prints no firewall lines for a namespace (own knowledge). No server was booted and no real server was contacted.

## Summary for the report

**With the right settings the server writes down nothing about its VPN users. Two defaults break that today: V1's `dns` section and ufw's log.**

**What the author's two statements mean here**
- *No liability:* what is not stored cannot leak and cannot be demanded. New keys for every server make an old disk worthless. The server must never relay for strangers.
- *Set up once, then forgotten:* every setting below works without care, and none is visible from outside. One duty is left that nothing can take over: read the provider's mail and answer the same day.

**Settings**
1. Xray: no `dns` section, no access log, log level `warning`. With V1's `dns` section the journal gets ten lines with the site name per visit when the DNS service does not answer (lab-tested).
2. `ufw logging off`. The default level `low` can also record addresses of VPN users (lab-tested).
3. journald: 14 days (topic 20's file). Purge rsyslog on Ubuntu's standard image, or a second copy lives for five weeks.
4. `ufw reject out 25/tcp`.
5. One user ID and one short ID per person. Taking a link back means: delete both, restart Xray (lab-tested).
6. A decoy site that is not behind a CDN. Otherwise strangers without a link can use the server as a relay to other sites (lab-tested).

**Leave alone:** sshd's log level, shell history, apt logs, login records, apport, resolver.
**Overkill:** traffic monitoring, per-user statistics, core dump settings beyond one line, a file-sharing rule. That rule stopped 2 of 7 forms, and common programs switch to a form that it cannot see.

**Provider.** It sees every connection on both sides of the server and knows who pays. No setting changes that.

**Terms.** OVHcloud US forbids VPN and proxy services on its servers in writing. Its French VPS contract does not contain these words. The others that could be read forbid open proxies, scans, attacks and spam, not a personal VPN. Several publish guides for one.

**Abuse mail.** Google names 24 hours, Contabo sets a date per case, most name nothing and may lock at once. Without an access log you cannot tell which person it was. That is the price: ask the people, or replace all links.

**Shutting down.** Delete, do not stop: a stopped server costs the same at most providers. Addresses, volumes and snapshots have their own bills. Monthly contracts run on. Clients must delete the profile: an old link sends the user's address to the next owner of the server's address (lab-tested).

**After a takeover:** new server, new keys, new links. Your own SSH key can stay.

**Not proven:** no test on a real server. The texts of Google and Oracle on acceptable use were not read. Vultr, Akamai, Contabo and Oracle: no statement on wiping found.

## Corrections to round 1

- Round 1 (00-checklist.md, item 4.10; 02-firewall-bruteforce.md, F11) said: keep `ufw logging low` | Correct: turn it off. `low` can already write addresses of VPN users to disk: of 40 late closing packets that a client sent to port 443 at once, ten reached the `[UFW BLOCK]` log rule | Source: lab-tested, section 1
- Round 1 (02-firewall-bruteforce.md, F11) said, after the man page: INVALID packets are logged from `medium` up | Correct: in `low` too. The rule that should let them go silently carries the log limit itself. What is above the limit runs on into the log rule | Source: `backend_iptables.py` of ufw 0.36.2, `_get_logging_rules()`; lab-tested
- Round 1 (00-checklist.md, item 8.10; 05-network-xray-runtime.md, 5.18) said: `"access": "none"` with `"loglevel": "warning"` settles the privacy side | Correct only without a `dns` section. With one, each failed lookup is written with the site name, at level error | Source: `app/dns/nameserver_doh.go`, lines 199 to 215; lab-tested
- Round 1 (00-checklist.md, item 7.2; 07-baselines-tools.md, B9) said: switch core dumps off in three places, because a dump of xray could hold the REALITY private key | Correct: Xray writes no core file when it crashes, not even without a limit. It does so only with the variable `GOTRACEBACK=crash`. One line `LimitCORE=0` in the unit is enough, and it is optional | Source: lab-tested, section 1
- Round 1 (00-checklist.md, item 4.17) said: `dbpurgeage = 30d` | Correct for this box: if fail2ban is there at all, leave the default of one day. 30 days keep the addresses of strangers and up to ten log lines each, with the names they tried, 30 times longer | Source: fail2ban's `database.py`, `jail.conf`
- Round 1 (00-checklist.md, item 5.10) said: a size limit is the setting that the journal needs | Incomplete: for privacy the limit in days counts, and it is not true while rsyslog keeps its own copy | Source: topic 20 notes, section 10; `/etc/logrotate.d/rsyslog` in both Ubuntu images
- Round 1 (06-monitoring-backup.md, item 26) said: answer abuse mails "within the provider's deadline" | Correct: most providers publish none, and several may lock without notice. Same day is the only safe rule | Source: section 4
- Round 1 (00-checklist.md, item 10.1) said: take a snapshot after the setup, rec | Correct: it holds every key, it outlives the server at Hetzner, DigitalOcean and Lightsail, and it has its own bill | Source: section 8
- Round 1 (00-checklist.md, item 8.12) said: removal means `remove --purge` and deleting the drop-ins | Correct for a server that goes on living. Giving a server up needs other steps | Source: section 8
- Round 1 has no item for: what the server records about its users, taking back one link, the reaction to an abuse mail, giving a server up, cleaning the admin's machine.

Unverified claims of round 1 that I confirmed:

- Round 1 (05-network-xray-runtime.md, 5.18) said: the access log holds client address and destination | Confirmed: `from <address>:<port> accepted tcp:<destination> [out]` | Source: lab-tested
- Round 1 (06-monitoring-backup.md, item 26; own knowledge) said: an unanswered complaint can end the server | Confirmed for Contabo, Scaleway and Google | Source: section 4
- Round 1 (07-baselines-tools.md, B9) said: the private key would be in a dump | Confirmed for a dump that was forced | Source: lab-tested

## Checklist rows

"opt" with "Overkill" in the note means: leave it out.

4.10 | ufw logging | rec | once | built-in | command: `ufw logging off` | lab-tested | The default `low` can record addresses of VPN users. Nobody reads these lines on this box.
4.17 | fail2ban `dbpurgeage` | opt | once | built-in | nothing | verified | Overkill. The default of one day is the better value.
4.21 | Block outgoing port 25 | rec | once | built-in | command: `ufw reject out 25/tcp` | lab-tested (topic 7) | Spam is a named reason for a lock at almost every provider.
5.10 | Journal: limit in days | rec | once | built-in | file of topic 20: `SystemMaxUse=200M`, `MaxRetentionSec=14day`, `MaxFileSec=1day` | lab-tested (topic 20) | Gives the README a number. No upkeep.
5.11 | No second copy of the logs | rec | once | script | standard Ubuntu image: `apt-get purge -y rsyslog`. 24.04 and Debian 12: `/etc/tmpfiles.d/00-no-btmp.conf` | lab-tested (topic 18) | Without it the 14 days are not true.
7.2 | Core dumps | opt | once | built-in | value: `LimitCORE=0` in the Xray drop-in | lab-tested | Xray writes none anyway. No limits.d file, no sysctl.
7.3 | Apport | opt | once | built-in | nothing | verified | Holds nothing about VPN users.
8.10 | Xray logging | must | once | built-in | config: no `dns` section, and no `log` object or `{"access": "none", "loglevel": "warning"}` | lab-tested | This decides whether the server keeps a diary.
8.12 | Removal of Xray | opt | once | script | topic 8's commands | lab-tested (topic 8) | Only for a server that goes on living.
10.1 | Provider snapshot | opt | ongoing | human | nothing | verified | Overkill. Holds all keys, outlives the server, has its own bill.
12.7 | Read and answer the provider's mail | must | ongoing | human | one sentence at the end of the setup | verified | The same day. The only duty that nothing can take over.
12.8 | Access review and key rotation | opt | ongoing | human | nothing | own knowledge | Overkill. When somebody leaves, take back that link.
NEW | One user ID and one short ID per person | rec | once | script | two values per person and a neutral label | lab-tested | The label stays out of the default log.
NEW | Take back one link | rec | ongoing | script | `config.json` without that ID and short ID | lab-tested | The restart cuts everybody off for some seconds.
NEW | Never write `info`, `debug`, `show`, `xver` or an access log | must | once | script | a test in the tool | lab-tested, `xver` verified | Each of them puts addresses of users on the disk, or sends them to the decoy site.
NEW | Decoy site not behind a CDN | rec | once | human | nothing (V1 already prints this advice) | lab-tested | Otherwise strangers can use the server as a relay.
NEW | Keep Xray's memory out of the swap file | opt | once | built-in | value: `MemorySwapMax=0`, only together with `MemoryMax=75%` (topics 4 and 20) | verified | Keeps traffic pieces off the disk. Not needed for the keys: they lie on the same disk anyway.
NEW | File-sharing rule in Xray | opt | once | built-in | nothing | lab-tested | Overkill. Stops 2 of 7 forms. One sentence to the users does more.
NEW | Block outgoing 135 to 139 and 445 | opt | once | built-in | one `finalRules` entry | lab-tested | Only against an infected Windows computer behind the VPN.
NEW | Traffic monitoring, per-user statistics, content filters | opt | ongoing | script | nothing | verified | Overkill, and it would create the data that this topic avoids.
NEW | Choose a provider whose terms allow it | must | once | human | one sentence in the README | verified | OVHcloud US forbids it in writing.
NEW | Choose a plan without a surprise bill | opt | once | human | nothing | verified | Several charge above the included traffic without a cap.
NEW | Secrets on the admin's machine: 0600 from the first byte, folder 0700 | must | once | script | the tool creates the files with that mode | verified (V1's code) | V1 writes first and limits afterwards.
NEW | No link and no key in the run log or as an argument | must | once | script | nothing | verified (V1's code) | Arguments land in the shell history.
NEW | Sentence for the people who get a link | rec | once | human | text in section 10 | inference | They should know who can see what.
NEW | Tell the users, delete the profile in every client | must | once | human | sentence in the teardown list | lab-tested | An old link keeps calling the next owner of the address.
NEW | Delete the server, do not stop it. Then addresses, volumes, snapshots, backups | must | once | human | teardown list | verified | A stopped server is billed at most providers.
NEW | Delete DNS names that point to the address | must, if there is one | once | human | nothing | own knowledge | The next owner could get a certificate for that name.
NEW | Server side of the teardown | opt | once | script | commands in section 8 | lab-tested in parts | Worth it only where the server lives on after the cancellation.
NEW | Local side of the teardown | rec | once | script | commands in section 8 | lab-tested in parts (topic 14) | Config entry, pin, keys, link, state, log.
NEW | After a suspected takeover: replace list | must | once | human | section 9 | inference | New server, new keys, new links. Nothing is repaired.
NEW | README text "What this server knows about you" | rec | once | human | text in section 10 | lab-tested in parts | Must match what the release really sets.

## 1. What the server itself records

### Takeaway

Xray writes nothing about its users as long as two things are missing from its configuration: an access log and a `dns` section. The largest remaining trace of VPN users is ufw's log. Everything else on the disk is about the admin and about strangers who knock on the SSH port.

### Cited Findings

**All places, one table.** "Std" is Ubuntu's standard cloud image. "Min" is the minimal one. Debian means the official cloud image. Not listed means: the same on all four releases.

| Place | On by default? | What it holds | How long | Verdict and setting | What you lose |
|---|---|---|---|---|---|
| Xray access log | no, as long as there is no `log` object. A `log` object without `"access": "none"` switches it on (topic 8) | user address, destination, time, user label | like the journal | **needed:** leave it off | you cannot tell who caused a complaint |
| Xray error log, level `warning` | yes, goes to the journal | refused private destinations, without the user's address. **With a `dns` section: names of visited sites** when a lookup fails | like the journal | **needed:** no `dns` section | nothing |
| Xray `info` or `debug` | no | every destination, addresses of clients that were refused | like the journal | **needed:** never use them | – |
| Journal | on disk on all four | all lines below | up to 10 % of the disk, at most 4 GB, **no limit in days** | nice: topic 20's file, 14 days | older events |
| rsyslog copy: `auth.log`, `syslog`, `kern.log`, `ufw.log` | Std only. Min and Debian 13: not installed. Debian 12: where it is installed | the same lines again | weekly, 4 old files: about five weeks, no size limit | nice: `apt-get purge -y rsyslog` (topic 18) | nothing, the journal has it all |
| sshd, level `INFO` | yes | admin: address, user name, time, key fingerprint. Strangers: address and tried names | like the journal | leave | with less you lose the list of logins, the only sign of a stranger inside |
| sudo | yes | every command with its arguments | like the journal | leave. The tool puts no secret into a command line | – |
| ufw, level `low` | yes, once ufw is on | `[UFW BLOCK]` with address, ports, time: strangers, **and in bursts VPN users too** | journal, and rsyslog's files on Std | nice: `ufw logging off` | blocked packets cannot be looked up later |
| fail2ban | only if installed | banned addresses, times, up to ten log lines each with the tried names, in `/var/lib/fail2ban/fail2ban.sqlite3` | one day | not needed (topic 2) | – |
| `/var/log/btmp` | 24.04 and Debian 12. On 26.04 and Debian 13 sshd no longer writes it | failed logins: tried name, address, time | Std: monthly, one old file. Min: for ever | nice: topic 18's line in `/etc/tmpfiles.d/00-no-btmp.conf` | `lastb` |
| `/var/log/wtmp`, `lastlog` | yes, the reading tools exist on 24.04 and Debian 12 only | the admin's logins with address | rotated only above 1 MB, so in practice for ever | leave: it is about you, and small | – |
| `~/.bash_history` | yes, interactive shells only | what you typed, 2,000 lines | for ever | leave. Do not type secrets | – |
| apt, dpkg, unattended-upgrades logs | yes | packages and times | 12 months, 12 months, 6 months where logrotate exists | leave | needed for "did the updates run?" |
| systemd-resolved | memory only | names that the server looked up. Root can read them live | minutes to hours | leave | – |
| Swap file (topic 4 creates it) | after the setup | pieces of memory: traffic buffers, names, addresses, keys | until overwritten | `MemorySwapMax=0` for Xray, optional | Xray restarts at its limit instead of swapping |
| Core files of Xray | none, see below | – | – | `LimitCORE=0`, optional | – |
| Stack trace of Xray after a crash | yes, about 300 to 440 lines in the journal | program lines. No address, no site name, no user ID | like the journal | leave | – |
| Apport (Ubuntu) | installed and on | crash reports of packaged programs in `/var/crash`, removed after 7 days | – | leave, it ignores Xray while the core limit is 0 | – |
| sysstat | Std only, every 10 minutes | traffic per network card, load, memory: when and how much, not who | 7 days | optional: `systemctl disable --now sysstat-collect.timer sysstat-summary.timer` | `sar` |
| cloud-init | yes | what the provider's form passed on: keys, a password hash, scripts. `/var/lib/cloud/instance/user-data.txt`, mode 0600 | for ever | leave, it goes with the server | – |

Sources for the table: Ubuntu columns read in the two image file systems (`/etc/logrotate.d/*`, `/etc/sysstat/sysstat`, `/etc/skel/.bashrc`, `/usr/lib/tmpfiles.d/apport.conf`, `/etc/cron.daily/apport`, cloud-init's `helpers.py` and `stages.py`), verified. Xray and ufw rows: lab-tested, below. Journal: topic 20 notes. Debian: topic 19 notes, from documentation. fail2ban: `database.py` and `jail.conf`, verified.

**See for yourself, read-only, as root:**
```sh
journalctl --disk-usage; journalctl -q --no-pager -o short-iso | head -1   # size and oldest line of the journal
dpkg-query -W -f '${Package} ${db:Status-Status}\n' rsyslog fail2ban sysstat 2>/dev/null   # who else writes logs
grep LOGLEVEL /etc/ufw/ufw.conf                                            # want: LOGLEVEL=off
grep -cE '"(access|dns|show|xver)"' /usr/local/etc/xray/config.json        # want: 0 (1 with the log object of section 2)
journalctl -k -q --no-pager -g 'UFW BLOCK' | grep -c 'DPT=443 '            # lines about VPN users: want 0
journalctl -q --no-pager -g 'Accepted' -t sshd -t sshd-session | tail -3   # the admin's logins
ls -l /var/log/btmp /var/log/wtmp /var/crash 2>/dev/null                   # btmp: a link, missing, or 0 bytes
systemctl show xray -p LimitCORE -p MemorySwapMax                          # want: 0 and 0
```
The single commands were checked against the image files and an example log line. The block as a whole needs a live test (L2).

**Xray's default log, tested with the same visits each time** (a good name, a name that does not exist, `127.0.0.1:22`, a refused port, a stranger on 443):

| Configuration | Site names in the log | Client addresses |
|---|---|---|
| V1's shape, DNS service not reachable | **10 lines per visited site**, and the NextDNS ID | 0 |
| No `dns` section | 0 | 0 |
| No `dns` section, `loglevel` `error` or `none` | 0, and no line at all | 0 |

- One such line: `[Error] app/dns: failed to retrieve response for <site>. > Post "https://dns.nextdns.io/<ID>": …`. It is written at level error, so `"loglevel": "error"` does not stop it. — lab-tested; [nameserver_doh.go][doh], lines 199 to 215
- Without a `dns` section a failed lookup is an `info` line, so it is not written. — [freedom.go][freedom] (verified)
- The only regular line is a refused private address: `target blocked by a finalrule: tcp:<ip>:<port>`. It does not name the user. — lab-tested, same as topic 8
- An access log line looks like this: `from <address>:<port> accepted tcp:<destination>:<port> [out] email: phone-2`. The last word is the user's label (`email` in the configuration). The default log never shows it. — lab-tested. The label also lies in `config.json`. So use neutral labels such as `phone-1`, not names of people.
- `"show": true` in the REALITY block prints client addresses. `"xver": 1` or `2` sends the user's address to the decoy site, in front of the handshake. — [tls.go][realitytls], line 175 (verified)
- Xray has no built-in contact to its authors. Fixed addresses exist only in optional parts (`observatory`, `xdrive`). — search over the source of v26.11.9 (verified)

**ufw at level `low`.** 40 late RST packets were sent at once from a client address to port 443, for connections that the server's firewall no longer knew. Ten passed silently, ten reached the log rule `[UFW BLOCK]`, which writes the client's address, and twenty were above both limits. 40 late FIN packets in a run of their own: the same numbers. The reason: the firewall calls a packet of an unknown connection INVALID. The first rule of the log chain should let such packets go without a line, but it carries the limit of the log (3 per minute after a burst of 10). What is above that limit runs on into the log rule, which has the same limit. — lab-tested with the counters of the rules; `_get_logging_rules()` in `backend_iptables.py`, the same in the 24.04 and the 26.04 image. The printed line itself was not seen here. Topic 22 saw such lines in the journal, for other ports.
Up to ten late packets in a row leave no line (lab-tested). A phone with many open connections that changes from Wi-Fi to mobile data can send more than ten at once (inference).
After `ufw logging off` the log chains are empty. The two ACCEPT rules, the DROP policy and the whole `INPUT` chain stay as they were, for IPv4 and IPv6. A connection refused by `ufw reject out 25/tcp` is not logged at any of the two levels. — lab-tested

**Crash of Xray.** SIGSEGV, SIGABRT, SIGQUIT and SIGILL with an unlimited core limit: exit code 2, a stack trace, **no core file**. With the variable `GOTRACEBACK=crash` set, a 79 MB core file with the REALITY private key and a user ID in it. With the core limit at 0: none, even then. — lab-tested. A stack trace that was taken during open connections held no client address, no site name and no user ID. — lab-tested

**What root can see without any log.** Nothing can switch this off, so the README has to say it.

```sh
ss -Htn state established '( sport = :443 )'                 # addresses of the clients that are connected now
ss -Htnp state established '( sport != :443 )' | grep xray   # destinations that Xray has open now
resolvectl monitor                                           # names, live (topic 7)
```
The first two are lab-tested here, the third by topic 7.

### Inferences

- The server keeps no diary of its users once the `dns` section is gone and ufw's log is off. What remains is about the admin and about bots.
- The access log is the only place that links a person, a time and a destination. If it is off, no one can reconstruct that later: not a thief, not the admin.

### Gaps

- How many `[UFW BLOCK]` lines real phones cause per day on port 443 was not measured. Needs a live test (L1).
- Whether anything on a running server still holds a client address needs a search over a real disk (L2).

## 2. Logging policy: what the tool sets and what it leaves

### Takeaway

Four settings are worth writing, two are cheap extras, the rest stays as shipped. All of them work without care.

### Cited Findings

**Needed**

1. **Xray's configuration.** No `dns` section. Either no `log` object at all, or exactly this one:
   ```json
   "log": { "access": "none", "loglevel": "warning" }
   ```
   What V1 does today: no `log` object, so the access log is off and errors go to the journal (verified in the generated file, lab-tested by topic 8). But V1 writes a `dns` section with NextDNS. It costs privacy twice: NextDNS sees every site name together with your account ID, and the journal gets the names when NextDNS does not answer. Topics 7 and 18 drop it for other reasons. V1's README gives one reason for it: the provider's resolver is not used (line 166). That hides little. The provider sees the outgoing connections, and most of them carry the name of the site in clear text at their start (own knowledge). So NextDNS is one more party that knows the names, not one less. Whoever wants the filters of such a service can set it up on his own device, for himself only.
   - Check: `sudo grep -cE '"(access|dns|show|xver)"' /usr/local/etc/xray/config.json`. `0` means done. With the `log` object above it is `1`: then look at the line. (tested on V1's shape: `1`, the `dns` line)
   - Check on the running server: `sudo journalctl -u xray -b -o cat | grep -cE 'accepted|from [0-9a-f.:]+:[0-9]+'` gives `0`. With an access log or level `info` it is above 0 (tested on the lab logs).
   - Undo for one day of trouble: `"log": {"loglevel": "warning"}` writes the access log into the journal. Tell the users first. Afterwards remove it, restart Xray and delete what was written: `sudo journalctl --rotate && sudo journalctl --vacuum-time=1s` (this empties the whole journal; own knowledge).

2. **ufw's log off.**
   ```sh
   sudo ufw logging off
   ```
   - Check: `sudo ufw status verbose | grep Logging` prints `Logging: off` (lab-tested), or `grep LOGLEVEL /etc/ufw/ufw.conf` prints `LOGLEVEL=off`.
   - Undo: `sudo ufw logging low`.
   - Order: at any time. It changes only the log rules, so it cannot lock you out (lab-tested in a namespace).
   - Same on all four releases. The setting survives a reboot, because it lies in `/etc/ufw/ufw.conf` (verified).

3. **Journal: 14 days.** The file and the check are in section 10 of topic 20's notes:
   ```ini
   # /etc/systemd/journald.conf.d/60-<tool>.conf, root:root 0644
   [Journal]
   SystemMaxUse=200M
   MaxRetentionSec=14day
   MaxFileSec=1day
   ```
   The last line is needed: only whole files are deleted, and without it a file can cover a month. Topic 20 tested it on all four versions. Why 14 days: long enough to look at a problem that you notice at the weekend, and at an abuse mail about the last days. Seven days would do as well. Algo keeps seven (topic 16).

4. **No second copy.** `apt-get purge -y rsyslog` on Ubuntu's standard image, and the `btmp` line on 24.04 and Debian 12. Both from topic 18. Without them the sentence "logs are deleted after 14 days" is false.

**Cheap extras** in the Xray drop-in that is written anyway (topics 8 and 20):

```ini
[Service]
LimitCORE=0
MemoryMax=75%
MemorySwapMax=0
```
- `LimitCORE=0` makes sure that no core file is written, whatever somebody sets later. It costs nothing.
- `MemorySwapMax=0`: "If a cgroup's swap usage reaches this limit, anonymous memory of the cgroup will not be swapped out." — [kernel manual][cgroup] (verified). It keeps traffic buffers, names and addresses out of the swap file. It is not about the keys: `config.json` with the same keys lies on the same disk. Set it only together with `MemoryMax=` (topics 4 and 20), so that a full memory restarts Xray and not something else.
- Check: `systemctl show xray -p LimitCORE -p MemorySwapMax` prints `LimitCORE=0` and `MemorySwapMax=0`. Needs a live test (L3).

**Leave as shipped:** sshd's `LogLevel INFO`, sudo's log, shell history, the logs of apt and dpkg, `wtmp`, apport, systemd-resolved, sysstat. Each of them either is about the admin only, or is needed to answer "who logged in?" and "did the updates run?".

**Do not use:** `LogLevelMax=`, `StandardOutput=null` or `Storage=volatile` against the journal. They hide the errors that you need on the day when Xray does not start (topic 20).

### Inferences

- An encrypted swap file, a log on a RAM disk or a shell without history do not fit this box. They protect against somebody who already is root, and he can read the memory anyway.
- None of these settings can be seen from outside, so none of them marks a server as set up by this tool. An attacker who has read the code learns only that there is nothing to find. No moment of the setup gets weaker, and nothing here grows old.
- For the author: after this change the README may say one simple sentence. "The server does not write down who connects or which sites are visited."

### Gaps

- `MemorySwapMax=0` with a real Xray under memory pressure was not run. Topic 25 has it as test E6.

## 3. What the provider sees and keeps, whatever you set

### Takeaway

The provider sees both sides of every connection, can read the disk and the memory of the server, and knows who pays. No setting on the server changes that. A VPN on a rented server moves trust from the internet provider at home to the hosting provider. It does not remove it.

### Cited Findings

| What | Why the provider has it | From its own documents |
|---|---|---|
| Traffic flows: user address to server, server to destination, time, amount | all packets cross its network | Hetzner analyses traffic all the time to recognise attacks — [Hetzner, technical measures][hz-tom], last change 2025-04-01 (verified). No provider page was found that says how long flow data is kept |
| Content of disk and memory | it runs the machine that your virtual server is a program on | Hetzner says that it does not see or control what you run — [same page][hz-tom] (verified). That is a promise, not a technical barrier (inference) |
| Who pays | contract | AWS keeps contact data and invoices after the account is closed, "for tax and accounting purposes" — [AWS privacy notice, archived copy][aws-priv] (verified) |
| Your logins to the panel and your changes there | account log | Hetzner logs account logins and changes — [same page][hz-tom] (verified). OVHcloud's data agreement of 2020 names "connection logs" and a legal "obligation to archive and retain data such as connexion logs and user identification" — [archived copy][ovh-dpa] (verified, may be outdated) |
| Which customer had which address, and when | assignment and billing records | inference |
| Snapshots and backups | copies of the whole disk with all keys | section 8 |
| Site names | its resolver answers the server's questions | topic 7 notes. `"routeOnly": true` in the Xray config avoids it, at a price that topic 7 describes |
| Load and traffic graphs | its panel, and its agent where one is installed | DigitalOcean's optional agent sends "droplet metrics" to DigitalOcean — [README of do-agent][doagent] (verified). Topic 12 lists the agents |

**What the provider does not see:** the content of HTTPS pages, and the key exchange between client and Xray, unless it reads the server's memory (own knowledge).

**The other parties:**

| Who | Sees |
|---|---|
| The site that a user visits | the server's address, not the user's |
| The internet provider of the user | the user talks to `<server address>`, with the decoy's name in clear text |
| **The decoy site** | the server's address and the time of **every** client connection, because Xray calls it for each one — [tls.go][realitytls], line 169 (verified). Not the user's address, as long as `xver` is not set |
| NextDNS (V1 only) | every site name of every user, together with your account ID. Its privacy page says that nothing is logged "if not specifically requested by the user", and that users choose what is logged and for how long — [NextDNS][nextdns] (verified). A forum thread says the opposite about new profiles: "logging is opt-out, not opt-in" ([title only][ndforum]). So look at the setting in your own account |
| Canonical (Ubuntu's standard image) | version, kernel, processor type and the provider's name, twice a day, through the login news (topic 4). Optional: `systemctl disable --now motd-news.timer` |

### Inferences

- The hosting provider is the one party that can connect a user's home address with the sites he visits. Pick it with that in mind, not by the settings.
- "No logs" can only ever be a statement about the server. It must not be written as if it covered the provider.

### Gaps

- How long providers keep flow data is not in any document that was found.

## 4. Acceptable use, suspension and abuse mails

### Takeaway

A personal VPN is a normal use at most providers. One of them, OVHcloud US, forbids it in writing. What costs you the server is spam, scans and attacks from its address, an open proxy, or an unpaid bill. Few providers name a deadline. React the same day.

### Cited Findings

**What the terms say** (read on 2026-12-22)

| Provider | Personal VPN | Forbidden by name | Reaction |
|---|---|---|---|
| Hetzner | not named. Has its own page and image for WireGuard ([blog][hz-wg], [app][hz-app], title only; [tutorial in its repository][hz-tut], read) | attacks, open mail relays, spam, crypto mining | may lock "without prior notice". "We can only unlock the product(s) after you completely fix the issue(s)" — [terms 2.0.1 of 17 Nov 2026][hz-terms], [guide of 2026-10-20][hz-lock] |
| DigitalOcean | not named. Has a page "Run your own VPN server" ([title only][do-vpn]) | "open proxies, open mail relays, open recursive domain name servers, Tor exit nodes" | may suspend "even if a violation is committed unintentionally" — [policy of 2026-03-20][do-aup] |
| Vultr | not named | open proxies, open mail relays, open resolvers, Tor exit nodes, "Unauthorized port scanning, for any reason" | "at any time, with or without notice" — [policy of 2022-10-31][vultr-aup] |
| Akamai (Linode) | not named. Offers "Deploy WireGuard" as a ready-made app ([guide, 2025-07-08][ln-wg], read) | spam, tests or attacks without permission, use that harms others | may act at once, tells you before "where appropriate". No time limit named — [policy V7, in force since 1 August 2026][ln-aup] |
| **OVHcloud US** | **forbidden**: "Anonymization services or public proxy (including VPN, Tor, P2P, IRC)", for VPS and for Public Cloud | also intrusion attempts | "immediate suspension without notice" is possible — [service terms of 21 August 2026][ovh-us] |
| OVHcloud, French contract for VPS | not named: the words anonymisation, proxy, VPN and peer do not appear | general terms: port scans, sniffing, spoofing, spam | may cut the server off the internet when a reported security problem is not fixed, may slow it to 1 Mbit/s when the traffic is excessive — [contract 4.3 of 10 April 2025][ovh-vps]. A suspension does not end your duty to pay — [general terms, archived copy of 2020][ovh-tos], 3.7 |
| Contabo | not named. Has a blog guide on WireGuard ([title only][ct-wg]) | spam, IRC services, use that wears out the hardware. Tor servers may be blocked at once on unlawful use | asks for a statement with a date. Without an answer the complaint counts as justified, and the server is blocked — [terms of December 2025][ct-terms], 6(2), 9 |
| Scaleway | offers a ready-made OpenVPN image — [its docs][scw-img] | – | a case in the console. No fix "may result in the locking of your service". Several complaints in one case can lock it automatically — [guide][scw-abuse] |
| AWS Lightsail | not named in the use policy of 2021 | attacks, spam. Not to avoid the data fees of other AWS services (51.3) | two business days for forbidden content, at once in case of danger — [service terms of 4 December 2026][aws-tos], 1.4 |
| Google Cloud | use policy not read | – | notice, then suspension if not fixed "within 24 hours of Google's request". At once to protect the service or on suspected intrusion — [terms][gcp-tos], 4.1, 4.2 |
| Oracle | nothing found | – | idle free servers "may be reclaimed" (topic 12) |

- A third-party overview of 14 December 2026 comes to the same result: Hetzner, DigitalOcean, Vultr, OVHcloud and Akamai publish no deadline in hours. — [overview][overview]
- You answer for everybody who uses your server: Hetzner ("solely and fully liable"), DigitalOcean, Vultr and Akamai say so in the documents above. (verified)
- OVHcloud's companies differ: the US terms forbid a VPN, the French VPS contract is silent. Which text counts depends on the company that you sign with. Read the contract in the order process. (The US page was read to about five sixths, the French contract was searched for these words.)

**What gets a server locked, by these documents:** outgoing attacks and floods, scans, spam, phishing and malware on the server, an open proxy or relay, copyright complaints (through file sharing), unpaid bills. For a small VPN box the likely ways into that list are three: a link that went around, a user's infected computer, a server that was taken over. No numbers were found on how often each of them happens.

**How to react to an abuse mail**

1. The same day: read which address, which time, which port and what kind. Check that the mail is real: open the panel by hand, do not click the link in the mail.
2. Decide where it came from.
   - The complaint is about mail, scans or logins, and nobody of your users can explain it: treat it as a takeover (section 9). Delete the server.
   - It is about downloads or a single site: one of the users did it. Ask them.
   - You cannot find out who it was: replace the ID of everybody and send new links. That is the price of not keeping an access log.
3. Answer in the ticket: what it was, what you did, when. Short and true.
4. Do not write "I run a VPN, it was somebody else" and leave it at that. The contract says that it is you.

If nobody reads the mail: the server gets locked, the bill goes on (Hetzner, OVHcloud), and at Contabo the complaint counts as justified.

**Preparation, once:** use a mailbox for the provider account that you read on your phone. Two-factor login for that account (topic 11).

### Inferences

- A personal VPN is allowed or at least not forbidden in eight of the nine contracts that were read on this point. OVHcloud US is the exception. "Open proxy" is forbidden wherever it is mentioned. So Jerry must never build something that works without a link. It does not today: VLESS refuses everybody without an ID.
- Selling access or giving links to strangers changes the picture: you become a service, for the provider and perhaps for the law (section 6).

### Gaps

- Not read: the use policies of Google and Oracle, OVHcloud's French Public Cloud contract, OVHcloud's current general terms.
- How strictly OVHcloud US applies its rule to a private WireGuard or Xray server is not known.

## 5. Abuse control on the server

### Takeaway

Four things are worth it: no open door without a link, outgoing port 25 closed, one ID per person, a decoy site that is not behind a CDN. Everything that inspects or counts traffic is overkill.

### Cited Findings

**What V1 already does** (verified in the generated file and in topic 8): a user ID is needed for everything, private and loopback addresses are refused by a rule that is built into Xray, `0.0.0.0`, `::` and one `geoip` list are blocked. There is no rule for port 25, for file sharing or for the server's own public address, and there is only one user.

| Measure | Verdict | Why |
|---|---|---|
| No open proxy: only SSH and 443 listen on public addresses | needed | check: `sudo ss -Htlnp` shows nothing else on a public address (topic 2) |
| Outgoing port 25: `ufw reject out 25/tcp` | nice, cheap | covers Xray too (topic 7, lab-tested). Leave 465 and 587 open |
| One ID and one short ID per person | nice, cheap | the only way to take back one link |
| Decoy site not behind a CDN | nice, cheap | see "Relay" below |
| Server's own public address blocked for VPN users | nice | topic 7 has the rule |
| Outgoing 135 to 139 and 445 | optional | one rule, see below |
| File-sharing rule | overkill | stops little, see below |
| Traffic counters per user, alerts, content filters | overkill | they create the data that you do not want to have, and somebody has to look at them |

**Relay for strangers.** REALITY hands every visitor without a valid link on to the decoy site. If other sites live behind the same address, a stranger reaches those too, through your server and with your server's address. Test: a client without a link asked port 443 of the server for `decoy.test`, `other-site.test` and `third.test`. All three TLS connections were completed with the decoy's machine, and Xray's default log had no line about it. — lab-tested. Xray's manual says the same about a target behind Cloudflare: "your server effectively becomes a port forwarder for Cloudflare and may be abused after scanning" — [manual, REALITY][realitydoc] (verified).
- Consequence: strangers use up your traffic, and complaints about them reach you.
- Do: choose a decoy that runs on its own machines. V1 already prints this advice at the end of a run (verified in `starter_config/main.py`). The reason belongs next to it: "or strangers can use your server". The manual advises against its rate limits for this case (`limitFallbackUpload`, `limitFallbackDownload`), so leave them out.
- Check from any other machine: `curl -sk -o /dev/null -w '%{http_code}\n' --resolve <other site of the same CDN>:443:<server address> https://<other site of the same CDN>/`. A page code such as `200` means that the server relays. With a decoy of its own you get an error or the decoy's own answer.

**File sharing.** Rule: `"routing": {"rules": [{"protocol": ["bittorrent"], "outboundTag": "block"}]}` with an outbound `{"protocol": "blackhole", "tag": "block"}`.

| Form of BitTorrent | Without the rule | With the rule |
|---|---|---|
| Plain start over TCP | passes | **blocked** |
| New connection over uTP (UDP) | passes | **blocked** |
| Encrypted start over TCP | passes | passes |
| Tracker over HTTP | passes | passes |
| Tracker over UDP | passes | passes |
| Search for peers (DHT) | passes | passes |
| Running uTP connection | passes | passes |

— lab-tested. Xray recognises two patterns only — [bittorrent.go][btgo] (verified). Its manual: "Only has the most basic sniffing; may not work for much encrypted and obfuscated traffic" (topic 8). The library libtorrent, which qBittorrent and others use, starts in plain form and "If it fails, we'll retry with encryption" — [torrent_peer.cpp][lt-peer] (verified). So the rule makes the program switch to the form that the rule cannot see. A house rule, "no file sharing over this server, the complaints come to me", does more.

**Outgoing ports of Windows networks.** Rule in the `finalRules` of the `freedom` outbound, before the other rules:
```json
{ "action": "block", "network": "tcp", "port": "25,135-139,445" }
```
Tested: 25, 139 and 445 are blocked, 22, 587 and 8080 pass, private addresses stay blocked. Nothing in the default log. The client sees a timeout, because Xray holds the connection open for a while. — lab-tested. Nobody needs Windows file shares over the open internet. The rule is visible only to people who have a link. It stops an infected Windows computer behind the VPN from attacking others there. Do not block 22: users may need it.

**Traffic and its bill**

| Provider | Above the included traffic |
|---|---|
| Hetzner | billed in blocks of 100 MB, mails at 75 % and 100 %, no cap — [FAQ][hz-bill] (verified) |
| Lightsail | in and out count, only out is billed: $0.09 per GB in the USA and Europe (topic 12) |
| Vultr | $0.01 per GB (topic 12) |
| OVHcloud VPS | no bill. "unlimited traffic", may be slowed to 1 Mbit/s when excessive — [FAQ][ovh-faq], [contract][ovh-vps] (verified) |
| Oracle, free servers | 10 TB a month included (topic 12) |
| Google, free server | 1 GB a month included (topic 12) |

A cap on the server itself needs a counter, a timer and a decision what happens at the limit. Overkill: pick a plan that does not bill extra, or where the extra is cents.

**Taking back one link**

| Step | Command or change |
|---|---|
| 1 | Remove the person's entry from `users` and the short ID from `shortIds` |
| 2 | `sudo /usr/local/bin/xray run -test -config <new file>` must print `Configuration OK.` The file's name has to end in `.json` (topic 8) |
| 3 | Put the file in place (root:xray 0640, topic 8), `sudo systemctl restart xray` |
| 4 | Check: the TLS test of topic 9, and one of the remaining people connects |

Results — lab-tested:
- The old link is dead at once: the client gets a reset after about two seconds and ends up at the decoy. The other person's link works.
- Open connections of everybody are cut at the restart, those of the removed person too. So the removal acts at once.
- Removing only the user ID is enough: the connection is closed after 0.06 seconds. The short ID should still go: with a valid one, the client is told apart from strangers and reaches the VLESS part.
- The default log shows nothing about later attempts with the old link.
- The other links do not change: the REALITY key and the VLESS Encryption key are shared by all.
- With V1's single user, taking back a link means a new ID and a new link for everybody.

What the removed person still has: the server's address, the public key of REALITY, the client side of VLESS Encryption, the decoy's name. With those he can tell that the server is a VPN, but he cannot use it (inference). If that matters, build a new server.

### Inferences

- The strongest abuse control is the list of people. Few, known, told what not to do.
- Port 25 and the Windows ports help against machines that are infected, not against people.

### Gaps

- How phone apps behave when their link was taken back (error text, how often they retry) needs a live test (L5).

## 6. Must a private person keep or hand over data?

**This is not legal advice.** These are pointers to sources, collected by somebody who is not a lawyer. Laws differ by country and change. If it matters to you, ask a lawyer.

### Takeaway

No rule was found that makes a private person store data in advance when he runs a server for himself and a few people he knows, without payment. A lawful request for data that exists is another matter. What was never written down cannot be handed over. What exists must not be deleted after a request has arrived.

### Cited Findings

**EU**
- The GDPR does not apply to a person's "purely personal or household activity", Article 2(2)(c). — [GDPR][gdpr] (own knowledge, text not opened). The Irish authority puts the limit like this: as long as the data is not used "in connection with a professional or commercial activity" or "made publicly available". — [Data Protection Commission][dpc] (verified). The EU's court reads the exception narrowly: Lindqvist (C-101/01), Ryneš (C-212/13). (own knowledge)
- The EU's telecommunications rules are aimed at services "normally provided for remuneration", Directive (EU) 2018/1972, Article 2(4). — [directive][eecc] (own knowledge)
- General storage of traffic data without a reason is not allowed for the member states. Limited exceptions exist for IP addresses: SpaceNet (C-793/19), La Quadrature du Net (C-511/18, C-470/21). (own knowledge)

**Germany**
- "Telekommunikationsdienste" are services that are provided "in der Regel gegen Entgelt", as a rule for payment: TKG § 3 no. 61. The old storage duty is aimed at providers of "öffentlich zugänglicher" services, open to the public: § 175. — [TKG, text of 2021][tkg] (verified, check the current text). Courts have stopped that duty (own knowledge).
- **New:** on 18 December 2026 the Bundestag passed a law on storing IP addresses. Providers of **internet access** must store for three months which address they gave to which customer. Providers that do not collect customer data are exempt; the page names community Wi-Fi and hotels. The page does not mention VPN services. It names no date on which the law comes into force. — [Bundestag][btag] (verified). A VPN server does not hand out internet addresses to its users, all of them share one (inference).
- Whoever has a thing that matters as evidence must hand it over on request: StPO § 95. Questions about customer data go to those who provide telecommunications "geschäftsmäßig", as a regular service: § 100j. — [StPO, text of 2021][stpo] (verified, check the current text)
- The secrecy of telecommunications binds providers of public and of "geschäftsmäßig" offered services: TTDSG § 3, today TDDDG. — [text][ttdsg] (verified, older name). Whether a server for friends is one of them is for a lawyer. Not looking into the traffic is right in any case.

**United Kingdom**
- Nobody stores in advance without a notice: the Secretary of State can give a "telecommunications operator" a retention notice, Investigatory Powers Act 2016, section 87. — [section 87][ukipa] (page found, not opened; own knowledge). The definition of operator in section 261 is wide and does not ask for payment (own knowledge).

**United States**
- No general law makes providers store traffic data in advance (own knowledge). On request of an authority a provider must keep records that **already exist** for 90 days, 18 U.S.C. § 2703(f). — [text][us2703] (page found, not opened; own knowledge)

**Contracts** can say more than the law. OVHcloud's French VPS contract leaves it to the customer to hold connection logs where the law asks for them. — [contract 4.3][ovh-vps], article 5 (verified, read in part)

### Inferences

- Most of these rules ask the same three questions: is it for payment, is it open to the public, is it done as a regular service? The British definition is the exception. For a server for a few people you know, the answer looks like three times no, as far as a layman can tell. Taking money or giving links to strangers changes the answer.
- "We keep no logs" is safe to say when it is true. Do not promise what would happen after an order from a court.

### Gaps

- No text by a lawyer or an authority was found on this exact case, a private VPN server for friends.
- Who is liable for what a guest does over your address was not researched. It differs by country.

## 7. The admin's own machine

### Takeaway

The laptop holds more than the server: the list of all servers, the keys and the links. The tool should put its files into one folder of its own, readable only by the user, and it should be able to delete them again with one command.

### Cited Findings

| Trace | What it gives away | What the tool should do |
|---|---|---|
| `output/config.json` (V1) | REALITY private key, VLESS Encryption key, user ID: **everything** | Create it with mode 0600 from the first byte. Better: send it to the server over standard input and keep no copy unless asked (topic 9: keeping it is an option for a rebuild) |
| Client link in the terminal (V1 prints it) | full access to the VPN | Show it once. On request a file with mode 0600. Never in a log. V1 already warns against online QR generators and link parsers (verified in `main.py`) |
| `starter_config/dev_inputs.json` (V1) | server address, decoy, NextDNS ID | Git ignores it and `output/` (verified in `.gitignore`). Tell the user not to put the folder into a cloud drive |
| `~/.ssh/config`, or `~/.ssh/jerry/config` | address, user name, alias | Own folder with mode 0700 (topic 14). One place to delete |
| `~/.ssh/known_hosts` | that you use this server. Debian and Ubuntu hash the names, other systems write them in clear (own knowledge for the others) | Own pin file per server (topic 14) |
| SSH key pair | the private key opens the server | One pair per server is possible and makes cleaning up a clean cut. Two servers with different keys cannot be linked by comparing them (topic 14) |
| Open SSH connection (control socket) | works without a key for as long as it is open | Close it at the end: `ssh -F ~/.ssh/jerry/config -O exit <alias>` |
| Shell history | arguments such as the server's address | Take the address from a question or a file, never a secret as an argument. Arguments are also visible to other users in the process list |
| Run log | address, user name, steps | 0600, no secrets (topics 15, 24) |
| State of the tool | list of servers, dates | 0600, no secrets (topic 17) |
| Chat, clipboard, screenshots, QR image | the link | One sentence: send it over a channel you trust, delete the message afterwards |

- V1 writes the file first and changes its mode afterwards: `write_text(…)`, then `chmod(0o600)`. On the first run the file has the default mode for a moment, and `output/` keeps the default mode (usually readable for all users of the machine). — `starter_config/main.py`, lines 16 to 21 (verified). On a laptop with one user that is a small matter. It costs nothing to do it right: create the folder with 0700 and open the file with mode 0600.
- Check: `stat -c '%a %n' output output/config.json` prints `700 output` and `600 output/config.json`. On macOS: `stat -f '%Lp %N' …`.
- On Windows the modes mean nothing. The user's own profile folder is private by default (own knowledge, topic 14).

### Inferences

- Whoever takes over the laptop has the servers too. No setting of the tool changes that. A screen lock and an encrypted disk do more than any file mode.

### Gaps

- What backup programs and cloud drives copy from these folders depends on the user's machine.

## 8. Giving a server up

### Takeaway

"Delete" in the panel is what counts. Stopping is not enough, and at a monthly contract cancelling is not the same as switching off. Wiping secrets first is not needed where every server gets new keys. It is worth a minute where the server lives on for days or weeks after the cancellation. The step that people forget is the client: an old link goes on calling an address that belongs to somebody else.

### Cited Findings

**What "delete" does**

| Provider | What it says about the disk | What outlives the server | A stopped server |
|---|---|---|---|
| Hetzner | own disk image per customer, removed after the deletion, usually within 48 hours, then wiped by a hardware method. Other customers cannot restore it — [technical measures][hz-tom] | snapshots. Backups go with the server. Addresses, unless "auto delete" is set — [FAQ][hz-faq] | "We will bill you for your servers until you delete them, independent of their state." — [FAQ][hz-bill] |
| DigitalOcean | "scrub on all destroys", since 31 December 2013. Before that a new server could show old data — [blog][do-scrub] | snapshots and volumes unless you tick them. "Destroying a Droplet does not destroy its automated backups" — [guide][do-destroy] | "still billable. To stop incurring charges on a Droplet, destroy it." — [source of its command line tool][doctl] |
| Vultr | no statement found | backups can stay ([title only][vultr-bak]) | billed until destroyed ([title only][vultr-stop]) |
| Akamai | all disks and backups are deleted, nothing is said about wiping. "By default, encryption is `enabled`" for the disk, but "Backups aren't encrypted" | volumes are detached and stay, reserved addresses stay and cost money — [API description][ln-api] | own knowledge: billed |
| OVHcloud VPS | "permanent and irrevocable deletion of all its data", but "A period of 30 days may be observed before the service is effectively deleted." No refund — [guide of 2025-12-16][ovh-del] | an Additional IP is a service of its own and is cancelled through the API only — [guide][ovh-ip] | a cancelled contract runs to the end of the paid period — [guide][ovh-cancel] |
| OVHcloud Public Cloud | – | deleting the whole project takes everything except Additional IPs, after up to 7 days — [guide][ovh-proj] | off or paused costs the same, "shelved" only the snapshot — [guide][ovh-susp] |
| Contabo | no statement found in the terms | – | terms of 1, 3, 6 or 12 months, four weeks' notice, renews by the same term — [terms][ct-terms], 5(1) |
| Scaleway | "All data stored on the Instance is permanently lost." | volumes "which remain billed". The address is deleted by default — [guide of 2026-12-03][scw-del] | off: only volume and address. Standby: full price — [FAQ][scw-faq] |
| AWS Lightsail | blocks are "zeroed or they contain cryptographically pseudorandom data" before the next customer gets them — [older copy of the EC2 manual, EBS][aws-ebs] | manual snapshots. The static address "is detached, but remains in your account" — [older copy of the FAQ][ls-faq] | own knowledge: billed |
| Google Cloud | page could not be read. Own knowledge: weeks to months until all copies are gone | snapshots, reserved addresses | own knowledge: disk and address |
| Oracle | not researched | | |

**Is wiping worth it?** Tested on an ext4 file system on a virtual disk in a file, with eight marked lines as the "private key" — lab-tested:

| Way | Lines left on the disk |
|---|---|
| `rm`, mounted with `discard` | 0 |
| `rm`, without `discard` | 8 |
| `rm`, without `discard`, then `fstrim` | 0 |
| `shred -u`, without `discard` | 0 |
| file replaced by a new version, with `discard` | 0 of the old version |
| file replaced by a new version, without `discard` | 8 of the old version |

- Ubuntu's cloud images mount the disk with `discard` (`/etc/fstab`, topics 4 and 21). So a plain `rm` is enough there, if the provider's virtual disk passes it on. Check: `lsblk -D` shows a value other than `0B` under `DISC-MAX`.
- `shred` itself warns that it "assumes the file system and hardware overwrite data in place" and that "backups and mirrors may contain unremovable copies". — `shred --help`, coreutils 9.4 (verified). On a provider's storage nobody can check that. `rm` plus `fstrim` tells the storage to forget the blocks and is quicker.
- Neither reaches a snapshot or a backup.

**When it is worth it**

| Situation | Wipe first? |
|---|---|
| Hourly billing, server gets deleted now | no. New servers get new keys, so the old ones open nothing |
| Monthly contract, the server runs until the end of the term | **yes.** Stop Xray, delete the keys, power off. Otherwise a server that nobody looks after stays online for weeks |
| OVHcloud VPS, up to 30 days until it is really gone | yes |
| The same keys were or will be used on another server | yes, and better: do not do that |
| The panel is locked, you cannot get in | not possible. Assume that the disk is out of your hands and make new keys |

**What an old disk is worth to a finder.** With new keys for every server: the addresses and login times of the admin, nothing else that opens a door. And no old traffic either:
- REALITY: the private key opens a small hidden part of each recorded handshake: client version, clock time, short ID. — [tls.go][realitytls], lines 241 to 264 (verified). The content is protected by keys that are made fresh for each connection. — [handshake_server_tls13.go][realityhs], lines 116 to 127 (verified)
- VLESS Encryption: the session key is made from fresh keys plus the fixed one. The fixed one alone is not enough. — [server.go][vlessenc], lines 244 to 266 (verified)

**What an old link does.** The address goes to the next customer. Tested: a client with the old link met a new owner of the address. — lab-tested
- The new owner sees the user's own address, the time and the decoy's name in clear text, again and again, for as long as the profile stays switched on.
- He does not see the user ID, the short ID or where the user wanted to go.
- The client does not connect: "bad certificate" or a timeout. So there is no danger that somebody takes over the tunnel without the keys.
- With the stolen keys of the old server **and** its old address, a new owner could play the old server (inference). That is why keys must never be reused.

**A DNS name** that still points to the address is worse: the next owner can get a valid certificate for it (own knowledge). Delete the record on the same day.

**Checklist**

*The tool, on the server (optional, see the table above).* Order matters: this takes the VPN down. Not over a connection that runs through this VPN (topic 7).
```sh
sudo systemctl disable --now xray
sudo find /usr/local/etc/xray -type f -delete
sudo swapoff -a && sudo rm -f /swapfile
sudo fstrim -a
sudo systemctl poweroff
```
Why `find` and not `rm -f …/config.json*`: topic 8 closes this folder to normal users (0750). Then the admin's shell cannot resolve the `*`, `sudo` gets the star as plain text, and `rm -f` deletes nothing without a word (the star: lab-tested, `rm -f`: its own help text). `find` also catches `config.new.json` and `config.json.bak`, which topic 8's upload creates. Both hold all keys.

Check before the last line: `sudo ls -A /usr/local/etc/xray/` prints nothing, and so does `sudo ss -Htln '( sport = :443 )'`. There is no undo. On a server that lives on, also remove the `/swapfile` line from `/etc/fstab`. Pitfall at Akamai: its watchdog "reboots it if it powers off unexpectedly" ([API description][ln-api], verified), so switch the server off in the panel instead of the last line.

*The tool, on the admin's machine* (`<tool> forget <alias>`, with one question before it deletes):
- close the shared connection: `ssh -F ~/.ssh/jerry/config -O exit <alias>`
- delete the entry in `~/.ssh/jerry/config` and the pin `~/.ssh/jerry/known_hosts.d/<alias>`. In an old-style file: `ssh-keygen -R '<address>'`, or `ssh-keygen -R '[<address>]:<port>'` for another port. That keeps a copy named `known_hosts.old`: delete it too (topic 14)
- delete the kept `config.json`, the saved link, QR image, state and run log of this server
- delete the key pair, only if it was made for this server alone. Ask first
- check: `ssh -F ~/.ssh/jerry/config -G <alias> | grep '^hostname'` prints the alias itself, no address
- print the list below

*A person, in the panel and elsewhere:*
1. Tell everybody who has a link: this server is gone, delete the profile.
2. Delete the server. Not "stop", not "power off".
3. Look at the lists for volumes, addresses, snapshots and backups, each on its own page, and delete what belongs to it. Easier: put the server into a project of its own when you order it. Then everything in that project can go.
4. Monthly contract: cancel in time, note the last day. Contabo wants four weeks.
5. Delete DNS names that point to the address.
6. Delete what was made only for this server: API token, SSH key in the panel, firewall, NextDNS profile (V1), Ubuntu Pro machine entry if you attached it (`sudo pro detach` before the deletion).
7. Look at the next bill. This is the only proof that nothing was left behind.

About ten minutes (own estimate).

### Inferences

- "Throwaway" is a security feature only if the keys are thrown away too. A tool that offers "keep my keys" gives up part of it.
- For monthly contracts the README should say it in one line: cancelling does not switch the server off.

### Gaps

- What really stays on the provider's storage cannot be checked from outside.

## 9. After a suspected takeover

### Takeaway

Do not repair, do not investigate. Delete the server, build a new one with new keys, send new links. This matches topics 9 and 11.

### Cited Findings

**Assume that this is known to the intruder**

| What | Why |
|---|---|
| REALITY private key, VLESS Encryption key, all user IDs and short IDs | in `config.json`. He can use the VPN, and with the server's address he can pretend to be the server |
| Who uses the VPN: addresses, times, destinations, **from the break-in on** | root sees live connections (section 1). For the time before, only what was logged: with this topic's settings nothing about users |
| Unencrypted traffic of the users since then, names of all sites | it passes through his hands |
| Your login address, user name and public SSH key | journal, `authorized_keys` |
| Your console password as a hash, and the `sudo` password if you typed it after the break-in | `/etc/shadow`; a changed login program can read what is typed |
| Whatever the provider's form passed on | cloud-init's copy, metadata address (topic 5) |
| NextDNS ID (V1), alert tokens if there are any | configuration files |

**What to replace, what not**

| Replace | Leave |
|---|---|
| the server: delete it, do not reinstall over a snapshot | your SSH key pair: the server only ever had the public half |
| all keys and IDs, all links | your laptop, if nothing else points to it |
| the console password, wherever else you use it | the password of the provider account, if it was never on the server and two-factor login is on |
| the pin of the host key: the new server has a new one | passwords of the users for HTTPS sites: they went through encrypted (inference) |
| the NextDNS profile, tokens, API keys that were on the server | |

- Exceptions for the SSH key: replace it when you used agent forwarding to this server (`ForwardAgent yes`), or when a private key was ever copied to it. Topic 14's config has forwarding off.
- Users should know that somebody may have seen which sites they visited since about `<date>`, and that pages without HTTPS and apps that ignored a certificate warning are not safe.
- Order: 1. Delete the server, or power it off in the panel when you cannot delete it at once. 2. New server, new keys. 3. New links to the people, over a channel that does not run through the old server. 4. Answer the provider's mail, if there was one. 5. Section 8's list.
- Do not copy anything from the old server, not even `config.json`. It is the one case in which "keep my keys" must be refused (topic 9).
- A snapshot for a later look keeps the intruder's programs, all keys and a bill. Skip it, unless the police or your provider asks for it.

### Inferences

- For somebody who runs one VPN box, finding out how it happened is of no use. The useful questions are: was the system up to date, was the link passed on, is the laptop clean?

### Gaps

- None that this topic can close.

## 10. Texts for the README and for the users

### Takeaway

Two short texts. The first is for the README and completes topic 24's "Security model and limits": it says who can see what. The second goes to the people who get a link. Both are only true for a release that writes the settings of section 2.

**README text** (280 words)

> ## What this server knows about you
>
> **By default the server does not write down who connects or which sites are visited.** Jerry keeps Xray's access log and the firewall's log off, and it adds no DNS service. The system log is deleted after 14 days. It holds the logins of the admin and the attempts of strangers on the SSH port.
>
> That is not the same as "nobody can see it":
>
> - **Whoever runs the server** can look at live connections at any time: your address, the servers that you reach, when and how much. Not the content of HTTPS pages. Use only a server of somebody you trust.
> - **The hosting provider** sees all connections of the server from both sides, can read its disk and memory, and knows who pays for it. It keeps its own records. No setting changes that.
> - **The provider's DNS server** sees the names of the sites, without your address.
> - **The decoy site** sees the server's address each time somebody connects. Not yours.
> - **The sites that you visit** see the server's address.
> - **Jerry's author** sees nothing. The tool sends no reports.
>
> All users of a server share one address. If somebody sends spam or shares files, the complaint goes to the person who rents the server, and the server can be locked. Without a log nobody can say later who it was.
>
> **When you give the server up:** delete it in the provider's panel, stopping is not enough. Then delete the profile on every device. An old profile keeps calling an address that will belong to somebody else.
>
> Some providers forbid VPN servers. Read the terms before you order.

**Text to send with a link**

> This link is for you only. Please do not pass it on. The server does not write down which sites you visit, but I could see live connections, and so can the company that I rent it from. No file sharing, please: complaints come to me. When I tell you that the server is gone, delete the profile.

### Cited Findings

Each sentence and its proof:

| Sentence | Evidence |
|---|---|
| "does not write down who connects or which sites are visited" | lab-tested for Xray and ufw, section 1. Whole server: needs test L2 |
| "deleted after 14 days" | lab-tested by topic 20. Only true without rsyslog (topic 18). `wtmp` and package logs live longer: they hold the admin's logins and package names |
| "live connections" | lab-tested, section 1 |
| "The provider's DNS server sees the names" | topic 7, for a config without `dns` section and without `routeOnly` |
| "The decoy site sees the server's address each time" | verified in the source, section 3 |
| "The tool sends no reports" | topic 24's rule. Must be true for the release |
| "complaint goes to the person who rents the server" | verified, section 4 |
| "An old profile keeps calling" | lab-tested, section 8 |

**For V1 as it is today the first sentence would be wrong.** V1 sends all site names to NextDNS, and on errors they land in the journal. V1 does not touch the firewall or the journal either. V1's README says that names are resolved by "your own NextDNS profile" (line 166). It does not say what that means for the people who use the server. One line is missing until the `dns` section is gone: "NextDNS gets the names of all sites that your users visit, tied to your account."

### Inferences

- "No logs" as a slogan promises more than the server can keep. The sentence "by default the server does not write down …" plus the list of who can see it anyway is stronger, because every line can be checked.

### Gaps

- The text was not read by anybody who does not know the subject. Ten minutes with one future user are worth more than another source.

## For other topics

- **Topic 2 (firewall):** its notes say that only `medium` writes the addresses of VPN users. `low` can do it too, in bursts (section 1). Its row 4.10 says "nothing"; this topic says `ufw logging off`. No check in topics 9 and 17 looks at the log level, and topic 9's line `iptables_input` stays the same (lab-tested), so nothing else has to change.
- **Topic 8 (Xray):** "the journal holds no client addresses at the default level" is right for Xray's own lines. Two things are missing there: the site names from V1's `dns` section, and the kernel's lines from ufw.
- **Topic 7 (network):** port 25 at OVHcloud VPS is closed by default (OVHcloud's FAQ of 2026-05-06, found by topic 12). Topic 7 has a third party that says "open".
- **Topic 25** was finished before this file and leaves it out. What changes there:
  - F43 (4.10, ufw's log) says "nothing", because all notes until then called the shipped level right. With the test in section 1 it becomes `ufw logging off`, rec.
  - F11 and Q19 leave the number of days to this topic. Answer: 14 days, rec, with topic 20's file. Remove rsyslog on Ubuntu's standard image: yes.
  - Q10 and R19 (`dns` section): two more reasons to drop it. It adds a party that knows all site names, and it is the only thing that writes them to the disk.
  - Its table of test requests asks this topic about the BitTorrent rule. Answer: not wanted, and tested here (section 5).
- **Topics 17 and 24 (tool):** a test that the finished config has no `info`, `debug`, `show`, `xver`, access log or `dns` section. A command that forgets a server. Neutral user labels.
- **Topic 18** sends the choice of a decoy site that will exist for years to topic 13. It also asks here what happens when the decoy changes its TLS settings, and which phone app carries which Xray version. None of the three is in this topic's questions. Open.
- **Part B (Xray configuration):** `finalRules` entry for ports 25, 135 to 139 and 445 (section 5). One ID and one short ID per person.

## Not done / needs a live test

- **L1. ufw's log with real phones.** Server with `ufw logging low`, two phones on mobile data for a day. Count: `sudo journalctl -k --since -1d | grep 'UFW BLOCK' | grep -c 'DPT=443'`. Then `ufw logging off` and the same again: expect 0. Reboot, SSH and VPN still work.
- **L2. Search the whole server for a user.** Fresh server with the tool's settings. Use the VPN for an hour from an address that never used SSH. Then `sudo grep -rlaF -e '<client address>' -e '<a visited name>' /var /etc /root /home 2>/dev/null` and `sudo journalctl --no-pager | grep -cF -e '<client address>' -e '<a visited name>'`. Expect no file and 0.
- **L3. The three lines in the Xray drop-in.** `systemctl show xray -p LimitCORE -p MemoryMax -p MemorySwapMax`, then `cat /sys/fs/cgroup/system.slice/xray.service/memory.swap.max` gives `0`. The VPN works after a restart and a reboot.
- **L4. Teardown commands** on a server that is deleted afterwards: all five lines of section 8, with topic 8's folder rights, `lsblk -D` first. Note whether `fstrim` reports trimmed bytes.
- **L5. Phone apps with a dead link.** Remove one ID and restart Xray. Note what each app shows, whether it keeps trying in the background, and how long the others are cut off.
- **L6. Relay.** With a decoy behind a CDN and then with one that is not: the `curl --resolve` line of section 5 from another machine.
- Nothing here was run on Debian. The Xray results do not depend on the distribution (inference).

## Sources

Documents and pages, all read on 2026-12-22 unless "title only" stands in the text. Provider terms change: read them again before the README quotes them.

[doh]: https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/app/dns/nameserver_doh.go
[freedom]: https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/proxy/freedom/freedom.go
[btgo]: https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/common/protocol/bittorrent/bittorrent.go
[vlessenc]: https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/proxy/vless/encryption/server.go
[realitytls]: https://raw.githubusercontent.com/XTLS/REALITY/main/tls.go
[realityhs]: https://raw.githubusercontent.com/XTLS/REALITY/main/handshake_server_tls13.go
[realitydoc]: https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/transports/reality.md
[lt-peer]: https://raw.githubusercontent.com/arvidn/libtorrent/RC_2_0/src/torrent_peer.cpp
[cgroup]: https://raw.githubusercontent.com/torvalds/linux/v6.8/Documentation/admin-guide/cgroup-v2.rst
[hz-tom]: https://docs.hetzner.com/general/security-and-identify/technical-and-organizational-measures/
[hz-terms]: https://hetzner.com/legal/terms-and-conditions
[hz-lock]: https://docs.hetzner.com/robot/dedicated-server/troubleshooting/guideline-in-case-of-server-locking
[hz-bill]: https://docs.hetzner.com/cloud/billing/faq/
[hz-faq]: https://docs.hetzner.com/cloud/servers/faq
[hz-wg]: https://www.hetzner.com/blog/your-own-vpn-server-with-wireguard-what-are-the-benefits/
[hz-app]: https://docs.hetzner.com/cloud/apps/list/wireguard
[hz-tut]: https://raw.githubusercontent.com/hetzneronline/community-content/master/tutorials/install-and-configure-wireguard-vpn/01.en.md
[do-aup]: https://www.digitalocean.com/legal/acceptable-use-policy
[do-vpn]: https://digitalocean.com/solutions/vpn
[do-destroy]: https://docs.digitalocean.com/products/droplets/how-to/destroy/index.html.md
[do-scrub]: https://www.digitalocean.com/blog/transparency-regarding-data-security
[doctl]: https://raw.githubusercontent.com/digitalocean/doctl/main/commands/droplet_actions.go
[vultr-aup]: https://www.vultr.com/legal/use-policy/
[vultr-stop]: https://docs.vultr.com/support/platform/billing/are-stopped-instances-still-billed-on-vultr
[vultr-bak]: https://docs.vultr.com/support/products/storage/backups/how-can-i-destroy-my-instance-while-maintaining-its-backups
[ln-aup]: https://www.akamai.com/site/en/documents/corporate/acceptable-use-policy.pdf
[ln-wg]: https://raw.githubusercontent.com/linode/docs/develop/docs/marketplace-docs/guides/wireguard/index.md
[ln-api]: https://github.com/linode/linode-api-openapi
[ovh-us]: https://us.ovhcloud.com/legal/service-specific-terms/
[ovh-vps]: https://contract.eu.ovhapis.com/1.0/pdf/Conditions_Particulieres_VPS-fr.pdf
[ovh-tos]: https://raw.githubusercontent.com/OpenTermsArchive/contrib-versions/main/OVHcloud/Terms%20of%20Service.md
[ovh-dpa]: https://raw.githubusercontent.com/OpenTermsArchive/contrib-versions/main/OVHcloud/Data%20Processor%20Agreement.md
[ovh-del]: https://raw.githubusercontent.com/ovh/docs/develop/pages/account_and_service_management/managing_billing_payments_and_services/how_to_permanently_delete_services/guide.en-gb.md
[ovh-proj]: https://raw.githubusercontent.com/ovh/docs/develop/pages/public_cloud/public_cloud_cross_functional/delete_a_project/guide.en-gb.md
[ovh-ip]: https://raw.githubusercontent.com/ovh/docs/develop/pages/network/additional_ip/additional-IP-cancellation/guide.en-gb.md
[ovh-cancel]: https://raw.githubusercontent.com/ovh/docs/develop/pages/account_and_service_management/managing_billing_payments_and_services/how_to_cancel_services/guide.en-gb.md
[ovh-susp]: https://raw.githubusercontent.com/ovh/docs/develop/pages/public_cloud/compute/suspend_or_pause_an_instance/guide.en-gb.md
[ovh-faq]: https://raw.githubusercontent.com/ovh/docs/develop/pages/bare_metal_cloud/virtual_private_servers/vps-faq/guide.en-gb.md
[ct-terms]: https://contabo.com/en/legal/terms-and-conditions/
[ct-wg]: https://contabo.com/blog/wireguard-vps-the-definitive-guide-for-self-hosted-approach
[scw-img]: https://raw.githubusercontent.com/scaleway/docs-content/main/pages/instances/reference-content/images-and-instantapps.mdx
[scw-abuse]: https://raw.githubusercontent.com/scaleway/docs-content/main/pages/account/support/resolve-abuse.mdx
[scw-del]: https://raw.githubusercontent.com/scaleway/docs-content/main/pages/instances/how-to/delete-instance.mdx
[scw-faq]: https://raw.githubusercontent.com/scaleway/docs-content/main/pages/instances/faq.mdx
[aws-priv]: https://raw.githubusercontent.com/OpenTermsArchive/contrib-versions/main/Amazon%20Web%20Services/Privacy%20Policy.md
[aws-tos]: https://raw.githubusercontent.com/OpenTermsArchive/contrib-versions/main/Amazon%20Web%20Services/Terms%20of%20Service.md
[aws-ebs]: https://raw.githubusercontent.com/awsdocs/amazon-ec2-user-guide/master/doc_source/ebs-volumes.md
[ls-faq]: https://raw.githubusercontent.com/awsdocs/amazon-lightsail-developer-guide/master/doc_source/amazon-lightsail-frequently-asked-questions-faq.md
[gcp-tos]: https://raw.githubusercontent.com/OpenTermsArchive/contrib-versions/main/Google%20Cloud%20Platform/Terms%20of%20Service.md
[overview]: https://devtoolpicks.com/blog/vps-abuse-lock-rules-hetzner-digitalocean-vultr-ovh-linode
[nextdns]: https://nextdns.io/privacy
[ndforum]: https://discuss.privacyguides.net/t/nextdns-logging-is-opt-out-not-opt-in-as-stated-on-pgs-dns-resolvers-recommendations-page/17206
[doagent]: https://github.com/digitalocean/do-agent
[gdpr]: https://eur-lex.europa.eu/eli/reg/2016/679/oj
[eecc]: https://eur-lex.europa.eu/eli/dir/2018/1972/oj
[dpc]: https://dataprotection.ie/en/faqs/general/what-household-exemption
[tkg]: https://raw.githubusercontent.com/bundestag/gesetze/master/t/tkg_2021/index.md
[ttdsg]: https://raw.githubusercontent.com/bundestag/gesetze/master/t/ttdsg/index.md
[stpo]: https://raw.githubusercontent.com/bundestag/gesetze/master/s/stpo/index.md
[btag]: https://www.bundestag.de/dokumente/textarchiv/2026/kw51-de-ip-adressspeicherung-1245328
[ukipa]: https://www.legislation.gov.uk/ukpga/2016/25/section/87/data.htm
[us2703]: https://www.law.cornell.edu/uscode/18/2703.html

Local files read: the two Ubuntu image file systems, `starter_config/main.py`, `.gitignore`, Xray v26.11.9 source and the finished notes of the topics named in the text.
