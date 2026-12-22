# SSH on the admin's own machine: client config, keys, platforms (topic 14)

Status: complete for this run (2026-12-22, 14:08 to 14:45 UTC). Open points are listed in "Not done".

Evidence labels: **verified** (read in the named man page, source file or document), **lab-tested (topic N notes)** (measured by a lab topic of this round), **local test** (run on the sandbox host with OpenSSH 9.6p1: `ssh -G`, `ssh-keygen`, `ssh-add`, or `ssh` with a local script as `ProxyCommand`; no network connection), **own knowledge** (not checked). In the checklist rows a local test counts as "lab-tested (local)". Source files are named by release tag of github.com/openssh/openssh-portable (`V_9_6_P1`, `V_10_2_P1`, `V_10_6_P2`); links are in "Sources" at the end.

## Summary for the report

- **Platforms.** The system `ssh` is good enough everywhere. Linux, macOS and WSL 2 have all that the tool needs. Native Windows has no connection sharing. By its source code, a `ControlMaster` line there ends every call with 255 after the login (needs a live test). So the tool leaves the `Control*` lines out on Windows. Versions differ; read `ssh -V`.
- **Host entry.** In `ssh_config` the first value wins. The tool owns one file, `~/.ssh/jerry/config`, and calls `ssh -F` with it: the user's file stays untouched, and the user's `Host *` and the system file cannot interfere. For the person, one `Include` line at the **top** of `~/.ssh/config` makes `ssh <alias>` work too. At the end of the file it can be ignored without a message.
- **Proof.** `ssh -G <alias>` must show a `controlpath` line, `ssh -O check <alias>` must say `Master running`. `controlmaster auto` alone proves nothing.
- **Host keys.** `HostKeyAlias` plus one pin file per server. A new IP or port changes nothing; a rebuild replaces one file. The tool never replaces a pin because of an error message.
- **First contact.** Best: the provider puts the key on the server. Then: a person pastes it in the console. Last: `ssh` takes the root password from a helper (`SSH_ASKPASS_REQUIRE=force`, OpenSSH 8.4 or later). Pin the host key first. No `sshpass`.
- **Keys.** One ed25519 key with a passphrase for the tool, held by an agent, and one offline backup key. Before a run: `ssh-add -l`, then `ssh-add -T <key>.pub`. That triggers any approval while a person is looking. An agent that waits for a click makes `ssh` hang without a limit, `BatchMode` or not.
- **Sharing.** A fresh login plus command costs about 9 round trips, a shared command 2. Over 150 commands that saves 2.6 to 4.4 minutes at 150 to 250 ms (calculated). After every change to sshd, keys, groups or the firewall, test with `-o ControlPath=none`.
- **Timeouts (the lab's open question).** `ConnectTimeout` ends with the banner exchange, although the man page says more. After that only `ServerAliveInterval` × `ServerAliveCountMax` limits a silent login; it works before authentication too. With `BatchMode=yes` on Ubuntu or Debian the default is 900 s, elsewhere there is no limit. So the 431 s are explained. Set 15, 15 and 3: 15 s, then 45 s. Not covered: an agent prompt, a slow name lookup, a remote command that hangs. The tool needs its own hard limit.
- **Errors.** 255 means "ssh failed", but a remote command can return it too; use an end marker. Read standard error by text. Never use `-q` or `LogLevel ERROR`: they hide `Connection closed by ...`. One extra call with `-v` shows the server's reason.
- **Locale.** Debian's and Ubuntu's client sends `LC_*`. `SendEnv -LC_*` does not stop it; `ssh -F <own file>` does.

## Corrections to round 1

- Round 1 (01-access-ssh.md, item 11) said: Jerry should own a clearly marked block in `~/.ssh/config`; nothing about its position. | Correct: position decides. The first value wins, so a `Host *` above the block overrides it without a message. Use an own file, called with `-F` and offered through one `Include` on the first line. | Source: `ssh_config(5)`; local test, section 3; lab-tested (topic 23 notes, 4.3)
- Round 1 (01-access-ssh.md, item 11; 00-checklist.md, 3.6) said: the `Control*` lines are "not on Windows' built-in OpenSSH", as a comment inside the block. | Correct: they must not be in the file at all on native Windows. The source shows that the client logs in and then exits with 255. | Source: `mux.c` and `contrib/win32/win32compat` in PowerShell/openssh-portable; needs a live test
- Round 1 (01-access-ssh.md, item 4) said: "The client offers to learn extra host keys after login (`UpdateHostKeys`). That is fine." | Correct: with round 1's own `UserKnownHostsFile` line the option is off. | Source: `ssh_config(5)`; local test (`updatehostkeys false`)
- Round 1 (01-access-ssh.md, item 11) said: `HostKeyAlgorithms ssh-ed25519` to use and pin only that key. | Correct: not needed. The client prefers the key type that it has pinned. The line also blocks an ed25519 host certificate. | Source: `order_hostkeyalgs` in `sshconnect2.c`
- Round 1 (01-access-ssh.md, item 5) said: without `ssh-copy-id` on Windows, run `ssh root@<ip> '...' < <key>.pub`. | Correct: this fails in PowerShell (no `<`) and in `cmd.exe` (single quotes are not quotes). Pipe the file with `Get-Content` and use double quotes. | Source: own knowledge; section 5
- Round 1 (01-access-ssh.md, item 5; 00-checklist.md, 1.3) said: a human types the password once; never `sshpass`. | Correct: right about `sshpass`, but `ssh` has its own standard way: `SSH_ASKPASS` with `SSH_ASKPASS_REQUIRE=force` (8.4 or later). After the pin is set, a script can do 1.3. | Source: `ssh(1)`, release notes 8.4, `readpass.c`
- Round 1 (00-checklist.md, 0.3) said: Jerry checks `ssh-add -l` before it runs. | Correct: that shows only that some key is listed. `ssh-add -T <key>.pub` proves that this key can sign now, and it triggers an unlock or approval early. | Source: `ssh-add(1)`; local test
- Round 1 (01-access-ssh.md, items 2 and 11) said: load the key once per login session, or `AddKeysToAgent yes`. | Correct on Linux and macOS. On native Windows the agent service is disabled at first, keys then stay **permanently**, and lifetimes are refused. | Source: Microsoft Learn; `keyagent-request.c`
- Round 1 (01-access-ssh.md, item 11) said: with `BatchMode=yes` ssh "fails fast instead of hanging" on prompts. | Correct only for ssh's own prompts. An agent's approval dialog and a touch request still block, without a limit and without a text. | Source: `authfd.c`, `sshconnect2.c`, `readpass.c`
- Round 1 (01-access-ssh.md, item 28) said: `ed25519-sk` "needs libfido2 support in the laptop's OpenSSH", one touch per run with `ControlPersist 5m`. | Correct, with two limits: Apple's built-in `ssh` has no USB support for such keys, and the 5 minutes count from the last command, so a longer pause needs a new touch. On native Windows it is one touch per command. | Source: report of June 2026 (section 6); `ssh_config(5)`
- Round 1 (01-access-ssh.md, item 29) said: a host CA "removes the first-connect fingerprint check for new servers". | Correct: only when the host key is made and signed before the first boot, for example through cloud-init's `ssh_keys`. Otherwise you must first get the key from a trusted place to sign it. | Source: `ssh-keygen(1)`; `cc_ssh.py`
- Round 1 (01-access-ssh.md, item 17) said of the root test only that it "must fail". | Correct: every ssh error gives 255, a dead network or a penalty too. The test passes only when the text is `Permission denied (publickey).` | Source: `sshconnect2.c`; section 10
- Round 1 (01-access-ssh.md, item 11) said: `ControlPath ~/.ssh/cm-%C`; nothing about its key. | Addition: `%C` contains address, port, user and jump host, but not the key or the alias. Two aliases for the same login share one connection, so a new key looks as if it works. | Source: local test
- Topic 22 notes (section 6) said: `-o SendEnv=-LC_* -o SendEnv=-LANG` stops locale forwarding (own knowledge). | Correct: it has no effect. | Source: local test
- Topic 15 notes (raw findings) said: `ConnectTimeout` covers the key exchange. | Correct: the man page says so, the code of all releases up to 10.6p2 stops at the banner exchange. | Source: `sshconnect.c`, `ssh.c`; local test, section 8

Unverified claims of round 1 that are now confirmed:

- Item 2: the default of `ssh-keygen -a` is 16. (`ssh-keygen(1)`)
- Item 2: no `ssh-copy-id` and no `ControlMaster` in Windows' built-in OpenSSH. (Microsoft Learn; Win32-OpenSSH wiki, Project-Scope)
- Item 4: `StrictHostKeyChecking` values, `HashKnownHosts yes` on Debian and Ubuntu, `ssh-keygen -F` and `-R`. (`ssh_config(5)`, both images; detail: `-R` exits 0 also when nothing is found)
- Item 11: `HostKeyAlias` makes the pin independent of address and port. (`sshconnect.c`)
- Item 11: `UseKeychain` stops other clients unless `IgnoreUnknown UseKeychain` comes first. (local test)
- Item 11: `WarnWeakCrypto` prints on standard error from 10.1 on, on by default; agent sockets moved to `~/.ssh/agent` in 10.1. (release notes 10.1; detail: Ubuntu 26.04's own unit uses `/run/user/<uid>/openssh_agent`)
- Item 11: the keep-alive values also end a login that hangs (30 × 3 = 90 s). Topic 23 had this as own knowledge. (`ssh.c`, `packet.c`; local test)
- Item 12 and checklist 3.7: a fresh connection needs `-o ControlPath=none`. (lab-tested (topics 22 and 23 notes))

## Checklist rows

0.3 | Laptop key `ssh-keygen -t ed25519 -a 100` with a passphrase, held by an agent | must | once | script | command | verified | One key for the tool is enough. Windows: switch the agent service on first. macOS: passphrase in the Keychain. Section 6.
0.4 | Offline backup key, or a second hardware key, in every `authorized_keys`; test it without the alias | rec | once | human | command (the test) | own knowledge | Through the alias the normal key is tried too, so that test proves nothing (local test). Section 6.
1.2 | Pin the host key: `HostKeyAlias <alias>`, one file per alias, `StrictHostKeyChecking yes` | must | once | human | file: `~/.ssh/jerry/known_hosts.d/<alias>` | verified | Never replace a pin because of an error message. Section 4.
1.3 | Bootstrap key: provider field first, web console second, root password through `SSH_ASKPASS` last | must | once | script | file: askpass helper (deleted afterwards) | verified | Only after 1.2. The full recipe needs a live test. Section 5.
3.6 | Host entry in the tool's own file | must | once | script | file: `~/.ssh/jerry/config` | lab-tested (topics 22 and 23 notes; local) | Without `Control*` lines on native Windows. Section 3.
3.7 | Fresh-session test `ssh -o ControlPath=none -o BatchMode=yes <alias> 'sudo -n true && echo SUDO_OK'` | must | ongoing | script | command | lab-tested (topics 22 and 23 notes) | After every change to sshd, keys, groups or the firewall. Section 7.
NEW | Platform probe at the start: which `ssh`, `ssh -V`, sharing yes or no | must | ongoing | script | command | verified | Decide about sharing by platform; native Windows accepts the options and fails later. Section 1.
NEW | The tool always calls `ssh -F ~/.ssh/jerry/config` | rec | ongoing | script | command | lab-tested (local) | Same result on every laptop: no foreign `Host *`, no locale forwarding. Section 3.
NEW | One line `Include ~/.ssh/jerry/config` at the top of `~/.ssh/config`, after asking | opt | once | script | value: one line | lab-tested (local) | For the person, VS Code, `scp`. At the end of the file it can be ignored silently. Section 3.
NEW | `~/.ssh/jerry` with mode 700 exists before the first call | must | once | script | command | verified | Otherwise ssh logs in and ends with 255. Section 7.
NEW | `ConnectTimeout 15`, `ServerAliveInterval 15`, `ServerAliveCountMax 3` in each host block | must | once | script | file | lab-tested (local) | `ConnectTimeout` alone does not limit a login. Section 8.
NEW | Hard time limit on each `ssh` process | must | ongoing | script | value | lab-tested (topic 23 notes) | For agent prompts, name lookup and hanging remote commands. More than 60 s plus run time. Topic 15.
NEW | Agent check before a run: `ssh-add -l`, then `ssh-add -T <key>.pub` | must | ongoing | script | command | lab-tested (local) | Triggers unlock and approval early. Section 6.
NEW | Prove that sharing is on: `ssh -G` shows `controlpath`, `ssh -O check` finds the master | must | ongoing | script | command | lab-tested (topic 23 notes; local) | Same as topic 23's new row. Section 7.
NEW | Open the shared connection with one call before anything runs in parallel; `ssh -O stop <alias>` at the end | must | ongoing | script | command | verified | Otherwise each call logs in by itself and can hit `MaxStartups`. `-O exit` also ends a person's session on the same socket. Section 7.
NEW | Classify ssh failures by their text; keep standard error apart; no `-q`, no `LogLevel ERROR` | must | ongoing | script | nothing | lab-tested (local) | Table in section 10.
NEW | After `Connection closed by ...` before the login: pause, then one call with `-v` | rec | ongoing | script | command | lab-tested (local) | Shows `Not allowed at this time` or `Exceeded MaxStartups`. Section 10.
NEW | No locale forwarding: `-F`, or `LC_ALL=C` in the remote script | rec | ongoing | script | command | lab-tested (local) | `SendEnv -LC_*` does not work. Section 10.
NEW | Windows file rules: UTF-8 without byte order mark, only the user may write | must | once | script | file | verified | Native Windows only. Section 1.
NEW | Host key brought by the user data (`ssh_keys` in cloud-init) | opt | once | script | file: user data | verified | First contact without a person; the key passes through the provider. Needs a live test. Section 4.
NEW | Optional jump host or proxy fields in the server description | opt | once | script | file | verified | `ProxyJump`, `ProxyCommand`; own timeouts for the jump host. Section 9.
NEW | Host CA | opt | once | script | nothing | verified | Not worth it for one to three servers. Section 4.
NEW | Clean removal: `ssh -O exit`, remove the `Include` line, delete `~/.ssh/jerry/` | rec | once | script | command | own knowledge | Possible because the tool owns its files. "Check, undo and time".

## 1. Which SSH client is where (December 2026)

### Takeaway

On Linux, macOS and WSL 2 the system `ssh` does everything a tool like Jerry needs. On native Windows it does all but connection sharing. There are two different `ssh.exe` on many Windows machines, Microsoft's and the one of Git for Windows, and they read keys, agents and paths differently. The tool must find out which one it calls. It must read `ssh -V` and not assume a version.

### Versions

The newest upstream release is OpenSSH 10.6 of 2026-10-06 (portable `10.6p2`). Earlier ones: 9.9 in 2024-09, 10.0 in 2025-04, 10.1 and 10.2 in 2025-10, 10.3 in 2026-04, 10.4 in 2026-07, 10.5 in 2026-08. (verified: release notes at www.openssh.com)

| Where | Client version | Evidence |
|---|---|---|
| Ubuntu 24.04 | 9.6p1 (`1:9.6p1-3ubuntu13.20`) | verified: package in the noble image |
| Ubuntu 26.04 | 10.2p1 (`1:10.2p1-2ubuntu3.8`) | verified: package in the resolute image |
| Debian 12 / Debian 13 | 9.2p1 / 10.0p1 | round 1 and topic 19 |
| Fedora, Arch | near the newest | own knowledge |
| macOS 14.0 / 14.5 / 14.6 | 9.3p2 / 9.6p1 / 9.7p1 | verified: `release.json` in apple-oss-distributions/distribution-macOS and `version.h` in apple-oss-distributions/OpenSSH |
| macOS 15.0 to 15.3 / 15.4 / 15.5 and 15.6 | 9.8p1 / 9.9p1 / 9.9p2 | the same |
| macOS 26.0 to 26.2 / 26.3 to 26.5 | 10.0p2 / 10.2p1 | the same |
| macOS 27 | not known: Apple has not published this source yet | gap |
| Windows 10 and 11, built in | **not verified for December 2026.** Known points: `8.6p1` on a machine in May 2024 ([Microsoft Q&A](https://learn.microsoft.com/en-us/answers/questions/1665425/update-schedule-for-windows-openssh)); a banner `OpenSSH_for_Windows_9.5p2` quoted in Lima's source; 8.1 on old Windows 10 (own knowledge) | gap |
| Windows, separate download | 10.4.0.0p1-Preview (2026-10-20); before it 10.0.0.0p2-Preview (2025-10), 9.8.3.0p2-Preview (2025-04), 9.5.0.0p1-Beta (2023-12). All are marked "non-production ready" | verified: [releases](https://github.com/PowerShell/Win32-OpenSSH/releases) |
| Git for Windows 2.56.1 (2026-11-30) | 10.6p1 | verified: release notes in git-for-windows/build-extra |

Security fixes reach the built-in Windows client late; users complain about it in [issue 2447](https://github.com/PowerShell/Win32-OpenSSH/issues/2447). A tool cannot change this. It can only show the version.

### Native Windows, Microsoft's build

Where: `C:\Windows\System32\OpenSSH\ssh.exe`, a "feature on demand" since Windows 10 1809. Reads `%USERPROFILE%\.ssh\config` and `%PROGRAMDATA%\ssh\ssh_config`. (verified: Microsoft Learn, OpenSSH overview; wiki of PowerShell/Win32-OpenSSH)

What is missing or different:

- **No connection sharing.** The wiki lists "Client ControlMaster" as not working. The source shows more: binding a socket for the master returns "not supported", and the code then calls `cleanup_exit(255)`. So a `ControlMaster auto` with a `ControlPath` in a config that native Windows reads should make every call end with status **255 right after a good login**. Never write `Control*` lines there. (verified in the source of `v9.5.0.0` and `latestw_all`: `contrib/win32/win32compat`, `mux.c`; the visible result needs a live test)
- **No background mode** (`ssh -f`, `-N -f`): listed as unsupported in the wiki (Project-Scope).
- **No `ssh-copy-id`.** The commands in the feature are `ssh`, `scp`, `sftp`, `ssh-keygen`, `ssh-add`, `ssh-agent`, `ssh-keyscan`, `sshd`. (verified: Microsoft Learn; round 1's "own knowledge" note is right)
- **The agent is a Windows service, off by default.** Start it once as administrator:

  ```powershell
  Get-Service ssh-agent | Set-Service -StartupType Automatic
  Start-Service ssh-agent
  ssh-add $env:USERPROFILE\.ssh\<key>
  ```

  Keys that are added stay in the registry, encrypted for the user, also after a restart. There are no lifetimes and no confirmation: the source refuses a key with such a limit, so `ssh-add -t`, `ssh-add -c` and `AddKeysToAgent 8h` fail. `AddKeysToAgent yes` sets no limit and should work. Microsoft's guide advises to back up the private key and delete the file after adding it. (verified: `contrib/win32/win32compat/ssh-agent/keyagent-request.c`, Microsoft Learn "Key-based authentication"; the older wiki page says the limits are ignored)
- **File rights replace mode bits.** `config` and private keys must belong to the user, Administrators or SYSTEM. Another account with write access to `config` gives `Bad owner or permissions on ...`; another account with any access to a private key gives `UNPROTECTED PRIVATE KEY FILE`. Files made inside `%USERPROFILE%\.ssh` inherit good rights. For files elsewhere:

  ```powershell
  icacls <file> /inheritance:r /grant:r "$($env:USERNAME):F"
  ```

  (verified: `w32-sshfileperm.c`, wiki "Security protection of various files"; the `icacls` line is own knowledge)
- **Text files:** ASCII or UTF-8, not UTF-16. PowerShell 5's `>` and `Out-File` write UTF-16 (own knowledge), so a config or key made that way is not readable. No byte order mark either (local test on 9.6). CRLF line ends are fine (local test).
- `Match exec` and `LocalCommand` run through `cmd.exe`. `ProxyCommand` is started directly, **without any shell**: give a program with its full path; pipes and `%VAR%` do not work there. (verified: `readconf.c` and `sshconnect.c` in branch `latestw_all`)

### Git for Windows' own `ssh.exe`

- A Cygwin-style program in `C:\Program Files\Git\usr\bin\`. The installer lets the user choose between it and "external OpenSSH". In Git Bash it comes first in `PATH`, in PowerShell and `cmd` normally Microsoft's comes first. (the installer option is verified in the release notes; path and order are own knowledge)
- Paths look like `/c/Users/<name>/.ssh/...`. It does not see the Windows agent service (needs a bridge; own knowledge). It has `ssh-copy-id`, `ssh-agent` in the Unix style, and askpass programs.
- Connection sharing: Lima, which has the same problem to solve, writes in its source: native Windows OpenSSH has no multiplexing "and Cygwin ssh's is unreliable", and turns it off for both. Do the same. (verified: `pkg/sshutil/sshutil.go` in lima-vm/lima)
- How to tell which one it is: `ssh -V` prints `OpenSSH_for_Windows_...` for Microsoft's build and `OpenSSH_10.6p1, OpenSSL ...` for the other. A `cygpath.exe` next to `ssh.exe` means the Git or MSYS2 build. MinGit has an `ssh.exe` without `scp` and `ssh-keygen`. (verified: the same Lima file)

Recommended: use Microsoft's build by full path, `%SystemRoot%\System32\OpenSSH\ssh.exe`, unless the admin names another one.

### WSL 2

It is a normal Linux with the client of its distribution, so everything works, sharing included, **as long as the files are in the Linux file system**.

- `/mnt/c` is mounted without real modes by default. Every file looks like `rwxrwxrwx`, `chmod` changes nothing, and `ssh` refuses a private key there. Keep keys, config and sockets in `/home/<user>/.ssh`. The alternative is the mount option `metadata` with a strict mask, for example `options = "metadata,umask=077,fmask=077"` under `[automount]` in `/etc/wsl.conf`. It changes the whole drive. (verified: MicrosoftDocs/wsl, `file-permissions.md`, `wsl-config.md`; that `ssh` refuses 0777 keys is standard)
- Unix sockets do not belong on `/mnt/c` (own knowledge).
- Windows and WSL have two different `~/.ssh`. A host entry in one is not visible in the other. VS Code on Windows reads the Windows one.
- Agent: with systemd (the default for Ubuntu installed with `wsl --install`; `[boot] systemd=true`, WSL 0.67.6 or newer) Ubuntu 26.04 has a user socket at `/run/user/<uid>/openssh_agent`; point to it with `IdentityAgent`. Ubuntu 24.04 starts an agent only in graphical sessions, so start one yourself: `eval "$(ssh-agent -s)"` in the shell, or a small user unit. Without systemd: the same `eval` line. The agent ends with the WSL machine, so expect to type the passphrase again. (verified: units in both images, `systemd.md`; that the 26.04 socket works under WSL needs a live test)

### macOS

- Agent: started by the system on demand, `SSH_AUTH_SOCK` is set in every login session. Passphrases can live in the Keychain: `ssh-add --apple-use-keychain <key>` (the old letters `-K` and `-A` are gone; `-K` now means "load resident keys"). In the config: `UseKeychain yes`, default `no`. (verified: Apple's man pages; that the system starts the agent: KeePassXC's guide)
- `UseKeychain` is unknown to every other client, also to Homebrew's OpenSSH on the same Mac (own knowledge). A config that is shared between machines needs `IgnoreUnknown UseKeychain` before it (local test: without it `ssh` stops with `Bad configuration option: usekeychain`).
- Apple's build has no USB security key support, see section 6.
- Path limit for `ControlPath`: 86 characters, see section 7.

### Linux desktops

- The system file matters on Debian and Ubuntu: `/etc/ssh/ssh_config` sends `LANG` and `LC_*` (26.04 also `COLORTERM` and `NO_COLOR`), hashes host names in `known_hosts`, turns GSSAPI on. `ssh -F <own file>` skips it. (verified: both images; local test)
- Agent: GNOME and KDE start one or set `SSH_AUTH_SOCK` (own knowledge). Upstream moved agent sockets from `/tmp` to `~/.ssh/agent` in 10.1; Ubuntu 26.04's socket unit uses `/run/user/<uid>/openssh_agent`. A tool should use `SSH_AUTH_SOCK` and never guess a path. (verified: 10.1 release notes, unit file)

### What the tool should find out at the start (nothing here connects anywhere)

```sh
command -v ssh ; ssh -V                                  # which one, which version (goes to stderr)
ssh -F none -o ControlPersist=1 -G x >/dev/null && echo "options known"
ssh-add -l ; echo $?                                     # 0 keys, 1 empty, 2 no agent
```

On native Windows: `(Get-Command ssh).Source`, `ssh -V`, `Get-Service ssh-agent`. The second line succeeds on native Windows too, because the option is parsed there and only fails later. So decide about sharing by platform, not by asking `ssh`.

### Gaps

- The version inside a fully updated Windows 11 of December 2026. Needs a look at a real machine: `ssh -V`.
- The version in macOS 27. The same command answers it.
- The result of `ControlMaster auto` on native Windows (expected: 255 after the login). Needs a live test.

## 2. Client features: minimum version, and Windows

### Takeaway

Everything a tool like Jerry needs exists since OpenSSH 8.5 (March 2021), on every platform, with one exception: the three `Control*` options do not work in native Windows builds, and writing them into the config there is worse than useless. Two options are newer than Ubuntu 24.04's client (`WarnWeakCrypto`, `RefuseConnection`, both 10.1): an unknown option stops `ssh` for every host in the file, so they need `IgnoreUnknown` or must stay out.

### Table

"Since" is the upstream release (verified: release notes at www.openssh.com/txt/release-<version>, unless marked). "Windows" means the Microsoft build (verified: `readconf.c` and other files at the tags `v9.5.0.0` and branch `latestw_all` of github.com/PowerShell/openssh-portable, and the project wiki).

| Feature | Since | Windows | Note for a tool |
|---|---|---|---|
| `Include` | 7.3 (2016) | yes | section 3 |
| `ProxyJump`, `-J` | 7.3 | yes | jump host needs its own block for its options |
| `IdentityAgent` | 7.3 | yes, a named pipe path | `none` switches the agent off |
| `AddKeysToAgent` | 7.2; with a lifetime 8.4 | yes; no lifetime | Windows' agent refuses keys with a lifetime (section 6) |
| `IdentitiesOnly` | 3.9 (own knowledge) | yes | always set it together with `IdentityFile` |
| `StrictHostKeyChecking accept-new` | 7.6 (2017) | yes | |
| `UserKnownHostsFile` with `%k` | 8.4 (2020) | yes | one file per `HostKeyAlias` |
| `HostKeyAlias` | old | yes | |
| `KnownHostsCommand` | 8.5 (2021) | present in the source, not tested | a non-zero exit of the command ends the connection |
| `UpdateHostKeys` | 6.8; on by default since 8.5 | yes | off by default as soon as `UserKnownHostsFile` is set (local test) |
| `CheckHostIP` | old; **off** by default since 8.5 | yes | leave it off |
| `ControlMaster`, `ControlPath` | 3.9 / 4.x (own knowledge) | **no** | section 7 |
| `ControlPersist` | 5.6 (2010) | **no** | |
| `%C` in `ControlPath` | 6.7 (2014) | no use | |
| `BatchMode`, `ConnectTimeout`, `ConnectionAttempts`, `ServerAliveInterval`, `ServerAliveCountMax` | old | yes | section 8; `ConnectTimeout` was ignored after the first of several `ConnectionAttempts` before 8.0 |
| `SetEnv` | 7.8 (2018) | yes | the server must allow the name (`AcceptEnv`); Ubuntu and Debian allow `LANG LC_*` |
| `ssh -G` | 6.8 (2015) | yes | prints the final settings, makes no connection |
| `ssh -Q` | 6.3 (own knowledge) | yes | lists algorithms that the client knows |
| `ssh -O check`, `exit`, `stop` | with ControlMaster | no use | |
| `ssh -O conninfo`, `ssh -O channels` | 10.3 (2026) | no use | too new to rely on |
| `Match` | 6.5 (2014) | yes, `Match exec` runs through `cmd.exe` | |
| `Tag`, `Match tagged`, `-P` | 9.4 (2023) | from 9.5 | the `Tag` line must come before the `Match tagged` block (local test) |
| `StdinNull`, `SessionType`, `ForkAfterAuthentication` | 8.7 (2021) | in the source; background mode (`-f`) is listed as unsupported | |
| `SSH_ASKPASS_REQUIRE` | 8.4 (2020) | from build 8.6 | section 5 |
| FIDO keys (`-sk`) | 8.2; PIN 8.4 | yes, built-in provider only (own knowledge: through Windows Hello) | Apple's build has no USB support; section 6 |
| Post-quantum key exchange | 9.0 default (`sntrup761`); `mlkem768` 9.9, default in 10.0 | from the 9.x builds; `mlkem768` in the 10.0 build | |
| `WarnWeakCrypto` | 10.1 (2025) | from the 10.4 build | unknown to 9.6 (local test) |
| `RefuseConnection` | 10.1 | from the 10.4 build | unknown to 9.6 (local test) |

A useful check before using a feature, without any connection: `ssh -F none -o <Option>=<value> -G x >/dev/null`. An unknown option gives `Bad configuration option: <name>` and a non-zero exit. Better than parsing version numbers.

### The post-quantum warning

From 10.1 on, `ssh` prints three lines on standard error when the key exchange is not post-quantum:

```
** WARNING: connection is not using a post-quantum key exchange algorithm.
** This session may be vulnerable to "store now, decrypt later" attacks.
** The server may need to be upgraded. See https://openssh.com/pq.html
```

(verified: `sshconnect.c` at `V_10_2_P1`.) All four target server versions offer a post-quantum exchange with default settings, so it should not appear for them. It appears for older servers, for example a provider's rescue system. It also disappears when the client sets `KexAlgorithms` itself (the code checks `kex_algorithms_set`). It is one more reason to never treat text on standard error as a failure.

### Inferences

- A tool can demand OpenSSH 8.5 as a minimum on every platform. The only common client below that is the 8.1 build of old Windows 10 installations.

### Gaps

- `KnownHostsCommand` and FIDO keys on native Windows were read in the source only, not tried.

## 3. Adding host entries without damaging the user's config

### Takeaway

Write one file that belongs to the tool, and put one `Include` line for it at the very top of `~/.ssh/config`. Or do not touch the user's config at all and call `ssh -F <own file>`. Both are used by known tools. Never append a host block to the end of the user's file: a `Host *` block above it wins, and an `Include` at the end can be switched off by the `Host` block before it.

### The rule: the first value wins

- `ssh_config(5)`: for each option the first value that is found is used, so host-specific blocks belong near the start of the file and general defaults at the end. The order of sources is: command line, then `~/.ssh/config`, then `/etc/ssh/ssh_config`. (verified: `ssh_config.5`, first section, in the noble and resolute images under `usr/share/man/man5/`)
- Exceptions: `IdentityFile`, `CertificateFile` and `SendEnv` lines add up over all matching blocks. `SetEnv` does not: only the first line counts, also against the command line. (local test)
- The lab trap, repeated here with `ssh -G` only (local test, 9.6p1). The same two blocks, in both orders:

| Order in the file | `ssh -G vps1` shows |
|---|---|
| `Host *` (`ControlPath none`, `ServerAliveInterval 0`) first, `Host vps1` second | `controlmaster auto`, `controlpersist 600`, `serveraliveinterval 0`, **no `controlpath` line** |
| `Host vps1` first, `Host *` second | the same plus `serveraliveinterval 15` and `controlpath /root/.ssh/cm-<40 hex digits>` |

  So `controlmaster auto` and `controlpersist 600` prove nothing. Without a `controlpath` line there is no sharing.

### Where the Include line must go, and why (local tests, `ssh -G`, 9.6p1)

| Test | Result |
|---|---|
| `Include` on the first line, then the user's own blocks and a `Host *` | the tool's values win |
| `Include` on the last line, after a `Host other` block | **silently ignored** for every host except `other`: the line belongs to that block (`Include` is allowed inside `Host` and `Match` for conditional inclusion) |
| the same with `Match all` on the line before the `Include` | works, but an earlier `Host *` still wins |
| options after the `Include` line | apply to all hosts as before: the blocks of the included file do not leak out |
| included file does not exist | ignored, exit 0 |
| included file is writable for group or others (mode 666) | `Bad owner or permissions on <file>`, and **every** `ssh` call of the user fails |
| file given with `-F`, mode 666 | accepted, no check |
| Windows line endings (CRLF) | accepted |
| UTF-8 byte order mark at the start | `line 1: Bad configuration option: \357\273\277host`, ssh stops |
| unknown option (`UseKeychain` on Linux) | `Bad configuration option: usekeychain`, ssh stops for every host |
| `IgnoreUnknown UseKeychain` before it, at the top or in the same block | works |

### What known tools do

| Tool | Where it writes | How it finds its text again | Host keys | Lesson |
|---|---|---|---|---|
| Vagrant, `vagrant ssh-config` | nowhere: prints a block to standard output | not needed | `StrictHostKeyChecking no`, `UserKnownHostsFile /dev/null` | good way to show the entry; the host-key lines are for local test machines only, do not copy them |
| Lima | own file per machine, `~/.lima/<name>/ssh.config`; never changes `~/.ssh/config`; the manual tells the user to add `Include ~/.lima/*/ssh.config` or to use `ssh -F` | not needed | own `known_hosts` per machine, `StrictHostKeyChecking yes`, `HostKeyAlias` | the cleanest model |
| Colima | own file `~/.colima/ssh_config`, and it **puts** `Include <file>` at the top of `~/.ssh/config`; a setting (`sshConfig: false`) turns that off | compares lines, `~` expanded | through Lima | the model for "own file plus one line". It rewrites the file in place, not through a temporary file |
| gcloud, `compute config-ssh` | a marked section **at the end** of `~/.ssh/config`, between `# Google Compute Engine Section` and `# End of Google Compute Engine Section` | regular expression over the markers; stops with an error when it finds two sections; `--remove`, `--dry-run`, `--ssh-config-file` | `HostKeyAlias=compute.<id>`, own `UserKnownHostsFile`, `CheckHostIP=no` | the end of the file is the weak place: a user's `Host *` wins. A comment in its code says that the write is not atomic |
| VS Code Remote-SSH | the config file that the user picks (`remote.SSH.configFile`) | it edits `Host` blocks | default files | reads `Include` files too (own knowledge) |
| Multipass | no host entry: its documents and `src/ssh` never mention `~/.ssh/config`. It has its own RSA key in the service's data folder (`ssh-keys/id_rsa`) and logs in with libssh, not with the system `ssh` | not needed | inside the service | the model "do not touch the user's SSH at all". The user must add a key by hand to use plain `ssh` |

(verified in the sources named: `templates/commands/ssh_config/config.erb` in hashicorp/vagrant; `website/content/en/docs/usage/ssh.md` and `pkg/sshutil` in lima-vm/lima; `app/app.go` in abiosoft/colima; `lib/surface/compute/config_ssh.py` in Google Cloud SDK 570.0.0; `docs/remote/troubleshooting.md` in microsoft/vscode-docs; `src/ssh/openssh_key_provider.cpp` and `docs/` in canonical/multipass, state of 2026-12-19)

### `-F` or `Include`? Use both, for different callers

| | Tool calls `ssh -F ~/.ssh/jerry/config <alias>` | `Include` line in `~/.ssh/config` |
|---|---|---|
| Changes the user's file | no | one line |
| Skips `/etc/ssh/ssh_config` and the user's `Host *` | **yes**, so the result is the same on every machine: no `SendEnv LC_*`, no foreign `ControlPath none`, no `ProxyJump` for everything | no |
| `ssh <alias>` works for the person, VS Code, `scp`, `rsync` | no | **yes** |
| Fails when the user's config has an error | no | yes |
| The user's own settings (a company proxy, a password-manager agent) | not used, must be repeated in the tool's file | used |

Suggestion: the tool itself always passes `-F`. The `Include` line is an offer for the person, made once, with the exact line shown first, and with a "no" that leaves the tool fully working. This also settles the wish for `ssh <alias> "<command>"`: the same file serves both.

### Layout

```
~/.ssh/jerry/                 mode 700
~/.ssh/jerry/config           mode 600, written by the tool only
~/.ssh/jerry/known_hosts.d/   one file per alias, the pins
~/.ssh/jerry/<40 hex digits>  sockets, made by ssh
```

```sshconfig
# ~/.ssh/jerry/config. Written by <tool>. Changes by hand are lost.
Host <alias>
    HostName <ip>
    Port 22
    User <admin user>
    IdentityFile ~/.ssh/<key file>
    IdentitiesOnly yes
    HostKeyAlias <alias>
    UserKnownHostsFile ~/.ssh/jerry/known_hosts.d/%k
    StrictHostKeyChecking yes
    ConnectTimeout 15
    ServerAliveInterval 15
    ServerAliveCountMax 3
    ControlMaster auto
    ControlPath ~/.ssh/jerry/%C
    ControlPersist 10m
```

- Round 1 used `~/.ssh/known_hosts.d/<alias>` and `~/.ssh/cm-%C`. Both work. One folder for all of it makes backup and removal simple.
- One `Host` block per server, no `Host *` in this file. A `Host *` in an included file would change every other server of the user.
- Leave the three `Control*` lines out on native Windows (section 1).
- `IdentitiesOnly yes` and an agent work together: the key file named in `IdentityFile` may be the `.pub` file when the private half is only in the agent. (verified: `ssh_config(5)`)
- The alias: lower-case letters, digits, `-`; no dots, so that it can never be a real DNS name; not a name that the user's config already has. Check before writing: `ssh -G <alias> | grep '^hostname '` prints the alias itself when nothing is defined for it. (local test)

### Edit rules for the one Include line

1. Read `~/.ssh/config`. Missing: create `~/.ssh` (700) and the file (600) with just this line.
2. The line is `Include ~/.ssh/jerry/config`. Look for it as a whole line, spaces trimmed, upper and lower case ignored in the keyword, `~` and the full path treated as equal. Found **before** the first `Host` or `Match` line: nothing to do. Found later: report it, do not move it without asking.
3. Not found: copy the file to `config.<tool>-backup-<date>`, then write the new text into a temporary file **in the same directory**, with the same mode and owner, and rename it over the old one. When `~/.ssh/config` is a symbolic link (dotfile managers), do this to the target, or the link is replaced by a file.
4. Put the line first, with one comment line above it and an empty line below. Change nothing else. Keep the line ends of the file (CRLF on Windows). Write UTF-8 without a byte order mark.
5. Prove it: `ssh -G <alias>` before and after. For one other host of the user, the output must be identical.
6. Undo: remove exactly these lines. The tool's folder can then be deleted.

One owner per file is what makes this safe: the user's file belongs to the user, the tool's file belongs to the tool.

For a person, the same steps as a shell script (local test: a second run changes nothing, a symbolic link stays a link, the mode stays 600, `ssh -G` for another host is identical before and after, and the tool's `ControlPath` wins over a later `Host *` with `ControlPath none`):

```sh
f=~/.ssh/config ; line='Include ~/.ssh/jerry/config'
[ -e "$f" ] || { mkdir -p ~/.ssh ; chmod 700 ~/.ssh ; : > "$f" ; chmod 600 "$f" ; }
t=$(readlink -f "$f")                             # follow a link to the real file
grep -qixF -- "$line" "$t" || {
  cp -p "$t" "$t.before-jerry"
  tmp=$(mktemp "$t.XXXXXX") && cp -p "$t" "$tmp" &&
    { printf '# added by <tool>\n%s\n\n' "$line" ; cat "$t" ; } > "$tmp" && mv "$tmp" "$t"
}
```

The `grep` finds the line anywhere in the file, so check its position too (rule 2).

### Check (reads only, no connection)

```sh
ssh -G <alias> | grep -Ei '^(hostname|user|port|identityfile|identitiesonly|hostkeyalias|userknownhostsfile|stricthostkeychecking|connecttimeout|serveralive|controlmaster|controlpath|controlpersist)'
```

Done when every value is the one from the tool's file and a `controlpath` line is there. `ssh -G` prints the effective values, so this is the test that finds the first-value trap. Run it once with and once without `-F` when the `Include` line is in use: a difference means that the user's own config changes something.

### Inferences

- "Jerry may write an SSH config entry" is safe when Jerry owns the file. The risk is only in editing somebody else's file, and that shrinks to one line, once.

### Gaps

- Not tested: whether VS Code, JetBrains tools and PuTTY-based programs follow the `Include` line on each platform.

## 4. known_hosts for servers that come and go

### Takeaway

Give each server one name that never changes (`HostKeyAlias <alias>`) and one file that belongs to the tool (`UserKnownHostsFile ~/.ssh/jerry/known_hosts.d/%k`). A rebuilt server then means "replace this one file", a reused IP address means nothing, and the user's own `known_hosts` is never touched. For one to three servers a certificate authority is not worth it.

### Findings

- **The lookup name.** With `HostKeyAlias`, `ssh` looks up exactly that word: no address, no port. Without it, the name is `HostName`, or `[HostName]:port` for a port other than 22. So a changed IP address or port needs no change in known_hosts. (verified: `get_hostfile_hostname_ipaddr` in `sshconnect.c`, 9.6p1) The alias is turned into lower case first (`ssh.c`); use lower-case aliases.
- **One file per host.** `UserKnownHostsFile ~/.ssh/known_hosts.d/%k` is the pattern that the OpenSSH 8.4 release notes themselves give; `%k` is the `HostKeyAlias`, or the host name when there is none. Local test: `ssh -G` prints the expanded path. One line in a common block serves all hosts.
- **The extra keys.** `UpdateHostKeys` is on by default only when `UserKnownHostsFile` is not changed. With a file of its own the tool's hosts do not learn further host keys. That is what a pin wants. (verified: `readconf.c`; local test: `updatehostkeys true` against `false`)
- **`CheckHostIP`** is off by default since 8.5: "It provides insignificant benefits while making key rotation significantly more difficult". Older clients (8.4 and before) still have it on and would write IP entries into the pin file; set `CheckHostIP no`, as gcloud does.
- **One key is enough.** The client moves the key types that it already knows for a host to the front of its list (`order_hostkeyalgs`). A pinned ed25519 line is therefore enough; round 1's `HostKeyAlgorithms ssh-ed25519` is not needed, and it would also refuse an ed25519 host certificate.
- **Hashed entries.** Debian and Ubuntu set `HashKnownHosts yes` in `/etc/ssh/ssh_config` (images of both releases read). A hashed line hides the name, `ssh-keygen -F <name>` still finds it. In the tool's own file with aliases there is nothing to hide: write plain lines. With `ssh -F <own file>` the system file is not read and the default is `no`.
- **Removing.** `ssh-keygen -R <name> -f <file>` removes all keys of the name and keeps a backup `<file>.old`. It exits 0 also when the name is not there (`Host <name> not found in <file>`). `ssh-keygen -F <name> -f <file>` exits 1 when nothing is found, so `-F` is the check, not `-R`. (local test) With one file per host, deleting the file is simpler.
- **What a changed key looks like.** `REMOTE HOST IDENTIFICATION HAS CHANGED!`, then `Host key for <name> has changed and you have requested strict checking.` and `Host key verification failed.`, exit 255. With `accept-new` the result is the same: it accepts unknown keys only. With `no` ssh would go on, with password and keyboard-interactive login switched off. (verified: `check_host_key`)
- **An unknown key with `StrictHostKeyChecking yes`:** `No ED25519 host key is known for <name> and you have requested strict checking.` and `Host key verification failed.`, exit 255.

### When does the key of a server change?

| Event | New host keys? | What the tool should do |
|---|---|---|
| Reboot, IP change, port change | no | nothing |
| Provider "rebuild" or "reinstall" | yes | treat as a new server: get the fingerprint from the console again |
| New cloud-init instance ID on the same disk (restore, migration, clone) | yes with cloud-init's default (`ssh_deletekeys: true`), no with round 1's `ssh_deletekeys: false` | lab-tested (topics 22 and 23 notes) |
| The old server is gone and its IP address belongs to somebody else | yes | with `StrictHostKeyChecking yes` and the alias pin, ssh refuses; delete the alias, do not "fix" the key |
| Someone sits in the middle | yes | the same message. Only a person with the console can tell the difference |

So the tool must never remove or replace a pin by itself because of the error message. It may do so in one case: it changed the host keys itself through an open, already verified session.

### Pinning, in three ways

1. **Compare with the console** (round 1, 1.2). `ssh-keyscan -t ed25519 <ip>`, fingerprint with `ssh-keygen -lf`, a person compares it with the web console. cloud-init prints fingerprints and full keys there (lab-tested, topic 22 notes).
2. **`accept-new` on the first connection.** Cheap, but it trusts the network once. Acceptable for a key login; not for a login that sends the root password.
3. **Bring your own host key.** cloud-init's user data can carry the host key pair: `ssh_keys: {ed25519_private: ..., ed25519_public: ...}`, optionally with `ed25519_certificate`. Then no new keys are generated, and the tool knows the key before the server exists. (verified: `cloudinit/config/cc_ssh.py` and the schema in the noble image) The price: the private host key passes through the provider and stays in the instance's user data. The schema itself warns: "Your ssh keys might possibly be visible to unprivileged users on your system". The provider can read the disk anyway, so for this purpose the loss is small. Replace the key later through the verified session if that matters. This is a way to do item 1.2 without a person, for providers that take user data (topic 12).

### Host certificates with a small CA

What it takes (the signing part was tried locally with throwaway keys):

```sh
ssh-keygen -t ed25519 -f ~/.ssh/jerry/host_ca                       # once, with a passphrase
ssh-keygen -s ~/.ssh/jerry/host_ca -I <alias> -h -n <alias> -V +52w ssh_host_ed25519_key.pub
# on the server: /etc/ssh/ssh_host_ed25519_key-cert.pub (root, 644) and in a drop-in:
#   HostCertificate /etc/ssh/ssh_host_ed25519_key-cert.pub
# on the client, one line for all servers:
#   @cert-authority <pattern> ssh-ed25519 AAAA...
```

- The name in `-n` must equal the `HostKeyAlias` when one is set, otherwise the `HostName` (verified: `sshkey_cert_check_host` call in `sshconnect.c`).
- It does **not** solve the first contact: to sign the host key you must first have it from a trusted place. Round 1 (item 29) says that a host CA removes the check for new servers. That is true only if the key is created and signed before the server starts (way 3 above).
- It adds a secret to protect and a date after which logins fail.
- Verdict: not worth it for one to three servers and one laptop. It starts to pay with several clients or with servers that are rebuilt often.

### Inferences

- The pin file is as valuable as the key. Back up `~/.ssh/jerry/` together with the tool's server descriptions, but without the private keys.
- Way 3 makes a rebuild fully automatic: same host key, same alias, no question.

### Gaps

- Way 3 was read in cloud-init's source and schema, not run. Needs a live test (NoCloud in the lab is enough).

## 5. First contact with a server that gives only a root password

### Takeaway

Best: let the provider inject the public key when the server is created; then no password login is needed at all. Second best: a person pastes one line in the web console. If the password must be used, `ssh` itself can take it from a helper program (`SSH_ASKPASS` with `SSH_ASKPASS_REQUIRE=force`, OpenSSH 8.4 and later). That is a standard mechanism and needs no extra tool. Pin the host key first, allow one password prompt, and never let the helper answer the host key question.

### The three ways compared

| Way | What it needs | Main risk |
|---|---|---|
| Provider injects the key (panel or API field, cloud-init) | the public key before the server exists | the provider's user data comes back on a rebuild (new instance ID): lab-tested, topic 22 and 23 notes; some images put the key only in the default user's file |
| A person pastes a line in the web console | a console login with the root password | typing errors, keyboard layout problems of noVNC, a line broken by the terminal; check with `ssh-keygen -lf /root/.ssh/authorized_keys` on the console |
| Password login through `SSH_ASKPASS` | OpenSSH 8.4 or later on the client; `PermitRootLogin yes` and password login on the server (a provider image usually has it, the stock Ubuntu image does not: topic 23 notes, section 1) | the password sits in the environment or in a file of the admin's account for a short time; a wrong host key would hand the root password to an attacker |

### How `SSH_ASKPASS` works (verified: `readpass.c`, `sshconnect2.c`, `sshconnect.c` of 9.6p1; `ssh(1)`, section ENVIRONMENT)

- `ssh` starts the program named in `SSH_ASKPASS` with the prompt text as its only argument and reads one line from its standard output. An exit status other than 0 means "no answer". There is no shell and there are no extra arguments, so the variable must hold the path of one executable file.
- `SSH_ASKPASS_REQUIRE`: `never`, `prefer` or `force`. `force` uses the helper for every prompt, with or without a terminal and without `DISPLAY`. New in 8.4 (release notes 8.4). Before 8.4 the helper ran only with `DISPLAY` set and no controlling terminal; that is why old scripts use `setsid`.
- The password prompt is `<user>@<host>'s password: `, with the `HostKeyAlias` in place of the host when one is set. Keyboard-interactive prompts carry the server's own text.
- `BatchMode=yes` switches both password methods off. So this one call must run without it.
- `ssh` closes all inherited file descriptors above 2 when it starts (`closefrom`), so the secret cannot travel through an extra pipe. It has to be an environment variable or a file with mode 600. Delete the file right after the call.
- The helper is called for **every** prompt, the host key question included. If the host key is unknown and the helper answers with the password, `ssh` asks again ("Please type 'yes', 'no' or the fingerprint: ") and never stops: the loop in `confirm()` has no limit. The log of the first attempt at this topic shows 49,268 such calls in a few minutes.
- `NumberOfPasswordPrompts` is 3 by default. A helper that gives the same wrong password three times makes three failed logins, which is enough to feed fail2ban or the sshd penalties. Set it to 1.

### The recipe (Linux, macOS, WSL; the parts were checked against the source, the whole recipe needs a live test)

Helper file, mode 700, in the tool's own directory (not in `/tmp`, which can be mounted `noexec`):

```sh
#!/bin/sh
# answers password prompts only; every other prompt gets "no answer"
case "$1" in
  *"'s password: "|*"Password: ") printf '%s\n' "$BOOTSTRAP_PW" ;;
  *) exit 1 ;;
esac
```

For any other prompt it exits with 1. For the host key question `ssh` takes that as "no" and stops. The call, once per server, after the host key has been pinned (section 4):

```sh
SSH_ASKPASS=<dir>/askpass SSH_ASKPASS_REQUIRE=force BOOTSTRAP_PW=<root password> \
ssh -o StrictHostKeyChecking=yes -o NumberOfPasswordPrompts=1 -o PubkeyAuthentication=no \
    -o PreferredAuthentications=password,keyboard-interactive \
    -o ControlPath=none -o ConnectTimeout=15 -o ServerAliveInterval=15 \
    root@<alias> 'umask 077; mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys' < <key>.pub
```

- `PubkeyAuthentication=no` keeps the keys of a full agent from using up `MaxAuthTries` before the password is tried. `ControlPath=none` keeps this root connection from staying open.
- Set the variables in the environment of the child process only. Do not type the password into a shell command line: it would land in the shell history.
- Then prove the key and throw the password away: `ssh -o ControlPath=none -o BatchMode=yes root@<alias> true`, then change the root password (item 1.1).
- `ssh-copy-id` does the same job with the same `ssh`, so the two variables work with it too, but it first tries to log in with each key, which costs one failed login per key (verified: `ssh-copy-id(1)`). It does not exist on native Windows.

Local test of the mechanism with `ssh-add`, which uses the same function for its prompts (no terminal, no `DISPLAY`, `SSH_ASKPASS_REQUIRE=force`): the helper was called with the prompt as its only argument, and the key was unlocked. With a **wrong** passphrase `ssh-add` asked again without an end (380 calls in one minute, until it was killed): its next prompt starts with `Bad passphrase, try again`. A helper that unlocks a key must answer `Enter passphrase for ...` once and exit with 1 on `Bad passphrase`. For `ssh` itself `NumberOfPasswordPrompts=1` is the limit.

### On Windows

- `ssh.exe` honours `SSH_ASKPASS_REQUIRE` from build 8.6 on. Build 8.1 (the one that Windows 10 shipped with) has the older rule (`DISPLAY` must be set) and does not know the variable. (verified: `readpass.c` at the tags `v8.1.0.0`, `v8.6.0.0`, `v9.5.0.0` and on the branch `latestw_all` of github.com/PowerShell/openssh-portable)
- The helper is started with `CreateProcessW` (verified: `contrib/win32/win32compat/w32fd.c`), so it must be something that Windows can start directly: an `.exe`, or a `.cmd` file. A `.ps1` or `.py` file is not. That a `.cmd` helper works end to end needs a live test. The question for topic 15: a small console `.exe` that a Python installer creates (an entry point) would be the clean helper.

- Round 1's replacement for `ssh-copy-id` on Windows (item 5) does not work as written. PowerShell has no `<` operator, and `cmd.exe` does not treat single quotes as quotes, so it would run the `&&` and `>>` parts on the laptop. (own knowledge) For a person in PowerShell:

  ```powershell
  Get-Content $env:USERPROFILE\.ssh\<key>.pub | ssh root@<ip> "umask 077; mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys"
  ```

  A tool that starts `ssh.exe` without a shell and writes to its standard input has no such problem (topic 15).

### Why not `sshpass`

Round 1 is right to avoid it, but the reason needs one more line: `sshpass` is an extra package on every platform, does not exist for native Windows, and does what the two variables above do without it. Its options put the password in an argument (`-p`), in the environment (`-e`) or in a file (`-f`). (own knowledge for the option list)

### The same without any password: give the server the key at birth

Check in this order, before a password is used at all:

1. Does the provider's order form or API take an SSH key or user data? Then use it, and the password path disappears (topic 12).
2. Does the web console work? Then a person can paste one line. Make it short: an ed25519 public key has only 68 characters of base64. Consoles without a clipboard need typing, and a typing error only means that the login fails.
3. Only then the password through askpass.

### Inferences

- A tool can automate item 1.3 fully when the host key is already pinned. The order "pin first, password second" is what makes it safe.
- After this step no part of the tool needs a password again. The askpass helper should be deleted at the end of the bootstrap.

### Gaps

- The whole recipe against a real sshd with a password: needs a live test (one call on 24.04, one on 26.04), and one on native Windows with a `.cmd` or `.exe` helper.

## 6. Keys, agents, hardware keys

### Takeaway

One ed25519 key per tool (not per server) with a passphrase, held by an agent, plus one offline backup key in every `authorized_keys`. Test the agent before a run with `ssh-add -T <key>.pub`: it forces the approval or the unlock at a moment when a person is looking. Agents that ask for approval (1Password, Bitwarden, Secretive, `ssh-add -c`) do not fail under `BatchMode`; they make `ssh` wait without a limit. With connection sharing one approval covers a whole run.

### Which key type

- `ed25519`: accepted by every server version here and by every client. Round 1's `-a 100` is fine: it sets the number of KDF rounds, the default is 16 (now verified: `ssh-keygen(1)`).
- `ed25519-sk` (hardware key): the private half cannot be copied. Each new connection needs a touch. Fits a tool only together with connection sharing. Not every client can use it: see the platform notes below.
- A post-quantum signature key type (`ssh-mldsa44-ed25519`) arrived in OpenSSH 10.6. No target server knows it. Ignore it for now.

### One key for all servers, or one per server?

- The private keys would sit in the same folder, under the same passphrase, in the same agent. Whoever takes one takes all. So separate keys give almost no protection for one admin with one laptop.
- What a separate key per server does give: revoking it for one server is a clean cut, and a server owner who compares public keys cannot link two servers to one person (topic 13).
- What it costs: a full agent. sshd allows 6 tries (3 with round 1's `MaxAuthTries 3`), and the client offers agent keys one by one. `IdentitiesOnly yes` plus `IdentityFile` solves this.
- Suggestion: one key for the tool, separate from the admin's other keys (GitHub and so on), and an option to use another one per server. Round 1 says "one key per server or per purpose"; per purpose is enough.

### The backup key

- A second ed25519 key with its own passphrase, made once, stored offline (for example on a USB stick in a drawer, with its passphrase in the password manager), its public half in every `authorized_keys` from the first day.
- Test it once per server, without the alias: `ssh -F none -o UserKnownHostsFile=<pin file> -o HostKeyAlias=<alias> -o IdentityAgent=none -o IdentitiesOnly=yes -i <backup key> <user>@<ip> true`. The obvious test, `ssh -i <backup key> <alias> true`, proves nothing: the alias has its own `IdentityFile`, those lines add up, and the normal key is tried too (local test). A shared connection makes it worse, because then no key is used at all.

### The agent

Checks that a tool can run (verified: `ssh-add(1)`, EXIT STATUS):

| Command | Exit 0 | Exit 1 | Exit 2 |
|---|---|---|---|
| `ssh-add -l` | the agent holds keys | the agent is empty (or an error) | no agent can be reached |
| `ssh-add -T <key>.pub` | this key can sign now | it cannot | no agent |

Local test with a throwaway key and a private agent: the exit codes are as in the table. For a key that is not loaded, `ssh-add -T` says `Agent signature failed for <key>.pub: agent refused operation`.

`ssh-add -T` makes a real signature, so it triggers the approval or unlock dialog of a password manager. `ssh-add -l` does not have to (own knowledge). Round 1's check with `ssh-add -l` alone is too weak: any other key in the agent also gives exit 0. Compare the fingerprint, then use `-T`.

- **Lifetimes.** `ssh-add -t 8h <key>`, or `AddKeysToAgent 8h` in the config (since 8.4), or `ssh-agent -t 8h` as a default for all keys. Without them a key stays until the agent ends.
- **What `BatchMode=yes` does with an encrypted key that is not in the agent:** `ssh` skips it without a word and ends with `Permission denied (publickey).` That looks like a server problem. So check the agent first and say "your key is locked" instead. (verified: `load_identity_file` in `sshconnect2.c`)

### Agents that ask a person: what happens in an automated run

`BatchMode=yes` removes only the prompts of `ssh` itself. The agent is another program. `ssh` sends it a signing request and waits; the read has no timeout (verified: `authfd.c`, 9.6p1). So approval prompts do work with `BatchMode`, and an unanswered prompt hangs the call until somebody kills it, or until the server's `LoginGraceTime` closes the connection. With `LoginGraceTime 30` the person has 30 seconds.

| Agent | Where the key is | Does it ask? | What it means for a tool |
|---|---|---|---|
| OpenSSH `ssh-agent` | memory, until the lifetime ends | no; with `ssh-add -c` for each use, through askpass | best fit |
| macOS Keychain plus the system agent | passphrase in the login keychain | no | best fit on a Mac: `ssh-add --apple-use-keychain <key>` once, then `ssh-add --apple-load-keychain` or `UseKeychain yes` with `AddKeysToAgent yes` (verified: Apple's `ssh-add(1)` and `ssh_config(5)`; `UseKeychain` is `no` by default) |
| Windows `ssh-agent` service | registry, encrypted for the Windows user, **permanent** | no | works; no lifetime possible, see section 1 |
| 1Password | vault | yes. "Ask for approval": every time, per application and terminal session, or per application (default in new versions). "Approval lasts": until lock, 8 hours (default), 24 hours, until 1Password quits | the prompt is **held back when the requesting program is not in the foreground**; only a dot on the icon shows that a request waits. A tool that runs in the background can wait for ever ([1Password](https://www.1password.dev/ssh/agent/authorization)) |
| Bitwarden | vault, desktop app must run | setting "Ask for authorization when using SSH agent"; a locked vault asks for the unlock first | socket `~/.bitwarden-ssh-agent.sock` (other paths for the App Store, Snap and Flatpak builds); on Windows the OpenSSH agent service must be **disabled**, both use the same pipe ([Bitwarden](https://bitwarden.com/help/ssh-agent/)) |
| KeePassXC | database; it is **not** an agent, it adds keys to a running agent on unlock and removes them on lock | optional confirmation and lifetime per key | behaves like the agent behind it (verified: `docs/topics/SSHAgent.adoc` in keepassxreboot/keepassxc) |
| Secretive (macOS) | Secure Enclave, cannot be exported | per key: Touch ID or only a notification | the key dies with the Mac, so a backup key is a must (verified: README and FAQ of maxgoedjen/secretive) |
| macOS built-in, `sc_auth create-ctk-identity` with `/usr/lib/ssh-keychain.dylib` | Secure Enclave | Touch ID, or none, chosen at creation | works on macOS 26 (one comment: also 15), reported by users; no Apple document found ([gist](https://gist.github.com/arianvp/5f59f1783e3eaf1a2d4cd8e952bb4acf)) |

Rules that follow:

1. Run `ssh-add -l`, then `ssh-add -T <key>.pub`, before the first connection of a run. Say in plain words what the person has to click.
2. Then open the shared connection once. All later commands of the run use it and ask nothing.
3. On native Windows there is no sharing, so "ask every time" means one click per command. Tell the person to choose approval per application, or to use a plain agent for the tool's key.
4. Name the agent in the config when it is not the default: `IdentityAgent "<socket path>"`. A tool started from a desktop icon often has no `SSH_AUTH_SOCK`. On macOS the socket variable set in `.zshrc` is not seen by programs started from the Dock (own knowledge).

### Hardware keys (`ed25519-sk`)

- Every new connection needs a touch. `BatchMode=yes` does not skip it, it only hides it: the notice "Confirm user presence for key ..." then goes to an askpass program and never to the terminal, and that program starts only with `DISPLAY` set or `SSH_ASKPASS_REQUIRE=force`. Otherwise nothing at all is shown while `ssh` waits. The tool must say "touch your key now" itself. A key made with `-O verify-required` asks for its PIN even in batch mode. (verified: `identity_sign` in `sshconnect2.c`, `notify_start` in `readpass.c`, 9.6p1)
- `-O no-touch-required` at creation does not help alone: sshd refuses such signatures unless the line in `authorized_keys` starts with `no-touch-required`. (verified: `ssh-keygen(1)`, `sshd(8)`)
- `-O resident` stores the key handle on the device; `ssh-keygen -K` writes it to files on a new laptop. That makes the hardware key a good **backup** key: no file to lose. (verified: `ssh-keygen(1)`)
- Buy two. A lost single key is a lost server, apart from the console.

Platform support of USB keys:

| Platform | State |
|---|---|
| Linux | built in (needs the udev rules of `libfido2`; own knowledge) |
| macOS | Apple's `ssh` is built without the USB part: a report of June 2026 for macOS 26 still says so ([article](https://eamonnbell.webspace.durham.ac.uk/2026/06/09/fido2-ssh-auth-using-macos/)). It needs a provider library or another OpenSSH build; Homebrew has a formula [openssh-sk-provider](https://formulae.brew.sh/formula/openssh-sk-provider) (seen in search results only) |
| Windows | the source of the Microsoft build accepts only the built-in provider; it talks to Windows Hello (`webauthn.dll`; own knowledge) and shows its own window |
| WSL 2 | no USB by default. `usbipd-win` attaches the device: `usbipd bind` once as administrator, `usbipd attach --wsl --busid <id>` after every plug-in, and Windows cannot use the key meanwhile (verified: MicrosoftDocs/wsl, `connect-usb.md`). Shorter way: use the Windows `ssh.exe` or an agent bridge (own knowledge) |

### Inferences

- For one admin with one to three servers: a file key with a passphrase in the normal agent for the tool, and a hardware key or a second file key as backup. A hardware key as the tool's daily key is possible only with sharing.
- `LoginGraceTime 30` (round 1) and an approval dialog do not fit well together. Pre-approve with `ssh-add -T`, or use 60.

### Gaps

- Not tested: how each password manager reacts to `ssh-add -T` from a tool without a window. Needs a live test per product.
- The exact list of Bitwarden's approval options is only in a screenshot of its help page.

## 7. Connection sharing in detail

### Takeaway

Sharing turns about nine round trips and a full server-side login per command into two round trips. Over 150 commands that saves 2.6 to 4.4 minutes at 150 to 250 ms, plus the server's own login work. The price: a shared connection hides sshd changes, a dead master makes every command wait, and native Windows does not have it.

### How it works (verified: `mux.c`, `ssh.c`, `clientloop.c`, `readconf.c` of 9.6p1; `ssh_config(5)`)

- With `ControlMaster auto`, `ControlPath <path>` and `ControlPersist <time>`, the first `ssh` call logs in, makes a socket at `<path>`, and leaves a background process behind that keeps the connection. Every later call with the same path is only a small client of that process.
- `ControlPersist 10m` counts from the moment when the last command ended, not from the login. `yes` or `0` means "until told to stop".
- The first call decides everything about the connection: `ServerAliveInterval`, `ServerAliveCountMax`, the key, the user, the ciphers. The same options on a later call through the socket have no effect.
- `%C` is a SHA-1 hash (40 hex digits) of the local host name, the remote `HostName`, the port, the user and the `ProxyJump` value (the last one only since 9.6, when the token `%j` arrived). **The key and the alias are not part of it.** Two aliases with the same address, port and user share one connection even when they name different keys (local test: same `controlpath` for both; a different user, port or jump host gives a different one). So a test of a new key through a second alias proves nothing unless it says `-o ControlPath=none`.
- A stale socket (the master is gone, the file is still there) is not a problem with `ControlMaster auto`: the client gets "connection refused", removes the file and logs in normally. With `ControlMaster no` it prints `Control socket connect(<path>): Connection refused`, leaves the file and logs in normally.
- If the directory of `ControlPath` does not exist or is not writable, the login works and then `ssh` ends with status 255 (`unix_listener: cannot bind to path ...`): `muxserver_listen` calls `cleanup_exit(255)`. Create the directory first.

### Path length

The socket address holds 108 bytes on Linux and 104 on macOS (own knowledge for the macOS number; the client's check is `sizeof(addr.sun_path)`). The master first makes a temporary name: the path plus a dot and 16 random characters. So the usable length of the final path is **90 characters on Linux and 86 on macOS**, not 107 and 103. `~/.ssh/jerry/%C` is short enough for any normal home directory: `/Users/<name>/.ssh/jerry/` plus 40.

### The directory

Whoever can open the socket can run commands on the server without a key. The socket file itself is made with `umask 0177` (owner only). The directory must not be writable by others; `ssh_config(5)` says so too. Use `~/.ssh/jerry/` with mode 700. Do not use a fixed name in `/tmp`.

### Check that sharing is really on

```sh
ssh -G <alias> | grep -i '^controlpath '     # must print a path; no line, no sharing
ssh -O check <alias>                         # "Master running (pid=...)", exit 0
```

Both answers of a missing setup are exit 255: `No ControlPath specified for "-O" command` (sharing is off) and `Control socket connect(<path>): No such file or directory` (on, but no master is running yet). `ssh -O exit <alias>` ends the master at once ("Exit request sent.") **and every session that runs over it**. `ssh -O stop <alias>` removes the socket, lets running commands finish, and then the master ends by itself. (verified: `mux_master_process_terminate`, `mux_master_process_stop_listening` in `mux.c`, `client_stop_mux` in `clientloop.c`) The messages go to standard error. None of these calls opens a network connection. (local test for the 255 cases, lab-tested in topic 23 notes for the positive one)

### What it saves

Round trips, counted from the protocol and the client source (calculated, not measured):

| | Steps | Round trips |
|---|---|---|
| Fresh connection plus one command | TCP, banner, key exchange, service request, "none" request, key query, signature, channel open, command | 9 |
| Command over the shared connection | channel open, command | 2 |

| Round-trip time | Fresh | Shared | Saved per command | Saved over 150 commands |
|---|---|---|---|---|
| 150 ms | 1.35 s | 0.30 s | 1.05 s | 2.6 min |
| 200 ms | 1.80 s | 0.40 s | 1.40 s | 3.5 min |
| 250 ms | 2.25 s | 0.50 s | 1.75 s | 4.4 min |

The server's work for a login comes on top: key exchange, PAM, the MOTD scripts. Under emulation: 0.14 to 0.23 s for a shared command, 2.5 s for a fresh one without MOTD scripts and 5 to 9 s with them on 24.04, 7 to 13 s on 26.04 (lab-tested (topics 22 and 23 notes); a real VPS is several times faster). Two more gains: ten shared commands do not count for `ufw limit`, and an open shared connection keeps working during an sshd penalty (lab-tested (topic 23 notes, 4.5)).

### When a fresh connection is a must

A shared connection was authenticated in the past. It says nothing about the sshd that runs now. Lab: a root session opened before the change still ran commands as root after root login was forbidden; it also survives `reload`, a socket restart and a failed restart (lab-tested (topic 22 notes, 2e and section 3)). So:

```sh
ssh -o ControlPath=none <alias> true         # a real login, the shared one stays untouched
```

Do this after every change of sshd, keys, users, groups, the firewall or fail2ban. Keep the shared connection open while you test: it is the way back.

After a group change (for example `usermod -aG docker <user>`) the shared connection still has the old groups, because they are set at login. Run `ssh -O exit <alias>` and start again. (own knowledge)

A fail2ban ban freezes the shared connection too; it recovers after the unban (lab-tested (topic 22 notes)).

### Traps

- **Start race.** Several `ssh` calls started at the same moment without a master each make their own login. One becomes the master, the others print `ControlSocket <path> already exists, disabling multiplexing`. More than ten at once hit `MaxStartups`. A report of August 2026 describes this for Ansible-style use ([mailing list](https://lists.mindrot.org/pipermail/openssh-unix-dev/2026-August/042697.html)). Cure: start one call first (`ssh <alias> true`), wait for it, then the others.
- **`MaxSessions`** (10 by default) limits the commands that run **at the same time** over one connection. The eleventh gets `Session open refused by peer`. Round 1's drop-in must not set it to 1 for a tool that shares. (verified: `sshd_config(5)`, `mux.c`)
- **Do not start the master with `-v` from a program that reads standard error.** The background master closes its standard error, except in debug mode. With `-v` it keeps the caller's pipe open, and a caller that waits for the end of that pipe waits until `ControlPersist` runs out. (verified: `control_persist_detach` in `ssh.c`, release notes 7.3; the effect on the caller is an inference)
- **OpenSSH 10.1** had a bug that made terminal sessions with `ControlPersist` unusable; 10.2 fixed it four days later. (verified: release notes 10.2)
- **Sleep.** After the laptop slept, the master may be dead without knowing it. With `ServerAliveInterval 15` and `ServerAliveCountMax 3` it ends within about a minute, and the next call logs in again. Without them the next command hangs. (inference from section 8)
- **The person and the tool can share one socket.** With the `Include` line both use the same `ControlPath`. Then `ssh -O exit` by the tool also closes the person's open terminal. At the end of a run use `ssh -O stop <alias>`. Use `-O exit` only when the connection must go: before a reboot, after a group change, after a hardening step. Or give the tool its own path with `-o ControlPath=~/.ssh/jerry/run-%C` on each call.

### What a tool can do on native Windows

There is no sharing (section 1). In order of preference:

1. **Fewer connections:** send one script per step on standard input, `ssh <alias> "bash -s" < step.sh`, with a marker line after each part. One login per step, not per command (topic 15).
2. **WSL 2:** run the whole tool there. Everything in this section works.
3. **Pace:** stay under Ubuntu's `ufw limit` (5 new connections in 30 s) and never run logins in parallel.
4. A library that keeps one connection open inside the tool (topic 15).

### Inferences

- For 150 commands from a distant laptop, sharing is the difference between "waits all the time" and "fast". It is also protection against the server's own defences.

### Gaps

- No measurement over a real 150 to 250 ms line. The table is a calculation.

## 8. Timeouts: which option bounds which phase

### Takeaway

The lab's open question has an answer in the source. `ConnectTimeout` stops at the end of the banner exchange. From there to the end of the login the only limit is a read timeout of `ServerAliveInterval` × `ServerAliveCountMax` seconds. That limit works **before** authentication too. With the upstream default (`ServerAliveInterval 0`) there is no limit at all. With `BatchMode=yes` on a Debian or Ubuntu client it is 300 × 3 = 900 seconds. That is why the lab client was still there after 431 seconds: it would have ended by itself after 15 minutes. With `ServerAliveInterval 15` it would have ended after 45 seconds.

### What the source says (verified in `ssh.c`, `sshconnect.c`, `packet.c`, `kex.c`, `clientloop.c`; 9.6p1 and 10.2p1 read, 10.6p2 is the same)

1. `ssh.c` turns `ConnectTimeout` into `timeout_ms` for `ssh_connect`. Each address of the host gets the full time again, and `ConnectionAttempts` repeats the whole loop after one second of sleep. The name lookup happens before that and is not covered.
2. What is left of `timeout_ms` after the TCP connect goes to `kex_exchange_identification`, the exchange of the version banners. Message on expiry: `Connection timed out during banner exchange`.
3. Before the login starts, `ssh.c` calls `ssh_packet_set_timeout(ssh, options.server_alive_interval, options.server_alive_count_max)`. In `packet.c` this becomes `packet_timeout_ms = timeout * count * 1000`, or "none" when one of the two is 0. `ssh_packet_read_seqnr` applies it to every wait for a packet during key exchange and authentication, and `ssh_packet_write_wait` to every blocked write. It is a plain silence limit, no probe is sent. Each received packet starts it again. Message on expiry: `Connection to <ip> port <port> timed out`, exit 255.
4. After the login the main loop uses the two options as the man page describes: a real probe through the encrypted channel when nothing arrived for `ServerAliveInterval` seconds, and `Timeout, server <host> not responding.` with exit 255 when `ServerAliveCountMax` probes got no answer.

**The man page is ahead of the code.** `ssh_config(5)` says of `ConnectTimeout`: "applied both to establishing the connection and to performing the initial SSH protocol handshake and key exchange" (9.6, 10.2 and 10.6 all have this text). The code of every release up to 10.6p2 stops at the banner exchange. The development branch got the missing part after 10.6p2: `sshconnect.c` revision 1.402 of 2026-12-18 sets a packet timeout from the rest of `ConnectTimeout` for the key exchange ("ConnectTimeout also covers the initial key exchange"). Even there the authentication phase is bounded only by the two `ServerAlive` options. (verified: branch `master` against tag `V_10_6_P2`)

### Every phase and its limit

| Phase | Limited by | Default | What the client prints |
|---|---|---|---|
| Name lookup | nothing in `ssh` (the system resolver) | seconds to tens of seconds | `ssh: Could not resolve hostname <h>: ...` |
| TCP connect | `ConnectTimeout` per address, times `ConnectionAttempts` | the kernel's limit, about 2 minutes on Linux (own knowledge) | `ssh: connect to host <h> port <p>: Connection timed out` |
| Banner exchange | the rest of `ConnectTimeout` | none | `Connection timed out during banner exchange` |
| Key exchange, authentication | `ServerAliveInterval` × `ServerAliveCountMax` of silence | none; 900 s with `BatchMode=yes` on Debian and Ubuntu | `Connection to <ip> port <port> timed out` |
| A prompt (host key, password, passphrase) | `BatchMode=yes` removes it | waits for ever | |
| Waiting for the agent (approval dialog, touch, unlock) | **nothing**: `authfd.c` reads the agent socket without a timeout | waits for ever | |
| Touch or PIN of a hardware key | the security key itself; `BatchMode` does not skip it | device dependent | |
| Connect to a running master | `ConnectTimeout`, only for the first exchange with it, since 9.4 | none | `mux_client_hello_exchange: ...` |
| The remote command runs, the connection is alive | **nothing** | for ever | |
| The remote command runs, the network is dead | `ServerAliveInterval` × (`ServerAliveCountMax` + 1), about | none; TCP gives up after about 15 minutes (own knowledge) | `Timeout, server <host> not responding.` |

The server has its own limit for the login phase: `LoginGraceTime` (120 s by default, 30 s in round 1's drop-in). When it ends, sshd closes the connection and the client prints `Connection closed by <ip> port <port>`. That helps only when the close reaches the client. Behind a firewall ban or a dead path it does not have to (topic 23 notes, 4.5: it did not).

### Recommended set, and what remains for the caller

```sshconfig
ConnectTimeout 15
ServerAliveInterval 15
ServerAliveCountMax 3
```

plus `-o BatchMode=yes` on each automated call. This bounds every network phase: 15 s for connect and banner, 45 s of silence for key exchange and login, about 60 s for a dead connection later. It does **not** bound three things: an agent that waits for a click, a slow name lookup (use an IP address in `HostName`), and a remote command that runs for ever. So the caller still needs a hard limit on the process (topic 15), and long remote commands need their own limit on the server side (`timeout 600 <command>`).

Order of size: a kill limit for "login plus a quick command" should be larger than 15 + 45 + the expected run time, or it will fire before `ssh` can report the real reason.

Two traps:

- `ServerAlive` values count on the connection that carries the traffic. With sharing, that is the master, so they must be in the config of the first call.
- `BatchMode=yes` changes the default of `ServerAliveInterval` only on Debian and Ubuntu (their patch; `ssh_config(5)`: "or 300 if the BatchMode option is set (Debian-specific)"). On macOS, Windows, Fedora and Arch the default stays 0. Always set the value. (verified: noble and resolute man pages; local test: `ssh -G` shows 300 with and 0 without `BatchMode=yes`)

### Proof on the client side (local test, 9.6p1, no network)

`ProxyCommand` can point to a small script instead of a server. So the phases can be tested on any machine without a connection:

| The script does | Options | Result |
|---|---|---|
| nothing (no banner) | `ConnectTimeout=2` | `Connection timed out during banner exchange`, exit 255 after 2.0 s |
| prints `SSH-2.0-OpenSSH_9.6`, then stays silent | `ConnectTimeout=2`, `ServerAliveInterval=0` | **still waiting after 12 s**, stopped by `timeout` |
| the same | `ConnectTimeout=2`, `ServerAliveInterval=2`, `ServerAliveCountMax=2` | `Connection to UNKNOWN port 65535 timed out`, exit 255 after 4.0 s |

The script for the last two rows:

```sh
#!/bin/sh
printf 'SSH-2.0-OpenSSH_9.6\r\n'
exec sleep 60
```

```sh
ssh -F none -o BatchMode=yes -o ConnectTimeout=2 -o ServerAliveInterval=2 -o ServerAliveCountMax=2 \
    -o ProxyCommand=./banner.sh x.invalid true
```

This is also a cheap automatic test for a tool: does my own set of options end in time in each phase, on this client version?

A live test that is still worth doing: freeze the connection after the banner (for example with a `DROP` rule for the client's address on the server) and time how long `ssh -o BatchMode=yes -o ConnectTimeout=15 -o ServerAliveInterval=15` takes to return. Expected: 45 s after the last packet, exit 255.

### Inferences

- Round 1's `ServerAliveInterval 30` with `ServerAliveCountMax 3` also bounds the login, to 90 s. The value 15 only makes it faster. The lab hang happened because the lab config did not set the option at all.

### Gaps

- The freeze during a real login was not repeated here. The local test covers the key exchange phase; the authentication phase uses the same function (source).

## 9. When the network needs an intermediary

### Takeaway

`ProxyJump` for a second server of your own, `ProxyCommand` with a small helper program for a SOCKS or HTTP proxy. Both are standard, documented options. They change three things for a tool: the client no longer sees the server's address, `ConnectTimeout` covers less, and the helper's error text can get lost.

### Through another SSH server

```sshconfig
Host jump
    HostName <ip of the jump server>
    User <user>
    IdentityFile ~/.ssh/<key file>
    IdentitiesOnly yes
    ConnectTimeout 15
    ServerAliveInterval 15

Host <alias>
    HostName <ip>
    ProxyJump jump
```

- `ssh` starts a second `ssh` to the jump server and forwards a TCP connection from there. The key stays on the laptop, the jump server sees only encrypted data. Do not use agent forwarding for this.
- Options of the target are **not** used for the jump host. It needs its own block, also for its timeouts. (verified: `ssh_config(5)`; `ssh.c`: the inner command gets only `-l`, `-p`, `-J`, `-F`, `-v` and `-W`)
- The jump server must allow TCP forwarding. Round 1's `AllowTcpForwarding no` (or `DisableForwarding yes`) on a server makes that server useless as a jump host. (own knowledge for the effect; topic 1 owns the setting)
- Works on native Windows.

### Through a SOCKS or HTTP proxy

| System | Line in the `Host` block | Evidence |
|---|---|---|
| Debian, Ubuntu (package `netcat-openbsd`, installed by default in the 24.04 image), macOS | `ProxyCommand /usr/bin/nc -X 5 -x <proxy>:<port> %h %p` for SOCKS5; `-X connect` for an HTTP proxy with CONNECT; `-P <user>` for a proxy login (HTTP only) | verified: `nc_openbsd(1)` in the noble image; `ssh_config(5)` has the HTTP form as its example; macOS own knowledge |
| Any system with Nmap's `ncat`, also Windows | `ProxyCommand ncat --proxy <proxy>:<port> --proxy-type socks5 %h %p`; also `http` (the default) and `socks4`. A proxy password goes into the environment variable `NCAT_PROXY_AUTH`, not into the command line | verified: `ncat(1)` in nmap/nmap; its use on Windows is own knowledge |
| Git for Windows | `ProxyCommand "C:/Program Files/Git/mingw64/bin/connect.exe" -S <proxy>:<port> %h %p` for SOCKS, `-H` for HTTP | verified that it is included (release notes of Git for Windows); path and options are own knowledge |
| A SOCKS port that `ssh -D` opened | the same `nc -X 5 -x 127.0.0.1:<port>` line | follows from the first row |

- Put an IP address into `HostName`. Then it does not matter whether the helper or the proxy resolves names.
- Many HTTP proxies allow CONNECT only to port 443. That is the proxy owner's rule; ask them.
- On Windows the command is started without a shell (section 1): full path, quotes around a path with blanks.

### What changes for the tool

- **First one wins.** `ProxyJump` and `ProxyCommand` compete: the first in the file switches the other off, also across blocks. To switch off a `Host *` proxy for one server, put `ProxyCommand none` in the server's block. `ProxyJump none` alone leaves a later `ProxyCommand` active. (verified: `ssh_config(5)`; the last two sentences are a local test)
- **Timeouts.** Starting the helper always "succeeds". `ConnectTimeout` then covers only the wait for the banner, which is enough: a silent proxy ends with `Connection timed out during banner exchange`. (local test, section 8)
- **Error text.** A helper that fails gives only `Connection closed by UNKNOWN port 65535`. Its own message on standard error is shown without sharing, but it goes to `/dev/null` when `ControlPath` and `ControlPersist` are set. `ssh -v` brings it back; `LogLevel DEBUG` does not. (local test; since 8.0)
- **The server sees the proxy's address.** So the firewall rule "SSH only from my IP", fail2ban's `ignoreip` and the sshd penalties all count for the proxy, and one guest of a shared proxy can get everybody banned. (inference)
- **Pins still work.** The host key is checked against `HostKeyAlias` or `HostName`, no matter how the bytes travel. `CheckHostIP` is not available. (verified: `ssh_config(5)`)
- `%C` contains the jump host, so a direct and a jumped connection to the same server do not share a socket. (local test)

### Gaps

- `ncat` and Git's `connect.exe` were not run here. The path and the options of `connect.exe` were not checked.

## 10. Robustness: exit codes, messages, quiet output

### Takeaway

Exit 255 means "ssh itself failed", but a remote command may return 255 too. So let each remote script print its own end marker, and treat a missing marker as "the connection broke". Keep standard error apart from standard output, never pass `-q`, and never raise `LogLevel` to `ERROR`: that hides exactly the lines that explain a failure.

### Exit status

- `ssh` returns the exit status of the remote command, or 255 when an error occurred. (verified: `ssh(1)`, EXIT STATUS)
- A remote command killed by a signal gives 255 with `client_loop: ...` or no text (own knowledge). A remote `exit 255` looks the same. A marker such as `echo "__done:$?"` as the last line of the script removes the doubt (topic 15).
- A wrong config, a missing file for `-F`, an unknown option: also 255, before any connection. (local test)
- An expired password (cloud-init's forced change): `Password change required but no TTY available.` and exit 1, not 255. (verified: `session.c`; lab-tested in topic 22 notes if you need the full scene)

### Which failure was it?

Match these texts on standard error. All were read in the source of 9.6p1; those marked * were also produced here with a local script as `ProxyCommand`, or by a lab topic.

| Text | Phase | Meaning | What the tool should do |
|---|---|---|---|
| `Bad configuration option`*, `Bad owner or permissions on`* | config | local file problem | show it, do not retry |
| `ssh: Could not resolve hostname` | name | typo, DNS | do not retry |
| `ssh: connect to host <h> port <p>: Connection refused` | TCP | nothing listens; or a firewall that **rejects** (ufw `limit`, fail2ban's default action) | wait longer than the ban window, then once more |
| `... Connection timed out`, `... No route to host` | TCP | server off, wrong address, a firewall that drops | check in the console |
| `Connection timed out during banner exchange`* | banner | port open, but no SSH answer: overloaded server, or a middlebox | retry after a pause |
| `Connection closed by <ip> port <p>`*, `Connection reset by <ip> port <p>`, both **before** authentication | banner or key exchange | sshd penalty, `MaxStartups` full, `LoginGraceTime` over | **stop connecting** for some minutes; more failures add to a penalty, and new tries keep a `ufw limit` block alive (topic 23 notes) |
| `Connection to <ip> port <p> timed out`* | key exchange, login | silence; the network path or a ban in the middle of the login | as for a timeout |
| `Host key verification failed.` | key exchange | the pin does not match, or there is no pin with `StrictHostKeyChecking yes` | **stop**, show both fingerprints, never delete the pin by itself |
| `Unable to negotiate with <ip> port <p>: no matching ...` | key exchange | algorithm lists do not meet | show the offer; topic 1 |
| `<user>@<host>: Permission denied (publickey).` | authentication | wrong key or user, key locked in the agent, `AllowUsers` | check `ssh-add -l` first; do not loop, each failure counts for fail2ban and the penalties |
| `Too many authentication failures` | authentication | the agent offered too many keys | `IdentitiesOnly yes` |
| `Timeout, server <h> not responding.` | running | the network died | the remote command may still be running: look before repeating it |
| `Connection to <h> closed by remote host.` | running | reboot, sshd stopped the session | expected after a reboot command |

**Ask for the reason with `-v`.** A server that refuses a connection sends one line of text before it closes. The normal client swallows it. With `-v` it appears as `debug1: kex_exchange_identification: banner line 0: <text>`. sshd 10.x writes `Not allowed at this time` for a penalty and for `MaxStartups`; 9.6p1 writes `Exceeded MaxStartups`. So on `Connection closed by ...` a tool can make **one** more call with `-v`, after a pause, and show that line. (local test with that text through a script; server texts verified in `sshd.c` at `V_9_6_P1` and `V_10_2_P1`)

For a permission problem `ssh -v` shows which keys were offered (`Offering public key: ...`) and what the server still accepts (`Authentications that can continue: ...`). 10.5 added `ssh -Z <host>`, which lists the keys that would be tried; `-v` works on all versions. (verified: release notes 10.5)

### Log level

| Setting | `Connection closed by`, `... timed out` | `Permission denied` | `ssh: connect to host ...` |
|---|---|---|---|
| default (`INFO`) | shown | shown | shown |
| `LogLevel ERROR` | **hidden** | shown | shown |
| `-q` / `LogLevel QUIET` | hidden | hidden | hidden |

(verified: `log.c`: `logdie` writes at level INFO; `packet.c`, `sshconnect.c`, `sshconnect2.c`. Local test for the first column: exit 255 and no text at all.)

Many guides use `LogLevel ERROR` to silence `Warning: Permanently added ...`. With `StrictHostKeyChecking yes` and a pin that line never comes, so there is no reason for it.

### Quiet output

- **Banner** (`Banner` in sshd): sent before authentication, printed on standard error. Harmless when the streams are kept apart.
- **MOTD:** not printed when a command is given. But PAM still runs the scripts in `/etc/update-motd.d` for each fresh session on Ubuntu; that is a cost in time, not in text. Lab numbers for 24.04 under emulation: 5 to 9 s per fresh connection with the scripts, 2.5 s without (lab-tested (topic 22 notes, 9c)). Commands through an open shared connection do not pay for them (lab-tested (topic 23 notes, 4.5)). `~/.hushlogin` silences only the text (own knowledge).
- **`.bashrc`** output on standard output corrupts results. Debian's and Ubuntu's file returns early when the shell is not interactive (own knowledge). A marker line at the start of the script's output is the safe way (topic 15).

### Terminal and standard input

| Option | Effect | When |
|---|---|---|
| none, with a command | no terminal, streams separate, bytes unchanged | the normal case for a tool |
| `-T` | never a terminal | when `ssh` is called without a command, for example with a script on standard input. It also removes the line `Pseudo-terminal will not be allocated because stdin is not a terminal.`, which even `ssh -G <alias>` prints (local test) |
| `-tt` | always a terminal | only for programs that insist on one. Standard error is mixed into standard output, line ends become CRLF, echo is on, `sudo` can ask for a password. Do not use it for results |
| `-n` or `StdinNull yes` | standard input from `/dev/null` | when the tool feeds nothing. Without it, `ssh` inside a loop reads the loop's own input |

`-n` and "script on standard input" exclude each other.

### Locale

Debian's and Ubuntu's client sends `LANG` and `LC_*`, and their servers accept them (26.04 adds `COLORTERM` and `NO_COLOR`). A laptop with `LC_ALL=de_DE.UTF-8` then gets translated messages, other date and number formats, and `setlocale` warnings from a server that lacks that locale. Parsing breaks on some laptops only. macOS sends them too (own knowledge). Three cures, best first:

1. The tool calls `ssh -F <own file>`. The system-wide file is skipped, so nothing is sent. (local test)
2. The remote script starts with `export LC_ALL=C` or `C.UTF-8`.
3. The caller removes `LC_*` and `LANG` from the environment of the `ssh` process.

What does **not** work: `-o SendEnv=-LC_* -o SendEnv=-LANG` on the command line, or the same in `~/.ssh/config`. The minus form removes only names that were added before it, and the system file is read last. (local test: `ssh -G` still lists `sendenv LANG` and `sendenv LC_*`.) Topic 22's notes suggest this form as "own knowledge, not tested"; it is wrong. What the forwarded locale does to output is lab-tested there.

### Retry rules for a tool

1. Retry only failures of the phases "TCP" and "banner", at most twice, with a pause of 10 s and then 60 s.
2. Never retry `Permission denied` or `Host key verification failed`.
3. After `Connection closed by` before the login: at most one more try, after more than the ban window.
4. After a break in the middle of a command: first ask the server what is true, then go on. Never repeat a changing command blindly.
5. Remember Ubuntu's `ufw limit` rule: more than 5 new connections in 30 s from one address are refused.

(the numbers are a suggestion; the limits behind them are lab-tested in topic 23 notes)

### Gaps

- The exact texts on native Windows were not seen. The source is the same, but the system error text can differ, for example `Connection timed out` against `Unknown error`. Needs a live test.

## Check, undo and time per item

| Item | Read-only check, and the "done" output | Undo | Time |
|---|---|---|---|
| Key pair (0.3) | `ssh-keygen -lf <key>.pub`: `256 SHA256:... (ED25519)`. `ssh-keygen -y -P '' -f <key>` must fail: it proves that a passphrase is set | delete both files, remove the line on every server | seconds; a person types the passphrase |
| Agent | `ssh-add -l` lists the fingerprint of the key, exit 0; `ssh-add -T <key>.pub`, exit 0 | `ssh-add -d <key>` | seconds |
| Backup key (0.4) | the direct test in section 6, exit 0 | remove its line on the servers | 5 minutes, once |
| Pin (1.2) | `ssh-keygen -lf ~/.ssh/jerry/known_hosts.d/<alias>` equals the console's fingerprint | delete the file | 2 to 5 minutes with the console (own knowledge) |
| Bootstrap key (1.3) | `ssh -o ControlPath=none -o BatchMode=yes root@<alias> true`, exit 0 | remove the line in `authorized_keys` | seconds |
| Host entry (3.6) | `ssh -G <alias>`, section 3 | delete the `Host` block; it is the tool's own file | seconds |
| Include line | `head -n 5 ~/.ssh/config` shows it before any `Host`; `ssh -G <alias>` shows the address | delete the line | seconds |
| Sharing | `ssh -G <alias> \| grep '^controlpath '`, then `ssh -O check <alias>`: `Master running (pid=...)` | `ssh -O stop <alias>` (or `-O exit`); leave out the `Control*` lines | seconds |
| Fresh-session test (3.7) | `ssh -o ControlPath=none -o BatchMode=yes <alias> 'sudo -n true && echo SUDO_OK'` prints `SUDO_OK` | nothing to undo | one login |
| Everything on the laptop | | `ssh -O exit` for each alias, remove the `Include` line, delete `~/.ssh/jerry/` | seconds |

Order: key, agent, pin, bootstrap key, host entry with the admin user, sharing check, fresh-session test. The pin comes before any password or command goes to the server.

## For other topics

- **Topic 15 (Python and `ssh`):** its raw notes say that `ConnectTimeout` covers the key exchange. The man page says so, the released code does not (section 8, with a local test). Kill limit: more than 15 + 45 s plus the expected run time. Start the master with one call before anything parallel, and never with `-v`. An end marker, not exit 255, decides whether a script finished. On native Windows an askpass helper must be a file that Windows can start directly (`.exe`, perhaps `.cmd`), not a `.py` or `.sh` file.
- **Topic 22 (24.04 rehearsal):** the untested tip `-o SendEnv=-LC_* -o SendEnv=-LANG` does not work (section 10). `-F <own file>` or `LC_ALL=C` in the script does.
- **Topic 1 (sshd):** keep `MaxSessions` at 10, or at least at 4, for connection sharing. `LoginGraceTime 30` leaves a person 30 s to approve a key in a password manager or to touch a hardware key.
- **Topics 5 and 12 (providers, cloud-init):** `ssh_keys` in user data gives the server a host key that you already know, so the first contact needs no trust (section 4). User data stays readable on the server and at the provider.
- **Topic 16 (structure of the tool):** gcloud, Colima, Lima and Vagrant are four models for "write an SSH entry" (section 3).

## Not done

- **Windows:** nothing was run on a Windows machine. All statements come from source code, Microsoft's documents and the project's wiki. Open: the built-in version of December 2026; what `ControlMaster auto` does there (expected 255); whether a `.cmd` askpass helper works; the exact error texts.
- **macOS:** nothing was run on a Mac. Open: the version in macOS 27; the behaviour of the built-in Secure Enclave keys in a tool.
- **Password managers:** read in their documents only. Open: how each one treats `ssh-add -T` and a program without a window.
- **Live tests that would settle open points on the lab machines:** the askpass recipe (section 5), `ssh_keys` in user data (section 4), the freeze during the login phase with `ServerAliveInterval 15` (section 8), the 26.04 agent socket under WSL (section 1).
- **Real round-trip times:** the savings in section 7 are calculated.

## Sources

OpenSSH, read at the tags `V_9_6_P1`, `V_10_2_P1`, `V_10_6_P2` and on the branch `master` (2026-12-22):

- Client start, timeouts, sharing: [ssh.c](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/ssh.c), [sshconnect.c](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/sshconnect.c), [sshconnect2.c](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/sshconnect2.c), [packet.c](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/packet.c), [clientloop.c](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/clientloop.c), [mux.c](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/mux.c)
- Options, prompts, agent, messages: [readconf.c](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/readconf.c), [readpass.c](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/readpass.c), [authfd.c](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/authfd.c), [log.c](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/log.c), [misc.c](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/misc.c)
- The unreleased change of `ConnectTimeout`: [sshconnect.c on master](https://github.com/openssh/openssh-portable/blob/master/sshconnect.c)
- Server texts: [sshd.c 9.6p1](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/sshd.c), [sshd.c 10.2p1](https://github.com/openssh/openssh-portable/blob/V_10_2_P1/sshd.c)
- Release notes: `https://www.openssh.com/txt/release-<version>` for 5.6, 6.5, 6.7, 6.8, 7.2, 7.3, 7.6, 7.8, 8.0 to 8.9, 9.0 to 9.9 and 10.0 to 10.6, for example [8.4](https://www.openssh.com/txt/release-8.4), [8.5](https://www.openssh.com/txt/release-8.5), [10.1](https://www.openssh.com/txt/release-10.1), [10.2](https://www.openssh.com/txt/release-10.2)
- Man pages `ssh(1)`, `ssh_config(5)`, `ssh-keygen(1)`, `ssh-add(1)`, `ssh-agent(1)`, `nc_openbsd(1)` from the Ubuntu 24.04 and 26.04 cloud images (`/home/user/lab/ubuntu-defaults/<release>/rootfs/usr/share/man/`); online: [ssh_config(5) for noble](https://manpages.ubuntu.com/manpages/noble/man5/ssh_config.5.html)
- A report on many parallel first connections: [openssh-unix-dev, August 2026](https://lists.mindrot.org/pipermail/openssh-unix-dev/2026-August/042697.html)

Windows:

- [Releases of PowerShell/Win32-OpenSSH](https://github.com/PowerShell/Win32-OpenSSH/releases), wiki pages [Project Scope](https://github.com/PowerShell/Win32-OpenSSH/wiki/Project-Scope), [Various Considerations](https://github.com/PowerShell/Win32-OpenSSH/wiki/Various-Considerations), [Security protection of various files](https://github.com/PowerShell/Win32-OpenSSH/wiki/Security-protection-of-various-files-in-Win32-OpenSSH)
- Source: [PowerShell/openssh-portable, latestw_all](https://github.com/PowerShell/openssh-portable/tree/latestw_all) and the tags `v8.1.0.0`, `v8.6.0.0`, `v9.5.0.0`, `v10.4.0.0`
- Microsoft Learn: [OpenSSH overview](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh-overview), [key-based authentication](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_keymanagement), [version question of 2024](https://learn.microsoft.com/en-us/answers/questions/1665425/update-schedule-for-windows-openssh)
- [Git for Windows release notes](https://github.com/git-for-windows/build-extra/blob/main/ReleaseNotes.md)

macOS and WSL:

- [apple-oss-distributions/OpenSSH](https://github.com/apple-oss-distributions/OpenSSH), [apple-oss-distributions/distribution-macOS](https://github.com/apple-oss-distributions/distribution-macOS)
- MicrosoftDocs/wsl: [file-permissions.md](https://github.com/MicrosoftDocs/wsl/blob/main/WSL/file-permissions.md), [wsl-config.md](https://github.com/MicrosoftDocs/wsl/blob/main/WSL/wsl-config.md), [systemd.md](https://github.com/MicrosoftDocs/wsl/blob/main/WSL/systemd.md), [connect-usb.md](https://github.com/MicrosoftDocs/wsl/blob/main/WSL/connect-usb.md)
- Security keys on macOS: [report of June 2026](https://eamonnbell.webspace.durham.ac.uk/2026/06/09/fido2-ssh-auth-using-macos/), [Secure Enclave keys, gist](https://gist.github.com/arianvp/5f59f1783e3eaf1a2d4cd8e952bb4acf)

Other tools:

- [Lima, sshutil.go](https://github.com/lima-vm/lima/blob/master/pkg/sshutil/sshutil.go) and [ssh.md](https://github.com/lima-vm/lima/blob/master/website/content/en/docs/usage/ssh.md), [Colima, app.go](https://github.com/abiosoft/colima/blob/main/app/app.go), [Vagrant, ssh_config template](https://github.com/hashicorp/vagrant/blob/main/templates/commands/ssh_config/config.erb), [VS Code, troubleshooting.md](https://github.com/microsoft/vscode-docs/blob/main/docs/remote/troubleshooting.md); [Multipass, openssh_key_provider.cpp](https://github.com/canonical/multipass/blob/main/src/ssh/openssh_key_provider.cpp); Google Cloud SDK 570.0.0, `lib/surface/compute/config_ssh.py`; [ncat(1)](https://github.com/nmap/nmap/blob/master/ncat/docs/ncat.1)
- [1Password SSH agent, authorization](https://www.1password.dev/ssh/agent/authorization), [Bitwarden SSH agent](https://bitwarden.com/help/ssh-agent/), [KeePassXC, SSHAgent.adoc](https://github.com/keepassxreboot/keepassxc/blob/develop/docs/topics/SSHAgent.adoc), [Secretive](https://github.com/maxgoedjen/secretive)
- cloud-init: `cloudinit/config/cc_ssh.py` and the schema in the noble image; [module reference](https://docs.cloud-init.io/en/latest/reference/modules.html)
