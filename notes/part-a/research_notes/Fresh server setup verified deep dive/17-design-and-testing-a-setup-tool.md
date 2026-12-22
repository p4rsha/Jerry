# Designing and testing a server-setup tool (topic 17)

Research date: 2026-12-22. Labels: **verified** (read in the linked source, or in the file named), **lab-tested** (tested for this file, or in the topic notes named next to it), **own knowledge** (not checked), **inference** (a conclusion of mine). Times from the lab notes come from emulated machines without KVM. Real servers are faster.

This file gives options and trade-offs. It is not a design for Jerry. How to run a command over SSH, exit code 255, file transfer and reboots are in the topic 15 notes. Client settings are in the topic 14 notes. What an attacker gains from reading the source is in the topic 24 notes.

## Summary for the report

**Statement 1, "the setup must not become a liability", means here:**

- Secrets are generated for each server and have no default. What strangers can see looks like the stock distribution: port 22, stock algorithms.
- The order keeps weak moments short: access, firewall, then the long upgrade. Round 1 had the upgrade first.
- A leftover check at the start and end of every run proves that no timer, temporary rule or open login is left.

**Statement 2, "throwaway box, fire once and forget", means here:**

- The core is about 50 of 151 items: what closes a way in that is attacked at scale, or keeps the box from decaying, with nobody watching.
- The report says what is *not* covered (Xray never updates itself, nobody is alerted) and names a date to delete the server.
- For a few items "delete and order again" is an honest way back. The steps for sshd and the firewall still get a rollback timer.

**How to build it:**

- **Steps of three parts:** check, apply, verify. An Ansible module or pyinfra operation is the same inside. One server needs no dependency graph.
- **Read the server on every run.** Keep only your decisions in a file. Marks go stale: cloud-init uses marks, and a new instance ID made it undo the lockdown (lab-tested, topic 22 notes).
- **The re-run trap:** a run stops after "file written", before "reload". The next run sees the file, says "done" and never reloads. Check the running state too.
- **Lockout safety:** refuse without a proven key login; add before you remove; validate; arm a rollback *on the server*; cancel it only after a fresh login. Do not use `iptables-apply` or `netplan try` for this: when the terminal goes away, the first keeps the new rules and the second dies without a revert (lab-tested here).
- **Verify in four places:** the file, the running system, the effect from outside, and again after a reboot. The labs found a lie in each.
- **Repeat** only network errors and waiting, never a failed check or a refused login.
- **Build the read-only audit first.** It is harmless, and it is the acceptance test for all later steps.

**How to test it:**

- Fake runner for logic; real validators and a second run in containers; virtual machines from the official cloud images for boot, firewall and lockouts.
- Multipass 1.17 runs Ubuntu 24.04, 26.04 and Debian 13 on Windows (also Home), macOS and Linux. QEMU adds a console and a new instance ID.
- KVM is offered in WSL 2 on Windows 11, and on GitHub's Linux runners without official support (read, not tried).
- Avoid Vagrant: its public box registry closes on 2026-12-31. pytest-testinfra is "not actively maintained". The dev-sec SSH baseline ignores drop-in files and fails a correct server.
- Run twice, stop after every step, cut the network, reboot in between, boot with a new instance ID, and trigger every guard on purpose.

## Corrections to round 1

