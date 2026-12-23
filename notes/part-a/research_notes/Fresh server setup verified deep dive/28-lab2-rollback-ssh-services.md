# LAB 2, package B: rollback, SSH, services

Tests B1 to B10 of note 25, section 3.5. Run on 2026-12-22 21:05 UTC to 2026-12-23 01:25 UTC on emulated Ubuntu 24.04.5 and 26.04.1 machines. Done on both releases: B1, B2, B3, B6 (a). Done on 26.04 only: B4, B5 in part, B7 in part. Not reached: B8, B9, B10, B6 (b) and (c). The full list is at the end.

## Summary for the report

(Lab-tested. "Both" = 24.04 and 26.04.)

- **Rollback timer (R6 confirmed, both).** `systemd-run --on-boot=<uptime + 300>s` with a script file fired once, also after `daemon-reload`, `daemon-reexec` and a clock change. `systemctl stop` cancels it. `--on-calendar=@` follows the clock: with the clock one hour back it did not come in time. `--on-active=` had not fired long after its time.
- **One undo script brought SSH back in every case (both):** wrong `AllowUsers`, busy port, broken file plus restart.
- **`sshd -t` accepts a wrong `AllowUsers`.** Compare `sshd -T` with the wanted name before the reload.
- **One busy port closes all SSH ports**, 22 included (both).
- **On 24.04 a restart with a broken file closes SSH for good**, socket included. Only the rollback opened it again. Never `restart`, always `try-reload-or-restart`.
- **Firewall without the SSH rule:** new logins time out (26.04). On 24.04 the session that switched the firewall on stayed alive, and a second idle one froze until the rollback. So only a *fresh* login is a proof. After the rollback the server has **no firewall**, and `systemctl is-active ufw` still says `active`.
- **cloud-init (R4 confirmed, 26.04):** with the marker file a boot with a new instance ID and new provider data changed nothing. With `99-local.cfg` alone root got a password, `ubuntu` with full sudo came back and the provider's script ran.
- **Updates (both):** after an interrupted dpkg run the daily update says "success" and does nothing. The repair file cures it. The other two files (time limits, clean-up) are **not** proven here.
- **Console (Q3, 26.04):** the emergency shell needs no password with a locked root, but it was on the serial console only. The graphical one was dead. Do not promise the console as a way back.
- **Writing files (26.04):** `sudo install /dev/stdin <file>` fails the second time. Use a temporary file and `mv`.

**What the author's two statements mean here**

- *No liability:* the safety net protects the tool's own changes, for five minutes. It does not protect against later changes by hand. Say this openly: "Test a fresh login before you close your session. If you lock yourself out later, use the provider's rescue system or build a new server." Do not name the console as a sure way back.
- *Set up once, then forget:* two small files do most of the work, and both need no care: the cloud-init marker and the dpkg repair file. The rollback is needed only during a run of the tool. Nobody looks at the server later, so a rollback that has fired must make the run fail loudly: otherwise the box runs for years without a firewall.

## Corrections to round 1

Item numbers with N- are those of note 26.

Round 1 (01-access-ssh.md, item 13; 02-firewall-bruteforce.md, item F2) said: rollback with `--on-active=` | Correct: `--on-boot=`, also seen as root on both booted releases | Source: lab-tested, test B1
Round 2 (25-contradictions-and-live-test-plan.md:203) said: on Ubuntu the emergency shell opens without a password when root is locked | Correct: yes, but in the cloud image only on the serial console (the last `console=` of the kernel line). The graphical console showed no prompt | Source: lab-tested, test B5, 26.04 only
Round 2 (25-contradictions-and-live-test-plan.md:195) said: `99-local.cfg` is a second layer | Correct: a thin one. It keeps the host keys and the host name. Root's password, `ubuntu`, `PasswordAuthentication yes`, the apt sources and the netplan file all came from the provider data again | Source: lab-tested, test B4, 26.04, units started by hand
Round 2 (15-python-remote-execution.md:902) asked: does the second `install … /dev/stdin <existing file>` fail on 26.04 | Confirmed: exit 1, the old content stays | Source: lab-tested, test B7
Round 2 (15-python-remote-execution.md:595) said: `RuntimeMaxSec` no longer counts for a finished job with `RemainAfterExit=yes`, needs a live test | Confirmed | Source: lab-tested, test B7, 26.04
Round 2 (20-systemd-reference.md, section 8, `/run/sshd`) said: on 26.04 the folder is gone after the service was stopped once (inference) | Confirmed on both | Source: lab-tested, test B2 (d)
Round 2 (20-systemd-reference.md:839) said: one busy port takes away all SSH ports on Ubuntu | Confirmed on both, as a booted machine | Source: lab-tested, test B2 (c)

## Checklist rows

