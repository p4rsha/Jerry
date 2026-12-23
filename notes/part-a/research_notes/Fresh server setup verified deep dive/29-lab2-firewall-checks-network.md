# LAB 2, package C: firewall checks and repairs, a firewall file that fails at boot, IPv6, a changed network card (topic 29)

Run on emulated machines from 2026-12-22, 21:05 UTC, into 2026-12-23. Ubuntu 24.04 (standard cloud image) and 26.04 (start disk `r-std-0`). Each result names the release it was seen on. C1 to C5 were run, with the gaps named in each section. **Not reached:** C6, most of C7, C3 (d), C4 on 26.04, and two of the three starred states of C1 on 26.04. The start disks `std-1` were ready too late and were not used.

## Summary for the report

1. **`ufw status` proves nothing.** It said `active` in 11 of the 13 broken states in which it was read, whether the server was open, closed or cut off.
2. **No check from the earlier notes sees everything.** Topic 2's script misses foreign rules and the locked state. Topic 9's lines miss damage inside ufw's own chains. The joined script in section C1 saw every broken state it was run in. Use it for item 4.8.
3. **The repair is the firewall step of the setup**, after emptying the kernel: `/usr/lib/ufw/ufw-init flush-all`, `ufw --force reset`, the rules again, `ufw --force enable`, then the check. One piece of code for setup and repair. Never `ufw reload`, `ufw disable` plus `enable`, or `systemctl restart ufw`: after `iptables -F` each of them closed SSH and cut the server off from the internet. `ufw reload` did the same on 26.04.
4. **Do not trust exit codes.** `ufw --force enable` printed "Firewall is active" and ended with 0 while a rule file could not be loaded.
5. **A broken `before.rules` does not open the server.** After the restart SSH and 443 answered, but the server's own connections were dead: no DNS, no updates, no proxying. Before the restart nothing looks wrong. So never edit that file (F17).
6. **The rollback works for ufw.** It fired for real and port 22 answered again. It should call `ufw-init flush-all` first: `ufw disable` waits while another ufw command runs.
7. **IPv6 works behind ufw.** Between two machines 22 and 443 answered and 8080 stayed silent. Never switch IPv6 off with the `disable_ipv6` file: after a restart it is back on the card, but `::1` is gone.
8. **Never clone the server.** With cloud-init off and another MAC address, 24.04 came up without network.
9. **Extra rules:** `ufw reject out 25/tcp` lasts. The nft table against IP options is gone after a restart, as intended.

**What the author's two statements mean here**

- *The setup must not become a liability.* The check and the repair hold no secret. Somebody who reads the code learns that 22 and 443 are open, which a port scan shows too. The rules are ufw's defaults, so nothing marks the server as made by this tool. Two weak moments can be predicted: the seconds between `flush-all` and `enable`, and the time after a rollback has fired, because then everything stays open until somebody looks. Both matter little while only SSH and the proxy listen. The bigger danger is a repair that locks the owner out. So arm the rollback first.
- *A throwaway box, set up once.* Nothing here needs upkeep. Run the check after the setup and on demand. If the repair does not help, rebuild the server. A program that watches the firewall would be overkill.

## Corrections to round 1

- Round 1 (02-firewall-bruteforce.md, item F10; 00-checklist.md, item 4.8) said: `ufw status verbose` shows that the firewall works | Correct: it said `active` in 11 of 13 broken states. Use the joined script of section C1 | Source: lab-tested, tests C1 and C2
- Round 1 (02-firewall-bruteforce.md, item F13) said: "To recover, run `ufw reload`" | Correct: after `iptables -F` this closes every port, on 24.04 and on 26.04. Run the repair procedure of section C1 | Source: lab-tested, test C1

**Corrections to round 2**

