# 07: Network configuration, DNS, IPv6, local addresses, outgoing traffic (round 2)

Topic 7 of the round-2 deep dive. Scope: a dedicated VPN box with Xray on port 443, set up once by a tool over SSH. Releases: Ubuntu 24.04, Ubuntu 26.04, Debian 13, Debian 12. Date: 2026-12-22.

**Labels.** Every fact carries one of these:

- **lab-tested**: I ran it here, or another topic did (then the topic is named).
- **verified**: read in the source named next to it (a link, or a file in the official cloud image).
- **own knowledge**: not checked in this session.
- **inference**: my conclusion from facts with one of the labels above.

**The lab.** Private copies of the official Ubuntu 24.04 and 26.04 cloud images (December 2026) in their own network namespaces on one machine. Real programs from the images: systemd-networkd and systemd-resolved 255.4 and 259.9, netplan, ufw, apt. Xray v26.11.9. A small DHCP server, DNS server and web server of my own played the provider and the internet. Every test ran on both releases and gave the same result, unless a line says otherwise. Two limits: the sandbox kernel has **no IPv6**, and systemd was not the first process, so there was no real boot. What needs a real server is listed in "Not done / needs a live test".

## Summary for the report

1. **Never touch the network configuration.** cloud-init writes one file at the first boot. After that netplan and systemd-networkd do the work alone. With cloud-init absent, a new address, DNS server and MTU from the provider arrived at the next DHCP renewal, and after a DHCP outage everything came back by itself (lab-tested). So switching cloud-init off (topic 5) costs nothing here. The tool only reads.
2. **Leave DNS alone.** The system resolver with the provider's servers follows the provider, needs no care and adds no third party. No `dns` section in the Xray config. No `DNS=` or `FallbackDNS=` (the fallback never steps in, lab-tested). No unbound.
3. **LLMNR settled:** Ubuntu builds it off, Debian 12 and 13 build it on (topic 19 is right, topic 2 is not). It opens port 5355 on all addresses. One small file closes it. Ubuntu needs nothing.
4. **IPv6: take what the provider delivers, let ufw cover it, never switch it off.** Round 1's `disable_ipv6` file does not last: systemd-networkd switches IPv6 on again. Broken IPv6 costs Xray 300 ms per new connection. `ForceIPv4v6` in the Xray config avoids that.
5. **Local addresses.** Xray refuses loopback, private and metadata addresses to VPN users by itself. One gap: the server's own public address. A port that ufw closes to the world is open to every VPN user there (lab-tested). One Xray rule closes it (nice to have). It must leave out the SSH port, or an admin whose VPN is on cannot log in. If the tool's own SSH session runs through this VPN, a restart of Xray kills it (lab-tested). So check first.
6. **Outgoing traffic.** ufw's outgoing rules also cover the proxy (lab-tested). Item 4.21 (block port 25) is settled as "rec": one line. Large providers block 25 anyway, cheap ones often do not. A general filter for outgoing traffic is overkill and breaks the VPN.
7. **MTU, ping, drop, host name, `/etc/hosts`, reverse DNS:** do nothing, the defaults are right.
8. **Checks:** one read-only block (section 10). The interface must be `configured`. `configuring` means half-configured, typically IPv6, and delays parts of each boot by two minutes. Before Xray runs, "connection refused" on 443 proves that the way is open. A timeout means a firewall in front of the server.

**Statement 1, "the setup must not become a liability".** Every resolver, test site or name that a tool writes into its servers is the same for all its users and can die on any day. So the tool writes none: no public DNS service, no address-lookup site, no host name. The only address it stores is the server's own. An attacker who reads the code learns nothing from this topic.

**Statement 2, "set up once, then forgotten".** The defaults follow the provider by themselves. Each hand-made network or DNS setting needs a human on the day the provider changes something. Failed tests must never change anything: a slow minute would become a permanent fault. Only five small settings remain (section 11).

## Corrections to round 1

- Round 1 (05-network-xray-runtime.md, item 5.09; 00-checklist.md, item 6.8) said: if IPv6 is broken, switch it off with `/etc/sysctl.d/99-zz-ipv6-off.conf` (`disable_ipv6 = 1`) | Correct: this does not last on servers with netplan. systemd-networkd writes `disable_ipv6 = 0` for every interface it sets up with IPv6, and netplan always asks for an IPv6 link-local address. Leave the system alone and let Xray prefer IPv4 | Source: [networkd-sysctl.c, v255, lines 15-25][nd255], [v259, lines 259-270][nd259], [NEWS, version 243][news]; netplan output, lab-tested
- Round 1 (05-network-xray-runtime.md, item 5.09) said: `domainStrategy` may not cover every internal connection, "not verified for the REALITY target connection" | Settled: it does not cover it. REALITY calls its target with a plain Go dialer | Source: [reality/config.go, lines 17-20][realitycfg]
- Round 1 (05-network-xray-runtime.md, item 5.08; 00-checklist.md, item 6.7) said: `accept_ra=0` removes automatic IPv6 after the next reboot | Correct only where ifupdown sets up the network. systemd-networkd always switches the kernel's own code off and reads router advertisements itself. The sysctl then changes nothing | Source: systemd.network(5), `IPv6AcceptRA=`: "always disabled, regardless of this setting"; [networkd-sysctl.c, v255, lines 133-147][nd255]
- Round 1 (04-system-basics.md, item 1) said: with broken IPv6 "apt and curl may hang on IPv6 first", so make apt use IPv4 | Correct: apt starts the next address after 250 ms, since version 1.6. No `ForceIPv4` file is needed | Source: `methods/connect.cc` of apt 2.8.4ubuntu0.1 (line 459) and 3.2.2ubuntu0.1 (line 460); changelog of apt 1.6~alpha6
- Round 1 (04-system-basics.md, item 9; 00-checklist.md, item 5.8) said: the host name needs a line in `/etc/hosts`, or `sudo` complains and waits for DNS | Correct only without systemd-resolved. Where it runs, it answers the server's own name itself and asks nobody. The Ubuntu images ship without such a line | Source: lab-tested; systemd-resolved.service(8), "Synthetic records"
- Round 1 (02-firewall-bruteforce.md, item F16) said: Debian usually does not run systemd-resolved, and "LLMNR off" is a step for any server | Correct: the official Debian images run it (topic 19), and LLMNR is on there. On Ubuntu it is off already | Source: `debian/rules` of systemd 257.4, 257.9, 259.5 and 263; lab-tested (section 3)
- Round 1 (02-firewall-bruteforce.md, item F29) said: ports 465 and 587 "still work" when 25 is blocked | Not everywhere. DigitalOcean blocks 25, 465 and 587, Hetzner blocks 25 and 465, Akamai restricts all three for some accounts. Mail programs of VPN users can fail there | Source: [DigitalOcean][do-smtp], [Hetzner][hetzner-faq], [Akamai][akamai-mail]
- Round 1 (02-firewall-bruteforce.md, item F5) said: "Drop everything inbound that no rule allows" | Incomplete: this does not hold for VPN users. They reach closed ports through the server's own public address, over `lo` | Source: lab-tested (section 5)

Unverified claims of round 1 that I confirmed:

- Round 1 (02-firewall-bruteforce.md, item F29) said (own knowledge): many providers block port 25 by default | Confirmed for Hetzner, DigitalOcean, Vultr, Oracle, AWS Lightsail and, in part, Akamai | Source: section 6
- Round 1 (05-network-xray-runtime.md, item 5.09) said (own knowledge): cloud images override the IPv6 privacy addresses in `/etc/sysctl.d/99-cloudimg-ipv6.conf` | Confirmed: `use_tempaddr = 0` for `all` and `default` in both images. systemd-networkd writes the same value | Source: the file in both images; [networkd-sysctl.c][nd255]
- Round 1 (04-system-basics.md, item 15) said: with the network part of cloud-init off, a DHCP network keeps working | Confirmed | Source: lab-tested (section 1)
- Round 1 (05-network-xray-runtime.md, item 5.09) said: Go prefers IPv6, tries IPv4 after 300 ms and ignores `/etc/gai.conf` | Confirmed for TCP. For UDP to a name Xray takes an IPv4 address when there is one | Source: [Go, net/dial.go][godial], [system_dialer.go][sysdialer], [Go, net/ipsock.go][goipsock]
- Round 1 (00-checklist.md, items 4.5 and 4.11) said: `IPV6=yes` is the default, and ufw's ICMPv6 rules are needed | Confirmed | Source: `/etc/default/ufw` and `/etc/ufw/before6.rules` in both images

## Checklist rows

