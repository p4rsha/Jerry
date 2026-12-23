# 31 LAB 2, package E: Xray as a service

Status: finished 23 December 2026. Tests ran on **Ubuntu 26.04 only**. The machine for 24.04 was prepared but never started, because the overloaded host used up the time. Done there: E1, E2, E4, E5, E7a. Not reached: E3, E6, E7b, E8, E9, E10.

## Summary for the report

- **Installing Xray by the tool's own steps works on 26.04.** Eight short steps, no installer script from the internet, no extra package (Python unpacks the zip). The files, owners and modes are the ones the official script makes. After a reboot Xray came back by itself, with the same sandbox and the rating `1.4 OK`.
- **A changed zip is refused before anything is touched.** One changed bit and a cut-off file both end in exit 1, and no file on the server had changed.
- **24.04 was not tested.** Ruling R9 asked for both releases. Until somebody runs the steps once on 24.04, the pinned installer script stays the answer there. Every single command is an ordinary one, so I expect no surprise (own judgement).
- **Set up once, then forget: `Restart=always` earns its place.** Xray came back after `kill -9` and also after `kill -TERM`. After the second one systemd counts a clean end, and the vendor's `Restart=on-failure` does not cover that. When another program held port 443 for five minutes, it kept trying and never gave up.
- **A broken config is the one thing that does not heal by itself.** Xray ends with 23 and stays off. That is right, but `systemctl restart` still reports success. So the tool must test the config before it moves it into place, and look again some seconds after the start. A config that is broken on the day of the setup is caught by the test, before a service exists.
- **"Active" means little.** With a hung Xray and with a dead decoy site, `systemctl is-active` said `active`, the port was open and a TCP connection worked. Only the TLS handshake through the own port told the two faults apart.
- **That check has one weakness: a very slow server.** When a handshake takes longer than its 10 seconds, it calls a healthy server broken. It must try a second time and then speak of "no answer in time", not of a proven fault.
- **What is proportionate for a throwaway box:** own install steps, restart file, sandbox and one handshake at the end of the setup. No watchdog, no alarm, no timer. The admin runs the check again when the VPN seems dead.
- **An attacker who has read the code** gains nothing here. The hash is public by nature. The steps hold no secret. Keys come from the config, which only root and the service can read.
- **Not reached:** the address list and the bind rules (E3), the memory limit (E6), a decoy name that points nowhere (E7b), the full disk (E8), old keys on a new server (E9), the own address through the tunnel (E10), and everything on 24.04. The rulings F24, F25, F26 and question Q9 stay as they were.

## Corrections to round 1

- Round 1 (00-checklist.md, item 8.3) said: install with the official script | Correct: own steps with a pinned hash give the same files and work, shown on 26.04 only | Source: lab-tested, test E1
- Round 2 (08-xray-runtime-lab.md, D14) said: `apt-get install unzip` is needed for the manual install | Correct: not needed, `python3 -I -m zipfile -e` unpacks the zip. It drops the x bit, and `install -m 755` sets it | Source: lab-tested, test E1
- Round 2 (09-monitoring-alerts-backups.md:289-291) said: exit 28 in `xray_tls` means that Xray hangs | Correct: only if a second try gives the same and the direct test to the decoy succeeds. On an overloaded server a healthy Xray gave `0.000000 1 28` too | Source: lab-tested, test E4

## Checklist rows

