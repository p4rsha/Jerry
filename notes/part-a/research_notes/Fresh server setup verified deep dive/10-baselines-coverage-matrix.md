# Topic 10: hardening baselines, coverage matrix and audit tools

Research date: 2026-12-22. Labels: **verified**, **lab-tested**, **own knowledge**, as in the brief.

## Summary for the report

**Result.** The checklist holds up. No baseline fits this server as it is, and none should be chased. Of the CIS level 1 controls, about half are already true on a stock Ubuntu image, about 8 % come from the checklist, about 30 % do not matter with one admin and one service, and about 7 % have no effect or do harm. Only one small gap was new: a check that apt's signature checking was not switched off (rec, one read-only command).

**Table 2 is the part to publish** (section 3): 32 lines "the baselines say X, this tool does not, because Y", with evidence. The strongest ones:

- Password expiry locks the tool out by date, also with a key.
- Deny outgoing stops the proxy.
- AIDE and malware scanners bring a mail server and false alarms.
- An SSH banner or an own algorithm list marks every server of the tool.
- Locking kernel modules, as Lynis suggests, breaks the firewall after a restart.

**The baselines miss what decides here.** None requires automatic updates in a form that works on Ubuntu or Debian. None asks for a reboot. Neither CIS nor STIG has a control that switches SSH passwords off. Nothing covers pinned downloads, web panels by name, cloud-init, or a rollback.

**Audit tools: none on the server.** A finished server was broken in six ways: updates off, no reboot, old lists, a root web panel, Xray without sandbox, a changed binary. Lynis, CIS and STIG gave exactly the same marks as before. The CIS score of the *finished* server is lower than that of the fresh image (65.4 against 69.3 on 24.04). Lynis is also not read-only: it refreshes the package lists and so hides a dead updater. Ship own read-only checks (topic 9). Use Lynis and OpenSCAP only in the author's test lab.

**Packages.** Everything the checklist needs is in Ubuntu's `main` and gets free security updates. fail2ban is the only exception (`universe`, promised fixes only with Pro). This supports "optional at most".

**What the author's two statements mean here.**

1. *No liability; the attacker reads the code.* A list of skipped controls tells him nothing new and saves the author from "you forgot X". Of all baseline demands, the SSH banner and the SSH algorithm list are the ones visible from outside, and both would mark the servers.
2. *Throwaway box, set up and forgotten.* Baselines assume an auditor, many users and somebody who reads logs. Without them auditd, AIDE and remote logs are overkill. What works without attention stays: keys only, automatic updates with reboot, firewall, sandbox.

**Wording for the README.** Never "CIS compliant": the CIS terms forbid such claims. No copied text.

**Versions to name.** CIS Ubuntu 24.04 v2.0.0 (May 2026), Ubuntu 26.04 v1.0.0 (August 2026), Debian 13 v1.1.0 (August 2026), Debian 12 v2.0.0 (May 2026), STIG Ubuntu 24.04 V1R6 (July 2026).

## Corrections to round 1