1.4 | Read-only network facts: default route, addresses, link state, resolver, DNS works, MTU | must | once | script | command (block in section 10) | lab-tested | Read first, change nothing. Later steps use the result.
4.5 | `IPV6=yes` in `/etc/default/ufw` | must | once | built-in | nothing | verified | Default in both Ubuntu images. Never `no`: ufw then drops all IPv6 silently, outgoing too.
4.7 | Port 443 is reachable from the admin's machine | must | once | script | command: TCP connect from the admin's machine | lab-tested | "Refused" before Xray runs = way open. Timeout = the provider's firewall or the admin's network drops it.
4.11 | Keep ufw's ICMP and ICMPv6 rules | must | once | built-in | nothing | verified | ufw ships the full list of RFC 4890. Only a hand-written firewall must repeat it.
4.13 | LLMNR and mDNS off (Debian only) | rec | once | built-in | file `/etc/systemd/resolved.conf.d/90-local.conf` with `[Resolve]`, `LLMNR=no`, `MulticastDNS=no` | lab-tested | Write it when port 5355 is open. Ubuntu needs nothing.
4.21 | Block outgoing TCP port 25 | rec | once | built-in | command: `ufw reject out 25/tcp` | lab-tested | Also stops connections opened by the proxy. Cheap insurance where the provider leaves 25 open. Leave 465 and 587 open: mail programs of the users need them.
5.8 | Host name and `/etc/hosts` | opt | once | human | nothing | lab-tested | systemd-resolved answers the own name. If you rename the server: a neutral name, because the provider's DHCP server gets it.
6.7 | `accept_ra=0` | opt | once | script | nothing | verified | Do not write it. No effect under systemd-networkd, and it cuts off IPv6 under ifupdown.
6.8 | IPv6: keep what the provider delivers | must | once | script | nothing | verified | Never switch it off, and never because a test failed. The `disable_ipv6` sysctl does not last anyway.
NEW | Never edit the network configuration, never run `netplan apply` or `netplan try` | must | once | script | nothing | lab-tested | The server follows the provider without cloud-init. Every repair by a tool can cut the only way in.
NEW | Use the system resolver as it is. No `dns` section with an outside service in the Xray config | must | once | script | nothing | lab-tested | Same result as topic 18. An outside service is one more account that can end.
NEW | No DNS settings of our own: no `DNS=`, `FallbackDNS=`, `DNSOverTLS=`, no unbound | rec | once | script | nothing | lab-tested | `FallbackDNS=` never steps in while the interface has a server. Encrypted DNS hides little, because the provider sees the traffic itself.
NEW | Name lookup works before the first apt run | must | once | script | command: `getent ahosts <archive host>`, three tries | lab-tested | Stop with a clear message. Never repair `/etc/resolv.conf`.
NEW | Interface state is `configured` | rec | once | script | command: `networkctl list --no-legend` | lab-tested | `configuring` = something in the provider's file cannot be set up, mostly IPv6. IPv4 works, but parts of each boot wait two minutes. Report it, repair nothing.
NEW | Xray prefers IPv4 for names | rec | once | built-in | Xray config: `"sockopt": {"domainStrategy": "ForceIPv4v6"}` on the outbound | lab-tested (IPv4), verified (source) | Makes a broken IPv6 harmless. Not on servers without IPv4.
NEW | Private, link-local and IPv6 metadata ranges closed for Xray's unit | rec | once | built-in | lines for the unit's drop-in (section 5; owners: topics 8 and 20) | lab-tested for IPv4 (topic 8 notes), IPv6 needs a live test | Second wall behind Xray's own rule. A box-wide rule would break cloud-init.
NEW | VPN users cannot reach the server's own public address | opt | once | built-in | Xray config: `finalRules`, action `block`, the server's address, all ports except SSH | lab-tested | ufw does not cover this way in. Matters when something besides sshd ever listens. Without the exception SSH hangs for an admin whose VPN is on.
NEW | The tool's SSH session does not run through this server's own VPN | must | ongoing | script | command: first field of `$SSH_CONNECTION` against the third field and the dialled address | lab-tested | Same = VPN is on. A restart of Xray then kills the session and the step in the middle. Ask the admin to switch the VPN off.
NEW | No password, key or token in the provider's user data | must | once | human | nothing | verified | It stays readable at the metadata address for the life of the server.
NEW | Is the server behind NAT? | rec | once | script | command: third field of `$SSH_CONNECTION` against the address that the admin's machine dialled | own knowledge, needs a live test | Different = NAT. Use the dialled address in client links, never bind Xray to it.
NEW | General filter for outgoing traffic | opt | once | script | nothing | lab-tested | Overkill, do not do it. "Deny outgoing" stops the proxy at once, lists of mirror addresses go stale and stop the updates.
NEW | MTU | opt | once | built-in | nothing | lab-tested | The image takes the provider's MTU from DHCP. The safety net is `tcp_mtu_probing` (item 6.2, topic 6).
NEW | Reverse DNS name | opt | once | human | nothing | own knowledge | Leave the provider's default. A name of your own links the server to you.
NEW | `"routeOnly": true` in Xray's sniffing | opt | once | human | Xray config value | lab-tested | The server then looks up no site names, so the provider's resolver sees none. The price: wrong answers of the user's own DNS are no longer corrected.

## 1. Who configures the network, and what happens without cloud-init?

### Takeaway

cloud-init translates the provider's data into one file at the first boot. From then on it is not needed: netplan reads the file at every boot, systemd-networkd sets up the interface and follows the provider's DHCP server. "The tool never edits the network configuration" is the right rule. It has no exception for a setup tool.

### Cited Findings

**Who writes what**

| Release | Writer at the first boot | File | What reads it at every boot | Runs the network |
|---|---|---|---|---|
| Ubuntu 24.04 | cloud-init 26.2 | `/etc/netplan/50-cloud-init.yaml` (0600) | netplan's systemd generator | systemd-networkd 255 |
| Ubuntu 26.04 | cloud-init 26.2 | the same | generator, plus `netplan-configure.service` | systemd-networkd 259 |
| Debian 13, official image | cloud-init 25.1.4 | the same | netplan's generator (1.1.2) | systemd-networkd 257 |
| Debian 12, official image | cloud-init 22.4.2 | the same | netplan's generator (0.106) | systemd-networkd 252 |
| Debian template with ifupdown | cloud-init or the panel | `/etc/network/interfaces.d/50-cloud-init` or `/etc/network/interfaces` | `networking.service` | ifupdown |
| Akamai (Linode), "Network Helper" on | the provider, from outside, at every boot | Ubuntu: `/etc/systemd/network/05-eth0.network`. Debian: `/etc/network/interfaces`, `/etc/resolv.conf` | systemd-networkd or ifupdown | the same |

Sources: files of both Ubuntu images, verified. Debian: topic 19 notes and the program versions named there. Order of writers in cloud-init: Ubuntu `netplan, eni, sysconfig`; Debian 13 `netplan, eni, networkd` ([cloud.cfg.tmpl 25.1.4][ci-tmpl-25]); Debian 12 has no list of its own, so the default order applies: `eni` first, but only if ifupdown is installed ([renderers.py 22.4.2][ci-rend-22]), verified. Akamai: [Network Helper][akamai-helper], verified: "any configuration changes will be overwritten on the next system boot".

- In both Ubuntu images `/etc/netplan` is empty before the first boot. verified
- 26.04 has an extra unit for netplan (`netplan-configure.service`, verified). Its initial boot image also brings the link up early (topic 23 notes).
- A second file in `/etc/netplan` with a mistake (a tab, an unknown key, an impossible address) is skipped with a message, and the provider's file still counts. lab-tested, both releases. So the danger is not a broken file but a well-formed file with a wrong value.
- netplan's result lies in `/run/systemd/network/10-netplan-<if>.link` and `.network`. It is made new at every boot, without cloud-init. lab-tested

**What the file looks like at each provider.** I fed the sample data of cloud-init's own tests into cloud-init 26.2 and ran netplan on the result. Same output on 24.04 and 26.04. lab-tested

| Provider | IPv4 | IPv6 | DNS servers | Follows a change by the provider? |
|---|---|---|---|---|
| Hetzner | DHCP | one fixed address of the /64, route over `fe80::1` with `on-link` | IPv4 from DHCP, IPv6 fixed in the file | IPv4 yes, IPv6 no |
| DigitalOcean | fixed, all of it: public, internal and private address | fixed address and route | fixed: 67.207.67.2, 67.207.67.3 | no |
| Vultr | DHCP | router advertisement and DHCPv6 | from DHCP | yes |
| AWS style, and the fallback without data | DHCP | DHCPv6 | from DHCP | yes |
| OpenStack style (OVH and others) | DHCP or fixed | fixed, often a single `/128` with a gateway outside of it | fixed in the file or from DHCP | IPv4 with DHCP yes, the rest no |

- Every file is bound to the MAC address of the card (`match: macaddress`). lab-tested
- These are upstream samples, not copies of live servers. A provider can change its data any day.

**The network without cloud-init.** I started the real systemd-networkd with the file that netplan makes. No cloud-init was running. A small DHCP server played the provider (lease of 16 seconds, to save time). lab-tested, 24.04 and 26.04

| Event at the provider | What the server did |
|---|---|
| New address, new DNS server, new MTU | took over all three at the next renewal (half of the lease time) |
| DHCP server silent for longer than the lease | address and default route removed, the server is offline |
| DHCP server answers again | everything back within seconds, without help |
| File bound to the MAC address of another card (a copy of the disk on another server) | interface `unmanaged`, no address at all |
| No answer from DHCP at boot | state `configuring`, no address, it keeps asking |

**Which provider events matter later?**

| Event | Without cloud-init | Needed for this box? |
|---|---|---|
| Provider renumbers, DHCP server | followed | yes, works |
| Provider renumbers, fixed address | not followed. With cloud-init on it would be only on providers that rewrite the file at every boot: Hetzner, Scaleway, GCE and Azure in 26.2 (topic 5 notes) | rare; rebuild |
| IPv6 added later in the panel | Hetzner: you must add it on the server yourself ([FAQ][hetzner-faq], verified). With SLAAC it appears by itself | no |
| Extra network card, private network | not set up | no |
| Floating or reserved address | Hetzner: by hand on the server. DigitalOcean: works, it goes through the internal address (own knowledge) | no |
| Move to other hardware at the same provider | nothing changes, card and address stay (own knowledge) | – |
| Disk restored onto a new server | no network, because of the MAC address (topic 18 notes) | run the setup again instead |

