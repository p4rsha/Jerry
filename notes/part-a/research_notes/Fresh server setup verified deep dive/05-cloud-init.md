# cloud-init on VPS images (topic 5, round 2)

Research date: 2026-12-22. cloud-init is the program that sets up a cloud server at its first boot. It also starts on every later boot.

**Labels.**

- **verified**: I read the source file, package file or page that is linked.
- **lab-tested**: I ran it here. The box was a private copy of the official Ubuntu cloud images (24.04 and 26.04) with their real cloud-init 26.2. All four boot stages ran by hand, with local test data ("NoCloud"), without systemd, without a network and without a real boot. Every test ran on both releases and gave the same result, unless a line says otherwise.
- **lab-tested (topic N notes)**: seen by a lab topic on a running virtual machine with real boots.
- **own knowledge**: not checked.
- **inference**: my conclusion from verified facts.
- "Needs a live test" marks claims that need a real boot or a real provider.

## Summary for the report

**What the two statements mean here.** *Liability:* cloud-init is the one part of the server that can undo the setup by itself, as root, during a reboot that nobody watches. It can bring back the provider's root password, a default user with passwordless sudo, and new host keys. *Throwaway VPN box:* one file stops all of this, and nobody has to look after it.

1. **Switch cloud-init off with `/etc/cloud/cloud-init.disabled`.** It held every setting in every test. Ubuntu's own server installer does the same after its first boot. Do it early: right after the first boot has finished, not at the end of the setup. I propose "must if cloud-init is there" for 5.13.
2. **Round 1's four keys (3.1) are weak alone.** On a new instance ID they kept only the host keys and the host name. The unlocked root password, the default user, `PasswordAuthentication yes`, the network file and the apt sources all came back. Keep them as a second layer.
3. **When does it happen?** A normal reboot changes nothing. A new instance ID comes with a server made from a snapshot, with every panel change on Proxmox-style panels, and, on some platforms, when the metadata service does not answer during one boot. Automatic reboots make that last case invisible.
4. **Traps.** `manual_cache_clean: true` does not hold where metadata is refreshed at every boot (Hetzner, Scaleway, Google, Azure). `datasource_list: [None]` is itself a new instance. Masking units makes `cloud-init status --wait` hang. `cloud-init clean` makes the next boot a first boot.
5. **Cost of switching off.** No automatic disk growth, no network changes from the panel, no panel changes on Proxmox-style panels. The password resets of Hetzner, Akamai and OVH do not use cloud-init. DigitalOcean does not say how its reset works.
6. **The panel is a recovery path, not a hole.** Whoever controls the hosting account controls the server anyway (rescue system, disk). The tool should say so and advise two-factor login there.
7. **Waiting.** `timeout 600 cloud-init status --wait --long`. Exit 0: done or disabled. 2: done with warnings, go on. 1: something failed. 124: our own limit. Without `timeout` it can wait forever.
8. **cloud-init as a setup path: optional.** An 824-byte file, pasted when the server is created, made the admin user, kept SSH passwords off before sshd even starts, and brought a known host key. Login tests passed on both releases. It cannot replace SSH: it does not test, it does not report a failing command in the middle, it needs provider support, and other programs on the server can read it.
9. **CVEs.** The 2026 password leak (CVE-2026-122155) is fixed in Ubuntu 24.04 and 26.04. Debian lists 12 and 13 as vulnerable. A cloud-init that is switched off no longer creates the leaking file.

## Corrections to round 1

- Round 1 (00-checklist.md, item 3.1; 04-system-basics.md, item 15) said: the four keys in `99-local.cfg` stop cloud-init from undoing the manual setup | Correct: on a new instance ID they hold only the host keys and `/etc/hostname`. The default user, its sudoers file, root's password, `PasswordAuthentication yes`, the netplan file and the apt sources come back | Source: lab-tested here (section 3); topic 22 notes
- Round 1 (04-system-basics.md, item 15) said: `ssh_pwauth: false` in `cloud.cfg.d` stops cloud-init from writing `yes` again | Correct: only if the provider's user-data and vendor-data do not set `ssh_pwauth`; they win over `cloud.cfg.d` | Source: [helpers.py, lines 204-258][helpers]; lab-tested here
- Round 1 (04-system-basics.md, items 9 and 15; 00-checklist.md, item 5.8) said: `update_hostname` resets the host name on every boot unless `preserve_hostname: true` | Correct: on a plain reboot it leaves a name alone that the admin changed ("assuming user maintained hostname"). The name is reset on a new instance ID | Source: [distros/`__init__`.py, lines 543-606][distro]; lab-tested here
- Round 1 (04-system-basics.md, item 15) said: `manage_etc_hosts: false` in `cloud.cfg.d` protects `/etc/hosts` | Correct: if the provider's vendor-data says `true`, the file is rewritten on every boot, plain reboots included | Source: [helpers.py][helpers]; lab-tested here
- Round 1 (04-system-basics.md, item 15) said: `cloud-init schema --system` validates the new file | Correct: it checks only user-data, vendor-data and network-config, not `cloud.cfg.d`. Use `cloud-init schema -c <file>`, and make `#cloud-config` the first line of the file | Source: lab-tested here
- Round 1 (04-system-basics.md, item 15) said: Hetzner, Scaleway, GCE, EC2 and Azure write the network config on every boot | Correct: true for Hetzner, Scaleway, GCE and Azure in version 26.2. EC2 does it only on old "classic" instances. In Debian's versions Hetzner does not do it (22.4.2 and 25.1.4), and GCE not in 22.4.2 | Source: [DataSourceEc2.py, lines 544-556][ec2], [DataSourceHetzner.py, lines 49-55][hetzner-ds]
- Round 1 (04-system-basics.md, item 16) said: purging cloud-init on 24.04 removes `ubuntu-server-minimal` | Correct: not on the cloud images, which do not have that package. The purge removes only `cloud-init` (26.04: also `cloud-init-base`, if named). It leaves the provider's user-data on the disk | Source: lab-tested here
- Round 1 (04-system-basics.md, item 16; 00-checklist.md, item 5.13) said: the panel's password reset may stop | Correct: it depends on the provider. Hetzner uses the QEMU guest agent, Akamai writes to the disk of the stopped server, OVH uses its rescue system. Proxmox-style panels do use cloud-init | Source: section 5.3
- Round 1 (04-system-basics.md, item 16; 00-checklist.md, 5.13) said: disable cloud-init after the setup, just before the reboot test | Better: right after the first boot has finished. Then the reboots during the setup are covered as well, and 3.1 is no longer needed for them | Source: inference from section 3
- Round 1 (07-baselines-tools.md, A8) said: user-data with `users: - name: admin` | Correct: this fails (a group `admin` exists), and the module stops there, so no user listed after it is created either, while `ssh_pwauth: false` still applies: nobody can log in | Source: lab-tested here; first half also topic 21 notes
- Round 1 (02-firewall-bruteforce.md, line 813) said: do not block 169.254.169.254 in the firewall because it can break cloud-init | Correct: that reason ends when cloud-init is switched off. Provider agents may still use the address (own knowledge) | Source: section 5
- Round 1 (01-access-ssh.md, item 15) said: "Debian cloud images do" have cloud-init | Correct: `generic` and `genericcloud` do. The image called `nocloud` "does not run cloud-init and boots directly to a root prompt" | Source: [Debian cloud image page (mirror)][deb-images]