3.8 | Rollback timer for the sshd and firewall steps | must | once | script | file `/root/<tool>-rollback.sh` and `systemd-run --on-boot=`, 300 s | lab-tested, both | Fired in every test, also with SSH completely closed. Check `is-active` after arming. A fired one is a failed run
3.11 | `mkdir -p /run/sshd`, `sshd -t`, compare `sshd -T`, then `try-reload-or-restart` | must | ongoing: each run | script | commands | lab-tested, both | A `restart` with a broken file closes port 22 for good on 24.04
3.16 | Another SSH port | leave out | once | script | nothing | lab-tested, both | It works in two stages, but one busy port closes all. More risk, no protection
3.1 | `99-local.cfg` | rec | once | built-in | file | lab-tested, 26.04 | Alone it keeps only the host keys and the host name
5.13 | cloud-init off, directly after its first run | must | once | built-in | file `/etc/cloud/cloud-init.disabled` | lab-tested, now 26.04 too, real boot | Nothing was undone
3.7b | Console password | opt | once | human | nothing | lab-tested, 26.04 | The emergency prompt was not on the graphical console. Default "none" stays
4.8 | Firewall on under the rollback, then a fresh login, then cancel | must | once | script | `ufw --force enable` | lab-tested, both | The session that enabled it survives and proves nothing
N-056 | The daily run first repairs an interrupted dpkg | must | once | built-in | file `apt-daily-upgrade.service.d/10-repair.conf` | lab-tested, both, real units | Without it: exit 0 and no updates
N-057 | Time limit for the daily download | must | once | built-in | file `apt-daily.service.d/20-<tool>.conf` | unchanged (test units) | File is valid on 24.04. The hanging download was not reached
N-042 | Repair dpkg before anything else is installed | must | ongoing: each run | script | command | lab-tested, both | Same line as in N-056
NEW | Compare `allowusers` and `port` in `sshd -T` with the wanted values before the reload | must | ongoing: each run | script | command | lab-tested, both | `sshd -t` accepts a wrong name. Can be merged into 3.11
NEW | After a fired rollback of the firewall step: stop, and say that the firewall is off | must | ongoing: each run | script | check of the mark file and of `ufw status` | lab-tested, both | `systemctl is-active ufw` misleads
NEW | Do not lower `LoginGraceTime` to 30 | rec | once | script | nothing | lab-tested, 26.04, very slow lab | Logins of 40 s and more were cut off. Agrees with 3.9

## Lab set-up

- Host: 4 emulated cores (TCG, no KVM), at times eleven virtual machines of six testers on it (load 12 to 17). Everything was 3 to 10 times slower than in the first lab round. One guest at a time, `-smp 1 -m 2048`. Delays below are lab delays, not delays of a real server.
- Every test command ran inside a guest. The guest carries a marker file, and every test script refuses to run without it.
- 26.04: overlay on `r-std-0` (26.04.1, kernel 7.0.0-48, systemd 259.9, OpenSSH 10.2p1), because `r-std-1` was announced only at 23:42 UTC. 24.04: overlay on `n-std-1` (24.04.5, kernel 6.8.0-163, systemd 255.4, OpenSSH 9.6p1).
- Lab-only changes in the guests: proxy, https sources and lab certificate of the start disks; `DefaultDeviceTimeoutSec=15min`, message-of-the-day scripts and a few background services off, `loginctl enable-linger` for the admin, `LoginGraceTime 600`. In B6 also the apt hooks of needrestart and three others were moved away in part of the runs. None of this is a step for a real server.

## B1. The rollback timer as root on a booted machine

### Takeaway

On both releases `systemd-run --on-boot=<uptime + N>s` works as note 20 says: it fires once, a `daemon-reload` or a clock change does not move it, and `systemctl stop` cancels it. `--on-calendar=@<epoch>` survives reloads too, but follows the clock: an hour late after the clock was set back, at once after it was set forward. `--on-active=` starts again at every reload.

### Cited Findings

All lines: **lab-tested, test B1**, Ubuntu 26.04.1, systemd 259.9, as root, 2026-12-22 22:54 to 23:08 UTC. The script ran in a unit of its own. The undo scripts only wrote a mark (uptime and clock) to `/run`.

Commands (`N` = seconds):

```sh
systemctl stop $1.timer 2>/dev/null; systemctl reset-failed $1.service 2>/dev/null; rm -f /run/$1.fired
systemd-run --unit=$1 --timer-property=AccuracySec=1s --on-boot=$(( $(cut -d. -f1 /proc/uptime) + N ))s /bin/sh /root/$1.sh
systemd-run --unit=$1 --timer-property=AccuracySec=1s --on-calendar=@$(( $(date +%s) + N ))              /bin/sh /root/$1.sh
systemd-run --unit=$1 --timer-property=AccuracySec=1s --on-active=N                                      /bin/sh /root/$1.sh
```

