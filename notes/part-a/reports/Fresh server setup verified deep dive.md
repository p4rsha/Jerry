# Fourteen tested steps secure a forgotten VPN box

> **Revised on 2026-12-23.** After this report was first written, Debian 13 was tested and twelve places in the steps were corrected. All of that is now part of the text below, so this report is the one file to work from. [The addendum](Fresh%20server%20setup%20verified%20deep%20dive%20addendum.md) stays as the record of what changed and why.

A freshly bought Ubuntu or Debian VPS becomes a secure VPN box in fourteen steps that must run in one fixed order: look at the server without changing it, log in, wait for cloud-init and switch it off, create the admin user, close SSH under a rollback timer, repair apt and install `ufw`, switch the firewall on under the same timer, write the files that keep updates alive, run the full upgrade, check the boot image, restart, install Xray with secrets that are made on the server, switch the automatic reboot on as the very last file, then restart once more and check everything. **This whole order ran from start to end on untouched images of Ubuntu 24.04, Ubuntu 26.04 and Debian 13, and on each release a finished server later installed its updates and restarted itself with nobody watching.** The checklist below has 246 rows; 150 of them are the core for a throwaway box, and in more than half of the core rows the tool generates nothing, because they are checks, rules for the code or steps for a person. Jerry should automate the list with the system's own `ssh` program started from Python, one client file and one pinned host key per server that belong to the tool, steps that are built as check, apply, verify, a rollback timer on the server for the two steps that can lock the admin out, a fresh login as the only proof of access, and one read-only status script that the admin can run later. An attacker who has read the code learns the settings and never a key: every secret is new on each server and is made on the server, what a stranger can see from outside stays stock, nothing from the internet runs as root without a hash or the distribution's signature, and the project keeps no channel to running servers. For a box that is set up once and forgotten, what heals itself goes in (daily updates that repair themselves, an automatic reboot, an endless restart of Xray, a sandbox) and what needs a reader goes out (alerts, fail2ban, scanners, reviews); five duties stay with a person, and each server gets a "rebuild by" date six months after the setup, because nobody updates Xray on it. **Three limits apply to every verdict: no real provider was used, every machine was emulated and most tests ran once, and Debian 12, arm64 and IPv6 from outside were never tested.** The report therefore recommends Ubuntu 24.04, Ubuntu 26.04 and Debian 13 on their official images, and no new server on Debian 12.

## How to read the tables and the proof labels

The two statements of the author decide every rating. The first statement is that the setup must not become a liability: the tool is open source, so an attacker who has read its code must gain nothing against a server that it set up. The second statement is that the server is a dedicated throwaway VPN box, set up once and forgotten, a best effort with no responsibility taken for a user's server. A measure therefore gets a high rating only when it works without human attention and still holds when the attacker knows it. A measure that ends in a message for a reader is left out, because there is no reader.

Every checklist table has the same ten columns. The last column, "Mark", is empty on purpose. It is for the author's own pass: not needed, needs a download or an install, or the tool must generate a file or a value.

| Column | Meaning |
|---|---|
| ID | Numbers such as `3.9` are the numbers of the round-1 checklist and stay as they were. `a` and `b` mean that one old item became two. `N-…` is an item that the second research round added. `L2-…` is a row that the second lab round added |
| What it is | The item, with the real command, path or key where one exists |
| Why | The reason in a few words |
| Rating | `must`, `rec` (recommended) or `opt` (optional). A condition behind it means: only there. The second word is the profile: `core` is needed on a throwaway VPN box, `ext` is nice to have, `project` is about the repository and not about a server |
| When | `once`: a file, a setting or a single action that then works by itself. `ongoing`: again at each run, each call, each change, or when needed |
| Who | `built-in`: a package or a config file does the work once it is set up. `script`: it needs a command of the tool. `human`: a person decides or acts |
| The tool generates | A file, a value, a command, a text, or nothing |
| Proof | See the next table |
| Debian | Whether Debian 13 or 12 differs. `(lab)` run on the official Debian 13 cloud image in the lab on 2026-12-23 (notes 33 and 34). `(v)` read in documents or package sources, `(3p)` from a third party, `(o)` own knowledge, `(t)` needs a test on a real server, `n/a` not about the server's system, `–` does not exist there. A cell without `(lab)` was not run. **Debian 12 was never run** |
| Mark | Empty. For the author |

| Proof label | Meaning |
|---|---|
| `full run 24+26` | The step was part of the end-to-end run of the whole order on minimal images of Ubuntu 24.04 and 26.04 (test D2). The corrected order ran end to end again on both (tests T39-8 and T40-8), and three times on Debian 13 (T33-4, T33-8, T33-14) |
| `lab 24`, `lab 26`, `lab 24+26` | Run on a booted, emulated machine of that Ubuntu release. A test ID in brackets, such as (B2), names the test of the second lab round. An ID such as (T37-2) names a test of the third or fourth round: T37-2 is in note 37. Note 34 numbers its tests T1.2, T2.5 and so on, and they are named together with the note |
| `lab 13` | Run on a booted, emulated machine made from the official Debian 13 cloud image `debian-13-genericcloud-amd64` |
| `lab (ns)` | Run with the real programs in a network namespace or in a copy of the image, not on a booted server |
| `lab (client)` | Run with the real OpenSSH client on Linux. Nothing was run on Windows or macOS |
| `verified` | Read in a linked document, a package or source code |
| `own` | Own knowledge, not checked |
| `inference` | A conclusion from other facts |
| `not reached`, `not run` | Planned for a lab round and not done |

Lab results have no public address. They are this project's own tests on emulated QEMU machines without hardware acceleration, and the raw descriptions are in the research notes next to this report. The times from those machines are far above the times of a real server and are no promise. The following table says which note holds which tests. Notes 33 to 40 were written after the first version of this report: where they name a line number of the report, they mean that first version (commit `753b1dc`), and where notes 37 to 40 say "the draft", they mean a draft of the corrections that are now part of this text.

| Tests | Subject | Note |
|---|---|---|
| A1 to A8 | Kernel update, boot image, crash, restart while apt works | [note 27](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/27-lab2-kernel-boot-crash.md) |
| B1 to B10 | Rollback timer, sshd, cloud-init, self-repair of updates, writing files | [note 28](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/28-lab2-rollback-ssh-services.md) |
| C1 to C7 | Firewall check, repair, broken rule files, IPv6, copies of a server | [note 29](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/29-lab2-firewall-checks-network.md) |
| D1 to D10, X1 to X3 | The whole order on untouched minimal images, a night without anybody, second run, status check | [note 30](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/30-lab2-full-run-minimal-images.md) |
| E1 to E10 | Xray installed by own steps and run as a service | [note 31](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/31-lab2-xray-service.md) |
| L1 to L6 | What a finished server writes down about its users, with real Xray clients | [note 32](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/32-lab2-start-disks-and-extra-tests.md) |
| First lab round | Contents of the four Ubuntu images, and a rehearsal of the round-1 list on 24.04 and on 26.04 | notes 21, 22 and 23 in the same folder |
| T33-1 to T33-16 | Debian 13: what the official image ships, the fourteen steps in one go (three runs), both rollbacks fired, a second run, a kernel crash, emergency mode | [note 33](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/33-lab3-debian-13-full-run.md) |
| T1.1 to T6.8 of note 34 | Debian 13: the automatic update and restart, the kernel update with 1 GB and 512 MB, cut-off boot images, the firewall in nine damaged states, SSH and its rollback, the Xray sandbox | [note 34](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/34-lab3-debian-13-differences.md) |
| A1, A2a, A4 to A7 again | Ubuntu: the kernel update with 512 MB on 26.04 and 24.04 with and without the two cures, a restart during the daily update, package A on 24.04 | [note 35](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/35-lab3-kernel-update-small-memory.md) |
| E1 to E10 again | Ubuntu: the Xray service on 24.04, and the six tests of package E that had not run on any release | [note 36](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/36-lab3-xray-service-ubuntu-2404.md) |
| T37-1 to T37-7 | Ubuntu 24.04, standard image: six of the corrections one by one, each fault first and then its cure. A restart during an `apt-get` of the tool's own | [note 37](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/37-lab4-corrections-ubuntu-2404.md) |
| T38-1 to T38-23 | Ubuntu 26.04, standard image: six of the corrections one by one, and everything together after a restart | [note 38](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/38-lab4-corrections-ubuntu-2604.md) |
| T39-1 to T39-9 | Ubuntu 24.04, minimal image: the fourteen corrected steps in one go on two fresh servers, a second run, emptied rules, the status check, a test night | [note 39](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/39-lab4-corrected-run-ubuntu-2404.md) |
| T40-1 to T40-8 | Ubuntu 26.04, minimal image: the same | [note 40](../research_notes/Fresh%20server%20setup%20verified%20deep%20dive/40-lab4-corrected-run-ubuntu-2604.md) |

In all commands `<admin>` is the admin user, `<alias>` the short name of the server on the admin's machine, `<tool>` the prefix that the tool gives to its own files and units, `<decoy>` the name of the decoy site, and `<ssh-port>` the SSH port, which stays 22. Placeholders in angle brackets differ from server to server.

## The checklist: one order, proven end to end on Ubuntu 24.04, Ubuntu 26.04 and Debian 13

The tables stand in the order in which the steps run. Step 0 is what the person does at the provider. Steps 1 to 14 are the run of the tool. Then follow the status check that the admin runs later (S), the things that only a person can do later (L), the teardown (T), the rules that hold in every step (R) and the rows about the project itself (X). Inside a step the rows run from top to bottom.

The order itself is the most important finding. The doors close before the long upgrade, the secrets come last, and the automatic reboot is the very last file. In the end-to-end run the whole order took 37 emulated minutes on 24.04 and 38 on 26.04. About two thirds of that time were the full upgrade and the two restarts. There was no failure, no hang, no question and no lockout. The rollback was armed twice, never fired, and was cancelled twice (lab 24+26, test D2).

Two later lab rounds tested that order again and corrected twelve places in it; the corrections are part of the steps below. With them a fresh server made from the minimal image went from the first login to the last check in one go, in 34 emulated minutes on 24.04 and 33 on 26.04, with no stop, no repair by hand and no lockout (lab 24, T39-8; lab 26, T40-8). On the official Debian 13 image the fourteen steps ran from start to end three times, the last time in 26 emulated minutes and with the corrections of steps 5, 6, 7, 9 and 10 (lab 13, T33-4, T33-8, T33-14). Where a step differs on Debian 13, the text of that step says so.

| Step | What happens | Gate before the next step |
|---|---|---|
| 0 | The person orders the right server and gives the provider a public key | A server with a key login |
| 1 | Laptop checks, host key pinned, read-only look at the server | Nothing unknown was found |
| 2 | First login, shared connection opened | `true` and `sudo -n true` return 0 |
| 3 | Wait for cloud-init, then switch it off | `cloud-init status --wait` ended with 0 or 2 |
| 4 | Admin user, sudo rule, keys | A fresh login as `<admin>` with `sudo -n true` returns 0 |
| 5 | Rollback armed, sshd locks written, reload | Fresh login works, three refused logins are refused, rollback cancelled |
| 6 | Small package run: lists, apt itself, `ufw` | No new listener |
| 7 | Rollback armed, firewall rules, firewall on | Fresh login works, the kernel check passes, rollback cancelled |
| 8 | Files that the upgrade and the restart need | Every file passes its own check |
| 9 | Full upgrade | `dpkg --audit` prints nothing |
| 10 | Boot image check | Every image is whole |
| 11 | First restart | New boot ID, newest kernel, no failed unit |
| 12 | Xray with its secrets | Xray answers a TLS handshake |
| 13 | Clean-up, then the automatic reboot is switched on | Leftover check finds nothing |
| 14 | Last restart, full status check | Every line of the status check is good |

### Step 0. Before the tool runs: fifteen minutes at the provider