**What happens when a tool "repairs" the network.** Hiddify's installer ran a DNS check at boot, before the network was up. The check failed, and the script rewrote the network configuration of a working server (topic 16 notes, from the project's own commit text).

### Inferences

- Topic 5's plan (switch cloud-init off after the first boot) is safe for the network. What you lose is only the pick-up of new cards and new fixed addresses.
- The rule has a second reason: the network file is the one file whose mistakes cut off the tool itself. The way back is the provider's console.
- `netplan try` is no way out. It wants a key press, and when the terminal goes away it dies and reverts nothing (topic 17 notes, lab-tested there).

### Gaps

- A real provider event (new address on a running server) was not seen. See live test 6.
- ifupdown was not run.

## 2. DNS: who looks up names on this server, and which resolver is right?

### Takeaway

Keep the system resolver with the provider's servers, option (a). Set nothing. It is the only option that repairs itself when the provider changes its servers. All others add a program, an account or a fixed address, and each of these can end one day while every check on the server stays green.

### Cited Findings

**How it works on the images.** `/etc/resolv.conf` is a link to systemd-resolved's file and names only `127.0.0.53`. systemd-resolved gets the provider's servers from systemd-networkd, per interface. Both Ubuntu images and the official Debian images work this way (verified in the images; Debian: topic 19 notes). Debian servers from the ISO installer or from ifupdown templates have a plain `/etc/resolv.conf` with the provider's servers (topic 19 notes).

**Who depends on it**

| Program | Names it looks up | When DNS is dead |
|---|---|---|
| apt, unattended-upgrades | mirror and security archive | updates wait, the next run tries again (topic 3 and 18 notes) |
| chrony (26.04), timesyncd (24.04, Debian) | time servers | the clock runs on by itself for weeks (own knowledge) |
| Xray, REALITY | the target's name, **for every new client connection** | every client fails |
| Xray, outgoing | every site name that the user's traffic carries | every site by name fails |
| sudo | the own host name | answered inside, see section 8 |

**Who looks up what (lab-tested, Xray 26.11.9).** I counted the questions that arrive at each DNS server.

| Xray config on the server | Site names go to | REALITY target goes to |
|---|---|---|
| no `dns` section | provider's resolver | provider's resolver |
| no `dns` section, `domainStrategy: ForceIPv4v6` | provider's resolver | provider's resolver |
| `dns` with an outside service, `ForceIPv4v6` (Jerry V1) | the outside service only | provider's resolver, and the name of the service itself too |
| `dns` with an outside service, but no `domainStrategy` | **provider's resolver**: the `dns` section is ignored | provider's resolver |
| no `dns` section, sniffing with `"routeOnly": true` or off, the device sends addresses | **nobody** | provider's resolver |

- Phones in tunnel mode usually look names up themselves, through the tunnel, and then send addresses (own knowledge). With normal sniffing (`destOverride`) the server reads the name in the traffic and looks it up **again**. That is why the provider's resolver sees it. lab-tested
- Without `domainStrategy` the outgoing part does not ask Xray's own DNS at all. The default is Go's `LookupIP`, which means the system resolver. verified: [localdns/client.go][localdns], [dialer.go][xdialer]

**The four options**

| | (a) system resolver, provider's servers | (b) systemd-resolved with DNS over TLS to public servers | (c) unbound on the server | (d) `dns` section in Xray with an outside service |
|---|---|---|---|---|
| Who sees the lookups | the provider | the public service. The provider still sees every connection, with its address and mostly its name | the provider can read them on the wire (plain DNS to the whole world) | the outside service, tied to your account ID |
| Upstream disappears | names fail for 0 to 5 s each, back at once when it returns. A new server address from DHCP is taken over | see next table | there is no single upstream | **every site fails** (topic 18 notes) |
| Memory | 13 to 15 MB, there anyway | the same | 18 MB more when idle, before any cache | none |
| Upkeep | none | the addresses in the file go stale | one more network program. 12 package updates on 24.04 so far | the account, the plan, the ID |
| What you write | nothing | one drop-in | package, config, and a switch in systemd-resolved | Jerry V1's `dns` block |
| Check | `getent ahosts <archive host>` | `resolvectl status` shows `+DNSOverTLS` | `unbound-checkconf`, then the same | open a site through the tunnel |
| **Verdict** | **needed, already there** | overkill | overkill | **do not** |

Evidence: behaviour and memory lab-tested (13.2 MB on 24.04, 14.9 MB on 26.04, of which 2.1 and 2.5 MB are private; unbound 1.19.2 idle 18.2 MB, 8.0 MB private). Updates of unbound: version `1.19.2-1ubuntu3.12` in the [Ubuntu archive][ub-unbound], verified. What the provider sees: own knowledge.

**What systemd-resolved does when a server dies (lab-tested, 255.4 and 259.9)**

| Setting | Event | Result |
|---|---|---|
| none (default) | provider's server dies | names fail, 0 to 5 s each. Back at once when it answers |
| `FallbackDNS=<public>` | provider's server dies | **the fallback is not used.** Names fail |
| `DNS=<public>` alone | – | every name goes to **both**, the public server and the provider |
| `DNS=<public>` + `Domains=~.` | public server dies | names fail, although the provider's server is alive |
| the same + `DNSOverTLS=yes`, one server | port 853 dies | 20 s wait, then failure, for each name |
| the same, wrong name in the certificate | – | failure after 20 s. Nobody can pretend to be the server |
| the same, **two** services in `DNS=` | the first one refuses | the second answers at once |
| the same, two services | the first one is silent | one wait of 10 s, then the second is used |
| `DNSOverTLS=opportunistic` | port 853 closed | plain DNS, without a word |

- The manual says the same about the fallback: it "is hence only used if no other DNS server information is known" (resolved.conf(5), verified in the 24.04 image).
- Debian and Ubuntu build systemd-resolved with an empty fallback list. So no public server is ever asked behind your back. verified (`-Ddns-servers=''` in `debian/rules`)

### Inferences

- (b) with two services from two different companies is the only variant of the outside options that survives the end of one service. It is still not worth it here: the provider carries the traffic and sees the names of the sites anyway.
- For a user who wants the provider's resolver to see less, `"routeOnly": true` costs nothing and needs no third party. The price: the site address then comes from the device's own DNS. If that is wrong, the server no longer corrects it. So it is a choice for the user, not a default.
- `domainStrategy: ForceIPv4v6` without a `dns` section is a good default (section 4). It keeps the system resolver.
- A blocklist against advertising is the one real use of (d). Then the VPN depends on that account. Say so at the moment of choosing (same view as topic 18).

### Gaps

- No real provider resolver was tested. How often they fail is not known to me.
- How Xray behaves with thousands of names per minute through `127.0.0.53` was not measured.

## 3. systemd-resolved: which defaults, which ports, and is anything to switch off?

### Takeaway

On Ubuntu nothing. On Debian 12 and 13 one drop-in closes port 5355. Topic 19 is right, topic 2 is wrong.

### Cited Findings

| Setting | Upstream | Ubuntu 24.04, 26.04 | Debian 13 | Debian 12 |
|---|---|---|---|---|
| `LLMNR` | yes | **no** | **yes** | **yes** |
| `MulticastDNS` | yes | no | no (a file switches it off since 257.4-9) | yes in the program, off per interface under systemd-networkd |
| `DNSSEC` | allow-downgrade | no | no | no (own knowledge) |
| `DNSOverTLS` | no | no | no | no |
| `FallbackDNS` | Cloudflare and Google | empty | empty | empty (own knowledge) |
| `DNSStubListener` | yes | yes | yes | yes |
| `Cache` | yes | `no-negative`: "no such name" is not kept | not checked | not checked |

Sources. Upstream: `meson_options.txt` of 257, verified. Ubuntu: `/etc/systemd/resolved.conf` and the drop-ins in both images, and the running program, verified and lab-tested. Debian 13: `debian/rules` in Ubuntu's copies of the shared packaging (257.4-1ubuntu3, 257.9-0ubuntu2, 259.5-0ubuntu3, 263-1ubuntu1), verified. Debian 12: Debian's own file could not be read here. Ubuntu's copy of 252 contains `-Ddefault-llmnr=no` and `-Ddefault-mdns=no`, and its changelog calls both an Ubuntu change (246-2ubuntu1). So Debian's 252 has upstream's `yes` (inference).

**How the contradiction came about.** `debian/rules` has two branches. In the branch for Ubuntu stands `-Ddefault-llmnr=no`. In the branch for Debian the list is empty, so upstream's `yes` applies. Ubuntu's changelog of 256-1ubuntu1 lists "Disable LLMNR by default" under "Dropped changes, included in Debian". That means: Ubuntu's own patch moved into the shared packaging. It does not mean that Debian switched it off. Ubuntu made this change in 2018 (LP #1739672) and has carried it since. verified

**Which ports are open?** I ran the programs of 24.04 and 26.04 as shipped, and then with Debian's built-in value. lab-tested

