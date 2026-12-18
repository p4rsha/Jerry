# Area 1: First access, users and SSH

Researched 2026-12-18 for a small Debian or Ubuntu VPS (one admin) that a laptop tool, Jerry, will later drive with `ssh <alias> "<command>"`.

## Summary

The goal of this area is simple to state: at the end, exactly one named admin user can log in over SSH, only with a key that lives on the laptop, and can become root through `sudo` without a password prompt (so Jerry can run commands non-interactively). Root cannot log in over SSH, passwords are never accepted over SSH, and the effective sshd settings are checked with `sshd -T`, not assumed from a file. All server-side SSH changes go into a drop-in file in `/etc/ssh/sshd_config.d/` whose name sorts first (for example `00-hardening.conf`), because sshd uses the first value it reads and cloud-init may write `PasswordAuthentication yes` into `50-cloud-init.conf`. The big danger in this area is locking yourself out, so the work is done in a fixed order: confirm the provider's web console and rescue mode work, verify the host key, install and test the key, create and test the admin user and sudo, and only then turn off root and password logins. Every sshd change is validated with `sshd -t`, applied with a reload while the current session stays open, tested in a fresh second connection (not a multiplexed one), and protected by an automatic rollback timer. Two version facts change the details. Ubuntu 24.04 and later start sshd through `ssh.socket`, so a port change needs `systemctl daemon-reload` and `systemctl restart ssh.socket`. Debian 13 and Ubuntu 26.04 ship OpenSSH 10.x, which already has post-quantum key exchange and per-source penalties and no finite-field Diffie-Hellman by default, while Debian 12 (9.2p1) and Ubuntu 24.04 (9.6p1) need a few more crypto lines. Ubuntu 26.04 also replaces `sudo` with `sudo-rs`.

### Version facts used below

| | Debian 12 bookworm | Debian 13 trixie | Ubuntu 24.04 noble | Ubuntu 26.04 resolute |
|---|---|---|---|---|
| openssh-server | 9.2p1 (`1:9.2p1-2+deb12u7` or later named in Debian 13 notes) | 10.0p1 (`1:10.0p1-7+deb13u4`, verified) | 9.6p1 (`1:9.6p1-3ubuntu13.20`, verified) | 10.2p1 (verified) |
| `PerSourcePenalties` (OpenSSH 9.8+) | no | yes, on by default | no | yes, on by default |
| Post-quantum KEX default | `sntrup761x25519` | `mlkem768x25519-sha256` first | `sntrup761x25519` | `mlkem768x25519-sha256` |
| Finite-field DH in sshd default KEX | yes | no (removed in OpenSSH 10.0) | yes | no |
| DSA keys | supported, not generated | removed | supported, not generated | removed |
| How sshd starts | `ssh.service` (own knowledge) | `ssh.service` (own knowledge) | `ssh.socket` socket activation | `ssh.socket` assumed (release notes list no change; not verified) |
| `sudo` | classic sudo, may be missing on minimal installs | classic sudo, may be missing on minimal installs | classic sudo | `sudo-rs` is the default; classic sudo renamed `sudo.ws` |
| `~/.pam_environment` read by sshd | yes | no | yes | no (stopped from `1:9.6p1-3ubuntu17`, a post-24.04 build) |
| `DebianBanner` option | yes | yes | yes | yes (own knowledge) |

Notes: Ubuntu 26.04 LTS is out (the release notes exist and a 26.04.1 point release is documented). Debian 13 is the current stable; Debian 12 is oldstable. Exact support end dates belong to area 3 and were not re-checked here.

### Items (short list)

1. Know your fallbacks: provider web console, rescue mode, snapshot
2. Create the laptop key pair (ed25519)
3. First login as root and change the root password
4. Verify the server's host key fingerprint and pin it in `known_hosts`
5. Put the key on the server for the bootstrap login (`ssh-copy-id`)
6. Read-only inventory of the fresh server
7. Make sure `sudo` is installed (Debian minimal images)
8. Create the admin user, with a password for the console
9. Decide the sudo policy: NOPASSWD for Jerry, and write it safely
10. Install the admin's `authorized_keys` with correct permissions, plus a backup key
11. Laptop `~/.ssh/config` alias (and the options Jerry needs)
12. Test admin login and `sudo -n` in a fresh session; test console login as admin
13. Safety net: an automatic rollback timer before each sshd change
14. sshd hardening drop-in `00-hardening.conf`
15. Neutralize cloud-init's `50-cloud-init.conf` and `ssh_pwauth`
16. Validate (`sshd -t`, `sshd -T`) and apply (reload, not blind restart)
17. Negative tests: root refused, password refused
18. Modern crypto drop-in, per OpenSSH version (and the DH moduli question)
19. Host keys: check, restrict to ed25519 (+ RSA), regenerate only if needed
20. Scan from the laptop with `ssh-audit`
21. SSH port: keep 22 or move it (and the `ssh.socket` gotcha)
22. Lock the root password and remove root's keys
23. Remove the provider's default user (`ubuntu`, `debian`) if unused
24. Logging of logins (`LogLevel VERBOSE`) and where to read it
25. Know about `PerSourcePenalties` (OpenSSH 9.8+) so Jerry does not ban itself
26. Reboot test of SSH
27. Optional: TOTP second factor
28. Optional: FIDO2 hardware-backed keys
29. Optional: SSH certificates (user CA, host CA)
30. Ongoing: drift check of the effective sshd config
31. Ongoing: access review, key rotation, lost-laptop procedure
32. Ongoing: re-check after a distribution release upgrade

At the end: **the lockout-safe order of all steps**.

Placeholders used below: alias `vps1`, IP `203.0.113.10`, admin user name stored in `ADMIN` (example value `keeper`), key file `~/.ssh/vps1_ed25519`.

---

## 1. Know your fallbacks: provider web console, rescue mode, snapshot

**What and why.** When SSH breaks (bad sshd config, firewall mistake, lost key), the only ways back in are the provider's web console (a virtual screen and keyboard, often noVNC or a serial console) and the provider's rescue mode (boot a small rescue Linux and mount your disk). You must know both work before you change anything that can lock you out.

**How.**
- In the provider panel, find: the console button, the rescue/recovery boot option, the "reset root password" feature (often uses `qemu-guest-agent` or cloud-init), and snapshots/backups.
- Open the console once and log in as root with the provider password. This proves the console accepts keyboard input and that a password login on the console works.
- Rescue mode repair pattern (from your own knowledge; device names vary, check with `lsblk`):
  ```sh
  lsblk                       # find the root partition, e.g. /dev/vda1 or /dev/sda1 (LVM on some images)
  mount /dev/vda1 /mnt
  ls /mnt/etc/ssh/sshd_config.d/            # remove or fix a bad drop-in
  nano /mnt/home/keeper/.ssh/authorized_keys # fix keys
  chroot /mnt passwd keeper                  # reset a password
  umount /mnt                                # then boot normally from the panel
  ```
- If the provider offers snapshots, take one after the base install works and before risky steps (sshd hardening, firewall). Some providers charge for them.

**Kind.** One-time check, then human use on demand.
**Automation.** Human. Jerry cannot reach the console. Jerry can print a reminder ("confirm console login works") and wait for a yes.
**Priority.** Must. Every later step assumes a working way back in.
**Debian vs Ubuntu.** No difference. Provider-specific.
**Pitfalls.**
- The console needs a user that has a password. If you later lock root and the admin user has no password, the console is useless. See items 8 and 22.
- noVNC consoles often assume a US keyboard layout and often cannot paste. Use console passwords made only of letters and digits (make them long instead of complex).
- If the laptop sits on a heavily filtered network, SSH to a foreign IP can be throttled or blocked for reasons unrelated to your config. The web console runs over HTTPS to the provider and still works then.
**Sources.** Own knowledge (provider features vary).

## 2. Create the laptop key pair (ed25519)

**What and why.** Key login replaces passwords. Ed25519 keys are short, fast and supported by every OpenSSH that matters here. Ubuntu's own docs recommend ed25519 (or RSA 4096 when ed25519 is not possible).

**How (on the laptop).**
```sh
ssh-keygen -t ed25519 -a 100 -C "jerry-vps1-2026-12" -f ~/.ssh/vps1_ed25519
# -a 100: more KDF rounds, makes guessing the passphrase slower (own knowledge; default is 16)
ls -l ~/.ssh/vps1_ed25519 ~/.ssh/vps1_ed25519.pub   # private key must be 600
ssh-keygen -lf ~/.ssh/vps1_ed25519.pub               # note the fingerprint
```
Passphrase choice:
- With a passphrase (recommended): load the key into `ssh-agent` once per login session (`ssh-add ~/.ssh/vps1_ed25519`, or `AddKeysToAgent yes` in the alias). Jerry then works without prompts. Jerry can check first with `ssh-add -l`.
- Without a passphrase: simplest for automation, but anyone who copies the file gets root on the server (because of item 9).

**Kind.** One-time.
**Automation.** Script (Jerry can run `ssh-keygen` locally). The passphrase is a human decision.
**Priority.** Must.
**Debian vs Ubuntu.** None (laptop side).
**Pitfalls.** Use one key per server or per purpose, not your GitHub key. Keep a backup key (item 10). On Windows, `ssh-copy-id` and `ControlMaster` are not available in the built-in OpenSSH (own knowledge).
**Sources.** [Ubuntu Server docs: OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/); `ssh-keygen(1)`.

## 3. First login as root and change the root password

**What and why.** The provider's root password was shown in a panel or sent by email, so treat it as known to others. Change it at first login. Some providers mark it as expired, which forces a change at first login.