- Round 2 (02-firewall-and-brute-force.md:220) said: `ufw reload` "repairs everything" | Correct: only when ufw's chains are gone (`nft flush ruleset`). When they are empty it locks the server. A foreign rule survives it | Source: lab-tested, test C1
- Round 2 (02-firewall-and-brute-force.md:102) said: use `ufw reload` only to repair, then check | Correct: do not use it to repair either | Source: lab-tested, test C1
- Round 2 (02-firewall-and-brute-force.md:249) said: the check prints `OK` when the setup is as intended | Correct: it also prints `OK` in the locked state and with a foreign rule in `INPUT` or in `ufw-before-input` | Source: lab-tested, test C1
- Round 2 (02-firewall-and-brute-force.md:787) said: the rollback for ufw never fired | Correct: now it has, and it opened a locked server | Source: lab-tested, test C1
- Round 2 (09-monitoring-alerts-backups.md:293) said: these lines are the firewall check | Correct: they stay the same when `ufw-before-input` is empty, half-loaded or has a foreign rule, and when a rule has no port. The joined script includes them and adds the missing parts | Source: lab-tested, tests C1 and C2
- Round 2 (09-monitoring-alerts-backups.md:381, 25-contradictions-and-live-test-plan.md:129) said: `flush-all`, then `ufw --force enable` repairs | Correct for damage in the kernel. Not for damage in ufw's files: a wrong port stays open, and with a bad `before.rules` the command ends with 0 and the server stays cut off. The procedure with `ufw --force reset` repairs both | Source: lab-tested, tests C1 and C2
- Round 2 (20-systemd-reference.md:1228) said: "Firewall fails open" | Correct: it fails closed. Policy `DROP`, only the opened ports answer, the server's own connections are dead | Source: lab-tested, test C2
- Round 2 (19-debian-ground-truth.md:752) said: the check is `iptables -S ufw-user-input`, the repair is `ufw reload` | Correct: both are not enough, see above | Source: lab-tested, test C1
- Round 2 (22-lab-rehearsal-ubuntu-2404.md:117, 23-lab-rehearsal-ubuntu-2604.md:87) said: check the firewall with `ufw status` | Correct: both files are right that the unit state is no check, but `ufw status` is none either | Source: lab-tested, test C1
- Round 2 (25-contradictions-and-live-test-plan.md:599) said: topic 9's lines change in every state | Correct: not in four of them | Source: lab-tested, tests C1 and C2

- Round 2 (25-contradictions-and-live-test-plan.md:617) said: a refused connection to `192.0.2.1` port 25 shows the rule | Correct: in the lab, port 26 was refused too. Read the rule in the kernel | Source: lab-tested, test C5
- Round 2 (07-network-dns-ipv6.md:19) said: the `disable_ipv6` file does not last | Correct, now seen on 26.04. New: it does last for `lo`, so `::1` is missing after the restart | Source: lab-tested, test C3
- Round 2 (05-cloud-init.md:282) said: a copy may come up without network (inference) | Correct, now seen on 24.04 | Source: lab-tested, test C4

## Checklist rows

4.8 | Firewall on, checked in the kernel | must | once | script | the joined script of section C1 | lab-tested | Checks the whole `INPUT` chain, ufw's basic rules, the open ports and the files for the next boot. 24.04 and 26.04.

NEW | Firewall check on demand | must | ongoing | script | the same script | lab-tested | Replaces the lines 09:293-296 and the script 02:251-266.

NEW | Repair of the firewall | rec | ongoing | script | `ufw-init flush-all`, then the firewall step of the setup again, then the check | lab-tested on 24.04 | Rollback armed before. Never `ufw reload`, `ufw disable` plus `enable`, or `systemctl restart ufw`.

4.11 | Keep ufw's ICMP and ICMPv6 rules: never edit `before.rules` or `before6.rules` | must | once | built-in | nothing | lab-tested | A file that cannot be loaded cuts the server off at the next boot. Nothing warns before (F17).

3.8 | Rollback for the firewall step | must | once | script | script: `ufw-init flush-all`, `ufw disable`, `ufw-init flush-all` | lab-tested on 24.04 without the first line | It fired and opened a locked server.

4.21 | Outgoing port 25 closed | rec | once | built-in | command: `ufw reject out 25/tcp` | lab-tested on 26.04 | Survives reload and restart. Check with `iptables -S ufw-user-output`, not with a connection.

NEW | TCP packets with IP options dropped until the first restart | opt | once | script | temporary nftables table | lab-tested on 26.04 | Works, survives `ufw reload`, gone after the restart.

6.8 | IPv6: keep what the provider delivers | must | once | script | nothing | lab-tested | `disable_ipv6` in a file leaves a half state after a restart.

NEW | Do not clone the finished server, run the setup again | rec | once | human | nothing | lab-tested on 24.04 | With cloud-init off, a copy with another network card has no network.
## C1. Which check sees every broken firewall, and which repair works?

### Takeaway

None of the checks in the earlier notes sees every state. Note 02's script and note 09's lines each say "fine" in states in which the server is open, closed or cut off. The joined script below saw every broken state it was run in. Damage in the kernel alone is healed by `ufw-init flush-all` and `ufw --force enable`. Damage in ufw's own files needs the whole firewall step of the setup, started from an emptied kernel: `ufw-init flush-all`, `ufw --force reset`, the rules, `ufw --force enable`.

### How it was tested