| Configuration | Open ports |
|---|---|
| Ubuntu as shipped | `127.0.0.53%lo:53` and `127.0.0.54:53`, UDP and TCP. Nothing else |
| `LLMNR=yes`, as built in on Debian | the same, plus **`0.0.0.0:5355` UDP and TCP** |
| `LLMNR=yes` and `MulticastDNS=yes` | the same, plus `0.0.0.0:5353` UDP |
| plus the drop-in below | as Ubuntu |

- A machine on the same network could open TCP 5355. With ufw's "deny incoming" it is closed from outside. lab-tested (first half), topic 2 notes (second half)
- ufw lets multicast DNS in (`224.0.0.251:5353`, `ff02::fb:5353`), whatever your rules say. verified: `before.rules` and `before6.rules` in both images. So mDNS should be off on a server, not only firewalled.
- A blog post of October 2025 describes the same open TCP port 5355 on a server, with the same cure. It does not name the distribution ([post][xway]).

**The drop-in, for Debian**

```
# /etc/systemd/resolved.conf.d/90-local.conf   root:root 0644
[Resolve]
LLMNR=no
MulticastDNS=no
```

- Then `systemctl restart systemd-resolved`. Lookups pause for a moment.
- Check: `ss -Hltun 'sport = :5355 or sport = :5353'` prints nothing. `resolvectl status` shows `-LLMNR -mDNS`.
- Undo: delete the file, restart the service. Time: seconds. Order: any time after the first login, best before the listening audit (4.13).
- Write it only if the service exists. On Ubuntu it does no harm and no good.

**The stub listener stays on.** `/etc/resolv.conf` points at it. It listens only on loopback, and Xray refuses loopback addresses to VPN users (section 5). Switching it off is the usual first step of "how to install another DNS server" guides. This box needs none.

### Inferences

- LLMNR on a server with a public address is worth little to an attacker: the protocol works only inside one network segment, and the program answers with the server's own name. The reason to close it is the simple one: a port that nobody needs is one less program part that can have a bug.

### Gaps

- Whether the official Debian images carry their own file against LLMNR is not known. The image project has an open topic with that title (topic 19 notes). Live test 5.

## 4. IPv6: keep it, switch it off, or only cover it?

### Takeaway

Take what the provider delivers. Make sure that the firewall covers it, which ufw does by default. Never switch IPv6 off: the usual sysctl does not last, and the test that "proves" a broken IPv6 can fail for other reasons. If IPv6 is broken, let Xray prefer IPv4. That is one word in its config and touches nothing else.

### Cited Findings

**How it arrives**

| Provider | Form | Evidence |
|---|---|---|
| Hetzner | a /64, always. "The first available address is automatically assigned". IPv6 added later must be set up on the server | [FAQ][hetzner-faq], verified; sample data, lab-tested |
| DigitalOcean | fixed address and gateway in the file, only if chosen for the server | sample data, lab-tested; "chosen": own knowledge |
| Vultr | router advertisement (SLAAC) and DHCPv6 | sample data, lab-tested |
| Akamai (Linode) | SLAAC, set up by Network Helper | [Network Helper][akamai-helper], verified |
| OVH VPS | one address, usually as `/128`. The gateway lies outside, so an extra route to the gateway is needed. "By default, only IPv4 is configured", newer systems have IPv6 set up | [guide of 2026-01-05][ovh6], verified |
| AWS, Oracle | DHCPv6, one address, off until you switch it on | rendering of cloud-init, lab-tested; the rest own knowledge |
| Contabo | a /64, "already preconfigured but on some servers IPv6 still needs to be activated", with their command `enable_ipv6` and a restart | [help page][contabo6], verified |

**What the images set**

- netplan always writes `LinkLocalAddressing=ipv6`, even when the provider delivers no IPv6. So every netplan server has at least a link-local address. lab-tested (rendered files)
- Router advertisements: systemd-networkd reads them itself and writes `accept_ra=0` for the kernel. A value of `accept_ra` in `/etc/sysctl.d` changes nothing. verified: systemd.network(5), "always disabled, regardless of this setting"; [networkd-sysctl.c, v255][nd255]
- Temporary (privacy) addresses are off: `/etc/sysctl.d/99-cloudimg-ipv6.conf` in both Ubuntu images sets `use_tempaddr = 0`, and systemd-networkd writes 0 too. That is right for a server. verified

**What breaks when IPv6 is only half there**

| Fault | What you see | Evidence |
|---|---|---|
| an address, but no default route | programs get an error at once and take IPv4. No delay | own knowledge |
| address and route are there, but packets vanish | apt: 250 ms more per connection. Xray with the default `AsIs`: 300 ms more per TCP connection to a site with both. The REALITY target: 300 ms more per client connection, if the target has IPv6 | verified in source: apt `connect.cc`, [Go dial.go][godial], [reality/config.go][realitycfg] |
| the same, and the user's device asks for an IPv6 address directly | this connection waits up to 16 s, then fails. The device then takes IPv4 | verified: timeout in [system_dialer.go][sysdialer]; the second half own knowledge |
| the route in the provider's file cannot be set (gateway outside the network, `on-link` missing) | IPv4 works, but the interface stays `configuring`. `systemd-networkd-wait-online` runs into its time limit at every boot (120 s by default) and counts as a failed unit. Everything that waits for `network-online.target` starts two minutes late, for example `apt-daily.service` and cloud-init's config stage. sshd and Xray do not wait for it | lab-tested with IPv4 addresses of the same shape (limit set to 12 s); the code is the same for both ([networkd-route-util.c, line 124][ndroute], verified); who waits: unit files of both images, verified |
| the firewall drops ICMPv6 | works at first, then dies: the neighbour and router messages no longer arrive | own knowledge |

**Why the `disable_ipv6` sysctl is a trap**

1. It does not last. systemd-networkd writes `disable_ipv6 = 0` for each interface that has an IPv6 link-local or fixed address in its config ([v252][nd252], [v255][nd255], [v257][nd257], [v259][nd259], verified). The release notes say it openly: "systemd-networkd will disable the sysctl (enable IPv6) if IPv6 configuration (static or DHCPv6) was found for a given interface" ([NEWS, version 243][news]). netplan always gives it a link-local address (lab-tested). So a file in `/etc/sysctl.d` looks good until the next restart of the network or of the server.
2. That is dangerous together with a firewall that covers only IPv4. The tool believes that IPv6 is gone, writes no rules for it, and after the first reboot IPv6 is back and open (inference).
3. It acts at once and removes "all addresses and routes" ([kernel documentation][ipsysctl], verified). An SSH session over IPv6 dies in that moment.
4. `all` also hits loopback. Programs that listen on `::1` lose their address.

**Other ways to switch it off, and why not**

- `ufw` with `IPV6=no` does not mean "no rules for IPv6". ufw then drops **all** IPv6, incoming, outgoing and forwarded, and leaves only loopback. verified: `/usr/lib/ufw/ufw-init-functions`, lines 142 to 154. Outgoing packets vanish silently, so every site with IPv6 gets slower.
- The boot parameter `ipv6.disable=1` removes it for good. The sandbox kernel is in the same state, so I could see what happens: `ssh.socket` skips `[::]:22` and keeps `0.0.0.0:22`, sshd with its defaults works, ufw and Xray work. But sshd with only `ListenAddress ::` stops with "Cannot bind any address". lab-tested. It needs a change of the boot configuration, so it is out of proportion.
- `link-local: []` in netplan would be the clean way. It means editing the network file, which the tool must not do.

**The one setting that helps**

```json
"streamSettings": { "sockopt": { "domainStrategy": "ForceIPv4v6" } }
```

- On the `freedom` outbound. Xray then looks for an IPv4 address first and takes IPv6 only for sites that have nothing else. It uses the system resolver, a `dns` section is not needed. lab-tested on IPv4 (section 2); order of the families: verified in [dialer.go][xdialer]
- It is Jerry V1's value already. Keep it, drop the `dns` section.
- Do not use it on a server without IPv4. An IPv6-only server is a bad VPN box anyway: Xray's built-in block list contains `64:ff9b::/96`, the range through which such servers reach IPv4 sites (verified: [consts.go][geoconsts]; the effect is an inference).
- It does not cover the REALITY target. With a broken IPv6 choose a target without an IPv6 address, or accept the 300 ms.

**What the firewall must let in**

| ICMPv6 type | Why |
|---|---|
| 2 packet too big | IPv6 routers do not cut packets. Without it large transfers hang |
| 1, 3, 4 errors | normal error handling |
| 133 to 136 router and neighbour messages, hop limit 255 | without them the server loses its gateway |
| 130 to 132, 143 multicast membership, from `fe80::/10` | some networks pass neighbour messages only to members |
| 128, 129 echo | ping; also in the list of RFC 4890 |
| UDP 547 to 546 from `fe80::/10` | answers of the DHCPv6 server (AWS, Oracle, Vultr) |

All of them are in ufw's `before6.rules`, with RFC 4890 named in the comments. verified, the file is identical in both images. So: nothing to do with ufw. A hand-written nftables file must repeat them (topic 2 has one). The reasons in the right column are own knowledge.

**Checks (read-only)**