| Case (26.04) | `--on-boot=` | `--on-calendar=@` | `--on-active=` |
|---|---|---|---|
| 60 s, `daemon-reload` at 15 and 30 s, `daemon-reexec` at 40 s | fired once | fired once | **not fired** 191 s after arming |
| 120 s, `date -s '-1 hour'` after arming, `daemon-reload` twice | fired once | **not fired** after 201 s, `NEXT 23:01:41, LEFT 58min`. Fired at once when the clock was put right | – |
| 120 s, clock set forward by an hour | not affected | fired **at once**, 37 s after arming | – |
| the deadline is already past when you arm | fires at once | rc 0, `Specified calendar expression is in the past, proceeding anyway.`, `is-active` = `inactive`, never fires | – |
| `systemctl stop <name>.timer` in time | rc 0, no mark file | – | – |
| `systemctl stop <name>.timer` too late | rc 5, `Unit … not loaded.`, the mark file is there | – | – |

- Arming a name that is still armed: rc 1, `Unit rb-twice.timer was already loaded or has a fragment file.`
- An undo script that ends with 1: the service is `failed`, `Result=exit-code`, listed by `systemctl --failed`, it ran once. The next arming with the same name ends with 1 until `systemctl reset-failed <name>.service`.
- **How late?** In this overloaded lab the timers fired 20 to 33 s late, because PID 1 was still busy with a `daemon-reload` that took tens of seconds. While PID 1 reloads, no timer fires. On a normal server a reload takes a fraction of a second (own knowledge).

**Ubuntu 24.04.5** (systemd 255.4), the same script, 2026-12-23 01:06 to 01:13 UTC, while the tests B2 (a) and (c) ran beside it: **the same result in every case.**

| Case (24.04) | `--on-boot=` | `--on-calendar=@` | `--on-active=` |
|---|---|---|---|
| 60 s, two `daemon-reload`, one `daemon-reexec` | fired once (75 s) | fired once (70 s) | **not fired** 111 s after arming, still `active` |
| 120 s, clock back by an hour, two `daemon-reload` | fired once (121.7 s) | **not fired** after 143 s, `LEFT 59min`. Fired at once when the clock was put right | – |
| 120 s, clock forward by an hour | not affected | fired **at once**, 10 s after arming | – |
| deadline already past | fires at once | rc 0, same warning, `inactive`, never fires | – |
| cancel in time, cancel too late | rc 0 without mark, rc 5 | – | – |
| same name twice; after a failed undo script | rc 1; rc 1 until `reset-failed` | – | – |

### Inferences

- Use `--on-boot=`. The other two forms each have a case where the rollback never comes, comes an hour late, or comes at once. A clock change is not exotic: a new server often gets its first time sync during the setup.
- The exit code of `systemd-run` is not enough: with `--on-calendar=` in the past it was 0 with a timer that never fires. After arming, ask `systemctl is-active <name>.timer` and go on only at `active`.
- Before arming, always `systemctl stop <name>.timer`, `systemctl reset-failed <name>.service` and delete the mark file. Otherwise a second run of the tool cannot arm.
- `systemctl stop <name>.timer` with exit 5, or an existing mark file, means: the rollback has fired. Then the step has failed, whatever the other exit codes say.

### Gaps

- The timers do not survive a reboot (they live in `/run`). That was not tested here (test B9, not reached).
- The exact delay on a server with normal speed was not measured. In the lab the timers were 0 to 33 s late.

## B2. sshd changes that go wrong

### Takeaway

On both releases one undo script brought SSH back in every case where it was needed: a wrong `AllowUsers`, a busy port that closed all SSH ports, and a broken file followed by a restart (26.04 also: port 22 taken away). It puts the whole folder `/etc/ssh/sshd_config.d` back and then revives the socket and the service. Open sessions survived everything, so an open session is no proof that you can still log in.

### Cited Findings