Confirmed, and marked "own knowledge" or unverified in round 1:

- Confirmed (01, item 15): `set_passwords` writes `50-cloud-init.conf` from `ssh_pwauth`. Source: [cc_set_passwords.py, lines 60-124][setpw]; lab-tested.
- Confirmed (01, item 15): user-data and vendor-data win over `cloud.cfg.d`. Source: [helpers.py][helpers]; lab-tested.
- Confirmed (01, item 15): Ubuntu ISO installs use cloud-init at first boot, and then switch it off. Source: [subiquity.py, lines 117-127 and 318-440][subiquity].
- Confirmed (01, item 23): the default user gets passwordless sudo in `/etc/sudoers.d/90-cloud-init-users` and can come back. Source: lab-tested.
- Confirmed (04, item 15; 07, A8): the network file is `/etc/netplan/50-cloud-init.yaml`, mode 0600. Source: lab-tested.
- Confirmed (07, A8): Hetzner and DigitalOcean accept user-data (32 KiB and 64 KiB). Source: [hcloud client, line 650][hcloud]; `droplet_create.yml` in [DigitalOcean's API description][do-api].

## Checklist rows

`<round-1 number, or NEW> | <item> | <must/rec/opt> | <once/ongoing> | <built-in/script/human> | <Jerry generates> | <evidence> | <note>`

NEW | Find out if cloud-init is there and switched on | must | once | script | nothing (check) | verified | Three cases: not installed, installed but off, on. Section 9.
NEW | Wait for the first boot to end, with a time limit | must if cloud-init is there | once | script | command: `timeout 600 cloud-init status --wait --long` | lab-tested | Exit 0 and 2: go on. 1: show the errors. 124: stop and look. Section 7.
5.13 | Switch cloud-init off | must if cloud-init is there (was rec) | once | built-in | file: `/etc/cloud/cloud-init.disabled` | lab-tested; with a real boot and a new ID on 24.04 (topic 22 notes, 9f); 26.04 needs a live test | Move it to the start, right after the wait. It makes 3.17 and 3.18 permanent.
3.1 | cloud-init settings in `99-local.cfg` | rec (was must) | once | built-in | file: `/etc/cloud/cloud.cfg.d/99-local.cfg`, first line `#cloud-config` | lab-tested | Second layer, for the case that somebody switches cloud-init on again.
3.10 | Edit `50-cloud-init.conf` | opt (was must) | once | script | command | lab-tested | Cosmetic. `00-hardening.conf` wins anyway. With 5.13 the edit stays.
3.17 | Lock root's password | rec | once | script | command | lab-tested | Permanent only with 5.13. Otherwise a new instance ID unlocks it if the provider sent a password.
3.18 | Remove the default user and its sudoers file | rec | once | script | command | lab-tested | Permanent only with 5.13. Do not delete `90-cloud-init-users` if cloud-init created the admin.
5.8 | Host name and `/etc/hosts` | rec | once | built-in | value: name; `127.0.1.1` line | lab-tested | After 5.13 nothing rewrites them.
NEW | Do not use `cloud-init clean`, `manual_cache_clean`, `datasource_list: [None]` or masked units on a set-up server | must (a "do not") | once | built-in | nothing | lab-tested | Each one looks like a softer way and fails in a different case. Section 5.
NEW | Say in the final report what the hosting panel can still do | rec | once | human | text for the report | inference | "Your hosting account is a master key." Advise two-factor login. Section 6.
NEW | Remove what the provider sent (first password, scripts) from the disk | opt | once | script | command | lab-tested | Readable by root only, and worthless once the password is changed. Section 8.
NEW | Keep proxy users away from the metadata address | must | once | built-in | Xray routing rule (topic 8) | own knowledge | User-data stays readable at 169.254.169.254 for every local program, also after 5.13.
NEW | Admin name must not exist as a user or a group | must | once | script | nothing (check) | lab-tested | `getent passwd <name>; getent group <name>` must print nothing. `admin` is taken on Ubuntu.
NEW | Small user-data file for new servers ("step 0") | opt | once | human | file: user-data | lab-tested, with SSH logins; needs a live test at a provider | Closes the time between first boot and first login. Section 10.
NEW | Known host key through `ssh_keys` | opt | once | script and human | file: user-data; the `known_hosts` line | lab-tested, with SSH logins; needs a live test at a provider | Use it for the first contact only, then make a new key on the server. Answers topic 14.
NEW | Grow the disk by hand after a plan change | opt | ongoing (only if you change the plan) | human | command | verified (tools are installed); the command is own knowledge | Only needed because of 5.13.
NEW | Before a snapshot becomes a new server: delete the marker file first, or run the setup on a fresh server | opt | ongoing | human | nothing | inference | Otherwise the copy keeps the old host keys, and its network may not start.
NEW | No cloud-init: make new host keys yourself (part of 3.14) | rec | once | script | command | own knowledge | Without cloud-init nothing guarantees that a copied image got its own host keys.

## 1. Versions, stages, and what runs when

**Takeaway.** Both Ubuntu releases ship the same cloud-init version, but with different unit names. Most modules run once per instance. A few run on every boot, and these can still change `/etc/hosts` or the network file.

### 1.1 Versions

| Release | cloud-init | Units |
| --- | --- | --- |
| Ubuntu 24.04 | 26.2-0ubuntu1~24.04.3 | `cloud-init-local`, `cloud-init`, `cloud-config`, `cloud-final` |
| Ubuntu 26.04 | 26.2-0ubuntu1~26.04.3 | `cloud-init-main` (one process for all stages), `cloud-init-local`, `cloud-init-network`, `cloud-config`, `cloud-final` |
| Debian 12 | 22.4.2-1+deb12u4 | upstream layout like 24.04 |
| Debian 13 | 25.1.4-1+deb13u1 | upstream layout like 26.04 |

- Ubuntu: verified in the images. 24.04 carries the patch `no-single-process.patch`, which keeps the old four units.
- Debian: versions from the [Debian security tracker][deb-tracker], layout from the upstream releases. I did not read the Debian packages (topic 19).
- On 26.04 the code is in the package `cloud-init-base`; `cloud-init` only pulls in dependencies (verified, `debian/NEWS` of the package).
- **Consequence for a tool:** never hard-code a unit name.

### 1.2 Stages

| Stage | What it does | When |
| --- | --- | --- |
| Generator with `ds-identify` | decides if cloud-init runs at all; looks for a data source | very early, on every boot |
| Local | finds local data, writes the network file | before the network starts |
| Network | reads metadata over the network; `write_files`, disk growth, host name, users, SSH keys, passwords | before sshd starts |
| Config | apt sources, time zone, locale, `runcmd` is prepared | after the network is up |
| Final | packages, scripts, `runcmd` runs | last |

- The network stage has `Before=sshd.service` and `Before=sysinit.target` on both releases (verified, unit files in the images). So users, keys and `ssh_pwauth` are in place before sshd answers. `runcmd` runs last. A provider that sets `PermitRootLogin yes` in `runcmd` therefore has a short time in which sshd answers and refuses root's password (about 15 seconds on 24.04, topic 22 notes).
- `cloud-final.service` has `Before=apt-daily.service` (verified, both images). The daily apt job may start right after cloud-init has finished. So `status --wait` alone does not guarantee a free apt lock. Also use apt's own lock timeout (topic 3).

### 1.3 How often each module runs (26.2)

- **Every boot:** `bootcmd`, `growpart`, `resizefs`, `update_hostname`, `update_etc_hosts`, `disable_ec2_metadata`, `scripts_per_boot`, `final_message`, `chef`, `zypper_add_repo`.
- **Once ever:** `scripts_per_once`, `ubuntu_autoinstall`.
- **Once per instance:** everything else. That includes `users_groups`, `ssh`, `set_passwords`, `set_hostname`, `apt_configure`, `write_files`, `runcmd`, `mounts` (with swap), `timezone`, `locale`, `ntp`, `package_update_upgrade_install`, `power_state_change`, `keys_to_console`.
- Source: the `meta` block of each file in [cloudinit/config][config-dir] (verified). A marker for each finished module lies in `/var/lib/cloud/instances/<id>/sem/`.
- The network file is written on a new instance. Some data sources write it on every boot (section 2.3).

## 2. What a "new instance" is, and how often it happens

**Takeaway.** cloud-init compares an ID from the provider with the ID it saved. If they differ, it treats the boot as the first boot of a new server. At large providers a reboot does not change the ID. Three events do: a server made from a snapshot, a change in a Proxmox-style panel, and, on some platforms, a boot on which the metadata cannot be reached.

### 2.1 The logic

- The saved ID is in `/var/lib/cloud/data/instance-id` and the saved state in `/var/lib/cloud/instance/obj.pkl`. "If they do not match, then this is an instance's first boot" (verified, [first_boot.rst][firstboot]).
- Some data sources can check the ID locally, against a value in the virtual hardware. Others must ask the metadata service at each boot ([stages.py, lines 346-370][stages]).
- If nothing answers, cloud-init falls back to a data source called `None` with the ID `iid-datasource-none`. That is a new instance as well (lab-tested).
- The upstream page names both problems: a metadata service that sometimes does not answer, and an attacker who can present a data source with another ID and so "reset the device using the attacker's configuration" (verified, [first_boot.rst][firstboot]).

### 2.2 Who has a local check (26.2)

| Local check of the ID | Data sources |
| --- | --- |
| Yes, against the serial number | Hetzner, DigitalOcean, Akamai |
| Yes, against the system UUID | OpenStack, ConfigDrive, UpCloud, Azure |
| Yes, other | Oracle; Vultr (not for bare metal); NoCloud (local files or kernel command line only) |
| No | EC2, GCE, Scaleway, Exoscale, CloudStack |

Verified in the `DataSource*.py` files of [cloudinit/sources][sources-dir]. For Vultr the code compares its server number with the system UUID; whether these match on a real server was not checked. Debian 12's version has no Akamai data source.

### 2.3 Who refreshes metadata and network on every boot (26.2 defaults)

- Hetzner (also when a network card is added while running), Scaleway, GCE, Azure. EC2 only on old "classic" instances (verified, `default_update_events` in the same files). Debian 13: the same without Hetzner. Debian 12: only Scaleway and Azure (verified in the upstream releases 25.1.4 and 22.4.2).
- Consequence: on Hetzner with Ubuntu, hand edits in `/etc/netplan/50-cloud-init.yaml` are lost at the next boot while cloud-init is on (inference; needs a live test).

### 2.4 Events

| Event | New instance? | Basis |
| --- | --- | --- |
| Reboot, power off and on | no | lab-tested |
| Change of plan, move to other hardware by the provider | no, where the ID is the server's own number (Hetzner, DigitalOcean, Akamai, Vultr) | inference; no provider page found |
| New server from a snapshot, image or clone | yes | verified, [first_boot.rst][firstboot] |
| Backup restored to the same server | no | inference |
| Any change of user, password, key, name or IP in a Proxmox-style panel | yes, each time: the ID is a hash of user-data and network config | verified, [Cloudinit.pm, line 606][pve] |
| Metadata not reachable during one boot, no local check | yes | lab-tested; [first_boot.rst][firstboot] |
| Release upgrade (new Python version) | not by itself. The saved state is dropped and the ID is fetched again | verified, [main.py, lines 314-341][main] |

**Answer to "how often without the owner doing anything".** Rarely. I found no evidence that a large provider changes the ID during normal operation. The realistic case is one failed metadata request during an automatic night reboot on a platform without a local check. Round 1's "some migrations" stays unconfirmed.

### 2.5 What one boot without metadata does (lab-tested)

| Setting | Result |
| --- | --- |
| nothing | new host keys; default user with passwordless sudo back; static network file replaced by plain DHCP; root stays locked; status exit 2, "Used fallback datasource" |
| round 1's four keys | host keys kept; default user back; network file replaced by DHCP |
| strict list from section 5.4 | nothing lost |
| `manual_cache_clean: true` | nothing lost |
| `cloud-init.disabled` | cloud-init does not start, so nothing happens |

When the metadata came back on the next boot, the network file was restored. The new host keys and the default user stayed. On a server with a static address and no DHCP, the replaced network file means no network until the next good boot (inference).

## 3. Test matrix: a boot with a new instance ID

**Takeaway.** Only the marker file kept everything.

**Test.** First boot with data as a provider would send it. User-data: `ssh_pwauth: true`, `disable_root: false`, a root password through `chpasswd`, one `runcmd`. Vendor-data: `manage_etc_hosts: true`. Metadata: one public key and a static network config. Then a manual setup: admin user, root locked, `ubuntu` and its sudoers file removed, `50-cloud-init.conf` set to `no`, host name `web1`, marker comments in the apt and netplan files. Then a boot with a new ID and a new host name.

| Setting | sshd drop-in | root password | default user | host keys | host name | `/etc/hosts` | netplan file | apt sources | `runcmd` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nothing | back to `yes` | unlocked | back | new | reset | rewritten | rewritten | rewritten | ran again |
| round 1's four keys | back to `yes` | unlocked | back | kept | kept | rewritten | rewritten | rewritten | ran again |
| plus `disable_root: true`, `users: []`, `apt: {preserve_sources_list: true}`, `network: {config: disabled}` | back to `yes` | unlocked | stays away | kept | kept | rewritten | kept | kept | ran again |
| plus `allow_userdata: false`, `vendor_data` and `vendor_data2` off ("strict list") | kept | locked | stays away | kept | kept | kept | kept | kept | not run |
| only `manual_cache_clean: true` | kept | locked | stays away | kept | kept | rewritten, old name | kept | kept | not run |
| the same, metadata refreshed at every boot | back to `yes` | unlocked | back | new | reset | rewritten | rewritten | rewritten | ran again |
| the same, first boot after a Python change | back to `yes` | unlocked | back | new | reset | rewritten | rewritten | rewritten | ran again |
| short module lists | kept | locked | stays away | kept | **reset** | kept | kept | kept | not run |
| `datasource_list: [ None ]` | kept | locked | **back** | **new** | kept | kept | **replaced by DHCP** | rewritten | not run |
| **`/etc/cloud/cloud-init.disabled`** | kept | locked | stays away | kept | kept | kept | kept | kept | not run |

- "Metadata refreshed at every boot" was imitated with `updates: {network: {when: [boot, boot-new-instance]}}`. Real Hetzner, Scaleway, GCE or Azure data sources were not run.
- With the strict list, root's `authorized_keys` still got the metadata key, with the forced "please log in as" command in front.
- **Same ID, plain reboot:** nothing was redone, with or without settings. One exception: `/etc/hosts` was rewritten because the vendor-data said so. This happened even with the strict list, because cloud-init still reads the saved vendor-data of the current instance (lab-tested).

## 4. The files cloud-init writes, and why each test came out this way

**Order of settings, strongest first** (verified, [helpers.py, lines 204-258][helpers], [configuration-priority.rst][prio]): user-data, vendor-data, data source settings, kernel command line, `/run/cloud-init/cloud.cfg`, `/etc/cloud/cloud.cfg.d/*.cfg` (the last file name wins), `/etc/cloud/cloud.cfg`, built-in defaults. So nothing in `/etc/cloud` can beat a key that the provider sends. It can only refuse the provider's data as a whole (`allow_userdata: false`, `vendor_data: {enabled: false}`).

| File | Written by | Rule | Explains |
| --- | --- | --- | --- |
| `/etc/ssh/sshd_config.d/50-cloud-init.conf` (0600) | `set_passwords`, per instance | `ssh_pwauth: true` writes `yes`, `false` writes `no`, unset writes nothing and creates no file. If `sshd_config` has no `Include` line for the directory, `sshd_config` itself is changed ([cc_set_passwords.py][setpw], [ssh_util.py, lines 548-570][sshutil]) | The `yes` came back because user-data beat `99-local.cfg` |
| root's password | `set_passwords`, per instance | `chpasswd` replaces the whole password field, so the `!` of a lock is gone. `expire` is true by default: the user must change it at the first login | No local key stops this except ignoring user-data and vendor-data |
| Users and `/etc/sudoers.d/90-cloud-init-users` (0440) | `users_groups`, per instance | No `users` list: the default user is created. `users: []`: nobody. A list without `default`: only the listed users. The sudo rules of **every** cloud-init user go into this one file ([distros/`__init__`.py, lines 847-1000 and 1252][distro]) | `users: []` kept `ubuntu` away |
| Host keys `/etc/ssh/ssh_host_*` | `ssh`, per instance | `ssh_deletekeys` is true by default: delete and make new ones. With `ssh_keys` only the given keys are written ([cc_ssh.py, lines 100-200][ccssh]) | `ssh_deletekeys: false` kept them |
| `/root/.ssh/authorized_keys` | `ssh`, per instance | Metadata keys go to the default user and to root. With `disable_root: true` (default) root's entry starts with a forced command that only prints a message | It is rewritten even with the strict list |
| `/etc/hostname` | `set_hostname` per instance, `update_hostname` every boot | `preserve_hostname: true` stops both. Without it, `update_hostname` skips a name that differs from the one cloud-init wrote last | A plain reboot kept `web1`; a new ID reset it |
| `/etc/hosts` | `update_etc_hosts`, every boot | Only if `manage_etc_hosts` is set. Rendered from `/etc/cloud/templates/hosts.debian.tmpl` | Vendor-data beat the local `false` |
| `/etc/netplan/50-cloud-init.yaml` (0600) | local stage | On a new instance, or on every boot (section 2.3). `network: {config: disabled}` in `/etc/cloud` stops it | Kept with that key, otherwise rewritten |
| `/etc/apt/sources.list.d/ubuntu.sources` | `apt_configure`, per instance | Rewritten from a template unless `apt: {preserve_sources_list: true}`. Upstream's default config for Debian has that key, Ubuntu's does not | Marker comment lost without the key |
| Locale, time zone | `locale`, `timezone`, per instance | Only changed if the config names a value | A changed locale and time zone survived a new ID (lab-tested) |
| Swap, `/etc/fstab` | `mounts`, per instance | Swap only with a `swap` block | A line added to `/etc/fstab` survived a new ID (lab-tested). Creating swap was not tested |

**Pitfall.** Broken YAML in `99-local.cfg` makes cloud-init ignore the **whole file**. The boot goes on, the host keys were replaced, and only `cloud-init status` shows it (exit 2, "Failed loading yaml blob"; lab-tested).

## 5. How to make the setup survive

**Takeaway.** Wait for the first boot, then create one file. Everything else is weaker or more work.

**Which keys would also have stopped the password and the user?** `users: []` stops the default user. No single key stops the root password, because the provider's `chpasswd` wins. Only refusing all provider data does (strict list, 5.4).

### 5.1 The step

```sh
# 1. Wait until the first boot has finished. Do nothing before this.
timeout 600 cloud-init status --wait --long; echo "exit $?"
#    0 or 2: go on.  1: show the errors, then go on.
#    124: stop here, do not do step 3.  127: no cloud-init, skip all steps.

# 2. Second layer (item 3.1). Used only if somebody deletes the file from step 3.
cat > /etc/cloud/cloud.cfg.d/99-local.cfg <<'EOF'
#cloud-config
ssh_pwauth: false
preserve_hostname: true
manage_etc_hosts: false
ssh_deletekeys: false
EOF
cloud-init schema -c /etc/cloud/cloud.cfg.d/99-local.cfg   # "Valid schema ..."

# 3. Switch cloud-init off, from the next boot on (item 5.13).
printf '%s\n' \
  'cloud-init has done its work and is switched off on purpose.' \
  'Delete this file to switch it on again at the next boot.' \
  > /etc/cloud/cloud-init.disabled
```

- **Why this file works everywhere.** All cloud-init units (6 on 24.04, 7 on 26.04, with the hotplug units) have `ConditionPathExists=!/etc/cloud/cloud-init.disabled` (verified, both images). The generator checks it as well. With the file in place, the real generator of each release wrote `/run/cloud-init/disabled` and made no link for `cloud-init.target`, and the release's own `systemd-analyze condition` answered "Conditions failed". Without the file it was the other way round (lab-tested). The content does not matter. An upgrade of the package does not remove the file and does not start cloud-init (verified: package scripts, `dh_installsystemd --no-restart-on-upgrade --no-start` in `debian/rules`). It also holds across the upgrade from 24.04 to 26.04, where the unit names change (inference: both releases check the same file).
- **It is a standard way.** It is the first method in [cloud-init's own guide][disable]. Ubuntu's server installer writes the same file after its first boot ([subiquity.py, lines 117-127][subiquity]).
- **Why early.** After the first boot cloud-init has nothing left to do. The network file is already proven: you are connected through it. The setup's own reboots are then covered too, and the first of them shows that the server starts without cloud-init.
- **600 seconds** is my value (own knowledge). A provider that runs a full upgrade at first boot may need more.
- **Order.** Create the file only after the wait. Units that have not started yet would be skipped, so the provider's packages and scripts would be missing (inference from the unit condition).
- **Check now:** `test -e /etc/cloud/cloud-init.disabled && echo off` prints `off`.
- **Check after the next reboot:** `cloud-init status` prints `status: disabled`, exit 0. `cloud-init status --long` adds `boot_status_code: disabled-by-marker-file` (lab-tested).
- **Real boot:** topic 22 did it on a running 24.04 machine with a new instance ID. Root stayed locked, no default user, network and SSH came up, no failed unit (topic 22 notes, 9f). A full boot on 26.04 needs a live test.
- **Undo:** `rm /etc/cloud/cloud-init.disabled`, then reboot. With the same ID nothing was redone, even after the clean-up of section 8. With a new ID the instance modules ran again, limited by `99-local.cfg` (lab-tested).
- **Lockout risk:** low. SSH does not depend on cloud-init after the first boot. The risk is a later change by the provider that only cloud-init would apply, such as a new IP address.

### 5.2 All ways compared

| Way | New ID | Boot without metadata | Verdict |
| --- | --- | --- | --- |
| **Marker file** | holds everything | cloud-init does not start | **Use this** |
| `cloud-init=disabled` on the kernel command line | same effect (verified, not tested) | same | No advantage. A mistake in the GRUB files can stop the boot |
| Strict list in `cloud.cfg.d` (5.4) | holds, except root's `authorized_keys` | holds | Only if cloud-init must keep running |
| `manual_cache_clean: true` | holds on a simple data source; **not** where metadata is refreshed at every boot; **not** if the Python version changed (24.04 to 26.04) | holds | Do not rely on it. It becomes reliable on refreshing data sources only together with `network: {config: disabled}` |
| Short module lists | host name is reset | not tested | No. Vendor-data with its own lists wins (inference) |
| `datasource_list: [ None ]` | **is itself a new instance**: new host keys, default user back, DHCP network file | same | Never on a running server |
| Masking the units | not tested | not tested | No. The names differ: 26.04 has no `cloud-init.service`; one process, `cloud-init-main`, does the work. A release upgrade would bring unmasked units. `cloud-init status --wait` hangs when no unit runs (lab-tested) |
| Purging the package | nothing can run | same | No gain over the file. Hard to undo. Leaves user-data, `50-cloud-init.conf`, `90-cloud-init-users` and the network file (lab-tested) |

`cloud-init clean` is the opposite of all of these. It removes the saved state, so the next boot is a first boot. The documentation says it "must never be done on a production system" ([rerun_cloud_init.rst][rerun]). On servers installed from Ubuntu's ISO it also deletes the marker file **and the network file** ([subiquity.py, lines 415-436][subiquity], verified). After that the server can come up without network.

### 5.3 What stops working, per provider

| Provider | Root password reset | Needs cloud-init? | Other features that stop |
| --- | --- | --- | --- |
| Hetzner | "Only works for Linux systems that are running the qemu guest agent" ([hcloud client, line 301][hcloud]); or in the [rescue system][hetzner-reset] | no | New private networks and changed addresses are not set up by themselves (inference, 24.04 and 26.04) |
| Akamai (Linode) | server off, new password set on the chosen disk ([docs][akamai-reset]) | no | not checked |
| OVHcloud VPS | rescue system, `chroot`, `passwd` ([docs][ovh-reset], updated 2026-11-24) | no | not checked |
| Vultr | rescue ISO or single-user mode ([docs][vultr-reset]) | no | not checked |
| DigitalOcean | button in the panel, temporary password by e-mail ([docs][do-reset], "last verified 17 Nov 2026") | **not documented** | not checked |
| Proxmox-style panels | password, keys, name and IP go through a cloud-init drive ([Cloudinit.pm][pve]) | **yes** | All of these |
| SolusVM 2 | has a button ([docs][solus-reset]) | not documented | not checked |
| All | | | Automatic disk growth after a plan change |

- Disk growth is done by the modules `growpart` and `resizefs` only. Neither image has another mechanism (verified). By hand: `growpart /dev/vda 1 && resize2fs /dev/vda1`. The tools are installed; the device names vary, so look at `lsblk` first (command: own knowledge).
- **For a throwaway VPN box** none of this matters much. If the plan or the address changes, a new server is the simpler way.
- **Snapshots.** A new server made from a snapshot with the marker file is an exact copy: same host keys, same host name, same network file. The fallback network file in my tests was tied to the MAC address of the card, so such a copy may come up without network (inference; needs a live test).

### 5.4 If cloud-init must keep running

Use this list instead of the marker file. It covers a new instance ID and a boot without metadata (lab-tested). It is longer, and it still lets the saved vendor-data rewrite `/etc/hosts` on each boot.

```yaml
#cloud-config
ssh_pwauth: false
ssh_deletekeys: false
disable_root: true
users: []
preserve_hostname: true
manage_etc_hosts: false
apt: {preserve_sources_list: true}
network: {config: disabled}
allow_userdata: false
vendor_data: {enabled: false}
vendor_data2: {enabled: false}
```

`cloud-init schema -c` rejects this file: `network`, `allow_userdata` and `vendor_data2` are not user-data keys. They still work in `cloud.cfg.d` (lab-tested).

## 6. Security reading

**Takeaway.** The hosting panel is a recovery path. It is as strong as the login to the hosting account. Switching cloud-init off does not lock the provider out, but it removes several ways for the setup to be undone by accident.

- **Who has this power:** the account owner, anyone who takes over the account or an API token with write access, and the provider's staff. All of them can also boot a rescue system, open the console or read the disk (own knowledge). So the reset through cloud-init gives them nothing new.
- **What a stranger gains from reading the public setup code:** nothing from the marker file. It is the same on every server and reveals no secret. Without it, the reader knows that one odd boot brings back a user with passwordless sudo. To cause that boot, an attacker would still need access at the provider or on its local network (inference).
- **How bad is the undo if it happens?** With `00-hardening.conf` in place, SSH stays limited to keys and to the admin user (topic 22 and 23 notes). What returns is a root password that works on the console and a second account with full sudo rights. This is untidy, not an open door. A changed host key is the most visible effect: the tool's next connection fails.
- **Forged metadata.** Some platforms ask 169.254.169.254 over plain HTTP at each boot. Whoever can answer in the provider's place during a boot can give root commands (inference; upstream describes the same for local data sources in [first_boot.rst][firstboot]). CVE-2024-6174 was a bug of this kind on non-x86 servers (section 11). A cloud-init that is switched off does not ask.
- **Weak moment.** Between the first boot and the end of the SSH setup, the provider's password may work over SSH. How long that lasts depends on how fast the admin starts. Only user-data at creation closes it (section 10).
- **Things that rot.** cloud-init runs as root and reads outside data on every boot. When it is off, an old version does no harm. That fits a server that nobody looks after.

**What the tool should say at the end** (suggestion):

> Your hosting account is a master key to this server. Its rescue system and console are your way back in if you lose your SSH key. They are also the way in for anyone who gets into that account. Turn on two-factor login there. cloud-init is switched off, so the panel can no longer change users, passwords or the network from inside the server. To switch it on again, delete `/etc/cloud/cloud-init.disabled` and reboot.

## 7. Automation: wait, status, exit codes

**Takeaway.** One bounded wait before the first apt command. Read the exit code and the JSON, not the text.

| Exit code of `cloud-init status` | Meaning | What to do |
| --- | --- | --- |
| 0 | done, or disabled. Without `--wait` also "running" or "not started" | go on |
| 1 | a module failed or cloud-init crashed | show `errors`, go on if login and network work. A failed module is not tried again on the next boot (verified, [helpers.py, lines 64-71 and 141-160][helpers]) |
| 2 | done with warnings ("degraded done"), since version 23.4 | go on, show `recoverable_errors` |
| 124 | our `timeout` ran out | stop, look at `cloud-init status --long` and `systemctl status cloud-final` |
| 127 | no such command: cloud-init is not installed | skip all cloud-init steps |

Sources: [status.py, lines 246-256][status], [return_codes.rst][rc] (verified); 0, 1, 2 and 124 lab-tested. Debian 12 (22.4.2) returns only 0 and 1 (verified in that version's `status.py`).

- **`--wait` has no limit of its own.** When cloud-init is enabled but its units never run, it waits forever (lab-tested: `timeout 6` had to end it, exit 124).
- **`--wait` returns too early if the marker file already exists.** It then says "disabled", exit 0, even while cloud-init is still working (lab-tested). This happens in the first boot after an Ubuntu ISO install, because the installer lets cloud-init create the marker during that boot. On a second run of the tool the marker is ours, so nothing is lost. To be sure, let apt wait for its lock as well.
- **Machine-readable:** `cloud-init status --format json`. Fields: `status`, `extended_status`, `boot_status_code`, `datasource`, `detail`, `errors`, `recoverable_errors`, and one block per stage (lab-tested, 26.2). Debian 12 has no `extended_status` and no `recoverable_errors` (verified).
- **`/run/cloud-init/result.json`** exists only after the last stage: `{"v1": {"datasource": "...", "errors": []}}`. It is a link into `/var/lib/cloud/data/`. After a reboot with cloud-init off it is gone, because `/run` is empty at boot.
- **Which platform:** `cloud-id`, or `cloud-init query v1.cloud_id`, `cloud-init query v1.instance_id`. They work without root. They need `/run/cloud-init/instance-data.json`, so ask **before** the reboot that follows step 5.1. After it `cloud-id` prints `disabled`, exit 2, and the queries fail (lab-tested).
- **Logs:** `/var/log/cloud-init.log` (what it did) and `/var/log/cloud-init-output.log` (output of commands).
- **What the provider asked for**, as root, before switching off:

  ```sh
  cloud-init query vendordata | head -40
  cloud-init query userdata | head -40
  ```

  Red flags: `chpasswd`, `ssh_pwauth: true`, `disable_root: false`, `runcmd`, `package_upgrade: true` (a long first boot), `manage_etc_hosts: true`. Do not store this output in a report: it can contain a password.

## 8. What the provider injected, and who can read it

**Takeaway.** The provider's first password or its hash stays on the disk, readable by root only. Changing the password makes it worthless. The network copy at the metadata address matters more.

| Place | Mode | Content |
| --- | --- | --- |
| `/var/lib/cloud/instance/user-data.txt`, `.i`, `vendor-data*`, `cloud-config.txt`, `vendor-cloud-config.txt` | 0600 root | the original and the processed data |
| `/var/lib/cloud/instance/obj.pkl` | 0400 root | saved state, with all of the above |
| `/var/lib/cloud/seed/` | as delivered | only for local data sources |
| `/run/cloud-init/combined-cloud-config.json`, `instance-data-sensitive.json` | 0600 root | merged settings; gone after a reboot |
| `/run/cloud-init/instance-data.json` | 0644 | metadata with secrets removed; before the fix for CVE-2026-122155 not all of them |
| `/var/log/cloud-init.log` | 0640, group `adm` | no secret found in 26.2; Debian 12 can log password hashes (CVE-2023-1786) |
| `http://169.254.169.254/...` at providers with a metadata service | every local process | user-data, often vendor-data (own knowledge) |

Modes and contents: lab-tested. An unprivileged user got "permission denied" for `user-data.txt` and "redacted" from `cloud-init query userdata`.

**What providers really send.** Vultr's sample in cloud-init's tests: `package_upgrade: true`, `disable_root: 0`, `ssh_pwauth: 1`, and root's password hash with `expire: false` ([test_vultr.py, lines 21-30][vultr-test]). DigitalOcean's sample: `disable_root: false` and `manage_etc_hosts: true` ([client_test.go][do-md], possibly old). Proxmox: `manage_etc_hosts: true`, a password with `expire: False`, `package_upgrade: true` by default ([Cloudinit.pm, lines 153-186][pve]).

**The metadata address and the proxy.** A user of the proxy can ask the proxy to open `http://169.254.169.254/`. The request then comes from the server itself. Block private and link-local addresses in Xray's routing (topic 8). This stays necessary after 5.13, because the address answers with or without cloud-init (inference).

**Clean-up, optional.** Only after the marker file exists:

```sh
rm -f /var/lib/cloud/instances/*/user-data.txt* \
      /var/lib/cloud/instances/*/vendor-data*.txt* \
      /var/lib/cloud/instances/*/*cloud-config.txt \
      /var/lib/cloud/instances/*/obj.pkl \
      /var/lib/cloud/instances/*/scripts/*
rm -rf /var/lib/cloud/seed
```

- Check: `ls /var/lib/cloud/instances/*/` shows no `user-data.txt` and no `obj.pkl`. Do not search for the password itself: it would then appear in a command line.
- Result: the password was found nowhere any more, `cloud-init status` still worked, and switching cloud-init on again with the same ID changed nothing (lab-tested).
- Undo: with cloud-init on, the next boot fetches the data again. Exception: data that lay in `/var/lib/cloud/seed` itself is gone for good. Leave that directory alone if you want to keep the way back.
- Verdict: **optional**. It protects only against someone who already is root, or who gets a disk copy, and the password is no longer valid by then.

## 9. Images without cloud-init, and how to detect them

```sh
if ! command -v cloud-init >/dev/null 2>&1; then
  echo "cloud-init: not installed"
else
  cloud-init status --format json    # look at "boot_status_code" and "status"
fi
```

| Result | Typical case | What to do |
| --- | --- | --- |
| not installed | Debian from the ISO; Debian's `nocloud` image; templates with the panel's own scripts (own knowledge) | skip 3.1, 3.10 and 5.13 |
| `disabled-by-marker-file` | Ubuntu Server installed from the ISO; an earlier run of the tool | nothing to switch off |
| `disabled-by-generator` | installed, but no data source was found | still create the marker: a data source could appear later |
| `enabled-by-generator`, status `done` | normal cloud image | section 5.1 |

- Debian: `generic` "should run in any environment using cloud-init", `genericcloud` is the same with fewer drivers, `nocloud` "does not run cloud-init and boots directly to a root prompt" (verified, [Debian cloud image page, mirror][deb-images]).
- **Host keys.** cloud-init is what gives each copy of an image its own host keys. Without it, two customers can have the same host key if the provider's template already contained one. Making new ones during the setup (3.14) solves this without a check (own knowledge).

## 10. cloud-init as a way to do the setup

**Takeaway.** Good for a small "step 0", bad as a replacement for SSH. The gain is real: no password over SSH, ever, and a host key that is known in advance.

### 10.1 Checklist items and modules

| Item | Module | Works? |
| --- | --- | --- |
| Admin user, key, sudo rule | `users` | yes (lab-tested) |
| No root and no password over SSH | `disable_root`, `ssh_pwauth`, or a drop-in through `write_files` | yes (lab-tested with `sshd -T`) |
| Own host key | `ssh_keys` | yes (lab-tested) |
| sshd drop-in, unattended-upgrades, sysctl, journald, nftables files | `write_files` | files: yes (lab-tested for two of them). Services need a restart in `runcmd` |
| Host name, time zone, locale | `hostname`, `timezone`, `locale` | yes (lab-tested) |
| Upgrade, packages, reboot if needed | `package_update`, `package_upgrade`, `packages`, `package_reboot_if_required` | not tested. A package that cannot be installed gives exit 1 |
| Swap file | `swap: {filename: ..., size: ...}` | read in the source, not tested |
| Firewall with automatic rollback | – | no: nobody is connected, so nobody can confirm |
| Test the new login before the old one is closed | – | no |
| Xray with its secrets | `runcmd` | possible, but the secrets would be readable at the metadata address |
| Switch cloud-init off | `runcmd: [touch, /etc/cloud/cloud-init.disabled]` | yes, from the next boot on (lab-tested) |

### 10.2 cloud-init or SSH?

| | User-data | SSH after the first boot |
| --- | --- | --- |
| When | before the server exists | any server with an IP address and a password |
| Time with password login open | none | from the first boot to the end of the SSH step |
| Host key | can be known in advance | must be compared by hand |
| Errors | a failing line in the middle of `runcmd` is **not reported at all**; only the last line counts (lab-tested) | every command returns an exit code |
| A mistake in the file | broken YAML or a missing first line: the **whole file** is ignored, only the default user exists (lab-tested) | one step fails, the others stay |
| Secrets | readable for local programs and the provider | stay on the laptop and the server |
| Size | 32 KiB at Hetzner, 64 KiB at DigitalOcean, 65535 bytes in OpenStack ([nova][nova]) | no limit |
| Provider support | varies (topic 12) | all |
| Second run, repair, audit | no | yes |

**Verdict for Jerry.** SSH stays the main way, because the user already has an IP address and a password. A generated user-data file is a useful extra for people who have not created the server yet.

### 10.3 The small file (lab-tested on both releases)

```yaml
#cloud-config
users:
  - name: <admin>
    shell: /bin/bash
    lock_passwd: true
    sudo: "ALL=(ALL) NOPASSWD:ALL"
    ssh_authorized_keys:
      - <content of the public key file, one line>
disable_root: true
ssh_pwauth: false
```

- The test also had vendor-data that wanted `disable_root: 0`, `ssh_pwauth: 1` and a root password. Result: `PasswordAuthentication no`; no default user; schema valid; exit 0.
- **Login tests** with the real sshd of each image, over the loopback interface of the box: the admin got in with its key and `sudo -n` worked. Root with the same key got only `Please login as the user "NONE" rather than the user "root".` and exit 142 ("NONE" because there is no default user). A password was not even offered: `Permission denied (publickey).`
- Root's password from the vendor-data was still set. It works on the console only.
- On 24.04 `sudo` printed `unable to resolve host` until `/etc/hosts` has the `127.0.1.1` line (item 5.8). 26.04 (sudo-rs) did not.
- **No password for the admin in this file.** Even a hash would be readable at the metadata address. Set the console password later over SSH. The [hardening page][harden] also says not to put plain-text passwords into user-data.
- After the first login the normal setup follows: wait, then 5.13. The admin's sudo rule is in `90-cloud-init-users`. **Do not delete that file** in item 3.18, or write the admin's own rule first.
- Check: `sudo -n true && echo ok` prints `ok`; `sshd -T | grep -i passwordauthentication` prints `passwordauthentication no`.
- Test the generated file in the project's own tests with `cloud-init schema -c <file>` in an Ubuntu container. A user cannot repair it after the server has started.

### 10.4 A known host key through `ssh_keys` (question from topic 14)

Add this to the file. The tool makes the key pair on the laptop with `ssh-keygen -t ed25519`:

```yaml
ssh_keys:
  ed25519_private: |
    -----BEGIN OPENSSH PRIVATE KEY-----
    <lines of the one-time private key>
    -----END OPENSSH PRIVATE KEY-----
  ed25519_public: ssh-ed25519 <public part>
```

- **Works** (lab-tested, both releases): exactly this key exists afterwards, and no other. The first SSH connection passed with `StrictHostKeyChecking=yes` and the key pinned before the server existed. The whole file was 824 bytes.
- **The private key is not secret for long.** It passes through the provider and stays readable at the metadata address and in `/var/lib/cloud`. So use it only for the first connection. Then:

  ```sh
  rm -f /etc/ssh/ssh_host_*
  ssh-keygen -q -t ed25519 -N '' -C '' -f /etc/ssh/ssh_host_ed25519_key
  sshd -t && systemctl restart ssh
  ```

  Read the new public key over the same trusted connection and store it in `known_hosts`. Then the old pin failed and the new pin worked. A plain reboot with cloud-init still on kept the new key (both lab-tested; the box used a reload signal in place of `systemctl restart ssh`, which needs a live test).
- **Worth it?** It replaces the comparison with the console by something automatic. For most people comparing one line on the console is less work than creating the server again.

### 10.5 Why the user `admin` fails

- Both images already have a group `admin`. `useradd` wants to create a group with the same name and stops with exit 9. The users module stops at the first error, so later users are missing too (lab-tested). The status is `error`, exit 1.
- `ssh_pwauth: false` was still applied. If the file has no other user, nobody can log in over SSH.
- With `primary_group: admin` it works. A different name is better: Ubuntu's sudoers file gives the group `admin` full rights.

## 11. CVEs since 2023

| CVE | What | Ubuntu 24.04 / 26.04 | Debian 12 / 13 | Matters here? |
| --- | --- | --- | --- | --- |
| CVE-2026-122155 (2026-12-10, USN-9759-1) | OpenStack config drive: local users can read the admin password in `/run/cloud-init/instance-data.json` | fixed in `26.2-0ubuntu1~24.04.3` / `~26.04.3` | both listed as vulnerable, no DSA | Little: single-user box, and the password is changed early |
| CVE-2024-6174 (2025-06-26, CVSS 8.8) | non-x86 servers ask a fixed local address for root's configuration | fixed in `25.1.4-0ubuntu0~24.04.1` | listed as resolved | ARM servers with an old image |
| CVE-2024-11584 (2025-06-26, CVSS 5.9) | any local user can trigger the network hook | fixed, same version | listed as resolved | no |
| CVE-2023-1786 (2023-04-26) | password hashes in the log | not affected (newer version) | Debian 12 listed as vulnerable, no DSA | Little: hash of a password that is changed |
| CVE-2023-5536 (2023-12-11) | default user in the group `lxd` can become root | listed as "cloud-init 24.04+ not affected"; the default user is still in `lxd` on both images (lab-tested) | not checked | no: the default user has passwordless sudo anyway |

- Sources: [Ubuntu CVE data][ubuntu-cve], [Debian security tracker][deb-tracker] (stored copy of 2026-12-22).
- **A sign on the server:** when Ubuntu's package upgrade finds an exposed secret, it creates `/etc/update-motd.d/93-cve-cloud-init` (verified, both package scripts). If the file exists, change the password that the provider set, then delete the file. The script looks for the names `admin_pass`, `password`, `vendor_data`, `startup-script` and others, so OpenStack is not the only case.
- **Verdict.** Unattended-upgrades brings the fixes on Ubuntu. 5.13 removes the subject: after the next reboot cloud-init no longer creates `instance-data.json`.

## 12. Read-only checks and undo, in one table

| Item | Check | "Done" looks like | Undo |
| --- | --- | --- | --- |
| Wait | `timeout 600 cloud-init status --wait` | `status: done`, exit 0 or 2 | – |
| 5.13 | `cloud-init status --long` | `status: disabled`, `disabled-by-marker-file` | delete the file, reboot |
| 3.1 | `cloud-init schema -c /etc/cloud/cloud.cfg.d/99-local.cfg` | `Valid schema`, exit 0 | delete the file |
| 3.10 | `sshd -T \| grep -i '^passwordauthentication'` | `passwordauthentication no` | not needed |
| 3.17 | `passwd -S root` | second field `L` | `passwd root` |
| 3.18 | `getent passwd ubuntu debian; ls /etc/sudoers.d/` | no user; no `90-cloud-init-users` (unless cloud-init made the admin) | create the user again |
| 5.8 | `hostname; getent hosts "$(hostname)"` | the chosen name, `127.0.1.1` | `hostnamectl set-hostname <old>` |
| Clean-up | `ls /var/lib/cloud/instances/*/` | no `user-data.txt`, no `obj.pkl` | not needed |
| Drift check | the checks for 5.13, 3.17 and 3.18 | unchanged | run the step again |

**Order.** Wait, read what the provider sent, `99-local.cfg`, marker file, then all other steps: password, admin user, SSH, upgrade, reboot, firewall. The optional clean-up comes last.

## For other topics

- **Topic 3 (updates):** `package_upgrade: true` is in Vultr's sample and is Proxmox's default. There the first boot runs a full upgrade and holds the apt lock. `apt-daily` may start right after cloud-init.
- **Topic 7 (network):** on Hetzner with cloud-init 26.2 the netplan file is written at every boot while cloud-init is on. Without metadata the fallback is DHCP on the first card, tied to its MAC address.
- **Topic 8 (Xray):** block 169.254.0.0/16 for proxy users. The user-data stays readable there.
- **Topic 12 (providers):** size limits in 10.2, vendor-data samples in section 8, local ID check per provider in 2.2, password reset per provider in 5.3.
- **Topic 14 (SSH client):** `ssh_keys` works in the lab, including a first connection with strict host key checking (10.4). Use the key once, then replace it.
- **Topic 19 (Debian):** two CVEs are open in Debian 12 and one in Debian 13. Status exit code 2 does not exist in Debian 12. Behaviour of the Debian packages was read upstream only.
- **Topic 21 (images):** some absolute links in the unpacked file systems are small regular files (466 on 24.04, 491 on 26.04). Tests that run programs from there need a repair in a private copy.
- **Topic 24 (attack surface):** 5.13 at the start removes the row "a new cloud-init run" from the list of weak moments.

## Not done

- No real boot with systemd for the settings in section 3, except the marker file on 24.04 (topic 22). No real provider data source. The order "marker file first, then the setup, then the reboot" needs a live test, and so does the marker file on 26.04.
- DigitalOcean's and SolusVM's way of resetting the password: not documented on the pages I found.
- Oracle, EC2, GCE, Scaleway: no check of what their panels do with cloud-init off.
- Whether Vultr's local ID check matches on a real server.
- Disk growth, swap, package upgrade and reboot through user-data: source read only.
- The Debian packages themselves, and Debian images in a running state.
- Restoring a snapshot on another server with the marker file present.
- Whether any provider needs cloud-init on later boots for its own scripts.

[stages]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/stages.py
[main]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/cmd/main.py
[helpers]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/helpers.py
[status]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/cmd/status.py
[setpw]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/config/cc_set_passwords.py
[sshutil]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/ssh_util.py
[ccssh]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/config/cc_ssh.py
[distro]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/distros/__init__.py
[config-dir]: https://github.com/canonical/cloud-init/tree/26.2/cloudinit/config
[sources-dir]: https://github.com/canonical/cloud-init/tree/26.2/cloudinit/sources
[ec2]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/sources/DataSourceEc2.py
[hetzner-ds]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/sources/DataSourceHetzner.py
[vultr-test]: https://github.com/canonical/cloud-init/blob/26.2/tests/unittests/sources/test_vultr.py
[firstboot]: https://github.com/canonical/cloud-init/blob/26.2/doc/rtd/explanation/first_boot.rst
[prio]: https://github.com/canonical/cloud-init/blob/26.2/doc/rtd/explanation/configuration-priority.rst
[harden]: https://github.com/canonical/cloud-init/blob/26.2/doc/rtd/explanation/hardening.rst
[rc]: https://github.com/canonical/cloud-init/blob/26.2/doc/rtd/explanation/return_codes.rst
[disable]: https://github.com/canonical/cloud-init/blob/26.2/doc/rtd/howto/disable_cloud_init.rst
[rerun]: https://github.com/canonical/cloud-init/blob/26.2/doc/rtd/howto/rerun_cloud_init.rst
[subiquity]: https://github.com/canonical/subiquity/blob/main/subiquity/models/subiquity.py
[hcloud]: https://github.com/hetznercloud/hcloud-python/blob/main/hcloud/servers/client.py
[hetzner-reset]: https://docs.hetzner.com/cloud/servers/how-to-rescue/reset-password
[akamai-reset]: https://techdocs.akamai.com/cloud-computing/docs/reset-the-root-password-on-a-compute-instance
[ovh-reset]: https://docs.ovhcloud.com/en/guides/bare-metal-cloud/dedicated-servers/replacing-user-password.md
[vultr-reset]: https://docs.vultr.com/support/products/compute/how-do-i-reset-my-vultr-compute-instance-root-password
[do-reset]: https://docs.digitalocean.com/products/droplets/resources/reset-root-password/
[do-api]: https://github.com/digitalocean/openapi
[do-md]: https://github.com/digitalocean/go-metadata/blob/master/client_test.go
[solus-reset]: https://support.solusvm.com/hc/en-us/articles/22518562559767-How-to-reset-SolusVM-2-VM-root-password
[pve]: https://github.com/proxmox/qemu-server/blob/master/src/PVE/QemuServer/Cloudinit.pm
[nova]: https://github.com/openstack/nova/blob/master/api-ref/source/parameters.yaml
[ubuntu-cve]: https://ubuntu.com/security/cves.json?package=cloud-init
[deb-tracker]: https://security-tracker.debian.org/tracker/source-package/cloud-init
[deb-images]: https://ftp.gwdg.de/pub/debian/debian-cloud-image/cloud/HEADER.html