- `ip -6 -o addr show scope global` and `ip -6 route show default`: both filled = IPv6 is set up. Both empty = there is none. One of them = half.
- `networkctl list --no-legend`: last column `configured`.
- `ip6tables -S ufw6-user-input` shows the rules for 22 and 443 (root). `ufw status` lists them with `(v6)`.
- A real test needs a dual-stack host. Take the archive server that apt uses anyway: `curl -6 -sS -m 8 -o /dev/null -w '%{http_code}\n' http://<archive host>/`. The result is a line in the report, never a reason to change something.

### Inferences

- "Not there" needs no action either: keep `IPV6=yes`. With SLAAC IPv6 can appear one day without your doing. Then the rules are in place already.
- Hiddify's story is the warning: a one-second test failed during an outage, the installer switched IPv6 off for ever, and a server that was reached only over IPv6 stayed cut off (topic 16 notes).

### Gaps

- No live IPv6 at all in this lab. Live tests 1, 2, 3, 7 and 10.

## 5. The metadata service and local addresses: what can a VPN user reach?

### Takeaway

By default nothing that matters, because Xray refuses private, loopback and link-local targets by itself. Add the unit's `IPAddressDeny=` as a second wall. Do not block these addresses for the whole box. One way in stays open: the server's own public address. Close it with one rule in the Xray config, or make sure that nothing but sshd and Xray listens.

### Cited Findings

**Where the metadata lies, and what is in it**

| Provider | Address | Readable there | Evidence |
|---|---|---|---|
| Hetzner | `169.254.169.254`, `fe80::a9fe:a9fe` | user data, vendor data, public keys, private networks | verified: [DataSourceHetzner.py][ci-hetzner], [hcloud client][hcloudmeta] |
| DigitalOcean | `169.254.169.254` | user data, vendor data, public keys, an `auth_key` | verified: cloud-init's sample data |
| Vultr | `169.254.169.254` | user data, start script, vendor data. In the sample the vendor data hold **a hash of root's password** | verified: cloud-init's sample data |
| Akamai (Linode) | `169.254.169.254`, `fd00:a9fe:a9fe::1` | user data, instance data with the account's ID. A token must be fetched first with a PUT request | verified: [DataSourceAkamai.py][ci-akamai], [client library][linodemeta] |
| Oracle | `169.254.169.254`, `fd00:c1::a9fe:a9fe` | user data, keys. Needs the fixed header `Authorization: Bearer Oracle` | verified: [DataSourceOracle.py][ci-oracle] |
| AWS EC2, Lightsail | `169.254.169.254`, `fd00:ec2::254` | user data, temporary access keys if the server has a role | addresses verified: [DataSourceEc2.py][ci-ec2]; content own knowledge |
| Scaleway | `169.254.42.42`, `fd00:42::42` | user data, SSH keys | verified: [DataSourceScaleway.py][ci-scaleway] |
| OpenStack (OVH and many small ones) | `169.254.169.254`, `fe80::a9fe:a9fe` | user data, SSH keys. Sometimes the first password (own knowledge) | verified: [DataSourceOpenStack.py][ci-openstack], [helpers/openstack.py][ci-openstack2] |
| Exoscale | `169.254.169.254`, password server on port 8080 | the first password, once | verified: [DataSourceExoscale.py][ci-exoscale] |
| CloudStack providers | **no fixed address**: the DHCP server or the gateway, port 8080 | the first password, once | verified: [DataSourceCloudStack.py, lines 321 ff.][ci-cloudstack] |
| Azure | `169.254.169.254`, and `168.63.129.16` | user data; the second one also settings and certificates | verified: [helpers/azure.py][ci-azure] |
| Alibaba | `100.100.100.200` | user data, SSH keys | verified: [DataSourceAliYun.py][ci-ali] |

- Any program on the server can ask there. No login is needed (own knowledge).
- Tokens and special headers (Akamai, AWS version 2, Oracle) stop simple tricks through web applications. They do not stop a VPN user, who can send any request he likes (inference).
- What stays there for the life of the server is the user data. **So no password, key or token belongs in it.** This also holds for a tool that one day offers "setup by user data".

**What Xray refuses by itself.** For connections from VPN users (`vless` and the other proxy protocols) the outgoing part `freedom` has a built-in final rule: block a list of private and special ranges ([freedom.go, lines 165-192][freedom]; [consts.go][geoconsts], verified). In it: `10/8`, `172.16/12`, `192.168/16`, `100.64/10`, `127/8`, `169.254/16`, `0/8`, multicast, `::1`, `fc00::/7`, `fe80::/10` and more. All metadata addresses of the table fall into these ranges, except two: Azure's `168.63.129.16`, and CloudStack's if the gateway has a public address.

**Tested through a real tunnel, with ufw on (22 and 443 allowed), 24.04 and 26.04. lab-tested**

| Target the VPN user asks for | Result |
|---|---|
| `127.0.0.1:9000`, a service on loopback | refused |
| a name that points to `127.0.0.1` | refused, Xray checks after the lookup |
| `169.254.169.254`, by address and by name | refused |
| the server's public address, port 8080, **closed by ufw for the world** | **open** |
| the same through a name | **open** |
| the server's public address, port 22 | open; sshd sees the server itself as the source |

**Why the last three work.** A packet from the server to its own public address never leaves the machine. It runs over the interface `lo`, and ufw accepts everything on `lo` (`before.rules`, verified). The provider's firewall does not see it either (inference).

**Does it matter on this box?** Normally only sshd listens, and that is open to the world anyway. It matters when (1) SSH is limited to certain addresses in ufw or in the provider's firewall, (2) somebody later starts a panel, a database or a test server "behind the firewall". At providers with NAT (AWS, Oracle, Google, Azure) the server's own address is a private one and is refused already (inference).

**Three ways to close it. Normal traffic and direct SSH go on working with all three. lab-tested**

1. In the Xray config, on the `freedom` outbound. **Recommended**: no extra file, and the tool knows the address.

```json
"settings": { "finalRules": [ { "action": "block", "ip": ["<server IPv4>", "<server IPv6>"], "port": "1-21,23-65535" } ] }
```

   The port list leaves out SSH (here 22; use the real SSH port). **Do not leave the list away.** Without it, SSH through the tunnel hangs: Xray keeps a blocked connection open for 30 to 90 seconds (verified: `freedom.go`), so the server looks dead to an admin whose VPN is on. With it, SSH through the tunnel works, and port 8080, loopback and metadata stay closed. lab-tested, both releases

   The built-in rule for private ranges stays active behind it. The combination with `ForceIPv4v6` was tested too. Check: `xray run -test -config <file>`, then through the tunnel `curl` to `http://<server address>:<closed port>/`: no answer. Undo: remove the rule, restart Xray. If the server's address changes one day, the rule protects nothing any more, but it does no harm.

2. nftables, for the user that runs Xray. Knows the address by itself. Needs a file and a service of its own, so more parts than the problem is worth:

```
# blocks SSH through the tunnel too
table inet own_addr {
  chain out {
    type filter hook output priority -10; policy accept;
    meta skuid "xray" ct state new ip daddr 127.0.0.53 udp dport 53 accept
    meta skuid "xray" ct state new ip daddr 127.0.0.53 tcp dport 53 accept
    meta skuid "xray" ct state new fib daddr type local reject
  }
}
```

3. One line in `/etc/ufw/before.rules`, above the line `-A ufw-before-output -o lo -j ACCEPT`. It works, but **do not use it**: topic 2 showed that one wrong line in that file leaves half a firewall, also at the next boot. Only for the record:

```
-A ufw-before-output -m owner --uid-owner xray -m conntrack --ctstate NEW -m addrtype --dst-type LOCAL ! -d 127.0.0.53 -j REJECT
```

**The second wall: `IPAddressDeny=` in the unit.** It holds when somebody breaks Xray's own rules, for example with an "allow all" rule. Topic 8 tested it for the IPv4 ranges. Topic 20 has the longer list:

```
IPAddressAllow=127.0.0.53 127.0.0.54
IPAddressDeny=localhost link-local multicast
IPAddressDeny=10.0.0.0/8 172.16.0.0/12 192.168.0.0/16 100.64.0.0/10 fc00::/7
```

- `127.0.0.0/8` without the exception for the DNS stub breaks every client (topic 8 notes, lab-tested there).
- For all providers of the table this list is enough. On Azure add `168.63.129.16`: Xray does not need it, because the DNS question goes to `127.0.0.53` first (inference).
- The own public address can stand there too. It then covers what rule 1 covers, but knows no ports, so it also closes SSH through the tunnel (inference, live test 4). Prefer rule 1.
- Look at `/etc/resolv.conf` first. If it names a private address instead of `127.0.0.53`, that address must go into `IPAddressAllow=` (topics 8 and 19 notes).

**The options compared**

| Place | Covers | Gap |
|---|---|---|
| Xray's built-in rule | loopback, private, link-local, IPv6 special ranges | own public address; Azure's second address; off when `dialerProxy` is used (verified: `freedom.go`) or when an own rule allows everything |
| rule in the Xray config | any address you name | must name it; a bug in Xray |
| `IPAddressDeny=` in the unit | everything Xray's process does | wrong ranges cut off DNS; only addresses, no ports |
| firewall rule for Xray's user | the own address without naming it | one more file, order matters |
| firewall rule for the whole box | – | **breaks cloud-init and, at some providers, DNS and time** (topic 2 notes). Do not |

**When the admin's own VPN is on.** The admin is usually a VPN user too, so a later run of the tool can go through the very server it changes. lab-tested, 24.04 and 26.04, with a real ssh client:

| SSH session | `$SSH_CONNECTION` on the server | Xray restarts during a remote step |
|---|---|---|
| direct | client and server address differ | the step finishes |
| through this server's own proxy | client address = server address | the session breaks, and the remote command is killed half-way |

- Check at every run: first field equal to the third, or to the address that the tool dialled (servers behind NAT, own knowledge). The line `own_vpn` in section 10 does this. If yes: stop and ask the admin to switch the VPN off.
- Not every client app sends SSH through the tunnel. Some leave the server's address out, and a plain system proxy does not touch `ssh` (own knowledge). Live test 11.

### Inferences

- An attacker who has read the setup code and holds a leaked client link can reach the internet from your address, and sshd. Nothing else. That is the same as before the leak, plus the use of your address.
- Nothing slows down password guessing that comes this way. sshd sees the server's own address, which fail2ban ignores by default (`ignoreself = true`, topic 2 notes), and ufw's `limit` does not apply on `lo`. With key-only login this does not matter.

### Gaps

- No real metadata service was contacted. Live test 9.
- IPv6 ranges in `IPAddressDeny=`: live test 3.

## 6. Outgoing traffic: port 25, and a general filter

### Takeaway

`ufw reject out 25/tcp` works for the proxy too. Write it on every server: one line, no upkeep, no way to lock yourself out. Do not filter anything else.

### Cited Findings

**Does a ufw rule cover connections that Xray opens?** Yes. Xray opens ordinary sockets on the server, so they pass the outgoing chain like any other program. lab-tested, 24.04 and 26.04:

| Rule | A VPN user opens port 25 of an outside server | The server itself | Other traffic |
|---|---|---|---|
| none | works | works | works |
| `ufw reject out 25/tcp` | fails at once on the server, the user's connection closes after a second | refused after 0.1 ms | works |
| `ufw deny out 25/tcp` | hangs until the program gives up. Xray keeps a half-open socket | hangs | works |
| `ufw default deny outgoing` | – | – | **the proxy is dead at once** |

So use `reject` (same result as topic 2). The rule covers IPv4 and IPv6 when ufw has `IPV6=yes` (own knowledge; the lab kernel has no IPv6).

**Who blocks port 25 already?**

| Provider | Blocked by default | Source |
|---|---|---|
| Hetzner | 25 and 465, on all cloud servers. 587 is open. Unblocked on request after a month and the first paid invoice | [FAQ][hetzner-faq], page of 2026-12-16, verified |
| DigitalOcean | 25, 465 and 587, on all servers | [page][do-smtp], verified |
| Vultr | 25 (also 137 to 139, 445), opened by a ticket. 17, 19, 1900, 11211/udp, 53413/udp for good | [page][vultr-ports], verified |
| Oracle | 25, for customers since 2021-06-23 | [release note][oracle-25], verified |
| AWS Lightsail | 25, on all instances | [knowledge center][lightsail-25], verified |
| Akamai (Linode) | 25, 465, 587 for some accounts created after 2019-11-05 | [page][akamai-mail], verified |
| RackNerd, OVH, Contabo, Hostinger | open. Contabo 25 and Hostinger 5 mails a minute | third party: [list of mail server providers][fe-list], read, not checked at the providers |

**Item 4.21, settled as "rec".** Topic 2 says "opt", topic 11 says "rec". The rule adds nothing at the large providers and closes the gap at the cheap ones, and those are the usual home of a throwaway VPN box. Spam from one infected phone or one leaked link is enough for a complaint. The cost is zero for a server that sends no mail itself.

**Leave 465 and 587 open.** Mail programs of the VPN users send their mail through these ports, with a login at their own mail provider. Where the provider blocks them (DigitalOcean, partly Hetzner and Akamai), sending mail fails while the VPN is on. That is worth a line in the user guide.

**Is a general filter sensible?** No.

