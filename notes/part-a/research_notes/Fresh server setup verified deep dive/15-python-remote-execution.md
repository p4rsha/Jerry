# Running commands and moving files on a server over SSH from Python (topic 15)

Run of 2026-12-22, 14:08 to 14:50 UTC. Finished; the open points are at the end. All versions and dates are from that day.

Labels:

- **verified**: read in the linked source, or in the named source file or man page.
- **lab-tested**: run here, on one Linux machine, with no server involved (Python 3.13.18, OpenSSH 9.6p1 client, Pyright 1.1.414, GNU coreutils 9.4 and sudo 1.9.15p5 as in Ubuntu 24.04, and the programs of the Ubuntu 26.04 image in a scratch folder).
- **lab-tested (topic N notes)**: found by the lab runs of this round (22 = Ubuntu 24.04, 23 = Ubuntu 26.04, 21 = image defaults, 8 = Xray).
- **own knowledge**: not checked.

Nothing was run on macOS or Windows. Statements about them come from source code and documents.

## Summary for the report

- **Recommendation: start the system's own `ssh` with `subprocess`.** It fits best for one admin, one server and steps in sequence. It adds no dependency, uses the same alias, agent and pinned host key as the admin, and gets security fixes from the operating system. The price: you handle quoting, timeouts and exit code 255 yourself. Windows' built-in `ssh` has no connection sharing, so every call there is a new login. Fewer, larger calls soften that.
- **If you want a library: AsyncSSH, 2.25.0 or newer.** Five packages, complete types, reads `~/.ssh/config`, refuses unknown host keys, brings SFTP and a test server, and keeps one connection for many commands on Windows too. The price is `async` code. Paramiko is synchronous, but does not apply the config file, needs a pinned stub package, and cannot signal the remote command.
- **Not for this job:** Fabric (accepts unknown host keys by default), pyinfra (34 packages), Ansible (no Windows control machine).
- **The 431-second hang is explained.** `ConnectTimeout` ends before the login starts. During the login only `ServerAliveInterval` × `ServerAliveCountMax` counts, and `BatchMode=yes` on Ubuntu makes that 900 seconds. Set 15 and 3, and add a hard limit in Python for the whole process group.
- **Killing the local `ssh` does not stop the remote command.** Put `timeout` on the remote side. Run long steps as a systemd unit and poll it.
- **Exit code 255 has three meanings:** `ssh` failed, the command returned 255, or a signal killed the command. Treat it as "unknown" and run the check command. Exit code 0 is no proof either.
- **stdin:** closed (`DEVNULL`) unless you send something. Send scripts and secrets there, as bytes: in text mode Windows turns `\n` into `\r\n`, and `sh` breaks on it.
- **Quoting:** the remote shell parses the command once more. Use `shlex.join` for values, constant text for scripts, and `--` before the alias.
- **Two file traps.** Round 1 calls `install` atomic. It is not, on either release: it deletes the target first. And on 26.04 `… | sudo install … /dev/stdin <target>` works once and fails on the second run. Write a temporary file in the target folder, check it, then `mv`.
- **`check=True` leaks and hides.** The text of `CalledProcessError` contains the full command, but not stderr.
- **Variables written before `sudo` are dropped** (except `LC_*`). Use `sudo env NAME=value <command>`.
- **Reboot:** accept 0 and 255, close the shared connection, poll with `ControlPath=none`, compare the boot ID.
- **Tests:** a fake runner for the logic, a fake `ssh` program for the arguments, a local `sshd` or a VM for the rest.

## Corrections to round 1

