# 12. VPS providers and the fast path to a ready server (topic 12, round 2)

Written 2026-12-22 for Ubuntu Server 24.04 and 26.04 and Debian 13 on a small VPS. Labels: **verified** (source read, link in section 14), **lab-tested** (run here on Ubuntu images in an emulated machine, no real provider), **own knowledge** (not checked). Provider facts change, so dates stand next to them: "page of" is the date on the page, "read" is the day I read it. No server was created and no account was opened.

## Summary for the report

1. **Give the provider your public key before the server exists.** Most providers take one in the order form. Then no password login ever has to be open. Where a password comes instead (Contabo, IONOS, budget hosts), let a password manager make it: 20 random characters.
2. **Port 443 is closed in front of the server** at AWS Lightsail, Oracle, Google and Azure, and at Akamai with its firewall template. Only a person can open it, in the panel. The tool can notice it. Connect from your own machine before Xray is installed: `Connection refused` means open, a timeout means that something drops the packets, `No route to host` means a `REJECT` rule as on Oracle's image (lab-tested).
3. **Oracle's Ubuntu image needs its own path.** Oracle says: no ufw, or the server may not boot again. Installing ufw removes, without a question, the package that loads the image's own rules. The old `REJECT` then blocks 443 until the next reboot, although `ufw status` says "ALLOW" (lab-tested). The tool should stop there with a clear message.
4. **The provider account is the master key.** Password reset, rescue system, browser login and agents work after the hardening too. Removing agents changes nothing. Two-factor login on that account is the only protection.
5. **"Console" means three things.** A screen (Hetzner, OVHcloud, Contabo) asks for a password and does **not** show the host key fingerprints (lab-tested on 24.04 and 26.04). A serial console shows them. A "browser terminal" (Hostinger, Lightsail) is only SSH and fails together with sshd. So a console password for the admin is optional. Rescue system and rebuild are the real way back.
6. **The first minutes:** the first attack came after 52 seconds (Sophos, 2019). With weak passwords the first break-in over SSH took 184 minutes on average (Unit 42, 2021). With a key or a random password the minutes do not matter.
7. **Refuse** containers (`systemd-detect-virt --container` prints something other than `none`) and servers without IPv4. Warn below 1 GB of memory with 26.04. **Accept** arm64: only the Xray file differs.
8. **Provider firewall: optional.** OVHcloud's edge firewall and Scaleway's default group do not remember connections. With only 22 and 443 allowed they cut the server off from DNS and updates.
9. **Money:** 1 GB of memory for 4 to 8 euros or dollars a month is normal. Half of the providers bill by the hour, so "delete and order again" costs cents.
10. **What the author's two statements mean here.** *Liability:* account, bill, panel firewall and rebuild are the user's job. The README should say so. Nothing in a generated user-data file may be the same on every server. *Throwaway box:* no agent clean-up, no provider firewall, no paid backups. When something looks wrong, start with a new server.

Section 11 has the eight steps for the person, section 12 the table for the tool.

## Corrections to round 1