- **24.04:** untouched standard image of December 2026 (the start disks were not ready), kernel 6.8.0-155, ufw 0.36.2-6, iptables 1.8.10. **26.04:** start disk `r-std-0` (first boot done, nothing upgraded), kernel 7.0.0-48, ufw 0.36.2-9build1, iptables 1.8.11. One processor and 1 GB each.
- ufw was set up as the tool would do it: `default deny incoming`, `default allow outgoing`, `allow 22/tcp`, `allow 443/tcp`, `--force enable`.
- Commands went into the guest over a second channel (a virtio port), so a closed firewall did not stop the test.
- "Outside, IPv4": from the host through QEMU's port forwards. For the rows marked `ns`: from a second network namespace in the guest, with its own card. "Outside, IPv6": always from that namespace. A port counts as open only when the service behind it answers with text. Port 8080 has a listener that nobody opened on purpose.
- "Own": can the server open a TCP connection to the outside, and to its own 127.0.0.1?
- Bold = the check or the server is wrong in a way that hurts.

### Cited Findings

**Checks, 24.04** (lab-tested, test C1, 2026-12-22, 21:22 to 23:06 UTC)

| State | Command | Note 02's script | Note 09's lines | `ufw status` | Joined script | 22 / 443 / 8080 over IPv4 | Own |
|---|---|---|---|---|---|---|---|
| healthy | | OK | same | active | OK | open / open / silent | works |
| switched off | `ufw disable` | differs | differs | inactive | differs | open / open / **open** | works |
| policy changed | `iptables -P INPUT ACCEPT` | differs | differs | **active** | differs | open / open / **open** | works |
| open ports emptied | `iptables -F ufw-user-input` | differs | differs | **active** | differs | **silent / silent** / silent | works |
| one port too many | `ufw allow 8080/tcp` | differs | differs | lists 8080 | differs | open / open / **open** | works |
| `limit` instead of `allow` | `ufw limit 22/tcp` | differs | differs | `LIMIT` | differs | open / open / silent | works |
| all rules gone | `nft flush ruleset` | differs | differs | inactive | differs | open / open / **open** | works |
| flushed | `iptables -P INPUT ACCEPT; iptables -F` | differs | differs | **active** | differs | open / open / **open** | works |
| flushed, then `ufw reload` | | **OK** | differs | **active** | differs | **silent / silent** / silent | **dead**, 127.0.0.1 too |
| foreign rule first | `iptables -I INPUT 1 -p tcp --dport 8080 -j ACCEPT` | **OK** | differs | **active**, not shown | differs | open / open / **open** | works |
| foreign rule last | `iptables -A INPUT -p tcp --dport 8080 -j ACCEPT` (`ns`) | **OK** | differs | **active**, not shown | differs | open / open / **open** | works |
| foreign rule inside ufw's chain | `iptables -I ufw-before-input 1 -p tcp --dport 8080 -j ACCEPT` (`ns`) | **OK** | **same** | **active**, not shown | differs | open / open / **open** | not run |
| ufw's basic rules emptied | `iptables -F ufw-before-input` (`ns`) | differs | **same** | **active** | differs | **silent / silent** / silent | not run |
| a rule without a port | kernel rule of `ufw allow from any`: `iptables -A ufw-user-input -j ACCEPT` (`ns`) | differs | **same** | not run | differs | not finished | not run |
| half-loaded after a boot (test C2) | bad line in `before.rules` | differs | **same** | **active** | differs | open / open / silent | **dead** |

- `ufw status` said `active` in 11 of the 13 broken states in which it was read. It is `inactive` only when ufw's chains are gone.
- Note 09's lines are blind in four states: they read `INPUT` and the ports in `ufw-user-input`, but not `ufw-before-input`, and they skip rules without `--dport`.
- Note 02's script is blind in four states: it does not look at the rest of `INPUT`.

**26.04** (lab-tested, 22 December, 23:43 to 00:01 UTC). Only the flushed state and its repairs were completed: flushed, `ufw status` `active`, 8080 open. After `ufw reload`: note 02's script `OK`, note 09's lines and the joined script differ, 22 and 443 silent, own connections dead. After `flush-all` and `enable`: healed, joined script `OK`. The same as on 24.04.

**Repairs, 24.04** (lab-tested, test C1; rollback armed before each one)

