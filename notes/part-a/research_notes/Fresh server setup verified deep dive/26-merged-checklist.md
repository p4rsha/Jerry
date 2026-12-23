# The merged checklist: all rows of topics 1 to 25 in one list

Status: finished, 2026-12-22. Notes 27 to 32 (the second lab round) are not included. Their results go on top, by test ID (see Index 2).

## Summary for the report

- **One list now.** The 25 notes hold 903 checklist rows. They became 238 rows to use, 15 round-1 items that live on inside another row, and 79 rows that are left out on purpose, each with a reason. Every row names its lines.
- **Round 1's 151 items:** 20 stay as they are, 67 stay with a correction, 15 are merged, 49 go. 178 items are new, 29 of them only to say "do not do this".
- **The core** for a throwaway VPN box has 146 rows. In 79 of them the tool generates nothing: they are checks, rules for the tool, or steps for a person. 80 more rows are "nice to have", 12 are about the project itself.

**What the author's two statements mean here**

- *The setup must not become a liability.* What a stranger can see from outside stays stock: no crypto file, no own SSH port, no hidden banner. Names, keys, the decoy and the dates differ on each server. The doors close before the long upgrade, and the secrets come last (N-111). Besides the provider, the setup trusts two sources: the distribution's package archive, and one Xray file whose hash stands in the tool. A stolen link can be taken back alone (N-074).
- *Set up once, then forgotten.* What heals itself goes in: daily updates that repair themselves, an automatic restart, a limit for everything that can fill the disk. What needs a reader goes out: all alerts, reports, scans and reviews of round 1. One thing does get old, because nobody updates Xray on the server. So each server gets an end date, six months after the setup (12.2, N-089).

**The biggest changes against round 1**

- cloud-init off, the automatic restart, the sandbox and the rollback timer are now a must (5.13, 2.7, 8.6, 3.8).
- fail2ban, the SSH crypto file, alerts, heartbeat, snapshots, Lynis and the monthly review are out.
- New musts: two small files that keep the updates alive (N-056, N-057), one line for 26.04's boot image (N-052), a firewall check that reads the kernel (N-047), a hard time limit around each `ssh` (N-113), no `dns` section in Xray (N-076).

**Where this list differs from note 25.** Notes 10, 12 and 13 came later. Because of them ufw writes no log (K1), the journal keeps 14 days (K2), and Apport is only optional (K3). Two points stay open: HTTPS for the package servers (K10), and whether the host key must be compared after a login with a key (K11).

**Not proven yet.** Nobody has run the whole order in one go. 85 rows wait for a test of the second lab round. Nothing ran on Debian (173 rows) or at a real provider.

**The author decides** 24 questions, spread over 41 rows. Each has a default, so the list works as it stands. First: Q3 (way back after a lockout), Q9 (copy of the keys), Q10 (`dns` section), Q11 (dates), Q7 (who downloads Xray), Q1 (`-updates`).

## Corrections to round 1

This topic only merges. These are the corrections that change a rating, a position or a command. The other changes stand behind "Changed:" in the tables. R, F, S and Q are numbers of note 25, K are the conflicts at the end of this file.

- Round 1 (00-checklist.md, item 0.2) said: log in through the web console once | Correct: on most images no account has a password, so that login fails. Find "Rescue" and "Rebuild" instead | Source: 12:41
- Round 1 (00-checklist.md, item 1.3) said: bring the first key with `ssh-copy-id` or the panel | Correct: put it into the order. Later most panels need a rebuild for it | Source: 12:44
- Round 1 (00-checklist.md, item 2.1) said: full upgrade in phase 2, before SSH and the firewall, and without `-y` | Correct: step 9, after access, a small apt run, the firewall and the files that it needs. Without `-y` it aborts | Source: R8, 03:61, 15:48
- Round 1 (00-checklist.md, item 2.2) said: `--no-install-recommends`, and comfort tools | Correct: only for single packages, never for the full upgrade. No comfort tools | Source: F1, 04:78
- Round 1 (03-patching-vulns.md, item 4; 00-checklist.md, item 2.3) said: `APT::Periodic::Unattended-Upgrade "1"` | Correct: `"always"` for both values | Source: R11, S7
- Round 1 (00-checklist.md, item 2.4) said: must, security only by default | Correct: rec, with `-updates` | Source: R11, F3, Q1
- Round 1 (00-checklist.md, item 2.5) said: rec | Correct: must. One edited packaged file can block its updates for ever | Source: 03:64, 18:59, 25:73
- Round 1 (00-checklist.md, item 2.7) said: rec, at a fixed time | Correct: must, at `now`, written as the very last file | Source: F5, F36
- Round 1 (00-checklist.md, item 2.9) said: must, automatic on Ubuntu | Correct: rec. Minimal images and Debian do not have it | Source: F7
- Round 1 (00-checklist.md, item 3.1) said: must | Correct: rec, a second layer behind 5.13 | Source: R4
- Round 1 (00-checklist.md, item 3.7) said: a person tests a fresh login and the console, must | Correct: two rows. The tool tests the fresh login (must), the console password is optional | Source: R5, Q3
- Round 1 (00-checklist.md, item 3.8) said: rec, `systemd-run --on-active=5min` | Correct: must for the sshd and the firewall step, with `--on-boot=` and a script file | Source: R6
- Round 1 (00-checklist.md, item 3.9) said: `MaxAuthTries 3`, `LoginGraceTime 30`, `LogLevel VERBOSE` | Correct: leave all three as shipped | Source: F32, F38, K28
- Round 1 (00-checklist.md, item 3.11) said: `systemctl reload ssh` | Correct: `systemctl try-reload-or-restart ssh`, it also works while sshd sleeps behind its socket | Source: 20:66, 01:78
- Round 1 (00-checklist.md, item 3.13) said: rec, needed on OpenSSH 9.x | Correct: off | Source: R1, K9
- Round 1 (00-checklist.md, item 3.19) said: rec | Correct: must, as a rule for the tool | Source: F42
- Round 1 (02-firewall-bruteforce.md, F10; 00-checklist.md, item 4.8) said: `ufw status` shows that the firewall works | Correct: read the kernel's rules | Source: R7
- Round 1 (00-checklist.md, item 4.10) said: `ufw logging low` | Correct: `ufw logging off`. `low` can write addresses of VPN users | Source: 13:42-43, K1
- Round 1 (00-checklist.md, item 4.12) said: rec | Correct: opt, and never a stateless one | Source: 12:24-25, K7
- Round 1 (00-checklist.md, items 4.14 to 4.20) said: a tool against password guessing, rec | Correct: none. With keys only there is nothing to guess | Source: R2, K8
- Round 1 (00-checklist.md, item 4.21) said: opt | Correct: rec, with `reject` | Source: R3
- Round 1 (00-checklist.md, item 5.1) said: 1 to 2 GiB of swap, after the upgrade | Correct: 1 GB when `MemTotal` is below 2 GiB, and before the upgrade, which needs it most | Source: F30, R8
- Round 1 (00-checklist.md, item 5.10) said: must, 300 MB | Correct: rec, 200 MB and 14 days. The days need `MaxFileSec=1day` | Source: 13:66, 20:68, K2
- Round 1 (00-checklist.md, item 5.11) said: look at apt's cache, `/var/crash` and `/tmp` | Correct: the files that grow are `btmp` on 24.04 and rsyslog's second copy | Source: F12
- Round 1 (00-checklist.md, item 5.13) said: rec, after the setup | Correct: must, directly after the first boot | Source: R4
- Round 1 (00-checklist.md, item 6.1) said: BBR with `fq` and a modules file | Correct: one sysctl line | Source: R12
- Round 1 (00-checklist.md, item 6.3) said: a modules file and a sysctl line | Correct: one line in `/etc/modprobe.d/`, only up to 1 GB of memory | Source: F14
- Round 1 (00-checklist.md, item 6.8) said: keep, fix or disable IPv6 | Correct: never disable it | Source: F40
- Round 1 (00-checklist.md, items 7.2, 7.3) said: rec, files for the whole server | Correct: opt, one line for Xray and one command for Apport | Source: 10:58, 13:68-69, K3, K12
- Round 1 (00-checklist.md, item 8.2) said: store the hash of the installer | Correct: store the hash of the Xray zip | Source: 08:55-56, 24:61
- Round 1 (00-checklist.md, item 8.3) said: install with the official script | Correct: own steps, after test E1 | Source: R9
- Round 1 (00-checklist.md, item 8.5) said: a restart drop-in with start limits and `OnFailure=` | Correct: no limit, `Restart=always`, no message | Source: F21, F45
- Round 1 (00-checklist.md, item 8.6) said: rec | Correct: must | Source: F23
- Round 1 (00-checklist.md, item 8.10) said: rec, `warning` is enough | Correct: must. Also never `info`, `debug`, `show`, `xver`, and no `dns` section | Source: 13:44, 13:70, 13:77, K13
- Round 1 (00-checklist.md, items 9.1, 9.3, 9.4) said: must | Correct: left out. Nobody reads them after a year | Source: R19
- Round 1 (00-checklist.md, item 9.20) said: rec, daily | Correct: must at the end of the setup, then a line of the status command | Source: 09:75, 09:93-94
- Round 1 (00-checklist.md, item 9.24) said: opt, with a watchdog | Correct: `kernel.panic = 10` is rec, the watchdog is left out | Source: R13, 06:86
- Round 1 (00-checklist.md, items 10.1, 10.2) said: snapshots rec, a backup of `/etc` must | Correct: no snapshots, and one file on the laptop only on request | Source: F27, F48, R19, Q9
- Round 1 (00-checklist.md, item 11.1) said: one reboot test | Correct: two restarts, one before the secrets and one at the end | Source: R8, Q15
- Round 1 (00-checklist.md, items 12.1, 12.8) said: reviews every month, quarter and half year | Correct: left out. The rebuild replaces them | Source: 09:87, 09:91, 18:73
- Round 1 (00-checklist.md, item 12.2) said: rebuild before the end of support | Correct: six months after the setup, because Xray ages first | Source: 24:64, Q11
- Round 1 (00-checklist.md, items 9.18, 12.5) said: weekly check, a person approves, must | Correct: nobody updates Xray on the server, the answer is a new server | Source: R10
- Round 1 (00-checklist.md, items 12.3, 12.9) said: rec, `unattended-upgrade -v`, and a check after a release upgrade | Correct: opt, `full-upgrade`. No release upgrade, build a new server | Source: F46, F47

Confirmed and kept as they are: 0.1, 0.4, 1.6, 3.2, 3.4, 3.5, 4.3, 4.4, 4.5, 4.6, 4.7, 4.11, 5.7, 6.2, 7.1, 8.1, 8.4, 8.12, 12.6, 12.7.

## Checklist rows

This is only the guide. The rows stand in the tables below.

**Order of the tables:** P (before the first login), 1 to 14 (the run, in the order that note 25 rules on, 25:231-245), S (the status check that you run later), L (later, for a person), T (teardown), R (rules for the tool that hold in every step), X (the project itself). Then the merged items, the items that are left out, the counts, three indexes and the conflicts. Inside a step run the rows from top to bottom.

| Column | Meaning |
|---|---|
| ID | Round-1 numbers stay. `a` and `b`: one item became two. `N-…`: new item |
| Rating | must, rec, opt. A condition behind it means: only there |
| When | `once`: a file or a setting that then works by itself, or a single action. `ongoing`: again at each run, each call, each change, or when needed |
| Who | `built-in`: a package or a config file does the work once it is set up. `script`: it needs a command of the tool. `human`: a person decides or watches |
| The tool generates | A file, a value, a command, a text, or nothing |
| Evidence | The best that any note has for Ubuntu. "lab both" = 24.04 and 26.04. "lab (namespace)" = in network namespaces, not on a booted server. "own" = own knowledge |
| Debian | (v) from documents or package sources, (3p) from a third party, (o) own knowledge, (t) needs a test on a real server. `n/a`: not about the server's system. –: does not exist there. **Nothing was run on Debian** |
| Profile | `core`: needed on a throwaway VPN box. `ext`: nice to have. –: the project itself |
| Sources | `NN:line` = line of note NN. † = overruled by note 25, section 1.6 or its rulings: do not copy that line |
| Remark | "How:" points to the commands. R, F, S = rulings and own checks of note 25. "Author decides" gives the question and the default. "Test pending" names tests of note 25's plan, "Extra test" those that notes 10, 12 and 13 ask for |

**How the profile was set.** Core is every must (except 9.5 and N-137, whose condition never occurs in the core), every row that note 17 (17:685-697) or note 24 (24:583-698) calls needed, and every row that the default of a question switches on. Also the decoy, which the tool must ask for anyway, and the clean-up, which is a step of the ruled order.

**The left-out items.** `leave out`: no gain on this box, or somebody else does it already. Note 25 writes `opt … nothing` for the same thing (25:70). `never`: it does harm. `option, off`: may be offered, but not switched on.

**How ratings were set.** By evidence and by the two statements, not by the number of notes. Where notes disagree, the ruling of note 25 decides. Where a later note is stronger, or where no ruling exists, the conflict list says so.

## Step 0. Before the tool runs: what the person does at the provider

About fifteen minutes. The short version for the person is the table at 12:621-636. Its last line is not a row here: run the tool right after the order, in one go, and if anything looks odd, rebuild and start again (12:634).

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.1 | Two-factor login on the provider account, and on the mail account behind it | must | once | human | nothing | verified | n/a | core | 01:55, 11:55, 12:40 | Kept. The mail account is new (12:627). Whoever is in the panel is root. Nothing on the server stops that. |
| N-001 | Choose a provider whose terms allow a VPN | must | once | human | text: one sentence in the README | verified | n/a | core | 13:83 | OVHcloud US forbids it in writing. |
| N-002 | Order the right server: KVM, 1 GB of memory or more, a public IPv4 address, the plain image without "apps" | must | once | human | nothing | verified | n/a | core | 12:55 | App images bring services and open ports that nobody looks after. 512 MB: only with 24.04, see 0.5 (Q12). **Test pending:** A1. |
| 0.5 | Pick a release with years left: 26.04 or 24.04 | must | once | human | value: the release | verified | 13: LTS to 2030-06-30. 12: LTS only, to 2028-06-30 (v) | core | 01:59, 11:59, 19:73 | Changed: Debian 12 has only long-term support since July 2026: no new server on it. **Author decides (Q16):** 24.04 and 26.04 now, Debian 13 after a test on a real server. **Author decides (Q12):** 26.04 only from 1 GB, 512 MB only with 24.04, always with swap. **Test pending:** A1. |
| N-003 | Know the traffic quota and what happens above it. Set a billing alert if there is one | rec | once | human | nothing | verified | n/a | ext | 12:64, 13:84 | Some providers bill without a cap. Lightsail counts both directions. Note 13 rates it opt (K23). |
| 0.3 | One ed25519 key for this purpose, with a passphrase, held by an agent: `ssh-keygen -t ed25519 -a 100` | must | once | script | file: key pair on the laptop | verified | n/a | core | 01:57, 11:56, 14:51 | Changed: passphrase and agent are part of the must. Stealers take key files, and this key equals root. How: note 14, section 6. |
| 0.4 | A second, offline key in `authorized_keys`. Test it without the alias | rec | once | human | value: a second public key line | own | n/a | ext | 01:58, 14:52 | Kept. Through the alias the normal key is tried too, so that test proves nothing. **Author decides (Q24):** ask once, "none" is a valid answer. |
| 1.3 | Paste the public key into the order form. No field: web console. Last way: the first password through `SSH_ASKPASS` | must | once | human, script | value: the public key line. Without a key field: an askpass helper, deleted afterwards | verified | same: root's key there only prints a message (v) | core | 01:62, 12:44, 14:54 | Changed: the key belongs into the order, not into a later `ssh-copy-id`. Later most panels need a rebuild for it. How: 14:461-505. **Test pending:** B8. |
| N-004 | Never type a root password of your own making. A key, or 20 random characters from a password manager | must | once | human | nothing | verified | n/a | core | 12:63 | Guessing starts within minutes (12, section 8). |
| N-005 | No password, key or token in the provider's user data | must | once | human | nothing | verified | n/a | core | 07:68 | It stays readable at the metadata address for the life of the server. |
| N-006 | "Born ready": a small user-data file from the tool with the admin user, the key and the closed logins | opt | once | script, human | file: user data | lab both, not at a provider | same keys (o) | ext | 05:69, 12:65 | Closes the time between first boot and first login. A mistake in it means a new server. How: 05:441-490. |
| N-007 | Bring an own host key by user data. Use it for the first contact only, then make a new key on the server | opt | once | script, human | file: user data (`ssh_keys`), and the `known_hosts` line | lab both, not at a provider | same (o) | ext | 01:96, 05:70, 14:70 | First contact without a person. The private key passes through the provider. How: 05:465-485, the last line as in F35. **Test pending:** B8. |
| N-008 | Open TCP 443 in the panel where something is in front of the server | must | once | human | text with the provider's name for it | verified | n/a | core | 12:56 | Only at Lightsail, Oracle, Google, Azure, and at Akamai with its firewall template. Elsewhere leave the panel's firewall alone. **Extra test:** T12-5. |
| N-009 | Attach a static address before the client link is made | must | once | human | nothing | verified (Google: own) | n/a | core | 12:67 | Only at Lightsail and Google. There a stop and start changes the address. |
| 4.12 | The provider's firewall as a second layer | opt | once | human | nothing | verified | n/a | ext | 02:86, 12:51, 25:88 | Changed: rec → opt. One more thing to get wrong. Never use a stateless one (OVHcloud, Scaleway's default). The rules on the server stay complete either way. |
| 0.2 | Find "Rescue" and "Rebuild" in the panel: the way back when SSH is broken | must | once | human | nothing | verified | n/a | core | 01:56, 12:41 | Changed: no trial login on the console. On most images no account has a password, so it fails. Console password: see 3.7b. |
| N-010 | Nothing else of value on this box: no other keys, tokens, backups or logs | must | once | human | nothing | own | n/a | core | 11:58 | Decides how much a break-in costs. |