**The undo script and the arming** (lab-tested, test B2, on 24.04; with the tool's name in place of `labb`):

```sh
N=<tool>-rollback
( umask 077; cat > /root/$N.sh ) <<'END'
#!/bin/sh
touch /run/<tool>-rollback.fired
if [ -d /root/<tool>-sshd.old ]; then
  rm -rf /etc/ssh/sshd_config.d && cp -a /root/<tool>-sshd.old /etc/ssh/sshd_config.d
fi
mkdir -p /run/sshd
systemctl daemon-reload
systemctl reset-failed ssh.service ssh.socket 2>/dev/null
if systemctl is-enabled --quiet ssh.socket; then
  systemctl restart ssh.socket; systemctl start ssh.service
else
  systemctl restart ssh.service
fi
END
rm -rf /root/<tool>-sshd.old && cp -a /etc/ssh/sshd_config.d /root/<tool>-sshd.old
systemctl stop $N.timer 2>/dev/null; systemctl reset-failed $N.service 2>/dev/null; rm -f /run/$N.fired
systemd-run --unit=$N --timer-property=AccuracySec=1s --on-boot=$(( $(cut -d. -f1 /proc/uptime) + 300 ))s /bin/sh /root/$N.sh
systemctl is-active $N.timer      # must print: active
```

The 26.04 runs used an older text of the last block: `restart ssh.socket`, then always `restart ssh.service`. It also worked, but once it killed an sshd that was just starting.

**Ubuntu 26.04.1** (OpenSSH 10.2p1), 23:38 to 23:50 UTC, rollback after 180 s

| Case | What the server said | Fresh logins before the rollback | After it |
|---|---|---|---|
| (a) `AllowUsers keepre` (typing mistake) | `sshd -t` **0**, reload 0 | all 15: `Permission denied (publickey).`, exit 255 | works |
| (c) `Port 22` and `Port 2222`, another program on 2222 | `sshd -t` 0, `daemon-reload` 0, `systemctl restart ssh.socket` **1** | all: `Connection reset`, exit 255. **Port 22 is closed as well** | works |
| (d) sshd stopped, socket still open | see below | – | works |
| (e) a file that sshd refuses (`AllowUsers` without a name), then `systemctl restart ssh.service` | `sshd -t` 255, `systemctl reload ssh` 1 (old sshd stays), `restart` **1** | hang for 90 s, or `Connection reset` | works |

- (b) The good way, step by step, each step with its own rollback that was cancelled: `ufw allow 2222/tcp`; `Port 22` and `Port 2222`, `daemon-reload`, `restart ssh.socket`: `ss` shows both ports on IPv4 and IPv6, fresh logins work on both. Then only `Port 2222`: `ss` shows 2222 alone, 22 gives `Connection reset`, 2222 works, the open session (made over port 22) lives on.
- (b) The same change (only `Port 2222`) with a rollback that was allowed to fire: a login on 2222 worked, then the rollback ran, port 22 worked again and 2222 was closed. In this slow lab the change itself needed 130 s, longer than the deadline of 120 s, so the rollback started while the change was still finishing. It still ended in the old state. For the tool: the deadline must be much longer than the step, and before it goes on it must look at the mark file, not at its own exit codes.
- (f) A good change (`MaxAuthTries 4`): `sshd -t && systemctl try-reload-or-restart ssh` gives 0, a fresh login works, the open session lives, the rollback is cancelled (`stop` 0, no mark file).
- (a) `sshd -t` cannot see it, because the name of a user that does not exist is valid. `sshd -T | grep allowusers` shows the wrong name, so compare that line with the admin's name **before** the reload.
- (c) Journal: `ssh.socket: Failed to receive listening socket (0.0.0.0:2222): Input/output error`, `Failed to listen on sockets`, `Failed with result 'resources'`, then `Dependency failed for ssh.service`. The rollback service started on the second (178 s after the arming), and `ssh.socket` listened again. The session that was open before stayed open and could run commands the whole time.
- (c) The check "is the port free?" (`ss -Hltn 'sport = :2222'`) printed nothing in this run, because the other program opened its port a few seconds later. So the check is needed, but it does not replace the rollback.
- (e) `reload` is safe with a broken file, `restart` is not: sshd was down and systemd tried again and again (restart counter 18 in 100 s, because one try took 6 s in this slow lab; on a normal machine five quick failures end in `service-start-limit-hit`, topic 22 notes). The rollback removed the file and `Started ssh.service` followed. The open session stayed usable.
- (d) `systemctl stop ssh.service` removes `/run/sshd` on 26.04 too. Then: `sshd -t` alone gives 255 (`Missing privilege separation directory: /run/sshd`), `systemctl reload ssh` gives 1 (`ssh.service is not active, cannot reload.`). The recommended line `mkdir -p /run/sshd; sshd -t && systemctl try-reload-or-restart ssh` gives **0**, the service stays asleep, and the next login works.
- (b) After a real reboot with only `Port 2222` (26.04, the boot of test B4): 2222 works, 22 gives `Connection reset`.

**Ubuntu 24.04.5** (OpenSSH 9.6p1, systemd 255.4), 2026-12-23 01:06 to 01:21 UTC, rollback after 200 s

| Case | What the server said | Fresh logins before the rollback | After it |
|---|---|---|---|
| (a) `AllowUsers keepre` | `sshd -t` **0**, reload 0, `sshd -T`: `allowusers keepre` | all: `Permission denied (publickey).` | works |
| (c) `Port 22` and `Port 2222`, another program on 2222 | `sshd -t` 0, `daemon-reload` 0, `restart ssh.socket` **1**, `failed`, `resources` | all: connection reset or closed. **Port 22 is closed as well** | works |
| (d) sshd stopped, socket still open | `/run/sshd` gone, `sshd -t` 255, `reload` 1, recommended line **0** | – | not needed, next login works |
| (e) broken file, then `restart ssh.service` | `sshd -t` 255, `reload` 1 (service stays active), `restart` **1** | all: connection reset or closed | works |
| (f) good change | 0, `maxauthtries 4` | works | cancelled, no mark file |
| (b) both ports, then only 2222, each cancelled | 0 | both ports work, then 2222 works and 22 gives `Connection reset` | cancelled |

- The open session ran commands in every case where it was tried: (a), (c), (e), (f), (b).
- (c) This time the other program was there before the check, and `ss -Hltn 'sport = :2222'` showed it. So the check finds a busy port when it is busy at that moment.
- (e) **On 24.04 the damage is final.** After five quick failures the journal says `ssh.service: Start request repeated too quickly.` and then `ssh.socket: Failed with result 'service-start-limit-hit'`. The socket is closed too, and nobody tries again. Only the rollback (`reset-failed` for both units, then `restart ssh.socket`) opened the port again, 186 s later.

### Inferences

- The order that the tool should use for every sshd change: 1. arm the rollback (300 s) and check `is-active`; 2. write the file; 3. `mkdir -p /run/sshd; sshd -t`; 4. compare `sshd -T | grep -E '^(allowusers|port) '` with the wanted values; 5. `systemctl try-reload-or-restart ssh` (never `restart`); 6. a **fresh** login; 7. cancel, and check that the mark file is missing.
- With a port change, step 5 is `systemctl daemon-reload && systemctl restart ssh.socket` instead, and the new port must be free (`ss -Hltn 'sport = :<port>'` prints nothing) before the first stage. In the second stage (22 goes away) the port is busy with sshd itself, so do not run this check again.
- `reset-failed` in the undo script is necessary, not decoration: see (e) on 24.04.
- `LoginGraceTime 30` is short. In this overloaded lab a login took 40 to 54 s, and sshd closed the connection before it was ready. A small server under heavy load could do the same. `60` or the default of 120 is safer. This is a judgement from a very slow lab, not a measured limit of a real server.

### Gaps

- 24.04: the rollback after port 22 was taken away, and the reboot with the new port, were run on 26.04 only.
- Whether `RestartSec` or the start limit differs between the two releases was not looked up. On 26.04 one failed start took 6 s, so five failures did not fall into the ten-second window.
- Test B10 (back to a plain `ssh.service`) was not reached.

## B3. The firewall enabled without the SSH rule

### Takeaway

New logins time out at once. The session that runs `ufw enable` lives on, but a second session that sat idle at that moment freezes until the rollback, and works again after it. The rollback `ufw disable` brings them back without help. After it fired the server has no firewall, `ENABLED=no`, and `systemctl is-active ufw` still says `active`.

### Cited Findings

**Lab-tested, test B3**, Ubuntu 26.04.1, ufw 0.36.2, 23:29 to 23:38 UTC.

```sh
ufw default deny incoming; ufw default allow outgoing; ufw allow 443/tcp        # the SSH rule is missing on purpose
# /root/labb-fwrb.sh:   touch /run/labb-fwrb.fired; /usr/sbin/ufw disable
systemd-run --unit=labb-fwrb --timer-property=AccuracySec=1s --on-boot=$(( $(cut -d. -f1 /proc/uptime) + 200 ))s /bin/sh /root/labb-fwrb.sh
ufw --force enable
```

| Step | Result |
|---|---|
| Fresh login while the firewall is up | four tries, all `Connection to … port … timed out`, exit 255 |
| Rollback | started 200.1 s after the timer (journal), `Firewall stopped and disabled on system startup` |
| Fresh login after it | works |
| State after it | `ENABLED=no`, mark file there, `ufw status`: `Status: inactive`, `iptables -S INPUT`: `-P INPUT ACCEPT`, `systemctl stop <timer>`: exit 5 |
| Misleading | `systemctl is-active ufw` = `active` and `is-enabled` = `enabled` in both states |
| Then the right way: `ufw allow 22/tcp`, arm, enable, fresh login, `systemctl stop <timer>` | login works, stop gives 0, no mark file, `-P INPUT DROP`, 67 rules in the kernel |

**Ubuntu 24.04.5** (kernel 6.8, systemd 255.4, ufw 0.36.2), 2026-12-23 01:00 to 01:06 UTC, same commands, two shared connections that were really open (the check before took 0.3 s):

| Step | Result |
|---|---|
| Before | `nf_conntrack` not loaded, `ufw status`: inactive |
| The session that ran `ufw --force enable` | next command after it: exit 0 in 2.3 s, `-P INPUT DROP` is active |
| A second session, open but idle during the enable | its next command **hung for 177 s**, until the rollback. After it: exit 0 in 1.1 s |
| Rollback | started 199 s after the timer (journal), `ENABLED=no`, mark file, `Status: inactive`, stop gives exit 5 |
| Fresh login after it | works |
| `systemctl is-active ufw`, `is-enabled` after it | `active`, `enabled`: misleading here too |

### Inferences

- Why the two sessions differ (own reasoning, not measured): the kernel module that tracks connections is loaded only by the first `ufw enable`. The session that prints the answer of `ufw enable` sends a packet first, so the firewall gets to know it. An idle session is unknown to it, and its next packet comes from outside, to a port without a rule.
- So "my session still works" proves nothing. The tool must test with a **fresh** login (not through a shared connection) before it cancels.
- A shared connection (`ControlMaster`) that hangs must not block the tool: every call needs a hard time limit.
- After a rollback the server has no firewall. The tool must read `ENABLED=` or `ufw status`, never `systemctl is-active ufw`, and must treat a fired rollback as a failed run.

### Gaps

- 24.04: no fresh login was tried while the firewall was closed, because the hanging command used up the time. The timeouts of fresh logins are proven for 26.04.
- 26.04: the state of open sessions was not measured. The client config of the lab had a mistake there, and the "open" sessions were new ones.
- A session that is busy (for example a running `apt`) was not tested.

## B4. cloud-init switched off early, then a new instance ID

### Takeaway

The marker file `/etc/cloud/cloud-init.disabled`, written right after the first run, protects everything: a real boot with a new instance ID and new provider data changed nothing. `99-local.cfg` alone keeps only the host keys and the host name. Root gets a password again, the user `ubuntu` with full sudo comes back, and the provider's script runs as root.

### Cited Findings

**Lab-tested, test B4**, Ubuntu 26.04.1 (overlay on `r-std-0`), 2026-12-22 22:47 to 2026-12-23 00:46 UTC.

Order of the steps: `timeout 600 cloud-init status --wait --long` (`done`, exit 0), then the two files, then the hardening (admin `keeper`, root locked, `ubuntu` removed, new host name), then power-off. The next boot got a new data disk: new instance ID, other host name, `ssh_pwauth: true`, a root password, `disable_root: false`, a script.

```sh
cat > /etc/cloud/cloud.cfg.d/99-local.cfg <<'EOF'
#cloud-config
ssh_pwauth: false
preserve_hostname: true
manage_etc_hosts: false
ssh_deletekeys: false
EOF
printf '%s\n' 'cloud-init has done its work and is switched off on purpose.' > /etc/cloud/cloud-init.disabled
```

| | Marker file + `99-local.cfg`: real boot with the new ID | `99-local.cfg` alone: marker deleted, units started by hand on the running machine |
|---|---|---|
| `cloud-init status` | `disabled`, `disabled-by-marker-file`, exit 0 | `done`, `DataSourceNoCloud`, exit 0 |
| Root password (`passwd -S root`) | `L` (locked) | **`P`: unlocked, with the password from the provider data** |
| Default user `ubuntu` | stays gone | **created again, with `/etc/sudoers.d/90-cloud-init-users`** |
| `/root/.ssh/authorized_keys` | unchanged | **written new** (249 to 85 bytes) |
| Script from the provider data | not run | **run as root** |
| `/etc/ssh/sshd_config.d/50-cloud-init.conf` | not there | **`PasswordAuthentication yes`** (`ssh_pwauth: false` in `99-local.cfg` lost against the provider data) |
| `sshd -T` | hardened | still hardened, because `00-hardening.conf` is read first |
| `ubuntu.sources`, netplan file | unchanged (same md5) | **both written new**, own lines lost |
| SSH host keys, host name, `/etc/hosts` | unchanged | unchanged |
| Firewall, second SSH port, network by DHCP | unchanged, work | unchanged |

### Inferences

- 5.13 stays a must and belongs directly after the first run. 3.1 (`99-local.cfg`) is a weak second layer: it saves the host keys and the host name, nothing else.
- In the second column nobody could log in over SSH as root or `ubuntu`, only because of `00-hardening.conf` (`AllowUsers`, `PermitRootLogin no`, keys only). The provider's console was open again.
- After cloud-init is off, features of the provider that work through it (password reset in the panel, new keys, a new network address after a move) no longer work. The admin should know that.

### Gaps

- The second column was not a boot. The units were started by hand in the order of the boot, on a running machine.
- A login as root on the console with the provider's password was not tried in the first column. The locked state in `/etc/shadow` was checked.
- One failed unit after the boot, `dmesg.service`. Reason not looked for. Probably the lab, not proven.
- 24.04 not repeated here.

## B5. The emergency shell with a locked root

### Takeaway

On 26.04 a real boot into emergency mode gave a root shell after pressing Enter, with root locked. But the prompt came up on the **serial** console only. The graphical console (what most providers show in the browser) stayed blank, also after pressing Enter there.

### Cited Findings

**Lab-tested, test B5, first part, Ubuntu 26.04.1.** This boot was not planned: the overloaded host was too slow, systemd gave up on `/dev/disk/by-label/BOOT` and `…/UEFI` after 90 s, `local-fs.target` failed, and the machine went into `emergency.target` by itself. So it is the real case of a missing disk.

- Text on the serial console: `You are in emergency mode. […] Press Enter for system maintenance (or press Control-D to continue):`
- After Enter: `root@rstd:~#`, `id -u` = 0, no question for a password. `passwd -S root` = `root L`, the field in `/etc/shadow` is `*`.
- `/proc/consoles` lists `ttyS0` (enabled, preferred) and `tty1`. The kernel line of the cloud image is `console=tty1 console=ttyS0`: the last one, the serial port, is `/dev/console`. Process list: `systemd-sulogin-shell emergency` and `bash` on `ttyS0`, nothing on `tty1`.
- Screenshots of the graphical console at the same moment: old kernel lines up to 27 s, no prompt, no reaction to Enter.
- SSH did not answer in this state (`Connection reset`). Control-D on the serial console continues the boot (tester F, note 32).

### Inferences

- "On Ubuntu the console is a way back even with a locked root" holds only if the provider shows the console that is named last on the kernel line. With `console=tty1 console=ttyS0` that is the serial one. Many web consoles show the graphical screen (own knowledge). There you see old text and nothing reacts.
- So the console stays "optional, do not count on it" (Q3: default "no console password" fits). The safe ways back are the rollback timer, the provider's rescue system, and a new installation.
- The other side: whoever has the serial console gets root without a password in this state.

### Gaps

- **Not reached:** 24.04, `rescue.target`, a boot with `systemd.unit=emergency.target`, and a kernel line that ends with `console=tty1` (which should bring the prompt to the graphical console).
- `systemctl poweroff` hung in the emergency shell, and the machine had to be switched off from outside. Reason not found.

## B6. Updates that were interrupted or that hang

### Takeaway

Only part (a) was reached. On both releases an interrupted dpkg run stops the daily updates in silence, exactly as note 03 says. The repair drop-in cures it with the real timer unit under systemd.

### Cited Findings

**Lab-tested, test B6.** A local test archive that calls itself `Ubuntu <codename>-security` offered two small packages. The real units `apt-daily.service` and `apt-daily-upgrade.service` were started by hand with `systemctl start`. dpkg was killed with `kill -9` while it ran a package script.

**(a) Interrupted dpkg, Ubuntu 26.04.1** (apt 3.2.2, unattended-upgrades 2.12)

| | State before | `systemctl start apt-daily-upgrade.service` | State after |
|---|---|---|---|
| without a drop-in | `/var/lib/dpkg/updates` holds 9 files, one package `iF`, one update waiting. `apt-get check`: 100, `dpkg was interrupted, you must manually run 'dpkg --configure -a'` | exit **0**, `Result=success`, after 34 s | nothing changed, no `upgrade-stamp`. `apt-daily.service` does the same: exit 0, no `update-stamp` |
| with `10-repair.conf` | the same | exit 0 | journal: `env[…]: Setting up labdemo (2) ...`. Package `ii`, **the waiting update is installed**, `upgrade-stamp` is new, `updates` is empty, `dpkg --audit` prints nothing |

**(a) Interrupted dpkg, Ubuntu 24.04.5** (apt 2.8.4, unattended-upgrades 2.9.1), 2026-12-23 01:21 to 01:25 UTC: **the same result.**

| | `systemctl start apt-daily-upgrade.service` | State after |
|---|---|---|
| without a drop-in | exit **0**, `success`, 6 s | `iF`, second update still waiting, no stamps. `apt-daily.service`: exit 0, no `update-stamp` |
| with `10-repair.conf` | exit 0, 48 s | `Setting up labdemo (2) ...`, both packages updated, `upgrade-stamp` new, `updates` empty, audit empty |
| again, healthy system | exit 0, 19 s | nothing to do |

The file under test, `/etc/systemd/system/apt-daily-upgrade.service.d/10-repair.conf`:

```ini
[Service]
ExecStartPre=-/usr/bin/env DEBIAN_FRONTEND=noninteractive /usr/bin/dpkg --force-confdef --force-confold --configure -a
```

- `systemd-analyze --recursive-errors=no verify` on 24.04: 0 for this file and for `TimeoutStartSec=1h` in `apt-daily.service.d/` (`TimeoutStartUSec=1h` is active). By default `apt-daily-upgrade.service` has `TimeoutStartUSec=infinity`.

**(b) A time limit on the download, Ubuntu 26.04.1: only a weak result.** With `TimeoutStartSec=60` `apt-daily.service` was ended (`start` 1 after 79 s, `Result=timeout`, unit `failed`), no process was left and the dpkg lock was free. But the journal says `start-pre operation timed out`: the limit hit the step *before* the download, not the hanging download. Why that step took 60 s was not found. So the limit works on the real unit, but the case "silent server" is **not** proven.

### Inferences

- The repair file is a must: without it the server looks healthy (exit 0, no failed unit) and gets no more updates. The only sign is an old or missing file in `/var/lib/apt/periodic/`.
- For "set up once, then forget" this is the most useful of the three files, because a power cut or a forced restart by the provider is enough to cause the damage.
- From the source of apt 2.8.4: 30 s network timeout and three retries. So a silent server should make apt give up by itself after some minutes, and only a server that sends a few bytes now and then hangs it for ever. Not tested.

### Gaps

- **Not reached:** a hanging download with the limit (silent and dripping server), a hung installation with and without the clean-up line in `ExecStopPost=`, and the next run after it. The files `TimeoutStartSec=1h`, `TimeoutStartSec=6h` and the clean-up line keep their old evidence. The claim "three small files make updates heal themselves" is proven for one of three.
- The units were started by hand, not by their timers. The test archive was local.

## B7. Remote commands that the tool depends on

### Takeaway

Never write a file through `sudo install … /dev/stdin <file>` on 26.04: the second run fails. A temporary file plus `mv` works every time. The unit pattern of note 15 for long jobs tells success, failure and timeout apart, and the time limit no longer counts once the job is done.

### Cited Findings

**Lab-tested, test B7**, Ubuntu 26.04.1 (sudo-rs 0.2.13, uutils coreutils 0.10.0), 23:15 to 23:29 UTC.

**Writing a file as root, twice in a row**

| Command (text comes on standard input) | 1st run | 2nd run |
|---|---|---|
| `sudo -n install -m 0600 /dev/stdin /root/t` | 0 | **1**, `install: No such file or directory`, the **old content stays** |
| `sudo -n sh -c 'umask 077; f=$(mktemp /root/.t.XXXXXX) && cat > $f && chmod 0600 $f && mv -f $f /root/t'` | 0 | 0, new content, mode 600, owner root |
| `sudo -n tee /root/t >/dev/null` | 0 | 0 |

**Long jobs**: `sudo -n systemd-run --unit=<name> -p RemainAfterExit=yes -p RuntimeMaxSec=<limit> …`, polled with `systemctl show <name> -p LoadState,ActiveState,SubState,Result,ExecMainStatus --value`

| Job | Poll shows |
|---|---|
| works, 12 s, limit 30 s | `loaded active exited success 0`, and still the same 90 s later: **the limit does not hit a finished job** |
| `exit 3` | `loaded failed failed exit-code 3` |
| `sleep 600`, limit 10 s | `loaded failed failed timeout 15` |
| never started, or cleaned up | `not-found inactive dead success 0`: looks like success, so read `LoadState` first |

- The output is complete in `journalctl -u <name> -o cat --no-pager`.
- Starting the same name again while the finished unit is kept: exit 1, `Unit labj-ok.service was already loaded or has a fragment file.` Clean up with `systemctl stop <name>; systemctl reset-failed <name>`.

**A limit on the server** (26.04): `timeout 3 sudo -n sleep 31`, `sudo -n timeout 3 sleep 32` and `timeout -k 2 3 sudo -n sleep 33` all ended after three seconds with 124, and no `sleep` was left.

### Inferences

- Write files with the `mktemp` and `mv` line only. It also never leaves a half-written file.
- Read `LoadState` before `Result` when you poll a job.

### Gaps

- **What stays on the server when the local `ssh` is killed is still open.** One run found nothing left, but it was never shown that the remote commands had started, and the shared connection in that run was not a shared one. Treat that run as invalid. The evidence of note 15 stands.
- B7 was not run on 24.04.

## For other topics

- **Client config (14):** in the client file the first value wins. A general `Host *` block at the top with `ControlPath none` switched sharing off for every alias, without a message. Check with `ssh -G <alias> | grep -i controlpath`, and write `Host *` last. (lab-tested, by accident)
- **Accounts (01, 05):** with the default cloud-init settings `/root/.ssh/authorized_keys` still holds a line that only prints "log in as ubuntu". Remove root's keys as in 3.17.
- **Firewall (02):** `systemctl is-active ufw` says `active` with the firewall off. Use the kernel's rules as the check.

## Tests that were not reached

B5 on 24.04, with `rescue.target` and through GRUB. B6 (b) hanging download and (c) hung installation, on both releases. B7 part 3 (killed client), and all of B7 on 24.04. B8, B9, B10 completely. B2: the reboot and the fired rollback with only port 2222 on 24.04. B4 with `99-local.cfg` alone through a real boot. The last block (24.04: B3, B1, B2, B6 (a)) was started as one chain at 00:50 UTC, at the time limit, and ended at 01:25 UTC.