8.3 | Xray installed by the tool's own steps, one pinned hash | must | once | script | the files and commands of "The steps" below | lab-tested on 26.04, 24.04 open | Same files as with the script. R9: settled for 26.04
8.2 | Xray pinned to one version by the SHA-256 of its zip | must | once | script | `sha256sum -c --strict -` as the first step | lab-tested on 26.04 | A changed and a cut-off zip are refused, nothing on the server changes
2.2 | `unzip` | leave out | once | script | nothing | lab-tested on 26.04 | Python unpacks
8.5 | Xray is always started again | must | once | built-in | `20-restart.conf` below | lab-tested on 26.04 | Pauses measured with the real Xray: 2, 4, 8, 16, 30, then 60 s. F21: the growing delay works. Debian 12: fixed 5 s
8.6 | Sandbox for Xray | must | once | built-in | `30-hardening.conf` (08:319-365), unchanged | lab-tested on 26.04 with own install and reboot | `1.4 OK` before and after the reboot
8.9 | Config: staged, tested as user `xray`, moved, restarted, checked after some seconds | must | ongoing: each change | script | commands below | lab-tested on 26.04 | `systemctl restart` returns 0 with a broken config, the unit is `failed` with 23 seconds later
9.20 | TLS test through the own port with the decoy's name | must at the end of the setup | ongoing: each run | script | commands below | lab-tested on 26.04 | Tells hung from dead decoy. Needs a second try
6.1 | BBR, one line, no `fq`, no modules file | rec | once | built-in | `net.ipv4.tcp_congestion_control = bbr` | lab-tested on 26.04, with the sandbox | The listener uses it only after Xray was restarted. So write the file before Xray starts. R12

## Which prediction was right

| Test | Prediction (25:659-688) | 26.04 | 24.04 | Means for |
|---|---|---|---|---|
| E1 | same files as with the script, security 1.4, works after a reboot, changed zip refused | **right** on all four | not run | R9: own steps, for 26.04 |
| E2 kills | back after both | **right** | not run | F21: `Restart=always` |
| E2 broken config | stays `failed`, exit 23 | **right** | not run | 8.9 |
| E2 busy port | tries after about 2, 4, 8, 15, 30 s, then every 60 s; back within a minute | **right**: pauses 2, 4, 8, 16, 30, 60, 60, 60 s. Next start 45 s after the port was free. It listened after 82 s, because Xray itself starts slowly on this machine | – | F21 |
| E4 | hang `0.000000 1 28` with a good `decoy_tls`; dead decoy `0.000000 1 35` and `0.000000 0 7`; always `active` | **right**, but a false alarm is possible on a very slow server | not run | 9.20 |
| E5 | `bbr` on the listener, no MPTCP listener | **right** for `bbr`. No MPTCP listener, but there was none before the switch either | not run | R12 |
| E7a | `run -test` stops it with 23 before anything starts | **right** | not run | 8.9 |
| E3, E6, E7b, E8, E9, E10 | – | not run | not run | F24, F25, F26, 9.7, Q9 stay open |

## Test conditions

- **One release.** Machine: Ubuntu 26.04.1, overlay on `r-std-K` (everything upgraded except the kernel: 7.0.0-48, systemd 259.9-0ubuntu0.1 with `+BPF_FRAMEWORK`). `r-std-1` was not ready when the test began.
- **Smaller than planned:** 1 GB of memory instead of 2 GB, and one processor instead of two. All machines on the host shared a limit of 13.7 GB. My first machine was ended by that limit, before it gave any result.
- **Slow.** Up to eleven machines shared four cores and the guest got about a third of one core. Times are far longer than on a real server. Pauses that systemd itself waits are real, everything else is not. No result with a time limit in it is used as proof of a fault.
- `nice -n 5` has no effect between machines on this host, so I set the scheduler group of my machine to 5, later to 2.
- During the first boot the guest's clock source changed to `hpet`, and the machine became extremely slow. Traffic results from that phase are not used. The second boot had a fixed clock source.
- Lab-only changes, never steps for a real server: unneeded services and update timers masked, login messages off, clock source fixed, `systemd-udevd` stopped after the boot (it was looping over the console font on the slow machine), the decoy's test certificate trusted.
- Decoy, DNS server, web site and client ran inside the same guest. No real server was contacted.
- The queue was started at 00:31 UTC. The limit for new tests was 00:50. The busy-port test was already in the queue and began at 01:02, because the kill test took longer than expected. The short look at BBR and one healthy row for E4 were added to its end. All later tests were taken out of the queue.

## 1. Installing by own steps (E1, E1a, E7a)

### Takeaway

The way that notes 08 and 24 recommend works on 26.04 and gives the same files as the official script.

### Cited Findings

