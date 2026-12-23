# 36 LAB 3: the Xray service on Ubuntu 24.04, and the tests that were not reached

Status: done, 23 December 2026, 07:15 to 10:32 UTC. Package E has now run on 24.04 and on 26.04.

Two words used below: **lab-tested** = seen in a booted virtual machine, in the test with the ID given. **Verified** = read in the named source. Everything about how likely or how important something is, is own judgement.

## Summary for the report

**Step 12 works on Ubuntu 24.04 as on 26.04, and the three unit files need no change.** Xray installs by the tool's own steps, serves pages and UDP, survives a reboot, and scores `1.4 OK`. Each line of the sandbox was tried with a test program: all that could be tested hold on both releases, except the three `SocketBind…` lines, which do nothing on 24.04. 24.04 no longer needs the pinned installer script.

**Needed: three small changes**

1. **Start line.** `systemctl enable --now xray` does not touch an Xray that already runs. On a second run the old process stays, without the new sandbox, and every status command says all is well. Write `systemctl enable xray && systemctl restart xray`.
2. **Program file.** `install` straight onto `/usr/local/bin/xray` leaves 0 bytes when the disk is full, and the next restart ends the VPN. Install as `xray.new`, then `mv -f`.
3. **One more verdict in the health check.** When the decoy's certificate is not valid, curl ends with 60 and the rule says "decoy dead", but the VPN works. Say that instead.

**Nice to have**

- Count MPTCP listeners with `ss -H -ltnie | grep -c tcp-ulp-mptcp`. The present line always prints 0 on 24.04.
- The sandbox line of the status check must read the process in `/proc`, not the unit files.
- N-079: one Xray rule closes the server's own address to VPN users, except SSH.

**Warnings for the rows**

- A second port in the config works on 24.04 and **stops Xray completely on 26.04** while the bind rules are there. `run -test` cannot see it. Each port needs its own `SocketBindAllow=tcp:<port>`.
- The four address ranges also shut out a client whose own address is private. This matters only for tests inside one private network.
- A longer list with localhost in it breaks the health check. A middle list (add `100.64.0.0/10 fc00::/7 fe80::/10`) also closes private IPv6 and broke nothing.

| Test | Result |
|---|---|
| E3 longer list, bind rules | as predicted |
| E6 memory limit | a normal Xray never comes near a limit. A leaking one is killed and comes back, with or without the two lines. The two lines together were the calmest |
| E7b decoy name that points nowhere | every setup step says yes, only the TLS check notices |
| E8 full disk and reboot | SSH, sudo and Xray work, updates heal when there is room again |
| E9 new server, old keys | the old link works at once. With new keys it is refused |
| E10 own address through the tunnel | the hole is real, the rule closes it |

**Proportion.** For a box set up once and forgotten, only the three changes matter. An attacker who reads the code learns nothing useful from these settings: they work only after Xray itself was taken over.

## Corrections to round 1

- Report (step 12) said: `systemctl daemon-reload && systemctl enable --now xray` | Correct: `systemctl daemon-reload && systemctl enable xray && systemctl restart xray`. `enable --now` leaves a running Xray as it is, with the old program and the old sandbox | Source: lab-tested, small checks (section 7), both releases
- Report (step 12, row 8.3) said: `install -m 755 … "$T/xray" /usr/local/bin/xray` | Correct: install to `/usr/local/bin/xray.new`, then `mv -f` onto the old name. On a full disk the first form leaves 0 bytes and the next restart fails with `203/EXEC` | Source: lab-tested, test E8 extra (section 10), both releases
- Report (step S, `mptcp_listeners`, and the row "Listeners") said: `ss -M -H -l -n | grep -c .` counts Multipath TCP listeners, healthy is 0 | Correct: `ss -H -ltnie | grep -c tcp-ulp-mptcp`. On 24.04 the first form prints 0 even with such a listener open, because the kernel module `mptcp_diag` is only in the package `linux-modules-extra-…`, which a cloud image does not have | Source: lab-tested, test E5, both releases
- Report (row L2-6, step S) said: `systemctl show xray -p User -p NoNewPrivileges -p ProtectSystem` closes the hole | Correct: it shows what the files say, not what the process has. Read the process: `p=$(systemctl show xray -p MainPID --value); grep -E '^(Uid|CapEff|NoNewPrivs|Seccomp):' /proc/$p/status` (healthy: not 0, `0000000000000400`, `1`, `2`). Ask only when port 443 listens: in the first seconds of a start the process is still systemd's own helper, with user 0 and no filter, seen once on 26.04. `NeedDaemonReload=no` does not prove it either | Source: lab-tested, small checks (section 7), both releases
- Report (step S, rules for the judge; row N-082) said: when `decoy_tls` fails too, the decoy or the server's own internet access is dead | Correct: except with exit code 60 (second number 10 or 18). Then the decoy's certificate is not valid, and the VPN works | Source: lab-tested, test E4 (24.04) and small checks (both releases)
- Report (row N-072) said: on 26.04 a taken-over Xray cannot open other ports, and names no side effect for the tool itself | Correct: the rules also stop an Xray whose config names a second port. On 26.04 it does not run at all then, port 443 is closed too, and `run -test` says `Configuration OK.` | Source: lab-tested, test E3
- Report (row N-071) said: a longer list was not reached | Correct: it works, but it needs `IPAddressAllow=127.0.0.53 127.0.0.54`, and the health check from `127.0.0.1` then calls a working Xray dead. The four ranges also refuse clients with a private source address | Source: lab-tested, tests E3 and E10, both releases
- Report (the "What was tested" section, table of open tests, "All of package E on 24.04", E3, E6, E7 second part, E8, E9, E10) said: not reached | Correct: all have run now, see the table in the summary | Source: this note
- Round 2 (31-lab2-xray-service.md:9 and :232) said: until somebody runs the steps once on 24.04, the pinned installer script stays the answer there | Correct: the own steps work on 24.04 too, on the standard image. Ruling R9 is settled for both releases | Source: lab-tested, test E1 on 24.04