## Step 1. Laptop, host key, read-only look at the server

Nothing is changed on the server in this step. The read-only look runs over the first login of step 2. Everything here can stop the run without any loss.

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| N-011 | Probe the laptop: which `ssh`, `ssh -V`, shared connections yes or no | must | ongoing: each run | script | nothing (check) | verified | n/a | core | 14:57 | Native Windows accepts the options for sharing and fails later. **Author decides (Q23):** WSL 2 first, native Windows after a test on a real machine. |
| N-012 | Check the key agent before a run: `ssh-add -l`, then `ssh-add -T <key>.pub` | must | ongoing: each run | script | nothing (command) | lab (client) | n/a | core | 14:63 | Unlocking and approval then happen at the start, not in the middle. |
| N-013 | Collect every answer before the first change, the life span first. An empty answer or a closed terminal means stop | must | once | script | value: all answers | verified | n/a | core | 16:98, 17:72 | List of inputs: 17:535-584. Overruled in it: NextDNS (R19), IPv6 off (F40), restart at night (F36). |
| N-014 | Keep the decisions in a file on the laptop, without secrets | rec | once | script | file on the laptop | verified | n/a | ext | 17:70 | The one state that the server cannot tell you. It makes a rebuild one command. |
| 3.6 | Own SSH client file, always called with `ssh -F`: `HostKeyAlias`, `IdentitiesOnly yes`, `ForwardAgent no`, shared connection, `ConnectTimeout 15`, `ServerAliveInterval 15`, `ServerAliveCountMax 3` | must | once | script | file on the laptop: `~/.ssh/jerry/config`, folder 0700 | lab both | n/a | core | 01:73, 14:55, 14:58, 14:60, 14:61, 23:92, 24:680 | Changed: own file instead of lines in `~/.ssh/config`, keep-alive 15 s instead of 30 s, sharing on. The folder must exist first, or ssh ends with 255. No `Control*` lines on native Windows. How: 14:298-331. Keep-alive: K21. **Test pending:** B8. |
| N-015 | `Include ~/.ssh/jerry/config` as the first line of the person's own file | opt | once | script | one line in `~/.ssh/config`, after asking | lab (client) | n/a | ext | 14:59 | For the person, VS Code and `scp`. At the end of the file it can be ignored without a message. How: 14:332-356. |
| N-016 | Optional jump host or proxy, with its own time limits | opt | once | script | fields in the server description | verified | n/a | ext | 14:71 | How: 14:786-812. |
| 1.2 | Compare the host key with the provider's console, then pin it (`StrictHostKeyChecking yes`) | must | once | human, script | file on the laptop: `~/.ssh/jerry/known_hosts.d/<alias>` | lab both | same (v) | core | 01:61, 11:57, 12:43, 14:53, 15:47, 16:67, 22:63, 23:61 | Changed: the tool pins the key in its own file, one per server. Only the serial console shows the fingerprints, the screen does not (12:22). Never replace a pin because of an error message. After a login with a key: K11. How: 14:404-408. |
| N-017 | Refuse containers: `systemd-detect-virt --container` prints `none` | must | once | script | nothing (check) | lab both, on virtual machines only | same (o) | core | 12:58 |  |
| 1.4 | Read-only inventory: release, kernel, memory, disk, locks, listeners, rules, users, network facts, missing tools, image serial | must | once | script | nothing (one read-only script, last line `preflight=done`) | lab both | no `nft`, no `ufw`, socket off (v) | core | 01:63, 07:50, 12:45, 16:68, 17:57, 19:75, 21:135, 21:301, 22:64, 23:62 | Changed: three answers per check: good, bad, could not find out. The third never starts a change. Refuse what is unknown. How: 16:735-764, network facts in 07 section 10. Must run on minimal images, which lack many tools. Ask for locks, ports and rules once more after step 3 (K20). **Test pending:** D1. |
| N-018 | Look for everything that beats `00-hardening.conf`: `Match` and `AllowUsers` lines, files that sort earlier, a missing `Include`, options on the command line of the running sshd | must | ongoing: each run | script | nothing (check) | lab both | same (o) | core | 01:64, 12:62 | EC2 Instance Connect adds options that `sshd -T` does not show. Again after every openssh upgrade. |
| N-019 | Look for other sources of keys and sudo rights: `authorized_keys2`, `AuthorizedKeysCommand`, `TrustedUserCAKeys`, `/etc/sudoers-rs` (26.04) | rec | ongoing: each run | script | nothing (check) | verified | no `sudoers-rs` (v) | ext | 01:93, 01:94 |  |
| 4.1 | Stop when the image has own firewall rules, `iptables-persistent`, `firewalld` or an active `nftables.service` | must | once | script | nothing (check: `iptables-save`, `nft list ruleset`) | lab both | same commands, `nft` may be missing (v) | core | 02:75, 12:50, 12:59, 16:80, 19:99, 21:185, 23:86 | Changed: stop, do not only report. On top of `iptables-persistent` ufw says "active" and does nothing until the reboot. Known: Oracle, Vultr. **Extra test:** T12-3, T12-4. |
| 8.1 | TCP 443 is free: `ss -H -ltn 'sport = :443'` prints nothing | must | once | script | nothing (check) | lab both | same (o) | core | 08:54, 16:87 | Kept. A taken port means that the server is not new: stop and name the program. |
| 1.5 | A kernel metapackage is installed and nothing is on hold: `dpkg-query -W linux-image-virtual`, `apt-mark showhold` | must | once | script | nothing (check) | verified | `linux-image-cloud-amd64` or `linux-image-amd64` (v, 3p) | core | 03:59, 12:46, 19:76, 21:137 | Changed: accept any `linux-image-*` without a version number, the large clouds have own names. |
| 1.6 | The apt sources contain the security archive and never `-proposed` | must | once | script | nothing (check) | verified | suite `<codename>-security`, the address may be `mirror+file:` (v, 3p) | core | 03:60, 19:77, 21:139 | Kept. |
| 7.10 | No third-party apt source in the image, and the tool adds none | must | once | script | nothing (check) | verified | same (v) | core | 10:62, 16:86, 18:85, 19:117 | Changed: moved into the first look. Automatic updates ignore such a source, so it gets old in silence. |
| N-020 | Apt's trust switches are untouched | rec | once | script | nothing (two read-only commands) | lab both | same settings (o) | ext | 10:49 | Any output: stop and show the line. How: 10:475-478. **Extra test:** T10-5. |
| N-021 | No packaged config file was changed: `dpkg-query` conffile sums through `md5sum -c` | rec | once | script | nothing (check) | lab both | same (o) | ext | 18:84 | Finds edits by the provider. An edited file can block a later security update. |
| N-022 | At least 3 GB free on `/`, and the disk has its full size: `df -Pm / /boot`, `growpart --dry-run <disk> <number>` | must | once | script | nothing (check) | lab both | same (o) | core | 04:74 | `NOCHANGE` with exit code 1 is the good answer. |
| N-023 | Before a feature that needs a kernel module: `modinfo <module>` | rec | once | script | nothing (check) | lab both | more important there: the cloud kernel has fewer drivers (v) | ext | 21:289 |  |
| 6.8 | IPv6: keep what the provider delivers. Never switch it off | must | once | script | nothing | verified | same (o) | core | 07:58, 25:105 | Changed: not even when a test from outside fails. Projects cut off servers in this way. Ruling F40. **Test pending:** C3. |
| N-024 | The network interface is `configured`: `networkctl list --no-legend` | rec | once | script | nothing (check) | lab both | same (o) | ext | 07:63 | `configuring` makes each boot wait two minutes. Report it, repair nothing. |
| N-025 | Is the server behind NAT? Compare the third field of `$SSH_CONNECTION` with the address you dialled | rec | once | script | nothing (check) | own | same (o) | ext | 07:69 | If they differ, use the dialled address in client links. Never bind Xray to one address. |
| N-026 | The SSH session of the tool does not run through this server's own VPN | must | ongoing: each run | script | nothing (check) | lab (namespace) | same (o) | core | 07:67 | Otherwise a restart of Xray cuts the step in the middle. |
| N-027 | Name the provider from `/sys/class/dmi/id` and print its hint | rec | once | script | text | verified | same (o) | ext | 12:61 | Only for texts, never for decisions. Table: 12:660-676. |
| N-028 | Test the way to 443 from the laptop before Xray exists: "refused" means open, a timeout means that something is in front | must | once | script | nothing (TCP connect from the laptop) | lab both | n/a | core | 07:52, 12:57, 16:82 | A message to the person, not a reason to stop. **Extra test:** T12-5. |
| N-029 | Say what will be replaced and that there is no undo. The person types the server's address | must | once | human | text | verified | n/a | core | 16:97 | "No" must leave the server untouched. |

## Step 2. Log in

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.1 | First login: root or a user with sudo, by key or by password. Find a forced password change with `true` before the first real command | must | once | human, script | nothing (command `true`) | lab both | user `debian`, `admin` on EC2, often `root` (v) | core | 01:60, 01:66, 12:42, 19:74, 21:133, 22:62, 23:60 | Changed: four forms (12 section 1). Changing root's password is only needed where one was sent or shown. On an untouched cloud image root cannot log in at all. A forced change blocks every command, also with a key. **Extra test:** T12-1, T12-2. |
| N-030 | Open the shared connection first and prove it: `ssh -G` shows `controlpath`, `ssh -O check` finds the master. Few logins at a time. End with `ssh -O stop` | must | ongoing: each run | script | nothing (commands) | lab both | n/a | core | 14:64, 14:65, 22:113, 23:84, 23:94 | Tests of sshd use `ControlPath=none`. `MaxStartups` dropped 1 of 20 parallel logins. |
| N-031 | A lock on the server while the tool works: `mkdir` under `/run`, with name and start time | rec | once | script | folder under `/run` | verified | same (o) | ext | 16:100 | A reboot clears it. |
| N-032 | One state file: versions, dates, hashes, last finished step | rec | once | script | file `/root/<tool>-state`, 0600, no secrets | inference | same (o) | ext | 16:99, 17:71, 24:74, 25:135 | Written first with "not finished". No check may rely on it, it is for people and for the removal. Ruling F28. |

## Step 3. Wait for cloud-init, then switch it off

The whole step with its exit codes: 05:216-249.

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| N-033 | Is cloud-init there? Then wait for the end of the first boot: `timeout 600 cloud-init status --wait --long` | must, where it is present | once | script | nothing (command) | lab both | 12: only exit codes 0 and 1 (v) | core | 05:56, 05:57, 22:65, 23:63 | 0 and 2: go on. 1: show the errors. 124: stop here. 127: not installed, skip the step. |
| 3.1 | cloud-init settings: no password login, keep the host keys, keep the host name | rec | once | built-in | file `/etc/cloud/cloud.cfg.d/99-local.cfg` | lab both | same path and keys (v) | core | 01:67, 05:59, 21:157, 22:70, 25:78 | Changed: must → rec. Second layer, only for the day when somebody deletes the file of 5.13. The first line is `#cloud-config`. Broken YAML makes cloud-init ignore the whole file. Ruling R4. **Author decides (Q13):** in the core, it is one file. **Test pending:** B4. |
| 5.13 | Switch cloud-init off, directly after the first boot has ended | must, where it is present | once | built-in | file `/etc/cloud/cloud-init.disabled` | lab 24.04 with a real boot, 26.04 in part | same marker file (v) | core | 05:58, 11:61, 21:229, 22:86, 24:60, 25:100 | Changed: rec → must, and from the end to the start. A new instance ID can bring back root's password and the default user. The panel's password reset and key injection then stop working too. Do not disable the units by name. Ruling R4. **Test pending:** B4, C4. **Extra test:** T12-6. |
| 3.14 | Host keys: make new ones only when they are older than the server or shared, or when there is no cloud-init | rec, copied images only | once | script | nothing; new host keys when they are shared | verified | 12: delete an unused DSA key (v) | core | 01:83, 05:73, 19:94, 21:175 | Changed: only for copied images. Then `sshd -t && systemctl try-reload-or-restart ssh`, and pin the new key. Needed for copied images says note 24, note 17 leaves it out (K24). Ruling F35. |

## Step 4. Admin user, sudo rule, key, fresh login

Rule of this step: the admin works before root is closed (01:900).

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| 3.2 | `sudo` is there | must | once | script | nothing on cloud images; installs `sudo` where it is missing | lab 26.04; verified in all images | classic sudo; missing on some ISO installs (v) | core | 01:68, 19:86, 21:159, 23:68 | Kept. 26.04 has sudo-rs. Both kinds accept the rule of 3.4. |
| 3.3 | An own admin user. First check that the name is free as a user *and* as a group | must | once | script | command: `useradd -m -s /bin/bash -U -G sudo <admin>` | lab both | same; on 12 also `chmod 700` on the home folder (v) | core | 01:69, 05:68, 12:47, 19:87, 21:161, 21:283, 22:71, 23:69 | Changed: name check added, and no console password by default (3.7b). `admin` is taken as a group on Ubuntu. Ask for the name, suggest a neutral one. How: 01:529. **Author decides (Q18):** own user, not the image's `ubuntu`. |
| N-034 | Never `passwd -d`. The password stays locked: `passwd -S <admin>` shows `L` | must | once | script | nothing (rule and check) | verified | same (o) | core | 16:101 | An empty password lets everybody in on the console. |
| N-035 | The admin's password never expires | must | once | script | command: `chage -M 99999 <admin>` | lab both | same (o) | core | 01:70 | A maximum age locks the tool out on that day, also with a key. |
| 3.4 | Sudo rule with `NOPASSWD: ALL`, checked with `visudo -cf` before it is moved into place | must | once | script | file `/etc/sudoers.d/90-<admin>`, 0440 | lab both | same (v) | core | 01:71, 21:163, 22:72, 23:70, 23:71 | Kept. One plain line, no dot in the file name. A broken file is skipped, `sudo` then complains on stderr at every call. How: 01:487-497. |
| 3.5 | The admin's keys: main key, and the backup key if there is one | must | once | script | file `~/.ssh/authorized_keys` (0700 / 0600) | lab both | same (v) | core | 01:72, 22:73, 23:72 | Kept. How: 01:726-737. |
| 3.7a | Fresh login as the admin with `ControlPath=none`, `BatchMode=yes`, then `sudo -n true`. Gate before every step that closes a way in | must | ongoing: each run | script | nothing (command) | lab both | same (v) | core | 01:74, 14:56, 15:49, 16:73, 17:59, 21:165, 22:74, 23:73, 25:79 | Changed: split. The tool does it, not the person, and again after every change to sshd, keys or firewall. Needs an own hard time limit: a banned client hung for 431 s. Test the exit code, the texts differ. Ruling R5. |

## Step 5. Close SSH: rollback, `00-hardening.conf`, fresh login, cancel

