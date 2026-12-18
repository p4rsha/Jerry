# Area 3: Patching and vulnerability awareness

Research date: 2026-12-18. Targets: Ubuntu Server 24.04 LTS and 26.04 LTS, Debian 13 "trixie" (current stable, point release 13.8 on 2026-11-21) and Debian 12 "bookworm" (now in LTS). Small KVM VPS, one admin, automated later by "Jerry" over `ssh <alias> "<command>"`.

## Summary

A small VPS gets hacked through bad hygiene in three main ways: security updates are not installed, they are installed but never take effect (old library still in memory, old kernel still running), or the software that is actually exposed (here: Xray) is not managed by apt at all. The fix is a short chain that runs by itself: unattended-upgrades installs security updates every day, needrestart restarts affected services, an automatic reboot at a fixed night-time hour loads new kernels, and a small script reports to the admin when any link in that chain breaks. Ubuntu does most of this out of the box (unattended-upgrades and needrestart with automatic restarts are on by default since 24.04). Debian minimal installs do not: you install and enable them yourself. Reports from 2025 and 2026 do show that AI tools find many more bugs. CVE counts were 48,174 in 2025, and FIRST expects about 66,000 in 2026. The gap from disclosure to exploitation is often days or less. In practice this means more updates and more reboots, so "daily, automatic, and verified" is now the baseline, not a nice extra. It does not mean every CVE is an emergency. What stays human: choosing the update policy once, reading the weekly report, the major release upgrade every two to four years, and updates for software apt does not manage.

## Item list

1. Check virtualization type and kernel packages before relying on kernel updates
2. Make sure APT sources include the security archive
3. First full upgrade and reboot after purchase
4. Install and enable unattended-upgrades (`20auto-upgrades`)
5. Choose the update origins (security only vs. all stable updates) in a local override file
6. Stop modified config files from silently blocking updates (`Dpkg::Options`)
7. Automatic cleanup of old kernels and dependencies
8. Automatic reboot policy (`Automatic-Reboot`, `Automatic-Reboot-Time`)
9. Set the apt timers (`apt-daily.timer`, `apt-daily-upgrade.timer`) to a known schedule
10. Restart services after library updates (needrestart)
11. Detect a pending reboot (`/var/run/reboot-required`, running vs. installed kernel)
12. Verify that automatic updates actually run (logs, stamps, dry-run)
13. Kernel live patching (Canonical Livepatch, Ubuntu only)
14. Ubuntu Pro ESM (`esm-infra`, `esm-apps`)
15. Track release end-of-life dates
16. Major release upgrade or rebuild (human)
17. Vulnerability feeds on Ubuntu: USN, `pro security-status`, `pro cves`, `pro fix`
18. Vulnerability feeds on Debian: DSA/DLA, `debsecan`, `check-support-status`
19. Xray binary and geodata: updates outside apt
20. Inventory of all other non-apt software (curl installers, static binaries, snaps, pip)
21. A notification channel to the admin (email via msmtp, or ntfy/Telegram webhook)
22. unattended-upgrades mail reports
23. Daily/weekly patch health report script
24. "Patch now" command for urgent advisories
25. What stays a human job, and how often

---

## 0. Background: what AI-assisted vulnerability discovery changed (2025-2026)

The user asked about this directly, so here is what was actually reported. Numbers are from the sources given. I have not exaggerated them.