| State before | Repair | Result | Port 22 |
|---|---|---|---|
| flushed (`iptables -P INPUT ACCEPT; iptables -F`) | `ufw reload` | policy `DROP`, chains filled, **no jump from `INPUT`** | **closed** |
| flushed | `ufw disable; ufw --force enable` | the same | **closed** |
| flushed | `systemctl restart ufw` | the same | **closed** |
| flushed | `ufw --force enable` | nothing happens. ufw prints "Firewall is active and enabled on system startup", exit 0. Server still open | open |
| the locked state after each of these | `/usr/lib/ufw/ufw-init flush-all && ufw --force enable` | healed | open again |
| off, policy changed, ports emptied, flushed, foreign rule | `/usr/lib/ufw/ufw-init flush-all && ufw --force enable` | healed | open |
| `nft flush ruleset` | `ufw reload` | healed | open |
| foreign rule first | `ufw reload` | the foreign rule stays, 8080 stays open | open |
| one port too many | `ufw-init flush-all && ufw --force enable` | not healed: the wrong rule is in ufw's own file | open |
| one port too many, `limit` instead of `allow`, bad line in `before.rules` | full procedure below | healed | open |

- In the locked state the open SSH session freezes too. It went on by itself after the repair (gaps of 108 and 109 s in a session that ran all the time). In all other states and repairs it did not even pause.
- "Healed" means more than an `OK`: the complete text of `iptables -S` and `ip6tables -S` was the same as after a first start, line by line.
- `ufw-init flush-all` leaves three empty tables behind (`ip nat`, `ip mangle`, `ip6 mangle`). Harmless, gone after a reboot. A check that lists nft tables must allow for them.
- Times on the emulated, overloaded machine: `flush-all` 6 s, `enable` 17 to 27 s, the full procedure 75 s, `ufw reload` 48 to 76 s. A real server needs a few seconds.

**The rollback, fired for real** (lab-tested, 24.04, 23 December, 00:04 to 00:32 UTC). Script: `ufw disable`, then `/usr/lib/ufw/ufw-init flush-all`. Armed with `systemd-run --on-boot=<uptime plus N> --timer-property=AccuracySec=1s`. Then the lockout was made on purpose: flush, `ufw reload`.

- The timer fired at its time. Port 22 answered again, `ENABLED=no`, everything open. So `ufw disable` does open the locked state.
- But the script had to wait. ufw commands take turns through a lock file (`/run/ufw.lock`). On the starved lab machine the `ufw reload` was still running when the timer fired, and `ufw disable` stood still until the reload had ended. On a real server that is a second or two. Still, a rollback should not depend on it: call `ufw-init flush-all` first, it takes no lock, then `ufw disable`, then `flush-all` once more.
**The joined check** (lab-tested on 24.04 and 26.04). It does not look at outgoing rules or at tables made with `nft`. Read-only, needs root, about 60 short processes. Run it with `ssh <alias> 'sudo -n sh -s' < fwcheck.sh`. The list in `open` is what the tool opened, sorted.

```sh
#!/bin/sh
# Read-only check of ufw against the kernel. Needs root. Prints OK, or one line for each difference.
# Exit: 0 as set up, 1 different, 2 could not check
export LC_ALL=C PATH=/usr/sbin:/usr/bin:/sbin:/bin
open='tcp/22 ACCEPT
tcp/443 ACCEPT'                                            # <- filled in by the tool, sorted
bad=0; say() { echo "DIFFERENT: $*"; bad=1; }
one() { printf '%s' "${1:-none}" | tr '\n' ';'; }
ports() { sed -n 's/^-A ufw6\{0,1\}-user-input -p \([a-z]*\) .*--dport \([0-9:]*\) -j \(.*\)$/\1\/\2 \3/p;t;s/^-A ufw6\{0,1\}-user-input /other: /p' | sort; }
[ "$(id -u)" = 0 ] && iptables -S INPUT >/dev/null 2>&1 && [ -r /etc/ufw/user.rules ] || { echo 'UNKNOWN: needs root, iptables and ufw'; exit 2; }
grep -qx 'ENABLED=yes' /etc/ufw/ufw.conf || say 'next boot: ENABLED is not yes'
grep -qx 'IPV6=yes' /etc/default/ufw || say 'next boot: IPV6 is not yes'
for v in '' 6; do
  i=ip${v}tables; c=ufw$v
  [ -z "$v" ] || [ -e /proc/sys/net/ipv6 ] || continue     # kernel without IPv6
  # 1 the whole INPUT chain: policy DROP, then ufw's six jumps in their order, nothing else
  want=$(echo '-P INPUT DROP'; for j in before-logging-input before-input after-input after-logging-input reject-input track-input; do echo "-A INPUT -j $c-$j"; done)
  have=$($i -S INPUT 2>/dev/null); [ "$have" = "$want" ] || say "$i INPUT: $(one "$have")"
  # 2 ufw's basic rules: as many as in the file, and the last one leads to the open ports
  have=$($i -S $c-before-input 2>/dev/null | grep '^-A'); k=$(printf '%s' "$have" | grep -c '')
  n=$(($(grep -c "^-A $c-before-input " /etc/ufw/before$v.rules) + 1)); [ "$k" = "$n" ] || say "$i $c-before-input: $k rules instead of $n"
  case $have in *"RELATED,ESTABLISHED -j ACCEPT"*) ;; *) say "$i: answers to the server's own connections are dropped" ;; esac
  case $have in *"-j $c-user-input") ;; *) say "$i: no way to the open ports" ;; esac
  # 3 the open ports, now and at the next boot
  have=$($i -S $c-user-input 2>/dev/null | ports); [ "$have" = "$open" ] || say "$i open ports: $(one "$have")"
  have=$(ports < /etc/ufw/user$v.rules); [ "$have" = "$open" ] || say "next boot: user$v.rules has $(one "$have")"
  # 4 the files can be loaded at the next boot (-t parses only, nothing changes)
  for f in before after user; do
    [ -s /etc/ufw/$f$v.rules ] && $i-restore -n -t < /etc/ufw/$f$v.rules >/dev/null 2>&1 || say "next boot: $f$v.rules cannot be loaded"
  done
done
[ $bad = 0 ] && echo OK
exit $bad
```