**How.**
```sh
ssh root@203.0.113.10        # human, interactive; check the fingerprint first (item 4)
passwd                       # set a new long password (letters and digits, 24+ chars)
```
Jerry-friendly variant (password passed on stdin, never on the command line):
```sh
# on the laptop; Jerry generates the password with Python's secrets module
ssh vps1-root 'chpasswd' <<< "root:${NEW_ROOT_PW}"
```
Store the new password in a password manager. It is only for the console (root SSH logins will be refused later).

**Kind.** One-time.
**Automation.** Human for the very first login (password prompt, possible forced change). Later password changes: script (`chpasswd` over stdin).
**Priority.** Must.
**Debian vs Ubuntu.** Ubuntu cloud images usually have no root password and no root SSH login; you log in as `ubuntu` instead (see item 23). Debian cloud images use `debian`. Provider images that give a root password usually set `PermitRootLogin yes` somewhere; check in item 6.
**Pitfalls.**
- If the password is expired, a non-interactive command (`ssh host 'cmd'`, `ssh-copy-id`) fails until a human logs in interactively and changes it.
- Do not pass passwords in the remote command string. It shows up in `ps` on the server and maybe in shell history on the laptop.
- If the provider injected your key at creation and set no root password, there may be no working console login. Set one (or set the admin password in item 8) before you rely on the console.
**Sources.** Own knowledge (`passwd(1)`, `chpasswd(8)`).

## 4. Verify the server's host key fingerprint and pin it in `known_hosts`

**What and why.** On first connect, `ssh` shows the server's host key fingerprint and asks if you trust it. If you say yes without checking, a man-in-the-middle on that first connection would go unnoticed. After that, `ssh` stores the key in `known_hosts` and refuses to connect if it changes ("REMOTE HOST IDENTIFICATION HAS CHANGED").

**How.**
1. Get the true fingerprint out of band, through the web console:
   ```sh
   for f in /etc/ssh/ssh_host_*_key.pub; do ssh-keygen -lf "$f"; done
   # e.g. 256 SHA256:AbC...xyz root@host (ED25519)
   ```
   On images that use cloud-init, the fingerprints are also printed to the system console at first boot (the `keys_to_console` module, on by default, runs once per instance). Some panels show this as a "console log".
2. On the laptop, read what the network gives you and compare:
   ```sh
   ssh-keyscan -t ed25519 -p 22 203.0.113.10 2>/dev/null > /tmp/vps1.hostkey
   ssh-keygen -lf /tmp/vps1.hostkey     # must equal the console value
   ```
3. Pin it under the alias name, in a per-server file (works with `HostKeyAlias vps1` in item 11, so a later IP or port change does not need a new entry):
   ```sh
   mkdir -p ~/.ssh/known_hosts.d && chmod 700 ~/.ssh/known_hosts.d
   awk '{print "vps1", $2, $3}' /tmp/vps1.hostkey > ~/.ssh/known_hosts.d/vps1
   ssh -o BatchMode=yes vps1 true      # with StrictHostKeyChecking yes this proves the pin works
   ```
How `known_hosts` works: one line per host, `<host-pattern> <key-type> <base64-key>`. Non-standard ports are stored as `[203.0.113.10]:2222`. Debian and Ubuntu's client config hashes host names (`HashKnownHosts yes`) so you cannot read them; use `ssh-keygen -F <host>` to find and `ssh-keygen -R <host>` to remove an entry (own knowledge). `StrictHostKeyChecking` values: `ask` (default, prompts), `accept-new` (adds unknown keys silently, refuses changed ones), `yes` (only already-known keys).