- **Changed zip** (lab-tested, 23:43 UTC). One bit changed at byte 5,000,000: `FAILED`, `1 computed checksum did NOT match`, exit 1. Cut off at 16,000,000 bytes: the same. `find -newer` over `/etc /usr/local /usr/bin /opt /var/lib /var/log` found no changed file.
- **Broken config with a fresh install** (E7a, lab-tested, 23:44 UTC). The config test ends with 23: `Failed to start: main: failed to load config files: […config.new.json] > infra/conf/serial: failed to decode config`. No unit file, nothing listens. Program, data and user are there, and the next run goes on from there.
- **The install** (E1, lab-tested, 23:44 to 23:57 UTC). Exit 0. User `xray` with a system UID, `/usr/sbin/nologin`, locked password (`!*`). `Xray 26.11.9`, `Configuration OK.`, `systemd-analyze verify` exit 0, active and listening on `*:443`, backlog 4096.
- **Same files:** all nine paths of the table 08:130-145 that both ways make have the same mode and owner. The own steps do not make `/var/log/xray`, `xray@.service` and the two `10-donot_touch…` files. Nothing missed them.
- **Sandbox:** `systemd-analyze security xray` says `1.4 OK`. In `/proc`: `CapEff 0x400` (only the right to open low ports), `NoNewPrivs 1`, `Seccomp 2`. The process sees `/` read-only.
- **Reboot** (lab-tested, boot 00:04 UTC). Xray came back by itself: `enabled`, `active`, 0 restarts, same sandbox values, `1.4 OK`. A client got the page through the VPN three times. The first three tries ran into their limit of 8 seconds while the machine was still busy with the boot.

### The steps

This is what ran, as root, after the zip and the files were uploaded.

```sh
SHA=b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82     # Xray-linux-64.zip, v26.11.9
ZIP=/root/<upload folder>/Xray-linux-64.zip
[ "$(dpkg --print-architecture)" = amd64 ]
ss -H -ltnp 'sport = :443'                      # must print nothing, or a line with "xray"
# 1. hash first
echo "$SHA  $ZIP" | sha256sum -c --strict -
# 2. user
printf 'u xray - "Xray" /var/empty\n' | systemd-sysusers -
# 3. unpack into a folder that only root can enter
T=$(mktemp -d /root/xray.XXXXXX)
python3 -I -m zipfile -e "$ZIP" "$T"
# 4. program and data
install -m 755 -o root -g root "$T/xray" /usr/local/bin/xray
install -d -m 755 -o xray -g xray /usr/local/share/xray
install -m 644 -o xray -g xray "$T/geoip.dat" "$T/geosite.dat" /usr/local/share/xray/
install -d -m 750 -o root -g xray /usr/local/etc/xray
/usr/local/bin/xray version | head -1           # must begin with "Xray 26.11.9 "
# 5. config: staged, tested as the user of the service, then moved
install -m 640 -o root -g xray <uploaded config> /usr/local/etc/xray/config.new.json
runuser -u xray -- /usr/local/bin/xray run -test -config /usr/local/etc/xray/config.new.json    # not 0: delete the staged file, stop
mv -f /usr/local/etc/xray/config.new.json /usr/local/etc/xray/config.json
# 6. unit xray.service (08:153-177) and the drop-ins 20-restart.conf, 30-hardening.conf, all 0644 root:root
systemd-analyze verify --recursive-errors=no /etc/systemd/system/xray.service
# 7. start
systemctl daemon-reload && systemctl enable xray && systemctl restart xray
# 8. wait 3 s, up to 10 s more: is-active says "active" and "xray" listens on 443. Then the handshake of section 3
rm -rf "$T"
```

Stop at the first command that fails.

### Inferences

- The data files belong to `xray`, as with the official script. Owned by root would be cleaner, because the service never writes them. Not tested, and the sandbox makes the folder read-only for the service anyway.
- `python3` was seen in the two standard Ubuntu images. For Debian this is own knowledge.

### Gaps

- 24.04: not run. No side by side run of the official script in this round: the comparison is with the table in note 08.
- The steps run a second time over a running Xray were not finished, so "run it twice" is untested. Neither is arm64.
- UDP through the tunnel after the reboot ran into its time limit on the slow machine. Note 08 tested UDP under the same sandbox file.

## 2. Restart policy (E2)

### Takeaway