**A stricter form of the same check** (lab-tested). The complete text of the rules after a first start is the same on 24.04 and 26.04, byte for byte, with the four `ufw` commands above. So one hash is enough for "nothing was changed":

```
# { iptables -S; ip6tables -S; nft list tables; } | sha256sum
c4587f83ec304266d6af04152cdef1ea8d8ae4cd97713f9e20355bf8d2ec565a
```

It says only "same" or "not the same", and every extra rule changes the value (port 25, another port). The script above also says what is wrong. Suggestion: the tool stores the hash of this server right after the setup, and runs the long script when the hash differs. The value holds nothing secret and can only be read with root rights on the server.

**The repair procedure** (lab-tested, 24.04, both address families). It is the firewall step of the setup, with one line in front:

```sh
/usr/lib/ufw/ufw-init flush-all                  # opens everything for some seconds, SSH sessions go on
sed -i 's/^IPV6=.*/IPV6=yes/' /etc/default/ufw   # "ufw reset" does not touch this file
ufw --force reset                                # the package's own rule files again, ufw off
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp                                 # the SSH port of this server
ufw allow 443/tcp
ufw --force enable                               # never trust its exit status, run the check
rm -f /etc/ufw/*.rules.20*                       # copies left by "reset"
```

Then the check, then a new SSH login from outside while the old session stays open. Arm the rollback before the first line.

- When only the kernel's rules are damaged (off, flushed, policy, foreign rule), the first and the last `ufw` line are enough: `/usr/lib/ufw/ufw-init flush-all && ufw --force enable`.
- The tool needs only the long form. It repaired damage in the files too, and it is the same code as the setup.
- `ufw-init flush-all` removes every iptables rule of the server, also those of Docker, and sets all policies to `ACCEPT` (read in `ufw-init-functions`, `flush_builtins`). On a server that runs only the proxy there are none. It does not touch tables that were made with `nft`, such as those of fail2ban or your own.

**The rollback script** for changes at the firewall:

```sh
#!/bin/sh
/usr/lib/ufw/ufw-init flush-all     # opens the server now, waits for no lock
ufw disable                         # stays open after a restart, may wait for another ufw command
/usr/lib/ufw/ufw-init flush-all     # in case that other command closed it again
```

Lab-tested on 24.04 without the first line. The order with the first line is my conclusion from the waiting time above and from the source (`/usr/sbin/ufw` takes the lock, `ufw-init` does not). It was not run in this order.

**Predictions of the plan** (`25-contradictions-and-live-test-plan.md:599`)

| Prediction | Result |
|---|---|
| Topic 9's lines change in every state | wrong: four blind states |
| Topic 2's script says `OK` after `iptables -F` | wrong directly after the flush, right after the failed repair with `ufw reload` |
| Topic 2's script says `OK` with a foreign rule | right |
| `ufw reload`, and `disable` plus `enable`, close port 22 | right. `systemctl restart ufw` does it too |
| `flush-all` plus `enable` heals | right for damage in the kernel, wrong for damage in ufw's files |
| After `nft flush ruleset` a plain `ufw reload` heals | right |

### Inferences