**More vulnerabilities are being found and published.**
- 48,174 CVEs were published in 2025, up about 20% on 2024. FIRST raised its 2026 forecast to about 66,000 CVEs in June 2026. It named AI tools that hunt for flaws as one reason, along with backfilled old records and general growth ([Help Net Security on FIRST, 2026-06-15](https://www.helpnetsecurity.com/2026/06/15/first-2026-cve-forecast/); [CSA Labs research note, 2026-06-17](https://labs.cloudsecurityalliance.org/research/ai-accelerated-vuln-discovery-systemic-patch-debt-v1-0-csa-s/)).
- Anthropic's "Mythos Preview" report (2026-04-07) says the model found zero-days in every major operating system and browser. Examples include a 27-year-old OpenBSD TCP SACK bug and a FreeBSD NFS remote code execution flaw (CVE-2026-4747). The report also says it built Linux kernel local-root exploit chains in about half a day for under USD 1,000 of compute. At the time of writing, over 99% of its findings were still unpatched ([Anthropic](https://www.anthropic.com/research/mythos-preview)).
- Anthropic's Project Glasswing update (2026-05-22) estimates 6,202 high or critical bugs found in open-source projects. Of these, 530 had been disclosed and 75 patched. A high or critical bug took about two weeks on average to patch. Maintainers were "capacity constrained", and one vendor's release had over five times its usual number of patches ([Anthropic](https://anthropic.com/research/glasswing-initial-update)).
- Google's threat intelligence group counted 90 zero-days exploited in the wild in 2025. It expects attackers to use AI to speed up "vulnerability discovery, and exploit development" in 2026 ([Google Cloud / GTIG, 2026-03-05](https://cloud.google.com/blog/topics/threat-intelligence/2025-zero-day-review/)).

**The gap between disclosure and exploitation is short.**
- VulnCheck reported that about a third of known-exploited vulnerabilities in 1H 2025 were exploited on or before the day the CVE was published. Its 2026 report gives "nearly 30%" before disclosure. I only checked headlines and secondary summaries for these figures, not the PDFs ([CSO Online](https://www.csoonline.com/article/4031603/32-of-exploited-vulnerabilities-are-now-zero-days-or-1-days.html), [Infosecurity Magazine](https://www.infosecurity-magazine.com/news/zeroday-exploits-surge-vulncheck), [VulnCheck 2026 report](https://www.vulncheck.com/blog/state-of-exploitation-2026)).
- The CSA note cites a median of 5 days from CVE publication to the CISA KEV listing in 2025, down from 8.5 days ([CSA Labs](https://labs.cloudsecurityalliance.org/research/ai-accelerated-vuln-discovery-systemic-patch-debt-v1-0-csa-s/); secondary source).

**Counterweight (so we do not overreact).**
- Only a small share of CVEs is ever exploited. FIRST says the share that needs fast action "has held steady" even as totals rise ([Help Net Security](https://www.helpnetsecurity.com/2026/06/15/first-2026-cve-forecast/)). A secondary report cites Google research that under 1% of vulnerabilities disclosed in the first eight months of 2026 were known to be used in attacks ([pivotnews summary of CSO Online](https://pivotnews.ai/security/nearly-40-000-cves-published-in-first-half-of-2026-as-ai); secondary source, not verified).

**What this looks like in the actual packages (checked locally from Ubuntu 24.04 package changelogs, 2026-12-18):**
- `openssh` in Ubuntu 24.04 had two security uploads in 2025 (Feb: CVE-2025-26465/26466; Apr: CVE-2025-32728). In 2026 it had five (4 Mar, 27 Apr, 9 Jul, 31 Aug, 8 Oct), fixing about 30 CVEs. Most are client-side, GSSAPI or option-handling bugs, not regreSSHion-class pre-auth RCEs.
- `sudo` in Ubuntu 24.04 had one security upload in 2025 (CVE-2025-32462/32463, the chroot local root). In 2026 it had four (Mar, Sep, Oct, Dec).
- `needrestart` itself had local-root bugs (CVE-2024-48990 and others, Nov 2024) and another security fix in Nov 2026.
- Source: `/usr/share/doc/<pkg>/changelog.Debian.gz` inside `openssh-client 1:9.6p1-3ubuntu13.20`, `sudo 1.9.15p5-3ubuntu5.24.04.5` and `needrestart 3.6-7ubuntu4.6` from the noble archive.

**What it means in practice for one small VPS:**
1. Expect several security updates a week and more frequent kernel updates. Installing them by hand is no longer realistic, so daily automatic installation is the baseline.
2. An installed patch is not an applied patch. Services must restart and the kernel needs a reboot, or the old vulnerable code keeps running. This box has few users, so a nightly reboot is cheap. Make it automatic.
3. Local privilege-escalation bugs keep coming. Examples are "Copy Fail" CVE-2026-31431 (kernel local root, CISA KEV on 2026-05-01, public PoCs in Python, Go and Rust, [The Hacker News](https://thehackernews.com/2026/05/cisa-adds-actively-exploited-linux-root.html)) and the sudo chroot bug. They matter as soon as any exposed program (Xray, sshd) is compromised. A current kernel limits the damage.
4. The biggest blind spot is software that apt does not update. On this box that is Xray, the one service exposed on 443. It needs its own watcher (item 19).
5. Upstream and distro lag is real. AI-found bugs took about two weeks to patch upstream (Glasswing). The OpenSSH 10.3 fix for CVE-2026-35414 (released 2026-04-02) reached Ubuntu 24.04 on 2026-04-27. Patching alone is therefore not enough. Keep the attack surface small (areas 1 and 2) so that a bug in an unexposed component does not matter.
6. You do not need to read every advisory. Watch the few that affect what is exposed (OpenSSH, Xray, the kernel network stack) and let automation handle the rest.

Historic and recent examples of why patch speed matters:
- **regreSSHion, CVE-2024-6387** (Qualys, 2024-07-01): unauthenticated remote code execution as root in OpenSSH sshd 8.5p1 to 9.7p1 on glibc Linux, caused by a signal-handler race. Ubuntu 24.04 shipped the fix (`1:9.6p1-3ubuntu13.3`, changelog dated 2024-06-26) on disclosure day. The details are from my own knowledge of the Qualys advisory; the Ubuntu fix date was checked in the local changelog.
- **CVE-2025-26466** (Feb 2025): OpenSSH pre-auth denial of service. **CVE-2025-26465**: MitM against the client when `VerifyHostKeyDNS` is on. Both were fixed in Ubuntu 24.04 `13.8` (local changelog).
- **CVE-2025-32463** (Jun 2025): sudo `--chroot` local root. Fixed in Ubuntu 24.04 on 2025-06-25 (local changelog). It was later added to CISA KEV (own knowledge, not re-checked).
- **CVE-2025-6018/6019** (Jun 2025): PAM plus udisks/libblockdev chained local root on most distros ([Qualys](https://blog.qualys.com/vulnerabilities-threat-research/2025/06/17/qualys-tru-uncovers-chained-lpe-suse-15-pam-to-full-root-via-libblockdev-udisks), [Ubuntu blog](https://ubuntu.com/blog/udisks-libblockdev-lpe-vulnerability-fixes-available)).
- **CVE-2026-35414** (Apr 2026): OpenSSH `authorized_keys` `principals=` mishandling, which the Singapore CSA rated high severity. It needs an authenticated attacker. Fixed upstream in OpenSSH 10.3 ([CSA Singapore AL-2026-045](https://www.csa.gov.sg/alerts-and-advisories/alerts/al-2026-045/)) and in Ubuntu 24.04 `13.16` on 2026-04-27 (local changelog).
- **CVE-2026-31431 "Copy Fail"** (May 2026): Linux kernel crypto (AF_ALG/algif_aead) logic bug giving local root on distributions shipped since 2017. Added to CISA KEV on 2026-05-01. Fixed in kernels 6.18.22, 6.19.12 and 7.0 ([The Hacker News](https://thehackernews.com/2026/05/cisa-adds-actively-exploited-linux-root.html)). Further 2026 kernel flaws were added to KEV in September 2026 ([The Hacker News, Sept 2026](https://thehackernews.com/2026/09/cisa-flags-three-linux-kernel.html)); I only saw the headline, not the details.

---

## 1. Check virtualization type and kernel packages

**What and why.** Kernel patches and reboots only help if the VPS runs its own kernel. On KVM it does. On container VPS types (OpenVZ, LXC) the host's kernel is used, so patching it is the provider's job. A kernel *metapackage* must be installed too, or apt never pulls in new kernel versions.

**How.**
```sh
systemd-detect-virt            # "kvm" = own kernel; "lxc"/"openvz" = provider's kernel
uname -r                       # running kernel
# Ubuntu: expect linux-image-virtual or linux-image-generic (or linux-generic / linux-virtual)
dpkg -l 'linux-image-*' 'linux-generic*' 'linux-virtual*' 2>/dev/null | awk '/^ii/{print $2, $3}'
# Debian: expect linux-image-amd64 or linux-image-cloud-amd64
apt-mark showhold              # held packages never update; should be empty
```
If no metapackage is installed, install one: `apt-get install linux-image-amd64` (Debian; or `linux-image-cloud-amd64` for a smaller cloud kernel) or `apt-get install linux-image-virtual` (Ubuntu). The Debian 13 release notes also tell you to make sure a `linux-image-*` metapackage is installed so kernel updates keep arriving ([Debian 13 release notes](https://www.debian.org/releases/trixie/release-notes.en.txt)).

**Kind:** one-time. **Automation:** script (Jerry runs the checks and refuses to continue if the result is not `kvm`, or warns). **Priority:** must. If the box is a container, items 8, 11 and 13 mostly do not apply, and the admin should know that.

**Debian vs Ubuntu.** The metapackage names differ (see above). Ubuntu cloud images usually use `linux-image-virtual`, which installs the `-generic` kernel flavour. Some providers ship Ubuntu's `-kvm` flavour (own knowledge). Livepatch does not list `-kvm` (item 13).

**Pitfalls.** A provider "custom kernel" option in the control panel can boot a kernel that is not in `/boot`. Then `uname -r` does not match any installed package. Check that once.

**Sources:** Debian 13 release notes (above). Command behaviour from own knowledge.

---

## 2. Make sure APT sources include the security archive

**What and why.** Security fixes come from a separate suite (`noble-security`, `resolute-security`, `trixie-security`, `bookworm-security`). Some provider images point everything at a local mirror or leave the security line out. Security updates should come straight from the official security host, because mirrors can lag.

**How.**
```sh
apt-cache policy | grep -E 'security|o=' | sort -u
# Ubuntu 24.04/26.04 use deb822 files:
cat /etc/apt/sources.list.d/ubuntu.sources
#   expect a stanza with:  URIs: http://security.ubuntu.com/ubuntu   Suites: noble-security   (or resolute-security)
# Debian 12/13:
cat /etc/apt/sources.list /etc/apt/sources.list.d/*.sources 2>/dev/null
#   expect:  URIs: http://security.debian.org/debian-security   Suites: trixie-security
#   or one-line: deb http://security.debian.org/debian-security trixie-security main contrib non-free-firmware
```
A full Debian 13 deb822 file (`/etc/apt/sources.list.d/debian.sources`) looks like this:
```
Types: deb
URIs: http://deb.debian.org/debian
Suites: trixie trixie-updates
Components: main non-free-firmware
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg

Types: deb
URIs: http://security.debian.org/debian-security
Suites: trixie-security
Components: main non-free-firmware
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg
```

**Kind:** one-time (re-check after a release upgrade). **Automation:** script (Jerry checks for a `-security` origin in `apt-cache policy` and fails loudly if missing). **Priority:** must.

**Debian vs Ubuntu.** The Debian errata page gives `deb http://security.debian.org/ trixie-security main contrib non-free non-free-firmware` ([Debian 13 errata](https://www.debian.org/releases/trixie/errata.en.html)). The release notes use the deb822 form above. Ubuntu 24.04 and later use `/etc/apt/sources.list.d/ubuntu.sources`. Ubuntu 26.04 ships APT 3.1, where `apt-key` is removed ([26.04 summary for LTS users](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/)). Third-party repos must use `Signed-By:` keyrings.

**Pitfalls.** Never add `-proposed`. On Debian, keep `proposed-updates` off. Debian LTS (bookworm today) still uses the `bookworm-security` suite (own knowledge).

---

## 3. First full upgrade and reboot after purchase

**What and why.** Provider images are often months old. The first thing to do after logging in is to bring every package to the current version and reboot into the new kernel. Until then the box runs old, possibly exploitable code while the root password is still in use.

**How** (as root, noninteractive, so it also works when Jerry runs it without a TTY):
```sh
export DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a
apt-get update
apt-get -y -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold full-upgrade
apt-get -y --purge autoremove
[ -f /var/run/reboot-required ] && cat /var/run/reboot-required.pkgs
systemctl reboot            # then reconnect and check: uname -r
```
`--force-confold` keeps any config file the provider changed and saves the new version next to it (`*.dpkg-dist`). `NEEDRESTART_MODE=a` tells needrestart to restart services without asking (this environment variable is read in `/usr/sbin/needrestart`, checked locally).

**Kind:** one-time. **Automation:** script (Jerry step 1 or 2). **Priority:** must.

**Order.** Do it right after first login, before or together with area 1's user and SSH key setup. Reboot only after you have confirmed that you can log in (area 1), and with the provider web console open in case the box does not come back. On Ubuntu, use `full-upgrade` (or `dist-upgrade`) and not plain `upgrade`, so new kernel packages with new names get installed.

**Debian vs Ubuntu.** Same commands. On Ubuntu, `needrestart` runs automatically after apt and restarts services. On Debian, needrestart is not installed yet at this point.

**Pitfalls.**
- `grub-pc` can stop with "GRUB install devices" questions when the disk ID changed after imaging. In noninteractive mode this can fail. Fix it from the web console with `dpkg-reconfigure grub-pc` (own knowledge).
- An `openssh-server` upgrade restarts sshd. Existing sessions survive, but always keep a second session or the web console open.
- If apt is locked (`Could not get lock /var/lib/dpkg/lock-frontend`), the first boot's `apt-daily`/`unattended-upgrades` or cloud-init is already running. Wait for it, e.g. `systemd-run --wait -p After=apt-daily-upgrade.service true` or poll `fuser /var/lib/dpkg/lock-frontend`. Do not delete lock files.

**Sources:** Ubuntu automatic-updates doc ([ubuntu.com](https://ubuntu.com/server/docs/how-to/software/automatic-updates/)); needrestart source (local).

---

## 4. Install and enable unattended-upgrades

**What and why.** `unattended-upgrades` installs updates from chosen origins every day. Two systemd timers start it (item 9). It is the core of "set up once".

**How.**
```sh
# Debian (not present on minimal installs; often present on official cloud images, check):
apt-get install -y unattended-upgrades
# Both: write the enable file explicitly (deterministic, no debconf prompt)
cat > /etc/apt/apt.conf.d/20auto-upgrades <<'EOF'
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
APT::Periodic::AutocleanInterval "7";
EOF
apt-config dump APT::Periodic        # confirm values
systemctl is-enabled apt-daily.timer apt-daily-upgrade.timer
```
The values are intervals in days. `"0"` disables a step, and `"always"` means "every time the timer fires" (documented at the top of `/usr/lib/apt/apt.systemd.daily`, checked locally on apt 2.8). The Ubuntu docs show these two lines as the default and say `"2"` means every two days ([Ubuntu Server docs](https://ubuntu.com/server/docs/how-to/software/automatic-updates/)). The Ubuntu package ships the same content as `/usr/share/unattended-upgrades/20auto-upgrades` (checked locally in `unattended-upgrades 2.9.1+nmu4ubuntu1` and `2.12ubuntu9`). `AutocleanInterval "7"` deletes outdated `.deb` files from `/var/cache/apt/archives` weekly. It is optional and overlaps with area 4.

Instead of writing the file, Debian's interactive way is `dpkg-reconfigure -plow unattended-upgrades` (answer "Yes"), which writes the same file.

**Kind:** one-time setup, then ongoing. **Automation:** built-in. **Priority:** must.

**Debian vs Ubuntu.**
- Ubuntu Server 24.04 and 26.04: installed and enabled by default. `ubuntu-server` and `ubuntu-server-minimal` both *Recommend* `unattended-upgrades` and `needrestart` (checked in the 26.04 `resolute` Packages index). Still check, because a provider can strip Recommends.
- Debian 12/13 minimal: not installed. Install it as above.
- Ubuntu 26.04 adds `Unattended-Upgrade::Postpone-For-Days` (default `0`, which means disabled). Leave it disabled on a server (checked in the 26.04 package's `50unattended-upgrades`, and in the Ubuntu docs).

**Pitfalls.**
- `systemctl status unattended-upgrades.service` being "active" does **not** mean upgrades run. That unit is only the shutdown helper (`unattended-upgrade-shutdown --wait-for-signal`). The real runs come from `apt-daily-upgrade.service`. Check the logs (item 12).
- Do not edit `/etc/apt/apt.conf.d/50unattended-upgrades` directly. It is a packaged config file, so local edits can trigger prompts. Put overrides in a later file (item 5).

**Sources:** [Ubuntu Server docs: Automatic updates](https://ubuntu.com/server/docs/how-to/software/automatic-updates/); [unattended-upgrades upstream README](https://github.com/mvo5/unattended-upgrades); local package contents.

---

## 5. Choose the update origins (security only vs. all stable updates)

**What and why.** The origins list decides which repositories unattended-upgrades may install from. "Security only" changes less. "All stable updates" also gets bug fixes, so the box never builds up a big pile of pending changes. This is a one-time human decision, and Jerry should expose it as a setting.

**Defaults (checked in the packaged files):**
- Ubuntu (`Unattended-Upgrade::Allowed-Origins`): `${distro_id}:${distro_codename}`, `${distro_id}:${distro_codename}-security`, `${distro_id}ESMApps:${distro_codename}-apps-security`, `${distro_id}ESM:${distro_codename}-infra-security`. `-updates`, `-proposed` and `-backports` are commented out. The release pocket never changes after release, so this is effectively **security only** (plus ESM if attached).
- Debian (`Unattended-Upgrade::Origins-Pattern`): `origin=Debian,codename=${distro_codename},label=Debian` (the main archive, which changes at each **point release**), plus the two `Debian-Security` patterns. `-updates` and `proposed-updates` are commented out. So Debian's default is **security plus point releases** ([upstream 50unattended-upgrades.Debian](https://github.com/mvo5/unattended-upgrades)).

**How (local override file, which Jerry generates):** `/etc/apt/apt.conf.d/52unattended-upgrades-local`
```
// Ubuntu: add stable updates (only if you choose "all updates")
Unattended-Upgrade::Allowed-Origins {
        "${distro_id}:${distro_codename}-updates";
};
```
```
// Debian: add stable-updates (urgent fixes between point releases)
Unattended-Upgrade::Origins-Pattern {
        "origin=Debian,codename=${distro_codename}-updates";
};
```
List entries in a later file are **added** to the list from `50unattended-upgrades`. To replace the whole list, start the file with `#clear Unattended-Upgrade::Allowed-Origins;` and repeat every entry. `#clear` is "the only way to delete a list" (apt.conf(5), checked locally). Test with `unattended-upgrade --dry-run --debug 2>&1 | grep -i 'allowed origins'`.

**Trade-off.**
- Security only (Ubuntu default): fewest changes. But non-security bug fixes pile up, and a later manual `apt upgrade` brings months of changes at once.
- All stable updates: Ubuntu SRUs and Debian stable-updates are conservative, and the box stays close to what everyone else runs. There is a slightly higher chance of a regression at night.
- Recommendation for this single-purpose, rebuildable box: Debian keeps its default (security plus point releases) and may add `-updates`. Ubuntu adds `-updates`. Both are defensible. Never add `-proposed` or `-backports`.

**Kind:** one-time decision, then ongoing. **Automation:** human decides once, then built-in. **Priority:** must (the decision). Adding `-updates` is optional.

**Pitfalls.**
- Third-party repos (for example a vendor repo added later) are not updated unless you add their origin. Find the origin and label in `/var/lib/apt/lists/*InRelease` or with `apt-cache policy` (Ubuntu docs).
- `Unattended-Upgrade::Package-Blacklist` takes Python regexes. Blocking one package can block its dependants too (Ubuntu docs). Do not blacklist `linux-`. That defeats item 8.
- Ubuntu phases some `-updates` (a gradual rollout), so a package may show in `apt list --upgradable` for a few days without being installed. Security updates are not phased (own knowledge).

**Sources:** local `/usr/share/unattended-upgrades/50unattended-upgrades` (Ubuntu 24.04 and 26.04); upstream Debian file; [Ubuntu docs](https://ubuntu.com/server/docs/how-to/software/automatic-updates/).

---

## 6. Stop modified config files from silently blocking updates

**What and why.** unattended-upgrades checks every downloaded package for a dpkg config-file prompt. That prompt appears when you changed a packaged config file *and* the package ships a new version of it. If a prompt would appear, the package is **skipped** with "Package X has conffile prompt and needs to be upgraded manually". The skip repeats every day, and the security fix never lands. The check is turned off only when `DPkg::Options` contains `--force-confold` or `--force-confnew` (function `dpkg_conffile_prompt()` in `/usr/bin/unattended-upgrade`, checked locally).

**How.** There are two parts:
1. Do not edit packaged main config files. Use drop-in directories: `/etc/ssh/sshd_config.d/*.conf`, `/etc/systemd/*.conf.d/`, `/etc/apt/apt.conf.d/52...`, `/etc/needrestart/conf.d/`, `/etc/sysctl.d/`. This is mostly a rule for areas 1, 2, 4 and 5.
2. Add the following to `/etc/apt/apt.conf.d/52unattended-upgrades-local`:
```
Dpkg::Options {
   "--force-confdef";
   "--force-confold";
};
```
With this, dpkg keeps your file and writes the package's new file next to it as `*.dpkg-dist`. The weekly report (item 23) should list those so a human can look:
```sh
find /etc -name '*.dpkg-dist' -o -name '*.dpkg-new' -o -name '*.ucf-dist' -o -name '*.dpkg-old'
```

**Kind:** one-time. **Automation:** built-in after setup, with a report line from the script. **Priority:** recommended. Without it, a single edited file can freeze security updates for that package forever without anyone noticing.

**Debian vs Ubuntu.** Same.

**Pitfalls.** `--force-confold` occasionally keeps an old config that a new major version cannot read. Stable releases rarely do this. The `.dpkg-dist` report catches it. Some files (for example `/etc/ssh/sshd_config`) are handled by `ucf`, not dpkg conffiles. Leaving them unmodified and using drop-ins avoids both mechanisms (own knowledge).

**Sources:** local source of `unattended-upgrade` (Ubuntu 24.04 package).

---

## 7. Automatic cleanup of old kernels and dependencies

**What and why.** Each kernel update adds about 300 to 500 MB of image, modules and headers. Without removal, `/boot` or `/` fills up, and then updates fail. unattended-upgrades can remove old kernels and unneeded dependencies after each run.

**How.** These are the code defaults (from `/usr/bin/unattended-upgrade`, checked locally):
- `Unattended-Upgrade::Remove-Unused-Kernel-Packages`: default **true**. It removes automatically installed kernel packages that are no longer needed, keeping the running kernel and the newest ones.
- `Unattended-Upgrade::Remove-New-Unused-Dependencies`: default **true**. It removes dependencies that became unused *in this run*.
- `Unattended-Upgrade::Remove-Unused-Dependencies`: default **false**. It is the equivalent of `apt-get autoremove`, for everything.

Set them explicitly in `52unattended-upgrades-local` so the intent is visible:
```
Unattended-Upgrade::Remove-Unused-Kernel-Packages "true";
Unattended-Upgrade::Remove-New-Unused-Dependencies "true";
Unattended-Upgrade::Remove-Unused-Dependencies "true";
```

**Kind:** ongoing. **Automation:** built-in. **Priority:** recommended (the first two are already on by default; the third is optional but useful for "forget about it").

**Debian vs Ubuntu.** Same options. Debian 13 release notes ask for at least 768 MB `/boot` with about 300 MB free when upgrading (relevant only if `/boot` is a separate partition, which is rare on VPS images).

**Pitfalls.** `Remove-Unused-Dependencies "true"` removes anything marked "automatically installed" that nothing depends on any more. If Jerry needs a tool (curl, jq, python3), install it explicitly with `apt-get install` so it is marked manual. Check with `apt-mark showmanual`. Kernel removal never removes the running kernel. Disk-space monitoring belongs to areas 4 and 6.

---

## 8. Automatic reboot policy

**What and why.** A new kernel, glibc or systemd only takes effect after a reboot. With automatic reboots, the window between "fix installed" and "fix active" is at most about a day. Without them it is "whenever the admin remembers". For a one-admin proxy box, a scheduled night reboot when needed is cheap. Clients reconnect after about a minute.

**How.** Add to `52unattended-upgrades-local`:
```
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-WithUsers "true";
Unattended-Upgrade::Automatic-Reboot-Time "04:00";
```
- `Automatic-Reboot`: default false. If `/var/run/reboot-required` exists after a run, unattended-upgrades calls `/sbin/shutdown -r <time>` (code checked locally).
- `Automatic-Reboot-Time`: `now`, `HH:MM` (local time) or `+minutes` (Ubuntu docs). The default is `now`. The time is in the server's time zone. Area 4 sets it; UTC is typical, so pick the hour in UTC.
- `Automatic-Reboot-WithUsers`: default true. Keep it true, or a forgotten idle SSH session blocks every reboot.

There are two simple schedule options:
- (a) Keep the default timers (upgrade between 06:00 and 07:00) and set `Automatic-Reboot-Time "04:00"`. The reboot then happens at 04:00 the next morning, so the fix can wait up to about 22 h.
- (b) Move `apt-daily-upgrade.timer` to about 03:00 (item 9) and set `Automatic-Reboot-Time "now"`. The reboot happens a few minutes after the upgrade. This is recommended because it gives the shortest window and a predictable time.

**Kind:** ongoing. **Automation:** built-in. **Priority:** recommended. It is a must if you do not use Livepatch (item 13) and do not plan manual reboots.

**Debian vs Ubuntu.**
- On Ubuntu, `/var/run/reboot-required` is written for kernel packages by the hooks `/etc/kernel/postinst.d/unattended-upgrades` and `/etc/kernel/postinst.d/update-notifier` (both checked locally). Some core library packages also call `/usr/share/update-notifier/notify-reboot-required` (ships in `update-notifier-common`, checked locally; which packages call it is own knowledge).
- On Debian, the `unattended-upgrades` package installs the same kernel hook (upstream `setup.py` installs `kernel/postinst.d/*` to `/etc/kernel/postinst.d/`; checked on GitHub). So kernel updates trigger the flag. **Library updates such as glibc do not**, so item 11 is needed for those.
- With Livepatch active on Ubuntu, the Ubuntu hook does not set the flag for kernel packages if Livepatch covers the running kernel (checked in the hook source). Automatic reboots then happen less often.

**Pitfalls (can lock you out or take the box down).**
- If a new kernel fails to boot (rare, but GRUB or provider problems happen), the box stays down until you use the web console. Monitoring from outside (area 6) must alert on "host down", and the provider console login must work. Keep a root password or console-only user (area 1).
- About 5 minutes before a scheduled `shutdown -r HH:MM`, systemd creates `/run/nologin`, and non-root SSH logins are refused (shutdown(8), own knowledge). If you cannot log in at 03:55, that is why.
- Services must come back after reboot. `xray.service` and anything else must be `enabled` (area 5). The firewall must load at boot (area 2).
- Running a major release upgrade while an automatic reboot is pending is a bad idea. Cancel it with `shutdown -c` first.

**Sources:** local `unattended-upgrade` source and packaged config; [Ubuntu docs](https://ubuntu.com/server/docs/how-to/software/automatic-updates/); upstream GitHub repository.

---

## 9. Set the apt timers to a known schedule

**What and why.** Two systemd timers drive everything:
- `apt-daily.timer` starts `apt-daily.service` (`/usr/lib/apt/apt.systemd.daily update`: refresh package lists, optionally download).
- `apt-daily-upgrade.timer` starts `apt-daily-upgrade.service` (`apt.systemd.daily install`: runs `unattended-upgrade` and autoclean).

Defaults (checked locally on apt 2.8, Ubuntu 24.04):
```
apt-daily.timer:          OnCalendar=*-*-* 6,18:00   RandomizedDelaySec=12h   Persistent=true
apt-daily-upgrade.timer:  OnCalendar=*-*-* 6:00      RandomizedDelaySec=60m   Persistent=true
```
The random delays exist so millions of machines do not hit the mirrors at the same moment. Because of them, the list refresh can happen at almost any hour. With the default `"1"` intervals, `apt.systemd.daily` also does each step at most once per *calendar day* (its `check_stamp()` compares midnight dates). In the worst case a fix published right after a refresh is installed about 1 to 2 days later.

**How (optional fixed schedule, recommended for predictability).**
```sh
mkdir -p /etc/systemd/system/apt-daily.timer.d /etc/systemd/system/apt-daily-upgrade.timer.d
cat > /etc/systemd/system/apt-daily.timer.d/override.conf <<'EOF'
[Timer]
OnCalendar=
OnCalendar=*-*-* 01:30,13:30
RandomizedDelaySec=30m
EOF
cat > /etc/systemd/system/apt-daily-upgrade.timer.d/override.conf <<'EOF'
[Timer]
OnCalendar=
OnCalendar=*-*-* 03:00
RandomizedDelaySec=15m
EOF
systemctl daemon-reload
systemctl list-timers 'apt-daily*'
```
The empty `OnCalendar=` clears the packaged value. Without it, both schedules apply. Optionally, for a faster reaction, set `APT::Periodic::Update-Package-Lists "always";` so both list refreshes run, and/or `APT::Periodic::Unattended-Upgrade "always";` with a second `apt-daily-upgrade` time. The cost is more frequent service restarts. `"always"` is documented in apt 2.8's `apt.systemd.daily`. On Debian 12 (apt 2.6), check with `grep -n always /usr/lib/apt/apt.systemd.daily` before relying on it.

**Kind:** one-time. **Automation:** built-in. **Priority:** recommended (defaults work; a fixed schedule makes the reboot time and the reports predictable).

**Debian vs Ubuntu.** The same timers ship in the `apt` package on both. The Ubuntu docs also mention setting `Persistent=false` if you do not want missed runs to happen right at boot. For a server that is almost never off, keep `Persistent=true`.

**Pitfalls.** Do not use `systemctl edit --full` (that copies the whole unit and freezes it). Use drop-ins. `ConditionACPower=true` in the service units is harmless on a VPS. If the timers are `disabled` or `masked` (some provider images do this), nothing runs. Check `systemctl is-enabled`.

---

## 10. Restart services after library updates (needrestart)

**What and why.** When OpenSSL, glibc or another library is updated, running daemons keep the old copy in memory until they restart. `needrestart` runs after every apt/dpkg run (through `/etc/apt/apt.conf.d/99needrestart`), finds processes that use deleted old files, and restarts their services.

**How.**
- Ubuntu 24.04 and 26.04: installed by default and in **automatic** mode. From 24.04, needrestart "will by default not show the Debconf prompt, and restart automatically the affected services. This includes when run as part of `unattended-upgrades`" (`/usr/share/doc/needrestart/README.Ubuntu`, unchanged in 26.04's `3.11-1ubuntu2`; [Ubuntu discourse post](https://discourse.ubuntu.com/t/needrestart-changes-in-ubuntu-24-04-service-restarts/44671); [Ubuntu docs](https://ubuntu.com/server/docs/how-to/software/automatic-updates/)). Nothing to do. Optionally make it explicit:
```sh
echo "\$nrconf{restart} = 'a';" > /etc/needrestart/conf.d/50-local.conf
```
- Debian: not installed by default. Install it and set automatic mode. The default `'i'` (interactive) **falls back to list-only when run non-interactively, for example from unattended-upgrades** (comment in `needrestart.conf`). Without `'a'`, nothing gets restarted at night.
```sh
apt-get install -y needrestart
cat > /etc/needrestart/conf.d/50-local.conf <<'EOF'
$nrconf{restart} = 'a';
EOF
needrestart -r l      # list what would be restarted (dry check)
needrestart -b        # batch output for scripts: NEEDRESTART-KSTA / NEEDRESTART-SVC lines
```
To keep a service from ever being restarted automatically: `$nrconf{override_rc}{qr(^myservice\.service$)} = 0;` in the same drop-in. The packaged list already excludes `dbus`, `getty@`, `user@`, `network*`/`NetworkManager`, `docker`, `openvpn`, the `apt-daily*`/`unattended-upgrades` units and the cloud-init units (checked in the packaged `needrestart.conf`).

**Kind:** ongoing. **Automation:** built-in. **Priority:** must.

**Pitfalls.**
- Xray is a statically linked Go binary. Library updates do not affect it, and needrestart will not restart it. Xray updates need their own restart (item 19).
- A service that was misconfigured earlier but never restarted can fail when needrestart restarts it at night. Monitoring (area 6) should catch failed units: `systemctl --failed`.
- needrestart cannot fix everything. `dbus` and `systemd` itself need a reboot (item 8).
- needrestart had root-level bugs itself (CVE-2024-48990/48991/48992/11003 in Nov 2024, more in 2026, per local changelog). It is updated by unattended-upgrades like everything else.
- When Jerry runs apt over SSH without a TTY, set `DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a` so nothing waits on a dialog.

**Sources:** local needrestart package (Ubuntu 24.04 `3.6-7ubuntu4.6`, 26.04 `3.11-1ubuntu2`): `README.Ubuntu`, `needrestart.conf`, `README.batch.md`.

---

## 11. Detect a pending reboot

**What and why.** Even with automatic reboots on, a script should know whether the box runs the newest kernel, because the reboot may have failed or been disabled. It is also the way to check on Debian after library updates.

**How.**
```sh
# flag file and the packages that set it
[ -f /var/run/reboot-required ] && cat /var/run/reboot-required.pkgs
# running vs newest installed kernel
running=$(uname -r); newest=$(ls /boot/vmlinuz-* | sed 's#.*/vmlinuz-##' | sort -V | tail -n1)
[ "$running" != "$newest" ] && echo "kernel: running $running, newest $newest"
# needrestart kernel status: 1 = ok, 2 = ABI-compatible upgrade pending, 3 = version upgrade pending
needrestart -b | grep -E '^NEEDRESTART-(KSTA|SVC)'
# Ubuntu Pro client (understands Livepatch):
pro system reboot-required    # prints: no | yes | yes-kernel-livepatches-applied
```

**Kind:** ongoing. **Automation:** script or timer (part of item 23, daily). **Priority:** must.

**Debian vs Ubuntu.** `pro system reboot-required` exists only on Ubuntu (`ubuntu-pro-client` man page, checked locally). On Debian, `/var/run/reboot-required` is set only by the kernel hook from unattended-upgrades, so use `needrestart -b` as well.

**Pitfalls.** `/var/run` is a tmpfs, so the flag disappears after a reboot. That is correct behaviour.

---

## 12. Verify that automatic updates actually run

**What and why.** The most common failure is silent: timers are disabled, a lock is stuck, a conffile prompt blocks a package, or the mirror is broken. Check once after setup and then daily from a script.

**How (manual check after setup):**
```sh
systemctl list-timers 'apt-daily*'                       # next and last run times
apt-config dump APT::Periodic Unattended-Upgrade        # effective config
unattended-upgrade --dry-run --debug 2>&1 | tail -40     # what would be installed, allowed origins
apt list --upgradable 2>/dev/null                        # anything pending
journalctl -u apt-daily.service -u apt-daily-upgrade.service --since -3d
tail -n 50 /var/log/unattended-upgrades/unattended-upgrades.log
tail -n 50 /var/log/unattended-upgrades/unattended-upgrades-dpkg.log
grep -E 'Start-Date|Upgrade:' /var/log/apt/history.log | tail
ls -l --time-style=+%F_%T /var/lib/apt/periodic/         # update-success-stamp, upgrade-stamp, unattended-upgrades-stamp
```
Log lines worth grepping (strings from the source): `Starting unattended upgrades script`, `All upgrades installed`, `No packages found that can be upgraded unattended`, `Installing the upgrades failed!`, `has conffile prompt and needs to be upgraded manually`, `Keeping the following auto-removable package(s)`. Logs rotate monthly and 6 are kept (`/etc/logrotate.d/unattended-upgrades`).

**Script rules (daily, part of item 23):**
- Alert if `/var/lib/apt/periodic/upgrade-stamp` (or `unattended-upgrades-stamp`) is older than 3 days.
- Alert if `update-success-stamp` is older than 3 days (lists not refreshing, so the mirror or the network is broken).
- Alert if today's log contains `ERROR`, `failed` or `conffile prompt`.
- Alert if `apt list --upgradable` shows any package from a `-security` suite older than 2 days. Ubuntu: `apt list --upgradable 2>/dev/null | grep -- -security`.
- Alert on `dpkg --audit` output (half-configured packages). unattended-upgrades runs `dpkg --force-confold --configure -a` itself if a previous run was interrupted (`AutoFixInterruptedDpkg`, default true).

**Kind:** one-time check, then ongoing. **Automation:** script or timer (daily). **Priority:** must.

**Sources:** [Ubuntu docs](https://ubuntu.com/server/docs/how-to/software/automatic-updates/) (log location, `--dry-run`); upstream README ("All operations are logged in /var/log/unattended-upgrades/"); local source for log strings.

---

## 13. Kernel live patching (Canonical Livepatch, Ubuntu only)

**What and why.** Livepatch applies fixes for selected high and critical kernel CVEs to the running kernel without a reboot. It shortens the "installed but not active" window for kernel bugs. It is part of Ubuntu Pro, and the free personal Pro subscription covers up to 5 machines ([Canonical](https://ubuntu.com/blog/ubuntu-pro-beta-release); [ubuntu.com/pro](https://ubuntu.com/pro)).

**How.**
```sh
pro attach <TOKEN>            # token from the Ubuntu Pro dashboard; enables default services (esm-infra, esm-apps, livepatch where supported)
pro enable livepatch          # if not enabled; installs the canonical-livepatch snap
canonical-livepatch status --verbose
pro status
pro system reboot-required    # "yes-kernel-livepatches-applied" = reboot can wait for the maintenance window
```

**Limits.**
- Only Canonical kernels on the supported list. 24.04: 6.8 GA and listed HWE kernels on x86-64, mostly the `generic` flavour. 26.04: 7.0 on x86-64 and **arm64**, with flavours `generic`, `aws`, `azure`, `gcp`, `lowlatency`, `oracle` and others. ARM64 is not covered on releases older than 26.04 ([Livepatch supported kernels](https://ubuntu.com/security/livepatch/docs/client/reference/platform/supported-kernels/)).
- Each kernel is patched only for about 9 to 13 months after its release. You must still "upgrade and restart the machine within this period" (same source).
- Only "selected high and critical kernel CVE fixes" (`pro` man page). Not every kernel bug can be live-patched. Userspace (OpenSSH, glibc) is not covered.
- Needs snapd and a token stored on the box. The machine is registered with Canonical. It does not work in containers (LXC, OpenVZ). A provider kernel or Ubuntu's `-kvm` flavour is not listed (own inference from the table).

**Kind:** one-time setup, then ongoing. **Automation:** built-in after attach. **Priority:** optional. With item 8 (nightly reboot when needed), Livepatch adds little: it only closes a window of under 24 hours. It is worth having if you do *not* want automatic reboots. The Pro attach is useful anyway for ESM (item 14).

**Debian vs Ubuntu.** Debian has no free live-patch service. Commercial options exist (for example TuxCare KernelCare; own knowledge, not checked). On Debian, rely on item 8.

**Pitfalls.** The token is a secret. Jerry should read it from the laptop's secret store, pass it over SSH, and never write it to a world-readable file or shell history. Use `pro attach --attach-config <file>` with a root-only file, or pipe it in, and delete the file afterwards.

---

## 14. Ubuntu Pro ESM (`esm-infra`, `esm-apps`)

**What and why.** Under standard support, Ubuntu's security team covers the **main** component. **Universe** packages get only best-effort community fixes. ESM-Apps adds Canonical security fixes for universe, and ESM-Infra extends main past the end of standard support. Several typical tools for this box live in universe on Ubuntu 24.04: `fail2ban`, `msmtp`, `msmtp-mta`, `crowdsec`, `debsecan`, `mailutils` (checked with `apt-cache policy` locally). `nftables`, `ufw`, `needrestart`, `chrony` and `bsd-mailx` are in main.

**How.** `pro attach <TOKEN>` enables both by default. The default `50unattended-upgrades` already includes the ESM origins, so their fixes install automatically. Check with:
```sh
pro security-status            # counts of main/universe/third-party/unknown packages and ESM status
pro security-status --esm-apps # packages that would get fixes from esm-apps
```

**Lifecycle numbers** ([Ubuntu release cycle](https://ubuntu.com/about/release-cycle); also `distro-info-data` 2026.10.12):

| Release | Standard security maintenance ends | ESM (Pro) ends | Legacy add-on ends |
|---|---|---|---|
| 24.04 LTS (noble) | May 2029 (distro-info: 2029-05-31) | Apr 2034 | Apr 2039 |
| 26.04 LTS (resolute) | May 2031 (distro-info: 2031-05-29) | Apr 2036 | Apr 2041 |

**Kind:** one-time. **Automation:** built-in after attach. **Priority:** recommended on Ubuntu if any universe package is installed (likely, for example fail2ban or msmtp). Otherwise optional until standard support ends.

**Debian vs Ubuntu.** Ubuntu only. Debian's equivalent coverage note is `debian-security-support` (item 18). Debian has no main/universe split, but some packages have limited support.

---

## 15. Track release end-of-life dates

**What and why.** After end of life, no more security updates arrive, and unattended-upgrades keeps "succeeding" with nothing to install. This is the most dangerous kind of silent failure for a box you forget about.

**Current dates** (checked 2026-12-18):

| Release | Released | Full/standard security support until | Then |
|---|---|---|---|
| Ubuntu 24.04 LTS | 2024-04-25 | May 2029 | ESM to Apr 2034 (Pro) |
| Ubuntu 26.04 LTS | 2026-04-23 | May 2031 | ESM to Apr 2036 (Pro) |
| Debian 12 bookworm | 2023-06-10 | **ended 2026-07-11** | LTS to 2028-06-30 (amd64, arm64, i386, armhf, ppc64el) |
| Debian 13 trixie | 2025-08-09 | 2028-08-09 | LTS to 2030-06-30 |

Sources: [Ubuntu release cycle](https://ubuntu.com/about/release-cycle); [Ubuntu 26.04 release notes](https://documentation.ubuntu.com/release-notes/26.04/) ("supported until April 2031", while the lifecycle page and distro-info say May 2031); [Ubuntu 26.04 release announcement](https://lists.ubuntu.com/archives/ubuntu-announce/2026-April/000323.html); [Debian trixie release info](https://www.debian.org/releases/stable) (13.8 on 2026-11-21); [Debian bookworm release info](https://www.debian.org/releases/bookworm/index.html); [Debian news: Bookworm handed over to LTS](https://www.debian.org/News/2026/20260712.en.html). `distro-info-data` also lists ELTS dates (bookworm 2033-06-30, trixie 2035-06-30); ELTS is a commercial offer by a third party.

**Choice for a new VPS today.** Pick **Ubuntu 26.04** or **Debian 13**. Do not start a new box on Debian 12. It is already in LTS, which has a reduced package and architecture scope and is run by a separate team. Ubuntu 24.04 is fine until 2029 if the provider has no 26.04 image yet.

**How (script).**
```sh
apt-get install -y distro-info       # Ubuntu: main; Debian: in the archive (own knowledge)
. /etc/os-release
if [ "$ID" = ubuntu ]; then ubuntu-distro-info --series="$VERSION_CODENAME" --days=eol
else debian-distro-info --series="$VERSION_CODENAME" --days=eol; fi     # days left; also --days=eol-lts (Debian) / eol-esm (Ubuntu)
```
`distro-info-data` itself is updated through `-updates`/`-security`, so the dates stay current. Alert at 365, 180, 90 and 30 days.

**Kind:** ongoing. **Automation:** script or timer (monthly) plus a human decision. **Priority:** must.

---

## 16. Major release upgrade or rebuild (human job)

**What and why.** Before end of life the box must move to the next release. This is not automatic and should not be. It can break things and needs a human with console access.

**Option A: rebuild (recommended for this setup).** Jerry already knows how to build the box. Order a fresh VPS (or reinstall) with the new release, run Jerry, move the Xray config and keys (area 5/6 backups), switch DNS or clients, then destroy the old one. This is cleaner and testable, and there is no risk of a half-upgraded system.

**Option B: in-place upgrade.**
- Ubuntu 24.04 → 26.04: the upgrade path opened only after 26.04.1 (released late August 2026), and was enabled around 29 September 2026 after a delay for bug fixes ([Ubuntu discourse: upgrades enabled](https://discourse.ubuntu.com/t/upgrades-from-ubuntu-24-04-lts-to-ubuntu-26-04-1-lts-now-enabled/88502); [OMG! Ubuntu, 2026-09-29](https://www.omgubuntu.co.uk/2026/09/ubuntu-2604-upgrades-live-2404)).
  ```sh
  # provider snapshot first; then, in the web console or tmux/screen:
  apt-get update && apt-get -y full-upgrade && reboot
  grep Prompt /etc/update-manager/release-upgrades     # should be: Prompt=lts
  do-release-upgrade                                   # interactive; over SSH it starts an extra sshd on port 1022 (own knowledge)
  ```
  Things that change for a server ([26.04 summary for LTS users](https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/)): kernel 7.0, APT 3.1 (no `apt-key`), sudo-rs as default `sudo`, rust-coreutils, OpenSSH 10.2p1 (DSA removed, hybrid post-quantum key exchange by default, no `~/.pam_environment`), chrony replaces systemd-timesyncd on new installs only, Dracut replaces initramfs-tools.
- Debian 12 → 13 ([Debian 13 release notes, chapter 4](https://www.debian.org/releases/trixie/release-notes.en.txt)): back up `/etc`, `/var/lib/dpkg`, `/var/lib/apt/extended_states` and `dpkg --get-selections '*'`. Be on the latest bookworm point release. Remove `proposed-updates` and backports. Replace `bookworm` with `trixie` in the sources (the release notes use a deb822 `/etc/apt/sources.list.d/debian.sources` with `Suites: trixie trixie-updates` plus `trixie-security`). Then:
  ```sh
  apt update
  apt upgrade --without-new-pkgs
  apt full-upgrade
  apt autoremove; apt list '?obsolete'
  ```
  Run it inside `tmux`/`screen`. **Before upgrading over SSH, update OpenSSH to `1:9.2p1-2+deb12u7` or later**, because an interrupted upgrade can lock you out (release notes). `/tmp` becomes a tmpfs after the reboot. Stop monitoring or self-healing tools during the upgrade so they do not restart services that apt has stopped.

**Kind:** about every 2 to 4 years (Ubuntu LTS every 2 years, supported 5; Debian about every 2 years, 3 years of full support). **Automation:** human. **Priority:** must (eventually). Plan it when item 15's alert says 365 days left.

**Pitfalls.** Disable automatic reboots during the upgrade (`shutdown -c`, and `systemctl stop apt-daily-upgrade.timer`). Third-party software (Xray) must be re-checked on the new release. Have a snapshot or backup (area 6).

---

## 17. Vulnerability feeds on Ubuntu

**What and why.** unattended-upgrades handles fixes that exist. The admin still needs to know (a) about urgent issues in exposed components, and (b) about vulnerabilities that have **no fix yet**, where a config workaround may be needed.

**How.**
- Ubuntu Security Notices (USN): web <https://ubuntu.com/security/notices>, RSS <https://ubuntu.com/security/notices/rss.xml>. A laptop-side RSS reader or Jerry can filter for `openssh`, `linux`, `openssl`, `sudo`, `systemd`, `glibc`. The `ubuntu-security-announce` mailing list also exists (own knowledge).
- On the box (`ubuntu-pro-client`, checked locally in version 38):
  ```sh
  pro security-status                   # what is covered, third-party and unknown packages
  pro cves --fixable                    # CVEs affecting this machine that have a fix (newer pro client)
  pro cve CVE-2026-31431                # details for one CVE
  pro fix CVE-2026-31431 --dry-run      # what would be done; also accepts USN-XXXX-Y
  pro fix USN-XXXX-Y                    # exit 0 = fixed/not affected, 1 = cannot fix, 2 = fixed but reboot needed
  ```
- CISA KEV catalog (known exploited vulnerabilities, JSON feed, own knowledge of URL format): useful as a "drop everything" filter. If a KEV entry matches an installed package, run the "patch now" command (item 24).

**Kind:** ongoing. **Automation:** script (weekly summary: `pro cves --fixable` count, plus any USN for watched packages) plus human (read the summary). **Priority:** recommended.

**Pitfalls.** `pro fix` may enable ESM or ask to attach. In scripts use `--dry-run` only and let unattended-upgrades do the installing.

---

## 18. Vulnerability feeds on Debian

**How.**
- Debian Security Advisories (DSA) for stable go to the `debian-security-announce` list. For bookworm LTS, the advisories are DLAs on `debian-lts-announce` ([Debian bookworm LTS news](https://www.debian.org/News/2026/20260712.en.html) tells users to subscribe to that list). Web: <https://www.debian.org/security/>. RSS feeds linked from that page: DSA <https://www.debian.org/security/dsa> (full-text version: `.../security/dsa-long`), and DLA <https://www.debian.org/lts/security/dla> (`.../lts/security/dla-long`). Lists: <https://lists.debian.org/debian-security-announce/> and <https://lists.debian.org/debian-lts-announce/>. The page calls the Debian Security Tracker (<https://security-tracker.debian.org/>) the "primary source for all security related information" ([Debian security page](https://www.debian.org/security/)).
- `debsecan` compares installed packages with the Debian security tracker:
  ```sh
  apt-get install -y debsecan
  debsecan --suite trixie --only-fixed --format packages     # packages with a fix available that is not installed
  debsecan --suite trixie --format summary                    # everything, including unfixed (long)
  ```
  The `--only-fixed` option needs `--suite` (debsecan(1)). There is also a cron mode, `debsecan-create-cron`, with `--mailto` and a config file `/etc/default/debsecan` (`MAILTO`, `REPORT`, `SUITE`). Do not run it on Ubuntu: it uses Debian's tracker data.
- `debian-security-support`: `check-support-status` lists installed packages with limited or ended security support. The Debian bookworm-LTS announcement recommends installing it.

**Kind:** ongoing. **Automation:** script (daily or weekly: `debsecan --only-fixed` should be empty a day after updates, so anything left points to a broken updater) plus human (glance at the DSA list weekly). **Priority:** recommended.

**Pitfalls.** `debsecan` without `--only-fixed` lists many low-severity, unfixed issues. That is noise. Report only the count, and list fixed-but-not-installed items in full.

---

## 19. Xray binary and geodata: updates outside apt

**What and why.** Xray is the one service exposed to the whole internet on TCP 443, and apt knows nothing about it. No distro advisory will tell you to update it. Installing and running it belongs to area 5. Keeping it current belongs here.

**Facts about the official installer** ([XTLS/Xray-install README](https://github.com/XTLS/Xray-install), stored copy 2026-12-13):
- Install or upgrade: `bash -c "$(curl -L https://github.com/XTLS/Xray-install/raw/main/install-release.sh)" @ install`
- Check for a new version: `... @ check`
- Update geodata: `... @ update-geodata` (renamed from `install-geodata`)
- Files: binary `/usr/local/bin/xray`; config `/usr/local/etc/xray/*.json`; geodata `/usr/local/share/xray/geoip.dat`, `geosite.dat`; units `/etc/systemd/system/xray.service`, `xray@.service`; logs `/var/log/xray/`. The service runs as a dedicated `xray` user. **Upgrades reset file permissions.**
- The installer sets up **no** automatic update timer.

**How (script or timer).**
- Daily check (from the box, or better from Jerry on the laptop so no extra tooling sits on the server):
  ```sh
  cur=$(ssh vps "/usr/local/bin/xray version" | awk 'NR==1{print $2}')        # e.g. "Xray 26.x.y (...)" (output format: own knowledge)
  latest=$(curl -fsS https://api.github.com/repos/XTLS/Xray-core/releases/latest | jq -r .tag_name | sed 's/^v//')
  [ "$cur" != "$latest" ] && notify "Xray $cur -> $latest available"
  ```
  Also watch the Atom feed `https://github.com/XTLS/Xray-core/releases.atom` and GitHub security advisories for `XTLS/Xray-core` (GitHub feature; own knowledge).
- Update procedure, run by Jerry after a human says OK:
  1. Copy the current binary to `/usr/local/bin/xray.prev`.
  2. Run the installer with `install`, or pin a version: `... @ install --version vX.Y.Z` (own knowledge of the flag, check `@ help`).
  3. Run `xray run -test -config /usr/local/etc/xray/config.json` (or `-confdir`).
  4. `systemctl restart xray`, then confirm `systemctl is-active xray` and a test connection from the laptop.
  5. On failure, put back `xray.prev` and restart.
- Geodata: weekly `... @ update-geodata` followed by `systemctl restart xray`. It is only needed if the config uses `geoip:`/`geosite:` rules.

**Kind:** ongoing. **Automation:** script or timer (daily version check, weekly geodata). Binary updates: human-approved, with a Jerry one-liner. **Priority:** must.

**Trade-off: auto-update or notify?** Xray releases sometimes deprecate or change config features. A blind nightly update can break the proxy without anyone noticing. Recommended: notify and do one-command updates. Auto-update is only acceptable with a `-test` config check, an automatic rollback, and an external connectivity check (area 6).

**Pitfalls.**
- The installer runs as root and pulls code from GitHub over `curl | bash`. That is a supply-chain trust decision. Pin it to a tagged release if possible, or at least keep a log of what was run.
- GitHub's unauthenticated API limit is 60 requests per hour per IP (own knowledge). A daily check is fine.
- Permissions reset on upgrade. Re-apply any custom ownership after an update.

---

## 20. Inventory of all other non-apt software

**What and why.** Anything installed with `curl | sh`, a downloaded binary, pip, a container image or a snap is not covered by items 4 to 12. Without a list, nobody watches it.

**How.**
```sh
ls -la /usr/local/bin /usr/local/sbin /opt 2>/dev/null       # hand-installed binaries
snap list 2>/dev/null                                       # Ubuntu: snaps auto-refresh by themselves (snapd default, own knowledge)
pro security-status --thirdparty 2>/dev/null                # Ubuntu: packages from non-Ubuntu repos
apt list '?narrow(?installed, ?not(?origin(Debian)))' 2>/dev/null   # Debian: installed packages not from Debian (apt patterns)
pip list --user 2>/dev/null; docker ps 2>/dev/null
```
Jerry should keep one inventory file, for example `/etc/jerry/inventory.yml` (or on the laptop), with one entry per non-apt component: name, source URL, install command, version command, update command, and who watches it. The report script (item 23) loops over it.

**Kind:** ongoing. **Automation:** script (weekly: diff of the current state against the inventory) plus human (when something new appears). **Priority:** recommended. The goal for this box is to keep the list at "Xray + geodata" and nothing else.

**Debian vs Ubuntu.** Ubuntu has snapd by default, and Livepatch uses a snap. Snaps update themselves several times a day (own knowledge). Debian has no snapd by default.

---

## 21. A notification channel to the admin

**What and why.** Every "script or timer" item needs a way to reach the human. There are two options. Pick at least one; both is fine.

**Option A: email through msmtp (simple relay, no mail server).**
```sh
apt-get install -y msmtp msmtp-mta bsd-mailx     # msmtp-mta provides /usr/sbin/sendmail; bsd-mailx provides /usr/bin/mail
install -m 600 /dev/null /etc/msmtprc
cat > /etc/msmtprc <<'EOF'
defaults
auth           on
tls            on
tls_trust_file /etc/ssl/certs/ca-certificates.crt
syslog         LOG_MAIL
aliases        /etc/aliases
account        default
host           smtp.example.com
port           587
from           vps1@example.com
user           vps1@example.com
password       CHANGE_ME
EOF
echo 'root: you@example.com' >> /etc/aliases
echo 'default: you@example.com' >> /etc/aliases
printf 'Subject: test from vps1\n\nhello\n' | sendmail root
```
Jerry generates `/etc/msmtprc` (secret, mode 600, root-only) and `/etc/aliases`. Use an SMTP account from a real mail provider on port 587 or 465. Many VPS providers block outbound port 25 (own knowledge). On Ubuntu, `msmtp` and `msmtp-mta` are in universe (item 14).

**Option B: push webhook (ntfy or Telegram), no mail at all.**
```sh
# /usr/local/sbin/notify-admin  (root:root 0755); secrets in /etc/jerry/notify.env (0600)
#!/bin/sh
. /etc/jerry/notify.env                 # NTFY_URL=https://ntfy.sh/<long-random-topic> [NTFY_TOKEN=...] or TG_TOKEN=... TG_CHAT=...
title="$(hostname): $1"; body="$2"
if [ -n "$NTFY_URL" ]; then
  curl -fsS -m 20 -H "Title: $title" ${NTFY_TOKEN:+-H "Authorization: Bearer $NTFY_TOKEN"} --data-binary "$body" "$NTFY_URL"
fi
if [ -n "$TG_TOKEN" ]; then
  curl -fsS -m 20 "https://api.telegram.org/bot$TG_TOKEN/sendMessage" \
       --data-urlencode "chat_id=$TG_CHAT" --data-urlencode "text=$title
$body"
fi
```
A public ntfy.sh topic is readable by anyone who guesses its name. Use a long random topic, or a self-hosted ntfy with a token. Jerry generates the topic name or the bot token and chat ID.

**Kind:** one-time. **Automation:** script. **Priority:** must (at least one channel), because without it every alert in this file goes nowhere.

**Pitfalls.** Test both directions at setup and once a month (a "heartbeat" message). Notifications that stop arriving look exactly like "all fine". Area 6 should also run a dead-man's switch that alerts when the heartbeat is missing.

---

## 22. unattended-upgrades mail reports

**What and why.** unattended-upgrades can email its own run report. It needs a mail sender and does nothing else to deliver.

**How** (in `52unattended-upgrades-local`):
```
Unattended-Upgrade::Mail "you@example.com";
Unattended-Upgrade::Sender "vps1@example.com";
Unattended-Upgrade::MailReport "only-on-error";   // or "on-change" or "always"
```
- Mail is sent only if `Mail` is set. It uses `/usr/sbin/sendmail` if present, otherwise `/usr/bin/mail` (code checked locally; `msmtp-mta` satisfies this).
- `MailReport`: `always` (every run), `on-change` (default: when something was installed, kept back or removed), `only-on-error`.
- `Sender` defaults to `root`. Set it to the address the SMTP account may send as.
- When `Mail` is not set and a package is skipped because of a conffile prompt, the message goes only to stdout or the log. One more reason for item 6.

**Kind:** ongoing. **Automation:** built-in (after item 21 option A). **Priority:** recommended if email is used. Otherwise rely on item 23.

**Trade-off.** In the current patch volume, `on-change` mails almost every day, and people stop reading daily mails. Use `only-on-error`, plus the weekly summary from item 23.

---

## 23. Daily/weekly patch health report script

**What and why.** No standard package checks the whole chain (lists refreshed → upgrades installed → services restarted → reboot done → nothing outside apt is stale → release not near end of life). A small script does it, and Jerry installs it as a systemd timer.

**What the script checks (daily, after the upgrade window, e.g. 05:00):**
1. Stamp ages in `/var/lib/apt/periodic/` (item 12): alert if over 3 days.
2. Last unattended-upgrades log block: `ERROR`, `failed`, `conffile prompt`, `kept back`.
3. Pending security updates: `apt list --upgradable` filtered for `-security`. Alert if any is older than 2 days.
4. Reboot pending longer than 1 day: `/var/run/reboot-required`, running vs. newest kernel, `needrestart -b` `KSTA` ≥ 2.
5. Services still using old libraries: `needrestart -b | grep NEEDRESTART-SVC`.
6. `systemctl --failed` (shared with area 6).
7. Ubuntu: `pro cves --fixable` count. Debian: `debsecan --suite <codename> --only-fixed --format packages`.
8. Xray installed vs. latest version (item 19).
9. New `*.dpkg-dist` / `*.ucf-dist` files in `/etc` (item 6).
10. Days to end of life (item 15): alert at 365, 180, 90 and 30.

Daily: send only when something is wrong. Weekly (e.g. Monday): send a short "all OK" summary with the numbers. That doubles as a heartbeat.

**How (units):**
```
# /etc/systemd/system/patch-report.service
[Unit]
Description=Patch health report
After=apt-daily-upgrade.service
[Service]
Type=oneshot
ExecStart=/usr/local/sbin/patch-report

# /etc/systemd/system/patch-report.timer
[Unit]
Description=Daily patch health report
[Timer]
OnCalendar=*-*-* 05:00
RandomizedDelaySec=10m
Persistent=true
[Install]
WantedBy=timers.target
```
`systemctl daemon-reload && systemctl enable --now patch-report.timer`

**Alternative:** run all the checks from Jerry on the laptop over SSH (`ssh vps "sudo /usr/local/sbin/patch-report --json"`). The laptop then holds the notification secrets. But the checks only run when the laptop is on, so a server-side timer is more "set and forget".

**Kind:** ongoing. **Automation:** script or timer (daily, with a weekly summary). **Priority:** recommended. It is the piece that turns "automatic" into "automatic and verified".

---

## 24. "Patch now" command for urgent advisories

**What and why.** When a critical, exploited bug in an exposed component comes out (KEV listing, regreSSHion-class), waiting up to a day or two for the timers is too slow. Jerry should have one command that applies updates immediately and reports.

**How.**
```sh
ssh vps 'sudo sh -c "apt-get update && unattended-upgrade -v && needrestart -r a -q; \
  [ -f /var/run/reboot-required ] && echo REBOOT-REQUIRED; needrestart -b | grep KSTA"'
# if REBOOT-REQUIRED or KSTA>=2 and you are ready:  ssh vps 'sudo systemctl reboot'
```
Ubuntu alternative for a known CVE: `pro fix CVE-YYYY-NNNNN` (item 17).

**Kind:** ongoing (on demand). **Automation:** human-triggered (Jerry command). **Priority:** recommended.

---

## 25. What stays a human job, and how often

| Task | How often | Trigger |
|---|---|---|
| Decide the update policy (origins, reboot time, auto vs. notify for Xray) | Once, review yearly | Setup |
| Read the weekly patch summary; act on red lines | Weekly, about 2 minutes | Item 23 |
| Update Xray after a release notice (one Jerry command, then test) | When notified (often monthly or more) | Item 19 |
| Skim security news for exposed components (OpenSSH, Xray, kernel, KEV list) | Weekly or on alert | Items 17/18 |
| Handle `*.dpkg-dist` config merges, kept-back packages, failed runs | When reported | Items 6/12 |
| Check a box that did not come back after an automatic reboot (web console) | Rare, on alert | Item 8 + area 6 |
| Confirm notifications still arrive (heartbeat) | Monthly | Item 21 |
| Re-check the non-apt inventory | Quarterly | Item 20 |
| Plan the major release upgrade or rebuild | About every 2 to 4 years; start at 365 days before EOL | Item 15/16 |
| Renew or rotate secrets used by notifications and Pro token | Yearly or when leaked | Items 13/21 |

---

## Order of steps (for Jerry)

1. Check the virtualization type and kernel metapackage (item 1). Check the security sources (item 2).
2. Run the first full upgrade (item 3). **Do not reboot yet** unless area 1's access (user, key, sudo) is confirmed to work. Then reboot with the web console open.
3. Install/enable unattended-upgrades (item 4) and needrestart (item 10, Debian). Write `52unattended-upgrades-local` (items 5 to 8, 22) and the timer drop-ins (item 9).
4. Run `unattended-upgrade --dry-run --debug` and `needrestart -r l` (item 12). Fix anything they report.
5. Set up the notification channel (item 21) and test it. Then install `patch-report` (item 23) and the Xray version check (item 19, after area 5 installed Xray).
6. Ubuntu, optional: `pro attach` for ESM and Livepatch (items 13/14).
7. Record the end-of-life date (item 15) and the non-apt inventory (item 20).

Lock-out risks in this area: a reboot before SSH access is confirmed; an in-place release upgrade over SSH without tmux or console (the Debian release notes warn about OpenSSH); a new kernel that does not boot (needs the web console); a firewall or Xray unit that does not start after reboot (areas 2/5).

---

## Sources (consolidated)

Official docs and data:
- Ubuntu Server docs, Automatic updates: https://ubuntu.com/server/docs/how-to/software/automatic-updates/
- Ubuntu release cycle: https://ubuntu.com/about/release-cycle
- Ubuntu 26.04 release notes: https://documentation.ubuntu.com/release-notes/26.04/ and summary for LTS users: https://documentation.ubuntu.com/release-notes/26.04/summary-for-lts-users/
- Ubuntu 26.04 release announcement: https://lists.ubuntu.com/archives/ubuntu-announce/2026-April/000323.html
- Upgrades 24.04 → 26.04.1 enabled: https://discourse.ubuntu.com/t/upgrades-from-ubuntu-24-04-lts-to-ubuntu-26-04-1-lts-now-enabled/88502 ; https://www.omgubuntu.co.uk/2026/09/ubuntu-2604-upgrades-live-2404
- needrestart changes in 24.04: https://discourse.ubuntu.com/t/needrestart-changes-in-ubuntu-24-04-service-restarts/44671
- Livepatch supported kernels: https://ubuntu.com/security/livepatch/docs/client/reference/platform/supported-kernels/
- Ubuntu Pro free personal tier: https://ubuntu.com/blog/ubuntu-pro-beta-release ; https://ubuntu.com/pro
- Ubuntu Security Notices: https://ubuntu.com/security/notices ; RSS https://ubuntu.com/security/notices/rss.xml
- Debian trixie release info: https://www.debian.org/releases/stable ; errata: https://www.debian.org/releases/trixie/errata.en.html ; release notes: https://www.debian.org/releases/trixie/release-notes.en.txt
- Debian bookworm info: https://www.debian.org/releases/bookworm/index.html ; LTS handover: https://www.debian.org/News/2026/20260712.en.html
- Debian security: https://www.debian.org/security/
- unattended-upgrades upstream: https://github.com/mvo5/unattended-upgrades (incl. `data/50unattended-upgrades.Debian`, `setup.py`, `kernel/postinst.d/unattended-upgrades`)
- XTLS/Xray-install: https://github.com/XTLS/Xray-install
- Local package files read on 2026-12-18 from archive.ubuntu.com: `unattended-upgrades 2.9.1+nmu4ubuntu1` (noble) and `2.12ubuntu9` (resolute), `needrestart 3.6-7ubuntu4.6` and `3.11-1ubuntu2`, `apt 2.8.4ubuntu0.1` (`apt.systemd.daily`, timers, apt.conf(5)), `openssh-client 1:9.6p1-3ubuntu13.20`, `sudo 1.9.15p5-3ubuntu5.24.04.5`, `ubuntu-pro-client 38ubuntu0~24.04`, `debsecan 0.4.20.1`, `distro-info-data 2026.10.12`, resolute `Packages` index (ubuntu-server Recommends).

AI and vulnerability trend reports:
- Anthropic, Mythos Preview: https://www.anthropic.com/research/mythos-preview
- Anthropic, Project Glasswing update: https://anthropic.com/research/glasswing-initial-update
- Google GTIG 2025 zero-day review: https://cloud.google.com/blog/topics/threat-intelligence/2025-zero-day-review/
- CSA Labs, AI-accelerated discovery and patch debt: https://labs.cloudsecurityalliance.org/research/ai-accelerated-vuln-discovery-systemic-patch-debt-v1-0-csa-s/
- Help Net Security on FIRST's 2026 forecast: https://www.helpnetsecurity.com/2026/06/15/first-2026-cve-forecast/
- VulnCheck (headlines only): https://www.vulncheck.com/blog/state-of-exploitation-2026 ; https://www.csoonline.com/article/4031603/32-of-exploited-vulnerabilities-are-now-zero-days-or-1-days.html ; https://www.infosecurity-magazine.com/news/zeroday-exploits-surge-vulncheck
- Secondary: https://pivotnews.ai/security/nearly-40-000-cves-published-in-first-half-of-2026-as-ai

CVE examples:
- Copy Fail CVE-2026-31431: https://thehackernews.com/2026/05/cisa-adds-actively-exploited-linux-root.html
- 2026 kernel KEV additions (headline only): https://thehackernews.com/2026/09/cisa-flags-three-linux-kernel.html
- CVE-2026-35414 OpenSSH: https://www.csa.gov.sg/alerts-and-advisories/alerts/al-2026-045/
- CVE-2025-6018/6019: https://blog.qualys.com/vulnerabilities-threat-research/2025/06/17/qualys-tru-uncovers-chained-lpe-suse-15-pam-to-full-root-via-libblockdev-udisks
- regreSSHion CVE-2024-6387: details from own knowledge (Qualys advisory, 2024-07-01); Ubuntu fix date from the local changelog.

Not verified this session (stated as own knowledge in the items): `do-release-upgrade` port 1022 behaviour, `/run/nologin` 5 minutes before scheduled shutdown, snap refresh frequency, outbound port 25 blocking, GitHub API rate limit, `xray version` output format, the `--version` flag of the Xray installer, KernelCare, whether official Debian cloud images ship unattended-upgrades enabled.