Order inside the step: arm the rollback, write and test the file, reload, fresh login (3.7a), refused logins, cancel the rollback, then lock root.

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| 3.8 | Arm a rollback with a fixed point in time before the change. Cancel it only after a fresh login. One that has fired is a failed run | must for this step and for the firewall | once | script | file `/root/<tool>-rollback.sh`, and a timer with `systemd-run --on-boot=` | lab both, systemd 252 to 259 | same; on 12 only with a script file (v, t) | core | 01:75, 01:79, 02:101, 15:50†, 16:74, 17:61, 19:88, 20:65, 20:86, 22:75, 22:112, 23:74, 25:81 | Changed: rec → must for two steps, and a new form. `--on-active=` starts again at every `daemon-reload`. The script must also work while sshd is down. How: 25:211-216, repair lines 20:855-866. Ruling R6. **Test pending:** B1, B2, B3. |
| 3.9 | sshd locks: keys only, no root login, no keyboard-interactive, `AllowUsers <admin>`, no forwarding | must | once | built-in | file `/etc/ssh/sshd_config.d/00-hardening.conf` | lab both | same, every keyword is known (v, t) | core | 01:76, 11:43, 16:75, 19:89, 21:167, 22:76, 23:75, 24:57 | Changed: without `DebianBanner no`. `MaxAuthTries` and `LoginGraceTime` stay as shipped: no gain, but a stranger can measure them. `LogLevel` stays too (K28). A drop-in, never the whole file, never a `99-` name. Values: 01:111-128, without 01:118-119. Ruling R1, F32, F38. **Author decides (Q5):** the locks and the `PerSource` pair, nothing else. **Test pending:** B2. |
| N-036 | `PerSourceMaxStartups 5` and `PerSourceNetBlockSize 32:64` | opt | once | built-in | two lines in `00-hardening.conf` | lab (namespace, IPv4) | same (v) | core | 02:107, 25:133 | Without it one address can keep everybody out of SSH. How: 02:577-578. Ruling F38. **Author decides (Q5):** written by default. **Test pending:** C3, C7. |
| 3.11 | `mkdir -p /run/sshd`, `sshd -t`, compare `sshd -T` for the admin and for root, then `systemctl try-reload-or-restart ssh`. Never `restart` | must | ongoing: each run | script | nothing (commands) | lab both | same, unit `ssh` (v) | core | 01:78, 01:80, 19:91, 20:66, 21:171, 22:78, 22:111, 23:77 | Changed: new reload command, it also works when sshd sleeps behind the socket. `sshd -t` once more at the end of every run. Compare by meaning: 9.6 prints `without-password`, 10.2 `prohibit-password`. A restart with a broken file ends with no listener. **Test pending:** B2. |
| 3.12 | Refused logins, tested from outside: root is refused, a password is refused | must | once | script | nothing (commands) | lab both | same; no penalties on 12 (v) | core | 01:81, 16:76, 17:62, 19:92, 22:79, 23:78 | Changed: compare the text `Permission denied (publickey).`, exit code 255 alone proves nothing. Not part of the read-only audit. |
| N-037 | No `ListenAddress` with a specific address | must, Debian only | once | script | nothing (check) | lab (sshd of both Ubuntu releases) | Debian only (t) | core | 20:87 | sshd starts before the address exists, ends, and is never restarted. |
| N-038 | Before root is locked: `Environment=SYSTEMD_SULOGIN_FORCE=1` | must, needed on Debian | once | built-in | two files `90-local.conf` for `emergency.service` and `rescue.service` | verified | needed there (v, t) | core | 01:88, 19:130 | Otherwise a locked root means no emergency shell. No effect on Ubuntu, so write it everywhere. How: 19:150. |
| 3.17 | Lock root's password and remove root's keys | rec | once | script | command: `passwd -l root`, delete root's `authorized_keys` | lab both | after the two sulogin files (v, t) | core | 01:87, 05:61, 12:48, 16:79, 19:96, 21:179, 22:83, 23:82 | Changed: only after a fresh login as the admin. Lasts only with 5.13. The panel's password reset can undo it. **Author decides (Q13):** in the core. **Test pending:** B4, B5. |
| 3.18 | Remove the image's default user and its sudo rule | rec | once | script | command: `deluser`, delete `/etc/sudoers.d/90-cloud-init-users` | lab both | user `debian` or `admin`, same file (v) | core | 01:89, 05:62, 12:49, 19:97, 21:181, 22:84 | Changed: not when cloud-init made the admin itself, and not on Google Cloud while the key is in its metadata. Lasts only with 5.13. Read the name from the sudoers file. How: 01:551. **Author decides (Q13):** in the core. **Test pending:** B4. |
| 3.7b | A console password for the admin, and one login on the provider's web console | opt | once | human | value: a random password of 20 or more characters, shown once | lab both | same (o) | ext | 12:47, 17:60, 24:51, 25:80 | Changed: split, must → opt. If used: only after 3.9 is active. Rescue and rebuild work without it (note 12 supports the default). Ruling R5. **Author decides (Q3):** no password. Say before the start: "If you lock yourself out, you order a new server." **Test pending:** B5, D10. |
| N-039 | sshd that comes back by itself after exit code 255 | opt, Debian only | once | built-in | drop-in for `ssh.service` | lab (sshd of both Ubuntu releases) | Debian only (t) | ext | 20:88 | How: 20, section 8. |

## Step 6. Small package run

Short on purpose: the firewall needs `ufw`, and apt itself must be repaired before it loads anything else.

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| N-040 | Name lookup works before the first apt run: `getent ahosts <archive host>`, three tries | must | once | script | nothing (check) | lab both | some templates end up without DNS (v) | core | 07:62, 19:132 | Stop with a clear message. Never repair `/etc/resolv.conf`. |
| N-041 | Wait for both apt locks: `/var/lib/dpkg/lock-frontend` and `/var/lib/apt/lists/lock`. Show who holds them | must | ongoing: each run | script | nothing (`lslocks`) | verified | same (o) | core | 16:69, 22:65, 23:63 | The timeout option of apt does not cover the second one. Stop the two apt timers while the setup works, and start them again, also when the run breaks off (03:557, 20:136). |
| N-042 | Repair an interrupted package run before anything else is installed | must | ongoing: each run | script | command: `DPKG_FORCE=confdef,confold dpkg --configure -a` | lab both | same (v) | core | 04:77 | On a healthy system it does nothing. |
| N-043 | Refresh the lists with `apt-get --error-on=any update`, repeated until it returns 0 | must | ongoing: each run | script | nothing (option) | lab both | works on both (v) | core | 15:63 | Without it a failed download can end with exit code 0. Rec in note 15, part of the ruled order (K19). Ruling R8. |
| N-044 | Upgrade `apt` itself first and alone, with `-o Acquire::Retries=0` | must | once | script | command | verified; lab on a current image | same; fixed in 3.0.4 and 2.6.2 (v) | core | 03:79, 11:50 | An image from before November 2026 can be tricked into a false package (CVE-2026-109518). How: 03:514-519. Ruling R8. |
| N-045 | HTTPS addresses for Ubuntu's own package servers | opt | once | script | one `sed` command on `ubuntu.sources` | verified; the refresh over HTTPS: lab both | official images have it already (3p) | ext | 03:91, 10:50 | Close call: note 10 says rec (K10). A wrong clock then stops all updates in silence, so opt on a box without a reader. How: 03:650-654. **Extra test:** T10-6. |
| 2.2 | Find out what is missing, then one `apt-get install --no-install-recommends` | must | once | script | installs what `command -v` does not find: `ufw`, `needrestart`, `unzip` if Xray is unpacked there | lab both | more is missing: also `logrotate`, `curl`, `sudo` (v) | core | 04:78, 16:70, 19:79, 21:141, 21:279 | Changed: no comfort tools. `--no-install-recommends` only for single packages, never for the full upgrade. Ruling F1. **Test pending:** D2. |
| 4.3 | ufw is there | must | once | built-in | installs `ufw` (minimal images, Debian) | verified | never installed (v) | core | 02:77, 19:101, 21:187 | Kept. It brings `iptables` along. |
| 2.9 | needrestart restarts services after library updates | rec | once | built-in | installs `needrestart` (minimal images, Debian) | lab both | also a file with `$nrconf{restart} = 'a';` (v) | core | 03:68, 11:46, 19:83, 21:153, 22:69, 23:67, 25:76 | Changed: must → rec. Standard images have it, minimal images and Debian do not. Ruling F7. |
| N-046 | Compare the listening ports before and after each package step. Anything new stops the run | rec | ongoing: each run | script | nothing (check: `ss -Hltnup`) | verified | more useful there: `cron` brought a mail server (v) | ext | 16:102 |  |

## Step 7. Firewall: rollback, rules, on, fresh login, cancel

The rollback of 3.8 is armed again first. The SSH rule comes before the firewall is switched on.

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| 4.2 | One firewall manager only. Never start `nftables.service` next to ufw | must | once | human | nothing | lab 24.04 | same; `nftables.service` is off (v) | core | 02:76, 19:100, 22:116† | Changed: the choice is an open question with a default. Starting it empties the tables of ufw. **Author decides (Q4):** ufw. |
| 4.5 | `IPV6=yes` in `/etc/default/ufw` | must | once | built-in | nothing (check) | lab both | same (v) | core | 02:79, 07:51, 11:51, 21:191 | Kept. Never `no`: ufw then drops all IPv6 without a message. |
| 4.4 | Deny incoming, allow outgoing, no forwarding | must | once | built-in | nothing (check) | lab both | same (v) | core | 02:78, 11:51, 21:189, 22:87 | Kept. |
| 4.6 | Allow SSH by its port number, before the firewall is on | must | once | built-in | command: `ufw allow <ssh-port>/tcp` | lab both | same (v) | core | 02:80, 11:51, 16:81, 21:193, 22:88, 23:88 | Kept. Not the profile `OpenSSH`, it only knows port 22. Not `insert 1`, it fails on an empty list. |
| 4.7 | Allow 443/tcp, on IPv4 and IPv6 | must | once | built-in | command: `ufw allow 443/tcp` | lab both | same (v) | core | 02:81, 08:77, 11:51, 23:89 | Kept. The rule for IPv6 is added by itself. **Test pending:** C3. |
| 4.11 | Keep ufw's ICMP and ICMPv6 rules. Never edit `before.rules` or `before6.rules` | must | once | built-in | nothing | verified | same (v) | core | 02:85, 07:53 | Kept. **Test pending:** C2. |
| 4.21 | Close outgoing port 25 | rec | once | built-in | command: `ufw reject out 25/tcp` | lab both | same (v) | ext | 02:95, 07:55, 11:65, 12:52, 13:65, 25:91 | Changed: opt → rec, and `reject` instead of `deny`, so that a program fails at once. Spam is a named reason for a lock. Leave 465 and 587 open. Ruling R3. **Test pending:** C5. |
| 4.10 | ufw writes no log | rec | once | built-in | command: `ufw logging off` | lab (namespace) | journal only (v) | ext | 02:84, 13:63, 19:102, 21:197, 22:91, 25:87 | Changed: off instead of `low`. The default can record addresses of VPN users, and nobody reads it. Note 13 (lab) is newer and stronger than F43 (K1). How: 13:203-210. **Extra test:** L1. |
| 4.8 | Switch the firewall on under the rollback, then a fresh login, then cancel | must | once | script | command: `ufw --force enable` | lab both | same (v, t) | core | 02:82, 11:51, 22:89, 23:90, 25:86 | Changed: the check is the kernel, not `ufw status`. The session that survives proves nothing. Ruling R7. **Test pending:** B3, C1. |
| N-047 | Firewall check from the kernel, IPv4 and IPv6: policy `DROP`, the jump to ufw's chains, the open ports, nothing in front | must | ongoing: each run | script | nothing (check) | lab both | same (v, t) | core | 02:97, 09:96, 25:128, 22:117†, 23:87† | How: 09:293-296. The check by `ufw status` in 22:117 and 23:87 is overruled. Ruling R7. **Test pending:** C1, C3. |
| N-048 | Never call `ufw reload` | must | ongoing: each run | script | nothing | lab 24.04, same files on 26.04 | same files (o) | core | 02:102†, 09:97 | It opens all ports for a moment, and after a flush it closes every port, SSH too. Repair: N-096. Ruling R7. **Test pending:** C1. |
| N-049 | Drop TCP packets with IP options until the first restart (CVE-2026-98432) | opt, images older than mid-November 2026 | once | script | a temporary nftables table | lab (namespace) | same (o) | ext | 02:108, 06:89, 11:63, 25:134 | The kernel update closes the hole. Never in `before.rules`. How: 02:793-819. Ruling F17. **Test pending:** C2, C5. |
| N-050 | LLMNR and mDNS off, where `systemd-resolved` runs | rec, Debian only | once | built-in | file `/etc/systemd/resolved.conf.d/90-local.conf` | verified; the file: lab both | on as shipped in 12 and 13 (v, t) | ext | 07:54, 19:131, 25:89 | No effect on Ubuntu, so write it everywhere. How: 07:260-270. Ruling R14. |

## Step 8. Everything the upgrade and the restart need