- **R7 is settled:** `ufw status` is no check, `ufw reload` is no repair. New: topic 9's lines alone are no complete check either. Use the joined script.
- Why the repairs fail: ufw adds its six jumps to `INPUT` only when it creates its chains. After `iptables -F` the chains still exist, only empty. ufw fills them, sets the policy to `DROP`, and nothing leads from `INPUT` to them (read in `ufw-init-functions` of 0.36.2, the same file on both releases).
- The dangerous moment is not the accident but the repair. After `iptables -F` with policy `ACCEPT` the server is open and works. The usual advice "run `ufw reload`" then locks the owner out. Without a rollback only the provider's console or a hard restart is left.
- For a throwaway proxy the open state is not a disaster, as long as only SSH and the proxy listen. The check is still worth its 40 lines, because the same script tells whether the repair is needed at all.
- The tool should not call `ufw reload`, `ufw disable` or `systemctl restart ufw` anywhere except in the rollback.

### Gaps

- On 26.04 the starred states `nft flush ruleset` and "foreign rule" were not completed: the output was lost once, and the repeat was stopped because the time was over. The rule files and scripts of ufw are identical on both releases, so the same result is likely.
- Not run: `iptables -F; iptables -X`; `iptables -F` with the policy left at `DROP` (own knowledge: closes the server at once); a foreign nftables table that accepts or drops (a table that drops is not visible for the joined script, only for a login from outside; `nft list tables` shows it); `IPV6=no` in `/etc/default/ufw`; `systemctl stop ufw`; a `ufw reload` with a bad line in a file.
- The full procedure was run from three damaged states (one port too many, `limit`, bad `before.rules`), not from the locked state. The short form was run from the locked state, and it is the same first and last command.
- Found in the source, not tested: ufw writes `user.rules` without forcing it to the disk. If the provider cuts the power seconds after the last `ufw allow`, the file can be empty, and the next boot would close every port. A `sync` at the end of the setup costs nothing.

## C2. What does a firewall file do that cannot be loaded at boot?

### Takeaway

The server is not open. It is half dead: SSH and 443 answer, but the server gets no answers to its own connections, so updates, DNS and the proxy stop. `ufw status` says `active`. The rule "never edit `before.rules`" stands (F17).

### How it was tested

`-A ufw-before-input -m nosuchmatch -j ACCEPT` was added after `# End required lines` in `/etc/ufw/before.rules`. Then the server was restarted.

### Cited Findings

**Before the restart nothing looks wrong** (lab-tested, 24.04, 22:06 UTC). Note 02's script prints `OK`, `ufw status` says `active`. The rules in the kernel are still the good ones. A test load finds the fault and changes nothing:

```
# iptables-restore -n -t < /etc/ufw/before.rules; echo $?
iptables-restore v1.8.10 (nf_tables): Couldn't load match `nosuchmatch':No such file or directory
Error occurred at line: 18
2
```

**After the restart** (lab-tested, 24.04, 22:14 UTC):

| What | Result |
|---|---|
| `systemctl status ufw` | `failed`, exit 1. The journal names the line: `Couldn't load match`, `Error occurred at line: 18`, `Problem running '/etc/ufw/before.rules'` |
| `systemctl is-system-running` | `degraded` |
| IPv4 rules | policy `DROP`, six jumps, 22 and 443 allowed. `ufw-before-input` holds 1 rule instead of 13: only the jump to the open ports |
| IPv6 rules | complete, `before6.rules` is a file of its own |
| From outside | 22 and 443 answer, over IPv4 and IPv6. 8080 stays silent |
| The server's own connections | dead over IPv4: TCP to the outside and to 127.0.0.1, ping, a DNS question (gives up after 61 s). So no `apt`, no proxying |
| `ufw status` | `active`, all rules listed |
| Note 09's lines | the same as healthy |
| Note 02's script | `NOT OK: iptables: answers to own connections not accepted` |
| Joined script | the same, plus the number of rules and `next boot: before.rules cannot be loaded` |

**Repairs with the bad line still in the file** (24.04):

| Repair | Result |
|---|---|
| `ufw-init flush-all && ufw --force enable` | Not healed. ufw prints "Firewall is active and enabled on system startup" and ends with **status 0**, although the load failed |
| full procedure of section C1 | Healed. `ufw --force reset` puts the package's own file back |

The exit status is no accident. In ufw's `set_enabled()` an error of the start is reported only when `ENABLED` changes from `no` to `yes` (read in `frontend.py`, ufw 0.36.2). So never trust `ufw --force enable; echo $?`. Look at the kernel.