Statements of the report that these tests confirm and that were not lab-tested before:

- Step 12, unit files: the same three files fit 24.04 (E1, score `1.4 OK`, 24.04).
- Row 8.5: always restarted, never gives up, also with a busy port for five minutes (E2, 24.04).
- Row 8.8: "always together". With both lines the leak ends without filling the swap file, on both releases. With `MemoryMax=` alone it fills the whole swap file first; that made the server slow on 26.04 and hardly on 24.04, one run each (E6).
- Row N-072: enforced on 26.04, not on 24.04, and without the `udp` line UDP breaks (E3, both, with the real service).
- Row N-079: the hole exists and one `finalRules` entry closes it (E10, both).
- Row 9.7: no alarm is needed for a full disk (E8, both releases).
- Row 10.2 and question Q9: kept keys bring the old links back without a change at the client (E9).
- Row 12.6: the server cannot see that a client has an old or wrong link (E9).
- Row 6.1: `bbr` on Xray's listener, without a modules file, also after a reboot (E5, 24.04).

## Checklist rows

8.2 | Xray pinned by the SHA-256 of its zip | must | once | script | version and SHA-256 in the tool | lab 24+26 (E1a) | a changed or cut-off zip is refused on both releases
8.3 | Install by the tool's own steps | must | once | script | the files of step 12; the program goes in as `xray.new`, then `mv -f` | lab 24+26 standard images (E1, E8 extra) | text changes: new name first. No installer script on 24.04 either
8.5 | Xray is always started again | must | once | built-in | file `20-restart.conf` | lab 24+26 (E2) | the start line becomes `systemctl enable xray && systemctl restart xray`. `systemctl restart` also sets the growing pause back to 2 s
8.6 | Sandbox for Xray | must | once | built-in | file `30-hardening.conf` | lab 24+26, line by line (section 6); score 1.4 on both | the bind rules do nothing on 24.04. For four lines the test proved nothing
8.8 | `MemoryMax=75%` and `MemorySwapMax=0`, always together | opt | once | built-in | two lines in a drop-in | lab 24+26 (E6), lab 24 (L3) | without them the kernel kills the leaking Xray too and it comes back. `MemoryMax=` alone gains nothing: the swap file is filled first
8.9 | Put a config in place safely | must | ongoing | script | file `config.json` | lab 24+26 (E1, E2, E7) | a second port in the config needs its own `SocketBindAllow=` line
N-060 | Multipath TCP off | rec | once | built-in | `net.mptcp.enabled = 0` | lab 24+26 (E5) | the check needs the other command
6.1 | BBR | rec | once | built-in | one sysctl line | lab 24+26 (E5) | an Xray that already runs gets it only after a restart
N-071 | Private and link-local addresses closed for Xray, four ranges | rec | once | built-in | one line in `30-hardening.conf` | lab 24+26 (E3) | optional: add `100.64.0.0/10 fc00::/7 fe80::/10` (lab 24+26). A longer list with localhost breaks the health check. Clients with a private source address get no answer
N-072 | Bind rules | opt | once | built-in | three lines in `30-hardening.conf` | lab 24+26 with the real service (E3) | on 26.04 a second port in the config stops Xray completely
N-079 | VPN users cannot reach the server's own address, except SSH | opt | once | built-in | `{ "action": "block", "ip": [ "<own address>/32" ], "port": "1-21,23-65535" }` as the first entry of `finalRules` | lab 24+26 (E10) | with another SSH port the gap in the list moves; IPv6 needs its own address in the list (not run)
N-082 | TLS connection through the own port after every start | must | ongoing | script | nothing (check) | lab 24+26 (E4, E7b) | new verdict for exit 60: certificate of the decoy not valid, VPN works
L2-6 | Two more lines in the status check | rec | ongoing | script | nothing (check) | lab 24+26 | the first line must read `/proc/<pid>/status`
N-092 | The status check | must | ongoing | script | nothing | lab 24+26 | `mptcp_listeners` gets the other command
9.7 | Disk and inodes: a line, no alarm | into N-092 | ongoing | script | nothing | lab 24+26 (E8) | a full disk does not close SSH or Xray
10.2 | "Keep keys" | opt, off | once | script | one file on the laptop | lab, 24 to 24 and 24 to 26 (E9) | also moves to the other release