- Round 1 (07-baselines-tools.md, item A9, point 4) said: "Atomic writes (`install -m MODE -o USER -g GROUP tmp dst`, or write a temp file then `mv`)." | Correct: only the second form is atomic, and only with the temporary file in the same folder. `install` deletes the target and then writes a new file, so for a moment there is no file or half a file. True for GNU 9.4 (24.04) and for the Rust version (26.04). | Source: lab-tested (`strace` of both), section 7.
- Round 1 (01-access-ssh.md, item 11) said: "Jerry should add `-o BatchMode=yes` on each call. Then ssh fails fast instead of hanging on a password, passphrase or host-key prompt." | Correct: true for prompts only. `BatchMode` does not limit a silent login or a slow command, and on Ubuntu and Debian clients it sets `ServerAliveInterval` to 300 (900 s with the default count of 3). What limits a hang is `ServerAliveInterval` with `ServerAliveCountMax` (round 1's alias has 30 × 3 = 90 s) plus a hard limit in the calling program. | Source: `ssh.c`, `sshconnect.c`, `packet.c` of 9.6p1 and 10.2p1; `ssh -G`; topic 23 notes, 4.5.
- Round 1 (04-system-basics.md, item 20) said: "the SSH command returns exit code 255 when the link drops. Then poll `ssh -o ConnectTimeout=5 -o BatchMode=yes vps true` every 10 seconds for up to 5 minutes." | Correct: accept 0 and 255. Close the shared connection first and poll with `-o ControlPath=none`, otherwise the poll talks to the old connection. Let the poll read the boot ID instead of `true`, because `true` also succeeds before the machine has gone down. Give each poll a hard limit. Allow 10 minutes. | Source: Ansible 2.22.1 `reboot.py`; topic 22 and 23 notes (232 s and 265 s, emulated); section 9.
- Round 1 (00-checklist.md, "Notes for Jerry's code") said: "Stay non-interactive: `DEBIAN_FRONTEND=noninteractive`, `NEEDRESTART_MODE=a`, `--force-confold`, `ssh -o BatchMode=yes`, `sudo -n`." | Correct, but not complete: add `-y`, a closed stdin and a time limit. The two variables must stand after `sudo` (`sudo env DEBIAN_FRONTEND=noninteractive … apt-get …`). In front of `sudo` they are dropped (`env_reset`). | Source: `/etc/sudoers` of both images; sudo-rs 0.2.13 `src/defaults/mod.rs`; topic 22 notes (`-y`, stdin).
- Round 1 (01-access-ssh.md, item 11, pitfalls) said: "`MaxSessions` (default 10) limits multiplexed sessions per connection; Jerry should not run more than a few commands in parallel over one master." | Correct and sharper: the session above the limit does not fail. The client prints `mux_client_request_session: session request failed: Session open refused by peer` on stderr and quietly opens a fresh connection of its own. So the risk is unplanned logins, which `ufw limit` counts. | Source: `mux.c`, `ssh.c` (9.6p1, 10.2p1).
- Round 1 (05-network-xray-runtime.md, 5.17) said: `cat > …/config.json.new && chown … && chmod …` as one chain | Correct, with one gap: when the connection breaks during the upload, `cat` sees a normal end of file and the chain goes on with half a file. Compare a hash before the `mv`. (The topic 8 notes correct the `.new` name.) | Source: own inference from `session.c`; the hash check is lab-tested, section 7.
- Round 1 (07-baselines-tools.md, A9, "Middle ground") said: pyinfra "is a library Jerry could call, and it needs no agent." | Correct, but the cost is missing: 34 packages including gevent, parts of the API untyped under Pyright strict, and unknown host keys accepted on first contact by default. | Source: PyPI, lab-tested, section 1.
- Confirmed: a new `/proc/sys/kernel/random/boot_id` proves a reboot (04-system-basics.md, item 20, own knowledge there). | Source: Ansible `reboot.py`; topic 22 and 23 notes.
- Confirmed: `MaxSessions` is 10 by default (01-access-ssh.md, item 11). | Source: `sshd_config(5)` of both releases.
- Confirmed: OpenSSH 10.1 and newer print a post-quantum warning on stderr (01-access-ssh.md, item 11). | Source: `sshconnect.c` of 10.2p1.
- Confirmed: `sudo -n` fails instead of waiting, also with sudo-rs (01-access-ssh.md, item 9). | Source: sudo-rs 0.2.13, `src/sudo/pipeline.rs`.
- Confirmed: Ansible needs Linux, macOS or WSL as control machine (07-baselines-tools.md, A9). | Source: Ansible 2.22 installation guide.

## Checklist rows

1.2 | Verify and pin the host key before the first command | must | once | human | value: `known_hosts` line | verified | With a library: never `AutoAddPolicy` (Paramiko) or `known_hosts=None` (AsyncSSH).
2.1 | First full upgrade, non-interactive | must | once | script | command: `sudo env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y …`, as a named systemd unit | verified (variables), lab-tested (topic 22 notes: `-y`, 722 s emulated) | Too long for a plain call. Start it detached, then poll.
3.7 | Fresh-session test | must | once | script | command: `ssh -o ControlPath=none … <alias> 'sudo -n true'` | verified | Needs its own hard time limit: a banned client hung for 431 s (topic 23 notes).
3.8 | Rollback timer before risky changes | rec | ongoing | script | command: `systemd-run --unit=<name> --on-active=5min …` | verified (man page) | A fixed unit name lets a later, separate SSH call stop it. It does not depend on the SSH session.
8.9 | Config deploy | must | ongoing | script | file + command | lab-tested (upload, hash, `mv`) | Temporary file in the same folder, hash check, `xray run -test`, `mv`. Not `install /dev/stdin`.
11.1 | Reboot test | must | ongoing | script | command: boot ID before and after | verified, lab-tested (topics 22, 23 notes) | Poll with `ControlPath=none`, limit 10 minutes.
12.9 | Re-check after a release upgrade | rec | ongoing | human | nothing | lab-tested | Also re-test file placement and `sudo` options: 26.04 has other programs for both.
NEW | The same protective `ssh` options on every automated call | must | ongoing | built-in | command | verified | `BatchMode=yes`, `ConnectTimeout=15`, `ServerAliveInterval=15`, `ServerAliveCountMax=3`, `-T`, `--`. Section 2.
NEW | Hard time limit per call, for the whole process group | must | ongoing | script | nothing | lab-tested | `subprocess.run(timeout=)` alone leaves grandchildren alive.
NEW | stdin closed by default | must | ongoing | script | nothing | lab-tested | `stdin=DEVNULL`, or exactly the bytes to send.
NEW | Time limit on the remote side too | rec | ongoing | script | command: `sudo timeout -k 10 <seconds> <command>` | verified, lab-tested (the order) | Killing the local `ssh` leaves the remote command running. `timeout` must stand after `sudo`.
NEW | Exit code 255 means "outcome unknown" | must | ongoing | script | nothing | verified | Run the check command before any retry.
NEW | A check command after every step | must | ongoing | script | command | lab-tested (topics 8, 22 notes) | Three answers: yes, no, could not tell.
NEW | Place files by temporary file, check and `mv` | must | ongoing | script | command | lab-tested | `install` is not atomic and has a new trap on 26.04.
NEW | Secrets only on stdin; never in arguments, logs or error texts | must | ongoing | script | nothing | lab-tested | `CalledProcessError` prints the whole command.
NEW | Long steps as a named systemd unit, polled | rec | ongoing | script | command: `systemd-run --unit=<name> …` | verified (man page), needs a live test | Survives a broken connection.
NEW | `apt-get update --error-on=any` | rec | ongoing | script | command | verified (man page, both releases) | Without it, download errors can end with exit code 0.
NEW | A log of every run on the laptop, with secrets removed | rec | ongoing | script | file | own knowledge | Command, exit code, duration, output.
NEW | A fake runner and a recording runner for tests | rec | once | script | nothing | lab-tested (types) | Section 12.

## 1. The options compared

### Takeaway

Two options fit a small typed tool: the system `ssh`, and AsyncSSH. Paramiko is third. The others solve a larger problem (many servers, ready-made operations) and bring their size with them.

### Cited Findings

**Versions, licence, weight** (verified: `https://pypi.org/pypi/<name>/json`, read on 2026-12-22; package counts from `uv pip compile` for Linux x86-64, macOS arm64 and Windows x86-64; types lab-tested with Pyright 1.1.414, strict)

| Option | Version, date | Releases in 12 months | Licence | Packages | Types in strict mode | Windows as client |
|---|---|---|---|---|---|---|
| A. System `ssh` | part of the OS | with the OS | BSD style | 0 | `CompletedProcess[str]`, clean | yes, no sharing |
| B. [Paramiko](https://pypi.org/project/paramiko/) | 5.1.0, 2026-10-18 | 3 | LGPL-2.1 | 7 | none inside; stub package, see below | yes |
| C. [AsyncSSH](https://pypi.org/project/asyncssh/) | 2.25.0, 2026-12-19 | 6 | EPL-2.0 or GPL-2.0+ | 5 | complete, 0 errors | yes |
| D. [Fabric](https://pypi.org/project/fabric/) | 3.2.3, 2026-04-06 | 1 (before that: 2023-08-31) | BSD | 11 | none | yes |
| E. [pyinfra](https://pypi.org/project/pyinfra/) | 3.11.3, 2026-12-02 | 12 | MIT | 34 | partly, 2 errors in a small sample | yes |
| F. [ansible-core](https://pypi.org/project/ansible-core/) with [ansible-runner](https://pypi.org/project/ansible-runner/) | 2.22.1, 2026-11-30, with 2.4.3, 2026-03-16 | not counted | GPL-3.0+, Apache-2.0 | 9 + 7 | none (runner) | **no**, WSL only |

All of B to F install with Python 3.13. ansible-core 2.22 needs at least 3.13. The licences of B to E allow a normal import from a program with another licence. The GPL of ansible-core matters if you import it, not if you start its commands. (own knowledge, not legal advice)

One line each for the rest:

- **parallel-ssh** 2.16.0.post1 (2025-10-14, LGPL-2.1) with **ssh2-python** 1.2.0.post1: made for hundreds of hosts at once. No release for 14 months, no macOS arm64 wheel for Python 3.13, no types, and nothing about host keys in its Python code.
- **plumbum** 2.0.2 (2026-07-22, MIT, no dependencies, typed): shell-like syntax in Python. Its `SshMachine` drives the system `ssh`, so it has the limits of option A and hides them.
- **mitogen** 0.3.55 (2026-11-17, BSD-3-Clause): runs Python code on the server through SSH. It needs Python there and has no types. Mainly used to speed up Ansible.

**Security advisories** (verified: the `vulnerabilities` list of older versions in the PyPI JSON; the GitHub advisory pages could not be opened from here)

| Package | Advisories, fixed in |
|---|---|
| Paramiko | CVE-2023-48795 "Terrapin" (3.4.0); CVE-2026-44405, SHA-1 in the RSA code (5.0.0). None listed for 5.x. |
| AsyncSSH | CVE-2023-46445 and -46446 (2.14.1); Terrapin (2.14.2); CVE-2026-54591, a hostile server could write files on an SCP client (2.23.1); CVE-2026-62949, a hang through a packet size of 0 (2.24.0). |
| cryptography (used by B and C) | CVE-2026-69247, -69248, -69249 (49 and 50); GHSA-537c-gmf6-5ccf (48.0.1). |
| ansible-core | CVE-2024-11079 (2.18.1), CVE-2026-11332 (2.20.7, 2.21.1). |
| ansible-runner | CVE-2021-3701, -3702, -4041 (2.1.0). |
| Fabric, Invoke, pyinfra, parallel-ssh, plumbum, mitogen | None listed. |

- The [AsyncSSH changelog](https://raw.githubusercontent.com/ronf/asyncssh/develop/docs/changes.rst) lists more security fixes in 2.24.1, 2.24.2 and 2.25.0 without an advisory number: path tricks in SFTP and SCP, argument injection through `ProxyCommand`, revoked keys in `known_hosts`, host patterns and upper case. So require `>=2.25.0` and watch the releases. (verified)
- With option A such fixes arrive through the operating system. With B or C they arrive when you update your lock file. (own inference)
- Paramiko, Fabric and Invoke share one main maintainer. AsyncSSH has one main maintainer too. Both are active, but that is a risk to know. (own knowledge)

**Paramiko in detail**

- `SSHClient` does not read `~/.ssh/config`. There is a separate `SSHConfig` parser. It ignores `Include` lines without a message: a `User` from an included file was simply missing. It parses `HostKeyAlias` and `UserKnownHostsFile`, but you have to apply them yourself. (lab-tested)
- Default for unknown host keys: `RejectPolicy`, a refusal. (verified: [client docs](https://docs.paramiko.org/en/stable/api/client.html))
- **Why `AutoAddPolicy` is a trap.** It accepts every unknown key without a word. It also defeats the check for a *changed* key, because that check works only when the old key was loaded first (`load_system_host_keys()` or `load_host_keys(<file>)`). Code that sets `AutoAddPolicy` and loads nothing sees every connection as a "first contact". An attacker in the middle is then never noticed. (verified: `paramiko/client.py`)
- Key exchange: `mlkem768x25519-sha256` first (new in 5.1.0), then curve25519 under its older name, the NIST curves and group exchange. No `sntrup761`. Login keys: ed25519, ECDSA, RSA. No FIDO (`sk`) keys. (lab-tested: list of defaults)
- Agents: `SSH_AUTH_SOCK`, Windows' OpenSSH agent pipe, Pageant. (verified: `paramiko/agent.py`, `win_openssh.py`)
- `exec_command(timeout=…)` limits each single read, not the command. `recv_exit_status()` waits without a limit, and its docs warn that it can hang for ever when the output is not read first. There is no function to signal the remote command. (verified: `paramiko/channel.py`)
- Types: no `py.typed`. The newest stub package, `types-paramiko` 5.1.0.20261125, gives two "partially unknown" errors in strict mode (`connect`, `exec_command`). Version 5.1.0.20261030 gives none. Pin that one. (lab-tested)

**AsyncSSH in detail**

- Reads `~/.ssh/config` by itself: `Include`, `HostKeyAlias`, `UserKnownHostsFile`, `User`, `Port`, `IdentityFile` all worked. It ignores options that it does not know, without a message: `ControlMaster`, `ControlPath`, `ControlPersist`, `StrictHostKeyChecking`, `BatchMode`. (lab-tested)
- Default for unknown host keys: refusal, checked against `~/.ssh/known_hosts`. **`known_hosts=None` switches the check off.** The docs say about it: "that's not recommended as it makes the connection vulnerable to a man-in-the-middle attack". (verified: [AsyncSSH docs](https://asyncssh.readthedocs.io/en/latest/))
- Key exchange: `mlkem768x25519-sha256` and two more ML-KEM hybrids, then curve25519. `sntrup761` only with the extra library `liboqs`. FIDO keys with the extra `fido2`. (lab-tested: list of defaults)
- Agents: `SSH_AUTH_SOCK`, Windows' OpenSSH agent pipe; Pageant with `pywin32`. (verified: `asyncssh/agent.py`, `agent_win32.py`)
- `conn.run(command, timeout=…)` raises a timeout error, but does not stop the remote command. `process.terminate()` and `process.kill()` send a real signal request, which OpenSSH's server accepts. (verified: `asyncssh/process.py`; `session.c` of OpenSSH)
- The result has `exit_status` (`int | None`; −1 after a signal), `exit_signal` and `returncode` (negative signal number, as in `subprocess`). `None` means that no status arrived. `stdout` is typed `bytes | str | None`, so strict mode asks for one check. (verified: `asyncssh/process.py`; types lab-tested)

**Key exchange with the two Ubuntu releases** (verified: release notes [9.0](https://www.openssh.com/txt/release-9.0), [9.9](https://www.openssh.com/txt/release-9.9), [10.0](https://www.openssh.com/txt/release-10.0); default lists lab-tested)

| Client | Server 24.04 (OpenSSH 9.6: `sntrup761` only) | Server 26.04 (OpenSSH 10.2: `sntrup761` and ML-KEM) |
|---|---|---|
| System `ssh` 9.0 or newer | post-quantum | post-quantum |
| Paramiko 5.1.0, AsyncSSH 2.25.0 | **curve25519**, not post-quantum | post-quantum (ML-KEM) |

curve25519 is safe against today's attackers. The difference matters only if somebody records the traffic now and decrypts it in many years. The key exchange lists in round 1's sshd drop-ins contain names that both libraries know, so they can connect. (verified: 01-access-ssh.md, item 18)

**Fabric, pyinfra, Ansible**

- Fabric 3.2.3 sets `AutoAddPolicy` in `connection.py` (line 458) and loads no `known_hosts` file. So by default it does not check host keys at all. (verified)
- pyinfra accepts unknown keys on first contact (`accept-new`) by default. (verified: `connectors/ssh.py`) Its docs call the API mode "mostly stable" (verified: [API docs](https://docs.pyinfra.com/en/3.x/api/)). It is built on `gevent`. Its command line replaces parts of the standard library at start (`monkey.patch_all()`). (verified: `pyinfra_cli/__init__.py`)
- "Windows without WSL is not natively supported as a control node" (verified: [Ansible installation guide](https://docs.ansible.com/ansible/latest/installation_guide/intro_installation.html)). The connection plugin imports `fcntl` and `pty`, which do not exist on Windows. (verified: `ssh.py`)

### Inferences

**Three ways to use option A**

| Way | Speed | Risk |
|---|---|---|
| A1. One `ssh` process per command, no sharing | A full login each time: 2.5 to 13 s in the emulated labs. Topic 14 counts about nine round trips. | Simple, and the same on every system. The sixth call within 30 s hits `ufw limit`. |
| A2. One process per command, shared connection (`ControlMaster auto`) | 0.2 s per command (topic 22, 23 notes) | Not on native Windows. Hides sshd changes. A dead master makes all calls wait. |
| A3. One long-lived `ssh <alias> sh` process that you feed with commands | Fast everywhere | You must invent a protocol: random end markers, exit codes in the stream, two pipes read at the same time. One hang or one `exit` ends everything, and state (`cd`, variables) leaks from step to step. |

A3 looks attractive for Windows. But a library does the same job properly, with channels, so A3 is not worth building.

**Fit**

- A fits a tool that you write to learn: every call can be copied into a terminal and tried by hand.
- C fits if speed on Windows, live output or real remote signals become important.
- B fits if you want a library without `async` and accept the extra work on config and types.
- One case speaks for a library even next to option A: the very first login, when the provider gives you only an address and a root password. Both libraries take the password as an argument (verified: `paramiko/client.py`, `asyncssh/connection.py`). The system `ssh` needs an askpass helper for that. The host key must be verified **before** the password is sent, with any of them. Topic 14 compares the ways to do the first login. Adding a dependency for one single call is a high price, though.

### Gaps

- No speed comparison over a real connection. All numbers are from emulated labs.
- The advisory texts on GitHub were not readable. Only the PyPI copies were used.

## 2. Traps of the system `ssh`

### Takeaway

Pass a list, put `--` before the alias, pass one string as the remote command, and build that string with `shlex.join`. Send whole scripts and all secrets on stdin, as bytes.

### Cited Findings

**The command is parsed twice.** `ssh` joins all words after the alias with spaces into one string. The login shell on the server parses that string again. (verified: `ssh.c`, `session.c`)

```python
["ssh", *OPTS, "--", alias, shlex.join(["printf", "%s", value])]  # value arrives intact
["ssh", *OPTS, "--", alias, "printf", "%s", value]                # the remote shell parses value
```

- `shlex.join(["printf", "%s|", "a b", "$HOME", "x;id -u"])` arrived unchanged. (lab-tested with `sh -c` as the stand-in for the remote shell)
- `shlex.join` also quotes what you may want the shell to act on: `|`, `>`, `&&`, `*`, `~`. Those must stand outside. (lab-tested)
- `command.split()`, as V1's function does it, breaks quotes: `'echo "b c" d'.split()` gives four words with the quote signs in them. `shlex.split` gives three. For the remote side you need neither: pass the string on as it is. (lab-tested)
- `sudo sh -c '<text>'` is one more level of quoting. A script on stdin avoids it. (lab-tested)
- `shlex` is "only designed for Unix shells" (verified: [shlex docs](https://docs.python.org/3.13/library/shlex.html)). That is right for the remote side. For the local side pass a list; Python builds the Windows command line from it.

**Scripts on stdin** (`ssh <alias> 'sh -s'`, `'bash -s'`, `'sudo -n sh -s'`)

- The script needs no quoting at all. Values go in as arguments: `sh -s -- <quoted value>` makes them `$1`, `$2`. (lab-tested)
- **A command inside the script can eat the rest of the script**, because both read the same stdin. `bash` loses the rest at once. `dash` reads ahead, so a small script worked and one of 24.8 KB failed. The exit code was 0 in both cases. (lab-tested)
- **A broken connection cuts the script**, and the shell runs the first part. (lab-tested with a truncated file)
- One pattern cures both: define a function, then call it on the last line.

```sh
main() {
  set -eu
  # ... steps ...
}
main </dev/null
```

  A cut-off script is then a syntax error (exit 2) before anything has run, and the commands inside get an empty stdin. (lab-tested)
- `/bin/sh` is `dash` on both releases. `set -o pipefail` works in `dash` on 26.04, but not on 24.04. It works in `bash` on both. `<<<` works only in `bash`. (lab-tested; `<<<` topic 22 notes) Debian's `dash` has `pipefail` since 0.5.12-7. (verified: package changelog)
- A script with Windows line endings fails with `sh: 1: set: Illegal option -`, exit 2. (lab-tested)

**Text mode on Windows adds such line endings by itself.** With `text=True` and `input="…"`, Python on Windows writes through a text layer that turns `\n` into `\r\n`. On Linux and macOS it does not. So pass `input=script.encode()` and leave `text` off for calls with input. (verified: [`subprocess.py`, 3.13](https://github.com/python/cpython/blob/3.13/Lib/subprocess.py))

**Secrets**

- Anything in an argument is visible in `ps` on both machines and may land in logs (`sudo` logs its command line). stdin is not. (own knowledge)
- `str(CalledProcessError)` contains the full command and leaves out stderr: `Command '['sh', '-c', '…']' returned non-zero exit status 3.` So `check=True` can print a secret and still hides the reason, which is in `error.stderr`. `TimeoutExpired` prints the command too. (lab-tested)

**Options that every automated call should have**

| Option | Why |
|---|---|
| `-o BatchMode=yes` | No prompts. `ssh` asks on `/dev/tty`, so a closed stdin does not prevent a prompt. (verified: `readpass.c`) |
| `-o ConnectTimeout=15 -o ServerAliveInterval=15 -o ServerAliveCountMax=3` | Section 3. |
| `-T` | No terminal, even if the config says `RequestTTY`. With a terminal, stdout and stderr are mixed and `\n` becomes `\r\n`. (own knowledge) |
| `-o ClearAllForwardings=yes -x -o PermitLocalCommand=no -o RemoteCommand=none` | Removes side effects of the admin's own config. OpenSSH's `scp` passes these, and `RequestTTY=no`, to its own `ssh`. (verified: `scp.c`, 9.6p1 and 10.2p1) A `RemoteCommand` in the alias otherwise ends in `Cannot execute command-line and remote command.` (verified: `ssh.c`) |
| `--` before the alias | See the next point. |

**Option injection.** A host name that starts with `-` is read as an option. `-oProxyCommand=<program>` as a "host" would run a program on the laptop. With `--` in front, `ssh` answers `hostname contains invalid characters`. Options are even read *after* the host name (`ssh <alias> -p 2200` changes the port), so `--` must stand before the alias. (lab-tested with `ssh -G`)

**A mistyped alias is not an error.** `ssh -G <typo>` shows the typo as the host name and your local user name. The tool then tries to reach a machine with that name. Check first that `ssh -G <alias>` gives the expected `hostname` and `user`. (lab-tested)

**Output**

- Keep stdout and stderr apart. stderr also carries messages of the local client, for example the post-quantum warning since 10.1. Decide by the exit code and by stdout, never by "stderr is empty". (verified: `sshconnect.c`, 10.2p1) Do not silence `ssh` with `-q` or `LogLevel=ERROR`: that hides the reason of a failure (topic 14 notes).
- Start files of the shell (`.bashrc`) can print to stdout before your command does. If you parse the output, let the script print a marker line first and read only what follows. (topic 14 notes)
- With `text=True`, one invalid byte in the output raises `UnicodeDecodeError` and the result is lost. Pass `encoding="utf-8", errors="replace"` (or `"backslashreplace"`). Text mode also turns a single `\r`, as progress bars use it, into a new line. (lab-tested)
- `capture_output` keeps everything in memory (verified: [subprocess docs](https://docs.python.org/3.13/library/subprocess.html)). For logs, set a limit on the server: `journalctl -n 200`, `tail -c 100000`.
- The Ubuntu client sends the laptop's language settings (`SendEnv LANG LC_*`; 26.04 adds `COLORTERM NO_COLOR`), and that can change the text of messages. (verified: `/etc/ssh/ssh_config` of both images) Put `export LC_ALL=C.UTF-8` in front of scripts whose output you parse.

**Exit code 255**

`ssh` "exits with the exit status of the remote command or with 255 if an error occurred." (verified: `ssh(1)`) In fact there are three cases:

1. `ssh` itself failed: no connection, wrong host key, no login, connection lost.
2. The remote command returned 255 by itself. `sshd -t` with a bad file does that. (lab-tested, topic 21 notes)
3. A signal killed the remote command. The server reports that in a separate message (`exit-signal`), which the client does not use for its exit code. The status stays at its start value and becomes 255. (verified: `clientloop.c`, `ssh.c`) The labs hit this with `pkill -f <pattern>`: the pattern also matched the remote shell that ran it. (topic 22 notes)

For case 3, keep a shell between, so that the signal becomes a normal number: `<command>; exit $?` gives 137 for a command killed with SIGKILL. Without the `exit $?`, `bash` replaces itself with a single command, and there is no shell left that could translate the signal. (lab-tested with `bash -c`) It does not help when the shell itself is hit, as with `pkill -f`. Send such a script on stdin, where its text is not part of a command line. For all three cases, let the script print a last line like `<random-marker> <status>`. If the marker is missing, the command did not finish. Ansible does this for `sudo` (section 14).

### Inferences

- Do not carry `run_subprocess(command: str)` over to the remote side by putting `"ssh <alias> "` in front of the string. `.split()` then cuts the remote command into words, and `ssh` joins them again without the quotes. It works for `uname -a` and fails on the first value with a space.
- Three kinds of commands cover everything: a list of words, a constant script, and a constant script with values as arguments. Section 12 shows how the type checker can keep them apart.

### Gaps

- Quoting was tested with a local shell, not through a real SSH login. The rule is the same, because sshd runs `<login shell> -c <string>` (verified: `session.c`).

## 3. Timeouts

### Takeaway

Use three limits: the options of `ssh` for the network, a hard limit in Python for the local process, and `timeout` on the server for the remote command. Each one catches what the others cannot.

### Cited Findings

**Why the client hung for 431 seconds in the 26.04 lab** (topic 23 notes, 4.5: `BatchMode=yes`, `ConnectTimeout=15`; the server had closed the connection, but the client never got the packets)

- The man page says that `ConnectTimeout` also covers the "initial SSH protocol handshake and key exchange". In the code of 9.6p1 and 10.2p1 it ends after the TCP connect and the exchange of the version lines. (verified: `timeout_ms` is used only in `ssh_connect` and `kex_exchange_identification`; topic 14 found the same)
- After that, each wait for a packet is limited to `ServerAliveInterval` × `ServerAliveCountMax` seconds, also during the login. (verified: `ssh.c`, call of `ssh_packet_set_timeout`; `packet.c`)
- The Debian and Ubuntu client sets `ServerAliveInterval` to 300 when `BatchMode=yes` is given. 300 × 3 = 900 seconds. So the client would have given up after 15 minutes. (lab-tested: `ssh -G`; verified: `ssh_config(5)`) Without `BatchMode`, and on other systems, the default is 0, which means no limit.
- With 15 and 3 it ends after 45 seconds. The topic 14 notes (section 8) have the full table of phases.

**`subprocess.run(timeout=…)`** (lab-tested on Linux, Python 3.13)

| Case | Result |
|---|---|
| Child runs too long | `TimeoutExpired` after the set time. The child gets SIGKILL. |
| The child has a child of its own | The grandchild **keeps running**. |
| The docs' recipe: `kill()`, then `communicate()` | Waited 4.25 s for the grandchild, which still held the pipe. |
| `start_new_session=True`, then `os.killpg(process.pid, SIGTERM)` | Both ended at once, return code −15. |
| The command ends well, but left a background process that holds stdout | `run()` waits for that process, or reports a timeout although the command succeeded. |
| Partial output | In `error.stdout`, as **`bytes`** even with `text=True`. |

- When does `ssh` have children? With `ProxyCommand` and `ProxyJump`, and with `ControlPersist`. The persistent master calls `daemon()`, which gives it a session of its own, so `killpg` does not hit it. (verified: `ssh.c`, `control_persist_detach`)
- An older problem is gone: the persistent master kept stderr open, so a caller that captured stderr never returned. Since 7.3 the master moves stderr to `/dev/null`, except with `-v`. So do not combine `-v`, captured output and `ControlPersist`. (verified: [release notes 7.3](https://www.openssh.com/txt/release-7.3), `ssh.c`)

**By system**

| | Linux, macOS | Windows |
|---|---|---|
| End one process | `kill()` = SIGKILL | `kill()` = `TerminateProcess` |
| End the group | `start_new_session=True` and `os.killpg` | Not available; `start_new_session` is ignored (verified: `subprocess.py`). `taskkill /T /F /PID <pid>` ends a process tree (own knowledge). |
| After a timeout, `run()` … | waits for the child only | calls `communicate()` once more, so a grandchild that holds the pipe can block it (verified: `subprocess.py`) |
| Ctrl-C with `start_new_session=True` | reaches only Python, so end the group yourself | reaches both (own knowledge) |

- `start_new_session=True` has a second effect on Linux and macOS: `ssh` has no terminal any more, so it cannot ask on `/dev/tty`. (verified: `readpass.c`) Keep `BatchMode=yes` anyway.
- `os.killpg` and `signal.SIGKILL` do not exist on Windows. Pyright reports that only when it checks for Windows (`--pythonplatform Windows`). A branch on `sys.platform == "win32"` satisfies all three platform settings. (lab-tested)

**What happens on the server when the local `ssh` dies** (verified: `session.c`, `mux.c`, 9.6p1 and 10.2p1)

| | Without a terminal (`-T`) | With a terminal (`-t`) |
|---|---|---|
| Own connection | The command **keeps running**. Its pipes are closed. It ends when it is done, or when it writes and gets "broken pipe". | The terminal is closed and the command gets SIGHUP. |
| Shared connection | The same. The connection and the other sessions stay up. | The same. |

- So after a local timeout `apt-get` may still run and hold its lock. That is good for `apt` (killing it half-way is worse) and bad for a retry.
- `ssh` has no way to send a signal to the remote command. The protocol has one, and sshd accepts it, but only for processes of the login user. (verified: `session.c`)

**A limit on the server**

- `timeout -k 10 600 <command>`: SIGTERM after 600 s, SIGKILL 10 s later. Exit code 124 on a timeout, 137 after SIGKILL, 125 to 127 for start problems. (verified: `timeout(1)`; 124 lab-tested with the Rust version of 26.04)
- **Put it behind `sudo`:** `sudo -n timeout -k 10 600 <command>`. The other order (`timeout … sudo …`) works for the first signal, because `sudo` passes SIGTERM on. But SIGKILL ends only `sudo`, and the root command keeps running without any limit. (lab-tested as a normal user with classic sudo 1.9.15p5, the version of 24.04; for sudo-rs verified in the source: `src/exec/no_pty.rs` passes SIGTERM on, and nobody can pass SIGKILL on)
- `systemd-run -p RuntimeMaxSec=600 …` does the same for a unit with all its processes. (verified: `systemd-run(1)`, `systemd.service(5)`)

### Inferences

- The local limit must be the largest: the network limits (15 + 45 s), plus the remote limit, plus a margin. Otherwise the local one fires first and you lose the exact reason.
- After a local timeout the state is "unknown", not "failed". Run the check command of that step, as with 255.
- Give each step its own limit. A check needs 60 s, an `apt-get install` 15 minutes.

### Gaps

- No test on macOS or Windows.
- What happens on the server after a local kill was read in the source, not tried.

## 4. Standard input

### Takeaway

Decide for each call: no input (`stdin=subprocess.DEVNULL`), or exactly these bytes (`input=…`). Never let the remote command inherit the terminal or an open pipe.

### Cited Findings

- If you pass nothing, the child inherits stdin (verified: [subprocess docs](https://docs.python.org/3.13/library/subprocess.html)). `ssh` then sends to the remote command whatever is typed in the terminal.
- `apt-get` without `-y`: with an empty stdin it prints `Do you want to continue? [Y/n] Abort.` and exits 1. With an open stdin it waits for ever. (lab-tested, topic 22 notes) A hang is worse than an error, so close stdin.
- `cat` with an inherited open pipe hung until the timeout. With `DEVNULL` or `input=b""` it ended at once. (lab-tested)
- `ssh -n` does the same as `stdin=DEVNULL`: "Redirects stdin from /dev/null". (verified: `ssh(1)`) One of the two is enough. Never use `-n` on a call that sends a script or a file: the remote side gets nothing, and `cat > <file>` leaves an empty file with exit code 0.
- `input=` and `stdin=` together raise `ValueError`. (lab-tested)
- A program that ends without reading its input is no problem for `run(input=…)`: 5 MB to `true` gave exit code 0. (lab-tested)

### Inferences

- An empty stdin does not replace `-y`, `DEBIAN_FRONTEND=noninteractive` and `sudo -n`. It only turns a hang into an error.

### Gaps

- None.

## 5. Exit codes that lie, and commands to trust

### Takeaway

The exit code of a change says "the command ran". Only a separate check says "the state is right". Give each check three answers: yes, no, could not tell.

### Cited Findings

**Exit code 0 that means little**

| Command | What happened | Source |
|---|---|---|
| `systemctl restart xray` | 0 with a broken config. 3 s later the unit was `failed`. | lab-tested (topic 8 notes) |
| `systemctl is-active ufw` | `active` with all rules gone. Use `ufw status`. | lab-tested (topic 22, 23 notes) |
| `fail2ban-client -t` | 0 for a jail that can never match. | lab-tested (topic 21 notes) |
| `apt-get update` | Can be 0 although an index download failed. `--error-on=any` makes it fail. | verified: `apt-get(8)`, both releases |
| `<fails> \| cat` | A pipeline has the exit code of its last command. | lab-tested |
| `<fails>; <works>` | Only the last command counts. Use `&&` or `set -e`. | own knowledge |
| `dpkg-query -W <package>` | 0 also for a package that was removed but not purged. | lab-tested |
| `cat > <file>` after a broken upload | Half a file, exit code 0 on the server. | own inference |

**Checks to trust**

| Question | Command | Yes | No | Could not tell |
|---|---|---|---|---|
| Does the service run? | `systemctl is-active <unit>` | 0 | 3 | other |
| Does it start at boot? | `systemctl is-enabled <unit>`, compare the word | `enabled` | `disabled`, `masked` | 4, `not-found` |
| Is the package installed? | `dpkg-query -W -f='${db:Status-Status}' <package>` | prints `installed` | prints `config-files`, or exit 1 | 2 |
| Does the user or group exist? | `getent passwd <name>`, `getent group <name>` | 0 | 2 | 1, 3 |
| Does the file exist? | `test -f <path>` (with `sudo` if the folder is closed) | 0 | 1 | 2 |
| Has the file this content? | `cmp -s - <file>`, the wanted content on stdin | 0 | 1 | 2, also for a missing file |
| Is a text in the file? | `grep -q -- <text> <file>` | 0 | 1 | 2 |
| Is the sshd config valid? | `sudo sshd -t` | 0 | 255 | |
| Is the sudoers file valid? | `sudo visudo -cf <file>` | 0 | 1 | |
| Is the nftables file valid? | `sudo nft -c -f <file>` | 0 | 1 | |

(`dpkg-query` and `cmp` lab-tested; `systemctl`, `getent` verified in the man pages; `sshd -t`, `visudo`: labs of topics 21 to 23; `test`, `grep`, `nft`: own knowledge)

- `is-enabled` returns 0 for `enabled`, but also for `static`, `alias`, `indirect` and `generated`. It returns more than 0 for `disabled`, `linked` and `masked`, and 4 for a unit that does not exist. So compare the printed word. (verified: `systemctl(1)`, systemd 255)
- For `systemctl status` the man page advises not to rely on the exit codes, and to look for specific states instead. For parsing use `systemctl show <unit> -p ActiveState,SubState,Result,ExecMainStatus`. (verified: `systemctl(1)`)
- `systemctl is-active` right after a start is too early for `Type=simple` units. Wait 2 to 3 seconds, and check the port. (lab-tested, topic 8 notes)
- `sudo` mixes its own failures into a check: a refused `sudo -n` gives 1, which looks like "no". Start each run with two probes, `true` and then `sudo -n true`. After that a 1 comes from the command. (topic 1 notes)

### Inferences

- `if not check(): apply()` treats "could not tell" as "no". That is how a tool changes a server that it could not even read.

### Gaps

- The exit codes of `nft -c` were not checked. Topic 2 owns it.

## 6. sudo from a tool

### Takeaway

`sudo -n` with the `NOPASSWD` rule is the simplest way to automate. If a password is needed, send it on stdin with `sudo -S`, and only when sudo will really ask for it.

### Cited Findings

| Way | How | Trap |
|---|---|---|
| `NOPASSWD` + `sudo -n` | `sudo -n <command>` | The key equals root (round 1, item 9). |
| Password on stdin | `sudo -S -p '' <command>`, the first line of stdin is the password | **If sudo does not ask** (rule, or a login that is still valid), the password line goes to the command. (lab-tested with classic sudo: `cat` printed it) `sudo -S tee <file>` would write it into the file. |
| Askpass helper | `sudo -A` with `SUDO_ASKPASS=<path>` | Needs a helper on the server that knows the password. |
| One root shell for a whole script | `sudo -n sh -s`, the script on stdin | One sudo call, one level of quoting. The sudo log shows only `sh -s`. |

- What a refused `sudo -n` prints: `sudo: a password is required` (classic) or `sudo: interactive authentication is required` (sudo-rs). (lab-tested, topic 21 notes) Without `-n` and without a terminal, sudo-rs prints `sudo: A terminal is required to authenticate`. (lab-tested, topic 23 notes) So test the exit code of `sudo -n true`, not the text.
- **sudo-rs 0.2.13 (26.04) knows fewer options.** It has `-A -b -B -k -K -n -S -p -D -g -u -i -s -l -v -U -e` and `--preserve-env=<list>`. It accepts `-H` and does nothing, ignores `-E` with a warning, and refuses `-T`, `-C`, `-N`, `-P` as "invalid option". `-A` exists since 0.2.11 and wants an absolute path. (verified: source)
- Its password prompt looks different (`[sudo: <text>] Password:`), so tools that wait for the classic text break. Ansible has a special case for it. `-p ''` prints nothing. (verified: sudo-rs source, Ansible 2.22.1)
- **Variables.** Both releases have `Defaults env_reset`. `DEBIAN_FRONTEND=noninteractive sudo apt-get …` loses the variable. `LC_ALL=C sudo …` keeps it, because `LC_*` is on the allowed list. For everything else use `sudo env NAME=value <command>`. `sudo NAME=value <command>` also works with an `ALL` rule. (lab-tested with classic sudo 1.9.15p5; for 26.04 verified: `/etc/sudoers` of the image, sudo-rs `src/defaults/mod.rs`, `src/sudoers/mod.rs`)
- `sudo echo x > /etc/<file>` opens the file **without** sudo, and `sudo cd` does not exist. Use `sudo -n sh -s`, or `… | sudo tee <file> >/dev/null`. (own knowledge)

### Inferences

- With `NOPASSWD`, log in as the admin and put `sudo -n` in front of the commands that need it. The sudo log then shows each step.
- Do not put a sudo password into a remote command line, as pyinfra does (`env PYINFRA_SUDO_PASSWORD=… sudo -A …`). It is visible in `ps` on the server while the command starts. (verified: `connectors/util.py`)

### Gaps

- `sudo -S` with sudo-rs was read in the source, not run.

## 7. Moving files

### Takeaway

For small text files, send the bytes on stdin to a small constant script that writes a temporary file, checks it and moves it. For large files use `scp` or `sftp` to a temporary path, then a second call with `sudo`.

### Cited Findings

| Way | Built into Windows | Root-owned target | Notes |
|---|---|---|---|
| `scp <file> <alias>:<path>` | yes | no, needs a second step | Uses the SFTP protocol since 9.0, so no remote shell expands the path. `-O` is the old way. (verified: release notes 9.0) |
| `sftp -b <batch> <alias>` | yes | no | Stops at the first failed `put`, `rename`, `chmod` and so on. A leading `-` ignores the error. `-b -` reads the batch from stdin. (verified: `sftp(1)`) |
| `rsync` | no | with `--rsync-path='sudo rsync'` (own knowledge) | Missing in the minimal images. (verified: manifests) |
| `ssh <alias> '… cat > <file>'` | yes | yes, with `sudo` | One call can write, check and move. |
| SFTP of AsyncSSH or Paramiko | yes | no | Like `sftp`, without an extra process. |

- All of them are binary safe, as long as there is no terminal (`-t`), which changes line endings and reacts to control characters. (own knowledge)
- The SFTP server package is in all four Ubuntu images. (verified: manifests)

**`install` is not atomic.** GNU `install` 9.4 and the Rust version on 26.04 both delete the target and then create a new file. `mv` inside one file system is a single `rename`: a reader sees the old or the new file, never half of one. (lab-tested: `strace`)

**New trap on Ubuntu 26.04** (lab-tested with the image's own programs in a scratch folder, not on a running server)

```sh
printf '%s\n' "$text" | install -m 0600 /dev/stdin <target>
```

| | Target does not exist | Target exists |
|---|---|---|
| 24.04 (GNU 9.4) | works | works |
| 26.04 (Rust) | works | `install: No such file or directory`, exit 1, the old file stays |
| 26.04, `gnuinstall` | works | works |

People often use this line to write root-owned files. It passes the first test and fails on the second run. Avoid it on both releases. (Topic 1 found the same in a test of its own.)

The cause: when the target exists, the Rust program asks for the real path of the source, and a pipe has none. The code is the same in uutils 0.10.0 (the version in 26.04), 0.11.0 and 0.12.0. The development branch has a fix, with the comment "Pipe-backed descriptors can be opened even when canonicalize fails". (verified: [`install.rs`, 0.10.0](https://github.com/uutils/coreutils/blob/0.10.0/src/uu/install/src/install.rs), function `copy_file`; branch `main` on 2026-12-22)

**A pattern that works on both** (lab-tested with the programs of both releases: first run, second run over the old file, a file name with a space, binary content, and a cut-off upload, which gave exit 1 and left the target alone)

```sh
# $1 = target, $2 = mode, $3 = owner:group, $4 = expected SHA-256; the content comes on stdin
set -eu
tmp=$(mktemp "$(dirname "$1")/.tmp.XXXXXXXX")    # mode 0600, same file system
cat > "$tmp"
echo "$4  $tmp" | sha256sum -c --status           # stops here if the upload was cut
chmod "$2" "$tmp"; chown "$3" "$tmp"
mv -f -- "$tmp" "$1"
```

- stdin is taken by the content, so the script itself travels in the command string: `shlex.join(["sudo", "-n", "sh", "-c", SCRIPT, "sh", target, mode, owner, digest])`.
- The hash is visible in `ps` and in the sudo log. That is fine for a config with a random key in it. For a file that holds only a short password it is not, because such a hash can be guessed. Then compare the length instead (`wc -c`).
- After a failure the temporary file stays behind. Delete it in a `trap … EXIT`, or look for old `.tmp.*` files.
- **Validate before the `mv`:** `visudo -cf "$tmp"`, `nft -c -f "$tmp"`, `xray run -test -format json -config "$tmp"`. An sshd drop-in is harder: `sshd -t` reads the whole configuration, so the new file must be in place. Keep the old one for the way back.
- **The name of the temporary file matters in drop-in folders.** `.tmp.XXXXXXXX` does not end in `.conf`, so sshd, sysctl and systemd skip it (own knowledge). In `/etc/sudoers.d` a name with a dot is skipped (verified: `sudoers(5)`).
- `mv` replaces the file: owner, mode and ACLs of the old one are gone, and a symbolic link at the target is replaced, not followed. (own knowledge)
- **Check:** `sha256sum <file>`, `stat -c '%a %U:%G' <file>`. **Undo:** keep a copy (`cp -p`) outside drop-in folders, and `mv` it back.

**Reading files back:** `ssh <alias> 'sudo -n cat <file>'` with `capture_output=True` and without `text` gives the exact bytes.

### Inferences

- "Is it already right?" is cheap: compare `sha256sum` of the target with a hash computed on the laptop. No upload, no change, no restart.
- A tool that creates only small text files does not need `scp` at all.

### Gaps

- The `install` failure should be repeated once on a running 26.04 server.

## 8. Building blocks that are safe to repeat

### Takeaway

Each step has the same three parts: check, change, check again. Own whole files, not lines in files. Let the server print, and parse on the laptop.

### Cited Findings

| Goal | Check | Change | Undo |
|---|---|---|---|
| Folder | `stat -c '%a %U %G' <dir>` | `install -d -m 0750 -o <user> -g <group> <dir>` (safe to repeat) | `rmdir <dir>` |
| File content | `sha256sum <file>` | section 7 | move the copy back |
| User | `getent passwd <name>` | `useradd …` (exit 9 when it exists; verified: `useradd(8)`) | `userdel <name>` |
| Group member | `id -nG <name>` | `usermod -aG <group> <name>` (safe to repeat) | `gpasswd -d <name> <group>` |
| Package | `dpkg-query -W -f='${db:Status-Status}' <package>` | `apt-get install -y <package>` (safe to repeat) | `apt-get remove <package>` |
| Service | `systemctl is-enabled`, `is-active` | `systemctl enable --now <unit>` (safe to repeat) | `systemctl disable --now <unit>` |
| Kernel setting | `sysctl -n <key>` | drop-in file, then `sysctl -p <file>` | delete the file, set the old value |

(own knowledge, except where marked; the exit codes are in section 5)

**Facts in one call.** One script that prints one `name=value` line per fact saves many round trips:

```sh
. /etc/os-release
printf 'os=%s\nversion=%s\n' "$ID" "$VERSION_ID"
printf 'boot_id=%s\n' "$(cat /proc/sys/kernel/random/boot_id)"
printf 'arch=%s\n' "$(dpkg --print-architecture)"
```

- Prefer commands with output made for programs: `systemctl show -p`, `dpkg-query -W -f`, `stat -c`, `getent`, `sshd -T`, `ss -H -ltn`, `findmnt -n -o`. Several can print JSON: `ip -j`, `lsblk -J`, `nft -j`, `journalctl -o json`. The server does not need `jq` for that: Python on the laptop parses it. (own knowledge)
- Values can contain line breaks. For free text print base64 (`base64 -w0 <file>`), or end each value with a zero byte (`printf '%s\0'`). (own knowledge)
- `python3` is in all four Ubuntu images: 3.12.3 on 24.04 and 3.14.3 on 26.04, server and minimal. `curl` is in all four too. `jq`, `rsync` and `tmux` are only in the server images. (verified: image manifests; the topic 21 notes agree) Debian was not checked.

### Inferences

- You can rely on `python3` on Ubuntu, but you do not need it. Shell and coreutils are enough for facts, and they also work on a rescue system.
- Count the calls. With a fresh login per call (Windows), one script per step (check, change and check again in one call) is worth more than any other speed-up.

### Gaps

- The undo column was not tested here. The topics that own each item have the details.

## 9. Reboots

### Takeaway

The reboot command may return 0 or 255, and both are fine. Only a new boot ID proves that the machine has restarted.

### Cited Findings

1. Read and keep `cat /proc/sys/kernel/random/boot_id`.
2. `sudo -n systemctl reboot`. The call returns 0, or 255 when the connection dies first. Ansible ignores a connection failure at this point. (verified: [`reboot.py`](https://github.com/ansible/ansible/blob/v2.22.1/lib/ansible/plugins/action/reboot.py))
3. Close the shared connection: `ssh -O exit <alias>`. It fails when there is none; ignore that. A master over a dead connection makes the next calls wait. Ansible resets its connection as well. (verified: `reboot.py`, `ssh.py`) If the tool and your own terminal share one socket, this also closes your terminal (topic 14 notes).
4. Poll every 10 seconds with `-o ControlPath=none`, `ConnectTimeout=5` and a hard limit of 30 seconds per try. The command is again `cat …/boot_id`. Success means: the value is **different**.
5. Give up after 10 minutes, which is also Ansible's default (verified). The labs needed 232 s and 265 s under emulation (topic 22, 23 notes).
6. Then `systemctl is-system-running --wait` with its own limit, and the checks of round 1's item 20.

- One try every 10 seconds is slow enough for `ufw limit`, which blocks the sixth connection within 30 s. (topic 23 notes)
- **"Not ready yet" while you wait:** refused, timed out, reset, closed. `Permission denied` right after the first boot of a new server, before cloud-init has created the user (topic 22 notes). A refusal with the text `System is booting up. Unprivileged users are not permitted to log in yet.`: systemd creates `/run/nologin` with this text early in the boot (verified: `systemd-nologin.conf` of both images), and sshd checks it through `pam_nologin` (topic 21 notes).
- **Never healed by waiting:** a changed host key. Stop at once.
- `shutdown -r +1` looks like a clean way to get exit code 0. But `/run/nologin` is created 5 minutes before the given time, so here at once, and new logins of the admin are refused for that minute. (verified: `shutdown(8)`)
- A delayed reboot without that effect: `sudo -n systemd-run --on-active=2 --timer-property=AccuracySec=100ms systemctl reboot`. Without the second option the timer may fire up to a minute late. (verified: `systemd-run(1)`, `systemd.timer(5)`; needs a live test)

### Inferences

- Accepting 0 and 255 is simpler than the delayed reboot, and the boot ID check covers both.

### Gaps

- Not tested here, because it needs a server. The labs of topics 22 and 23 did the reboot itself.

## 10. Long steps

### Takeaway

Anything over a minute or two should not hang on an SSH session. Start it as a named systemd unit, and ask for its state with short calls.

### Cited Findings

**Detached, with systemd**

```sh
sudo -n systemd-run --unit=<name> -p RemainAfterExit=yes -p RuntimeMaxSec=3600 \
  --setenv=DEBIAN_FRONTEND=noninteractive apt-get -y …
systemctl show <name> -p LoadState,ActiveState,SubState,Result,ExecMainStatus   # poll
sudo -n journalctl -u <name> -o cat --no-pager -n 50                             # output
sudo -n systemctl stop <name>; sudo -n systemctl reset-failed <name>             # clean up
```

| Poll shows | Meaning |
|---|---|
| `active`, `running` | still at work |
| `active`, `exited`, `Result=success` | finished, exit code 0 |
| `failed`, `Result=exit-code`, `ExecMainStatus=<n>` | finished with exit code n |
| `failed`, `Result=timeout` | stopped by `RuntimeMaxSec` |
| `LoadState=not-found` | the unit is gone (cleaned up, or a reboot). **The other fields then look like success** (`Result=success`, `ExecMainStatus=0`) and `systemctl show` returns 0. |

(states verified in `service.c` of systemd v255 and v259; the last row own knowledge)

- The unit runs under the service manager, in "a clean and detached execution environment". It does not depend on the SSH session. (verified: `systemd-run(1)`)
- **Do not add `--collect` when you want to poll.** It removes the unit after the end, even when it failed, and the exit code with it. Without it, failed units stay until `reset-failed`, but "units that ran successfully are unloaded immediately". (verified: `systemd-run(1)`) `RemainAfterExit=yes` keeps a successful unit as `active (exited)`, and `RuntimeMaxSec` no longer counts then. (verified: [`service.c`, v255](https://github.com/systemd/systemd/blob/v255/src/core/service.c) and v259; needs a live test)
- `systemd-run --wait --pipe --collect <command>` is the other mode: it waits, passes the output through and returns the exit code of the command. But then it depends on the connection again. (verified: `systemd-run(1)`)
- systemd replaces `$NAME` and `${NAME}` in the arguments itself. Use `--expand-environment=no` (not in Debian 12), or write `$$`. (verified: `systemd-run(1)`)
- The same unit name cannot run twice at the same time. That is a free protection against two runs in parallel. (own knowledge)

**Detached, without systemd**

- `nohup <command> > <log> 2>&1 < /dev/null &`. Redirect all three streams. Otherwise the background job holds the pipes, and the SSH call does not return. (own knowledge; the same effect was lab-tested with local pipes, section 3) `nohup` itself redirects only streams that are terminals. (verified: `nohup(1)`)
- The exit code is lost unless the job writes it: `sh -c '<command>; echo $? > <file>'`.
- Such jobs survive the logout on Ubuntu, because `KillUserProcesses=no` is the default. (verified: `logind.conf` of both images)
- `tmux` is not in the minimal images, and it is made for people. (verified: manifests)

**Attached, with live output**

- For a step of a minute or two you can stay connected and show lines as they arrive: `Popen(…, stdout=PIPE, stderr=STDOUT)` and `for line in process.stdout`.
- **That loop has no timeout.** A silent command blocks it for ever. A `threading.Timer` that ends the process group solved it (after 1.00 s, return code −15). (lab-tested)
- **Two pipes and one reader are a deadlock.** With `stderr=PIPE` and a loop over stdout only, a command that wrote 200 KB to stderr hung until the timer killed it. Merge the two, or read stderr in a second thread. (lab-tested)
- Many programs write in large blocks when their output is not a terminal, so "live" lines arrive late. `stdbuf -oL <command>` helps for some. (own knowledge)

**Keepalives.** `ServerAliveInterval=15` keeps a quiet connection open through home routers and notices a dead one. With sharing, the value of the *first* call counts. (topic 14 notes)

**The log of a run.** Write per command: start time, duration, exit code, command, stdout, stderr. Remove secrets **before** writing. It is safest if the log never sees them: secrets go in through a separate `stdin` parameter that is never logged; note only its length. Replacing known secret strings in the output is the second line of defence. It misses encoded forms (base64, JSON escapes). (own knowledge)

### Inferences

- For this server only the first full upgrade (722 s in the lab) and a later release upgrade need detaching. The Xray installer took 71 to 85 s (topic 8 notes), so one attached call with a limit of 10 minutes is enough.

### Gaps

- The `systemd-run` commands need one live test each for success, failure and timeout.

## 11. Doing things in parallel

### Takeaway

Not needed for one server. Most steps depend on each other, and `apt` holds a lock.

### Cited Findings

| Limit | Default | Effect | Source |
|---|---|---|---|
| `MaxSessions` | 10 per connection | The next command opens a fresh connection, with a message on stderr. | verified: `sshd_config(5)`, `mux.c` |
| `MaxStartups` | 10:30:100 | From 10 unfinished logins on, sshd drops some at random. | verified: `sshd_config(5)` |
| `PerSourcePenalties` (26.04) | 5 s per failed login, 1 s per connection without a login; it acts from 15 s on | Four failed key logins within 4 s blocked the address for about 20 s. | verified: `sshd_config(5)`; lab-tested (topic 23 notes) |
| `ufw limit` | 6 connections in 30 s | The sixth is refused. Retries keep the block alive. | lab-tested (topic 22, 23 notes) |

### Inferences

- One case looks worth it: read-only checks. But one script that prints all facts is simpler and faster than ten parallel calls.
- If a call fails with "refused" or "closed", stop for at least 30 seconds and wait longer each time. Never repeat a refused login.
- Before anything parallel, start the shared connection with one call and wait for it. Calls that start together without a master each log in on their own. (topic 14 notes)
- For several servers later: one thread or task per server, commands in sequence inside it.

### Gaps

- None.

## 12. Design options for the author

These are choices, not a design. The fragments are signatures, checked with Pyright in strict mode. (lab-tested)

### Takeaway

Put everything that can go wrong with SSH behind one small interface. The setup steps then need no network in tests, and the transport can change later.

### Cited Findings

**One interface, several runners**

```python
class Runner(Protocol):
    def run(self, command: RemoteCommand, *, stdin: bytes | None = None,
            timeout: float = 60) -> Result: ...
```

- A local runner, an SSH runner, a fake and a recording one all fit it. V1's function is the local case.
- V1's `run_subprocess(command: str) -> str` has no room for the exit code, stderr, input or a time limit. Either the function changes, or a new one stands beside it.
- If AsyncSSH is a real possibility, decide early: `async def run` spreads to every caller. A synchronous wrapper (`asyncio.run` per call) loses the open connection.

**Result**

```python
@dataclass(frozen=True)
class Result:
    command: str
    exit_code: int
    stdout: str
    stderr: str
    seconds: float
```

- A non-zero exit code is normal for checks (`getent` 2, `cmp` 1). So return it, and let the caller decide. Raise only when the transport failed. A second method can raise for changes.

**Errors: what the caller must be able to tell apart**

| Kind | How to recognise it | Repeat? |
|---|---|---|
| Host key wrong or unknown | 255, `Host key verification failed.` | never; a person must look |
| Login refused | 255, `Permission denied (` | no; on 26.04 it costs penalties. Exception: first boot |
| Not reachable | 255, `Connection refused`, `timed out`, `No route to host` | yes, with growing waits (10, 30, 60 s): the command has not started |
| Closed before the login | 255, `Connection closed by <ip> port <port>`, `Connection reset by` | after a pause of at least a minute: it may be a penalty or a full `MaxStartups` |
| Unknown name, bad config | 255, `Could not resolve hostname`, `Bad configuration option` | no; a person must fix it |
| Connection lost during the command | 255, `not responding`, `Broken pipe`, `closed by remote host` | only after the check command |
| Password expired | **1**, `Password change required but no TTY available.` | no; this 1 comes from sshd, not from the command |
| Root login on a stock cloud image | **142** after 10 s, `Please login as the user "ubuntu" rather than the user "root".` | no; log in as the default user (topic 1 notes) |
| 255 without a known text | | treat as "outcome unknown" |
| Time limit reached | `TimeoutExpired` | only after the check command |
| Command failed | 1 to 254 | the step decides |
| sudo refused | 1, stderr starts with `sudo:` | no |
| Output not as expected | your parser | no |

- The topic 14 notes (section 10) have the full table of texts, checked against the source. They can change between versions. Use them for a better message to the reader. Do not let safety depend on them.

**Typing ideas**

```python
RemoteCommand = NewType("RemoteCommand", str)
def words(*argv: str) -> RemoteCommand: ...            # uses shlex.join
def script(text: LiteralString) -> RemoteCommand: ...  # only text from the source code
```

- With this, Pyright refused all three wrong uses: a joined string and an f-string passed as a command, and an f-string passed to `script`. (lab-tested) So a value reaches the remote shell only through `shlex.join`, as long as nobody calls `RemoteCommand(...)` directly.
- `LiteralString` exists for the type checker only. Python does not check it at run time.
- A `Secret` type whose `__repr__` and `__str__` return `***` keeps passwords out of logs and error texts. pyinfra does the same (`HiddenValue`; verified).
- Run Pyright for all three platforms (`--pythonplatform Linux`, `Darwin`, `Windows`). It finds POSIX-only calls. (lab-tested)

**Recording and faking**

- *Fake runner:* a dictionary from command to `Result`, and a list of the commands it has seen. An unknown command must raise, or tests pass by accident.
- *Recording runner:* wraps a real one and writes command and result to a file. Replaying that file is a test against real server output. Look for secrets and addresses before it goes into Git.
- *Dry-run runner:* runs checks and only prints changes. That needs two methods or a flag (`read` and `change`), because the runner cannot guess which command is harmless.

### Inferences

- The smallest useful start: `Result`, one `run` method for the system `ssh`, and the fake. Add the rest when a step needs it.

### Gaps

- None. Topic 17 owns the design of the steps.

## 13. Testing without a real server

### Takeaway

Four levels, from fast to real. The first two need no dependency and no server.

### Cited Findings

| Level | What it proves | What it does not prove |
|---|---|---|
| 1. Fake runner | Order of steps, decisions, parsing | Quoting, SSH |
| 2. A fake `ssh` program: a small script that records its arguments and stdin. Pass its path to the runner. | Options, `--`, stdin bytes, timeouts, exit codes 255 and 124 | The network |
| 3. Your own `sshd` without root, on `127.0.0.1` and a high port | Real client behaviour, sharing, host keys, killing | `sudo`, `systemctl`, `apt` |
| 4. A VM or system container with Ubuntu and systemd | Real steps | Provider details |

(own knowledge for the table; level 2 lab-tested)

- **Level 2, a complete fake `ssh`:**

```sh
#!/bin/sh
printf '%s\n' "$@" > "$FAKE_DIR/args"
cat > "$FAKE_DIR/stdin"
printf 'fake output\n'
sleep "${FAKE_SLEEP:-0}"
exit "${FAKE_EXIT:-0}"
```

  With it a test saw the exact argument list, the exact stdin bytes, exit code 255, and a hang of 20 s that a limit of 1 s ended (return code −9, the output so far was kept). (lab-tested on Linux) On Windows the fake must be something that Windows can start, for example a `.cmd` file or an `.exe`. (own knowledge)
- **Level 2 with a library:** [pytest-subprocess](https://pypi.org/project/pytest-subprocess/) 1.6.0 (2026-05-10) fakes `subprocess` itself. It starts nothing, so it cannot test real pipes and process groups.
- **Level 3 for option A:** a config with `Port <high port>`, `ListenAddress 127.0.0.1`, `HostKey`, `PidFile` and `AuthorizedKeysFile` in a test folder, `UsePAM no`, `StrictModes no`, `PasswordAuthentication no`, `Subsystem sftp <path>`. Start it with its full path (`/usr/sbin/sshd -D -f <file>`). Without root it can log in only the user that started it. An earlier attempt at this topic ran such a server; that was not repeated.
- **Level 3 for a library:** AsyncSSH has a server side: `asyncssh.listen("127.0.0.1", 0, server_host_keys=[…], process_factory=…)`. It can also test an `ssh` binary. (verified: [server examples](https://asyncssh.readthedocs.io/en/latest/#server-examples)) Paramiko has `ServerInterface`, which needs more code.
- **Mock libraries:** `mock-ssh-server` 0.9.1 is from 2021. Do not start with it. Fabric has mocks for its own API only (`fabric.testing`). (verified: PyPI, package source)
- **Level 4:** a normal Docker container has no systemd, so `systemctl` fails there. LXD or Incus containers, `podman run --systemd=always`, or a small VM have it. (own knowledge) Topics 22 and 23 used VMs with the official cloud images.
- [pytest-testinfra](https://pypi.org/project/pytest-testinfra/) 10.2.2 (2025-03-30) checks the *state of a server* from tests, also through the system `ssh`. It fits as an independent check of the finished setup. [testcontainers](https://pypi.org/project/testcontainers/) 4.15.0 (2026-07-24) starts Docker containers from tests.

### Inferences

- Write level 1 together with the first step, and level 2 together with the SSH runner. Levels 3 and 4 can wait.

### Gaps

- Levels 3 and 4 were not run in this attempt.

## 14. What Ansible and pyinfra do, and what to learn from it

### Takeaway

Ansible is built on the system `ssh` too. Copy its defaults for sharing, retries and markers. Do better on time limits.

### Cited Findings

**Ansible's `ssh` plugin** (verified: [`ssh.py`, v2.22.1](https://github.com/ansible/ansible/blob/v2.22.1/lib/ansible/plugins/connection/ssh.py))

1. It starts the system `ssh` with a list of arguments.
2. Sharing is on by default: `-C -o ControlMaster=auto -o ControlPersist=60s`. The socket name is a short hash in `~/.ansible/cp` (mode 0700), because socket paths have a length limit.
3. It asks for a terminal (`-tt`) only when no data goes in on stdin.
4. It reads stdout and stderr at the same time, without blocking. **It has no time limit for the command as a whole**, only for the connection and the sudo prompt (10 s).
5. It prints a random marker after `sudo` succeeded (`BECOME-SUCCESS-<random>`). So it can tell "sudo failed" from "the command failed".
6. 255 counts as a connection failure. Only that is repeated, with waits of 1, 3, 7, … up to 30 s, and the default number of repeats is **0**. A wrong password is never repeated.
7. Uploads: `sftp`, then `scp`, then a pipe into `dd`, the first one that works. The file goes to a temporary folder, and a second step moves it with sudo.
8. Raw output goes only into the debug log, because it may contain secrets.
9. The default sudo options are `-H -S -n`.

**Ansible's `reboot`:** see section 9.

**pyinfra** (verified: package source, 3.11.3)

1. Commands are objects (`StringCommand`, `QuoteString`), not strings. Quoting happens in one place.
2. Secrets have their own type that is masked when printed.
3. It closes stdin right after the start when there is no input.
4. Connection attempts can be repeated after a random wait. The default number of repeats is 0.
5. It reads facts first, compares, and runs only the commands that are needed.
6. Not to copy: the sudo password in the remote command line, and accepting unknown host keys.

### Inferences

- Both repeat connections, never commands. Take that rule over.

### Gaps

- Only the current versions were read, not their bug trackers.

## 15. Trade-offs and recommendation

### Takeaway

Start with the system `ssh` and a narrow interface. Move to AsyncSSH only when a concrete need appears.

### Cited Findings

| What matters | System `ssh` | AsyncSSH |
|---|---|---|
| Dependencies | none | 5 packages, with compiled parts (wheels for all three systems) |
| Alias, agent, `ProxyJump`, hardware keys, pinned key | exactly as the admin's own `ssh` | mostly; it ignores unknown options without a message |
| Host key check | from the alias | on by default; stay away from `known_hosts=None` |
| First login with a root password | only through an askpass helper (topic 14 notes, section 5), or typed by hand | `password=…` in the connect call, the same on all systems |
| Speed on Linux and macOS | 0.2 s with sharing (lab) | one connection, no process start |
| Speed on Windows | a full login per call | one connection |
| Remote command killed by a signal | looks like 255 | own field (`exit_signal`) |
| Errors | parse text | own exception classes |
| Stopping the remote command | only with `timeout` on the server | signal request, for the login user's processes |
| Post-quantum key exchange with 24.04 | yes | no |
| Security updates | with the operating system | you must watch and release |
| Code style | plain functions | `async` everywhere |
| Trying a call by hand | copy it into a terminal | no |

(sources: sections 1 to 3)

**Windows without sharing.** (Topic 14 owns the final statement.) The built-in client does not support `ControlMaster`. Setting it gives errors such as `getsockname failed: Not a socket`. (verified: [issue 405](https://github.com/PowerShell/Win32-OpenSSH/issues/405)) A [pull request](https://github.com/PowerShell/openssh-portable/pull/863) would add it; its state could not be read. Ways to live with it:

1. Put check, change and check again into one script, so that a step is one call. Make at most five calls in 30 seconds, or use a `ufw` rule without `limit`.
2. Run the tool in WSL 2, with full sharing.
3. Use a library.

### Inferences

**When to change to a library:** the login per call on Windows becomes a real problem, or you want live output from several servers, or you must stop remote commands reliably. With the interface from section 12 the setup steps stay the same, apart from `async`.

### Gaps

- No measurement on a real Windows machine or over a real distance.

## 16. Release differences and lock-out risks

### Takeaway

A command that works on 24.04 can behave differently on 26.04, because `sudo` and most of coreutils are other programs there. And a tool that repeats logins can lock its own user out.

### Cited Findings

| | Ubuntu 24.04 | Ubuntu 26.04 | Debian 13 | Debian 12 |
|---|---|---|---|---|
| OpenSSH server | 9.6p1 | 10.2p1 | 10.0p1 | 9.2p1 |
| Post-quantum key exchange | `sntrup761` | `sntrup761`, ML-KEM | `sntrup761`, ML-KEM | `sntrup761` |
| `PerSourcePenalties` | no | on | on | no |
| `sudo` | classic 1.9.15p5 | sudo-rs 0.2.13; classic 1.9.17p2 as `sudo.ws` | classic | classic |
| `install`, `cat`, `mktemp`, `timeout`, `sha256sum` | GNU 9.4 | Rust 0.10.0 (`cp`, `mv`, `rm` are GNU) | GNU | GNU |
| `install /dev/stdin` over an existing file | works | **fails** | works | works |
| `pipefail` in `sh` | no | yes | yes | no |
| systemd; `systemd-run --expand-environment` | 255; yes | 259; yes | 257; yes | 252; no |
| `python3` in the image | 3.12.3 | 3.14.3 | not checked | not checked |

(Ubuntu columns: verified in the manifests and man pages, or lab-tested. Debian columns: own knowledge; topic 19 owns them.)

**What can lock you out through the tool itself**

1. *Repeating a refused login.* It feeds `PerSourcePenalties` on 26.04 and fail2ban, if you installed it. Stop at the first `Permission denied`.
2. *Many fresh logins.* `ufw limit` refuses the sixth within 30 s, and each new try keeps the block alive. Use sharing, or wait at least 30 seconds without trying. (topic 22, 23 notes)
3. *Testing an SSH change through the shared connection.* It always works. Test with `-o ControlPath=none`, and close the old connection only **after** that test has passed. (topic 22 notes)
4. *A step that breaks half-way.* Order for sshd, sudo and firewall changes: arm the rollback timer (round 1, item 3.8), write the temporary file, validate, `mv`, reload, test with a fresh login, disarm the timer.
5. *A broken file in `/etc/sudoers.d`.* `sudo` skips that file and prints an error on stderr at every call. If it holds the admin's only rule, the admin has no root rights any more (topic 21, 23 notes). Validate the temporary file with `visudo -cf` before the `mv`.

### Inferences

- Run the tool's own test against both Ubuntu releases. A test on 24.04 alone would have missed the `install` problem.

### Gaps

- Debian values are not checked.

## For other topics

- **All topics that write files (1, 8, 17):** `install` is not atomic, and `install … /dev/stdin <existing file>` fails with the Rust coreutils of 26.04. Use a temporary file and `mv`.
- **Topics 3 and 17:** `DEBIAN_FRONTEND=… sudo apt-get` loses the variable. Write `sudo env DEBIAN_FRONTEND=… apt-get`. And use `apt-get update --error-on=any`.
- **Topic 14:** AsyncSSH ignores `StrictHostKeyChecking` and the `Control*` options without a message, and Paramiko's parser ignores `Include`. A config that is split with `Include` works for `ssh` and AsyncSSH, not for Paramiko.
- **Topic 17:** each step needs a check with three answers. After 255 or a timeout, run the check before any retry.
- **Labs (22, 23), if there is another run:** (1) `printf x | sudo install -m 0600 /dev/stdin /root/t`, twice, on 26.04. (2) The `systemd-run` commands of section 10. (3) End the local `ssh` during `sleep 300`, with and without sharing, then run `pgrep sleep` on the server. (4) `timeout 3 sudo sleep 60` as the admin on 26.04 (sudo-rs).

## Not done

- No connection to any server. Statements about sshd come from its source code or from the labs of the other topics.
- Nothing was run on macOS or Windows.
- The GitHub advisory pages and the state of the Windows pull request could not be read.
- Debian 12 and 13 were not checked (packages in the images, versions of sudo and coreutils).
- Open, marked "needs a live test" above: `systemd-run` with `RemainAfterExit`, and the delayed reboot.
- An earlier, interrupted attempt at this topic left log files of a local test server. They agree with the source code on the points where they overlap (default host key policies of both libraries, the message for `MaxSessions`). Those runs were not repeated.