**26.04 behaves the same** (lab-tested, 23 December, restart 00:53 to 01:05 UTC, emulated). Same line, same place. Before the restart: note 02's script `OK`, `ufw status` `active`, the joined script reports `next boot: before.rules cannot be loaded`. After it: `ufw.service` `failed`, system `degraded`, policy `DROP`, 1 rule in `ufw-before-input`, 22 and 443 answer over IPv4 and IPv6, 8080 silent, own TCP connections dead (outside and 127.0.0.1), `ufw status` `active`, note 09's lines the same as healthy. `apt-get update` itself was not run on either release. DNS and ping were only tried on 24.04.

**Predictions of the plan:** topic 2 (02:228) was right in every point. Topic 20 (20:1228) was right about SSH, `failed` and the incomplete rules, but its heading "fails open" is wrong.

### Inferences

- "Never edit `before.rules`" is confirmed (F17). The fault stays hidden until the next restart, and the automatic update restarts the server at night.
- The joined script is the only one of the checks that warns before that restart.

## C3. IPv6 between two machines

### Takeaway

The setup worked. ufw's IPv6 half does what it should. `disable_ipv6` in a sysctl file switches IPv6 off at once, and after a restart it is back on the network cards, as note 07 says.

### How it was tested

R: 26.04, router, systemd-networkd with `IPv6SendRA=yes`, prefix `2001:db8:25::/64`, `RouterLifetimeSec=120`. S: 24.04, a second card with netplan `accept-ra: true`. The cards were joined with `-netdev socket`. ufw was on in both, with 22 and 443 open.

### Cited Findings

- **(a) Ports** (lab-tested, 23 December, 00:50 UTC). S got its address and a default route from R's router messages with ufw on. From R to S: ping yes, 22 and 443 open, 8080 and 8081 silent. From S to R: ping yes, 443 open, 8080 silent, and **22 gave no answer within 15 s**. The rules of R were healthy, and its port 22 answered over IPv6 from its second namespace in other runs. The likely cause is the starved machine, but this one reading was not repeated.
- **IPv6 check lines** (S, 24.04): note 09's lines and the joined script were right (`ip6tables_open=tcp/22 ACCEPT;tcp/443 ACCEPT`, `OK`).
- **(b) `net.ipv6.conf.all.disable_ipv6 = 1` in `/etc/sysctl.d/`** (26.04). After `sysctl --system`: no IPv6 address and no route left. After the restart: `all=1`, `default=1`, but the card has `disable_ipv6=0`, its addresses and its default route again. **`lo` stays at 1, so `::1` is missing.** The file leaves a half state: IPv6 to the internet is on, IPv6 to the server itself is off.
- **(c) Router messages with ufw on** (S, 24.04). The default route of the provider card had 1278 s left, and a minute later 1744 s: a new message had come through ufw. R's route was renewed too (107, then 115 s). It ran out later because R had lost its own IPv6 in test (b), not because of ufw.

### Inferences

- The IPv6 half of R7 is confirmed: check `ip6tables` in the same way as `iptables`.
- Never switch IPv6 off with this sysctl (6.8, F40). A tool that reads `net.ipv6.conf.all.disable_ipv6` to learn whether IPv6 is off gets a wrong answer. Read `ip -6 addr show scope global`.

### Gaps

- Not reached: (d) the forged redirect and `PerSourceNetBlockSize 32:64`. A DHCPv6 renewal was not tested. (c) covers minutes, not a day.

## C4. A copy of the server gets another network card

### Takeaway

On 24.04 with cloud-init switched off, a copy with another MAC address has no network. Only the provider's console is left. Never clone the server, run the setup again.

### Cited Findings

Lab-tested, 24.04, 23 December, 00:58 to 01:20 UTC. The machine was stopped and started with `mac=52:54:00:aa:bb:cc`, with `/etc/cloud/cloud-init.disabled` in place.

- `/etc/netplan/50-cloud-init.yaml` names the old card: `match: macaddress: "52:54:00:12:34:56"`.
- `networkctl`: the new card is `off` and `unmanaged`. No IPv4 address, no default route.
- `systemctl is-system-running` says `running` and `ssh.socket` is `active`. From inside, nothing looks wrong except the missing address.
- The rules of the firewall were complete after this boot, the joined script printed `OK`. So a normal restart brings all rules back from ufw's files.

**A disturbance:** this boot first stopped in emergency mode, because the overloaded host let the 90-second limit for `/boot` run out. The boot was then continued with Control-D, and the network state above was the same before and after. The probe of port 22 from outside (silent) was made during emergency mode, so it proves nothing by itself. The missing address does.

### Inferences

- A provider that restores a snapshot on a new server usually gives it a new card address. The checks before a snapshot are not worth building: a throwaway box is set up again.
- Before such a copy, `rm /etc/cloud/cloud-init.disabled` should let cloud-init write a new network file (own knowledge, not tested).