Nothing in this step can be automated without a provider API, and an API per provider would be another project. The person gives the provider a public key in the order form, so that no password login ever has to be open. Port 443 is closed in front of the server at AWS Lightsail, Oracle, Google and Azure, and only a person can open it in the panel ([AWS Lightsail](https://docs.aws.amazon.com/en_us/lightsail/latest/userguide/understanding-firewall-and-port-mappings-in-amazon-lightsail.html)). Oracle tells its users not to use ufw on its Ubuntu images at all, so the tool must stop there ([Oracle](https://docs.oracle.com/iaas/Content/Compute/known-issues.htm)). The firewalls in front of the server at OVHcloud and in Scaleway's default group do not remember connections, so with only 22 and 443 allowed they cut the server off from DNS and from its updates ([OVHcloud](https://github.com/ovh/docs/blob/develop/pages/bare_metal_cloud/dedicated_servers/firewall_network/guide.en-gb.md), [Scaleway](https://github.com/scaleway/docs-content/blob/main/pages/instances/how-to/use-security-groups.mdx)). One provider forbids VPN and proxy services in its terms in writing ([OVHcloud US](https://us.ovhcloud.com/legal/service-specific-terms/)). A new server is attacked fast: one study saw the first attempt 52 seconds after the start ([Sophos](https://www.sophos.com/en-us/press/press-releases/2019/04/cybercriminals-attack-cloud-server-honeypot-within-52-seconds)). With a key or a random password of 20 characters these minutes do not matter. Debian 12 has had only long-term support since July 2026, so no new server should start on it ([Debian](https://www.debian.org/News/2026/20260712.en.html)).

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| 0.1 | Two-factor login on the provider account, and on the mail account behind it | Whoever is in the panel is root; nothing on the server stops that | must, core | once | human | nothing | verified | n/a | |
| N-001 | Choose a provider whose terms allow a VPN | One provider forbids it in writing | must, core | once | human | text: one sentence in the README | verified | n/a | |
| N-002 | Order the right server: KVM, 1 GB of memory or more, a public IPv4 address, the plain image without "apps" | App images bring services and open ports that nobody looks after | must, core | once | human | nothing | verified; memory need: lab 26 in part (A1) | n/a | |
| 0.5 | Pick the release: Ubuntu 26.04, Ubuntu 24.04 or Debian 13. 1 GB of memory is the recommendation for all three. 512 MB only with the swap file of step 8 switched on | Years of updates must be left. Without swap a small server froze at a kernel update on both Ubuntu releases | must, core | once | human | value: the release | verified; lab 26 (A1, A2a); 512 MB with and without swap: lab 26 and lab 24 (note 35), lab 13 (note 34, T2.5) | 13: passed the kernel update with 512 MB, also without swap (lab). LTS to 2030-06-30. 12: LTS only, no new server (v) | |
| N-003 | Know the traffic quota and what happens above it. Set a billing alert if there is one | Some providers bill without a cap | rec, ext | once | human | nothing | verified | n/a | |
| 0.3 | One ed25519 key for this purpose, with a passphrase, held by an agent: `ssh-keygen -t ed25519 -a 100` | This key equals root, and key files get stolen | must, core | once | script | file: key pair on the laptop | verified | n/a | |
| 0.4 | A second, offline key in `authorized_keys`. Test it without the alias | A lost laptop; "none" is a valid answer for a throwaway box | rec, ext | once | human | value: a second public key line | own | n/a | |
| 1.3 | Paste the public key into the order form. No field for it: the web console. Last way: the first password through `SSH_ASKPASS` | Then no password login ever has to be open | must, core | once | human, script | value: the public key line. Without a key field: an askpass helper, deleted afterwards | verified; the askpass way: not reached (B8) | same: root's key there only prints a message, and the call ends with 142 after ten seconds (lab) | |
| N-004 | Never type a root password of your own making. A key, or 20 random characters from a password manager | Guessing starts within minutes | must, core | once | human | nothing | verified | n/a | |
| N-005 | No password, key or token in the provider's user data | It stays readable at the metadata address for the life of the server | must, core | once | human | nothing | verified | n/a | |
| N-006 | "Born ready": a small user-data file from the tool with the admin user, the key and the closed logins | Closes the time between first boot and first login. A mistake in it means a new server | opt, ext | once | script, human | file: user data | lab 24+26 and lab 13 (note 34, T6.8), not at a provider | same keys (lab) | |
| N-007 | Bring an own host key by user data. Use it for the first contact only, then make a new key on the server | First contact without a person; the private key passes through the provider | opt, ext | once | script, human | file: user data (`ssh_keys`), and the `known_hosts` line | lab 24+26 and lab 13 (note 34, T6.8), not at a provider; not reached again (B8) | same (lab) | |
| N-008 | Open TCP 443 in the panel where something is in front of the server | Only at Lightsail, Oracle, Google, Azure, and at Akamai with its firewall template | must, core | once | human | text with the provider's name for it | verified | n/a | |
| N-009 | Attach a static address before the client link is made | Only at Lightsail and Google: a stop and start changes the address there | must, core | once | human | nothing | verified (Google: own) | n/a | |
| 4.12 | The provider's firewall as a second layer | One more thing to get wrong. Never a stateless one | opt, ext | once | human | nothing | verified | n/a | |
| 0.2 | Find "Rescue" and "Rebuild" in the panel | The way back when SSH is broken. The console is not a sure one | must, core | once | human | nothing | verified; console: lab 26 (B5) | n/a | |
| N-010 | Nothing else of value on this box: no other keys, tokens, backups or logs | Decides how much a break-in costs | must, core | once | human | nothing | own | n/a | |

### Step 1. Laptop, host key and a read-only look

Nothing is changed on the server in this step, so it can stop the run without any loss. The tool writes its own SSH client file and always calls `ssh -F` with it. The person's own `~/.ssh/config` stays untouched. The folder must exist with mode 0700 before the first call, or `ssh` ends with exit code 255. There is one `Host` block per server, and a `Host *` block, if there is one, comes last.

```sshconfig
# ~/.ssh/jerry/config    mode 0600, written by the tool only; folder ~/.ssh/jerry mode 0700
Host <alias>
    HostName <ip>
    Port 22
    User <admin>
    IdentityFile ~/.ssh/<key file>
    IdentitiesOnly yes
    ForwardAgent no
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

The host key is read with `ssh-keyscan -t ed25519 <ip>`, its fingerprint is shown with `ssh-keygen -lf`, and a person compares it with the provider's console where that console shows it. Only a serial console shows the fingerprints. A console that shows the screen has only a login prompt (lab 24+26). The tool always pins the key in its own file, one per server, and never uses `StrictHostKeyChecking=accept-new` for a login with a password. Where the console cannot show the fingerprint, the tool says that the key was not compared.

The first look must also work on minimal images, which lack many tools. The preflight of the earlier research reported "0 foreign rules" on a minimal image only because `iptables-save` and `nft` were not installed. The corrected lines tell "no tool" from "no rules" (lab 26, test D1):

```sh
LC_ALL=C; PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin; export LC_ALL PATH
have() { command -v "$1" >/dev/null 2>&1; }
m=; for t in ufw iptables-save nft needrestart unzip; do have "$t" || m="$m $t"; done; echo "missing=${m# }"
if have iptables-save; then r=$(sudo -n iptables-save) && echo "deny_rules=$(printf '%s\n' "$r" | grep -cE -- '-j (REJECT|DROP)')" || echo deny_rules=error; else echo deny_rules=no-tool; fi
if have nft; then r=$(sudo -n nft list ruleset) && echo "nft_lines=$(printf '%s' "$r" | grep -c .)" || echo nft_lines=error; else echo nft_lines=no-tool; fi
echo "firewall_modules=$(grep -oE '^(nf_tables|ip_tables|ip6_tables|iptable_filter|ip6table_filter) ' /proc/modules | sort | tr -d '\n')"
```

On Debian 13 the line `firewall_modules=` is never empty, because `ip_tables` is loaded from the start. So it is no sign of foreign rules there, and the tool reads `deny_rules` (lab 13, T33-1).

A second run needs another count. On a finished server the first look prints `deny_rules=6`. All six are ufw's own rules, so a tool that stops at any number above 0 refuses its own server. The next line counts only the rules that ufw did not make. A finished server gave 0, one foreign rule gave 1, and with that rule gone it gave 0 again (lab 26, T40-6; the number 6 was also seen on 24.04, the line itself ran on 26.04 only). The code reads the number and not the exit status, which is 1 when the number is 0. Two limits: ufw rules of an earlier admin still count as ufw's own, and a bare policy without a rule is not seen.

```sh
{ iptables-save; ip6tables-save; } | grep '^-A' | grep -vc ufw      # 0 = only ufw's own rules
```

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| N-011 | Probe the laptop: which `ssh`, `ssh -V`, shared connections yes or no | Native Windows accepts the options for sharing and fails later | must, core | ongoing: each run | script | nothing (check) | verified; nothing was run on Windows or macOS | n/a | |
| N-012 | Check the key agent before a run: `ssh-add -l`, then `ssh-add -T <key>.pub` | Unlocking and approval happen at the start, not in the middle | must, core | ongoing: each run | script | nothing (command) | lab (client) | n/a | |
| N-013 | Collect every answer before the first change, the life span first. An empty answer or a closed terminal means stop | No question in the middle of a run; a missing value never becomes a default secret | must, core | once | script | value: all answers | verified | n/a | |
| N-014 | Keep the decisions in a file on the laptop, without secrets | The one state that the server cannot tell. It makes a rebuild one command | rec, ext | once | script | file on the laptop | verified | n/a | |
| 3.6 | Own SSH client file, always called with `ssh -F`: `HostKeyAlias`, `IdentitiesOnly yes`, `ForwardAgent no`, shared connection, `ConnectTimeout 15`, `ServerAliveInterval 15`, `ServerAliveCountMax 3` | The person's file stays untouched, and a silent server ends the call after 45 s | must, core | once | script | file on the laptop: `~/.ssh/jerry/config`, folder 0700 | lab 24+26; used in the full run | n/a | |
| N-015 | `Include ~/.ssh/jerry/config` as the first line of the person's own file | For the person, editors and `scp`. At the end of the file it can be ignored without a message | opt, ext | once | script | one line in `~/.ssh/config`, after asking | lab (client) | n/a | |
| N-016 | Optional jump host or proxy, with its own time limits | Networks that need one | opt, ext | once | script | fields in the server description | verified | n/a | |
| 1.2 | Compare the host key with the provider's console where it shows the fingerprint, then pin it with `StrictHostKeyChecking yes`. Never replace a pin because of an error message | The only moment when somebody on the network path can take over the login | must, core | once | human, script | file on the laptop: `~/.ssh/jerry/known_hosts.d/<alias>` | lab 24+26; full run 24+26 | same (lab) | |
| N-017 | Refuse containers: `systemd-detect-virt --container` prints `none` | A container has no kernel and no firewall of its own | must, core | once | script | nothing (check) | lab 24+26, on virtual machines only | same (o) | |
| 1.4 | Read-only inventory: release, kernel, memory, disk, locks, listeners, rules, users, network facts, missing tools, image serial. Three answers per check: good, bad, could not find out | Refuse what is unknown before anything changes. The third answer never starts a change | must, core | once | script | nothing (one read-only script, last line `preflight=done`) | lab 24+26; corrected for minimal images: lab 26 (D1) | no `nft`, no `ufw`, SSH socket off, `firewall_modules=` never empty (lab) | |
| N-018 | Look for everything that beats `00-hardening.conf`: `Match` and `AllowUsers` lines, files that sort earlier, a missing `Include`, options on the command line of the running sshd. The scan uses `grep -s` | A `00-` file does not always win | must, core | ongoing: each run | script | nothing (check) | lab 24+26; full run 24+26 | `sshd_config.d` is empty there, so without `-s` the scan prints an error line (lab) | |
| N-019 | Look for other sources of keys and sudo rights: `authorized_keys2`, `AuthorizedKeysCommand`, `TrustedUserCAKeys`, `/etc/sudoers-rs` (26.04) | A second way in that nobody expects | rec, ext | ongoing: each run | script | nothing (check) | verified | no `sudoers-rs` (lab) | |
| 4.1 | Stop when the image has own firewall rules, `iptables-persistent`, `firewalld` or an active `nftables.service`. A missing tool is not "no rules". On a second run count only the rules that ufw did not make | On top of such rules ufw says "active" and does nothing until the reboot | must, core | once | script | nothing (check: `iptables-save`, `nft list ruleset`) | lab 24+26; false "0 rules" on minimal images found and fixed: lab 26 (D1); the count for a second run: lab 26 (T40-6) | same commands, `nft` is missing in the image, `deny_rules=0` (lab) | |
| 8.1 | TCP 443 is free: `ss -H -ltn 'sport = :443'` prints nothing | A taken port means that the server is not new: stop and name the program | must, core | once | script | nothing (check) | lab 24+26 | same (lab) | |
| 1.5 | A kernel metapackage is installed and nothing is on hold: any `linux-image-*` package without a version number, and `apt-mark showhold` prints nothing | Without it no new kernel ever arrives | must, core | once | script | nothing (check) | verified | `linux-image-cloud-amd64` in the official image (lab); `linux-image-amd64` elsewhere (v, 3p) | |
| 1.6 | The apt sources contain the security archive and never `-proposed` | Else no security updates, or untested ones | must, core | once | script | nothing (check) | verified | suite `<codename>-security`. The address is `mirror+file:`, and the real host stands only in `/etc/apt/mirrors/*.list`: read these files too (lab) | |
| 7.10 | No third-party apt source in the image, and the tool adds none | Automatic updates ignore such a source, so it gets old in silence | must, core | once | script | nothing (check) | verified | same (v) | |
| N-020 | Apt's trust switches are untouched | Signature checks must be on. Any output: stop and show the line | rec, ext | once | script | nothing (two read-only commands) | lab 24+26 | same settings (lab) | |
| N-021 | No packaged config file was changed: the conffile sums of `dpkg-query` through `md5sum -c` | Finds edits by the provider. An edited file can block a later security update | rec, ext | once | script | nothing (check) | lab 24+26 | same (lab) | |
| N-022 | At least 3 GB free on `/`, and the disk has its full size: `df -Pm / /boot`, `growpart --dry-run <disk> <number>` | The upgrade needs room. `NOCHANGE` with exit code 1 is the good answer | must, core | once | script | nothing (check) | lab 24+26 | same (lab) | |
| N-023 | Before a feature that needs a kernel module: `modinfo <module>` | Cloud kernels carry fewer drivers | rec, ext | once | script | nothing (check) | lab 24+26 | more important there (v). The cloud kernel of 13 has `tcp_bbr`, `nf_tables` and the other modules that this list needs (lab) | |
| 6.8 | IPv6: keep what the provider delivers. Never switch it off, not even when a test from outside fails | A switched-off IPv6 comes back half alive after a restart | must, core | once | script | nothing | verified; lab between a 24.04 and a 26.04 machine (C3) | same (o) | |
| N-024 | The network interface is `configured`: `networkctl list --no-legend` | `configuring` makes each boot wait two minutes. Report it, repair nothing | rec, ext | once | script | nothing (check) | lab 24+26 | same (o) | |
| N-025 | Is the server behind NAT? Compare the third field of `$SSH_CONNECTION` with the address that was dialled | The client link needs the dialled address. Never bind Xray to one address | rec, ext | once | script | nothing (check) | own | same (o) | |
| N-026 | The SSH session of the tool does not run through this server's own VPN | A restart of Xray would cut the step in the middle | must, core | ongoing: each run | script | nothing (check) | lab (ns) | same (o) | |
| N-027 | Name the provider from `/sys/class/dmi/id` and print its hint | Only for texts, never for decisions | rec, ext | once | script | text | verified | same (o) | |
| N-028 | Test the way to 443 from the laptop before Xray exists: "refused" means open, a timeout means that something is in front | The only early sign of a firewall at the provider. A message, not a reason to stop | must, core | once | script | nothing (TCP connect from the laptop) | lab 24+26; not at a provider | n/a | |
| N-029 | Say what will be replaced and that there is no undo. The person types the server's address | "No" must leave the server untouched | must, core | once | human | text | verified | n/a | |

### Step 2. Log in and open one shared connection

The first login can take four forms: root or a user with sudo, by key or by password. The tool runs `true` before the first real command, because a forced password change blocks every command, also with a key. After that the tool opens one shared connection and proves that sharing is on. Ubuntu 26.04 punishes many logins in a short time, and a `Host *` block in the wrong place can switch sharing off without a message (lab 26).

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| 1.1 | First login: root or a user with sudo, by key or by password. Find a forced password change with `true` before the first real command | A forced change blocks every command, also with a key | must, core | once | human, script | nothing (command `true`) | lab 24+26; full run 24+26 (key login as the image's user) | user `debian` in the official image (lab); `admin` on EC2, often `root` (v) | |
| N-030 | Open the shared connection first and prove it: `ssh -G <alias>` shows `controlpath`, `ssh -O check <alias>` finds the master. Few logins at a time. End with `ssh -O stop <alias>` | Many fresh logins cost time and can get the address blocked | must, core | ongoing: each run | script | nothing (commands) | lab 24+26 | n/a | |
| N-031 | A lock on the server while the tool works: `mkdir` under `/run`, with name and start time | Two runs at the same time. A reboot clears it | rec, ext | once | script | folder under `/run` | verified | same (o) | |
| N-032 | One state file: versions, dates, hashes, last finished step. No check may rely on it | For people and for the removal, never to skip a check | rec, ext | once | script | file `/root/<tool>-state`, 0600, no secrets | written in the full run 24+26 | same (o) | |

### Step 3. Wait for cloud-init, then switch it off

cloud-init is the one part of the server that can undo the setup by itself, as root, during a restart that nobody watches. The second lab round booted a finished 26.04 server with a new instance ID and new provider data, which is what a restore, a move or some panel actions cause. With the marker file `/etc/cloud/cloud-init.disabled` nothing changed. With the settings file `99-local.cfg` alone, root got a password again, the user `ubuntu` came back with full sudo, the provider's script ran as root, `50-cloud-init.conf` said `PasswordAuthentication yes`, and the apt sources and the network file were written again. Only the host keys and the host name were kept (lab 26, test B4). So the marker file is the must, and the settings file is a thin second layer for the day when somebody deletes the marker. The price is known: the panel's password reset, key injection and a new address after a move no longer arrive on the server.

The commands of this and the following steps are the ones that ran as root in the end-to-end run, one script per step, sent on stdin. `$ADMIN`, `$DEFUSER`, `$KEY1` and `$KEY2` were passed as variables behind `sudo -n env`; the two keys are public key lines in base64. The blocks show the content of each file. The tool itself should write files with the pattern in the section on writing files.

```sh
timeout 600 cloud-init status --wait --long </dev/null     # 0 or 2: go on. 1: show the errors. 124: stop here. 127: no cloud-init, skip the step
cat > /etc/cloud/cloud.cfg.d/99-local.cfg <<'EOC'
#cloud-config
ssh_pwauth: false
preserve_hostname: true
manage_etc_hosts: false
ssh_deletekeys: false
EOC
cloud-init schema -c /etc/cloud/cloud.cfg.d/99-local.cfg   # "Valid schema", exit 0
printf '%s\n' \
  'cloud-init has done its work and is switched off on purpose.' \
  'Delete this file to switch it on again at the next boot.' \
  > /etc/cloud/cloud-init.disabled
```

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| N-033 | Is cloud-init there? Then wait for the end of the first boot: `timeout 600 cloud-init status --wait --long` | A first boot that still runs changes the server under the tool. Without `timeout` the wait can last for ever | must where cloud-init is present, core | once | script | nothing (command) | full run 24+26 | 13: exit code 0 on four fresh machines (lab). 12: only exit codes 0 and 1 (v) | |
| 3.1 | cloud-init settings as a second layer: `ssh_pwauth: false`, `preserve_hostname: true`, `manage_etc_hosts: false`, `ssh_deletekeys: false`. First line `#cloud-config` | Only for the day when somebody deletes the marker file. Alone it kept just the host keys and the host name | rec, core | once | built-in | file `/etc/cloud/cloud.cfg.d/99-local.cfg` | lab 26, real boot (B4); full run 24+26 | same path and keys (lab) | |
| 5.13 | Switch cloud-init off with the marker file, directly after the first boot has ended. Do not disable its units by name | A new instance ID can bring back root's password, the default user and password login | must where cloud-init is present, core | once | built-in | file `/etc/cloud/cloud-init.disabled` | lab 24 (real boot, first lab round); lab 26 (real boot with a new instance ID, B4); full run 24+26 | same marker file, `status: disabled` after a restart (lab). The boot with a new instance ID was not repeated there | |
| 3.14 | Host keys: make new ones only when they are older than the server or shared, or when there is no cloud-init. Then `sshd -t && systemctl try-reload-or-restart ssh`, and pin the new key | Copied images share their host keys, and one server could then play another | rec, copied images only, core | once | script | nothing; new host keys when they are shared | verified | 12: delete an unused DSA key (v) | |

### Step 4. Admin user, sudo rule and keys

The rule of this step is that the admin works before root is closed. The name must be free as a user and as a group; on Ubuntu the name `admin` is already taken as a group. The password of the new user stays locked. The sudo rule is `NOPASSWD`, because the key is root either way and a sudo password that the tool stores next to the key adds little. On 26.04 `sudo` is sudo-rs; it accepts this rule and skips a broken file with an error text on every call (lab 26).

```sh
getent passwd "$ADMIN"; getent group "$ADMIN"             # both print nothing: the name is free
useradd --create-home --shell /bin/bash --user-group --groups sudo "$ADMIN"     # a second run gets exit 9: "already there"
chage -M 99999 "$ADMIN"
( umask 077; f=$(mktemp)
  printf '%s ALL=(ALL:ALL) NOPASSWD: ALL\n' "$ADMIN" > "$f"
  visudo -cf "$f" && install -o root -g root -m 0440 "$f" "/etc/sudoers.d/90-$ADMIN" && visudo -c
  rm -f "$f" )
( umask 077; d=/home/$ADMIN/.ssh
  install -d -m 0700 -o "$ADMIN" -g "$ADMIN" "$d" && f=$(mktemp "$d/.new.XXXXXX") &&
    printf '%s\n' "$(echo "$KEY1" | base64 -d)" "$(echo "$KEY2" | base64 -d)" > "$f"
  ssh-keygen -lf "$f" && chown "$ADMIN:$ADMIN" "$f" && chmod 0600 "$f" && mv -f "$f" "$d/authorized_keys" )
id "$ADMIN"; passwd -S "$ADMIN"                           # field 2 is L: no password
```

The gate runs on the admin's machine and uses a connection of its own:

```sh
ssh -F ~/.ssh/jerry/config -o ControlMaster=no -o ControlPath=none <admin>@<alias> 'sudo -n true'      # must return 0
```

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| 3.2 | `sudo` is there | The admin needs it. 26.04 has sudo-rs; both kinds accept the rule of 3.4 | must, core | once | script | nothing on cloud images; installs `sudo` where it is missing | lab 26; verified in all four images | classic sudo, in the official image (lab); missing on some ISO installs (v) | |
| 3.3 | An own admin user. First check that the name is free as a user and as a group. Ask for the name, suggest a neutral one | The image's user is known to everybody, and cloud-init resets that account | must, core | once | script | command: `useradd --create-home --shell /bin/bash --user-group --groups sudo <admin>` | full run 24+26 | same (lab); on 12 also `chmod 700` on the home folder (v) | |
| N-034 | Never `passwd -d`. The password stays locked: `passwd -S <admin>` shows `L` | An empty password lets everybody in on the console | must, core | once | script | nothing (rule and check) | verified; the check ran in the full run | same (lab) | |
| N-035 | The admin's password never expires: `chage -M 99999 <admin>` | A maximum age locks the tool out on that day, also with a key | must, core | once | script | command | full run 24+26 | same (lab) | |
| 3.4 | Sudo rule with `NOPASSWD: ALL`, checked with `visudo -cf` before it is moved into place. One plain line, no dot in the file name | A broken rule is a lockout from root; a file name with a dot is skipped | must, core | once | script | file `/etc/sudoers.d/90-<admin>`, 0440 | full run 24+26 | same (lab) | |
| 3.5 | The admin's keys: the main key, and the backup key if there is one | Access | must, core | once | script | file `~/.ssh/authorized_keys` (folder 0700, file 0600) | full run 24+26 | same (lab) | |
| 3.7a | Fresh login as the admin with `ControlPath=none` and `BatchMode=yes`, then `sudo -n true`. The gate before every step that closes a way in, and after every change to sshd, keys or firewall | Open sessions survive everything, so only a fresh login proves access | must, core | ongoing: each run | script | nothing (command) | full run 24+26; lab 24+26 (B2, B3) | same (lab) | |

### Step 5. Close SSH under a rollback timer

This is the first of the two steps that can lock the admin out, so it runs under a rollback that lives on the server. A tool cannot repair a lockout over the connection that it has lost, which is the whole reason for the timer. The second lab round settled its form on both releases. A timer made with `systemd-run --on-boot=<uptime plus 300>s` and a script file fired exactly once, also after `systemctl daemon-reload`, after `daemon-reexec` and after a change of the clock. A timer on a calendar time follows the clock, so it came late or at once, and with a time in the past it returned 0 and never fired. A countdown from "now" had not fired long after its time (lab 24+26, test B1). The deadline of 300 seconds must be much longer than the step itself.

Three findings of the same lab round changed the commands. First, `sshd -t` accepts a wrong name in `AllowUsers`, so the tool compares `allowusers` and `port` in the output of `sshd -T` with the wanted values before the reload. Second, on 24.04 a `restart` with a broken file closed SSH for good, the socket included, and only the rollback opened it again; the tool therefore never uses `restart` and always `systemctl try-reload-or-restart ssh`. Third, open sessions survived every broken state, so only a fresh login is a proof (lab 24+26, test B2). The lab also found that a shorter `LoginGraceTime` cut off slow logins, so that line stays as shipped.

First the tool checks that nothing beats its drop-in:

```sh
cd /etc/ssh
grep -sHniE '^[[:space:]]*(match|allowusers|denyusers|allowgroups|denygroups)\b' sshd_config sshd_config.d/*.conf | grep -v '00-hardening.conf'  # nothing
sed -n '1,/^[[:space:]]*Include/p' sshd_config | grep -vE '^[[:space:]]*(#|$|Include)'                                                       # nothing
grep -qE '^[[:space:]]*Include[[:space:]]+/etc/ssh/sshd_config\.d/\*\.conf' sshd_config || echo 'NO INCLUDE LINE'
grep -HE '^SSHD_OPTS=.+' /etc/default/ssh | grep -vE '=("")?$'                                                                               # nothing
```

The first line needs `-s`. Debian 13 ships the folder `sshd_config.d` empty, and without `-s` the scan prints an error line there. The Ubuntu standard images ship one file in it, so there the error shows only when that file is gone (lab 13, T33-1; lab 26, T38-10). The last line ends with exit status 1 when it found nothing. That is the good case: the output counts, not the status.

Then it arms the rollback. This undo script brought SSH back in every broken state of the lab: a wrong `AllowUsers`, a busy port, and a broken file followed by a restart (lab 24+26, test B2). On Debian 13 it fired for real five times and gave the login back each time. sshd has no socket unit there, so the script takes its `else` branch, and `sshd -t` does not see a port that is taken, so the rollback matters more than on Ubuntu (lab 13, T33-5; note 34, T4.3).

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
systemctl is-active $N.timer || exit 1      # prints: active. Not armed: the block ends here and nothing is changed
```

The piece `|| exit 1` makes the block stop when the timer is not armed. In one test of the firewall step an old rollback unit of the same name was still at work, `systemd-run` failed, and the plain line would only have printed a word while the block went on with no timer. With the piece the block ended with 1 after 14 seconds and changed nothing (lab 26, T38-12 and T38-19). It ran in steps 5 and 7 of the full run on 26.04. On 24.04 and Debian 13 the blocks ran with the plain line.

The drop-in `/etc/ssh/sshd_config.d/00-hardening.conf` (root:root, 0644) has these lines and no others. It leaves `MaxAuthTries`, `LoginGraceTime`, `LogLevel` and the banner as the distribution ships them, because changing them brings no gain and a stranger can measure some of them from outside.

```
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
AuthenticationMethods publickey
PermitEmptyPasswords no
AllowUsers <admin>
X11Forwarding no
AllowAgentForwarding no
AllowTcpForwarding no
AllowStreamLocalForwarding no
PermitTunnel no
GatewayPorts no
PermitUserEnvironment no
ClientAliveInterval 300
ClientAliveCountMax 2
PerSourceMaxStartups 5
PerSourceNetBlockSize 32:64
```

```sh
mkdir -p /run/sshd; sshd -t                               # exit 0
sshd -T | grep -E '^(allowusers|port) '                   # must be exactly "allowusers <admin>" and "port 22"
for u in <admin> root; do sshd -T -C user=$u,host=x,addr=192.0.2.1 | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|authenticationmethods|allowusers) '; done
systemctl try-reload-or-restart ssh                       # exit 0; never "restart"
```

The proof comes from the admin's machine. A refused login counts only with the text `Permission denied (publickey).`, because exit code 255 alone can also mean a dead network. On 26.04 the tool leaves a pause between the refused logins (row 3.19).

```sh
ssh -F ~/.ssh/jerry/config -o ControlPath=none <admin>@<alias> true              # gate: 0
ssh -F ~/.ssh/jerry/config -o ControlPath=none root@<alias> true                 # 255 with the text above
ssh -F ~/.ssh/jerry/config -o ControlPath=none <default-user>@<alias> true       # 255 with the text above
ssh -F ~/.ssh/jerry/config -o ControlPath=none -o PubkeyAuthentication=no -o PreferredAuthentications=password,keyboard-interactive <admin>@<alias> true   # 255 with the text above
ssh -F ~/.ssh/jerry/config -o ControlPath=none <admin>@<alias> true              # gate: 0
```

Only then the rollback is cancelled, root is locked and the image's user goes:

```sh
systemctl stop <tool>-rollback.timer                      # exit 5: it has fired. Exit 0 proves nothing: it was also seen six seconds after a rollback had fired
test ! -e /run/<tool>-rollback.fired && echo cancelled    # only the mark file decides. If it is there, the rollback has fired and the run has failed
rm -f /root/<tool>-rollback.sh; rm -rf /root/<tool>-sshd.old
passwd -l root; passwd -S root                            # field 2 is L
rm -f /root/.ssh/authorized_keys                          # on cloud images it holds a line that only prints "log in as the user ubuntu"
pkill -KILL -u "$DEFUSER"; userdel -r "$DEFUSER"          # also good: pkill 1 (the user has no process) and 2 (the user is gone), userdel 6 (the user is gone)
rm -f /etc/sudoers.d/90-cloud-init-users && visudo -c
systemctl reset-failed "user@<uid>.service"               # the session unit of the removed user stays "failed" until the next restart. Exit 1: it never failed, good too
```

On a second run the number of the removed user is no longer known, so the tool skips the `reset-failed` line. These exit codes were seen on all three releases (lab 13, T33-4, T33-7 and T33-8; lab 24, T37-6 and T39-4; lab 26, T38-11 and T40-4).

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| 3.8 | Arm a rollback with a fixed point in time before the change: a script file and `systemd-run --on-boot=`. Then `systemctl is-active <tool>-rollback.timer \|\| exit 1`. Cancel only after a fresh login. Only the mark file says whether it has fired, and one that has fired is a failed run | The tool cannot repair a lockout over the connection that it lost | must for this step and for the firewall, core | once | script | file `/root/<tool>-rollback.sh`, a transient timer, the mark file `/run/<tool>-rollback.fired` | lab 24+26 (B1, B2); fired for real on both (B3); full run 24+26; lab 13: fired for real in step 5 and in step 7 (notes 33 and 34); the piece `\|\| exit 1`: lab 26 only (T38-12, T38-19, T40-8) | same (lab); on 12 only with a script file (v, t) | |
| 3.9 | sshd locks in a drop-in: keys only, no root login, no keyboard-interactive, `AllowUsers <admin>`, no forwarding. A drop-in, never the whole file, never a `99-` name | Ends password guessing, the one attack that happens every day | must, core | once | built-in | file `/etc/ssh/sshd_config.d/00-hardening.conf` | full run 24+26; without the `LogLevel` line: lab 26 (X3) | same, every keyword is known (lab) | |
| N-036 | `PerSourceMaxStartups 5` and `PerSourceNetBlockSize 32:64` | Without it one address can keep everybody out of SSH | opt, core (written by default) | once | built-in | two lines in `00-hardening.conf` | lab (ns, IPv4); written in the full run; with the real service: not reached (C7) | same; the lines are accepted, their effect was not tested (lab) | |
| 3.11 | `mkdir -p /run/sshd`, `sshd -t`, compare `allowusers` and `port` of `sshd -T` with the wanted values, then `systemctl try-reload-or-restart ssh`. Never `restart`. `sshd -t` once more at the end of every run | `sshd -t` accepts a wrong `AllowUsers`; a restart with a broken file closed SSH for good on 24.04 | must, core | ongoing: each run | script | nothing (commands) | lab 24+26 (B2); the reload command: lab 26 (X3) | same, unit `ssh` (lab). There `sshd -t` does not see a port that is taken | |
| 3.12 | Refused logins, tested from outside: root, the image's user and a password are refused with the text `Permission denied (publickey).` | Exit code 255 alone proves nothing | must, core | once | script | nothing (commands) | full run 24+26 | same (lab); no penalties on 12 (v) | |
| N-037 | No `ListenAddress` with a specific address | sshd starts before the address exists, ends, and is never started again | must, Debian only, core | once | script | nothing (check) | lab (sshd of both Ubuntu releases); lab 13 (note 34, T4.4) | Debian only: sshd ended and stayed dead (lab) | |
| N-038 | Before root is locked: `Environment=SYSTEMD_SULOGIN_FORCE=1` for `emergency.service` and `rescue.service` | On Debian a locked root means no emergency shell. No effect on Ubuntu, so write it everywhere | must, needed on Debian, core | once | built-in | two files `/etc/systemd/system/<unit>.service.d/90-local.conf` | the files on finished servers: lab 24+26 (X1); at their place in the order: lab 24 (T39-8), lab 26 (T40-8); need and effect on Debian: lab 13 (T33-3, T33-12; note 34, T6.2) | needed there: no shell without them, a root shell with them, on the serial console (lab) | |
| 3.17 | Lock root's password and remove root's keys, only after a fresh login as the admin | One way to root instead of two | rec, core | once | script | commands: `passwd -l root`, delete `/root/.ssh/authorized_keys` | full run 24+26; it lasts over a new instance ID only with 5.13: lab 26 (B4) | after the two sulogin files (lab) | |
| 3.18 | Remove the image's default user and its sudo rule. Read the name from `/etc/sudoers.d/90-cloud-init-users`. Not when cloud-init made the admin itself, and not on Google Cloud while the key is in its metadata | A known account with full sudo | rec, core | once | script | commands: `pkill -KILL -u`, `userdel -r`, delete the sudoers file, `systemctl reset-failed user@<uid>.service` | full run 24+26 | user `debian`, same file (lab); `admin` on EC2 (v) | |
| 3.7b | A console password for the admin, and one login on the provider's console. Only after 3.9 is active | A way back for people who want to keep the server. Default: none | opt, ext | once | human | value: a random password of 20 or more characters, shown once, and a random word in `~/console-word` as the proof | lab 26, serial console only (D10, B5); the graphical console was dead in the lab | same (o) | |
| N-039 | sshd that comes back by itself after exit code 255 | Only Debian's sshd runs without a socket | opt, Debian only, ext | once | built-in | drop-in for `ssh.service` | lab (sshd of both Ubuntu releases); lab 13 (note 34, T4.4) | Debian only (lab) | |

### Step 6. A small package run before the firewall

This step is short on purpose. The firewall needs `ufw`, which minimal images and Debian do not have, and apt itself must be made safe before it loads anything else. One small file comes even before that, because it protects every long step that follows: it keeps needrestart away from the tool's own units. An apt from before November 2026 could be made to install a false package as root by somebody on the network path between the server and its mirror ([CVE-2026-109518](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/109xxx/CVE-2026-109518.json)). Ubuntu's advice for the one run that still uses the old apt is the option `-o Acquire::Retries=0` ([Ubuntu](https://ubuntu.com/blog/apt-vulnerability-fixes-available)), so the tool refreshes the lists with it and upgrades `apt` first and alone. Without `--error-on=any` a failed download of the lists can end with exit code 0. In the full run the install brought 20 packages on 24.04 and 19 on 26.04, about 60 MB, and no new listener (lab 24+26, test D2).

```sh
mkdir -p /etc/needrestart/conf.d                          # a minimal image has no such folder before the package is there
echo '$nrconf{override_rc}{qr(^<tool>-)} = 0;' > /etc/needrestart/conf.d/50-<tool>.conf      # root:root 0644
perl -c /etc/needrestart/conf.d/50-<tool>.conf            # must say: syntax OK
systemctl stop apt-daily.timer apt-daily-upgrade.timer    # started again in step 13, also when the run breaks off
DPKG_FORCE=confdef,confold DEBIAN_FRONTEND=noninteractive dpkg --configure -a </dev/null
dpkg --audit                                              # must print nothing. If it names packages: the reinstall below, after the update line
n=0; until apt-get --error-on=any -o Acquire::Retries=0 update </dev/null; do n=$((n+1)); [ $n -ge 20 ] && exit 1; sleep 15; done
env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o Acquire::Retries=0 -o DPkg::Lock::Timeout=600 --only-upgrade install apt </dev/null
ss -Hltnup | awk '!/"systemd-timesyn/{print $1, $5}' | sort -u > /run/listen.before
env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o DPkg::Lock::Timeout=600 --no-install-recommends install ufw unzip needrestart </dev/null
ss -Hltnup | awk '!/"systemd-timesyn/{print $1, $5}' | sort -u > /run/listen.after
comm -13 /run/listen.before /run/listen.after             # nothing = no new listener
rm -f /run/listen.before /run/listen.after
```

**The needrestart file.** Row N-067 runs long steps as a unit of their own, and steps 6 and 9 set `NEEDRESTART_MODE=a`. On Debian 13 the two do not fit together. When an upgrade replaces `libc6`, needrestart restarts every service that uses the old library, and the tool's own unit is one of them. The job is stopped, started again and runs twice, and afterwards the unit shows `Result=success`, exit status 0 and `NRestarts=0`, all from the second run. dpkg had finished each time, so no package was harmed (lab 13, T33-9; note 34, T6.1). Ubuntu's needrestart package carries a patch of its own that never restarts the unit that called it, so on 24.04 and 26.04 the job ran once without any file. But every other unit of the tool that was running at that moment was restarted there (lab 24, T37-5; lab 26, T38-4 to T38-6 and T38-13). The one line of the file tells needrestart never to restart a unit whose name begins with the tool's prefix. It is needed on Debian 13 and is a cheap reserve on Ubuntu.

- On Debian 13 the same file holds a second line, `$nrconf{restart} = 'a';`, because Debian's package only lists the services and restarts none. On Ubuntu that line brings nothing: `a` is the default there, and the line switches off what Ubuntu calls its "Ubuntu mode". One look on 26.04 showed no harm from it, and nothing more was tested.
- `mkdir -p` comes first, because a minimal Ubuntu image has no such folder before the package is installed. The package that comes later asks nothing and keeps the file (lab 24, lab 26).
- `perl -c` comes after the writing. A typing mistake in this file switches needrestart off while apt still ends with 0: it printed `Error parsing /etc/needrestart/needrestart.conf` as its last lines and restarted nothing. `perl -c` finds the mistake with exit code 255 (lab 24, T37-5).
- A second cure also worked on all three releases: `NEEDRESTART_MODE=l` in place of `a` for a command that runs inside such a unit. Then nothing is restarted, and the restart of step 11 picks everything up. The file line is the better default, because it also covers a daily update that happens to run while the tool works.
- A command over a plain SSH session is not harmed by `NEEDRESTART_MODE=a`: a login session is never restarted, and Xray and the firewall were left alone (lab 26, T38-13). The daily update did not restart itself in any test night.

**The repair of dpkg.** `dpkg --configure -a` heals a package run that was cut off while a package was being configured. When dpkg was cut off while it unpacked a package, the line ended with 0 and healed nothing. So did `apt-get check`, the full upgrade of step 9 and `apt-get -y -f install`, and the server looked healthy in every usual sign. `dpkg --audit` was the only check that saw the damage, and a reinstall was the only cure (lab 24, T37-7: one case, the kernel headers package, cut off by a restart). The reinstall needs fresh package lists where the package file is no longer in apt's store, so it comes after the `update` line.

```sh
p=$(dpkg-query -W -f '${db:Status-Eflag} ${Package}\n' | awk '$1=="reinstreq"{print $2}')      # the names that dpkg --audit complains about
[ -n "$p" ] && DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=l apt-get -y -o DPkg::Lock::Timeout=600 --reinstall install $p </dev/null
dpkg --audit                                              # prints nothing now
```

**The listener check.** The first version of this step compared two whole `ss -Hltnu` lists with `diff`. On 24.04 that printed lines although nothing new listened: `systemd-timesyncd` holds a UDP socket on a random port while it waits for an answer, and `ss` changes the width of its columns when a longer line goes away. A tool that takes any output as "new listener" stops a healthy run there. The form above compares protocol and address only, looks only for new lines, and leaves that one service out. It was quiet in step 6 of the full run, named a TCP and a UDP port that were opened by hand, and said nothing when they went away (lab 24, T39-1 and T39-8). It was not run on 26.04 or Debian 13, where the first form gave no false alarm in the full runs.

`unzip` is only needed when the tool unpacks Xray with it. On 26.04 `python3 -I -m zipfile -e <zip> <folder>` unpacked the same file without any extra package (lab 26, test E1). The lab machines also used a proxy, a lab certificate and `https://` addresses in the apt sources. These three changes existed only because of the lab's network. They are not steps for a real server, and they prove nothing about row N-045.

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| N-040 | Name lookup works before the first apt run: `getent ahosts <archive host>`, three tries | Stop with a clear message. Never repair `/etc/resolv.conf` | must, core | once | script | nothing (check) | lab 24+26 | the official image: lookup works (lab); some templates end up without DNS (v) | |
| N-041 | Wait for both apt locks: `/var/lib/dpkg/lock-frontend` and `/var/lib/apt/lists/lock`. Stop the two apt timers while the setup works, and start them again, also when the run breaks off | The daily job must not collide with the setup; apt's own timeout does not cover the second lock | must, core | ongoing: each run | script | nothing (`lslocks`; `systemctl stop apt-daily.timer apt-daily-upgrade.timer`) | the timers: full run 24+26; the look at the locks: lab 13 (T33-4) and lab 24 (T39-8), not run on 26.04 | same (lab) | |
| N-042 | Repair an interrupted package run before anything else is installed: `dpkg --configure -a` with `DPKG_FORCE=confdef,confold`. Then read `dpkg --audit`, and reinstall what it names | On a healthy system it does nothing. It heals a run that was cut off while it configured. After a cut during unpacking it returned 0 and healed nothing | must, core | ongoing: each run | script | command | lab 24+26 on the finished servers (X1); at its place in the order: lab 13 (T33-4), lab 24 (T39-8), lab 26 (T40-8); the audit and the reinstall: lab 24, one case (T37-7) | same (lab); the audit and the reinstall were not run there | |
| N-043 | Refresh the lists with `apt-get --error-on=any update`, repeated until it returns 0 | Without it a failed download can end with exit code 0 | must, core | ongoing: each run | script | nothing (option) | full run 24+26; seen at work: a real broken connection was healed at the third try (lab 26, T40-4) | works on both (v); ran on 13 (lab) | |
| N-044 | Upgrade `apt` itself first and alone, with `-o Acquire::Retries=0` | An image from before November 2026 can be tricked into a false package | must, core | once | script | command | full run 24+26 (on current images); verified | same: an image of November went from apt 3.0.3 to 3.0.4 in this step (lab); fixed in apt 3.0.4 and 2.6.2 (v) | |
| N-045 | An option that is off: HTTPS instead of HTTP for Ubuntu's own package servers | It would have closed the apt hole on the network path. Price: with a wrong clock all updates stop in silence | opt, ext | once | script | a change to `ubuntu.sources`, only if the author wants the option | verified; the test with a wrong clock gave no result (note 32). The lab's own `https://` lines are no proof | the official image has it already (lab) | |
| 2.2 | Find out what is missing with `command -v`, then one `apt-get install --no-install-recommends`: `ufw`, `needrestart`, and `unzip` only if Xray is unpacked with it | Minimal images lack many tools. No comfort tools | must, core | once | script | installs only what is missing | full run 24+26 | the official image lacks `ufw`, `unzip` and `needrestart`; `curl` and `sudo` are there (lab) | |
| 4.3 | ufw is there | The firewall of step 7. It brings `iptables` along | must, core | once | built-in | installs `ufw` (minimal images, Debian) | full run 24+26 | not in the image; ufw 0.36.2 comes from the archive (lab) | |
| 2.9 | needrestart restarts services after library updates, but never the tool's own units | A fixed library does nothing until the service is restarted. A restarted unit of the tool runs its job twice | rec, core | once | built-in | installs `needrestart` (minimal images, Debian); file `/etc/needrestart/conf.d/50-<tool>.conf` with one line, written before the first long step and tested with `perl -c` | lab 24+26; installed in the full run; the file: lab 13 (T33-9, T33-14), lab 24 (T37-5, T39-2, T39-7), lab 26 (T38-5, T40-3) | needed there, with a second line in the same file: `$nrconf{restart} = 'a';`. Debian's package only lists the services (lab) | |
| N-046 | Compare the listening ports before and after each package step: protocol and address only, new lines only, without `systemd-timesyncd`. Anything new stops the run | Packages start their services at once | rec, ext | ongoing: each run | script | nothing (check) | this form: lab 24 (T39-1, T39-8). The first form, a `diff` of two `ss -Hltnu` lists: full run 24+26, with false alarms on 24.04 | more useful there: `cron` brought a mail server (v). This form was not run there | |

### Step 7. Firewall on, again under the rollback

The firewall is the second step that can lock the admin out. The second lab round showed how little the usual signs are worth. `ufw status` said `active` in 11 of the 13 broken states in which it was read, whether the server was open, closed or cut off. `ufw --force enable` printed "Firewall is active" and returned 0 while a rule file could not be loaded. A firewall that was switched on without the SSH rule did not cut the session that switched it on; on 24.04 that session lived, and a second idle session froze for 177 seconds until the rollback fired (lab 24+26, tests B3 and C1). So the proof is a fresh login plus a check that reads the kernel's own rules.

The same tests gave three hard rules. The tool never calls `ufw reload`, `ufw disable` followed by `enable`, or `systemctl restart ufw` as a repair, because after an emptied rule set each of them closed SSH and cut the server off from the internet. It never edits `before.rules` or `before6.rules`, because a file that cannot be loaded leaves the server half dead after the next restart: ports 22 and 443 answer, the server's own connections are dead, and `ufw status` still says active (lab 24, test C2). And after a rollback of this step has fired, the server has no firewall at all while `systemctl is-active ufw` still says `active`, so the tool must stop and say that the firewall is off (lab 24+26, test B3).

A fourth rule came from the later lab rounds, and it changed the order of the block. `ufw default …` on a firewall that is switched on stops and starts the whole firewall, so it is a hidden `ufw reload`. The first version of this step wrote the `ufw` rules first and armed the rollback after them. On a first run that is harmless, because ufw is still off. On a later run with emptied kernel rules, which is the damaged state that a second run is meant to repair, the first `ufw` line shut SSH, and no rollback was armed yet.

| Release | The old block sent as one script | Only its first line, as an SSH call of its own |
|---|---|---|
| Debian 13 | SSH shut for six minutes. The timer was armed 70 s after the start, when the server was shut already | SSH shut, no timer at all |
| Ubuntu 24.04 | SSH shut. The timer was armed 74 s after that | SSH shut, no timer at all |
| Ubuntu 26.04 | SSH shut. The timer was armed 85 s after that | SSH shut, no timer at all |

In the left column the late timer opened the server again after its five minutes, and then the server had no firewall. In the right column nothing opens it. Only the provider's panel is left: its console, or a restart, which should load the good rule files again (an inference, not tested). The old block also ended with exit status 0 while SSH was shut (lab 26, T38-21), and it passed on a healthy server (lab 26, T38-18), so the fault shows only when the kernel's rules were emptied or damaged before (lab 13, T33-10; lab 24, T37-1; lab 26, T38-1 and T38-2). So the rollback is armed first, the block ends when it is not armed, `flush-all` comes next, and the rules come after it.

```sh
N=<tool>-rollback
( umask 077; cat > /root/$N.sh ) <<'END'
#!/bin/sh
touch /run/<tool>-rollback.fired
/usr/lib/ufw/ufw-init flush-all
ufw disable
/usr/lib/ufw/ufw-init flush-all
END
systemctl stop $N.timer 2>/dev/null; systemctl reset-failed $N.service 2>/dev/null; rm -f /run/$N.fired
systemd-run --unit=$N --timer-property=AccuracySec=1s --on-boot=$(( $(cut -d. -f1 /proc/uptime) + 300 ))s /bin/sh /root/$N.sh
systemctl is-active $N.timer || exit 1                    # prints: active. Not armed: the block ends here and no rule is touched
/usr/lib/ufw/ufw-init flush-all                           # opens everything for some seconds, open sessions go on
ufw default deny incoming; ufw default allow outgoing
ufw allow <ssh-port>/tcp comment 'ssh'; ufw allow 443/tcp comment 'https'
ufw reject out 25/tcp
ufw logging off
ufw --force enable                                        # its exit status proves nothing: run the check below
```

This block ran in four states on each of the three releases: a first run, emptied rules, ufw off after a rollback that had fired for real, and a healthy server. Each time a fresh login worked at once, the check printed `OK`, and the timer was called off. The rule text was the same in both address families; on Debian 13 it was compared in two of the four states (lab 13, T33-10 and T33-14; lab 24, T37-2, T39-5 and T39-8; lab 26, T38-3, T38-22, T40-5 and T40-8).

- **Send the block as one script on stdin**, as the section "How one remote command runs" shows it. That is how it was tested, also with plain `sh` (lab 26, T38-16). It was not tested with one SSH call per line.
- **The price.** While the block runs again on a finished server, the server has no firewall twice, for some seconds each time: 12 to 45 emulated seconds, and far less on a real server (an estimate, not measured). It listens on 22 and 443 only, so this costs little. In the middle of the block a new login can also time out once. The tool makes its fresh login after the block has ended.
- **Time.** On a running firewall the block is slower than on a first run, because each `ufw default` line stops and starts the firewall: 83 to 172 emulated seconds against 25 to 89. The 300 seconds of the rollback now also cover the `ufw` lines. Twice, on an overloaded lab machine, the block needed more than 260 seconds, and in one of these runs the rollback fired before it was called off (lab 24, T37-2).
- **Only the mark file decides**, as in step 5. In that run `systemctl stop <tool>-rollback.timer` ended with 0, six seconds after the rollback had fired. If the mark file is there, the firewall is off. The tool stops and says so (row L2-1), and a new run of this step heals it: the block passed in exactly that state on all three releases.
- `flush-all` removes every iptables rule on the server. Row 4.1 has already stopped the tool if the image had rules of its own.
- With this order step 7 is also the repair for emptied rules. Only damage in ufw's own files still needs the longer repair block of step S.

A rollback script with `ufw disable` and one `flush-all` fired for real on 24.04 and opened port 22 again. It had to wait, because ufw commands take turns through a lock file (lab 24, test C1). The form above, with `flush-all` first, has since fired for real too. On Debian 13 a fresh login worked two seconds after its script had ended. Afterwards there was no firewall, and the step could be run again at once (lab 13, T33-6). A rollback with `ufw disable` alone fired on both Ubuntu releases and brought the logins back (lab 24+26, test B3). On Debian 12 the path is `/lib/ufw/ufw-init`.

After a fresh login from the admin's machine has returned 0, the tool runs the firewall check. This script joins the checks of the earlier research, each of which was blind in four broken states. It saw every broken state in which it was run (lab 24+26, test C1). On Debian 13, with ufw 0.36.2 on the nf_tables backend, it ran unchanged and named nine damaged states (lab 13, note 34, T3.1 to T3.3). It is read-only, needs root and is sent on stdin with `ssh <alias> 'sudo -n sh -s' < fwcheck.sh`.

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

The script does not look at outgoing rules. The rule against port 25 is checked with `iptables -S ufw-user-output | grep -- '--dport 25 '` and the same line for `ip6tables` and `ufw6-user-output`, not with a connection test (lab 26, test C5). Only when the check prints `OK` does the tool cancel the rollback, with the same two lines as in step 5. If the tool stores a hash of the rule text (row N-047), it takes the text from `iptables -S` and `ip6tables -S`. The text of `iptables-save` differs before and after a restart on the same healthy server, because `flush-all` leaves empty tables behind until the next restart (lab 24, lab 26).

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| 4.2 | One firewall manager only: ufw. Never start `nftables.service` next to it | Starting it empties the tables of ufw | must, core | once | human | nothing | lab 24 | same; `nftables.service` is off (v) | |
| 4.5 | `IPV6=yes` in `/etc/default/ufw` | With `no` ufw drops all IPv6 without a message | must, core | once | built-in | nothing (check) | lab 24+26 | same (lab) | |
| 4.4 | Deny incoming, allow outgoing, no forwarding | The base of the firewall. Plain defaults look like any cloud server | must, core | once | built-in | commands: `ufw default deny incoming`, `ufw default allow outgoing` | full run 24+26 | same (lab) | |
| 4.6 | Allow SSH by its port number, before the firewall is on. Not the profile `OpenSSH`, not `insert 1` | Without the rule fresh logins time out | must, core | once | built-in | command: `ufw allow <ssh-port>/tcp` | full run 24+26; the missing rule: lab 24+26 (B3), lab 13 (T33-6) | same (lab) | |
| 4.7 | Allow 443/tcp, on IPv4 and IPv6 | The VPN. The rule for IPv6 is added by itself | must, core | once | built-in | command: `ufw allow 443/tcp` | full run 24+26; IPv6 between two machines: lab (C3) | same (lab) | |
| 4.11 | Keep ufw's ICMP and ICMPv6 rules. Never edit `before.rules` or `before6.rules` | A file that cannot be loaded leaves the server half dead after the next restart | must, core | once | built-in | nothing | lab 24 (C2) | same (v) | |
| 4.21 | Close outgoing port 25 with `reject`. Leave 465 and 587 open | Spam is a named reason for a lock at almost every provider | rec, ext | once | built-in | command: `ufw reject out 25/tcp` | full run 24+26; it survives reload and restart: lab 26 (C5) | same (lab) | |
| 4.10 | ufw writes no log | The shipped level wrote 9 to 17 lines with addresses of visited sites or of the decoy after an imitated hard reset. Nobody reads it | rec, ext | once | built-in | command: `ufw logging off` | lab 24 with real clients (L1); the command on both finished servers (X1), and at its place in the order: lab 13, 24, 26 | journal only (v); the command ran (lab) | |
| 4.8 | Switch the firewall on in this order: arm the rollback, stop if it is not armed, `ufw-init flush-all`, the rules, `ufw --force enable`. Then a fresh login, then the kernel check, then cancel | The session that survives proves nothing, and the exit status of `ufw --force enable` neither. With the rules first, a later run on emptied rules shut SSH before any rollback was armed | must, core | once | script | the block of this step, sent as one script on stdin | this order: lab 13, lab 24 and lab 26, in four states each and in the full runs (T33-10, T33-14, T37-2, T39-8, T38-3, T40-8). The old order (rules, timer, enable): full run 24+26 and lab 24+26 (B3, C1); its lockout on emptied rules: lab 13, 24, 26 | same (lab) | |
| N-047 | Firewall check from the kernel, IPv4 and IPv6: policy `DROP`, ufw's six jumps in their order, the number of rules in `ufw-before-input`, the open ports now and at the next boot, rule files that can be loaded | `ufw status` said `active` in 11 of 13 broken states | must, core | ongoing: each run | script | nothing (read-only script on stdin). Optional: one hash of the rule text of this server, taken from `iptables -S` and `ip6tables -S` and stored after the setup | lab 24+26 (C1); lab 13 (note 34, T3.1 to T3.3) | same, the script runs unchanged (lab) | |
| N-048 | Never call `ufw reload`, `ufw disable` plus `enable`, or `systemctl restart ufw` as a repair. `ufw default …` on a running firewall is a hidden `ufw reload`: only after `flush-all` | After an emptied rule set each of them closed SSH and the server's own connections | must, core | ongoing: each run | script | nothing | lab 24 (C1); `ufw reload` also on 26; `ufw default` on emptied rules: lab 13 (T33-10), lab 24 (T37-1), lab 26 (T38-1, T38-2) | same (lab) | |
| L2-1 | After a rollback of the firewall step has fired: stop, and say that the firewall is off | The server then has no firewall, and `systemctl is-active ufw` still says `active`. A new run of step 7 heals it | must, core | ongoing: each run | script | text | lab 24+26, fired for real (B3); lab 13 (T33-6); the new run of step 7 in that state: lab 13, 24, 26 | same (lab) | |
| N-049 | Drop TCP packets with IP options until the first restart | Covers the kernel hole of October 2026 until the new kernel runs. Never in `before.rules` | opt, images older than mid-November 2026, ext | once | script | a temporary nftables table | lab 26 (C5): it works and is gone after the restart | same (o) | |
| N-050 | LLMNR and mDNS off, where `systemd-resolved` runs: `LLMNR=no`, `MulticastDNS=no` | Debian builds it on, and port 5355 is then open. No effect on Ubuntu, so write it everywhere | rec, needed on Debian only, ext | once | built-in | file `/etc/systemd/resolved.conf.d/90-local.conf`, then `systemctl restart systemd-resolved` | the file on both finished servers: lab 24+26 (X1), and at its place in the order (T39-8, T40-8); need and effect: lab 13 (T33-1, T33-4) | needed on 13: port 5355 is open to everybody as shipped, TCP and UDP, and closed after the file (lab). On as shipped in 12 too (v) | |

### Step 8. The files that the upgrade and the restart need

The files come first and the long upgrade second, because the first kernel update is the moment when a small server can break. On a 26.04 standard image a boot image that was cut off killed the server for good: the kernel could not unpack it, every reset repeated the failure, and the boot menu could not be reached (lab 26, test A2a; the same on 24.04, note 35). An idle 26.04 server wrote a whole image with 1024 MB and with 512 MB of memory, but with 100 MB more in use the 512 MB machine froze for 40 minutes (lab 26, test A1). The third lab round then ran the two cures on that machine (lab 26, note 35):

| 26.04 with 512 MB and 100 MB more in use | Boot image | The whole daily update |
|---|---|---|
| no cure | none | the machine froze |
| the swap file | whole | finished, exit 0 |
| the dracut line | whole | stuck in the next program, `apt-check`, for more than 13 minutes |
| both | whole | finished, exit 0 |

So the swap file is the cure, and it is enough alone. The dracut line cuts the peak of the compressor from 158 MB to 17 MB, but other programs of the update need memory too. The fault itself, a cut-off image that is reported as a success, is described in an Ubuntu bug report ([Launchpad bug 2157789](https://lists.ubuntu.com/archives/foundations-bugs/2026-July/550157.html)) and was now seen on a booted server: without a cure and with 200 MB more in use the kernel killed the updater and then `zstd`, `dracut` still reported success, the new boot image had 0 bytes, and the restart flag was set. It was not silent in that run: the unit failed, `dpkg --audit` named the kernel, and the check of step 10 found the image. More often the small server simply froze.

The other two releases need the swap file for the same reason, and no line like the dracut one. 24.04 builds its image with next to no memory, but with 512 MB, 200 MB more in use and no swap the machine froze after the image was written; with swap it finished (lab 24, note 35). Debian 13 passed a kernel update with 512 MB, one processor and no swap, with 233 MB to spare (lab 13, note 34, T2.5). That was a single run, so the one rule stays for all releases: the swap file is written before the first upgrade, and the dracut line on every 26.04, because both cost nothing. A minimal image still starts with a cut-off image, because it can boot without one (lab 26, test D3).

The second group of files keeps the updates alive. After an interrupted dpkg run the daily update says "success" and does nothing, on both Ubuntu releases and on Debian 13, and one drop-in cures it with the real units (lab 24+26, test B6; lab 13, T33-15). The drop-in does not heal a package that was cut off while it was unpacked. Step 6 says how to find and cure that case. The two time limits for the daily units were written in the full run and pass the strict unit test, but their effect was not proven with the real units. The automatic reboot is not switched on here. Its three lines are added in step 13.

A third finding is new. A disk that answered later than 90 seconds left a finished server in emergency mode, without SSH, for ever, on both Ubuntu releases. One drop-in makes emergency mode restart the server after 15 minutes, which cured it in the lab (lab 24+26, test X2). On Debian 13 the same file, with 90 seconds in place of the 15 minutes, restarted a server three times in a row until the cause was gone (lab 13, T33-12). The time limit also ends a shell in which somebody is typing: 15 minutes are enough for a repair, but not for a search.

```sh
# swap: only when there is none, memory is below 2 GiB and the server is no container
mem=$(awk '/^MemTotal/{print $2}' /proc/meminfo); have=$(swapon --show=NAME,SIZE --noheadings --bytes)
if [ -z "$have" ] && [ "$mem" -lt 2097152 ] && ! systemd-detect-virt --quiet --container; then
  findmnt --verify                                        # exit 0 before
  ( umask 077; dd if=/dev/zero of=/swapfile bs=1M count=1024 status=none ) || { rm -f /swapfile; exit 1; }
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  sed -i -e '$a\' /etc/fstab                              # adds a missing line end, so that the swap line cannot be glued to the line of "/"
  grep -qE '^/swapfile[[:space:]]' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
  findmnt --verify                                        # exit 0 after
  systemctl daemon-reload
fi
swapon --show=NAME,SIZE --noheadings --bytes               # the last check: it names /swapfile
# Ubuntu 26.04 only
mkdir -p /etc/dracut.conf.d; echo 'compress_level_zstd="1"' > /etc/dracut.conf.d/90-low-memory.conf
```

The swap block worked word for word on 26.04 and 24.04 with 512 MB, also while an update was running, and on Debian 13 (lab 26 and lab 24, note 35; lab 13, T33-4). Two details of the edit were tested on both Ubuntu releases. The tool tests the result of `findmnt --verify` for "not 0" and not for one number: after a glued line it was 1 on 24.04 and 139 on 26.04. And a line for a swap file that does not exist passes with 0, so the last check is `swapon --show` (lab 24 and lab 26, note 35).

The update file is `/etc/apt/apt.conf.d/52unattended-upgrades-local`. Its name must end without an ending or in `.conf`, or apt does not read it.

```
APT::Periodic::Update-Package-Lists "always";
APT::Periodic::Unattended-Upgrade "always";
APT::Periodic::AutocleanInterval "7";
DPkg::Lock::Timeout "600";
APT::Update::Error-Mode "any";
Dpkg::Options {
   "--force-confdef";
   "--force-confold";
};
Unattended-Upgrade::Allowed-Origins {
   "${distro_id}:${distro_codename}-updates";
};
Unattended-Upgrade::Remove-Unused-Dependencies "true";
Unattended-Upgrade::Origins-Pattern {
   "origin=Debian,codename=${distro_codename}-updates";
};
```

One file fits all releases. Ubuntu's `Allowed-Origins` line matches nothing on Debian, and the `Origins-Pattern` block matches nothing on Ubuntu. Neither does harm. This one file ran in the full runs and in the nights without anybody on all three releases, on Ubuntu with the block written as one line, and on 24.04 the log named both lists (lab 13, note 34, T1.2 to T1.4; lab 24, T39-8 and T39-9; lab 26, T40-7 and T40-8). On Debian the `-updates` archive holds little, mostly time zone data. Kernel and library fixes come through the security archive, which is on as shipped.

```ini
# /etc/systemd/system/apt-daily-upgrade.service.d/10-repair.conf
[Service]
ExecStartPre=-/usr/bin/env DEBIAN_FRONTEND=noninteractive /usr/bin/dpkg --force-confdef --force-confold --configure -a

# /etc/systemd/system/apt-daily.service.d/20-<tool>.conf
[Service]
TimeoutStartSec=1h

# /etc/systemd/system/apt-daily-upgrade.service.d/20-<tool>.conf
[Service]
TimeoutStartSec=6h
ExecStopPost=-/bin/sh -c 'if [ "$$SERVICE_RESULT" = timeout ]; then systemctl kill --signal=KILL apt-daily-upgrade.service; fi'

# /etc/systemd/system/emergency.service.d/95-restart.conf
[Unit]
FailureAction=reboot
[Service]
RuntimeMaxSec=15min

# /etc/systemd/journald.conf.d/60-<tool>.conf      then: systemctl restart systemd-journald
[Journal]
SystemMaxUse=200M
MaxRetentionSec=14day
MaxFileSec=1day
```

```sh
systemd-analyze --recursive-errors=no verify apt-daily.service apt-daily-upgrade.service      # exit 0; the plain form returns 0 for typing mistakes too
systemctl daemon-reload
```

The kernel settings are one file, `/etc/sysctl.d/99-zz-<tool>.conf` (root:root, 0644), the same on all releases. It is loaded with `sysctl -p <file>`, never with `sysctl --system`, which also changes settings that are not the tool's. The file is written before Xray starts, because Xray's listener gets `bbr` only when Xray is started after the line is active (lab 26, test E5).

```
net.ipv4.tcp_congestion_control = bbr
net.ipv4.tcp_mtu_probing = 1
net.mptcp.enabled = 0
kernel.panic = 10
```

```sh
sysctl -p /etc/sysctl.d/99-zz-<tool>.conf
# only when MemTotal is 1048576 kB or less
echo 'options nf_conntrack hashsize=8192' > /etc/modprobe.d/<tool>.conf && sysctl -w net.netfilter.nf_conntrack_max=65536      # fails while the firewall has never been on; here it is on since step 7
# Ubuntu 24.04 (and Debian 12) only
echo 'L+ /var/log/btmp - - - - /run/no-btmp' > /etc/tmpfiles.d/00-no-btmp.conf; systemd-tmpfiles --create /etc/tmpfiles.d/00-no-btmp.conf
```

After a real boot of 26.04 all values were active: `bbr` with one line and no file for modules, Multipath TCP off, 65,536 entries in the connection table. With `kernel.panic = 10` the server came back after a kernel crash, and with the shipped value 0 it stayed dead (lab 26, tests A5 and A6). The same values were active after a real boot of 24.04 and of Debian 13, whose cloud kernel has the `bbr` module too, and with `kernel.panic = 10` both came back after a kernel crash (lab 24, note 35; lab 13, T33-4 and T33-16).

**Debian 13 in this step.** The swap block, the update file, the drop-ins, the journal file and the sysctl file are the same as on Ubuntu. Four things are not needed there: the dracut line, because Debian 13 has no dracut; a lighter boot image (row N-053); a rebuilt boot image after the sysctl file (row N-061); and anything for `btmp` (row 5.11), because Debian 13's sshd does not write that file. `apport`, `motd-news.timer`, `fwupd-refresh.timer`, rsyslog and snapd do not exist there, so the tool asks with `systemctl cat` first or skips these rows. Two files that do nothing on Ubuntu are needed on Debian 13, and both are now proven there: the two files for the emergency shell (row N-038) and the file that switches LLMNR off (row N-050).

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| N-051 | Safe edit of `/etc/fstab`: add a missing line end first, add only the swap line, `findmnt --verify` before and after, tested for "not 0". In the final check `findmnt -no OPTIONS /` begins with `rw`, and `swapon --show` names the file | A swap line that is glued to the line of `/` leaves the root file system read-only after the next boot | must, core | once | script | rule for the edit | lab 26, booted (A4); lab 24 (note 35, A4); full run 24+26 | same; `findmnt --verify` prints two harmless warnings there and returns 0 (lab) | |
| 5.1 | Swap of 1 GB when `MemTotal` is below 2,097,152 kB, `swapon --show` prints nothing and the server is no container. Before the first upgrade | The kernel update needs it more than Xray does. Without it short memory froze a small server on both Ubuntu releases | must up to 1 GB of memory, rec with 2 GB, core | once | built-in | file `/swapfile` (0600, 1 GB), one line in `/etc/fstab` | full run 24+26; the cure with 512 MB under a real kernel update: lab 26 and lab 24 (note 35, A1) | same commands, the image has no swap (lab). The kernel update with 512 MB passed without it in single runs: keep the one rule | |
| N-052 | 26.04 builds its boot image with light compression. Written on every 26.04 without asking. Never decide by `command -v dracut` | With little memory a kernel update can write a cut-off boot image with exit code 0, and the next restart ends the server. The line cuts the peak of the compressor from 158 MB to 17 MB. Alone it was not enough when memory was short: the swap file is the cure | rec, written on every 26.04, core | once | built-in | file `/etc/dracut.conf.d/90-low-memory.conf`: `compress_level_zstd="1"` | the dead server: lab 26 (A2a); the line under a real update with 512 MB: lab 26 (note 35, A1); written in the full run 26; minimal images: lab 26 (D3) | no dracut there (lab) | |
| N-053 | The same idea for Debian's boot image: `COMPRESSLEVEL=1` | Debian packs with zstd level 9, and that was no problem: a kernel update with 512 MB and no swap left 233 MB free | opt, off, ext | once | built-in | file `/etc/initramfs-tools/conf.d/90-local.conf` | lab 13: the file works (T33-8), and it is not needed (note 34, T2.5) | Debian only; not needed on 13 (lab) | |
| 2.3 | Automatic updates every day: both `APT::Periodic` values are `"always"`. Never a copy of `50unattended-upgrades` | `"always"` does not depend on a stamp file | must, core | once | built-in | file `/etc/apt/apt.conf.d/52unattended-upgrades-local` | full run 24+26; a night without anybody on both (D5), and again after the corrected runs, with the two services started by hand (T39-9, T40-7); lab 13 (note 34, T1.3) | in the official image and on. In a simulated night the server installed 40 updates (lab); missing on ISO installs (v) | |
| L2-4 | A second run keeps the three reboot lines of step 13 when they are already in that file | Else a second run switches the automatic reboot off in silence | must, core | ongoing: each run | script | nothing (rule for the code) | lab 26 (D6, T40-4); lab 24 (T39-4); lab 13 (T33-7) | same (lab) | |
| 2.4 | Take packages from security and from `-updates` | Kernel fixes come 1 to 8 days earlier | rec on Ubuntu, opt on Debian, core | once | human, built-in | the `Allowed-Origins` lines and the `Origins-Pattern` block in the same file | verified; the lines: full run 24+26; the block: lab 13 (note 34, T1.2 to T1.4), and in the corrected full runs on Ubuntu | the `Origins-Pattern` block. On Debian this archive holds little, mostly time zone data (lab) | |
| 2.5 | Keep own config files at every update (`--force-confdef`, `--force-confold`), and change packaged files only through drop-ins | One edited packaged file can block that package for ever, and the run still counts as a success | must, core | once | built-in | lines in the same file | lab 24+26 (D4): no question, the own line stays, a `*.dpkg-dist` file appears | same (v) | |
| 2.6 | Automatic clean-up: `Remove-Unused-Dependencies "true"`, `AutocleanInterval "7"` | Minimal images lack the file that does it on standard images | rec, core | once | built-in | lines in the same file | full run 24+26 | same keys (v) | |
| N-054 | Every apt run waits up to ten minutes for a lock: `DPkg::Lock::Timeout "600";` | Without it a lock that is held for a moment costs a day | rec, ext | once | built-in | line in the same file | full run 24+26 | same (v) | |
| N-055 | A failed refresh of the package lists counts as a failure: `APT::Update::Error-Mode "any";` | Without it a dead mirror looks like a successful update every day | must, core | once | built-in | line in the same file | lab 24+26; full run 24+26 | same (v) | |
| N-056 | The daily run first repairs an interrupted dpkg | Without it one power cut can stop all updates for ever, in silence. It does not heal a package that was cut off while it was unpacked (row N-042) | must, core | once | built-in | file `/etc/systemd/system/apt-daily-upgrade.service.d/10-repair.conf` | lab 24+26 with the real units (B6); lab 13 (T33-15; note 34, T6.5); its limit: lab 24 (T37-7) | same (lab) | |
| N-057 | Time limit for the daily download: `TimeoutStartSec=1h` | A hung download stops all updates for months | must, core | once | built-in | file `/etc/systemd/system/apt-daily.service.d/20-<tool>.conf` | lab (test units); file written in the full run; the effect with the real unit: not proven (B6) | same (v) | |
| N-058 | Time limit with a clean-up for the daily installation: `TimeoutStartSec=6h` and one `ExecStopPost=` line | The limit alone kills only the shell script | rec, ext | once | built-in | file `/etc/systemd/system/apt-daily-upgrade.service.d/20-<tool>.conf` | lab (test units); file written in the full run; the effect with the real unit: not proven (B6) | same (v) | |
| N-059 | One own file for kernel settings, loaded with `sysctl -p <file>`. No comment behind a value | 26.04 does not read `/etc/sysctl.conf` at boot, and `sysctl --system` changes foreign settings | must, core | once | built-in | file `/etc/sysctl.d/99-zz-<tool>.conf` | lab 26 after a real boot (A5); full run 24+26 | same; the image has no `/etc/sysctl.conf` at all (lab) | |
| 6.1 | BBR, one line, active before Xray starts. No `fq` line and no file for modules | A large gain on long paths that lose packets. Comfort, not safety | rec, core | once | built-in | line in that file: `net.ipv4.tcp_congestion_control = bbr` | lab 26, booted (A5), `bbr` on Xray's listener (E5); the same on 24.04 (notes 35 and 36); full run 24+26 | the module is in the cloud kernel too, and `bbr` was on Xray's listener (lab) | |
| 6.2 | Probing of the packet size | Saves a connection that is stuck on a path that swallows large packets | rec, ext | once | built-in | line in that file: `net.ipv4.tcp_mtu_probing = 1` | the effect: lab (ns); the line: full run 24+26 | same, active after a restart (lab) | |
| N-060 | Multipath TCP off for the whole server | One unused door less. It does not close the kernel hole of October 2026 itself | rec, core | once | built-in | line in that file: `net.mptcp.enabled = 0` | lab 26, booted (A5); lab 24 (notes 35 and 36); full run 24+26 | same, 0 after a restart (lab) | |
| 9.24a | Restart by itself ten seconds after a kernel crash | As shipped the server hangs for ever. Does not help with a broken boot image | rec, ext | once | built-in | line in that file: `kernel.panic = 10` | lab 26 (A6): with 10 it comes back, with 0 it stays dead; with 10 also lab 24 (note 35, A6) and lab 13 (T33-16) | same: back after a real kernel crash (lab) | |
| 6.3 | Larger connection table on small servers | The default on 1 GB is about 7,600 entries, and each proxied connection needs two. The `sysctl -w` line fails while the firewall has never been on; in this order it is on already | rec up to 1 GB of memory, ext | once | built-in | file `/etc/modprobe.d/<tool>.conf`: `options nf_conntrack hashsize=8192` | lab 26, booted (A5): 65,536 entries; lab 24 (note 35, A5); written in the full run | same: 65,536 and 8,192 after a restart (lab) | |
| N-061 | Rebuild the boot image when the sysctl file changes or goes away | 26.04 copies the file into the boot image, so old values come back at each start | rec, 26.04, ext | once | script | command: `update-initramfs -u -k all` | the copy in the image: lab 26 (A5); the rebuild: not reached | not needed on 13: no sysctl file is copied into its boot image (lab) | |
| 5.10 | The journal keeps 14 days and at most 200 MB. The days hold only with `MaxFileSec=1day` | Gives the README a number, and bounds the disk | rec, core | once | built-in | file `/etc/systemd/journald.conf.d/60-<tool>.conf` | lab 24+26; on both finished servers (X1), and at its place in the order: lab 13, 24, 26 | same, 200 MB active (lab). As shipped the limit depends on chance: 282 MB on two machines, 1,000 MB on one | |
| 5.11 | The list of failed logins (`btmp`) must not grow | On 24.04 minimal it is never rotated. At the highest rate seen it takes 4.6 GB in two months | must on 24.04 and Debian 12, else rec, core | once | built-in | file `/etc/tmpfiles.d/00-no-btmp.conf` | lab 24; full run 24 | 12 like 24.04 (v). 13: nothing to do, its sshd does not write the file (lab) | |
| N-062 | No second copy of the logs: remove rsyslog | rsyslog keeps up to five weeks, so the 14 days of 5.10 would not be true | rec, standard Ubuntu images, core | once | built-in | command: `apt-get purge -y rsyslog` | lab 24+26 | 13: not in the image (lab). 12: only where it is installed (v) | |
| 5.7 | Time zone UTC, only when it differs | The time of the updates and of the restart follows it | rec, ext | once | built-in | command: `timedatectl set-timezone Etc/UTC` | verified; lab 24 | same; read `timedatectl show -p Timezone --value` (v). The official image is on `Etc/UTC` already (lab) | |
| 7.3 | Apport off | One root program less. It holds nothing about VPN users | opt, ext | once | built-in | command: `systemctl disable --now apport.service` | lab 24+26; in the full run | does not exist: `not-found` (lab) | |
| N-063 | Two Ubuntu timers that nobody needs: `motd-news.timer` and `fwupd-refresh.timer` | The first reports kernel and provider twice a day. The second can mark a healthy box as `degraded` | opt, standard images, ext | once | built-in | command: `systemctl disable --now motd-news.timer fwupd-refresh.timer` | lab 24+26 | does not exist: `not-found` (lab) | |
| L2-2 | Emergency mode restarts the server by itself after 15 minutes: `FailureAction=reboot`, `RuntimeMaxSec=15min` | A disk that answers later than 90 s ends in emergency mode, without SSH, for ever. Do not use `nofail` for `/boot` instead | rec, core | once | built-in | file `/etc/systemd/system/emergency.service.d/95-restart.conf` | lab 24+26 (X2); lab 13, with 45 s and 90 s in place of 15 min (T33-12; note 34, T6.2) | same: it restarted itself until the cause was gone (lab) | |
| L2-3 | A longer wait for devices: `DefaultDeviceTimeoutSec=10min` | An alternative to L2-2 | opt, ext | once | built-in | file `/etc/systemd/system.conf.d/90-<tool>.conf` with a `[Manager]` section | accepted on 26, not needed in the test (X2) | not looked at | |
| N-064 | Fall back to the older kernel when the new one does not start | Nothing goes back to the older kernel by itself | opt, off until tested, ext | once | built-in | two small files | lab (syntax only); the boot test was not reached (A2) | not looked at | |
| L2-7 | Two untested ideas against a cut-off boot image: a kernel hook `/etc/kernel/postinst.d/dracut-<tool>-check` that runs `zstd -tq "/boot/initrd.img-$1"`, and `GRUB_RECORDFAIL_TIMEOUT=10` | The hook would stop the update in time. The second would make the boot menu reachable | opt, off until tested, ext | once | built-in | one hook file (0755, no dot in the name), one GRUB setting | not run (ideas of note 27) | – | |
| N-065 | Restart when the last start is 30 days ago | Last resort. It never fires on a healthy box | opt, off until tested, ext | once | built-in | timer and service | lab (load test); not reached on a booted machine (A8) | same (o) | |
| N-066 | Stop the proxy on the day when the release ends | The one warning that a VPN user always notices | opt, off, ext | once | built-in | timer and service with a date | lab (syntax); not reached (B9) | date 2030-06-30 for 13 (v) | |

### Step 9. The full upgrade

The upgrade is by far the longest step, and it now runs behind closed doors. It keeps recommended packages, because they hold the tools that build the boot image; `--no-install-recommends` is only for single packages. Every variable stands behind `env`, because `sudo` drops variables that stand in front of it, and stdin is closed so that no question can wait for an answer.

```sh
env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o DPkg::Lock::Timeout=600 -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade </dev/null
dpkg --audit                                              # prints nothing
apt-get -s full-upgrade | grep -c '^Inst'                 # prints 0, and ends with exit status 1 then: read the number
```

The step is too long for a plain SSH call, so it is better started as a unit of its own (row N-067). These are the complete commands for one long step, as they ran in the full run on 26.04 (lab 26, T40-3). On 24.04 and Debian 13 the same pattern ran with other time limits. The needrestart file of step 6 must be in place first: without it Debian 13 ran the job twice.

```sh
# the first line frees the name: a finished unit of an earlier run blocks it
systemctl stop <tool>-upgrade.service 2>/dev/null; systemctl reset-failed <tool>-upgrade.service 2>/dev/null
systemd-run --unit=<tool>-upgrade -p RemainAfterExit=yes -p RuntimeMaxSec=2h env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o DPkg::Lock::Timeout=600 -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade
systemctl show <tool>-upgrade -p InvocationID --value        # remember it

# from the admin's machine, every 15 s. "exited" or "failed" is the end. Any other answer, also an error: ask again
systemctl show <tool>-upgrade -p SubState --value

# after the end
systemctl show <tool>-upgrade -p Result -p ExecMainStatus -p InvocationID      # success, 0, the remembered ID
journalctl -b -u <tool>-upgrade -o cat --no-pager                              # what apt printed
systemctl stop <tool>-upgrade.service
```

- **How to notice a restarted job:** compare the invocation ID of the unit at the end with the one at the start. Do not search the journal for it. In one run the journal no longer showed the stop and the second start, probably because `systemd-journald` was restarted by the same run (lab 26, T38-13).
- **Ask again on every error.** While `libc6` is replaced, systemd starts itself again, and for some seconds `systemctl` fails. Three different error texts were seen, up to eight times in a row. So the code tests for the good answers and asks again on everything else. It never looks for one error text.
- **Proof.** On Debian 13 the upgrade of 40 packages with a new kernel ran once as a unit, with the same invocation ID at the end (lab 13, T33-14). On each Ubuntu release seven jobs ran exactly once, one of them with a new `libc6` (lab 24, T39-2 and T39-7; lab 26, T40-3).
- On Debian 13 `apt-listchanges` reads all packages before the installation, for up to 100 emulated seconds, and then prints nothing. It never waited for a key (lab 13, T33-8).

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| 2.1 | The full upgrade with `-y`, `DEBIAN_FRONTEND=noninteractive`, `NEEDRESTART_MODE=a`, the lock timeout, `--force-confdef` and `--force-confold`, stdin closed. After apt itself and after the firewall | An image is weeks old. The first upgrade and restart close its known holes | must, core | once | script | command | full run 24+26 | same; `apt-listchanges` asks nothing (lab) | |
| N-067 | Long steps as a named unit that the laptop asks about: `systemd-run --unit=<name> -p RemainAfterExit=yes -p RuntimeMaxSec=<limit>`. Compare the invocation ID at the end with the one at the start | A broken connection then does not matter. Without the needrestart file of row 2.9 the job ran twice on Debian 13 | rec, ext | ongoing: each run | script | nothing (a transient unit) | lab 26 (B7, T38-4 to T38-6, T40-3); lab 24 (T37-5, T39-2, T39-7); lab 13 (T33-9, T33-14) | 13: only together with the file of row 2.9 (lab). No `--expand-environment` on 12 (v) | |

### Step 10. Is the boot image whole?

Exit codes and package states do not show a cut-off boot image, so the tool looks at the files before every restart that it causes. Each release has a loop of its own, because the three releases build their images in different ways. A size check misses an image that was cut off late, and on 26.04 the listing tools never end on a damaged image, so each loop tests the packed part of the file itself (lab 26, note 27). The check is kept for all images, minimal ones included. A smaller image after an update is no sign of damage.

```sh
# Ubuntu 26.04, as root. Good = no output
bare=$(grep -hsE '^GRUB_FORCE_PARTUUID=.+' /etc/default/grub.d/*.cfg)      # a minimal image starts its kernel without a boot image
for k in /boot/vmlinuz-*; do i="/boot/initrd.img-${k#/boot/vmlinuz-}"
  [ -e "$i" ] || { [ -n "$bare" ] || echo "missing: $i"; continue; }
  timeout 300 /usr/lib/dracut/skipcpio "$i" 2>/dev/null | timeout 300 zstd -tq 2>/dev/null || echo "damaged: $i"
done

# Ubuntu 24.04, as root. Good = no output
bare=$(grep -hsE '^GRUB_FORCE_PARTUUID=.+' /etc/default/grub.d/*.cfg)
for k in /boot/vmlinuz-*; do i="/boot/initrd.img-${k#/boot/vmlinuz-}"
  [ -e "$i" ] || { [ -n "$bare" ] || echo "missing: $i"; continue; }
  o=$(LC_ALL=C grep -aobP 'TRAILER!!!\x00+\K\x28\xb5\x2f\xfd' "$i" | head -n 1 | cut -d: -f1)
  [ -n "$o" ] && tail -c +$((o + 1)) "$i" | timeout 300 zstd -tq 2>/dev/null || echo "damaged: $i"
done

# Debian 13, as root. Good = no output
for k in /boot/vmlinuz-*; do i="/boot/initrd.img-${k#/boot/vmlinuz-}"
  [ -e "$i" ] || { echo "missing: $i"; continue; }
  l=$(timeout 300 lsinitramfs "$i" 2>/dev/null) && printf '%s\n' "$l" | grep -qx init || echo "damaged: $i"
done
```

- **Why the first forms of this check had to go.** The first version of this report had a 26.04 loop that ran `zstd -tq` on the whole file and printed `missing:` for every kernel without an image, and for 24.04 the one line `find /boot -name 'initrd.img-*' -size -10M`. A minimal Ubuntu image ships its kernel without a boot image and starts it directly. Only the first kernel update brings one, for the new kernel. So that 26.04 loop printed `missing:` for the old kernel on every healthy minimal server. On 26.04 the minimal image also has the microcode packages. They put a small unpacked part in front of the boot image, and `zstd -tq` on the whole file then says `damaged`. Both false alarms stopped a full run on 26.04 at this step, with a healthy server in front of the tool (lab 26, T40-1 and T40-2). On 24.04 the `find` line is silent when an image is missing, and silent for every cut above 10 MB.
- **26.04.** `skipcpio` belongs to `dracut-core`, which is there whenever a boot image is there. It skips the unpacked part, or nothing when there is none. The loop named 12 of 12 damaged copies and stayed quiet on two healthy servers, in the full run and after the test night (lab 26, T40-2, T40-7, T40-8).
- **24.04.** The image has two parts: an unpacked archive, then one `zstd` stream. The loop finds the start of the stream and tests it. It named 12 of 12 cut-off copies, also one with only its last byte missing, in 3 to 13 seconds per image, and stayed quiet on healthy standard and minimal servers (lab 24, T37-3, T39-3). One limit of this proof: in the two full runs on 24.04 a simpler form stood at this step. This loop ran on those servers before the upgrade, after the last restart and after the test night.
- **Minimal images.** There the kernel starts without its boot image, the new kernel too. GRUB takes the image only for a second try after a start has failed (read in `grub.cfg`, not tested). So on a minimal image a missing image is no fault, and the check guards the second try only. On a standard image it guards every start.
- **Debian 13.** The form needs both conditions, exit status 0 and the name `init` in the list. The exit status alone passes an empty file. It found nine of nine damaged files and passed the whole one, each in about 2 seconds (lab 13, T33-2; note 34, T2.2). The two Ubuntu loops are wrong there: `zstd -tq` calls every healthy Debian image damaged, and a size check misses an image that was cut off late.
- **The repair** `update-initramfs -u -k <version>` was tested on Debian 13: it rebuilds a cut-off image, and the check is quiet afterwards (lab 13, note 34, T2.3). It was not tested on Ubuntu.
- Debian 13 and 24.04 write a new image as `initrd.img-<version>.new` and rename it only after success. So a build that is killed leaves the old image or no image there, not a cut-off one (seen on both). The cut-off image with a "success" message is the 26.04 fault of step 8.
- **Limits.** The 24.04 loop needs `grep -P` and `zstd`, which the image has as soon as it has a boot image. An image that was built with another compressor would be called damaged by both Ubuntu loops. A provider's own image was not tested.

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| N-068 | Before every restart of the setup: each boot image is whole. One loop for each release. 26.04: `skipcpio` and `zstd -tq`. 24.04: `zstd -tq` on the packed part of the file. Debian 13: `lsinitramfs` ends with 0 and lists `init`. On a minimal Ubuntu image a missing image is no fault | Exit codes and package states do not show the fault | must, core, on all images | ongoing: each run | script | nothing (check) | lab 26 (T40-2, T40-7, T40-8); lab 24 (T37-3, T39-3), where a simpler form stood in the two full runs; lab 13 (T33-2; note 34, T2.2) | its own loop. Never `zstd -tq` on the file and never a size check there (lab) | |

### Step 11. The first restart

Ubuntu 26.04 refuses a restart while apt works. The message is `Call to Reboot failed: Operation denied due to active block inhibitor`, the exit code is 1, and the refused restart is lost, not postponed. This also holds for root and on a minimal image without `polkitd` (lab 26, tests A7 and D9). Debian 13 refuses too, with other words: `Call to Reboot failed: Access denied`. The exit status is 1 there as well, so the tool tests the exit status and never the words (lab 13, T33-11; note 34, T6.3). A delayed restart that is started through a transient unit returns 0 and hides the refusal, so the tool never uses one. The list of inhibitors always holds one line of unattended-upgrades that ends in `delay`; that line blocks nothing.

Ubuntu 24.04 never refuses. For the daily update that is harmless: `systemctl reboot` returned 0, the shutdown waited about six minutes until the update had finished, and the server came back with the new kernel (lab 24, note 35, test A7). For an `apt-get` that the tool itself started it is not: dpkg was cut off within 11 seconds, over SSH and inside a unit of the tool, and the server came back as `running` with no failed unit and a broken package (lab 24, T37-7). Step 6 says how to find and heal that. So on 24.04 the look at the list is the only protection, and the tool makes the look and the restart in one call. The option `systemctl reboot --check-inhibitors=yes` is no way out: it refused every time, also with no apt running, because the admin's own SSH session counts as a reason.

```sh
cat /proc/sys/kernel/random/boot_id                       # remember the value
# as root, in one call. Exit 75 = apt is at work: wait and ask again. Else test the exit status; the connection may also just drop
if systemd-inhibit --list --no-legend | grep " block"; then echo "busy: no restart"; exit 75; fi; systemctl reboot
```

While apt worked, the line printed apt's entry and ended with 75, and apt went on. After apt had ended, the server restarted (lab 24, T37-7). In this joined form the line ran on 24.04 only; as two separate calls the look and the restart ran in every full run. A short gap stays between the look and the restart, and an apt that starts in just that moment is not seen. This was not tested.

```sh
# on the admin's machine, every 20 s, at most ten minutes, each try with its own connection
ssh -F ~/.ssh/jerry/config -o ControlPath=none -o ConnectTimeout=20 <admin>@<alias> cat /proc/sys/kernel/random/boot_id      # until the value is a new one
# then on the server
timeout 300 systemctl is-system-running --wait            # running
uname -r                                                  # the newest installed kernel
systemctl --failed --no-legend --plain                    # nothing
```

A new boot ID is the only proof of a restart; "the port answered again" is not. The first boot into a new kernel builds the AppArmor profiles again and is slow. A host key that has changed after the restart is never healed by waiting.

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| N-069 | Before every restart: no line with `block` in `systemd-inhibit --list --no-legend`, and the restart in the same call. Test the exit status of `systemctl reboot`, not its words. Never `-i`, never `--force`, never `--check-inhibitors=yes`, never a delayed restart through a transient unit | 26.04 and Debian 13 refuse the restart while apt works, and the restart is then lost. 24.04 never refuses: it waits for the daily update, but it cut off the tool's own `apt-get` within 11 s | must, core | ongoing: each run | script | nothing (check) | lab 26 (A7, D9); lab 24 (note 35, A7; T37-7); lab 13 (T33-11; note 34, T6.3). The look and the restart in one call: lab 24 only | 13 refuses like 26.04, with the words `Access denied` (lab). 12 cuts dpkg off like 24.04 (v) | |
| 11.1a | First restart, proved by a new `/proc/sys/kernel/random/boot_id`, `uname -r` is the newest kernel, a fresh login, no failed unit, the firewall check | Kernel, boot image and access are proven before any secret is on the server | must, core | once | script | nothing (check) | full run 24+26 | same, in three runs, two of them with a new kernel (lab) | |

### Step 12. Xray, with secrets that are made on the server

The secrets that matter come last, on a server that is already closed and up to date. Xray is the one program on this box that is open to the world and that no package manager updates, so it gets three protections: a pin, a sandbox and an end date. Xray releases are not signed. The trust anchor is therefore the SHA-256 of the release zip, written in the tool's own source. For v26.11.9 and `Xray-linux-64.zip` the notes record `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82`; the author should compare it once more with the release before he pins it. The pin must never be older than v26.10.31, the release in which Xray stopped opening Multipath TCP listeners because of the kernel hole of October 2026 ([Xray source, v26.10.31](https://raw.githubusercontent.com/XTLS/Xray-core/v26.10.31/transport/internet/system_listener.go)).

No installer script from the internet runs as root. The reason is an old incident: in 2018 the installer of the VestaCP panel was changed at its source and sent the admin password of each new server to the attacker ([ESET](https://www.eset.com/blog/en/home-topics/cybersecurity-protection/new-linux-chachaddos-malware-distributed-servers-vestacp-installed/)). The tool's own steps are short and are now tested. They ran on minimal 24.04 and 26.04 in the full run, with `unzip` (test D2). On a 26.04 standard image they produced the same nine paths and modes as the official script, the service came back after a reboot, and a zip with one changed bit or a cut-off zip was refused before anything was touched (lab 26, test E1). The same steps work on the 24.04 standard image and on Debian 13, so no release needs an installer script (lab 24, note 36; lab 13, T33-4). The variant that unpacks with `python3 -I -m zipfile` was run on 26.04 only; it drops the execute bit, which `install -m 755` sets again.

```sh
# on the admin's machine: the zip was downloaded and checked there, then it goes over on stdin
ssh -F ~/.ssh/jerry/config <alias> 'sudo -n sh -c "umask 077; mkdir -p /root/<tool>-upload; cat > /root/<tool>-upload/xray.zip"' < Xray-linux-64-v26.11.9.zip

# on the server, as root
U=/root/<tool>-upload
echo "$SHA  $U/xray.zip" | sha256sum -c -                 # must print OK before anything else happens ($SHA is the pin from the tool's source)
printf 'u xray - "Xray" /var/empty\n' | systemd-sysusers -
T=$(mktemp -d) && unzip -q $U/xray.zip -d "$T"            # or, without unzip: python3 -I -m zipfile -e $U/xray.zip "$T"
install -m 755 -o root -g root "$T/xray" /usr/local/bin/xray.new && mv -f /usr/local/bin/xray.new /usr/local/bin/xray || { rm -f /usr/local/bin/xray.new; exit 1; }
install -d -m 755 -o xray -g xray /usr/local/share/xray
install -m 644 -o xray -g xray "$T/geoip.dat" "$T/geosite.dat" /usr/local/share/xray/
install -d -m 750 -o root -g xray /usr/local/etc/xray
rm -rf "$T"
```

The program goes in under a new name first. `install` straight onto the program file leaves a file of 0 bytes when the disk is full, and the next restart of Xray then fails with `203/EXEC`. With `xray.new` and `mv` the old program stays until the new one is complete. The piece at the end removes `xray.new` when there was too little room; without it the half file stays and holds the last free room (lab 24 and lab 26, note 36; the piece at the end: lab 26 only, T38-15 and T38-20).

The secrets are made by Xray's own generators on the server, under `umask 077`. Only the values that the client link needs travel back: the user ID, the public key, the short ID and the encryption value. The private key never leaves the server.

```sh
X=/usr/local/bin/xray
( umask 077
  id=$($X uuid); $X x25519 > $U/k; priv=$(sed -n 's/^PrivateKey: *//p' $U/k); pub=$(sed -n 's/^\(Password\|PublicKey\)[^:]*: *//p' $U/k | head -1)
  sid=$(od -An -N8 -tx1 /dev/urandom | tr -d ' \n')
  $X vlessenc > $U/v
  dec=$(sed -n 's/.*"decryption": *"\([^"]*\)".*/\1/p' $U/v | head -1); enc=$(sed -n 's/.*"encryption": *"\([^"]*\)".*/\1/p' $U/v | head -1)
  # ... write $U/config.json from these values (see below) ...
  install -m 640 -o root -g xray $U/config.json /usr/local/etc/xray/config.json )
```

The config of the full run had this form for v26.11.9. It has no `dns` section and no access log. The lab's config held one extra `allow` rule for the lab's web server; that rule is left out here and must never be written, because one such rule switches off Xray's own block of private addresses. The `block` rule is the routing rule of the tool's first version; the list that it needs is in the bundled `geoip.dat`.

```json
{
  "log": { "access": "none", "loglevel": "warning" },
  "inbounds": [ {
    "port": 443, "protocol": "vless",
    "settings": { "users": [ { "id": "<user-id>" } ], "flow": "xtls-rprx-vision", "decryption": "<decryption value>" },
    "streamSettings": {
      "security": "reality",
      "realitySettings": { "target": "<decoy>:443", "serverNames": [ "<decoy>" ], "privateKey": "<private key>", "shortIds": [ "<short-id>" ] }
    },
    "sniffing": { "enabled": true, "destOverride": [ "http", "tls", "quic" ] }
  } ],
  "outbounds": [ {
    "protocol": "freedom",
    "settings": { "finalRules": [
      { "action": "block", "ip": [ "geoip:<list>" ] }
    ] }
  } ]
}
```

The three unit files were the same on both Ubuntu releases, and they worked unchanged on Debian 13 (note 34, T5.1). The base unit is the one of the official installer. The two drop-ins are the tool's own.

```ini
# /etc/systemd/system/xray.service
[Unit]
Description=Xray Service
Documentation=https://xtls.github.io/
After=network.target nss-lookup.target

[Service]
User=xray
Group=xray
CapabilityBoundingSet=CAP_NET_ADMIN CAP_NET_BIND_SERVICE CAP_NET_RAW
AmbientCapabilities=CAP_NET_ADMIN CAP_NET_BIND_SERVICE CAP_NET_RAW
NoNewPrivileges=yes
UMask=0077
ExecStart=/usr/local/bin/xray run -config /usr/local/etc/xray/config.json
Restart=on-failure
RestartPreventExitStatus=23
LimitNPROC=10000
LimitNOFILE=1000000
RuntimeDirectory=xray
RuntimeDirectoryMode=0755

[Install]
WantedBy=multi-user.target

# /etc/systemd/system/xray.service.d/20-restart.conf
[Unit]
StartLimitIntervalSec=0

[Service]
Restart=always
RestartSec=2s
# systemd 254 and later; leave these two lines out on Debian 12 and write RestartSec=5s there
RestartSteps=5
RestartMaxDelaySec=1min

# /etc/systemd/system/xray.service.d/30-hardening.conf
[Service]
# File system: everything read-only, no /home or /root, private /tmp and /dev
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
DevicePolicy=closed
ReadWritePaths=-/var/log/xray
NoExecPaths=/
ExecPaths=/usr/local/bin/xray
# Kernel interfaces
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectKernelLogs=yes
ProtectControlGroups=yes
ProtectClock=yes
ProtectHostname=yes
ProtectProc=invisible
# Process
RestrictNamespaces=yes
RestrictRealtime=yes
RestrictSUIDSGID=yes
LockPersonality=yes
MemoryDenyWriteExecute=yes
RemoveIPC=yes
PrivateIPC=yes
# Network: IP sockets only; no traffic to or from private and link-local IPv4 ranges
RestrictAddressFamilies=
RestrictAddressFamilies=AF_INET AF_INET6
SocketBindAllow=tcp:443
SocketBindAllow=udp
SocketBindDeny=any
IPAddressDeny=10.0.0.0/8 172.16.0.0/12 192.168.0.0/16 169.254.0.0/16
# System calls
SystemCallArchitectures=native
SystemCallFilter=@system-service
SystemCallFilter=~@privileged @resources
SystemCallErrorNumber=EPERM
# Capabilities: only "bind a port below 1024"
CapabilityBoundingSet=
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
AmbientCapabilities=
AmbientCapabilities=CAP_NET_BIND_SERVICE
```

With this sandbox the score of `systemd-analyze security xray` was `1.4 OK` on 26.04 (test E1), and the same on 24.04 and on Debian 13 (lab 24, note 36; lab 13, T33-4). On both Ubuntu releases each line of the sandbox was tried with a test program, and all that could be tested hold, except the three `SocketBind…` lines on 24.04 (note 36). Four limits of the file must be known. The three `SocketBind…` lines are not enforced on Ubuntu 24.04 and Debian 12, because these systems are built without the part of systemd that enforces them; the lines do no harm there, and the tool should report them as "not enforced". Where they are enforced, on 26.04 and Debian 13, they also stop an Xray whose config names a second port: it does not run at all then, port 443 is closed too, and `xray run -test` still says `Configuration OK.` Every port needs its own `SocketBindAllow=tcp:<port>` line (lab 26, note 36, test E3). `IPAddressDeny=` filters both directions ([systemd.resource-control](https://github.com/systemd/systemd/blob/v255/man/systemd.resource-control.xml)), so a longer list that also closes localhost cuts off the health check, which comes from 127.0.0.1; a middle list that adds `100.64.0.0/10 fc00::/7 fe80::/10` also closes private IPv6 and broke nothing (lab 24+26, note 36, test E3). The four ranges also shut out a client whose own address is private, which matters only for tests inside one private network. And `PrivateUsers=yes` breaks the bind to port 443, so it stays out.

```sh
install -m 0644 $U/xray.service /etc/systemd/system/xray.service
install -d -m 0755 /etc/systemd/system/xray.service.d
install -m 0644 $U/20-restart.conf $U/30-hardening.conf /etc/systemd/system/xray.service.d/
systemd-analyze --recursive-errors=no verify /etc/systemd/system/xray.service                 # exit 0
runuser -u xray -- /usr/local/bin/xray run -test -config /usr/local/etc/xray/config.json      # exit 0, as the user of the service
systemctl daemon-reload && systemctl enable xray && systemctl restart xray
for i in $(seq 1 30); do ss -Hltn 'sport = :443' | grep -q . && break; sleep 1; done      # wait up to 30 s for the port
systemctl show xray -p ActiveState -p SubState -p NRestarts -p UnitFileState; ss -Hltnp 'sport = :443'      # active, running, 0, enabled, one listener
rm -rf $U
```

The start line is `enable`, then `restart`, and never `enable --now`. `systemctl enable --now` does not touch an Xray that already runs. On a second run of the tool the old process would stay, with the old program and the old sandbox, and every status command would say that all is well. `restart` always starts the new one (lab 24 and lab 26, note 36; lab 26, T38-7). It has two effects. Every run of the tool now cuts open VPN connections once. And the first request of a client that used the server in the minutes before fails once, and the next one works, so a test through the tunnel asks twice after a restart (lab 24, T39-4). The look after a fixed three seconds became a wait for the port: on a slow machine port 443 opened 8.6 seconds after the restart, and the early look showed nothing on a healthy server (lab 26, T40-6). The new name with `mv` and the start line ran on both Ubuntu releases, on a new server and over a running Xray, also in the full runs. The wait for the port ran on 26.04 only, like the piece that removes the half file. None of the three new lines was run on Debian 13, where the first forms of these lines stood in all three full runs.

A broken config keeps Xray off with exit code 23 while `systemctl restart xray` returns 0, so the config is tested before it is moved into place and the state is read again some seconds after the start. With `Restart=always` Xray came back after `kill -9` and after `kill -TERM`, and with a busy port 443 it tried again after 2, 4, 8, 16, 30 and 60 seconds and never gave up (lab 26, test E2). The word `active` proves little: it was shown for a hung Xray and for a dead decoy. Only a TLS handshake through the server's own port told them apart. On a very slow server a healthy Xray ran into the time limit too, so the tool asks twice before it says "no answer in time" (lab 26, test E4). The second test below has one more verdict. When it ends with curl's exit code 60, the decoy's certificate is not valid, and the VPN still works. A decoy that was really switched off gave 7 in that place, and then the VPN was dead too (lab 24 and lab 26, note 36; lab 26, T38-8).

```sh
tls() { curl -s -o /dev/null --max-time 10 "$@" -w '%{time_appconnect} %{ssl_verify_result} %{exitcode}'; }
tls --resolve "<decoy>:443:127.0.0.1" "https://<decoy>/"                         # healthy: the first number is above 0 and the second is 0
tls --connect-to "<decoy>:443:<target host>:<target port>" "https://<decoy>/"    # only when the first test failed twice: is the decoy itself alive?
```

On a finished 24.04 server with real Xray clients, 20 page loads by two users left no address and no site name in any file or journal line (lab 24, test L2). The log level `info`, or a `log` object without `"access": "none"`, writes names and addresses.

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| N-070 | Pick the Xray file by `uname -m`: `x86_64` or `aarch64`. Anything else: stop | The wrong file does not run. The arm64 file needs its own recorded hash | must, core | once | script | value: the file name | verified; only amd64 was run, the arm64 hash was never fetched | same (o) | |
| 8.2 | Xray pinned to one version by the SHA-256 of its zip: v26.11.9. Never older than v26.10.31 | Releases are not signed. The checksum file next to the zip only proves a clean download | must, core | once | script | download on the laptop: the release zip. Value: version and SHA-256 in the tool | full run 24+26; a changed or cut-off zip is refused: lab 26 (E1), lab 24 (note 36) | same (lab) | |
| 8.3 | Install by the tool's own steps: the program under a new name first, then `mv -f`, and the half file removed on a failure. Then check owners and modes with one `stat` call. No installer script from the internet as root, on any release | The installer is the best place for an attacker. `install` straight onto the program file leaves 0 bytes when the disk is full | must, core | once | script | user `xray`, program `/usr/local/bin/xray`, two `geo*.dat` files, folder `/usr/local/etc/xray`, unit `xray.service` | full run 24+26 (minimal images, with `unzip`); standard images: lab 26 (E1), lab 24 (note 36); the new name and `mv`: lab 24 and lab 26, also in the full runs (T39-8, T40-8); the removal of the half file: lab 26 only (T38-20) | the same nine paths, owners and modes, with the first form of the install line (lab). The new line was not run there | |
| 8.4 | Changes to the service only as drop-ins, one file for each purpose | Undo means: delete exactly this file | must, core | once | built-in | folder `/etc/systemd/system/xray.service.d/` | lab 24+26; full run 24+26 | same (lab) | |
| 8.5 | Xray is always started again: `StartLimitIntervalSec=0`, `Restart=always`, a delay that grows from 2 s to 1 min. The tool itself starts it with `systemctl enable xray`, then `systemctl restart xray`, never with `enable --now` | As shipped it gives up after a few failed starts and stays dead. `enable --now` leaves an Xray that already runs as it is, with the old program and the old sandbox | must, core | once | built-in | file `20-restart.conf` | lab 26 (E2), lab 24 (note 36, E2); the file in the full run 24+26; `enable` then `restart`: lab 24 and lab 26, also in the full runs (T39-8, T40-8) | 13: the same file (lab); `enable` then `restart` was not run there. No growing delay on 12: fixed `RestartSec=5s` (v) | |
| 8.6 | Sandbox for Xray, with `CAP_NET_BIND_SERVICE` as its only right. No `PrivateUsers`, no `ProcSubset=pid`. Test every offered feature under it | Xray is the one open program that nobody updates | must, core | once | built-in | file `30-hardening.conf` | lab 24+26, line by line (note 36); full run 24+26; score 1.4 on 26 (E1), on 24 (note 36) and on Debian 13 | same, score `1.4 OK` (lab); bind rules do nothing on 12 (v) | |
| N-071 | Private and link-local addresses closed for Xray, above all the metadata address: `IPAddressDeny=` with four ranges. Never `127.0.0.0/8`. Optional: add `100.64.0.0/10 fc00::/7 fe80::/10` | A second wall behind Xray's own block. A longer list with localhost in it breaks the health check | rec, ext | once | built-in | one line in `30-hardening.conf` | lab 24+26 (IPv4); the longer lists: lab 24+26 (note 36, E3) | read `/etc/resolv.conf` first: no local resolver on ISO installs (v) | |
| N-072 | Xray may open only TCP 443 and UDP: `SocketBindAllow=tcp:443`, `SocketBindAllow=udp`, `SocketBindDeny=any` | On 26.04 and Debian 13 a taken-over Xray cannot open other ports; on 24.04 and Debian 12 the lines do nothing. Without the `udp` line UDP breaks. Where the lines are enforced, a second port in Xray's config stops Xray completely, and `xray run -test` does not see it: every port needs its own `SocketBindAllow=tcp:<port>` line | opt, ext | once | built-in | three lines in `30-hardening.conf` | lab 24+26 with the real service (note 36, E3): enforced on 26.04, not on 24.04; lab 13: enforced (T33-4; note 34, T5.2) | 13: enforced (lab). 12 does nothing (v) | |
| 8.8 | Memory limit for Xray: `MemoryMax=75%` and `MemorySwapMax=0`, always together. Never `MemoryHigh=` | Not needed for one user. It also keeps traffic out of the swap file. `MemoryMax=` alone fills the swap file first. Without the two lines the kernel kills a leaking Xray too, and it comes back | opt, ext | once | built-in | two lines in a drop-in | lab 24 (L3): in force, and the VPN works; under a leak: lab 24+26 (note 36, E6) | same (o) | |
| 7.2 | No memory dumps of Xray: `LimitCORE=0` | A dump would hold the private key. Services write none as shipped | opt, ext | once | built-in | one line in a drop-in | lab 24 (L3) | 12 has the kernel's default (v) | |
| N-073 | Decoy site for REALITY: it will exist for years, and it is not behind a CDN | Site gone means VPN gone. Behind a CDN strangers can use the server as a relay | rec, core | once | human | value: the name of the site. The tool has no default | lab (ns); a dead decoy is seen by the TLS check: lab 26 (E4) | n/a | |
| N-074 | One user ID and one short ID per person. Treat a link like a password | A leaked link can then be taken back alone | rec, core | once | script | values: one user ID, one short ID and one neutral label for each person | lab (ns); taking a link back: lab 24 (L5) | n/a | |
| N-075 | The server makes the secrets: `xray uuid`, `xray x25519`, `xray vlessenc`, a short ID from `/dev/urandom`. Only what the link needs comes back | The private key never travels | rec, core | once | script | values, made on the server under `umask 077` | full run 24+26 | same (lab) | |
| L2-5 | A second run makes no new Xray keys when a config already exists | Else every second run breaks all client links | must, core | ongoing: each run | script | nothing (rule for the code) | lab 26 (D6) | same (o) | |
| 8.10 | Xray keeps no diary: `"access": "none"`, `"loglevel": "warning"`. Never `info`, `debug`, `show` or `xver` | Each of them puts addresses of users on the disk, or sends them to the decoy site | must, core | once | built-in | two config values, and a test in the tool that looks for the five words | lab 24 with real clients (L2) | same (o) | |
| N-076 | No outside service in Xray's config except the decoy: no `dns` section | When a DNS account ends, every connection dies and the server still looks healthy | must, core | once | built-in | nothing | lab 24+26 (first lab round); the config of the full run | same (o) | |
| N-077 | Xray's own block of private addresses stays on: no `allow` rule for private addresses or for everything, and no `dialerProxy` | One such rule switches the block off. In the lab the metadata address then answered to a VPN user | must, core | ongoing: each change | script | nothing (check of the config) | lab 24+26 (IPv4) | same (o) | |
| N-078 | Xray prefers IPv4 for names: `"domainStrategy": "ForceIPv4v6"`. Not on servers without IPv4 | Makes a broken IPv6 harmless | rec, ext | once | built-in | config value | lab (ns, IPv4) | same (o) | |
| N-079 | VPN users cannot reach the server's own public address, except SSH | The firewall does not cover this way in. With another SSH port the gap in the list moves, and an IPv6 address needs its own entry (not run) | opt, ext | once | built-in | one entry at the top of `finalRules`: `{ "action": "block", "ip": [ "<own address>/32" ], "port": "1-21,23-65535" }` | lab (ns); lab 24+26 (note 36, E10): the hole is real, and the entry closes it | same (o) | |
| N-080 | Close outgoing ports 135 to 139 and 445 | Only against an infected Windows computer behind the VPN | opt, ext | once | built-in | one `finalRules` entry | lab (ns) | same (o) | |
| N-081 | Xray looks up no names on the server: `"routeOnly": true` | The provider's name server then sees none. Price: wrong answers of the user's own DNS are no longer repaired | opt, ext | once | built-in | config value | lab (ns) | same (o) | |
| 8.9 | Put a config in place safely: staged as `config.new.json` (the name must end in `.json`), hash compared, `xray run -test` as user `xray`, `mv`, restart. Three clear results: nothing changed, old one restored, needs you | A broken config keeps Xray off while `systemctl restart` returns 0 | must, core | ongoing: each change | script | file `/usr/local/etc/xray/config.json`, 0640 `root:xray` | lab 24+26; lab 26 (E1, E2, E7) | same (o) | |
| N-082 | After every start of Xray: wait up to 30 s for port 443, then the state, then one TLS connection through the own port with a limit of 10 s. Ask twice before saying "no answer in time". curl's exit code 60 in the test of the decoy means that its certificate is not valid, and the VPN works. After a restart a test through the tunnel asks twice | `active` was shown for a hung Xray and for a dead decoy. On a slow machine the port opened 8.6 s after the restart | must, core | ongoing: each change | script | nothing (check) | lab 26 (E4); lab 24 (note 36, E4, E7b); state and port: full run 24+26; the wait for the port: lab 26 (T40-6, T40-8) | the same TLS check (lab); the wait for the port was not run there | |
| N-083 | Fingerprint `chrome` in the client link | The only one that worked in every pair of Xray versions | rec, ext | once | script | value in the client link | lab (pairs of Xray versions) | n/a | |

### Step 13. Clean up, then switch the automatic reboot on

The automatic reboot is the most important single protection of a box that nobody touches, and it is written last so that it cannot hit the running setup. The case that proves it is the kernel hole of October 2026, which could be reached through any open TCP port ([CVE-2026-98432](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/98xxx/CVE-2026-98432.json)). Fixed kernels reached the `-updates` archive on 5 November 2026, 21 days after the hole became public on 15 October, and the `-security` archive on 10 and 11 November ([Launchpad, 24.04](https://launchpad.net/ubuntu/noble/amd64/linux-image-6.8.0-149-generic), [Launchpad, 26.04](https://launchpad.net/ubuntu/resolute/amd64/linux-image-7.0.0-43-generic), [USN-9022-1](https://ubuntu.com/security/notices/USN-9022-1)). A fixed kernel does nothing until the server restarts. The Livepatch notice for the same hole came on 30 November, 20 days after the kernel notice, so Livepatch is no replacement ([LSN-0123-1](https://ubuntu.com/security/notices/LSN-0123-1)).

The second lab round watched the result. On both Ubuntu releases a finished server with old packages installed everything by itself, restarted by itself with the log line `Found /var/run/reboot-required, rebooting`, and came back with the new kernel (lab 24+26, test D5). On Debian 13 the night was simulated by moving the clock forward: the timers started the update services by themselves, the server installed 40 waiting updates with a new kernel, restarted itself, and came back with SSH, the firewall and Xray (lab 13, note 34, T1.3). The servers that the corrected order had made passed the same test on both Ubuntu releases; in these two nights the update services were started by hand and not by their timers (lab 24, T39-9; lab 26, T40-7). The unattended run took about three times as long as the manual upgrade. A timer that is overdue does not start at once, because the timers have random delays. The price of the automatic reboot is two to three short outages a month. The time `now` means right after the daily run. The timers stay as Ubuntu ships them, so the time differs from server to server and no group of servers goes away in the same minute.

```sh
rm -rf /root/<tool>-upload /root/<tool>-rollback.sh; ls -A /root
apt-get clean                                             # not part of the first full run, it ran in the later ones; frees 36 to 111 MB or more
systemctl start apt-daily.timer apt-daily-upgrade.timer
( umask 077; printf 'done=%s\nxray_sha256=%s\n' "$(date +%F)" "$(sha256sum /usr/local/bin/xray | cut -d' ' -f1)" > /root/<tool>-state )
f=/etc/apt/apt.conf.d/52unattended-upgrades-local
grep -q Automatic-Reboot $f || { t=$(mktemp); cat $f - > "$t" <<'END'
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-WithUsers "true";
Unattended-Upgrade::Automatic-Reboot-Time "now";
END
install -o root -g root -m 0644 "$t" $f; rm -f "$t"; }
apt-config dump | grep -E '^Unattended-Upgrade::(Automatic|Allowed|Origins)'      # the three lines, and both lists of origins
```

The leftover check is read-only and runs as root at the start and at the end of every run. Rollback units have a name of their own, `<tool>-rollback`, so that the check can tell them from anything that the tool leaves on purpose.

```sh
systemctl list-timers --all --no-legend '<tool>-rollback*'    # nothing: no rollback is armed
systemctl list-units  --all --no-legend '<tool>-rollback*'    # nothing: none has failed either
systemctl is-active apt-daily.timer; systemctl is-active apt-daily-upgrade.timer      # active, twice; one unit per call
ls -A /run/<tool> 2>/dev/null                                 # nothing: no mark, no lock, no secret
ls -A /etc/sudoers.d                                          # README and 90-<admin>, nothing else
sshd -T -C user=root,host=x,addr=192.0.2.1 | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|allowusers) '
passwd -S root                                                # second field L
test -s /root/.ssh/authorized_keys && echo "root still has keys"
getent passwd ubuntu debian                                   # nothing
ss -Hltn                                                      # only the ports that you expect
iptables -S INPUT | head -1; iptables -S ufw-user-input       # -P INPUT DROP; only the ports that you expect
ip6tables -S INPUT | head -1; ip6tables -S ufw6-user-input    # the same for IPv6
ls -A /root /tmp /var/tmp                                     # compare the names with the list from the start of the run; "empty" is the wrong question
```

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| N-084 | Delete what the setup left behind, and list what stays on purpose: `apt-get clean`, uploads, rolled-back files, old copies of the config. Start the two apt timers again | No secret and no tool file stays by accident | rec, core | once | script | commands | full run 24+26 | same (lab) | |
| N-085 | Remove what the provider sent (first password, scripts) from the disk | Only root can read it, and it is worthless once the password is changed | opt, ext | once | script | command | lab 24+26 | same (o) | |
| N-086 | Leftover check at the start and at the end of each run: rollback timers and units, `/run/<tool>`, sudo files, root's state, the default user, listeners, kernel rules, names in `/root`, `/tmp` and `/var/tmp`, both apt timers `active` | Proves that no timer, temporary rule or open login is left | must, core | ongoing: each run | script | nothing (check) | full run 24+26; after a second run: lab 26 (D6) | same (lab) | |
| 2.7 | Automatic reboot, also with users logged in, at the time `now`: three lines, appended as the very last change to a file | Without it a fixed kernel never starts to work | must, core | once | built-in | three lines in `52unattended-upgrades-local` | full run 24+26; both servers restarted themselves (D5; again T39-9, T40-7); lab 13 (note 34, T1.3) | the same three lines: the server restarted itself in the simulated night (lab) | |
| L2-8 | `sync` at the end of the setup | ufw writes `user.rules` without forcing it to the disk | opt, ext | once | script | command | run in the later full runs: lab 13 (T33-4), lab 24 (T39-8), lab 26 (T40-8). Whether it is needed was not tested (a suggestion of note 29) | same (lab) | |

### Step 14. The last restart, and one look at everything

The last restart is the only one with a witness. About 120 to 180 restarts follow without one. Some faults show only here: a file system that stays read-only, a kernel value that the boot service skipped, a firewall file that could not be loaded. After the restart the tool runs the whole status check of the later section and prints a last screen with two dates. Ubuntu 24.04 gets security updates until 31 May 2029 and Ubuntu 26.04 until 29 May 2031 ([Ubuntu release cycle](https://ubuntu.com/about/release-cycle)); Debian 13 gets them until 9 August 2028 and long-term support until 30 June 2030 ([Debian](https://www.debian.org/releases/trixie/)). The "rebuild by" date is much earlier: six months after the setup, because Xray ages first.

```text
This server looks after itself. It installs security updates every day and
restarts itself when needed, about two or three times a month, for a minute or two.