Files first, then the long upgrade. The three lines that switch the automatic reboot on are *not* written here (2.7, step 13).

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| N-051 | Safe edit of `/etc/fstab`: add a missing line end first, add only the swap line, compare `findmnt --verify` before and after | must | once | script | rule for the edit | lab both | same (o) | core | 04:75, 18:83 | A glued line can leave the root file system read-only. A wrong line without `nofail` ends in the emergency shell. How: 04:145-171. **Test pending:** A4. |
| 5.1 | Swap of 1 GB when `MemTotal` is below 2,097,152 kB and `swapon --show` prints nothing | must up to 1 GB of memory, rec with 2 GB | once | built-in | file `/swapfile` (1 GB), one line in `/etc/fstab` | lab both | same commands; images without swap (o, t) | core | 04:60, 16:83, 18:61, 19:106, 21:207, 22:96, 23:98, 25:92 | Changed: one rule for the size, and before the first upgrade. The kernel update needs it more than Xray does. How: 04:121-133. Ruling F30. **Test pending:** A1. |
| N-052 | 26.04 builds its boot image with little memory | must, 26.04 (rec on its minimal image) | once | built-in | file `/etc/dracut.conf.d/90-low-memory.conf`: `compress_level_zstd="1"` | lab 26.04 | not needed, see the next row (v) | core | 18:76, 25:126 | Without it a kernel update can write a cut-off boot image with exit code 0, and the next restart fails. Never decide by `command -v dracut`. How: 18:226-231. Ruling R16. **Test pending:** A1, A2, D3. |
| N-053 | The same idea for Debian's boot image | opt, Debian with 1 GB or less | once | built-in | file `/etc/initramfs-tools/conf.d/90-local.conf`: `COMPRESSLEVEL=1` | verified; memory measured | Debian only (v, t) | ext | 19:129 | The swap file does the same job. |
| 2.3 | Automatic updates every day: both `APT::Periodic` values are `"always"` | must | once | built-in | file `/etc/apt/apt.conf.d/52unattended-upgrades-local` | lab both | in the images and on; missing on ISO installs (v, t) | core | 03:62, 03:84, 11:44, 16:71, 18:58, 19:80, 21:143, 22:67, 23:65, 25:130 | Changed: `"always"` instead of `"1"`: no dependence on a stamp file. Never a copy of `50unattended-upgrades`. apt reads only files that end in `.conf` or have no ending. How: 03:166-184, with `"always"` in line 169. Ruling R11, F2. **Test pending:** D5. |
| 2.4 | Take packages from security and from `-updates` | rec | once | human, built-in | lines in the same file | verified; the lines: lab both | second list `Origins-Pattern` (v) | core | 03:63, 11:47, 19:81, 21:145, 22:68, 25:72 | Changed: `-updates` is on. Kernel fixes come 1 to 8 days earlier. Both lists may stand in one file for all releases (19:149). Ruling R11, F3. **Author decides (Q1):** both. With a changed SSH port only security. |
| 2.5 | Keep own config files at every update (`confdef`, `confold`), and change packaged files only through drop-ins | must | once | built-in | lines in the same file | lab both | same (v) | core | 03:64, 18:59, 25:73 | Changed: rec → must. One edited packaged file can block that package for ever, and the run still counts as a success. **Test pending:** D4. |
| 2.6 | Automatic clean-up: `Remove-Unused-Dependencies "true"`, `AutocleanInterval "7"` | rec | once | built-in | lines in the same file | lab both | same keys (v) | core | 03:65, 21:147 | Changed: write both lines. Minimal images lack the file that does it on standard images. Ruling F4. |
| N-054 | Every apt run waits up to ten minutes for a lock | rec | once | built-in | line in the same file: `DPkg::Lock::Timeout "600";` | lab both | same (v) | ext | 03:80 | Without it a lock that is held for a moment costs a day. |
| N-055 | A failed refresh of the package lists counts as a failure | must | once | built-in | line in the same file: `APT::Update::Error-Mode "any";` | lab both | same (v) | core | 03:81 | Without it a dead mirror looks like a successful update every day. |
| N-056 | The daily run first repairs an interrupted dpkg | must | once | built-in | file `/etc/systemd/system/apt-daily-upgrade.service.d/10-repair.conf` | lab both, not under systemd | same (v) | core | 03:83 | Without it one power cut can stop all updates for ever, in silence. How: 03:144-155. **Test pending:** A7, B6. |
| N-057 | Time limit for the daily download | must | once | built-in | file `/etc/systemd/system/apt-daily.service.d/20-<tool>.conf`: `TimeoutStartSec=1h` | lab (test units) | same (v) | core | 18:78, 20:82 | A hung download stops all updates for months. How: 20:1084-1088. **Test pending:** B6. |
| N-058 | Time limit with a clean-up for the daily installation | rec | once | built-in | drop-in for `apt-daily-upgrade.service` | lab (test units) | same (v) | ext | 20:83 | The limit alone kills only the shell script. How: 20:1089-1096. **Test pending:** B6. |
| N-059 | One own file for kernel settings, loaded with `sysctl -p <file>`. No comment behind a value | must | once | built-in | file `/etc/sysctl.d/99-zz-<tool>.conf` | lab both | same (v) | core | 06:91, 16:85, 21:285, 21:287 | Never `/etc/sysctl.conf` (26.04 does not read it at boot), never `sysctl --system`. How: 06:11-17. Ruling F50. **Test pending:** A5. |
| 6.1 | BBR, one line | rec | once | built-in | line in that file: `net.ipv4.tcp_congestion_control = bbr` | lab both | module in the normal kernel (v), in the cloud kernel (t) | core | 06:73, 19:112†, 21:233†, 22:103†, 23:103†, 25:101 | Changed: no `fq` line and no file for modules. Comfort, not safety. Ruling R12, F16. **Author decides (Q13):** in the core. **Test pending:** A5, E5. |
| 6.2 | Probing of the packet size | rec | once | built-in | line in that file: `net.ipv4.tcp_mtu_probing = 1` | lab (namespace) | same (v) | ext | 06:75 | Kept. Acts only on a connection that is already stuck, and then saves it. **Test pending:** A5. |
| N-060 | Multipath TCP off for the whole server | rec | once | built-in | line in that file: `net.mptcp.enabled = 0` | lab (namespace) | same, built in (v) | core | 06:88, 11:62, 24:55, 25:132 | One unused door less. It does not close the hole of October 2026 itself. Ruling F15. **Test pending:** A5, E5. |
| 9.24a | Restart by itself ten seconds after a kernel crash | rec | once | built-in | line in that file: `kernel.panic = 10` | verified | same (o) | ext | 06:86, 09:79, 18:71, 21:275, 25:118 | Changed: opt → rec. As shipped the server hangs for ever. The watchdog is left out (9.24b). Does not help with a broken boot image. Ruling R13. **Test pending:** A6. |
| 6.3 | Larger connection table on small servers | rec up to 1 GB of memory, else nothing | once | built-in | file `/etc/modprobe.d/<tool>.conf`: `options nf_conntrack hashsize=8192` | verified | same (v) | ext | 02:104, 06:76, 22:104, 23:104, 25:102 | Changed: one line instead of two files. Default on 1 GB: about 7,700 entries, two for each proxied connection. How: 06:119-123. Ruling F14. **Test pending:** A5. |
| N-061 | Rebuild the boot image when the sysctl file changes or goes away | rec, 26.04 | once | script | command: `update-initramfs -u -k all` | lab 26.04 | – | ext | 06:92 | 26.04 copies the file into the boot image, so the old values come back at each start. **Test pending:** A5. |
| 5.10 | The journal keeps 14 days and at most 200 MB | rec | once | built-in | file `/etc/systemd/journald.conf.d/60-<tool>.conf`: `SystemMaxUse=200M`, `MaxRetentionSec=14day`, `MaxFileSec=1day` | lab both | same (v) | core | 13:66, 18:64, 19:110, 20:68, 21:223, 22:101, 23:101, 25:98 | Changed: must → rec, days added, 200M instead of 300M. Notes 13 and 20 are stronger than F11, which says "nothing" (K2). The days hold only with `MaxFileSec=1day`. How: 13:212-220. **Author decides (Q19):** 14 days (answer of note 13). |
| 5.11 | The list of failed logins (`btmp`) must not grow | must on 24.04 and Debian 12, else rec | once | built-in | file `/etc/tmpfiles.d/00-no-btmp.conf` | lab 24.04 | 12 like 24.04; 13: install `logrotate` (v, t) | core | 13:67, 18:65, 19:111, 21:225, 25:99 | Changed: a real cure instead of a look at the disk. At the highest rate seen it takes 4.6 GB in two months. How: 18:129-133. Ruling F12. |
| N-062 | No second copy of the logs | rec, standard Ubuntu images | once | built-in | command: `apt-get purge -y rsyslog` | lab both | 12 only where it is installed (v) | core | 04:80, 13:67, 20:92, 25:99 | rsyslog keeps up to five weeks, so without this the 14 days of 5.10 are not true. Note 18 calls it needed (18:760). Ruling F12. **Author decides (Q19):** remove it. |
| 5.7 | Time zone UTC | rec | once | built-in | command, only when it differs: `timedatectl set-timezone Etc/UTC` | verified; lab 24.04 | same; read `timedatectl show -p Timezone --value` (v) | ext | 04:66, 16:84, 19:109, 21:217, 22:98 | Kept. The time of the updates and of the restart follows it. |
| 7.3 | Apport off | opt | once | built-in | command: `systemctl disable --now apport.service` | lab both | does not exist (v) | ext | 10:58, 13:69, 21:245†, 22:108, 23:110, 25:106 | Changed: the command instead of an edit of `/etc/default/apport`, and rec → opt. Two later notes (10, 13) say opt, F18 kept rec (K3). Ruling F18. |
| N-063 | Two Ubuntu timers that nobody needs | opt, standard images | once | built-in | command: `systemctl disable --now motd-news.timer fwupd-refresh.timer` | lab both | does not exist (v) | ext | 04:81 | The first reports kernel and provider twice a day. The second can fail and then marks a healthy box as `degraded`. |
| N-064 | Fall back to the older kernel when the new one does not start | opt | once | built-in | two small files | lab (syntax) | not looked at | ext | 18:87 | Never `panic=10` as a boot parameter alone. How: 18:427-436. **Author decides (Q14):** off until the test has passed. **Test pending:** A2. |
| N-065 | Restart when the last start is 30 days ago | opt | once | built-in | timer and service | lab (load test) | same (o) | ext | 18:86 | Last resort, never fires on a healthy box. How: 18:644-674. **Author decides (Q14):** off until the test has passed. **Test pending:** A8. |
| N-066 | Stop the proxy on the day when the release ends | opt | once | built-in | timer and service with a date | lab (syntax) | date 2030-06-30 for 13 (v) | ext | 03:90 | The one warning that a VPN user always notices. How: 03:466-485. **Author decides (Q11):** an option, off. **Test pending:** B9. |

## Step 9. The full upgrade

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| 2.1 | `sudo env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y … full-upgrade </dev/null`, with lock timeout, `confdef` and `confold` | must | once | script | command | lab both (26.04: simulation) | same (v) | core | 03:61, 11:49, 15:48, 19:78, 22:66, 23:64 | Changed: the form without `-y` aborts, `VAR=… sudo` loses the variable. After apt itself and after the firewall, not first. Keep recommended packages here: they hold the tools for the boot image. How: 03:508-530. Ruling R8, F1. **Test pending:** D2, D4. |
| N-067 | Long steps as a named unit that the laptop asks about, so that a broken connection does not matter | rec | ongoing: each run | script | nothing (`systemd-run --unit=<name>`) | verified | same; no `--expand-environment` on 12 (v) | ext | 15:62 | How: 15:574-597. **Test pending:** B7. |

## Step 10. Is the boot image whole?

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| N-068 | Before every restart of the setup: `find /boot -name 'initrd.img-*' -size -10M` prints nothing | must | ongoing: each run | script | nothing (check) | lab both | other check: `lsinitramfs`, images may be smaller there (v, t) | core | 18:77, 25:127 | Exit codes and package states do not show the fault. Ruling F31. **Test pending:** A3, D3. |

## Step 11. First restart

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| N-069 | Wait for apt before every restart. Never `-i`, never `--force` | must | ongoing: each run | script | nothing (check) | lab (the refusal of 26.04) | 13 refuses like 26.04, 12 cuts dpkg off like 24.04 (v, t) | core | 20:89 | 26.04 refuses the restart while apt works, 24.04 cuts dpkg off. Ruling R18. **Test pending:** A7, D9. |
| 11.1a | Restart and prove it: a new `/proc/sys/kernel/random/boot_id`, `uname -r` is the newest kernel, fresh login, firewall check | must | once | script | nothing (check) | lab both | same (v) | core | 15:52, 25:125 | Changed: split into two restarts. This one proves kernel, boot image and access before any secret is on the server. Ask with `ControlPath=none`, limit ten minutes. Ruling R8. **Author decides (Q15):** two restarts. **Test pending:** D2. |

## Step 12. Xray with its secrets

Secrets that matter come last, on a server that is already closed and up to date (24:288).

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| N-070 | Pick the Xray file by `uname -m`. Anything else: stop | must | once | script | value: the file for `x86_64` or `aarch64` | verified | same (o) | core | 12:60 | The arm64 file needs its own recorded hash. Nobody has fetched it yet (08:514). |
| 8.2 | Xray pinned to one version by the SHA-256 of its zip: v26.11.9 | must | once | script | download on the laptop: the release zip. Value: version and SHA-256 in the tool | lab both | same (o) | core | 08:55, 08:56, 11:54, 16:88, 24:61 | Changed: the hash of the zip itself, not the commit of the installer. Never older than v26.10.31. Releases are not signed. The `.dgst` next to the zip only proves a clean download. Hash: 08:514. **Author decides (Q21):** stay on v26.11.9 for the lab round, then look at the releases page once by hand. **Test pending:** E1. |
| 8.3 | Install by the tool's own steps, then check owners and modes with one `stat` call | must | once | script | user `xray`, program, `geo*.dat`, folder, unit `xray.service`. May need `unzip` | verified, the single commands: lab both | same (v, t) | core | 08:57, 08:58, 16:89, 21:259, 24:62, 25:108 | Changed: no installer script from the internet as root. Until test E1 has passed: that script, pinned by commit and hash. How: 08:482-503, unit 08:153-177, modes 08:130-145. Ruling R9. **Author decides (Q7):** the laptop downloads, checks and uploads. **Test pending:** E1. |
| 8.4 | Changes to the service only as drop-ins, one file for each purpose | must | once | built-in | folder `/etc/systemd/system/xray.service.d/` | lab both | same (v) | core | 08:59, 08:60, 20:70 | Kept. Undo means: delete exactly this file. An uninstall deletes the folder, so the tool writes the files again. |
| 8.5 | Xray is always started again | must | once | built-in | file `20-restart.conf`: `StartLimitIntervalSec=0`, `Restart=always`, `RestartSec=5s` | lab both | same; the growing delay is unknown on 12 (v) | core | 08:61, 19:118, 20:71, 25:109 | Changed: `Restart=always` added, no limit for the number of starts. As shipped it gives up. The growing delay of note 20 (20:476-487) only after test E2, never on Debian 12. Ruling F21. **Test pending:** E2. |
| 8.6 | Sandbox for Xray, with `CAP_NET_BIND_SERVICE` as its only right. Test every offered feature under it | must | once | built-in | file `30-hardening.conf` | lab both | same; bind rules do nothing on 12 (v, t) | core | 08:63, 08:66, 11:53, 16:90, 19:119, 20:72, 21:261, 24:63, 25:110 | Changed: rec → must, 8.7 is part of it. Xray is the one open program that nobody updates. No `PrivateUsers`, no `ProcSubset=pid`. How: 08:319-365. This tested file already holds the lines of N-071 and N-072. Ruling F23. **Test pending:** E1. |
| N-071 | Private and link-local addresses closed for Xray, above all the metadata address | rec | once | built-in | `IPAddressDeny=` lines in the same file | lab both (IPv4) | read `/etc/resolv.conf` first: no local resolver on ISO installs (v) | ext | 02:109, 05:67†, 07:65, 08:64, 20:91 | Second wall, Xray blocks them itself. Four ranges now, the longer list (20:591-604) only after its test, never `127.0.0.0/8` alone. How: 08:354. Ruling F25, F49. **Test pending:** E3. |
| N-072 | Xray may open only TCP 443 and UDP | opt | once | built-in | `SocketBindAllow=` and `SocketBindDeny=` lines | lab both | 13 works, 12 does nothing (v, t) | ext | 08:65†, 20:90 | Without the `udp` line UDP breaks. On 24.04 and Debian 12 the lines do nothing: report "not enforced". Ruling F26. **Test pending:** E3. |
| 8.8 | Memory limit for Xray | opt | once | built-in | lines `MemoryMax=75%` and `MemorySwapMax=0`, always together | verified | same (o) | ext | 08:68, 13:79, 18:66, 20:73, 25:111 | Changed: other values. Never `MemoryHigh=`, `GOMEMLIMIT` had no effect. Not needed for one user. It also keeps traffic out of the swap file. Ruling F24. **Test pending:** E6. **Extra test:** L3. |
| 7.2 | No memory dumps of Xray | opt | once | built-in | line `LimitCORE=0` in the drop-in of Xray | lab both | 12 has the kernel's default (v) | ext | 10:58, 13:68, 19:115, 21:243, 22:107, 23:109 | Changed: rec → opt, one line for Xray instead of a file for the whole server. Services write none anyway. Notes 10 and 13 are newer than the four notes that say rec (K12). **Extra test:** L3. |
| N-073 | Decoy site for REALITY: it will exist for years, and it is not behind a CDN | rec | once | human | value: the name of the site | lab (namespace) | n/a | core | 13:78, 18:80 | Site gone means VPN gone. Behind a CDN strangers can use the server as a relay. In the core because the tool must ask for it anyway. **Test pending:** E7. **Extra test:** L6. |
| N-074 | One user ID and one short ID per person. Treat a link like a password | rec | once | script | values: one user ID, one short ID, one neutral label for each person | lab (namespace) | n/a | core | 11:64, 13:75 | A leaked link can then be taken back alone. **Author decides (Q22):** yes: ask for the number of people, the default is 1. **Extra test:** L5. |
| N-075 | The server makes the secrets. Only what the link needs comes back | rec | once | script | values, made on the server: REALITY key pair, IDs, VLESS Encryption key | verified | same (o) | core | 24:47 | The private key never travels. Core: note 24 counts own secrets for each server among its ten things. How: 24:141-150. **Author decides (Q9):** made on the server, "keep keys" as an option, off. **Test pending:** E9. |
| 8.10 | Xray keeps no diary: no access log, never `info`, `debug`, `show` or `xver` | must | once | built-in | nothing, or `"access": "none"` and `"loglevel": "warning"` in the config | lab both | same (o) | core | 08:70, 08:71, 11:60, 13:70, 13:77 | Changed: rec → must (note 13). A test in the tool looks for the five words. Each of them puts addresses of users on the disk, or sends them to the decoy site. **Extra test:** L2. |
| N-076 | No outside service in Xray's config except the decoy: no `dns` section | must | once | built-in | nothing | lab both | same (o) | core | 07:60, 13:70, 18:79, 25:131 | When a DNS account ends, every connection dies and the server looks healthy. Note 13 adds: the section also writes site names to the disk. Ruling R19. **Author decides (Q10):** no `dns` section. |
| N-077 | Xray's own block of private addresses stays on: no `allow` rule for private addresses or for everything, and no `dialerProxy` | must | ongoing: each change | script | nothing (check of the config) | lab both (IPv4) | same (o) | core | 07:468, 08:313, 08:526, 25:364 | The block is only a fallback, so one such rule switches it off. In the lab the metadata address then answered to a user of the VPN. N-071 is the second wall. Ruling F49. |
| N-078 | Xray prefers IPv4 for names | rec | once | built-in | config value `"domainStrategy": "ForceIPv4v6"` | lab (namespace, IPv4) | same (o) | ext | 07:64 | Makes a broken IPv6 harmless. Not on servers without IPv4. |
| N-079 | VPN users cannot reach the server's own public address, except SSH | opt | once | built-in | one `finalRules` entry | lab (namespace) | same (o) | ext | 07:66 | The firewall does not cover this way in. How: 07:424. **Test pending:** E10. |
| N-080 | Close outgoing ports 135 to 139 and 445 | opt | once | built-in | one `finalRules` entry | lab (namespace) | same (o) | ext | 13:81 | Only against an infected Windows computer behind the VPN. How: 13:384-388. |
| N-081 | Xray looks up no names on the server | opt | once | built-in | config value `"routeOnly": true` | lab (namespace) | same (o) | ext | 07:73 | The provider's name server then sees none. Price: wrong answers of the user's own DNS are no longer repaired. |
| 8.9 | Upload the config on stdin as `config.new.json`, compare the hash, `xray run -test` as user `xray`, `mv`, restart | must | ongoing: each change | script | file `/usr/local/etc/xray/config.json`, 0640 `root:xray` | lab both | same (o) | core | 08:69, 15:51, 16:91 | Changed: test it as the user of the service, and three clear results: nothing changed, old one restored, needs you. The name must end in `.json`. Not `install /dev/stdin`. A dead decoy passes this test. How: 08:236-247. **Test pending:** E7. |
| N-082 | After every start of Xray: state and port after 3 s, then one TLS connection with a limit of 10 s | must | ongoing: each change | script | nothing (check) | lab both | same (o) | core | 08:62 | `systemctl restart` returned 0 with a broken config. Ruling F22. **Test pending:** E4. |
| N-083 | Fingerprint `chrome` in the client link | rec | once | script | value in the client link | lab (pairs of Xray versions) | n/a | ext | 18:82 | The only one that worked in every pair of versions. |