- Round 1 (00-checklist.md, introduction and phases 2 and 3) said: "The list is in the order the steps would run", with packages and the first full upgrade (phase 2) before the SSH lockdown (phase 3) | Correct: do the lockdown and the firewall first. Until 3.9 is done, root password login is open. The first upgrade is by far the longest step (722 s, plus 226 s for `apt-get update`), the access steps together took about 35 s. Phase 3 needs nothing from phase 2 except `sudo` on images that lack it. The advice in 2.1 to reboot only after phase 3 stays right | Source: times lab-tested (topic 22 notes, 9d); the order is an inference and agrees with the topic 1 and topic 24 notes
- Round 1 (00-checklist.md, "Notes for Jerry's code"; 07-baselines-tools.md, A9, points 2 and 6) said: run every step as check, apply, verify, and restart services only when something changed | Correct, with one gap: when a run stops after the file was written and before the service was reloaded, the next run sees the right file, reports "no change" and never reloads. Ansible documents the same effect for its handlers. The check must also look at the running state | Source: [Ansible, handlers and failure](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/playbook_guide/playbooks_error_handling.rst)
- Round 1 (07-baselines-tools.md, A9, point 2) said: a check is a "read-only command, exit 0 = already compliant" | Correct: two answers are not enough. A check needs at least "done", "not done", "not applicable" and "could not tell". A lost connection, a refused `sudo` or a missing command also give a non-zero exit code, and must not start a change | Source: inference from the exit codes in the topic 15 notes, sections 5 and 12
- Round 1 (07-baselines-tools.md, A3 and "Optional external audits") said: the dev-sec `ssh-baseline`, run with Cinc Auditor, is "a good optional external check" | Correct for `linux-baseline` with care. `ssh-baseline` 2.8.1 (August 2024) reads only `/etc/ssh/sshd_config`: InSpec's `sshd_config` resource does not follow `Include`. It does not see `00-hardening.conf`. It also expects exact algorithm lists that contain `diffie-hellman-group-exchange-sha256` and no ML-KEM. So it reports failures on a correct server | Source: `controls/sshd_spec.rb`, `libraries/ssh_crypto.rb` in [dev-sec/ssh-baseline](https://github.com/dev-sec/ssh-baseline); [`ssh_config.rb`](https://github.com/inspec/inspec/blob/main/lib/inspec/resources/ssh_config.rb) in InSpec
- Round 1 (00-checklist.md, item 3.8; 02-firewall-bruteforce.md, F2) said: clean up with `systemctl stop` and `systemctl reset-failed` before each arming | Still correct. Addition: `systemd-run --collect` unloads the unit "even if it failed", so a failed rollback should not block the next arming | Source: [systemd-run(1)](https://manpages.ubuntu.com/manpages/noble/en/man1/systemd-run.1.html); needs a live test
- Round 1 (00-checklist.md, item 2.7) said: automatic reboot at "a fixed time" | Correct for one server. As a default in open-source code it should differ from server to server: a group of servers that go away in the same minute can be recognised from outside. The gain is small (topic 24 says the same), the price is one random number. Pick it once per server and keep it in the server's own config | Source: inference from the author's first statement
- Round 1 (00-checklist.md, "Decisions that are yours") lists 14 decisions | Correct but incomplete for a tool. Missing are, for example: the admin's user name, the host name, the key and the backup key, the root password at the first login, the life span of the box, and who reads the host key fingerprint. Section 8 has the full list | Source: inference

Round-1 claims that were marked unverified or "own knowledge" and are now confirmed:

- `systemd-run` is on every image and `at` is not needed (02, F2). `/usr/bin/at` is missing in both Ubuntu images. Source: the unpacked root file systems of both releases.
- Validate before the reload with `visudo -cf`, `sshd -t`, `nft -c`, `systemd-analyze verify` (07, A9, point 5). Source: [visudo(8)](https://manpages.ubuntu.com/manpages/noble/en/man8/visudo.8.html), [sshd(8)](https://manpages.ubuntu.com/manpages/resolute/en/man8/sshd.8.html), [nft(8)](https://manpages.ubuntu.com/manpages/noble/en/man8/nft.8.html), [systemd-analyze(1)](https://manpages.ubuntu.com/manpages/noble/en/man1/systemd-analyze.1.html).
- InSpec needs a licence, Cinc Auditor is the free build (07, A3). InSpec 7.3.8: all supported versions "require accepting the EULA". Cinc Auditor 7.x: "a free distribution". Source: [InSpec README](https://github.com/inspec/inspec), [cinc.sh](https://cinc.sh/docs/auditor/).

## Checklist rows

1.4 | Read-only inventory, extended to refusals: stop on an unknown release, on a container, on firewall rules that are already there, on a missing console check | must | once | script | command | inference | the same code as the audit
2.7 | Automatic reboot, at a time chosen per server | must for a box that nobody watches | ongoing | built-in | value: a random minute in the window you name | inference | raised from "rec": nobody will reboot by hand
3.7 | Fresh-session test with key and `sudo -n true` | must | once | script | command | lab-tested (topics 22, 23) | the gate before 3.9, 3.17 and 3.18: without it the tool refuses
3.7 | A person's login on the web console as the admin | must when the server is to be kept, rec for a throwaway box | once | human | command | lab-tested (topics 22, 23) | split off from the row above. Without it the answer to a lockout is a new server
3.8 | Rollback timer on the server | must for the sshd and firewall steps, opt elsewhere | ongoing | script | command | lab-tested (topics 22, 23) | absolute time plus `AccuracySec=1s`; cancel only after a fresh login; a fired rollback is a failure, not a success
3.12 | Negative tests | must | once | script | command | lab-tested (topics 1, 22, 23) | not part of a read-only audit: they count as failed logins
11.1 | Reboot test with the full audit behind it | must | ongoing | script | command | lab-tested (topics 22, 23) | some settings fail only here
12.2 | End date of the server | must | ongoing | human | value: a date in the final report | inference; topic 24 comes to the same result | the honest form of "set up once, then forget"
NEW | Audit mode: read-only report of every item (done, not done, not applicable, could not tell) | must | ongoing | script | command | inference | build this first
NEW | Plan mode: the audit plus the list of changes, with a diff for files | rec | once | script | command | verified (Ansible, pyinfra) | cannot be exact for steps that depend on earlier steps
NEW | A second run changes nothing | must | ongoing | script | nothing | verified (Molecule has it as a test step) | catches the re-run errors of 26.04
NEW | A mark "reload pending" in `/run` before a config file is replaced | rec | once | script | file: `/run/<tool>/reload-<service>` | inference | closes the re-run trap; `/run` is empty after a reboot, and a reboot also loads the file
NEW | Check for leftovers at the start and the end of each run (timers, temporary files and rules, old ports, open logins) | must | ongoing | script | command | inference; the single commands are lab-tested (topics 1, 2, 22, 23) | section 9
NEW | A file with your decisions on your machine, without secrets | rec | once | script | file | verified (Ansible, Terraform do the same) | the only state that the server cannot tell you; it makes a rebuild a matter of one command
NEW | A small mark on the server: tool version, date, profile | opt | once | script | file: root only, 0600 | inference | for support and for people; never used to skip a check
NEW | Life span and profile as the first question | rec | once | human | value | inference | decides what is worth doing at all
NEW | Test runs on virtual machines from the official images, every week and before a release | rec | ongoing | script | file: a CI workflow | verified (KVM on GitHub's runners) | finds what a new image or a new release breaks

## 1. Three models: a script, check-apply-verify, a declared state

### Takeaway

For one server and a fixed list of steps, "check, apply, verify" gives nearly everything that the big tools give, without their machinery. A declared state pays off with many servers or many people. A plain script is fine only for a server that is set up once and never touched again, and that stops being true at the first failed run.

### Cited Findings

**What idempotent means**

- Ansible: "An operation is idempotent if the result of performing it once is exactly the same as the result of performing it repeatedly without any intervening actions." (verified: [glossary](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/reference_appendices/glossary.rst))
- Ansible: most modules "check whether the desired final state has already been achieved and exit without performing any actions". It adds: "not all playbooks and not all modules behave this way." (verified: [introduction to playbooks](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/playbook_guide/playbooks_intro.rst))
- pyinfra calls its two kinds of steps declarative ("You describe an end state") and imperative ("you tell pyinfra to run a specific command unconditionally"). A second run of a declarative deploy "is a no-op when nothing has drifted". (verified: [using operations](https://github.com/pyinfra-dev/pyinfra/blob/3.x/docs/using-operations.md))
- The rule for authors of Ansible modules: "If running your module twice in a row against the same system would result in two different states, see if you can redesign or rewrite to achieve consistent final state." (verified: [best practices](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/dev_guide/developing_modules_best_practices.rst))

**The three models side by side** (own knowledge and inference)

| | Plain script | Check, apply, verify | Declared state |
|---|---|---|---|
| You write | commands in order | three small parts per step | what the end looks like; an engine finds the steps |
| Second run | repeats everything, may fail | does only what is missing | does only what is missing |
| After a failure at step N | a person works out what is done | run it again from the top | run it again |
| Plan before the change | no | yes, from the checks | yes |
| Audit mode | no | yes, the check parts alone | yes |
| Removes what you no longer list | no | no, unless you write a step for it | only with a memory of the last run (Terraform) or a step for it |
| Size | smallest | a little more | an engine, or a dependency on one |

**How the known tools say "ensure X"**

| Goal | Ansible | pyinfra 3.11.3 |
|---|---|---|
| A file with this content | `copy` or `template`; options `validate`, `backup` | `files.put`, `files.template` |
| A user | `user: state=present` | `server.user(user=…)` |
| A package | `apt: name=… state=present` | `apt.packages(packages=[…])` |
| A running service | `systemd_service: state=started enabled=true` | `systemd.service(…, running=True, enabled=True)` |
| Reload only after a change | `notify` and a handler | `_if=<step>.did_change` |
| A plain command | `command`, made repeatable with `creates` or `removes` | `server.shell` (always runs) |

(names verified in the source of both tools, except the options of the Ansible modules `user` and `systemd_service`: own knowledge)

- The inside of a pyinfra operation is short: read a fact, compare, `yield` the commands that are needed, or none. (verified: [writing operations](https://github.com/pyinfra-dev/pyinfra/blob/3.x/docs/api/operations.md)) It is a good pattern to read, about 20 lines.
- Ansible's `validate` runs a check command on a temporary copy "before copying the updated file into the final destination". Its own example is `validate: /usr/sbin/visudo -csf %s`. (verified: [`validate`](https://github.com/ansible/ansible/blob/devel/lib/ansible/plugins/doc_fragments/validate.py), [`copy`](https://github.com/ansible/ansible/blob/devel/lib/ansible/modules/copy.py)) pyinfra's file operations have a `backup` option in some places and no `validate`. (verified: `operations/files.py`)

**A step in the smallest form** (illustration, not a proposal for names)

```text
step 3.9 "SSH: key only"
  needs    3.7 passed in this run
  check    -> DONE | NOT_DONE | NOT_APPLICABLE | UNKNOWN, plus what was seen
  apply    arm rollback, write file, validate, reload
  verify   check again, then a fresh login, then cancel the rollback
```

### Inferences

- "Verify" should mostly be the check run a second time. Then the audit, the plan and the verification share one piece of code, and a wrong check shows up at once, because the step can never become "done".
- That sharing has a price: an error in the check hides in all three. So keep a few proofs that do not use this code: a login from outside, `ssh-audit`, and a port scan of your own server.
- Whole files are the easy case (compare a hash). Prefer them. Lines inside a file that belongs to someone else are the hard case.
- Removing something that you no longer want needs a step of its own ("ensure absent"), kept in the code for old servers. For a box that is rebuilt anyway, a rebuild replaces that step.

### Gaps

- None that matters here. What other installers do in detail is topic 16.

## 2. Order, facts, handlers, plan and report

### Takeaway

Use a fixed order in phases. Gather facts first, but read again right before each change. Restart or reload at the end of a phase, not at the end of everything. A plan is a good preview and never a promise.

### Cited Findings

**Facts first, with a limit**

- pyinfra separates a "prepare" phase (reads only) from "execute". It warns: "Only use immutable facts in deploy code (installed OS, Arch, etc) unless you are absolutely sure they will not change." A fact read before the run shows the state before the run. In "execute" it reads the facts again. (verified: [how pyinfra works](https://github.com/pyinfra-dev/pyinfra/blob/3.x/docs/deploy-process.md))
- So: release, architecture, virtualisation and the default user can be read once. "Is this package installed", "does this file exist", "is this port open" must be read by the step itself.

**Order**

- Ansible runs tasks in the written order. pyinfra builds a graph, because many hosts take different paths through the same code; loops can then end in a "cycle error". (verified: same page) With one host that problem does not exist.
- A fixed list of phases, where each step names what it needs ("3.9 needs a passed 3.7"), is enough. The needs are checks at run time, not a graph. (inference)

**Handlers: restart once, only after a change**

- Ansible: a handler runs only when notified, once per play, in the order in which the handlers are defined, after all tasks. `meta: flush_handlers` runs them earlier. (verified: [handlers](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/playbook_guide/playbooks_handlers.rst))
- The known hole: "If a task notifies a handler but another task fails later in the play, by default the handler does *not* run on that host, which may leave the host in an unexpected state. For example, a task could update a configuration file and notify a handler to restart some service. If a task later in the same play fails, the configuration file might be changed but the service will not be restarted." (verified: [error handling](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/playbook_guide/playbooks_error_handling.rst)) The next run finds the file correct and does not notify again. (inference)

Three ways to close this hole (inference):

| Way | How | Fits |
|---|---|---|
| Always reload | reload at the end of the phase, changed or not | sshd: a reload costs nothing and keeps open sessions (lab-tested, topics 22 and 23). Not ufw: `ufw reload` switches the firewall off and on again (topic 2 notes), and `ufw allow` acts at once without it |
| A mark | write `/run/<tool>/reload-ssh` before the file is replaced, delete it after the reload worked; the check says "not done" while it exists | any service. `/run` is empty after a reboot, and a reboot loads the new file anyway |
| Compare times | is a config file newer than the last start or reload? | sshd: the `find … -newermt` line in the topic 1 notes (not tested there). For Xray compare the file time with `systemctl show -p ExecMainStartTimestamp xray` (needs a live test) |

- Do not restart Xray without a reason: a restart cuts all connections, and the first new connection of each client fails once (lab-tested, topic 8 notes).

**Reports**

- Ansible's summary counts `ok`, `changed`, `unreachable`, `failed`, `skipped`, `rescued`, `ignored`. (verified: [`default.py`](https://github.com/ansible/ansible/blob/devel/lib/ansible/plugins/callback/default.py)) Note that "unreachable" is not "failed": the state of the server is unknown.
- `terraform plan -detailed-exitcode` returns 0 for "no changes", 1 for an error, 2 for "changes present". (verified: [plan](https://developer.hashicorp.com/terraform/cli/commands/plan), read in HashiCorp's docs repository) The same three values fit an audit: a script or a timer can then use it.

**Plan and diff, and why a plan cannot be exact**

- Ansible: "Check mode is just a simulation. It will not generate output for tasks that use conditionals based on registered variables (results of prior tasks)." Modules without support "report nothing and do nothing". (verified: [check mode](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/playbook_guide/playbooks_checkmode.rst))
- pyinfra's `--dry` says which steps would change something. It does not print the commands, "because those aren't generated until execute time". (verified: using operations)
- Example here: a plan on a fresh Debian server cannot check the fail2ban jail, because fail2ban is not installed yet. Report it as "not known before step 4.3", not as an error. (inference)
- A diff of a file can show secrets. Ansible has `diff: false` for that reason: "the `--diff` option can reveal sensitive information". (verified: check mode page) For Jerry: never show a diff of the Xray config.
- The same documents call `--check` a drift test: it reports "if Ansible thinks it would have had to have made any changes". (verified: [test strategies](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/reference_appendices/test_strategies.rst))
- Dry runs that the server's own tools offer: `apt-get -s` (simulates, no lock), `ufw --dry-run`, `unattended-upgrade --dry-run` (it does download packages and took 14 to 16 minutes emulated: topics 22 and 23). (verified: [apt-get(8)](https://manpages.ubuntu.com/manpages/resolute/en/man8/apt-get.8.html), [ufw(8)](https://manpages.ubuntu.com/manpages/noble/en/man8/ufw.8.html))

### Inferences

- Reload at the end of each phase. SSH and the firewall must be proven before the next phase starts, so their reload cannot wait for the end of the run.
- Print for each step one line: number, name, result, seconds. Print the details only for failures and with `-v`.
- "Skipped" needs a reason in the text ("skipped: 2 GB RAM, swap is optional"). Without it a reader cannot tell a decision from an error.

### Gaps

- Comparing times for Xray was not tested.

## 3. Resuming, state, version, drift

### Takeaway

The server itself is the best memory. Read it on every run. Keep a small file with decisions on your machine, because that is the one thing the server cannot tell you. A mark on the server may name the version, but it must never replace a check.

### Cited Findings

| Where the memory lives | Good | Bad |
|---|---|---|
| A state file on your machine | knows your decisions; fast | wrong after any change on the server; lost with the laptop; a second computer does not have it |
| Marks on the server ("step 7 done") | survives a new laptop | proves that a step once ran, not that its result is still there |
| No memory, read the server every time | always true; finds drift for free | needs a check for every item; costs one round of reads (19 s and 36 s for whole batches, emulated: topic 23 notes) |

- **Terraform needs a state file** to map names to real objects, to remember the order for deletion, and for speed. (verified: [purpose of state](https://developer.hashicorp.com/terraform/language/state/purpose), read in the docs repository) None of these applies to one server where the tool knows every path itself. (inference)
- **cloud-init is the worked example for marks.** It writes a semaphore file per module and instance (`FileSemaphores` in `helpers.py`; frequencies `once-per-instance`, `always`, `once`). (verified: `/usr/lib/python3/dist-packages/cloudinit/helpers.py` and `settings.py` in the 24.04 image) A new instance ID makes all marks invalid. Result in the lab: root's password was unlocked and set again, the default user came back with passwordless sudo, `50-cloud-init.conf` went back to `PasswordAuthentication yes`, and the provider's `runcmd` ran a second time. (lab-tested, topic 22 notes, 2k; on 26.04 also new host keys, topic 23 notes, 9.1) It never looked at the state that was there.
- That is also the best drift case for a test: nobody touched the server, and four items were undone. A check of the state finds them. A mark "3.17 done" does not.
- Ansible and pyinfra keep no state file of what they did. (own knowledge) They compare each time.
- The guide for command-line programs asks for the same: "If the program fails for some transient reason […], you should be able to hit `<up>` and `<enter>` and it should pick up from where it left off." The next step is "crash-only": no clean-up needed at exit, or clean-up "deferred to the next run". (verified: [clig.dev](https://github.com/cli-guidelines/cli-guidelines/blob/main/content/_index.md), section "Robustness")

**What belongs in the file on your machine** (inference): alias, profile, all answers from section 8, the pinned host key, the tool version of the last run, the date. No secrets, except where V1 already stores them. With that file, a rebuild asks nothing.

**What a mark on the server is good for** (inference): `/etc/<tool>/info`, root only, 0600: tool version, date, profile. It helps you in a year, and it helps with bug reports. It is not visible from outside. An attacker who can read it is already root.

**Version changes.** When a new version of the tool wants a different file, the check compares the content and says "not done". No migration code is needed as long as the file name stays the same. If a file name changes, the new version must also delete the old name. (inference)

**Options for `--from <step>`.** Ansible has `--start-at-task` and `--step` for debugging. (verified: [start and step](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/playbook_guide/playbooks_startnstep.rst)) With good checks you rarely need them, because done steps take a second each. If you offer it, still run the checks that later steps need. (inference)

### Inferences

- Drift detection is the audit, run later. Two ways: from your machine when you think of it, or from a timer on the server. The second needs the check code on the server and an alert channel. For a throwaway box the first is enough.
- Disabling cloud-init after the setup (5.13) removes the main cause of drift that the labs saw. The price is in the topic 22 notes, 9f.

### Gaps

- Whether providers change the instance ID in practice (rebuild, restore, migration) is topic 5 and topic 12.

## 4. Lockout safety: the patterns

### Takeaway

Five patterns, used together: refuse, add before you remove, validate, confirm with a deadline, prove with a fresh connection. The deadline must run on the server and must not depend on your session.

### Cited Findings

**Pattern 1: refuse before you start (pre-flight).** A step that closes a way in first proves the other way in, in the same run. "The key is in the file" is not a proof. A fresh login with that key, and `sudo -n true` in it, is one. (inference; the test commands are in the topic 1 notes, step 8)

**Pattern 2: add the new, test it, then remove the old.** New port next to the old one, new user before root is closed, new key before the old key goes. The order for SSH is in the topic 1 notes. The same pattern works for a firewall: allow first, then deny by default. (lab-tested, topics 22 and 23)

**Pattern 3: validate before the reload**

| What | Command | What it does not find |
|---|---|---|
| sshd | `sshd -t` ("useful for updating sshd reliably as configuration options may change"); then `sshd -T -C user=…,host=…,addr=…` for the values that count | a wrong name in `AllowUsers`; a value that loses to a `Match` block or to a line above the `Include` (topic 1 notes) |
| sudo | `visudo -cf <new file>` before the move, then `visudo -c` for the whole set; without a path it also checks owner and mode | a rule that is valid and does not give you what you need. On 26.04 a broken file is skipped and the others still work (lab-tested, topic 23 notes) |
| nftables | `nft -c -f <file>` ("Check commands validity without actually applying the changes") | a valid rule set that blocks you |
| ufw | `ufw --dry-run …` prints the rules | the same. A mistake in `before.rules` shows only at the reload, and then leaves half a firewall (topic 2 notes) |
| fstab | `findmnt --verify` | a missing `nofail` |
| systemd units | `systemd-analyze verify <file>`; finds unknown options, missing dependencies and a wrong path in `ExecStart` | wrong behaviour |
| netplan | `netplan generate` (own knowledge), `netplan try` | see pattern 4 |
| Xray | `xray run -test -config <file>` | busy ports and unknown keys (topic 8 notes) |

Sources: [sshd(8)](https://manpages.ubuntu.com/manpages/resolute/en/man8/sshd.8.html), [visudo(8)](https://manpages.ubuntu.com/manpages/noble/en/man8/visudo.8.html), [nft(8)](https://manpages.ubuntu.com/manpages/noble/en/man8/nft.8.html), [ufw(8)](https://manpages.ubuntu.com/manpages/noble/en/man8/ufw.8.html), [findmnt(8)](https://manpages.ubuntu.com/manpages/noble/en/man8/findmnt.8.html), [systemd-analyze(1)](https://manpages.ubuntu.com/manpages/noble/en/man1/systemd-analyze.1.html).

Known trap on 24.04: `sshd -t` fails while sshd is down, because `/run/sshd` is missing. Run `mkdir -p /run/sshd` first. (lab-tested, topic 22 notes)

**Pattern 4: confirm with a deadline ("commit confirmed", dead-man rollback).** The change is live at once. If nobody confirms in time, the old state comes back by itself.

| Tool | Default time | How you confirm | Weak point |
|---|---|---|---|
| Junos `confirmed-commit` | 600 s | a second commit | network equipment only; it is the model for the idea. ([Juniper](https://www.juniper.net/documentation/us/en/software/junos/netconf/topics/task/netconf-configuration-committing-with-confirmation.html)) |
| NETCONF (RFC 6241, 8.4.1) | 600 s (own knowledge) | the same | the standard says what must happen when the session dies: "the server MUST restore the configuration to its state before the confirmed commit was issued", unless `<persist>` was given. (quoted in an [IETF mail](https://mailarchive.ietf.org/arch/msg/netconf/MQwF5lrm9rqvKrPlho8bN7S14uc)) |
| `iptables-apply` | 10 s | type `y` | when the terminal goes away, the **new** rules stay (lab-tested here, below). iptables only |
| `netplan try` | 120 s | Enter, or signal SIGUSR1 | when the terminal goes away, the process dies and nothing is reverted (lab-tested here, only the waiting part). The man page itself warns: "make sure to verify if the network configuration has in fact been reverted" ([netplan-try(8)](https://manpages.ubuntu.com/manpages/noble/en/man8/netplan-try.8.html)) |
| deploy-rs "Magic Rollback" (NixOS) | 30 s | the client connects a second time after the change | the best model for a tool on a laptop: the confirmation itself proves that a **new** connection works. ([deploy-rs](https://github.com/serokell/deploy-rs)) |
| `systemd-run` with a timer | you choose | `systemctl stop <name>.timer` | depends only on systemd. Details below |
| `at` | you choose | `atrm <n>` | not installed on Ubuntu 24.04 and 26.04 images |

*Lab-tested here: what happens when the terminal goes away.* The script `iptables-apply` 1.1 (package 1.8.10, from the 24.04 image) ran with harmless stand-ins for `iptables-save` and `iptables-restore`:

| Event | Rules afterwards | Exit code |
|---|---|---|
| answer `y` | new | 0 |
| no answer | old, after the time limit | 255 |
| no terminal at all (standard input closed) | old, at once | 255 |
| the terminal closes while it waits | **new** | 1 |

Reason: the script's own handler for the hang-up signal deletes the saved rules before the restore can read them. If the new rules only make the connection silent, the time limit comes first and the old rules return, as the man page says. But close the terminal window, or let the laptop reset the connection, and they do not.

For `netplan try` the waiting code of both releases was run in the same way: Enter accepts, no answer reverts, a closed terminal kills the process (signal 1) with no revert. `try_command.py` installs handlers for SIGINT and SIGUSR1 only. The complete command on a real network needs a live test.

So neither is safe to call from a tool that may lose its connection. Your own timer on the server is.

**The timer: what the labs found** (topics 22 and 23 notes, unless marked)

- `--on-active=150` counts again from zero at every `systemctl daemon-reload`. Package work does that, and the rollback came after 247 s. An absolute time with `--on-calendar` does not move.
- An absolute time follows the clock. A first time synchronisation that jumps can fire it early or late. (inference) Wait for `NTPSynchronized=yes` first, or give both limits: a timer may have several expressions and fires "whenever any of the specified timer expressions elapse" (verified: [systemd.timer(5)](https://github.com/systemd/systemd/blob/main/man/systemd.timer.xml)). Both together need a live test.
- Without `AccuracySec=1s` it may be up to a minute late (default 1 min; 31 s seen).
- The same name cannot be armed twice (exit 1). Before arming: `systemctl stop <name>.timer; systemctl reset-failed <name>.service`. Then check the exit code of the arming itself, and refuse the step when it failed.
- The unit lives in `/run/systemd/transient`. It is gone after a reboot, and with it the rollback. Never reboot while one is armed. A change whose failure only shows after a reboot (kernel command line, fstab, network) needs another net: a snapshot and the console.
- A rollback of more than one command belongs into a small script on the server, owned by root, 0700. Quoting three levels deep is where mistakes live. The full form for sshd is in the topic 1 notes.
- Test the rollback once by letting it fire. A rollback that never ran is a guess.

**How long?** Longer than the change, a fresh login, and the negative tests with their waiting times. In the lab these took about 30 s (topic 22, 9d), so five minutes leave room. Ten or more only make you wait longer when you are locked out. (inference)

**After it fired, the server is open again**: password login works, or the firewall is off. The tool must notice (the check says "not done"), say so in the first line of its report, and end with an error code. (inference)

**Pattern 5: prove with a fresh connection, keep the old one.** Reload does not touch open sessions. That is why the old session proves nothing and is still your best rescue tool. A shared connection (`ControlMaster`) hides the problem, so the test needs `-o ControlPath=none`. (topic 1 and topic 14 notes)

**What a tool cannot do:** repair a lockout over the connection that it lost. In Ansible, `rescue` does not catch an unreachable host: "Errors caused by invalid task definitions and unreachable hosts do not trigger the `rescue` or `always` sections of a block." (verified: [blocks](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/playbook_guide/playbooks_blocks.rst)) That is the whole reason for the timer on the server.

### Inferences

**How much of this for a throwaway box?** The free part always: the order, validation, a fresh login before the old way closes. The timer for sshd and the firewall. For the rest "delete it and order another" is an honest way back: it costs minutes and perhaps a new address, not data. The author's tool runs on other people's servers, though, and a lockout looks like a fault of the tool. That speaks for the timer even here.

A guarded step, as an outline (all options above in one place):

```text
refuse     unless a fresh login with key and sudo worked in this run
arm        stop + reset-failed, systemd-run --on-calendar, check that it is armed
apply      new file next to the old one, validate, move, reload
confirm    fresh connection, sudo -n true, negative tests, another good login
disarm     stop the timer, check that it is gone
on error   do nothing on the server; wait for the timer; connect again; report "rolled back"
```

"On error do nothing" is a choice, not a law. Rolling back at once is faster when the connection still works. It needs the same commands a second time and a test that they work.

### Gaps

- `--collect`, both timer limits together, and the complete `netplan try` with a lost connection: needs a live test.

## 5. Every item that can lock you out

### Takeaway

About 25 items of the checklist can cut you off. Most need no timer, only the right order. The timer is for sshd changes, the firewall, network and kernel settings. For the rest the way back is the console, or a new server. Whoever wants to keep the server should treat the console login (3.7) as the most important test of all.

### Cited Findings

"Timer" means the pattern from section 4. "Console" means: log in as the admin user on the provider's web console. Facts are from the topic notes named; rollbacks marked (o) are own knowledge.

| Item | How it locks you out | Guard before | Test after | Way back |
|---|---|---|---|---|
| 0.3, 3.5 key pair, key on the server | wrong key, wrong owner or mode, passphrase forgotten | password login stays open until 3.9; `ssh-keygen -lf` shows the right fingerprint | fresh login with `BatchMode=yes` | the old way is still open |
| 1.1 first login too early | `Permission denied` while cloud-init is still working (topic 22). It only looks like a lockout | wait for port 22, then up to a few minutes | `cloud-init status --wait` | try again, at most twice in a row |
| 1.1, 7.12 expired password | sshd accepts the key and then demands a new password: `Password change required but no TTY available`, exit 1 (topic 1) | `chage -l <admin>` says "never" | fresh `ssh … true` gives 0 | console, then `chage -M -1` and `chage -d <today>` (o) |
| 1.2, 3.1, 3.14 host keys | the pin refuses new keys; missing key files stop sshd | after an openssh or cloud-init change compare the fingerprints; `ssh_deletekeys: false` (topics 22, 23) | fresh login | read the new fingerprint on the console, then change the pin. Never accept it blindly |
| 3.2 to 3.4 sudo | a wrong rule, the wrong file name, a `sudo` replaced | `visudo -cf`; keep a root session | fresh `sudo -n true` | root is still open at this point |
| 3.9 hardening | key login does not work; a typo in `AllowUsers` passes `sshd -t` | fresh key login of this run; `sshd -T -C` for the admin user | fresh login, then the negative tests | timer |
| 3.11 reload | `restart` with a broken file: no listener, `ssh.socket` failed, open sessions survive (topic 22) | `sshd -t` every time; only `reload` | `ss -Hltn`, fresh login | open session, console; repair sequence in topic 1 |
| 3.12 negative tests | too many failures: OpenSSH 9.8 and later refuses your address for a while (4 wrong keys in a row: about 20 s; topics 1, 23) | at most 2 in a row, never in a loop | a good login afterwards | wait a minute |
| 3.13 crypto lists | no common algorithm; `RequiredRSASize 3072` refuses a 2048-bit key | `sshd -T`; no short RSA key in use | fresh login from every client you own | timer |
| 3.16 port | firewall closed for the new port; `ssh.socket` still on the old one (`sshd -T` shows the new one all the same) | rule for the new port first; listen on both | `ss`, then a login on the new port | timer; the old port stays until the end |
| 3.17 lock root | no other way to root; on Debian no emergency shell | fresh `sudo -n true`, console login as admin; Debian: the `SULOGIN_FORCE` files first | the same again | open root session, else the rescue system |
| 3.18 remove the default user | you are logged in as that user, or its rule was your only one | refuse when `$SUDO_USER` or the login name is that user | fresh `sudo -n true` | create it again |
| 4.1, 4.2 other rules, second manager | the provider's rules or an old `nftables.service` work against yours | stop when rules exist that you did not write | `nft list ruleset` (not `ufw status`, see section 6), port test from outside | timer |
| 4.5 IPv6 in ufw | `IPV6=no` while you are connected over IPv6 | look at `$SSH_CONNECTION` | login over IPv4 and IPv6 | timer |
| 4.6, 4.8 ufw on | on before the SSH rule, or a rule for the wrong port | the port comes from `$SSH_CONNECTION`, not from the settings file | fresh login | timer with `ufw --force disable` |
| 4.9 `ufw limit` | the sixth connection in 30 s is refused, a tool reaches that easily | share one connection, wait between logins | a run of the audit | wait 30 s without new attempts |
| 4.12 provider's firewall | the port is closed outside the server; nothing on the server shows it | a person sets it; one change at a time | port test from outside | the provider's panel |
| 4.15 to 4.19 fail2ban | bans your own address, for example after the negative tests; the ban also freezes open sessions (topics 22, 23) | run the negative tests before fail2ban is on; `ignoreip` only with a fixed address | `fail2ban-client status sshd` | console: `fail2ban-client unban <ip>`, or wait for `bantime` |
| 5.1, 7.7, 7.8 fstab, mounts | the boot stops in the emergency shell | `findmnt --verify`; `nofail` for everything that is not needed for the boot | reboot with the console open | console, or the rescue system |
| 2.1, 2.7, 11.1 upgrade, reboot | an openssh upgrade restarts `ssh.socket`, and a broken file then leaves no listener; a new kernel does not boot | `sshd -t` before every upgrade; the upgrade runs detached from the session; no `apt` at work before a reboot | fresh login, `systemctl --failed` | console; the older kernel in the boot menu; snapshot |
| 5.13 cloud-init off | not a lockout today. Later the provider's password reset or a changed network may no longer arrive | know which features you lose (topic 22, 9f) | reboot | console: delete `/etc/cloud/cloud-init.disabled` |
| 6.5 to 6.8 network sysctls | `accept_ra=0` or IPv6 off while your address depends on it | is there a static IPv6? Are you on IPv4? | login over both, and once more after the reboot | timer that writes the old values back |
| 7.5, 7.6 kernel modules, lockdown | a blocked module that the boot or the network needs | `lsmod` shows what is in use | reboot with the console open | console; boot menu |
| 7.4 removing packages | `openssh-server`, `sudo`, `netplan.io`, `systemd-resolved` or `cloud-init` go as well | `apt-get -s purge …` and refuse when one of them is in the list | fresh login; name lookup | reinstall while the session is open |
| any netplan change | wrong address or route | own timer instead of `netplan try` | fresh login | timer: old file back, `netplan apply` |
| 12.2 new release in place | everything above at once | do not; build a new server | – | – |

### Inferences

- The table is also a test list. In a virtual machine with a console, cause each lockout on purpose once and see that the guard refuses, or that the way back works.
- Two guards can be general: "a fresh login worked in the last N steps" and "nobody but us is changing this server" (no `apt`, no second run of the tool: a lock directory in `/run`).

### Gaps

- Kernel lockdown, blocked modules and netplan mistakes were not rehearsed in this round.

## 6. Safe to run again, and true when it says "done"

### Takeaway

Exit codes say that a command ended, not that the server is in the state you want. Two habits catch nearly every error of this kind: run everything twice, and verify the state at the place where it counts.

### Cited Findings

**Four places to look.** The labs found at least one setting that was right in one place and wrong in the next.

| Place | Example of a lie (lab-tested) | Honest check |
|---|---|---|
| 1. The file | our `99-` drop-in lost to cloud-init's `50-` file (topics 1, 22). A `00-` file can still lose to a `Match` block or to a line above the `Include` (topic 1). `sshd -T` shows the new port while `ssh.socket` still listens on the old one (topics 22, 23) | `sshd -T -C user=…,host=…,addr=…` for values, `ss -Hltn` for ports |
| 2. The running system | redirect sysctls were set for `default` and `all`, and the existing network card kept its old value (topic 22). `systemctl is-active ufw` says `active` with the firewall off (topic 23). `ufw status` prints its own files: with the kernel's rules emptied it still listed them all (topic 2) | read the value of the real interface. For the firewall ask the kernel: `iptables -S INPUT` starts with `-P INPUT DROP`, `iptables -S ufw-user-input` has your ports, the same with `ip6tables` (topic 2) |
| 3. The effect from outside | `systemctl restart xray` gives 0 with a broken config (topic 8). A refused login gives 255, and so does a dead network | does it still run after a few seconds, and does the port answer? For logins read the text: `Permission denied (publickey)` |
| 4. After a reboot | settings made with `mount -o remount` and `tc` are gone. On 26.04 the queue `fq` was not active on the card although the sysctl said so (topic 23) | the whole audit again after the reboot |

**Errors that only the second run shows**

| Command | First run | Second run | Repeatable form |
|---|---|---|---|
| `… \| install -m 600 /dev/stdin <file>` on 26.04 | works | exit 1, `No such file or directory` (topics 1, 23) | temporary file in the same folder, mode, owner, then `mv` (topic 15, section 7) |
| `useradd <admin>` | works | exit 9, the name exists ([useradd(8)](https://manpages.ubuntu.com/manpages/resolute/en/man8/useradd.8.html)) | `getent passwd <admin> \|\| useradd …` |
| `userdel debian` on Ubuntu | exit 6, no such user (own knowledge) | the same | ask `getent` first; "not there" is success |
| `systemd-run --unit=<name> …` | works | exit 1 while the old one is loaded or failed (topic 22) | `stop` and `reset-failed` first |
| `echo … >> <file>` | works | the line is there twice (own knowledge) | own a whole file, or replace the line |
| `ufw allow 22/tcp` | works | `Skipping adding existing rule`, exit 0 (own knowledge) | fine as it is |
| `ssh-keygen -f <file>` | works | asks before it overwrites, and hangs without a terminal (own knowledge) | look first; never overwrite a key |

More building blocks with their exit codes: topic 15 notes, section 8.

`install` is not atomic: it removes the old file and writes a new one, so a reader can see a missing or half file. `mv` inside one file system replaces it in one step. (lab-tested, topic 15 notes, section 7)

**The habit has a name in the big tools.** Molecule, the test tool for Ansible roles, has it as a fixed part of its default test sequence: … `create`, `prepare`, `converge`, `idempotence`, `side_effect`, `verify` … (verified: [configuration](https://github.com/ansible/molecule/blob/main/docs/configuration.md)). `idempotence` runs the same playbook again and fails when anything reports "changed". `verify` then looks at the server with independent checks. `side_effect` is the place for a reboot or a broken disk.

**Test every step boundary, not only the end.** The property to test:

```text
for every step N:
    fresh machine; run; stop after step N (also: in the middle of step N)
    run again from the start
    the audit equals the audit of an undisturbed run
```

This finds the lost reload from section 2, half-written files, armed timers that nobody stopped, and a step that needs something from an earlier run. (inference)

### Inferences

- The step prints "changed" only when its own check said "not done" before and "done" after. A command that ran without need is an error in the check, and the second run finds it.
- "Verify the state" can be too early. A service can start and die two seconds later (Xray with a bad config; topic 8). Wait a short, fixed time and look twice.
- Do not mix up two questions: "is it as I want it" (check) and "did my command work" (exit code). Use the exit code to stop early and the check to believe it.

### Gaps

- None. The commands above were run by the labs unless marked.

## 7. When something goes wrong

### Takeaway

Stop at the first failure that matters. Repeat only network errors and waiting. Never repeat a failed check or a refused login. Treat "connection lost" as "unknown", connect again and look. End every failure with three sentences: what happened, what state the server is in, what to do now.

### Cited Findings

**Stop or go on?** Ansible stops the host at the first failed task by default. (verified: [error handling](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/playbook_guide/playbooks_error_handling.rst)) For this tool (inference):

- Items on the way to a safe server (access, firewall, updates): stop.
- Optional items (swap, journal limit, BBR): note the failure, go on, show it again at the end, return an error code.
- An audit never stops. It reports "could not tell" and continues.

**Classes of errors**

| Class | How you see it | Repeat? |
|---|---|---|
| Network to the server: refused, time-out, reset | `ssh` exit 255, or your own time limit | yes, with growing waits (5, 10, 20, 40 s) and an end. First run the check: the step may have finished (topic 15, sections 5 and 12) |
| Address blocked by sshd or fail2ban | 255; the text varies | wait 30 to 60 s, once. A fast loop makes it worse with `ufw limit` and fail2ban |
| Download or mirror | `apt-get` 100, `curl` 6, 7, 28, 56 (own knowledge) | yes, two or three times. `apt-get -o Acquire::Retries=3` does it by itself (own knowledge) |
| `apt` is busy | message about the lock | wait, do not kill: `apt-get -o DPkg::Lock::Timeout=<seconds>`. Ansible passes the same option, with 60 s by default (verified: [`apt`](https://github.com/ansible/ansible/blob/devel/lib/ansible/modules/apt.py)). On a first boot 60 s are short |
| Wrong host key | `REMOTE HOST IDENTIFICATION HAS CHANGED` | never. A person must compare |
| Permission denied, `sudo` wants a password | text and exit code | never. Repeating costs you the address |
| A command failed | other exit codes | no. Read the state, show the last lines of its output |
| Verification failed | the check says "not done" after the change | never. Roll back or stop. A second try hides an error |
| Invalid file (`sshd -t`, `visudo -c`) | exit code before the reload | never. It is a mistake in the tool; the server is unchanged |

- Default values elsewhere: Ansible tries a connection once and repeats nothing unless told; its `until` loop has 3 retries and 5 s delay. pyinfra: retries 0, delay 5 s. (verified: Ansible docs and source, pyinfra's `retries` arguments) So the big tools repeat only on request.

**Time limits.** Every remote command needs one. The labs saw a login hang for 431 s after a fail2ban ban (topic 23; reasons in topic 15). The times in the middle are emulated without KVM, so real servers are several times faster. The limits are suggestions.

| Step | Seen in the lab | Suggested limit |
|---|---|---|
| Fresh login | 2.5 to 13 s | 60 s |
| Batch of checks | 19 to 36 s | 2 min |
| `cloud-init status --wait` | up to 242 s | 10 min |
| `apt-get update` | 161 to 226 s | 10 min |
| Install one group of packages | 158 to 170 s | 15 min |
| First full upgrade | 722 s | 60 min, detached from the session (topic 15, section 10) |
| `unattended-upgrade --dry-run` | 844 to 942 s | leave it out, or 30 min |
| Turn on ufw | 17 to 21 s | 2 min |
| Swap file | 22 to 32 s | 5 min |
| Install Xray | 71 to 85 s | 10 min |
| Reboot until login | 211 to 265 s | 10 min, then say "open the console" |

**Half a step.** What it can look like, and the repair:

- Package work was cut off: `dpkg --audit` names the packages, `dpkg --configure -a` and then `apt-get -f install` finish the work. (own knowledge) Never leave this open on a box that nobody watches: after an interrupted dpkg run the automatic updates stop for good, without any message (lab-tested, topic 3 notes). So `dpkg --audit` belongs before the first `apt` step, into the final check and into the audit.
- A file is half written: cannot happen with a temporary file and `mv`.
- File new, service old: the mark from section 2.
- Rollback timer still armed: the next run must see it first. Otherwise it fires in the middle of the new run. So the leftover check (section 9) also belongs at the start.

**Transcript.** One file per run on your machine, 0600: time, step, command, exit code, output, seconds. Mask secrets before writing. That is easier when secrets go through standard input and never stand in a command line. (inference) The guide for command-line programs says to print log output on the screen only when it helps, and to write debug information to a file when an unexpected error happens. (verified in substance: [clig.dev](https://github.com/cli-guidelines/cli-guidelines/blob/main/content/_index.md), "Errors") The transcript holds the address of your server and names its weak points. Offer a version without addresses for bug reports, and say in the issue template that nobody should post the full one. (inference) On the server, one line per run is enough: `logger -t <tool> "3.9 applied"`. It explains later who changed a file. (own knowledge)

**Messages.** clig.dev: "Catch errors and rewrite them for humans." A form that works for a non-expert:

```text
STOPPED at step 3.9 (SSH: key only).
What happened: the new connection did not get in within 60 seconds.
Your server now: the old SSH settings come back by themselves at 14:32 UTC. Password login works again after that.
Do this: wait until 14:33, then start the same command again. It is safe to repeat.
If that fails too: open the web console of your provider and log in as <admin>.
Details: <path of the transcript>
```

### Inferences

- "Is it safe to run again?" is the first question of every user after an error. Answer it in each message. With check-apply-verify the answer is nearly always yes.
- Ctrl+C is an error like any other: print where it stopped and whether a timer is armed.
- Two runs at the same time: take a lock on the server (`mkdir /run/<tool>/lock` works or fails in one step) and say who holds it. A killed run leaves the lock behind, so write the start time into it and tell the user how to remove it. A reboot clears `/run`. (own knowledge)

### Gaps

- Real times on a real cloud server were not measured. The limits above are generous for that reason.

## 8. The person in the loop, and all inputs

### Takeaway

Ask everything before the first change, then run without questions, with two planned stops: the fingerprint and the console login. Take each answer from a flag, then from a file, then from a question, then from a default. Secrets are generated, never defaulted.

### Cited Findings

**How good tools ask**

- Ansible `vars_prompt`: hidden input for secrets, defaults, a second entry to confirm. The question is skipped when the value comes with `--extra-vars`, or when there is no terminal (cron, CI). (verified: [prompts](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/playbook_guide/playbooks_prompts.rst))
- Terraform: a variable without a default makes it ask. Command line beats files, files beat environment variables, those beat defaults. (verified: [input variables](https://developer.hashicorp.com/terraform/language/values/variables), read in the docs repository)
- clig.dev, "Interactivity": never *require* a prompt, always offer a flag; `--no-input` turns questions off, and a missing value is then an error that names the flag. Do not read secrets from flags: they show in `ps` and in the shell history. Use a file or standard input. (verified: [clig.dev](https://github.com/cli-guidelines/cli-guidelines/blob/main/content/_index.md))
- clig.dev has three levels of confirmation: mild (maybe none), moderate (ask), severe (make the person type something that is not trivial, such as the name of the thing). (verified, same page)

**What only a person can do**

| Step | Why | How to ask |
|---|---|---|
| Order the server, 2FA at the provider, provider firewall, snapshot (0.x, 4.12, 11.x) | the provider's panel; an API per provider is another project | a short list before the start |
| Read the host key fingerprint on the web console (1.2) | the point is a second path that an attacker on the network does not control | show what the network says and let the person compare. Better than "y": let them type the last six characters from the console. That cannot be done without looking. (inference) |
| Log in once on the web console as the new admin (3.7) | no command from outside can prove that the console works | "Type the word that you see there": the tool writes a random word to a file in the admin's home, the person reads it on the console. (inference, needs a live test) |
| Decide | see the table | file or questions |
| Approve an Xray update later, delete the server at its end date | nobody watches | the last page of the report |

Version 1 already reads its three inputs from a JSON file, and the roadmap for version 2 plans answers "typed in or read from a file". (verified: `starter_config/FILL_ME.json` and `docs/v2-roadmap.md` in the repository)

**The complete list of inputs for Part A.** "Same everywhere?" answers the author's first statement: **never** = a security hole or a clear mark if it is fixed in the code; **better not** = harmless alone, but it makes the servers look alike; **fine** = no harm. Values that Xray needs are in the topic 24 notes, section 2, with their sources of randomness.

| Input | Sensible default | Same everywhere? | Item |
|---|---|---|---|
| *About the server* | | | |
| Address, first port | none, ask | – | 0.5 |
| Short name (alias) on your machine | ask | – | 3.6 |
| Life span and profile | "months" | fine | new, section 10 |
| Release | read it from the server; go on only with releases that were tested | fine | 0.5 |
| First login user | try `root`; when the server says "use the user …", take that | fine | 1.1 |
| Root password for the first login | ask, hidden; use once; never store | – (the provider's) | 1.1 |
| Host key fingerprint | none; a person compares | – | 1.2 |
| *Access* | | | |
| Admin user name | ask, with a neutral suggestion. Not the tool's name, and not the login name of the laptop (it can be your real name) | better not | 3.3 |
| Console password of the admin | generate: 20 or more letters and digits; show once | **never** | 3.3, 0.2 |
| SSH key | a new key per laptop, with passphrase and agent (topic 14); use an existing one when the person names it | **never** in the code | 0.3 |
| Backup key | ask for a second public key; "none" is allowed for a throwaway box | **never** in the code | 0.4 |
| Sudo mode | `NOPASSWD` | fine | 3.4 |
| Root | lock password, remove keys | fine | 3.17 |
| Default user | remove | fine | 3.18 |
| SSH port | 22 | fine: 22 is what everybody has. A fixed other port is a mark: **never** | 3.16 |
| Crypto list | stock lists of the release | fine. An own list is one constant mark (topic 24, section 3) | 3.13 |
| *Network and brakes* | | | |
| Firewall tool | ufw | fine | 4.2 |
| Open ports besides SSH | 443/tcp; 443/udp only when needed | fine | 4.7 |
| `ufw limit` | off | fine | 4.9 |
| Brute-force tool | nothing with key-only login, or fail2ban as an extra (topics 2, 11) | fine | 4.14 |
| Your own address for exceptions | none; only when it is fixed | – | 4.17 |
| IPv6 | keep when it works from outside, otherwise off; test, do not ask | fine | 6.8 |
| BBR, sysctl set, `rp_filter` | on; `rp_filter` 2 (topic 6 decides) | fine | 6.1 to 6.7 |
| *System* | | | |
| Host name | keep the provider's name. Never the tool's name: it can appear in mails and logs | better not | 5.8 |
| Time zone | UTC | fine | 5.7 |
| Swap | yes below 2 GB of RAM, 1 to 2 GB; not on a container | fine | 5.1 |
| Update origins | security and `-updates` (topic 3 decides) | fine | 2.4 |
| Automatic reboot | on; a random minute in the three hours when the people who use the server sleep | better not | 2.7 |
| Ubuntu Pro, Livepatch | off; the token is a secret | **never** | 2.10, 2.11 |
| snapd | leave it | fine | 5.12 |
| cloud-init after the setup | off | fine | 5.13 |
| *Watching* | | | |
| Alert channel | none for a throwaway box | – | 9.1 |
| Topic name, bot token, heartbeat address | generate or ask; long and random | **never** | 9.1, 9.4 |
| *Xray* | | | |
| Version and SHA-256 | fixed per tool release, on purpose | fine | 8.2 |
| Restart behaviour of the service | one fixed drop-in (topic 8) | fine | 8.5 |
| User ID, REALITY keys, short ID | generated on the server | **never** | 8.9 |
| Decoy domain | ask, no default | **never** a default | 8.9 |
| NextDNS profile ID | ask | – (yours) | 8.9 |
| *At the end* | | | |
| Date to delete the server | today plus life span | – | 12.2 |

**The rule behind the third column** (inference, in line with topic 24):

1. Is it a secret? Random, new for every server, and stop when it is missing. A default for a secret is a hole on every server at once.
2. Can a stranger see it from outside? Then look like the stock distribution. Port 22, the stock algorithm list, the stock banner are shared with millions of servers. A home-made value is shared only with the other users of the tool. The SSH algorithm lists are sent unencrypted before the login, and tools such as [HASSH](https://github.com/salesforce/hassh) turn them into one short fingerprint. (verified)
3. Is it only visible inside (file names, unit names)? Then it may be fixed. Randomising it makes your own life harder and stops nobody.

### Inferences

- That is about 40 inputs, but a person should be asked at most eight: address, name, life span, user name, root password if there is one, second key, decoy domain, NextDNS ID. All others have a default that is written to the decision file, where it can be changed.
- Print the full list of values before the first change and ask once. After that no question, except the two stops.
- Without a terminal: list **all** missing values in one message, not one per run.
- The decision file holds no secrets, so it can be copied to a second laptop.

### Gaps

- The default for updates, brute force and sysctls belongs to topics 2, 3 and 6.

## 9. Weak moments, and proof that none is left

### Takeaway

Order decides how long a server is weak. A leftover check at the start and at the end of every run decides whether something stays weak. Topic 24, section 4, has the full list of weak moments and who could use them. This section covers the order and the proof.

### Cited Findings

**How long each window is open**

| Window | Opens | Closes | Keep it short by |
|---|---|---|---|
| Password login (root or default user) | the server's first boot | reload with `00-hardening.conf` (3.9) | nothing slow in between. In the lab the access steps took about 35 s; upgrade first would add 948 s (722 + 226, emulated) (topic 22, 9d) |
| Trust in an unknown host key | first connection | fingerprint compared (1.2) | comparing before the first password or key is used. A host key given to the server at creation closes it completely, where the provider allows user-data (topic 5) |
| Temporary sudo rule without password | only when the final rule asks for a password | the rule is removed | not using one: with `NOPASSWD` as the final choice there is no temporary rule. Else let the server delete it by timer (command in topic 1, item 3.4) |
| Two SSH ports open | port change (3.16) | the old one is removed | not changing the port |
| A service that a package starts at once | `apt-get install` | – | firewall on before the first extra package. Debian and Ubuntu start services on installation (own knowledge) |
| Rollback has fired | the timer | the next good run | loud message, error code (section 4) |
| Files with secrets | written | mode set, or deleted | own folder with 0700 and `umask 077` from the first command; no fixed names in `/tmp` |

- Firewall before or after the upgrade? Both hold. The labs ran it before. Topic 24 puts it after the reboot, because until then only sshd listens. Before is the safer habit when more packages come in the upgrade step. (inference)

**The leftover check.** Read-only, one batch. Run it at the start (an old run may have left something) and as the last step. The single commands were run by topics 1, 2, 22 and 23; the batch as a whole needs a live test.

```sh
# run as root on the server; <tool> = the prefix of all your unit names
systemctl list-timers --all --no-legend '<tool>-*'            # nothing: no rollback is armed
systemctl list-units  --all --no-legend '<tool>-*'            # nothing: none has failed either
ls -A /run/<tool> 2>/dev/null                                 # nothing: no mark, no lock, no secret
ls -A /etc/sudoers.d                                          # README and 90-<admin>, nothing else
sshd -T -C user=root,host=x,addr=<any-address> \
  | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|allowusers) '
passwd -S root                                                # second field L
test -s /root/.ssh/authorized_keys && echo "root still has keys"
getent passwd ubuntu debian                                   # nothing
ss -Hltn                                                      # only the ports that you expect
iptables -S INPUT | head -1; iptables -S ufw-user-input       # -P INPUT DROP; only the ports that you expect
ip6tables -S INPUT | head -1; ip6tables -S ufw6-user-input    # the same for IPv6
ls -A /root /tmp /var/tmp                                     # no uploads, no *.rolled-back
```

From outside, once at the end: login as root and login with a password must both fail with `Permission denied (publickey)`, and a normal login must work before and after. (topic 1, "Check and undo for each item")

- Two design choices make this check simple: one prefix for all units, and one folder in `/run` for everything temporary. (inference)
- The check must know the difference between "left over" and "wanted". If the setup leaves a timer behind on purpose, give it another prefix than the temporary ones. (inference)

### Inferences

- The last line of a run should say what is open: "Open to the internet: 22/tcp (keys only), 443/tcp. Accounts that can log in: <admin>. Nothing temporary is left." It is short, and a user can check it.
- If a run stops half way, the message must name the open windows as well: "Password login is still open. Run again, or delete the server."

### Gaps

- The batch as a whole was not run.

## 10. Modes and profiles

### Takeaway

Four modes come almost free from "check, apply, verify": audit, plan, apply, verify. Two profiles are enough: "months" (the default) and "full" (everything of round 1). The core for a throwaway box is about 50 of 151 items. It is honest when the report also says what is *not* covered and names an end date.

### Cited Findings

**Modes**

| Mode | What it does | Changes the server? | Notes |
|---|---|---|---|
| audit | runs every check, prints one line per item | no | works on any server, also one that was not set up by this tool. Exit codes as in `terraform plan`: 0 all done, 2 something is not done, 1 could not finish. No negative logins in it: they count as attacks (topics 1, 22, 23). The report is a list of weak points: write it with mode 0600 and never send it anywhere |
| plan | audit plus "would do" and diffs | no | says "not known before step N" where it cannot know |
| apply | the run, with a final report | yes | begins and ends with the leftover check |
| verify | audit plus the tests from outside: negative logins, port test, optional `ssh-audit` | no | after the reboot; costs a few seconds of penalty at most |

**Why the audit first** (inference): it cannot break anything; it needs the connection, the runner and all checks, which is half of the later work; it can be tested against the recorded lab output; it is useful to people who set their server up by hand; and it is the acceptance test for every step that comes later.

**What belongs in the core?** Three questions per item (inference):

1. Does it close a way in that is attacked at scale, or does the box decay without it?
2. Does it work with nobody watching?
3. Is a failure of this item worse than "delete the server and make a new one"?

Two yes answers or more: core. The evidence for question 1 is in the topic 11 and 24 notes. In short: password guessing starts within minutes and goes on for ever; the one remote hole of 2026 that fits this box was in the kernel's TCP code (CVE-2026-98432), and only an updated kernel **plus a reboot** closes it.

| | Core ("months", default) | Left to "full" or never |
|---|---|---|
| 0, 1 | 0.1 2FA at the provider, 0.3 key, 0.5 release, 1.2 to 1.6 | 0.4 backup key: on a throwaway box a lost laptop means a new server |
| 2 | 2.1 to 2.7, 2.9; the two small repairs for the daily update run from the topic 3 notes | 2.8, 2.10 Pro, 2.11 Livepatch |
| 3 | 3.1 to 3.9, 3.11, 3.12, 3.17, 3.18 | 3.13 crypto list, 3.14, 3.15 `ssh-audit`, 3.16 port, 3.20 |
| 4 | 4.1, 4.3 to 4.8, 4.11; 4.13 (what listens) as a line of the leftover check | 4.9 `limit`, 4.12, 4.14 to 4.22 fail2ban and others |
| 5 | 5.1 swap on small machines, 5.6 time, 5.10 journal limit, 5.13 cloud-init off | the rest |
| 6, 7 | IPv6 test (6.8) and AppArmor (7.1) as checks; `net.mptcp.enabled=0` when topic 6 agrees | BBR (speed, not safety), sysctls, the rest of phase 7 |
| 8 | 8.1 to 8.6, 8.9, 8.10 | 8.7, 8.8, 8.11 |
| 9, 10 | nothing | alerts, heartbeat, uptime monitor, digest, backups. A backup of a box that Jerry can rebuild has no use |
| 11, 12 | 11.1 reboot test, 12.2 as an end date | 11.2 Lynis, 12.1 monthly review and the others |

That is 51 of the 151 items, plus three checks (4.13, 6.8, 7.1). On Ubuntu eight of them are only checks, because the image is already right (1.5, 1.6, 2.3, 2.9, 4.4, 4.5, 4.11, 5.6).

**A profile for a day or two?** Tempting, because the upgrade is the longest step. But an image can be months old, and then it has the kernel hole named above. An honest short profile is: access, firewall, Xray, and the upgrade plus reboot **only when the installed kernel is older than the one in the archive** (`apt-get -s full-upgrade` tells). Leave out swap, journal, automatic updates. Give it an end date of days. (inference)

**Smaller still?** Three simplifications to consider, each with its price (inference):

- *No own admin user:* keep the image's `ubuntu` or `debian` account, with your key. With `NOPASSWD` the key equals root in both cases. It saves 3.2 to 3.4 and 3.18 and removes most lockout risks. The price: images that only have root need the user anyway, so there would be two paths; a well-known name; and the cloud-init drift (section 3) hits this account.
- *No root lock:* `PermitRootLogin no` already closes root over SSH. The lock only matters on the web console.
- *No console password:* then the console is no way back. The answer to a lockout is a new server. For a box without data that is a fair answer, and it saves a secret. Say it clearly.

**What the final report should say**

```text
Done: 49. Not done: 0. Could not tell: 1 (IPv6 from outside).
Open to the internet: 22/tcp (keys only), 443/tcp.
Works by itself: security updates every day, reboot at 03:17 UTC when needed.
Does NOT work by itself: Xray stays at version <x>. Nobody is told when something breaks.
You trust: your provider, your laptop, Ubuntu, the Xray project, this tool.
Delete this server by <date>. Then run Jerry on a new one.
```

### Inferences

- **How much lockout safety is right for a throwaway box?** The free part always: order, validation, a fresh login before the old way closes. The timer for two steps: sshd and firewall. For everything else the honest way back is "delete and order again". It costs minutes and perhaps a new address, not data. So the console login (3.7) is a strict must only when somebody wants to keep the server.
- A profile should be a list of item numbers in one place, not `if` statements in the steps. Then the audit can show "not in this profile" as its own result.
- Every extra item is code that has to be right on four releases and stay right. That is the best argument for a small core.

### Gaps

- Topics 2, 3, 6 and 11 decide the single items. This table is a proposal on 2026-12-22.

## 11. Testing without breaking a real server

### Takeaway

Three layers. Fast tests on your machine (seconds) for everything that is text. Real validators and a second run in containers (a minute) for package and tool differences. Virtual machines from the official cloud images (minutes) for boot, SSH, firewall, kernel and lockouts. Each layer finds errors that the one before cannot see.

### Cited Findings

**Layer 1: no server at all**

- What to test: functions that build file contents and commands; parsers of outputs; the order of steps; "check says done, so apply is not called".
- *Fake runner:* an object with the same interface as the SSH runner that answers from a table (command to output and exit code). Recorded outputs of both Ubuntu releases are in the lab notes. Details, also a fake `ssh` program on the `PATH`: topic 15 notes, sections 12 and 13.
- *Golden files:* save the generated drop-ins in the repository. A test compares them, so every change shows as a diff in the review. (own knowledge)
- *Search for secrets:* a test that fails when the source holds a key-shaped string or a default password (topic 24).
- What it cannot find: that the recorded answer is out of date. Record again for every new image.

**Layer 2: containers**

- *Plain container per release, without systemd:* is `00-hardening.conf` valid for this sshd? `sshd -t`, `visudo -cf`, `nft -c`, `xray run -test` need no running system. (own knowledge; topic 1 did it with unpacked packages.) It also runs file and user steps twice. One trap, lab-tested here with nft 1.0.9: without the capability `NET_ADMIN` even a correct file fails (`cache initialization failed: Operation not permitted`, exit 1), so start the container with `--cap-add NET_ADMIN`. `visudo -cf -` works for any user and reads the rule from standard input.
- *Container with systemd:* the common image for Ansible tests starts with `docker run --detach --privileged --volume=/sys/fs/cgroup:/sys/fs/cgroup:rw --cgroupns=host geerlingguy/docker-ubuntu2404-ansible`. (verified: [README](https://github.com/geerlingguy/docker-ubuntu2404-ansible)) Podman has `--systemd=always`. (verified: [podman docs](https://github.com/containers/podman/blob/main/docs/source/markdown/options/systemd.md)) It is a privileged container: only for your own code.
- What it cannot do: own kernel, boot, cloud-init of a provider, serial console, GRUB, a real reboot. Sysctls and modules belong to the host.

**Layer 3: virtual machines**

| Target | Works on | Like a real VPS? | Console | Fast reset | Effort | State in December 2026 |
|---|---|---|---|---|---|---|
| Multipass 1.17 | Windows 10 and 11 (also Home), macOS, Linux | official images, own kernel, cloud-init file with `--cloud-init` | none found in the docs | snapshots | lowest: one command | active; 1.17.2 of 2026-11-19. Images: Ubuntu 24.04 and 26.04, Debian 13, Fedora ([images](https://github.com/canonical/multipass/blob/main/docs/reference/command-line-interface/images.md), [platforms](https://github.com/canonical/multipass/blob/main/docs/explanation/platform.md)) |
| QEMU with cloud images | Linux, WSL 2 | the best: root password, new instance ID, no key at first boot | yes, serial, can be scripted | overlay file, snapshots | highest at first, then a script | worked in this round without KVM |
| Incus | Linux only for the server. Windows and macOS have only the client | containers and VMs from one tool; the cloud variants have cloud-init | yes, `incus console` | snapshots | medium | needs kernel 6.12 and QEMU 8.2 or newer ([requirements](https://github.com/lxc/incus/blob/main/doc/requirements.md)). Kernel 6.8 of Ubuntu 24.04 is too old for the current version |
| Hyper-V | Windows Pro, Enterprise, Education, not Home | good with cloud images and a seed disk | yes | checkpoints | medium | part of Windows ([Microsoft](https://github.com/MicrosoftDocs/Virtualization-Documentation/blob/live/virtualization/hyper-v-on-windows/quick-start/enable-hyper-v.md), written for Windows 10) |
| Vagrant | all | boxes are not provider images | through VirtualBox | snapshots | – | **avoid**: last release 2.4.9 (August 2025); the public box registry is shut down on 2026-12-31 ([HashiCorp](https://www.hashicorp.com/en/blog/hcp-vagrant-deprecation-important-dates-and-migration-guidance)); Canonical has no boxes from 24.04 on ([Ubuntu](https://ubuntu.com/docs/public-images/public-images-explanation/vagrant/)) |
| Cloud server by the hour | any | it *is* the real thing: provider image, panel, network, IPv6 | web console | snapshot or rebuild | needs an account, token and clean-up | Hetzner CX23: 0.0088 euro per hour, without VAT and IPv4 ([price list of 2026-06-15](https://docs.hetzner.com/general/infrastructure-and-availability/price-adjustment/)). A test of one hour costs about a cent |

(verified through the linked pages and repositories, except the columns "effort" and "like a real VPS": inference)

- *Speed:* a container starts in a second or two. A virtual machine with KVM reaches its first SSH login in well under a minute, a cloud server in about a minute (both own knowledge). QEMU without KVM needed 2 to 4 minutes, and all setup steps with one reboot about 28 minutes (lab-tested, topic 22, 9d).
- *Reset:* throw the overlay file away, or go back to a snapshot. At a cloud provider "rebuild" puts the original image back on the same server and address, without a new order (own knowledge).

**The QEMU route as it ran in this round** (lab-tested, topics 22 and 23; the recipe is in `/home/user/lab/README-lab.md`, the start script in `/home/user/lab/22/boot.sh`, a scripted console in `/home/user/lab/23/bin/console.exp`)

- An overlay file over the official image, a second small disk with the cloud-init data, user-mode network with one forwarded port, serial console on a socket. 2 to 4 minutes to the first SSH login without KVM.
- It could imitate: root with a password, a forced password change, a missing default user, a new instance ID (change `instance-id` in the seed), a locked-out admin (log in on the serial console), a reboot.
- It cannot imitate: the provider's own network, firewall and panel, and real speed.
- Without a seed disk: `-smbios type=1,serial=ds='nocloud;s=http://10.0.2.2:8000/'` lets cloud-init fetch the data from a small web server on the host. (verified: [cloud-init's QEMU tutorial](https://docs.cloud-init.io/en/latest/tutorial/qemu.html))
- *Snapshots with memory* go back to "SSH is ready" in seconds. Tested here on an empty, paused machine with QEMU 8.2.2: `savevm` refuses while the seed disk is a writable raw file (`Device 'virtio1' is writable but does not support snapshots`). With `readonly=on` for the seed `savevm` and `loadvm` work. Not tried with a booted guest.
- *Pull the network cable:* `set_link <id> off` in the QEMU monitor. The command was accepted here; the effect on a running login needs a live test.

**Windows with WSL 2.** `nestedVirtualization` is `true` by default and only available on Windows 11. (verified: [wsl-config](https://github.com/MicrosoftDocs/WSL/blob/main/WSL/wsl-config.md)) Microsoft's WSL kernels 6.6 and 6.18 have KVM as modules for Intel and AMD. (verified: [kernel config](https://github.com/microsoft/WSL2-Linux-Kernel)) On Windows 10 there is no `/dev/kvm`. (verified: [issue 40735](https://github.com/microsoft/WSL/issues/40735)) To see if it works: `ls -l /dev/kvm`; then add your user to the group `kvm`. If it is missing: `nestedVirtualization=true` under `[wsl2]` in `%UserProfile%\.wslconfig`, then `wsl --shutdown`. A real run needs a live test. Without KVM everything still works, five to ten times slower (own estimate).

**Continuous integration with GitHub Actions**

- KVM works on the Linux runners. GitHub enabled it on the normal 2-core runners on 2024-04-02 and gives the needed device rule. (verified: [changelog](https://github.blog/changelog/2024-04-02-github-actions-hardware-accelerated-android-virtualization-now-available/)) Its documentation says about virtual machines inside a runner: "technically possible", but "not officially supported". (verified: [docs](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners)) So it can stop without notice. systemd's own project boots virtual machines there every night. (verified: [mkosi.yml](https://github.com/systemd/systemd/blob/main/.github/workflows/mkosi.yml))
- Runner size for public repositories: 4 cores, 16 GB; private: 2 cores, 8 GB. 14 GB of disk are promised in both. (verified, same docs) One virtual machine with 2 GB per job fits.
- Pin `ubuntu-24.04`. The name `ubuntu-latest` is moving to 26.04 at the moment, and two official pages disagree about it. (verified: docs and [runner-images](https://github.com/actions/runner-images))

A matrix over the four releases (**not run**; addresses of the Debian images: own knowledge):

```yaml
name: vm-test
on:
  schedule: [{cron: "17 4 * * 1"}]     # weekly: finds what a new image breaks
  workflow_dispatch:
permissions: {contents: read}
jobs:
  vm:
    runs-on: ubuntu-24.04
    timeout-minutes: 60
    strategy:
      fail-fast: false
      matrix:
        include:
          - {name: noble,    url: "https://cloud-images.ubuntu.com/noble/current/noble-server-cloudimg-amd64.img"}
          - {name: resolute, url: "https://cloud-images.ubuntu.com/resolute/current/resolute-server-cloudimg-amd64.img"}
          - {name: trixie,   url: "https://cloud.debian.org/images/cloud/trixie/latest/debian-13-genericcloud-amd64.qcow2"}
          - {name: bookworm, url: "https://cloud.debian.org/images/cloud/bookworm/latest/debian-12-genericcloud-amd64.qcow2"}
    steps:
      - uses: actions/checkout@<commit hash>
      - name: Give this user access to KVM
        run: |
          echo 'KERNEL=="kvm", GROUP="kvm", MODE="0666", OPTIONS+="static_node=kvm"' \
            | sudo tee /etc/udev/rules.d/99-kvm4all.rules
          sudo udevadm control --reload-rules
          sudo udevadm trigger --name-match=kvm
      - run: sudo apt-get update && sudo apt-get install -y qemu-system-x86 qemu-utils cloud-image-utils
      - run: curl -fsSLo base.img "${{ matrix.url }}"      # check it against SHA256SUMS or SHA512SUMS
      - run: ./tests/vm/run.sh base.img                    # boot, apply, apply again, audit, reboot, audit
```

Debian has three kinds of cloud image. `generic` and `genericcloud` contain cloud-init, `nocloud` does not. (verified: the [header page](https://ftp.gwdg.de/pub/debian/debian-cloud-image/cloud/HEADER.html) of a mirror) The name misleads: a NoCloud seed needs one of the first two.

**Assertion tools: write the checks yourself or take them?**

| Tool | How it looks at the server | State | Fit |
|---|---|---|---|
| Your own audit | your runner | – | needed anyway. It shares its mistakes with your steps |
| pytest-testinfra 10.2.2 | from the laptop over SSH, in Python | "currently not actively maintained" ([README](https://github.com/pytest-dev/pytest-testinfra)); last release March 2025 | works today; not something to build on |
| goss 0.4.10 | one program **on** the server, YAML file | one file of less than 10 MB ([goss](https://github.com/goss-org/goss)) | good inside a test machine. Not for real users: one more program from a third party |
| Cinc Auditor 7 with dev-sec baselines | from the laptop over SSH | free build of InSpec; linux-baseline 2.11.0 of September 2026, ssh-baseline 2.8.1 of August 2024 | an outside opinion in CI. See the correction above: ssh-baseline does not read drop-ins. Idea, needs a live test: save the output of `sshd -T` to a file and point the baseline's `sshd_custom_path` at it |
| `ssh-audit`, port scan, two negative logins | from outside, like an attacker | – | **the best second opinion**: they share no code with the tool |

**Which layer finds what?** The errors that the labs found, and the cheapest test that would have caught them:

| Error | Cheapest layer |
|---|---|
| `install … /dev/stdin` fails the second time on 26.04 | container of the release, run twice |
| `invaliduser` breaks sshd 10.2; algorithm names that a release does not know | container, `sshd -t` |
| a missing `-y`, a missing tool on a minimal image, `useradd` with a name that is taken | container, no terminal |
| the timer moves at `daemon-reload`; the port change needs `daemon-reload` and a socket restart | container with systemd, or VM |
| `systemctl restart xray` gives 0 with a bad config | container with systemd |
| redirect sysctl not on the real interface; `fq` missing after the reboot | VM with a reboot |
| cloud-init undoes the lockdown with a new instance ID | VM with a second seed |
| provider's password change at the first login; a locked-out admin | VM with a scripted console |
| provider firewall, IPv6 from outside, the panel | only a real cloud server |

**Robustness tests, from cheap to expensive**

1. Run twice: the second run reports zero changes.
2. Stop after step N, for every N, and run again (section 6).
3. Kill the tool in the middle of a step; close the laptop's connection; `set_link off` for a minute.
4. Reboot between two steps.
5. Fill the disk; block the mirror; hold the `apt` lock in a second session.
6. Boot with a new instance ID, then audit. Expect the drift to be reported.
7. Break each guard on purpose: no key installed, a typo in the user name, ufw without the SSH rule, a broken drop-in. The tool must refuse, or the timer must bring the login back. Look at the console while it happens.
8. Before a release: one full run on a real cloud server, one per release that you support. That is a few cents.

### Inferences

- *Shortest way on Windows:* containers in WSL 2 for layer 2, Multipass for layer 3 (every edition of Windows), and QEMU inside WSL 2 on Windows 11 when you need the console. On Linux: QEMU or Incus. On a Mac: Multipass; a Mac with an Apple chip runs the arm64 images, so the amd64 packages and the kernel stay untested there (own knowledge).
- Start with Multipass or QEMU by hand, then a script, then CI. A CI that nobody understands does not help.
- Keep one saved machine per release at the state "fresh, SSH ready". A test then starts in seconds.
- `fail-fast: false` matters: you want to know whether *all* releases break or one.
- A tool that people run on the internet as root should show the result of the weekly run in its README. That is more honest than a list of "supported" systems.

### Gaps

- Not run: the workflow, KVM in WSL 2, Multipass, Incus, snapshots of a booted machine.
- The console question for Multipass stays open. Without a console it cannot test lockouts from the inside, but a snapshot brings the machine back.

## 12. Keeping the tool alive

### Takeaway

Three things change under the tool: distribution images, package versions, and Xray. Pin what you install yourself. Ask the server what it can do and do not guess from a version number. Refuse releases that you never tested. Let a weekly test run tell you before the users do.

### Cited Findings

**Pin what does not come from the distribution.** That is only Xray: a fixed version and its SHA-256 in the source (topics 8 and 24). apt packages must *not* be pinned: their security updates are the point. (inference)

**Ask for the feature, not for the version.** The labs gave the reasons:

| Question | Do not | Do |
|---|---|---|
| Which `sudo`? | "26.04 has sudo-rs". It can be switched back | `sudo --version` |
| Does sshd know this option? | compare version strings: distributions port fixes back, and `invaliduser` exists only from OpenSSH 10.3 | `sshd -t -o '<option>'`, or `sshd -t` on the finished file |
| Is SSH started by a socket? | "Ubuntu yes, Debian no" | `systemctl is-enabled ssh.socket` |
| Is `jq`, `curl`, `unzip` there? | "it is in the server image": minimal images lack much | `command -v <tool>` |
| Is `/tmp` a tmpfs? | release name | `findmnt -n -o FSTYPE /tmp` |
| Is cloud-init active? | release or provider name | `cloud-init status --format json`, and the file `/etc/cloud/cloud-init.disabled` |
| Which user may log in? | provider name | try `root`, read the answer (topic 15, section 5: exit 142 on Ubuntu images) |
| Is it a container? | – | `systemd-detect-virt --container` |

(inference; the single commands were run in the labs)

**And still keep a list of releases.** A feature test finds a missing option. It does not find a changed meaning, for example a sysctl that no longer reaches the network card on 26.04. So: go on when `/etc/os-release` names a release that the weekly test covers. Otherwise stop with "not tested on this release", and offer a flag for people who know what they do. The audit may run anywhere. (inference)

**A new release step by step** (inference)

1. Run the audit on a fresh image of the new release. It shows what is different before you change any code.
2. Record the outputs for the fake runner.
3. Run the container tests, then the virtual machine tests, then one real server.
4. Only then add the release to the list. Remove releases that lost their support; print the date.

**The manual fallback.** Write three lines next to each step in the code: how to check it by hand, how to do it by hand, how to undo it. The tables "Check and undo" in the topic 1 notes and section 8 of the topic 15 notes have them ready. The tool can print these lines when a step fails. Three uses: the message for the user, the documentation, and the review by a stranger who wants to know what the tool does as root. (inference)

**The other half of "alive": the servers that are already out there.** They do not get new versions of the tool. That is right, because a way to update them would be a way in for whoever takes over the repository (topic 24). It means:

- What the setup leaves behind must work alone until the end date. So leave little: only things that the distribution itself maintains, plus Xray.
- No own scripts on the server when it can be avoided. An own script is code that nobody updates. The core profile of section 10 needs none after the last reboot.
- The end date is the update mechanism.

### Inferences

- State in the README for each release of the tool: tested images with date, Xray version, date of the last weekly run.

### Gaps

- `sshd -t -o` was run in the labs for one option only.

## 13. A possible order of work

### Takeaway

Start with what reads, then what writes files, then what can lock you out. Each stage is useful alone, and each stage gives the next one its test.

### Cited Findings

This is an option, not a plan for the author. (inference)

| Stage | Build | You can then | Test |
|---|---|---|---|
| 1 | the runner: one command over SSH, with a time limit and an honest result (topic 15) | run a command on a server and get the text back | fake `ssh`, then a virtual machine |
| 2 | host key, key, alias (topic 14) | connect safely | virtual machine with a root password |
| 3 | checks for all items and the audit report | look at any server | recorded outputs; compare with the lab's fresh images |
| 4 | the first harmless steps: journal limit, swap, time zone | change something, and see "changed" and then "unchanged" | run twice; stop in between |
| 5 | file helper with validation, sudo rule, admin user | – | containers of all releases |
| 6 | guard, timer, leftover check | – | virtual machine with a console; let the timer fire |
| 7 | SSH lockdown, firewall | close the doors | every lockout of section 5 on purpose |
| 8 | upgrade, detached; reboot; automatic updates | leave the box alone | a full run with a reboot, audit afterwards |
| 9 | Xray (V1's config builder already exists) | use it | topic 8 |
| 10 | final report, end date, weekly run in CI | give it to others | one real cloud server per release |

- Stages 1 to 3 already answer the wish "run a command, bring back the output", and nothing can be broken with them.
- Stage 4 is the place to learn check-apply-verify with steps that cannot lock anybody out.

### Inferences

- If time is short: stages 1, 2, 3, 5, 6, 7 and 8 are the security part. Stage 4 is practice.

### Gaps

- No effort estimate: it depends on the author's experience.

## For other topics

- **Topics 2 and 7 (firewall, network):** `iptables-apply` keeps the new rules when the terminal goes away; `netplan try` is killed and does not revert (tests in section 4). Do not recommend either for use inside a tool.
- **Topic 3 (updates):** the first upgrade comes after the lockdown. The check for a kernel older than the archive decides if a short-lived box may skip it.
- **Topic 5 (cloud-init):** its marks per instance are the reason why "done once" is not "still true".
- **Topic 10 (tools for auditing):** ssh-baseline ignores drop-in files. linux-baseline 2.11.0 is current.
- **Topic 12 (providers):** needed from there: which providers change the instance ID, force a password change, offer user-data, and bill by the hour. Vagrant boxes are no test for a provider image.
- **Topic 16 (other tools):** how they ask for input, whether they can run twice, what they leave behind.
- **Topic 20 (systemd):** two limits in one timer (`--on-active` and `--on-calendar`), `--collect`, and a rollback that survives a reboot (a real unit with `OnBootSec=`; own knowledge).
- **Topic 24 (attacker reads the source):** the weak points of this file are the timer (someone on the network path can cause a rollback) and any custom value that is visible from outside. Both are covered there.

## Not reached, and what needs a live test

- The systemd timer with both limits; `systemd-run --collect` after a failed rollback; the leftover batch as a whole.
- `netplan try` as a complete command with a lost connection. Only its waiting code was run here.
- `savevm` and `set_link` with a booted guest.
- The GitHub workflow, KVM inside WSL 2 on Windows 11, Multipass 1.17 on Windows, Incus.
- Cinc Auditor with `sshd_custom_path` pointing to saved `sshd -T` output.
- "Type the word from the console" as a proof of the console login.
- Everything on Debian: this round's labs ran Ubuntu only.
- Cisco's and VyOS's versions of "commit confirmed" were not read; Junos and the standard were enough.
- No real cloud server was used, so all times are from emulated machines.

**Tests that were run for this file** (all in private folders on the sandbox, nothing on the host was changed): the script `iptables-apply` from the 24.04 image with stand-ins for the two iptables programs; the waiting code of `netplan try` from both images; `savevm`, `loadvm` and `set_link` in the monitor of an empty, paused QEMU 8.2.2 machine; `nft -c` with and without `NET_ADMIN` in a private network namespace, and `visudo -cf -` as an unprivileged user; presence of tools in the unpacked images; HTTP answers of the two Ubuntu image addresses.