**Kind.** One-time per server (and again after a reinstall or host key change).
**Automation.** Human (read the console). Jerry can do steps 2 and 3 and show the fingerprint for the human to compare.
**Priority.** Must. It is cheap and it is the only defense on the first connection.
**Debian vs Ubuntu.** None.
**Pitfalls.**
- If you regenerate host keys (item 19), the fingerprint changes. Update the pin in the same session (item 19 shows how).
- A changed-key warning after a provider reinstall is expected. A changed key without a reinstall needs investigation. Jerry should stop and show it, never auto-accept.
- The client offers to learn extra host keys after login (`UpdateHostKeys`). That is fine.
**Sources.** `ssh(1)`, `ssh_config(5)`, `sshd(8)` (own knowledge); [cloud-init modules reference (Keys to Console)](https://docs.cloud-init.io/en/latest/reference/modules.html).

## 5. Put the key on the server for the bootstrap login (`ssh-copy-id`)

**What and why.** Before the admin user exists, Jerry needs a key login as root (or as the image's default user) to do the setup without typing passwords.

**How.**
- Best: paste `~/.ssh/vps1_ed25519.pub` into the provider panel at VPS creation. Then no password login is ever needed.
- Otherwise, once, as a human:
  ```sh
  ssh-copy-id -i ~/.ssh/vps1_ed25519.pub \
    -o HostKeyAlias=vps1 -o UserKnownHostsFile=~/.ssh/known_hosts.d/vps1 \
    root@203.0.113.10
  ```
  Without `ssh-copy-id` (Windows):
  ```sh
  ssh root@203.0.113.10 'umask 077; mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys' < ~/.ssh/vps1_ed25519.pub
  ```
- Test: `ssh -i ~/.ssh/vps1_ed25519 -o IdentitiesOnly=yes -o PasswordAuthentication=no root@203.0.113.10 true`.
- Add a temporary alias `vps1-root` (same as item 11 but `User root`). Delete it in item 22.

**Kind.** One-time.
**Automation.** Human (needs the password once). Jerry can wrap the command.
**Priority.** Must (bootstrap).
**Debian vs Ubuntu.** On Ubuntu cloud images, use `ubuntu@` instead of `root@`.
**Pitfalls.** Avoid `sshpass`: it puts the password in an argument or environment variable. On cloud images root's `authorized_keys` may start with a forced command (`command="echo 'Please login as the user ...'"`); do not copy that file to the admin user.
**Sources.** [Ubuntu Server docs: OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/); `ssh-copy-id(1)`.

## 6. Read-only inventory of the fresh server

**What and why.** Provider images differ a lot. Before changing anything, Jerry should record what is there: OS and OpenSSH version (they decide the crypto lines and the restart method), whether cloud-init and `ssh.socket` are in use, which users and keys exist, and which sshd settings are already effective.

**How (one SSH call, read-only, run as root).**
```sh
. /etc/os-release; echo "$ID $VERSION_ID $VERSION_CODENAME"; uname -r
ssh -V 2>&1
dpkg-query -W -f='${Package} ${Version}\n' openssh-server sudo sudo-rs cloud-init 2>/dev/null
systemctl is-enabled ssh.socket ssh.service 2>/dev/null; systemctl is-active ssh.socket ssh.service
grep -nEv '^\s*(#|$)' /etc/ssh/sshd_config           # is the Include line first? any settings above it?
ls -la /etc/ssh/sshd_config.d/ && grep -H . /etc/ssh/sshd_config.d/*.conf 2>/dev/null
sshd -T | grep -iE '^(port|listenaddress|permitrootlogin|passwordauthentication|kbdinteractiveauthentication|pubkeyauthentication|authenticationmethods|allowusers|allowgroups|x11forwarding|hostkey) '
cloud-init status --long 2>/dev/null; ls /etc/cloud/cloud.cfg.d/ 2>/dev/null
awk -F: '$3>=1000 && $3<65534 {print $1, $3, $7}' /etc/passwd
getent group sudo; ls -l /etc/sudoers.d/
for h in /root /home/*; do [ -s "$h/.ssh/authorized_keys" ] && { echo "== $h"; ssh-keygen -lf "$h/.ssh/authorized_keys"; }; done
passwd -S root
ls -l --time-style=full-iso /etc/ssh/ssh_host_*_key.pub
```
Look for: keys you do not recognize (some providers add their own; remove them unless the provider documents why), extra users, `PermitRootLogin yes` or `PasswordAuthentication yes` above the `Include` line, and host key files older than your order date (item 19).

**Kind.** One-time (and reused by the drift check, item 30).
**Automation.** Script. Jerry parses the output and picks the right branch (Debian or Ubuntu, OpenSSH 9.x or 10.x, socket or service).
**Priority.** Must. Later steps branch on these values.
**Debian vs Ubuntu.** Debian and Ubuntu both put `Include /etc/ssh/sshd_config.d/*.conf` at the top of `sshd_config` (Ubuntu docs say so; own knowledge for Debian 11+). A provider's custom `sshd_config` may not.
**Pitfalls.** `sshd -T` needs root. If it fails with "Missing privilege separation directory: /run/sshd" (seen on socket-activated Ubuntu when the daemon has not run yet; own knowledge, not re-checked), run `install -d -m 0755 /run/sshd` and retry; this is not a config error. Match `sshd -T` keys case-insensitively: OpenSSH 10.4 changed `sshd -G` to print mixed case.
**Sources.** [Ubuntu Server docs: OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/); [OpenSSH release notes](https://www.openssh.org/releasenotes.html) (10.4).

## 7. Make sure `sudo` is installed (Debian minimal images)

**What and why.** The Debian installer does not set up `sudo` for the first user when a root password is set, and minimal provider images often lack the package (own knowledge). Without it the admin user cannot become root.

**How.**
```sh
command -v sudo >/dev/null || { apt-get update && apt-get install -y sudo; }
```
**Kind.** One-time.
**Automation.** Script (idempotent check).
**Priority.** Must on Debian; usually a no-op on Ubuntu.
**Debian vs Ubuntu.** Ubuntu always has a sudo. On Ubuntu 26.04 `sudo` is `sudo-rs` by default and the classic one is renamed `sudo.ws` (verified in the 26.04 release notes). `sudo-rs` reads `/etc/sudoers` and `/etc/sudoers.d/` and accepts the simple `NOPASSWD:` rule used in item 9. It does **not** accept every classic setting: `Defaults !authenticate` makes sudo-rs fail with `unknown setting: 'authenticate'` (reported after a 24.04 to 26.04 upgrade). It also has no I/O logging (`sudoreplay`) and a different password prompt (`[sudo: authenticate] <METHOD>:`), which can break expect-style scripts.
**Pitfalls.** Needs working `apt` (area 3/4). On 26.04, if sudo-rs refuses the config, the classic binary `sudo.ws -i` may still give a root shell from an open session, if the classic package is installed (suggested in the forum thread, not confirmed).
**Sources.** [Ubuntu 26.04 LTS summary for LTS users](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/); [Ubuntu Server docs: sudo-rs / system utility replacements](https://ubuntu.com/server/docs/reference/other-tools/sudo-rs/) (prompt, no I/O logging); [Ubuntu Discourse: Lost all sudo access upon upgrading](https://discourse.ubuntu.com/t/lost-all-sudo-access-upon-upgrading/88957) (`!authenticate` failure, `sudo.ws -i`); Debian installer behavior is own knowledge.

## 8. Create the admin user, with a password for the console

**What and why.** A named non-root user for all SSH work. It gets a password only so a human can log in on the web console; SSH will never accept that password.

**How (as root).**
```sh
ADMIN=keeper                                  # pick a name that is not "admin", "ubuntu", "debian", "user"
useradd --create-home --shell /bin/bash --user-group --groups sudo "$ADMIN"
# password over stdin (Jerry sends it; letters+digits, 24+ chars, stored in a password manager):
chpasswd <<< "$ADMIN:$ADMIN_PW"
id "$ADMIN"                                   # must list group sudo
```
`useradd` behaves the same on all four releases. The interactive `adduser` also works, but its flags have changed (`--gecos` is deprecated in favor of `--comment` in newer Debian adduser; own knowledge), so scripts should use `useradd`.

**Kind.** One-time.
**Automation.** Script. Jerry generates the password (Python `secrets`) and stores it locally.
**Priority.** Must.
**Debian vs Ubuntu.** Group name is `sudo` on both. Ubuntu's default `/etc/sudoers` also grants full sudo to members of a group called `admin` (legacy line `%admin ALL=(ALL) ALL`; own knowledge). A user named `admin` gets a private group `admin` and therefore sudo through that line. Avoid the name to keep things predictable (and because bots guess it).
**Pitfalls.** `useradd` without `--shell` gives `/bin/sh` on Debian. A user name with a dot forces you to pick a different sudoers file name (item 9).
**Sources.** Own knowledge (`useradd(8)`, `chpasswd(8)`).

## 9. Decide the sudo policy: NOPASSWD for Jerry, and write it safely

**What and why.** Jerry runs `ssh vps1 "sudo <command>"` with no terminal. With a normal sudo rule, sudo needs a password and fails without a TTY ("a terminal is required to read the password"). The options:
- **NOPASSWD for the admin user (recommended for this setup).** Works over plain `ssh alias "cmd"`. Meaning: whoever has the SSH key (and its passphrase or the unlocked agent) is root. That is the same trust as `PermitRootLogin prohibit-password` with a root key, but with a named user, sudo logging, and root SSH closed.
- **Password sudo and `sudo -S`.** Jerry would have to store the sudo password and pipe it in. Little gain: the password sits next to the key on the same laptop.
- **NOPASSWD only for a list of commands.** Fragile and mostly false security: most admin commands (`apt`, `systemctl`, `tee`, editors) can give a root shell.
- **Password sudo and `ssh -t`.** Fine for a human, not for automation.

**How (as root).**
```sh
printf '%s ALL=(ALL:ALL) NOPASSWD: ALL\n' "$ADMIN" > /root/sudoers-$ADMIN
visudo -cf /root/sudoers-$ADMIN \
  && install -o root -g root -m 0440 /root/sudoers-$ADMIN /etc/sudoers.d/90-$ADMIN \
  && visudo -c
rm -f /root/sudoers-$ADMIN
```
Test later with `sudo -n true` (`-n` makes sudo fail instead of waiting for a password).

**Kind.** One-time decision; the file stays.
**Automation.** Script (writes and validates the file). The choice itself is human, once.
**Priority.** Must (some rule is needed); NOPASSWD is recommended because Jerry needs it.
**Debian vs Ubuntu.** Same file and syntax. Ubuntu 26.04 uses `sudo-rs`, which has its own visudo (a forum report calls it `visudo-rs -c`). A file can pass classic `visudo -c` and still fail under sudo-rs. On 26.04, validate with the visudo that belongs to the active sudo, and always confirm with `sudo -n true` from a second session.
**Pitfalls.**
- Use only the plain form `user ALL=(ALL:ALL) NOPASSWD: ALL`. Do not use `Defaults !authenticate` for passwordless sudo: sudo-rs rejects it and sudo breaks completely (seen after 24.04 to 26.04 upgrades). The plain form works with classic sudo and with sudo-rs, so it survives a release upgrade.
- A syntax error in any sudoers file breaks sudo for everyone. With root locked, that means rescue mode. Always validate the file before it lands in `/etc/sudoers.d/`.
- Files in `/etc/sudoers.d/` whose name contains a `.` or ends in `~` are ignored (own knowledge). `90-keeper` is fine; `90-keeper.conf` is silently ignored.
- Sudoers uses the **last** matching rule; sshd uses the **first** value. The NOPASSWD file is read after the `%sudo` line (via `@includedir /etc/sudoers.d` at the end of `/etc/sudoers`), so it wins.
- Mitigate the "key = root" risk with a key passphrase, the key on one laptop only, and login logging (item 24).
**Sources.** Own knowledge (`sudoers(5)`, `visudo(8)`); [Ubuntu 26.04 summary](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/) for sudo-rs; [Ubuntu Discourse: Lost all sudo access upon upgrading](https://discourse.ubuntu.com/t/lost-all-sudo-access-upon-upgrading/88957).

## 10. Install the admin's `authorized_keys` with correct permissions, plus a backup key

**What and why.** sshd checks ownership and permissions (`StrictModes yes`, the default). If the home directory, `~/.ssh` or `authorized_keys` is writable by others, key login is refused. A second key (stored elsewhere) means losing the laptop does not mean a trip to the console.

**How (as root).**
```sh
install -d -m 0700 -o "$ADMIN" -g "$ADMIN" /home/$ADMIN/.ssh
cat > /home/$ADMIN/.ssh/authorized_keys <<'EOF'
ssh-ed25519 AAAA...laptop... jerry-vps1-2026-12
ssh-ed25519 AAAA...backup... backup-offline-2026-12
EOF
chown "$ADMIN:$ADMIN" /home/$ADMIN/.ssh/authorized_keys
chmod 0600 /home/$ADMIN/.ssh/authorized_keys
chmod go-w /home/$ADMIN
ssh-keygen -lf /home/$ADMIN/.ssh/authorized_keys     # shows the fingerprints you expect
```
Optional per-key options in `authorized_keys`: `from="198.51.100.0/24"` limits where a key may be used (only with a fixed laptop IP); `restrict` turns off forwarding and PTY for that key (not for the main key, Jerry may need a PTY sometimes).

**Kind.** One-time; ongoing when keys change.
**Automation.** Script. Jerry writes the file from the public keys it knows.
**Priority.** Must (main key); recommended (backup key).
**Debian vs Ubuntu.** None.
**Pitfalls.** Write the file in one step from the laptop (heredoc over stdin) so no half-written file is left. Do not use `from=` with a dynamic home IP: it locks you out when the IP changes.
**Sources.** [Ubuntu Server docs: OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/) (`chmod go-w`); `sshd(8)` AUTHORIZED_KEYS FILE FORMAT (own knowledge).

## 11. Laptop `~/.ssh/config` alias (and the options Jerry needs)

**What and why.** One alias holds everything: address, user, port, key, pinned host key. Jerry then only runs `ssh vps1 "<command>"`.

**How (`~/.ssh/config` on the laptop).**
```sshconfig
Host vps1
    HostName 203.0.113.10
    User keeper
    Port 22
    IdentityFile ~/.ssh/vps1_ed25519
    IdentitiesOnly yes                 # offer only this key (avoids "Too many authentication failures")
    HostKeyAlias vps1                  # known_hosts entry is keyed by alias, not IP:port
    UserKnownHostsFile ~/.ssh/known_hosts.d/vps1
    StrictHostKeyChecking yes          # never accept an unknown or changed key silently
    HostKeyAlgorithms ssh-ed25519      # use and pin the ed25519 host key only
    ConnectTimeout 10
    ServerAliveInterval 30
    ServerAliveCountMax 3
    AddKeysToAgent yes
    ForwardAgent no
    ForwardX11 no
    # Multiplexing: one TCP+auth for many Jerry commands (not on Windows' built-in OpenSSH)
    ControlMaster auto
    ControlPath ~/.ssh/cm-%C
    ControlPersist 5m
```
Jerry should add `-o BatchMode=yes` on each call. Then ssh fails fast instead of hanging on a password, passphrase or host-key prompt. Keep it out of the config so a human using the alias can still answer prompts.

**Kind.** One-time; edit when port or IP changes.
**Automation.** Script (Jerry writes or updates this block; it should own a clearly marked block and not touch the rest of the file).
**Priority.** Must (the alias); recommended (multiplexing).
**Debian vs Ubuntu.** None (laptop side). On macOS, `UseKeychain yes` stores the passphrase in the keychain; other OpenSSH builds reject that option unless `IgnoreUnknown UseKeychain` comes first (own knowledge).
**Pitfalls.**
- **Multiplexing hides sshd changes.** A live master connection was authenticated under the old config. Commands sent through it keep working even if the new config would refuse a new login. Every "does login still work" test must use a fresh connection: `ssh -o ControlPath=none vps1 true` (or `-S none`). After hardening, also close stale masters with `ssh -O exit vps1`.
- `MaxSessions` (default 10) limits multiplexed sessions per connection; Jerry should not run more than a few commands in parallel over one master.
- OpenSSH 10.1+ on the laptop prints a warning to stderr when the connection does not use post-quantum key exchange (`WarnWeakCrypto`, on by default). All four server versions here support a PQ KEX, so keep those names in the server's `KexAlgorithms` (item 18) and Jerry's stdout stays clean. Jerry should read stdout and stderr separately anyway.
- OpenSSH 10.1 moved agent sockets from `/tmp` to `~/.ssh/agent`. Scripts that guess the agent socket path break; use `SSH_AUTH_SOCK`.
**Sources.** `ssh_config(5)` (own knowledge for option semantics); [Ubuntu Server docs: OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/) (multiplexing); [OpenSSH release notes](https://www.openssh.org/releasenotes.html) (10.1 `WarnWeakCrypto`, agent socket move).

## 12. Test admin login and `sudo -n` in a fresh session; test console login as admin

**What and why.** Prove the new path works before closing the old one.

**How.**
```sh
# laptop, fresh connection, no prompts allowed:
ssh -o ControlPath=none -o BatchMode=yes vps1 'id; sudo -n true && echo SUDO_OK'
```
Then, as a human, log in on the web console as the admin user with its password and run `sudo -n true && echo ok`. This proves the console fallback still works once root is locked.

**Kind.** One-time (repeat after every access change).
**Automation.** Script for the SSH test; human for the console test.
**Priority.** Must.
**Debian vs Ubuntu.** None.
**Pitfalls.** If the SSH test fails, read the server log in the still-open root session: `journalctl -u ssh -n 50` (unit name `ssh` on both families). Common causes: wrong owner or mode on `~/.ssh`, key pasted with line breaks, wrong `User` in the alias.
**Sources.** [Ubuntu Server docs: OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/) (`journalctl -fu ssh.service`).

## 13. Safety net: an automatic rollback timer before each sshd change

**What and why.** Even with `sshd -t`, a valid config can still lock you out (wrong `AllowUsers`, wrong port). A timer that undoes the change after a few minutes, unless you cancel it, turns a lockout into a short wait. Nothing standard does this for sshd; `systemd-run` makes it a one-liner.

**How (as root, before applying the change).**
```sh
# arm: in 5 minutes, move the new drop-in away and reload sshd
systemd-run --unit=jerry-ssh-rollback --on-active=5min /bin/sh -c \
  'mv /etc/ssh/sshd_config.d/00-hardening.conf /root/00-hardening.conf.rolledback; systemctl reload ssh'
# ... apply the change, test from a fresh connection ...
# disarm after a successful test:
systemctl stop jerry-ssh-rollback.timer
```
For a port change on Ubuntu with `ssh.socket`, the rollback command must also run `systemctl daemon-reload; systemctl restart ssh.socket`.

**Kind.** Used at each sshd change.
**Automation.** Script (Jerry arms it, applies, tests, disarms).
**Priority.** Recommended. Cheap and it removes most lockout risk. The same pattern fits firewall changes (area 2).
**Debian vs Ubuntu.** Same on both (systemd).
**Pitfalls.** Make each step add exactly one new file so the rollback knows what to remove. If Jerry loses its connection, it must not disarm the timer; it should wait for the rollback, then reconnect.
**Sources.** Own knowledge (`systemd-run(1)` `--on-active`, transient timer units). Not taken from a guide.

## 14. sshd hardening drop-in `00-hardening.conf`

**What and why.** All server changes go into one drop-in that sorts first. Debian and Ubuntu include `/etc/ssh/sshd_config.d/*.conf` at the top of `sshd_config`, files are read in lexical order, and "for each keyword, the first obtained value will be used". So `00-hardening.conf` beats `50-cloud-init.conf` and anything later in `sshd_config`. Do not edit `/etc/ssh/sshd_config` itself; the package manages it and local edits can cause upgrade prompts (own knowledge).

**How: `/etc/ssh/sshd_config.d/00-hardening.conf`** (valid on OpenSSH 9.2 to 10.x):
```sshd
# Managed by Jerry. First value wins; this file must sort before 50-cloud-init.conf.
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
AuthenticationMethods publickey
PermitEmptyPasswords no
AllowUsers keeper
MaxAuthTries 3
LoginGraceTime 30
X11Forwarding no
AllowAgentForwarding no
AllowTcpForwarding no
AllowStreamLocalForwarding no
PermitTunnel no
GatewayPorts no
PermitUserEnvironment no
ClientAliveInterval 300
ClientAliveCountMax 2
LogLevel VERBOSE
DebianBanner no
```
What each line does, and the default it changes:

| Option | Default | Set to | Why |
|---|---|---|---|
| `PermitRootLogin` | `prohibit-password` | `no` | Root never logs in over SSH; admin uses sudo. |
| `PasswordAuthentication` | `yes` | `no` | Keys only. Bots guess passwords all day. |
| `KbdInteractiveAuthentication` | `yes` upstream; Debian/Ubuntu config sets `no` | `no` | Closes the PAM password prompt path. Replaces the old `ChallengeResponseAuthentication`. |
| `PubkeyAuthentication` | `yes` | `yes` | Stated for clarity. |
| `AuthenticationMethods` | `any` | `publickey` | Second lock: even if `PasswordAuthentication yes` slips in somewhere, only a key completes login. |
| `AllowUsers` | none (all users) | admin only | Every other account, including root and the image's default user, is refused. Alternative: `AllowGroups sshusers` with a dedicated group. |
| `MaxAuthTries` | 6 | 3 | Fewer guesses per connection. |
| `LoginGraceTime` | 120 s | 30 s | Unauthenticated connections drop sooner. |
| `X11Forwarding` | `no` upstream; Debian/Ubuntu config sets `yes` | `no` | No GUI on a proxy box. |
| `AllowAgentForwarding`, `AllowTcpForwarding`, `AllowStreamLocalForwarding` | `yes` | `no` | Less attack surface. If you want `ssh -L` tunnels to a local dashboard or API, use `AllowTcpForwarding local` instead. `DisableForwarding yes` is a single switch that turns all of them off. |
| `PermitTunnel`, `GatewayPorts`, `PermitUserEnvironment` | `no` | `no` | Stated so drift checks can see them. |
| `ClientAliveInterval` / `ClientAliveCountMax` | `0` / `3` | `300` / `2` | Drops dead connections after about 10 minutes. It does not log out idle but alive sessions. Do not set the count to 0: that disables termination. |
| `LogLevel` | `INFO` | `VERBOSE` | Logs the fingerprint of the key used at each login (item 24). |
| `DebianBanner` | `yes` | `no` | Hides the distribution suffix in the version string (Debian/Ubuntu patch only; Ubuntu docs mention it). Cosmetic. |

Optional extras: `MaxStartups 10:30:60` (default `10:30:100`), `ChannelTimeout` and `UnusedConnectionTimeout` (9.2+, off by default; OpenSSH 10.5 and 10.6p2 fixed bugs in `ChannelTimeout`, so skip it on the older releases).

**Kind.** One-time; the file stays and is checked by item 30.
**Automation.** Built-in after setup (sshd reads it on every start). Writing it: script. Jerry fills in `AllowUsers` from the admin name.
**Priority.** Must (`PermitRootLogin`, `PasswordAuthentication`, `KbdInteractiveAuthentication`, `AuthenticationMethods`, `AllowUsers`); recommended (the rest); optional (`DebianBanner`).
**Debian vs Ubuntu.** Same file. Defaults in the main `sshd_config` differ slightly by image; the drop-in overrides them anyway.
**Pitfalls.**
- Settings written **above** the `Include` line in a provider's custom `sshd_config` beat the drop-in. Check with `sshd -T` (item 16), not by reading files.
- Some keywords collect values instead of "first wins": `Port`, `ListenAddress`, `HostKey`, `AcceptEnv` (own knowledge). A drop-in adds to what the main file has.
- Do not put `Subsystem sftp` in a drop-in; the main file already defines it and a duplicate can be an error (own knowledge).
- Do not put `Match` blocks in drop-ins. A `Match` block runs to the end of the file it is in or to the next `Match`; how that interacts with lines after the `Include` was not verified here. If you need one, test it with `sshd -T -C user=keeper,host=x,addr=198.51.100.7`.
- `AllowUsers` with a typo locks out everyone. The rollback timer (item 13) and the fresh-session test (item 17) catch it.
- If area 6 adds a backup or monitoring user that logs in over SSH, it must be added to `AllowUsers`.
**Sources.** [Ubuntu Server docs: OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/) (drop-ins, first value wins, `DebianBanner`); [sshd_config(5), Debian trixie](https://manpages.debian.org/trixie/openssh-server/sshd_config.5.en.html) and [Debian testing](https://manpages.debian.org/testing/openssh-server/sshd_config.5.en.html) (defaults, first obtained value, `ClientAliveCountMax 0`); [sshd_config(5), Ubuntu noble](https://manpages.ubuntu.com/manpages/noble/man5/sshd_config.5.html); [OpenSSH release notes](https://www.openssh.org/releasenotes.html) (`ChannelTimeout` fixes).

## 15. Neutralize cloud-init's `50-cloud-init.conf` and `ssh_pwauth`

**What and why.** On images that use cloud-init (most VPS images, and Ubuntu ISO installs, which also use cloud-init at first boot), the `set_passwords` module writes `PasswordAuthentication yes` or `no` into `/etc/ssh/sshd_config.d/50-cloud-init.conf`, depending on `ssh_pwauth` (own knowledge; the cloud-init docs page could not be read in full here). Providers that hand out a root password set `ssh_pwauth: true`. The module runs once per instance, but it runs again if the provider changes the instance ID (for example after a restore or migration).

**How.**
1. The main defense is already in place: `00-hardening.conf` sorts before `50-cloud-init.conf`, and `AuthenticationMethods publickey` refuses passwords even if a later file says yes.
2. Make the existing file agree, so a reader is not misled:
   ```sh
   [ -f /etc/ssh/sshd_config.d/50-cloud-init.conf ] && \
     sed -i -E 's/^\s*PasswordAuthentication\s+yes/PasswordAuthentication no/I' /etc/ssh/sshd_config.d/50-cloud-init.conf
   ```
3. Tell cloud-init what you want if it ever runs again:
   ```sh
   cat > /etc/cloud/cloud.cfg.d/99-jerry-ssh.cfg <<'EOF'
   ssh_pwauth: false
   disable_root: true
   EOF
   ```
   Note: user data and vendor data from the provider can override files in `/etc/cloud/cloud.cfg.d/` (own knowledge). That is why step 1 matters most.

**Kind.** One-time; checked by item 30.
**Automation.** Script.
**Priority.** Must when cloud-init is present (`cloud-init status` works). Skip otherwise.
**Debian vs Ubuntu.** Ubuntu cloud images also ship `60-cloudimg-settings.conf` with `PasswordAuthentication no` (own knowledge). Debian netinst installs have no cloud-init; Debian cloud images do.
**Pitfalls.** Disabling cloud-init completely (`touch /etc/cloud/cloud-init.disabled`) also stops it from managing network config and host keys on a re-run. Some providers depend on it at every boot. That decision belongs to area 4 or 7.
**Sources.** [Ubuntu Server docs: OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/) (first value wins); [cloud-init modules reference](https://docs.cloud-init.io/en/latest/reference/modules.html) (module list; the `set_passwords` section was not reachable through the fetch tool, so the details above are own knowledge).

## 16. Validate (`sshd -t`, `sshd -T`) and apply (reload, not blind restart)

**What and why.** `sshd -t` checks syntax and key files and exits non-zero on error. `sshd -T` prints the effective config after all includes, which is the only reliable proof of what sshd will do.

**How (as root).**
```sh
sshd -t || { echo "CONFIG BROKEN, not reloading"; exit 1; }
sshd -T | grep -iE '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|pubkeyauthentication|authenticationmethods|allowusers|maxauthtries|logingracetime|x11forwarding|allowtcpforwarding|allowagentforwarding|clientaliveinterval|clientalivecountmax|loglevel|port) '
systemctl reload ssh       # SIGHUP: sshd rereads config; open sessions stay up
```
Expected `sshd -T` lines: `permitrootlogin no`, `passwordauthentication no`, `kbdinteractiveauthentication no`, `authenticationmethods publickey`, `allowusers keeper`.

**Kind.** At every sshd change.
**Automation.** Script (Jerry compares the output with expected values and stops on any difference).
**Priority.** Must.
**Debian vs Ubuntu.** The unit is `ssh` on both. Ubuntu 26.04 adds the alias `sshd.service`; Ubuntu 24.04 has only `ssh.service`, so always use `ssh`. On Ubuntu with `ssh.socket`, a reload or restart of `ssh` covers every setting except `Port` and `ListenAddress`; those need item 21's steps. The Ubuntu docs show `systemctl restart ssh.service`; a restart also keeps open sessions (own knowledge), but a reload is the gentler choice.
**Pitfalls.**
- Never reload if `sshd -t` failed. If a reload itself fails, the old listener keeps running with the old config, but sshd will not start at the next boot. Treat it as an error and fix it now.
- With `Match` blocks, plain `sshd -T` shows the non-matched view. Use `sshd -T -C user=keeper,host=laptop,addr=198.51.100.7`.
**Sources.** [Ubuntu Server docs: OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/); [Ubuntu 26.04 summary](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/) (`sshd.service` alias); `sshd(8)` (own knowledge for `-T -C`).

## 17. Negative tests: root refused, password refused

**What and why.** Prove that the old doors are closed, from a fresh connection.

**How (laptop).**
```sh
ssh -o ControlPath=none -o BatchMode=yes vps1 'sudo -n true && echo OK'                       # must print OK
ssh -o ControlPath=none -o BatchMode=yes -o HostKeyAlias=vps1 \
    -o UserKnownHostsFile=~/.ssh/known_hosts.d/vps1 -i ~/.ssh/vps1_ed25519 root@203.0.113.10 true   # must fail
ssh -o ControlPath=none -o PubkeyAuthentication=no -o PreferredAuthentications=password,keyboard-interactive \
    -o BatchMode=yes vps1 true                                                                  # must fail with "Permission denied (publickey)"
```
The server's offered methods should list only `publickey`.

**Kind.** One-time after hardening; repeat after changes.
**Automation.** Script.
**Priority.** Must.
**Debian vs Ubuntu.** None.
**Pitfalls.** Each failed login counts toward `PerSourcePenalties` on OpenSSH 9.8+ (Debian 13, Ubuntu 26.04). Two or three failures are fine; a loop of them blocks the laptop's IP for a while (item 25).
**Sources.** Own knowledge (`ssh(1)` options).

## 18. Modern crypto drop-in, per OpenSSH version (and the DH moduli question)

**What and why.** OpenSSH defaults are reasonable but still allow some older algorithms. On 9.2 and 9.6 the defaults include finite-field Diffie-Hellman (including 2048-bit group14), NIST ECDH curves, and SHA-1 and UMAC-64 MACs. OpenSSH 10.0 removed finite-field DH from sshd's defaults, made `mlkem768x25519-sha256` (hybrid post-quantum) the default, and removed DSA. So the drop-in matters more on Debian 12 and Ubuntu 24.04. The ciphers default lists (ChaCha20-Poly1305, AES-CTR, AES-GCM) contain nothing weak, so leave `Ciphers` alone.

**How: `/etc/ssh/sshd_config.d/01-crypto.conf`.** Only list names the installed version knows; an unknown name makes `sshd -t` fail.

OpenSSH 10.x (Debian 13, Ubuntu 26.04):
```sshd
KexAlgorithms mlkem768x25519-sha256,sntrup761x25519-sha512,sntrup761x25519-sha512@openssh.com,curve25519-sha256,curve25519-sha256@libssh.org
MACs hmac-sha2-256-etm@openssh.com,hmac-sha2-512-etm@openssh.com,umac-128-etm@openssh.com
HostKeyAlgorithms ssh-ed25519,rsa-sha2-512,rsa-sha2-256
PubkeyAcceptedAlgorithms ssh-ed25519,sk-ssh-ed25519@openssh.com,rsa-sha2-512,rsa-sha2-256
RequiredRSASize 3072
```
OpenSSH 9.2 / 9.6 (Debian 12, Ubuntu 24.04): same, but the first line is:
```sshd
KexAlgorithms sntrup761x25519-sha512@openssh.com,curve25519-sha256,curve25519-sha256@libssh.org
```
These lists are my own selection from the default lists in the man pages (they only remove entries). They drop DH group exchange entirely. Then `/etc/ssh/moduli` is no longer used, and you do not have to edit it.

The ssh-audit route instead (its Ubuntu 24.04 and Debian 12 guides) keeps `diffie-hellman-group-exchange-sha256` and filters the moduli file:
```sh
awk '$5 >= 3071' /etc/ssh/moduli > /etc/ssh/moduli.safe && mv /etc/ssh/moduli.safe /etc/ssh/moduli
```
That file is a package conffile (own knowledge). Editing it can make a later package update stop and ask what to do, which can hold back unattended upgrades of the OpenSSH package. Dropping DH group exchange avoids this.

**Kind.** One-time; review after release upgrades (item 32).
**Automation.** Built-in once written. Writing: script that picks the list by `ssh -V` major version.
**Priority.** Recommended on 9.x (Debian 12, Ubuntu 24.04); optional on 10.x where the defaults are already good.
**Debian vs Ubuntu.** Only by OpenSSH version, as above.
**Pitfalls.**
- Keep a post-quantum KEX in the list. Otherwise a laptop with OpenSSH 10.1+ prints a warning on every connection (item 11).
- Restricting `HostKeyAlgorithms` and `PubkeyAcceptedAlgorithms` cuts off old clients (old phone apps, old PuTTY). If you keep an emergency client on a phone, test it first.
- If you later use FIDO keys or certificates (items 28, 29), add their algorithm names (`sk-ssh-ed25519@openssh.com`, `ssh-ed25519-cert-v01@openssh.com`) where needed.
- Terrapin (CVE-2023-48795) affects ChaCha20-Poly1305 and EtM modes only when one side lacks "strict KEX". OpenSSH 9.6 has it; Debian 12's 9.2 received a backport (own knowledge, not re-checked). ssh-audit (item 20) reports this.
**Sources.** [sshd_config(5), Ubuntu noble](https://manpages.ubuntu.com/manpages/noble/man5/sshd_config.5.html) (9.6 default lists); [sshd_config(5), Debian trixie](https://manpages.debian.org/trixie/openssh-server/sshd_config.5.en.html) (10.0 `KexAlgorithms` default); [OpenSSH release notes](https://www.openssh.org/releasenotes.html) (10.0 changes); [ssh-audit hardening guides](https://www.ssh-audit.com/hardening_guides.html) (moduli filter, `RequiredRSASize 3072`).

## 19. Host keys: check, restrict to ed25519 (+ RSA), regenerate only if needed

**What and why.** Debian and Ubuntu generate RSA (3072-bit), ECDSA and ED25519 host keys at install or first boot. There is no security need to regenerate them, with one exception: a provider template that was copied with its host keys, so many VPSes share the same keys. The ssh-audit guides regenerate (ED25519 plus RSA 4096) and drop ECDSA; that is a choice, not a fix.

**How.**
- Check: `ls -l --time-style=full-iso /etc/ssh/ssh_host_*_key.pub` (item 6). Key files older than your VPS order date suggest a shared template. Then regenerate.
- Use only ED25519 and RSA without deleting anything. Add to `01-crypto.conf`:
  ```sshd
  HostKey /etc/ssh/ssh_host_ed25519_key
  HostKey /etc/ssh/ssh_host_rsa_key
  ```
  Once any `HostKey` is set, sshd stops loading the default list (own knowledge). Check that the main `sshd_config` has no uncommented `HostKey` lines, since they add up.
- Regenerate (only if needed):
  ```sh
  rm -f /etc/ssh/ssh_host_*
  ssh-keygen -t ed25519 -f /etc/ssh/ssh_host_ed25519_key -N ""
  ssh-keygen -t rsa -b 4096 -f /etc/ssh/ssh_host_rsa_key -N ""
  sshd -t && systemctl reload ssh
  cat /etc/ssh/ssh_host_ed25519_key.pub     # read the new key through the still-open, trusted session
  ```
  On the laptop, replace the pin with the key you just read: `printf 'vps1 %s %s\n' "<type>" "<base64>" > ~/.ssh/known_hosts.d/vps1`. That session was authenticated with the old key, so the new key is trustworthy.
  On Debian, `dpkg-reconfigure openssh-server` also recreates missing keys; `ssh-keygen -A` creates all missing default types (own knowledge).

**Kind.** One-time.
**Automation.** Script (Jerry can do the check, the restriction, and the pin update).
**Priority.** Recommended (check and restrict); optional (regenerate, unless keys look shared).
**Debian vs Ubuntu.** None. No DSA keys on 10.x.
**Pitfalls.** Regenerating without updating the laptop pin gives "REMOTE HOST IDENTIFICATION HAS CHANGED" and `StrictHostKeyChecking yes` refuses to connect. Update the pin in the same Jerry step. If cloud-init runs again for a new instance ID, it deletes and recreates host keys (`ssh_deletekeys`, on by default; own knowledge). Expect a changed key after provider-side restores.
**Sources.** [ssh-audit hardening guides](https://www.ssh-audit.com/hardening_guides.html) (Ubuntu 24.04 and Debian 12 guides regenerate ED25519 and RSA 4096); own knowledge for the rest.

## 20. Scan from the laptop with `ssh-audit`

**What and why.** `ssh-audit` connects like a client and grades the server's algorithms, host keys and known CVEs. It is an outside check of items 18 and 19.

**How (laptop).**
```sh
pipx install ssh-audit          # or: pip install ssh-audit ; also packaged in Debian/Ubuntu, but older
ssh-audit -p 22 203.0.113.10
ssh-audit -L                    # list built-in policies (v3.9.0 added Debian 13 and Ubuntu 26.04)
ssh-audit -P "<exact policy name from -L>" 203.0.113.10 ; echo "exit=$?"   # 0 = policy passed
```
**Kind.** One-time after hardening; repeat after OpenSSH or release upgrades.
**Automation.** Script on the laptop (Jerry can run it and parse the exit code). Reading the findings is human.
**Priority.** Recommended.
**Debian vs Ubuntu.** Pick the matching policy. The ssh-audit web guides cover Ubuntu 24.04 and Debian 12. Version 3.9.0 (2026-07-04) adds guides and policies for Debian 13 and Ubuntu 26.04.
**Pitfalls.** Built-in "hardened" policies expect exactly the guide's choices (for example RSA 4096 host keys). With item 18's lists, the policy may "fail" on a difference that is not a weakness. Use the plain audit as the gate and the policy as a report. Scans open unauthenticated connections. On 9.8+ these add small `noauth` penalties (item 25), so do not loop scans.
**Sources.** [ssh-audit on GitHub](https://github.com/jtesta/ssh-audit) (install, `-P`, `-L`, policy exit code, v3.9.0 changelog); [ssh-audit hardening guides](https://www.ssh-audit.com/hardening_guides.html).

## 21. SSH port: keep 22 or move it (and the `ssh.socket` gotcha)

**What and why.** Moving SSH off port 22 does not add real security (key-only login already stops guessing), but it cuts most bot noise from the logs. It costs extra steps and one more value Jerry must track. Port 443 is taken by Xray.

Pros: far fewer log lines and penalty events; less load from bots.
Cons: firewall and alias must change in the right order; Ubuntu's socket activation needs extra commands; some networks block unusual outbound ports; DPI still sees the SSH banner, so it hides nothing from a censor.

**How (only if you decide to move it; example new port 22522).** Pick a port from 1024 to 32767 that is not used by anything else (own knowledge: this avoids the default ephemeral range 32768 to 60999).
1. Firewall: allow the new port first (area 2).
2. Add both ports, so the old one keeps working during the test. Put them in `/etc/ssh/sshd_config.d/02-port.conf`:
   ```sshd
   Port 22
   Port 22522
   ```
3. Apply:
   - Debian (`ssh.service`): `sshd -t && systemctl reload ssh`.
   - Ubuntu 24.04+ (`ssh.socket`): `sshd -t && systemctl daemon-reload && systemctl restart ssh.socket`. On 24.04, a systemd generator reads `Port` and `ListenAddress` from the sshd config. Without `daemon-reload` the socket keeps the old port (Launchpad bug 2069041).
4. Check listeners: `ss -tlnp | grep -E ':(22|22522)\b'`.
5. Test from the laptop on the new port with a fresh connection: `ssh -o ControlPath=none -p 22522 vps1 true`.
6. Set `Port 22522` in the laptop alias. With `HostKeyAlias vps1`, the known_hosts pin still matches.
7. Remove `Port 22` from `02-port.conf`, apply again (step 3), test again, then close 22 in the firewall.

Alternative on Ubuntu: switch back to the classic service so Debian and Ubuntu behave the same (commands from Ubuntu's announcement):
```sh
systemctl disable --now ssh.socket
rm -f /etc/systemd/system/ssh.service.d/00-socket.conf
rm -f /etc/systemd/system/ssh.socket.d/addresses.conf
systemctl daemon-reload
systemctl enable --now ssh.service
```
Run this as one command (or under the rollback timer), not line by line.

**Kind.** One-time.
**Automation.** Script (with the rollback timer). Whether to move the port is a human choice.
**Priority.** Optional. Key-only auth is what matters.
**Debian vs Ubuntu.** Debian: `ssh.service` reads `Port` on reload. Ubuntu 22.10 to 23.10 used a migrated `/etc/systemd/system/ssh.socket.d/addresses.conf`. Ubuntu 24.04 uses the generator. Ubuntu 26.04 is assumed to behave like 24.04: its release notes do not mention a change, and this was not verified.
**Pitfalls.** Restarting `ssh.service` alone on Ubuntu does not move the port. Closing 22 in the firewall before testing the new port locks you out. If `ListenAddress` is set, it must include the new port or be removed. The rollback for this step must restore the socket too (item 13).
**Sources.** [Ubuntu Discourse: SSHd now uses socket-based activation](https://discourse.ubuntu.com/t/sshd-now-uses-socket-based-activation-ubuntu-22-10-and-later/30189); [Launchpad bug 2069041](https://bugs.launchpad.net/ubuntu/+source/openssh/+bug/2069041).

## 22. Lock the root password and remove root's keys

**What and why.** After the admin user and its console login are proven (item 12), root needs no password and no SSH keys. A locked password cannot be guessed on the console either.

**How (as the admin, through sudo).**
```sh
sudo passwd -l root          # prefixes the hash with '!'; key logins are not affected, but root SSH is off anyway
sudo passwd -S root          # second field 'L' = locked
sudo rm -f /root/.ssh/authorized_keys
```
On the laptop: delete the `vps1-root` alias.

**Kind.** One-time.
**Automation.** Script. The decision to lock (versus keeping a strong root password offline) is human, once.
**Priority.** Recommended.
**Debian vs Ubuntu.** Ubuntu ISO installs already have root locked. Debian installs with a root password do not.
**Pitfalls.**
- With root locked, the systemd emergency and rescue shells refuse to start ("root account is locked"; own knowledge). Recovery then needs the provider's rescue mode, or editing the kernel line in GRUB from the console. If your provider has no rescue mode, keep a long random root password in your password manager instead of locking it. Root SSH is refused either way.
- Do not use `usermod --expiredate 1` on root. That disables the account, not only the password.
- The provider's "reset root password" button may unlock it again. That is fine and useful.
**Sources.** Own knowledge (`passwd(1)`, `sulogin(8)` behavior).

## 23. Remove the provider's default user (`ubuntu`, `debian`) if unused

**What and why.** Cloud images create a default user with passwordless sudo (`/etc/sudoers.d/90-cloud-init-users`; own knowledge). If you use your own admin user, that account is an unused root-equivalent.

**How (as the admin, not while logged in as that user).**
```sh
sudo userdel -r ubuntu 2>/dev/null; sudo userdel -r debian 2>/dev/null
sudo rm -f /etc/sudoers.d/90-cloud-init-users
sudo visudo -c
```
`AllowUsers` already refuses its SSH logins. This step removes it entirely.

**Kind.** One-time.
**Automation.** Script.
**Priority.** Recommended.
**Debian vs Ubuntu.** Name differs: `ubuntu` versus `debian`. Some providers use other names; item 6 lists them.
**Pitfalls.** cloud-init can recreate the default user if it runs again for a new instance ID. The drift check (item 30) will notice.
**Sources.** Own knowledge (cloud-init default user behavior).

## 24. Logging of logins (`LogLevel VERBOSE`) and where to read it

**What and why.** With `LogLevel VERBOSE`, sshd logs which key (by fingerprint) was used for each login. Together with sudo's own log lines, you can see who did what.

**How.**
```sh
sudo journalctl -u ssh --since today | grep -E 'Accepted|Failed|Invalid'
sudo journalctl _COMM=sudo --since today
last -n 20
```
Compare the fingerprint in `Accepted publickey for keeper ... ED25519 SHA256:...` with `ssh-keygen -lf ~/.ssh/vps1_ed25519.pub`.

**Kind.** Ongoing.
**Automation.** Built-in (logging). Reading it is human, or alerting from area 6.
**Priority.** Recommended.
**Debian vs Ubuntu.** Both log to the journal. Debian 12+ minimal installs may not have rsyslog, so use `journalctl` rather than `/var/log/auth.log` (own knowledge; log setup is area 4).
**Pitfalls.** Log size and retention are area 4.
**Sources.** [sshd_config(5)](https://manpages.debian.org/trixie/openssh-server/sshd_config.5.en.html) (`LogLevel`); own knowledge.

## 25. Know about `PerSourcePenalties` (OpenSSH 9.8+) so Jerry does not ban itself

**What and why.** On Debian 13 and Ubuntu 26.04, sshd penalizes source addresses that fail authentication, crash sshd, or connect without authenticating. Defaults: `authfail` 5 s, `noauth` 1 s, `crash` 90 s, `invaliduser` 5 s, `refuseconnection` 10 s, `grace-exceeded` 10 s. A source is refused once its penalty passes `min` 15 s, for up to `max` 10 min. This is a built-in brute-force brake. It can also hit Jerry if Jerry retries failing logins in a loop or runs many scans.

**How.** Nothing to install. For Jerry:
- Use multiplexing (item 11) so most commands do not open a new connection.
- Treat "Connection closed by remote host" or "kex_exchange_identification" right after a few failures as a penalty: wait 30 to 60 s, then retry with backoff. Do not retry immediately.
- If the laptop has a fixed IP, you can exempt it: `PerSourcePenaltyExemptList 198.51.100.7` (in `00-hardening.conf`, 10.x only).

**Kind.** Ongoing (behavior to respect).
**Automation.** Built-in on 9.8+. Jerry's retry logic is script.
**Priority.** Recommended (awareness and retry logic).
**Debian vs Ubuntu.** Present on Debian 13 and Ubuntu 26.04; absent on Debian 12 and Ubuntu 24.04 (an unknown keyword there makes `sshd -t` fail, so do not write it on 9.x).
**Pitfalls.** Overlaps with fail2ban or firewall rate limits (area 2). Several layers can stack and make a lockout last longer than you expect.
**Sources.** [sshd_config(5), Debian testing](https://manpages.debian.org/testing/openssh-server/sshd_config.5.en.html) and [trixie](https://manpages.debian.org/trixie/openssh-server/sshd_config.5.en.html); [Ubuntu 26.04 summary](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/).

## 26. Reboot test of SSH

**What and why.** Some mistakes show up only at boot: a config that `sshd -t` accepts only after a runtime directory exists, a socket generator that reads a different port, or a firewall that loads differently. Reboot once after all access changes, while the console is at hand.

**How.**
```sh
ssh vps1 'sudo systemctl reboot'
# wait about 60 s, then:
ssh -o ControlPath=none -o BatchMode=yes vps1 'systemctl is-active ssh ssh.socket; sudo sshd -T | grep -iE "^(port|passwordauthentication|permitrootlogin) "'
```
**Kind.** One-time (and after release upgrades).
**Automation.** Script, with a human watching the console in case it fails.
**Priority.** Recommended.
**Debian vs Ubuntu.** On Ubuntu with `ssh.socket`, `ssh.service` may show inactive until the first connection. That is normal.
**Pitfalls.** Close the multiplexed master before the reboot (`ssh -O exit vps1`) or Jerry may wait on a dead socket.
**Sources.** Own knowledge.

## 27. Optional: TOTP second factor

**What and why.** A time-based code on top of the key (`libpam-google-authenticator`). It protects against a stolen key without its TOTP device.

**How (outline).** `apt install libpam-google-authenticator`; as the admin, run `google-authenticator`; add `auth required pam_google_authenticator.so` to `/etc/pam.d/sshd`; in sshd set `KbdInteractiveAuthentication yes` and `AuthenticationMethods publickey,keyboard-interactive`.

**Fit with Jerry.** Poor. Every new connection asks for a code, so Jerry would need the TOTP secret on the laptop, which defeats the second factor. Multiplexing reduces prompts but does not remove them. It also adds lockout risks: a PAM mistake or clock drift (time sync is area 4) locks you out.
**Kind / Automation / Priority.** One-time; human per login; optional, not recommended for this setup.
**Debian vs Ubuntu.** Same package name on both (own knowledge).
**Sources.** [Ubuntu Server docs: OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/) (links to the 2FA guides); own knowledge.

## 28. Optional: FIDO2 hardware-backed keys

**What and why.** A key whose private half lives on a security key (for example a YubiKey). Copying the laptop's files is not enough to log in.

**How.** On the laptop: `ssh-keygen -t ed25519-sk -O resident -O verify-required -f ~/.ssh/vps1_ed25519_sk` (needs libfido2 support in the laptop's OpenSSH). The server needs nothing new: `sk-ssh-ed25519@openssh.com` is accepted by default, and item 18's `PubkeyAcceptedAlgorithms` keeps it.

**Fit with Jerry.** Workable. Each new connection needs a touch (and a PIN with `verify-required`). With `ControlPersist 5m`, one touch covers a whole Jerry run. `-O no-touch-required` removes the touch but needs the matching `no-touch-required` option in `authorized_keys`; it weakens the point.
**Kind / Automation / Priority.** One-time; human (touch); optional. Keep a software backup key or a second hardware key in `authorized_keys`.
**Debian vs Ubuntu.** None on the server side.
**Sources.** Own knowledge (`ssh-keygen(1)` FIDO section, OpenSSH 8.2+).

## 29. Optional: SSH certificates (user CA, host CA)

**What and why.** Instead of listing keys in `authorized_keys` and pinning host keys, a CA signs short-lived user certs (`TrustedUserCAKeys` on the server) and host certs (`HostCertificate` on the server, `@cert-authority` in `known_hosts` on the laptop). It removes the first-connect fingerprint check for new servers.

**Fit with Jerry.** Overkill for one admin and one server. It may become worth it if Jerry provisions many short-lived servers: Jerry could fetch each new host key, sign it locally with a host CA, and upload the cert. Note that OpenSSH 10.3 changed certificates with an empty principals list to match nothing.
**Kind / Automation / Priority.** One-time setup and ongoing signing; script; optional.
**Sources.** [OpenSSH release notes](https://www.openssh.org/releasenotes.html) (10.3 empty principals); own knowledge for the rest.

## 30. Ongoing: drift check of the effective sshd config

**What and why.** Package updates, cloud-init re-runs or manual edits can change the effective config (for example a new `50-cloud-init.conf`, or the default user coming back). Nothing standard checks this.

**How.** A script (Jerry command, or a server-side systemd timer) that:
1. runs `sshd -T` and compares these keys with expected values: `permitrootlogin`, `passwordauthentication`, `kbdinteractiveauthentication`, `authenticationmethods`, `allowusers`, `port`, `x11forwarding`, `allowtcpforwarding`, `kexalgorithms`, `macs`;
2. lists `/etc/ssh/sshd_config.d/` and flags unknown files;
3. lists `authorized_keys` fingerprints for every user and root, and flags unknown ones;
4. lists users with a login shell and UID 1000 or more, plus `/etc/sudoers.d/` files;
5. reports differences (alerting is area 6).
Frequency: weekly, and after any `openssh-server` upgrade.

**Kind.** Ongoing.
**Automation.** Script or timer.
**Priority.** Recommended.
**Debian vs Ubuntu.** None. Match keys case-insensitively (future OpenSSH output case may change).
**Sources.** Own design.

## 31. Ongoing: access review, key rotation, lost-laptop procedure

**What and why.** Keys outlive devices.

**How.**
- Every 6 months, or when a device changes: review `authorized_keys` (item 30 lists them) and remove keys you cannot name.
- Rotate the laptop key when the laptop changes, or yearly if you like. Ed25519 keys do not get weaker with age. Add the new key, test, then remove the old one.
- Lost or stolen laptop: log in with the backup key, or as the admin on the web console. Remove the lost key from `authorized_keys`. Change the admin password if it was stored on that laptop.
**Kind.** Ongoing.
**Automation.** Human (decide), script (apply).
**Priority.** Recommended.
**Sources.** Own knowledge.

## 32. Ongoing: re-check after a distribution release upgrade

**What and why.** Upgrading Ubuntu 24.04 to 26.04 or Debian 12 to 13 jumps OpenSSH from 9.x to 10.x. Drop-ins survive, but the crypto lists from item 18 should switch to the 10.x variant, DSA keys stop working, sudo becomes sudo-rs on Ubuntu, and `PerSourcePenalties` turns on. `openssh-server` no longer reads `~/.pam_environment` on either family. Debian's notes also warn that an SSH-supervised upgrade that gets interrupted can leave the system unreachable: update bookworm's OpenSSH to `1:9.2p1-2+deb12u7` or later first. Network interface names may change at the reboot. Debian will drop GSS-API from the main OpenSSH packages in forky (not used here).

**How.** Before the upgrade: confirm the console works and run the upgrade inside `tmux` or `screen`. On Ubuntu, check that no sudoers file uses settings that sudo-rs rejects (item 9). After the upgrade, run items 6, 16, 17, 20 and 26 again, and swap `01-crypto.conf` for the 10.x version.
**Kind.** Ongoing (per release upgrade, roughly every 2 years).
**Automation.** Human-triggered; the steps are script.
**Priority.** Recommended.
**Sources.** [Ubuntu 26.04 summary](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/) (OpenSSH 9.6p1 to 10.2p1, DSA removal, `PerSourcePenalties`, sudo-rs); [Debian 13 release notes, chapter 5 "Issues to be aware of"](https://www.debian.org/releases/trixie/release-notes/issues.en.html) (interrupted remote upgrades, `~/.pam_environment`, DSA, GSS-API split, interface names); [Ubuntu Discourse: Lost all sudo access upon upgrading](https://discourse.ubuntu.com/t/lost-all-sudo-access-upon-upgrading/88957); [OpenSSH release notes](https://www.openssh.org/releasenotes.html).

---

## The lockout-safe order of all steps

Rule for the whole sequence: **keep one working session open at all times, and test every change in a second, fresh connection** (`ssh -o ControlPath=none ...`). Close the first session only after the second one works.

1. **Laptop:** create the key (item 2). If the provider allows it, add the public key at VPS creation.
2. **Console:** log in as root on the provider's web console. Change the password if forced. Read the host key fingerprints (items 1, 3, 4). Find rescue mode and snapshots.
3. **Laptop, human:** first SSH as root. Compare the fingerprint, pin it (item 4), change the root password (item 3), run `ssh-copy-id` (item 5). Test key login as root in a second terminal.
4. **Jerry as root, read-only:** inventory (item 6). Choose the branches: Debian or Ubuntu, OpenSSH 9.x or 10.x, `ssh.socket` or `ssh.service`, cloud-init or not.
5. **Jerry as root:** install sudo if missing (item 7). Create the admin user and its password (item 8). Write and validate the sudoers file (item 9). Install `authorized_keys` with a backup key (item 10).
6. **Laptop:** write the `vps1` alias (item 11).
7. **Test (item 12):** fresh `ssh vps1 'sudo -n true'` must work. Then a human logs in on the web console as the admin and runs `sudo -n true`. **Do not continue until both work.**
8. **Jerry as admin:** arm the rollback timer (item 13). Write `00-hardening.conf` (item 14). Fix `50-cloud-init.conf` and add `99-jerry-ssh.cfg` (item 15). Run `sshd -t` and check `sshd -T` (item 16). Reload. Test in a fresh connection, run the negative tests (item 17), then disarm the timer. Close old multiplexed masters (`ssh -O exit vps1`).
9. **Jerry:** arm the timer. Write `01-crypto.conf` (item 18) and the `HostKey` lines (item 19). Regenerate host keys only if needed, and update the laptop pin in the same step. Validate, reload, test fresh, disarm.
10. **Laptop:** run `ssh-audit` (item 20).
11. **Optional port move (item 21):** open the firewall for the new port first (area 2). Add both ports, apply (Ubuntu: `daemon-reload` and `restart ssh.socket`), test the new port, switch the alias, remove 22, apply, test, close 22 in the firewall. Keep the timer armed throughout.
12. **Jerry as admin:** lock the root password and remove root's keys (item 22). Delete the `vps1-root` alias. Remove the default cloud user (item 23).
13. **Reboot test (item 26)** with the console open.
14. **Take a snapshot** if the provider offers it (item 1). Then the firewall (area 2) and the rest of the setup follow. Area 2's firewall must allow the SSH port before it is enabled.

Steps that must never be swapped:
- Admin login and sudo tested (7) **before** `PermitRootLogin no` / `AllowUsers` (8).
- Key login tested (3, 7) **before** `PasswordAuthentication no` (8).
- Console login as the admin tested (7) **before** locking root (12).
- New port open in the firewall and tested **before** port 22 is removed (11).
- `sshd -t` passes **before** any reload or restart (8, 9, 11).

---

## Sources

Verified in this session:
- [Ubuntu 26.04 LTS summary for LTS users](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/): OpenSSH 9.6p1 to 10.2p1, DSA removed, `PerSourcePenalties`, `mlkem768x25519-sha256`, `sshd.service` alias, `~/.pam_environment` no longer read, sudo-rs default, classic sudo renamed `sudo.ws`, kernel 7.0.
- [Ubuntu 26.04.1 changes](https://documentation.ubuntu.com/release-notes/26.04/1/): the page exists (point release out); content not read.
- [Ubuntu Server docs: OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/): drop-in directory, "first value" rule, `sshd -t`, `systemctl restart ssh.service`, `DebianBanner no`, ed25519, `ssh-copy-id`, `chmod go-w`, multiplexing.
- [Ubuntu Discourse: SSHd now uses socket-based activation (22.10 and later)](https://discourse.ubuntu.com/t/sshd-now-uses-socket-based-activation-ubuntu-22-10-and-later/30189): 24.04 generator, migration on 22.10 to 23.10, revert commands.
- [Launchpad bug 2069041](https://bugs.launchpad.net/ubuntu/+source/openssh/+bug/2069041): port change needs `systemctl daemon-reload` and `systemctl restart ssh.socket` on 24.04.
- [sshd_config(5), Ubuntu noble, openssh-server 1:9.6p1-3ubuntu13.20](https://manpages.ubuntu.com/manpages/noble/man5/sshd_config.5.html): default algorithm lists, no `PerSourcePenalties`, `DebianBanner` present.
- [sshd_config(5), Debian trixie, 1:10.0p1-7+deb13u4](https://manpages.debian.org/trixie/openssh-server/sshd_config.5.en.html): `KexAlgorithms` default, `PerSourcePenalties` on by default, `DebianBanner`, `Include` order, `ClientAliveCountMax 0`.
- [sshd_config(5), Debian testing, 1:10.6p2-1](https://manpages.debian.org/testing/openssh-server/sshd_config.5.en.html): defaults table, first obtained value, Debian config overrides (`KbdInteractiveAuthentication no`, `X11Forwarding yes`), penalty values.
- [OpenSSH release notes](https://www.openssh.org/releasenotes.html): 10.0 (no modp DH by default, DSA removed, mlkem default), 10.1 (`WarnWeakCrypto`, agent socket move), 10.3 (empty principals), 10.4 (`sshd -G` case), 10.5/10.6p2 (`ChannelTimeout` fixes).
- [ssh-audit hardening guides](https://www.ssh-audit.com/hardening_guides.html): guide list (Ubuntu 24.04, Debian 12; no web guide for Debian 13 or 26.04 on that page), steps (regenerate ED25519 and RSA 4096, moduli `>= 3071`, `ssh-audit_hardening.conf`, `RequiredRSASize 3072`, rate limiting).
- [ssh-audit on GitHub](https://github.com/jtesta/ssh-audit): v3.9.0 (2026-07-04) adds Debian 13 and Ubuntu 26.04 guides and policies; `-P`, `-L`, exit codes; install methods.
- [cloud-init modules reference](https://docs.cloud-init.io/en/latest/reference/modules.html): `keys_to_console` prints fingerprints, once per instance. The `set_passwords` and `ssh` sections could not be read through the fetch tool.
- [Debian 13 release notes, chapter 5](https://www.debian.org/releases/trixie/release-notes/issues.en.html): interrupted SSH-supervised upgrades (update to `1:9.2p1-2+deb12u7` first), `~/.pam_environment` no longer read, DSA unsupported, GSS-API moving to `openssh-*-gssapi`, interface name changes.
- [Ubuntu Server docs: sudo-rs / system utility replacements](https://ubuntu.com/server/docs/reference/other-tools/sudo-rs/): sudo-rs prompt text, no I/O logging, sudo.ws still available.
- [Ubuntu Discourse: Lost all sudo access upon upgrading](https://discourse.ubuntu.com/t/lost-all-sudo-access-upon-upgrading/88957): sudo-rs rejects `Defaults !authenticate`; `NOPASSWD:` works; `sudo.ws -i` as a way back (user report, not official).

Seen but not read (title only): [Launchpad bug 2087551 "OpenSSH server config broken on unattended update"](https://bugs.qastaging.launchpad.net/ubuntu/+source/openssh/+bug/2087551). It may matter for unattended upgrades of `openssh-server` with custom config; area 3 should read it.

Own knowledge, not re-checked in this session (flagged in the items): cloud-init `ssh_pwauth` writing `50-cloud-init.conf`, `disable_root`, `ssh_deletekeys`, and default-user sudoers file; Ubuntu `60-cloudimg-settings.conf`; Debian installer sudo behavior; `%admin` line in Ubuntu sudoers; sudoers.d file name rules; `systemd-run --on-active`; sulogin with locked root; `/etc/ssh/moduli` being a conffile; Terrapin backport for Debian 12; `HostKey` and `Port` multi-value behavior; Windows OpenSSH lacking `ControlMaster`; Debian 12's exact OpenSSH version (9.2p1; consistent with the `1:9.2p1-2+deb12u7` named in the Debian 13 notes); whether Ubuntu 26.04 still uses `ssh.socket`.

Some planned checks (cloud-init `set_passwords` docs, the exact ssh-audit config text, Launchpad bug 2087551) were not done.
