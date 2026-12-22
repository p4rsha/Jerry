# 11. Threat model and evidence, including the effect of AI on vulnerabilities (topic 11, round 2)

Written 2026-12-22. Labels: **verified** (I read the source; link or path given), **lab-tested (topic N notes)**, **own knowledge** (not checked), **title only** (I saw the headline in search results and did not read the page). Attacks are described only as far as a defence needs it. Scope: one throwaway VPN box, one admin, sshd (key-only) and Xray on TCP 443, set up once and then left alone.

## Summary for the report

1. **What breaks into small Linux servers is mostly dull**: guessed passwords, stolen keys, web applications and panels, something left open by mistake. Password guessing starts within minutes and never stops (over 20 million guesses in about 100 days on one small sensor). It works only where a password works. Key-only SSH ends it.
2. **The real danger for a forgotten box is age.** In October 2026 a remote root hole in Linux's TCP code became public (CVE-2026-98432). It needs no login. Go programs, Xray included, opened the kind of port that the known exploit uses, until Xray v26.10.31. Ubuntu's fixed kernels came after 21 days in `-updates` and after 26 to 27 days in `-security`. A box with automatic updates **and automatic reboot** closed the hole by itself. A box without the reboot is still open.
3. **The two services themselves have a good record.** OpenSSH got 28 fixes on Ubuntu 24.04 in 2026; none lets a stranger into a key-only server with default options. The one OpenSSH bug in the US list of exploited vulnerabilities (November 2026) needs Alpine-style builds and password login. Xray has one public advisory: low, client side.
4. **AI: round 1's numbers are out of date.** About 121,400 CVEs in 2026 by 21 December, against 48,000 in 2025. Security notices for the packages of a default Ubuntu 24.04 server: 272, against 100. Known attacks followed late: up only 10% in the first half of 2026; in the second half CISA listed 231 exploited vulnerabilities, against 113 a year before, half of them within a week of publication. CISA changed its rules in June, so the cause is open. None of its Linux or OpenSSH entries of 2026 opens this box from outside.
5. **What AI changes for you:** nobody can follow this by hand, so the machine must patch and reboot itself; turning a published fix into an attack is now quick and cheap; old kernel code gets searched. **What it does not change:** passwords, keys and open ports are still how servers fall.
6. **Installing updates was itself a hole.** CVE-2026-109518 (November 2026) let anyone on the network path make APT install a false package as root. The first upgrade of an old provider image is the exposed moment. Run it with `-o Acquire::Retries=0`.
7. **Debian differs.** 19 OpenSSH CVEs of July to October 2026 are still open on Debian 13 ("no DSA"). None is a way in, but do not expect Ubuntu's pace.
8. **No server setting helps against** a stolen laptop key, a stolen provider login, or the provider.
9. **Top five:** key-only SSH, with cloud-init off so that it stays key-only; automatic security updates; automatic reboot; nothing else listening; Xray under its own user, in a sandbox, pinned by hash. All five work without attention and against an attacker who has read the code.
10. **Theatre on this box:** moving the SSH port, fail2ban, SSH crypto tuning, file-integrity and rootkit scanners, login alerts, monthly audits, reading advisories.

## Corrections to round 1

Round 1 (00-checklist.md, "The AI-era question"; 03-patching-vulns.md, section 0) said: about 66,000 CVEs forecast for 2026 | Correct: reality overtook that June forecast. VulnCheck counted 100,222 on 2026-11-13; Epoch AI's monthly table adds up to 121,413 by 2026-12-21 (2025: 47,800) | Source: https://www.esecurityplanet.com/vulnerabilities/news-2026-cves-100000-severity-scores-patch-priorities/ and https://epoch.ai/data/cve?view=graph
Round 1 (03-patching-vulns.md, section 0) said: the AI story ends with Mythos and Glasswing in May 2026 | Correct: the case that matters for this box came in October 2026. An AI model of Anthropic wrote a working remote root exploit for the Linux kernel (CVE-2026-98432), reachable through Go listeners such as Xray's | Source: https://www.anthropic.com/research/discovering-vulnerabilities-with-claude and https://ubuntu.com/blog/fixes-available-in-proposed-pocket-for-cve-2026-98432
Round 1 (00-checklist.md, 2.7) said: automatic reboot is "rec" | Correct for this box: must. The fix above does nothing until the reboot | Source: same; topic 24 came to the same result independently
Round 1 (00-checklist.md, "The AI-era question") said: "automatic reboots (or Livepatch)" | Correct: they are not equal. For CVE-2026-98432 the Livepatch notice came on 2026-11-30, 20 days after the kernel notice | Source: https://ubuntu.com/security/notices/LSN-0123-1 and https://ubuntu.com/security/notices/USN-9022-1
Round 1 (03-patching-vulns.md, section 0) said: Glasswing "estimates 6,202 high or critical bugs found in open-source projects" | Correct: 6,202 is the model's own rating before review. People reviewed 1,752 of them: 90.6% were real bugs, but only 62.4% were really high or critical. The report itself projects "nearly 3,900" | Source: https://anthropic.com/research/glasswing-initial-update
Round 1 (00-checklist.md and 03-patching-vulns.md) said: fewer than 1% of CVEs are ever exploited | Correct: about 1%, and it depends on who counts. CISA's list took in 270 CVEs of 2026, 0.2% of that year's total. VulnCheck's broader list: 1.4% for the first half of 2026, 2.7% at its peak in 2023 | Source: https://www.vulncheck.com/blog/state-of-exploitation-1h-2026 and the CISA list (link in section 7)
Round 1 (03-patching-vulns.md, section 0) said: "The gap from disclosure to exploitation is often days or less" | Correct: true for a part of the exploited bugs, and the part is growing. VulnCheck: 28.93% of those of 2025 were exploited on or before the day the CVE was published, 23.43% in the first half of 2026; the median was 120 days in 2025 and 80 days in the first half of 2026. CISA's entries, own count: the median from publication to listing fell from 31 days (second half of 2025) to 7 days (second half of 2026) | Source: https://www.vulncheck.com/blog/state-of-exploitation-1h-2026; CISA's list and the CVE records (section 7)
Round 1 (03-patching-vulns.md, section 0) said: the OpenSSH 10.3 fixes "reached Ubuntu 24.04 on 2026-04-27" and the sudo fix came "on 2025-06-25" | Correct: those are changelog dates. The packages were announced on 2026-04-29 and 2025-06-30 | Source: https://ubuntu.com/security/notices/USN-8222-1 and https://ubuntu.com/security/notices/USN-7604-1
Round 1 (00-checklist.md, 4.14 to 4.18) said: a brute-force tool is "rec" | Correct for this box: opt, better left out. With key-only login there is no password to guess | Source: section 1 and section 10
Round 1 (00-checklist.md, 9.14, 9.15, 9.17, 9.23, 9.25, 12.4) said: "rec" for login alerts, drift check, vulnerability summary, weekly digest, monthly Lynis, reading advisories | Correct for a box that nobody watches: skip. Each one ends in a message that a person must read | Source: scope of round 2; 272 relevant notices in 2026 (section 7)

Round-1 claims that I confirmed:

- 48,174 CVEs in 2025: consistent with Epoch AI's 47,800 (it counts published records only).
- About 30% of known-exploited vulnerabilities were exploited on or before disclosure day: right for 2025 (28.93%), lower since (23.43%).
- OpenSSH on Ubuntu 24.04: 5 security updates in 2026 (12 March, 29 April, 13 July, 3 September, 14 October), 2 in 2025 (18 February, 24 April). Sudo: 4 in 2026, 1 in 2025. Source: Ubuntu notices API.
- "Mostly client-side, GSSAPI or option-handling bugs": confirmed for all 28 CVEs, one by one (section 2).
- Mythos Preview (2026-04-07) and Glasswing (2026-05-22) exist and say what round 1 reported; 530 disclosed, 75 patched and "two weeks to patch" are right.
- sudo CVE-2025-32463 is in CISA's list (added 2025-09-29). Copy Fail was added on 2026-05-01. The three kernel entries of September 2026 are CVE-2025-39964, CVE-2026-53266 and CVE-2025-39682 (added 2026-09-18).
- Not re-checked: Google's 90 zero-days in 2025, the CSA note's "5 days", Google's "under 1%" for early 2026.

## Checklist rows

3.9 | sshd: keys only, no root login, no keyboard-interactive | must | once | built-in | file | verified | Rank 1. Ends the only attack that happens every day.
2.3 | Automatic security updates | must | ongoing | built-in | file | verified | Rank 2. 272 relevant notices in 2026: not a job for a person. Needs topic 3's repair lines, or it can stop in silence.
2.7 | Automatic reboot | must | ongoing | built-in | file | verified | Rank 3. Raised from rec: CVE-2026-98432.
2.9 | needrestart | must | ongoing | built-in | nothing on Ubuntu | verified (topic 3) | Restarts services after library fixes; sshd is not on its list of exceptions. Belongs to rank 2.
2.4 | Update origins: add `-updates` to the security default | rec | once | built-in | file | verified | In the one case that counted, `-updates` had the kernel 5 to 6 days earlier. Topic 3 weighs the downside.
2.11 | Livepatch | opt | ongoing | built-in | nothing | verified | 20 days late for CVE-2026-98432. Not needed with 2.7.
2.1 | First full upgrade, then reboot | must | once | script | command | verified | Rank 11. An old image carries the old kernel and the old APT.
NEW | First apt run with `-o Acquire::Retries=0`, `apt` itself first | must | once | script | command | verified (Ubuntu's advice); lab-tested on a current image (topic 3) | Rank 11. Closes CVE-2026-109518 for the one run that still uses the old APT. Topic 3 has the command.
4.4 to 4.8 | Firewall: deny incoming, allow SSH and 443 | must | once | built-in | commands | lab-tested (topics 22, 23) | Rank 4. Its value here: it catches your own mistakes.
4.13 | Listening audit | must | once | script | command | verified | Once at the end of the setup, not ongoing.
8.6 | Xray under its own user, with the sandbox file | must | once | built-in | file | lab-tested (topic 8) | Rank 5. Raised from rec: the one exposed program that apt never updates.
8.2 | Xray pinned by version and SHA-256 | must | once | script | value | lab-tested (topic 8) | Rank 6. Never older than v26.10.31.
0.1 | 2FA on the provider account | must | once | human | nothing | own knowledge | Rank 7. The console is root.
0.3 | A key for this server only, with a passphrase | must | once | script | command | verified (stealers take key files) | Rank 8.
1.2 | Check the host key at first contact | must | once | human | nothing | verified (topic 1) | Rank 9. The only moment when the network can take over the SSH login.
NEW | Nothing else of value on the box: no other keys, tokens, backups or logs | must | once | human | nothing | own knowledge | Rank 10. Decides how much a break-in costs.
0.5, 12.2 | Release with years left, plus a "rebuild by" date | must | once | human | value: a date | verified (dates: topic 3) | Rank 12. Updates stop when the release ends.
8.10 | No access log | rec | once | built-in | file | lab-tested (topic 8) | Rank 13. What is not stored cannot leak.
5.13 | Switch cloud-init off, if it is there | must | once | built-in | file | lab-tested (topics 5, 22) | Belongs to rank 1. Raised from rec: a later boot with a new instance ID can bring back root's password and password login.
NEW | `net.mptcp.enabled = 0` | rec | once | built-in | file line | lab-tested (topic 24, not on a booted server) | Rank 14. Closes the path of the known exploit, not the bug.
NEW | Drop incoming IPv4 TCP packets that carry IP options | opt | once | built-in | firewall line | verified (Ubuntu's own mitigation text), not lab-tested | Rank 14. Covers the bug itself from outside. Topic 2 decides.
NEW | One user ID per person; treat a link as a password | rec | once | human | value | own knowledge | Rank 15. A leaked link can then be withdrawn alone.
4.21 | Block outbound TCP 25 | rec | once | built-in | command | own knowledge | Rank 15. Spam is a quick way to lose the server.
4.14 to 4.20 | fail2ban, sshguard, CrowdSec, recidive | opt | once | built-in | nothing | own knowledge (judgement; facts in section 10) | Leave out.
3.13, 3.15, 3.16 | SSH crypto file, ssh-audit, other port | opt | once | built-in | nothing | own knowledge (judgement) | I found no attack of 2024 to 2026 that they would have stopped.
7.5, 7.6 | Blacklist rare modules | opt | once | script | file | own knowledge (judgement) | Helps only after a break-in, and nobody knows the next module.
9.14 to 9.17, 9.23, 9.25, 12.4 | Alerts, drift check, digests, Lynis, advisories | opt | ongoing | human | nothing | own knowledge (judgement) | Skip: nobody reads them here.

## 1. Opportunistic attacks on new servers

### Takeaway
A new public address is tried within minutes, and the guessing never stops. It succeeds only where password login is on and the password is weak or known. With key-only login the volume is log noise.

### Cited Findings
- First SSH password guess 4 to 8 minutes after boot, on three fresh VPS. A blogger's small test; I could read only the summary and the comments, not the article; the page shows "Nov 23" without a year — [Hashnode](https://hashnode.com/posts/how-fast-a-new-vps-gets-attacked-the-first-hour-measured/6b0429b782a8f59134a6cee3) (verified, weak source)
- One small sensor (a Raspberry Pi), 17 February to 26 May 2026: over 20 million SSH guesses in about 100 days. 200 to 400 a day in the first week, over 300,000 on the worst day. Most guesses went for `root`. 702,706 events shared one client fingerprint, which points to one tool — [SANS ISC diary 33086](https://isc.sans.edu/diary/33086) (verified)
- 27 June 2026: a bot logged in to a honeypot as `root` with the password `123123` at the first try. In about eight seconds it read the hardware, checked for 1 GB of RAM and left. The author expects a crypto miner to follow — [SANS ISC diary 33198](https://isc.sans.edu/diary/33198), published 2026-07-30 (verified)
- One week of September 2026 on APNIC's honeypots: 173.0 million events from 98,958 addresses. 73% of the addresses went for SSH or Telnet. 9,669 addresses tried to log in over SSH. Most used names: `root`, `admin`. Most used password: `123456` — [APNIC, 2026-10-26](https://blog.apnic.net/2026/10/26/one-week-on-the-apnic-honeynet-99000-ip-addresses-and-173-million-events/) (verified)
- An OpenSSH bug of November 2026 let any password of 256 to 1,024 characters pass on some accounts. It needs musl libc and no PAM (Alpine Linux). Ubuntu: "it is not vulnerable to this issue" — [Ubuntu, CVE-2026-123158](https://ubuntu.com/security/CVE-2026-123158) (verified)

### Inferences
- The last bug is a good argument for key-only login even where passwords are strong: a server that does not accept passwords does not run the faulty check.
- Numbers of guesses say nothing about risk. A server with keys only is as safe after 20 million guesses as after none.
- SANS and APNIC are not selling anything here. Vendor claims such as "80% of honeypots compromised within 24 hours" (Unit 42, 2021, [title only](https://www.bleepingcomputer.com/news/security/threat-actors-find-and-compromise-exposed-services-in-24-hours/amp/)) come from machines set up with weak passwords on purpose.

### Gaps
- No source gives the share of real small VPS that get broken into. All numbers come from honeypots, which invite the attack.
- No numbers for IPv6-only exposure.

## 2. Remote bugs in what this box exposes

### Takeaway
Three things face the internet, not two: sshd, Xray, and the kernel's own TCP code. OpenSSH had one hole of the worst kind (regreSSHion, 2024), which nobody has shown to work on a 64-bit system. Xray has none on record. The kernel had one in October 2026 that was shown to work, and only an update with a reboot closes it.

### Cited Findings

**The kernel: CVE-2026-98432**
- A use-after-free in setting up IPv4 TCP connections, in kernels from 4.4 on, CVSS 9.8, remote code execution. The CVE was published on 2026-10-15 — [Ubuntu blog, 2026-11-02, updated 2026-11-09](https://ubuntu.com/blog/fixes-available-in-proposed-pocket-for-cve-2026-98432), [CVE record](https://raw.githubusercontent.com/CVEProject/cvelistV5/main/cves/2026/98xxx/CVE-2026-98432.json) (verified)
- Anthropic's researchers had an AI model write the exploit. An attacker can "run arbitrary commands as root, without any credentials or user interaction", against "Linux servers with a multipath TCP listener". A failed try does not crash the server, so it can be repeated. Their test took 48 minutes plus 5 — [Anthropic, 2026-10-27](https://www.anthropic.com/research/discovering-vulnerabilities-with-claude) (verified)
- Go programs open Multipath TCP (MPTCP) listeners by default since Go 1.24 — [Go 1.24 release notes, source](https://raw.githubusercontent.com/golang/website/master/_content/doc/go1.24.md) (verified). The kernel allows it by default (`net.mptcp.enabled` = 1) — [kernel documentation](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/networking/mptcp-sysctl.rst) (verified)
- Xray switched it off in v26.10.31: "due to CVE-2026-98432, MPTCP should be disabled by default". v26.11.9 has the same line. It applies even when the configuration has no `sockopt`; only `"tcpMptcp": true` turns it back on — [source](https://raw.githubusercontent.com/XTLS/Xray-core/v26.10.31/transport/internet/system_listener.go) (verified)
- Tested on loopback with the v26.11.9 program: with a plain configuration `ss -M` does not list the port; with `"tcpMptcp": true` it does. The usual `ss -ltn` prints the same line in both cases, so it cannot tell the two apart (lab-tested)
- Ubuntu says that turning MPTCP off is not a fix: "the vulnerability is not specific to MPTCP" (same blog). Headlines of December 2026 say that Google's Project Zero triggered the bug without MPTCP — [title only](https://thehackernews.com/2026/12/google-finds-new-way-to-trigger.html). So treat port 22 of an unpatched server as exposed too.
- Not in CISA's list of exploited vulnerabilities on 2026-12-18. On 2026-11-09 Ubuntu knew of no other exploit (verified).
- On Ubuntu 24.04 the fixed kernel (6.8.0-149) entered `noble-updates` on 2026-11-05 and `noble-security` on 2026-11-11 — [Launchpad](https://launchpad.net/ubuntu/noble/amd64/linux-image-6.8.0-149-generic). On 26.04 (7.0.0-43): 2026-11-05 and 2026-11-10 — [Launchpad](https://launchpad.net/ubuntu/resolute/amd64/linux-image-7.0.0-43-generic) (verified). Topic 3 writes 6 November for `-updates`: that is the source package, published two hours after the image.
- Debian 13 has the fix in 6.12.113-1 (DSA-6568-1), Debian 12 in 6.1.190-1 (DLA-4841-1), both through the security archive — [Debian tracker](https://security-tracker.debian.org/tracker/CVE-2026-98432) (verified; the page shows no dates)

**OpenSSH**
- regreSSHion, CVE-2024-6387 (2024-07-01). About 10,000 tries and several hours to a week in Qualys' tests. Shown on 32-bit systems only; the OpenSSH developers called 64-bit "believed to be possible". Unit 42 could not run code with the public exploits — [SecurityWeek, 2024-07-03](https://www.securityweek.com/regresshion-openssh-flaw-potential-exploitation-attempts-seen-but-mass-attacks-unlikely/) (verified). Ubuntu 24.04 was believed not open to Qualys' method because of its own patch for socket activation — [Ubuntu](https://ubuntu.com/security/CVE-2024-6387) (verified). It never entered CISA's list (checked 2026-12-18).
- 2025: CVE-2025-26466 (memory use before login, a denial of service), CVE-2025-26465 (client, only with `VerifyHostKeyDNS`), CVE-2025-32728 (`DisableForwarding` incomplete) — Ubuntu CVE pages (verified)
- 2026: 28 CVEs fixed on Ubuntu 24.04 in five updates. I read all 28 descriptions. 13 are in the client tools (`ssh`, `scp`, `sftp`, `ssh-keygen`, `ssh-agent`). 5 concern GSSAPI login or key exchange, which is off by default — [sshd_config, noble](https://manpages.ubuntu.com/manpages/noble/en/man5/sshd_config.5.html). The other 10 concern certificates, the list of allowed key types, forwarding limits, `internal-sftp`, option parsing, a weaker login delay, and compression, which starts after login. The most serious one, CVE-2026-3497, sits in the distributions' own GSSAPI patch and needs `GSSAPIKeyExchange yes` (verified; the sorting is mine)

**How fast fixes arrived**

| Bug | Public | Ubuntu 24.04 | Debian 13 (tracker, 2026-12-22) |
| --- | --- | --- | --- |
| regreSSHion | 2024-07-01 | same day | Debian 13 did not exist yet |
| OpenSSH, 5 CVEs (10.3) | 2026-04-02 | 2026-04-29 | fixed |
| OpenSSH, 8 CVEs (10.4) | 2026-07-08 | 2026-07-13 | open, "no DSA" |
| OpenSSH, 3 CVEs (10.5) | 2026-08-11 | 2026-09-03 | open, "no DSA" |
| OpenSSH, 9 CVEs (10.6) | 2026-10-07 | 2026-10-14 | open, "no DSA" (8), "unimportant" (1) |
| Kernel, CVE-2026-98432 | 2026-10-15 | 2026-11-05 / 11 | fixed by DSA-6568-1 (page shows no date) |
| APT, CVE-2026-109518 | 2026-11-04 | same day | fixed from 3.0.4 on (CVE record; date not seen) |

Sources: `https://ubuntu.com/security/notices/USN-<number>.json` for 6859-1, 8222-1, 8533-1, 8721-1, 8928-1, 8996-1; [Debian tracker, openssh](https://security-tracker.debian.org/tracker/source-package/openssh); [Debian tracker, CVE-2026-98432](https://security-tracker.debian.org/tracker/CVE-2026-98432); [CVE record for APT](https://raw.githubusercontent.com/CVEProject/cvelistV5/main/cves/2026/109xxx/CVE-2026-109518.json) (verified)

Debian 12 has been with the volunteer LTS team since July 2026 (topic 3 notes). There the OpenSSH bugs of July to October are "no DSA" and "postponed" too (tracker, verified). Do not start a new box on it.

**Xray and Go**
- Xray-core's advisory page lists one entry: GHSA-5wf9-h793-w73c, low, 2026-07-10, about pinned certificates (Hysteria 2, gRPC). REALITY is not affected — [advisories](https://github.com/XTLS/Xray-core/security/advisories), read as a copy of 2026-09-24; the Go vulnerability database has the same single entry as [GO-2026-6651](https://raw.githubusercontent.com/golang/vulndb/master/data/osv/GO-2026-6651.json) (verified)
- Go published security releases on 12 days in 2026 (11 in 2025, 6 in 2024). Xray v26.11.9 was built with Go 1.27.3. Go 1.27.4 (2026-11-10) and 1.27.5 (2026-12-08) came later. They fix `net/http`, `encoding/json`, `mime` and the build tools — [Go release history](https://raw.githubusercontent.com/golang/website/master/internal/history/release.go); the Go version was read from the program file in the topic 8 lab folder (verified)
- REALITY's server side is "a fork of package tls in latest Go" — [README](https://github.com/XTLS/REALITY). v26.11.9 pins a version of 2026-11-08 (`go.mod`) (verified)
- v26.11.9 also carries a library with a public hole: `klauspost/compress` before 1.20.2, CVE-2026-116591 (2026-10-26, crafted zstd data crashes the program) — [CVE record](https://raw.githubusercontent.com/CVEProject/cvelistV5/main/cves/2026/116xxx/CVE-2026-116591.json) (verified). Topic 24 read the code: Jerry's setup does not reach it.
- Xray v26.12.22 appeared on the day of writing. It keeps MPTCP off, pins the same REALITY version and has `compress` 1.20.4 — [go.mod](https://raw.githubusercontent.com/XTLS/Xray-core/v26.12.22/go.mod) (verified). Topics 8 and 24 decide when to move the pin.

**Read-only checks for this section**

```sh
uname -r          # 24.04: 6.8.0-149 or higher; 26.04: 7.0.0-43 or higher. Debian 13: uname -v shows 6.12.113-1 or higher
ss -M -H -l -n    # lists Multipath TCP listeners. No output = none
sysctl -n net.mptcp.enabled
/usr/local/bin/xray version | head -n 1     # v26.10.31 or higher
```

The version numbers come from the sources above. The `ss -M` line is lab-tested with the `ss` of Ubuntu 24.04; the others are ordinary queries.

### Inferences
- The two missing Go releases do not touch what a raw TCP + REALITY inbound uses. So they are no reason to hurry. (My reading of the package names, not a code review.)
- A Go fix in `crypto/tls` reaches REALITY only when the fork takes it over. Rebuilding with a newer Go is not enough. Go fixed `crypto/tls` in six months of 2026 (January, February, April, July, August, October).
- One advisory does not prove that Xray is clean. It is a fast-moving project with few eyes on its security. "No known hole" is the honest wording, and the reason for the sandbox.
- Debian is not careless. It rates these OpenSSH bugs as minor and collects them for a point release. The result is still that a scanner will list 19 open CVEs on an up-to-date Debian 13.

### Gaps
- Whether the REALITY fork contains every `crypto/tls` fix of 2026: not checked.
- Whether CVE-2026-98432 has been used in real attacks: no evidence found, and the Project Zero article was not read.

## 3. Supply chain

### Takeaway
The large cases of 2026 that I read about went through stolen logins or tokens of maintainers and were found within hours to days. xz (2024) was different: a maintainer who had earned trust over years put the backdoor in (own knowledge), and it took a month to find. The defence that fits a small tool is short: few outside files, each pinned by hash, no Python dependencies, and no rush to the newest version.

### Cited Findings
- xz (CVE-2024-3094). The bad version reached Debian unstable on 2024-02-26 and was withdrawn on 2024-03-28 — [changelog](https://changelogs.ubuntu.com/changelogs/pool/main/x/xz-utils/xz-utils_5.6.1+really5.4.5-1ubuntu0.2/changelog). Ubuntu: "No released versions of Ubuntu were affected" — [Ubuntu](https://ubuntu.com/security/CVE-2024-3094) (verified). Debian stable was not affected either (own knowledge). Ubuntu 24.04 shows the version `5.6.1+really5.4.5`: that is the clean 5.4.5, not the bad one.
- Trivy, 19 March 2026. With stolen logins, someone published a false Trivy v0.69.4 on GitHub Releases and moved 76 of 77 version tags of its GitHub Action to malicious commits — [CVE-2026-33634](https://raw.githubusercontent.com/CVEProject/cvelistV5/main/cves/2026/33xxx/CVE-2026-33634.json), [Kaspersky](https://www.kaspersky.com/blog/critical-supply-chain-attack-trivy-litellm-checkmarx/55510/). It is in CISA's list; the entry names "all tokens, SSH keys, cloud credentials" (verified)
- litellm on PyPI, March 2026, through a token lost in the Trivy case: false versions were up for 2 hours 32 minutes and were downloaded over 119,000 times. 40 to 50% of installs were unpinned. PyPI recommends lock files with hashes and a waiting time of days — [PyPI, 2026-04-02](https://blog.pypi.org/posts/2026-04-02-incident-report-litellm-telnyx-supply-chain-attack/) (verified)
- CISA's list has further entries of this kind: `tj-actions/changed-files` and `reviewdog` (GitHub Actions, March 2025), Nx Console (May 2026), an ESLint package on npm (added January 2026) (verified, link in section 7)
- APT itself, CVE-2026-109518, public on 2026-11-04. Someone on the network path, or a malicious mirror, could make APT install an unverified package as root over plain HTTP. It needs `Acquire::Retries` above 0; the default is 3 since Debian 12 and Ubuntu 22.04. Fixed in apt `2.8.4ubuntu0.1` (24.04) and `3.2.1ubuntu0.1` (26.04) — [Ubuntu blog](https://ubuntu.com/blog/apt-vulnerability-fixes-available), [CVE page](https://ubuntu.com/security/CVE-2026-109518) (verified)
- The December 2026 cloud images have the fix (24.04: `2.8.4ubuntu0.1`, 26.04: `3.2.2ubuntu0.1`) and still use `http://` sources — image files under `/home/user/lab/ubuntu-defaults/` (verified)

### Inferences
- A tag on GitHub is not a fixed thing. Only a commit hash or a file hash is. Xray releases are unsigned (topic 8), so the SHA-256 in Jerry's source is the only check there is.
- Jerry itself has no Python dependency (`dependencies = []` in `pyproject.toml`, verified). So the PyPI cases cannot reach it today. Keep it that way.
- A version that is a week old has survived the hours or days in which the registry cases were found. That is no guarantee: xz took a month.
- For the first upgrade on an image older than November 2026:
  `apt-get -o Acquire::Retries=0 update && apt-get -o Acquire::Retries=0 …`. Check: `dpkg-query -W apt`. (From Ubuntu's text. Topic 3 has the full command and ran it on a current image. With retries off, one lost connection makes the run fail: repeat it.)

### Gaps
- No case found in which `XTLS/Xray-install` or an Xray release was tampered with. I searched titles only.

## 4. What matters only after a break-in

### Takeaway
There is no shortage of ways from a normal user to root on Linux. On this box they matter in one case only: someone has taken over the Xray process. The sandbox and the automatic reboot are the answer. Everything finer is wasted effort.

### Cited Findings
- needrestart: CVE-2024-48990 and four more (2024-11-19), and again CVE-2026-124757 (2026-11-17) — [USN-7117-1](https://ubuntu.com/security/notices/USN-7117-1), [CVE-2026-124757](https://ubuntu.com/security/CVE-2026-124757) (verified)
- sudo: CVE-2025-32463 (2025-06-30), in CISA's list since 2025-09-29 — [USN-7604-1](https://ubuntu.com/security/notices/USN-7604-1) (verified)
- snapd: CVE-2026-3888 (2026-03-17); shadow: CVE-2026-150246 (2026-12-15), which needs a privileged program that passes on a name chosen by the attacker — [CVE-2026-3888](https://ubuntu.com/security/CVE-2026-3888), [CVE-2026-150246](https://ubuntu.com/security/CVE-2026-150246) (verified)
- udisks: CVE-2025-6019 (2025-06-17). Its partner in PAM, CVE-2025-6018, which would open it to SSH users, does not exist on 24.04 ("code not present") — [CVE-2025-6019](https://ubuntu.com/security/CVE-2025-6019), [CVE-2025-6018](https://ubuntu.com/security/CVE-2025-6018) (verified)
- cloud-init: CVE-2026-122155 (2026-12-10). On OpenStack with a config drive, every local user could read the instance's admin password — [CVE-2026-122155](https://ubuntu.com/security/CVE-2026-122155) (verified)
- Smaller ones, rated medium, in August and September 2026: udisks (CVE-2026-7867), systemd-homed (CVE-2026-16742), util-linux (CVE-2026-76642). The first two need things that a plain server does not have (a console session, a homed user) — Ubuntu CVE pages (verified)
- Kernel: "Copy Fail" CVE-2026-31431. Public on 2026-04-29; Ubuntu switched the module off the next day; fixed kernel for 24.04 on 2026-05-19; 26.04 was never affected — [Ubuntu blog](https://ubuntu.com/blog/copy-fail-vulnerability-fixes-available). "Dirty Frag" CVE-2026-43284 and "Fragnesia" CVE-2026-46300 followed in May — [CVE-2026-46300](https://ubuntu.com/security/CVE-2026-46300) (verified)
- Kernel entries added to CISA's list: 4 in 2024, 7 in 2025, 10 in 2026 (to 18 December). By their descriptions nearly all need a local user or physical access (verified, own count)

### Inferences
- The admin's account has `sudo` without a password. Whoever has it is root already and needs no bug.
- The Xray user has no shell and no sudo. For an intruder in that process, a kernel bug is the way up. The sandbox of topic 8 takes away many of the system calls and modules that such bugs use; the automatic reboot takes away the known bugs.
- What does root bring on a box that holds only a proxy? The address (for spam and attacks), the owner's traffic data, and the REALITY key. That is bad, but a rebuild ends it.

### Gaps
- Not tested: whether topic 8's sandbox stops these bugs. Its final file sets `RestrictAddressFamilies=AF_INET AF_INET6`, so a process inside it cannot open the `AF_ALG` sockets that Copy Fail needs (own knowledge).

## 5. The admin's side

### Takeaway
The laptop and the provider account are the weakest points of the whole arrangement, and nothing on the server can help. Three habits do most of the work: 2FA at the provider, a passphrase on the key, no provider token lying around.

### Cited Findings
- At Google Cloud's customers, holes in software overtook weak passwords as the first way in during the second half of 2025 — [Infosecurity Magazine](https://www.infosecurity-magazine.com/news/cloud-attackers-prefer-exploits/), [BleepingComputer](https://www.bleepingcomputer.com/news/security/google-cloud-attacks-exploit-flaws-more-than-weak-credentials/) (title only, vendor; web applications weigh heavily there)
- The malware of March 2026 took "SSH keys, cloud access tokens" and `.env` files from developers' machines — [Kaspersky](https://www.kaspersky.com/blog/critical-supply-chain-attack-trivy-litellm-checkmarx/55510/) (verified)
- Fake install pages for a known developer tool spread password stealers in March 2026 — [Malwarebytes](https://www.malwarebytes.com/blog/news/2026/03/fake-claude-code-install-pages-hit-windows-and-mac-users-with-infostealers) (title only)
- Mandiant's incidents of 2025: exploits 32%, voice phishing 11%, earlier break-in by others 10%, email phishing 6% — [M-Trends 2026](https://cloud.google.com/blog/topics/threat-intelligence/m-trends-2026?hl=en) (verified; large organisations, so weak evidence for you)

### Inferences
- A key file without a passphrase is as good as stolen once a stealer runs. With a passphrase the thief needs more: the typed passphrase, or access to the running agent. A hardware key is the only strong answer, and optional here.
- Whoever opens the provider panel has the console, the rescue system and the disk. No sshd setting matters then. That is why 2FA stands above most server items.
- Share links lie in plain text in client apps and chats. Treat them like passwords.
- If the laptop is lost: remove the key through the provider console, or simply rebuild.

### Gaps
- No reliable figure for how often stealer logs contain SSH keys or logins of VPS providers.

## 6. Threats particular to a proxy

### Takeaway
The most likely way to lose this server is not a hack. It is an abuse complaint: a leaked link, or a proxy port left open to everyone.

### Cited Findings
- Xray refuses private and reserved addresses by default for traffic that comes in over VLESS. So somebody with a link cannot reach the server's own services or the provider's metadata address — source `proxy/freedom/freedom.go`, `getDefaultFinalRule`, v26.11.9 (verified). `IPAddressDeny=` in the service file works as a second wall — lab-tested (topic 8 notes)
- Scanners look for open proxies all the time — [SANS ISC, "/proxy/ URL scans with IP addresses"](https://isc.sans.edu/diary/32800), [Censys, "Unauthenticated SOCKS Proxies"](https://censys.com/?p=3949) (title only)
- Panels for Xray had holes of their own: 3x-ui CVE-2026-55477, x-ui CVE-2026-79316 (both need a panel login) — [record](https://raw.githubusercontent.com/CVEProject/cvelistV5/main/cves/2026/55xxx/CVE-2026-55477.json) (verified). Jerry has no panel. That is a security feature.
- Providers lock servers over abuse; Hetzner has a guide for getting a locked server back — [Hetzner docs](https://docs.hetzner.com/robot/dedicated-server/troubleshooting/guideline-in-case-of-server-locking/) (title only)

### Inferences (own knowledge)
- **People with the link** act from your address. You get the complaint. One ID per person lets you withdraw one without touching the rest. (Jerry V1 writes a single user, so today one link is everybody's link.) Topic 13 has the rules against abuse.
- **An inbound left open by mistake** (a SOCKS or API port on all addresses) is found and used within hours to days. The firewall stops it even when the Xray configuration is wrong. This is the firewall's main value here.
- **A broken-into proxy** shows the intruder which sites the owner visits, when, and how much. It does not show the content of HTTPS pages. The box can send spam and attacks from the owner's address, and the provider will switch it off.
- **Blocking of the address by a network** is an availability problem and outside this list.

### Gaps
- No numbers on how often providers suspend small proxies.

## 7. The AI question, as of December 2026

### Takeaway
AI has multiplied the bugs that are found and the updates you get. Known attacks did not follow at first. Since the middle of 2026 they do: CISA's list grows twice as fast as a year before, and sooner after publication. I found nobody who shows how much of that is AI and how much is CISA's new rules. For a server that nobody watches, one thing follows: patching and rebooting must run by themselves. One case of 2026 shows why.

### Cited Findings

**How many vulnerabilities**

| Count | 2023 | 2024 | 2025 | 2026 (up to) |
| --- | --- | --- | --- | --- |
| CVEs published (Epoch AI) | | | 47,800 | 121,413 (21 December) |
| Added to CISA's list of exploited vulnerabilities | 187 | 186 | 245 | 377 (18 December) |
| of these: Linux kernel | | 4 | 7 | 10 |
| Ubuntu security notices, all releases | 986 | 892 | 1,178 | 2,367 (21 December) |
| Ubuntu notices for 24.04 | | 260 | 542 | 1,246 (22 December) |
| of these: touching a package of the default 24.04 server image | | | 100 | 272 (22 December) |
| of these: kernel of the image / OpenSSH | | | 21 / 2 | 20 / 5 |
| Debian security advisories (DSA) | | 246 | 253 | at least 637 (search on 22 December) |

- CVEs: [Epoch AI, from the CVE program's own repository](https://epoch.ai/data/cve?view=graph); totals are my sums of its monthly rows. November 2026 alone: 17,221, about 570 a day. Second source: VulnCheck counted 100,222 on 2026-11-13 — [eSecurity Planet](https://www.esecurityplanet.com/vulnerabilities/news-2026-cves-100000-severity-scores-patch-priorities/) (verified). Part of the growth is a change in book-keeping: the kernel project gives a CVE number to almost every fix (Epoch says the same of 2024 and 2025).
- A headline that gives "409K" CVEs for 2026 is wrong. 409,080 is the total of all years — [Help Net Security, 2026-12-17](https://helpnetsecurity.com/2026/12/17/cve-exploited-vulnerabilities-2026) (the page does not label the figure; the reading as a running total is mine)
- CISA: [list, version 2026.12.18, 1,861 entries](https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json) (verified, own count). 270 of the 377 entries of 2026 are CVEs of 2026, the rest are older. Since 11 June 2026 the entries follow a new directive, BOD 26-04, and 193 of 244 carry a deadline of 3 days for US agencies.
- Ubuntu: [notices API](https://ubuntu.com/security/notices.json) (verified, own count; the image row compares package names with the image's package list). December 2026 has 48 notices for the image so far, the highest month.
- Debian: counted from the first numbers of each year, [DSA 5593](https://lists.debian.org/debian-security-announce/2024/msg00000.html), [5839](https://lists.debian.org/debian-security-announce/2025/msg00000.html), [6092](https://lists.debian.org/debian-security-announce/2026/msg00000.html), and the highest one found, [6728](https://lists.debian.org/debian-security-announce/2026/msg00651.html) (verified from list titles)

**How many are used in attacks, and how soon**

| CISA's additions | 1st half 2025 | 2nd half 2025 | 1st half 2026 | 2nd half 2026 (to 18 December) |
| --- | --- | --- | --- | --- |
| Entries | 132 | 113 | 146 | 231 |
| Median days from CVE publication to listing | 24 | 31 | 24.5 | 7 |
| Listed within 7 days of publication | 42% | 37% | 37% | 51% |

Own count from CISA's list and the 622 CVE records behind it (verified). The day of listing is not the day of the first attack. Entries per month in 2026, January to June: 17, 28, 26, 31, 21, 23; July to December: 26, 31, 43, 36, 44, 51 (18 days). CISA changed its rules in June, and I did not read the new directive, so part of the rise may be a change of method. A steady climb rather than one step speaks for more or faster reports, but it proves nothing.

- What the list means for this box: in 2026 it took in ten entries for the Linux kernel, one for OpenSSH (musl without PAM, section 1) and one for the telnet server of GNU InetUtils (CVE-2026-24061: login without a password, listed five days after publication). The kernel entries need a program on the box first. Two descriptions do not say so outright (CVE-2025-39682 in the kernel's TLS code, CVE-2026-53266 in `ebtables`), but nothing here uses those parts (list: verified; reading: mine)
- VulnCheck, first half of 2026: 495 newly known-exploited vulnerabilities, 10% more than in the half-year before; CVEs grew 45% in the same time. 23.43% were exploited on or before the day of publication (28.93% in 2025). Median from publication to first known attack: 80 days (120 in 2025). About 200 were attacked within 31 days, against 194 and 196 in the years before. One third of the 495 are content management systems — [VulnCheck, 2026-07-28](https://www.vulncheck.com/blog/state-of-exploitation-1h-2026) (verified; a vendor that sells this data)
- Bugs credited to AI: 14 of 1,061 (1.3%) are known to be exploited. Of 126 CVEs from Project Glasswing: one (same source).
- Root Evidence: 625 CVEs of all years appear in insurance losses. More than half are in VPN and firewall devices, business and web servers, and remote-access tools — [Help Net Security, 2026-12-17](https://helpnetsecurity.com/2026/12/17/cve-exploited-vulnerabilities-2026) (verified, vendor)
- Mandiant puts the mean time to exploit at minus 7 days for 2025, so on average before the patch. And: "we do not consider 2025 to be the year where breaches were the direct result of AI" — [M-Trends 2026](https://cloud.google.com/blog/topics/threat-intelligence/m-trends-2026?hl=en) (verified; large organisations)

**What AI systems really found**
- April 2026, Mythos Preview: a 27-year-old crash bug in OpenBSD, a remote root hole in FreeBSD's NFS, several ways from user to root on Linux. Remote Linux kernel bugs were found, but the model could not use any of them. A working attack from a published fix cost under $1,000 and half a day — [Anthropic, 2026-04-07](https://www.anthropic.com/research/mythos-preview) (verified)
- October 2026: that limit fell. The remote root exploit of section 2 — [Anthropic, 2026-10-27](https://www.anthropic.com/research/discovering-vulnerabilities-with-claude) (verified)
- Glasswing, May 2026: 23,019 candidates; 1,752 reviewed by people; 1,587 real; 1,094 really high or critical; about 530 reported to projects, 75 patched by then — [Anthropic, 2026-05-22](https://anthropic.com/research/glasswing-initial-update) (verified). All Anthropic figures come from the maker of the tool.
- An example of a wrong rating: a bug in OpenSSH's `sftp` client was "critical" for the model and "low" for the reviewers and the project — [ANT-2026-T6EKK5DB](https://red.anthropic.com/2026/cvd/findings/ANT-2026-T6EKK5DB) (verified)

**How maintainers describe it**
- OpenSSH, 10.5 release notes, 2026-08-11: more frequent releases "for now", because bugs found by AI tools were found again by others soon after, so attackers may find them too. Many AI reports have no security effect under a realistic threat model — [release notes](https://www.openssh.org/txt/release-10.5) (verified, summarised)
- Linux kernel, Willy Tarreau: 2 to 3 reports a week two years ago, about 10 a week last year, 5 to 10 a day since January 2026. Most are correct. More maintainers had to help — [quoted 2026-04-03](https://feeds.simonwillison.net/2026/Apr/3/willy-tarreau/) (verified, second hand)
- curl: 22 security fixes in one release on 2026-10-14, one of them high — [Ubuntu blog](https://ubuntu.com/blog/curl-vulnerabilities-fixes-available) (verified)
- Canonical: "a vulnerability does not automatically equal a system compromise", and "the speed and duration of your patching lifecycle is more critical than ever" — [Ubuntu blog](https://ubuntu.com/blog/responding-to-a-new-threat-landscape) (verified)

### Inferences: in plain words

**What this changes for your box**
1. More updates than a person can read: about five notices a week for a default server. Of the 272, the 5 for OpenSSH, a part of the 20 for the kernel and perhaps a few for libraries touch code that a stranger can reach here. You cannot tell which without reading them all, so let the machine install them all.
2. The days after a fix is published are the dangerous ones. The fix shows where the hole is, and turning it into an attack no longer needs a rare expert. Half of CISA's newest entries were listed within a week of publication. A patch that waits for you, or for a reboot, is worth less than it was.
3. Old, quiet code in the kernel gets searched. Expect another CVE-2026-98432. Between the news and the fixed package lay 21 to 27 days on Ubuntu. No setting closes that gap fully. Fewer kernel features in reach make it smaller.
4. "It takes a race and thousands of tries" protects less than before. A machine is patient.
5. A server that stops updating goes bad faster. "Set up once, then forget it" is fair only with automatic updates, automatic reboots, and a date on which you rebuild.

**What it does not change**
1. How servers of this kind fall: passwords, stolen keys, open ports, web panels. None of that needs AI.
2. Key-only SSH is still the right lock. Nobody has shown a practical way past it on a 64-bit Ubuntu or Debian server; regreSSHion came closest.
3. The attacker's taste. Attacks go to things with many copies or rich owners: firewalls, VPN devices, web applications, WordPress. CISA's entries of the second half of 2026 are led by Microsoft, Mitel, Cisco and Fortinet. A single proxy box is by-catch.
4. The need for heavy tools. None of the numbers above argues for one.

### Gaps
- The VulnCheck figure for "within 31 days" must compare half-years, because 28.93% of the 884 entries of 2025 is already about 256. The page as I read it does not say so.
- Nobody can count attacks that are never noticed. All figures here are for known exploitation.
- Open: whether the jump since July 2026 means more attacks, faster reports or new counting rules. VulnCheck's report for the second half of 2026 was not out yet, as far as I saw.

## 8. The map: threat, items, what is left

Likelihood is my judgement for this box, not a measured value.

| Threat | How likely | Items that reduce it | What is left |
| --- | --- | --- | --- |
| Password guessing | certain, daily | 3.9 and 3.12 (keys only, tested), 5.13 | nothing worth naming |
| Remote hole in the kernel, sshd or a library | low per year, grows with age | 2.3, 2.7, 2.9, 2.4, 1.5, 1.6; NEW: MPTCP off, drop IP options | the 3 to 4 weeks before the package arrives; updates that stop in silence (topic 3 found three such gaps and closes them) |
| Remote hole in Xray | low, not known | 8.2 (not older than v26.10.31), 8.6, 8.7, rebuild date | traffic data and the REALITY key of this box |
| Port left open by mistake | medium | 4.4 to 4.8, 4.13; listen on loopback | a mistake inside port 443 itself |
| Stolen laptop key | medium | 0.3 (passphrase, own key per server), 0.4 | a stealer that reads the agent |
| Provider account taken over | low to medium | 0.1 (2FA), no API token stored | the provider's own support desk |
| False or tampered download | low | 8.2 (hash), no unpinned script as root (8.3), 2.1 with `Acquire::Retries=0` | a bad release that you pin yourself |
| Someone in the middle at first contact | low | 1.2, 1.3 | skipping the check |
| Leaked link, abuse, suspension | medium | one ID per person, 4.21, topic 13's rules | one bad user is enough for a complaint |
| Break-in on another machine reuses your secrets | low | nothing else on the box; keys made fresh per server | none |
| From Xray process to root | only after a break-in | 2.7, 8.6, 8.7 | unknown kernel bugs |
| Provider, or whoever has access there | cannot be measured | 8.10, nothing else on the box | everything the machine holds |

## 9. Top 15 for this box, by risk reduction

"Known setup": does it still protect when the attacker has read Jerry's code? "Care": does it need a person later?

| # | Item | Known setup | Care | Why it stands here |
| --- | --- | --- | --- | --- |
| 1 | Key-only SSH, no root login (3.9, 3.12), cloud-init off (5.13) | yes | none | ends the one attack that happens every day; cloud-init is the one program that could undo it at a later boot (topic 5) |
| 2 | Automatic security updates with needrestart (2.3, 2.9, 1.5, 1.6), plus topic 3's lines against updates that stop in silence | yes | none | the only answer to holes that are not known yet |
| 3 | Automatic reboot (2.7) | yes | none | without it, number 2 does not cover the kernel |
| 4 | Nothing else listening: firewall plus one check (4.4 to 4.8, 4.13) | yes | none | catches your own mistakes |
| 5 | Xray as its own user (part of 8.3) in a sandbox (8.6, 8.7) | yes | none | the exposed program that apt does not update |
| 6 | Xray pinned by hash, no unpinned script from the internet as root (8.2, 8.3) | yes | at each new version | cuts the supply chain to one file |
| 7 | 2FA at the provider (0.1) | yes | none | the console beats every other item |
| 8 | Own key per server, with a passphrase (0.3) | yes | none | the most valuable file on the laptop |
| 9 | Host key check at first contact (1.2) | yes | none | the one moment when the network can win |
| 10 | Nothing else of value on the box (NEW) | yes | none | turns a disaster into a rebuild |
| 11 | First upgrade right away, with retries off, then reboot (2.1, 11.1) | yes | none | old images carry the two holes of autumn 2026 |
| 12 | Release with years left, and a rebuild date (0.5, 12.2) | yes | once in years | updates end with the release |
| 13 | No access log (8.10) | yes | none | what is not there cannot leak, and cannot fill the disk |
| 14 | MPTCP off; drop IP options (NEW) | yes | none | cheap doors to close, no upkeep |
| 15 | One ID per person; block outbound port 25 (NEW, 4.21) | yes | when a link leaks | keeps the provider happy |

Ranks 1 to 5 carry most of the weight. The order from 9 on is a matter of taste. Topic 24 judged round 1's list on its own. It calls the items of ranks 1 to 13 "needed" (number 10 is not in its table) and those of ranks 14 and 15 "nice".

Two settings in number 14. The first ran without side effects in topic 24's lab (sshd of both releases, two Xray versions), but not on a booted server. The second is untested here.

```sh
# /etc/sysctl.d/60-no-mptcp.conf
net.mptcp.enabled = 0
# check: sysctl -n net.mptcp.enabled   -> 0          undo: remove the file, sysctl -w net.mptcp.enabled=1
```

```text
# /etc/ufw/before.rules, right after the line "# End required lines"
# (rule copied from the mitigation text on https://ubuntu.com/security/CVE-2026-98432)
-A ufw-before-input -p tcp -m u32 --u32 "0>>24&0x0f=6:15" -j DROP
# load: ufw reload   check: iptables -S ufw-before-input | grep u32   undo: delete the line, ufw reload
```

Normal IPv4 traffic does not use IP options. Ubuntu states that ordinary TCP connections, UDP and IPv6 keep working and that the rule survives a reboot. The rule sits in a file that belongs to the ufw package, so a later ufw update may ask about it: see topic 2 before using it.

## 10. Items that do little here

Not useless everywhere. Little for one key-only proxy box that nobody watches.

| Item | Why |
| --- | --- |
| Another SSH port (3.16) | Less log noise. No protection: scanners look on all ports (topic 24 notes), and a fixed "Jerry port" would mark the server (topic 24) |
| fail2ban, sshguard, CrowdSec, `ufw limit` (4.9, 4.14 to 4.20) | There is no password to guess. They read text that attackers write, as root, and can lock you out (topics 2, 22, 23). One fair point for them: regreSSHion needed about 10,000 tries. OpenSSH slows such clients by itself from 9.8 on. That covers 26.04 (10.2) and Debian 13 (10.0), not 24.04 (9.6) |
| SSH crypto file, ssh-audit, new moduli (3.13, 3.15) | No attack of these years that I found goes through the default algorithms |
| Editing `50-cloud-init.conf` (3.10) | `00-hardening.conf` wins anyway, and cloud-init writes the file again (lab-tested, topics 22 and 23) |
| auditd, AIDE, rkhunter, ClamAV, `debsums`, Lynis every month (7.12, 9.25) | They write reports. An intruder with root can switch them off |
| Login alerts, drift check, weekly digest, CVE summary (9.14, 9.15, 9.17, 9.23) | Each one ends with a person. Here there is none |
| Livepatch (2.11) | Came 20 days after the package in the case that mattered |
| Reading advisories (12.4) | 272 a year for this image |
| Blacklisting rare modules (7.5, 7.6), `kptr_restrict` and the like (6.5) | Help only after a break-in. Blocking `algif_aead` did stop Copy Fail, but nobody knew that name before |
| Password ageing, PAM rules, separate partitions, GRUB password, `umask`, `TMOUT`, banners (7.11, 7.12) | Made for shared machines with many users. Ageing can even lock you out (topic 1) |

## 11. The four adversaries

**Scanning of the whole internet.** This is the attacker you really have, every minute. It does not know you and does not read your setup. It tries passwords and yesterday's holes on every address. A good setup beats it almost completely: no passwords, two ports, current software. What stays is the time between a new hole and the fixed package. The scanner can use that time too.

**Someone who already runs code on the box.** Most likely inside the Xray process. The setup can make the next step hard: own user, sandbox, no secrets nearby, current kernel. It cannot make it impossible, because new ways to root turned up in most months of 2026 (section 4). It also cannot tell you that it happened, because nobody is looking. So plan for it: assume that a box may be lost, keep nothing on it, and rebuild on a schedule. A rebuild from Jerry, with fresh keys, is the only cleaning that can be trusted.

**The hosting provider.** It owns the machine under your machine. It can read memory and disk, copy the server, open a console, and see every connection. No setting prevents that; disk encryption does not either, because the key is in memory while the server runs. What you can do is give it little: no access log, no other data, no reused key. Choose the provider with care. The setup cannot replace trust.

**An observer on the network.** It sees your address talking to the server on ports 22 and 443, how much and when. It can read the SSH version banner. It cannot read the traffic. Once, at the first contact, it can also interfere: pretend to be the server (hence the host key check), or, on an image from before November 2026, slip a false package into the first upgrade (hence retries off). The server setup does not hide that a server exists, or that you use it. How well REALITY hides what it is belongs to the Xray part, not to this list.

## 12. For other topics

- **Topic 3:** `-updates` against `-security` for CVE-2026-98432: 6 days on 24.04, 5 on 26.04 (dates in section 2). Livepatch came on 2026-11-30. `Acquire::Retries=0` for the first run. Half of CISA's newest entries were listed within a week of publication (section 7): that speaks for a daily run and against a long wait for the reboot.
- **Topic 2:** the rule against IP options needs a live test (with `iptables-nft`, after `ufw reload`, after a ufw package update). The module `xt_u32` is in the kernel packages of both cloud images (verified, topic 21's lab folder). Ubuntu's version for plain nftables: `ip protocol tcp ip hdrlength > 5 counter drop`.
- **Topic 6:** `net.mptcp.enabled = 0` is lab-tested by topic 24; what is missing is a test after a real reboot. Nothing in this setup uses MPTCP: Xray v26.11.9 does not (lab-tested), and sshd's socket unit does not ask for it on either release (unit files read).
- **Topics 2 and 9:** a listening audit with `ss -ltn` does not show whether a port speaks MPTCP. Add `ss -M -H -l -n`, which must print nothing.
- **Topic 19:** 19 open OpenSSH CVEs on Debian 13; the dates of DSA-6568-1 and of the APT advisory. The CVE record for APT names 2.6.2 (Debian 12) and 3.0.4 (Debian 13) as fixed and links `debian-security-announce/2026/msg00526.html`, which I did not read.
- **Topic 8:** its final sandbox file allows only `AF_INET` and `AF_INET6`. That also blocks the socket type that Copy Fail used (own knowledge, not tested).
- **Topic 24:** its notes reach the same verdict on CVE-2026-98432 and on automatic reboots. We worked separately.
- **Verdicts that differ between the notes, for the report to settle:** SSH crypto file (3.13): "rec" in topics 1, 21, 22 and 23, "opt" in 24 and here. `ssh-audit` (3.15): "rec" in 1, 22 and 23, "opt" here. cloud-init off (5.13): "rec" in 21 and 22, "must" in 5, 24 and here. Module blacklist (7.5): "rec" in 21 and 22, "opt" here. fail2ban (4.15): "rec" in 21, 22 and 23, "opt" in topic 2 and here. Sandbox (8.6): "rec" in 8 and 21, "must" in 24 and here. Outbound port 25 (4.21): "opt" in topic 2, "rec" here.

## 13. What this run did not settle

- Not read: the Project Zero article of December 2026 on CVE-2026-98432 (headlines only), The Register's piece on 100,000 CVEs (the site sent the reader elsewhere), the full text of the blogger's test in section 1.
- Not found: how many small VPS are really broken into, how often stealers take SSH keys, how often providers suspend proxies.
- Not checked: the text of CISA's directive BOD 26-04, dates of Debian's fixes, whether REALITY's fork has all Go fixes, Google's count of 90 zero-days.
- The likelihoods in section 8 and the order in section 9 are judgement. The facts under them are sourced.
- Method notes: 24 page fetches, three of them without usable text. Several pages came as stored copies, up to three months old for Xray's advisory page. Page contents reached me through a summarising tool, so quotations from web pages are as that tool gave them. Facts from Ubuntu, CISA, the CVE program, Go, Xray and the kernel documentation were read directly from the files.