It does not last for ever:
  Rebuild it by:          <date>   The VPN program is not updated, on purpose.
  Security updates end:   <date>   After that day the server looks healthy,
                                   but it is not safe any more.

If the VPN stops working:
  1. Try it from another network.
  2. Restart the server in your provider's panel and wait five minutes.
  3. Still dead? Run this tool on a new server and delete the old one.

Keep your VPN apps up to date. Do not update the VPN program on the server.
Read your provider's mails and answer them the same day.

Open to the internet: 22/tcp (keys only), 443/tcp. Accounts that can log in: <admin>.
Nothing temporary is left.
```

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| 11.1b | Last restart, then all effects again: `timeout 300 systemctl is-system-running --wait`, `/` is `rw`, swap, kernel values read back, failed units, firewall, Xray | The only restart with a witness. Some faults show only here | must, core | once | script | nothing (check) | full run 24+26 | same (lab) | |
| 5.6 | The clock is in step: `timedatectl show -p NTPSynchronized --value` prints `yes`. Never set `maxTimeDiff` in Xray | A clock that runs two days behind already stops `apt-get update` | must, core | once | built-in | nothing (check) | lab 24+26; the slow clock: lab 24 (note 32) | timesyncd, active in the image (lab). The lab had no time server, so `yes` was never seen | |
| 7.1 | AppArmor is on | The shipped protection stays | must, core | once | built-in | nothing (check) | lab 24+26 | on (lab) | |
| 4.13 | What listens? Only SSH and 443 on the network | Catches the tool's own mistakes | must, core | ongoing: each run | script | nothing (check: `ss -H -tulpn`) | full run 24+26 (in the status check) | port 5355 is open as shipped, until the file of row N-050 is there (lab) | |
| N-087 | Probe from outside: SSH and 443 answer, one other port stays silent | The only test that also sees the provider's firewall | must, core | once | script | nothing (check from the laptop) | lab (ns); not possible in the full run through the lab's port forward | n/a | |
| 9.20 | TLS test through the own port with the decoy's name. Only if it fails twice: the same test directly to the decoy | The only check on the server that notices a hung Xray or a dead decoy | must, core | ongoing: each run | script | nothing (check, `curl`) | lab 24+26 (first lab round); lab 26 (E4); lab 24 (note 36, E4); one false alarm on a starved machine (note 32) | same (lab) | |
| N-088 | All installed packages get free security updates: `pro api u.pro.packages.summary.v1` | Nothing from `universe` by accident | opt, ext | once | script | nothing (check) | lab 24+26 | – | |
| 12.2 | Give the server an end: a "rebuild by" date six months after the setup, at the latest one month before the end of the release, and the end of the release itself | Xray ages first, because nobody updates it. Rebuild, do not upgrade in place | must, core | once | script, human | value: two dates, in the final report and in the state file | verified (the dates) | column 7 of `debian.csv`: 13 until 2030-06-30 (lab), 12 until 2028-06-30 (v) | |
| N-089 | Put the "rebuild by" month into the name of the client link. Never the tool's name | The one place where the user of a forgotten box still looks | rec, core | once | script | value: the month in the name of the client link | own | n/a | |
| N-090 | Say that the hosting account is a master key | Nothing on the server stops the panel | rec, ext | once | script | text for the final report | inference | n/a | |
| N-091 | Tell the people who get a link who can see what | An honest form of "no logs" | rec, ext | once | human | text for the people who get a link | inference | n/a | |

### Step S. The status check that the admin runs later

Nothing in this step runs by itself, and nothing of it stays on the server. The check is one shell script that the tool sends on stdin. It prints facts as `key=value` lines and judges nothing; the tool judges on the admin's machine. The first line is `status_format=1` and the last is `end=1`, so a cut-off answer is seen. The tool runs the same script after the last restart of the setup, so it is also the acceptance test of the whole run. In the first lab round each of 21 injected faults changed only its own lines, on 24.04 and on 26.04. In the second round the script ran in the full run and after the unattended night, and it was right every time (tests D2, D5 and D7). The later rounds changed three of its lines, which are explained below the tables. With them it ran in the corrected full runs on both Ubuntu releases, and every line had the form `key=value` (lab 24, T39-8; lab 26, T40-8).

```sh
# status.sh: read-only. Prints facts as key=value, judges nothing. Needs root.
# usage from the admin's machine:  ssh <alias> 'sudo -n sh -s' < status.sh
admin='<admin>'; decoy='<decoy>'; target='<decoy>:443'; since='@<time of last check>'   # <- filled in by the tool
export LC_ALL=C PATH=/usr/sbin:/usr/bin:/sbin:/bin
p() { printf '%s=%s\n' "$1" "$(printf '%s' "$2" | tr '\n' ';')"; }
now=$(date +%s); days() { [ -n "$1" ] && echo $(( (now - $1) / 86400 )) || echo unknown; }
mt() { stat -c %Y "$1" 2>/dev/null; }
. /etc/os-release
p status_format 1
p now "$now"
p release "$ID $VERSION_ID"
# 1 updates arrive
l=$(for f in /var/lib/apt/lists/*-security_*Release; do d=$(grep -m1 '^Date:' "$f" 2>/dev/null | cut -d' ' -f2-); [ -n "$d" ] && date -d "$d" +%s; done | sort -n | tail -n1)
p security_list_age_days "$(days "$l")"
# 2 updates get installed
p upgrade_run_age_days "$(days "$(mt /var/lib/apt/periodic/upgrade-stamp)")"
p kept_back "$(cat /var/lib/unattended-upgrades/kept-back 2>/dev/null)"
p dpkg_audit "$(dpkg --audit 2>&1 | grep -c .)"
p dpkg_interrupted "$(ls -A /var/lib/dpkg/updates | grep -c .)"
# 3 reboots happen
p reboot_waiting_days "$([ -e /run/reboot-required ] && days "$(mt /run/reboot-required)" || echo no)"
p uptime_days "$(( $(cut -d. -f1 /proc/uptime) / 86400 ))"
p kernel_running "$(uname -r)"
p kernel_newest "$(linux-version list | linux-version sort | tail -n1)"
# 4 end of support
c=6; [ "$ID" = debian ] && c=7
e=$(awk -F, -v c="$VERSION_CODENAME" -v k=$c '$3==c{print $k}' "/usr/share/distro-info/$ID.csv" 2>/dev/null)
p support_ends "$e"
p support_days_left "$([ -n "$e" ] && echo $(( ($(date -d "$e" +%s) - now) / 86400 )) || echo unknown)"
# 5 Xray runs
systemctl show xray -p LoadState -p ActiveState -p SubState -p UnitFileState -p NeedDaemonReload -p NRestarts | sed 's/^/xray_/'
pid=$(systemctl show xray -p MainPID --value); [ "$pid" -gt 0 ] 2>/dev/null && run=/proc/$pid/exe || run=
p xray_sha256 "$(sha256sum /usr/local/bin/xray 2>/dev/null | cut -d" " -f1)"
p xray_running_sha256 "$([ -n "$run" ] && sha256sum "$run" | cut -d" " -f1)"
# 6 Xray answers: TLS through the own port with the decoy's name
tls() { curl -s -o /dev/null --max-time 10 "$@" -w '%{time_appconnect} %{ssl_verify_result} %{exitcode}'; }
a=$(tls --resolve "$decoy:443:127.0.0.1" "https://$decoy/"); p xray_tls "$a"
case $a in 0.000000*) p decoy_tls "$(tls --connect-to "$decoy:443:$target" "https://$decoy/")";; esac
# 7 firewall, as the kernel has it
for t in iptables:ufw ip6tables:ufw6; do i=${t%%:*}; u=${t##*:}
  p "${i}_input" "$($i -S INPUT 2>/dev/null)"
  p "${i}_open" "$($i -S "$u-user-input" 2>/dev/null | sed -n 's/^-A [^ ]* -p \([a-z]*\) .*--dport \([0-9:]*\) -j \(.*\)$/\1\/\2 \3/p' | sort)"
done
p ufw_next_boot "$(sed -n 's/^ENABLED=//p' /etc/ufw/ufw.conf)"
# 8 sshd, effective
for u in "$admin" root; do p "sshd_$u" "$(timeout 10 sshd -T -C "user=$u,host=x,addr=192.0.2.1" 2>&1 | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|authenticationmethods|allowusers|authorizedkeysfile|authorizedkeyscommand|trustedusercakeys|permitemptypasswords) ' | sort)"; done
p cloud_init "$(command -v cloud-init >/dev/null || { echo absent; exit; }; [ -e /etc/cloud/cloud-init.disabled ] && echo off || echo ON)"
# 9 who can get in
p uid0 "$(awk -F: '$3==0{print $1}' /etc/passwd)"
p password_set "$(awk -F: '$2 !~ /^[!*]/{print $1}' /etc/shadow)"
p sudo_rules "$(ls -A /etc/sudoers.d)"
getent passwd | while IFS=: read -r n _ _ _ _ h s; do for k in "$h/.ssh/authorized_keys" "$h/.ssh/authorized_keys2"; do [ -s "$k" ] && ssh-keygen -lf "$k" | while read -r _ f _; do echo "key=$n $f"; done; done; done
p preload "$(cat /etc/ld.so.preload 2>/dev/null)"
# 10 logins since the last check
journalctl -q --no-pager -o cat -u ssh.service --since "$since" -g '^Accepted [a-z/-]+ for ' | awk '{print $2,$4,$6,$NF}' | sort | uniq -c | sed 's/^ */login=/'
p log_starts "$(journalctl -q --no-pager -o short-unix 2>/dev/null | head -n1 | cut -d. -f1)"
# 11 listeners that are not on loopback
ss -H -tulpn | awk '$5 !~ /^(127\.|\[::1\])/ {n=$5; sub(/.*:/,"",n); u=$7; sub(/^users:\(\("/,"",u); sub(/".*/,"",u); print "listen=" $1 "/" n " " u}' | sort -u
p mptcp_listeners "$(ss -H -ltnie | grep -c tcp-ulp-mptcp)"
# 12 room
p disk_used "$(df -P / | awk 'NR==2{print $5}')"
p inodes_used "$(df -Pi / | awk 'NR==2{print $5}')"
p mem_available_mb "$(awk '/^MemAvailable/{print int($2/1024)}' /proc/meminfo)"
p swap_total_mb "$(awk '/^SwapTotal/{print int($2/1024)}' /proc/meminfo)"
p oom_kills "$(awk '/^oom_kill /{print $2}' /proc/vmstat)"
# 13 clock
p ntp_synced "$(timedatectl show -p NTPSynchronized --value)"
# 14 failed units
p failed_units "$(systemctl list-units --state=failed --plain --no-legend --no-pager | awk '{print $1}')"
# 15 odd signs: load, busiest programs, traffic since boot
p load "$(cut -d' ' -f1-3 /proc/loadavg) cpus $(nproc)"
p busiest "$(ps -eo times=,user=,comm= --sort=-times | head -n3 | awk '{print $1"s "$2" "$3}')"
i=$(ip -o route show default | awk '{print $5; exit}')
p traffic_gb "$([ -n "$i" ] && awk '{printf "%.1f ", $1/1e9}' "/sys/class/net/$i/statistics/rx_bytes" "/sys/class/net/$i/statistics/tx_bytes")"
# 16 Xray's sandbox as the running process has it, and the switches of the automatic updates
pid=$(systemctl show xray -p MainPID --value); p xray_process "$(grep -E '^(Uid|CapEff|NoNewPrivs|Seccomp):' "/proc/$pid/status" 2>/dev/null | tr -s '\t' ' ')"
p apt_switches "$(apt-config dump | sed -nE 's/^(APT::Periodic::[A-Za-z-]+|Unattended-Upgrade::Automatic-Reboot[A-Za-z-]*) "(.*)";$/\1 \2/p')"
p end 1
```

The limits in the next table are proposals of the notes. The firewall lines of this script are the short form. They are blind in four broken states, so the tool also runs the joined firewall check of step 7 (lab 24, test C1).

| Group | Keys | Healthy | If not |
|---|---|---|---|
| Login | the login works and the host key is the pinned one | yes | no answer: the provider's panel. Another key: stop |
| Updates arrive | `security_list_age_days` | up to 7 | no updates arrive |
| Updates get installed | `upgrade_run_age_days`, `kept_back`, `dpkg_audit`, `dpkg_interrupted` | up to 3, empty, 0, 0 | updates have stopped |
| Restarts happen | `reboot_waiting_days`, `uptime_days`, `kernel_running` and `kernel_newest` | `no` or up to 2; up to 40; equal | the automatic reboot is broken |
| Support | `support_days_left`, and the tool's own "rebuild by" date | above 180; date not passed | rebuild |
| Xray unit | the six `xray_…` lines | `loaded`, `active`, `running`, `enabled`, `NeedDaemonReload=no`, `NRestarts` 0 or small | read `journalctl -u xray` |
| Xray answers | `xray_tls`, `decoy_tls` | first number above 0 and second number 0 | see the rules below |
| Xray version | `xray_sha256`, `xray_running_sha256` | both equal the tool's pin | another program file, or a restart is missing |
| Xray's sandbox | `xray_process`, judged only when port 443 listens | the numbers behind `Uid` are not 0; `CapEff: 0000000000000400`; `NoNewPrivs: 1`; `Seccomp: 2` | the running Xray does not have its sandbox, or runs as root |
| Update switches | `apt_switches` | both `APT::Periodic` values `always`; `AutocleanInterval 7`; the three `Automatic-Reboot` values `true`, `true`, `now` | the daily update or the automatic reboot is switched off |
| Firewall | `iptables_input`, `iptables_open`, the IPv6 pair, `ufw_next_boot` | policy `DROP` and ufw's six jumps; only the expected ports; `yes` | open, closed, or a foreign rule |
| sshd | `sshd_<admin>`, `sshd_root`, `cloud_init` | as the tool set them; `off` or `absent` | password login is back |
| Access | `uid0`, `password_set`, `sudo_rules`, `key`, `preload` | `root`; empty; the tool's own file; own fingerprints; empty | unknown access |
| Logins | `login`, `log_starts` | only own fingerprints | an unknown key or address |
| Listeners | `listen`, `mptcp_listeners` | 22 sshd, 443 xray, udp 68 systemd-networkd; 0 | an unknown program |
| Room | `disk_used`, `inodes_used`, `mem_available_mb`, `oom_kills` | under 90 %, under 90 %, above 50, 0 | a hint, no alarm |
| Rest | `failed_units`, `now`, `ntp_synced`, `load`, `busiest`, `traffic_gb` | empty; within 60 s of the laptop's clock; `yes`; load below the number of CPUs | a hint, no alarm |

The second lab round added rules for the judge. `upgrade_run_age_days=unknown` is normal until the first daily run. In `xray_tls=<seconds> 0 <number>` only the first two values count: the third was 16, 55 and 56 after a good handshake. `0.000000` with a third value of 7 means that nobody listens. `0.000000` with 28 and a good `decoy_tls` means that Xray hangs. When `decoy_tls` fails too, the decoy or the server's own internet access is dead, and a restart does not help. There is one exception: when `decoy_tls` ends with curl's exit code 60, the decoy's certificate is not valid, and the VPN still works (lab 24 and lab 26, note 36). One timeout is no proof: on overloaded lab machines a healthy Xray and a healthy decoy were called dead once on each release, so the tool asks a second time before it says "dead". On 24.04 a line `listen=udp/<random port> systemd-timesyn` can show for about 90 seconds after a start. Port 22 belongs to `systemd` until the first login after a boot and to `sshd` afterwards. The units `snapd.seeded.service` and `snapd.service` on 24.04, and `fwupd-refresh.service` and `user@0.service` on 26.04, were seen as failed on healthy servers. So were `snapd.service` on 26.04 and, on an overloaded lab machine, `networkd-dispatcher.service` and `user@<uid>.service`; all three were time-outs of a very slow machine. So a gate looks at the units that matter and not at the word `degraded`. `xray_process` is judged only when port 443 listens: in the first seconds of a start the process is still a helper of systemd, and the line shows `Uid` 0 with all rights, so a check that comes too early calls a healthy Xray "root without a sandbox" (lab 24, lab 26). When Xray is stopped, the line is `xray_process=` with nothing behind it. On Debian 13 the two kernel lines are enough: `uname -r` shows the version there, and every kernel update has a name of its own, also a second build of the same version (lab 13, note 34, T1.3). On Debian 12 a new build can keep the same name, so there the tool would compare `uname -v` with the version of the installed kernel package (verified, not run). On Debian 13 a line `login=1 publickey root` can also show after the setup. It is the admin's own first try as root: sshd accepts the key there and then only prints the message about the user `debian` (lab 13, T33-4).

The tool treats every answer as hostile input. It keeps printable ASCII only, limits the size to 64 KB, sets a time limit, and never builds a command from an answer. Without root the firewall, sshd, password, key and login lines are missing, and then the tool says "could not check", never "fine". The check is made for accidents and ageing. It is no proof against a takeover, because root can fake every line. It reports and repairs nothing. Its advice stays short: restart once, else rebuild.

The first version of the check had two holes. On a 24.04 server with injected faults it saw stopped updates, package lists that were 90 days old and an unknown listener, but it did not see Xray running as root without its sandbox, and it did not see a switched-off automatic reboot on the day of the fault (lab 24, note 32). The last two lines of the script, `xray_process` and `apt_switches`, close both holes. A healthy server prints:

```text
xray_process=Uid: 991 991 991 991;CapEff: 0000000000000400;NoNewPrivs: 1;Seccomp: 2
apt_switches=APT::Periodic::Update-Package-Lists always;APT::Periodic::Unattended-Upgrade always;APT::Periodic::AutocleanInterval 7;Unattended-Upgrade::Automatic-Reboot true;Unattended-Upgrade::Automatic-Reboot-WithUsers true;Unattended-Upgrade::Automatic-Reboot-Time now
```

- **Why `/proc` and not `systemctl show`.** A line like `systemctl show xray -p User -p NoNewPrivileges -p ProtectSystem` prints what the unit files say, not what the running process has. With a weakened Xray whose files were repaired but which was not restarted, it said `xray`, `yes`, `strict`, and the process still ran as root without its filter (lab 26, T38-8). `/proc/<pid>/status` shows the process. The number behind `Uid` differs from server to server.
- **Multipath TCP.** The first form of that line, `ss -M -H -l -n | grep -c .`, always prints 0 on 24.04, even with such a listener open, because the kernel module that `ss -M` needs is not in a cloud image. The line with `tcp-ulp-mptcp` is right on 24.04 and on 26.04 (lab 24+26, note 36, test E5).
- **The form.** The script prints `key=value` lines and nothing else. A bare `apt-config` line or a bare `grep` on `/proc/<pid>/status` would break that: their lines have no `=`, the second prints tab characters, and it prints an error when Xray is stopped.
- **Where the three lines ran.** As printed here: on 24.04, with Xray running and stopped, and in the full run (lab 24, T39-6 and T39-8). On 26.04 the same facts ran in a slightly other form, with `grep -s` in place of `2>/dev/null` and with a plain `grep -E` in place of the `sed`, which prints the values with their quote marks (lab 26, T38-8, T40-6, T40-8). The `sed` form was checked against the saved output of that 26.04 server, not run on it. On Debian 13 the script of the first version ran unchanged and was right. The three changed lines were not run there; the values that they read were looked at by hand and were the healthy ones (lab 13, T33-4).

A firewall whose rules in the kernel were emptied is healed by step 7 itself: with its new order the tool simply runs that step again. The longer block below is for damage in ufw's own files. It healed every damaged state in which it was run, in both address families, and "healed" means that the full text of `iptables -S` and `ip6tables -S` was the same as after a first start. That was shown on 24.04 in the second lab round and again after three kinds of damage at once, from nine damaged states on Debian 13 and from four on 26.04 (lab 24, test C1 and T37-4; lab 13, note 34, T3.2 and T3.3; lab 26, T38-9 and T38-14). The rollback of step 7 is armed before the first line. `ufw-init flush-all` removes every iptables rule on the server and leaves three empty nft tables until the next boot; on a box that only runs the proxy that is harmless. On Debian 12 the path is `/lib/ufw/ufw-init`.

```sh
/usr/lib/ufw/ufw-init flush-all                  # opens everything for some seconds, SSH sessions go on
sed -i 's/^IPV6=.*/IPV6=yes/' /etc/default/ufw   # "ufw reset" does not touch this file
ufw --force reset                                # the package's own rule files again, ufw off
ufw default deny incoming
ufw default allow outgoing
ufw allow <ssh-port>/tcp
ufw allow 443/tcp
ufw reject out 25/tcp                            # was missing in the first version of this block
ufw --force enable                               # never trust its exit status, run the check
rm -f /etc/ufw/*.rules.20*                       # copies left by "reset"
```

The first version of this block did not write `ufw reject out 25/tcp` again. `ufw --force reset` empties ufw's rule files, so after a repair the rule against outgoing mail was gone in both address families, on all three releases, and the check script still printed `OK`, because it reads only the incoming side. So after a repair the tool also runs the check for that rule from step 7: `iptables -S ufw-user-output | grep -- '--dport 25 '`, and the same line with `ip6tables` and `ufw6-user-output`. Each must print the rule. This matters only if the tool wrote that rule (row 4.21). `ufw logging off` survives the repair, because `reset` does not touch `ufw.conf`. The block writes the two `allow` rules without their comments, so ufw's rule files differ from those of step 7 in the comment text, and the rules in the kernel are the same.

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| N-092 | One read-only command that checks everything and changes nothing. The tool uses it after each step and in step 14, the admin uses it later | No unit and no third party is needed. The tool needs these checks for itself anyway | must, core | ongoing: each run | script | nothing on the server (a script on stdin) | lab 24+26 (21 faults, first lab round); full run 24+26; lab 24+26 (D7); with the three corrected lines: the full runs T39-8 and T40-8; the first version unchanged on Debian 13 (T33-4) | the first version of the script ran unchanged and was right (lab). Its three corrected lines were not run there | |
| N-093 | Treat the server's answers as hostile input: printable ASCII only, a size limit of 64 KB, a time limit of 120 s, never run anything from an answer | A taken-over server answers what it likes | must, core | ongoing: each run | script | nothing (rule for the code) | own (the rule); the time limit: lab 24+26 (D7), too short on the most overloaded machine (note 32) | n/a | |
| 9.12 | Do updates really run? The security list is not older than 7 days, the stamps not older than 3 days, `kept-back` is empty, `dpkg --audit` prints nothing | Logs and exit codes look fine when updates have stopped. The date of the list is the best single check | must, core | ongoing: each run | script | nothing (check) | lab 24+26; seen with injected faults: lab 24 (note 32) | same files (v) | |
| L2-6 | Two more lines in the status check: `xray_process`, read from `/proc/<pid>/status`, and `apt_switches`. Judge `xray_process` only when port 443 listens | The check did not see Xray as root, nor a switched-off reboot. `systemctl show` prints what the unit files say, not what the running process has | rec, ext | ongoing: each run | script | nothing (check) | the hole: lab 24 (note 32); the two lines as printed: lab 24 (T39-6, T39-8); in a slightly other form: lab 26 (T38-8, T40-6, T40-8) | not run there in this form. A first form with `systemctl show` ran and said `xray`, `yes`, `strict` (lab) | |
| N-094 | The running kernel is not older than 60 days (`uname -v`) | One sign that covers most silent faults | rec, ext | ongoing: each run | script | nothing (check, no root) | lab 24+26; the limit: own | 13: `uname -r` shows the version, and every kernel update has a name of its own, so "running equals newest" is enough (lab). 12: `uname -r` hides the version (v) | |
| 9.11 | A restart is pending for more than 2 days: `/run/reboot-required` | Only an old flag is a fault. Then the automatic reboot itself is broken | rec, ext | ongoing: each run | script | nothing (check) | lab 24+26 | same file (lab) | |
| 9.9 | No failed units, and Xray answers (the TLS test of 9.20) | The effect counts, not the word `active` | rec, ext | ongoing: each run | script | nothing (check) | lab 24+26; lab 26 (E4) | same (v) | |
| 9.15 | Drift: the values of sshd, root locked, no default user, files as the tool wrote them | Most useful after a restore or a move by the provider | rec, ext | ongoing: each run | script | nothing (check against what the tool writes) | lab 24+26 | same (o) | |
| N-095 | Show the days to the end of the release, warn below 180 | After the end, updates go on "succeeding" | rec, ext | ongoing: each run | script | nothing (date from `/usr/share/distro-info/`) | lab 24+26 | column 7 of `debian.csv`: the script printed `support_ends=2030-06-30` (lab) | |
| 9.18 | Say when this server runs an older Xray than the tool would install today | The answer is a new server. No timer on the server | opt, ext | ongoing: each run | script | nothing (compare the hash with the tool's own pin) | lab 24+26 | same (o) | |
| N-096 | Repair of a damaged firewall, with the rollback armed: `ufw-init flush-all`, `ufw --force reset`, the four rules and `ufw reject out 25/tcp`, `ufw --force enable`, then the joined check and the check for port 25. For emptied rules alone, step 7 run again is enough | The usual advice locks the owner out. Without the line for port 25 the repair drops that rule, and the check still prints `OK` | rec, ext | ongoing: when needed | script | commands | lab 24 (C1, T37-4); lab 26 (T38-9, T38-14); lab 13 (note 34, T3.2 and T3.3: nine damaged states) | 13 same path (lab), 12 `/lib/ufw/ufw-init` (v) | |
| N-097 | Fresh package lists when an update looks stuck: `rm -rf /var/lib/apt/lists/*`, then the refresh | A damaged list blocks every later update | opt, ext | ongoing: when needed | script | command | verified | same (v) | |

### Step L. Later: what only a person can do or decide

No server-side mechanism can take over these rows. Most of them cost nothing until the day when something happens. "Patch now" is for an admin who has read the news about a hole that is being used. It is the same upgrade as in step 9, with the restart guard of step 11, and it was lab-tested as single steps, on Debian 13 too. Ubuntu's page for a CVE names the fixed versions and often a mitigation ([Ubuntu CVE page](https://ubuntu.com/security/CVE-2026-98432)). For a throwaway box there is a second honest answer: switch it off until the fix is there.

```sh
sudo env DEBIAN_FRONTEND=noninteractive dpkg --force-confdef --force-confold --configure -a
sudo dpkg --audit                                          # prints nothing. If it names packages: the reinstall of step 6
sudo apt-get --error-on=any update                         # repeat until it returns 0
sudo env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -y -o DPkg::Lock::Timeout=600 -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade </dev/null
test -e /run/reboot-required && sudo systemctl reboot      # after the boot image check of step 10. The safer form is the restart line of step 11
```

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| 12.7 | Read the provider's mails about money and abuse, and answer the same day | The only duty that nothing can take over | must, core | ongoing | human | text: one sentence at the end of the setup | verified | n/a | |
| N-098 | If the provider has a free CPU alert, switch it on | One minute. The only sign of a takeover that comes from outside | rec, ext | once | human | nothing | verified | n/a | |
| 12.6 | The VPN is dead and the status check is fine: blocked address, old client or wrong link. Restart the server once in the panel, then build a new one | The user notices it. Nothing on the server can | must, core | ongoing: when it happens | human | nothing | own; a server cannot see that a client has an old or wrong link: lab 24+26 (note 36, E9) | n/a | |
| 10.3 | The way back is a new server from the tool. No drill: the rebuild on the date of 12.2 is the drill | A box without data needs no restore | must, core | ongoing: when needed | script | nothing | lab in parts | same (o) | |
| N-099 | After a suspected takeover: new server, new keys, new links. Repair nothing, reuse nothing | Root can fake every check | must, core | ongoing: when it happens | human | nothing | inference | n/a | |
| N-100 | The host key has changed: stop, and compare it on the console again | With 3.1 and 5.13 in place this does not happen by itself | must, core | ongoing: when it happens | human | nothing | lab 26 | n/a | |
| N-101 | Never make a second server from a snapshot of the first. Run the tool again | Both would share the host keys and all secrets, and the copy may start without a network | must, core | ongoing | human | nothing | lab 24 (C4): a copy with another network card had no network; own (keys); 26.04 not reached | same (o) | |
| 10.2 | "Keep keys": the old links work again after a rebuild on the same address. Never after a suspected break-in | One file instead of a backup of `/etc`. With new keys every old link is refused | opt, off, ext | once | script | one file on the laptop: `config.json`, 0600, on request | lab 24+26 (first lab round); the whole rebuild: from 24.04 to a new 24.04 and to a new 26.04, the old link worked at once (note 36, E9) | same (o) | |
| N-102 | Take back the link of one person | Everybody is cut off for some seconds | rec, ext | ongoing: when needed | script | `config.json` without that ID | lab (ns); lab 24 (L5) | same (o) | |
| 12.3 | "Patch now", for people who have read the news: `full-upgrade`, never `unattended-upgrade` | The other answer: switch the box off until the fix is there | opt, ext | ongoing: when needed | human | command in the documentation | lab 24+26 and lab 13 (single steps) | same: the same lines ran there as steps 6, 9 and 11 (lab) | |
| N-103 | An Xray upgrade on the running server | It resets permissions, cuts everybody off and can lock out old apps | opt, off, ext | ongoing: when needed | human, script | nothing by default (no such command, and never a timer) | lab 24+26 | same (o) | |
| N-104 | Grow the disk by hand after a change of the plan: look at `lsblk`, then `growpart /dev/<disk> <number>` and `resize2fs /dev/<partition>` | Only needed because cloud-init is off | opt, ext | ongoing: when needed | human | command in the documentation | own; the tools are in the image | same (o) | |
| N-105 | Close SSH in the provider's panel after the setup | Only with a stateful firewall. Better than an SSH rule in ufw, because the panel stays reachable | opt, ext | ongoing: when needed | human | nothing | own | n/a | |

### Step T. Teardown

"Delete" in the panel is what counts. A stopped server is still billed at most providers; one of them writes: "We will bill you for your servers until you delete them, independent of their state" ([Hetzner billing FAQ](https://docs.hetzner.com/cloud/billing/faq/)). Wiping secrets first is not needed where every server gets new keys and is deleted at once. It is worth a minute where the server lives on for days or weeks after the cancellation, as with a monthly contract. The commands take the VPN down, so they must not run over a connection that goes through this VPN. `find` is used and not `rm` with a star, because the admin's shell cannot read the closed folder and `rm -f` would then delete nothing without a word (lab-tested, first round). At a provider whose watchdog starts a server again after a power-off, the admin switches it off in the panel in place of the last line.

```sh
# on the server, optional
sudo systemctl disable --now xray
sudo find /usr/local/etc/xray -type f -delete
sudo swapoff -a && sudo rm -f /swapfile
sudo fstrim -a
sudo ls -A /usr/local/etc/xray/; sudo ss -Htln '( sport = :443 )'     # both print nothing
sudo systemctl poweroff

# on the admin's machine
ssh -F ~/.ssh/jerry/config -O exit <alias>                            # close the shared connection first
# then delete the entry in ~/.ssh/jerry/config, the pin ~/.ssh/jerry/known_hosts.d/<alias>,
# the kept config.json, the saved link, the state file and the run log of this server
ssh -F ~/.ssh/jerry/config -G <alias> | grep '^hostname'              # prints the alias itself, no address
```

The person's part takes about ten minutes (an estimate of the notes). The admin tells everybody who has a link to delete the profile, because an old link keeps calling the next owner of the address: in the lab the new owner saw the user's address, the time and the decoy's name again and again, but could not take over the tunnel. Then the admin deletes the server, not "stop" and not "power off", and looks at the lists of volumes, addresses, snapshots and backups, each on its own page. A monthly contract is cancelled in time, and cancelling does not switch the server off. DNS names that point to the address are deleted on the same day, because the next owner of the address could get a valid certificate for such a name. What was made only for this server goes too: an API token, the SSH key in the panel, a firewall in the panel, and the DNS profile of a server that the tool's first version set up. The next bill is the only proof that nothing was left behind.

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| N-106 | Tell the users, and delete the profile in every client | An old link keeps calling the next owner of the address | must, core | once | human | text | lab (ns) | n/a | |
| N-107 | Delete the server, do not stop it. Then addresses, volumes, snapshots and backups | A stopped server is billed at most providers | must, core | once | human | text: a list | verified | n/a | |
| N-108 | Delete DNS names that point to the address | The next owner could get a certificate for that name | must if there is one, core | once | human | nothing | own | n/a | |
| N-109 | Delete keys and config on the server before it goes | Only worth it where the server lives on after the cancellation | opt, ext | once | script | commands | lab in parts; not reached again (L4) | same (o) | |
| 8.12 | Remove Xray from a server that goes on living, then `userdel xray` | A clean end for a server that gets another job | opt, ext | once | script | commands | lab 24+26 | same (o) | |
| N-110 | The local side: host entry, pin, keys, link, state file, log. `ssh -O exit` first | Possible because the tool owns its files | rec, ext | once | script | commands on the laptop | lab in parts | n/a | |

### Rules R. In force in every step

These rows have no step of their own. Each one is a rule for the code or a part of every call. The second lab round changed two of them. Writing a file with `sudo install … /dev/stdin <file>` fails on 26.04 when the file already exists, so the pattern is a temporary file in the same folder and then `mv`; the line below worked twice in a row (lab 26, test B7). And a second run on a finished server changed one file only, `/etc/shadow-`, the backup file of the password tools. That was first shown for steps 3, 4, 5, 7, 8 and 13 on 26.04 (lab 26, test D6). Later nearly the whole order ran a second time on both Ubuntu releases, with steps 7 and 12 in it, and steps 3 to 10 and 13 ran again on Debian 13. The result was the same each time (lab 24, T39-4; lab 26, T40-4; lab 13, T33-7). The exit codes that mean "already done" were 9 for `useradd`, 6 for `userdel`, 2 for `pkill` and 1 for `systemctl reset-failed`. Two things happen in a second run although no file changes. Step 12 restarts Xray once, and a client that used the server in the last minutes loses its first request (lab 24, T39-4). And step 7 loads the firewall again, which leaves the server without firewall rules twice for some seconds; step 7 says what that costs.

```sh
sudo -n sh -c 'umask 077; f=$(mktemp /root/.t.XXXXXX) && cat > $f && chmod 0600 $f && mv -f $f /root/t'      # the content comes on stdin
```

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| N-111 | Keep the order of the steps: the doors close before the long upgrade, secrets come last, the automatic reboot is the very last change | A swapped order opens a window or hits the running setup | must, core | ongoing: each run | script | nothing (order) | full run 24+26 (D2, D5); the corrected order in one go: lab 13 (T33-14), lab 24 (T39-8), lab 26 (T40-8) | the same order, in three full runs (lab). Two rows weigh more there: the name lookup before apt, and the sulogin files before the root lock | |
| 3.19 | Wait politely: ask port 22 at most every 5 s, stop after two refused logins, then wait 30 to 60 s | 26.04 blocks an address for a while after refused logins, and that can be the admin's own | must, core | ongoing: each call | script | value: waiting times | lab 26 (the penalties, first lab round) | the penalties are on in 13, and three refused logins in a row did not trigger one in the slow lab (lab). None on 12 (v) | |
| N-112 | The same protective `ssh` options on every call, and stdin closed | One forgotten option is one open way | must, core | ongoing: each call | script | nothing (options) | verified; closed stdin: lab (client) | n/a | |
| N-113 | A hard time limit of the tool's own around every `ssh`, for the whole process group | `ConnectTimeout` ends at the first line of the server. A ban makes the client hang, not fail | must, core | ongoing: each call | script | value: seconds | lab (client); not reached again (B8) | n/a | |
| N-114 | A time limit on the server's side too: `sudo -n timeout -k 10 <seconds> <command>` | Killing the local `ssh` can leave the remote command running | rec, ext | ongoing: each call | script | nothing (prefix) | lab 24+26 (first lab round); what stays after a killed `ssh`: not reached (B7) | same (o) | |
| N-115 | Read ssh's error text and keep it apart. Exit code 255 means "outcome unknown": check before you repeat | 255 has three meanings | must, core | ongoing: each call | script | nothing | lab (client) | n/a | |
| 5.9 | `LC_ALL=C.UTF-8` in front of every remote command | The server needs no setting, and the output is the same everywhere | must, core | ongoing: each call | script | nothing (prefix) | lab 24+26 | same (v) | |
| N-116 | A full `PATH` in every script | Else `command -v ufw` says "missing" although it is there | must, core | ongoing: each call | script | first line of every script | verified; lab 13 (T33-1; note 34, T4.1) | needed there: users get a path without `sbin`, so `sysctl` and `ufw` are "not found" (lab) | |
| N-117 | Ask the system, not the name of the distribution: `systemctl is-enabled ssh.socket`, `command -v`, `ssh -V` | Images of one release differ from each other | must, core | ongoing: each run | script | nothing | inference | the reason for this rule | |
| N-118 | Only POSIX options in remote commands | 26.04 has the Rust versions of most basic commands | rec, ext | ongoing: each call | script | nothing | verified | same (v) | |
| N-119 | Every package call runs without questions: variables behind `sudo env`, `confdef` and `confold`, stdin closed | One question stops an unattended run for ever | must, core | ongoing: each call | script | nothing (prefix and options) | lab 24+26; full run 24+26; lab 13 (T33-4, T33-8, T33-14) | same: no question in three full runs (lab) | |
| N-120 | Write server files as a temporary file in the same folder, check, then `mv`. Never `install /dev/stdin` | On 26.04 the pipe form works only the first time | must, core | ongoing: each call | script | nothing (method) | lab 24+26 (first lab round); lab 26 (B7); first and second run on 24.04 (T39-1, T39-4) | good practice; the traps of 26.04 do not exist there (v) | |
| N-121 | Secrets only on stdin. Never in arguments, logs or error texts | `sudo` writes its command line to the log for good | must, core | ongoing: each call | script | nothing | lab (client) | same (o) | |
| N-122 | Files with secrets have mode 0600 from the first byte, their folder 0700 | The tool's first version writes first and limits afterwards | must, core | ongoing: each run | script | nothing (mode at creation) | lab (the first version's code) | n/a | |
| N-123 | A check command after every step, with three answers: yes, no, could not tell | "Could not tell" must never count as "fine" | must, core | ongoing: each run | script | nothing (check) | lab 24+26 | same (o) | |
| N-124 | A second run changes nothing but one backup file, `/etc/shadow-`. It restarts Xray once and loads the firewall again | A second run is the repair for a run that broke off | must, core | ongoing: each run | script | nothing | lab 26 (D6, T40-4); lab 24 (T39-4); lab 13 (T33-7, without step 12) | same (lab) | |
| N-125 | A mark "reload pending" before a config file is replaced | Else a run that breaks off leaves a new file that no service has read | rec, ext | ongoing: each change | script | file `/run/<tool>/reload-<service>` | inference | same (o) | |
| N-126 | Honest end of every run: "Nothing was changed", "Half done: run again, or delete the server", or "NOT hardened" after a rollback | A rollback removes only the file of its own step. The tool then stops | must, core | ongoing: each run | script | text | own | n/a | |
| N-127 | Nothing that must survive a restart goes to `/tmp` | It is emptied or lives in memory | must, core | ongoing: each run | script | nothing | verified | 13: in memory, and it may take half of the memory (lab). 12: emptied at boot (v) | |
| N-128 | Say in each written file who wrote it, without names, addresses or secrets | Helps the owner. Tells an intruder nothing new | rec, ext | once | script | comment line in each file | own | same (o) | |
| N-129 | Strict test of every unit file: `systemd-analyze --recursive-errors=no verify <unit>` | The plain form returns 0 for typing mistakes | must, core | ongoing: each change | script | nothing (check) | lab, systemd 252 to 259; full run 24+26; lab 13 (note 34, T5.1) | same (lab) | |
| N-130 | Prove that the running process has the new settings | `systemctl show` prints new values before the restart | rec, ext | ongoing: each change | script | nothing (check) | lab, systemd 252 to 259 | same (v) | |
| N-131 | Ask systemd for one unit per call, `LoadState` first. The SSH unit is `ssh` | `is-active A B` returns 0 when only one of them is active | must, core | ongoing: each call | script | nothing | lab, systemd 252 to 259 | same (v) | |
| N-132 | Never `systemctl revert` | It also deletes drop-ins of the provider | must, core | ongoing: each call | script | nothing | lab, systemd 252 to 259 | same (v) | |
| N-133 | Two dry runs that are none: never `ufw --dry-run` with `enable`, `disable`, `logging` or `reset`, never `unattended-upgrade --dry-run` in a check | Both change files | must, core | ongoing: each call | script | nothing | lab 24+26 | same (v) | |
| N-134 | Read logs only from the journal, logins with `journalctl -u ssh` | Minimal images have no log files, 26.04 has no `last` | rec, ext | ongoing: each run | script | nothing | verified; lab 13 (T33-1; note 34, T6.7) | 13 like 26.04: no `auth.log`, no `last`, logins with `journalctl -u ssh` (lab) | |
| 9.5 | Own jobs as systemd timers, with a time limit, a random time for each server, and a date line tested with `systemd-analyze calendar '<value>'` | No timer for its own sake: the core has none | must if the tool brings an own timer, ext | once | built-in | timer and service | lab, systemd 252 to 259 | same (v); no `cron` in the image of 13 (lab) | |
| N-135 | Plan mode: show every change and every command before anything runs | The user sees what an open-source tool is about to do. It cannot be exact for steps that depend on earlier ones | rec, ext | once | script | text | verified | n/a | |
| N-136 | A log of every run on the laptop, secrets removed, address masked for bug reports | Command, exit code, duration and output of every step | rec, ext | ongoing: each run | script | file on the laptop, 0600 | own | n/a | |
| N-137 | Windows: files as UTF-8 without byte order mark, only the user may write | `ssh` refuses or misreads other files | must on native Windows only, ext | once | script | nothing (method) | verified | n/a | |

### Project X. Nothing to do on the server

These rows belong to the repository, not to a run. They are neither core nor extended. They matter because the project itself is the best target: whoever controls the repository or a release controls every server that is set up afterwards.

| ID | What it is | Why | Rating | When | Who | The tool generates | Proof | Debian | Mark |
|---|---|---|---|---|---|---|---|---|---|
| N-138 | No secret, no default password and no sample value in the source that could become real. A missing value stops the run | A default in open source is known to everybody | must, project | once | script | test in the repository | verified | n/a | |
| N-139 | No default decoy site in the tool, and none ready to copy in the documentation | A shared decoy ties all servers together | must, project | once | human | nothing | verified | n/a | |
| N-140 | No channel from the project to running servers: no reports, no list of servers, no list download | A channel is a way in for whoever takes the project | must, project | ongoing | human | nothing | verified | n/a | |
| N-141 | Protect the project account: passkey, rules for `main` and tags, releases that cannot be changed, no long-lived tokens | About one hour, once | must, project | once | human | nothing | verified | n/a | |
| N-142 | Wait seven days before the pin moves to a new Xray release, except for a hole that this setup reaches | Bad packages of 2026 were found within hours | rec, project | ongoing | human | value: version and hash | verified | n/a | |
| N-143 | Register the name on PyPI, or say in the README that the tool is not there | Else a stranger can take the name | rec, project | once | human | nothing | verified | n/a | |
| N-144 | Keep the list of dependencies empty | Each dependency is one more party to trust | rec, project | ongoing | human | nothing | verified | n/a | |
| N-145 | Four short texts: what the server knows about its users, what the tool does not do, the one address of the project, how to report a hole | It moves the responsibility to where the knowledge is | rec, project | once | human | texts: README, `SECURITY.md` | verified | n/a | |
| N-146 | A page "what we skip and why", with the versions of the benchmarks | The table of the next section is a start | rec, project | once | human | page of the documentation | verified | n/a | |
| N-147 | No compliance claim, no score, no copied benchmark text | The scores mislead, and the benchmark texts have their own terms of use | must, project | ongoing | human | nothing | verified | n/a | |
| N-148 | No code from repositories without a licence or with one that does not fit | A licence that does not fit cannot be mixed into the tool's own | must, project | ongoing | human | file `THIRD_PARTY.md` | verified | n/a | |
| N-149 | Tests: a fake runner for the code, and real runs on virtual machines from the official images every week | Finds what a new image or a new release breaks | rec, project | ongoing | script | test files, a CI workflow | verified | n/a | |

### How many rows there are

The numbers below were counted from the tables above. A rating with a condition counts under its first word. Of the 150 core rows, 79 generate nothing: they are checks, rules or things that a person does. Of all 246 rows, 139 are rated must, 71 recommended and 36 optional; 165 happen once and 81 are ongoing; a script does 136, a built-in mechanism 62, a person 40, and 8 are shared.

| Part | Rows | Core | Extended | Project |
|---|---|---|---|---|
| Step 0 | 17 | 12 | 5 | 0 |
| Step 1 | 28 | 18 | 10 | 0 |
| Step 2 | 4 | 2 | 2 | 0 |
| Step 3 | 4 | 4 | 0 | 0 |
| Step 4 | 7 | 7 | 0 | 0 |
| Step 5 | 11 | 9 | 2 | 0 |
| Step 6 | 10 | 8 | 2 | 0 |
| Step 7 | 14 | 10 | 4 | 0 |
| Step 8 | 33 | 18 | 15 | 0 |
| Step 9 | 2 | 1 | 1 | 0 |
| Step 10 | 1 | 1 | 0 | 0 |
| Step 11 | 2 | 2 | 0 | 0 |
| Step 12 | 24 | 15 | 9 | 0 |
| Step 13 | 5 | 3 | 2 | 0 |
| Step 14 | 11 | 8 | 3 | 0 |
| Step S | 12 | 3 | 9 | 0 |
| Step L | 13 | 6 | 7 | 0 |
| Step T | 6 | 3 | 3 | 0 |
| Rules R | 30 | 20 | 10 | 0 |
| Project X | 12 | 0 | 0 | 12 |
| Sum | 246 | 150 | 84 | 12 |

## What the tool deliberately does not do

The list of things that are left out is as important as the checklist. Every extra program on a box that nobody looks at is one more thing that can break without a witness, one more download to trust, or one more sign by which a stranger can tell which tool set the server up. The verdicts below follow the author's two statements. A measure stays out when it needs a reader, a third party or a secret of its own, when it protects against an attack that this box does not have, or when it makes all servers of the tool look alike from outside.

The lab supports this with numbers. A finished server was broken in six ways: updates off, no reboot, old package lists, a web panel as root, Xray without its sandbox, and a changed program file. Lynis, the CIS scan and the STIG scan gave exactly the same marks as before. The CIS score of the finished 24.04 server was even lower than that of the fresh image, 65.4 against 69.3 (first lab round, note 10). In the second round ssh-audit printed the same 6 `[fail]` lines before and after the setup on both releases, because it judges only the crypto list, which stays as shipped on purpose; Lynis did not finish on the overloaded host (lab 24+26, test D8). So the tool ships its own read-only check and makes no claim about any benchmark.

"Leave out" means that the tool does not do it and nothing is lost. "Never" means that it does harm here. "Option, off" means that the code may exist, but only on request. The numbers in the reasons are measurements from this project's lab rounds or counts made in the research notes, unless a link says otherwise.

| ID | What | Verdict | Because |
|---|---|---|---|
| 2.8 | Fixed times for the daily update timers | leave out | A fix would come 4 hours earlier on average. Not worth two more files and one timetable for all servers |
| 2.10 | Ubuntu Pro | leave out | The token is one more secret, and no package of this checklist needs it |
| 2.11 | Livepatch | leave out | It came 20 days after the fixed kernel in the case that counted, and it hides the restart flag. The automatic reboot does the job |
| 3.10 | Edit `50-cloud-init.conf` | leave out | `00-hardening.conf` wins anyway, whatever that file says |
| 3.13 | A file with an own list of SSH ciphers and key exchanges | option, off | No attack is known that it stops, the benchmark lists equal the defaults, and a fixed list marks the server |
| 3.15 | `ssh-audit` on each server | leave out | It measures the crypto list that stays as shipped: the same 6 `[fail]` lines before and after (lab 24+26, D8). For the tool's own tests only |
| 3.16 | Another SSH port | leave out | No protection, only fewer log lines. A fixed odd port names the tool. In the lab a second port that was busy closed port 22 as well, until the rollback fired (lab 24+26, B2) |
| 3.20 | Second factor for SSH, FIDO2 keys, certificates | leave out | A key with a passphrase is enough for a box without data |
| 4.9 | `ufw limit` for SSH | leave out | Useless against somebody who knows it, and it hits the tool's own logins |
| 4.14 | fail2ban or another tool against password guessing | leave out | Passwords are off, so there is nothing to guess. It would be one more program that reads text of strangers as root, and the only package here from `universe`. One paragraph in the documentation is enough. Never tested in the lab (C6) |
| 5.2 | `vm.swappiness` | leave out | The default of 60 is right for SSD storage |
| 5.3 | zswap or zram | leave out | The swap file does the job. zram needs a package of 113 MB on 24.04 |
| 5.4 | earlyoom, systemd-oomd, `OOMScoreAdjust` | leave out | They kill the largest program, and that is the running update |
| 5.8 | Host name and `/etc/hosts` | leave out | `sudo` finds the name without the line. One rule stays: never use the tool's name as host name |
| 5.12 | Remove snapd | leave out | It stops by itself while no snap is installed |
| 5.14 | Shorter login messages | leave out | They cost 0.1 to 0.4 s per login, and the tool shares one connection |
| 5.15 | Shell comfort | leave out | Nobody logs in here |
| 6.4 | Open-file limits for the whole server | leave out | Only `LimitNOFILE=` in Xray's unit counts. The usual lines lower the values |
| 6.5 | "Security" kernel settings | leave out | Ubuntu has set most of them. The rest hardly helps with one network card |
| 6.6 | `rp_filter` | leave out | 0, 1 and 2 behave the same with one network card |
| 6.7 | `log_martians`, `accept_ra=0`, `tcp_timestamps=0` | never | The first fills logs, the second can cut off IPv6, the third slows the server under attack and marks it |
| 7.4 | Remove packages that nobody needs | leave out | About 50 MB in all and no open port. Removing some of them takes others along |
| 7.5 | Block rare network modules | leave out | Helps only against somebody who already runs code here. The sandbox allows Xray only what it needs |
| 7.6 | Block rare file system modules | leave out | Mounting needs root, and who is root needs no such bug |
| 7.7 | `/tmp` in memory | leave out | 26.04 and Debian 13 do it already. On the others there is no gain for this box |
| 7.8 | `noexec` for `/dev/shm` | leave out | `nosuid` and `nodev` are set, `noexec` is not needed |
| 7.11 | `umask`, `TMOUT`, `su` rules, login banners | leave out | Rules for servers with many users. An SSH banner would mark the server |
| 7.12 | Password ageing, PAM rules, own partitions, GRUB password, auditd, AIDE, scanners | never | Ageing locks the admin out, scanners load a small box, and nobody reads the reports |
| 8.11 | `sockopt.tcpcongestion` in Xray's config | leave out | Not needed when BBR is the default of the server |
| 9.1 | Alert channel | leave out | A token on the server and a third party, for messages that nobody reads after a year |
| 9.2 | Mail from the automatic updates | leave out | It never reports a run that did not start, and it needs a mail program |
| 9.3 | Uptime monitor from outside | leave out | It stays green while the VPN is dead |
| 9.4 | Heartbeat service | leave out | The account at the service ends before the server does |
| 9.6 | Health framework with state | leave out | The status check replaces it |
| 9.10 | `OnFailure=` message | leave out | Without a reader a message does nothing |
| 9.14 | Message at every login | leave out | Same reason. A slow or broken hook hits the admin |
| 9.17 | Summary of known holes (`pro cves`, `debsecan`) | leave out | Same reason. The automatic updates act without it |
| 9.19 | List of software that apt does not update | leave out | It is Xray, and only Xray |
| 9.21 | Watch the connection table | leave out | Solved by the larger table of step 8 |
| 9.22 | vnStat and a traffic cap | leave out | The provider counts the traffic |
| 9.23 | Weekly digest | leave out | Nobody reads it |
| 9.24b | Hardware watchdog | leave out | Ubuntu blocks all watchdog drivers, and the cloud image of 24.04 lacks the module |
| 9.25 | Lynis every month, `debsums`, `dpkg --verify` | leave out | Blind to the faults that matter, and root can fake the result |
| 9.26 | Netdata, node_exporter, Monit | leave out | More programs, more ports, nobody who looks |
| 10.1 | Snapshots at the provider | leave out | They hold all secrets, outlive the server, bring old holes back and cost money every month |
| 11.2 | Lynis before and after | leave out | For the tool's own tests, not for each user. It did not finish in the lab (D8) |
| 12.1 | Monthly and quarterly review | leave out | Nobody will do it. Five duties are left for a person |
| 12.4 | Read security advisories | leave out | Not a task for the user. The author reads them before he moves the pin |
| 12.8 | Access review and new keys on a schedule | leave out | The rebuild replaces everything |
| 12.9 | Upgrade to the next release | leave out | Build a new server instead |
| N-150 | `fq` as the default queue, and a file that loads modules for BBR | leave out | BBR paces without it and the kernel loads the module itself: `bbr` was active after the restart without a modules file, with `pfifo_fast` on the card (lab 26, A5) |
| N-151 | "Network optimisation" lists and larger buffers | never | Mostly the defaults of today, some lines lower the limits, and big buffers mark the server |
| N-152 | `kernel.panic_on_oops = 1` | leave out | It can turn a limping server into one that restarts for ever |
| N-153 | A foreign kernel for BBRv3 | never | One more trusted download, outside the automatic updates |
| N-154 | Extra boot parameters | leave out | `mitigations=off` and `lockdown=` bring nothing here |
| N-155 | The newer HWE kernel on 24.04 | leave out | It got its fixes later in December 2026, and it changes its version every six months |
| N-156 | Edit the network configuration, `netplan apply`, `netplan try` | never | The server already follows the provider. Every repair by a tool can cut the only way in |
| N-157 | Own DNS settings for the server: `DNS=`, `FallbackDNS=`, encrypted DNS, unbound | never | The fallback never steps in, and encryption hides little from a provider that sees the traffic itself |
| N-158 | A general filter for outgoing traffic | never | It stops the proxy at once, and lists of mirror addresses go stale and stop the updates |
| N-159 | Set the MTU | leave out | The image takes the provider's value. The safety net is `tcp_mtu_probing` in step 8 |
| N-160 | An own reverse DNS name | leave out | It would link the server to its owner |
| N-161 | Unusual answers: `default reject`, no ping, a fixed odd SSH port | never | Plain ufw looks like any cloud server. These would mark it |
| N-162 | Edit `/etc/ufw/sysctl.conf` or `IPT_SYSCTL` | never | ufw's nine values are good, and an edited packaged file asks questions at an upgrade |
| N-163 | One generated nftables file in place of ufw | option, off | Same protection and easier to check, but fewer people know it |
| N-164 | Close the SSH listener for the host machine (vsock) on 26.04 and Debian 13 | leave out | Only the provider's host could reach it. Without a vsock card there was no such listener (lab 26; lab 13, note 34, T6.7) |
| N-165 | Back to a plain `ssh.service` on Ubuntu | leave out | The socket works, and the change has never been tested (B10 not reached) |
| N-166 | `PerSourcePenaltyExemptList` with the admin's own address | leave out | Home addresses change, and older sshd versions refuse the whole file |
| N-167 | A sudo rule that is open for one hour | never | A weak moment that can stay for ever when the run breaks off |
| N-168 | An own certificate authority for host keys | leave out | Not worth it for one to three servers |
| N-169 | `cloud-init clean`, `manual_cache_clean`, `datasource_list: [None]`, masked units | never | Each looks like a softer way than the marker file and fails in a different case |
| N-170 | Remove the provider's agents | leave out | The provider's account can do more than the agents |
| N-171 | Docker, a container runtime, or an updater that fetches foreign code as root | never | One lost account at the source would then reach all servers. Docker also opens ports behind ufw's back |
| N-172 | `update-geodata` | never | It adds 172 MB and cannot be pinned. The list that the config needs is in the bundled file |
| N-173 | A rule against file sharing | leave out | It stops 2 of 7 forms. One sentence to the users does more |
| N-174 | Traffic monitoring, statistics per user, content filters | never | They would create the very data that this box avoids |
| N-175 | A timer that updates Xray | never | An old server accepts all newer apps, but a new server can refuse old ones: two Xray releases since July 2026 locked older apps out while every check on the server passed, for example through a stricter key exchange in the REALITY library ([REALITY source](https://raw.githubusercontent.com/XTLS/REALITY/8cdf7bf9c7f0/tls.go)). The pin moves in the tool, not on the server |
| N-176 | A watchdog that restarts Xray or the server | never | A dead decoy turns it into a loop of restarts |
| N-177 | Switch the statistics of `sysstat` off on 26.04 | leave out | Harmless, small, and only on standard images |
| N-178 | `check-support-status` on Debian 12 | leave out | No new server on Debian 12 |

Fifteen items of the first research round did not disappear. They live on inside another row, or they left together with the row that they belonged to.

| ID | What | Where it went | Because |
|---|---|---|---|
| 4.15 | fail2ban jail for sshd | out, with 4.14 | Without the tool there is no jail. Installed without `nftables` in the same command it bans nobody |
| 4.16 | fail2ban ban action | out, with 4.14 | Same reason |
| 4.17 | fail2ban ban times and `dbpurgeage` | out, with 4.14 | Same reason |
| 4.18 | fail2ban `ignoreip`, and how to lift a ban | out, with 4.14 | No ban, nothing to lift |
| 4.19 | fail2ban recidive jail | out, with 4.14 | It bans on all ports, 443 included |
| 4.20 | sshguard or CrowdSec | out, with 4.14 | sshguard blocks 443 too, CrowdSec adds a third party |
| 9.16 | Does fail2ban work? | out, with 4.14 | Nothing to check without it |
| 4.22 | Docker opens ports behind ufw's back | out, with N-171 | There is no Docker on this box |
| 5.5 | kdump check | into 1.4, the inventory | Only ISO installations have it. One line: `cat /sys/kernel/kexec_crash_size` prints `0` |
| 7.9 | Account checks: only root has UID 0, no unknown login shells | into 1.4, the inventory | True on both images. Worth a look only on images that a provider built |
| 8.7 | Only one capability for Xray | into 8.6, the sandbox | One line of the same file |
| 9.7 | Disk and inodes | into N-092, the status check | A line, no alarm. The causes are removed in step 8. A full disk closed neither SSH nor Xray, and the updates healed by themselves when there was room again (lab 24+26, note 36, E8) |
| 9.8 | Memory, swap, killed programs | into N-092, the status check | A line, no alarm |
| 9.13 | Time sync is lost | into N-092, the status check | A line, no alarm: compare with the clock of the laptop |
| 12.5 | Approve new Xray versions | into 9.18 | Nobody upgrades on the server. The author moves the pin once for everybody |

## Where the first research round was wrong

The first round produced a checklist of 151 items. Of these, 20 stay as they were, 67 stay with a correction, 15 were merged into other rows and 49 are left out. 178 items are new, and 29 of the new ones exist only to say "do not do this". The first round was a good list of topics and a poor list of commands: most of its faults are commands that were never run on a booted server, and measures that assume a person who reads reports.

Four corrections matter more than all others. The first is the order. Round 1 ran the full upgrade before SSH and the firewall were closed, so a fresh server with a password login stood open for the longest step of the whole run. In the tested order password login is gone after one to two minutes and the firewall is on after eight to nine minutes of a run that took 37 and 38 minutes on the emulated lab machines; two thirds of that time are the upgrade and the two restarts (full run 24+26, test D2). The second is the automatic reboot, which round 1 rated "recommended" and bound to a fixed time. The kernel hole of October 2026 shows why it is a must: a box that installs a fixed kernel but never restarts stays open ([Ubuntu CVE page](https://ubuntu.com/security/CVE-2026-98432)). The third is proof. Round 1 trusted `ufw status`, `sshd -t` and exit codes. In the lab `ufw status` said `active` in 11 of the 13 broken firewall states in which it was read, `sshd -t` returned 0 for a typing mistake in `AllowUsers` that locked every login out, and a boot image that was cut off for lack of memory came with a success message from the tool that built it and then left a server that never started again (lab 24+26, tests C1 and B2; first lab round, note 18; note 35, test A1; lab 26 and lab 24, test A2a). The fourth is attention. Round 1 rated an alert channel, an uptime monitor and a heartbeat as must. Nobody reads their messages after a year, a monitor from outside stays green while the VPN is dead, and one heartbeat service says that it deletes an account after a year without a login ([healthchecks.io FAQ](https://healthchecks.io/faq)). All of them are out.

| Topic | Round 1 said | Correct now | Proof |
|---|---|---|---|
| Order | Full upgrade first, without `-y`, then SSH and the firewall | Doors first. The upgrade is step 9 and needs `-y`, or it aborts | full run 24+26; lab 13 |
| Automatic reboot | Recommended, at a fixed time | Must, at the time `now`, written as the very last change | full run 24+26; D5; a test night on each of the three releases |
| Update switch | `APT::Periodic::Unattended-Upgrade "1"` | `"always"` for both periodic values | lab 24+26; lab 13 |
| Origins | Must, security only | Recommended on Ubuntu, security plus `-updates`. An option on Debian, where that archive holds little | verified: Ubuntu's fixed kernels came to `-updates` five days before `-security`; lab 13 (note 34, T1.2) |
| Packaged config files | Recommended: do not edit them | Must. One edited packaged file can block its own updates for ever | lab 24+26 |
| cloud-init | Recommended, switched off after the setup | Must, directly after the first boot. The `99-local.cfg` file is only a thin second layer | lab 24+26; lab 26 (B4) |
| Rollback | Recommended, `systemd-run --on-active=5min` | Must for the sshd step and the firewall step, with `--on-boot=`, a script file and a mark file. It is armed before the first line that can lock the admin out | lab 24+26 (B1, B2, C1); lab 13 (T33-5, T33-6) |
| sshd values | `MaxAuthTries 3`, `LoginGraceTime 30`, `LogLevel VERBOSE` | All three stay as shipped. In the slow lab a login took 40 to 54 s, longer than 30 | lab 24+26 (B2) |
| sshd reload | `systemctl reload ssh` | `systemctl try-reload-or-restart ssh`, which also works while sshd sleeps behind its socket. Never `restart` with an untested file | lab 24+26 (B2) |
| SSH crypto file | Recommended, needed on OpenSSH 9.x | Off. An option at most | verified; D8 |
| Firewall proof | `ufw status verbose` shows that the firewall works | Read the kernel's rules with the joined check | lab 24+26 (C1); lab 24 (C2) |
| Firewall repair | "To recover, run `ufw reload`" | After a flush this closes every port, loopback included. Run step 7 again, or use the repair of step S | lab 24+26 (C1); lab 13 (note 34, T3.2) |
| Firewall log | `ufw logging low` | `ufw logging off`. `low` can write addresses of VPN users and of visited sites | lab 24 (L1) |
| Password guessing | fail2ban or a similar tool, recommended | None. With keys only there is nothing to guess | verified; C6 not reached |
| Swap | 1 to 2 GiB, after the upgrade | 1 GB when `MemTotal` is below 2 GiB, and before the upgrade, which needs it most. With it a kernel update passed with 512 MB, without it both Ubuntu releases froze | lab 24+26; note 35 (A1) |
| Journal | Must, 300 MB | Recommended, 200 MB and 14 days; the days need `MaxFileSec=1day` | lab 24+26 |
| BBR | With `fq` and a modules file | One sysctl line | lab 26 (A5) |
| Connection table | A modules file and a sysctl line | One line in `/etc/modprobe.d/`, only up to 1 GB of memory | lab 26 (A5) |
| IPv6 | Keep it, fix it or disable it | Never disable it. After a restart only `::1` was gone, and the setting did not last for the network card | lab 26 (C3) |
| Xray pin | Store the hash of the installer script | Store the SHA-256 of the release zip | verified; lab 26 (E1) |
| Xray install | Run the official script | Own steps: same files, no code from the internet as root | full run 24+26; lab 26 (E1); lab 24 (note 36, E1) |
| Xray restart | A drop-in with start limits and `OnFailure=` | No limit, `Restart=always`, no message | lab 26 (E2); lab 24 (note 36, E2) |
| Xray sandbox | Recommended | Must | lab 24+26 |
| Xray log | Recommended, `warning` is enough | Must: `"access": "none"` too, never `info` or `debug`, and no `dns` section | lab 24 (L2) |
| Alerts, monitor, heartbeat | Must | Left out | verified |
| Health check | Recommended, daily on the server | A TLS test at the end of the setup, then one line of the status check | lab 24+26; lab 26 (E4); lab 24 (note 36, E4) |
| Crash | Optional, with a hardware watchdog | `kernel.panic = 10` is recommended, the watchdog is out | lab 26 (A6); lab 24 (note 35, A6); lab 13 (T33-16) |
| Backups | Snapshots recommended, a backup of `/etc` must | No snapshots. One file on the laptop, only on request | verified; lab 24 (C4) |
| Restart test | One reboot test | Two restarts: one before the secrets, one at the end | full run 24+26 |
| Reviews | Every month, quarter and half year | Left out. The rebuild replaces them | own |
| End of life | Rebuild before the end of the release | Rebuild six months after the setup, because Xray ages first | verified |
| Xray upgrades | Weekly check, a person approves, must | Nobody updates Xray on the server. The answer is a new server | lab 24+26 |
| Console | Log in through the web console once | On most images no account has a password, so that login fails. Find "Rescue" and "Rebuild" in the panel | verified; lab 26 (B5, D10) |
| First key | `ssh-copy-id` or the panel, later | Put the key into the order. Later most panels need a rebuild for it | verified |
| Release upgrade | A check after an upgrade to the next release | No release upgrade. Build a new server | verified |

The second lab round also corrected the later notes, which were written from sources and from tests in parts. These corrections are already in the checklist above, and the table shows where the merged list of the second round would have misled.

| Topic | The second-round notes said | The second lab round showed | Test |
|---|---|---|---|
| Boot image check | `find /boot -name 'initrd.img-*' -size -10M` finds a cut-off image | It misses an image that was cut at 20 MB. On 26.04 `zstd -tq` finds every cut | lab 26 (note 27) |
| Memory | A server with 512 MB always writes a damaged image on 26.04 | An idle 26.04 with 512 MB and one processor wrote a whole image, with 66 MB to spare. The risk is real under load, not certain | lab 26 (A1) |
| Firewall repair | `ufw-init flush-all`, then `ufw --force enable` repairs | Only damage in the kernel. Damage in ufw's own files needs `ufw --force reset` and the rules again | lab 24 (C1, C2) |
| Firewall at boot | A firewall file that cannot be loaded leaves the server open | It leaves it closed: policy `DROP`, only the opened ports answer, and the server's own connections are dead | lab 24 (C2) |
| Firewall check | The short lines of the status check are the firewall check | They are blind in four broken states. The joined check adds the missing parts | lab 24+26 (C1); lab 24 (C2) |
| Emergency shell | With root locked, the emergency shell opens without a password | True, but in the cloud image only on the serial console. The graphical console showed no prompt | lab 26 (B5) |
| Late disk | Only a missing disk ends in emergency mode | A disk that answers later than 90 s does the same, with the image's own `/etc/fstab`. A drop-in makes the server restart itself | lab 24+26 (X2) |
| Minimal images | The question of the boot image does not exist there | Only until the first kernel update, which installs the tools and builds an image | lab 26 (D3) |
| First look | `iptables-save` and `nft list ruleset` find foreign firewall rules | On minimal images neither tool exists and the line printed a false "good". Ask `command -v` first | lab 24+26 (D1) |
| Default user | `pkill -KILL -u <user>; userdel -r <user>` is clean | It works, but leaves the failed unit `user@1000.service` until the next restart; `systemctl reset-failed user@1000.service` clears it | lab 26 (D2) |
| Status check | A time limit of 60 s; exit 28 means that Xray hangs | 120 s or more; one timeout proves nothing on a loaded server | lab 24+26 (D7), lab 26 (E4) |
| `unzip` | Must be installed for the manual Xray install | Not needed: `python3 -I -m zipfile -e` unpacks the zip | lab 26 (E1) |
| Whole order | Nobody has run it in one go | Done on both minimal images | full run 24+26 (D2) |

The third and fourth lab rounds then corrected this report itself. They found twelve faults in the steps as they stood in the first version of this report. All twelve corrections are part of the checklist above. The table shows what a reader of the first version would have built. [The addendum](Fresh%20server%20setup%20verified%20deep%20dive%20addendum.md) calls the corrections C1 to C12. This report calls them corrections 1 to 12, because C1 to C7 are also the names of tests of the second lab round.

| Correction | The first version of this report said | The later lab rounds showed | Test |
|---|---|---|---|
| 1, the firewall step | Write the `ufw` rules, arm the rollback, switch the firewall on | On a later run with emptied kernel rules the first `ufw default` line shuts SSH before any rollback is armed. New order: timer, stop if it is not armed, `flush-all`, rules, enable | lab 13 (T33-10); lab 24 (T37-1, T37-2); lab 26 (T38-1, T38-3) |
| 2, long steps as a unit | Run the long steps as a unit of the tool's own, with `NEEDRESTART_MODE=a` | On Debian 13 needrestart restarted that unit while `libc6` was replaced, and the upgrade ran twice. On Ubuntu it restarted other units of the tool. One file line prevents both | lab 13 (T33-9); lab 24 (T37-5); lab 26 (T38-4 to T38-6) |
| 3, the boot image check | `zstd -tq` on 26.04, a size check on 24.04 | On a 26.04 minimal image the first gave two false alarms, and the setup stopped at a healthy server. The second sees neither a missing image nor one that is cut off late. Each release has its own loop now | lab 26 (T40-1, T40-2); lab 24 (T37-3, T39-3); lab 13 (T33-2) |
| 4, the Xray install | `install` onto the program file, then `systemctl enable --now` | On a full disk the first left a program of 0 bytes. The second leaves an old Xray running on a second run, and every status command says that all is well. New name and `mv -f`, then `enable` and `restart` | lab 24+26 (note 36, E8); lab 26 (T38-7) |
| 5, the firewall repair | Flush, reset, the four rules, enable | The rule against outgoing mail was gone afterwards, and the check still printed `OK` | lab 13 (note 34, T3.3); lab 24 (T37-4); lab 26 (T38-9) |
| 6, calling the rollback off | Exit code 0 of `systemctl stop` means that it was called off in time | In one run the line ended with 0 six seconds after the rollback had fired. Only the mark file says whether it has fired. In the clean-up `pkill` 2 and `userdel` 6 mean "already done" | lab 24 (T37-2); the exit codes: lab 13 (T33-7), lab 24 (T37-6), lab 26 (T38-11) |
| 7, the restart | 24.04 would cut dpkg off (not reached). Look at the list, then restart | 24.04 waits for the daily update, and it cut off an `apt-get` of the tool's own within 11 s. Debian 13 refuses like 26.04. Look and restart in one call, and test the exit status | lab 24 (note 35, A7; T37-7); lab 13 (T33-11) |
| 8, the status check | `ss -M` counts Multipath TCP listeners. Two bare lines show Xray's sandbox and the update switches | The first always printed 0 on 24.04, also with such a listener open. The sandbox line printed what the unit files say, not what the running process has, and both bare lines broke the form `key=value`. Three new lines | lab 24 (note 36; T39-6); lab 26 (T38-8) |
| 9, Debian's files of step 8 | An `Origins-Pattern` block for Debian, named and never run. `logrotate` for `btmp` and a lighter boot image on Debian | The block works, and one update file with both lists fits all three releases. Debian 13 needs neither `logrotate` nor a lighter boot image | lab 13 (note 34, T1.2 to T1.4, T2.5, T6.7); full runs on Ubuntu (T39-8, T40-8) |
| 10, the repair of dpkg | `dpkg --configure -a` repairs an interrupted package run | Only one that was cut off while it configured. After a cut during unpacking it returned 0 and healed nothing. `dpkg --audit` saw it, a reinstall cured it | lab 24 (T37-7), one case |
| 11, the listener check | `diff` of two `ss -Hltnu` lists | False alarms on 24.04, from a random port of the time service and from the column widths of `ss` | lab 24 (T39-1, T39-8) |
| 12, four small lines | Stop when the image has firewall rules of its own. An optional hash of the rule text, with no word on where to take it from | On a second run the first check found ufw's own six rules and would have refused the tool's own server. The text of `iptables-save` differs before and after a restart on a healthy server, so the hash comes from `iptables -S` | lab 24 (T39-4); lab 26 (T40-4 to T40-6) |

## What needs a human, and how often

The person's share is small and must be said honestly, because everything else is built on the promise that nobody looks at the server. It has four parts: about fifteen minutes before the run, two stops inside the run, five duties that last as long as the server, and a few things for the day when something happens. No part is a weekly or monthly routine. The monthly and quarterly reviews of the first round are gone, because nobody would do them.

| When | What the person does | How often, how long |
|---|---|---|
| Before the run (step 0) | Second factor on the provider account and on the mail account behind it | once per account |
| Before the run | Have an SSH key with a passphrase. The tool can make one | once |
| Before the run | Order a KVM server with 1 GB of memory or more, a public IPv4 address and the plain image | once per server |
| Before the run | Paste the public key into the order form. If there is no field: a random password with 20 characters from a password manager | once per server |
| Before the run | Open TCP 443 in the panel, only where the provider's own firewall is closed by default | once per server |
| Before the run | Look up the traffic quota, and set a billing alert if there is one | once per server |
| Before the run | Find "Rescue" and "Rebuild" in the panel | once per provider |
| Before the run | Start the tool right after the order, in one go. If anything looks odd: rebuild and start again | once per server |
| In the run | Compare the fingerprint of the host key with the one that the provider shows, where it shows one | once per server, one minute |
| In the run | Answer the tool's questions, and type the server's address to confirm that this server will be changed | once per server, one minute |
| As long as the server lives | Pay, and read the provider's mails about money and abuse; answer the same day | when a mail comes |
| As long as the server lives | Rebuild the server by its date | every six months, and never after the end of the release |
| As long as the server lives | Update the VPN apps on phone and PC | every few months |
| As long as the server lives | Keep the SSH key and the provider login, with its second factor | once, and a look at each rebuild |
| When it happens | The VPN is dead: try another network, restart the server once in the panel, wait five minutes, then build a new server | rare |
| When it happens | A suspected takeover: new server, new keys, new links. Repair nothing, reuse nothing | rare |
| When it happens | The host key has changed: stop, and compare it on the console | rare |
| When it happens | News about a hole that is being used: run "patch now", or switch the box off until the fix is there | a few times a year at most |
| At the end | Tell the users, delete the server and what belongs to it, delete DNS names, look at the next bill | once per server, about ten minutes |

The step before the run takes about fifteen minutes for its eight actions (an estimate of the notes). The whole of it can be printed by the tool. One of its lines corrects the first round: a login through the web console is not possible on most images, because no account has a password. What the person needs to find is "Rescue" and "Rebuild". The tool should say the consequence in plain words when it locks root and sets no console password: "If you lock yourself out, you order a new server."

The author has duties of his own, and they are part of the security of every server that the tool sets up. He protects the project account once, which takes about one hour. He moves the Xray pin by hand, after a wait of seven days and after one look at the release notes. And he keeps the test runs on virtual machines going, every week and before a release. No user can do these things for him.

## What needs a custom script or timer, because nothing built-in does it

Most of the protection comes from built-in mechanisms that need one small file each: sshd with a drop-in, ufw, unattended-upgrades with one config file, systemd with drop-ins for restart, time limits and the sandbox, the kernel with one sysctl file. The tool writes these files and then steps back. The second group is smaller and is the real programming work: checks and guarded actions that no package brings. They are shell lines that the tool sends over SSH. Almost none of them stays on the server.

| Script | What it does | Why nothing built-in does it | Stays on the server | Proof |
|---|---|---|---|---|
| First look (step 1) | Reads release, architecture, memory, disk, apt locks, tools, foreign firewall rules; prints `no-tool` where a tool is missing; on a later run it leaves ufw's own rules out of the count | No inventory command exists. A missing tool looked like "no rules" in the lab | no | lab 24+26 (D1), with two corrections; lab 13 (note 34, T6.7); the count on a later run: lab 26 (T40-6) |
| Rollback (steps 5 and 7) | A script file puts the old state back at a fixed point in time unless a fresh login has cancelled it; a mark file says that it fired | sshd and ufw have no "confirm or revert". `iptables-apply` and `netplan try` do not fit: the first keeps the new rules when the terminal closes, the second can die without a revert ([netplan-try](https://manpages.ubuntu.com/manpages/noble/en/man8/netplan-try.8.html)) | only during a run | lab 24+26 (B1, B2); fired for real (B3; C1 on 24; on 13: T33-5, T33-6) |
| Joined firewall check | Compares the kernel's rules and ufw's files with what the tool opened | `ufw status` said `active` in 11 of 13 broken states | no | lab 24+26 (C1); lab 24 (C2); lab 13 (note 34, T3.2) |
| Firewall repair | Flush, reset, the four rules and the rule against port 25 again, enable, check | The usual repairs closed SSH after a flush | no | lab 24 (C1, T37-4); lab 26 (T38-9, T38-14); lab 13 (note 34, T3.2 and T3.3) |
| Boot image check | One loop for each release over the installed kernels, before every restart | The tool that builds the image can report success for an image that is cut off or empty | no | lab 26 (T40-2, T40-7, T40-8); lab 24 (T37-3, T39-3); lab 13 (T33-2; note 34, T2.2) |
| Restart guard | No blocking inhibitor and the restart in the same call, test the exit status, prove the restart by a new boot ID | 26.04 and Debian 13 refuse a restart while apt works, and the restart is lost. 24.04 cuts off an `apt-get` of the tool's own | no | lab 26 (A7, D9); lab 13 (T33-11); lab 24 (T37-7); full run 24+26 |
| Fresh-login test | A new connection with `ControlPath=none` and `sudo -n true`, from the admin's machine | An open session survives every lockout, so it proves nothing | no | lab 24+26 (B2); full run 24+26 |
| Status check | About fifty facts as `key=value`, judged on the admin's machine | No built-in tool says whether updates and restarts still happen | no | full run 24+26; D7 |
| Leftover check | Timers, units, sudo files, root's state, listeners, kernel rules, file names | Nothing lists what a setup left behind | no | full run 24+26; lab 26 (D6) |
| TLS health check | A handshake through the own port with the decoy's name | `active` was shown for a hung Xray and for a dead decoy | no | lab 26 (E4); lab 24 (note 36, E4, E7b) |
| File writing | Temporary file in the same folder, mode, hash, `mv` | `install` is not atomic, and the pipe form fails on the second run on 26.04 | no | lab 26 (B7); lab 24 (T39-1, T39-4) |
| Long step as a named unit | Runs the upgrade as a transient unit that the laptop asks about, and compares the invocation ID at the end with the one at the start | A broken connection would kill the step or hide its result | until the next restart | lab 26 (B7, T40-3); lab 24 (T39-2, T39-7); lab 13 (T33-14) |
| Xray install and config | Check the hash, create the user, place the files (the program under a new name first), make the secrets, test the config as user `xray`, restart, check | Xray is in no package archive and has no signature | the files of Xray | full run 24+26; lab 26 (E1, E2); lab 24 (note 36); the corrected lines: T39-8, T40-8 |
| Swap file | `dd`, `mkswap`, `swapon`, one guarded line in `/etc/fstab` | The images come without swap | the file and one line | full run 24+26; lab 26 (A4); lab 24 (note 35, A1 and A4); lab 13 |
| Clean-up and state file | Deletes uploads and the rollback script, starts the apt timers again, writes the date and the hash of Xray | Nothing else knows what the tool created | one small file, `/root/<tool>-state` | full run 24+26 |

On timers the answer is short. **The core installs no permanent timer of its own.** The only timer that the tool starts is the rollback timer, a transient unit that lives for some minutes inside a run and is checked for at the start and at the end of every run. The daily work is done by the two timers that the distribution ships, `apt-daily.timer` and `apt-daily-upgrade.timer`, which the tool only protects with drop-ins. Two own timers exist as options and are off: a restart when the last start is 30 days ago, and a stop of the proxy on the day when the release ends. Neither was reached on a booted machine. If the author ever adds a timer, it must have a time limit, a random time for each server, and a date line that was tested with `systemd-analyze calendar` ([systemd.timer](https://github.com/systemd/systemd/blob/main/man/systemd.timer.xml)).

## How the tool should work over SSH

This section describes behaviour, not code. The design follows from three facts of the lab: an open session proves nothing, an exit code proves little, and a server can be read again at any time. So the tool trusts only what it has just read from the server, and it keeps nothing but the admin's decisions on the laptop.

### The admin's machine: the system's own ssh, one file, one pin

**The tool should start the system's own `ssh` program as a child process, with an argument list and no local shell** ([Python subprocess](https://docs.python.org/3.13/library/subprocess.html)). This fits one admin, one server and steps that run one after another. It adds no dependency, it uses the same key agent as the admin, and it gets its security fixes from the operating system. The price is that the tool handles quoting, time limits and exit code 255 itself. The notes looked at the libraries too. If the author ever wants one, AsyncSSH is the candidate, at the price of asynchronous code ([AsyncSSH](https://asyncssh.readthedocs.io/en/latest/)). Ansible is not an option for a tool that should also run on Windows, because it needs Linux, macOS or WSL as the control machine ([Ansible installation guide](https://docs.ansible.com/ansible/latest/installation_guide/intro_installation.html)).

The tool owns one client file, `~/.ssh/jerry/config`, and calls `ssh -F` with it, as step 1 shows. In an SSH client file the first value wins ([ssh_config(5)](https://manpages.ubuntu.com/manpages/noble/man5/ssh_config.5.html)), so a `Host *` block in the person's own file could switch options off without a message; with `-F` neither that file nor the system file can interfere. In the lab a `Host *` block with `ControlPath none` at the top of a file switched connection sharing off for every alias, silently (lab 26, by accident). The proof of sharing is therefore a test and not a setting: `ssh -G <alias>` must show a `controlpath` line, and `ssh -O check <alias>` must answer `Master running`. Sharing matters for more than speed. A fresh login with one command costs about nine network round trips and a shared command two, and Ubuntu 26.04 blocks an address for a while after several refused logins. Debian 13 ships the same switch.

The host key is pinned once per server in a file of its own, `~/.ssh/jerry/known_hosts.d/<alias>`, with `HostKeyAlias` and `StrictHostKeyChecking yes`. A new address or port then changes nothing, and a rebuild replaces one file. The tool never replaces a pin because of an error message. The key for the login is one ed25519 key with a passphrase, held by an agent. Before a run the tool calls `ssh-add -l` and then `ssh-add -T <key>.pub`, which proves that this key can sign now and triggers an unlock or an approval while a person is looking; an agent that waits for a click makes `ssh` hang without any limit. Linux, macOS and WSL 2 have everything the tool needs. The built-in `ssh` of native Windows has no connection sharing, so the tool leaves the `Control…` lines out there and uses fewer, larger calls. Nothing was run on Windows or macOS.

### How one remote command runs

Every call carries the same protective options, and `--` stands before the alias. Standard input is closed unless the tool sends something. Scripts and secrets travel on standard input as bytes, never as arguments. The tool never uses `-q` or `LogLevel ERROR`, because they hide the one line that names the reason of a failure.

```sh
ssh -F ~/.ssh/jerry/config -T -x \
    -o BatchMode=yes -o ConnectTimeout=15 -o ServerAliveInterval=15 -o ServerAliveCountMax=3 \
    -o ClearAllForwardings=yes -o PermitLocalCommand=no -o RemoteCommand=none \
    -- <alias> 'sudo -n env LC_ALL=C.UTF-8 NAME=value sh -s' < step.sh
```

The remote shell parses the command line once more, so constant text is used for scripts and only quoted values are filled in ([Python shlex](https://docs.python.org/3.13/library/shlex.html)). Variables stand behind `sudo env`, because `sudo` drops variables that stand in front of it. A step script has the same frame every time: a full `PATH` in the first line, the work inside one function that is called with a closed standard input, and a marker as the last line. A script that was cut off on the way then does nothing at all, no command inside can eat the rest of the script, and a missing marker tells the tool that the end was not reached. The first full runs used `bash -s` in place of `sh -s`. On 24.04 every block of the checklist later ran with `sh -s` as well, which is `dash` there (lab 24, T39-1 and T39-4).

```sh
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin; export PATH
main() {
  set -eu
  # ... the lines of this step ...
  echo "<step>=done"
}
main </dev/null
```

On Ubuntu 26.04, `sudo` is the Rust version, and a call with a forced terminal and a pipe around `sudo` can hang ([sudo-rs bug report](https://lists.ubuntu.com/archives/foundations-bugs/2026-November/554248.html)). The tool never asks for a terminal. It also runs one command at a time over the shared connection: above the server's limit of ten sessions the client does not fail, it quietly opens a fresh login of its own.

### Three time limits, and what exit code 255 means

No single setting limits a call, so the tool uses three. The options of `ssh` limit the connect phase to 15 seconds and a silent connection to 45 seconds. A hard limit of the tool's own ends the whole local process group when a call takes too long. And a limit on the server ends the remote command, because killing the local `ssh` can leave it running: `sudo -n timeout -k 10 <seconds> <command>`, with `timeout` after `sudo`. All three forms of the server-side limit ended after three seconds with code 124 and left no process on 26.04 (lab 26, test B7). The reason for the hard local limit is in the source of OpenSSH: `ConnectTimeout` ends with the exchange of the first lines, before the login starts ([OpenSSH sshconnect.c](https://github.com/openssh/openssh-portable/blob/V_9_6_P1/sshconnect.c)). That explains a hang of 431 seconds in the first lab round. The limits in the next table are proposals of the notes for a real server; the emulated lab needed more for the upgrade.

| Kind of call | Proposed hard limit |
|---|---|
| A fresh login for a test | 60 s |
| A check | 2 min |
| The status check | 120 s, see the decisions below |
| Waiting for cloud-init | 10 min |
| `apt-get update` | 10 min |
| The full upgrade | 60 min, better as a named unit |
| A restart, until the new boot ID is read | 10 min |
| A rollback deadline on the server | 300 s after arming |

Exit code 255 has three meanings: `ssh` itself failed, the remote command returned 255, or a signal killed the command. The tool treats it as "outcome unknown" and runs the check of the step before it repeats anything. Exit code 0 is no proof either, which is why every script ends with a marker. The tool reads the error text of `ssh` and keeps it apart from the output of the command. It repeats only failures of the network or of the first lines, at most twice, after 10 and after 60 seconds. It never repeats after `Permission denied` or `Host key verification failed`. The test "root cannot log in" passes only when the text is `Permission denied (publickey).`, because a dead network gives 255 too.

### Files, secrets and long steps

Every file on the server is written in the same way: a temporary file in the target folder, the content from standard input, a hash compare, mode and owner, then `mv`. `install` is not atomic, because it deletes the target first ([uutils install.rs](https://github.com/uutils/coreutils/blob/0.10.0/src/uu/install/src/install.rs)), and its pipe form fails on the second run on 26.04 (lab 26, test B7). The hash compare is needed because a broken connection looks like a normal end of the input to `cat`.

```sh
# $1 = target, $2 = mode, $3 = owner:group, $4 = expected SHA-256; the content comes on stdin
set -eu
tmp=$(mktemp "$(dirname "$1")/.tmp.XXXXXXXX")
cat > "$tmp"
echo "$4  $tmp" | sha256sum -c --status
chmod "$2" "$tmp"; chown "$3" "$tmp"
mv -f -- "$tmp" "$1"
```

Secrets never appear in an argument, a log or an error text, because `sudo` writes its command line to the journal for good. On the laptop, files with secrets have mode 0600 from the first byte and their folder 0700. A run log on the laptop is useful, with secrets removed and with the address masked for bug reports.

The full upgrade is too long for a plain call. Started as a named transient unit, it survives a broken connection, and the laptop asks for its state. The pattern told success, failure and timeout apart on 26.04, and the time limit no longer hit a job that had finished (lab 26, test B7). It has since carried long steps on all three releases (lab 26, T40-3; lab 24, T39-2 and T39-7; lab 13, T33-14), and step 9 has the complete commands. Three rules come from those runs. The needrestart file of step 6 must be in place first, or Debian 13 runs the job twice. The tool compares the invocation ID of the unit at the end with the one at the start, because a job that was started again shows `success` and exit status 0 from its second run. And while `libc6` is replaced, `systemctl` fails for some seconds, so the tool asks again on every answer that is not one of the good ones. A unit that never started looks like success in the last three fields, so the tool reads `LoadState` first.

```sh
sudo -n systemd-run --unit=<name> -p RemainAfterExit=yes -p RuntimeMaxSec=<limit> <command>
systemctl show <name> -p InvocationID --value                    # remember it, and compare it at the end
systemctl show <name> -p LoadState,ActiveState,SubState,Result,ExecMainStatus --value
#   loaded active exited success 0        finished well
#   loaded failed failed exit-code 3      failed with exit code 3
#   loaded failed failed timeout 15       ran into the limit
#   not-found inactive dead success 0     never started, or already cleaned up
journalctl -u <name> -o cat --no-pager                           # the whole output
sudo -n systemctl stop <name>; sudo -n systemctl reset-failed <name>      # clean up before the name is used again
```

### Every step is check, apply, verify

Each step has three parts: a check that reads the server, an action, and a check again. Mature tools have the same shape inside ([pyinfra deploy process](https://github.com/pyinfra-dev/pyinfra/blob/3.x/docs/deploy-process.md)). A check has four answers: done, not done, not applicable, and could not tell. The last one never starts a change and never counts as "fine". The tool reads the server on every run and stores no marks of the kind "step 5 is done" as a reason to skip a check. Marks go stale: cloud-init works with marks, and a new instance ID made it undo a lockdown in the lab.

Verification has four places, and the lab found a lie in each: the file, the running system, the effect from outside, and all of it again after a restart. A file can be right while the running sshd never read it. `systemctl show` prints new values before the restart. `ufw status` says `active` while the kernel has no rules. And a kernel value can be gone after the next boot. One trap needs its own rule. A run stops after "file written" and before "reload"; the next run sees the right file, says "done" and never reloads. Ansible has the same trap with its handlers ([Ansible error handling](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/playbook_guide/playbooks_error_handling.rst)). So the check of a step looks at the running state too, or the tool leaves a mark in `/run` before it replaces a config file.

The order of the steps is fixed and is the checklist itself. Three rules must never be broken: the doors close before the long upgrade, the secrets come last, and the automatic reboot is the very last change. A failed must-step stops the run. A failed optional step is reported, and the run goes on.

### The two guarded steps and their rollback

Two steps can lock the admin out: the sshd step and the firewall step. Both follow the same five phases, and both rollbacks have fired for real in the lab and opened the server again (lab 24+26, tests B2 and B3; lab 24, test C1; lab 13, T33-5 and T33-6). The scripts are in steps 5 and 7.

| Phase | What the tool does | What counts as proof |
|---|---|---|
| Refuse | No guarded step without a key login as `<admin>` with `sudo -n true`, proven in this run | A fresh login with `-o ControlPath=none` returns 0 |
| Arm | Write the rollback script, keep a copy of the old state, start the timer with `systemd-run --on-boot=<uptime plus 300>s`. No line that can lock the admin out comes before this | `systemctl is-active <tool>-rollback.timer \|\| exit 1`: the script stops when the timer is not armed |
| Apply | For sshd: write the file, test it, compare the effective values with the wanted ones, reload. For ufw: `ufw-init flush-all`, the rules, `ufw --force enable`, in the same script as the arming | For sshd: `sshd -t` and the `allowusers` line of `sshd -T`. For ufw: the joined check |
| Confirm | A fresh login from the admin's machine, while the old session stays open | The login works, and the logins that must fail are refused with the right text |
| Disarm | Stop the timer, then look for the mark file | `/run/<tool>-rollback.fired` does not exist. The exit code of the stop proves nothing |

The deadline is a point in time on the server, so it does not depend on the connection or on the tool. It must be much longer than the step: in the slow lab one sshd change needed 130 seconds and a deadline of 120 seconds fired while the change was still finishing. It still ended in the old state. Before the tool goes on it looks at the mark file, not at its own exit codes: in one run of the firewall step `systemctl stop` on the timer ended with 0 six seconds after the rollback had fired (lab 24, T37-2). **A rollback that has fired is a failed run.** The tool then says "NOT hardened", says for the firewall step that the firewall is off, and stops. It never tries the step again by itself. A new run of the tool is the repair: the firewall block of step 7 passed in exactly that state on all three releases. Other tools use the same idea of a confirmed change: Ansible has blocks with a rescue part, and deploy-rs rolls a deployment back when the confirmation does not arrive ([Ansible blocks](https://github.com/ansible/ansible-documentation/blob/devel/docs/docsite/rst/playbook_guide/playbooks_blocks.rst), [deploy-rs](https://github.com/serokell/deploy-rs)).

### Restarts

A restart is the one command whose exit code may be 0 or 255, because the connection can drop before the answer arrives. The tool first runs the boot image check and reads the boot ID. Then it sends the one line of step 11, which looks at the list of inhibitors and calls `systemctl reboot` in the same call. On 26.04 and Debian 13 a refused restart returns 1 and is lost, so that code is a failure and not a "maybe". Ubuntu 24.04 never refuses, and it cut off an `apt-get` of the tool's own within seconds, so there the look at the list is the only guard. Then the tool closes the shared connection with `ssh -O exit <alias>` and asks for the boot ID every 20 seconds over a connection of its own, with `-o ControlPath=none`. Otherwise the poll would talk to the old connection. A plain `true` is the wrong question, because it also succeeds before the machine has gone down. The tool gives up after ten minutes, which is also the default of Ansible's reboot action ([Ansible reboot.py](https://github.com/ansible/ansible/blob/v2.22.1/lib/ansible/plugins/action/reboot.py)).

### A second run, and a run that broke off

A second run is the tool's repair for every doubt, so it must change nothing on a finished server. That was shown on all three releases: after the steps were run again, checksums, modes, firewall rules and unit states were the same, except for one backup file of the password tools (lab 26, tests D6 and T40-4; lab 24, T39-4; lab 13, T33-7). Four steps need care in the code. Step 1 must leave ufw's own rules out when it looks for foreign firewall rules, or the tool refuses its own server. Step 7 loads the firewall again, so the server has no firewall rules twice for some seconds, and `flush-all` leaves two empty kernel tables behind until the next restart. Step 8 must keep the three reboot lines when the update file already has them, or a second run that breaks off leaves a server that never restarts by itself. Step 12 must make no new keys when a config exists, or every client link dies; it does restart Xray, so every run of the tool cuts the open VPN connections once. Every run starts and ends with the leftover check, and a lock folder under `/run` keeps two runs apart; a restart clears it.

Every run ends with one of a few honest sentences: "Nothing was changed", "Half done: run again, or delete the server", "NOT hardened" after a rollback, or the last screen of step 14. For a box without data, "delete the server and order a new one" is a real way back, and the tool should say so.

### Questions, messages and the status check later

All questions come before the first change, and there are about eight: the address, the alias, the life span, the name of the admin user, root's password if the provider set one, a second public key, the decoy site, and the number of people who get a link. An empty answer or a closed terminal means stop. A missing value never becomes a default secret, and the tool has no default decoy. During the run the tool prints one line per step and shows the log only on failure. A message has three parts: what happened, in which state the server is now, and what the person should do ([Command Line Interface Guidelines](https://github.com/cli-guidelines/cli-guidelines/blob/main/content/_index.md)).

The status check is the command for later, something like `<tool> status <alias>`. It sends the script of step S on standard input, judges the answers on the laptop, and changes nothing. It also compares the hash of the running Xray with the tool's own pin and repeats the two dates of the last screen. It treats every answer as hostile input, and without root it says "could not check". The same script, run by the tool at the end of the setup, is the acceptance test for all steps before it.

### In which order to build and test it

**The read-only parts should be built first**: the first look, the joined firewall check, the leftover check and the status check. They are harmless on any server, and together they are the test for every later step. The tests then follow the faults that the lab met. The logic runs against a fake runner. The real steps run on virtual machines from the official cloud images, every week and before a release, because images change without notice. Each test run goes through the order twice, stops after every step and starts again, cuts the network in the middle, restarts in between, boots once with a new instance ID, and triggers every guard on purpose. Molecule has the second run as a fixed test step ([Molecule](https://github.com/ansible/molecule/blob/main/docs/configuration.md)). Ready-made test suites need care: the dev-sec SSH baseline reads only the main sshd file, ignores drop-ins and so fails a correct server ([dev-sec ssh-baseline](https://github.com/dev-sec/ssh-baseline)).

## What an attacker gains from reading the code, and the design rules that follow

**Reading the tool's code gives an attacker the settings and never a key.** That is worth nothing as long as three things hold: no secret, default or fallback value stands in the source; the script creates no weak moment that somebody else can use; and no server ages in silence. The third is the largest risk, and it needs no knowledge of the tool at all. The principle is old. The guide of NIST for server security lists "Open Design" and says: "System security should not depend on the secrecy of the implementation or its components" ([NIST SP 800-123](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-123.pdf)). Saltzer and Schroeder wrote in 1975 that protection should rest on keys, which are easier to protect than a design ([Saltzer and Schroeder](https://www.cs.virginia.edu/~evans/greatworks/1_InformationProtection.pdf)).

| The attacker learns | It saves him | It does not give him |
|---|---|---|
| SSH is key-only, on port 22, with one admin | the time for guessing passwords | a key |
| Which ports are open and which program listens | a port scan of a few seconds | a hole in the program |
| The pinned versions and the update policy | the search for a known hole that fits, once one is published | anything while the box is up to date |
| Where keys and logs lie on the disk | minutes, after he is already inside | the way in |
| What is not watched | care, after he is already inside | the way in |
| The order of the setup steps | the right moment for an attack from the network path | anything once the host key is checked first |
| How every such server looks from outside | the search for targets when a common hole appears | the hole |

Knowledge therefore helps in two places only. It shortens the time after a break-in, and the answer is that nothing of value lies on the box. And it helps to pick targets when a new hole appears, and the answer is that the box was updated and restarted before the wave. The test for every future item is one question: would this line stay if the attacker had it on his screen?

### Three kinds of protection

The checklist items fall into three kinds, and only the last two count as protection. A port number hides little: a study of internet scans found that only 3 % of HTTP and 6 % of TLS services run on ports 80 and 443 ([LZR, USENIX Security 2021](https://www.usenix.org/conference/usenixsecurity21/presentation/izhikevich)). Guessing is constant: one home honeypot saw over 20 million SSH guesses in about 100 days of 2026, most of them for the user `root` ([SANS ISC](https://isc.sans.edu/diary/33086)).

| Kind | Examples | Holds when the attacker knows it? | Verdict |
|---|---|---|---|
| Needs an attacker who does not know | A moved SSH port, a hidden banner, a secret user name, unusual file names | no | Out. It is fewer log lines at best, and nobody reads the logs |
| Needs a secret that is unique per server | The admin's SSH key, host keys, the REALITY private key, user ID, short ID, the VLESS encryption key | yes, while the secret stays secret | The real access control. Every value is made new on each server |
| Holds whatever he knows | Key-only login, the firewall, updates with reboot, the sandbox, AppArmor, few listeners, no panel | yes | The actual protection, and the core of the checklist |
| In between | fail2ban, `ufw limit`, the login penalties of sshd | partly: the limits stand in the code | With key-only login nothing depends on them |

### What a stranger can see, and why stock is best

With stock SSH settings a server of this tool looks on port 22 like any other cloud server of its release. Scanners record a fingerprint of the algorithm lists that every SSH server sends before any login ([HASSH](https://github.com/salesforce/hassh)). In the first lab round the crypto file of round 1 gave every server one constant fingerprint that differs from the stock one, while a current client negotiated exactly the same methods with and without it. So the file adds a mark and no strength. The same holds for a hidden banner, a fixed odd port and unusual firewall answers. Being listed attracts attacks anyway: in a honeypot study, SSH services that were listed by two search engines got 2.5 and 2.8 times as much malicious traffic as unlisted ones ([Cloud Watching, 2023](https://arxiv.org/pdf/2309.13471)). Every public server is listed sooner or later, so this is a reason to be boring, not to hide.

What was attacked in bulk in the past was never an SSH fingerprint. It was a web panel or a default. In October 2024 one hosting panel had 21,761 reachable servers, and after one night of a ransomware attack about 400 were left online ([BleepingComputer](https://www.bleepingcomputer.com/news/security/massive-psaux-ransomware-attack-targets-22-000-cyberpanel-instances/)). The install script of another panel gave nearly all installations the same database password ([CVE-2026-24840](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/24xxx/CVE-2026-24840.json)), and a built-in fallback for its login secret let strangers become admin ([CVE-2026-45631](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/45xxx/CVE-2026-45631.json)). This tool has no panel, no web page, no port of its own and no default value. That is its best property, and it should stay.

The rule in one line is: **secrets differ, settings do not.** Keys, IDs, the decoy site, the provider and the dates differ from server to server. File names, unit names, ports 22 and 443 and the firewall rules are the same everywhere, and that is a strength, because the setup can be tested, documented and checked. Random ports, names and orders are theatre that costs tests and help. The lab showed the rule at work: two 24.04 servers that were made from the same text with the same admin keys differed only in the machine ID, the SSH host keys and Xray's config with its keys, and all of these are made on the server (lab 24, T39-8). One cluster risk stays: all servers of the same month run the same Xray version. The answers are the sandbox and the "rebuild by" date, not variety.

### The weak moments that anyone can read in the code

The order of the steps is public, so the weak minutes are public too. Most of them cannot be used, because no other person has access to the server yet. Three kinds of attackers matter: bots that guess passwords, somebody on the network path, and whoever holds the provider account.

| Moment | Who can use it | What closes it |
|---|---|---|
| From the order to the first run | Bots, only with a weak root password | Give the provider a key with the order. Run the tool the same day |
| First contact, the host key is not known yet | Somebody on the network path, who can pose as the server | Compare the fingerprint with the provider's console before any secret is sent. Never accept a key blindly for a password login |
| A long upgrade while password login is open | Bots | Close SSH first, then upgrade |
| The first package download on an old image | Somebody on the network path to the mirror: an old apt could be made to install a false package as root ([CVE-2026-109518](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/109xxx/CVE-2026-109518.json)) | Update apt alone first, with `-o Acquire::Retries=0`. The Ubuntu images of December 2026 already have the fix ([Ubuntu](https://ubuntu.com/blog/apt-vulnerability-fixes-available)) |
| A rollback timer is armed | Somebody on the network path can cut the connection between "apply" and "disarm". The server is then as weak as at the start, not weaker | The rollback undoes only its own step. The tool says "NOT hardened" and stops |
| Step 7 runs again on a finished server | Anybody on the internet: the server has no firewall rules twice, for some seconds each time | Nothing to close. Only SSH with keys and port 443 listen then, and the leftover check has looked for other listeners at the start of the run |
| A fresh Debian 13 server, until step 7 | Anybody on the internet can reach the name service of `systemd-resolved` on port 5355, as on every fresh server of that image | The firewall of step 7 and the file of row N-050. Run the tool the same day |
| A secret in a command line | No outsider, but `sudo` writes its command line to the journal for good | Secrets only on standard input |
| A file with a private key is written before its mode is set | Another local user or program on the laptop | Final mode at creation, a temporary file in the target folder, then `mv` |
| A new cloud-init instance ID after a restore or a move | Whoever has the provider account and the first password, on the web console | The marker file `/etc/cloud/cloud-init.disabled`, right after the first boot |
| The end of the run | No outsider | A last step that deletes uploads and old copies and lists what stays on purpose |

The secrets that matter come last. When the REALITY key is made, password login is closed, the system is patched and the firewall is up. If something looks wrong in the first minutes, for example a host key that differs or an unknown user, the answer for a throwaway box is not analysis. The admin deletes it and orders another.

### The real danger is who can write to the code

An attacker gains little by reading the tool and a lot by changing it. The tool runs first on the admin's own computer, with his SSH agent and his files, and only then as root on the server. So the laptop is the better prize, and the supply chain protects more than the VPN box. The chain is short today: one account, one repository, no Python packages, one zip file and the signed packages of the distribution. It should stay that short.

The incidents of the last years show where such chains break. In March 2026 malicious versions of a very popular npm package were published through what looked like a hijacked maintainer account with a long-lived token ([InfoQ](https://infoq.com/news/2026/04/axios-supply-chain)). In 2025 and 2026 the tags of two widely used GitHub Actions were moved to malicious commits ([CVE-2025-30066](https://github.com/CVEProject/cvelistV5/blob/main/cves/2025/30xxx/CVE-2025-30066.json), [CVE-2026-33634](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/33xxx/CVE-2026-33634.json)). Bad versions of two PyPI packages were downloaded over 119,000 times in 2.5 hours ([PyPI incident report](https://blog.pypi.org/posts/2026-04-02-incident-report-litellm-telnyx-supply-chain-attack/)). And in 2018 a changed installer of a hosting panel sent the admin password of every new server to the attacker, through the same address that the clean installer used for a harmless "new install" ping ([ESET](https://www.eset.com/blog/en/home-topics/cybersecurity-protection/new-linux-chachaddos-malware-distributed-servers-vestacp-installed/), [CVE-2018-25117](https://github.com/CVEProject/cvelistV5/blob/main/cves/2018/25xxx/CVE-2018-25117.json)). For proportion: the notes found no case in which an Xray release or its install script was tampered with, and the backdoor in xz of 2024 never reached a released Ubuntu ([CVE-2024-3094](https://github.com/CVEProject/cvelistV5/blob/main/cves/2024/3xxx/CVE-2024-3094.json)).

The defence that fits a project with one maintainer takes about one hour. The account and the mail account behind it get a passkey or a security key, with recovery codes on paper. A ruleset for `main` and for the version tags forbids force pushes and deletions ([GitHub rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)). Release immutability is switched on, so that tags cannot be moved and every release gets a signed attestation ([GitHub immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases)). The version and the SHA-256 of Xray stand at one place in the source, with the date of the check. There are no publishing tokens. Third-party Actions, if any are used, are pinned by commit hash and get no secrets. A `SECURITY.md` and private reporting tell a finder where to go. And the README says where the tool can be had and where it cannot, so that nobody installs a package of the same name from a stranger. OpenSSF Scorecard rates unsigned releases and unprotected branches as high risk, and it also names the price of pinning: it "can inhibit software updates" ([OpenSSF Scorecard](https://github.com/ossf/scorecard/blob/main/docs/checks.md)). That price is real here, because the pinned Xray gets old, and it is the reason for the "rebuild by" date.

One rule protects the users from the author himself: **no channel from the project to running servers.** There are no reports, no list of servers and no file that servers fetch on a schedule. Algo states the reason best: its developers have no access to any deployed server, and this "prevents scenarios where we are legally compelled or hacked to push down backdoored updates that surveil our users" ([Algo FAQ](https://github.com/trailofbits/algo/blob/main/docs/faq.md)). A scheduled download of a list from the tool's own repository, which the roadmap of the tool considers, would be such a channel and should be dropped; the list can be refreshed when the admin runs the tool.

### Eighteen design rules

The first four rules decide whether the open source is a risk at all. The next eight decide how strong one server is. The last six decide whether the project itself stays harmless.

| # | Rule | Reason |
|---|---|---|
| 1 | Assume that the attacker has the source open | What needs his ignorance fails for all servers on the same day |
| 2 | No secret, no default password and no fallback value in the source. A missing value stops the run | One value in the code is a key to every server |
| 3 | Every secret is new per server, from the system's random generator, best on the server itself. Never derived from a name, an address or the time | One lost server must say nothing about the others |
| 4 | No management interface on the network. SSH is the only way in | Panels are what gets hit in bulk |
| 5 | Close first, then build: host key, key login, lockdown, firewall. Only then the slow upgrade, and Xray last | The order is public, so the weak minutes are too |
| 6 | Every risky step ends closed, or restored and reported. Never "restored and silent" | A rollback opens the server again, and somebody on the network path can cause it |
| 7 | Secrets only through standard input. Files get their final mode when they are created | Command lines land in process lists and logs. A mode that is set later leaves a gap |
| 8 | What strangers can reach must heal itself: automatic updates and automatic reboot | Nobody comes back to do it |
| 9 | What cannot heal itself gets a cage and an end date | A sandbox limits the damage, a date limits the time |
| 10 | Every pin has a hash, a date and an owner | A pin protects against bad releases and against good ones |
| 11 | Nothing from the internet runs as root unless a hash or the distribution's signature covers it | The installer is the best place for an attacker |
| 12 | The defaults are the safe setup. Pressing Enter must give a safe answer | A user who runs the tool once reads nothing twice |
| 13 | No channel from the project to running servers, and no reports back | Nobody can then force or hack the author into attacking his users. A list that does not exist cannot leak |
| 14 | As few foreign parts as possible | Each one is a door into the admin's laptop |
| 15 | Guard the account, the tags and the releases | Reading the code helps little. Writing to it is everything |
| 16 | Look like the stock distribution. No mark without a gain | The biggest crowd is the best place to stand |
| 17 | Secrets differ, settings do not. No random ports, names or orders | Fake variety costs tests and help and protects nothing |
| 18 | Show everything and say what is missing: a plan mode, the read-only check, comment lines, a page of limits, a last screen with the end date | It turns the open source into the user's advantage, and it moves the responsibility to where the knowledge is |

Rules 2, 3, 7 and 16 can be tested by machine: search the source for strings that look like keys, run the generators twice and compare, check the mode of new files, and compare the SSH fingerprint of a finished server with a stock one. According to the notes, which read the code of the tool's first version and did not run it, that version already follows the rules that apply to it, with two small gaps. It writes its config file first and limits the mode afterwards, and it has no hash of the Xray zip. It also prints the client link to the terminal, where it stays in the scroll-back, and it always uses the tool's name as the name of the connection in the link.

What the tool leaves on the server follows the same thinking. A comment line in each written file and one small state file without secrets help the owner, and they tell an intruder who is already root nothing new. Everything that was only needed during the run is deleted in step 13. Nothing tells anybody that the server exists.

### The text that moves the responsibility

The author's second statement is already covered in law: the notes read the tool's licence, which is the AGPL version 3, and its sections 15 and 16 exclude warranty and liability. The README only has to say the same in plain words, and it must not promise more than the licence, so no "secure", no "hardened" and no compliance claim. "Do your own hygiene" works only if the user knows which hygiene, so the page names five concrete things. The notes drafted the following text. Each line under "What the tool does" must be true for the release that ships with it.

```text
Security model and limits

This tool is open source. Everybody can read what it does to your server,
attackers included. That is fine, because nothing here depends on secrecy.
Every key, ID and password is made new for your server. None of them is in
this repository.

What the tool does
  Login only with your SSH key. No passwords over SSH, no root login.
  Only two doors are open: SSH and port 443.
  The system installs its security updates by itself and restarts when it has to.
  Xray runs as its own user and can touch almost nothing else.
  No web panel, no remote control, no reports. After the setup, this project
  has no connection to your server.

What the tool does not do
  It does not watch your server.
  It does not update Xray later. Build a new server by the date that the tool
  shows you at the end.
  It does not protect you from the provider, who can read the server's disk
  and memory.
  It does not make you anonymous. It does not promise that your server is
  never found or blocked.

Your part
  Turn on two-factor login for your provider account.
  Keep your SSH key and the client link to yourself.
  When the tool asks, compare the server's fingerprint with the one in your
  provider's web console.
  Keep nothing else of value on this server.
  If something looks wrong, delete the server and build a new one.

No warranty
  This is a personal project. I did my best, and I may have missed something.
  You use it at your own risk: see sections 15 and 16 of the LICENSE.
```

## The decisions that only the author can make

Each question below has two or more answers that can be defended, or it is about taste, effort or the project itself. Each has a default, and the checklist above already uses the defaults, so the list works as it stands. Where the lab rounds changed the evidence, the last column says so. Three questions got new evidence after the first version of this report: Q16, Q12 and Q9. The first six questions should be answered first, because they change what the tool writes or what the user sees.

| # | Question | Options | Recommended default | What the lab rounds added |
|---|---|---|---|---|
| Q3 | What is the way back when SSH no longer lets the admin in? | (a) A random password of 20 or more characters for the admin after the hardening, shown once, proven by one login on the provider's console. (b) No password: a lockout means a new server. (c) The provider's root password stays valid on the console | (b), said in one clear sentence before the start: "If you lock yourself out, you order a new server." (a) as an option for people who want to keep the server | (a) works on the serial console of 26.04, and SSH with the same password stays refused (D10). The emergency shell shows only on the serial console (B5). On Debian 13 a locked root gets no emergency shell at all without the two files of row N-038, and a root shell with them (note 34, T6.2). No graphical console was tested, so the tool must not promise one |
| Q9 | Where are the secrets of Xray made, and does the laptop keep a copy? | (a) On the server, no copy. (b) As (a), plus an option "keep keys": one file, `config.json`, mode 0600, on the laptop. (c) On the laptop, as in the first version | (b), with the option off. Never after a suspected break-in | Making them on the server ran on all three releases. The rebuild with kept keys works: a new server with the kept `config.json` took the old client links at once, from 24.04 to a new 24.04 and to a new 26.04, and with new keys every old link was refused (note 36, E9). So "keep keys" does what row 10.2 says, if you want it |
| Q10 | Does a `dns` section with an account at a DNS service stay in Xray's config? | (a) No `dns` section; Xray uses the server's own resolver. (b) An option that the user has to switch on | (a). When the account ends, every connection dies and the server still looks healthy. The account number would also tie all servers of one user together | The config of the full run had no `dns` section and worked (D2). With real clients no site name was written anywhere (L2) |
| Q11 | Which dates does the user get, and what happens on them? | "Rebuild by" after six or up to twelve months. The month in the name of the client link, yes or no. A timer that closes the proxy at the end of the release, yes or no | Six months, at the latest one month before the end of the release. The month in the link name: yes, and never the tool's name. The closing timer: an option that is off | The closing timer was not reached on a booted machine (B9) |
| Q7 | Who downloads Xray? | (a) The laptop downloads, checks and uploads. (b) The server downloads, and the tool's hash is checked there | (a). It also works where the server cannot reach GitHub. With the hash in the tool's source both are equally safe | (a) ran in the full run on both releases. A changed and a cut-off zip were refused (E1, 26.04) |
| Q1 | May the server take all updates, or only security updates? | (a) Security and `-updates`. (b) Security only | (a). Kernel fixes come 1 to 8 days earlier. (b) only on a server whose SSH port was changed | Both lists were written in the full run, and both servers updated and restarted themselves (D5). On Debian 13 the security archive is on as shipped and brings the kernel fixes. `-updates` holds little there, so that list is an option on Debian (note 34, T1.2) |
| Q2 | When may the server restart by itself? | (a) `now`, right after the daily update run. (b) An hour that suits the users, after 07:00 server time, with a random minute per server. (c) One fixed time for all servers | (a), with (b) as a setting. (c) is out: a group of servers that go away in the same minute can be recognised | Both servers restarted themselves about one hour after the daily run began, on the slow lab host (D5). In the later rounds a server of each of the three releases did the same in a test night |
| Q4 | ufw, or one generated nftables file? | Same protection. ufw is known to more people, but its status command proves nothing | ufw, with the joined check | The joined check and the repair were proven for ufw (C1, C2), on Debian 13 too (note 34, T3.2). Nothing was run for the nftables file |
| Q5 | What may the sshd file change besides the locks? | The locks only; the `PerSource` pair; a crypto file | The locks and the `PerSource` pair. The crypto file is an option that is off | The pair was written in the full run; its effect with the real service was not reached (C7) |
| Q6 | Does the tool offer fail2ban at all? | Yes, as an option; or no | Not offered. One paragraph in the documentation | Not reached (C6) |
| Q8 | Is there a command that upgrades Xray on a running server? | None; a command that a person starts; a timer | None, and never a timer. The answer is a new server | Nothing new |
| Q12 | How small may the server be? | (a) 1 GB as the recommendation for every release, 512 MB allowed only with the swap file on. (b) 1 GB for everything. (c) No limit | (a), checked before the first change. The first version of this report said "512 MB only with 24.04" | An idle 26.04 with 512 MB wrote a whole image with 66 MB to spare; with 100 MB more in use and no swap the machine froze (A1). With the swap file of step 8 the kernel update passed with 512 MB on all three releases. Without it 24.04 froze too (note 35; note 34, T2.5). So the release no longer decides, the swap file does. 1 GB stays the honest recommendation |
| Q13 | One profile, or two? | (a) One core profile. (b) Two, "months" and "full" | (a), with the cloud-init layer, the root lock, the removal of the default user and BBR inside. A second profile doubles the tests | The core as defined here is what ran end to end (D2) |
| Q14 | Fallback to the older kernel, and a restart after 30 days? | On or off | Off until both are tested on a booted machine | Both tests were not reached (A2b, A8) |
| Q15 | One restart during the setup, or two? | (a) Two: after the upgrade and at the very end. (b) One at the end | (a) | Two restarts ran in every full run, on all three releases |
| Q16 | Which releases? | 26.04, 24.04, Debian 13, Debian 12 | 26.04, 24.04 and Debian 13, each on its official image. No new server on Debian 12. The first version of this report said "Debian 13 after one test on a real server" | Debian 13 was booted in the third round. On the official image the whole order ran three times, both rollbacks fired for real, and a server updated and restarted itself in a simulated night (notes 33 and 34). It is now proven in the lab nearly as far as the two Ubuntu releases. A few corrected lines did not run there, above all the Xray install lines of step 12 and the new lines of the status check; the table in the next section names them. No release was tested at a real provider, so one run on a rented server is still owed for all three. Debian 12 was not tested and stays out |
| Q17 | Another SSH port? | Offer it or not | Not offered | A port change that went wrong closed port 22 as well until the rollback fired (B2). On Debian 13 `sshd -t` does not even see a port that is taken (note 34, T4.3) |
| Q18 | An own admin user, or the image's default user? | Own user; or keep the image's user | Own user. The name is asked, with a neutral suggestion | Ran on all three releases. After the removal of the default user one failed unit stays until the next restart, unless it is reset |
| Q19 | Remove rsyslog, and how long do logs stay? | Keep or remove; number of days | Remove it on the standard Ubuntu images. The journal keeps 14 days and 200 MB | Minimal images have no rsyslog. With real clients no user address was found in the logs (L2) |
| Q20 | The project itself | Drop the scheduled download of lists to servers; protect the account; settle the name on PyPI; keep the dependencies empty | Yes to all four | Nothing new |
| Q21 | When does the pin move to the next Xray? | Now; after seven days; never | Stay on v26.11.9 for now. Look at the releases page once by hand, then repeat the Xray tests with the new version. Later: wait seven days after each release | The Xray tests ran with v26.11.9 only |
| Q22 | One user ID per person? | One for everybody; one per person | One per person. Ask for the number of people; the default is 1 | Taking one link back was tested on 24.04 (L5) |
| Q23 | Native Windows, or only WSL 2? | Both; WSL 2 first | WSL 2 first, native Windows after a test on a real machine | Nothing was run on Windows |
| Q24 | Ask for a second, offline key? | Ask; do not ask | Ask once. "None" is a valid answer | Nothing new |

Question Q21 needs one more sentence. Xray v26.12.22 came out on 22 December 2026 and prints a deprecation warning for `finalRules`, which it renames to `firewall` ([Xray source, v26.12.22](https://raw.githubusercontent.com/XTLS/Xray-core/v26.12.22/infra/conf/freedom.go)). It also updates a library with a known hole that v26.11.9 still carries ([CVE-2026-116591](https://github.com/CVEProject/cvelistV5/blob/main/cves/2026/116xxx/CVE-2026-116591.json)). The notes read in the source that this setup does not reach that code, so there is no hurry, but the config of step 12 must be tested again before the pin moves.

The lab rounds and the merged list left some smaller decisions open. None of them stops the tool; each has a default in the checklist.

| Decision | Options | Recommended default | Why |
|---|---|---|---|
| HTTPS for the distribution's package servers (N-045) | Change the sources to HTTPS, or leave them | Leave them. An option at most, and off | Updating apt first closes the known hole on the network path. A wrong clock stops updates with HTTP too (lab 24), and the test with HTTPS gave no result. A silent stop is the worse fault on a box without a reader |
| Compare the host key also when the first login uses a key (1.2) | Always; or only for a password login | Always pin. Compare where the console shows the fingerprint, and say so when it was not compared | A false server would get this user's VPN traffic, even if it cannot use the key |
| The emergency-mode drop-in (L2-2) in the core | Core; or extended | Core | Both Ubuntu releases met the fault by accident: a disk that answered late left a healthy server without SSH for ever. The drop-in brought it back by itself, on Debian 13 too (T33-12) |
| Time limit of the status check (N-093) | 60 s, 120 s, or longer | 120 s. A cut-off answer is reported as "could not check", and the admin runs it again | A real server should need seconds. On the most overloaded lab machine two of three runs took longer than 120 s, so the limit must never turn into the word "bad" |
| How Xray's zip is unpacked | `unzip`, installed in step 6; or `python3 -I -m zipfile -e` | The Python line, so that one package less is installed | It ran on the standard images of both Ubuntu releases (lab 26, E1; lab 24, note 36). The `unzip` way ran in every full run, on all three releases. Test the Python line once on a minimal image and on Debian 13 before the switch |
| The dracut line on 26.04 (N-052) | Only on small servers; or always | Always, without asking | It is one line without a price. Under a real update with 512 MB it cut the peak of the compressor from 158 MB to 17 MB. Alone it was not enough when memory was short: the swap file is the cure (note 35, A1). So the row is rated recommended now, and the line is still written always |
| The two time-limit drop-ins for the daily apt units (N-057, N-058) | Write them; or wait for proof | Write them | The files were written in the full run and did no harm. Their effect on a hung download with the real unit was not reached (B6) |
| Where a decoy site comes from (N-073) | The user picks one; the tool suggests one | The user picks. The tool has no default and the documentation has no ready example | A shared decoy ties all servers together. Nobody has answered how to find a site that will exist for years |

## What was tested live, and what was not

**Three statements limit everything in this report. No real provider was used. Every machine was emulated, and most tests ran once. And Debian 12, arm64 and IPv6 from outside were never tested.** Every row carries its own proof label, and this section gives the whole picture in one place.

All live tests ran on emulated QEMU machines without hardware acceleration, started from official cloud images: Ubuntu 24.04 and 26.04, each as the standard and as the minimal image, and Debian 13 as `debian-13-genericcloud-amd64`. The machines shared four processor cores, up to eleven of them at once in the second round. The results about behaviour are valid: what a command returned, what a file did after a restart, whether a login worked. The times are not valid for a real server, and one finding, the emergency mode after a slow disk, was itself caused by the slow host. Many tests ran only once.

There were four lab rounds. The first looked into the four Ubuntu images and rehearsed the round-1 list on both releases. The second had six packages of tests, and the next table shows what it reached. A "no" in that table means "not in the second round". The third round booted Debian 13 and ran most of the Ubuntu tests that the second had not reached. The fourth tested the twelve corrections on both Ubuntu releases. The table after the next one shows what these two rounds added.

| Test | Subject | 24.04 | 26.04 | Result in one line |
|---|---|---|---|---|
| A1 | The daily update on a small server | no | in part | A whole boot image with 1024 MB, and with 512 MB when idle. With 100 MB more in use the 512 MB machine froze. The runs with swap and with the dracut line came in the third round |
| A2a | A cut-off boot image | no | yes | "Unable to mount root fs". The server stays dead |
| A4 | A swap line glued to the line of `/` in `/etc/fstab` | no | yes | The root file system is read-only after the next boot, and the unit that should prevent it reports success |
| A5 | The sysctl file after a real boot | no | yes | Every line is active, without a modules file |
| A6 | A kernel crash | no | yes | With `kernel.panic = 10` the server comes back, with 0 it stays dead |
| A7, D9 | A restart while apt works | no | yes | Refused and lost, also for root and without `polkitd` |
| B1 | The rollback timer as root | yes | yes | `--on-boot=` fires exactly once. A calendar time follows the clock, a countdown starts again at every reload |
| B2 | sshd changes that go wrong | yes | yes | One undo script brought SSH back in every case. Open sessions survived everything |
| B3 | The firewall without the SSH rule | yes | yes | New logins time out, the rollback opens the server again, and afterwards there is no firewall |
| B4 | cloud-init off early, then a new instance ID | no | yes | The marker file protects everything. `99-local.cfg` alone keeps only the host keys and the host name |
| B5 | The emergency shell with a locked root | no | yes | A root shell, but only on the serial console |
| B6, first part | An interrupted dpkg run | yes | yes | It stops the daily updates in silence, and the repair drop-in cures it |
| B7 | Writing files and long jobs | no | yes | `install /dev/stdin` fails the second time. The unit pattern tells success, failure and timeout apart |
| C1 | Firewall checks and repairs | yes | in part | The joined check sees every tested fault. The usual repairs lock the server |
| C2 | A firewall file that cannot be loaded at boot | yes | no | The server is half dead: the open ports answer, its own connections do not |
| C3, three of four parts | IPv6 between two machines | yes | yes | ufw's IPv6 half works. A switched-off IPv6 is back on the network card after a restart |
| C4 | A copy with another network card | yes | no | No network. Only the console is left |
| C5 | Two extra firewall rules | no | yes | Both survive a reload. Only the ufw rule survives a restart |
| D1 | The first look on an untouched minimal image | finished server only | yes | A missing tool looked like "no rules"; corrected |
| D2 | The whole order, start to end | yes | yes | No failure, no hang, no question, no lockout |
| D3 | The first kernel update on a minimal image | no | yes | It installs the tools and builds a boot image. A cut-off image does not stop this image type |
| D4 | An edited packaged file during the upgrade | yes | yes | No question, and the edited line stays |
| D5 | A night without anybody | yes | yes | Both installed everything and restarted themselves |
| D6 | A second run | checks only | yes | Nothing changes except one backup file |
| D7 | The status check idle, after a restart, under load | yes, without load | yes | Right in every run, but slow on the lab host |
| D8 | Audit tools before and after | ssh-audit only | ssh-audit only | The same findings before and after. Lynis did not finish |
| D10 | A console password, proven with a word | no | yes | Works on the serial console |
| X1 | Core rows that were not in the full run | yes | yes | They fit on the finished server and survive a restart |
| X2 | A finished server that stops in emergency mode | yes | yes | A drop-in makes it restart itself |
| X3 | The sshd file without `LogLevel`, the newer reload command | no | yes | Both work |
| E1, E7 first part | Xray by own steps; a broken config on the first day | no | yes | Same files as the official script; a changed zip and a broken config are refused before anything starts |
| E2 | Restart after kills and with a busy port | no | yes | Xray always comes back. A broken config does not heal by itself |
| E4 | The TLS health check | no | yes | It tells a hung Xray from a dead decoy, and needs a second try on a slow server |
| E5 | BBR and Multipath TCP on the running service | no | yes | `bbr` on Xray's listener, no MPTCP listener |
| L1, L2, L3, L5 | What a finished server writes about its users, with real Xray clients | yes | no | Nothing in normal use. ufw's shipped log level is the exception. A link that was taken back stops working |

The third and fourth rounds added the following. Names like T39-8 point into the notes: T39-8 is in note 39. An empty cell means that the test was not run on that release in these two rounds.

| Test | Subject | 24.04 | 26.04 | Debian 13 | Result in one line |
|---|---|---|---|---|---|
| T33-4, T33-8, T33-14 | The whole order on Debian 13 | | | yes, three runs | No failure, no question, no lockout: as written on the newest image, as written on an image with 40 waiting updates and a new kernel, and once more with the corrections of steps 5, 6, 7, 9 and 10 |
| T39-8, T40-8 | The whole corrected order on a second untouched minimal image | yes | yes | | From the first login to the last check without a stop, in 34 and 33 emulated minutes. The first try on each release had stopped at step 10 with a false alarm |
| T39-1 to T39-7, T40-1 to T40-6 | The corrected order in parts, on minimal images: first try, long steps as units, boot image check, emptied firewall rules, status script | yes | yes | | Every correction worked at its place. Two checks gave false alarms and were changed: the boot image loop on both releases, and the listener check on 24.04 |
| T37-1 to T37-7 | The corrections one by one, each fault first and then its cure, on the 24.04 standard image | yes | | | The faults and cures of corrections 1, 3, 5, 6 and 7 were confirmed. The fault of correction 2 does not exist there for the unit that runs apt. New: a dpkg repair that heals nothing (correction 10) |
| T38-1 to T38-23 | The same on the 26.04 standard image | | yes | | The faults and cures of corrections 1, 4, 5, 6 and 8 were confirmed. Correction 2 as on 24.04 |
| T33-7, T39-4, T40-4 | A second run of the steps | yes | yes | yes | One backup file changed, `/etc/shadow-`. On Ubuntu, where step 12 was part of it, Xray was restarted once |
| note 34, T1.3; T39-9; T40-7 | A night without anybody | yes | yes | yes | Each server installed its waiting updates, restarted itself and came back with SSH, the firewall and Xray. On Debian 13 the clock was moved and the timers did the rest. On Ubuntu the two update services were started by hand |
| T33-5, T33-6, T33-10; note 34, T4.3 | Both rollbacks on Debian 13 | | | yes | Both fired for real and gave the login back |
| note 34, T3.2 and T3.3 | The firewall check and the repair on Debian 13 | | | yes | Nine damaged states were named and repaired |
| T33-3, T33-12; note 34, T6.2 | Emergency shell and emergency mode on Debian 13 | | | yes | No shell for a locked root without the two files, a root shell with them. The drop-in restarts the server by itself |
| A1 (note 35; note 34, T2.5) | The daily kernel update with 512 MB | yes | yes | yes | With the swap file it finished on all three. Without swap both Ubuntu releases froze when more memory was in use, and Debian 13 passed. On 26.04 the dracut line alone was not enough |
| A2a, A4, A5 first part, A6 (note 35; note 34, T2.4; T33-16) | The other parts of package A | yes | | A2a, A6 | 24.04 behaves like 26.04: a cut-off image stops the server for good, a glued swap line makes `/` read-only, every sysctl line is active after a boot, and `kernel.panic = 10` brings the server back. On Debian 13 a cut-off image ends in an `(initramfs)` prompt, and the server came back after a crash |
| A7 (note 35); T37-7; T33-11 | A restart while apt works | yes | | yes | 24.04 never refuses. It waits for the daily update, and it cut off an `apt-get` of the tool's own within 11 s. Debian 13 refuses like 26.04, with other words |
| E1, E2, E4, E5 (note 36; note 34, T5.1 and T5.2) | Xray's service tests on the other releases | yes | | in part | 24.04 gives the same results as 26.04, with the score `1.4 OK`. On Debian 13 the three unit files work unchanged, with the same score |
| E3, E6, E7b, E8, E9, E10 (note 36) | The Xray tests that the second round had not reached | yes | yes | | The bind rules and address lists behave as predicted. A decoy name that points nowhere is seen by the TLS check only. A full disk closes neither SSH nor Xray. Kept keys bring the old links back. One rule closes the server's own address for VPN users |

Not every corrected line ran on every release. The next table says which text ran where. "Full run" means that the text stood at its place in a whole run from the first login to the last check. The numbers are those of the twelve corrections in the section "Where the first research round was wrong", where a table says in one line what each one is.

| Correction | Debian 13 | Ubuntu 24.04 | Ubuntu 26.04 |
|---|---|---|---|
| 1, the new block of step 7 | four states, full run | four states, full run | four states, full run |
| 1, the piece `\|\| exit 1` | not run | not run | run, also in the full run |
| 2, the needrestart file | fault and cure, full run | no fault for the calling unit, the file protects other units, full run | the same as 24.04 |
| 3, the loop of the release | run, full run | run on both images, but a simpler form stood in the full run | run, full run |
| 4, new name and `restart` | not run | run, full run | run, full run |
| 4, removal of the half file, wait for the port | not run | not run | run. The wait also in the full run |
| 5, the repair block | nine damaged states | two states, one of them with three kinds of damage at once | five states |
| 6, `grep -s` and the exit codes | run, full run | run, full run | run, full run |
| 7, look and restart in one call | not run in this form. A restart is refused there | run | not run in this form. A restart is refused there |
| 8, the Multipath TCP line | not run | run, full run | run, full run |
| 8, the two `key=value` lines | not run | run as printed, full run | run in a slightly other form, full run |
| 9, one update file for all releases | run, full run, night | run, full run, night | run, full run, night |
| 10, `dpkg --audit` after the repair | not run | run, one case | not run |
| 11, the new listener check | not run | run, full run | not run |
| 12, the line for row 4.1 | not run | not run | run |

The following points are still open after four rounds. The checklist keeps the cautious verdict for each of them.

| Not tested | What stays open | What the checklist does until then |
|---|---|---|
| A real provider, and a provider's own image of any release | Panels, provider firewalls, metadata services, another default user or other SSH files, a first login with a root password on Debian | Step 1 looks before anything is changed and stops on what does not fit. One run on a rented server is owed before the first release |
| IPv6 from outside, arm64, Debian 12 | Whether the IPv6 rules hold against a real sender; the arm64 file of Xray; every cell about Debian 12 | ufw writes both families, and its IPv6 half worked between two lab machines (C3). There is no arm64 pin. No new server on Debian 12 |
| Real waiting times | A night with the real random delays of the timers; the 15 minutes of the emergency-mode drop-in, where 45 and 90 s were used; weeks of uptime | The values stay as written |
| The cells "not run" of the table above | A corrected line on a release where it did not run | The lines are the same plain shell on every release. The author's own test runs are the first run for these cells |
| Step 7 with one SSH call per line; a rollback that fires while the block is still in its `ufw` lines | Whether the block is safe when it is not sent in one piece | The block is sent as one script on stdin. When the mark file is there, the tool stops and says that the firewall is off |
| An apt that starts between the look and the restart | The short gap in the one line of step 11 | The setup stops the two apt timers from step 6 to step 13, and the look and the restart are one call |
| A first full upgrade with 512 MB | With 512 MB only the kernel update was run | 1 GB stays the recommendation, and the swap file is on before the upgrade |
| A2, second part, and A3; the kernel hook of row L2-7 | Whether two small files make the server fall back to the older kernel; a start without any boot image; a hook that checks a new image | The fallback and the hook are off. The boot image check before every restart is the protection |
| A5, second part | Whether a deleted sysctl file lives on in the boot image of 26.04, and whether the rebuild of row N-061 removes it | The row stays recommended for 26.04 |
| A8, B9 | A restart after 30 days of uptime; a timer with a date; a file that must not outlive a restart | Both timers are options that are off. A temporary sudo rule is never used |
| B5 on 24.04; B7, third part | The emergency shell on 24.04; what stays on the server when the local `ssh` is killed | The two files are written on every release. The server-side time limit stays recommended |
| B6, second and third part | Whether the two time limits end a hung download and a hung installation of the real units | The files are written. Their effect is proven only with test units |
| B8 | First contact with a root password through an askpass helper; a connection that freezes during the login | The hard local time limit stays a must, from tests with the client alone |
| B10 | Back to a plain `ssh.service` on Ubuntu | Left out. The socket stays |
| C3, fourth part; C4 on 26.04 | One more IPv6 case; the copy on 26.04 | "Never switch IPv6 off" and "never clone" stay |
| C6 | fail2ban | Not offered |
| Most of C7 | `sudo` without a name server; the `PerSource` pair with the real service | The pair is written; its proof is from a network namespace |
| The load test of D7 on 24.04 | The status check on a loaded 24.04 server | Shown on 26.04 only. On 24.04 it ran on idle servers |
| Lynis in D8; OpenSCAP | Scores before and after | No score is claimed anywhere |
| The rule of row N-079 with an IPv6 address | Whether the entry also closes the server's own IPv6 address | The row stays optional, and says that IPv6 needs its own entry |
| L4, L6, real phones | Teardown on a live server, the relay case, phone apps | Rows stay as written from tests in network namespaces |
| HTTPS package sources with a wrong clock | Whether HTTPS adds a new way for updates to stop | No result: the control run failed too. The option stays off |

Some things could not run in this lab at all. No test touched a real provider, so nothing is proven about panels, provider firewalls, metadata services, a new address after a change in the panel, NAT, or real IPv6 from outside. Debian 13 always means the official image. A provider's own Debian image can differ in the default user, the SSH files, the apt sources and the settings of cloud-init. Debian 12 was never booted, and every cell about it comes from documents, package sources or own knowledge. The notes had listed 26 open points for Debian. The third round settled them on the official image, all but three: a provider's own firewall, templates with ifupdown, and fail2ban (note 34, T6.6). The probe of a closed port from outside was not possible through the lab's port forward. No Windows machine, no Mac and no phone was used; the client side was tested with OpenSSH on Linux only. Nothing ran on arm64, and the hash of the arm64 file of Xray was never fetched. Nothing ran for weeks, and the lab had no time servers.

Three changes to the servers existed only because of the lab's network: a proxy setting for apt, package sources rewritten to `https://`, and a certificate of the lab's own proxy. Debian 13 needed only two of them, because its official image ships `https://` sources. A fourth lab line was one `allow` rule in Xray's config for the lab's web server, and some test machines had a console password for the admin. None of them is a step of the setup, none of them belongs on a real server, and none proves anything about the option to use HTTPS for package servers.

One limit of the first full runs is gone. In the second round six core rows were not part of the end-to-end run: the two files for the emergency shell, the dpkg repair before the first package, ufw's log, the journal limits, the LLMNR file and the look at the apt locks. The sshd file still held a `LogLevel VERBOSE` line then, and the reload used `systemctl reload ssh`. In the later full runs all of this stood at its place in the order, with the final forms of the sshd file and of the reload: on Debian 13 in all three runs (T33-4), and on both Ubuntu releases in the corrected runs (T39-8, T40-8). One exception stays: the look at the apt locks did not run on 26.04.

## Conclusion

The work that is left is not on the checklist. No hardening item is missing: the list was held against the benchmarks, against other setup tools and against an attacker who reads the code, and what remains was run from start to end on three releases. The first version of this report named four runs that were missing. Three of them are done. Debian 13 ran the whole order three times. The memory runs showed that the swap file saves a small server and that the dracut line alone does not. And the Xray service tests gave the same results on 24.04 as on 26.04. These runs also found twelve faults in the steps as they stood, and the cures are part of the checklist now. That is the best argument for the fourth run, which is still missing: one run on a rented server at a real provider, for each release that the tool will offer. Until it is done, the honest product is a tool for Ubuntu 24.04, Ubuntu 26.04 and Debian 13 on their official images, with 1 GB of memory as the recommendation and with the open points of the section above said aloud.

The second point is where the strength of the tool lies, because it is easy to look for it in the wrong place. It does not lie in the list of settings, which any reader of the code knows. It lies in three habits that the lab forced on every step: never believe an exit code or a status word when the kernel, a fresh login or a TLS handshake can be asked, never change a door without a timer on the server that opens it again, and never leave anything behind that needs a reader. The twelve faults of the later lab rounds fit the pattern. An exit code of 0 came from a dpkg repair that had healed nothing and from a timer stop after the rollback had fired, and the lockout of step 7 came from a firewall line that ran before the timer was armed. A tool that keeps these habits can be read by anybody, and a server that it set up needs nobody, until the date on its last screen.