### Gaps

- Not run: 26.04, and the counter-test without the marker file. It was a copy in the sense of "same disk, other card", not a provider's snapshot.

## C5. The two extra rules

### Takeaway

Both survive `ufw reload`. After a restart only the ufw rule is there. The prediction was right.

### Cited Findings

Lab-tested on 26.04, 23 December, 00:30 to 00:47 UTC (before the restart).

| | After setting | After `ufw reload` |
|---|---|---|
| `ufw reject out 25/tcp` | `--dport 25 -j REJECT --reject-with tcp-reset` in the kernel, IPv4 and IPv6 | the same |
| table `ip noopts` from 02:813 | listed. A connection to 443 with IP options gets no answer, a plain one works | the same |

- **The connection test of the plan proves nothing here.** `timeout 5 bash -c '</dev/tcp/192.0.2.1/25'` was refused, but port 26, which no rule blocks, was refused as well: the lab network answers that way. Check the rule in the kernel: `iptables -S ufw-user-output | grep -- '--dport 25 '` and the same with `ip6tables`/`ufw6-user-output`.
- **After a restart** (01:13 UTC, after ufw was repaired from test C2 with `flush-all` and `enable`): the port 25 rule is there for IPv4 and IPv6. `nft list table ip noopts` ends with `No such file or directory`, and a connection with IP options is answered again. Because of the bad file of C2, the port 25 rule was read after that repair, not directly after the boot.
- With both rules in place, note 02's script and the joined script still print `OK`. Neither looks at outgoing rules.

## C6. fail2ban, in case it is offered

**Not reached.** Nothing was tested. The packages for both releases were downloaded with their parts, but no ban was made. Still open: does a ban do anything without `nftables` (S2), does an open session survive with topic 2's `ct state new` line (02:843), does the filter of 1.1.0 see the lines of OpenSSH 10.2 (21:269). For the setup tool this decides nothing as long as fail2ban is not offered.

## C7. Small ones

### Takeaway

Only the vsock question was looked at, and only half of it could be answered here.

### Cited Findings

- **26.04 without a vsock card: no vsock listener** (lab-tested, `r-std-0`, 22 December). `systemctl list-sockets` shows two sockets of sshd: `ssh.socket` on port 22 and `sshd-unix-local.socket` on `/run/ssh-unix-local/socket`. The second one is a file on the server itself, nobody can reach it from outside. The machine had no `/dev/vsock` card, as on the lab host.
- **With a vsock card: not testable here.** The host has no `/dev/vhost-vsock`, so QEMU cannot give the guest such a card.

### Gaps

- `systemctl list-sockets | grep vsock` on a real server of each provider. A vsock listener could only be reached from the provider's host, not from the internet (own knowledge), so for this box it changes nothing.
- Not reached: `sudo` without a name server (04:323), `PerSourceMaxStartups 5` with the real service (02:563-570).

## For the next lab round, and for the reader of these results

- **The host was overloaded:** up to ten machines on four cores. My machines got between 15 and 65 % of one core. All times in this file are far above those of a real server. Use them only to compare steps with each other.
- `nice` has no effect between daemonized QEMU machines on this host, because each one is its own scheduler group (found by tester F). `echo 5 > /proc/<pid of the machine>/autogroup` works. I set that value from 21:56 UTC on. For the boots of 26.04 and its priority 1 tests I took it back (0 or 2), because 26.04 did not finish its boot otherwise: with 19 % of a core, udevd, resolved, journald and `netplan-configure` ran into systemd's 90-second limits.
- A forwarded port of QEMU always accepts the TCP connection, also when the guest drops the packet. Only an answer with text proves that a port is open.
- A command channel over a virtio port (`-device virtserialport`, a small loop in the guest) made the lockout tests simple. It works with every rule set, and a command that is sent to it can only run in the guest.
- Lab-only changes in my guests: that channel, two listeners on 443 and 8080, fewer services at boot (snapd, multipathd, udisks2, fwupd, apt timers and others masked), longer systemd time limits on 26.04. None of them touches ufw, the network files or sshd.

## Where the evidence is

On the lab host, in `/home/user/lab/25/C/`: `out/` holds the raw logs (`c1-*.txt`, `batch*.txt`, `c2-*.txt`, `c3*.txt`, `c5-r0.txt`, `rollback-n0.txt`, `witness-n0.txt`), `g/` the scripts that ran in the guests (`state.sh`, `repair.sh`, `fwcheck2.sh`, `check02.sh`, `lines09.sh`), `bin/` the scripts of the host.