## Step 13. Clean up, then switch the automatic reboot on

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| N-084 | Delete what the setup left behind, and list what stays on purpose | rec | once | script | commands: `apt-get clean`, delete uploads, rolled-back files and old copies of the config | lab both | same (o) | core | 04:69 | Part of the ruled order. What can be left: 24:278. Ruling R8. |
| N-085 | Remove what the provider sent (first password, scripts) from the disk | opt | once | script | command | lab both | same (o) | ext | 05:66 | Only root can read it, and it is worthless once the password is changed. |
| N-086 | Leftover check at the start and at the end of each run: timers, temporary files and rules, old ports, open logins | must | ongoing: each run | script | nothing (check) | inference; the single commands: lab both | same (o) | core | 17:69 | How: 17:625-647, line 630 as corrected in 20:134. The two apt timers must be `active` again (20:136). **Test pending:** D6. |
| 2.7 | Automatic reboot, also with users logged in, at the time `now` | must | once | built-in | three lines in `52unattended-upgrades-local`, written as the very last file | lab both | same keys and code (v, t) | core | 03:66, 03:85, 03:86, 11:45, 16:72, 17:58, 18:60, 19:82, 21:149, 24:53, 24:56†, 25:74 | Changed: rec → must. Without it a fixed kernel never starts to work. Last file, so that it cannot hit the running setup. `now` means right after the daily run, about 06:00 to 07:15 server time. The night hours of 24:56 are overruled. How: 03:181-196. Ruling F5, F36. **Author decides (Q2):** `now`. An hour after 07:00 with a random minute as a setting. Never one fixed time for all servers. **Test pending:** D5. |

## Step 14. Last restart, then look at everything once

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| 11.1b | Last restart, then all effects again: `timeout 300 systemctl is-system-running --wait`, `/` is `rw`, swap, kernel values read back, failed units, firewall, Xray | must | once | script | nothing (check) | lab both | same (v) | core | 04:82, 06:97, 09:85, 15:52, 16:96, 17:63, 18:72, 20:77, 21:285, 23:112 | Changed: the whole status check instead of only "it came back". This is the only restart with a witness. Some faults show only here. The boot service for kernel values reports success even when it skipped one. **Author decides (Q15):** two restarts, this is the second. **Test pending:** D2, A4. |
| 5.6 | The clock is in step: `timedatectl show -p NTPSynchronized --value` prints `yes` | must | once | built-in | nothing (check) | lab both | timesyncd (v, 3p) | core | 04:65, 18:63, 19:108, 21:215, 22:97, 23:100, 25:95 | Changed: once instead of regularly. 26.04 needs outgoing TCP 4460 for it. Never set `maxTimeDiff` in Xray. Ruling F9. **Extra test:** T10-3. |
| 7.1 | AppArmor is on | must | once | built-in | nothing (check) | lab both | on (v) | core | 10:57, 21:241, 22:106, 23:108 | Kept. **Extra test:** T10-3. |
| 4.13 | What listens? Only SSH and 443 on the network | must | ongoing: each run | script | nothing (check) | lab both | port 5355 can be open (v, t) | core | 02:87†, 11:52, 19:103, 21:199, 25:89 | Changed: once per run instead of now and then. The sentence on Debian 13 in 02:87 is overruled (R14). Ruling F8, R14. |
| N-087 | Probe from outside: SSH and 443 answer, one other port stays silent | must | once | script | nothing (check from the laptop) | lab (namespace) | n/a | core | 02:98 | The only test that also sees the provider's firewall. |
| 9.20 | TLS test through the own port with the decoy's name. Only if it fails: the same test directly to the decoy | must | ongoing: each run | script | nothing (check, `curl`) | lab both | same (o) | core | 09:75, 09:93, 09:94 | Changed: rec → must at the end of the setup, then part of the status check, not daily. The only check on the server that notices a hung Xray or a dead decoy. How: 09:289-291. **Test pending:** E4, E7. |
| N-088 | All installed packages get free security updates: `pro api u.pro.packages.summary.v1` | opt | once | script | nothing (check) | lab both | – | ext | 10:51 |  |
| 12.2 | Give the server an end: "rebuild by" date, and the end of the release | must | once | script, human | value: two dates, in the final report and in the state file | verified | column 7 of `debian.csv`: 13 until 2030-06-30, 12 until 2028-06-30 (v) | core | 03:77, 11:59, 17:64, 18:74, 19:124, 24:64 | Changed: the date is six months after the setup, not the end of the release. Rebuild, do not upgrade in place. Xray ages first, because nobody updates it. **Author decides (Q11):** six months, at the latest one month before the end of support. |
| N-089 | Put the "rebuild by" month into the name of the client link | rec | once | script | value: the month in the name of the client link | own | n/a | core | 24:65 | The one place where the user of a forgotten box still looks. Not the tool's name. **Author decides (Q11):** yes. |
| N-090 | Say that the hosting account is a master key | rec | once | script | text for the final report | inference | n/a | ext | 05:65 |  |
| N-091 | Tell the people who get a link who can see what | rec | once | human | text for the people who get a link | inference | n/a | ext | 13:87 | Text: 13, section 10. |

## Step S. The status check that you run later