- Round 1 (07-baselines-tools.md, version table) said: CIS Debian 12 is v1.1.0 | Correct: v2.0.0 since May 2026; v1.1.0 is only what ComplianceAsCode still follows | Source: [CIS, June 2026](https://www.cisecurity.org/insights/blog/cis-benchmarks-june-2026-update)
- Round 1 (07-baselines-tools.md, version table) said: CIS Ubuntu 26.04 v1.0.0 was published in September 2026 | Correct: 2026-08-26; the September post reports the month before | Source: [profile](https://github.com/ComplianceAsCode/content/blob/master/products/ubuntu2604/profiles/cis_level1_server.profile), [CIS, September 2026](https://www.cisecurity.org/insights/blog/cis-benchmarks-september-2026-update)
- Round 1 (07-baselines-tools.md, version table) said: CIS Debian 13 v1.0.0 is of mid-2026, v1.1.0 of September 2026 | Correct: 2025-12-16 and August 2026 | Source: [profile](https://github.com/ComplianceAsCode/content/blob/master/products/debian13/profiles/cis_level1_server.profile), same CIS post
- Round 1 (07-baselines-tools.md, summary) said: about half of CIS level 1 "applies directly", as work to do | Correct: about half is already true on the stock image; the setup adds about 20 controls | Source: section 2, lab-tested
- Round 1 (00-checklist.md, item 11.2) said: run Lynis before and after as a measure (rec) | Correct: leave it out for users. A server broken in six ways gets the same score | Source: section 7, lab-tested
- Round 1 (00-checklist.md, item 9.25) said: Lynis monthly (rec) | Correct: leave it out. Nobody reads it, and it refreshes the stamp that shows a dead updater | Source: section 7, Lynis `default.prf` and `include/tests_ports_packages`
- Round 1 (07-baselines-tools.md, A2) presents `usg` as the second audit for 24.04 | Correct addition: the same kind of audit runs without Pro through `openscap-scanner` and ComplianceAsCode. Neither is worth it for a user | Source: section 7, lab-tested

Confirmed: `usg` does not list 26.04; it follows CIS v1.0.0 for 24.04 ([docs](https://documentation.ubuntu.com/security/docs/compliance/usg/)).
Confirmed: Lynis 3.0.9 is the version in Ubuntu 24.04.
Confirmed: CIS 24.04 v2.0.0 has 333 controls and covers ufw only (role changelog).
Confirmed: outgoing deny is level 2 and breaks the proxy; no level 1 control needs it in v2.0.0.

## Checklist rows

NEW | Apt's trust switches are untouched | rec | once | script | command | lab-tested | Two read-only commands before the first apt run. Any output: stop and show it. Section 8.
NEW | HTTPS addresses in the Ubuntu sources | rec (opt in topic 3) | once | script | command (topic 3) | verified | Close call. Official Ubuntu addresses only.
NEW | All installed packages get free security updates | opt | once | script | command: `pro api u.pro.packages.summary.v1` | lab-tested | Ubuntu only. Four counters must be 0.
NEW | Page "what we skip and why" in the documentation | rec | once | human | nothing | verified | Table of section 3. Name the benchmark versions.
NEW | No compliance claim and no copied benchmark text | must | ongoing | human | nothing | verified | CIS terms for non-members.
3.13 | SSH crypto file | opt, off | once | built-in | nothing | lab-tested | The CIS lists for ciphers and key exchange equal the defaults. No argument from the baselines.
3.15 | ssh-audit | opt | once | human | nothing | verified | For the author, once per release.
4.14, 4.15 | Brute-force tool | opt | once | built-in | nothing | verified | fail2ban is in `universe`. No baseline requires it.
7.1 | AppArmor on | must | once | built-in | nothing (check) | lab-tested (topics 21 to 23) | CIS, STIG and ANSSI agree.
7.2, 7.3 | Core dumps and crash reports off | opt (was rec) | once | script | file | lab-tested | Services have a core limit of 0 already.
7.5, 7.6 | Module blacklists | leave out | once | – | nothing | lab-tested (topics 6, 21) | CIS level 1, no gain here.
7.7, 7.8 | `/tmp` and `/dev/shm` options | opt | once | – | nothing | lab-tested | Mostly set. `noexec` not needed.
7.9 | Account checks | opt | once | script | command | lab-tested | True on both images. Useful on unknown provider images.
7.10 | No third-party apt source | must | once | script | nothing | verified | R59.
7.11 | `umask`, `TMOUT`, `su`, banners | leave out | once | – | nothing | verified | An SSH banner would mark the server.
7.12 | Password ageing, PAM rules, partitions, GRUB password, auditd, AIDE, scanners | leave out | once | – | nothing | lab-tested (topics 1, 9) | Ageing, AIDE and scanners do harm.
9.25 | Lynis monthly | leave out | – | – | nothing | lab-tested | Blind to the faults that matter, and not read-only.
11.2 | Lynis before and after | leave out for users | once | human | nothing | lab-tested | Keep it for the tool's own tests. `systemd-analyze security xray` stays useful.

## 1. The baselines: version, date, releases, licence

### Takeaway

- All four target releases have a current CIS benchmark, all renewed in 2026. The free mapping that the open tools use lags behind for three of them.
- The CIS texts may not be copied into a public repository, and the tool may not claim to be "CIS compliant". Identifiers with your own short description are the safe form. The tables below use it.

### Cited findings

The CIS PDFs need a registration. I did not register. The CIS controls in these notes come from two free mappings: ComplianceAsCode (all four releases) and the ansible-lockdown role (Ubuntu 24.04 v2.0.0). Everything in this table is **verified** at the linked place unless it says otherwise.

| Baseline | Current version | Covers | What the free tools follow | Licence, and what you may use |
|---|---|---|---|---|
| CIS Ubuntu 24.04 | v2.0.0, May 2026: 122 recommendations added, 101 dropped, 69 moved, 129 updated ([CIS post](https://www.cisecurity.org/insights/blog/cis-benchmarks-june-2026-update)) | 24.04 | ComplianceAsCode still v1.0.0 of 2024-08-26 (312 controls); [UBUNTU24-CIS](https://github.com/ansible-lockdown/UBUNTU24-CIS) has v2.0.0 (333 controls) | see below |
| CIS Ubuntu 26.04 | v1.0.0, 2026-08-26 ([profile](https://github.com/ComplianceAsCode/content/blob/master/products/ubuntu2604/profiles/cis_level1_server.profile), [CIS post](https://www.cisecurity.org/insights/blog/cis-benchmarks-september-2026-update)) | 26.04 | v1.0.0 (347 controls), only on the development branch, marked as a draft | see below |
| CIS Debian 13 | v1.1.0, August 2026 ([CIS post](https://www.cisecurity.org/insights/blog/cis-benchmarks-september-2026-update)) | Debian 13 | v1.0.0 of 2025-12-16 (343 controls, [profile](https://github.com/ComplianceAsCode/content/blob/master/products/debian13/profiles/cis_level1_server.profile)) | see below |
| CIS Debian 12 | v2.0.0, May 2026 ([CIS post](https://www.cisecurity.org/insights/blog/cis-benchmarks-june-2026-update)) | Debian 12 | v1.1.0 of 2024-09-26 (310 controls, [profile](https://github.com/ComplianceAsCode/content/blob/master/products/debian12/profiles/cis_level1_server.profile)) | see below |
| DISA STIG Ubuntu 24.04 | V1R6, 2026-07-01, 194 rules ([role README](https://github.com/ansible-lockdown/UBUNTU24-STIG)) | 24.04. None found for 26.04 or Debian | V1R6 ([stig_ubuntu2404.yml](https://github.com/ComplianceAsCode/content/blob/master/controls/stig_ubuntu2404.yml)) | US government text, free to quote (**own knowledge**) |
| ANSSI BP-028 | v2.0, 80 recommendations in four levels ([anssi.yml](https://github.com/ComplianceAsCode/content/blob/master/controls/anssi.yml)) | any Linux; ready profiles for Debian 12 and 13 only | v2.0 | Open Licence 2.0 according to the PDF (**own knowledge**; the [download page](https://messervices.cyber.gouv.fr/guides/en-configuration-recommendations-gnulinux-system) names no licence) |
| Ubuntu Security Guide (`usg`) | Canonical's tool for the two above ([docs](https://documentation.ubuntu.com/security/docs/compliance/usg/)) | 24.04, 22.04, 20.04. 26.04 is not listed | CIS v1.0.0; STIG V1R6 since `usg` 24.04.9 ([guide of 2026-11-18](https://discourse.ubuntu.com/t/usg-profile-migration-from-stig-v1r1-to-stig-v1r6/92186)) | needs a Pro subscription |
| ComplianceAsCode | 0.1.83, 2026-11-27 ([repository](https://github.com/ComplianceAsCode/content)) | full files for 24.04, Debian 12 and 13. The 26.04 file of that release is an empty shell of 122 KB | – | BSD-3-Clause |
| dev-sec linux-baseline, ssh-baseline | 2.11.0 (2026-09-17), 2.8.1 (2024-08-21) ([linux](https://github.com/dev-sec/linux-baseline), [ssh](https://github.com/dev-sec/ssh-baseline)) | any Linux | – | Apache-2.0 |
| Lynis | 3.1.7, 2026-06-25 ([changelog](https://github.com/CISOfy/lynis/blob/master/CHANGELOG.md)) | any Linux | own tests | GPLv3. Naming test IDs is fine. Its code may be combined with an AGPL-3.0 project such as this one ([LICENSE](https://github.com/p4rsha/Jerry/blob/main/LICENSE), section 13), but there is no need for that |
| ssh-audit | 3.9.0, 2026-07-04 ([repository](https://github.com/jtesta/ssh-audit)) | OpenSSH of all four | own policies | MIT |
| Mozilla OpenSSH guideline | "Modern (OpenSSH 6.7+)" ([source](https://github.com/mozilla/infosec.mozilla.org/blob/master/docs/guidelines/openssh.md)) | not tied to a release | – | MPL-2.0 |

**CIS terms (verified, [terms for non-members](https://www.cisecurity.org/terms-of-use-for-non-member-cis-products), last changed 2022-01-03).** The PDFs are under CC BY-NC-SA 4.0, with extra terms on top. You may not put them on a website. You may not build other works directly on them. You may not claim a level of compliance with them. The page says nothing about naming control numbers or titles. The non-commercial clause also does not fit the AGPL-3.0 licence of this repository (**own knowledge**). So:

- Name the number, describe the control in your own words, link to the CIS page. Do not copy titles or texts in bulk.
- Never write "CIS compliant" or "passes CIS level 1" in the README. Write "compared with CIS Ubuntu 24.04 v2.0.0, deviations listed here".

**Numbers differ between versions.** Ubuntu 24.04 v2.0.0 and Ubuntu 26.04 v1.0.0 share 207 control numbers. They differ in 2.1.x, 5.1.x and 7.1.x. In the older v1.0.0 for 24.04 the logging, firewall and kernel sections have other numbers. These notes give the **26.04 v1.0.0** number, and the 24.04 v2.0.0 number where it differs.

**Two old recipes to stay away from.**

- The Mozilla guideline lists fixed key-exchange methods without any post-quantum method. OpenSSH 9.6 and 10.2 use a post-quantum exchange by default. Copying the list would switch it off (**verified** in the source file; defaults **lab-tested** with `sshd -T`).
- Its other lines (keys only, no root login, verbose log level) back item 3.9.

### Gaps

- No CIS PDF was read. Where a control needs its full text to judge, the notes say "by the free check".
- CIS Debian 12 v2.0.0 and Debian 13 v1.1.0 have no free mapping yet. CIS gives the same change counts for Debian 12 v2.0.0 and Ubuntu 24.04 v2.0.0, so the two probably match closely (own conclusion).

## 2. Coverage matrix

### Takeaway

- About half of CIS level 1 is already true on the stock Ubuntu image. The setup adds about 20 controls. About 30 % do not matter on this box, and about 7 % would do nothing or do harm.
- Only one small gap is left that the checklist did not have: apt's trust switches. A second one, HTTPS package sources, was in topic 3 as optional.
- The free audit content reports 24 (24.04) and 36 (26.04) controls of group A as failed on the finished server. The server is right in each case. The check wants an explicit line where the default already does it.

### Cited findings

**Groups.** A: already true on the stock image. B: done by a checklist item. C: relevant and missing. D: not relevant for one admin and one service. E: outdated, without effect, or harmful here. One control gets one group. The grouping is my judgement; the results behind it come from OpenSCAP runs on the two Ubuntu images (**lab-tested**). Debian was grouped by title only, not run.

| CIS level 1 server | Controls | A | B | C | D | E |
|---|---|---|---|---|---|---|
| Ubuntu 24.04 v1.0.0 | 251 | 124 | 21 | 0 | 90 | 16 |
| Ubuntu 24.04 v2.0.0 (by title) | 259 | 143 | 20 | 0 | 76 | 20 |
| Ubuntu 26.04 v1.0.0 | 274 | 149 | 21 | 4 | 80 | 20 |
| Debian 13 v1.0.0 (by title) | 262 | about 147 | 20 | 0 | 75 | 20 |
| Debian 12 v1.1.0 (by title) | 249 | 126 | 21 | 0 | 87 | 15 |

**The matrix.** CIS numbers are those of Ubuntu 26.04 v1.0.0. "24.04:" gives the number in v2.0.0 where it differs. STIG numbers are short for `UBTU-24-…`. R numbers are ANSSI BP-028. Descriptions are my own words. "Image" facts are **lab-tested** here or in the topic 21 notes; reasons cite the topic notes.

| Area | Baseline controls | Group | Checklist | Why |
|---|---|---|---|---|
| Rare file system modules | CIS 1.1.1.x; STIG 300039; R10 | D | 7.6 | Loaded only by local programs. Several are not even in the cloud kernel (topics 6, 21) |
| `/dev/shm` options | CIS 1.1.2.2.1–3 | A | 7.8 | `nosuid,nodev` is set. `noexec` (1.1.2.2.4): D |
| `/tmp` | CIS 1.1.2.1.1–3; R55 | A on 26.04, D on 24.04 | 7.7 | 26.04 has it as tmpfs with `nosuid,nodev`. `noexec`: D |
| Separate partitions | CIS 1.1.2.3–7; R28; Lynis FILE-6310 | D | 7.12 | One user, one disk. Not possible after the image is written |
| Package sources: keys, file rights | CIS 1.2.1.1, 3–10, 15; R59 | A | 1.6, 7.10 | True on the image |
| Package sources: apt's trust switches | CIS 1.2.1.12–14 (26.04 only); STIG 300001 | **C** | NEW | Safe by default. Nobody checks that it stays so (section 8) |
| Package sources: HTTPS | CIS 1.2.1.11 (26.04 only) | **C** | NEW in topic 3 | Image uses HTTP |
| Updates | CIS 1.2.2.1 (manual); STIG 700320, 700400; R61; Lynis PKGS-7392, 7420, KRNL-5830 | B | 2.1–2.7, 12.2 | Checklist goes much further (section 5) |
| AppArmor | CIS 1.3.1.x; STIG 100500, 100510; R37, R45 | A | 7.1 | On by default (topics 21 to 23). My lab kernel had none |
| Boot loader password, rights | CIS 1.4.x; STIG 102000; R5; Lynis BOOT-5122 | D | 7.12 | Whoever has the console is the provider or holds the provider login |
| Kernel self-protection | CIS 1.5.1, 3, 5, 6, 8, 9; STIG 600140, 700300, 700310; R9, R11, R14 | A | 6.5 | Ubuntu's defaults. Debian lacks only `ptrace_scope` (topic 6) |
| Core dumps, crash reports | CIS 1.5.4, 7, 10; STIG 600070; Lynis KRNL-5820 | D | 7.2, 7.3 | Services have a soft limit of 0 on both releases, `systemd-coredump` is not installed (1.5.11–12: A) |
| Login texts | CIS 1.6.x; STIG 200640–200680; Lynis BANN-7126, 7130 | A / D | 7.11 | File rights fine. Legal text: no reader |
| SSH banner | CIS 5.1.6 (24.04: 5.1.5); STIG 200640 | **E** | 7.11 | Makes servers recognisable (topic 24) |
| Desktop | CIS 1.7.x; STIG 200020–43 | A | – | No desktop |
| Unneeded services | CIS 2.1.x; STIG 100020–50; R58, R62 | A | 7.4 | None installed or running |
| Only known listeners | CIS 2.1.23, manual (24.04: 2.1.4); STIG 300041; R80 | B | 4.13 | The one that would find a panel |
| Client programs | CIS 2.2.x | A; telnet, ftp: D | – | Two unused programs |
| Time | CIS 2.3.x; STIG 100010, 100700, 600160, 600180; R71 | A | 5.6 | STIG wants chrony only. The image default is fine (topic 4) |
| cron, at | CIS 2.4.x; STIG 200270 | A / D | 7.11 | No other users |
| IPv6, radio | CIS 3.1.x; STIG 600230; R13 | B / A | 6.8 | CIS asks to *know* the IPv6 state. ANSSI's "disable" is in E |
| Rare network protocols | CIS 3.2.x; Lynis NETW-3200 | D | 7.5 | Never loaded by a packet from outside (topic 6) |
| Kernel network values | CIS 3.3.x; STIG 600190; R12 | A 13, B 4, **E 10** | 6.5–6.7 | See table 2 |
| Firewall | CIS 4.1.1–3, 4.1.5; STIG 100300, 100310; Lynis FIRE-4512, 4590 | A / B | 4.3–4.8 | Outgoing deny (4.1.4, level 2) and rate limit (STIG 600200): E |
| SSH: who, how | CIS 5.1.5, 21–23 (24.04: 5.1.4, 19–21); STIG 300022, 300031 | B | 3.9 | Main door |
| SSH: limits, forwarding, log | CIS 5.1.8, 9, 15, 16, 18 (24.04: 5.1.7, 8, 13, 14, 16); STIG 600000, 600010 | B | 3.9 | Same goal, other values or words. Free check fails three of them |
| SSH algorithms | CIS 5.1.7, 13, 14 (A), 5.1.17 (D); STIG 100820–100840 | A / D | 3.13 | See table 2 |
| sudo | CIS 5.2.1–6; STIG 300019–21, 600130; R38–R44 | A | 3.4 | NOPASSWD breaks 5.2.4 (level 2) and STIG 300020 |
| sudo log file | CIS 5.2.3 | **E** on 24.04, A on 26.04 | 3.4 | sudo-rs has no `logfile`; the journal has it |
| PAM: strength, lockout, history | CIS 5.3.x; STIG 200610, 300014–17, 400260–330; R31 | D | 7.12 | No password works over the network |
| Password ageing | CIS 5.4.1.1, 5; STIG 200260, 400300, 400310; Lynis AUTH-9282, 9286 | **E** | NEW (1) | Locks the tool out |
| Accounts | CIS 5.4.2.x, 7.2.x; STIG 300027, 300028, 400000, 400110; R30, R33, R34, R53 | A; root: B | 3.3, 3.17, 7.9 | True on the image |
| `umask`, idle shell | CIS 5.4.3.x; STIG 200060, 300030; R32, R36 | D | 7.11 | One admin |
| Journal | CIS 6.1.1.x, 6.1.3.1 | A; size limit: B | 5.10 | – |
| rsyslog | CIS 6.1.1.1.3, 6.1.2.1–4 | **E** | NEW (4) | A second copy of the same log on a small disk |
| Remote log host | CIS 6.1.2.5; STIG 100450; Lynis LOGG-2154 | D | 9.x | A second server, and one more place with data |
| auditd | CIS 6.2.x (level 2); STIG: 68 rules; R73; Lynis ACCT-9628 | D | 7.12 | Nobody reads it |
| AIDE | CIS 6.3.x; STIG 100100–130; R76, R77; Lynis FINT-4350 | **E** | 7.12 | Mail server, false alarms (topic 9) |
| File rights | CIS 7.1.x; STIG 300006–13, 600150; R50, R53, R54, R56 | A | 7.9 | True on the image |
| Services: least rights, isolation | R63–R65, R78, R79; Lynis BOOT-5264 | B | 8.3, 8.6 | **Not in CIS or STIG at all** |
| Mail | CIS 2.1.22 (24.04: 2.1.2); R74, R75 | A | 7.4 | No mail server |
| Smart cards, FIPS, disk encryption | STIG 100650–100910, 400020–60, 400360–80, 600030–90 | D | – | Government identity systems |
| Hardware, own kernel | R1–R8, R15–R27 | D; own kernel: E | – | The host is not yours. An own kernel gets no automatic updates |

### Gaps

- AppArmor, boot loader and kernel module controls could not be run in this lab. Topics 21 to 23 cover AppArmor on real images.
- CIS Debian 12 v2.0.0 and Debian 13 v1.1.0 were not compared.

## 3. Deliberate omissions ("the baselines say X, this tool does not, because Y")

### Takeaway

This is the table to publish. Each line is a decision, not an oversight. The verdict column says how the measure rates on a throwaway VPN box: *harmful*, *no effect*, or *overkill*.

### Cited findings

| The baselines say | This tool deliberately does not, because | Verdict | Evidence |
|---|---|---|---|
| Passwords expire after a year at most (CIS 5.4.1.1), 60 days (STIG 400310); lock idle accounts (CIS 5.4.1.5, STIG 200260) | An expired password blocks the login, also with a key. On a forgotten server that is a sure lockout by date. No password works over SSH anyway | harmful | lab-tested (topic 1 notes) |
| sudo asks for a password (CIS 5.2.4, level 2; STIG 300020) | The tool runs `sudo` without a terminal. CIS level 1 accepts it. Consequence, to be said openly: the SSH key equals root | trade-off | verified (control levels); topic 1 notes |
| Default deny for outgoing traffic (CIS 4.1.4, level 2) | A proxy must reach any address and port. The free check for 24.04 v1.0.0 demands it even at level 1 | harmful | verified (rule source); topics 2 and 7 notes |
| Rate limit on the SSH port (STIG 600200) | It counts the tool's own connections and blocks them. OpenSSH 9.8 and later slow attackers down by themselves; 9.6 on 24.04 does not | harmful | lab-tested (topic 2 notes) |
| Warning banner before the SSH login (CIS 5.1.6, STIG 200640) | A fixed text marks every server of this tool for any scanner. It stops nobody | harmful | topic 24 notes |
| Fixed list of SSH algorithms (CIS 5.1.7, 5.1.13, 5.1.17; STIG 100820–40; Mozilla) | The CIS key-exchange list for 24.04 *is* the default of OpenSSH 9.6. The cipher list is the same set as the default on both releases. Only the MAC list differs, and the usual ciphers do not use it. A fixed list ages: Mozilla's switches post-quantum off. An own list gives one constant fingerprint | no effect; ages badly | lab-tested here (`sshd -T -f /dev/null`, 9.6p1 and 10.2p1); topic 24 notes |
| `MaxSessions` 10 or less; Lynis wants 2 (SSH-7408) | 10 is the default and meets CIS. The value 2 breaks the shared connection that the tool uses | Lynis value harmful | topics 14 and 15 notes |
| `DisableForwarding yes` (CIS 5.1.9) | Four single lines have the same effect. Free check fails it | already done | lab-tested here |
| Log level exactly INFO or VERBOSE (CIS 5.1.16) | The tool uses VERBOSE. The free check accepts only INFO | false alarm | verified (rule source), lab-tested |
| sudo writes its own log file (CIS 5.2.3 on 24.04) | sudo-rs on 26.04 rejects the `logfile` line. The journal already has each call. The 26.04 benchmark dropped the demand | outdated | lab-tested (topic 23 notes); verified (26.04 rule) |
| Install AIDE, check daily (CIS 6.3.x, STIG 100100–130, R76) | Pulls in the postfix mail server, reports 360 lines after one small package, and every automatic update makes it worse. Nobody reads it | harmful | lab-tested (topic 9 notes) |
| Install auditd with a long rule set (54 controls in CIS 6.2.x, level 2; 68 rules in STIG; R73; dev-sec) | Records for an auditor. No auditor here, more disk use, and root can switch it off. A log of all actions is also data you do not want to hold | overkill | topics 9 and 11 notes |
| Malware scanner (Lynis HRDN-7230) | False alarms on a clean box; pulls in postfix | harmful | lab-tested (topic 9 notes) |
| Keep rsyslog, send logs to another host (CIS 6.1.2.x, STIG 100450) | The journal has the same lines with a size limit. A second host is a second server to maintain | no effect / overkill | topics 4 and 18 notes |
| Switch IPv6 off (ANSSI R13, when unused) | Go programs prefer IPv6; systemd-networkd sets the value again. CIS only asks to know the state | harmful | topics 6 and 7 notes |
| `accept_ra = 0` (CIS 3.3.2.7–8) | No effect with systemd-networkd. Cuts IPv6 off on systems with ifupdown | no effect or harmful | verified (topic 7 notes) |
| `rp_filter = 1` (CIS 3.3.1.12–13) | 0, 1 and 2 behave the same with one network card | no effect | lab-tested (topic 6 notes) |
| `send_redirects`, `secure_redirects` off (CIS 3.3.1.4–5, 10–11) | Read only on servers that forward packets, or when `shared_media` is off | no effect | verified (topic 6 notes) |
| Log impossible addresses (CIS 3.3.1.16–17) | ufw sets the value back to 0 at each start. It would fill a log that nobody reads | no effect | lab-tested (topics 2 and 6 notes) |
| `accept_redirects = 0` with the keys `all` and `default` (CIS 3.3.1.8–9, 3.3.2.3–4) | ufw writes these lines, so the check is green. They do not reach the existing network card on 26.04, and for IPv6 nowhere. A `*` line would. Optional | green without effect | lab-tested (topics 6, 22, 23 notes) |
| Blacklist rare file systems and protocols (CIS 1.1.1.x, 3.2.x) | Loaded only on request of a local program. The sandbox stops Xray from asking for most. Blocking `squashfs` breaks snap, `vfat` the EFI partition, `overlay` containers | overkill, partly harmful | topic 6 notes |
| Lock module loading (R10; Lynis KRNL-6000 wants `modules_disabled = 1`) | Blocks firewall, BBR and network cards after a restart | harmful | topic 6 notes |
| Own partitions, `noexec` on `/tmp` and `/dev/shm` (CIS 1.1.2.x, R28, dev-sec) | An image has one partition. `noexec` does not stop a script started through its interpreter (**own knowledge**), and it breaks installers that unpack to `/tmp` | overkill | round 1, 7.7 |
| Boot loader password (CIS 1.4.1, R5) | The provider can read the disk anyway. A password can block a rescue. The real door is the provider login: 2FA there (0.1) | overkill | topic 11 notes |
| Password strength, history, lockout (CIS 5.3.3.x, STIG 400260–330) | The one password is random, made by the tool, and works only on the console. Lockout after bad attempts can hit the admin in an emergency. Changed PAM files can stop later updates at a question | overkill | topics 11 and 18 notes |
| `umask 027`, `TMOUT`, limits on `su`, `cron`, `at` (CIS 5.4.3.x, 5.2.7, 2.4.x) | Made for machines with many users | overkill | topic 11 notes |
| Crash reports off (CIS 1.5.4, 7, 10; STIG 600070) | Services have a core limit of 0 already. Optional (7.2, 7.3) | nice to have | lab-tested here (`LimitCORESoft=0`) |
| Only chrony, with named servers (STIG 100010, 100700) | Both image defaults keep the time. An own server list ages | no effect | topic 4 notes |
| Tighter modes on `sshd_config` (CIS 5.1.1–2) | The file holds no secret, and this repository shows it to everybody | no effect | lab-tested (mode 0644) |
| Remove telnet and ftp clients (CIS 2.2.4, 2.2.6) | They run only when somebody types the name | no effect | lab-tested |
| Smart cards, FIPS mode (STIG) | Rules for US government networks | overkill | verified (titles) |
| Own hardened kernel (R15–R27) | No automatic kernel fixes any more. Those fixes rank third in topic 11 | harmful | topics 3 and 11 notes |

**Where a control and this list disagree later:** check the reason, not the score. A line falls away when its reason does. Two examples: a second admin makes `umask` and sudo logs useful; a second network card makes `rp_filter` real.

### Inferences

- Putting this table into the repository tells an attacker nothing new: the code already shows what is set. It does protect the author from "you forgot X".

### Gaps

- Password lockout in an emergency and broken installers with `noexec` were not tested here.

## 4. References for every "must" item

### Takeaway

Most "must" items of the access, firewall and update groups have a baseline behind them. The items about the setup process and about Xray have none, because baselines describe a state and not a way to get there. That is not a weakness of the checklist.

### Cited findings

CIS numbers: Ubuntu 26.04 v1.0.0, "24.04:" where v2.0.0 differs. Titles are paraphrased. Source files: [CIS 26.04](https://github.com/ComplianceAsCode/content/blob/master/products/ubuntu2604/profiles/cis_level1_server.profile), [STIG](https://github.com/ComplianceAsCode/content/blob/master/controls/stig_ubuntu2404.yml), [ANSSI](https://github.com/ComplianceAsCode/content/blob/master/controls/anssi.yml) (**verified**). "None" means that I found no control in CIS, STIG, ANSSI, dev-sec or Lynis.

| Must item | Backed by |
|---|---|
| 0.1 2FA at the provider | none (outside the server) |
| 0.2 know the console | none |
| 0.3, 1.3, 3.5 SSH key per admin | Mozilla (keys only); dev-sec sshd |
| 0.5, 12.2 supported release, rebuild date | STIG 700400 (release still supported) |
| 1.1 replace the provider's password | none directly |
| 1.2 compare the host key | none |
| 1.4, 1.5 inventory, kernel package present | none |
| 1.6 security archive in the sources | CIS 1.2.1.x; R59 (official, current sources) |
| 2.1, 2.2 first full upgrade, apt first | CIS 1.2.2.1 (updates installed); Lynis PKGS-7392 |
| 2.3 automatic security updates | R61 (regular updates); Lynis PKGS-7420, but it only looks for the program |
| 2.5 keep going at config questions, repair, time limits | none |
| 2.7 automatic reboot | none asks for it. Lynis KRNL-5830 notices an old running kernel |
| 2.9 restart services after library updates | none found |
| 3.2 to 3.4 admin with sudo | CIS 5.2.1; STIG 300019, 600130; R33, R38 |
| No password expiry | **against** CIS 5.4.1.1 and STIG 400310, on purpose |
| 3.6 to 3.8, 3.11 test before lock, rollback, reload | none |
| 3.9 no root login | CIS 5.1.22 (24.04: 5.1.20); dev-sec sshd. Root password locked (3.17): CIS 5.4.2.4, STIG 400110 |
| 3.9 keys only | dev-sec sshd (no passwords); Mozilla. STIG 300031 only forbids empty passwords and `PermitUserEnvironment`. **Neither CIS nor STIG has a control that switches SSH passwords off** |
| 3.9 named users only | CIS 5.1.5 (24.04: 5.1.4) |
| 3.9 few tries, short login time | CIS 5.1.18, 5.1.15 (24.04: 5.1.16, 5.1.13) |
| 3.9 no forwarding | CIS 5.1.9 (24.04: 5.1.8, level 2); STIG 300022 |
| 3.12 test the refusals | none |
| 4.1, 4.2 one firewall manager | CIS, only as advice around section 4 (**own knowledge**) |
| 4.3 to 4.5 ufw on, deny incoming | CIS 4.1.1, 4.1.2, 4.1.3, 4.1.5; STIG 100300, 100310 |
| 4.6, 4.7 open SSH and 443 only | CIS 24.04 v1.0.0, 4.2.6; STIG 300041 |
| 4.8, probe from outside, read the kernel's rules | none. Lynis FIRE-4512 looks for an empty rule set |
| 4.11 keep ICMPv6 | none |
| 4.13 listening audit | CIS 2.1.23, manual; R80 |
| 5.1 swap | none |
| 5.6 time | CIS 2.3.x; STIG 600160 |
| 5.9, safe edits, package run rules | none |
| 5.10 journal size limit | CIS 6.1.1.1.5, manual |
| 5.13 cloud-init off | none |
| 6.8 keep IPv6 | CIS 3.1.1 (know the state); against R13 in part |
| 7.1 AppArmor | CIS 1.3.1.x; STIG 100500, 100510; R45 |
| 7.10 no third-party apt source | R59; CIS 1.2.1.1 (signed) |
| 8.1 to 8.5, 8.9 Xray install, pin, restart, config test | none |
| 8.6 own user and sandbox | R35, R63, R64, R65; Lynis BOOT-5264. Nothing in CIS or STIG |
| 9.12 check that updates run | none |
| 10.3, 11.1, 12.6, 12.7 rebuild, reboot test, blocked address, billing | none |

### Inferences

- The most surprising gap: a server with SSH password login can pass every CIS and STIG SSH control. The checklist is stricter where it counts.

## 5. Blind spots of the baselines

### Takeaway

The baselines describe how a machine should look on the day of an audit. This server fails later, when nobody looks. The strongest measures of topics 11 and 18 are missing from the baselines or stand there as a manual point.

### Cited findings

I searched the CIS rule lists, all 194 STIG rules, ANSSI, dev-sec and the Lynis tests (**verified** in the repositories of section 1).

| What takes over or kills small servers (topics 11, 18) | In the baselines |
|---|---|
| SSH with passwords | CIS and STIG: no control switches passwords off. dev-sec and Mozilla do |
| Automatic security updates | CIS 1.2.2.1: install updates, manual, once. STIG: supported release, remove old versions. ANSSI R61: regular updates. The free mapping adds "configure automatic install" as a note, but its rules are for `dnf` and are switched off in the Debian profiles. Lynis: is the program there? |
| Reboot into the new kernel | Not asked for. The word "reboot" in the STIG is about Ctrl-Alt-Del. Lynis compares running and newest kernel |
| Updates that stop without a sign | Nothing |
| Web panels | Nothing by name. CIS 2.1.23 asks a person to look at the listeners |
| Program from outside the package system | Nothing about a pinned version or a checksum. apt signatures only |
| Isolation of the exposed service | ANSSI R63 to R65; Lynis lists it without points. CIS and STIG: nothing |
| Checking the SSH host key | Nothing on the server side |
| A new cloud-init run that opens the server again | Nothing |
| Provider account, billing, end of the release | Only the last one (STIG 700400) |
| Lockout by the hardening itself | Nothing. Password ageing causes it |
| The way there: order, rollback, test from outside | Nothing |

**The weight is in other places.** Of 194 STIG rules, 68 are about auditd, 21 about smart cards, FIPS and government logins, 20 about passwords and timeouts. Of the 73 extra controls at CIS level 2 for 26.04, 54 are about auditd (**verified**, counted). OpenSCAP gives a missing login text the same kind of "fail" as a missing firewall.

**A broken server scores the same (lab-tested, section 7).** That is the practical form of this blind spot.

### Inferences

- "We follow CIS" would be the wrong claim for this tool, legally (section 1) and in substance. "We compared with CIS, STIG and ANSSI. Here is what we skip and why, and here is what they do not cover" is true and says more.
- Reading the code gives an attacker nothing here: a missing AIDE or auditd is visible in the code, but neither would have stopped him.

### Gaps

- CIS PDFs may mention automatic updates or passwords in running text. I saw only control lists and rules.

## 6. Package support: main or universe

### Takeaway

- Everything the checklist needs is in `main` on Ubuntu 24.04 and 26.04. fail2ban is the only exception.
- With the core profile every installed package gets free security updates. With fail2ban, one does not. That speaks for leaving it out.

### Cited findings

**verified** in the `Packages` indexes of the Ubuntu mirror on 2026-12-22 (release, `-updates`, `-security`):

- In `main` on both releases: ufw, iptables, nftables, unattended-upgrades, needrestart, python3-apt, update-notifier-common, apt, openssh-server, sudo, chrony, systemd with timesyncd and resolved, cron, logrotate, rsyslog, unzip, curl, ca-certificates, jq, cloud-init, snapd, ubuntu-pro-client, apparmor, apport, libpam-pwquality, linux-image-virtual, openssl.
- In `universe` on both: fail2ban, sshguard, crowdsec, systemd-coredump, lynis, openscap-scanner, ssg-debderived, ssh-audit, debsecan, debsums, rkhunter, chkrootkit, msmtp, vnstat, monit, earlyoom, zram-tools.
- sudo-rs: `universe` on 24.04 (0.2.2), `main` on 26.04 (0.2.13).
- Xray is in neither. Its updates are a matter of the pin (topic 8).

**What `universe` means.** Ubuntu's security promise for the free archive covers `main` and `restricted`. For `universe` it comes with Ubuntu Pro (`esm-apps`) ([Ubuntu ESM page](https://documentation.ubuntu.com/security/docs/security-updates/esm/), verified). Without Pro a fix may come, but nobody promises it. crowdsec got one on 24.04 through `-security`. fail2ban on 24.04 has a newer version (1.0.2-3ubuntu0.1) only in `-updates`, and the default setting of unattended-upgrades does not install from there.

**Lab-tested:** `pro security-status` on the finished servers reports only main and restricted packages. After `fail2ban` is installed on 24.04 it adds one package from universe, with security updates only through Pro.

**The fail2ban rating.** The component does not decide it alone. But it adds one point against: a root process that reads text written by attackers, on a server that nobody maintains, without a promise of fixes. This supports "optional at most" (topic 2).

**Debian.** All these packages come from one component, and Debian's security team covers it without a subscription (**own knowledge**). The exceptions are in a list. I read the lists for Debian 12 and 13 in `debian-security-support` 14+2026.05.07 ([Ubuntu mirror](http://archive.ubuntu.com/ubuntu/pool/universe/d/debian-security-support/)) (verified):

- None of the packages above that the checklist installs is on it.
- `golang.*` and `rust.*` source packages are "limited": programs are linked statically and must be rebuilt for each library fix. This is one more reason against a Go tool like crowdsec, if it is taken from Debian (own conclusion).
- On Debian 13, apt's signature checker `sqv` is written in Rust and named as fully supported.
- Zabbix' web interface is on the list: supported for trusted users only, no security updates.

**Read-only check that everything gets updates (Ubuntu):**

```sh
pro api u.pro.packages.summary.v1
```

Done when `num_universe_packages`, `num_multiverse_packages`, `num_third_party_packages` and `num_unknown_packages` are all 0. It works without Pro and without network. It needs the full package lists: with the lists of the untouched image it reports an unknown package (lab-tested). Run it after the first `apt-get update`. Undo: nothing to undo. On Debian: `apt-get -s` tools give no such number; compare the sources instead (item 1.6).

### Gaps

- The Debian list is of May 2026. The current one was not reachable.

## 7. Audit tools

*(results complete for the two Ubuntu releases)*

### Takeaway

- No audit tool is worth installing on the server, and none should be a dependency of the tool. Lynis is useful in the tool's own test lab, where a score that changes between two versions shows a side effect.
- All scores are blind to what decides here. A finished server that I broke in six ways got exactly the same marks as before.
- The CIS score of the finished server is *lower* than that of the fresh image. A tool that chases the score makes the server worse.

### Cited findings

**How it was tested (lab-tested here).** The two Ubuntu image root file systems were booted with their own systemd in namespaces, without network, on a host kernel 6.18. The kernel values of a really booted image were shown through a copy of `/proc/sys`. State "fresh": default user `ubuntu`, sshd running. State "finished": the end state of the revised checklist (admin user, sshd file, ufw, update settings, Xray with sandbox, journald limits, rsyslog removed). Limits: no AppArmor, no boot loader files, no kernel modules in that root file system. Rules about those are left out of the conclusions.

| Tool | 24.04 fresh | 24.04 finished | 26.04 fresh | 26.04 finished |
|---|---|---|---|---|
| Lynis 3.1.7: score / suggestions / warnings | 60 / 46 / 1 | 67 / 41 / 0 | 62 / 45 / 1 | 68 / 40 / 0 |
| Lynis from the Ubuntu archive (3.0.9 / 3.1.6): score / suggestions | 60 / 47 | 67 / 42 | 62 / 45 | 68 / 40 |
| CIS level 1 server (OpenSCAP): pass / fail / not applicable | 227 / 111 / 70 | 232 / 108 / 68 | 264 / 128 / 50 | 267 / 125 / 50 |
| the same, XCCDF score | 69.33 | **65.41** | 69.41 | **64.41** |
| CIS level 2 server | 237 / 130 / 143 | 241 / 128 / 141 | 271 / 144 / 131 | 273 / 142 / 131 |
| DISA STIG (24.04): pass / fail / not applicable, score | 53 / 65 / 118, 51.40 | 56 / 61 / 119, 53.63 | – | – |

Run times: Lynis 60 to 105 seconds, 249 to 258 tests. OpenSCAP 11 to 34 seconds.

**The finished server gets a lower CIS score than the fresh one** on both releases. Two causes: removing rsyslog turns the rsyslog rules into fails and makes the journald rules apply (they want explicit lines and a remote log host), and the admin's new console password has no expiry date, which is the very setting that would lock the tool out.

**The most telling test (lab-tested, both releases).** I broke the finished server in six ways that topics 11 and 18 rank highest: automatic updates off and both apt timers masked, automatic reboot off, package lists dated 90 days back, a web panel running as root on port 2053 with a matching ufw rule, Xray as root without its sandbox, and an Xray binary that no longer matches its checksum. Then every tool ran again.

| Tool | finished 24.04 | broken 24.04 | finished 26.04 | broken 26.04 |
|---|---|---|---|---|
| Lynis 3.1.7: score / suggestions / warnings | 67 / 41 / 0 | 67 / 41 / 0 | 68 / 40 / 0 | 68 / 40 / 0 |
| CIS level 1 | 232 pass, 65.41 | 232 pass, 65.41 | 267 pass, 64.41 | 267 pass, 64.41 |
| DISA STIG | 56 pass, 53.63 | 56 pass, 53.63 | – | – |

Not one rule out of 408, 442 and 240 changed its result. Lynis lists `panel.service` as "UNSAFE" in its `systemd-analyze` table and in its list of open ports, but counts neither. Its test for automatic updates (PKGS-7420) only looks whether the file `/usr/bin/unattended-upgrade` exists: it stays green with everything switched off.

*In fairness to Lynis:* the box had no network. With a network, Lynis runs `apt-get update` itself and then sees pending security updates. I gave the finished 26.04 box current package lists (36 updates pending): the score fell from 68 to 62 with one warning (PKGS-7392). So Lynis would notice one of the six faults, weeks later, by its effect. It would not name the cause.

**Lynis is not read-only (verified in its source, `default.prf` and `include/tests_ports_packages`).** Its default profile has `refresh-repositories=yes`. The `apt-get update` it starts also renews `/var/lib/apt/periodic/update-success-stamp`. That is the file that the status check of topics 3 and 9 reads to see whether the updater is alive. So a Lynis run hides a dead updater. Run the status check first, or put `refresh-repositories=no` into `/etc/lynis/custom.prf`.

**Which switches do the tools notice? (lab-tested, both releases)** I set `APT::Get::AllowUnauthenticated "true"` and `Acquire::AllowInsecureRepositories "true"`, and added sources with `[trusted=yes]`, `Trusted: yes` and `Check-Valid-Until: no`. Only one STIG rule (300001) changed to "fail". CIS 24.04 and Lynis noticed nothing. The CIS 26.04 rules fail before and after, so they cannot tell the difference. Section 8 has a check that can.

**False alarms you will meet**

| Tool | Message | Why it is wrong here |
|---|---|---|
| CIS 24.04 v1.0.0, 4.2.6 | open port 53 without a firewall rule | It counts systemd-resolved on `127.0.0.54` (lab-tested) |
| CIS 24.04 v1.0.0, 4.2.4 | no loopback rules | ufw has them in `before.rules`; dropped in v2.0.0 |
| CIS 5.1.8 | `ClientAliveCountMax` | Wants exactly 3; the tool's 2 is stricter |
| CIS 5.1.10–12, 5.1.19 and others | sshd line missing | The default already has the value; the check wants the line |
| CIS 1.1.1.x | module "available" | Fails even where the module does not exist |
| CIS 2.1.13 | rsync service in use | Only the program is there; the unit is off |
| CIS 2.4.2.1 | `at` not restricted | `at` is not installed |
| Lynis SSH-7408 | `MaxSessions` 2, other port, `TCPKeepAlive no` | See table 2 |
| Lynis KRNL-6000 | `modules_disabled` 0 | Following it breaks the server |
| Lynis KRNL-6000 | `perf_event_paranoid` 4 | It wants 3; 4 is stricter |
| Lynis DEB-0810 | install `apt-listbugs` | Not in Ubuntu |
| Lynis PKGS-7420 | automatic updates "found" | Green also when they are off |

If Lynis runs from the console before the first SSH login, it skips every SSH test, because sshd is started by its socket: 37 suggestions instead of 46, and a better score (61 instead of 60) (lab-tested).

**The other tools**

| Tool | Result | Verdict |
|---|---|---|
| `systemd-analyze security` | 21 stock services are "UNSAFE" (9.2 to 9.6) on a clean server, ssh and cron among them. `xray` with the sandbox: 1.4 OK (lab-tested) | Look at the one line for `xray`. Built in, read-only |
| `pro security-status` | Works without Pro and offline. Finished 24.04: 602 packages, all from main or restricted, updates until 2029. 26.04: 622, until 2031 (lab-tested) | Good built-in check, section 6 |
| ssh-audit | Runs from the admin's machine, installs nothing. Results: topics 1, 22, 23. Not run here | For the author, once per release |
| OpenSCAP with ComplianceAsCode | `openscap-scanner` is in universe, no Pro needed. The Ubuntu content packages are old (0.1.71, 0.1.79); take the release from GitHub. No 26.04 content in a release yet (verified) | Author's lab only |
| `usg` | Needs Pro; not run. Not for 26.04 | No |
| `debsecan` | Made for Debian's tracker. Not run | No |
| dev-sec InSpec baselines | Read, not run | No |

**Own checks or a foreign tool?** Own checks. Topic 9's status check has about 15 read-only questions. By their design at least four of them see faults of the broken server that no tool here counted: updates off, no reboot, old lists, and an unknown listener. A dependency would add a download as root, a GPL or data file to keep current, and false alarms the user cannot judge.

**What chasing a score costs**

- *Risk:* the items that raise a Lynis or CIS score most are those of table 2. The Ansible role for CIS warns that it "will make changes to the system which may have unintended consequences" ([README](https://github.com/ansible-lockdown/UBUNTU24-CIS), verified).
- *Updates:* edited files in `/etc/pam.d`, `/etc/login.defs` or `/etc/security` can block a later security update at a question (topic 18 notes).
- *Recognisability:* seen from outside, only the SSH banner and the SSH algorithm lists show. Both mark the server (topic 24 notes).

### Gaps

- The broken-server test did not include topic 9's check itself. That is a live test in section 9.
- Debian was not run at all.

## 8. Controls that are still missing from the checklist

### Takeaway

Two controls. Neither is urgent. Both run once.

### Cited findings

**1. apt's trust switches are untouched. rec, once, read-only.**

- *What:* apt checks signatures by default. Some settings turn that off without a sign: `AllowUnauthenticated`, `AllowInsecureRepositories`, `[trusted=yes]` in a source, TLS checks off. A provider image or an old install script can leave one behind.
- *Backed by:* CIS 26.04 1.2.1.12–14, STIG 300001, ANSSI R59.
- *Why here:* updates run as root for years without a reader. If the signature check is off, anybody on the network path can install software.
- *Check (lab-tested on both releases; prints nothing on a stock image):*

```sh
apt-config dump | grep -iE '::(AllowUnauthenticated|AllowInsecureRepositories|AllowWeakRepositories|AllowDowngradeToInsecureRepositories) "(1|true|yes|on|enable|with)";|::(Verify-Peer|Verify-Host|Check-Valid-Until|Check-Date) "(0|false|no|off|disable|without)";'
grep -rnisE '^[^#]*(trusted|allow-insecure|allow-weak|allow-downgrade-to-insecure) *[=:] *(yes|true|1)|^[^#]*check-valid-until *[=:] *no|^[^#]*check-date *[=:] *no' /etc/apt/sources.list /etc/apt/sources.list.d/
```

- *Done:* both print nothing. *Otherwise:* stop and show the line. Do not repair somebody's image in silence; a rebuild from a stock image is better.
- *Not needed:* writing the values explicitly, as CIS wants. They are the defaults. It would only add a file.
- *Releases:* tested on Ubuntu. Debian uses the same apt settings (own knowledge). *Lockout risk:* none. *Order:* before the first apt run.

**2. HTTPS for the Ubuntu package sources. Opt in topic 3; I would say rec, but it is close.**

- *Backed by:* CIS 26.04 1.2.1.10–11, level 1. Not in the 24.04 benchmarks.
- *For:* signatures protect the packages anyway, unless apt itself has a hole. CVE-2026-109518 was one, and HTTPS would have stopped it on the network path (topic 3 notes).
- *Against:* a wrong clock or a broken certificate store then stops updates. Provider mirrors may not speak HTTPS: change only the official Ubuntu addresses.
- *How, check, undo:* topic 3 notes, section 10. An `apt-get update` over HTTPS from both Ubuntu archives worked in my lab (lab-tested, through a proxy).
- *Debian:* CIS has no such control for Debian 13 v1.0.0 (verified in the mapping).

**Looked at and not added:** `ptrace_scope` on Debian (topic 6: optional), core dump limits (7.2, optional), `MaxStartups` (topic 1: optional), masking Ctrl-Alt-Del (STIG 300026; round 1, 7.11: the web console has this button. Optional).

### For the project, not for the server

- Publish table 2 of section 3 as a page of the documentation, with the benchmark versions it was compared with.
- Never use "CIS compliant", "passes CIS" or a Lynis score in the README.

## 9. Live tests for a later lab round

1. **Status check against tools.** Build the finished server on both releases. Break it in the six ways of section 7. Run topic 9's status check, then Lynis. Expected: the status check names at least updates, reboot, list age and the unknown listener. Lynis does not.
2. **Lynis with network.** Finished server, `systemctl mask apt-daily.timer`, wait a week or date the stamps back, run Lynis with default settings. Expected: `/var/lib/apt/periodic/update-success-stamp` is new afterwards. With `refresh-repositories=no` it stays old.
3. **AppArmor, boot loader and time controls.** OpenSCAP CIS level 1 on a real virtual machine of each Ubuntu release, fresh and finished. Expected: AppArmor and time rules pass, both boot loader rules fail or are not applicable.
4. **Debian 13 and 12.** OpenSCAP with the CIS and ANSSI "minimal" profiles of ComplianceAsCode, fresh and finished. Expected: no control fails that is not in table 2 of section 3.
5. **Trust-switch check on Debian.** Run both commands of section 8 on the stock Debian images. Expected: no output.
6. **HTTPS sources.** Switch to HTTPS, set the clock back two years, run `apt-get update`. Expected: it fails with an error that the age check of topic 3 shows later. Correct the clock: it works again.

## For other topics

- **Topic 1:** no CIS or STIG control switches SSH passwords off. Item 3.9 goes further than both. The CIS key-exchange list for 24.04 is the OpenSSH 9.6 default, so "CIS wants it" is no argument for the crypto file.
- **Topic 2:** fail2ban is the only package of the checklist outside `main`. No baseline requires it; Lynis suggests it (DEB-0880).
- **Topics 3 and 9:** a Lynis run renews `/var/lib/apt/periodic/update-success-stamp`. The age of the `-security_InRelease` file changes too. Run the status check before any foreign tool.
- **Topic 3:** proposal to raise HTTPS sources from opt to rec on Ubuntu (section 8).
- **Topic 17:** OpenSCAP and Lynis fit into the tool's own test lab: compare the list of failed rules between two versions of the tool, not the score.

## Not done

- CIS PDFs were not read (registration). The versions of May and August 2026 for Debian were not compared control by control.
- Not run: anything on Debian, `usg`, `debsecan`, ssh-audit (other topics ran it), the dev-sec baselines, a real virtual machine.
- The licence of the ANSSI guide and the status of STIG texts are own knowledge.
- No STIG for Ubuntu 26.04 or Debian was found. That is not proof that none exists.
- The grouping A to E is one person's judgement. For Debian and for 24.04 v2.0.0 it was done by title.