With the drop-in below Xray came back after every kill. Only a broken config keeps it off, on purpose.

### Cited Findings

```ini
# /etc/systemd/system/xray.service.d/20-restart.conf
[Unit]
StartLimitIntervalSec=0

[Service]
Restart=always
RestartSec=2s
# systemd 254 and later; leave these two lines out on Debian 12
RestartSteps=5
RestartMaxDelaySec=1min
```

- **Kills** (lab-tested, 00:49 to 00:57 UTC). `kill -TERM` once, `kill -9` three times: always back by itself. After `kill -TERM` the journal shows no error, only the new start: systemd counts it as a clean end. From kill to listening took 36 to 75 seconds on this machine. Most of that is the slow start of Xray, not the pause of systemd. On a real server expect a few seconds (own judgement).
- **Traffic after a kill:** one page asked for at once often ran into its limit (`000`), the next one mostly came (`200`). After the third kill both tries ran out of time. A page came again later in the same test, without help.
- **`systemctl restart` sets the counter to zero.** Counter 3 before, 0 after. This fits note 20, where a full stop resets it. So each restart by the tool also resets the growing delay.
- **Broken config** (lab-tested, 00:57 UTC). A broken file under a running Xray changes nothing. `systemctl restart` then returns 0, and 8 seconds later the unit is `failed`, status 23, 0 restarts. The same 73 seconds later. With the good file back, nothing happens for 65 seconds: somebody must run `systemctl start xray`. After that it works again.
- **Stop by hand:** `systemctl stop xray` is respected, the service stays `inactive`.
- **Port 443 busy for five minutes** (lab-tested, 01:02 to 01:10 UTC). Another program held the port. `systemctl start xray` returned 0. Each try ended with status **255**, not 23, so systemd tried again. Pauses between the end of one try and the next plan: 2.1, 4.1, 7.9, 15.6, 30.4, 60.1, 60.2, 61.1 s. Eight tries failed. In that time the state was `activating (auto-restart)`, never `failed`.
- The port became free 314 s after the first start. The next try came at 359 s, that is 45 s later, and Xray listened 82 s after the port was free. The two page requests made at once ran out of time, a minute later the page came.
- About 77 lines in the journal for the whole time. No flood.

### Inferences

- Growing delay or fixed 5 seconds: both do the job. The growing delay is kinder to the journal and to a small processor, and costs up to one minute per crash later in the life of the server. Take it where systemd is 254 or later (both Ubuntu releases). For one file on all systems, take 5 seconds.

### Gaps

- 24.04 not run. The clean exit by itself was tested only through `kill -TERM`, which systemd also counts as clean.

## 3. Health check (E4)

### Takeaway

The handshake through the own port is the only check on the server that saw both faults. Give it two tries.

### Cited Findings

Lab-tested on 26.04, 00:41 to 00:49 UTC, the healthy row 01:11 UTC. The two numbers and the exit code are curl's `time_appconnect`, `ssl_verify_result` and `exitcode`.

| State | `is-active` | port, TCP connect | through the own port | directly to the decoy |
|---|---|---|---|---|
| Xray hangs (`kill -STOP`) | `active` | open, ok | `0.000000 1 28` | `6.012187 0 55` |
| decoy dead, its port refuses | `active` | open, ok | `0.000000 1 35` | `0.000000 0 7` |
| healthy, machine very slow | `active` | open, ok | `0.000000 1 28` | `0.000000 1 28` |
| healthy, machine less busy | `active` | open, ok | `3.608634 0 55` | not asked |

- The journal had no line at level warning or above in the two faulty states.
- Exit 55 after a finished handshake is normal here: the lab's decoy closes the connection. Only the first two numbers count.
- On the slow machine the check also said "decoy dead" once while the decoy was fine and Xray hung.

```sh
tls() { curl -s -o /dev/null --max-time 10 "$@" -w '%{time_appconnect} %{ssl_verify_result} %{exitcode}'; }
tls --resolve "<decoy>:443:127.0.0.1" "https://<decoy>/"                    # first number above 0 and second 0: healthy
tls --connect-to "<decoy>:443:<target host>:<target port>" "https://<decoy>/"   # only if the first one failed twice
```