- Round 1 (01-access-ssh.md, item 4; 00-checklist.md, item 1.2) said: cloud-init prints the fingerprints "to the system console at first boot", and tells the person to read the key on the console | Correct, more exact: they appear only on the serial line. On Ubuntu's images the last `console=` is `ttyS0`, so `/dev/console` is the serial line. A web console that shows the screen has only the login prompt | Source: lab-tested here with a screen and a serial port; `log_util.py` in both images; section 6
- Round 1 (00-checklist.md, items 0.2, 1.1, 1.2) said: log in as root on the console with the provider's password first | Correct: with a key at creation there is no such password at Hetzner, Scaleway and the large clouds. The console stays closed until you reset a password in the panel. See section 6 for the ways to check the host key without it | Source: [Hetzner FAQ][hetzner-faq], [DigitalOcean][do-recovery], [Scaleway][scw-serial]
- Round 1 (00-checklist.md, item 4.12) said: provider firewall "rec", mirror SSH, 443 and ICMP | Correct for this box: opt. At OVHcloud (edge firewall) and Scaleway (default group) the firewall is stateless. With only these rules the answers to the server's own connections are dropped | Source: [OVHcloud][ovh-fw], [Scaleway][scw-sg]
- Round 1 (02-firewall-bruteforce.md, F15) said: "Some security lists are stateless (Oracle can be)" | Correct and more common than that: OVHcloud's edge firewall always, Scaleway's default group by default | Source: the same
- Round 1 (02-firewall-bruteforce.md, F1) said about Oracle's own iptables rules: "Remove or replace that layer before using ufw" | Correct: Oracle says not to use ufw on its Ubuntu images at all and to edit `/etc/iptables/rules.v4`. Installing ufw also removes the package that loads this file | Source: [Oracle, known issues][oci-known]; lab-tested here
- Round 1 (00-checklist.md, item 1.5) said: look for `linux-image-virtual` or `linux-image-amd64` | Correct: the images of the large clouds carry `linux-aws`, `linux-gcp`, `linux-azure` or `linux-oracle`. On 24.04 these stand at kernel 7.0, not 6.8 | Source: [Canonical's cloud docs][canon-kernels]; Ubuntu package lists of December 2026
- Round 1 (00-checklist.md, item 3.18) said: remove the default user | Correct except on Google Cloud: its agent creates the user again as long as the key is in the metadata. Remove the key in the panel first | Source: [guest-agent, `non_windows_accounts.go`][google-agent]
- Round 1 (01-access-ssh.md, items 6 and 22) said: remove keys "you do not recognize", and root's `authorized_keys` | Correct, but it does not last everywhere: at Scaleway the project's keys come back to root's file at every boot. `PermitRootLogin no` makes them harmless | Source: [Scaleway][scw-ssh]
- Round 1 (01-access-ssh.md, items 1 and 12) said: test the web console as the fallback | Correct, but at Hostinger the "Web Console" is an SSH session. It is no fallback after root login is off | Source: [Hostinger][hostinger-console]

Confirmed claims that round 1 marked as own knowledge:

- Hetzner and DigitalOcean accept cloud-init user data (07-baselines-tools.md, A8). Source: [Hetzner FAQ][hetzner-faq], [DigitalOcean's API description][do-api].
- Oracle's Ubuntu images carry their own iptables rules in `/etc/iptables/rules.v4` (02-firewall-bruteforce.md, F1). Source: [Oracle][oci-known], [Canonical][canon-oracle].
- The provider's "reset root password" button unlocks a locked root (01-access-ssh.md, item 22). `chpasswd` turns the state `L` into `P`: lab-tested. Oracle, Google, AWS and Azure put the server behind NAT (1.4, topic 7).

## Checklist rows

0.1 | 2FA on the provider account | must | once | human | nothing | verified | The account can reset passwords, boot a rescue system and open a shell. Nothing on the server stops that.
0.2 | Know the way back: rescue system, rebuild, console | must | once | human | nothing | verified | Look for "Rescue" and "Rebuild" in the panel. The console login that round 1 asks for needs a password, which often does not exist.
1.1 | First login: root or a sudo user, key or password | must | once | human | command | verified | Four forms, section 1. Changing root's password is only needed where one was sent or shown.
1.2 | Check and pin the host key | must | once | human | command | lab-tested | Pin it always. Comparing works only where section 6 says so. After a login with a key, a first contact without comparison is acceptable.
1.3 | Bootstrap key | must | once | human | value: the public key line | verified | Paste it at creation. Afterwards most panels need a rebuild for it.
1.4 | Inventory: container, architecture, provider, image rules | must | once | script | command (section 9) | lab-tested | Four extra lines. Stop on a container.
1.5 | Kernel metapackage | must | once | script | command | verified | Also accept the names of the large clouds. Command in section 2.
3.3 | Password for the admin on the console | opt | once | script | value | verified | Useful only where the console is a real one. Rescue and rebuild work without it.
3.17 | Lock root | rec | once | script | command | lab-tested | The panel's password reset can undo it. SSH stays closed for root because of `PermitRootLogin no`.
3.18 | Remove the default user | rec | once | script | command | verified | Not on Google Cloud while the key is in the metadata.
4.1 | Existing rules in the image | must | once | script | command | lab-tested | Oracle: iptables. Vultr: ufw or nftables. Never install ufw on top of `iptables-persistent`.
4.12 | Provider firewall as a second layer | opt | once | human | nothing | verified | One more thing to get wrong. Never at a stateless one.
4.21 | Block outgoing port 25 | rec | once | built-in | command | verified | Already closed at OVHcloud VPS and IONOS too (new). Topic 7 owns it.
10.1 | Snapshot after the setup | opt | ongoing | human | nothing | own knowledge | Costs money every month. A rebuild with the tool does the same.
12.7 | Billing and abuse mails reach you | must | ongoing | human | nothing | own knowledge | An unpaid or reported server is switched off.
NEW | Order the right server: KVM, 1 GB of memory or more, IPv4, plain OS image | must | once | human | nothing | verified | No "app" images: they bring other services and open ports. No IPv6-only plan. Section 11.
NEW | Open TCP 443 in the panel where something is in front | must | once | human | text with the provider's name for it | verified | Only at Lightsail, Oracle, Google, Azure, and at Akamai when its template firewall is chosen. Section 3.
NEW | Test the way to 443 before Xray is installed | must | once | script | command | lab-tested | `refused` = open. Section 3.
NEW | Refuse containers | must | once | script | command | lab-tested | Round 1 only flags them (1.4). `systemd-detect-virt --container` must print `none`. Tested on a virtual machine only, never inside a container.
NEW | Stop on images with `iptables-persistent` or an own `REJECT` | must | once | script | command | lab-tested | ufw would be installed, "active" and without effect until the reboot.
NEW | Pick the Xray file by `uname -m` | must | once | script | value | verified | `x86_64` or `aarch64`, everything else: stop.
NEW | Name the provider and print its hint | rec | once | script | command | verified | From `/sys/class/dmi/id`. Only for texts, never for security decisions.
NEW | Look at the running sshd, not only at `sshd -T` | rec | once | script | command | lab-tested | Matters on AWS images: EC2 Instance Connect adds options that `sshd -T` does not show. Section 5.
NEW | Never type a root password of your own making | must | once | human | nothing | verified | 20 random characters or more, or a key. Attack data in section 8.
NEW | Know the traffic quota and what happens above it | rec | once | human | nothing | verified | Lightsail counts both directions: a VPN uses the quota twice.
NEW | "Born ready": a user-data file made by the tool | opt | once | script | file | lab-tested (topic 5 notes) | Closes the gap between first boot and lockdown. A mistake in it means a new server. Section 7.
NEW | Close SSH in the provider's panel after the setup | opt | ongoing | human | nothing | own knowledge | Only with a stateful firewall. Better than any SSH rule in ufw, because the panel stays reachable. Section 7.
NEW | Attach a static address before the client link is made | must | once | human | nothing | verified | Only at Lightsail (and Google, own knowledge): a stop and start changes the address. Section 4.
NEW | Leave the provider's agents alone | rec | once | human | nothing | verified | The account can do more than the agents. Removing them is overkill.

## 1. First login, provider by provider

### Takeaway

There are four forms of first contact: root with a key, a sudo user with a key, a password, and a temporary password that must be changed first. The tool does not need to know the provider for this. It can try, and read the answer. The person only has to do one thing: give the provider the public key while ordering.

### Cited Findings

| Provider | User | Key at creation | Password otherwise | Forced change | Source |
| --- | --- | --- | --- | --- | --- |
| Hetzner Cloud | `root` | yes, only at creation | by e-mail, when no key was given | **yes**, with a password: "The first time you login into your server via root you will be asked to change your password" ([Hetzner's tutorial][hetzner-tut], 2025-01-27) | [FAQ][hetzner-faq], page of 2026-12-16 |
| DigitalOcean | `root` | yes | chosen in the form (own knowledge). A reset sends a temporary one by e-mail | after a reset: may be asked at the next login | [API][do-api]; [console page][do-recovery], 2026-11-17 |
| Vultr | `root`, or `linuxuser` with the option "Enable Limited User Login" | yes | shown on the server's page | no (`expire: false` in the sample data, topic 5) | [limited user][vultr-limited], 2026-04-15 |
| Akamai (Linode) | `root` | yes | you choose it. A key, a password or both are required | no (own knowledge) | [API description 4.229.1][akamai-api] |
| OVHcloud VPS | `ubuntu` or `debian` | at a reinstall: field "Your SSH Public Key". Through the API also at the first order | temporary, by a secure link in the delivery mail | **yes, then the session closes** | [start guide][ovh-start], 2026-01-21; [panel guide][ovh-panel]; [API client][ovh-tf] |
| OVHcloud Public Cloud | `ubuntu` or `debian` | **required** | none | no | [first steps][ovh-pci], 2026-02-24 |
| Contabo | `root` (default). `admin` possible through the API | through the API ("secrets"). The help page does not mention it for the order form | you choose it in the order | not mentioned | [help page][contabo-first], read 2026-12-22; [API][contabo-api] |
| Scaleway | `root` | yes, the keys of the project | none | no | [guide][scw-connect], 2025-12-18 |
| AWS Lightsail | `ubuntu`; `admin` on Debian (own knowledge) | yes, a key pair is always used | none on Linux | no | [API description][lightsail-api] |
| Oracle Cloud | `ubuntu` | yes, for the default user | none | no | [best practices][oci-best], 2026-10-13; [client docs][oci-tf] |
| Google Cloud | the name in front of the key in the metadata | yes. Or the browser login, or OS Login | none | no | [guest agent][google-agent] |
| Azure | a name you choose | yes, the default for Linux | possible | no (own knowledge) | [command line source][azure-cli] |
| IONOS VPS | not on the page; `root` (own knowledge) | not mentioned | shown in the panel as "Initial Password" | not mentioned | [help page][ionos-start], read 2026-12-22 |
| Hostinger | `root` | yes, and later on the running server | chosen (12 to 50 characters) or random | not mentioned | [command line docs 10.2.4][hostinger-cli] |
| RackNerd (budget KVM) | `root` | not mentioned | in the welcome e-mail | not mentioned | [panel tour][racknerd-tour], changed 2026-09-27 |
| UpCloud | `root` (own knowledge) | yes | optional, delivered by e-mail, SMS or not at all | not mentioned | [Terraform docs][upcloud-tf] |

- **sudo.** The default user of the Ubuntu cloud image has `NOPASSWD:ALL` (topics 21 and 22). Google's agent writes the same for its group: `%google-sudoers ALL=(ALL:ALL) NOPASSWD:ALL` in `/etc/sudoers.d/google_sudoers`, and creates users with a locked password. Verified in its [source][google-agent]. For Vultr's `linuxuser` and Contabo's `admin` no statement was found.
- **Password login in sshd when a key was given.** No provider page says it. The stock Ubuntu image ships `PasswordAuthentication no` in `/etc/ssh/sshd_config.d/60-cloudimg-settings.conf` (verified in both images). Where the provider sets a password, something must have turned it on, usually `50-cloud-init.conf` (topic 5). So the tool has to look: `sshd -T | grep -i '^passwordauthentication'`.
- **Hetzner, DigitalOcean, Vultr and Akamai let root in with the key.** On the images of Oracle, AWS and Google the provider's key works for the sudo user, and root's key only prints a message (exit 142, topic 1).

### How the tool tells the four forms apart

One harmless command, `ssh … <user>@<server> true`, first as `root`:

| Answer | Meaning | Next step |
| --- | --- | --- |
| exit 0 | root with a key | go on |
| about 10 s, `Please login as the user "ubuntu"…`, exit 142 | sudo user | use the name in the message |
| exit 1 and `Password change required but no TTY available.` | expired password (OVHcloud VPS, Hetzner without a key) | a person logs in once with `ssh -t`, changes it, and the session closes |
| `Permission denied (publickey).` | wrong user or key, no password login | ask for the user name. Offer `ubuntu`, `debian`, `admin`, `linuxuser` |
| `Permission denied (publickey,password).` | a password is wanted | install the key first (topic 14, section 5) |

The exit codes are lab-tested (topics 1, 22, 23).

### Inferences

- A tool that asks "which provider?" gets old quickly. Asking for address and user name and reading the answer is enough. Default for the user name: `root`.
- OVHcloud's VPS is the worst start for a tool: temporary password, forced change, closed session. The way around is a reinstall with the key straight after delivery and the option "I do not wish to receive my VPS authentication codes by email". It takes a few minutes and the server is empty anyway.

### Gaps

- Not one provider says whether its image has `PermitRootLogin yes` in a file that beats a drop-in. The check of topic 1 (`sshd -T`) covers it.
- Contabo's and IONOS's order forms: need a look at a real order.

## 2. What is in the image

### Takeaway

Five large clouds use images that Canonical builds for them, with their own kernels and agents. All others build or change their images themselves. For the setup only three things matter: own firewall rules, another kernel package, and a second apt source of the provider.

### Cited Findings

| Provider | Who builds the Ubuntu image | Agents and extras | Kernel package | Own packet filter |
| --- | --- | --- | --- | --- |
| AWS (Lightsail similar, own knowledge) | Canonical | EC2 Instance Connect, Systems Manager agent (a snap) | `linux-aws` | no (own knowledge) |
| Google | Canonical | four Google packages, among them `google-guest-agent` and OS Login | `linux-gcp` | no (own knowledge) |
| Azure | Canonical | `walinuxagent`, `azure-proxy-agent`, `azure-vm-utils` | `linux-azure` | no (own knowledge) |
| Oracle | Canonical | `oracle-cloud-agent` in the server image: collects numbers, installs updates, runs management tasks | `linux-oracle` | **yes, iptables** |
| Hetzner | own build | `hc-utils` (private networks, volumes in `/etc/fstab`), the QEMU guest agent for the password reset | not checked | not checked |
| DigitalOcean | own build | `droplet-agent` unless switched off, own apt source, hourly self-update. Metrics agent only on request | not checked | no (own knowledge) |
| Vultr | own build | not listed on the pages read | not checked | **yes: ufw on Ubuntu, nftables on Debian** |
| Akamai | own build (own knowledge) | swap disk of 512 MB, Network Helper writes the network file | not checked | not checked |
| Scaleway | own build | `scw-fetch-ssh-keys`, `scw-metadata` | not checked | not checked |
| Hostinger | own build (own knowledge) | Monarx malware scanner, optional. The start script is kept as `/post_install` | not checked | not checked |
| OVHcloud | OpenStack style images, "only the OS" | none named | not checked | no: "no active iptables rules by default" |

Sources: [Canonical's cloud docs][canon-docs] (first four lines, package names and "iptables and udev configurations specific to Oracle"), [hc-utils source][hc-utils], [droplet-agent source 1.2.11][do-agent], [Vultr's firewall page of 2023-11-21][vultr-fw], [Akamai's Terraform docs][akamai-tf], [Scaleway's guides][scw-cloudinit], [OVHcloud FAQ][ovh-faq] and [security guide][ovh-secure]. All verified unless marked.

- **Kernel on 24.04.** The `linux-aws`, `-gcp`, `-azure` and `-oracle` packages of Ubuntu 24.04 stand at 7.0 in December 2026, while `linux-image-virtual` stands at 6.8 (verified, Ubuntu's package lists). So "24.04 means kernel 6.8" is false on the large clouds. Read `uname -r`. Canonical also offers `linux-<cloud>-lts-24.04`, which stays at 6.8 ([docs][canon-kernels]).
- **Check for item 1.5** (does a package bring new kernels by itself?). It finds `linux-image-virtual` on both cloud images (checked against their package lists). The names for Debian are from topic 19:

  ```sh
  dpkg-query -W -f='${Package} ${Version} ${Status}\n' 'linux-*' | grep 'ok installed$' |
    grep -E '^linux-(image-)?(virtual|generic|aws|gcp|azure|oracle)(-(lts|hwe)-[0-9.]+)? |^linux-image-(cloud-)?(amd64|arm64) '
  ```

  One line or more: done. No line: the kernel will never be updated. Install the one that fits (`linux-image-virtual` on an ordinary KVM server).
- **cloud-init** is present everywhere where a user-data field exists (section 7, inference). It writes the network file at every boot at Hetzner, Scaleway, Google and Azure, until `/etc/cloud/cloud-init.disabled` is there (topic 5).
- **Mirrors.** The stock image points at `archive.ubuntu.com` and `security.ubuntu.com` (verified in the image). Hetzner and DigitalOcean put their own mirror in (own knowledge). Topic 3 has the settings that survive a dead mirror.
- **Swap.** Akamai brings a swap disk. Nothing found for the others (topic 4). `swapon --show` answers it.

**Is it the official image, and how old is it?** Read `/etc/cloud/build.info`. Ubuntu's cloud images have this file with two lines, `build_name: server` (or `minimal`) and `serial: <date>` (verified in both images). A provider that starts from the official image normally leaves it there (inference). No file means: the provider built the system in its own way, or it is Debian.

### Inferences

- An image of the provider can be weeks old. OVHcloud says that new releases may come "a couple of weeks" late ([image guide][ovh-images], 2025-11-12). So the first full upgrade stays a must.
- DigitalOcean's agent brings an apt source and a timer that installs the newest version every hour, outside of unattended-upgrades. That is one more party with root rights, but it is the provider, who has them anyway.

### Gaps

- Package lists of the Hetzner, Vultr, Contabo, IONOS and RackNerd images. Five minutes with `dpkg-query -W` on a real server would answer it.

## 3. In front of the server: who closes port 443

### Takeaway

Four providers close 443 outside the server until you open it in the panel: AWS Lightsail, Oracle, Google Cloud, Azure. Akamai does it when its firewall template is chosen. Two images bring their own rules: Oracle's and Vultr's. The tool cannot see the panel. It can test the way from the admin's machine, and it can count packets on the server.

### Cited Findings

| Provider | What stands in front by default | 443 | Remembers connections | Where you open it (names: own knowledge) |
| --- | --- | --- | --- | --- |
| AWS Lightsail | a firewall per server. Ubuntu and Debian: only TCP 22 and 80, for IPv4 and IPv6 ([page][lightsail-fw], copy of 2026-12-17) | **closed** | yes (own knowledge) | server, "Networking", "Add rule", HTTPS. IPv4 and IPv6 have separate lists |
| Oracle | security list of the network: TCP 22 and some ICMP (own knowledge), **and** iptables rules in the image ([known issues][oci-known], 2026-10-22) | **closed twice** | yes by default (own knowledge) | network, "Security Lists", "Add Ingress Rules". Then the image, see below |
| Google Cloud | default network: TCP 22, TCP 3389, ICMP ([page][google-fw], 2026-12-10) | **closed** | yes | tick "Allow HTTPS traffic", or a rule under "Firewall" |
| Azure | security group. Its last default rule is `DenyAllInbound` ([page][azure-nsg], 2025-07-15) | **closed** | yes | "Networking", inbound port rule |
| Akamai | the template "public" lets in only TCP 22 and ICMP. "No firewall" is possible ([API description][akamai-api]) | **closed with the template** | yes (own knowledge) | "Firewalls" |
| IONOS VPS | a panel firewall lets in TCP 22, 80, 443, 8443, 8447 ([page][ionos-start]) | open | not stated | a moved SSH port would be closed |
| Scaleway | default security group ([page][scw-sg], 2026-12-18). It lets everything in as long as nobody changes its policy (own knowledge) | open | **no** | "Security groups" |
| OVHcloud VPS | Edge Network Firewall, off and without rules until you add some. During an attack it switches itself on and uses **every rule that you left in it**, even if you had switched it off ([page][ovh-fw], 2026-03-10) | open | **no** | "Network firewall". IPv4 only, 20 rules per address |
| OVHcloud Public Cloud | default security group allows all ([page][ovh-sg], 2023-07-24) | open | yes (own knowledge) | "Security groups" |
| Vultr | the image's own firewall: ufw on Ubuntu, nftables on Debian ([page][vultr-fw], 2023-11-21) | not stated which ports | yes | on the server |
| Hostinger | panel firewall, optional. Once active it drops everything without a rule, and must be "synced" after a change ([docs][hostinger-cli]) | open while it is off | not stated | "Firewall" |
| Contabo | paid add-on ([API][contabo-api]) | open | not stated | – |
| Hetzner, DigitalOcean | optional firewall, nothing by default ([Hetzner's client docs][hetzner-tf]; DigitalOcean: own knowledge) | open | yes (own knowledge) | "Firewalls" |

### How the tool finds out

Test before Xray is installed, from the admin's machine. Do it before ufw is switched on, or after `ufw allow 443/tcp`. A plain TCP connect with a limit of five seconds is enough. The results in the first column are lab-tested with a Linux client:

| Result of the connect | What it means | What to tell the user |
| --- | --- | --- |
| refused, at once | the packet reached the server, nothing listens yet: **good** | nothing |
| timeout | something throws the packets away | "Open TCP 443 in the panel of your provider" |
| `No route to host`, at once | a rule with `REJECT --reject-with icmp-host-prohibited` (Oracle's image, own knowledge) or `icmp-admin-prohibited` (firewalld, own knowledge) | the server's own rules, see below |
| connected | a service is already there | `ss -ltnp 'sport = :443'`: which one? |

- A plain `REJECT` without an option answers "refused", the same as an open way (lab-tested). So "refused" is not a full proof. The TLS test at the end is (topic 7, section 10).
- A VPN or proxy program on the admin's machine that catches all traffic can answer "connected" by itself (own knowledge). When the test says "connected" and the server says that nothing listens on 443, ask the user to switch the VPN off.
- The error texts of Windows and macOS were not tested. In Python compare `errno.ECONNREFUSED` and `errno.EHOSTUNREACH`, not texts.

**Is it the provider or the server?** Count the packets before any filter sees them:

```sh
nft -f - <<'RULES'
table inet jprobe {
  chain in {
    type filter hook prerouting priority -300; policy accept;
    tcp dport 443 counter comment "seen"
  }
}
RULES
# now connect from the admin's machine, then:
nft list chain inet jprobe in
nft delete table inet jprobe
```

- `packets 0` after a timeout: the block is in front of the server. `packets 3` or so: the packets arrive and a rule on the server drops them. Lab-tested: a timed-out connect was counted as 3 packets although a later rule dropped them.
- Scanners also knock on 443. One stray packet is possible, so compare with a second run or add `ip saddr <admin address>`. The admin's address stands first in `$SSH_CONNECTION`.
- It needs the `nft` command. Ubuntu's normal cloud image has it, the minimal image does not (topic 21). Remove the table afterwards. It changes nothing for the traffic.

### Oracle's Ubuntu image needs its own path

- Oracle writes: "Do not use Uncomplicated Firewall (UFW) to edit firewall rules on an Ubuntu image. Using UFW to edit rules might cause an instance not to boot" ([best practices][oci-best], 2026-10-13). The list of known issues says the same and names the way: edit `/etc/iptables/rules.v4`, then `iptables-restore < /etc/iptables/rules.v4` ([page][oci-known], 2026-10-22). Verified.
- The image's rules also protect the iSCSI service of the boot disk at `169.254.0.2:3260`: only root may talk to it (verified, [best practices][oci-best]). On a server where strangers send traffic through a proxy this rule is worth keeping.
- What happens when a tool installs ufw anyway (lab-tested on 24.04 and 26.04, with an imitation of Oracle's rules):
  1. `apt-get -y install ufw` prints "The following packages will be REMOVED: iptables-persistent netfilter-persistent" and does it without a question. The ufw package has a `Breaks:` line for both.
  2. `/etc/iptables/rules.v4` stays on the disk, but nothing loads it any more.
  3. The old rules are still in the kernel, and their `REJECT` stands in front of ufw's chains. `ufw status` says that 443 is allowed. It is closed.
  4. After the next reboot only ufw's rules exist and 443 is open. The rules for the boot disk are gone.
- ufw's own boot problem with network disks ([Launchpad 1946804][lp-ufw]) is fixed in ufw 0.36.2, which both releases have (verified in the package's changelog and in `/usr/lib/ufw/ufw-init-functions`). So Oracle's warning may be out of date for 24.04 and 26.04. Only a test on a real Oracle server can show that.

Find such an image before the first `apt-get install`. As root:

```sh
dpkg-query -W -f='${Package} ${Status}\n' iptables-persistent netfilter-persistent 2>/dev/null | grep 'ok installed'
iptables-save 2>/dev/null | grep -E -- '-j (REJECT|DROP)'
nft list ruleset 2>/dev/null | grep -c .
```

- No output, no output, `0`: a clean image (Ubuntu's own images look like this, topic 22), or a minimal image without these commands. Go on with ufw.
- The first line prints something: stop. Version 2 should say: "This image has its own firewall rules (Oracle). I do not change those." Ufw and this package exclude each other, so ufw is missing on such an image. A tool with the rule "install ufw when it is missing" walks straight into the trap (inference).
- Only the third prints a number above 0, on Debian at Vultr: rules from `/etc/nftables.conf`. A packet has to pass both rule sets, so ufw alone does not open 443. Run `systemctl disable --now nftables` **before** `ufw enable`: stopping this service runs `nft flush ruleset` and throws away ufw's rules too (verified in the unit file of both Ubuntu releases). The nft and iptables views were not tested on a real Vultr server.

If you want to support Oracle later, this is the path that Oracle describes. No ufw at all. As root:

```sh
f=/etc/iptables/rules.v4
grep -q -- '--dport 443 -j ACCEPT' "$f" ||
  sed -i '/^-A INPUT -j REJECT/i -A INPUT -p tcp -m state --state NEW -m tcp --dport 443 -j ACCEPT' "$f"
iptables-restore --test < "$f" && iptables-restore < "$f"
```

- Check: in `iptables -S INPUT` the line with `--dport 443 -j ACCEPT` stands above `-j REJECT`. Undo: delete the line in the file and load it again. The same for `/etc/iptables/rules.v6` with `ip6tables-restore`, if the server has IPv6 and that file has rules.
- Lab-tested with imitated rules, also a second run (still one line). Not tested on a real Oracle server.
- The file already lets SSH in, so the step cannot lock you out. But the image's `INPUT` policy and all other rules stay Oracle's, and the tool's own firewall check (topic 2) does not fit.

### Stateless firewalls: the trap in "only 22 and 443"

A stateless firewall checks every packet alone. The answers to connections that the *server* opens (DNS, apt, the proxy's own traffic to the websites) come in from port 53, 80 or 443 to a random high port, and no rule lets them in.

- OVHcloud's edge firewall needs three more rules: accept TCP with the option "established", accept UDP with source port 53, accept ICMP (verified, [page][ovh-fw]). NTP needs UDP with source port 123 too (inference).
- Scaleway: "This group does not allow return traffic: if the Instance starts an outbound connection, the security group drops the response unless you add a matching inbound rule or switch the group to stateful mode" (verified, [page][scw-sg]). Tick "Enable stateful group" before you set the policy to "Drop".

A proxy behind such a firewall accepts clients and then reaches no website. On the server everything looks healthy.

### Gaps

- Oracle's default security list, the names of the buttons, and Vultr's default open ports are not verified.

## 4. Addresses

### Takeaway

The address that you typed to reach the server is the only one the client link can use. Do not read it from the network card. Servers without IPv4 should be refused.

### Cited Findings

| Provider | Public IPv4 on the network card | IPv6 | Without IPv4 |
| --- | --- | --- | --- |
| AWS Lightsail | no, private address with NAT | on by default (`dualstack`), by DHCPv6 | yes, cheaper: $3.50 instead of $5 |
| Oracle, Google, Azure | no, NAT | must be set up in the network first (own knowledge) | – |
| Hetzner | yes | a /64, static in the network file | yes, IPv4 can be left out |
| DigitalOcean | yes | **off by default**, option `ipv6` | no |
| Vultr | yes | option `enable_ipv6` | yes, with IPv6 only |
| OVHcloud VPS | yes | one single address, `/128` | no |
| Contabo | yes | a /64. On some servers only after the command `enable_ipv6` | no |
| Akamai | yes | router advertisements | no |
| Scaleway | yes (own knowledge) | free | yes. The IPv4 address costs money even when the server is off |

Sources: the pages of section 14. The forms of IPv6 are from topic 7, section 4.

- **How to see NAT:** the third field of `$SSH_CONNECTION` is the server's own address. When it differs from the address that you dialled, NAT stands in between (topic 7). The client link takes the dialled address. Xray must listen on all addresses, never on the public one: with NAT that address does not exist on the server.
- **The address can change.** Lightsail: "When you start a stopped instance, Lightsail assigns a new public IP address to the instance." A static address must be attached for that (verified, [API description][lightsail-api]). A reboot from inside the server does not count as a stop (own knowledge). Google works the same way (own knowledge). After a change every client link is dead. So attach a static address first, then make the link.
- **IPv6-only plans.** `github.com` has no IPv6 address (own knowledge), so the server cannot fetch Xray. Clients in networks without IPv6 cannot reach the server at all. Refuse with a clear text. Check: `ip -4 route show default` prints nothing.

### Gaps

- Whether a provider keeps the MAC address and the IPv6 address after a restore from a snapshot (question of topic 18): nothing found.

## 5. Doors that stay open for the provider

### Takeaway

Every provider can get into the server, with or without an agent. The hardening of this research closes the ways that lead through sshd and a password. It does not close agents, rescue systems and the disk. That is no reason to remove agents. It is the reason for two-factor login on the provider account, and on the mail account that can reset it.

### Cited Findings

"Hardening" here means: `PermitRootLogin no`, `PasswordAuthentication no`, `AllowUsers` or `AllowGroups` for one admin, root locked, cloud-init switched off.

The last column is an inference from the source code or page, except where it says lab-tested.

| Provider: feature | How it works | After the hardening |
| --- | --- | --- |
| Hetzner: "Reset Root Password" | the QEMU guest agent runs `chpasswd` ([agent source][qemu-ga]; [FAQ][hetzner-faq]) | works. Root is unlocked. The password is good for the console, not for SSH |
| QEMU guest agent in general (many KVM hosts) | commands for "set password", "add key", "run a program as root". Ubuntu's package blocks none of them ([source][qemu-ga]) | works |
| DigitalOcean: Droplet Console | `droplet-agent` waits for a marked packet on the SSH port, fetches a short-lived key and writes it into `authorized_keys` of the user that you typed ([source 1.2.11][do-agent]) | works for the admin's name, not for `root` |
| DigitalOcean: "Reset root password" | temporary password by e-mail ([page][do-recovery]) | mechanism not documented (topic 5) |
| Google Cloud: SSH in the browser, metadata keys | `google-guest-agent` creates users, adds keys, writes the sudo rule, starts sshd when it is stopped ([source][google-agent]) | new users are kept out by `AllowUsers`. A key for the admin's own name gets in, with root rights |
| AWS: EC2 Instance Connect | sshd asks AWS for keys at every login. The option stands in the unit file, not in `sshd_config` ([source][eic]) | works for the admin's name |
| AWS: Systems Manager | an agent that needs no SSH | works when the account gives the server the role for it (own knowledge) |
| Lightsail: browser SSH | a temporary key with a certificate ([API description][lightsail-api]) | works only for a user that sshd lets in. The browser uses `ubuntu` (own knowledge) |
| Azure: password and key reset | `walinuxagent` runs extensions, `Extensions.Enabled=y` ([source][waagent]) | works |
| Oracle: "Run Command", Bastion | plugins of `oracle-cloud-agent` (Bastion: [Canonical's guide][canon-bastion]; Run Command: own knowledge) | works |
| Hostinger: Web Console, root password, keys | panel actions on the running server. The Web Console is SSH from `169.254.0.1` with a key that is removed after about a minute ([page][hostinger-console], 2026-11-27) | Web Console: fails with `PermitRootLogin no` (inference). Password: works |
| Scaleway: project keys | `scw-fetch-ssh-keys --upgrade` writes them into root's file at every boot ([page][scw-ssh], 2025-08-19) | written, but useless with `PermitRootLogin no` |
| Contabo: reset of password and keys | the call takes `rootPassword`, `sshKeys` and `userData` "to customize during start" ([API][contabo-api]) | looks like cloud-init (inference). Then it has no effect once cloud-init is off |
| Akamai, Vultr, OVHcloud VPS | password reset with the server off, or from the rescue system (topic 5) | works |
| Everybody: rescue system, disk image, snapshot | the disk is mounted somewhere else | works always |

- **EC2 Instance Connect hides from `sshd -T`.** Lab-tested on 24.04 and 26.04 with version 1.1.17: `sshd -T` prints `authorizedkeyscommand none` before and after the installation. The running process has `-o AuthorizedKeysCommand /usr/share/ec2-instance-connect/eic_run_authorized_keys %u %f`. A line `AuthorizedKeysCommand none` in our own file changes nothing, because command-line options win. To see it:

  ```sh
  ps -eo args= | grep '[s]shd' | grep -o 'AuthorizedKeysCommand [^ ]*'
  systemctl show ssh.service -p DropInPaths
  ```

  `apt-get purge ec2-instance-connect` and `systemctl restart ssh` remove it (lab-tested).
- **A panel reset turns `L` into `P`.** After `passwd -l root` the state is `L`. `chpasswd` sets it to `P` (lab-tested on both releases). A later check that says "root is no longer locked" is therefore a useful hint: somebody pressed the button, or got into the panel.

### What follows

- **2FA on the provider account: must.** Also on the mail account, because the provider sends reset links and at some hosts even root passwords there. It takes five minutes and nothing on the server can replace it.
- **Do not create API tokens** for a single box. A token with write rights is the account without the second factor (own knowledge). Jerry does not need one.
- **Remove agents? No, overkill.** The owner of the account keeps rescue, disk and rebuild. Removing an agent only breaks support and the panel's buttons. DigitalOcean is the one place where you can leave it out from the start: the option `with_droplet_agent: false` ([API][do-api]).
- **`AllowUsers <admin>` is worth its line.** It stops keys that an agent writes for other names.
- What an attacker gains by reading Jerry's code: nothing here. All these doors need the account.

## 6. Consoles and rescue systems

### Takeaway

Ask two questions about every "console": does it show the screen, the serial line, or is it SSH? And does it ask for a password? A real console needs one. A hardened server has none unless you set it. The rescue system and the rebuild need no password of the server.

### Cited Findings

| Provider | What the console is | Login | Rescue system |
| --- | --- | --- | --- |
| Hetzner | screen (VNC) | needs a password. "Reset Root Password" gives one ([FAQ][hetzner-faq], [page][hetzner-vnc] of 2022-06-28) | yes |
| DigitalOcean, Recovery Console | screen (VNC) | needs a password, reset it first ([page][do-recovery], 2026-11-17) | recovery ISO (own knowledge) |
| DigitalOcean, Droplet Console | **SSH** through the agent | no password | – |
| OVHcloud VPS | screen (KVM). "Not a workaround solution if you have lost access" | needs a password. The keyboard layout may differ ([page][ovh-kvm], 2025-02-07) | yes, login data by e-mail, with its own host key ([page][ovh-rescue], 2025-01-12) |
| OVHcloud Public Cloud | screen (VNC) | needs a user with a password. None exists at first ([page][ovh-pci]) | yes |
| Scaleway | serial line | needs a password that you set yourself ([page][scw-serial], 2025-09-11) | yes, a boot mode |
| Contabo | screen (VNC) with a password of its own | then the server's login ([page][contabo-first]) | yes, with the disk mounted ([API][contabo-api]) |
| Akamai | serial ("Lish") and screen ("Glish") | needs a password (all own knowledge) | yes, Finnix ([API][akamai-api]) |
| Vultr | screen (noVNC) | needs a password (own knowledge) | ISO images (topic 5) |
| AWS Lightsail | **SSH** in the browser | no password | none. Snapshot, then a new server (own knowledge) |
| Google Cloud | **SSH** in the browser, and a serial line that must be switched on | serial: needs a password (own knowledge) | attach the disk to another server (own knowledge) |
| Azure | serial line | needs a password (own knowledge) | attach the disk (own knowledge) |
| Oracle | serial line, over an SSH tunnel | needs a password (own knowledge) | attach the disk (own knowledge) |
| IONOS | "remote console" ([page][ionos-start]) | needs a password (own knowledge) | not checked |
| Hostinger | **SSH** as root, logs in by itself ([page][hostinger-console]) | no password | yes, disk under `/mnt` ([docs][hostinger-cli]) |
| RackNerd | screen (VNC) ([page][racknerd-tour]) | needs a password | not mentioned |

**Which consoles log in by themselves?** Only those that are SSH in disguise. They need a running sshd, an open port 22 and a user that sshd lets in. When you are locked out of SSH, they are locked out too.

### The host key: what the console really shows

Lab-tested on 24.04 and 26.04, in a virtual machine with a screen and a serial port:

- The screen shows the boot messages and then only `Ubuntu 26.04.1 LTS <host name> tty1` and `login:`. No fingerprint.
- The serial log has the block `-----BEGIN SSH HOST KEY FINGERPRINTS-----`. Reason: cloud-init writes to `/dev/console`, and that is the last `console=` on the kernel line. Ubuntu's images end with `console=tty1 console=ttyS0`. A provider's own image can have another order: `cat /proc/cmdline` shows it.
- Both lines have a login prompt (`getty@tty1`, `serial-getty@ttyS0`).

So there are these honest ways to check the key at the first contact:

| Way | Works where |
| --- | --- |
| Read the serial log ("console log", "boot log", "system log") in the panel | AWS EC2, Google, Azure, Oracle, Akamai's Lish (own knowledge), Scaleway's serial console while you watch the first boot (inference) |
| Log in on the screen console, then `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` | wherever root has a password |
| Ask the provider's API | Lightsail: `get-instance-access-details` returns the host keys ([API][lightsail-api]) |
| Give the server a host key of your own by user data | wherever user data exists, section 7 |
| Accept the key at the first contact and compare it later | everywhere |

The last one is what nearly everybody does. For this box it is acceptable when a **key** is used for the login. Somebody in the middle cannot use a key login to get into your real server, because the signature is bound to the one connection (own knowledge). All he can do is play a false server to you. A **password** he can read, and then the server is his. That is one more reason for the key at creation.

### Does the admin need a password for the console?

This question is open between topics (topic 25, Q3). Evidence from this topic:

- *For it:* at Hetzner, OVHcloud, Contabo, Akamai, Vultr and the budget hosts the console is the only way to repair a server **while it runs** and SSH is broken. It takes two minutes. The rescue system takes ten and needs `chroot` knowledge (estimates).
- *Against it:* at Hostinger and Lightsail there is no console that could use it. At Hetzner the panel can set a root password whenever you need one, as long as the guest agent runs. It is one more secret to keep. And the box is meant to be thrown away.
- **Verdict: optional.** Offer it, do not force it. The real way back for a throwaway box is "rebuild and run the tool again". The README should say so.
- If the tool makes one, use only letters that sit in the same place on English, German and French keyboards: `b c d e f g h i j k l n o p r s t u v x`. Twenty of them give about 86 bits (calculated; the layouts are own knowledge). OVHcloud warns that its console may have another layout than yours.
- A password for the admin does not open SSH, because `PasswordAuthentication no` stands.

## 7. Born ready: user data at creation

### Takeaway

Most clouds take a text at creation that cloud-init runs at the first boot. With the small file of topic 5 the server never has a password login, and its host key can be known before it exists. For Jerry this is a useful extra, not the main way: the budget hosts do not have the field, and a mistake in the file cannot be repaired from outside.

### Cited Findings

| Provider | Name of the field in the panel | Limit | Changeable later | Source |
| --- | --- | --- | --- | --- |
| Hetzner | "Cloud config". API: `user_data` | 32 KiB | no | [client docs][hetzner-tf], [tutorial][hetzner-cc] of 2025-03-06 |
| DigitalOcean | "Add initialization scripts" (own knowledge). API: `user_data` | 64 KiB | no (own knowledge) | [API][do-api] |
| Vultr | "Cloud-Init User-Data" (own knowledge). API: `user_data` | not stated | not checked | [client docs][vultr-tf] |
| Akamai | "Add User Data" (own knowledge). API: `metadata.user_data` | 65,535 bytes | **no** | [API][akamai-api] |
| OVHcloud Public Cloud | "Post-installation script". Takes a script or `#cloud-config` | not stated | no (own knowledge) | [page][ovh-script], 2022-03-18 |
| OVHcloud VPS | none. A key can be given at a reinstall | – | – | [panel guide][ovh-panel] |
| Contabo | API: `userData`. The order form was not checked | not stated | with a reinstall or reset | [API][contabo-api] |
| Scaleway | "Cloud-init (optional)" | not stated | yes, but it only counts at a first boot | [page][scw-cloudinit], 2025-12-16 |
| AWS Lightsail | "launch script". A shell script. Whether `#cloud-config` works is not stated | not stated | no (own knowledge) | [API][lightsail-api] |
| Oracle | "cloud-init script" (own knowledge). API: `user_data`, base64 | 32,000 bytes for all metadata together | no (own knowledge) | [client docs][oci-tf] |
| Google Cloud | metadata key `user-data`. The field "Startup script" is something else and runs at **every** boot (own knowledge) | not checked | yes (own knowledge) | [cloud-init's page][ci-gce] |
| Azure | "Custom data". Command line: `--custom-data` | not checked | no (own knowledge) | [source][azure-cli] |
| UpCloud | `user_data`, needs `metadata` switched on | not stated | no | [client docs][upcloud-tf] |
| Hostinger | "post-install script", saved as `/post_install`. A script, not cloud-config | 48 KB | – | [docs][hostinger-cli] |
| IONOS VPS, RackNerd | not mentioned | – | – | their pages |

**Who can read it afterwards?** Every program on the server, for as long as the server lives: `http://169.254.169.254/…`, at Scaleway `169.254.42.42` (topic 7, section 5 has the exact addresses). At Google and Azure too (own knowledge). It also stays in `/var/lib/cloud`. VPN users cannot reach that address through Xray (topic 7).

### What the tool could hand over

One command that prints a text to paste. The text is the small file of topic 5, section 10.3 (lab-tested there): the admin's name, the public key, `disable_root: true`, `ssh_pwauth: false`. Rules for it:

- Nothing in it may be fixed. The name comes from the user or is made at random. A fixed name would mark every server of the tool (topic 24).
- No password, no hash, no Xray key, no token. All of it stays readable.
- Not the whole setup. cloud-init reports errors in the middle of a script to nobody (topic 5), and the text would have to carry the Xray keys.
- `ssh_keys` for a known host key is possible: then the first connection runs with `StrictHostKeyChecking=yes`. The private key in it is used once and replaced after the login (topic 5, section 10.4).
- **Tell the user to pick the SSH key in the panel as well.** When the text is broken, cloud-init ignores the whole file (topic 5). Then the panel's key still opens the default user or root (inference).
- After the first login the tool checks what really happened: `cloud-init status --long`, `sshd -T | grep -i passwordauthentication`, `sudo -n true`. Then the normal setup follows.

### Risks

| Risk | Answer |
| --- | --- |
| A letter is lost while pasting, or `#cloud-config` is not the first line | the key in the panel, and a new server. It costs cents |
| The provider's own data (vendor-data) wants the opposite, for example `ssh_pwauth: 1` at Vultr | the user's file won in the test of topic 5. The tool checks with `sshd -T` |
| The file goes into the wrong field (Hostinger, Lightsail, Google's "Startup script") | name the field in the text for each provider, or offer the function only for four or five providers |
| A panel changes its names | the text says "user data / cloud-init / cloud config", not one name only |

**Verdict: optional, later.** The gain over "key at creation" is small: the admin user exists from the start, and the host key is known. Version 2 can start without it.

### Is a provider firewall with 22 and 443 worth it?

- *What it adds:* it holds when the rules on the server are gone (after `iptables -F`, topic 9) or when a mistake opens a port. An attacker with root cannot change it.
- *What it does not add:* on this box only sshd and Xray listen. A firewall that lets both through stops nothing that ufw does not stop.
- *What it costs:* a second place where 443 or a moved SSH port can be forgotten. The tool cannot see it. Two providers have stateless ones (section 3).
- **Verdict: skip it in the standard setup.**
- **One use is better than ufw: closing SSH** (inference, nice to have). After the setup you can close port 22 in the panel, at a provider whose firewall is stateful, and open it again when you need it. Updates and the proxy go on working, because the server opens those connections itself. The SSH port is then out of reach for every scanner and for every future hole in sshd. Nobody can be locked out by it, because the panel stays reachable. The price: the tool's own checks fail until the port is open again, so its error text should mention this. Never do the same with ufw.

## 8. How fast a new server is attacked

### Takeaway

Minutes, not days. But the first attacks are password guesses. They only matter when a password can be guessed. So the choice "key or random password" is worth more than any hurry.

### Cited Findings

| Study | What was measured | Result |
| --- | --- | --- |
| [Sophos, April 2019][sophos] | 10 servers in 10 AWS regions, SSH, 30 days | first login attempt after 52 seconds (São Paulo). On average 13 attempts a minute per server, more than 5 million in total |
| [Unit 42, November 2021][unit42] | 320 servers with weak passwords, July and August 2021, SSH, Samba, Postgres, RDP | 80 % taken over within 24 hours, all within a week. SSH: 184 minutes on average until the first takeover, then about 26 takeovers a day. 85 % of the attacking addresses were seen on one day only |
| A blog post on Hashnode (topic 11, section 1) | three fresh servers, no year given | first SSH guess after 4 to 8 minutes. Weak source |
| SANS diary 33086 (same place) | one small sensor, February to May 2026 | over 20 million guesses in about 100 days. Only 200 to 400 a day in the first week |

### Inferences

- **A key given at creation:** no password login exists. The time until the lockdown does not matter for guessing.
- **A random password with 20 characters:** at 13 attempts a minute an attacker makes about 7 million guesses in a year. There are about 7 x 10^35 such passwords from letters and digits. The minutes do not matter either. What matters is that the password lies in a mailbox. So change it or switch password login off in the first session.
- **A password of your own like `Summer2026!`:** this is what the studies measured. Do not start with it "just for the five minutes". Three hours is the *average* time to a takeover. Some were faster.
- **Lists of blocked addresses help little**, because most attackers show up on one day only (Unit 42). This supports the "optional at most" for fail2ban (topic 2).
- **The second clock is old software.** The image can be weeks old. A hole like the kernel's TCP bug of October 2026 (topic 11) is open from the first boot until the first update **and reboot**. So run the tool directly after the order, not on the weekend.
- Attackers scan addresses, not customers. Reading Jerry's code tells them nothing about which address is new.

## 9. What the tool should refuse or handle

### Takeaway

One SSH call with a dozen harmless commands answers everything. Refuse four things: a container, an unknown processor type, no IPv4, and an image with its own rule loader (Oracle). Warn about less than 1 GB of memory with 26.04. Handle arm64 with one different file name. Everything else is a hint.

### The one call (lab-tested on 26.04 as an ordinary user, exit 0)

```sh
export LC_ALL=C PATH="$PATH:/usr/sbin:/sbin"
d=/sys/class/dmi/id
echo "container=$(systemd-detect-virt --container)"
echo "virt=$(systemd-detect-virt)"
echo "arch=$(uname -m)"
echo "kernel=$(uname -r)"
echo "vendor=$(cat $d/sys_vendor 2>/dev/null)"
echo "product=$(cat $d/product_name 2>/dev/null)"
echo "asset=$(cat $d/chassis_asset_tag 2>/dev/null)"
echo "mem_mb=$(awk '/^MemTotal/{print int($2/1024)}' /proc/meminfo)"
echo "ipv4_route=$(ip -4 route show default | wc -l)"
echo "ssh_to=$(echo "$SSH_CONNECTION" | cut -d' ' -f3)"
echo "bbr=$(modprobe -n tcp_bbr 2>/dev/null && echo yes || echo no)"
echo "rules_loader=$(dpkg-query -W -f='${Status}\n' iptables-persistent netfilter-persistent 2>/dev/null | grep -c 'ok installed')"
echo "eic=$(ps -eo args= | grep '[s]shd' | grep -c AuthorizedKeysCommand)"
```

Printed in the lab (a virtual machine behind NAT): `container=none`, `virt=qemu`, `arch=x86_64`, `kernel=7.0.0-48-generic`, `vendor=QEMU`, `mem_mb=1961` for a machine with 2,048 MB, `ipv4_route=1`, `ssh_to=10.0.2.15` although another address was dialled, `bbr=yes`, `rules_loader=0`, `eic=0`.

| Line | Good | Stop or warn |
| --- | --- | --- |
| `container` | `none` (exit 1) | **Stop** on every other word: `openvz`, `lxc`, `lxc-libvirt`, `systemd-nspawn`, `docker`, `podman`, `wsl`. Then the exit code is 0 |
| `virt` | `kvm`, `qemu`, `amazon`, `microsoft`, `google`, `xen`, `vmware` | `none` on real hardware: go on. `oracle` means VirtualBox, not Oracle Cloud |
| `arch` | `x86_64`, `aarch64` | **Stop** on others |
| `mem_mb` | 900 or more | Below 900 with 26.04: warn and advise 24.04 or Debian 13. A kernel update can write a broken boot image there (topic 18). A swap file is needed up to 1 GB anyway (topic 4) |
| `ipv4_route` | `1` | `0`: **stop**, "this server has no IPv4" |
| `ssh_to` | the address you dialled | another one: NAT, so the panel's firewall is probably closed |
| `bbr` | `yes` | `no`: leave that line out, go on without it |
| `rules_loader` | `0` | above 0: **stop**, section 3 |
| `eic` | `0` | above 0: say that AWS can let people in, section 5 |

The words come from the manual page of [systemd-detect-virt][detect-virt] (verified). Only `qemu` and `none` were seen in the lab.

### Containers (OpenVZ, LXC)

They share the kernel of the host. So: your kernel updates and reboots change nothing, and a hole like the one of October 2026 (topic 11) can only be closed by the provider. No swap file, no `modprobe`, some `net.*` settings are read-only, and the firewall works only if the host loaded the modules (all own knowledge). A tool that promises "updates itself and reboots" cannot keep the promise there. Text: "This is a container (<word>), not a virtual machine. Its kernel belongs to the provider. Order a KVM server."

### arm64

- Offered by Hetzner (CAX), Oracle (the free A1), and at AWS EC2, Google and Azure (own knowledge). Cheap or free, so the tool will meet it.
- The Xray file is `Xray-linux-arm64-v8a.zip` instead of `Xray-linux-64.zip` (verified in the [official installer][xray-install]). It needs its own pinned SHA-256.
- Ubuntu 24.04 takes arm64 packages from `ports.ubuntu.com/ubuntu-ports`, Ubuntu 26.04 from `archive.ubuntu.com/ubuntu` (verified in `/etc/cloud/cloud.cfg` of both images). So a tool must never write a mirror address into apt's files.
- Unattended-upgrades, ufw, sshd and the sysctl file are the same. Xray's default buffer size is smaller on arm64 (topic 8).
- Not tested live. One run on a real arm64 server is enough.

### Kernels without the needed modules

- BBR: `modprobe -n tcp_bbr` ends with 0 when the module exists, and with 1 when it is missing (lab-tested). For a module that is built into the kernel it also ends with 0 (own knowledge).
- Firewall: ufw brings its own test. `/usr/share/ufw/check-requirements -f` tries every kind of rule in a chain of its own and removes it again. Good: the last line is `All tests passed`, exit 0 (lab-tested on 26.04, nothing left behind). Without `-f` it asks a question, and with no terminal it stops there with exit 1 (read in the script). Run it as root between the installation of ufw and `ufw enable`.
- All cloud kernels of the big providers have both (own knowledge). The check matters for odd budget hosts.

### Recognising the provider

Only to choose a hint, never for a security decision. The files can be read without root (verified in the [kernel source][dmi-id], lab-tested). The words are the ones that cloud-init looks for ([ds-identify][ds-identify], verified):

| File | Content | Provider |
| --- | --- | --- |
| `sys_vendor` | `Hetzner`, `DigitalOcean`, `Vultr`, `Linode` or `Akamai`, `Scaleway`, `UpCloud` | the same name |
| `product_name` | `Google Compute Engine` | Google Cloud |
| `product_name` | `OpenStack Nova` or `OpenStack Compute` | OVHcloud and many others |
| `chassis_asset_tag` | `OracleCloud.com` | Oracle |
| `chassis_asset_tag` | `7783-7084-3265-9085-8269-3286-77` | Azure |
| `sys_vendor` | `Amazon EC2` (own knowledge) | AWS and Lightsail |
| anything else, often `QEMU` | – | print the general hint |

`cloud-id` prints the same in one word, but only where cloud-init found its data source.

## 10. Market facts, December 2026

### Takeaway

A server for this job costs 4 to 8 euros or dollars a month. Two facts shape the tool: the smallest plans have 0.5 to 1 GB of memory, and half of the providers bill by the hour. There, "delete it and start again" costs cents. At the others a **reinstall** in the panel is the same cure, and it usually keeps the address.

### Cited Findings

| Provider | Small plan | Price per month | Traffic included | Billing |
| --- | --- | --- | --- | --- |
| Hetzner, Germany and Finland | CX23 (x86), CAX11 (arm64) | 5.49 and 5.99 EUR, or 6.49 and 6.99 USD. Without VAT and **without IPv4** | not on the page | by the hour ([page][hetzner-price], valid from 2026-06-15) |
| Hetzner, USA and Singapore | CPX11, CPX12 | 17.49 and 15.49 EUR | not on the page | the same |
| DigitalOcean | 1 GB, 25 GB disk | $6. With 512 MB: $4 | 1,000 GB. 512 MB: 500 GB | by the second since 2026-01-01 ([page][do-price], read 2026-12-22) |
| Vultr | – | from $2.50 | – | above the quota $0.01 per GB ([page][vultr-price], no date) |
| OVHcloud VPS | VPS 1 | from 3.81 EUR without VAT, with IPv4 and IPv6 | "unlimited" | 1 or 12 months ([page][ovh-price], no date; [client docs][ovh-tf]) |
| AWS Lightsail | 1 GB, 40 GB disk | $7. With 0.5 GB: $5. IPv6 only: $5 and $3.50 | 2 TB, 1 TB. Half in six regions | by the hour up to the monthly price ([page][lightsail-price], copy of 2026-12-20) |
| Oracle "Always Free" | A1 arm64, up to 2 OCPUs and 12 GB in total. Or two x86 servers with 1 GB | 0 | 10 TB out | free ([page][oci-free], changed 2026-06-12) |
| Google free tier | one `e2-micro` in three US regions, 30 GB disk | 0 | **1 GB out** | free ([page][google-free], read 2026-12-22) |
| Contabo | not checked | not checked | – | 1, 3, 6 or 12 months ([API][contabo-api]) |
| Scaleway | not checked | not checked | – | by the hour. IPv4 costs extra, also while the server is off ([page][scw-price], 2025-08-19) |

**Traffic.** A VPN server receives and sends everything once. One gigabyte for the user is about one gigabyte in and one out.

- Lightsail counts **both directions** against the quota, and bills only what goes out above it: $0.09 per GB in the USA and Europe, up to $0.17 in Sydney. Deleting the server and making a new one does not reset the counter ([page][lightsail-traffic], copy of 2026-12-11). So 1 TB of quota is 500 GB of use, and above it 1 TB of use costs about $90.
- Hetzner bills without a cap (topic 13). Its mails at 75 % and 100 % come by themselves (topic 9).
- OVHcloud never bills traffic, but may slow the line down (topic 13).

**Free tiers and their traps.**

- Oracle: idle free servers "may be reclaimed". The rule: over seven days CPU use (95th percentile), network, and on A1 memory, all below 20 %. A proxy for one family is idle in this sense. The server can also be impossible to get ("out of host capacity"), exists only in the home region, and needs its own firewall path (section 3). Debian is not in its list of free images.
- Google: 1 GB of traffic a month is a few minutes of video. It is no VPN server.

**IPv4.** Included at OVHcloud VPS, in Lightsail's normal plans, and at DigitalOcean (own knowledge). An extra at Hetzner (own knowledge: about 0.50 EUR a month) and Scaleway.

### What it means for the tool

- 1 GB is the normal case. The swap file (topic 4) is part of the core.
- The advice "delete and order again" fits Hetzner, DigitalOcean, Vultr, Akamai, Scaleway, Lightsail (own knowledge for Vultr and Akamai: by the hour). At OVHcloud VPS, Contabo, IONOS, Hostinger and RackNerd say "reinstall the system in the panel".
- A new server has a new address, so every client link changes. A reinstall keeps the address (own knowledge). With a saved `config.json` the old links go on working.
- The tool cannot know the quota. One line in the README is enough.

### Gaps

- Prices of Akamai, IONOS, Hostinger, Contabo, RackNerd and Scaleway, and Hetzner's IPv4 price: not checked.

## 11. Day-zero checklist for the person

Eight steps, about fifteen minutes. The tool can print it.

| # | Step | Why |
| --- | --- | --- |
| 1 | Turn on two-factor login at the provider, and at the mail account behind it. | Whoever is in the panel resets passwords, boots a rescue system or deletes the server. Nothing on the server stops that. |
| 2 | Have an SSH key with a passphrase. The tool can make one: it needs the file ending in `.pub` in step 4. | With a key, password login never has to be open. |
| 3 | Order a **KVM** server with 1 GB of memory or more and a public IPv4 address. Pick the plain image: Ubuntu 24.04, Ubuntu 26.04 or Debian 13. No "app", no panel, no Docker image. | Containers have no kernel of their own. App images bring services and open ports that nobody looks after. |
| 4 | Paste the public key into the order form. No field for it? Let a password manager make a password with 20 random characters. | Guessing starts within minutes. A random password or a key cannot be guessed. |
| 5 | Only at AWS Lightsail, Oracle, Google, Azure, or with Akamai's firewall: open TCP 443 in the panel. Elsewhere leave the panel's firewall alone. | Otherwise the VPN is unreachable although the server is fine. |
| 6 | Look up the traffic quota and set a billing alert if there is one. | Above the quota some providers bill without a limit. |
| 7 | Find "Rescue" and "Rebuild" (or "Reinstall") in the panel. | That is the way back when SSH is broken. |
| 8 | Run the tool right after the order, in one go. If anything looks odd, rebuild and start again. | An image is weeks old. The first update and reboot close its known holes. A fresh start is safer than a repair. |

Overkill for this box: a provider firewall, paid backups, snapshots, a private network, an API token, removing agents.

### The fast path, seen from the tool

The order matters more than the speed. The times are estimates for a real server.

| # | Step | Where it is described | Time |
| --- | --- | --- | --- |
| 1 | Wait until TCP 22 answers, then pin the host key | topic 14 | 1 minute after the order |
| 2 | One `ssh … true`: which of the four forms is it? | section 1 | seconds |
| 3 | Only with a password: put the key on the server, and let the person do a forced change | section 1, topic 14 | 2 minutes |
| 4 | `cloud-init status --wait` with a time limit | topic 5 | up to 2 minutes |
| 5 | The one call with facts. Stop here on a container, a missing IPv4 address, a foreign processor type or Oracle's image. Nothing has been changed yet | section 9 | seconds |
| 6 | Connect to 443 from the admin's machine. A timeout is a message to the person, not a reason to stop | section 3 | 5 seconds |
| 7 | Admin user, key-only SSH, root closed, firewall | topics 1 and 2 | 1 minute |
| 8 | Full upgrade and reboot, then Xray | topics 3, 8 and 17 | 5 to 10 minutes |

- With a key from the start, step 3 disappears and no password login is ever open on the images with `PasswordAuthentication no`. This is the fastest path and the safest one at the same time.
- Steps 1 to 6 change nothing on the server (step 3 adds one key). When the tool stops there, the person loses nothing but the order.

## 12. Compact table for the tool

"generic" means: no string of its own known. Items without a source in the sections above are marked (o) for own knowledge.

| Provider | Recognised by | First user | First login | In front of 443 | Agents and extras | Trap |
| --- | --- | --- | --- | --- | --- | --- |
| Hetzner | `sys_vendor` Hetzner | `root` | key, or password by mail with a forced change | nothing | QEMU guest agent, `hc-utils` | keys only at creation. IPv4 is optional. Network file is rewritten at boot |
| DigitalOcean | `sys_vendor` DigitalOcean | `root` | key, or password from the form (o) | nothing | `droplet-agent` with its own updates | IPv6 off by default. 512 MB is too small for 26.04 |
| Vultr | `sys_vendor` Vultr | `root`, or `linuxuser` | key, or password in the panel | the image: ufw (Ubuntu), nftables (Debian) | – | ufw plus nftables on Debian. The first boot may run a full upgrade and hold the apt lock (sample data, topic 5) |
| Akamai | `sys_vendor` Linode or Akamai | `root` | key or password of your choice | only with the firewall template | swap disk | Network Helper rewrites the network file |
| OVHcloud VPS | `product_name` OpenStack Nova | `ubuntu`, `debian` | **temporary password, forced change** | nothing | none | reinstall with the key first. Port 25 closed. Edge firewall is stateless |
| OVHcloud Public Cloud | `product_name` OpenStack | `ubuntu`, `debian` | key, required | nothing | none | no password for the console |
| Contabo | generic | `root` | password from the order | nothing | not checked | IPv6 may need the command `enable_ipv6`. A password reset may be a new cloud-init instance |
| Scaleway | `sys_vendor` Scaleway | `root` | key, required | nothing | `scw-fetch-ssh-keys` | stateless default group. IPv4 billed while off |
| AWS Lightsail | `sys_vendor` Amazon EC2 (o) | `ubuntu`, `admin` (o) | key | **closed**: 22 and 80 only | not checked | static address needed. Traffic counted twice |
| Oracle | `chassis_asset_tag` OracleCloud.com | `ubuntu` | key | **closed twice** | `oracle-cloud-agent`, iptables rules | **no ufw**. Idle free servers are taken back |
| Google Cloud | `product_name` Google Compute Engine | from the key's name | key | **closed** | four Google packages | the agent creates users again. Free tier has 1 GB of traffic |
| Azure | `chassis_asset_tag`, section 9 | your choice | key | **closed** | `walinuxagent` | rules by priority number |
| IONOS VPS | generic | `root` (o) | password in the panel | open: 22, 80, 443, 8443, 8447 | not checked | moved SSH port is closed. Port 25 closed |
| Hostinger | generic | `root` | password, key | open while the panel firewall is off | Monarx, optional | "Web Console" is SSH |
| RackNerd and other budget hosts | generic | `root` | password by mail | nothing (o) | not checked | make sure it is KVM. Change the mailed password |

## 13. For other topics

- **Topic 1:** `sshd -T` does not show options that a unit file puts on the command line (EC2 Instance Connect, lab-tested). A check of "who can log in" should also look at `ps -eo args= | grep '[s]shd'`.
- **Topics 1, 22, 23:** "the console prints the fingerprints" is true for the serial console only. The screen shows a bare login prompt (lab-tested on both releases).
- **Topics 2 and 16:** installing ufw on an image with `iptables-persistent` removes that package without a question, and 443 stays closed until the reboot. The tools read in topic 16 should be checked for it.
- **Topic 2:** `/usr/share/ufw/check-requirements -f` is a ready test for odd kernels.
- **Topic 3:** on the large clouds Ubuntu 24.04 runs a 7.0 kernel from its own package (`linux-aws` and so on). Search patterns for kernel packages need these names. arm64 uses another mirror on 24.04 than on 26.04.
- **Topic 4:** swap at Hetzner, OVHcloud, Contabo and Oracle is still open.
- **Topic 7:** outgoing port 25 is closed at OVHcloud VPS ([FAQ][ovh-faq], 2026-05-06) and at IONOS. Its table says "open" for OVHcloud.
- **Topic 8:** the arm64 file needs its own recorded hash.
- **Topic 9:** Lightsail counts both directions. A quota line in the checks would need the provider's rule, so leave it out.
- **Topic 13:** Oracle's idle rule can delete a quiet server. That is a loss of the address, not of data.
- **Topics 17 and 18:** a forced password change is documented at OVHcloud VPS, and at Hetzner when no key was given. Billing by the hour or second: Hetzner, DigitalOcean, Scaleway, Lightsail. By the month: OVHcloud VPS, Contabo.
- **Topic 25, Q3 (console password):** this topic's evidence says optional, section 6.

## 14. What is still open, and the sources

### Not verified

- **Forced password change** at Contabo, IONOS, Hostinger. The tool handles it in any case (section 1).
- **Order forms.** Whether Contabo, IONOS and OVHcloud VPS offer a key field at the first order. Only their help pages and API descriptions were read.
- **Package lists, swap, mirrors and guest agent** of the images that providers build themselves.
- **Consoles** of Akamai, Vultr, Azure, Google, Oracle: own knowledge.
- **Prices** of Akamai, IONOS, Hostinger, Contabo, RackNerd, Scaleway and Azure. Price of IPv4 at Hetzner and Google.
- **Error texts** of a blocked port on Windows and macOS.
- **After a restore from a snapshot:** same MAC address, same IPv6 address, same instance ID? Nothing found.
- Pages without a date: Contabo, IONOS, Vultr's product page, OVHcloud's price page. Copies of Akamai's and AWS's pages were read, with the day of the copy next to the fact.

### Live tests worth the money (for topic 25)

Each needs one server for less than an hour.

| Test | Where | What to look at |
| --- | --- | --- |
| T12-1 | Hetzner, once with and once without a key | forced change, `sshd -T`, `dpkg-query -W`, `/etc/cloud/build.info`, `swapon --show`, what the console shows at the first boot |
| T12-2 | OVHcloud VPS | first login with the temporary password, then a reinstall with the key |
| T12-3 | Oracle A1 (arm64, free) | the image's rules, the path through `rules.v4`, then ufw and a reboot: does it still start? |
| T12-4 | Vultr with Debian 13 | rules in `/etc/nftables.conf`, open ports, ufw next to it |
| T12-5 | any provider with a panel firewall | 443 closed in the panel: timeout on the admin's machine, counter at 0 |
| T12-6 | Contabo or another Proxmox-style host | password reset with cloud-init switched off |

### How the lab was built

Two virtual machines from the Ubuntu cloud images of December 2026 (24.04.5 with serial 20261215, 26.04.1 with serial 20261212), QEMU without hardware support, 2 GB of memory, a screen (VGA) and a serial port. They ran one after the other. Oracle's rules were imitated in `/etc/iptables/rules.v4`. `ufw`, `iptables-persistent` and `ec2-instance-connect` were installed from package files of Ubuntu's archive. The connect tests ran between two network namespaces with iptables 1.8.10 and nft 1.0.9. No provider's image and no provider's network was in play.

### Sources

Hetzner, DigitalOcean, Vultr, Akamai:

[hetzner-faq]: https://docs.hetzner.com/cloud/servers/faq/
[hetzner-vnc]: https://docs.hetzner.com/cloud/servers/getting-started/vnc-console/
[hetzner-price]: https://docs.hetzner.com/general/infrastructure-and-availability/price-adjustment/
[hetzner-tf]: https://github.com/hetznercloud/terraform-provider-hcloud/blob/main/docs/resources/server.md
[hc-utils]: https://github.com/hetznercloud/hc-utils
[hetzner-tut]: https://github.com/hetzneronline/community-content/blob/master/tutorials/howto-initial-setup-ubuntu/01.en.md
[hetzner-cc]: https://github.com/hetzneronline/community-content/blob/master/tutorials/basic-cloud-config/01.en.md
[do-recovery]: https://docs.digitalocean.com/products/droplets/how-to/recovery/recovery-console/
[do-price]: https://www.digitalocean.com/pricing/droplets
[do-api]: https://github.com/digitalocean/openapi
[do-agent]: https://github.com/digitalocean/droplet-agent
[vultr-limited]: https://docs.vultr.com/limited-user-login
[vultr-fw]: https://docs.vultr.com/firewall-quickstart-for-vultr-cloud-servers
[vultr-tf]: https://github.com/vultr/terraform-provider-vultr/blob/master/website/docs/r/instance.html.markdown
[vultr-price]: https://www.vultr.com/products/regular-performance-compute/
[akamai-api]: https://github.com/linode/linode-api-openapi
[akamai-tf]: https://github.com/linode/terraform-provider-linode/blob/main/docs/resources/instance.md

- [Hetzner FAQ][hetzner-faq], [Hetzner VNC console][hetzner-vnc], [Hetzner prices][hetzner-price], [Hetzner Terraform docs][hetzner-tf], [hc-utils 0.0.4][hc-utils], Hetzner's tutorials [initial setup][hetzner-tut] and [cloud config][hetzner-cc]
- [DigitalOcean Recovery Console][do-recovery], [prices][do-price], [API description][do-api], [droplet-agent 1.2.11][do-agent]
- [Vultr limited user][vultr-limited], [firewall page][vultr-fw], [Terraform docs][vultr-tf], [product page][vultr-price]
- [Akamai API description 4.229.1][akamai-api], [Terraform docs][akamai-tf], [create page](https://techdocs.akamai.com/cloud-computing/docs/create-a-compute-instance) (copy of 2026-10-27)

OVHcloud, Contabo, Scaleway:

[ovh-start]: https://github.com/ovh/docs/blob/develop/pages/bare_metal_cloud/virtual_private_servers/starting_with_a_vps/guide.en-gb.md
[ovh-panel]: https://github.com/ovh/docs/blob/develop/pages/bare_metal_cloud/virtual_private_servers/understand-vps-control-panel/guide.en-gb.md
[ovh-faq]: https://github.com/ovh/docs/blob/develop/pages/bare_metal_cloud/virtual_private_servers/vps-faq/guide.en-gb.md
[ovh-kvm]: https://github.com/ovh/docs/blob/develop/pages/bare_metal_cloud/virtual_private_servers/using_kvm_for_vps/guide.en-gb.md
[ovh-rescue]: https://github.com/ovh/docs/blob/develop/pages/bare_metal_cloud/virtual_private_servers/rescue/guide.en-gb.md
[ovh-secure]: https://github.com/ovh/docs/blob/develop/pages/bare_metal_cloud/virtual_private_servers/secure_your_vps/guide.en-gb.md
[ovh-fw]: https://github.com/ovh/docs/blob/develop/pages/bare_metal_cloud/dedicated_servers/firewall_network/guide.en-gb.md
[ovh-pci]: https://github.com/ovh/docs/blob/develop/pages/public_cloud/compute/public-cloud-first-steps/guide.en-gb.md
[ovh-script]: https://github.com/ovh/docs/blob/develop/pages/public_cloud/compute/launching_script_when_creating_instance/guide.en-gb.md
[ovh-sg]: https://github.com/ovh/docs/blob/develop/pages/public_cloud/compute/setup_security_group/guide.en-gb.md
[ovh-images]: https://github.com/ovh/docs/blob/develop/pages/public_cloud/compute/image-life-cycle/guide.en-gb.md
[ovh-tf]: https://github.com/ovh/terraform-provider-ovh/blob/master/docs/resources/vps.md
[ovh-price]: https://blog.ovhcloud.com/vps-2027/
[contabo-first]: https://help.contabo.com/en/support/solutions/articles/103000271271-how-do-i-connect-to-my-contabo-server-for-the-first-time-
[contabo-api]: https://github.com/contabo/cntb
[scw-connect]: https://github.com/scaleway/docs-content/blob/main/pages/instances/how-to/connect-to-instance.mdx
[scw-serial]: https://github.com/scaleway/docs-content/blob/main/pages/instances/how-to/use-serial-console.mdx
[scw-sg]: https://github.com/scaleway/docs-content/blob/main/pages/instances/how-to/use-security-groups.mdx
[scw-cloudinit]: https://github.com/scaleway/docs-content/blob/main/pages/instances/how-to/use-cloud-init.mdx
[scw-ssh]: https://github.com/scaleway/docs-content/blob/main/pages/instances/troubleshooting/cant-connect-ssh.mdx
[scw-price]: https://github.com/scaleway/docs-content/blob/main/pages/instances/reference-content/understanding-instance-pricing.mdx

- OVHcloud's documentation sources: [first steps with a VPS][ovh-start], [control panel][ovh-panel], [FAQ][ovh-faq], [KVM console][ovh-kvm], [boot log on the KVM](https://github.com/ovh/docs/blob/develop/pages/bare_metal_cloud/virtual_private_servers/bootlog_display_kvm/guide.en-gb.md), [rescue][ovh-rescue], [securing a VPS][ovh-secure], [Edge Network Firewall][ovh-fw], [Public Cloud first steps][ovh-pci], [start script][ovh-script], [security groups][ovh-sg], [image life cycle][ovh-images]. Also the [Terraform docs][ovh-tf] and the [price page][ovh-price]
- [Contabo first login][contabo-first], [Contabo API description][contabo-api]
- Scaleway's documentation sources: [connect][scw-connect], [serial console][scw-serial], [security groups][scw-sg], [cloud-init][scw-cloudinit], [SSH troubleshooting][scw-ssh], [prices][scw-price]

AWS, Oracle, Google, Azure:

[lightsail-fw]: https://docs.aws.amazon.com/en_us/lightsail/latest/userguide/understanding-firewall-and-port-mappings-in-amazon-lightsail.html
[lightsail-price]: https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-bundles.md
[lightsail-traffic]: https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-faq-data-transfer-allowance.md
[lightsail-api]: https://github.com/boto/botocore/tree/develop/botocore/data/lightsail/2016-11-28
[eic]: https://github.com/aws/aws-ec2-instance-connect-config
[oci-best]: https://docs.oracle.com/en-us/iaas/Content/Compute/References/bestpracticescompute.htm
[oci-known]: https://docs.oracle.com/iaas/Content/Compute/known-issues.htm
[oci-free]: https://docs.oracle.com/en-us/iaas/Content/FreeTier/resourceref.htm
[oci-tf]: https://github.com/oracle/terraform-provider-oci/blob/master/website/docs/r/core_instance.html.markdown
[google-agent]: https://github.com/GoogleCloudPlatform/guest-agent/blob/main/google_guest_agent/non_windows_accounts.go
[google-fw]: https://docs.cloud.google.com/vpc/docs/firewalls
[google-free]: https://docs.cloud.google.com/free/docs/free-cloud-features.md.txt
[azure-nsg]: https://github.com/MicrosoftDocs/azure-docs/blob/main/articles/virtual-network/network-security-groups-overview.md
[azure-cli]: https://github.com/Azure/azure-cli/blob/dev/src/azure-cli/azure/cli/command_modules/vm/_params.py
[waagent]: https://github.com/Azure/WALinuxAgent

- Lightsail: [firewall][lightsail-fw], [bundles][lightsail-price], [transfer allowance][lightsail-traffic], [API description][lightsail-api]. [EC2 Instance Connect][eic]
- Oracle: [best practices][oci-best], [known issues][oci-known], [Always Free][oci-free], [Terraform docs][oci-tf]
- Google: [guest agent][google-agent], [firewall rules][google-fw], [free tier][google-free]
- Azure: [network security groups][azure-nsg], [outbound access](https://github.com/MicrosoftDocs/azure-docs/blob/main/articles/virtual-network/ip-services/default-outbound-access.md), [command line parameters][azure-cli], [Linux agent][waagent]

Others:

[ionos-start]: https://www.ionos.com/help/server-cloud-infrastructure/first-steps-vps/vps-getting-started/
[hostinger-console]: https://www.hostinger.com/support/7978544-how-to-use-the-browser-terminal-in-hostinger/
[hostinger-cli]: https://github.com/hostinger/api-cli
[racknerd-tour]: https://blog.racknerd.com/tour-of-the-racknerd-vps-control-panel/
[upcloud-tf]: https://github.com/UpCloudLtd/terraform-provider-upcloud
[canon-docs]: https://github.com/canonical/ubuntu-cloud-docs
[canon-kernels]: https://github.com/canonical/ubuntu-cloud-docs/blob/main/docs/all-clouds/all-clouds-explanation/kernels-on-the-cloud.rst
[canon-oracle]: https://github.com/canonical/ubuntu-cloud-docs/blob/main/docs/oracle/oracle-explanation/canonical-offerings.rst
[canon-bastion]: https://github.com/canonical/ubuntu-cloud-docs/blob/main/docs/oracle/oracle-how-to/use-bastion-to-access-VM.rst
[qemu-ga]: https://github.com/qemu/qemu/blob/master/qga/commands-posix.c
[ds-identify]: https://github.com/canonical/cloud-init/blob/main/tools/ds-identify
[ci-gce]: https://github.com/canonical/cloud-init/blob/main/doc/rtd/reference/datasources/gce.rst
[detect-virt]: https://manpages.ubuntu.com/manpages/noble/man1/systemd-detect-virt.1.html
[dmi-id]: https://github.com/torvalds/linux/blob/master/drivers/firmware/dmi-id.c
[lp-ufw]: https://bugs.launchpad.net/ufw/+bug/1946804
[xray-install]: https://github.com/XTLS/Xray-install/blob/main/install-release.sh
[sophos]: https://www.sophos.com/en-us/press/press-releases/2019/04/cybercriminals-attack-cloud-server-honeypot-within-52-seconds
[unit42]: https://unit42.paloaltonetworks.com/exposed-services-public-clouds/

- [IONOS][ionos-start], [Hostinger Web Console][hostinger-console], [Hostinger command line 10.2.4][hostinger-cli], [RackNerd][racknerd-tour], [UpCloud Terraform docs][upcloud-tf]
- [Canonical's cloud docs][canon-docs]: [kernels][canon-kernels], [Oracle images][canon-oracle], [Bastion][canon-bastion]
- Code and manuals: [QEMU guest agent][qemu-ga], [ds-identify][ds-identify], [cloud-init on Google][ci-gce], [systemd-detect-virt][detect-virt], [dmi-id.c][dmi-id], [ufw bug][lp-ufw], [Xray installer][xray-install]
- Attack data: [Sophos][sophos], [Unit 42][unit42]
- Local files: the root file systems of both Ubuntu images, the packages `ufw`, `iptables-persistent`, `netfilter-persistent` and `ec2-instance-connect`