Nothing here runs by itself and nothing stays on the server. The rows are lines of one command. How: 09:253-329, package checks 03:612-630, line 624 as corrected in 20:136.

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| N-092 | One read-only command that checks everything and changes nothing. The tool uses it after each step and in step 14, you use it later | must | ongoing: each run | script | nothing on the server (script on stdin) | lab both | same (v) | core | 09:92, 17:65, 24:77 | No unit, no third party. Notes 09 and 24 say rec, note 17 must: the tool needs these checks for itself (K18). Ruling F51, F28. **Test pending:** D2, D7. **Extra test:** T10-1. |
| N-093 | Treat the server's answers as hostile input: printable ASCII only, a size limit, a time limit, never run anything from it | must | ongoing: each run | script | nothing (rule) | own | n/a | core | 09:95 |  |
| 9.12 | Do updates really run? Date of the security list not older than 7 days, stamps not older than 3 days, `kept-back` empty, `dpkg --audit` prints nothing | must | ongoing: each run | script | nothing (check) | lab both | same files (v) | core | 03:73, 03:82, 03:87, 09:67, 21:267 | Changed: read the age of files instead of logs and exit codes, which look fine when updates have stopped. The date of the list is the best single check. Note 24 calls the row nice (K17). **Test pending:** D7. |
| N-094 | The running kernel is not older than 60 days (`uname -v`) | rec | ongoing: each run | script | nothing (check, no root) | lab both; the limit: own | more useful there: `uname -r` hides the version (o) | ext | 18:89, 19:134 | One sign that covers most silent faults. |
| 9.11 | A restart is pending for more than 2 days: `/run/reboot-required` | rec | ongoing: each run | script | nothing (check) | lab both | same file (v) | ext | 03:72, 09:66, 19:121, 21:265, 22:115 | Changed: only an old flag is a fault, because then the automatic reboot itself is broken. |
| 9.9 | No failed units, and Xray answers (the TLS test of 9.20) | rec | ongoing: each run | script | nothing (check) | lab both | same (v) | ext | 09:64, 20:75, 25:115 | Changed: must → rec. The effect, not the word `active`. **Test pending:** E4. |
| 9.15 | Drift: values of sshd, root locked, no default user, files as the tool wrote them | rec | ongoing: each run | script | nothing (check) | lab both | same (o) | ext | 09:70, 11:69, 22:85 | Changed: compare with what the tool writes, not with a stored picture. Most useful after a restore or a move by the provider. Note 11 skips it (K26). |
| N-095 | Show the days to the end of the release, warn below 180 | rec | ongoing: each run | script | nothing (date from `/usr/share/distro-info/`) | lab both | column 7 of `debian.csv` (v) | ext | 03:89 | After the end updates go on "succeeding". How: 03:459-465. |
| 9.18 | Say when this server runs an older Xray than the tool would install today | opt | ongoing: each run | script | nothing (compare the hash with the tool's own pin) | lab both | same (o) | ext | 03:75, 09:73, 18:70, 18:75, 24:67, 25:117 | Changed: must → opt, on the laptop, no timer on the server. 12.5 is part of it. The answer is a new server. Ruling R10. |
| N-096 | Repair of an emptied firewall, with the rollback armed | rec | ongoing: when needed | script | command: `/usr/lib/ufw/ufw-init flush-all && ufw --force enable`, or a restart | lab 24.04, same files on 26.04 | 13 same path, 12 `/lib/ufw/ufw-init` (v) | ext | 25:129 | Ruling R7. **Test pending:** C1. |
| N-097 | Fresh package lists when an update looks stuck | opt | ongoing: when needed | script | command: `rm -rf /var/lib/apt/lists/*`, then the refresh | verified | same (v) | ext | 19:136 |  |

## Step L. Later: what only a person can do or decide

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| 12.7 | Read the provider's mails about money and abuse, and answer the same day | must | ongoing | human | text: one sentence at the end of the setup | verified | n/a | core | 09:90, 09:100, 12:54, 13:73 | Kept. The only duty that nothing can take over. |
| N-098 | If the provider has a free CPU alert, switch it on | rec | once | human | nothing | verified | n/a | ext | 09:100 | One minute. The only sign of a takeover that comes from outside. |
| 12.6 | The VPN is dead and the status check is fine: blocked address, old client or wrong link | must | ongoing: when it happens | human | nothing | own | n/a | core | 09:89 | Kept. The user notices it, nothing on the server can. First restart the server once in the panel (18:775), then build a new one. |
| 10.3 | The way back is a new server from the tool | must | ongoing: when needed | script | nothing | lab in parts | same (o) | core | 09:84 | Changed: no drill every six months. The rebuild on the date of 12.2 is the drill. |
| N-099 | After a suspected takeover: new server, new keys, new links. Repair nothing, reuse nothing | must | ongoing: when it happens | human | nothing | inference | n/a | core | 13:93 | What to replace: 13:627-641. |
| N-100 | The host key has changed: stop, and compare it on the console again | must | ongoing: when it happens | human | nothing | lab 26.04 | n/a | core | 23:85 | With 3.1 and 5.13 in place this does not happen by itself. |
| N-101 | Never make a second server from a snapshot of the first. Run the tool again | must | ongoing | human | nothing | lab (network); own (keys) | same (o) | core | 05:72, 18:88, 24:78, 25:136 | Both would share the host keys and all secrets, and the copy may start without a network. Ruling F48. **Test pending:** C4. |
| 10.2 | "Keep keys": the old links work again after a rebuild on the same address | opt | once | script | one file on the laptop: `config.json`, 0600, on request | lab both | same (o) | ext | 09:83, 09:99, 16:95, 25:120 | Changed: must → opt, one file instead of a backup of `/etc`. Never after a suspected break-in. How: 09:511-521. Ruling R19. **Author decides (Q9):** the option exists and is off. **Test pending:** E9. |
| N-102 | Take back the link of one person | rec | ongoing: when needed | script | `config.json` without that ID | lab (namespace) | same (o) | ext | 13:76 | Everybody is cut off for some seconds. **Extra test:** L5. |
| 12.3 | "Patch now", for people who have read the news | opt | ongoing: when needed | human | command in the documentation | lab both | same, without `needrestart` (v) | ext | 03:78, 09:88, 19:125, 25:123 | Changed: rec → opt. `full-upgrade`, never `unattended-upgrade`. How: 03:633-645. The other answer: switch the box off until the fix is there. Ruling F46. |
| N-103 | An Xray upgrade on the running server, tested against the live config first | opt | ongoing: when needed | human, script | command | lab both | same (o) | ext | 08:73, 08:74 | It resets permissions, cuts everybody off and can lock out old apps. Ruling R10. **Author decides (Q8):** no such command, and never a timer. |
| N-104 | Grow the disk by hand after a change of the plan | opt | ongoing: when needed | human | command | own; the tools are there | same (o) | ext | 05:71 | Only needed because cloud-init is off. How: 05:280. |
| N-105 | Close SSH in the provider's panel after the setup | opt | ongoing: when needed | human | nothing | own | n/a | ext | 12:66 | Only with a stateful firewall. Better than an SSH rule in ufw, because the panel stays reachable. |

## Step T. Teardown

The whole list with commands: 13:504-605.

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| N-106 | Tell the users, and delete the profile in every client | must | once | human | text | lab (namespace) | n/a | core | 13:88 | An old link keeps calling the next owner of the address. **Extra test:** L5. |
| N-107 | Delete the server, do not stop it. Then addresses, volumes, snapshots and backups | must | once | human | text: a list | verified | n/a | core | 13:89 | A stopped server is billed at most providers. |
| N-108 | Delete DNS names that point to the address | must, if there is one | once | human | nothing | own | n/a | core | 13:90 | The next owner could get a certificate for that name. |
| N-109 | Delete keys and config on the server before it goes | opt | once | script | commands | lab in parts | same (o) | ext | 13:91 | Only worth it where the server lives on after the cancellation. **Extra test:** L4. |
| 8.12 | Remove Xray from a server that goes on living, then `userdel xray` | opt | once | script | commands | lab both | same (o) | ext | 08:76, 13:71 | Kept. How: 08:475-480. |
| N-110 | The local side: host entry, pin, keys, link, state file, log. `ssh -O exit` first | rec | once | script | commands | lab in parts | n/a | ext | 13:92, 14:73 | Possible because the tool owns its files. |

## Rules for the tool, in force in every step

No step of their own. Each is a rule for the code or a part of every call.

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| N-111 | Keep the order of the steps: the doors close before the long upgrade, secrets come last, the automatic reboot is the very last file | must | ongoing: each run | script | nothing (order) | lab in parts | plus the name lookup before apt, and the sulogin files before the root lock (v) | core | 24:50, 25:125 | What must never be swapped: 01:900 (with the step numbers of note 1). Ruling R8. **Test pending:** D2, D5. |
| 3.19 | Wait politely: ask port 22 at most every 5 s, stop after two refused logins, then wait 30 to 60 s | must | ongoing: each call | script | value: waiting times | lab 26.04 (the penalties) | penalties on 13, none on 12 (v) | core | 01:65, 01:90, 19:98, 21:183, 23:83, 25:85 | Changed: rec → must, a rule for the tool and nothing on the server. 26.04 blocks an address for a while after refused logins, and that can be your own. Ruling F42. |
| N-112 | The same protective `ssh` options on every call, and stdin closed | must | ongoing: each call | script | nothing (options) | verified; closed stdin: lab (client) | n/a | core | 15:54, 15:56 |  |
| N-113 | A hard time limit of the tool's own around every `ssh`, for the whole process group | must | ongoing: each call | script | value: seconds | lab (client) | n/a | core | 02:99, 14:62, 15:55, 23:93 | `ConnectTimeout` ends at the first line of the server. A ban makes the client hang, not fail. Ruling F34. **Test pending:** B8. |
| N-114 | A time limit on the server's side too | rec | ongoing: each call | script | nothing (`sudo timeout -k 10 <seconds> …`) | lab both | same (o) | ext | 15:57 | Killing the local `ssh` leaves the remote command running. **Test pending:** B7. |
| N-115 | Read ssh's error text and keep it apart. Exit code 255 means "outcome unknown": check before you repeat | must | ongoing: each call | script | nothing | lab (client) | n/a | core | 14:66, 14:67, 15:58 | Table: 14, section 10. |
| 5.9 | `LC_ALL=C.UTF-8` in front of every remote command | must | ongoing: each call | script | nothing (prefix) | lab both | same (v) | core | 04:68, 14:68, 21:221, 22:100, 25:97 | Changed: rec → must, a rule for the tool. The server needs no setting. `SendEnv=-LC_*` on the laptop has no effect (F33). Ruling R17, F44, F33. |
| N-116 | A full `PATH` in every script | must | ongoing: each call | script | first line of every script | verified | needed there: users get a path without `sbin` (v) | core | 19:128 | Otherwise `command -v ufw` says "missing" although it is there. |
| N-117 | Ask the system, not the name of the distribution | must | ongoing: each run | script | nothing | inference | the reason for this rule | core | 19:133 | `systemctl is-enabled ssh.socket`, `command -v`, `ssh -V`. The five real branches: 19:162-170. Ruling R18. |
| N-118 | Only POSIX options in remote commands | rec | ongoing: each call | script | nothing | verified | same (v) | ext | 21:297 | 26.04 has the Rust versions of most basic commands. |
| N-119 | Every package call runs without questions: variables behind `sudo env`, `confdef` and `confold`, stdin closed | must | ongoing: each call | script | nothing (prefix and options) | lab both | same (v) | core | 04:76 |  |
| N-120 | Write server files as a temporary file in the same folder, check, then `mv`. Never `install /dev/stdin` | must | ongoing: each call | script | nothing (method) | lab both | good practice, the traps of 26.04 do not exist (v) | core | 01:91, 15:60 | On 26.04 the pipe form works only the first time. How: 15:464-482. **Test pending:** B7. |
| N-121 | Secrets only on stdin. Never in arguments, logs or error texts | must | ongoing: each call | script | nothing | lab (client) | same (o) | core | 13:86, 15:61 | `sudo` writes its command line to the log for good. |
| N-122 | Files with secrets have mode 0600 from the first byte, their folder 0700 | must | ongoing: each run | script | nothing (mode at creation) | lab (V1's code) | n/a | core | 13:85, 24:49 | V1 writes first and limits afterwards. |
| N-123 | A check command after every step, with three answers: yes, no, could not tell | must | ongoing: each run | script | nothing (check) | lab both | same (o) | core | 15:59 |  |
| N-124 | A second run changes nothing | must | ongoing: each run | script | nothing | verified | same (o) | core | 17:67 | **Test pending:** D6. |
| N-125 | A mark "reload pending" before a config file is replaced | rec | ongoing: each change | script | file `/run/<tool>/reload-<service>` | inference | same (o) | ext | 17:68 | Otherwise a run that breaks off leaves a new file that no service has read. |
| N-126 | Honest end of every run: "Nothing was changed", "Half done: run again, or delete the server", or "NOT hardened" after a rollback | must | ongoing: each run | script | text | own | n/a | core | 16:104, 24:52 | A rollback removes only the file of its own step. The tool then stops. |
| N-127 | Nothing that must survive a restart goes to `/tmp` | must | ongoing: each run | script | nothing | verified | 13: in memory, 12: emptied at boot (v) | core | 19:135 |  |
| N-128 | Say in each written file who wrote it, without names, addresses or secrets | rec | once | script | comment line in each file | own | same (o) | ext | 24:73 |  |
| N-129 | Strict test of every unit file: `systemd-analyze --recursive-errors=no verify <unit>` | must | ongoing: each change | script | nothing (check) | lab, systemd 252 to 259 | same (v) | core | 20:78 | The plain form returns 0 for typing mistakes. |
| N-130 | Prove that the running process has the new settings | rec | ongoing: each change | script | nothing (check) | lab, systemd 252 to 259 | same (v) | ext | 20:79 | `systemctl show` prints new values before the restart. |
| N-131 | Ask systemd for one unit per call, `LoadState` first | must | ongoing: each call | script | nothing | lab, systemd 252 to 259 | same (v) | core | 20:80 | `is-active A B` returns 0 when only one of them is active. The SSH unit is `ssh`: on 24.04 the name `sshd` does not always exist (20:156). Ruling F39. |
| N-132 | Never `systemctl revert` | must | ongoing: each call | script | nothing | lab, systemd 252 to 259 | same (v) | core | 20:93 | It also deletes drop-ins of the provider. |
| N-133 | Two dry runs that are none: never `ufw --dry-run` with `enable`, `disable`, `logging` or `reset`, never `unattended-upgrade --dry-run` in a check | must | ongoing: each call | script | nothing | lab both | same (v) | core | 02:100, 03:88 | Both change files. |
| N-134 | Read logs only from the journal, logins with `journalctl -u ssh` | rec | ongoing: each run | script | nothing | verified | 13 like 26.04 (v) | ext | 21:295, 23:102 | Minimal images have no log files, 26.04 has no `last`. |
| 9.5 | Own jobs as systemd timers, with a time limit, a random time for each server, and a tested date line | must, if the tool brings an own timer | once | built-in | timer and service | lab, systemd 252 to 259 | same, no `cron` in the image (v) | ext | 09:60, 20:74, 20:81, 20:84, 21:263, 21:281 | Changed: no timer for its own sake: in the core there is none. `systemd-analyze calendar '<value>'` finds a wrong date, `verify` does not. How: 20:333-420. |
| N-135 | Plan mode: show every change and every command before anything runs | rec | once | script | text | verified | n/a | ext | 17:66, 24:76 | Cannot be exact for steps that depend on earlier ones. |
| N-136 | A log of every run on the laptop, secrets removed, address masked for bug reports | rec | ongoing: each run | script | file on the laptop, 0600 | own | n/a | ext | 15:64, 24:75 |  |
| N-137 | Windows: files as UTF-8 without byte order mark, only the user may write | must, native Windows only | once | script | nothing (method) | verified | n/a | ext | 14:69 | **Author decides (Q23):** native Windows comes later. |

## Project rows: nothing to do on the server

They belong to the repository, not to a run. Profile "–" means neither core nor extended.

| ID | Item | Rating | When | Who | The tool generates | Evidence | Debian | Profile | Sources | Remark |
|---|---|---|---|---|---|---|---|---|---|---|
| N-138 | No secret, no default password and no sample value in the source that could become real. A missing value stops the run | must | once | script | test in the repository | verified | n/a | – | 24:45, 24:46 |  |
| N-139 | No default decoy site in the tool, and none ready to copy in the documentation | must | once | human | nothing | verified | n/a | – | 24:48 | A shared decoy ties all servers together. |
| N-140 | No channel from the project to running servers: no reports, no list of servers, no list download | must | ongoing | human | nothing | verified | n/a | – | 24:68 | **Author decides (Q20):** yes, drop the scheduled download from the roadmap. |
| N-141 | Protect the project account: passkey, rules for `main` and tags, releases that cannot be changed, no long-lived tokens | must | once | human | nothing | verified | n/a | – | 24:69 | About one hour. **Author decides (Q20):** yes. |
| N-142 | Wait seven days before the pin moves to a new Xray release, except for a hole that this setup reaches | rec | ongoing | human | value: version and hash | verified | n/a | – | 24:70 | **Author decides (Q21):** yes. |
| N-143 | Register the name on PyPI, or say in the README that the tool is not there | rec | once | human | nothing | verified | n/a | – | 24:71 | **Author decides (Q20):** yes. |
| N-144 | Keep the list of dependencies empty | rec | ongoing | human | nothing | verified | n/a | – | 24:72 | **Author decides (Q20):** yes. |
| N-145 | Four short texts: what the server knows about its users, what the tool does not do, the one address of the project, how to report a hole | rec | once | human | texts: README, `SECURITY.md` | verified | n/a | – | 13:94, 16:105, 16:106, 24:79 | Drafts: 13 section 10, 16 section 10, 24 section 9. |
| N-146 | A page "what we skip and why", with the versions of the benchmarks | rec | once | human | page of the documentation | verified | n/a | – | 10:52 | The table below is a start. |
| N-147 | No compliance claim, no score, no copied benchmark text | must | ongoing | human | nothing | verified | n/a | – | 10:53 |  |
| N-148 | No code from repositories without a licence or with one that does not fit | must | ongoing | human | file `THIRD_PARTY.md` | verified | n/a | – | 16:107 |  |
| N-149 | Tests: a fake runner for the code, and real runs on virtual machines from the official images every week | rec | ongoing | script | test files, a CI workflow | verified | n/a | – | 15:65, 17:73 |  |

## Merged round-1 items: they live on inside another row

| ID | Item | Goes into | Why | Sources |
|---|---|---|---|---|
| 4.15 | fail2ban jail for sshd | 4.14, left out | Without the tool there is no jail. For somebody who installs it anyway: name `nftables` in the same install command, or it bans nobody, and install it last. 21:201, 22:92 and 23:95 ("rec") are overruled. Ruling R2. | 02:89, 02:105, 02:106, 10:56, 11:66, 19:104, 21:201†, 22:92†, 23:95†, 25:90 |
| 4.16 | fail2ban ban action | 4.14, left out | Same reason. 22:93 and 23:96 ("rec") are overruled. Ruling R2. | 02:90, 11:66, 19:105, 21:203, 22:93†, 23:96†, 25:90 |
| 4.17 | fail2ban ban times and `dbpurgeage` | 4.14, left out | Same reason. If fail2ban is used, the default of one day is the better value. | 02:91, 11:66, 13:64, 25:90 |
| 4.18 | fail2ban `ignoreip`, and how to lift a ban | 4.14, left out | Same reason. No ban, nothing to lift. | 02:92, 11:66, 22:94, 23:97, 25:90 |
| 4.19 | fail2ban recidive jail | 4.14, left out | It bans on all ports, 443 included. | 02:93, 11:66, 21:205, 22:95 |
| 4.20 | sshguard or CrowdSec | 4.14, left out | sshguard blocks 443 too, CrowdSec adds a third party. | 02:94, 11:66 |
| 9.16 | Does fail2ban work? | 4.14, left out | Nothing to check without it. Ruling F45. | 09:71, 11:69, 21:271, 25:116 |
| 4.22 | Docker opens ports behind ufw's back | N-171, left out | There is no Docker on this box. | 02:96 |
| 5.5 | kdump check | 1.4, the inventory | Only ISO installations have it. One line: `cat /sys/kernel/kexec_crash_size` prints `0`. Ruling F43. | 04:64, 21:213, 23:99, 25:94 |
| 7.9 | Account checks: only root has UID 0, no unknown login shells | 1.4, the inventory | True on both images. Worth a look only on images that a provider built. | 10:61, 21:255 |
| 8.7 | Only one capability for Xray | 8.6, the sandbox | One line of the same file. Rating goes from opt to must with it. Ruling F23. | 08:66, 25:110 |
| 9.7 | Disk and inodes | N-092, the read-only check | A line, no alarm. The causes are removed in step 8. SSH and Xray survive a full disk. **Test pending:** E8. | 09:62, 18:67, 25:114 |
| 9.8 | Memory, swap, killed programs | N-092, the read-only check | A line, no alarm. | 09:63, 18:68, 25:113 |
| 9.13 | Time sync is lost | N-092, the read-only check | A line, no alarm: compare with the clock of the laptop. | 09:68, 18:69, 25:113 |
| 12.5 | Approve new Xray versions | 9.18 | Nobody upgrades on the server. The author moves the pin once for everybody. Ruling R10. | 18:75, 25:117 |

## We do not do this, because … (round-1 items)

| ID | Item | Final | Because | Sources |
|---|---|---|---|---|
| 2.8 | Fixed times for the daily update timers | leave out | A fix would come 4 hours earlier on average (14 instead of 18). Not worth two more files and one timetable for all servers. Ruling F6. | 03:67, 20:64, 21:151, 23:66, 25:75 |
| 2.10 | Ubuntu Pro | leave out | The token is one more secret, and without fail2ban no package of this list is in `universe` (10:332-352). Ruling F41. | 03:69, 19:84, 21:155, 25:77 |
| 2.11 | Livepatch | leave out | It came 20 days after the fixed kernel in the case that counted, and it hides the restart flag. The automatic restart does the job. | 03:70, 11:48, 19:85, 24:54 |
| 3.10 | Edit `50-cloud-init.conf` | leave out | `00-hardening.conf` wins anyway, whatever that file says. Ruling R4. | 01:77, 05:60, 19:90, 21:169, 22:77, 23:76, 25:82 |
| 3.13 | SSH crypto file | option, off | No attack is known that it stops, the CIS lists equal the defaults (note 10), and a fixed list marks the server. The "rec" in 01:82, 21:173, 22:80 and 23:79 is overruled. Ruling R1. **Author decides (Q5):** off, an option at most. | 01:82†, 10:54, 11:67, 16:77, 19:93, 21:173†, 22:80†, 23:79†, 24:58, 25:83 |
| 3.15 | `ssh-audit` | leave out | It mainly measures the crypto file that is left out. For the tool's own tests, once per release. Ruling R1. **Test pending:** D8. | 01:84, 10:55, 11:67, 22:81, 23:80, 25:84 |
| 3.16 | Another SSH port | leave out | No protection, only fewer log lines. A fixed odd port names the tool, and Ubuntu needs an extra step for the socket. **Author decides (Q17):** not offered. **Test pending:** B2. | 01:85, 11:67, 16:78, 19:95, 20:67, 21:177, 22:82, 23:81, 24:59 |
| 3.20 | Second factor for SSH, FIDO2 keys, certificates | leave out | Not looked at again. A key with a passphrase is enough for a box without data. | 01:97 |
| 4.9 | `ufw limit` for SSH | leave out | Useless against somebody who knows it, and it hits the tool's own logins. | 02:83, 21:195, 22:90, 23:91 |
| 4.14 | fail2ban or another tool against password guessing | leave out | Passwords are off, so there is nothing to guess. It would be one more program that reads text of strangers as root, and the only package here from `universe` (10:332-352). Ruling R2. **Author decides (Q6):** not offered, one paragraph in the documentation. **Test pending:** C6. | 02:88, 10:56, 11:66, 25:90 |
| 5.2 | `vm.swappiness` | leave out | The default of 60 is right for SSD storage. | 04:61, 06:90, 25:93 |
| 5.3 | zswap or zram | leave out | The swap file does the job. zram needs a package of 113 MB on 24.04. | 04:62, 19:107, 21:209 |
| 5.4 | earlyoom, systemd-oomd, `OOMScoreAdjust` | leave out | They kill the largest program, and that is the running update. Ruling F43. | 04:63, 18:62, 21:211, 25:94 |
| 5.8 | Host name and `/etc/hosts` | leave out | `sudo` finds the name without the line. One rule stays: never use the tool's name as host name (24:669). Ruling F10. **Test pending:** C7. | 04:67, 05:63, 07:56, 21:219, 22:99, 25:96 |
| 5.12 | snapd: remove it? | leave out | It stops by itself while no snap is installed. | 04:70, 21:227 |
| 5.14 | Shorter login messages | leave out | They cost 0.1 to 0.4 s per login, and the tool shares one connection. Ruling F13. | 04:71, 21:231, 22:102, 22:114 |
| 5.15 | Shell comfort | leave out | Nobody logs in here. | 04:72 |
| 6.4 | Open-file limits for the whole server | leave out | Only `LimitNOFILE=` in Xray's unit counts. The usual lines lower the values. | 04:73, 06:77, 25:103 |
| 6.5 | "Security" kernel settings | leave out | Ubuntu has set most of them. The rest hardly helps with one network card. Two values are lower on Debian, both optional. Ruling R13. **Test pending:** A5. | 06:78, 06:79, 19:113, 20:69, 21:235, 22:105, 23:105, 23:106, 25:104 |
| 6.6 | `rp_filter` | leave out | 0, 1 and 2 behave the same with one network card. Ruling R13. | 06:80, 19:114, 21:237, 25:104 |
| 6.7 | `log_martians`, `accept_ra=0`, `tcp_timestamps=0` | never | The first fills logs, the second can cut off IPv6, the third slows the server under attack and marks it. | 06:81, 07:57, 21:239 |
| 7.4 | Remove packages that nobody needs | leave out | About 50 MB in all and no open port. Removing some of them takes others along. | 04:79, 21:247 |
| 7.5 | Block rare network modules | leave out | Helps only against somebody who already runs code here. The sandbox allows Xray only what it needs. Ruling F19. | 06:82, 10:59, 11:68, 21:249, 22:109, 25:107 |
| 7.6 | Block rare file system modules | leave out | Mounting needs root, and who is root needs no such bug. | 06:83, 10:59, 11:68, 21:251 |
| 7.7 | `/tmp` in memory | leave out | 26.04 and Debian 13 do it already. On the others there is no gain for this box. | 10:60, 19:116, 21:253 |
| 7.8 | `noexec` for `/dev/shm` | leave out | `nosuid` and `nodev` are set, `noexec` is not needed. | 10:60, 22:110, 23:111 |
| 7.11 | `umask`, `TMOUT`, `su`, login banners | leave out | Rules for servers with many users. An SSH banner would mark the server. | 10:63, 21:257 |
| 7.12 | Password ageing, PAM rules, own partitions, GRUB password, auditd, AIDE, scanners | never | Ageing locks the admin out, scanners load a small box, and nobody reads the reports. | 10:64 |
| 8.11 | `sockopt.tcpcongestion` in Xray's config | leave out | Not needed when BBR is the default of the server (6.1). | 06:84, 08:72 |
| 9.1 | Alert channel | leave out | A token on the server and a third party, for messages that nobody reads after a year. Ruling R19. | 09:56, 16:92, 25:112 |
| 9.2 | Mail from the automatic updates | leave out | It never reports a run that did not start, and it needs a mail program. | 03:71, 09:57, 25:113 |
| 9.3 | Uptime monitor from outside | leave out | It stays green while the VPN is dead. Ruling R19. | 09:58, 16:93, 25:112 |
| 9.4 | Heartbeat | leave out | The account at the service ends before the server does. Ruling R19. | 09:59, 16:94, 25:112 |
| 9.6 | Health framework with state | leave out | The status command replaces it. | 09:61, 25:114 |
| 9.10 | `OnFailure=` message | leave out | Without a reader a message does nothing. Ruling F45. | 09:65, 19:120, 20:76, 25:116 |
| 9.14 | Message at every login | leave out | Same reason. A slow or broken hook hits the admin. Ruling F45. | 09:69, 11:69, 19:122, 21:269, 25:116 |
| 9.17 | Summary of known holes (`pro cves`, `debsecan`) | leave out | Same reason. The automatic updates act without it. Ruling F45. | 03:74, 09:72, 11:69, 19:123, 21:273, 25:116 |
| 9.19 | List of software that apt does not update | leave out | It is Xray, and only Xray. Ruling F45. | 03:76, 09:74, 25:116 |
| 9.21 | Watch the connection table | leave out | Solved by 6.3. | 06:85, 09:76, 25:113 |
| 9.22 | vnStat and a traffic cap | leave out | The provider counts the traffic. | 09:77, 25:113 |
| 9.23 | Weekly digest | leave out | Nobody reads it. | 09:78, 11:69, 25:113 |
| 9.24b | Hardware watchdog | leave out | Ubuntu blocks all watchdog drivers, and 24.04's cloud image lacks the module. The other half of 9.24 is a row in step 8. Ruling R13. | 09:79, 21:275, 25:118 |
| 9.25 | Lynis every month, `debsums`, `dpkg --verify` | leave out | Blind to the faults that matter, and root can fake the result. | 09:80, 10:65, 11:69, 25:113 |
| 9.26 | Netdata, node_exporter, Monit | leave out | More programs, more ports, nobody who looks. | 09:81 |
| 10.1 | Snapshots at the provider | leave out | They hold all secrets, outlive the server, bring old holes back and cost money every month. Ruling F27, F48. | 09:82, 12:53, 13:72, 25:119 |
| 11.2 | Lynis before and after | leave out | For the tool's own tests, not for each user. **Test pending:** D8. | 09:86, 10:66, 25:121 |
| 12.1 | Monthly and quarterly review | leave out | Nobody will do it. Five tasks are left for a person: 18:768-776. | 09:87, 18:73, 25:122 |
| 12.4 | Read security advisories | leave out | Not a task for the user. The author reads them before he moves the pin. | 11:69, 19:126 |
| 12.8 | Access review and new keys on a schedule | leave out | The rebuild replaces everything. | 09:91, 13:74, 25:122 |
| 12.9 | Upgrade to the next release | leave out | Build a new server instead. Ruling F47. | 15:53, 19:127, 21:277, 25:124 |

## We do not do this, because … (new items)

| ID | Item | Final | Because | Sources |
|---|---|---|---|---|
| N-150 | `fq` as the default queue, and a file that loads modules for BBR | leave out | BBR paces without it, the kernel loads the module itself, and on 26.04 the setting never reaches the network card. 08:67 is overruled. Ruling R12. **Test pending:** A5. | 06:74, 08:67†, 23:107 |
| N-151 | "Network optimisation" lists and larger buffers | never | Mostly the defaults of today, some lines lower the limits, and big buffers mark the server. | 06:93, 06:94 |
| N-152 | `kernel.panic_on_oops = 1` | leave out | It can turn a limping server into one that restarts for ever. | 06:87 |
| N-153 | A foreign kernel for BBRv3 | never | One more trusted download, outside the automatic updates. | 06:95 |
| N-154 | Extra boot parameters | leave out | `mitigations=off` and `lockdown=` bring nothing here. | 06:96 |
| N-155 | The newer HWE kernel on 24.04 | leave out | It got its fixes later in December 2026, and it changes its version every six months. | 03:92 |
| N-156 | Edit the network configuration, `netplan apply`, `netplan try` | never | The server already follows the provider. Every repair by a tool can cut the only way in. | 07:59 |
| N-157 | Own DNS settings for the server: `DNS=`, `FallbackDNS=`, encrypted DNS, unbound | never | The fallback never steps in, and encryption hides little from a provider that sees the traffic itself. | 07:61 |
| N-158 | A general filter for outgoing traffic | never | It stops the proxy at once, and lists of mirror addresses go stale and stop the updates. | 07:70 |
| N-159 | Set the MTU | leave out | The image takes the provider's value. The safety net is 6.2. | 07:71 |
| N-160 | An own reverse DNS name | leave out | It would link the server to you. | 07:72 |
| N-161 | Unusual answers: `default reject`, no ping, a fixed odd SSH port | never | Plain ufw looks like any cloud server. These would mark it. | 02:110 |
| N-162 | Edit `/etc/ufw/sysctl.conf` or `IPT_SYSCTL` | never | ufw's nine values are good, and an edited packaged file asks questions at an upgrade. 21:299 is overruled. Ruling F20. | 02:103, 21:299† |
| N-163 | One generated nftables file instead of ufw, with a trial firewall that opens again by itself | option, off | Same protection and easier to check, but fewer people know it. **Author decides (Q4):** ufw. | 02:112, 02:113 |
| N-164 | Close the SSH listener for the host machine (vsock) on 26.04 | leave out | Only the provider's host machine reaches it, and the provider can read the disk anyway. **Test pending:** C7. | 02:111, 21:293 |
| N-165 | Back to a plain `ssh.service` on Ubuntu | leave out | The socket works, and changing it has never been tested. **Test pending:** B10. | 01:86 |
| N-166 | `PerSourcePenaltyExemptList` with your own address | leave out | Home addresses change, and older sshd versions refuse the whole file. | 01:92 |
| N-167 | A sudo rule for one hour | never | A weak moment that can stay for ever when the run breaks off. If somebody does it anyway: with the `r!` line of 20:302-309. Ruling F29. **Test pending:** B9. | 01:95, 20:85 |
| N-168 | An own certificate authority for host keys | leave out | Not worth it for one to three servers. | 14:72 |
| N-169 | `cloud-init clean`, `manual_cache_clean`, `datasource_list: [None]`, masked units | never | Each looks like a softer way than 5.13 and fails in a different case. | 05:64 |
| N-170 | Remove the provider's agents | leave out | The provider's account can do more than the agents. | 12:68 |
| N-171 | Docker, a container runtime, or an updater that fetches foreign code as root | never | One lost account at the source would then reach all servers. Docker also opens ports behind ufw's back (4.22). | 16:103 |
| N-172 | `update-geodata` | never | It adds 172 MB and cannot be pinned. The list that V1 needs is in the bundled file. | 08:75 |
| N-173 | A rule against file sharing | leave out | It stops 2 of 7 forms. One sentence to the users does more. | 13:80 |
| N-174 | Traffic monitoring, statistics per user, content filters | never | They would create the very data that this box avoids. | 13:82 |
| N-175 | A timer that updates Xray | never | An old server accepts all newer apps, but a new server refuses old ones: that locked users out twice in six months. The pin is 8.2. Ruling R10. **Author decides (Q8):** never a timer. | 18:81, 24:66 |
| N-176 | A watchdog that restarts Xray or the server | never | A dead decoy turns it into a loop of restarts. | 09:98, 20:94 |
| N-177 | Switch the statistics of `sysstat` off on 26.04 | leave out | Harmless, small, and only on standard images. | 21:291 |
| N-178 | `check-support-status` on Debian 12 | leave out | No new server on Debian 12. | 19:137 |

## Counts

A row is one line of the tables. Conditional ratings ("must, Debian only") count under their first word.

**Rows by rating and profile**

| Rating | core | ext | project (–) | Sum |
|---|---|---|---|---|
| must | 129 | 2 | 6 | 137 |
| rec | 16 | 46 | 6 | 68 |
| opt | 1 | 32 | 0 | 33 |
| **Sum** | 146 | 80 | 12 | 238 |

**Where they come from**

| Group | Number |
|---|---|
| Rows in the `## Checklist rows` sections of notes 01 to 25 | 903, all of them mapped |
| Round-1 items | 151 |
| — kept as they are | 20 |
| — kept with a correction (three of them split in two) | 67 |
| — merged into another row | 15 |
| — left out | 49 |
| New items | 178 |
| — rows for the server or the tool | 137 |
| — rows for the project itself | 12 |
| — left out on purpose | 29 |

**Who does the work (first word of the column):** built-in 59, script 134, human 45.

**In the core** 79 of 146 rows generate nothing: they are checks, rules for the tool, or steps for a person.

**Rows by step**

| Step | About | core | ext | All |
|---|---|---|---|---|
| P | before the run, at the provider | 12 | 5 | 17 |
| 1 | laptop, host key, first look | 18 | 10 | 28 |
| 2 | log in | 2 | 2 | 4 |
| 3 | cloud-init | 4 | 0 | 4 |
| 4 | admin user | 7 | 0 | 7 |
| 5 | close SSH | 9 | 2 | 11 |
| 6 | small package run | 8 | 2 | 10 |
| 7 | firewall | 9 | 4 | 13 |
| 8 | files that the upgrade needs | 16 | 13 | 29 |
| 9 | full upgrade | 1 | 1 | 2 |
| 10 | boot image check | 1 | 0 | 1 |
| 11 | first restart | 2 | 0 | 2 |
| 12 | Xray | 14 | 9 | 23 |
| 13 | clean up, automatic reboot on | 3 | 1 | 4 |
| 14 | last restart and checks | 8 | 3 | 11 |
| S | status check, run later | 3 | 8 | 11 |
| L | later, for a person | 6 | 7 | 13 |
| T | teardown | 3 | 3 | 6 |
| R | rules for the tool | 20 | 10 | 30 |
| X | the project itself | 0 | 0 | 12 |
| **Sum** |  | 146 | 80 | 238 |

**Why the core has 146 rows and not 50.** Notes 17 and 24 count round-1 items only (17:697, 24:571). All of theirs are in here. The core holds 68 round-1 items. The other rows are new, and most of them are small: one line in a file, a check, or a rule that only the code sees. The steps that change the server (3 to 13) have 74 core rows, and 49 of them write or run something.

**Open points**

| Group | Rows | Of these in the core |
|---|---|---|
| The author must decide (24 questions) | 41 | 23 |
| A test of note 25's plan is pending | 85 | 53 |
| Only an extra test (notes 10, 12, 13) is pending | 15 | 9 |

**Debian.** No row was run on Debian. This is what stands behind the column:

| Evidence for Debian | Rows | Of these in the core |
|---|---|---|
| Documents or package sources only (v), third parties included | 92 | 67 |
| Documents, and somebody asks for a test on a real server (t) | 21 | 17 |
| Own knowledge only, not looked up (o) | 60 | 28 |
| Does not exist there | 4 | 0 |
| Not about the server's system (n/a) | 61 | 34 |

So 173 rows are not proven on Debian, 112 of them in the core.

**Best evidence on Ubuntu**

| Evidence | Rows | Of these in the core |
|---|---|---|
| lab, both Ubuntu releases | 99 | 72 |
| lab, one Ubuntu release (or one in full) | 10 | 8 |
| lab, other set-ups: network namespaces, the client, single programs | 40 | 21 |
| verified, single commands in the lab | 8 | 5 |
| verified in documents or source code | 63 | 32 |
| own knowledge or inference | 18 | 8 |

## Index 1: where each round-1 item went

| Phase | Kept | Kept with a correction | Merged | Left out |
|---|---|---|---|---|
| 0 Before you buy | 0.1, 0.4 | 0.2, 0.3, 0.5 | – | – |
| 1 First contact | 1.6 | 1.1, 1.2, 1.3, 1.4, 1.5 | – | – |
| 2 Updates | – | 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.9 | – | 2.8, 2.10, 2.11 |
| 3 Access | 3.2, 3.4, 3.5 | 3.1, 3.3, 3.6, 3.7, 3.8, 3.9, 3.11, 3.12, 3.14, 3.17, 3.18, 3.19 | – | 3.10, 3.13, 3.15, 3.16, 3.20 |
| 4 Firewall | 4.3, 4.4, 4.5, 4.6, 4.7, 4.11 | 4.1, 4.2, 4.8, 4.10, 4.12, 4.13, 4.21 | 4.15, 4.16, 4.17, 4.18, 4.19, 4.20, 4.22 | 4.9, 4.14 |
| 5 System | 5.7 | 5.1, 5.6, 5.9, 5.10, 5.11, 5.13 | 5.5 | 5.2, 5.3, 5.4, 5.8, 5.12, 5.14, 5.15 |
| 6 Kernel and network | 6.2 | 6.1, 6.3, 6.8 | – | 6.4, 6.5, 6.6, 6.7 |
| 7 Attack surface | 7.1 | 7.2, 7.3, 7.10 | 7.9 | 7.4, 7.5, 7.6, 7.7, 7.8, 7.11, 7.12 |
| 8 Xray | 8.1, 8.4, 8.12 | 8.2, 8.3, 8.5, 8.6, 8.8, 8.9, 8.10 | 8.7 | 8.11 |
| 9 Monitoring | – | 9.5, 9.9, 9.11, 9.12, 9.15, 9.18, 9.20, 9.24 | 9.7, 9.8, 9.13, 9.16 | 9.1, 9.2, 9.3, 9.4, 9.6, 9.10, 9.14, 9.17, 9.19, 9.21, 9.22, 9.23, 9.25, 9.26 |
| 10 Backups | – | 10.2, 10.3 | – | 10.1 |
| 11 Final checks | – | 11.1 | – | 11.2 |
| 12 Routine | 12.6, 12.7 | 12.2, 12.3 | 12.5 | 12.1, 12.4, 12.8, 12.9 |
| **Sum: 151** | 20 | 67 | 15 | 49 |

3.7, 9.24 and 11.1 are split into `a` and `b`. 9.24b (the watchdog) is left out.

## Index 2: pending tests and their rows

When notes 27 to 32 are finished, apply each result to these rows. The test IDs are those of note 25, section 3 (25:506-688).

| Test | What it does | Rows |
|---|---|---|
| A1 | daily update on a small 26.04 | 0.5, 5.1, N-002, N-052 |
| A2 | cut-off boot image, and the way back to the older kernel | N-052, N-064 |
| A3 | no boot image at all | N-068 |
| A4 | two mistakes in `/etc/fstab` | 11.1b, N-051 |
| A5 | kernel settings after a real boot | 6.1, 6.2, 6.3, 6.5, N-059, N-060, N-061, N-150 |
| A6 | kernel crash | 9.24a |
| A7 | reboot while apt works | N-056, N-069 |
| A8 | restart after 30 days, short form | N-065 |
| B1 | rollback timer as root | 3.8 |
| B2 | sshd changes that go wrong | 3.8, 3.9, 3.11, 3.16 |
| B3 | firewall without the SSH rule | 3.8, 4.8 |
| B4 | new instance ID on 26.04 | 3.1, 3.17, 3.18, 5.13 |
| B5 | emergency shell with a locked root | 3.7b, 3.17 |
| B6 | interrupted or hanging updates | N-056, N-057, N-058 |
| B7 | remote commands, long jobs | N-067, N-114, N-120 |
| B8 | first contact | 1.3, 3.6, N-007, N-113 |
| B9 | timers with a date, `r!` line | N-066, N-167 |
| B10 | plain `ssh.service` | N-165 |
| C1 | which check and which repair | 4.8, N-047, N-048, N-096 |
| C2 | firewall file that cannot be loaded | 4.11, N-049 |
| C3 | IPv6 between two machines | 4.7, 6.8, N-036, N-047 |
| C4 | copy with another network card | 5.13, N-101 |
| C5 | the two extra rules | 4.21, N-049 |
| C6 | fail2ban | 4.14 |
| C7 | small ones: vsock, name lookup, `PerSource` | 5.8, N-036, N-164 |
| D1 | inventory on a minimal image | 1.4 |
| D2 | the whole order in one run | 2.1, 2.2, 11.1a, 11.1b, N-092, N-111 |
| D3 | first kernel update on a minimal image | N-052, N-068 |
| D4 | edited packaged file | 2.1, 2.5 |
| D5 | one night without anybody | 2.3, 2.7, N-111 |
| D6 | second run | N-086, N-124 |
| D7 | status check under load | 9.12, N-092 |
| D8 | audit tools | 3.15, 11.2 |
| D9 | reboot while apt works, minimal 26.04 | N-069 |
| D10 | proof through the console | 3.7b |
| E1 | Xray by own steps | 8.2, 8.3, 8.6 |
| E2 | busy port, kills | 8.5 |
| E3 | address list and bind rules | N-071, N-072 |
| E4 | does the TLS test tell the truth | 9.9, 9.20, N-082 |
| E5 | BBR and MPTCP on the running service | 6.1, N-060 |
| E6 | memory limit with swap | 8.8 |
| E7 | broken config, dead decoy | 8.9, 9.20, N-073 |
| E8 | full disk | 9.7 |
| E9 | new server with old keys | 10.2, N-075 |
| E10 | own public address | N-079 |

**Extra tests that are not in note 25's plan.** Notes 10, 12 and 13 ask for them (the numbers T10 and T12 are mine). Those with a rented server, a phone or Debian cannot run in this lab.

| Test | What it does | Asked in | Needs | Rows |
|---|---|---|---|---|
| L1 | ufw's log with real phones | 13:723 | a rented server and phones | 4.10 |
| L2 | search the whole server for traces of a user | 13:724 | the lab | 8.10 |
| L3 | the three lines in Xray's drop-in | 13:725 | the lab | 7.2, 8.8 |
| L4 | teardown commands | 13:726 | the lab | N-109 |
| L5 | phone apps with a dead link | 13:727 | a rented server and phones | N-074, N-102, N-106 |
| L6 | decoy behind a CDN as a relay | 13:728 | any network with a CDN | N-073 |
| T10-1 | status check against Lynis on a server broken in six ways | 10:501 | the lab | N-092 |
| T10-2 | Lynis renews the stamp of the updates | 10:502 | the lab | none, the item is left out |
| T10-3 | OpenSCAP: AppArmor, boot loader, clock | 10:503 | the lab | 5.6, 7.1 |
| T10-4 | OpenSCAP on Debian | 10:504 | a Debian server | none, the item is left out |
| T10-5 | apt's trust switches on Debian | 10:505 | a Debian server | N-020 |
| T10-6 | HTTPS sources with a wrong clock | 10:506 | the lab | N-045 |
| T12-1 | Hetzner, with and without a key | 12:712 | a rented server | 1.1 |
| T12-2 | OVHcloud VPS | 12:713 | a rented server | 1.1 |
| T12-3 | Oracle on arm64 | 12:714 | a rented server | 4.1 |
| T12-4 | Vultr with Debian 13 | 12:715 | a rented server | 4.1 |
| T12-5 | 443 closed in a panel | 12:716 | a rented server | N-008, N-028 |
| T12-6 | password reset with cloud-init off | 12:717 | a rented server | 5.13 |

## Index 3: questions for the author and their rows

The questions with all evidence stand in note 25, section 4 (25:750-824). The last column is the default that this list uses.

| Question | About | Rows | Default |
|---|---|---|---|
| Q1 | All updates, or only security? | 2.4 | both. With another SSH port only security |
| Q2 | When may the server restart by itself? | 2.7 | `now`. An hour after 07:00 with a random minute as a setting |
| Q3 | The way back after a lockout | 3.7b | no console password, said before the start |
| Q4 | ufw or one nftables file? | 4.2, N-163 | ufw |
| Q5 | What may the sshd file change besides the locks? | 3.9, 3.13, N-036 | the locks and the `PerSource` pair, no crypto file |
| Q6 | Offer fail2ban at all? | 4.14 | no, one paragraph in the documentation |
| Q7 | Who downloads Xray? | 8.3 | the laptop |
| Q8 | A command that upgrades Xray? | N-103, N-175 | no command, never a timer |
| Q9 | Where are the secrets made, and is there a copy? | 10.2, N-075 | on the server, "keep keys" as an option that is off |
| Q10 | Does the `dns` section stay? | N-076 | no `dns` section |
| Q11 | Which dates, and what happens on them? | 12.2, N-066, N-089 | rebuild after six months, the month in the link name, closing by itself as an option that is off |
| Q12 | How small may the server be? | 0.5 | 26.04 from 1 GB, 512 MB only with 24.04, always with swap |
| Q13 | How large is the core? | 3.1, 3.17, 3.18, 6.1 | one profile, with 3.1, 3.17, 3.18 and BBR |
| Q14 | Fallback kernel and 30-day restart? | N-064, N-065 | off until tests A2 and A8 have passed |
| Q15 | One restart or two? | 11.1a, 11.1b | two |
| Q16 | Which releases? | 0.5 | 24.04 and 26.04 now, Debian 13 after a test, no new server on Debian 12 |
| Q17 | Another SSH port? | 3.16 | not offered |
| Q18 | Own admin user or the image's? | 3.3 | own user, the name is asked |
| Q19 | Remove rsyslog, how long do logs stay? | 5.10, N-062 | remove it, 14 days |
| Q20 | The project itself | N-140, N-141, N-143, N-144 | yes to all four points |
| Q21 | When does the pin move? | 8.2, N-142 | v26.11.9 for this round, then look once by hand. Later wait seven days |
| Q22 | One user ID per person? | N-074 | yes, the default is one person |
| Q23 | Native Windows or only WSL 2? | N-011, N-137 | WSL 2 first |
| Q24 | Ask for a second key? | 0.4 | ask once, "none" is fine |

Note 25 asks for the first answers to Q3, Q9, Q10, Q11, Q7 and Q1, because they change what the tool writes or what the user sees.

## What the core writes, installs and trusts

A short view for marking the rows. Only the core profile, on Ubuntu. Extended rows come on top.

| Where | What | Rows |
|---|---|---|
| Server, access | `/etc/sudoers.d/90-<admin>`, `~/.ssh/authorized_keys`, `/etc/ssh/sshd_config.d/00-hardening.conf`, two drop-ins `90-local.conf` for the emergency shell (needed on Debian), and for some minutes `/root/<tool>-rollback.sh` with its timer | 3.4, 3.5, 3.9, N-036, N-038, 3.8 |
| Server, cloud-init | `/etc/cloud/cloud.cfg.d/99-local.cfg`, `/etc/cloud/cloud-init.disabled` | 3.1, 5.13 |
| Server, updates | `/etc/apt/apt.conf.d/52unattended-upgrades-local`, `/etc/systemd/system/apt-daily-upgrade.service.d/10-repair.conf`, `/etc/systemd/system/apt-daily.service.d/20-<tool>.conf` | 2.3 to 2.7, N-055, N-056, N-057 |
| Server, system | `/swapfile` and its line in `/etc/fstab`, `/etc/dracut.conf.d/90-low-memory.conf` (26.04), `/etc/sysctl.d/99-zz-<tool>.conf`, `/etc/systemd/journald.conf.d/60-<tool>.conf`, `/etc/tmpfiles.d/00-no-btmp.conf` | 5.1, N-051, N-052, N-059, 6.1, N-060, 5.10, 5.11 |
| Server, Xray | program, two `geo*.dat` files, `xray.service`, the drop-ins `20-restart.conf` and `30-hardening.conf`, `/usr/local/etc/xray/config.json` | 8.2 to 8.6, 8.9 |
| Server, by command only | admin user, two ufw rules and ufw on, root locked, the image's user removed, rsyslog removed (standard images) | 3.3, 4.6 to 4.8, 3.17, 3.18, N-062 |
| Server, packages | `ufw`, `needrestart`, `unzip`, each only where it is missing. `sudo` on some Debian installations | 2.2, 2.9, 3.2, 4.3 |
| Laptop | the key pair, `~/.ssh/jerry/config`, one `known_hosts` file per server | 0.3, 3.6, 1.2 |
| **Trusted sources** | the distribution's signed package archive, and one Xray release zip with a hash that stands in the tool's source. Nothing else is fetched. No script from the internet runs, once test E1 has passed | 1.6, 7.10, 8.2, 8.3 |

**Cheap additions.** These recommended rows of the extended profile are only one line or one command more, and most of them go into a file that the core writes anyway: N-054, 6.2, 9.24a, N-071, N-078, N-083, 4.10, 4.21, 5.7. They are not in the core because notes 17 and 24 do not call them needed.

## Conflicts that the rulings of note 25 do not settle

### Rulings of note 25 that later notes touch

Notes 10, 12 and 13 were finished after note 25.

| # | Item | Note 25 and its sources | Later evidence | Stronger | This list |
|---|---|---|---|---|---|
| K1 | 4.10, ufw's log | F43: opt, leave it as shipped (25:358, 25:87, 02:84). "Nice" against full disks (24:623) | Off, rec (13:42-43, 13:63, 13:713) | **Note 13.** It ran the test. At the shipped level 10 of 40 late packets of a client reached the rule that writes the address. The other notes took the level from the man page | off, rec, extended. Test L1 |
| K2 | 5.10, journal | F11: opt, nothing. The days were left to topic 13 (25:326, 25:98, 25:814, 18:64) | 14 days and 200 MB, rec (13:66, 13:212-220, 13:714) | **Note 13**, with the file of note 20 (20:68, tested on four versions). Note 24 calls a limit needed (24:630) | rec, core, 14 days |
| K3 | 7.3, Apport | F18: the command, rec (25:333, 25:106, 22:108, 23:110). "Nice" (24:637) | opt, leave it (10:58, 13:69, 13:125) | **Notes 10 and 13**, by a little. They looked at what it does here: it ignores Xray while the core limit is 0, and holds nothing about VPN users. The reason of F18, one root program less, stays true | opt, extended, with the command of F18 |
| K4 | N-076, `dns` section | R19, Q10: no section, because a dead DNS account kills the VPN (25:777-780) | Two more reasons: it is one more party that sees all site names, and failed lookups write them to the disk (13:44, 13:70, 13:194-201, 13:715) | Both point the same way, and together they are strong | no section, must. Q10 stays with the author |
| K5 | N-173, file sharing | Left to topic 13 (25:705) | Not wanted: the rule stops 2 of 7 forms (13:80, 13:370-382, 13:716) | **Note 13**, tested | left out |
| K6 | 3.7b, console password | R5, Q3: open, default "none" | Optional: rescue and rebuild work without it, and many consoles cannot be used for it (12:11, 12:47, 12:691) | Note 12 supports the default | opt, extended. Q3 |
| K7 | 4.12, provider firewall | opt, own knowledge only (25:88) | opt, verified, and never a stateless one (12:24-25, 12:51) | **Note 12.** Same rating, better evidence, one new warning | opt, extended |
| K8 | 4.15, fail2ban | R2: opt, none | It is the only package of the list in `universe`, and no baseline asks for it (10:56, 10:332-352, 10:511) | Note 10 supports the ruling | left out. Q6 |
| K9 | 3.13, SSH crypto file | R1: off | The CIS lists for ciphers and key exchange equal the defaults, so the baselines are no argument for it (10:54, 10:199, 10:510) | Note 10 supports the ruling | off. Q5 |

### Disagreements that no ruling covers

| # | Item | One side | Other side | Stronger | This list |
|---|---|---|---|---|---|
| K10 | N-045, HTTPS for Ubuntu's package servers | opt (03:91, 03:650-654) | rec, "but it is close" (10:50, 10:484-490) | Open. Both name the same facts: it would have closed the apt hole on the network path, and a wrong clock then stops all updates | opt, extended. N-044 closes the known hole, and on a box without a reader a silent stop is the worse fault (inference) |
| K11 | 1.2, compare the host key also after a login with a key | Not needed, somebody in the middle cannot use a key login (12:43, 12:406, 14:407, own knowledge) | Always (11:57, 14:53, 16:67, 24:264, 24:590) | Open. The first side forgets that a false server would then get the VPN of this user (inference) | always pin. Compare where the console shows the fingerprint, else say that it was not compared |
| K12 | 7.2, core dumps | rec, a file for the whole server (19:115, 21:243, 22:107, 23:109) | opt, one line for Xray (10:58, 13:68). "Nice" (24:637) | The second side: tested, services write no dumps as shipped | opt, extended |
| K13 | 8.10, no logging of users | rec (08:70, 11:60) | must (13:70, 13:77, 24:651) | The second side: it decides whether the server keeps a diary, and it costs nothing | must, core |
| K14 | 7.4, fewer packages | rec or "nice" (21:247, 24:638) | nothing (04:79) | Note 04, tested: 50 MB and no port to win | left out |
| K15 | 7.7 and 7.8, `/tmp` and `/dev/shm` | rec (19:116, 21:253, 22:110, 23:111) | nothing (10:60, 24:640) | The second side: there are no local users | left out |
| K16 | 7.9, account check | rec, ongoing (21:255) | opt, once (10:61, 24:641) | The second side | one line of the inventory, 1.4 |
| K17 | 9.12, do updates run? | must (03:73, 09:67, 21:267) | "nice, in the audit" (24:654) | The first side: exit codes and logs look fine when updates have stopped. Both agree that nobody asks on a forgotten box | must inside the status command, no timer |
| K18 | N-092, status command | rec (09:92, 24:77) | must (17:65) | F51 says "build it" and gives no rating. The tool needs the checks for itself | must, core |
| K19 | N-043, `--error-on=any` | rec (15:63) | part of the ruled order (25:237) | The order: a refresh that failed in silence makes the next step useless | must, core |
| K20 | 1.4, when to look at the server | before the wait for cloud-init (25:232-234) | after it, "one call with facts" (12:646-649) | Both have a point: the first look changes nothing, but a running first boot can still change the facts | order of R8. Ask for locks, ports and rules again after the wait |
| K21 | 3.6, keep-alive | 30 s (23:92) | 15 s (14:61, 15:54) | The second side, tested against a client that hangs | 15 s, three times |
| K22 | 4.21, port 25 at OVHcloud | open, from a third party (07:523) | closed at the VPS line, from the provider's own FAQ of 2026-05-06 (12:52, 12:686, 13:711) | **Note 12** | The row does not change: `reject` is right in both cases |
| K23 | N-003, traffic quota | rec (12:64) | opt (13:84) | Equal evidence | rec, extended: a bill is a surprise that the user does see |
| K24 | 3.14, shared host keys | not in the core (17:690) | needed for copied images (24:614) | Both are judgements | core, but only where the keys are older than the server |
| K25 | N-164, SSH listener for the host machine on 26.04 | check for it, rec (21:293) | nothing (02:111, 24:698) | The second side: only the provider's own host reaches it | left out |
| K26 | 9.15, drift | rec (09:70, 22:85) | opt, nobody reads it (11:69) | Both are right: as a line of the status command it costs nothing | rec, extended |
| K27 | 12.4, security advisories | rec for the user (19:126) | nobody (11:69), or the author (24:667) | The second side | left out for users |
| K28 | 3.9, sshd's `LogLevel` | `VERBOSE`: a few lines more per login, and it shows refused keys (01:129, 01:799) | as shipped, `INFO` (13:25, 13:236) | The second side: `INFO` already logs which key came in (01:26), and nobody reads the rest | leave the line out |

### Small differences in the rating

No ruling covers these either, but they change nothing in what the tool does. First the rows where two notes rate the same point differently:

| Row | Lower rating | Higher rating | This list, and why |
|---|---|---|---|
| N-033 and N-041, wait for cloud-init and for the apt locks | rec (23:63) | must (05:57, 16:69, 22:65) | must. Nothing held a lock on the lab images, but some providers install packages during the first boot |
| N-038, emergency shell with a locked root | rec (01:88) | must (19:130) | must, because the core locks root (3.17) |
| 12.2, "rebuild by" date | rec (24:64) | must (03:77, 11:59, 17:64, 18:74, 19:124) | must. It is the only answer to an Xray that nobody updates |
| N-126, honest end of a run | rec (16:104) | must (24:52) | must. You have to know that a server is not hardened before you use it |
| 7.6, rare file systems | leave out (10:59) | opt (06:83, 11:68, 21:251) | leave out. Mounting needs root |
| 7.11, `umask` and banners | leave out (10:63) | opt (21:257) | leave out. There is one admin and no other user |
| 9.24b, hardware watchdog | opt, nothing (09:79) | opt, a file (21:275). R13 keeps it optional (25:118) | leave out. Ubuntu blocks every driver that it needs |

In the other rows the odd rating belongs to one detail that is now part of the row:

- N-013: ask the life span first (17:72). 3.6: the option `-F` (14:58). 1.4: the serial of the image (21:301). N-018: look at the running sshd (12:62). N-030: share all calls, few logins at a time (22:113, 23:84). 3.4: read what `sudo` prints (23:71).
- 8.2: the hash of the zip, which is the pin itself now (08:56). 11.1b: read the kernel values back (06:97). 9.20: the second test, only after a failure (09:75, 09:94). N-115: one more call with `-v` (14:67). 9.5: an own random time (20:84).
- N-138: refuse the sample values (24:46). N-059: no comment behind a value (21:287). N-151: one larger buffer (06:93).
- Three ratings belong to another row: the "opt" in 12:47 to the console password (3.7b), the "must" in 16:79 to the test before root is locked (3.7a), the "rec" in 09:100 to the CPU alert (N-098).
- N-050 and N-062 were split off from rows of note 25. The "must" there means the check of what listens (4.13, 25:89) and the `btmp` line (5.11, 25:99).

**Not a conflict, but nobody answers it:** how to find a decoy site that will exist for years (N-073). Note 18 asks topic 13 (18:80), and note 13 leaves it open (13:718).

## What nobody has verified

- **The whole order.** Nobody has run all steps in one go (D2) or seen a server update and restart itself without help (D5).
- **Xray by own steps** (8.3). Every single command was seen in the lab, the whole path never (E1). The hash of the arm64 file was never fetched (08:514).
- **Debian.** Nothing was run. 26 points are listed in 19:978-1003.
- **Real providers.** All facts come from documents. The lab had no provider network, no panel and no real IPv6.
- **The dead server after a cut-off boot image** comes from bug reports, not from an own boot (A1, A2, D3). The "must" of N-052 stands on it.
- **Laptops.** No Windows, no macOS and no phone was tested.
- **My own weighing.** The merging of rows, the profile marks and the choices in K1 to K28 are judgement. This topic ran no test and booted nothing.