### Inferences

- Rule for the tool: healthy when the first number is above zero and the second is 0. Else wait 5 seconds and ask again. Failed twice: ask the decoy directly. Decoy answers: "Xray does not answer, restart it". Decoy does not answer either: "the decoy site or the server's network does not answer". The second try itself was not tested as a rule.
- systemd does not restart a hung Xray, because the process is still there. For a throwaway box the check on demand is enough.
- **A trap for later:** `IPAddressDeny=` filters both directions. "In case of ingress traffic the source IP address is checked against these access lists" ([systemd.resource-control(5), v255](https://github.com/systemd/systemd/blob/v255/man/systemd.resource-control.xml), same text in v259, **verified**). So the longer list of note 20 (20:593-598), which closes `localhost`, should also cut off this check, which comes from `127.0.0.1`. A healthy Xray would look hung. Whoever takes that list must let the check come from an allowed address: `--interface 127.0.0.54 --resolve "<decoy>:443:127.0.0.54"`. That form worked with the short list. With the longer list it is untested.

### Gaps

- 24.04 not run. A decoy that swallows packets or has a wrong certificate: script written, not run.

## 4. BBR and MPTCP (E5)

### Takeaway

One sysctl line is enough. No modules file, no `fq`. The order matters: file first, Xray second.

### Cited Findings

Lab-tested on 26.04, inside the busy-port test, 01:03 and 01:10 UTC. Xray ran in the sandbox. No modules file named `bbr`.

| Moment | default | module loaded | listener of Xray | MPTCP listeners |
|---|---|---|---|---|
| before the sysctl file | `cubic` | no | `cubic` | 0 |
| file written, `sysctl -p <file>` | `bbr` | yes, by itself | still `cubic` | 0 |
| after a new start of Xray | `bbr` | yes | `bbr` | 0 |

```ini
net.ipv4.tcp_congestion_control = bbr
net.mptcp.enabled = 0
```

Check: `ss -H -ltni 'sport = :443'` shows `bbr`. `ss -M -H -l -n` prints nothing.

### Inferences

- Before the file, Xray asked for `bbr` in its config and still got `cubic`, without any message. This agrees with 08:389-399.
- There was no MPTCP listener even with `net.mptcp.enabled = 1`. So this config of Xray does not open one. The switch is a second wall, not a repair.

### Gaps

- Not tested: whether the setting is there after a reboot, because the file was written after the only reboot. Not tested: that the check would show an MPTCP listener if there was one. 24.04 not run.

## 5. Not reached

| Test | What stays open | What to do until then |
|---|---|---|
| all of 24.04 | R9 for that release | the pinned installer script, or one run of "The steps" on a fresh 24.04 |
| E3 address list, bind rules | F25, F26 | the four ranges of note 08, never `localhost`. The bind rules stay optional |
| E6 memory limit | F24 | write nothing. If written, `MemoryMax=75%` together with `MemorySwapMax=0` |
| E7b decoy name that points nowhere | 8.9, 9.20 | E4 with a dead decoy is close: the config test cannot see it, the handshake does |
| E8 full disk | 9.7 | as in note 18: no alarm |
| E9 old keys on a new server | Q9 | default stays: the option exists and is off |
| E10 own address through the tunnel | 07:756 | nothing |

The scripts for all of them are ready in `/home/user/lab/25/E/stage/` (scratch folder, not part of the repository). They have not been run, so expect small faults in them.

## Test log

| Test | Release, image | Time (UTC, 22/23 December) | State |
|---|---|---|---|
| E1a changed zip | 26.04, `r-std-K` | 23:43 | done |
| E7a broken config, fresh install | same | 23:44 | done |
| E1 install | same | 23:44-23:57 | done |
| E1 reboot | same | 00:04-00:41 | done |
| E4 hung, dead decoy | same | 00:41-00:49 | done |
| E2 kills, broken config | same | 00:49-01:02 | done |
| E2 busy port, E5, healthy row of E4 | same | 01:02-01:11 | done |
| E3, E6, E7b, E8, E9, E10 | – | – | not reached |
| everything on 24.04 | `n-std-1` | – | not reached |
