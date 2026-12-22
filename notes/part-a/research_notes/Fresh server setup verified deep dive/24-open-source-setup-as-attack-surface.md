# The open-source setup as attack surface: what an attacker gains from reading Jerry's code (topic 24, round 2)

Written 2026-12-22. Labels: **verified** (source read, with link or path), **lab-tested** (tested in this run: the `sshd` programs of both Ubuntu cloud images and two Xray versions, in private copies, on loopback only), **lab-tested (topic N notes)**, **own knowledge** (not checked). Jerry was read, not run. Attacks are described only as far as a defence needs it. Scope: one throwaway VPN box, set up once, then left alone.

## Summary for the report

**Answer to the author's question.** Reading Jerry's code gives an attacker the settings, not the keys. That is worth nothing as long as three things hold:

1. **No secret, default or fallback value in the source.** This is what really went wrong elsewhere. Dokploy's install script gave "nearly all" installations the same database password (CVE-2026-24840). A fixed fallback secret in the same product let strangers become admin (CVE-2026-45631). Jerry V1 is clean: user ID, REALITY keys, short ID and VLESS Encryption key are new at every run, from the system's random generator.
2. **No weak moment that the script creates.** Five matter: the first contact without a host key check, a slow upgrade while password login is still open, the first download with an old apt (CVE-2026-109518), a new cloud-init run (it brings root's password back), and secrets in command lines or readable files. Order and care close all five.
3. **No server that ages in silence.** This is the biggest risk, and it needs no knowledge of Jerry. CVE-2026-98432 (October 2026, critical) is a hole in Linux's TCP code that needs no login. Key-only SSH does not stop it. The updated kernel does, and only after a reboot. So automatic updates **with automatic reboot** are the most important setting of the whole list: "must", not "recommended".

**What makes Jerry's servers recognisable.** No panel, no web page, no own port: good, keep it so. Panels are how attackers find and hit thousands of servers at once (CyberPanel 2024: 21,761 reachable servers, about 400 left after one night). One part of round 1 does add a mark: the SSH crypto file. Every server with it shows one constant fingerprint. A current SSH client negotiates exactly the same with and without it (lab-tested). Make it optional, off by default. Leave out `DebianBanner no` for the same reason.

**The real danger of open source is not who reads it but who can write to it.** Jerry runs on the user's laptop first and as root on the server second. So: 2FA and protected, immutable releases on GitHub; no dependencies (V1 has none); Xray pinned by SHA-256 in the source; no script from the internet run as root; and no channel from the project to servers that are already running. The roadmap's scheduled download of a list from Jerry's repository would be such a channel: drop it.

**Xray on a forgotten box.** Pin it, sandbox it, print a "rebuild by" date and put it into the name of the client link. No automatic Xray updates by default. Offer them as an option with a waiting time, a test and a way back.

**Same on every server is fine** for file names, unit names, ports 22 and 443, firewall rules. Randomising those is theatre.

A README text ("security model and limits") is drafted in section 9. The licence (AGPL-3.0, sections 15 and 16) already excludes warranty and liability.

## Corrections to round 1

Errors, and advice that changes when the attacker knows the setup:

- Round 1 (01-access-ssh.md, item 14; 00-checklist.md, 3.9) said: `DebianBanner no` "Hides the distribution suffix in the version string", optional, cosmetic; the line is part of the recommended file | Correct: it hides only the package revision. The version (`OpenSSH_9.6p1`) and the algorithm fingerprint stay the same and still give the release away. A server without the suffix looks less like a stock Ubuntu server, not more. Leave the line out | Source: lab-tested (section 3)
- Round 1 (01-access-ssh.md, item 18; 00-checklist.md, 3.13) said: crypto drop-in "rec" | Correct: "opt". It creates one constant SSH fingerprint for every server with the same file and release, and it changes nothing that an OpenSSH 9.6 client negotiates with either Ubuntu release | Source: lab-tested (section 3)
- Round 1 (00-checklist.md, 2.7) said: automatic reboot is "rec" | Correct for a box nobody watches: must. A fixed kernel does nothing until the reboot. For CVE-2026-98432 the kernel packages came on 2026-11-10, Livepatch on 2026-11-30 | Source: https://ubuntu.com/security/CVE-2026-98432 and https://ubuntu.com/security/notices/USN-9022-1
- Round 1 (00-checklist.md) puts phase 2 (first full upgrade) before phase 3 (SSH lockdown) | Correct: lock SSH first. Otherwise a password login that the provider opened stays open during the longest step (722 s in the lab, emulated). The lab runs did it in this better order and it worked | Source: lab-tested (topic 22 notes, sections 2, 4, 5 and 9a)
- Round 1 (00-checklist.md, 8.2 and 8.3) said: install with `XTLS/Xray-install`, must | Correct: works, but it runs a script from a third repository as root, and it checks the zip only against a checksum from the same release page. Its nine commands can live in the tool (topic 8 notes, D14). Then only one file from outside is left, pinned by hash | Source: lab-tested and verified (topic 8 notes, D14, D15)
- Round 1 (05-network-xray-runtime.md, 5.19; 00-checklist.md, 9.18 and 12.5) said: a timer checks for new Xray versions, a person approves, must | Correct for this scope: nobody approves on a forgotten box, so this equals "never updated". Say so openly, and give the server a "rebuild by" date | Source: scope of round 2; section 5
- Round 1 (06-monitoring-backup.md, recovery steps) said: generate secrets on the laptop where possible | Better: generate the private keys on the server. Then the REALITY private key never travels and no copy lies on the laptop. Jerry's own roadmap already plans this | Source: `docs/v2-roadmap.md`; section 2
- Round 1 (01-access-ssh.md, item 4) writes the scanned host key to `/tmp/vps1.hostkey` on the laptop | Correct: a fixed name in a folder that every local user can write to. Use the tool's own folder with mode 0700 (`~/.ssh/jerry`, topic 14) | Source: own knowledge
- Round 1 (05-network-xray-runtime.md, facts table) said: v26.11.9 is the newest Xray | Since today there is `v26.12.22` (release files present at 16:00 UTC). In it `finalRules` prints a deprecation warning and still works. It also updates a library with a known hole that v26.11.9 still carries (CVE-2026-116591). Jerry's setup does not reach that code, so there is no hurry (section 5) | Source: `git ls-remote --tags https://github.com/XTLS/Xray-core`; https://raw.githubusercontent.com/XTLS/Xray-core/v26.12.22/infra/conf/freedom.go

Round-1 claims that rested on a third-party site or were unverified, now confirmed:

- Xray v26.10.10, v26.10.17 and v26.10.29 were pulled: the tags do not exist on 2026-12-22 (`git ls-remote`).
- v26.10.31 turns MPTCP off by default. The source names the reason: "due to CVE-2026-98432, MPTCP should be disabled by default" (https://raw.githubusercontent.com/XTLS/Xray-core/v26.10.31/transport/internet/system_listener.go).
- Moving the SSH port "adds no real security" (3.16): only 3% of HTTP and 6% of TLS services run on ports 80 and 443, so a service on an unusual port is nothing special for a scanner (https://www.usenix.org/conference/usenixsecurity21/presentation/izhikevich).

## Checklist rows

NEW | No secret, no default password, no fallback value in the source; if a value is missing, stop | must | once | script | value: every key, ID and password | verified (V1 does it) | A test searches the source for key-shaped strings. Section 2.
NEW | Refuse the sample values: no generated value may equal a `sample` in `command_schemas.py` | rec | once | script | value | verified (the samples hold a real key pair) | They are only printed in error messages today. A test keeps it that way. Section 2.
NEW | Generate the REALITY key pair, user ID, short ID and VLESS Encryption key on the server; send back only what the link needs | rec | once | script | value | verified (generators); own knowledge (the flow) | The private key never travels. Section 2.
NEW | No default decoy domain in the tool, and no ready-to-copy one in the docs | must | once | human | nothing | verified (V1 has none) | A shared decoy ties all servers together. Section 2.
NEW | Create secret files with their final mode, not write first and `chmod` later | must | once | script | file | verified (V1's `write_config`), lab-tested (mode 0644 in between) | V1 on the laptop: `output/config.json` is readable for others for a moment on the first run. Section 4.
NEW | Order: host key, key login, SSH lockdown, firewall, then upgrade, reboot, Xray last | must | once | script | nothing (order) | lab-tested (topic 22 notes, same order) | Closes the password door before the long step. Topic 17 says the same. Section 4.
NEW | Give the admin a console password only after `00-hardening.conf` is active, or make it long and random | rec | once | script | value: 20 or more letters and digits | own knowledge | Until then the server may still accept passwords over SSH. Section 4.
NEW | After a rollback: say "NOT hardened" and stop; a rollback removes only the file of its own step | must | ongoing | script | command | own knowledge | Someone on the network path can cut the connection and so cause a rollback. Section 4.
2.7 | Automatic reboot after updates | must | ongoing | built-in | file `52unattended-upgrades-local` | verified (CVE-2026-98432 timeline) | Raised from rec. Without it a fixed kernel waits for years. Section 5.
2.11 | Livepatch | opt | ongoing | built-in | nothing | verified | For CVE-2026-98432 it came 20 days after the kernel package. Not needed with 2.7.
NEW | `net.mptcp.enabled = 0` in the sysctl file | rec | once | built-in | file line | lab-tested | sshd (both releases) and Xray run as before. Closes one unused door, not the hole of October 2026 itself. Same item in topic 11. Section 5.
NEW | Random minute for the automatic reboot, for example between 02:00 and 05:00 | opt | once | script | value | own knowledge | Avoids that all servers vanish in the same minute. No security gain beyond that.
3.9 | `00-hardening.conf` without `DebianBanner no` | must | once | built-in | file | lab-tested | The line makes the server rarer and hides nothing useful. Section 3.
3.13 | Crypto drop-in | opt | once | built-in | file | lab-tested | Off by default. Changes the fingerprint, not the negotiated algorithms. Section 3.
3.16 | Move SSH off port 22 | opt | once | human | nothing | verified | Only against log noise. Never a fixed "Jerry port". Section 1.
5.13 | Switch cloud-init off | must if it is there | once | built-in | file `/etc/cloud/cloud-init.disabled` | lab-tested (topics 5 and 22 notes) | Raised from rec, same verdict as topic 5, which also moves it to the start: right after the first boot has ended. Otherwise a reboot that nobody sees can undo root's lock.
8.2 | Pin Xray: version and SHA-256 of the zip in the source | must | ongoing | script | value | lab-tested (topic 8 notes) | The `.dgst` next to the zip proves only a clean download. Section 6.
8.3 | Carry the install steps in the tool; no installer script from the internet as root | rec | once | script | command and files | verified (topic 8 notes, D14) | Not run as a whole by hand: needs a live test.
8.6 | Sandbox drop-in for Xray | must | once | built-in | file | lab-tested (topic 8 notes) | Raised from rec: Xray is the one exposed program that nobody updates. Section 5.
NEW | "Rebuild by" date: print it at the end and store it in the state file | rec | once | script | value: a date | own knowledge | Suggested: 6 months after setup, and never past the release's end of life. Section 5.
NEW | Put the "rebuild by" month into the name of the client link (`<name> until 2027-06`) | rec | once | script | value | own knowledge | The one place where the user of a forgotten box still looks. V1 writes the fixed name `Jerry`. Section 5.
NEW | Optional timer for Xray updates: at least 7 days old, config test, health check, way back | opt | ongoing | script | file: script and timer | own knowledge | Off by default. Section 5.
NEW | The tool compares pinned and installed versions whenever the user runs it | rec | ongoing | script | command | own knowledge | Replaces a server-side notification that nobody reads.
NEW | No channel from the project to running servers; no phone-home, no server list | must | ongoing | human | nothing | verified (Algo states the same rule) | Drop the scheduled list download from the roadmap. Section 6.
NEW | Maintainer: 2FA with a passkey or security key, rules for `main` and for tags, immutable releases, no long-lived tokens | must | once | human | nothing | verified (GitHub docs) | About one hour. Section 6.
NEW | Wait at least 7 days before pinning a new Xray release, unless it closes a hole that Jerry's setup reaches | rec | ongoing | human | value: hash | verified (incident durations) | Bad packages of 2026 were found within hours. v26.12.22 is the first case. Sections 5 and 6.
NEW | PyPI name: register `jerry`, or say in the README that Jerry is not on PyPI | rec | once | human | nothing | verified (free on 2026-12-22) | Otherwise anyone can take the name. Section 6.
NEW | Keep the dependency list empty | rec | ongoing | human | nothing | verified (`uv.lock` holds only Jerry) | If one is ever needed: lock file with hashes. Section 6.
NEW | Comment header in every file the tool writes, without names, addresses or secrets | rec | once | script | file | own knowledge | Helps the owner. Tells an intruder nothing new. Section 8.
NEW | State file, root-only (0600), without secrets: tool version, files written and their hashes, Xray hash, date | rec | once | script | file | own knowledge | Basis for audit, update and removal. Section 8.
NEW | Run log on the laptop: 0600, secrets removed, address masked for bug reports | rec | ongoing | script | file | own knowledge; topic 15 notes | Section 8.
NEW | Dry run that prints every command before anything runs | rec | once | script | nothing | own knowledge | The user can see what an open-source tool is about to do. Section 9.
NEW | Audit mode: only the read-only checks, any time | rec | ongoing | script | command | own knowledge | Turns openness into a gain for the user. Section 9.
NEW | Do not copy a finished server from a snapshot to make a second one | must | ongoing | human | nothing | own knowledge | Both would share host keys and all Xray secrets. Run Jerry again. Section 2.
NEW | `SECURITY.md` with private reporting, README section "Security model and limits" | rec | once | human | file | verified (examples: Algo, 3x-ui) | Draft in section 9.

## 1. What knowing the setup is worth, and three kinds of protection

### Takeaway

Security teaching has been the same since 1975: assume the attacker knows the design, and put the whole weight on keys. Of the checklist's items, the ones that carry the box (key-only login, closed ports, patches, sandbox, secrets made per server) hold when the attacker has read the code. The ones that do not hold are few, and all of them are optional.

### Cited Findings

- NIST's guide to server security lists "Open Design" as a principle: "System security should not depend on the secrecy of the implementation or its components." It also lists "Work Factor": the effort to break in should "exceed the value that the attacker would gain from a successful compromise." — [NIST SP 800-123, section 2.4](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-123.pdf) (verified)
- Saltzer and Schroeder (1975) say the same: the design should not be secret, and protection should rest on having specific keys or passwords, which are easier to protect than a design. — [course copy of the text](https://www.cs.virginia.edu/~evans/greatworks/1_InformationProtection.pdf) (verified, paraphrased; the original page was not opened)
- NIST does advise hiding version banners "if possible". Its own footnote says that this deters beginners and some malware, not skilled attackers. — [NIST SP 800-123, section 5.1 and footnote 25](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-123.pdf) (verified)
- "Default account names and passwords are commonly known in the attacker community." — [NIST SP 800-123, section 4.2.2](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-123.pdf) (verified)
- A port number hides little: "only 3% of HTTP and 6% of TLS services run on ports 80 and 443, respectively", and "Services on non-standard ports are more likely to be insecure." — [LZR, USENIX Security 2021](https://www.usenix.org/conference/usenixsecurity21/presentation/izhikevich) (verified)
- One home honeypot saw "over 20 million SSH brute-force attempts" in about 100 days of 2026, most of them for the user `root`. — [SANS ISC diary 33086](https://isc.sans.edu/diary/33086) (verified)

**What an attacker learns from the code, and what it gives him** (inference from the findings and from the lab notes):

| He learns | It saves him | It does not give him |
|---|---|---|
| SSH is key-only, port 22, one admin | the time for guessing passwords | a key |
| Which ports are open, which program listens | a port scan of a few seconds | a hole in the program |
| Pinned versions and the update policy | the search for a known hole that fits, once one is published | anything while the box is up to date |
| Where keys and logs lie on the disk | minutes, after he is already inside | the way in |
| What is not watched (no audit log, no file monitor) | care, after he is already inside | the way in |
| The order of the setup steps | the right moment for an attack from the network path | anything once the host key is checked first |
| How every such server looks from outside | the search for targets, when a common hole appears | the hole |

So knowledge helps in two places only: it shortens the time after a break-in, and it helps to pick targets when a new hole appears. The answer to the first is "nothing valuable on the box". The answer to the second is "updated before the wave".

**The three kinds:**

| Kind | Checklist items | Holds when the attacker knows? | What it is good for |
|---|---|---|---|
| 1. Needs an attacker who does not know | moved SSH port (3.16), `DebianBanner no`, login banners (7.11), a secret user name (3.3), silent drop instead of a refusal, unusual file or unit names | no | fewer log lines, less load, a little delay for the dumbest bots |
| 2. Needs a secret that is unique per server | SSH key of the user (0.3), host keys (1.2, 3.14), console password (3.3), REALITY private key, user ID, short ID, VLESS Encryption key, alert topic or token (9.1, 9.4) | yes, while the secret stays secret | real access control |
| 3. Holds whatever he knows | key-only login (3.9), firewall (4.4 to 4.8), updates and reboot (2.3, 2.7), needrestart (2.9), sandbox (8.6), AppArmor (7.1), few listeners (4.13), no panel | yes | the actual protection |
| Between 1 and 3 | fail2ban (4.15), `ufw limit` (4.9), PerSourcePenalties (3.19) | partly: the limits are in the code, so an attacker stays below them or uses many addresses | noise and load. With key-only login nothing depends on them |

**What the first kind is still good for, honestly.** A moved port keeps simple bots out of the log, and that makes the log readable. Nothing more. It never belongs in a list of protections, and it must never be the reason to leave a door open. For a box whose logs nobody reads, even that gain is gone.

### Inferences

- The test for each future item is one question: "Would I still put this in if the attacker had this line on his screen?" If not, it is noise reduction or nothing.
- The value of the target is part of the calculation (NIST's "Work Factor"). A throwaway proxy without other data is worth an attacker's time only when the attack costs nothing: guessing in bulk, or one exploit for everybody. Both are answered by keys and updates.

### Gaps

- No study was found that measures how much a moved SSH port reduces attempts on small VPS servers in 2026. The 2026 honeypot diary gives no numbers per port.
- NIST SP 800-160 was not opened. It would add nothing to the principle.

## 2. Values that the setup writes or generates: which must be unique

### Takeaway

Everything that is a secret must be new on every server. Everything that is only a setting may be the same everywhere. Jerry V1 already follows this. No value of V1 is predictable, reused or derived from something guessable.

### Cited Findings

**How V1 makes its values** (verified: `starter_config/gen_value_cooker.py`, `command_schemas.py`, `declarations.py`, `input_parser.py`; Xray source at v26.11.9):

| Value | Command | Source of randomness | Strength |
|---|---|---|---|
| User ID | `xray uuid` | 16 bytes from Go's `crypto/rand`, UUID version 4 ([uuid.go](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/common/uuid/uuid.go)) | 122 random bits |
| REALITY key pair | `xray x25519` | 32 bytes from `crypto/rand` ([curve25519.go](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/main/commands/all/curve25519.go)) | full X25519 key |
| VLESS Encryption strings | `xray vlessenc` | the same function, a second independent key ([vlessenc.go](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/main/commands/all/vlessenc.go)) | full X25519 key |
| Short ID | `openssl rand -hex 8` | OpenSSL's generator (own knowledge: seeded by the system) | 64 random bits |

- All four run again at every start of Jerry. Nothing is stored and reused. The values come back through pipes, never as command arguments. (verified: `run_subprocess`)
- `xray uuid -i "<text>"` would derive the ID from a text: the same name gives the same ID on every machine. V1 does not use it, and V2 must not (verified: [uuid.go command](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/main/commands/all/uuid.go)). In the same way `xray x25519 -i <key>` puts a private key on a command line: do not use it.
- **The source does contain one real key pair**: the `sample` texts in `command_schemas.py` (a user ID, a short ID, a REALITY pair, VLESS strings). They are marked "Throwaway values, never used on a server", and only error messages print them (verified: `schema_checker.py`). That is fine as long as no later code falls back to them. See the Dokploy case in section 3.
- An example of a derived value elsewhere: Algo computes an internal DNS address from `algo_server_name` and the host name as the seed ([config.cfg](https://github.com/trailofbits/algo/blob/main/config.cfg)). For an address that is harmless. For a key it would be a hole.

**Every value, one by one:**

| Value | Unique per server? | Made where, from what | If it were the same everywhere |
|---|---|---|---|
| User's SSH key | yes, per user. One key for several own servers is fine (topic 14 notes) | laptop, `ssh-keygen` | one stolen key opens all |
| SSH host keys | **yes** | on the server at first boot. Check their date against the server's age (3.14) | anyone with a copy can pose as the server |
| Admin user name | no | the user chooses. Suggest a neutral word, never the laptop's login name (it can be a real name) | harmless with key-only login |
| Admin console password | **yes** | server or laptop, 20 or more random letters and digits (console keyboards garble symbols, 0.2). Shown once | whoever reaches the web console gets root |
| Root password | locked | – | – |
| SSH port | no | 22. If the user wants another: his choice | a fixed "Jerry port" would mark every server |
| File, unit, timer, sudoers and drop-in names | no | fixed in the tool | nothing: they cannot be seen from outside |
| Firewall rules (22 and 443 open, rest closed) | no | fixed | nothing: the most common pattern there is |
| sshd algorithm lists | no | stock lists | a home-made list marks every server (section 3) |
| Xray user ID, REALITY pair, short ID, VLESS Encryption key | **yes** | on the server, `crypto/rand` | strangers use the proxy, or pose as it |
| Decoy domain (`target`, `serverNames`) | should differ | the user chooses. V1 asks and has no default (verified: `FILL_ME.json`) | all servers fall to one filter rule |
| Port 443, `flow`, `security`, sniffing and block lists, DNS form | no | fixed by the design | nothing: not visible without the user ID and keys, apart from the port |
| Tags | – | V1 writes none | – |
| NextDNS profile ID | the user's own | the user. Treat it as half a secret | others could fill his quota and logs (own knowledge) |
| Alert topic, heartbeat address, bot token | **yes** | at least 128 random bits | anyone could read the alerts or fake "all is well" |
| Link name `Jerry`, fingerprint `chrome` | no | fixed, client side only | the name shows the tool to whoever sees the link. Let the user set it |
| Minute of the automatic reboot | nice, not needed | random between 02:00 and 05:00 | all servers are away in the same minute |

### Inferences

- **Generate on the server, not on the laptop.** The REALITY private key and the server half of VLESS Encryption are needed only there. The link needs the user ID, the public key, the short ID and the client string. So a script on the server makes all values, writes the config, and prints only those four back. V1 cannot do that yet, because it runs without a server. Randomness is no argument against it: the kernel's generator is ready before SSH answers (own knowledge).
- **Copies are the hidden way to shared secrets.** Round 1 sets `ssh_deletekeys: false` (3.1), so that host keys survive a new instance ID. The other side: a second server made from a snapshot of the first has the same host keys and the same Xray secrets. Make the second server with Jerry, not with a copy.
- Never let a missing value be replaced by a built-in one. V1 stops with an error when an output does not have the expected form. Keep that.

### Gaps

- OpenSSL's generator was not traced in its source.

## 3. Can a scanner single out "servers set up by this tool"?

### Takeaway

Only as far as the tool changes what a stranger can see. With stock SSH settings, a Jerry server looks on port 22 like any other Ubuntu cloud server of its release. With the crypto file it shows a fingerprint that is the same on every Jerry server of that release and rare elsewhere. What got other projects attacked in bulk was never the SSH fingerprint: it was a web panel or an API on the network, with a default password or a hole.

### Cited Findings

**What scanners record.** `hasshServer` is an MD5 over the server's lists of key exchange, encryption, MAC and compression methods, which every server sends in clear text before any login. — [HASSH](https://github.com/salesforce/hassh) (verified; now maintained at [corelight/hassh](https://github.com/corelight/hassh)). The open scanner ZGrab2 computes it for every SSH host (`serverHaSSH` in [lib/ssh/messages.go](https://github.com/zmap/zgrab2/blob/master/lib/ssh/messages.go), verified). Shadowserver's SSH scan stores the banner, all offered algorithms, the host key and the accepted login methods, per address. — [field list](https://www.shadowserver.org/what-we-do/network-reporting/accessible-ssh-report/) (verified). That Shodan and Censys offer a search by this fingerprint is own knowledge.

**What Jerry's SSH settings change in it** (lab-tested here: `sshd` from both cloud images on loopback; a second calculation from the lists gave the same values):

| Server | Banner | `hasshServer` |
|---|---|---|
| Ubuntu 24.04, stock | `SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13.20` | `e42184b06d45385a906f0803d04c83da` |
| 24.04 with the crypto file of topic 1 | the same | `e06f279e70b835a7273ffcba1b4e8f12` |
| 24.04 with the crypto file and `DebianBanner no` | `SSH-2.0-OpenSSH_9.6p1` | `e06f279e70b835a7273ffcba1b4e8f12` |
| Ubuntu 26.04, stock | `SSH-2.0-OpenSSH_10.2p1 Ubuntu-2ubuntu3.8` | `671c5858369db8e0a60108d866bbf8ec` |
| 26.04 with the crypto file | the same | `f6800456f28a564d0b751972ad44c127` |
| 26.04 with the crypto file and `DebianBanner no` | `SSH-2.0-OpenSSH_10.2p1` | `f6800456f28a564d0b751972ad44c127` |

Values calculated from the lists, not measured on a server: round 1's fixed lists give `21abadecf291013611194471856bdc7e` (24.04) and `159df588b8b78faabe749d48d9af1353` (26.04), because the order counts. The published ssh-audit guides give `35f9d34bc68f77392cc6d4a0486da92f` (24.04, version 2) and `1e4362347bfc0bb23d3ee277a6192a7b` (26.04, version 1).

**What the crypto file changes for the user: nothing.** An OpenSSH 9.6 client agreed on the same methods with all four servers, stock or trimmed: `sntrup761x25519-sha512@openssh.com`, host key `ssh-ed25519`, `chacha20-poly1305@openssh.com` (lab-tested here with `ssh -v`). The client decides by its own order of preference, so weak methods at the end of the server's list are never used between current programs.

**The other visible signs:**

| Sign | Jerry server | Stock Ubuntu cloud server | Tells them apart? |
|---|---|---|---|
| Accepted login methods | `publickey` | `publickey` (lab-tested here) | no |
| Open ports | 22 and 443 | 22, then whatever runs there | no: very common |
| Closed ports | no answer (`DEFAULT_INPUT_POLICY="DROP"`) | refusal, or no answer behind a provider firewall | barely: ufw's default, and ufw is Ubuntu's own firewall tool |
| `ufw limit` on 22 | from the 6th connection in 30 s: a refusal (`REJECT`) instead of silence | no limit | a scanner that tries six times sees that ufw's limit is on. Not that it is Jerry |
| Ping | answered (ufw's default rules accept echo requests) | answered | no |
| Reboot time | the same minute everywhere, if fixed in the code | – | only for someone who watches many servers for weeks |
| What 443 answers | outside this topic: the camouflage of the proxy protocol belongs to the Xray side | – | – |

Sources: `/etc/default/ufw`, `/etc/ufw/before.rules`, `/usr/share/ufw/iptables/user.rules` in both images (verified). `ufw limit` behaviour: lab-tested (topics 22 and 23 notes).

**Being listed attracts attacks.** In a study with honeypots in five clouds, SSH services listed on Censys or Shodan got 2.5 and 2.8 times as much malicious traffic per hour as unlisted ones; HTTP services got 7.3 times as much. — [Cloud Watching, 2023](https://arxiv.org/pdf/2309.13471) (verified). Every public server is listed sooner or later, so this is a reason to be boring, not to hide.

**What was attacked in bulk: panels, installers and their defaults.**

| Project | What was the same everywhere, or open | What happened | Source |
|---|---|---|---|
| CyberPanel (web hosting panel) | web panel on the internet, two holes that needed no login (CVE-2024-51378, CVE-2024-51567) | October 2024: 21,761 reachable servers counted; overnight only about 400 were left online. PSAUX ransomware. Both holes are in CISA's list of exploited vulnerabilities | [BleepingComputer](https://www.bleepingcomputer.com/news/security/massive-psaux-ransomware-attack-targets-22-000-cyberpanel-instances/), [CVE-2024-51378](https://github.com/CVEProject/cvelistV5/blob/main/cves/2024/51xxx/CVE-2024-51378.json), [CVE-2024-51567](https://github.com/CVEProject/cvelistV5/blob/main/cves/2024/51xxx/CVE-2024-51567.json) |
| Dokploy (self-hosting panel) | a database password written in the install script; "nearly all Dokploy installations use the same database credentials" | fixed in 0.26.6, January 2026 | [CVE-2026-24840](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/24xxx/CVE-2026-24840.json) |
| Dokploy again | a built-in fallback for the login secret | anyone could become admin and run commands on the host. Severity 10.0, fixed in 0.29.3, May 2026 | [CVE-2026-45631](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/45xxx/CVE-2026-45631.json) |
| 3DP-MANAGER (add-on for the 3x-ui proxy panel) | account `admin` / `admin` created at the first start | severity 9.8, February 2026 | [CVE-2026-25803](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/25xxx/CVE-2026-25803.json) |
| x-ui (proxy panel, a fork) | default password | recorded in 2023 | [CVE-2023-41595](https://github.com/CVEProject/cvelistV5/blob/main/cves/2023/41xxx/CVE-2023-41595.json) |
| 3x-ui (proxy panel) | web panel that runs as root by design | an admin login could be turned into code on the server (before 3.3.1, June 2026) | [CVE-2026-55477](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/55xxx/CVE-2026-55477.json); `x-ui.service.debian`: "The panel intentionally stays root" |
| Coolify (self-hosting panel) | page title, cookie name and icon give it away | Censys counted 52,650 reachable hosts in January 2026, right after several critical holes were published. No mass attack was confirmed at that time | [Censys](https://censys.com/advisory/cve-2025-64424-cve-2025-64420-cve-2025-64419) |

- Today's 3x-ui installer makes a random user name, password, path (18 characters) and port for each server (verified: `install.sh`, commit `78741a4`). Outline puts 16 random bytes into the address of its management interface and picks a random port (verified: [install_server.sh](https://github.com/Jigsaw-Code/outline-server/blob/master/src/server_manager/install_scripts/install_server.sh)). Both learned the same lesson: a value per server instead of a default. Jerry can go one step further, because it needs no management interface at all.

### Inferences

- **How sure could a scanner be?** With the crypto file: one search for the fingerprint gives all servers with exactly this file. "Only 22 and 443 open" narrows the list further. That is a good guess, not proof. With stock SSH: no search on port 22 separates a Jerry server from other Ubuntu servers.
- **What would the finder gain?** With key-only login and a patched OpenSSH: nothing directly. He gets a target list for the day when a common hole appears. That is worth avoiding when it is free, and here it is free.
- So: stock banner, stock algorithm lists, no login banner with the tool's name, no web page, no "Jerry port". If the author wants the crypto file anyway, the least conspicuous list is a published one that others use too. How many servers use the ssh-audit guide is not known here.
- On Ubuntu 24.04 the banner shows the exact package revision, so a stranger can see whether SSH is patched. That is no reason to hide it. It is a reason to patch it, and the automatic updates do that.

### Gaps

- How many servers show each fingerprint could not be checked (no access to Shodan or Censys from here). The author can look up the values from the table there.
- No reliable count was found for attacks on 3x-ui or x-ui panels in bulk. The CVE records show default passwords, not how often they were used.
- Debian was not measured. Its banner and lists differ.

## 4. Weak moments during the setup that anyone can read in the code

### Takeaway

There are about a dozen moments when the server is weaker than at the end. Most cannot be used, because no other person has access to the server yet. Three kinds of attackers matter: bots that guess passwords, someone on the network path between user and server, and whoever holds the provider account. The right order, a host key check before the first secret, and files written with their final mode close everything that counts.

### Cited Findings

| # | Moment | Weaker how | Can someone who knows the order use it? | What closes it |
|---|---|---|---|---|
| 1 | From purchase to Jerry's first run | the provider may allow root with a password | Bots: only with a weak password. Most guesses go to `root` ([SANS ISC](https://isc.sans.edu/diary/33086)) | Give the provider your key at purchase. Run Jerry the same day |
| 2 | First contact | the client does not know the server's host key yet | **Yes, for someone on the network path.** He can pose as the server, receive a typed root password and everything sent later. Users of this tool may well sit in networks where that is no theory | Compare the fingerprint with the provider's console before the first secret is sent (lab-tested: it matches, topics 22 and 23 notes). Never `StrictHostKeyChecking=accept-new` or `no` |
| 3 | First upgrade before the SSH lockdown (round 1's order) | password login stays open during the longest step | as in 1 | Lock SSH first, then upgrade |
| 3a | First package download on an image from before November 2026 | its apt can be tricked into installing a false package as root (CVE-2026-109518) | **Yes, for someone on the network path** between server and mirror, or a bad mirror ([CVE record](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/109xxx/CVE-2026-109518.json), verified) | Update apt alone first, with `-o Acquire::Retries=0` (topic 3 notes). The Ubuntu images of December 2026 already have the fix (topic 11 notes) |
| 4 | Admin user has a console password, `PasswordAuthentication yes` is still active | a second account that accepts guesses | Bots, if the password is weak | Long random password, or set it after `00-hardening.conf` is active |
| 5 | Admin with `NOPASSWD`, root still open | two ways to root instead of one | No. The admin has only the key | Nothing to do. A *temporary* sudo rule is worse: if the run breaks off, it stays |
| 6 | Rollback timer armed | if it fires, the server goes back to the state before the step | **Partly.** Someone on the network path can cut the connection between "apply" and "disarm". The server is then as weak as at the start, not weaker | The rollback undoes only its own step. The tool then says "NOT hardened" and does not go on. Next run: check, then apply again |
| 7 | sudoers or sshd file half written | a broken rule or a broken login | No. It is a lock-out risk, not a way in | Temporary file, `visudo -cf` or `sshd -t`, then `mv` (topics 1 and 15 notes) |
| 8 | A secret in a command line | visible in the process list for a moment, and `sudo` writes its command line to the log for good (own knowledge) | No outsider. But the log keeps it | Secrets only on standard input. Never `echo '<user>:<password>' \| chpasswd` inside the SSH command, never `xray x25519 -i <key>` |
| 9 | Shell history | a person at the console types a secret | No outsider | Commands sent by `ssh <alias> "…"` do not enter the history (own knowledge). Do not make the user type secrets |
| 10 | Config file with the private key is written before its mode is set | readable for all local users for a moment | On the server: nobody else is there. On the laptop: another local user or program | `umask 077`, temporary file in the target folder, right owner and mode, then `mv`. On the laptop: open the file with mode 0600 from the start |
| 11 | Temporary file with a fixed name in `/tmp` | another user could prepare or read it | No other user on a fresh server | `mktemp`, or the tool's own folder |
| 12 | Installer starts Xray with an empty config `{}` | nothing listens (topic 8 notes) | No | – |
| 13 | A new cloud-init instance ID (restore, migration, some panel actions) | root's password works again on the console, the default user with free sudo comes back, `50-cloud-init.conf` says `PasswordAuthentication yes` | Not over SSH: `00-hardening.conf` still wins (lab-tested, topics 22 and 23 notes). On the web console: whoever has the provider account and the first password | `/etc/cloud/cloud-init.disabled`, created right after the first boot has ended (lab-tested, topics 5 and 22 notes) |
| 14 | Every boot | is the network up before the firewall? | No. `ufw.service` has `Before=network-pre.target` in both images (verified), and Xray starts after the network. SSH is open anyway | – |
| 15 | The end of the run | uploaded archive, rolled-back files in `/root`, old backups of the config | No outsider | A last step that deletes them and lists what was left on purpose |

**Two findings in V1 itself** (verified: `starter_config/main.py`; behaviour checked with a three-line test, not with Jerry):

- `write_config` calls `write_text` and then `chmod(0o600)`. With the usual umask the new file has mode 0644 in between, and the folder `output/` stays 0755. The gap is very short and exists only when the file is new. Better: create it with `os.open(…, 0o600)` and the folder with mode 0700.
- The client link is printed to the terminal. It is a credential (the README says so). It stays in the terminal's scroll-back and in any screen recording. An option that writes it to a 0600 file instead would help.

### Inferences

- **The order that follows from the table:** compare and pin the host key → log in with a key → wait for cloud-init, then switch it off (topic 5 notes) → admin user, sudo rule, `authorized_keys` → test → `00-hardening.conf` → test → firewall → upgrade → reboot → Xray with its secrets → cleanup → automatic reboot on (topic 3: last, so that it cannot hit the running setup) → last reboot and audit. Topic 17 reaches the same order from the side of tool design. The firewall is not urgent (sshd is the only listener on a fresh server, lab-tested, topic 22 notes), but it must be there before Xray.
- Secrets that matter come last. When the REALITY key is made, password login is closed, the system is patched and the firewall is up. So even a server that was watched during the first minutes does not leak the final keys, unless it was taken over in those minutes.
- If something in the first minutes looks wrong (host key differs, unknown user, unknown key), the answer for a throwaway box is not analysis. Delete it and order another.

### Gaps

- How long it takes until the first password guess hits a new server was not researched here (topic 11).
- The order up to the upgrade was run in the lab (topic 22 notes). Xray and the cleanup after it, and cloud-init switched off early, were tested one by one, not as one run.

## 5. Ageing: what the pinned versions tell the world about a server nobody updates

### Takeaway

The real hole in a forgotten box is time. Automatic operating system updates with an automatic reboot fix the parts that strangers can reach before any login: the kernel and OpenSSH. They are needed. Xray stays pinned and is held in a sandbox. For this scope, a visible "rebuild by" date beats both a silent automatic update from GitHub and a notification that nobody reads.

### Cited Findings

**A real case from this autumn: CVE-2026-98432.**

| Date | Event | Source |
|---|---|---|
| 2026-10-15 | Published: a memory error in the kernel's IPv4 TCP code. Ubuntu rates it critical: it "can lead to remote code execution" | [CVE record](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/98xxx/CVE-2026-98432.json), [Ubuntu](https://ubuntu.com/security/CVE-2026-98432) |
| 2026-10-27 | Researchers report root access, without a login, on a Linux server with an MPTCP listener. No attacks in the wild were known on 2026-11-03. "Organizations should not assume that hosts without MPTCP are unaffected" | [Field Effect](https://fieldeffect.com/blog/researchers-achieve-root-access-through-linux-tcp-flaw) |
| 2026-10-31 | Xray v26.10.31 turns MPTCP off. Until then every Xray listener was an MPTCP listener, because Go programs open them by default. The comment in the source says so | [system_listener.go](https://raw.githubusercontent.com/XTLS/Xray-core/v26.10.31/transport/internet/system_listener.go) |
| 2026-11-10 | Ubuntu's security notices with the fixed kernels: 6.8.0-149.149 for 24.04 (USN-9022-1), 7.0.0-43.43 for 26.04 (USN-9018-1). The same packages had been in `-updates` since 5 or 6 November (topics 3 and 11 notes) | [USN-9022-1](https://ubuntu.com/security/notices/USN-9022-1), [USN-9018-1](https://ubuntu.com/security/notices/USN-9018-1) |
| 2026-11-30 | Livepatch for the same hole (LSN-0123-1) | [Ubuntu's CVE data](https://ubuntu.com/security/CVE-2026-98432) |

What it shows:

- No secret and no hidden setting would have helped. An attacker needs an open port and nothing else.
- A box with automatic updates and automatic reboot was fixed between 7 and 13 November without a person, depending on its update sources (dates: topic 3 notes). The same box without the reboot runs the old kernel today.
- `net.mptcp.enabled = 0` stops programs from creating MPTCP sockets (default 1: [kernel documentation](https://raw.githubusercontent.com/torvalds/linux/v7.0/Documentation/networking/mptcp-sysctl.rst)). It would have closed the reported way in, not the hole: Ubuntu says that the hole "is not specific to MPTCP" (topic 11 notes), so port 22 counted as exposed too. Ubuntu's interim advice was a firewall rule against IPv4 packets with IP options ([CVE page](https://ubuntu.com/security/CVE-2026-98432)).
- **The switch costs nothing here (lab-tested in this run,** kernel 6.18, private network namespace, loopback only):

| Program | `net.mptcp.enabled = 1` | `net.mptcp.enabled = 0` |
|---|---|---|
| Xray v26.10.21 | works, its listener is an MPTCP socket | works, no MPTCP socket |
| Xray v26.11.9 | works, no MPTCP socket | works, no MPTCP socket |
| sshd of Ubuntu 24.04 and of 26.04 | works, no MPTCP socket | works, no MPTCP socket |
| any program that asks for MPTCP | gets it | "Protocol not available" |

**Xray's rhythm.** 25 version tags in 2025, 26 in 2026 so far. The middle gap is 8 days, the longest 47 (counted from `git ls-remote --tags`; pulled versions are not in it). Three releases of October 2026 were pulled again. The next version renames a setting that Jerry writes; the old name still works for now ([freedom.go at v26.12.22](https://raw.githubusercontent.com/XTLS/Xray-core/v26.12.22/infra/conf/freedom.go)). Xray's releases are not signed (topic 8 notes, D15).

**A live example, from the day of writing.** v26.12.22 came out on 2026-12-22. It shows what a pin means in practice:

- The pinned v26.11.9 contains the library `klauspost/compress` 1.20.1. Since 2026-10-26 a hole in it is public: prepared zstd data crashes the program (CVE-2026-116591, score 8.7, fixed in 1.20.2). Xray took the fix on 2026-11-19 and released it on 2026-12-22, 57 days after publication. — [CVE record](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/116xxx/CVE-2026-116591.json), [go.mod of v26.11.9](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/go.mod), [go.mod of v26.12.22](https://raw.githubusercontent.com/XTLS/Xray-core/v26.12.22/go.mod) (verified)
- Does it hit a Jerry server? By reading the source: no. The library is used to unpack server certificates, and only when Xray imitates Firefox 148 ([uTLS](https://github.com/refraction-networking/utls/blob/a13c59ffe98b/u_handshake_client.go), which refuses methods that it did not offer). Jerry's link says `chrome`. The server's own TLS connections use the Chrome or the plain Go form: the check of the decoy site ([record_detect.go](https://github.com/XTLS/REALITY/blob/4bb46b2afd8b/record_detect.go)) and DNS over HTTPS ([nameserver_doh.go](https://github.com/XTLS/Xray-core/blob/v26.11.9/app/dns/nameserver_doh.go)). A client that is set to `firefox` by hand does offer it. (verified by reading Xray, uTLS and REALITY; the other libraries were not searched, nothing was tested)
- Should every server jump to v26.12.22 today? It has 97 commits since v26.11.9, eight of them from the day of the release, and it changes parts that Jerry uses (Vision, REALITY timeouts, the renamed setting). (verified: `git log`) An automatic updater would install it tonight. A person waits a week, tests, and moves the pin.
- The lesson: a scanner will show "high" for the pinned version. Somebody has to read and decide. That is the author's job, once for everybody. A user of a fire-once tool cannot do it.
- `apt` never fixes any of this. Xray is one file with all its libraries and Go's own network code inside.

**What other projects do for servers that nobody touches:**

| Project | Operating system | VPN program | Quote or detail |
|---|---|---|---|
| Algo | unattended-upgrades, including `-updates`; automatic reboot exists but is off by default | from the distribution, so it is updated the same way | "once your Algo server has been deployed, it is yours to maintain"; for new features "shut down the server and deploy a new one (recommended)" ([FAQ](https://github.com/trailofbits/algo/blob/main/docs/faq.md), [config.cfg](https://github.com/trailofbits/algo/blob/main/config.cfg)) |
| Outline | not touched by the installer | Watchtower looks for a new container image every 3600 s and installs it, no question asked | [install_server.sh](https://github.com/Jigsaw-Code/outline-server/blob/master/src/server_manager/install_scripts/install_server.sh) |
| 3x-ui | not touched | by hand | "Only the latest release receives security fixes" ([SECURITY.md](https://github.com/MHSanaei/3x-ui/blob/main/SECURITY.md)) |
| hwdsl2/setup-ipsec-vpn | not touched | an upgrade script, by hand | [README](https://github.com/hwdsl2/setup-ipsec-vpn) |
| Streisand | – | – | last commit in April 2020: old servers and the tool itself stand still |

All verified in the cloned sources of 2026-12-22 (topic 16's downloads).

**The three ways for Xray on a box that nobody touches:**

| | (a) Automatic from GitHub releases | (b) Pinned, plus a notification | (c) Pinned, nothing else |
|---|---|---|---|
| Known hole in Xray | closed within days of the fixed release | open until a person acts. On a forgotten box: open | open |
| Bad or broken release | hits every box within days. October 2026 had three pulled releases | does not reach the box | does not reach the box |
| Taken-over GitHub account or build | code from the attacker runs on every box | does not reach the box | does not reach the box |
| Changed config format | can stop the VPN without warning | no | no, but clients may move on |
| Needs a person | no | yes | no |
| New trust | a standing one, in an unsigned third party | none | none |

- Bad packages are usually found fast. In 2026 the poisoned `litellm` was online for 2 h 32 min and `telnyx` for 3 h 42 min. PyPI therefore recommends to wait: with "3 days", "packages that are newer than 3 days will not be installed". — [PyPI incident report, 2026-04-02](https://blog.pypi.org/posts/2026-04-02-incident-report-litellm-telnyx-supply-chain-attack/) (verified). A week of waiting is no guarantee: the xz backdoor lay in Debian's test version for a month (topic 11 notes).
- Xray's own record is good: one published advisory, low, July 2026, REALITY not affected. But the program carries Go's code with it: Go had security releases on 12 days in 2026, and two of them (1.27.4, 1.27.5) are newer than the 1.27.3 inside v26.11.9 (all from the topic 11 notes, section 2; the Go version was seen here too, in `xray version`).

### Inferences: verdict for this scope

1. **Operating system: automatic updates and automatic reboot. Needed.** This is where strangers can reach the box without a login, and it is the only part with a signed, tested update path. One gap has to be closed for a box that nobody watches: after an interrupted `dpkg` run the daily update stops for good, without a word (lab-tested, topic 3 notes). Take topic 3's two small files that repair this.
2. **Xray: way (b), with the notification moved to where a person is.** The version and the hash stand in Jerry's source. The server gets no timer. Each time the user runs Jerry, it compares the installed version with the pinned one and offers the update. On a forgotten box this equals (c), and the notes should say so honestly.
3. **Make up for the missing updates with two things:** the sandbox (Xray runs as its own user, without rights, in a read-only system: 1.4 "OK" in topic 8), and a **"rebuild by" date**. Suggested: six months after setup, and never later than the end of support of the release. The six months are a judgement, not a measured value. A rebuild takes minutes, gives new keys and a new address, and is what Jerry is for.
   - A date on the last screen of the setup is soon forgotten. **Write it into the name of the client link too**, for example `<name> until 2027-06`. The name is only a label in the client program (own knowledge: the part after `#` is not sent to the server). So the person sees the date on the phone at every connection. It costs nothing and needs no alert channel.
   - Topic 3 has a harder variant: a timer that stops the proxy on the date. Nobody can overlook that, and it takes the one exposed program that is not updated off the net. But for some users the VPN is the way to the tools they need for the rebuild. So: an option, never a silent default.
   - **What this verdict would have cost in 2026.** From May to early November Xray had two normal releases, and both were urgent (topic 3 notes, section 9): v26.10.21 took three root certificates out of the program, v26.10.31 switched MPTCP off. A forgotten, pinned box would have got neither. The kernel update covered the second. What the first would have meant for a Jerry server was not checked.
4. **Way (a) as an option for boxes that live longer.** Then with rules: take only a normal release (no "pre-release") that is at least 7 days old and still published; no installer script, only the zip; test the new binary with the live config (`xray run -test`, 3 s in topic 8); keep the old binary; after the restart require `active` and a listener on 443, otherwise go back; keep the sandbox.
5. **Lists that age.** Write the crypto file, if it is used at all, in topic 1's subtracting form. A fixed list switches off new methods after a release upgrade (lab-tested, topic 1 notes).

**What does the pin tell an attacker?** From the code he knows the version on the day of setup. From outside he cannot see it: strangers get the decoy site. He can use it only if the hole can be reached before the user ID and keys are checked. So a published pin is no hole in itself. An old pin that the tool still installs on new servers is one: the author must raise it.

### Gaps

- Whether a real exploit for CVE-2026-98432 was used after 2026-11-03 was not found. CISA's list of 2026-12-18 does not contain it (topic 11's download).
- Debian's fix date was not checked (Field Effect says that Debian had fixed kernels in October).
- The optional update timer is a sketch. It needs a live test.

## 6. The supply chain: from the user's keyboard to root on the server

### Takeaway

An attacker gains little by reading Jerry and a lot by changing it. The chain has few links: one GitHub account, one repository, no Python packages, one zip file and the distribution's signed packages. Keep it that short, pin the zip by hash, protect the account and the tags. That is enough for a project with one maintainer.

### Cited Findings

**Jerry's code runs first on the user's own computer**, with his rights, his SSH agent and his files, and only then as root on the server. For an attacker the laptop is the better prize. So the supply chain protects more than the VPN box.

| Link | Protected today by | Realistic attack, with an incident | Proportionate defence |
|---|---|---|---|
| Maintainer's GitHub account | GitHub requires 2FA for active contributors ([docs](https://docs.github.com/en/authentication/securing-your-account-with-two-factor-authentication-2fa/about-mandatory-two-factor-authentication)) | Account or token taken over. `axios` on npm, 2026-03-31: malicious versions "via what appears to be a hijacked maintainer account" with "a long-lived npm token" as the likely way ([InfoQ](https://infoq.com/news/2026/04/axios-supply-chain)) | Passkey or security key. No long-lived tokens, none lying on the laptop. Offline recovery codes |
| Tags and branches | nothing by default | Moved tags. `tj-actions/changed-files`, 2025-03-14: tags v1 to v45.0.7 pointed to a malicious commit ([CVE-2025-30066](https://github.com/CVEProject/cvelistV5/blob/main/cves/2025/30xxx/CVE-2025-30066.json)). `trivy-action`, 2026-03-19: 76 of 77 tags moved ([CVE-2026-33634](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/33xxx/CVE-2026-33634.json)) | Ruleset for `main` and `v*`: no force push, no deletion ([docs](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)). Immutable releases: "Git tags cannot be moved" and every release gets a signed attestation ([docs](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases)). Settings → Releases → "Enable release immutability" |
| How the user gets it | `git clone` over HTTPS; the README names no version | A look-alike repository or package. The name `jerry` is free on PyPI today (`pypi.org/simple/jerry/` answers 404), so anyone can publish a "jerry" there | Tell users to take a release tag, not `main`. Register the name or write "Jerry is not on PyPI" into the README |
| Python packages | there are none (`uv.lock` holds only Jerry; verified) | `litellm` and `telnyx` on PyPI, March 2026: over 119,000 downloads of the bad versions in 2.5 hours, after a token was stolen through another poisoned tool ([PyPI](https://blog.pypi.org/posts/2026-04-02-incident-report-litellm-telnyx-supply-chain-attack/)) | Stay at zero. The system's `ssh` is enough (topic 15 notes). If one is ever needed: lock file with hashes and a waiting time |
| Xray on the user's machine (V1) | README: compare the zip with the `.dgst` file | Both files come from the same release page. Who can replace one can replace the other | Print the expected SHA-256 in the README and check it in the tool. v26.11.9, `Xray-linux-64.zip`: `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` (topic 8 notes) |
| Installer script, run as root on the server | nothing | VestaCP, 2018: the installer itself was changed. From 31 May to 13 June it sent each new server's admin password and name to `vestacp.com/notify/`. Servers were later used for attacks on others ([ESET](https://www.eset.com/blog/en/home-topics/cybersecurity-protection/new-linux-chachaddos-malware-distributed-servers-vestacp-installed/), [CVE-2018-25117](https://github.com/CVEProject/cvelistV5/blob/main/cves/2018/25xxx/CVE-2018-25117.json)) | Carry the nine commands in the tool (topic 8 notes, D14). If the script is used: pin it by commit and SHA-256, never `curl … \| bash` from a branch |
| Xray release zip on the server | a checksum from the same page | A malicious release from a stolen account | SHA-256 in Jerry's source. Then it does not matter whether the laptop or the server downloads the file. Wait 7 days before a new pin. The author can also rebuild the binary: Xray documents a reproducible build ([README](https://github.com/XTLS/Xray-core/blob/v26.11.9/README.md)). Not tried here |
| apt packages | signed by the distribution | The xz backdoor of 2024 (from xz 5.6.0 on, [CVE-2024-3094](https://github.com/CVEProject/cvelistV5/blob/main/cves/2024/3xxx/CVE-2024-3094.json)) never reached a released Ubuntu (topic 11 notes). And apt itself had a hole: somebody on the network path could make it install a false package as root ([CVE-2026-109518](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/109xxx/CVE-2026-109518.json), 2026-11-04) | A stable release, no third-party repositories. On an older image: first run with `-o Acquire::Retries=0`, and update apt first (topic 3 notes) |
| Geodata | inside the zip, so covered by its hash | `update-geodata` loads "latest" from another repository, 172 MB, cannot be pinned (topic 8 notes) | Do not run it. The bundled file has `geoip:ir` |
| The project after the setup | no connection today | **The roadmap plans one:** a list in Jerry's repository that every server downloads on a schedule and that restarts Xray (`docs/v2-roadmap.md`, "A current ECH cover name list"). Then whoever controls the repository controls a file on every server, and GitHub sees all their addresses | Do not build it. Refresh the list when the user runs Jerry. If it must exist: a pinned commit, only host names accepted, a size limit, and never code or free config text |

- For proportion: no case is known in which an Xray release or the script `Xray-install` was tampered with (topic 11 notes; titles searched only).
- Algo gives the best reason for the last row: "By design, the Algo development team has no access to any Algo server that our users have deployed. […] This prevents scenarios where we are legally compelled or hacked to push down backdoored updates that surveil our users." — [Algo FAQ](https://github.com/trailofbits/algo/blob/main/docs/faq.md) (verified)
- OpenSSF Scorecard rates unsigned releases and unprotected branches as high risk and unpinned dependencies as medium. It also names the price of pinning: it "can inhibit software updates". — [checks.md](https://github.com/ossf/scorecard/blob/main/docs/checks.md) (verified)

**The one-hour list for one maintainer:**

1. Passkey or security key on GitHub and on the e-mail account behind it; recovery codes on paper.
2. A ruleset for `main` and for tags `v*`: no force push, no deletion.
3. Release immutability on. Publish versions as releases; users can check one with `gh release verify <tag>` ([docs](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/verify-release-integrity)).
4. Xray's version and SHA-256 at one place in the source, with the date of the check.
5. No publishing tokens. If Jerry ever goes to PyPI: trusted publishing instead of a token.
6. If GitHub Actions are used: third-party actions pinned by commit hash, `permissions: read-all`, no secrets.
7. `SECURITY.md` and private vulnerability reporting switched on.
8. The PyPI sentence in the README, or the name registered.

Overkill for this project: SLSA levels beyond what immutable releases give for free, a code-signing key of one's own (it has to be stored and can be lost), a second mandatory reviewer, SBOM files for a tool without dependencies.

### Inferences

- The dry run helps here too. A user who sees every command before it runs can notice a changed tool. Most will not look. But one of many who does is enough to raise the alarm.
- Pinning moves the trust to the moment of the check. Whoever pins should look at more than one thing: the hash that GitHub itself shows for the file, the `.dgst`, the age of the release, and whether the project says anything unusual.

### Gaps

- Whether the maintainer's account and repository already have these settings cannot be seen from outside and was not checked.
- SLSA's own documentation was not opened; the verdict rests on GitHub's and Scorecard's texts.

## 7. Monoculture: all servers alike

### Takeaway

Being alike is dangerous in two cases only: when the servers share a **secret**, and when they share a **hole that nobody closes**. Jerry avoids the first with fresh values per server and the second with automatic updates. For everything else, being alike is a strength: the setup is tested, documented and easy to check. Random ports, names and orders are theatre.

### Cited Findings

- What a dangerous monoculture looks like: one panel, always on the same port, with a hole that needs no login. CyberPanel, October 2024: most of 21,761 reachable servers were hit within a day (section 3). The equal port did not cause this. The panel on the open internet did.
- What a harmless one looks like: the TCP hole of October 2026 was in every Linux server. The distribution fixed it for all of them in one step (section 5). A home-made special setup would have had to wait for its owner.

| What differs from server to server | Real or fake? | Why | Verdict |
|---|---|---|---|
| Keys, user ID, short ID, passwords | **real** | one lost server says nothing about the others | needed; V1 does it for all Xray values |
| Decoy domain, chosen by the user | **real** | no search for one name finds all Jerry servers | needed; never a default, never a "good example" in the docs |
| Provider and region | **real** | an incident or a block at one provider does not hit everybody | the user's choice. The README should not recommend one provider |
| Minute of the automatic reboot | small | servers do not all go away at the same time. Helps only against somebody who already watches a list of addresses | nice to have, one line |
| Admin user name | fake | with key-only login the name opens nothing | the user's choice. Topic 17 wants it to differ; harmless, but do not count it as protection |
| Ubuntu 24.04, 26.04, Debian 13 | small | different versions of kernel and OpenSSH | offer them because people need them, not as protection. Each one doubles the tests |
| SSH port | fake | a scan of all ports finds it. A port that Jerry always uses would even be a mark | overkill |
| Names of files, units, folders | fake | seen only by somebody who is already on the box, and he can read the content | overkill; it makes help and removal harder |
| Order of the SSH algorithms, home-made banners | **harmful** | makes a server rarer. The biggest crowd to hide in is the untouched distribution | do not |

### Inferences

- The rule in one line: **secrets differ, settings do not.** Randomness that is not a secret has to be explained, stored, tested and debugged. A fire-once tool cannot afford that.
- The one real cluster risk that stays: all Jerry servers of the same month run the same Xray version. If Xray gets a hole that works without the user ID, all of them have it. The answers are the sandbox and the rebuild date (section 5), not variety.

### Gaps

- No study was looked for that measures how much artificial variety helps small servers. The verdicts are reasoning from the incidents above.

## 8. What the tool leaves behind

### Takeaway

Leave things that help the owner: a comment line in each file and one small state file without secrets. Remove everything that was only needed during the run. Tell nobody that the server exists. None of these traces is visible from outside, and somebody who is already root learns nothing new from them.

### Cited Findings

| Trace | Who can see it | Does it help an intruder? | Verdict |
|---|---|---|---|
| Comment line in each file ("Written by Jerry `<version>` on `<date>`. Changes here are overwritten.") | only users on the box | No. The setting below it says the same | **Keep.** No names, addresses, keys. No link that contains an ID |
| State file, for example `/var/lib/jerry/state.json`, root only (0600) | root | No. Root sees the originals | **Keep.** Tool version, date, profile, files written and their SHA-256, Xray version and hash, "rebuild by" date. No secrets. Never used to skip a check (topic 17 notes) |
| `jerry` in file and unit names | only on the box | No | Fine. One common prefix makes audit and removal easy |
| Old versions of changed files | on the box | A copy of the Xray config holds the private key | One old version, same owner and mode as the original, outside folders whose files are all loaded (`*.d`) |
| Uploaded zip, scripts in `/tmp` or `/root`, rollback units | on the box | No | **Delete** in the last step, and list what stays |
| Log lines of `sudo` in the journal | root and group `adm` | Only if a secret stood in a command | Secrets only on standard input (topic 15 notes) |
| cloud-init's copy of the user data | root (written with mode 0600: verified, `cloudinit/stages.py`) and the provider. Often also every program on the server, by asking the provider's metadata address (topic 5 notes) | Whatever you put in | Only public keys in user data. Never a password or a private key |
| Run log on the laptop | the laptop's user | Yes, if secrets are in it. It always holds the address and user name | Keep, mode 0600, secrets removed before writing. Mask the address in anything meant for a bug report. An option turns it off |
| Client link, QR code | terminal, chat programs, clipboard | **Yes. It is the key to the VPN** | Never in the run log. A 0600 file on request |
| Name of the connection in the link (V1 always writes `Jerry`; verified) | the phone's screen, screenshots | No | Let the user choose the name |
| Reports to the author (statistics, crash reports, "new install" pings) | the author, and whoever breaks in there | Yes: a list of all servers | **Never** |

- Why no reports, not even friendly ones: VestaCP's installer ends with a call to the vendor's address `vestacp.com/notify/`, a harmless "new install" ping. It is there in the clean version too ([installer after the clean-up, 2018-06-13](https://github.com/outroll/vesta/blob/ee03eff016e03cb76fac7ae3a0f9d1ef0f8ee35b/install/vst-install-ubuntu.sh)). When the installer was changed in 2018, the stolen passwords and server names went out through exactly this address. — [ESET](https://www.eset.com/blog/en/home-topics/cybersecurity-protection/new-linux-chachaddos-malware-distributed-servers-vestacp-installed/) (verified)

### Inferences

- The comment line does more good than harm. Without it, the owner finds a strange file two years later and does not know whether an attacker or a tool wrote it. An audit has the same question: the hash in the state file answers it.
- The state file is a help, not a proof. Whoever is root can change it.

### Gaps

- The size and format of the state file are topic 17's decision. Here only: what must not be in it.

## 9. Openness as an advantage, and the text for the README

### Takeaway

Open source gives users of a setup tool something that no closed one can: they can read every command before it runs as root on their server. Use that on purpose, with a dry run, an audit mode and an honest page about limits. Do not claim that open code is safe because it is open.

### Cited Findings

- Algo's README has a list of "anti-features". One line: "Does not claim to provide anonymity or censorship avoidance". — [README](https://github.com/trailofbits/algo/blob/main/README.md) (verified)
- Algo's FAQ asks itself "Has Algo been audited?" and answers: "No. This project is under active development. […] Use Algo at your own risk." — [FAQ](https://github.com/trailofbits/algo/blob/main/docs/faq.md) (verified)
- 3x-ui: "This project is intended for personal use only. Please do not use it for illegal purposes or in a production environment." — [README](https://github.com/MHSanaei/3x-ui/blob/main/README.md) (verified)
- Jerry's licence already carries the legal part (verified: `LICENSE`, AGPL-3.0). Section 15: "THERE IS NO WARRANTY FOR THE PROGRAM, TO THE EXTENT PERMITTED BY APPLICABLE LAW. […] THE ENTIRE RISK AS TO THE QUALITY AND PERFORMANCE OF THE PROGRAM IS WITH YOU." Section 16 excludes liability for damages. The README only has to say it in plain words and point there. It must not promise more than the licence ("secure", "hardened", "unbreakable").
- Openness alone finds no holes. The xz backdoor of 2024 sat in the release archives of an open project ([CVE-2024-3094](https://github.com/CVEProject/cvelistV5/blob/main/cves/2024/3xxx/CVE-2024-3094.json), verified).

**What turns openness into a gain:**

| Measure | What the user gets | Effort |
|---|---|---|
| Dry run: print every command and file, change nothing | sees what will happen as root, before it happens | small, if commands are data and not scattered in the code |
| Audit mode: read-only checks at any time | "is my server still in the state that Jerry promised?" | it is half of every step anyway (topic 17 notes) |
| Every item with its reason and a source | can disagree and switch it off | exists already: these notes |
| The page on limits | knows what is not covered, before something happens | the text below |
| `SECURITY.md` and private reporting | a finder knows where to go, and does not have to open a public issue | ten minutes |
| Public test runs | sees that the setup works on today's images | see topic 17 |

**Text for the README** (about 260 words; for the version that sets up the server):

> ## Security model and limits
>
> Jerry is open source. Everybody can read what it does to your server, attackers included. That is fine, because nothing here depends on secrecy. Every key, ID and password is made new for your server. None of them is in this repository.
>
> **What Jerry does**
>
> - Login only with your SSH key. No passwords over SSH, no root login.
> - Only two doors are open: SSH and port 443.
> - The system installs its security updates by itself and restarts when it has to.
> - Xray runs as its own user and can touch almost nothing else.
> - No web panel, no remote control, no reports. After the setup, this project has no connection to your server.
>
> **What Jerry does not do**
>
> - It does not watch your server.
> - It does not update Xray later. Build a new server by the date that Jerry shows you at the end.
> - It does not protect you from the provider, who can read the server's disk and memory.
> - It does not make you anonymous. It does not promise that your server is never found or blocked.
>
> **Your part**
>
> - Turn on two-factor login for your provider account.
> - Keep your SSH key and the client link to yourself.
> - When Jerry asks, compare the server's fingerprint with the one in your provider's web console.
> - Keep nothing else of value on this server.
> - If something looks wrong, delete the server and build a new one.
>
> **No warranty**
>
> This is a personal project. I did my best, and I may have missed something. You use it at your own risk: see sections 15 and 16 of the [LICENSE](LICENSE).

Before this text goes in, check it against the release. Each line under "does" must be true for the code that ships with it. Version 1 "does not connect to the server" (README), so today only two sentences fit: "Jerry V1 makes a configuration. It does not secure your server." The sentence at the top of the README that Jerry "also does the proper […] server setup for you, every time" promises more than V1 does (verified: `README.md`, lines 20 and 43).

### Inferences

- "Do your own hygiene" works only if the user knows which hygiene. That is why "Your part" has five concrete lines and no general advice.
- The honest sentence about Xray is the most important one of the page. It names the biggest remaining risk and gives a date instead of a duty.

### Gaps

- No legal check. Whether a warranty exclusion holds everywhere, and what new product rules such as the EU's Cyber Resilience Act mean for hobby projects, was not researched.

## 10. The review: does each item still protect when the attacker has read the code?

### Takeaway

All 151 items of round 1 were checked. 49 are needed on this box, about a third, and every one of them holds when known, with one exception (the rollback timer, which can be made to fire). What fails the test is small and optional: the moved port, hidden banners, fixed limits against guessing. What ages is a short list too: the release, the first upgrade, the Xray pin, fixed algorithm lists.

### How to read the table

- **Known?** Does it still protect when the attacker knows it is there and how it was set up: yes, partly, no.
- **Same?** Is it identical on every server that this tool sets up: yes or no. "Yes" is bad only for a secret.
- **Ages?** Does it get weaker by itself when nobody touches the box: yes or no.
- **Verdict** for the scope of round 2 (one throwaway VPN box, nobody looks at it again): **needed**, **nice** (to have), **overkill**. "(default)" means: the image already does it, the tool only checks.
- All verdicts are inferences. The facts behind them are in the sections and notes named in the last column. T1 means "topic 1 notes", and so on.

### Round 1's items

| # | Item | Known? | Same? | Ages? | Verdict | Why |
|---|---|---|---|---|---|---|
| 0.1 | 2FA at the provider | yes | no | no | needed | The web console is root. No setting on the server helps against it |
| 0.3 | Laptop key with passphrase | yes | no | no | needed | The one secret that opens the box |
| 0.4 | Backup key | yes | no | no | nice | After a lost laptop, a new server is the simpler answer |
| 0.5 | Choice of release | yes | yes | **yes** | needed | Sets the last day on which patches come |
| 1.1 | Change root's first password | yes | no | no | nice | Counts only until 3.9, later only on the console |
| 1.2 | Compare and pin the host key | yes | no | no | needed | The only defence at the first contact (section 4, no. 2) |
| 1.3 | First key by panel or `ssh-copy-id` | yes | no | no | needed | No password in scripts |
| 1.4 | Inventory: foreign users, keys, listeners | yes | – | no | needed | Shows what the provider's image brought along |
| 1.5, 1.6 | Kernel package present, security archive in the sources | yes | yes | no | needed (default) | Without them the updates run and fix nothing |
| 2.1 | First full upgrade | yes | yes | **yes** | needed | Closes today's holes. Only 2.3 closes tomorrow's. After 3.9, not before |
| 2.3, 2.4 | Automatic security updates | yes | yes | no | needed (default) | The cure for ageing. Add the two repair files of T3, or it can stop without a word |
| 2.5, 2.6 | Keep own config files; clean up old kernels | yes | yes | no | needed | Otherwise a question or a full disk stops the updates |
| 2.7 | Automatic reboot | yes | time: better not | no | needed | Raised from "rec". A fixed kernel does nothing before it (section 5) |
| 2.8 | Fixed times for the update timers | yes | yes | no | overkill | The random default is fine and spreads the servers (T3 agrees) |
| 2.9 | Restart services after library updates | yes | yes | no | needed (default on Ubuntu) | Otherwise old code keeps running until the next reboot |
| 2.10 | Ubuntu Pro | yes | yes | no | overkill | Mostly for `universe` packages; this box should have none that listen. Needs a token, which is a secret |
| 2.11 | Livepatch | yes | yes | no | overkill | 20 days later than the package in the case that counted |
| 3.1 | cloud-init settings | partly | yes | no | nice | They cover only the points they name. 5.13 covers all |
| 3.3 | Own admin user | yes | no | no | needed for 3.9 | Little protection by itself: with `NOPASSWD` the key equals root |
| 3.4 | Sudo rule without a password | yes | yes | no | needed with 3.3 | A password that the tool must store would be weaker than none |
| 3.5 | `authorized_keys` with right modes | yes | no | no | needed | |
| 3.6 | Laptop config: one key, strict host key check | yes | no | no | needed | |
| 3.7 | Fresh login before the old way closes | yes | yes | no | needed | Against locking yourself out |
| 3.8 | Rollback timer | partly | yes | no | needed for sshd and firewall | Somebody on the network path can make it fire. Then: "NOT hardened", stop. Use a fixed end time (T22) |
| 3.9 | Keys only, no root login | yes | yes | no | **needed** | The strongest line of the list. Knowing it only saves the attacker time. Without `DebianBanner no` |
| 3.10 | Edit `50-cloud-init.conf` | – | yes | – | overkill | `00-` wins anyway; cloud-init writes it again (T1) |
| 3.11, 3.12 | Test before reload; test that passwords are refused | yes | yes | no | needed | Proof that 3.9 is active |
| 3.13 | Own crypto list | yes | yes | **yes** | overkill (optional) | One constant mark for all servers, no change in what a current OpenSSH client negotiates (section 3) |
| 3.14 | New host keys | yes | no | no | needed only for copied images | Fresh images make their own at first boot |
| 3.15 | `ssh-audit` | – | – | – | nice | For the author's tests, not for each user |
| 3.16 | Move SSH off port 22 | **no** | if fixed: yes | no | overkill | Section 1 |
| 3.17 | Lock root's password | yes | yes | partly | nice | Matters only on the console. A new cloud-init run undoes it, so with 5.13 |
| 3.18 | Remove the default user | yes | yes | partly | nice | Same as 3.17. Free sudo, but no login without a key |
| 3.19 | PerSourcePenalties | partly | yes | no | nothing to do | Built in. Slows down one address, not many |
| 3.20 | TOTP, FIDO2, certificates | yes | no | no | overkill | Does not fit an unattended tool |
| 4.2 | One firewall manager | yes | yes | no | needed | Two of them can delete each other's rules |
| 4.3 to 4.8 | ufw on: SSH and 443 in, the rest closed, also on IPv6 | yes | yes | no | needed | Catches what a later package opens by mistake |
| 4.9 | `ufw limit` | partly | yes | no | overkill | The limit is public: an attacker stays below it. It hits the tool itself first, unless the tool shares one connection |
| 4.10 | Low firewall log level | yes | yes | no | nice | Against full disks |
| 4.11 | ICMP rules | yes | yes | no | needed (default) | Leave them alone |
| 4.12 | Provider firewall | yes | no | no | nice | Holds even when a mistake on the server opens a port |
| 4.13 | Check the listeners | yes | yes | no | needed, once per run | Proves that only sshd and Xray are reachable |
| 4.14 to 4.20 | fail2ban and relatives | partly | yes | **yes** | overkill | Public limits; bans one address, not a swarm. With 3.9 there is nothing to guess. One more root program that reads text from strangers |
| 4.21 | Block outgoing port 25 | partly | yes | no | nice | Keeps spam from an infected client off your address. Many providers do it already (own knowledge) |
| 5.6 | Time sync | yes | yes | no | needed (default) | A wrong clock breaks updates and TLS |
| 5.10 | Limit for the journal | yes | yes | no | needed | A full disk stops the updates |
| 5.12 | Remove snapd | yes | yes | no | nice | One root program less. Skip it if in doubt |
| 5.13 | cloud-init off | yes | yes | no | needed where it is present | It is the one program that can undo the setup by itself at a later reboot (T5; section 4, no. 13). One file |
| 6.5, 6.6 | Security sysctls | yes | yes | no | nice | Mostly the defaults already |
| 6.7 | `log_martians`, `accept_ra=0`, `tcp_timestamps=0` | partly | yes | no | overkill | Can break IPv6 |
| 6.8 | IPv6: test, then keep or switch off | yes | yes | no | needed as a check | An open door on IPv6 is a door. "Nobody finds the address" is hiding, not protection |
| 7.1 | AppArmor on | yes | yes | no | needed (default) | Only check it |
| 7.2, 7.3 | No core dumps, no Apport | yes | yes | no | nice | A dump can hold the REALITY key, but only root could read it |
| 7.4 | Fewer packages | yes | yes | no | nice | What is not there does not age |
| 7.5 | Block rare network protocols | yes | yes | **yes** | nice | Helps only against somebody who already runs code here. The Xray sandbox allows IPv4 and IPv6 sockets only (T8) |
| 7.6 to 7.8 | Rare file systems, `/tmp`, `/dev/shm` | partly | yes | no | overkill | No local users |
| 7.9 | Account check | yes | – | no | nice | Part of 1.4 and of the audit |
| 7.10 | Third-party apt sources with `signed-by` | yes | yes | **yes** (keys expire) | needed only if there is one | Better: none |
| 7.11 | umask, `su`, banners, `TMOUT` and so on | no or partly | yes | no | overkill | |
| 7.12 | auditd, AIDE, virus scanners, password ageing | partly | yes | **yes** | overkill | Nobody reads the reports. Password ageing can even lock the tool out (T1) |
| 8.2 | Xray version pinned, with the zip's SHA-256 | yes | yes | **yes** | needed | Keeps a stolen release out. The date is the price (section 5) |
| 8.3 | Installer script | partly | yes | **yes** | replace it by own steps | Section 6 |
| 8.5 | Restart drop-in | yes | yes | no | needed | Brings Xray back after a crash. Does not stop somebody who can crash it again and again |
| 8.6, 8.7 | Sandbox, fewer capabilities | yes | yes | no | needed | Raised from "rec". Replaces the missing updates in part |
| 8.8 | Memory limits | yes | yes | no | overkill | Numbers are guesses |
| 8.9 | Safe config deploy | yes | yes | no | needed | The config holds all secrets |
| 8.10 | No access log | yes | yes | no | needed | What is not written down cannot be stolen or handed over. V1 does it right: it writes no `log` object (T8) |
| 9.1, 9.2, 9.6 to 9.11, 9.13, 9.16, 9.19 to 9.24 | Alerts, health timers, digest | – | – | **yes** | overkill | They need a reader. The alert token is one more secret |
| 9.3, 9.4 | Uptime check, heartbeat | – | no | no | nice | Tell you that the box is dead, not that it is broken into. A third party learns the address |
| 9.12 | "Do updates really run?" | yes | yes | no | nice, in the audit | T3 calls it a must for the audit and names the files. On a forgotten box nobody asks |
| 9.14 | Login alerts | partly | no | no | overkill | Somebody with root switches them off |
| 9.15 | Drift check | partly | yes | no | nice, as audit from the laptop | Finds accidents. An intruder with root can fake the answers |
| 9.17, 9.25, 9.26 | Vulnerability reports, Lynis, monitoring stacks | – | yes | no | overkill | 2.3 fixes what they would report |
| 9.18 | New Xray version? | yes | yes | no | nice, in the tool when it runs | A weekly timer has no reader |
| 10.1 | Snapshot | partly | no | **yes** | nice for the day of the setup | Holds all secrets. An old one brings old holes back. Never a template for a second server |
| 10.2 | Backup of the server's config | – | no | no | overkill | One more copy of the secrets. A new server needs new ones |
| 10.3 | Rebuild instead of repair | yes | – | no | needed | The answer to a break-in, a loss and old age |
| 11.1 | Test after a reboot | yes | yes | no | needed, once | A protection that is gone after the reboot is none |
| 11.2 | Lynis before and after | – | – | – | nice | For the author |
| 12.1, 12.8, 12.9 | Monthly review, key rotation, re-check after a release upgrade | – | – | – | overkill | Contradict "set up and forget". Rebuild instead |
| 12.2 | New server before the end of support | yes | – | **yes** | needed | As a printed date |
| 12.3 | "Patch now" command | yes | yes | no | nice | 2.3 and 2.7 do it within a day or two |
| 12.4, 12.5 | Read advisories, approve new Xray versions | yes | yes | **yes** | the author's job | One person moves the pin for everybody. When he stops, all new servers age. Put the date of the last check into the README |

Not judged, because they are operation, speed or comfort and not protection: 0.2, 2.2, 3.2, 4.1, 4.22, 5.1 to 5.5, 5.7 to 5.9 (one rule: never use the tool's name as host name), 5.11, 5.14, 5.15, 6.1 to 6.4, 8.1, 8.4, 8.11, 8.12, 9.5, 12.6, 12.7.

### New items from the labs and from round 2

| Item | Known? | Same? | Ages? | Verdict | Why |
|---|---|---|---|---|---|
| Two repair files for the daily update (T3) | yes | yes | no | needed | Without them one interrupted run ends all updates, silently |
| Search for lines that beat `00-hardening.conf` (T1) | yes | yes | no | needed | A provider image can carry them |
| No expiry date on the admin's password (T1) | yes | yes | no | needed | Lock-out, also with a key |
| Temporary file, check, `mv` (T1, T15) | yes | yes | no | needed | A half-written sshd file is loaded at the next update or reboot |
| Secrets only on standard input (T15) | yes | yes | no | needed | |
| Own SSH config with a pinned key, agent check (T14) | yes | no | no | needed | Add `ForwardAgent no` (round 1's file has it): a broken-into box must not reach the laptop's agent |
| Release zip checked against a hash in the source (T8) | yes | yes | **yes** | needed | Section 6 |
| Never log level `info` in Xray (T8) | yes | yes | no | needed | It writes down every destination |
| No `update-geodata` (T8) | yes | yes | no | needed | Cannot be pinned |
| 443 also open on IPv6 (T8), check with `ufw status` and not with `is-active` (T22, T23) | yes | yes | no | needed | |
| Leftover check at the end: timers, temporary rules, open logins (T17) | yes | yes | no | needed | Finds weak moments that stayed open |
| Audit mode (T17) | – | – | – | nice for the server, needed for the tool | Basis of every step |
| `IPAddressDeny=` for private ranges (T8) | yes | yes | no | nice | Second wall in front of the provider's metadata address, for everybody who holds the link |
| First apt run with `-o Acquire::Retries=0`, apt itself first (T3, T11) | yes | yes | no | needed on older images | Section 4, no. 3a |
| `net.mptcp.enabled = 0` (T11, tested here) | yes | yes | no | nice | One unused door less, no side effect (section 5) |
| Drop IPv4 packets with IP options (T11) | yes | yes | no | nice | One line. Would have covered the hole of October 2026 from outside. Not tested with ufw |
| One user ID per person (T11) | yes | no | no | nice | One leaked link can be withdrawn alone. V1 makes one user |
| Other places for keys: `AuthorizedKeysCommand`, `authorized_keys2`, `TrustedUserCAKeys`, `/etc/sudoers-rs` (T1) | yes | yes | no | nice | One look in the audit |
| Own host key brought by user data (T1, T5, T14) | yes | no | no | nice | Closes the first contact without a person. The provider knows the key, but he can read the disk anyway |
| "Reboot pending" check (T22) | yes | yes | no | nice, in the audit | |
| `SocketBindAllow=` and `SocketBindDeny=` (T8) | yes | yes | no | overkill alone, fine inside the tested file | Wrong, they break UDP |
| `PerSourcePenaltyExemptList <admin-ip>` (T1) | partly | no | **yes** | overkill | Home addresses change |
| Temporary `NOPASSWD` rule (T1) | – | yes | no | overkill | A weak moment that can stay |
| SSH listener for the host machine on 26.04 (vsock, T21) | – | yes | no | overkill to remove | Only the provider's host reaches it |

### Inferences

**If only ten things get built,** these carry the box (2FA at the provider comes before all of them, but no tool can build it): compare the host key · key-only login without root · firewall · full upgrade and reboot · automatic updates with the repair files and automatic reboot · Xray from a zip with a known hash · sandbox for Xray · all secrets made on the server · cloud-init off, and a leftover check at the end · the "rebuild by" date.

**Difference to topic 17.** Its default profile (51 items) also contains 3.1, 3.17 and 3.18, which are only "nice" here. This is no conflict: they cost one line each and hold when known. 5.13 makes them less important. Topic 11's ranking (its section 9) was made separately and has the same top group.

### Gaps

- The verdicts on 4.14 to 4.20 and 6.x depend on the final notes of topics 2 and 6, which were not finished when this was written.

## 11. Design rules for an open-source setup tool

### Takeaway

Eighteen rules. The first four decide whether the open source is a risk at all. The next eight decide how strong one server is. The last six decide whether the project itself stays harmless. Jerry V1 already follows the ones that apply to it, with two small gaps: the order of writing and locking files, and the missing hash of the Xray zip.

| # | Rule | Reason | Evidence | Jerry today (read, not run) |
|---|---|---|---|---|
| 1 | **Assume the attacker has the source open.** Ask of each line: would I keep it if he had it on his screen? | What needs his ignorance fails for all servers on the same day | NIST SP 800-123, section 2.4 (section 1) | open point for each new item |
| 2 | **No secret, no default password, no fallback value in the source.** A missing value stops the run | One value in the code is a key to every server | Dokploy: CVE-2026-24840, CVE-2026-45631 (section 3) | yes. Sample values exist, only in error texts |
| 3 | **Every secret is new per server**, from the system's random generator, best on the server itself. Never derived from a name, an address or the time | One lost server must say nothing about the others | V1's generators; `xray uuid -i` as the bad example (section 2) | yes. V2 should move the generation to the server |
| 4 | **No management interface on the network.** SSH is the only way in | Panels are what gets hit in bulk | CyberPanel 2024 (section 3) | yes: none planned |
| 5 | **Close first, then build.** Host key, key login, lockdown, firewall. Only then the slow upgrade, and Xray last | The order is public, so the weak minutes are too | 722 s upgrade in the lab (topic 22 notes); section 4 | planned: change the order of round 1 |
| 6 | **Every risky step ends closed, or restored and reported.** Never "restored and silent" | A rollback opens the server again. Somebody on the network path can cause it | section 4, no. 6; topic 17 notes, section 4 | planned |
| 7 | **Secrets only through standard input. Files get their final mode when they are created** | Command lines land in process lists and logs. A mode that is set later leaves a gap | topic 15 notes; section 4 | gap: `write_config` writes first, then `chmod` |
| 8 | **What strangers can reach must heal itself:** automatic updates and automatic reboot | Nobody comes back to do it | CVE-2026-98432: fixed kernel after 21 to 26 days, active only after a reboot (section 5) | planned |
| 9 | **What cannot heal itself gets a cage and an end date** | A sandbox limits the damage, a date limits the time | sandbox: 6.9 to 1.4 in `systemd-analyze security` (topic 8 notes); section 5 | planned |
| 10 | **Every pin has a hash, a date and an owner** | A pin protects against bad releases and against good ones | Scorecard: pinning "can inhibit software updates"; CVE-2026-116591 in the pinned version (section 5) | version pinned, hash missing |
| 11 | **Nothing from the internet runs as root unless a hash or the distribution's signature covers it** | The installer is the best place for an attacker | VestaCP 2018 (section 6) | V1 leaves the install to the user and the official script |
| 12 | **The defaults are the safe setup.** Each question that a user can answer wrongly needs a safe answer when he presses Enter | A fire-once user reads nothing twice | inference; topic 17 notes, section 8 | planned |
| 13 | **No channel from the project to running servers. No reports back** | Then nobody can force or hack the author into attacking his users. A list of servers that does not exist cannot leak | Algo's FAQ; VestaCP's ping (sections 6 and 8) | V1: yes. The roadmap's scheduled list would break it |
| 14 | **As few foreign parts as possible** | Each one is a door into the user's laptop | `litellm`, `telnyx`: hours online, over 119,000 downloads (section 6) | yes: zero dependencies |
| 15 | **Guard the pen, not the paper:** account, tags, releases | Reading the code helps little. Writing to it is everything | `tj-actions`, Trivy, `axios` (section 6) | not visible from outside: check it |
| 16 | **Look like the stock distribution.** No mark without a gain | The biggest crowd is the best place to stand | one constant HASSH per crypto file (section 3, lab-tested) | drop `DebianBanner no`; crypto file off by default |
| 17 | **Secrets differ, settings do not.** No random ports, names or orders | Fake variety costs tests and help, and protects nothing | section 7 | yes |
| 18 | **Show everything and say what is missing:** dry run, audit, comment lines, a page of limits, a last screen with the end date | It turns the open source into the user's advantage, and it moves the responsibility to where it belongs | Algo and 3x-ui READMEs (section 9) | text in section 9 |

### Inferences

- Rules 2, 3, 7 and 16 can be tested by machine: search the source for key-shaped strings; run the generators twice and compare; check the mode of new files; compare the SSH fingerprint of a finished server with a stock one.
- An item that only works while nobody talks about it breaks rule 1 and rule 18 at once. Leave it out.

### Gaps

- The rules were derived from incidents and from Jerry's own case. No published standard for "setup scripts" was found or searched for beyond NIST SP 800-123 and Scorecard.

## For other topics

- **Topic 3 (updates):** v26.12.22 of Xray is out (2026-12-22). For CVE-2026-98432 the kernel packages came 26 days after publication, Livepatch another 20 days later.
- **Topic 6 and 11 (network settings):** `net.mptcp.enabled = 0` is now tested: sshd of both releases and Xray v26.10.21 and v26.11.9 run as before (section 5). Still open: the same on a booted server with `ssh.socket`.
- **Topic 8 (Xray):** the next pin has to deal with `finalRules` being renamed to `firewall`. The pinned version contains a library with a public hole (CVE-2026-116591). By reading, Jerry's setup does not reach it. The SHA-256 in the project's own `.dgst` file for v26.12.22 is `70d9c5eaee8950b117c1a00ee118ae1e65d3bfd4217c7447a4b37b0cb9d7d34e` (read at 16:00 UTC; the zip itself was not downloaded).
- **Topic 1 (SSH):** its file still has `DebianBanner no`, and it rates the crypto file "rec". Here both are left out by default, because they mark the server and gain nothing measurable (section 3). The report has to pick one. If the crypto file stays, topic 1's subtracting form is the right one.
- **Topic 2 (firewall):** `ufw limit` answers with a refusal, the rest of the firewall is silent. That is a small mark, and one more reason to leave it off.
- **Topic 13 and 17 (use and design of the tool):** link name chosen by the user, with the end date in it; run log without secrets; last screen with the end date; a test that no generated value equals a sample value.
- **Jerry V1, three small things** (nothing urgent): create `output/` with mode 0700 and `config.json` with mode 0600 from the start; print the expected SHA-256 of the Xray zip in the README; correct the sentence in the README that promises a server setup which V1 does not do.

## Not done

- No numbers from Shodan or Censys on how many servers show the fingerprints of section 3. That these services let you search by SSH fingerprint is own knowledge.
- No figures on bulk attacks against 3x-ui or x-ui panels were found.
- Debian 13 and 12: SSH fingerprints not measured (no image in the lab).
- Xray's reproducible build was not tried. The install steps without the official script were not run as a whole.
- The optional update timer was not tested. The own host key by user data was tested by topic 5 in its lab, not at a provider. `net.mptcp.enabled = 0` was tested in a private network namespace, not on a booted server.
- The reach of CVE-2026-116591 was judged by reading three code bases, not by a test.
- NIST SP 800-160 and SLSA's own documents were not opened. OpenSSL's random generator was not traced.
- The time until the first password guess on a new server is left to topic 11.
- No legal check of the README text.

## Sources

Read for this file, besides the links in the text:

- **Jerry's repository** (read-only): `README.md`, `LICENSE`, `pyproject.toml`, `uv.lock`, `docs/v2-roadmap.md`, `docs/config-reference.md` (outline only), all of `starter_config/`.
- **Round 1 and round 2 notes** in this folder: all of round 1's checklist, topics 1, 3, 5, 8, 11, 14, 15, 17, 21, 22, 23 (each in part, state of about 16:05 UTC), and the first version of topic 2.
- **Cloned projects** (topic 16's downloads, state of 2026-12-22): Algo, Outline Server, 3x-ui, Marzban, hwdsl2/setup-ipsec-vpn, Streisand, XTLS/Xray-install.
- **Source code by tag or commit:** XTLS/Xray-core v26.10.21, v26.10.31, v26.11.9, v26.12.22; XTLS/REALITY `4bb46b2afd8b`; refraction-networking/utls `a13c59ffe98b`; the VestaCP installer at `a3f0fa1` and `ee03eff`.
- **Vulnerability records:** the CVE project's list on GitHub; Ubuntu's security notices and CVE pages; CISA's catalogue of 2026-12-18 (topic 11's download).
- **Guides:** NIST SP 800-123; GitHub's documentation on immutable releases, rulesets, release verification and 2FA (read in its source repository `github/docs`); OpenSSF Scorecard's list of checks; the kernel's MPTCP documentation; the HASSH README.
- **Incident reports:** PyPI blog 2026-04-02, InfoQ on `axios`, ESET on VestaCP, Field Effect on CVE-2026-98432, SANS ISC diary 33086, the LZR paper (USENIX Security 2021).