## Test conditions

- **24.04:** Ubuntu 24.04.5, own overlay on the start disk `n-std-1` (official cloud image of December 2026, fully upgraded on 22 December), kernel 6.8.0-163, systemd 255.4-1ubuntu8.19 with `-BPF_FRAMEWORK`. 2 GB of memory, 2 virtual processors.
- **26.04:** Ubuntu 26.04.1, own overlay on the start disk `r-std-1` (same kind of image), kernel 7.0.0-56, systemd 259.9-0ubuntu0.1 with `+BPF_FRAMEWORK`. 1 GB of memory, 2 virtual processors.
- Xray v26.11.9, the release zip with the hash of the report. The client and the decoy were helper programs inside the same guest. No real server was asked.
- A second 24.04 machine for E9, E6 and the middle list: fresh overlay, 1 GB of memory, 2 virtual processors.
- Emulated, no hardware virtualisation, four machines on four cores. Xray starts in 5 to 10 s, a handshake takes 1 to 1.6 s. Times are not those of a real server.
- The three unit files were cut out of the report (step 12) by a script. Without comments and blank lines they are the same as the files of the second lab round.
- Lab-only, never steps for a real server: the apt proxy, `https://` package sources, the lab's certificate, and in most tests one `allow` rule in Xray's config for the lab's web server.
- Exact commands: the ones of step 12 and of the plan (note 25, package E). Where a test used something else, the command stands in its section.

## 1. The report's step 12 on Ubuntu 24.04

### Takeaway

Everything of step 12 that was seen on 26.04 works the same on 24.04.

### Cited Findings

- **E1a, changed zip** (07:27 UTC). One bit changed at byte 5,000,000: `FAILED`, exit 1. Cut off at 16,000,000 bytes: the same. No file on the server changed.
- **E7a, broken config on the first day** (07:28). `CONFIG REFUSED, exit 23 … unexpected EOF`. No unit file, nothing listens. The next run goes on from there.
- **E1, own steps** (07:28 to 07:29, 62 s emulated). Exit 0. `Xray 26.11.9`, `Configuration OK.`, `verify` exit 0, active, `LISTEN 0 4096 *:443`. The nine paths have the same modes and owners as on 26.04. Account: `/usr/sbin/nologin`, shadow field `!*`. No `unzip` in the image, Python 3.12.3 unpacked the zip.
- **Traffic:** 6 of 6 pages by name, UDP twice, a plain TLS client gets the decoy, a download runs.
- **Sandbox in `/proc`:** `CapEff 0000000000000400`, `NoNewPrivs 1`, `Seccomp 2`, `/` read-only. `systemd-analyze security xray`: `1.4 OK`.
- **The same steps a second time over the running Xray** (07:30, 32 s): exit 0, same modes and owners, the page comes again. This was cut off on 26.04 in the second round.
- **Reboot** (07:35, SSH after 5 min emulated): Xray back by itself, 0 restarts, `1.4 OK`, no failed unit, 6 of 6 pages.
- **The report's config form** (with `"access": "none"`, `"loglevel": "warning"`, no `sockopt`): `run -test` and the traffic test pass.

## 2. BBR and Multipath TCP (E5) on 24.04