- The users of a VPN need every port. A list of allowed ports breaks calls, games and mail (own knowledge).
- The server itself needs DNS, time (UDP 123; on 26.04 also TCP 4460 for signed time; `nts` in the image's chrony sources: verified, the port: own knowledge), HTTP and HTTPS to the archive. The archive's addresses change, and `deb.debian.org` is a content network with changing addresses (own knowledge). A list of addresses that was right at setup ages into a server that gets no updates any more, and nobody notices.
- A filter for the server's own programs only, without Xray, is possible (`meta skuid`). It would stop some malware from calling home. On a box without a second service there is little to protect (inference).

**The setting in short**

- Command: `ufw reject out 25/tcp`. Check: `ufw status` shows `25/tcp REJECT OUT Anywhere`, and `iptables -S ufw-user-output` shows `--dport 25 -j REJECT --reject-with tcp-reset`. Undo: `ufw delete reject out 25/tcp`. Time: a second. Order: with the other ufw rules, before `ufw enable`.
- Pitfall: alerts by mail straight from the server stop working. Use a relay on 587 (topic 9).

### Inferences

- The same rule in Xray (`finalRules` with port 25) would do the job too. ufw is the better place: it covers all programs, it survives a new Xray config, it is visible in `ufw status`, and it refuses at once, while Xray keeps a blocked connection open for 30 to 90 seconds (verified: `freedom.go`).

### Gaps

- Policies of the cheap providers were not read at the source.

## 7. MTU: is there anything to set?

### Takeaway

No. The image takes the MTU from the provider. A proxy ends TCP on the server, so the user's path and the site's path are two separate connections, each with its own packet size. For broken paths `tcp_mtu_probing = 1` is the safety net (item 6.2, topic 6).

### Cited Findings

- netplan writes `UseMTU=true` for DHCP. I let the DHCP server announce 1450: the interface went from 1500 to 1450 by itself. lab-tested, both releases
- With fixed data the MTU stands in the file, if the provider names one (OpenStack style: `mtu: 1500`; Oracle's data source uses 9000: [DataSourceOracle.py, line 50][ci-oracle]). lab-tested, verified
- Below 1500 are usual: private networks of Hetzner (1450) and Google's default network (1460) (own knowledge). Public interfaces of the common VPS providers have 1500 (own knowledge).
- The kernel announces a packet size that fits its own interface (MSS = MTU minus 40 for IPv4). So a smaller MTU on the server needs no setting (own knowledge).
- When a router on the way has a smaller limit and nobody passes on the ICMP message, large transfers hang. Topic 6 measured it: with `tcp_mtu_probing = 0` nothing arrived in 25 s, with `1` everything arrived after 6.6 s (topic 6 notes, lab-tested there).
- ufw lets the needed ICMP messages in, for IPv4 and IPv6. verified: `before.rules`, `before6.rules`

### Inferences

- Check, for the report only: `cat /sys/class/net/<if>/mtu`. A value below 1280 is a fault for IPv6, everything else is normal.
- Never lower the MTU as a "fix". It is a change of the network configuration, and it hides the fault instead of curing it.

### Gaps

- UDP inside the tunnel was not measured with small MTUs.

## 8. Host name, `/etc/hosts`, reverse DNS: what to leave alone

### Takeaway

All three. The VPN needs none of them.

### Cited Findings

- **The own name resolves without `/etc/hosts`.** Both Ubuntu images ship an `/etc/hosts` without the server's name, and `/etc/nsswitch.conf` says `hosts: files dns` (verified). systemd-resolved still answers the name, with the server's addresses, and asks nobody. After a change with `hostname web1` the new name worked at once, too. lab-tested
- With systemd-resolved stopped, `sudo` on 24.04 prints "unable to resolve host web1: Temporary failure in name resolution" and works, without a wait. sudo-rs on 26.04 prints nothing. A line `127.0.1.1 web1` in `/etc/hosts` removes the message. lab-tested
- On Debian servers without systemd-resolved the line is needed for a quiet `sudo` (own knowledge). cloud-init writes it when `manage_etc_hosts` is on (template `/etc/cloud/templates/hosts.debian.tmpl`, verified).
- **The host name leaves the server.** systemd-networkd sends it to the provider's DHCP server by default (`SendHostname=`, systemd.network(5); netplan `send-hostname`, default true; verified).
- cloud-init sets the name at the first boot and again on later boots, unless `preserve_hostname: true` or cloud-init is off (topic 5 notes).

**Verdicts**

- Host name: leave the provider's. If the user wants another: his choice, neutral, never a name made by the tool. A fixed word such as `vpn` or the tool's name would be the same on all servers and would stand in the provider's DHCP logs.
- `/etc/hosts`: do nothing. Never write site names or block lists into it: such lines age, and nobody will look there.
- Reverse DNS: leave the provider's default. A name of your own ties the address to you in public. It is needed only for mail servers. (own knowledge)

### Inferences

- With 5.8 gone, two more files stay untouched, and topic 5's `preserve_hostname` has nothing left to protect.

### Gaps

- None that matter.

## 9. What does the server show to the outside?

### Takeaway

Ports 22 and 443 answer, everything else is silent, ping is answered. That is what ufw does by default, and it is what a large part of all cloud servers looks like. Change nothing.

### Cited Findings

Topic 2 measured this from a second network (lab-tested, topic 2 notes, its section 7). The plain facts:

| Question | No firewall | ufw default (`deny`) | `reject` |
|---|---|---|---|
| Open port | connection | connection | connection |
| Closed TCP port | reset | silence | ICMP "port unreachable" |
| Closed UDP port | ICMP "port unreachable" | silence | ICMP "port unreachable" |
| 443 allowed, nothing listens | reset | reset | reset |
| Ping | answer | answer | answer |

I repeated the line for 443 on both releases, seen from the admin's side (lab-tested):

| State | Result of a TCP connect |
|---|---|
| no firewall, nothing listens | refused at once |
| ufw on, 443 not allowed | timeout |
| ufw on, 443 allowed, nothing listens | **refused at once** |
| ufw on, 443 allowed, Xray runs | connected |
| a firewall in front of the server drops 443 | timeout |

- `drop` tells a scanner "something filters here", `reset` tells it "nothing listens here". Neither hides the server, because 443 answers.
- Blocking ping hides nothing and breaks simple checks (topic 2 notes). ICMP errors must stay allowed in any case (section 7).

**Verdict:** the defaults are right for a throwaway box. A tool that changes them makes its servers look different from the crowd and gains nothing.

### Inferences

- "Refused" is a useful sign: the packet reached the server and came back. So the way to 443 can be proven **before** Xray is installed, after `ufw allow 443/tcp`.

### Gaps

- No scan from the real internet.

## 10. Which read-only commands tell the tool what it needs?

### Takeaway

One short block, run once over SSH, plus two tests from the admin's machine. Nothing here changes the server or asks a third party.

### Cited Findings

**The block.** lab-tested on 24.04 and 26.04, with the real systemd-networkd and systemd-resolved, as root and as an ordinary user, and with a dead resolver. First argument: a host that the server needs anyway, the archive server from its own apt sources. Second argument: the server address that the admin's machine dialled.

```sh
export LC_ALL=C
dev() { ip "$1" route show default 2>/dev/null | sed -n 's/.* dev \([^ ]*\).*/\1/p' | head -n 1; }
i4=$(dev -4); i6=$(dev -6)
echo "if4=$i4 if6=$i6"
echo "addr4=$(ip -4 -o addr show scope global | awk '{print $2"="$4}' | xargs)"
echo "addr6=$(ip -6 -o addr show scope global 2>/dev/null | awk '{print $2"="$4}' | xargs)"
echo "ssh_to=$(echo "$SSH_CONNECTION" | cut -d' ' -f3)"
echo "own_vpn=$(echo "$SSH_CONNECTION" | awk -v d="$2" '{print (NF<4 ? "unknown" : ($1==$3 || $1==d) ? "yes" : "no")}')"
echo "mtu=$(cat "/sys/class/net/${i4:-${i6:-lo}}/mtu")"
echo "setup=$(networkctl list --no-legend 2>/dev/null | awk '$3!="loopback"{print $2"="$5}' | xargs)"
echo "files=$(ls /etc/netplan/*.yaml /etc/network/interfaces /etc/network/interfaces.d/* /etc/systemd/network/* 2>/dev/null | xargs)"
echo "resolver=$(readlink -f /etc/resolv.conf) $(awk '/^nameserver/{print $2}' /etc/resolv.conf | xargs)"
echo "upstream=$(awk '/^nameserver/{print $2}' /run/systemd/resolve/resolv.conf 2>/dev/null | xargs)"
echo "dns=$(for n in 1 2 3; do timeout 10 getent ahosts "$1" >/dev/null && { echo ok; break; }; [ $n = 3 ] && echo fail || sleep 2; done)"
```

Output of the good case (addresses replaced by examples):

```
if4=eth0 if6=
addr4=eth0=203.0.113.44/24
addr6=
ssh_to=203.0.113.44
own_vpn=no
mtu=1450
setup=eth0=configured
files=/etc/netplan/50-cloud-init.yaml
resolver=/run/systemd/resolve/stub-resolv.conf 127.0.0.53
upstream=203.0.113.53
dns=ok
```

**What the lines mean**

| Line | Good | If not |
|---|---|---|
| `if4`, `if6` | interface of the default route. `if6` may be empty | `if4` empty: IPv6-only server. Stop, not a VPN box |
| `addr4`, `addr6` | the addresses. `addr6` filled and `if6` empty (or the other way round) = IPv6 is half there | report it, go on |
| `ssh_to` | the same address that the admin's machine dialled | different = NAT (AWS, Oracle, Google, Azure). The client links need the dialled address. The provider's firewall must open 443 there |
| `own_vpn` | `no` | `yes`: this SSH session runs through the server's own proxy. Stop, ask the admin to switch the VPN off (section 5). `unknown`: the variable is missing |
| `mtu` | 1280 to 9000 | report it |
| `setup` | `configured` | `configuring` a minute after boot: something in the file cannot be set. `unmanaged` or empty: another program runs the network (ifupdown, NetworkManager), fine too |
| `files` | who configures the network | only for the report |
| `resolver` | the stub, `127.0.0.53` | another address: note it for `IPAddressAllow=` (section 5) |
| `upstream` | one or more servers | empty: no resolver from the provider |
| `dns` | `ok` | `fail` after about 10 seconds (34 at the worst): stop before apt, print `resolver` and `upstream`, change nothing |

**From the admin's machine**

1. *Is the way to 443 open?* After `ufw allow 443/tcp`, before Xray runs: open a TCP connection to `<server>:443` with a limit of 5 seconds. "Refused" = open. Timeout = a firewall in front of the server, or the admin's own network. lab-tested (section 9). Then say: "open TCP 443 in your provider's firewall".
2. *Does the whole chain work?* After Xray runs: a TLS connection to `<server>:443` with the target's name must show the target's certificate. That proves the provider's firewall, ufw, Xray, DNS on the server and the way to the target in one step (topic 8 notes, lab-tested there).

**What not to use**

- "What is my IP" services: a third party, the same for all users of the tool, and it sees every new server. `SSH_CONNECTION` answers the question without anybody. Its four fields are client address, client port, server address, server port (own knowledge: ssh(1)).
- `ping 8.8.8.8` or a look-up of a well-known site: it adds a stranger, and it tests something that the server does not need.
- `ip route get <address>` is fine and local, but the default route says the same.

### Inferences

- The NAT check fails when the admin reaches the server over another tunnel or a jump host. Then the answer is "unknown", not "NAT".
- With `sudo`, `SSH_CONNECTION` is dropped from the environment (own knowledge). So read it before `sudo`.

### Gaps

- NAT providers: live test 8.

## 11. The settings that remain, in one table

| | Port 25 | Prefer IPv4, no `dns` section | LLMNR off (Debian) | Own address closed | Unit address list |
|---|---|---|---|---|---|
| Verdict | rec, cheap | rec | rec, Debian only | nice to have | rec (topics 8, 20) |
| Where | ufw | Xray config | `/etc/systemd/resolved.conf.d/90-local.conf` | Xray config | Xray unit drop-in |
| Differences 24.04, 26.04, Debian 13, 12 | none | none | Debian only | none | none known |
| Order | with the ufw rules | with the Xray config | before the listening audit | with the Xray config | with the unit |
| Check | `ufw status` | `xray run -test`, then a site through the tunnel | `ss -Hltun 'sport = :5355 or sport = :5353'` prints nothing | a closed port through the tunnel stays closed | `systemctl show xray -p IPAddressDeny`, then a site through the tunnel |
| Undo | `ufw delete reject out 25/tcp` | edit the config, restart Xray | delete the file, restart the service | edit the config, restart Xray | delete the lines, `daemon-reload`, restart |
| Lock-out risk | none | none for SSH | none | SSH hangs while the admin's VPN is on, unless the SSH port is left out | none for SSH, but a wrong list stops the VPN |
| Time | seconds | seconds | seconds | seconds | a minute |
| Ages? | no | no | no | the address can change: then it protects nothing, no harm | no |

Everything else in this topic: the default is right, the tool does nothing.

## For other topics

- **Topic 2 (firewall):** LLMNR is on in Debian 12 and 13; correct F16, row 4.13 and the listener section. ufw's outgoing rule covers the proxy (lab-tested), rating of 4.21 proposed as "rec". ufw lets mDNS multicast in, so on Debian switch the service off, do not only trust the firewall. ufw does not protect closed ports from VPN users (section 5).
- **Topic 3 (updates):** a half-configured interface delays `apt-daily.service` and `apt-daily-upgrade.service` after a boot by two minutes, no more. Broken IPv6 costs apt 250 ms per connection. No `Acquire::ForceIPv4` file is needed.
- **Topic 4 (basics):** item 5.8 can go: no line in `/etc/hosts`, no new host name. The provider's DHCP server learns the host name.
- **Topic 5 (cloud-init):** its inference "the network goes on without cloud-init" is now lab-tested for DHCP. Fixed addresses stay as they are.
- **Topic 6 (sysctl):** leave out `net.ipv6.conf.*.disable_ipv6`, `accept_ra` and `use_tempaddr`. systemd-networkd writes all three itself. `tcp_mtu_probing = 1` is the only answer to a path with a hidden MTU limit, because no check can see it at setup.
- **Topic 8 (Xray):** a config without `dns`, with `ForceIPv4v6` and a `finalRules` entry for the own address, passed `-test` and worked on both releases. REALITY looks up its target for every new client connection, over the system resolver. The first connection after a restart took 5 seconds in every test. The reason is REALITY's own measurement of the target ([record_detect.go][realityrec], 5-second read limit), not DNS. So a check right after a restart needs a limit above 5 seconds.
- **Topics 14, 15, 17 (SSH client, remote execution, tool design):** a run through the server's own VPN is cut when Xray restarts (section 5). Test for it at the start of every run.
- **Topic 9 (alerts):** mail straight from the server fails: port 25 is closed here or at the provider. 587 to a relay works at Hetzner, not at DigitalOcean.
- **Topic 12 (providers):** the table of blocked ports (section 6), the ways IPv6 arrives (section 4), Akamai's Network Helper that rewrites files from outside, Contabo's `enable_ipv6`, OVH's `/128`.
- **Topic 13 (privacy):** root can read the names that users looked up: `resolvectl show-cache` (systemd 254 and later, lab-tested on both) and `resolvectl monitor` live. Nothing is written to disk by default. The provider's resolver sees each site name again, unless `"routeOnly": true` is set. A blocked target is written to Xray's log with its address at level `warning`.
- **Topic 18 (failure modes):** two DNS-over-TLS services in one list do survive the death of one (one wait of 10 s). A DHCP outage longer than the lease takes the server offline, and it returns by itself.
- **Topic 19 (Debian):** the LLMNR finding is confirmed, including the open ports with the built-in value. Whether the image adds its own file: still open.
- **Topic 20 (systemd):** one more reason not to order Xray after `network-online.target`: a half-configured IPv6 delays that target by two minutes at every boot.

## Not done / needs a live test

1. **`disable_ipv6` after a reboot.** Ubuntu server with netplan and working IPv6. Write round 1's file, `sysctl --system`, look at `ip -6 addr`. Reboot, look again. Expected: gone, then back.
2. **IPv6 as a `/128` without `on-link`** (OVH VPS, OpenStack). `networkctl list --no-legend`, `systemctl status systemd-networkd-wait-online`, `systemd-analyze blame | head`. Expected with a wrong file: `configuring`, 120 s.
3. **IPv6 ranges in the unit's `IPAddressDeny=`.** Server with IPv6, the list of section 5. Connect a client over IPv6 and open an IPv6-only site. Then ask for `http://[fd00:a9fe:a9fe::1]/` (Akamai) or the provider's address. Expected: works, works, refused.
4. **The own public address in `IPAddressDeny=`.** Start a test listener on a closed port, ask for it through the tunnel, with and without the line. Remove the listener.
5. **LLMNR on the official Debian 12 and 13 images.** Fresh server: `ss -Hltun 'sport = :5355 or sport = :5353'`, `ls /etc/systemd/resolved.conf.d /usr/lib/systemd/resolved.conf.d`. Then the drop-in, then again.
6. **New address with cloud-init off.** Hetzner: switch the server off, change its Primary IP, start it. Expected: the new IPv4 address comes by DHCP, the old IPv6 address stays in the file.
7. **ufw and IPv6 over time.** A server with SLAAC (Vultr, Akamai) and ufw on. After 24 hours: `ip -6 route show default`, `ping -6` to the gateway, a client over IPv6.
8. **NAT.** Lightsail or Oracle: third field of `$SSH_CONNECTION` is private. A closed port at the public address stays closed through the tunnel.
9. **Metadata through the tunnel at real providers.** `curl` to `169.254.169.254` through the tunnel. Expected: no answer. On the server itself: an answer.
10. **Broken IPv6.** Server with IPv6; drop outgoing IPv6 to port 443 with a rule. Measure a dual-stack site through the tunnel with `AsIs` and with `ForceIPv4v6`. Expected: 300 ms more, then nothing.
11. **SSH with the VPN on.** Common client apps in tunnel mode on the admin's machine: `ssh` to the server, `echo $SSH_CONNECTION`. Same first and third field = through the tunnel. Note which apps do this.

Also not done: pages of netcup and RackNerd (nothing usable or not opened), ICMP and MTU over a real provider network, any test with ifupdown, any test on a Debian system.

## Sources

**Files read in the unpacked official images** (Ubuntu 24.04.5 and 26.04.1, December 2026): `/etc/systemd/resolved.conf`, `/usr/lib/systemd/resolved.conf.d/`, `/etc/systemd/networkd.conf.d/50-cloudimg-settings.conf`, `/usr/lib/systemd/system/netplan-configure.service`, `/etc/sysctl.d/99-cloudimg-ipv6.conf`, `/etc/default/ufw`, `/etc/ufw/before.rules`, `/etc/ufw/before6.rules`, `/usr/lib/ufw/ufw-init-functions`, `/etc/hosts`, `/etc/nsswitch.conf`, `/etc/cloud/cloud.cfg`, `/etc/cloud/templates/hosts.debian.tmpl`. Man pages of the same package versions: resolved.conf(5), systemd-resolved.service(8), systemd.network(5), networkctl(1), systemd-networkd-wait-online.service(8), netplan(5), netplan-try(8), apt.conf(5).

**Source packages from the Ubuntu archive:** apt 2.8.4ubuntu0.1 and 3.2.2ubuntu0.1; systemd packaging 252.5-2ubuntu3, 257.4-1ubuntu3, 257.9-0ubuntu2, 259.5-0ubuntu3, 263-1ubuntu1; unbound 1.19.2-1ubuntu3.12.

**Other notes of this round:** topics 2, 3, 5, 6, 8, 11, 16, 17, 18, 19, 20, 22, 23.

[nd252]: https://github.com/systemd/systemd/blob/v252/src/network/networkd-sysctl.c#L14-L24
[nd255]: https://github.com/systemd/systemd/blob/v255/src/network/networkd-sysctl.c
[nd257]: https://github.com/systemd/systemd/blob/v257/src/network/networkd-sysctl.c#L255-L266
[nd259]: https://github.com/systemd/systemd/blob/v259/src/network/networkd-sysctl.c#L259-L270
[ndroute]: https://github.com/systemd/systemd/blob/v255/src/network/networkd-route-util.c#L124
[news]: https://github.com/systemd/systemd/blob/v259/NEWS
[ipsysctl]: https://github.com/torvalds/linux/blob/v6.8/Documentation/networking/ip-sysctl.rst
[godial]: https://github.com/golang/go/blob/master/src/net/dial.go
[goipsock]: https://github.com/golang/go/blob/master/src/net/ipsock.go
[freedom]: https://github.com/XTLS/Xray-core/blob/v26.11.9/proxy/freedom/freedom.go#L165-L192
[geoconsts]: https://github.com/XTLS/Xray-core/blob/v26.11.9/common/geodata/consts.go
[xdialer]: https://github.com/XTLS/Xray-core/blob/v26.11.9/transport/internet/dialer.go
[sysdialer]: https://github.com/XTLS/Xray-core/blob/v26.11.9/transport/internet/system_dialer.go
[localdns]: https://github.com/XTLS/Xray-core/blob/v26.11.9/features/dns/localdns/client.go
[realitycfg]: https://github.com/XTLS/Xray-core/blob/v26.11.9/transport/internet/reality/config.go#L17-L20
[realityrec]: https://github.com/XTLS/REALITY/blob/main/record_detect.go
[ci-tmpl-25]: https://github.com/canonical/cloud-init/blob/25.1.4/config/cloud.cfg.tmpl
[ci-rend-22]: https://github.com/canonical/cloud-init/blob/22.4.2/cloudinit/net/renderers.py
[ci-hetzner]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/sources/DataSourceHetzner.py
[ci-akamai]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/sources/DataSourceAkamai.py
[ci-oracle]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/sources/DataSourceOracle.py
[ci-ec2]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/sources/DataSourceEc2.py
[ci-scaleway]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/sources/DataSourceScaleway.py
[ci-openstack]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/sources/DataSourceOpenStack.py
[ci-openstack2]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/sources/helpers/openstack.py
[ci-exoscale]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/sources/DataSourceExoscale.py
[ci-cloudstack]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/sources/DataSourceCloudStack.py#L321
[ci-azure]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/sources/helpers/azure.py
[ci-ali]: https://github.com/canonical/cloud-init/blob/26.2/cloudinit/sources/DataSourceAliYun.py
[hcloudmeta]: https://github.com/hetznercloud/hcloud-go/blob/main/hcloud/metadata/client.go
[linodemeta]: https://github.com/linode/go-metadata
[hetzner-faq]: https://docs.hetzner.com/cloud/servers/faq/
[do-smtp]: https://docs.digitalocean.com/support/why-is-smtp-blocked/
[vultr-ports]: https://docs.vultr.com/what-ports-are-blocked
[oracle-25]: https://docs.oracle.com/en-us/iaas/releasenotes/changes/f7e95770-9844-43db-916c-6ccbaf2cfe24/index.htm
[lightsail-25]: https://repost.aws/knowledge-center/lightsail-port-25-throttle
[akamai-mail]: https://techdocs.akamai.com/cloud-computing/docs/send-email
[akamai-helper]: https://techdocs.akamai.com/cloud-computing/docs/automatically-configure-networking
[ovh6]: https://raw.githubusercontent.com/ovh/docs/develop/pages/bare_metal_cloud/virtual_private_servers/configure-ipv6/guide.en-gb.md
[contabo6]: https://help.contabo.com/en/support/solutions/articles/103000270487-how-can-i-use-ipv6-on-my-server-
[fe-list]: https://github.com/forwardemail/awesome-mail-server-providers
[ub-unbound]: https://archive.ubuntu.com/ubuntu/pool/universe/u/unbound/
[xway]: https://blog.x-way.org/Linux/2025/10/13/Solving-the-mystery-of-systemd-resolved-listening-on-port-5355.html