- As on 26.04. Before the sysctl file: `cubic`, module not loaded. After `sysctl -p`: default `bbr`, module loaded by itself, Xray's listener still `cubic`. After a restart of Xray: `bbr` on the listener and on live sockets, also when the config names no congestion control. After a reboot: `bbr` everywhere, with no modules file.
- **The check for MPTCP listeners is blind on 24.04.** A test program opened an MPTCP listener. `ss -M -H -l -n` printed nothing. `modprobe mptcp_diag`: `Module mptcp_diag not found`. The kernel has `CONFIG_INET_MPTCP_DIAG=m`, and the module file is in `linux-modules-extra-6.8.0-…`, not in `linux-modules-6.8.0-…` ([file list on packages.ubuntu.com](https://packages.ubuntu.com/noble/amd64/linux-modules-extra-6.8.0-31-generic/filelist), **verified**). What did show the listener: `ss -H -ltnie` with the word `tcp-ulp-mptcp`, and the third column of `grep ^MPTCP /proc/net/protocols`.
- On 26.04 the module is in the normal kernel package, and `ss -M -H -l -n` shows the listener. The line `ss -H -ltnie | grep -c tcp-ulp-mptcp` gave the right number on both releases: 0 without a listener, 1 with one (08:15 and 09:16 UTC).
- With `net.mptcp.enabled = 0` the test program got `Protocol not available`. So the switch works, only the check does not.

## 3. Health check (E4) on 24.04

Run with the report's sandbox and the report's config form, 07:42 to 07:50 UTC. Numbers are `time_appconnect`, `ssl_verify_result`, `exitcode` of the two curl lines of step 12.

| State | `is-active` | port, TCP connect | through the own port | directly to the decoy | page through the VPN |
|---|---|---|---|---|---|
| healthy | `active` | open, ok | `1.585234 0 56` | not asked | 200 |
| Xray hangs (`kill -STOP`) | `active` | open, ok | `0.000000 1 28` | `1.134275 0 55` | no answer |
| decoy: port refuses | `active` | open, ok | `0.000000 1 35` | `0.000000 0 7` | no answer |
| decoy: packets are swallowed | `active` | open, ok | `0.000000 1 28` | `0.000000 0 28` | no answer |
| decoy: accepts, says nothing | `active` | open, ok | `0.000000 1 28` | `0.000000 1 28` | no answer |
| decoy: name does not exist any more | `active` | open, ok | `0.000000 1 35` | `0.000000 0 6` | no answer |
| **decoy: certificate that nobody trusts** | `active` | open, ok | `0.000000 18 60` | `0.000000 18 60` | **200, the VPN works** |
| Xray stopped with `systemctl` | `inactive` | closed | `0.000000 0 7` | `1.044104 0 55` | no answer |
| healthy again | `active` | open, ok | `1.335068 0 56` | not asked | 200 |

- The report's rule as a small script (two tries with 5 s between them, then the decoy) gave the right verdict in every row except one. Time: 2 s when healthy, 7 to 36 s when not.
- The exception is a decoy whose certificate has expired or changed to something untrusted. The rule says "the decoy does not answer either", but the VPN works, because a REALITY client does not check the decoy's certificate. curl shows it: exit 60 and a second number that is not 0 (18 here, 10 with an expired one, tested at 08:15).
- The journal had no line at level warning or above in any of these states.

## 4. Restart policy (E2) on 24.04

- **Kills** (07:50 to 07:56). `kill -TERM` once, `kill -9` seven times: back every time. Pauses of systemd with the real Xray: 2.0, 4.2, 7.9, 15.6, 30.6, 60.3, 60.2 s. The counter does not go down while Xray runs, so from the sixth crash on each one costs a minute. `systemctl restart` sets it to 0, and the next pause was 2.1 s.
- **Broken config:** a broken file under a running Xray changes nothing. `systemctl restart` returns 0, 8 s and 73 s later the unit is `failed` with status 23.

- **Port 443 busy for five minutes** (07:58 to 08:03). `systemctl start` returned 0. Nine tries, each ended with status 255 after about 3 s. Pauses 2.0, 4, 8, 15, 30, then 60 s. State `activating (auto-restart)`, never `failed`. The port became free at 301 s, the next try came 17 s later, Xray listened 20 s after the port was free, the first page came. 86 lines in the journal.
- **Stop by hand** is respected: `inactive` 8 s after `systemctl stop xray`. With the good config back, nobody starts Xray for 65 s; `systemctl start xray` does.

## 5. The longer address list and the bind rules (E3) on both releases

Two configs: the report's own form (Xray's block of private addresses is on), and one whose only rule is "allow everything", so that only the unit protects. Asked through the tunnel, 9 s limit. All targets answer when they are asked from the server itself. 24.04: 08:03 to 08:12 UTC. 26.04: 09:02 to 09:13 UTC. The results are the same on both, only the bind rules differ.

| Target | report's config, four ranges | "allow everything", no list in the unit | "allow everything", the report's four ranges | "allow everything", longer list of note 20 |
|---|---|---|---|---|
| `127.0.0.1:22` | no answer | **open** | **open** | no answer |
| `[::1]:22` | no answer | **open** | **open** | no answer |
| `169.254.169.254` | no answer | **open** | no answer | no answer |
| `10.0.2.2` (a neighbour) | no answer | **open** | no answer | no answer |
| `10.0.2.15:22` (own private address) | no answer | **open** | no answer | no answer |
| `fd00:…` (private IPv6) | no answer | **open** | **open** | no answer |
| own public address, port 22 | not a fair test here | open | open | open |
| web site by name | (lab address) | open | open | open |
| `127.0.0.53:53`, the server's own DNS stub (26.04) | no answer | open | open | open, because the list allows it |

- **Prediction right:** with the longer list all four fail and the site by name works. The server's own programs still reach `127.0.0.1:22`, the metadata address and the neighbour.
- **The longer list breaks the report's health check.** `tls --resolve "<decoy>:443:127.0.0.1"` gave `0.000000 0 28` twice and the rule said "Xray does not answer, the decoy does", while 6 of 6 pages came. The same check from `127.0.0.54` (`--interface 127.0.0.54 --resolve "<decoy>:443:127.0.0.54"`) or through the server's own address said healthy.
- **The longer list without its `IPAddressAllow=` line stops the VPN.** The decoy's name cannot be looked up, every client fails, `is-active` says `active`, the journal has no warning.
- **A middle list, tried on both releases with the same result** (26.04: 10:10 to 10:14, 24.04: 10:28 to 10:31 UTC): the report's four ranges plus `100.64.0.0/10 fc00::/7 fe80::/10`, localhost left open. With the "allow everything" config, private IPv6 and the carrier range were open with the four ranges and closed with this list. The site by name works, 6 of 6 pages come, and the health check from `127.0.0.1` says healthy, with no `IPAddressAllow=` line. `127.0.0.1:22` stays open to a taken-over Xray, as with the four ranges. This is the better longer list. Optional.
- **Bind rules, 24.04:** a second inbound on TCP 9443 opened, with the three `SocketBind…` lines and without them. UDP works with and without the line `SocketBindAllow=udp`. So they are not enforced, as the report says.
- **Bind rules, 26.04:** enforced. The second inbound is refused, **and then Xray does not run at all**: `failed to listen TCP on 9443`, status 255, tried again for ever, port 443 is closed too. `systemctl restart` returned 0. Without the three lines the same config serves both ports. Without the line `SocketBindAllow=udp` UDP through the tunnel is dead and pages still come.
- So a config with a second port works on 24.04 and kills the VPN on 26.04, with the same files. `xray run -test` cannot see it. Whoever adds a port must add a line `SocketBindAllow=tcp:<port>`.

## 6. Which lines of `30-hardening.conf` are enforced

Method: a small static test program took the place of `/usr/local/bin/xray`, the three unit files stayed as they are. It tries what each line forbids. Three runs per release: the base unit alone (to see that the try works without the line), the report's files, and the report's files as root with every capability (so that nothing but the line can stop it). 24.04 at 08:12, 26.04 at 09:13 UTC.

**The two releases gave the same answer in every line except the three `SocketBind…` lines.**

| Line | 24.04 | 26.04 |
|---|---|---|
| `SocketBindAllow=`, `SocketBindDeny=`: TCP 80, TCP 9443, a random TCP port | **not enforced** | enforced |
| `ProtectKernelTunables=yes`: `/proc/sys` | enforced | enforced |
| `ProtectKernelTunables=yes`: `/sys` | **writable for root** | **writable for root** |
| `ProtectSystem`, `ProtectHome`, `PrivateTmp`, `PrivateDevices`, `NoExecPaths` (neither `/bin/sh` nor `/bin/true` starts), `ProtectKernelModules`, `ProtectControlGroups`, `ProtectProc`, `ProtectHostname` and `PrivateIPC` (own namespaces), `RestrictNamespaces`, `RestrictSUIDSGID`, `LockPersonality`, `MemoryDenyWriteExecute`, `RestrictAddressFamilies`, `IPAddressDeny`, `SystemCallArchitectures`, `SystemCallFilter`, capabilities, `NoNewPrivileges`, `UMask`, limits | enforced, each one seen | enforced, each one seen |
| `ProtectClock`, `ProtectKernelLogs`, `RestrictRealtime`, `DevicePolicy` | blocked, but the try also failed without the line | same |

- The `/sys` case: the manual says that `/sys/` is made read-only ([systemd.exec(5), v255](https://github.com/systemd/systemd/blob/v255/man/systemd.exec.xml), **verified**). In the mount table of the service it was `rw` on 24.04, and systemd's debug log says `/sys (read-only) is duplicate`. Xray runs as `xray` without the right to write there, so nothing is open in practice. No change needed.
- `io_uring_setup()` goes through the filter on both, because `@system-service` contains `@aio`.
- What the vendor's base unit alone leaves open to a taken-over Xray, on both: starting a shell, opening files under `/proc/sys/net` for writing (it has `CAP_NET_ADMIN`), raw sockets, the real `/tmp`, every port.
- `systemd-analyze security`: 6.9 MEDIUM with the base unit alone, 1.4 OK with the drop-in, the same on both.

## 7. Small checks, both releases

24.04 at 08:13, 26.04 at 09:15 UTC. The same results, except the MPTCP check of section 2.

- **`systemctl enable --now xray` does not load a changed file into a running Xray.** The sandbox file was removed and Xray restarted (score 6.9, `CapEff 0x3400`, `/` writable). Then the file was written back, followed by the report's `systemctl daemon-reload && systemctl enable --now xray`. Exit 0, the same process, still `CapEff 0x3400` and `/` writable. At the same time `NeedDaemonReload=no`, `ProtectSystem=strict` and the score `1.4 OK`. Only `systemctl restart xray` changed the process.
- **The two extra status lines of step S run:** `User=xray ProtectSystem=strict NoNewPrivileges=yes`, and the periodic values. But the first one shows what the files say, not what the process has. In the case above it says that all is well.
- `verify` with two typing mistakes in the drop-in: exit 0. With `--recursive-errors=no`: exit 1.
- Decoy with an expired certificate: `0.000000 10 60`, and the VPN works.
- One more filter line, tried because of section 6: `SystemCallFilter=~io_uring_setup io_uring_enter io_uring_register` in a drop-in of its own. Xray passed the whole traffic test with it on both releases, and on 26.04 the test program got `Operation not permitted`. Optional.

## 8. A decoy name that points nowhere (E7b), both releases

24.04 at 08:16 to 08:19, 26.04 at 09:22 to 09:26 UTC, the same result. Xray was removed first, so this is the day of the setup. The decoy's name pointed to `192.0.2.1`, and nothing answers there.

- **Prediction right.** Every step of the install says yes: hash ok, `Configuration OK.`, `verify` exit 0, `active, listening on 443`, exit 0. `is-active` says `active`, a TCP connection works, 0 restarts.
- The VPN does not work: no page, no UDP.
- The journal holds the normal start lines and nothing else.
- Only the handshake shows it: `0.000000 1 28` twice, then the decoy itself `0.000000 0 28`. The rule says "the decoy does not answer either" after 36 s.
- With a name that does not exist at all: the same, `run -test` exit 0, and the verdict comes after 10 s (`0.000000 1 35`, decoy `0.000000 0 6`).
- **It heals by itself.** The name was repaired, Xray was not restarted: healthy after 1.8 s (26.04: 1.0 s), the page came.

## 9. The server's own public address through the tunnel (E10), both releases

24.04 at 08:19 to 08:23, 26.04 at 09:18 to 09:22 UTC, the same result. `1.2.3.4` played the own public address and `1.2.3.5` a web site. Both existed only on a dummy network card inside the guest. So this test ran with the report's config without any lab rule. ufw was on (22 and 443 open), and a test listener ran on port 9999.

| | port 9999 (closed in ufw) | port 22 | web site by name | health check |
|---|---|---|---|---|
| from outside | no answer | open | not asked | not asked |
| through the tunnel, report's files and config | **open** | open | open | healthy |
| own address in `IPAddressDeny=` | no answer | no answer | open | healthy |
| one Xray rule, all ports except 22 | no answer | open | open | healthy |

- **The hole of N-079 is real:** ufw closes a port to the world, and every VPN user reaches it through the server's own address.
- The rule closes it and leaves SSH through the tunnel: `{ "action": "block", "ip": [ "<own address>/32" ], "port": "1-21,23-65535" }`, in front of the other block rule.
- The line in the unit closes it too, but SSH as well.
- **New: the four ranges also shut out a client that comes from a private address.** A TLS client whose source address was `10.0.2.2` got no answer on port 443 with the report's file (exit 28), and a full handshake in 0.4 s without the list. Real users come from public addresses. It matters for a test from a second machine in the same private network, and for a server behind something that puts a private address in front.

## 10. A full disk and a reboot (E8), both releases

### On 24.04

08:24 to 08:47 UTC. One old package (`less`, a waiting security update) was put in, then `/` was filled as root until nothing fitted any more (0 blocks free), then a reboot.

- **SSH, sudo and Xray work.** The key login came back after the reboot, `sudo` works, `is-system-running` says `running`, no failed unit. Xray came back by itself, the handshake is healthy, pages come.
- **The journal goes on in memory.** One line `Failed to open system journal: No space left on device`, the new file is under `/run/log/journal`, and a new log line can be read back. It is gone at the next restart unless there is room again.
- **The daily update half works and says so only in its own log.** `apt-get update` exit 0. `apt-daily-upgrade.service` ended with `Result=success`. `less` was installed. But the log of unattended-upgrades says `Installing the upgrades failed! … No space left on device`, and the stamp `/var/lib/apt/periodic/upgrade-stamp` was not written. So line `upgrade_run_age_days` of the status check does see it. A large update, such as a kernel, would not have fitted.
- **It heals by itself.** The space was freed, nothing else was done: the next daily run was clean and wrote the stamp. `dpkg --audit` was empty all the time.
- **Prediction** ("SSH and Xray work, updates fail, afterwards they heal"): right, with the difference that a small package still came in, because apt had removed its own cache files of 57 MB.
- **New: step 12 on a full disk destroys the program.** The zip was unpacked on a tmpfs (on 26.04 and Debian 13 `/tmp` is one). Then `install -m 755 … "$T/xray" /usr/local/bin/xray`: `No space left on device`, exit 1, and `/usr/local/bin/xray` has **0 bytes**. The running Xray goes on, but after the next restart it is dead (`status=203/EXEC`, tried again for ever). With a new name first (`install … /usr/local/bin/xray.new && mv -f …`) the old program stays whole and Xray comes back.

### The same on 26.04

09:46 to 10:10 UTC. The old package was `telnet`. This time `/` stayed at 0 free blocks until the space was freed on purpose. The logs of the test were kept in memory; a first try wrote them to the full disk and was lost.

- **SSH, sudo and Xray work.** After the reboot the key login came back, Xray came back by itself, the handshake is healthy, the page comes, `systemctl restart xray` works.
- **The machine is not at peace.** `snapd` could not start (the full disk is the likely reason): ended by its time limit and started again and again, `snapd.seeded.service` is `failed`, and `is-system-running` stayed at `starting`. The report's status check shows a failed unit then.
- **`rsyslog` and the journal feed each other.** rsyslog cannot write `/var/log/syslog` and logs that, the journal hands the line back to rsyslog, and so on (own reading of the lines): 58,340 journal lines in the first 10 minutes, almost all `write error … No space left on device`. The two programs used about five minutes of processor time each in 15 minutes. Useful lines get lost in that. The report removes rsyslog (N-062), so its server does not have this fault. It is one more reason for that row.
- **A config change is refused safely.** `install … config.new.json` ends with exit 1 and a file of 0 bytes, `config.json` stays whole. The tool must look at the exit code. The tool's whole install a second time stops at `mktemp`, and nothing is changed.
- **Updates fail, and systemd does not say so.** `apt-get update` by hand: exit 100, `Write error - write (28: No space left on device)`. `apt-daily.service` and `apt-daily-upgrade.service`: both exit 0 and `Result=success`, `telnet` stayed old. The stamp `upgrade-stamp` was not written, so `upgrade_run_age_days` sees it.
- **After the space was free:** the next run of the two services installed `telnet` and logged `All upgrades installed`, with nothing repaired by hand. `dpkg --audit` was empty all the time. Only `snapd.service` and `snapd.seeded.service` were still `failed`.
- **Step 12 on the full disk:** as on 24.04. `install` onto the old name: exit 1, program 0 bytes (and mode 600), the running Xray goes on, dead after the next restart (`203/EXEC`). With the new name first: the old program stays whole.

## 11. A new server with the old keys (E9)

### From 24.04 to 26.04

08:57 to 08:59 UTC. The `config.json` was read from the 24.04 server through SSH and put on a fresh Ubuntu 26.04.1 machine (no Xray, no user `xray`, other machine ID and host key). The new server had the same address, as in the case of the option "keep keys".

- **Old config, old link: works at once.** The install took 34 s, the very first page came, UDP too. No change at the client. The two files had the same hash.
- **New keys, old link: refused.** The keys were made with the commands of step 12, word for word (`xray uuid`, `x25519`, `vlessenc`, the short ID from `/dev/urandom`). Every value came out with a sensible length. The old link got no page, twice. The new link worked at once.
- **The server cannot see that a link is old.** With the new keys and the old link the health check says "healthy", which is right. Only the client's log tells it: `REALITY: received real certificate (potential MITM or redirection)`. The same line stands for every wrong link.
- The old config on the same server once more: the old link works again.
- **Prediction** (old link works without a change, with new keys it fails): right on both counts.

### From 24.04 to a new 24.04

10:17 to 10:19 UTC, a fresh 24.04 machine. The same result in every point: the install took 26 s, the old link worked at once, with new keys it was refused and the new link worked, and the old config brought the old link back.

## 12. A memory limit with swap (E6), both releases

### On 26.04

09:26 to 09:46 UTC. 1 GB of memory (954 MB for Linux), a swap file of 1 GB, no `systemd-oomd`, no zswap.

**With the real Xray.** 16 downloads at once for 25 s, that is what this machine can feed.

| Lines | highest use | what happened |
|---|---|---|
| `MemoryMax=60M` | 35 MB | the limit was never reached, with and without `MemorySwapMax=0` |
| `MemoryMax=30M` | 30 MB, limit hit 52 times | not killed. 1 to 3 MB went to the swap, a small page took 4.6 s instead of 0.4 s |
| `MemoryMax=30M`, `MemorySwapMax=0` | 30 MB | killed, `Failed with result 'oom-kill'`, started again after 2.2 s |

So the plan's 60 MB were too much for this load. With 30 MB both predictions came true. Under load Xray's own memory stays at 10 to 11 MB, the rest is network buffers of the kernel.

**With a program that leaks** (40 MB per second, looks at its old memory all the time) in the place of Xray, under the report's three unit files. Every 5 s a small command was started and timed.

| Lines in the unit | when killed | swap | the rest of the server until then |
|---|---|---|---|
| none, no swap file | at 746 MB, by the kernel's search over all processes | none | one stall of up to 45 s, then fine |
| none, 1 GB swap | at about 1.7 GB | full | commands took 1 to 2 s, at the end one stall of 33 s |
| `MemoryMax=75%` alone, 1 GB swap | at about 1.6 GB, after 120 s | full | commands took 3 to 4 s for 80 s, half of the time spent waiting for memory |
| `MemoryMax=75%`, `MemorySwapMax=0` | at 716 MB, after about 35 s | not used by Xray | one command took 7.5 s |

- **Xray was the victim every time**, also without any limit, and nothing else was killed. `Restart=always` brought it back about 2 s later.
- So the box heals itself without the two lines. They only make it faster and keep Xray's memory out of the swap file.
- **`MemoryMax=` alone was the worst of the four here.** It did not repeat on 24.04, see below.

### On 24.04

10:18 to 10:29 UTC, a fresh machine with 1 GB (960 MB for Linux) and a swap file of 1 GB. One run each.

| Lines | highest use | what happened |
|---|---|---|
| `MemoryMax=30M`, real Xray, 16 downloads | 31 MB, 11 MB in the swap | **killed all the same**, back after 2.1 s. On 26.04 it was not killed |
| `MemoryMax=30M`, `MemorySwapMax=0`, real Xray | 30 MB | killed, back after 2.0 s, as on 26.04 |
| none, leak program | about 1.7 GB | killed by the kernel's search over all processes. Commands took 1 to 3 s, at the end one stall of about 30 s |
| `MemoryMax=75%` alone, leak program | 720 MB and about 0.95 GB of swap | killed after about 72 s. Commands took about 1 s all the time |
| `MemoryMax=75%`, `MemorySwapMax=0`, leak program | 720 MB | killed after about 27 s, no Xray memory in the swap, commands took about 1 s |

- The victim was Xray's process every time, and it came back about 2 s later. As on 26.04.
- **The difference:** with `MemoryMax=` alone the server stayed quick on 24.04 and became slow on 26.04. One run each, on a shared host, so nobody should build on it. What is the same on both: the leak first fills the whole swap file. With both lines it does not. The report's "always together" stays right.
- So a tight limit with swap is no promise that Xray survives. With 75% this does not matter: the real Xray needed 35 MB.

## 13. The corrected lines of step 12

Tried on 24.04 at 10:31 UTC over a running Xray, word for word: `install … /usr/local/bin/xray.new && mv -f /usr/local/bin/xray.new /usr/local/bin/xray`, then `systemctl daemon-reload && systemctl enable xray && systemctl restart xray`. Both exit 0, the program is `755 root:root`, port 443 listens, `CapEff 0000000000000400`, `NoNewPrivs 1`, `Seccomp 2`, the MPTCP line prints 0. The first page failed, a second one right after it came: probably the lab client still held its old connection (own reading; seen after most restarts).

## Test log

| Test | Release, image | Time (UTC, 23 December) | State |
|---|---|---|---|
| E1a changed zip, E7a broken config on the first day | 24.04, overlay on `n-std-1` | 07:27 | done, as on 26.04 |
| E1 own steps, then the same steps a second time over the running Xray | same | 07:28 to 07:30 | done, as on 26.04; score 1.4 OK |
| E5 BBR and MPTCP | same | 07:31 | done; the MPTCP check is blind on 24.04 |
| E1 reboot | same | 07:35 to 07:42 | done |
| E4 hung Xray, six states of the decoy, Xray stopped | same | 07:42 to 07:50 | done, as predicted |
| E2 kills, broken config | same | 07:50 to 07:59 | done |
| E2 busy port | same | 07:58 to 08:03 | done |
| E3 address lists, bind rules | same | 08:03 to 08:12 | done, predictions right |
| probe of every sandbox line | same | 08:12 | done |
| small checks | same | 08:13 | done |
| E7b decoy name that points nowhere | same | 08:16 to 08:19 | done, prediction right |
| E10 own address | same | 08:19 to 08:23 | done |
| E8 full disk, reboot, updates, space free again | same | 08:24 to 08:46 | done |
| E8 extra: step 12 on a full disk | same | 08:46 | done, a fault in the report's step |
| E9 kept keys, new keys | from 24.04 to a fresh 26.04, overlay on `r-std-1` | 08:57 to 08:59 | done, prediction right |
| E1 own steps once more, and a second time over the running Xray | 26.04, same machine, 1 GB | 08:59 to 09:02 | done, 1.4 OK, the second run is new for 26.04 |
| E3 address lists, bind rules | same | 09:02 to 09:13 | done, predictions right |
| probe of every sandbox line, small checks | same | 09:13 to 09:18 | done |
| E10 own address | same | 09:18 to 09:22 | done, as on 24.04 |
| E7b decoy name that points nowhere | same | 09:22 to 09:26 | done, as on 24.04 |
| E6 memory limit with the real Xray, then with a program that leaks | same, 1 GB, swap file 1 GB | 09:26 to 09:46 | done; the limit had to be 30 MB, not 60 |
| E8 full disk, reboot, updates, step 12 on a full disk, space free again | 26.04 | 09:46 to 10:10 | done; the first log was lost on the full disk, the check was repeated with its log in memory |
| E3 extra: the middle list | same | 10:10 to 10:14 | done |
| E9 kept keys, new keys | a second, fresh 24.04, 1 GB | 10:17 to 10:19 | done, as from 24.04 to 26.04 |
| E6 real Xray with 30 MB, leak program | same | 10:19 to 10:29 | done; two results differ from 26.04 |
| E3 extra: the middle list | same | 10:28 to 10:31 | done, as on 26.04 |
| corrected lines of step 12 | same | 10:31 | done |

## Not reached, and limits

- Every test of package E has run on both releases, with two exceptions. The six states of the health check (E4) and the busy port (E2) were not repeated on 26.04 here, because the second round had them there.
- E6 without any swap file ran on 26.04 only. The limit of 60 MB ran on 26.04 only and was never reached.
- Not tested: the arm64 program, the rule of N-079 with an IPv6 address, and anything at a real provider.
- Most tests ran once per release.
