# Jerry

Jerry takes a fresh Debian or Ubuntu server to a working Xray-core based VPN as fast as possible.

## Why

VPN servers that are not sitting behind another proxy node have a tendency to not last long. Sooner or later the IP gets hit:

- **By a censor.** Deep packet inspection (DPI) spots the server, and the IP gets blocked.
- **By a streaming service.** The IP tends to work at first, then gets flagged after a while.
- **By Google.** Don't ask me how, they somehow can tell you are using a VPN after some time (the joy of being under OFAC sanctions).

Jerry's answer is agility. Rather than going full Solid Snake and trying to out-engineer a team full of people that get paid to block you, just spin up a new server, run Jerry, and carry on in minutes.

The hypothesis is that a censor needs far longer to catch a reasonably camouflaged server than Jerry needs to make a new one.

Jerry also does the proper (best attempt, of course, don't assume it's perfect) server setup for you, every time, so a fresh box is no longer a headache.

The primary purpose of Jerry is to outpace DPI, but the same trick works for streaming as well. Instead of paying a premium for 180-location airport services, rent a cheap server by the day in the country you need, and drop it once the show is watched.

Version 1.0 assumes a fresh server. If demand is there, I might develop it further, but note that this is a personal project I cooked with my own use cases in mind.

## What it does

Jerry runs on your own machine and does its work on the server over SSH.

It has two parts:

**A. Server setup.** Takes a fresh box and does simple (starter kit) sysadmin and security hygiene for you.
<!-- TODO: list what it actually does, once that side is built -->

**B. The VPN.** Puts an Xray config on the box, starts it, and hands you back the link (URI / QR) to connect. You can let Jerry cook the config, or give it your own; however, note that if you give it your own Xray server config, you need to build your own client config / URI.

## How it works

| Give me                        | Jerry needs                              | Jerry hands back                              |
| ------------------------------ | ---------------------------------------- | --------------------------------------------- |
| Just the setup                 | A fresh server                           | A set-up server                               |
| Setup + your own Xray config   | A path to your config                    | A running server. The link is yours to build. |
| Setup + Jerry's starter config | A few answers (in the CLI, or in a file) | A running server, plus the link / QR          |

*Why no link for your own config?*

A config can get insanely complex, and code that reads any config and parses it into a correct URI, I don't have the skill nor the time to cook.

If you go with my opinionated starter config route, Jerry asks you for some input, and generates the rest of what it needs to cook both the server and client configs. Since the exact schema of the client's config is known, Jerry can cook the URI / QR code for you.

The starter config is my own take on Xray for a 2 node set-up. If you would rather have 1 server that is harder to burn, look into a CDN fronted 3 node design; CDN fronting solves IP issues, reducing what you have to worry about to domain and traffic patterns alone.

## Jerry's Starter Config

### Note on sources

- This section reflects my understanding of Xray. It was written from the English manual + LLM translations of the Chinese manual.
- The manual appears to be written in Chinese first. If something here disagrees with it, trust the [Chinese manual](https://xtls.github.io/config/).
- 如果你看不懂中文 give the [full manual as a single text file](https://xtls.github.io/llms-full.txt) to an LLM, as described under "Use AI to configure Xray more reliably" on the [English configuration page](https://xtls.github.io/en/config/).
- As I was working on the README, Xray got updated. Just a heads up that this README can go stale.

> README last checked against Xray `v26.10.31` on `2026-12-02`.

### Basic configuration modules (AKA top-level keys)

Manual: <https://xtls.github.io/en/config/>

An Xray config is a single JSON object with 15 top-level keys, which the manual calls basic configuration modules. The server and the client use the same format with different content.

With the starter config, Jerry writes the server config and produces the matching client link (URI). The client application builds its own config from that link.

*Note:*
> I dropped the QR code gen from URI cuz the scope was getting out of hand. If I miss a clean-up, it's legacy leftover.

*Warning:*
> It goes without saying, but, **DO NOT SELF LEAK YOUR SHIT BY USING ONLINE QR GENERATORS OR URI PARSERS**.

Jerry's starter config uses four of the 15 modules. They are numbered below in the order this section covers them.

```jsonc
{
  // WARNING: The following is NOT valid JSON/JSONC syntax. It is a documentation-only representation intended to number and categorize Xray configuration fields for Jerry's internal reference. Do not use it as an actual configuration file.

// used by Jerry
1.  "inbounds": [],
2.  "outbounds": [],
3.  "dns": {},
4.  "routing": {},

// Left out to default
5.  "geodata": {},
6.  "log": {},
7.  "env": {},
8.  "api": {},
9.  "policy": {},
10. "stats": {},
11. "fakedns": {},
12. "metrics": {},
13. "observatory": {},
14. "burstObservatory": {},
15. "version": {}
}
```

#### Modules used by Jerry

```text
┌──────┐  client inbound  ┌────────┐  client outbound  ┌────────┐  server outbound  ┌───────────────┐
│ apps │ < ──────────── > │ CLIENT │ < ───────────── > │ SERVER │ < ───────────── > │ Open Internet │
└──────┘                  └────────┘   server inbound  └────────┘                   └───────────────┘
```

##### 1. `inbounds`

Array of [InboundObject](https://xtls.github.io/en/config/inbound.html)

An inbound is the server's end of the link with the client. It defines where the server listens, which clients it accepts, and how the link is carried and disguised.

`inbounds` is an array, so a server can have several. Jerry's starter config has one: [VLESS](https://xtls.github.io/en/config/inbounds/vless.html) over [REALITY](https://xtls.github.io/en/config/transports/reality.html).

| Field                  | What it configures                                                                                                  |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------- |
| `listen`, `port`       | The address and port the server listens on.                                                                         |
| `protocol`, `settings` | The protocol this inbound speaks, and that protocol's options, such as the accepted clients.                        |
| `streamSettings`       | How the bytes travel between client and server, including the REALITY disguise.                                     |
| `tag`                  | A name for this inbound, so that other modules can refer to it.                                                     |
| `sniffing`             | Whether the server reads the destination domain from the traffic, and whether that domain replaces the destination. |

**Why Jerry uses it:** A server with no inbound has nothing for a client to connect to.

##### 2. `outbounds`

Array of [OutboundObject](https://xtls.github.io/en/config/outbound.html)

An outbound is the server's end of the link with the open internet. It defines how the server sends the client's traffic on to its destination.

`outbounds` is an array, where **the order matters**: the first outbound is the default, used whenever no routing rule selects another. Jerry's starter config has two:

- [Freedom](https://xtls.github.io/en/config/outbounds/freedom.html), first in the list. It connects directly to the destination and relays data in both directions.
- [Blackhole](https://xtls.github.io/en/config/outbounds/blackhole.html). It drops whatever is sent to it. The routing module uses it to refuse traffic. You can think of it as sending select connections to Sagittarius A\*: it's gone and done (the connection closes right away).

| Field                  | What it configures                                                                                  |
| ---------------------- | --------------------------------------------------------------------------------------------------- |
| `sendThrough`          | Which of the server's own IP addresses outgoing traffic leaves from.                                |
| `protocol`, `settings` | The kind of outbound, and that protocol's options.                                                  |
| `tag`                  | A name for this outbound, so that other modules can refer to it.                                    |
| `streamSettings`       | The transport configuration for this outbound. For Freedom, this is where domain resolution is set. |

Fields Jerry does not write: `sendThrough` (the default applies) and `targetStrategy` (does not apply to Freedom). `tag` is written on Blackhole only.

**Why Jerry uses it:** A server with no outbound has nowhere to send the client's traffic.

1. Freedom: the edge that handles server -> internet.
2. Blackhole: the server refuses to open connections to Iranian IPs.

##### 3. `dns`

> TODO: check. This entry is a stub, written before the `dns` manual page was read in full.

[DnsObject](https://xtls.github.io/en/config/dns.html)

The `dns` module is Xray's built-in DNS: it is Xray's way of resolving a domain name to an IP address.

**Note.** From what I could tell, Xray's dns runs like a function call. Another module has to ask it to resolve a name for it to kick in. In Jerry's starter config (where the client's own DNS answer is discarded and the server resolves the name itself), two modules make that call:

1. **`routing`** -> Routing makes the call for every connection whose destination is a name, checks the answer against the Iranian IPs in the geo file, and routes to Blackhole if a match is found, else to Freedom.
2. **`outbounds`** -> Routing passes the name to Freedom, then Freedom calls dns to grab the IP and send it out.

The path of a connection whose destination is a name:

```text
inbound    sniffing reads the name from the client's first bytes and sets it as the destination
routing    asks dns for the IP and compares it with the list of Iranian addresses
             Iranian      -> Blackhole, the connection is closed
             not Iranian  -> Freedom, the default outbound
Freedom    asks dns for the same name and connects to the IP it receives
```

Routing only selects the outbound and never changes the destination, so Freedom receives the name and resolves it again. The dns module caches answers by default, so the second call is expected to be answered from the cache.

A destination given as an IP address needs no lookup at either step.

Without this module, Xray uses the server's system DNS.

| Field     | What it configures                                                        |
| --------- | ------------------------------------------------------------------------- |
| `servers` | The DNS servers the module queries. Jerry sets one, supplied by the user. |

Fields left at their defaults: `hosts`, `script`, `clientIp`, `queryStrategy`, `disableCache`, `serveStale`, `serveExpiredTTL`, `disableFallback`, `disableFallbackIfMatch`, `enableParallelQuery`, `useSystemHosts`, `tag`.

**Why Jerry uses it:** So that domain names are resolved on the server, by a resolver the user chose, and so that the routing rule that refuses Iranian IPs can check a destination given as a name. I personally prefer to force DoH at the egress rather than configuring DHCP and DNS across all devices, so I went with this design.

##### 4. `routing`

> TODO: check. This entry is a stub. The `routing` manual page was covered once and is due a second pass.

[RoutingObject](https://xtls.github.io/en/config/routing.html)

The `routing` module decides which outbound each connection leaves through. For every connection, Xray checks the rules **from top to bottom, and the first rule that matches decides the outbound.**

**If no rule matches, the connection goes to the first outbound in the `outbounds` list.**

*Note:*
> In JSON, the order of keys inside an object does not matter, but the order of items inside an array does. `outbounds` is an array, and its first item is the default outbound. In Jerry's starter config **Freedom must stay first**: if Blackhole came first, every connection that matched no rule would be dropped.

Routing only selects the outbound: it never changes the connection's destination.

| Field            | What it configures                                                                          |
| ---------------- | ------------------------------------------------------------------------------------------- |
| `domainStrategy` | What routing does when the destination is a name and a rule needs an IP.                    |
| `rules`          | The list of rules. Each rule is a set of conditions and the outbound to use when they hold. |

Fields Jerry does not use: `script` and `balancers`.

`domainStrategy` has three values:

- `AsIs` (the default): routing never calls the dns module. A rule that needs an IP cannot match a name.
- `IPIfNonMatch`: routing first goes through the whole list with the name. If nothing matched, it calls the dns module and goes through the list again with the IP.
- `IPOnDemand`: routing calls the dns module as soon as it reaches a rule that needs an IP.

Jerry's starter config has one rule:

```text
condition   the destination IP is on the Iran list (geoip:ir)
send to     the Blackhole outbound, named by its tag
```

Jerry's one rule decides on the IP, so routing needs an IP for every connection. When the destination arrives as a name, routing asks the dns module to resolve it and then runs the check. The setting for that is `domainStrategy: "IPOnDemand"`.

**Why Jerry uses it:** To refuse connections from the server to Iranian IPs.

> TODO: state the reason for this rule.
>
> TODO: decide whether a second rule should send private and local addresses (`geoip:private`) to the Blackhole.

#### Modules left out

*Disclaimer:*
> I did not read the manuals on these keys myself, it's a synthesis by AI. It's basically my 受け売り of what an LLM told me, so refer to it at your own risk.

##### 5. `geodata`

> TODO: check. This entry is a stub. The `geodata` manual page has not been read in full, and its values are not decided.

[GeodataObject](https://xtls.github.io/en/config/geodata.html)

The `geodata` module keeps Xray's geodata files up to date. On a schedule, it downloads new copies of the files and reloads them, without restarting Xray. These files hold the address lists that rules such as `geoip:ir` read. Without this module, the files stay as they were when Xray was installed.

| Field    | What it configures                                                               |
| -------- | -------------------------------------------------------------------------------- |
| `cron`   | The schedule, as a cron expression. Without it, no scheduled task runs.          |
| `assets` | The files to download and replace, each with a download address and a file name. |

Fields Jerry does not set: `outbound` (the outbound used for the downloads; when left out, they follow the routing rules).

**Why Jerry uses it:** So that the Iran address list read by the routing rule stays current while the server is running.

> TODO: choose the schedule and the download source.
>
> TODO: the manual warns against using this module on low-memory devices. Check it on the smallest server Jerry targets.
> TODO: `assets` can only replace files that already exist. Confirm the installer has placed `geoip.dat` before the first scheduled run.

##### 6. `log`

[LogObject](https://xtls.github.io/en/config/log.html)

**What it does:** Controls how Xray writes its two logs: the access log, which records connections, and the error log, which records problems. Each can be sent to a file, sent to standard output, or turned off.

**Left out, so the defaults apply:** Both logs are written to standard output, which the system journal collects when Xray runs as a service. The error log records warnings and errors. The access log is on.

**Why Jerry leaves it out:** The defaults need no setup, which keeps the starter config small. The journal limits its own size, so there are no log files to rotate. A Jerry server is supposed to be short-lived, so the connection records do not outlive it. To keep no connection records at all, add the module with `"access": "none"`.

> TODO: confirm on a real server that Xray starts with `log` left out and that its output reaches the journal.

##### 7. `env`

[EnvObject](https://xtls.github.io/en/config/env.html)

**What it does:** Sets environment variables for the Xray process from inside the config file. These variables adjust low-level behavior, such as where Xray looks for its data files and how it sizes its buffers.

**Left out, so the defaults apply:** Xray sets no variables of its own. It runs with its built-in low-level settings, plus whatever the service that starts it already provides.

**Why Jerry leaves it out:** These are low-level settings for special cases. The one that matters to Jerry, the location of the geodata files, already matches where the installer puts them.

##### 8. `api`

[ApiObject](https://xtls.github.io/en/config/api.html)

**What it does:** Opens a remote-control interface to the running Xray. Another program can use it to add or remove users, inbounds, outbounds and routing rules, and to read traffic statistics, all without restarting Xray.

**Left out, so the defaults apply:** No interface is opened. The only way to change the server is to edit the config and restart Xray.

**Why Jerry leaves it out:** It exists for tools that manage many users on a long-running server. A Jerry server has one user and a config that is written once. Leaving it out also means one less service listening on the server.

##### 9. `policy`

[PolicyObject](https://xtls.github.io/en/config/policy.html)

**What it does:** Sets rules per user level: how long a connection may take to set up, how long it may sit idle before it is closed, how much is buffered, and whether traffic is counted. Every user and every outbound carries a level number, and that number selects which set of rules applies.

**Left out, so the defaults apply:** Every connection gets Xray's default limits, for example 60 seconds to complete a handshake and 300 seconds of idle time.

**Why Jerry leaves it out:** It tunes how connections behave and has little to do with getting past DPI. Jerry's starter config is meant someone using xray for personal VPN, so has one user at level 0. If you wanna charge someone for open source code, you've come to the wrong repo.

##### 10. `stats`

[StatsObject](https://xtls.github.io/en/config/stats.html)

**What it does:** Switches on Xray's internal traffic counters, which add up the bytes sent and received per user, per inbound and per outbound. It has no settings of its own: the `policy` module chooses what is counted, and the `api` module is how the numbers are read out.

**Left out, so the defaults apply:** Nothing is counted.

**Why Jerry leaves it out:** Jerry prefers counting with his fingers.

##### 11. `fakedns`

[FakeDnsObject](https://xtls.github.io/en/config/fakedns.html)

**What it does:** Answers DNS questions with made-up IP addresses from a reserved range, and remembers which name each made-up address stands for. When a connection to one of those addresses arrives, Xray translates it back into the name. It is used on the client side, with TUN or transparent proxy setups, where the name would otherwise be lost.

**Left out, so the defaults apply:** No made-up addresses are handed out. Names are learned by sniffing instead.

**Why Jerry leaves it out:** The server learns names by sniffing, which is enough.

##### 12. `metrics`

[MetricsObject](https://xtls.github.io/en/config/metrics.html)

**What it does:** Serves Xray's internal numbers (traffic counters, and memory and performance profiles) at a web address, so that a monitoring tool can read them and draw graphs.

**Left out, so the defaults apply:** No such address is served.

**Why Jerry leaves it out:** It is for watching a long-running server on a dashboard.

##### 13. `observatory`

[ObservatoryObject](https://xtls.github.io/en/config/observatory.html)

**What it does:** Tests a set of outbound proxies at a fixed interval to see which are reachable and how quickly they respond. Other parts of Xray, such as the balancers in `routing`, use the results to pick an outbound.

**Left out, so the defaults apply:** No outbound is tested.

**Why Jerry leaves it out:** It is for configs that choose between several outbound proxies. Jerry's server has a single way out to the internet and does not use balancers.

##### 14. `burstObservatory`

[BurstObservatoryObject](https://xtls.github.io/en/config/observatory.html)

**What it does:** The same job as `observatory`, with the tests spread over random moments so that they are harder to recognize as a pattern. A config uses one of the two, not both.

**Left out, so the defaults apply:** No outbound is tested.

**Why Jerry leaves it out:** The same reason as `observatory`.

##### 15. `version`

[Configuration overview](https://xtls.github.io/en/config/)

**What it does:** States which Xray versions may run this config, as a lowest and a highest version. It exists for shared configs, so that one does not run by accident on a version it was not written for.

**Left out, so the defaults apply:** No version check is made. The config runs on whatever Xray is installed.

**Why Jerry leaves it out:** Well , basically because I ran out of time for V.1. Jerry uses PQ encryption, so, setting appropriate min version would be the smart thing to do. BUT , it's taking me forever to get this out, so shipping without it.

## Detailed Documentation

### `inbounds`

Manual: [Inbound](https://xtls.github.io/en/config/inbound.html)

An inbound is the end of a link where a node accepts connections. The same word means a different link on each side:

| Node   | This inbound accepts connections from | This outbound opens connections to |
| ------ | ------------------------------------- | ---------------------------------- |
| Client | apps on the device                    | the server                         |
| Server | client                                | open internet                      |

The client's outbound and the server's inbound are the two ends of one link, so their settings have to match. Jerry writes the server's end into the config file and hands over the client's end as the link (URI).

Each item in the `inbounds` array is one InboundObject with seven fields:

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
1.    "inbounds": [
        {          // Server's Inbound | Client's Inbound
// 1.1    listen: not written, the default 0.0.0.0 applies | 127.0.0.1
1.2       "port": "443 | <chosen by the client app>",
1.3       "protocol": "vless | <chosen by the client app>",
1.4       "settings": {},
1.5       "streamSettings": {},
// 1.6    tag: not written, nothing refers to this inbound,
1.7       "sniffing": {}
        }
      ]
}
```

#### 1.1 `listen`

> `listen`: not written on the server. The default, `0.0.0.0`, applies.

The IP address a node binds to and accepts connections on. In the server's config, it is where the client connects. In the client's config, it is where the apps on the device connect, usually `127.0.0.1` (written by the VPN client itself).

**Choice and Rationale**
Not written so it assumes default value. With the default, Xray accepts connections on every address the server holds. Jerry has no address to read, and nothing goes stale if the server's own address changes. It also works on servers behind NAT, where the address the server holds is not the public one.

#V2_Note:
> The public address the user inputs is used for the SSH setup and for the client's outbound link.

**⚠️WARNING💀:**

> with `listen` left out, Xray accepts connections on port `443` **at every address the server holds.** On a server with one or two addresses, it's fine to leave it to default to `0.0.0.0` / `::`. **On a server that holds a whole IP range, every one of those addresses answers. If your server holds many addresses, pin `listen` to one IP address**

#V2_Note:
> Can run a command that checks if the user's server has more than 1 , then , present the user with the IP's, and be like : ALOOO. Which one do you want homie ?

*FYI:*

- **Default:** `0.0.0.0`, which means every IP address the server holds. `::` means the same, and both cover IPv4 and IPv6 together.
- **One address:** `listen` takes a single IP address. An inbound pinned to one address serves that address only, so IPv4 or IPv6 and not both.
- **Also accepts:** a Unix socket path in place of an address. If you fancy putting Xray behind a reverse proxy on your server, this is the option to look at.
- **Note:** on a UDP inbound, a server that holds several IP addresses should bind to one specific address.
  - With TCP, the handshake settles both ends of a connection: the client's address, and the server address the client contacted. Every reply leaves from that server address.
  - UDP has no handshake, so nothing is settled. Each reply needs a source address chosen for it.
  - When the server listens on `0.0.0.0`, the kernel has to make that choice without knowing which address the client contacted, and it silently uses its default one. Nothing fails on the server, but the client ignores a reply that comes from an address it never wrote to.
  - Binding to one address leaves the kernel nothing to choose.
  - Jerry's inbound is TCP, so this does not affect the starter config.

#### 1.2 `port`

> `port`: `443`

The port a node listens on, at the address given in `listen`. In the server's config, it is the port the client connects to. In the client's config, it is the port the apps on the device connect to.

The client's inbound port is chosen by the client application, not by Jerry. The manual's sample uses `1080`.

**Choice and Rationale**
Port 443; it is THE port HTTPS uses, and the REALITY disguise presents the server as an ordinary HTTPS site.

#V2_Note:
> Check the ufw / packet filter. Make sure that TCP port 443 is free. If not, run ufw / fire wall check. Tell user if you think it's their provider. Also ... if now uwf, part of A has to be like -> ALOOO. WHAT ARE YOU DOING WITH NO UFW AND NO LIMIT ON SSH ? CLOSE THEM DUMBASS!!!

*FYI:*

- **Accepts:** one port (`443`), a range (`"5-10"`), or a list that mixes both (`"11,13,15-17"`).
- **Also accepts:** `"env:NAME"`, which reads the port from an environment variable.
- **Note:** each port in a range gets its own listening socket, so large ranges are costly. The manual says problems may start as the count nears four digits.

**!Note:**
> Make sure ufw / provider packet filter allows tcp on port 443 if you are using the starter config!

#### 1.3 `protocol`

> `protocol`: `vless`

The protocol an inbound speaks: the agreed format in which the two ends of the link exchange bytes. It is chosen once per inbound, and the choice decides the shape of `settings` (1.4).

**Choice and Rationale**
`vless` on the server's inbound. Jerry pairs [VLESS](https://xtls.github.io/en/config/inbounds/vless.html) with REALITY and Vision(xTLS). Vision and VLESS Encryption are both set in `settings`. For a `client -> box` architecture, it performs best imo.

*FYI:*

The manual lists eleven inbound protocols. They fall into two groups, by who is on the other end:

| The other end is               | Protocols                                                                    |
| ------------------------------ | ---------------------------------------------------------------------------- |
| another proxy node             | `vless`, `vmess`, `trojan`, `shadowsocks`, `wireguard`, `hysteria`, `masque` |
| an app or the operating system | `socks`, `http`, `tun`, `tunnel`                                             |

The client's outbound uses `vless` as well, since it is the other end of the same link. The client's inbound uses a protocol from the second group, chosen by the client application.

#### 1.4 `settings`

Manual: [VLESS inbound](https://xtls.github.io/en/config/inbounds/vless.html)

`settings` holds the options of the protocol chosen in 1.3, so its shape changes with the protocol. This section covers the `vless` shape.

VLESS is a lightweight protocol that links an Xray client to an Xray server. It identifies each user by a UUID.

With `vless`, `settings` has four fields :

1. `users`
2. `flow`
3. `decryption`
4. `fallbacks`

```jsonc

{
  // Not valid JSON: the numbers are for reference only.
1.4       "settings": {
1.4.1       "users": [
              {
                "id": "<GENERATED: xray uuid>",
                // "level": 0 ->  It's personal use , so , Jerry cooks 1 user , all users are level 0
              }
            ],
1.4.2       "flow": "xtls-rprx-vision", // XTLS Vision. It hides the TLS inside TLS traffic pattern through padding. 
1.4.3       "decryption": "<GENERATED: xray vlessenc, the server string>"
// 1.4.4 fallbacks: not written , because it cannot be used with decryption that is not none
          }
}
```

##### 1.4.1 `users` ( 1.4.1.1 )

> `users`:  A single generated UUID `id`

The list of users the server accepts. Each user is one identity that a client can connect with.

**Choice and Rationale:**

- `id`: a random UUID, generated with `xray uuid`. This UUID is also used by the uri cooker.
- `level`: Not written, defaults to `0`.

| Field     | What it is                                                                                                                |
| --------- | ------------------------------------------------------------------------------------------------------------------------- |
| `id`      | The user's ID, which works as the VLESS password. A UUID, or any string shorter than 30 bytes, which Xray maps to a UUID. |
| `level`   | The user level, which selects the `policy` rules that apply. Default `0`.                                                 |

- **Note:** a custom string and the UUID it maps to are the same user. A string that is easy to guess is therefore a weak ID.

*FYI:*

Jerry does not set the following:

1. `email` (nothing reads the label),
2. `flow` (set once in 1.4.2 instead),
3. and `reverse` (the server is not used as a reverse proxy).

| Field     | What it is                                                                                                                |
| --------- | ------------------------------------------------------------------------------------------------------------------------- |
| `email`   | A label for this user in logs and statistics.                                                                             |
| `flow`    | The flow control mode for this user. Left empty, the user takes the value of `settings.flow` (1.4.2).                     |
| `reverse` | Turns this user's connections into a reverse proxy tunnel, and disables normal use for that user.                         |

#V2_Note
> Can perhaps enable jerry to add users? Maybe init 1 user, then add. Or, off the bat , support multi user set-up. Seems ultra fancy tho...
> Jerry needs to install Xray on the server. It also has to update if it exists on box

##### 1.4.2 `flow`

> `flow`: `xtls-rprx-vision`

The flow control mode for the inbound. It decides how the traffic inside the link is handled, and with it whether Vision is used. The value set here is the default for every user whose own `flow` is empty.

The client's uri must include `xtls-rprx-vision`, since both ends use Vision. **However** a server side value of `xtls-rprx-vision` can also match with a client's flow set to `xtls-rprx-vision-udp443`.

| Value                     | Server's inbound | Client's outbound | What it does                                      |
| ------------------------- | ---------------- | ----------------- | ------------------------------------------------- |
| empty, or left out        | yes              | yes               | A regular TLS proxy, with no Vision.              |
| `xtls-rprx-vision`        | yes              | yes               | Vision. On the client, it also blocks UDP 443.    |
| `xtls-rprx-vision-udp443` | no               | yes               | Vision, without the block on UDP 443.             |

REALITY (transport security) sets up an outer TLS layer between the client and the server. Inside it travels the inner connection: the app's own TLS to the site it wants (not to be confused with `target`). When that inner connection is TLS 1.3, Vision stops encrypting it a second time and passes the already encrypted bytes straight through.

However, **every inner TLS connection over TCP has to complete its own TLS handshake, which has a recognizable pattern of sizes and timing** (QUIC is blocked on the client, see the warning below). Vision saves the day by padding the inner TLS handshake, which hides that pattern.

*Note:*
> Do not get this twisted with Final Mask (1.5.5). Final Mask sits outside the transport security: on the wire it comes in front of the outer TLS, in the clear. Vision works inside the outer TLS, on the inner connection.

**Choice and Rationale**
`xtls-rprx-vision`, set here; can be set per user inside the UserObject, in which case it takes priority.

The outer `flow` value, is the default in case per-user is not configured. If a user specifies a `flow` value, that takes precedence. Jerry leaves the user's `flow` out and sets XTLS up as the default for every user.

**⚠️WARNING💀:Vision and QUIC**
By default, Vision blocks QUIC. This happens on the client side, so no QUIC reaches the server. The app sends its UDP packets to port 443 (via `lo` or `tun0`), but the Xray client on the device refuses to proxy them; it never makes the `write()` syscall that would send them into the tunnel. Accordingly, apps with fallback options, such as a browser, fall back to HTTPS over TCP.

There are two reasons for the block.

First, Vision cannot do its job on QUIC. Its padding and pass-through are built for TLS over TCP, and QUIC traffic gets neither.

Second, speed. With HTTPS over TCP, the data is encrypted once, by the browser: after the handshake, Vision lets the browser's TLS 1.3 data through without the outer layer encrypting it again. QUIC would instead run on top of the tunnel's TCP, with both layers resending and pacing. Jerry keeps this default.

💀
> The block can be turned off on the client, by setting the flow to `xtls-rprx-vision-udp443`. QUIC goes through the tunnel, but **Vision does not work on those connections**. You can use it if you use programs that only speak QUIC , but be wary of the trade-off.

*FYI:*
Vision only works in certain setups: over TCP with TLS or REALITY, or with VLESS Encryption turned on.

##### 1.4.3 `decryption`

> `decryption`: x25519 or ML-KEM-768 server string, generated by `xray vlessenc`

The setting for VLESS Encryption, an extra layer of encryption for the VLESS header and the inner TLS handshake inside REALITY.

`xray vlessenc` prints four strings, in two pairs. Each pair has one string for the server and one for the client:

| Pair       | Server string        | Client string            |
| ---------- | -------------------- | ------------------------ |
| X25519     | goes in `decryption` | goes in the client's uri |
| ML-KEM-768 | goes in `decryption` | goes in the client's uri |

VLESS Encryption works like a shell around the VLESS header. It is built inside the REALITY tunnel, once the REALITY handshake is done, in two steps. Each step makes one secret:

1. **Identity (Secret A):** the client mixes a secret against the public key in its string. Only the server, which holds the private half in `decryption`, can arrive at the same secret. This is **Secret A**. The client seals (AEAD) the rest of its first message with it. This step also acts as another identity check at the protocol layer, using a pinned key (X25519 or ML-KEM-768).
2. **Encryption (Secret B):** the sealed part carries two fresh public keys from the client, made for this connection only: one ML-KEM-768 and one X25519.A server that reached Secret A can open it, and answers with two things, sealed the same way; inside the seal, are the following:

   - **ML-KEM-768:** the server makes a random secret and a ciphertext of it, and sends the ciphertext. Only the client's matching private key can get the secret back out.
   - **X25519:** the server sends a fresh public key of its own. Each end mixes its own private key with the other end's public key, and both arrive at the same value.

The two results joined together are **Secret B**. This step is post-quantum whichever pinned key is used in step 1.

**Final key = Secret A + Secret B.** It encrypts the VLESS header and the inner TLS handshake.

The encryption is authenticated (AES-GCM or ChaCha20-Poly1305). A message opened with the wrong key gives an error, not garbage. So no signature is needed: a message that opens is the proof.

**Padding:** the shell's handshake has sizes that can be recognized, the same problem the inner TLS handshake has. Vision (1.4.2) pads what comes after the VLESS header, and this handshake comes before it. So the shell pads itself: each end adds padding of random length to what it sends, with random waits in between. The padding blocks in the string set how much (see the note in the FYI). If the string has none, Xray uses a default set.

**Choice and Rationale**
X25519 Strings

Encryption is turned on to **guarantee PQE** regardless of the security standard of the destination you wish to reach on the `Client -> Server` edge. Especially important in authoritarian countries since your traffic might be recorded and decrypted later using a QC or some LLM discovered 500 IQ math (take it up with Sam & Dario).

**Why X25519 and not ML-KEM-768:** the pair only decides how Secret A is made, which is the identity check. Secret B is post-quantum with either pair, so recorded traffic is protected either way. The ML-KEM-768 pair would make the client's link about 1,600 characters longer, for a benefit that only matters if the client string leaks and a quantum computer exists. If X25519 goes extinct, will update.

**⚠️Note:**
> PQE on the `Box -> Internet` edge is dependent on the destination compatibility, but that edge is outside your censor's network.

**⚠️Note:**
> With VLESS encryption on, the client needs a recent Xray, from August 2025 or later, and `fallbacks` cannot be used together with it.

*Note:*
> This field cannot be left empty: to turn the layer off, it has to say `"none"`.

#V2_Note
> Add the option for the user to choose . If AI labs break X25519, then Force ML-KEM -- recent 出来事

*FYI:*

| Value                         | What it means            |
| ----------------------------- | ------------------------ |
| `"none"`                      | VLESS Encryption is off. |
| a string from `xray vlessenc` | VLESS Encryption is on.  |

**Note:** the string is a list of blocks joined by dots: the handshake method, how the traffic should look, a ticket lifetime, padding settings, and at the end the key that proves the server's identity. The manual advises generating it with `xray vlessenc` instead of writing it by hand.

##### 1.4.4 `fallbacks`

> `fallbacks`: not written.

A list of places to send a connection that turns out not to be valid VLESS. On an inbound that uses ordinary TLS, a visitor who fails the VLESS check is handed to another service, usually a real web server. Someone probing the port then sees a normal website, not a closed connection.

**Choice and Rationale**
The field is left out.
Fallbacks belong to inbounds that use TCP with ordinary TLS, and the manual says other setups must not have them. Jerry's inbound uses REALITY, which does the same job its own way: a connection that fails REALITY's check is forwarded to the `target` site (see 1.5).

*Note:*
> fallbacks cannot be combined with VLESS Encryption, which Jerry turns on in 1.4.3.

*FYI:*
The default behavior for fallback: a connection that fails the VLESS check is closed.

#### 1.5 `streamSettings`

Manual: [Transport](https://xtls.github.io/en/config/transport.html)

`streamSettings` is Xray's interface for configuring the transport of a connection (how two nodes on a particular edge communicate). Every inbound and outbound may include one. Both sides of the edge must be configured to be compatible with one another.

*Note:*
> Remember, a protocol is just 2 nodes agreeing to something. 1.5 is the server's inbound, and the client connects to it directly. So the client's outbound, built from the URI values, must match the inbound values we cook for the server.

Specifically, 6 of its fields get a frame here:

1. `method`: picks the transport method. The default is `raw`.
2. `○○Settings`: the settings of the chosen method. Every method has its own settings object.
3. `security`: picks the transport security: `none`, `tls` or `reality`.
4. `○○Settings`: the settings of the chosen security.
5. `finalmask`: configures the final stage of traffic obfuscation.
6. `sockopt`: configures low-level network behavior.

The manual groups the settings into three layers:

| Layer              | Fields                                                      | Jerry sets                                                                      |
| ------------------ | ----------------------------------------------------------- | ------------------------------------------------------------------------------- |
| Transport method   | `method`, plus the settings object of the chosen method     | nothing written. The default `raw` applies: plain TCP with nothing added        |
| Transport security | `security`, plus the settings object of the chosen security | `reality`, with `realitySettings` (1.5.4)                                       |
| Extra settings     | `finalmask`, `sockopt`                                      | `finalmask`: nothing written, no mask. `sockopt`: `tcpcongestion` set to `bbr`  |

**Note:**
> Jerry uses `raw` as the method with defaults and applies no mask, thus `method`, `rawSettings` and `finalmask` are left out. The README still has entries on them however.

**⚠️Note:**
> If you wanna cook a CDN fronted config, look into xhttp.

Given Jerry's choices , the config has the following structure:

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
1.5       "streamSettings": {
// 1.5.1     method: not written, the default raw applies
// 1.5.2     rawSettings: not written, both of its fields are at their defaults
1.5.3        "security": "reality",
1.5.4        "realitySettings": { "<4 of its 12 fields are written, see 1.5.4>" },
// 1.5.5     finalmask: not written, the default {} applies
1.5.6        "sockopt": { "tcpcongestion": "bbr" }
          }
}
```

##### 1.5.1 `method`

> `method`: not written (default `raw`)

The transport method: It allows you to optionally add a protocol layer (HTTP, gRPC, WebSocket) around the VLESS payload, enabling multi node network configurations. Each connection uses exactly one transport method, and both peers must be configured with the same method.

```ASCII
[ IP ][ TCP ][ finalmask: optional ][ REALITY ][ Shell ][ VLESS ][ Payload ]
                                               \___________________________/
                                                folds into [ Payload ] below

A. Fill the slot. TCP stays.

raw          [ IP ][ TCP ][ TLS / REALITY ]                [ Payload ]   <- Jerry, with REALITY
xhttp        [ IP ][ TCP ][ TLS / REALITY ][ HTTP         ][ Payload ]
grpc         [ IP ][ TCP ][ TLS / REALITY ][ gRPC         ][ Payload ]
websocket    [ IP ][ TCP ][      TLS      ][ WebSocket    ][ Payload ]   TLS only
httpupgrade  [ IP ][ TCP ][      TLS      ][ HTTP upgrade ][ Payload ]   TLS only

                                                  ↑
                                                  |
                                                  +---> TLS: the node in the middle opens the TLS box, then reads this box to proxy.
                                                        REALITY: no node outside your control (CDN) can open it.

B. Swap the TCP box.

mkcp         [ IP ][ UDP ][        mKCP        ][ Payload ]
hysteria     [ IP ][ UDP ][ QUIC, TLS built in ][ Payload ]
```

**Choice and Rationale**
`method`: not written

The default is `raw`. With RAW, Xray sends the data wrapped by the proxy protocol directly over a TCP connection, without an additional transport layer.

Jerry's topology is a direct connection: the client connects to the server with no node between them. The other transport methods mainly serve topologies in which an intermediary, such as a CDN or a reverse proxy, forwards the traffic.

The client URI specifies the transport method in its `type` parameter, which Jerry sets to `tcp` (see below).

**⁉️Server Omitted, Client Written:**

On the server, the inbound omits `method`, so the default, `raw`, applies. In the client URI however, the corresponding `type` parameter is written explicitly, and its value is `tcp`, the former name of `raw`.

The RAW transport was formerly called TCP. The manual [renamed it](https://xtls.github.io/en/config/transports/raw.html) because the original name was ambiguous(I dk. I suppose. Ask RPRX). In a config, Xray still [accepts `tcp`](https://github.com/XTLS/Xray-core/blob/main/infra/conf/transport_internet.go) as an alias of `raw`. The [share link standard](https://github.com/XTLS/Xray-core/discussions/716) was not renamed, so in a URI the value is still `tcp`. A client application reads `type=tcp` from the URI and may write `tcp` into its own Xray config, which Xray accepts.

Client applications differ beyond the standard. For example, v2rayN also accepts `type=raw`, and both v2rayN and v2rayNG fall back to this transport method when `type` is missing. That is each application's own behavior, not part of the standard.

**❗For the URI:**
> Jerry always writes `type=tcp` in the client URI. It is the value the share link standard defines, so the URI does not depend on any application's fallback.

*FYI:*

The manual lists nine methods:

| Group                       | Methods                                     | Typical use |
| --------------------------- | ------------------------------------------- | ----------- |
| Direct, no additional layer | `raw`                                       | A direct connection between the two peers. |
| HTTP-based                  | `xhttp`, `grpc`, `websocket`, `httpupgrade` | An intermediary, such as a CDN or a reverse proxy, forwards the traffic as HTTP. |
| UDP-based                   | `mkcp`, `hysteria`                          | mKCP simulates TCP over UDP and trades bandwidth for lower latency. Hysteria is the QUIC transport of Hysteria2. |
| Bound to one protocol       | `masque`                                    | Available only with the `masque` protocol, so not with VLESS. |
| No manual page yet          | `xdrive`                                    | VLESS only, and VLESS Encryption is required. `security` can be `none` or `tls`, so no REALITY. |

**⚠️Note❗:**
> For a CDN-fronted configuration, consider `xhttp`. The manual's [WebSocket](https://xtls.github.io/en/config/transports/websocket.html) and [HTTPUpgrade](https://xtls.github.io/en/config/transports/httpupgrade.html) pages both recommend switching to XHTTP, because those two methods show recognizable traffic characteristics such as "ALPN is http/1.1".

##### 1.5.2 `rawSettings`

> `rawSettings`: not written (both of its fields stay at their defaults)

The settings object of the RAW transport method (1.5.1). Xray reads it only when `method` is `raw`. It has two sub-fields: `acceptProxyProtocol` and `header`.

**Choice and Rationale**
`rawSettings`: not written

Jerry keeps both fields at their default values, so the object is omitted.

- **`acceptProxyProtocol` stays `false`:** no reverse proxy sits in front of Jerry's server, so no peer sends a PROXY protocol header. This is only useful if the outbound to this inbound , say Ngnix infront of Xray, does send proxy protocol line.
- **`header` stays `none`:** Jerry relies on REALITY (1.5.3) for camouflage.
*FYI:*

| Field                 | Default              | Description |
| --------------------- | -------------------- | ----------- |
| `acceptProxyProtocol` | `false`              | Inbound only. Whether the inbound requires the PROXY protocol, which a reverse proxy such as HAProxy or Nginx uses to pass on the real source IP address and port of a request. |
| `header`              | `{ "type": "none" }` | Packet header obfuscation. `none` applies no obfuscation; `http` applies HTTP obfuscation. |

*Note:*
> HTTP obfuscation must be configured on both the inbound and the corresponding outbound, with consistent content.

##### 1.5.3 `security`

> `security`: `reality`

The transport security: the mechanism that protects the connection between the two peers during transport. A connection uses one option, and **both peers must be configured with the same one.** Alternatively, you can set this to none and rely on VLESS Shell encryption, tho I would not recommend it.

**Choice and Rationale**
`security`: `reality`

Standard TLS would also protect the connection: it provides an encrypted tunnel in which the VLESS payload travels. REALITY has three OP advantages over TLS in a direct topology:

1. **No domain name and no certificate headache:** standard TLS requires a domain name and a certificate issued for it. REALITY requires neither.
2. **Built-in resistance to active probing:** traffic that fails REALITY authentication, such as a probe sent by a censor, is forwarded directly to a genuine site, so the probe receives that site's real response. With standard TLS, the operator (AKA your unpaid ass) has to build and maintain a decoy website to get the same protection.
3. **Blending in with popular traffic:** REALITY lets you cosplay as a カメレオン; the handshake presents the server name and handshake characteristics of the target site. **IF the target (I call it decoy) is a widely used website, the connection resembles the large volume of ordinary traffic to that site.** A standard TLS server presents its own domain name and certificate, which few clients other than you connect to, so it stands out more.

Traffic analysis of packet sizes and timing is outside the scope of REALITY. The Vision flow control (1.4.2) deals with it.

The fields are covered in `realitySettings` (1.5.4).

The client URI carries the same choice in its `security` parameter. Jerry writes `security=reality`.

**⚠️WARNING💀:**
> If the `security` parameter is omitted from the URI, the share link standard defaults it to `none` (section 4.3.1, copy dated 2026-10-23). The client would then not use REALITY, its configuration would not match the server's, and the connection would fail.

*FYI:*

| Value     | Meaning | Compatible transport methods |
| --------- | ------- | ---------------------------- |
| `none`    | No transport security. This is the default. | All except `hysteria` and `masque`. |
| `tls`     | Standard TLS, with a certificate of the server's own. | All nine. `hysteria` and `masque` require it. |
| `reality` | A modified form of TLS that uses the appearance and handshake characteristics of a target site as camouflage. | `raw`, `xhttp`, `grpc`. |

*Note:*
> With `security` set to `none`, VLESS can connect only to private network addresses, unless VLESS Encryption (1.4.3) is enabled. VLESS Encryption protects the payload, but the manual cautions that the ability to communicate securely over the public Internet does not imply the ability to circumvent censorship.

*ALSO FYI:*
DPI generally works in two ways:

1. **Inspection of cleartext fields:** it reads what is not encrypted, such as the server name (SNI) in a TLS handshake, and compares it with a block list or an allow list.
2. **Traffic analysis:** it observes packet sizes and timing, and infers the type of traffic from them.

A censor can follow up with **active probing**: it connects to a suspicious IP address itself and examines the response.

REALITY answers way 1 and active probing. The Vision flow control (1.4.2) deals with way 2.

##### 1.5.4 `realitySettings`

Manual: [REALITY](https://xtls.github.io/en/config/transports/reality.html)

The settings that belong to the `reality` security. REALITY is a modified TLS: the server answers the client's hello the way a real website, the `target`, would answer it, so the link looks like a visit to that site.

The server checks every incoming connection. One that passes every check is treated as a real client. One that fails any of them is forwarded to the `target`, so the visitor gets the real website. Here is a rough flow:

```text
1. The client sends its hello
     It is a TLS 1.3 hello, shaped like a browser's. -> (in uTLS finger print, configured below)
     Its server name field (SNI) carries the decoy's domain.
     Its session ID field, 32 bytes that are normally random, carries a hidden token:
       the client's Xray version, the current time, and its short ID.
     The token is locked with a secret that only the holder of `privateKey` can rebuild. -> (this is why REALITY does not need a certificate of its own, while HYS2 does)

2. The server checks the hello
     Is it TLS 1.3?
     Is the server name on `serverNames`?
     Does the token unlock?
     Is the version within `minClientVer` and `maxClientVer`?
     Is the time within `maxTimeDiff`?
     Is the short ID on `shortIds`?

3. The server answers
     every check passed  ->  it answers the way the decoy would, with a temporary certificate
                             stamped so the client can tell this is the real server. The link is up.
     any check failed    ->  it forwards the connection to `target`, and the visitor
                             gets the real website. Basically becoming an unpaid CDN / accelerator node (unless you throttle, look below)
```

The object has 18 fields: 12 for the server, covered here, and 6 for the client, which travel in the client's link.

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
1.5.4         "realitySettings": {
// 1.5.4.1      show: not written, the default false applies,
1.5.4.2         "target": "<DECOY DOMAIN>:443",
// 1.5.4.3      xver: not written, the default 0 applies,
1.5.4.4         "serverNames": ["<DECOY DOMAIN>"],
1.5.4.5         "privateKey": "<GENERATED: xray x25519, the private key>",
// 1.5.4.6      minClientVer: not written, the default "" applies,
// 1.5.4.7      maxClientVer: not written, the default "" applies,
// 1.5.4.8      maxTimeDiff: not written, the default 0 applies,
1.5.4.9         "shortIds": ["<GENERATED: openssl rand -hex 8>"]
// 1.5.4.10     mldsa65Seed: not written, the default "" applies,
// 1.5.4.11     limitFallbackUpload: not written, the defaults (all 0) apply,
// 1.5.4.12     limitFallbackDownload: not written, the defaults (all 0) apply
              }
}
```

###### 1.5.4.1 `show`

> `show`: not written (default `false`)

A debug switch. When it is on, the server writes a line about every incoming connection to its log: who connected, and whether the connection passed REALITY's checks.

**Choice and Rationale**
`show`: not written

The default, `false`, applies. The output is only useful for studying who is knocking on the server, and it records visitors' addresses.

*Tip:*
> If you are curious whether big brother is probing, set this to `true` and inspect the logs. If you do find evidence of probing, let me know, because we might be over-paranoid here.

*FYI:*

- **What it prints when turned on:** the visitor's address and port; the client's Xray version, clock and short ID, if its token unlocked; whether the checks passed; and for a failed one, the server name that was forwarded to `target`.
- **Where:** the system journal, read with `journalctl -u xray`.

###### 1.5.4.2 `target`

> `target`: `<DECOY DOMAIN>:443`

*❗Note on Naming:*
> The manual calls this field `target`; its former name was `dest`. I also refer to the target site as the "decoy".

The website that REALITY imitates, given as a domain name and a port, for example `example.com:443`. The field is required. The server uses the target in two ways:

- **For a connection that fails authentication:** the server forwards the connection to the target, so the visitor receives the genuine site.
- **For a connection that passes:** the server relays the client's hello to the target, observes how the target answers, and answers its own client with the same handshake parameters.

**Choice and Rationale**
`target`: `<DECOY DOMAIN>:443`

The domain is a user input. Jerry appends the port `443`, the standard HTTPS port. The same domain is also used in `serverNames` (1.5.4.4), and it travels to the client in the URI as the `sni` parameter. The `target` field itself stays on the server.

**💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀WARNING💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀💀:**

❗❗❗ **Choosing a decoy**

Warning 1:

> The manual's best practice is a site in the same network [Autonomous System Number](https://www.cloudflare.com/learning/network-layer/what-is-an-autonomous-system/) as the server, so that the server name and the server's IP address plausibly belong together.

You can look up the ASN associated with an IP address using [RIPEstat](https://stat.ripe.net/).

Warning 2:

> A site behind a CDN can be a poor choice: traffic that fails authentication is forwarded to the target, so the server would act as a port forwarder for that CDN and could be abused.

If a CDN-hosted site is the only option, the manual suggests rate-limiting the forwarded traffic with `limitFallbackUpload` and `limitFallbackDownload` (1.5.4.11 and 1.5.4.12). It also cautions that this rate limiting is itself a fingerprint.

Warning 3:

> In V1, Jerry does not verify the decoy against the server's network.

#V2_Note : Maybe add a checker mechanism. It works on plausibility  , so not sure how to even cook.

**Post-quantum key exchange:** if the target supports X25519MLKEM768, the REALITY client uses that algorithm for key negotiation as well, with no extra configuration.

*FYI:*

- **Former name:** `dest`. Xray treats the two names (`dest` and `target`) as aliases.
- **It marks the server side:** Xray decides whether a config is server-side or client-side by the presence of this field, so it must not appear in a client config.
- **Comparing candidates:** `xray tls ping <domain>` shows how a site answers, including whether it supports X25519MLKEM768.

###### 1.5.4.3 `xver`

> `xver`: not written (default `0`)

Whether the server sends a PROXY protocol header to the `target` when it forwards a connection to it. The PROXY protocol passes the real source IP address and port of the visitor. Without it, the target sees the server's own address as the source, because the server opens the connection to the target.

**Choice and Rationale**
`xver`: not written

The default, `0`, applies: no PROXY protocol header is sent. The header is only useful for a target that expects it, which in practice means a site under your own control that is configured to read it. Jerry's decoy is a third-party website, and an unexpected header at the start of the connection would break the forwarded connection.

*FYI:*

| Value | Meaning |
| ----- | ------- |
| `0`   | No PROXY protocol header is sent. This is the default. |
| `1`   | The header is sent in version 1 of the format, which is printable text. The manual recommends `1` if the header is needed. |
| `2`   | The header is sent in version 2 of the format, which is binary. |

*Note:*
> This is the same PROXY protocol as `acceptProxyProtocol` in 1.5.2, in the opposite direction. There, the inbound is told to expect the header. Here, Xray is told to send it.

###### 1.5.4.4 `serverNames`

> `serverNames`: `["<DECOY DOMAIN>"]`

The list of server names (SNI values) that the server accepts from clients. The field is required. A client must send a hello whose server name is on this list; otherwise the connection fails REALITY's checks.

How the check works:

1. A website's certificate can list several names, its Subject Alternative Name (SAN) list. Each of them is a name the genuine site accepts, which is why this field is a list.
2. The server checks the name before it reads the token in the session ID.
3. A hello whose server name is not on the list fails at that point. The connection is forwarded to the `target`, and the token is not examined.

The client sends one name, and it must match an entry on the list exactly.

**Choice and Rationale:**
> `serverNames`: `["<DECOY DOMAIN>"]`

The same user input as in `target` (1.5.4.2), without the port, is written here automatically by Jerry.

- **Why a single name:** the list is not transmitted, so it is not visible from outside. It only determines which names Jerry's own client may use, and that client uses one.
- **The client URI** carries this name in its `sni` parameter, and the client application sends it as the server name in its hello. Jerry always writes `sni`: if it is omitted, the share link standard falls back to the server's address, which for Jerry is an IP address, and the connection would then fail the name check.

*FYI:*

- **Valid names:** the manual says the list usually stays consistent with `target`. Valid values are the names the target accepts, typically the SAN values on its certificate.
- **No wildcards:** `*` is not supported.
- **An empty string in the list:** the server then also accepts a hello without a server name, and the client sets its `serverName` to any valid IP address as a placeholder. The target must be a site that does not reject such a hello. Jerry does not use this.

**⚠️Note❗:**
> most web traffic carries an SNI, so a hello without one blends in less.

*FYI, the server name as a fingerprint:*

TLS prescribes no pattern of server names for a site: each hello carries the single name the client wants to reach. Two TLS mechanisms do change what a browser's hello to a site looks like, and both bear on the choice of decoy.

**Encrypted Client Hello (ECH, [RFC 9849](https://rfc-editor.org/rfc/rfc9849.html)):** a site can publish an ECH configuration in its DNS `HTTPS` record ([RFC 9848](https://rfc-editor.org/rfc/rfc9848.html)). A client that supports ECH then encrypts the real server name and places the configuration's `public_name` in the visible server name. Cloudflare, for example, enables ECH by default on its Free plan, and all of its ECH sites share the visible name `cloudflare-ech.com` ([Cloudflare docs](https://developers.cloudflare.com/ssl/edge-certificates/ech)).

**⚠️Note❗:**
> REALITY's client sends the decoy's name in cleartext. If the decoy publishes an ECH configuration, **ECH-capable browsers no longer show that name, so a hello that shows it belongs to a smaller group of clients.**

A decoy without ECH avoids this (one more reason for the CDN warning in 1.5.4.2). To check a domain: `dig +short HTTPS <DECOY DOMAIN>`; an `ech=` parameter in the answer means the site publishes an ECH configuration.

**Session resumption ([RFC 8446](https://rfc-editor.org/rfc/rfc8446.html), section 2.2):**

After a full handshake, a TLS 1.3 server can issue the client a PSK identity (a session ticket). In a later handshake the client offers it in the `pre_shared_key` extension of its hello. The server name stays the same; the hello gains an extension.

Xray's REALITY client sets `SessionTicketsDisabled: true` ([`reality.go`](https://github.com/XTLS/Xray-core/blob/main/transport/internet/reality/reality.go)), which disables session tickets and resumption, so its hellos do not offer a ticket, as on a first visit.

Neither difference is a documented detection method. Whether a censor uses either has not been verified.

###### 1.5.4.5 `privateKey`

> `privateKey`: `<GENERATED: xray x25519, the private key>`

The server's pinned X25519 private key. The matching public key is given to the client(s) in advance. With this key pair, the server authenticates the client and the client authenticates the server, removing the need for the server to have a certificate of its own. No more ACME, no more domain shenanigans, no more self-signed certificate to install into every device's trust store. ◝(ᵔᗜᵔ)◜ life is good.

How (I think) the key is used:

1. The client's TLS hello carries an ephemeral X25519 public key, its key share. REALITY reuses it, so the hello needs no extra field.
2. Each side performs an X25519 key exchange (ECDH): the client with its ephemeral private key and the server's public key, the server with `privateKey` and the client's ephemeral public key. Both obtain the same shared secret.
3. Both sides derive an authentication key from the shared secret with HKDF-SHA256.
4. The authentication key has two uses. The client seals the token in the session ID with it (AES-GCM) and the server opens it, which authenticates the client. The server places an HMAC, keyed with it, in the temporary certificate and the client verifies it, which authenticates the server.

An observer or an impostor server lacks `privateKey` and cannot derive the authentication key. It can neither open the token nor produce a temporary certificate that the client accepts.

**Choice and Rationale**
`privateKey`: `<GENERATED: xray x25519, the private key>`

Jerry generates one key pair for each server with `xray x25519`. The value is a secret that must be unique to the server, so it is generated, not declared.

The command prints three lines. Jerry yoinks two of them:

| Output line            | Goes to                                         |
| ---------------------- | ----------------------------------------------- |
| `PrivateKey`           | this field, on the server only                  |
| `Password (PublicKey)` | the client, as the `pbk` parameter of the URI   |

*Note:*
> `pbk` is the URI standard's own name for this value. The rename to `password` happened only in the client's config file.

The third line, `Hash32`, is the BLAKE3 hash of the public key.

**⚠️Note❗:**
> **The public key is not public❗**

A party that holds public key, together with an accepted server name and a short ID (the URI carries all three), can complete REALITY's authentication, which also reveals that the server runs REALITY. The URI is a credential.

**💀💀💀❗WARNING❗💀💀💀:**
> The pinned key pair, shifts the burden of OPSEC to YOU. Don't share around your client config willy nilly. Don't use online URI or QR code parsers!

*FYI:*

- **Key pinning:** configuring the client with the server's public key in advance is the arrangement SSH uses for host keys. The use differs: an SSH host key signs the key exchange, while this key takes part in the key exchange and signs nothing.
- **Name on the client:** the client-side field is `password`. It was formerly named `publicKey`; the manual says it was renamed to avoid misunderstanding, because the client holds it and it should not be published. The URI parameter was not renamed: it is still `pbk`, and the client application maps it to `password`.
- **Recovering the public key:** `xray x25519 -i "<private key>"` prints the pair again from an existing private key.
- **Separate from 1.4.3:** this key pair belongs to REALITY. The VLESS Encryption keys from `xray vlessenc` are a different pair.

###### 1.5.4.6 `minClientVer` and 1.5.4.7 `maxClientVer`

> `minClientVer`: not written (default `""`, no lower limit)
> `maxClientVer`: not written (default `""`, no upper limit)

The lowest and the highest Xray version that the server accepts from a client. Both fields are optional. The client writes the version of its Xray core into the first three bytes of the token in the session ID, and the server compares that version with the range after it has opened the token. Both limits are inclusive.

A client whose version is outside the range is not accepted, although its token was valid. Its connection is forwarded to the `target`, like any other connection that fails REALITY's checks.

**Choice and Rationale**
`minClientVer`: not written
`maxClientVer`: not written

The defaults apply: no limit on either side. A version range serves an operator who must keep clients they do not control off an outdated version. Jerry's server has one user, who controls both ends and can keep the client current.

*Note:*
> The default of `minClientVer` has changed before. Xray v26.7.11 and v26.7.28 applied a lower limit of `26.3.27` when the field was not written. Since v26.9.30 at the latest, that default is disabled, and an unwritten field means no lower limit (checked: v26.9.30 and v26.11.9). On a server that runs one of the July releases, a client older than v26.3.27 is forwarded to the `target`.

*FYI:*

- **Format:** `x.y.z`, for example `26.3.27`. Each of the three numbers must be below 256.
- **One limit only:** the two fields are independent. Writing one of them limits that side only.
- **Why a lower limit can matter:** the client's Xray version determines which browser fingerprints it can imitate, so an outdated client imitates an outdated browser. Xray's source carries a warning, currently disabled, that changing `minClientVer` "will increase the likelihood of your server's IP being blocked by the GFW". Keeping the client application current serves the same purpose without a limit.

#V2_Note: Hmm. For part A of the stack ... perhaps some tech with updating notifications on the server / client versions could exist? Might be too far fetched tho , cuz version update might change config like it happened on mux ... perhaps , if the project has users, Jerry can send notifications + update the config as well. Ultra fancy thing tho.

###### 1.5.4.8 `maxTimeDiff`

> `maxTimeDiff`: not written (default `0`, no check)

The largest accepted difference, in milliseconds, between the client's clock and the server's. The field is optional. The client writes the current Unix time into the token in the session ID, and the server compares it with its own clock after it has opened the token. A difference in either direction counts.

A client whose time differs by more than the limit is not accepted, although its token was valid. Its connection is forwarded to the `target`.

**Choice and Rationale**
`maxTimeDiff`: not written

The default, `0`, applies: the server does not compare the times.

- **What a limit provides:** it bounds how long a recorded hello stays acceptable. A hello that is captured and sent again after the limit has passed is forwarded to the `target`.
- **Why Jerry does not set one:** a party that replays a hello cannot complete the handshake, because it does not hold the client's ephemeral private key. Against that limited gain stands a real cost: a device whose clock is wrong is refused, and the user sees only a connection that fails.

*FYI:*

- **Units:** the limit is given in milliseconds, while the time in the token has a resolution of one second. A limit must leave room for clock error and network delay.

###### 1.5.4.9 `shortIds`

> `shortIds`: `["<GENERATED: openssl rand -hex 8>"]`

The list of short IDs that the server accepts from clients. The field is required, and Xray refuses a config in which the list is empty. The client writes its short ID into the token in the session ID. After the server has opened the token, it looks the ID up in this list. A client whose ID is not on the list is not accepted, and its connection is forwarded to the `target`.

A short ID is 8 bytes long, written as up to 16 hexadecimal characters. According to the manual, the list "can be used to distinguish different clients".

**Choice and Rationale**
`shortIds`: `["<GENERATED: openssl rand -hex 8>"]`

One short ID of 16 random hexadecimal characters (8 random bytes), generated for each server.

#V2_Note:
> Jerry could offer a set-up with several users, or let users be added and removed through its CLI, cooking a URI for each one. But that turns Jerry into a panel project, and the point of Jerry is speed. Future me's problem.

- **Why one short ID:** with several users, clean OPSEC means one ID for each user, so that one user can be cut off without touching the others. In V1, Jerry is for personal use: one user, one ID.
- **Why random and full length:** a random 8-byte value cannot be guessed. This matters once a list holds several IDs: a client whose ID has been removed still holds the server's public key and could try other values.
- **Why not the empty string:** the list may contain `""`, and the server then accepts a client without a short ID. Every holder of the public key would pass, and the check would add nothing. Jerry adds short ID for good measure.
- **The client URI** carries the ID in its `sid` parameter, and the client application copies it into its `shortId` field. The share link standard allows an empty `sid`, which this server would not accept, so Jerry always writes the generated ID.

*FYI:*

- **Several IDs:** with one ID for each device or person, a single client can be cut off by removing its entry, without changing the key pair or the other clients.
- **Format:** the characters `0` to `f`, at most 16, and an even number of them. A shorter ID is padded with trailing zeroes to 8 bytes.
- **Not visible on the wire:** the short ID lies in the part of the session ID that the client seals with the authentication key (1.5.4.5).

###### 1.5.4.10 `mldsa65Seed`

> `mldsa65Seed`: not written (default `""`, the feature is off)

#V2_Note:
> Especially given the recent cryptography & AI sussy behaviors , could allow the user to choose (OR , if they do drop the bomb that ECC / RSA are dead, force. AHhh, AI, AI , AI man.). like ... warn that URI gets longer, but, more secure.

The seed (private key) of an ML-DSA-65 key pair. ML-DSA-65 is a post-quantum signature algorithm. When the field is set, the server adds an ML-DSA-65 signature to the temporary certificate that it sends to an authenticated client. The client verifies the signature with the matching public key, which it holds as `mldsa65Verify`. This check comes in addition to the HMAC that REALITY already places in that certificate (1.5.4.5).

The feature addresses one future risk, which the manual describes: if a quantum computer able to break X25519 exists, a party that has obtained the client's `password` (the server's public key) could carry out a man-in-the-middle attack.

**Choice and Rationale**
`mldsa65Seed`: not written

The default applies: the server adds no additional signature.

- **It concerns authentication, not confidentiality:** the signature proves the server's identity at the moment a client connects. It encrypts nothing. Traffic that is recorded today and attacked later is protected by the key exchange of `decryption` (1.4.3), which is post-quantum already.
- **The attack requires three conditions at once:** a quantum computer that can break X25519, a leaked client URI, and a position on the network path between client and server.
- **The feature has two costs:** the `target`'s certificate must be longer than 3500 bytes, which narrows the choice of decoy, and the URI grows by about 2,600 characters for the public key.

*FYI:*

- **Generation:** `xray mldsa65` prints two lines, `Seed` and `Verify`. `Seed` is this field. `Verify` goes to the client: `pqv` in the URI, `mldsa65Verify` in the client's config.
- **Why 3500 bytes:** the signature enlarges the temporary certificate. According to the manual, the `target`'s certificate must be large as well, so that the size does not become a fingerprint.
- **Checking a decoy:** `xray tls ping <DECOY DOMAIN>` shows the length of its certificate.
- **Full post-quantum setup:** the `target` must also support the X25519MLKEM768 key exchange. The same command shows it.
- **Other clients:** the signature is carried in a certificate extension, so a client that does not use the feature is not affected.

###### 1.5.4.11 `limitFallbackUpload` and 1.5.4.12 `limitFallbackDownload`

> `limitFallbackUpload`: not written (default: all values `0`, no limit)
> `limitFallbackDownload`: not written (default: all values `0`, no limit)

A rate limit for the connections that fail REALITY's checks and are forwarded to the `target`. There is one object for each direction: upload is client to `target`, download is `target` to client. Both objects hold the same three fields, and both are optional.

The problem the limit addresses: the server forwards every unauthenticated connection to the `target`, for anyone who connects. **If the `target` is hosted on a free CDN, third parties can use the server as a relay to that CDN, at the cost of the server's bandwidth.**

**Choice and Rationale**
`limitFallbackUpload`: not written
`limitFallbackDownload`: not written

The defaults apply: `bytesPerSec` is `0` in both directions, which disables the limit.

- **Why no limit:** the manual's best practice is a `target` in the same ASN as the server (1.5.4.2), and it states that in most cases the feature is then not needed. It is meant for the case in which the `target` has to be a site on a free CDN.
- **Why not as a precaution:** the manual states that **fallback rate limiting "is itself a fingerprint and is not recommended"**, and it asks panels and one-click scripts that set it to randomize the parameters. Jerry does not set it, so there is nothing to randomize.

The three fields of each object, for reference:

| Field              | Default | Meaning                                                                                  |
| ------------------ | ------- | ---------------------------------------------------------------------------------------- |
| `afterBytes`       | `0`     | The number of bytes transmitted at full speed before the limit starts.                   |
| `bytesPerSec`      | `0`     | The base rate after that, in bytes per second. `0` disables the limit.                   |
| `burstBytesPerSec` | `0`     | The burst rate, in bytes per second. It takes effect only when it exceeds `bytesPerSec`. |

**Warning:** Jerry does not verify the decoy (1.5.4.2), so it does not prevent a `target` on a CDN. With such a `target` and no limit, the relay problem above applies.

#V2_Note
> On the checker for the decoy, add another warning for CDN's perhaps.

**💀💀💀❗WARNING❗💀💀💀:**
> Don't use a CDN as the `target`. If you do, make sure you implement randomized limits so your server does not become an unpaid accelerator node!!!

*FYI:*

- **Scope:** the limit applies to each forwarded connection separately. A client that passes REALITY's checks is not limited.
- **Mechanism:** a token bucket. Its capacity is `burstBytesPerSec`, each transmitted byte consumes one token, and the bucket is refilled with `bytesPerSec` tokens every second.
- **Choosing values:** according to the manual, values that are too large have little effect, and values that are too small are easy to detect.

##### 1.5.5 `finalmask`

> `finalmask`: not written (default `{}`, no mask)

The configuration of FinalMask, the last stage of traffic obfuscation. According to the manual, it is applied after Xray has processed transport security, including TLS and REALITY. Its output is therefore what an observer sees in the TCP or UDP payload.

*Tip:*
> "Final" refers to the order of processing: FinalMask is the last layer Xray applies when it sends. The layer applied last is the outermost one, so on the wire it comes directly after the TCP header and before the TLS records.

```text
IP + TCP + [finalmask: Optional] + TLS + [method: Optional -- usually for a node in between] + VLESS header + data

[finalmask]  outside TLS, in the clear.     Jerry: not written, nothing there.
[method]     inside TLS. Encrypted.         Jerry: raw, nothing there.
```

The object has three fields: `tcp`, a list of masks for TCP traffic; `udp`, a list of masks for UDP traffic; and `quicParams`, parameters for the transport methods built on QUIC.

**Choice and Rationale**
`finalmask`: not written

The default applies: no mask, so the TCP payload begins with REALITY's TLS records. REALITY presents the connection as ordinary TLS 1.3 to the decoy's name on port 443. The manual notes that TLS or REALITY alone does not give proxy traffic the characteristics of ordinary HTTPS traffic, and it names Vision and FinalMask as the tools for that. Jerry uses Vision (1.4.2), so no need for the stuff below:

| TCP mask         | What it does                                                                                          | Why Jerry does not use it                                                         |
| ---------------- | ----------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| `header-custom`  | Exchanges configured fixed or random bytes between client and server.                                 | The TCP payload would no longer begin as TLS, which defeats REALITY's imitation.  |
| `sudoku`         | Re-encodes the traffic. The manual refers to the upstream project for details.                        | The same reason.                                                                  |
| `fragment`       | Splits outgoing TCP data, for example the TLS Client Hello, which can bypass blocking by server name. | The name in the hello is the decoy's, and the hello is sent by the client.        |
| `proxy-protocol` | On an inbound, requires the peer to send a PROXY protocol header.                                     | Jerry's clients connect directly. No proxy stands in front of the server.         |
| `filter`         | Allows or blocks connections by source IP address.                                                    | Jerry does not restrict clients by address.                                       |


*Note:*
> The `proxy-protocol` mask is not part of Xray v26.11.9, the release Jerry V1 is built for. It is on Xray's `main` branch and arrives with the next release (see 2.1.3). Delete this note once that release is out.

The `udp` masks and `quicParams` do not apply: RAW runs over TCP, and `quicParams` tunes QUIC in XHTTP H3, Hysteria and MASQUE H3.

*FYI:*

- **Order:** the first item in a list is the innermost layer.
- **UDP masks:** `header-custom`, `mkcp-legacy`, `noise`, `salamander`, `sudoku`, `xdns`, `xicmp`, `realm`, `udphop`, `filter`.
- **On the client:** the share link standard has a parameter for FinalMask, `fm`, which carries the whole `finalmask` object as JSON. Jerry does not write it. A client that needs `fragment` against blocking by server name would set it there.
- **Where it is useful:** according to the manual, the native UDP packets of protocols such as WireGuard have distinctive characteristics, and FinalMask can disguise them.

##### 1.5.6 `sockopt`

> `sockopt`: `{ "tcpcongestion": "bbr" }`

Xray's interface to the kernel's socket options. A socket option is a setting on one socket. An application cannot change a socket directly, so it asks the kernel to do it.

How a socket option works:

1. **Ownership:** a socket is a C struct in the kernel's memory. No application is allowed to access kernel memory.
2. **The problem:** an application may still need to change how the kernel handles its socket.
3. **The handle:** the `socket()` syscall makes the kernel allocate the struct and return a file descriptor (fd) to the application. The fd is a handle to the struct, not the struct itself.
4. **The fix:** the `setsockopt()` syscall. The application passes the fd, the option it wants to change, and the new value. The kernel writes that value into the struct. The kernel reads the struct whenever it handles the socket, so the new value replaces the default behavior from then on.
5. **Xray's `sockopt`:** the config-file form of those calls. One call sets one option. For each field written in `sockopt`, Xray makes the matching `setsockopt()` call on the sockets it creates for this inbound. On this inbound, a field that is not written causes no call for that option, so the kernel's default stays.

```c
int fd = socket(AF_INET, SOCK_STREAM, 0);                // the kernel builds the struct and returns a handle
setsockopt(fd, IPPROTO_TCP, TCP_CONGESTION, "bbr", 3);   // "on that struct, set this option to this value"
```

The second line is the one call that Jerry's config causes.

The object holds four kinds of entries:

- **TCP socket options:** named fields for options that exist only on TCP sockets. Their names start with `tcp`.
- **General socket options:** named fields for options that exist on any socket. Their names carry no prefix.
- **`customSockopt`:** raw access. It sets any socket option by its number, including the ones Xray has no named field for, such as the kernel's UDP socket options. It is meant for advanced users. The named fields are the guarded route.
- **Xray's own settings:** entries that are not socket options. They are kept here because they also concern how a connection gets made.

Every field, by kind:

| Kind                   | Field                  | What it does                                                                |
| ---------------------- | ---------------------- | --------------------------------------------------------------------------- |
| TCP socket options     | `tcpFastOpen`          | TCP Fast Open: data can ride in the first packet of the handshake.          |
|                        | `tcpMaxSeg`            | Largest piece of data put into one TCP packet.                              |
|                        | `tcpKeepAliveIdle`     | Idle time before the kernel starts probing a silent connection.             |
|                        | `tcpKeepAliveInterval` | Time between those probes.                                                  |
|                        | `tcpUserTimeout`       | How long sent data may stay unanswered before the connection is dropped.    |
|                        | `tcpcongestion`        | Which algorithm decides the sending speed (`bbr`, `cubic`, `reno`).         |
|                        | `tcpWindowClamp`       | Upper bound on the receive window the socket advertises.                    |
|                        | `tcpMptcp`             | Multipath TCP: one connection over several network paths.                   |
| General socket options | `mark`                 | Tags the socket's packets with a number that firewall rules can match.      |
|                        | `interface`            | Binds the connection to one named network interface.                        |
|                        | `tproxy`               | Transparent proxy mode (`redirect`, `tproxy`, `off`).                       |
|                        | `V6Only`               | When listening on `::`, accept IPv6 connections only.                       |
| Raw access             | `customSockopt`        | Sets any socket option by its number, at a level you name.                  |
| UDP socket options     | no named field         | Kernel example: `UDP_CORK` collects several writes into one packet.         |
| Xray's own settings    | `domainStrategy`       | How a destination name is turned into an address before connecting.         |
|                        | `happyEyeballs`        | Tries several addresses of one name at once and keeps the first to connect. |
|                        | `dialerProxy`          | Sends the connection through another outbound (chained proxies).            |
|                        | `addressPortStrategy`  | Takes the target address or port from SRV or TXT DNS records.               |
|                        | `acceptProxyProtocol`  | The inbound expects a PROXY protocol header from a proxy in front.          |
|                        | `trustedXForwardedFor` | Which `X-Forwarded-For` senders may override the client's address.          |

**Choice and Rationale**
`sockopt`: `{ "tcpcongestion": "bbr" }`

One field is written, `tcpcongestion`, with the value `bbr`. The other fields are not written, so each keeps its default.

- **Why `bbr`:** the congestion control algorithm determines how fast the server sends. The usual system default on Linux is `cubic`, a loss-based algorithm: it interprets packet loss as congestion and reduces its sending rate. A proxy server is typically reached over a long international path, on which packets are also lost for other reasons. `bbr` sets its rate from the bandwidth and round-trip time it measures, so it keeps its rate better on such a path. The manual marks `bbr` as recommended.
- **Why as a socket option:** it applies to Xray's own sockets on this inbound. The system-wide default (`sysctl net.ipv4.tcp_congestion_control`) is left unchanged.
- **Why on the inbound:** for a download the server is the sender, and it sends to the client over the inbound's connections.

*Note:*
> `tcpcongestion` is supported on Linux only. If the kernel cannot provide `bbr`, Xray logs the failed call at the info level and continues with the system default.

#V2_Note:
> The config asks for `bbr`, and Linux can refuse that request. The failure is supposed to be safe, because Xray keeps running on the system default, but it is also silent. In V2, Jerry should try to confirm if `bbr` is really in use: find out why Linux can refuse it, and have the server setup guard against that. Possibly make this thing optional as well .. cuz there be 100,000,000 ways shit can fail.

*FYI:*

- **On outbounds:** `sockopt` exists on outbounds too. On Freedom it is the only part of `streamSettings` that applies, and Jerry uses `domainStrategy` there (2.1.5.1).
- **The same call through `customSockopt`:** the manual's example for `customSockopt` (level `6`, option `13`, value `bbr`) is equivalent to `"tcpcongestion": "bbr"`.

#### 1.6 `tag`

> `tag`: not written (default: no tag)

The identifier of this inbound. According to the manual, it is "used to locate this connection in other configurations": other parts of the config refer to the inbound by this name. The field is optional.

**Choice and Rationale**
`tag`: not written

Nothing in Jerry's config refers to this inbound. Jerry's routing rule matches on the destination IP address, not on the inbound that received the connection, so the inbound needs no name.

*Note:*
> A tag is local to its own config file. It is not sent to the peer. The client's outbound has a tag of its own, chosen by the client application, and Jerry's URI carries none.

*FYI:*

- **Uniqueness:** a tag that is not empty must be unique among all tags.
- **How a tag is used:** a routing rule can match on the inbound that received a connection (`inboundTag`), and it names the outbound the connection goes to (`outboundTag`). The second is how Jerry's routing rule points at Blackhole (2.2.3 and 4).
- **In the access log:** when an inbound has a tag, Xray's access log shows it next to the outbound's tag.
- **Adding it later:** if a rule ever needs to refer to this inbound, the tag is one line in the inbound.

#### 1.7 `sniffing`

[Manual: inbound, `SniffingObject`](https://xtls.github.io/config/inbound.html)

The client tells the server where a connection should go, in the VLESS header. That destination can be a name or an IP address. If it is an IP, the client's device has already done the DNS lookup, with a resolver the server did not choose.

Jerry is designed so that the server does the lookup itself. The server's own `dns` module asks a privacy-focused resolver over DNS over HTTPS (see 3), and both routing and the Freedom outbound work from that module's answer.

Given the objective, for a normal destination (outside of IP only and ECH), we need to hand over a name as the destination to `routing` and `freedom`; sniffing is the inbound feature that gets it done. Sniffing looks at the first bytes the client sends through the tunnel, which normally contain the name: the SNI of a TLS client hello, or the `Host` header of an HTTP request. When the destination is an IP and a name can be read, sniffing replaces the IP with the name. It only changes the destination. It does not change the data being carried.

Three outcomes are possible for a connection:

1. **A name is read and it is not on the excluded list:** the destination becomes the name. The server looks up the IP itself.
2. **A name is read and it is on the excluded list:** the destination stays as the client sent it. The ECH cover names are on that list.
3. **No name can be read:** the destination stays as the client sent it.

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
1.7       "sniffing": {
1.7.1       "enabled": true,
1.7.2       "destOverride": ["http", "tls", "quic"],
// 1.7.3    metadataOnly: not written, the default false applies,
1.7.4       "domainsExcluded": ["<EXCLUDED NAMES>"]
// 1.7.5    ipsExcluded: not written, the default [] applies,
// 1.7.6    routeOnly: not written, the default false applies
          }
}
```

##### 1.7.1 `enabled`

> `enabled`: `true`

Whether traffic sniffing is enabled for this inbound.

**Choice and Rationale**
`enabled`: `true`

The field must be written: when it is absent, sniffing is off. Jerry needs sniffing so that the server receives a name as the destination and performs the DNS lookup itself (1.7). With sniffing off, the server only sees the destination that the client sent.

*FYI:*

- **Default:** the manual does not state one `¯\_(ツ)_/¯` . In Xray's code the field is a plain boolean, so an absent field means `false`.
- **The other five fields** describe how sniffing behaves. They have an effect only when `enabled` is `true`.
- **Troubleshooting:** disabling sniffing is one of the two tests the manual suggests when a connection breaks. The other is `routeOnly` (1.7.6).

##### 1.7.2 `destOverride`

> `destOverride`: `["http", "tls", "quic"]`

The list of traffic types for which sniffing resets the destination. When the first data of a connection is of a listed type, Xray resets the destination to the name contained in it. Xray sniffs only the types listed here, so the field must be written: with an absent or empty list, no destination is reset.

**Choice and Rationale**
`destOverride`: `["http", "tls", "quic"]`

All three types that carry a name in their first data:

| Value  | Where the name is read from                                        |
| ------ | ------------------------------------------------------------------ |
| `http` | The `Host` header of a plain HTTP request.                         |
| `tls`  | The SNI of a TLS Client Hello.                                     |
| `quic` | The SNI of the TLS Client Hello at the start of a QUIC connection. |

**`quic` and Vision:** this entry is expected to remain unused. With Jerry's URI and a client application built on Xray-core, Vision intercepts UDP traffic to port 443 on the client (1.4.2), so no QUIC reaches the server.

Jerry lists `quic` nevertheless, because that interception is decided on the client, which Jerry does not control. QUIC reaches the server in two cases:

1. **The flow was changed on the client** to `xtls-rprx-vision-udp443`.
2. **The client application is built on another core.** The flow value in the URI is the same, but the core that reads it determines its behaviour. According to the mihomo wiki, mihomo's Vision flow passes UDP traffic to port 443 unless the user adds a rule that rejects it.

With `quic` listed, the server reads the name for these connections as well, and they receive the same server-side DNS lookup as the others.

*FYI:*

- **How `quic` reads the name:** a QUIC handshake also begins with a TLS Client Hello. It travels in the connection's Initial packets, whose payload is encrypted with a key derived from a value in the packet's own header and a constant from the QUIC standard. Any party that holds the packet can derive that key, so the name is as readable as in the `tls` case.
- **`fakedns`:** the fourth possible value. It works together with the `fakedns` module, which Jerry leaves out (11).
- **Sniffing without resetting the destination:** for cases in which the reset breaks a connection, the manual's tip is to keep the types listed here and enable `routeOnly` (1.7.6).

##### 1.7.3 `metadataOnly`

> `metadataOnly`: not written (default `false`, sniffing may read the data)

Restricts sniffing to the connection's metadata. Sniffing has two sources for a name:

1. **The metadata:** the destination that the client wrote in the VLESS header. The header carries one destination, either an IP address or a domain name, not both.
2. **The data:** what follows the header, for example a TLS Client Hello with its SNI.

When the field is `true`, sniffing uses the metadata only and does not read the data.

**Choice and Rationale**
`metadataOnly`: not written

The default, `false`, applies: sniffing may read the data.

- **Why Jerry needs `false`:** when the destination arrives as an IP address, the header holds no name, and the name exists only in the data. Jerry's design depends on reading it (1.7). With `true`, no name would be read, and the server would perform no DNS lookup of its own for any connection.
- **The cost:** to read the data, the server waits for the client's first data before it opens the connection to the destination. According to the manual, this is incompatible with protocols in which the server sends the first message, such as SMTP.

*Note:*
> The manual does not state a default for this field. In Xray's code the field is (as of 2026/12/13) a plain boolean (`infra/conf/xray.go`), so an absent field is `false`.

*FYI:*

- **Who `true` is for:** configurations that use `fakedns`. There, the IP address in the header is one that Xray issued itself, so Xray can map it back to a name without reading the data. According to the manual, sniffers other than `fakedns` are not activated when this field is `true`. Jerry leaves `fakedns` out.

##### 1.7.4 `domainsExcluded`

> `domainsExcluded`: `["<EXCLUDED NAMES>"]`

A list of domain names for which sniffing does not reset the destination. The list does not prevent sniffing from reading: Xray attempts to read a name for every connection, and the name that was read is then compared with this list. On a match, the destination is not reset and remains as the client sent it.

```text
VLESS header arrives, destination is an IP address
  |
  sniffing tries to read a name from the data
  |
  +-- no name could be read       -> the destination stays the IP address
  |
  +-- a name was read
        |
        +-- it matches this list  -> the destination stays the IP address
        |
        +-- no match              -> the destination becomes the name, and the server does the lookup
```

**Choice and Rationale**
`domainsExcluded`: `["<EXCLUDED NAMES>"]`

The field must be written: an absent or empty list excludes nothing. Jerry assembles the exclusion list from two sources:

1. **The manual's example:** three entries from Xray's manual, included as a precaution.
2. **The ECH cover name list:** the file `starter_config/ech_cover_names.csv` in Jerry's repository. Its entries are written into the config so that the reset does not break connections to sites that use ECH.

**❗Note:**
> In V1 the list is static: the names are written into the config when Jerry builds it, and nothing updates them afterwards. If the ECH list file changes, or you edit it yourself, build the config again and replace the config on the server with the new one.

The list as it appears in the config:

```jsonc
"domainsExcluded": [
  "courier.push.apple.com",     // the manual's example: iOS push notifications
  "Mijia Cloud",                // the manual's example: Mijia smart home devices
  "dlg.io.mi.com",              // the manual's example
  "<ECH COVER NAMES>"           // one entry for each name in the ECH list file
]
```

- **Why exclude anything:** the reset is correct only when the name that sniffing read is the real destination. The list holds the names for which that is not the case, or for which the reset is known to cause problems.
- **ECH cover names:** with Encrypted Client Hello (ECH, 1.5.4.4), the real name is encrypted inside the Client Hello, and the readable SNI is a cover name shared by many sites. For sites on Cloudflare it is `cloudflare-ech.com`. A reset would direct the connection to the cover name's address, while the IP address in the VLESS header is the only information that identifies the real site. According to the manual, Xray sees only the name in the outer hello. The comparison is made on that name alone, so each cover name must be listed.
- **The manual's three entries:** according to the manual, such entries may solve issues with iOS push notifications, Mijia smart home devices and voice chat in certain games. The manual does not explain why the reset causes these issues.
- **What happens to an excluded connection:** it is proxied to the IP address that the client sent. The server performs no DNS lookup for it. Routing's Iran rule still checks that IP address (4).
- **Adding an entry:** An entry removes the server-side lookup for every name it matches, so a wrong entry is not harmless.

#V2_Note:
> Keep the list current on a running server with a scheduled job, in the same way as the geo files are updated:
> 1. The list file stays in Jerry's repository and is edited there.
> 2. On a schedule, the server downloads the current file and replaces its local copy.
> 3. Xray is restarted so that it loads the new list.
>
> How the names reach Xray is open. Either the job rewrites `domainsExcluded` in the config from the text file, or the config holds one `ext:file:tag` entry and Xray reads the names from a file in its resource directory. The second way leaves the config untouched, but that file must be in the format of `geosite.dat`, so the text file has to be converted first.
>
> Also open: the schedule, what the job does when the download fails, and what a restart does to open connections.

*FYI:*

**Format:** according to the manual, the same as the domain rules in routing. Three of the forms, shown with the manual's example name:

| Entry                     | `xray.com` | `www.xray.com` | `wxray.com` |
| ------------------------- | ---------- | -------------- | ----------- |
| `xray.com` (plain string) | match      | match          | match       |
| `domain:xray.com`         | match      | match          | no match    |
| `full:xray.com`           | match      | no match       | no match    |

A plain string matches every name that contains it. `domain:` matches a domain and its subdomains. `full:` matches one exact name. `regexp:`, `keyword:`, `dotless:`, `geosite:` and `ext:file:tag` are also accepted.

- **Troubleshooting:** when a connection fails and a missing entry is suspected, the manual's test is to disable sniffing or to enable `routeOnly` (1.7.6).
- **Default:** the manual states none. In Xray's code (as of 2026/12/13) an absent list is an empty list.

##### 1.7.5 `ipsExcluded`

> `ipsExcluded`: not written (default `[]`, no destination is excluded by IP address)

A list of IP addresses for which sniffing does not reset the destination. It is the counterpart of `domainsExcluded` (1.7.4): that list is compared with the name that sniffing read, this one with the destination IP address from the VLESS header. On a match, the destination is not reset.

```text
sniffing tries to read a name from the data
  |
  then one decision: reset the destination, or not?
     the destination IP address is on ipsExcluded   -> no reset
     the name that was read is on domainsExcluded   -> no reset
     neither                                        -> the destination becomes the name
```

The list does not prevent sniffing from reading. According to a test report on Xray-core's GitHub ([discussion 6654](https://github.com/XTLS/Xray-core/discussions/6654), Xray v26.7.28), both lists are checked after sniffing has run. An excluded IP address is therefore expected to skip only the reset, not the reading or the wait for the client's first data (1.7.3).

**Choice and Rationale**
`ipsExcluded`: not written

The default, an empty list, applies: no destination is excluded by IP address. Jerry has no destination that must be excluded by address. The cases it knows of are names, and they are on the list in 1.7.4.

*Note:*
> The manual does not state a default for this field and gives no example. In Xray's code (as of 2026/12/13) an absent list is an empty list.

#V2_Note:
> A possible feature: let the user declare IP addresses for this list, for example through an option, or through a file that Jerry reads when it builds the config, like the ECH cover name list (1.7.4). Connections to these addresses would keep the destination that the client sent. This is an idea only, and it is not decided whether it is a good one.

*FYI:*

- **Format:** according to the manual, the same as the IP rules in routing: a single address, a range in CIDR notation such as `10.0.0.0/8`, or a list from the geodata file such as `geoip:ir`.

##### 1.7.6 `routeOnly`

> `routeOnly`: not written (default `false`, the sniffed name replaces the destination)

Determines what the name that sniffing read is used for:

| Value   | Routing            | Destination                                                                 |
| ------- | ------------------ | --------------------------------------------------------------------------- |
| `false` | Receives the name. | Reset to the name. Freedom then resolves it through the `dns` module (1.7). |
| `true`  | Receives the name. | Unchanged: it remains the IP address that the client sent.                  |

**Choice and Rationale**
`routeOnly`: not written

The default, `false`, applies: the sniffed name replaces the destination.

Jerry's design has the server perform the DNS lookup itself (1.7). That requires the destination to become the name, so that the Freedom outbound resolves it through the `dns` module. With `true`, Freedom would connect to the IP address that the client sent, and the lookup made on the client's device would stand.

**⚠️⚠️⚠️❗WARNING❗ ⚠️⚠️⚠️:**
> **Resetting the destination from an IP address to a name can break some connections.**

Because the destination is replaced by the name, the server connects to the address that its own lookup returns, and that address can differ from the one the client's device had. The manual names Tor Browser as a case in which resetting the destination causes connection failures, and it lists iOS push notifications, Mijia smart home devices and voice chat in certain games as issues that excluding names may solve (1.7.4).

Jerry keeps the reset: for a privacy focused config that operates under censorship, the server-side lookup is judged to be worth these cases.

If a service fails only when it goes through a server that runs Jerry's config, test it. Add `"routeOnly": true` to the `sniffing` object in the server's config and restart Xray. If the problem disappears, the reset was the cause: add the name to `domainsExcluded` (1.7.4) and remove the `routeOnly` line again. The manual's other test is to disable sniffing (`enabled`, 1.7.1). See [SniffingObject](https://xtls.github.io/en/config/inbound.html#sniffingobject) in the manual.

*FYI:*

**What `true` is meant for:**
A node that routes by name but leaves the destination as it is:

1. Sniffing reads the name, as before.
2. Routing uses the name to choose an outbound.
3. The connection is still made to the IP address that the client sent.

According to the manual's tip, this suits a setup in which the client's DNS answers are known to be correct. `routeOnly`, `destOverride` and routing's `domainStrategy` set to `AsIs` together then give routing by name and by IP address without any DNS resolution on the node.

### `outbounds`

Manual: [Outbound](https://xtls.github.io/en/config/outbound.html)

An outbound is the end of a link where a node opens connections. As with inbounds, the same word means a different link on each side:

| Node   | This outbound opens connections to | Protocol               | Who writes it                             |
| ------ | ---------------------------------- | ---------------------- | ----------------------------------------- |
| Client | the server                         | `vless`                | the client application, from Jerry's link |
| Server | the open internet                  | `freedom`, `blackhole` | Jerry, in the server's config             |

This section covers the server's outbounds. The client's outbound is the other end of the server's inbound (see 1), and its settings travel in the link.

**💀💀💀💀 ❗WARNING❗ 💀💀💀💀:**
> `outbounds` is an array, **where the order matters**

The first outbound is the default, used whenever no applicable routing rule is found. Jerry's starter config has two:

- **Freedom (2.1):** first in the list, so it is the default. It connects directly to the destination.
- **Blackhole (2.2):** it drops what is sent to it. A connection only gets there when a routing rule names it.

Each item in the `outbounds` array is one OutboundObject with six fields. The two outbounds do not write the same ones:

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
2.    "outbounds": [
2.1     {          // Freedom. First in the list, so it is the default outbound.
2.1.1     "sendThrough": "0.0.0.0",
2.1.2     "protocol": "freedom",
2.1.3     "settings": {},
2.1.4     "tag": "box-to-internet",
2.1.5     "streamSettings": {}
// 2.1.6  targetStrategy: not written, it does not apply to Freedom
        },
2.2     {          // Blackhole. Reached only through a routing rule.
2.2.1     "protocol": "blackhole",
2.2.2     "settings": {},
2.2.3     "tag": "box-to-nowhere"
// sendThrough, streamSettings, targetStrategy: not written
        }
      ]
}
```

#### 2.1 Freedom

Manual: [Freedom](https://xtls.github.io/en/config/outbounds/freedom.html)

The outbound that connects directly to the destination. It opens a TCP or UDP connection to the address it is given and relays data in both directions. On Jerry's server it is the way out to the open internet. It is first in the list, so every connection that no routing rule sends elsewhere leaves through it.

Frames 2.1.1 to 2.1.6 follow the six fields of the OutboundObject, in the order of the skeleton above.

##### 2.1.1 `sendThrough`

> `sendThrough`: not written (default `"0.0.0.0"`, the kernel chooses the source address)

The IP address from which the outbound sends: the source address of the connections it opens. It is the counterpart of `listen` (1.1): `listen` is the address on which the server accepts connections, and `sendThrough` is the address from which it opens them. According to the manual, the field has an effect only on a host that holds more than one IP address.

**Choice and Rationale**
`sendThrough`: not written

The default, `"0.0.0.0"`, applies: the kernel selects the source address for each connection. A fresh server normally holds one public address, so there is nothing to choose.

#V2_Note
> Maybe can add a command that, runs something , if multiple IP's present on the server , sends a warning / asks for send throug IP.

*FYI:*

| Value                           | Meaning                                                                     |
| ------------------------------- | --------------------------------------------------------------------------- |
| `0.0.0.0`                       | The default. The kernel selects the source address.                         |
| an IP address                   | Every connection of this outbound leaves from that address.                 |
| an IPv6 block, such as a `/120` | Each outgoing connection uses a random address from the block.              |
| `origin`                        | The connection leaves from the server address that the client connected to. |
| `srcip`                         | The connection uses the source address of the incoming connection.          |

- **`origin`:** on a server with several addresses, a client's traffic leaves from the same address on which it arrived. According to the manual, **this does not work for UDP** (see the story below).

- **IPv6 block:** the network, the routing table and the kernel parameters must be configured so that Xray can bind to any address in the block. The manual also warns against large blocks on networks that use NDP, because the router's neighbor cache can fill up.

- **An address, not an interface:** one network interface can hold several IP addresses, and this field selects an address. Binding to a named interface is a separate setting, `interface` in `sockopt` (see the table in 1.5.6).

- **Reading CIDR (Classless Inter-Domain Routing) notation:** a block is written as its first address, a slash, and the number of leading bits that are fixed. `11.4.5.0/24` fixes the first 24 bits (`11.4.5`) and leaves the last 8 free, which gives 256 addresses. A smaller number after the slash means a larger block.

**Story Time: Why `origin` fails on UDP:**

`origin` needs one piece of information: the server address at which the client's traffic arrived. Whether Xray has it depends on the protocol of the inbound.

With a TCP inbound, the kernel keeps it:

1. The inbound holds one listening socket.
2. For each client that connects, the kernel creates a new connected socket. The listening socket is unaffected and keeps waiting (`accept(2)`).
3. The new socket is fully specified: it holds the local and the remote address of that one connection (`tcp(7)`).
4. Xray reads the local address from the socket and stores it with the connection. `origin` uses the stored address as the source address of the outbound connection.

With a UDP inbound, nothing keeps it:

1. UDP is connectionless (`udp(7)`). The inbound holds one socket, and the packets of all clients arrive on it. No socket is created per client.
2. With each packet, the kernel delivers the sender's address (`recv(2)`). It does not deliver the server address to which the packet was sent, unless the program requests it with a socket option (`IP_PKTINFO`, `ip(7)`).
3. Xray stores the address on which the inbound listens in its place. A comment in its code states: "Due to some limitations, in UDP connections, localIP is always equal to listen interface IP".
4. On an inbound that listens on `0.0.0.0`, the stored address is therefore `0.0.0.0`, and `origin` has the same effect as the default: the kernel selects the source address.

An inbound that listens on one specific address does not have this problem, because the listening address is the answer.

Sources: the Linux manual pages named above, and Xray-core's `app/proxyman/inbound/worker.go` and `app/proxyman/outbound/handler.go` (as of 2026/12/13).

##### 2.1.2 `protocol`

> `protocol`: `freedom`

The protocol of this outbound. It determines what the outbound does with a connection that is sent to it. An outbound has exactly one protocol, and the protocol determines the form of `settings` (2.1.3).

The protocols fall into three main groups:

1. **Relay:** the connection is relayed through another proxy node, in a proxy protocol such as `vless`. Data flows in both directions. A proxy protocol has two ends: an outbound that sends data in it, and a matching inbound that accepts it. In Jerry's chain these are the client's outbound and the server's inbound (1.3).
2. **Connect:** the connection is made directly to the destination (`freedom`).
3. **Drop:** the connection is discarded (`blackhole`).

**Choice and Rationale**
`protocol`: `freedom`

Freedom connects directly to the destination. On the server this is the last link of the chain: the traffic has already passed through the tunnel, and the server only has to forward it to the open internet.

The client's outbound uses `vless` instead, because it is the other end of the server's inbound (1.3).

*FYI:*

The manual lists thirteen outbound protocols. I grouped them by what the outbound does with a connection below:

| What the outbound does with a connection         | Protocols                                                                                     |
| ------------------------------------------------ | --------------------------------------------------------------------------------------------- |
| Relays it through another proxy node             | `vless`, `vmess`, `trojan`, `shadowsocks`, `socks`, `http`, `wireguard`, `hysteria`, `masque` |
| Connects directly to the destination             | `freedom`                                                                                     |
| Drops it                                         | `blackhole`                                                                                   |
| Handles DNS queries that routing sends to it     | `dns`                                                                                         |
| Sends it back into routing, without leaving Xray | `loopback`                                                                                    |

- **Note:** the `dns` outbound is not the `dns` module (3). The module resolves names for Xray itself. The outbound is a destination to which routing can send a client's DNS traffic. Jerry does not use it.

##### 2.1.3 `settings`

Manual: [Freedom](https://xtls.github.io/en/config/outbounds/freedom.html)

`settings` holds the options of the protocol chosen in 2.1.2. This section covers the `freedom` shape. Blackhole's settings can be found in 2.2.2.





---
**Staged for the next Xray release.** Jerry V1 follows the current version, which comes after this block. When the release ships: delete the current version, from the second "With `freedom` as the protocol" down to the end of its skeleton, then delete this line and the three `---` lines.

With `freedom` as the protocol, `settings` has three fields:

| Field       | What it configures                                                                                 | Jerry sets       |
| ----------- | -------------------------------------------------------------------------------------------------- | ---------------- |
| `redirect`  | Sends every connection of this outbound to one fixed address, in place of its own destination.     | not written      |
| `userLevel` | Which `policy` level the connections of this outbound fall under.                                  | not written      |
| `firewall`  | A last list of allow and block rules, checked on the destination IP address when Freedom connects. | see 2.1.3.3      |

How Freedom turns a name into an IP address is not set here. That is set in `streamSettings` (2.1.5).

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
2.1.3       "settings": {
// 2.1.3.1    redirect: not written, there is no neutral value to write,
// 2.1.3.2    userLevel: not written, the default 0 applies,
2.1.3.3       "firewall": [ "<THE IRAN GUARD: see 2.1.3.3>" ]
            }
}
```

---




With `freedom` as the protocol, `settings` has four fields:

| Field           | What it configures                                                                                 | Jerry sets       |
| --------------- | -------------------------------------------------------------------------------------------------- | ---------------- |
| `redirect`      | Sends every connection of this outbound to one fixed address, in place of its own destination.     | not written      |
| `userLevel`     | Which `policy` level the connections of this outbound fall under.                                  | not written      |
| `proxyProtocol` | Whether Freedom writes a PROXY protocol line to the destination.                                   | not written      |
| `finalRules`    | A last list of allow and block rules, checked on the destination IP address when Freedom connects. | see 2.1.3.4      |

How Freedom turns a name into an IP address is not set here. That is set in `streamSettings` (2.1.5).

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
2.1.3       "settings": {
// 2.1.3.1    redirect: not written, there is no neutral value to write,
// 2.1.3.2    userLevel: not written, the default 0 applies,
// 2.1.3.3    proxyProtocol: not written, the default 0 applies,
2.1.3.4       "finalRules": [ "<THE IRAN GUARD: see 2.1.3.4>" ]
            }
  // After the next Xray release (see the V2 note in 2.1.3.4):
  //   proxyProtocol leaves "settings" and moves into streamSettings.finalmask,
  //   and "finalRules" is renamed "firewall" and becomes 2.1.3.3.
}
```

---

###### 2.1.3.1 `redirect`

> `redirect`: not written (default: no redirect)

A fixed address that replaces the destination of every connection through this outbound. Without the field, Freedom connects to the destination that each connection carries. With it, Freedom connects to the address given here.

```text
without redirect
  connection wants youtube.com:443   ->  Freedom connects to youtube.com:443
  connection wants github.com:443    ->  Freedom connects to github.com:443

with "redirect": "127.0.0.1:80"
  connection wants youtube.com:443   ->  Freedom connects to 127.0.0.1:80
  connection wants github.com:443    ->  Freedom connects to 127.0.0.1:80
```

**Choice and Rationale**
`redirect`: not written

Jerry's Freedom is the way out to the open internet, so each connection must reach its own destination. With `redirect`, every connection would end at the same address.

*FYI:*

- **What it is for:** forwarding connections to a service of your own, such as a web server on the same machine. The manual mentions it together with `proxyProtocol` (2.1.3.3), for forwarding to Nginx or another backend service.
- **Format:** an address and a port, such as `"127.0.0.1:80"`. `":1234"` keeps the original address and changes only the port. `"xray.com:0"` keeps the original port and changes only the address.
- **Not the reset made by sniffing:** sniffing (1.7) replaces the destination of one connection with the name which that connection itself carried. `redirect` replaces the destination of all connections with one value from the config.

###### 2.1.3.2 `userLevel`

> `userLevel`: not written (default `0`)

The policy level of the connections this outbound opens. Xray's `policy` module (see 9) holds one set of rules per level, such as timeouts, and this number selects the set that applies to this outbound's connections. It is the outbound's counterpart of a user's `level` (1.4.1).

**Choice and Rationale**
`userLevel`: not written

The default applies: level `0`. Jerry leaves the `policy` module out, so no level has rules of its own and every connection gets Xray's default limits. The number therefore has no effect in Jerry's config. `0` is also the level of Jerry's one user (1.4.1).

*FYI:*

- **It does not sort traffic:** two outbounds can share a level. Routing decides which outbound a connection takes, not this number.
- **When it would matter:** if a `policy` module is present, this number decides which of its levels applies to Freedom's connections.

###### 2.1.3.3 `proxyProtocol`

> `proxyProtocol`: not written (default `0`, no header is sent)

Whether Freedom writes a PROXY protocol header at the start of every connection it opens. The header gives the receiving service the client's original address. It is used together with `redirect` (2.1.3.1), to forward connections to a backend that expects the header, such as Nginx.

**Choice and Rationale**
`proxyProtocol`: not written

The default applies: no header. Freedom's destinations are servers on the public internet, which do not expect the header. According to the manual, a destination that does not support the PROXY protocol drops the connection.

*Note:*
> This field leaves Freedom with the next Xray release. Its function moves to the `proxy-protocol` mask in `finalmask` (see the Note in 1.5.5). When that release is out, delete this frame. `finalRules` then becomes 2.1.3.3 (see the staged block in 2.1.3).

###### 2.1.3.4 `finalRules`

> `finalRules`: one rule. It blocks every destination on the Iran list (`geoip:ir`).

A list of allow and block rules that Freedom checks itself, on the destination IP address, at the moment it connects. It is the last checkpoint before traffic leaves the server. It looks like routing, but it answers a different question:

```text
routing      "Which outbound takes this connection?"              ->  a tag
finalRules   "I am about to connect to this IP address. May I?"   ->  allow, or block
```

The list is read from the top, and the first rule that fits gives the verdict:

```text
a rule fits     ->  that rule's action           (allow / block)
no rule fits    ->  Freedom's built-in default   (see FYI)
```

**Choice and Rationale**
`finalRules`: one rule

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
2.1.3.4       "finalRules": [
                {
                  "action": "block",
               // network: not written, the default (TCP and UDP) applies,
               // port: not written, the default (all ports) applies,
                  "ip": ["geoip:ir"]
               // delay: not written, the default (a random 30 to 90 seconds) applies,
               // logLevel: not written, the default info applies
                }
              ]
}
```

| Field      | Jerry sets     | What it is                                                                                                   |
| ---------- | -------------- | ------------------------------------------------------------------------------------------------------------ |
| `action`   | `"block"`      | What happens when the rule fits: `allow` or `block`.                                                         |
| `network`  | not written    | Which network the rule covers: `tcp`, `udp` or both. The default is both.                                    |
| `port`     | not written    | Which destination ports the rule covers. The default is all of them.                                         |
| `ip`       | `["geoip:ir"]` | Which destination IP addresses the rule covers, in the same format as in routing.                            |
| `delay`    | not written    | How many seconds a blocked connection is held before it is closed. The default is a random 30 to 90 seconds. |
| `logLevel` | not written    | The log level at which a block is recorded. The default is `info`.                                           |

All conditions of a rule have to fit. A condition that is left out places no restriction.

- **Why a second guard, when routing already has one:** routing sends Iranian destinations to Blackhole (see 4). For TCP that is enough: one connection has one destination, and routing checks it. UDP is different. One UDP flow can send packets to many destinations, and routing is expected to judge the flow **once**, when it starts, on its first destination. A later packet to another address is not looked at again. According to the manual, `finalRules` is matched for every UDP packet, on sending and on receiving. Example: a call that starts at a server abroad and then sends packets straight to a peer inside Iran.
- **It is not an idle entry:** Vision only blocks UDP to port 443 on the client (see 1.4.2). All other UDP traffic reaches Freedom.
- **It also closes a smaller gap:** routing checks the IP address from its own lookup, and Freedom connects with the answer to a second lookup (see 3). Here the check is made on the addresses Freedom is about to connect to, and again on the one it has connected to. The two lookups normally agree, because the answer is cached.

*Note:*
> This frame describes Xray v26.11.9, the release Jerry V1 is built for. The online manual already describes the next release, in which this field is called `firewall`.

#V2_Note:
> Migrate this frame after the next Xray release, where `finalRules` is renamed `firewall`. The old name keeps working at first and prints a deprecation warning. What to change: the key (`FINAL_RULES` to `FIREWALL` in the key chain), the name in this frame, and the frame's number, which becomes 2.1.3.3 once `proxyProtocol` is gone (see the staged block in 2.1.3). The name also appears in 2.2.2 and in `routing` (the intro, 4.1 and 4.2). The rule itself, `action` and `ip`, stays the same.

*FYI:*

- **How the check runs:** when the destination is a name, Freedom resolves it first (see 2.1.5) and checks every address it got back. One blocked address blocks the whole request. After connecting, it checks the actual remote address again.
- **What a block looks like:** the connection is not closed at once. It is held in a dead state for the `delay` time and then closed. The Blackhole outbound (2.2) closes right away instead.
- **The built-in default:** when no rule fits, Freedom applies a rule of its own. For connections that came in through a proxy inbound such as VLESS, private and reserved IP addresses are blocked and the rest is allowed. It is not a setting: it applies with or without `finalRules`. An `allow` rule is how to open an exception.
- **Blacklist or whitelist:** only block rules make a blacklist, which is Jerry's shape. Allow rules followed by one block rule with no conditions make a whitelist.
- **When it does not run:** if this outbound has `sockopt.dialerProxy` set, Freedom is no longer the last step, and according to the manual neither `finalRules` nor the built-in default is applied. Jerry does not set it.

##### 2.1.4 `tag`

> `tag`: not written (default: no tag)

The identifier of this outbound. According to the manual, it is "used to locate this connection in other configurations": a routing rule names an outbound by its tag. The field is optional.

**Choice and Rationale**
`tag`: not written

Nothing in Jerry's config refers to Freedom by name. Freedom is the first outbound in the list, so it receives every connection that no routing rule sends elsewhere. An outbound is reached by its tag only when a rule names it, and Jerry's rules name Blackhole alone (2.2.3).

*FYI:*

- **Uniqueness:** a tag that is not empty must be unique among all tags, inbound and outbound.
- **The outbound that does get pointed at:** Blackhole. Jerry's routing rule names it with `outboundTag` (see 2.2.3 and 4).
- **In the access log:** when the access log is on, Xray adds the outbound's tag to each line. With no tag here, a connection that leaves through Freedom shows no outbound name, and a refused connection shows Blackhole's tag.

##### 2.1.5 `streamSettings`

Manual: [Transport](https://xtls.github.io/en/config/transport.html)

The transport configuration of this outbound. It is the same object as on the inbound (1.5), but on Freedom most of it has no use. On the inbound, the other end is Jerry's client, and the two ends have to agree on a method and a security layer. On Freedom, the other end is an ordinary destination on the open internet, and nothing is agreed with it. According to the manual, only `sockopt` is available for a direct outbound such as Freedom.

*Note:*
> `finalmask` is an exception to that sentence. Some of its masks need no agreement with the other end, `fragment` for example, so they also work on Freedom. Xray v26.11.9 itself directs users of Freedom's deprecated `fragment` setting to `streamSettings.finalmask.tcp`. Jerry writes no mask here.

| Part of `streamSettings`    | On the inbound (1.5)   | On Freedom                      |
| --------------------------- | ---------------------- | ------------------------------- |
| `method` and its settings   | `raw`                  | not available                   |
| `security` and its settings | `reality`              | not available                   |
| `finalmask`                 | `{}`                   | not written (no mask)           |
| `sockopt`                   | `tcpcongestion`: `bbr` | `domainStrategy`: `ForceIPv4v6` |

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
2.1.5       "streamSettings": {
           // method:                        not written, does not apply to Freedom,
           // security:                      not written, does not apply to Freedom,
           // finalmask:                     not written, the default {} applies,
2.1.5.1       "sockopt": { 
                "domainStrategy": "ForceIPv4v6"
              }
            }
}
```

###### 2.1.5.1 `sockopt`

> `sockopt`: `{ "domainStrategy": "ForceIPv4v6" }`. Names are resolved by Xray's `dns` module, IPv4 first. If the module returns no result, the connection is not established, and there is no fallback to the operating system's resolver.

Xray's interface to socket options, plus a few connection settings of its own (see 1.5.6 for the full picture). On Freedom, one of those settings carries part of Jerry's design: `domainStrategy`.

#V2_Note:
> In V1 the strategy is fixed to `Force`, and nothing verifies that the DNS input the user gave is valid. V2 could make the strategy a user option: `AsIs` (the `dns` module is not used), `Use` (the `dns` module is preferred, with the operating system's resolver as fallback), or `Force` (the `dns` module only, which requires validated DNS input). `Use` is a candidate for the default.

A destination reaches Freedom as an IP address or as a name. For a name, Freedom needs an IP address to connect to. `domainStrategy` decides who does the lookup, which address family is asked for, and what happens when the lookup fails. The value has two parts, a first word and an ending.

| Destination at Freedom                                                                         | `domainStrategy`  |
| ---------------------------------------------------------------------------------------------- | ----------------- |
| An IP address: no name was sniffed, or the sniffed name is on the exclusion list (see 1.7.4).  | Does not act.     |
| A name.                                                                                        | Does the lookup.  |

**Choice and Rationale**
`sockopt`: `{ "domainStrategy": "ForceIPv4v6" }`

One field is written, `domainStrategy`, with the value `ForceIPv4v6`. The other fields are not written, so each keeps its default.

- **Why `Force`:** Jerry's design is that the server resolves names itself, through the resolver the user chose (see 3). With `Force`, a name is resolved by the `dns` module or the connection is not made. With `Use`, a failed lookup would fall back to the operating system's resolver, which is whatever the hosting provider set up, and nothing would show that it happened.
- **The price:** while the `dns` module cannot get an answer, every connection whose destination is a name fails. Jerry accepts that risk. It lists two entries for one NextDNS profile and no other service (see 3.3), so that as long as the VPN is connected, every lookup goes through the resolver the user chose.
- **Why `IPv4v6`:** IPv4 first, and IPv6 only for a name that has no IPv4 address. A server may have no working IPv6, and with `IP` the randomly picked answer could be an address the server cannot reach. Refusing IPv6 altogether would break names that only have IPv6 addresses, for almost no gain.
- **Why not `AsIs`:** it is the default, and it hands the name to the operating system's resolver. That resolver is not the one the user chose.

*FYI:*

| First word | Who does the lookup            | If the lookup fails                                                   |
| ---------- | ------------------------------ | --------------------------------------------------------------------- |
| `AsIs`     | The server's operating system. | Nothing further is tried.                                             |
| `Use...`   | Xray's `dns` module.           | It falls back to `AsIs`, so the operating system's resolver is asked. |
| `Force...` | Xray's `dns` module.           | The connection is not made.                                           |

| Ending   | Which addresses are asked for                                           |
| -------- | ----------------------------------------------------------------------- |
| `IP`     | Both address families. One of the answers is picked at random.          |
| `IPv4`   | IPv4 only.                                                              |
| `IPv6`   | IPv6 only.                                                              |
| `IPv4v6` | IPv4 first. IPv6 only when the IPv4 lookup returns an error or nothing. |
| `IPv6v4` | IPv6 first. IPv4 only when the IPv6 lookup returns an error or nothing. |

- **No second try on the other family:** with `IPv4v6`, the switch to IPv6 happens at the lookup only. If an IPv4 address is found and the connection to it fails, IPv6 is not tried.

- **Scope of `Force`:** name resolution has two fallback stages. The first is the `dns` module's own failover: by default it queries its configured servers sequentially and moves to the next server only when the current one fails (see 3). The second is the fallback to the operating system's resolver, which applies when the `dns` module returns no result. `Force` disables only the second stage. Failover between the configured servers is unaffected.

- **Distinct from `routing.domainStrategy`:** the two fields have the same name and different functions. `routing.domainStrategy` (see 4.1) determines whether routing resolves a domain name in order to evaluate its IP-based rules. `sockopt.domainStrategy` determines how Freedom resolves the destination name to the address it connects to.

- **Interaction with `dns.queryStrategy`:** the `dns` module has its own setting for the address families it resolves. According to the manual, the two settings are combined as an intersection: an address family is resolved only if both settings allow it. The manual's example: with `"queryStrategy": "UseIPv4"` in the `dns` module, `UseIP` in this field behaves like `UseIPv4`. Jerry leaves `queryStrategy` at its default (see 3), so it places no restriction on this field.

- **Remaining `sockopt` fields:** the full list is in the table in 1.5.6. Jerry writes none of them on Freedom.

##### 2.1.6 `targetStrategy`

> `targetStrategy`: not written (it does not apply to Freedom)

A setting for outbounds that forward (relay) traffic to another proxy node. Such an outbound deals with two names: the address of the next node, which it connects to, and the destination inside the proxied request, which it forwards. `targetStrategy` determines whether that destination is resolved to an IP address on this node first, or forwarded as a name.

**Choice and Rationale**
`targetStrategy`: not written

According to the manual, the field applies to outbounds other than Freedom. Freedom deals with one name only, the destination it connects to, and that name is resolved according to `sockopt.domainStrategy` (2.1.5.1).

*FYI:*

- **Default:** `AsIs`, which forwards the name unchanged.
- **Values:** the same set as `sockopt.domainStrategy`: `AsIs`, the `Use...` family and the `Force...` family.
- **Three settings that deal with a name:**

| Setting                  | Where it lives                 | Which name it is about                                                               |
| ------------------------ | ------------------------------ | ------------------------------------------------------------------------------------ |
| `domainStrategy`         | `routing` (see 4)              | The destination, resolved only so that routing's IP-based rules can be evaluated.    |
| `sockopt.domainStrategy` | an outbound's `streamSettings` | The address the outbound connects to. On Freedom, that is the destination itself.    |
| `targetStrategy`         | a proxy outbound               | The destination inside the proxied request, before it is forwarded to the next node. |

#### 2.2 Blackhole

Manual: [Blackhole](https://xtls.github.io/en/config/outbounds/blackhole.html)

The outbound that drops what is sent to it. It opens no connection. A connection that reaches it is closed, and its data is discarded. On Jerry's server it is where routing sends the connections the server refuses: the ones to Iranian IP addresses (see 4).

It is second in the list, and it has to stay out of the first place. The first outbound is the default, so with Blackhole there, every connection that no rule matched would be dropped.

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
2.2     {
2.2.1     "protocol": "blackhole",
2.2.2     "settings": {
            "response": { "type": "none" }
          },
2.2.3     "tag": "box-to-nowhere"
        }
}
```

Fields Jerry does not write on this outbound: `sendThrough`, `streamSettings`, `targetStrategy`. Blackhole opens no connection, so they have nothing to act on.

##### 2.2.1 `protocol`

> `protocol`: `blackhole`.

The protocol of outbound (see 2.1.2). `blackhole` drops the traffic.

**Jerry sets:** `blackhole`. A routing rule cannot refuse a connection. It can only choose an outbound. Refusing therefore means sending the connection to an outbound that drops it.

##### 2.2.2 `settings`

> `settings`: `{ "response": { "type": "none" } }`, the default. The connection is closed without an answer.

Blackhole's `settings` has one field, `response`: what Blackhole sends back before it closes the connection.

| `type` | What Blackhole does                                                |
| ------ | ------------------------------------------------------------------ |
| `none` | Closes the connection directly. The default.                       |
| `http` | Sends back a simple HTTP 403 response, then closes the connection. |

**Jerry sets:** `none`.

- **Why:** most of the refused traffic is TLS, not plain HTTP, and a client in the middle of a TLS handshake cannot read an HTTP answer. Closing the connection is the answer every client understands.
- **Same as leaving it out:** `none` is the default. Jerry writes it out so that the field is visible in the config.

*FYI:*

- **Compared with `finalRules`:** Blackhole closes at once. A block in `finalRules` holds the connection for a while first (see 2.1.3.4).

##### 2.2.3 `tag`

> `tag`: `"box-to-nowhere"`. A working name. The exact string is fixed at build time.

A name for this outbound (see 1.6 and 2.1.4).

**Jerry sets:** `"box-to-nowhere"`.

- **Who points at it:** Jerry's routing rule. Its `outboundTag` names this tag, and that is how connections to Iranian IP addresses end up here (see 4).
- **This is the one tag that carries weight:** the inbound's tag and Freedom's tag are not referenced by anything. This one is. The string here and the string in the rule have to be identical.

TODO (build time): write this tag and the rule's `outboundTag` from one value in Jerry's code, so that the two cannot drift apart.

### `dns`

Manual: [DNS](https://xtls.github.io/en/config/dns.html)

The `dns` module is Xray's own resolver: it turns a name into IP addresses for the parts of Xray that ask it. It does nothing by itself. Another part of the config has to call it, and in Jerry's starter config two parts do:

| Who asks  | When                                                      | What for                                    | Where that is set                      |
| --------- | --------------------------------------------------------- | ------------------------------------------- | -------------------------------------- |
| `routing` | A rule needs an IP address and the destination is a name. | To check the address against the Iran list. | `routing.domainStrategy` (see 4)       |
| Freedom   | Before it connects to a destination that is a name.       | To get the address it connects to.          | `sockopt.domainStrategy` (see 2.1.5.1) |

The manual names a third use: answering DNS traffic that was captured from clients, in TUN or transparent proxy setups. Jerry does not use it. In Jerry's config the module only answers Xray's own questions.

How one lookup runs:

```text
a name arrives, from routing or from Freedom
  |
  hosts     is there a fixed answer for this name?   yes -> that answer is returned
  |
  servers   the first server in the list is asked
            no usable answer -> the next server is asked, and so on (on Jerry's starter config, it faceplants if neither entry responds)
```

Answers are cached by default, so a name that was just looked up is not asked again. Jerry lists two entries for one NextDNS profile, so the fallback stays inside that profile (see 3.3).

The DnsObject has thirteen fields:

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
3.      "dns": {
// 3.1    hosts: not written
3.2       "script": "",
3.3       "servers": [ "<TWO ENTRIES, ONE PROFILE: see 3.3>" ]
// 3.4 to 3.13: not written, the defaults apply
        }
}
```

#### 3.1 `hosts`

> `hosts`: not written.

A table of fixed answers, written in the config: a name on the left, one or more addresses on the right. The module checks it before it asks any server. A name that is in the table is answered from it, and no query is sent.

```jsonc
"hosts": {
  "example.com": "203.0.113.5"
}
```

**Jerry sets:** nothing. The field is left out. Jerry has no name that needs a fixed answer, so every lookup goes to the resolver (see 3.3).

*FYI:*

- **What it is for:** pinning a name to an address, the way the hosts file of an operating system does.
- **Format:** the name can use the same forms as the domain rules in routing (`domain:`, `full:`, and so on). One difference: a name with no prefix is matched exactly here, as if it had `full:` in front.
- **The right side can be a name too:** the module then looks that name up in turn.
- **The resolver's own name:** for DNS servers that are given by name, the manual recommends a `hosts` entry, to avoid a lookup loop. Jerry's resolver entry does not need one (see 3.3).

#### 3.2 `script`

> `script`: `""`, the default. No script is used.

The path to a script file written in the Lua. When it is set, the script takes over the server stage of a lookup: which server is asked, in what order, and what is done with the answers. The built-in flow described in the intro then does not run.

**Jerry sets:** `""`. Jerry uses the built-in flow. With one resolver and no special cases, there is nothing for a script to decide.

- **Same as leaving it out:** an empty string is the default. Jerry writes it out so that the field is visible in the config.

*FYI:*

- **Not routing's `script`:** `routing` has a field of the same name for its own logic (see 4). The two are separate.

#### 3.3 `servers`

> `servers`: two entries, both for the user's NextDNS profile. Read off the user input. DNS over HTTPS first, DNS over QUIC second.

The list of resolvers the module may ask. They are asked in order: the first one gets the question, and the next one is asked only when the one before gave no usable answer.

**Jerry sets:**

```jsonc
"servers": [
  "https+local://dns.nextdns.io/<ID>",
  "quic+local://<ID>.dns.nextdns.io"
]
```

`<ID>` is the user's NextDNS profile ID. It's mandator (I'm already scope creeped out the wazoo, just put the `ID` in the bag little bro)

**DNS quick guide!** (Most useful with NextDNS.)

The DNS message, a question and its answer, is the same in every row. What changes is what it is wrapped in.

| Type           | Short name | Layers on the wire             | Transport and port | Encrypted |
| -------------- | ---------- | ------------------------------ | ------------------ | --------- |
| Plain DNS      | Do53       | UDP + DNS message              | UDP 53             | no        |
| DNS over TLS   | DoT        | TCP + TLS + DNS message        | TCP 853            | yes       |
| DNS over HTTPS | DoH        | TCP + TLS + HTTP + DNS message | TCP 443            | yes       |
| DNS over QUIC  | DoQ        | UDP + QUIC + DNS message       | UDP 853            | yes       |

With NextDNS, every kind can use a profile. What differs is how NextDNS learns which profile a question belongs to.

| Type            | Line in the NextDNS dashboard | How NextDNS knows the profile                                                  | Entry in Xray's `servers`             | Jerry        |
| --------------- | ----------------------------- | ------------------------------------------------------------------------------ | ------------------------------------- | ------------ |
| Plain DNS, IPv4 | DNS Servers, under Linked IP  | By the address the question comes from, which has to be linked to the profile. | `"<server address>"`                  | not used     |
| Plain DNS, IPv6 | IPv6                          | The profile ID is part of the server's address.                                | `"<server address>"`                  | not used     |
| DoT             | DNS-over-TLS/QUIC             | The profile ID is in the name.                                                 | no form listed in the manual          | -            |
| DoH             | DNS-over-HTTPS                | The profile ID is in the URL.                                                  | `"https+local://dns.nextdns.io/<ID>"` | first entry  |
| DoQ             | DNS-over-TLS/QUIC             | The profile ID is in the name.                                                 | `"quic+local://<ID>.dns.nextdns.io"`  | second entry |

- **Why two entries for one profile:** the second is a cushion for when the first cannot be reached. Both lead to the same profile, so the same block lists apply whichever one answers.

- **Why not a second service as the cushion:** Good point. You probably should. If you know the DNS sends back an IP for sure (not blocking via answering "no such name" or leaving the query hanging, which would prompt Xray to use the fallback and render privacy focus feature of DNS useless), it'd be better to have a fallback of `https+local://1.1.1.1/dns-query` or `https+local://8.8.8.8/dns-query` so your server does not shit the bed if NextDNS happens to be down. I just CBA to check, this is good enough for me.

- **Why `+local`:** so the query does not go through routing. with this in, the query is sent straight out, which the manual calls generally suitable for a server. In this mode, according to the manual, the resolver's own name is looked up by the operating system, so reaching the resolver does not need the module itself, and no loop can form (see 2.1.5.1).

- **When neither entry answers:** The VPN explodes for anything that has a name. Freedom is set to `Force`, so the connection is not made (see 2.1.5.1).

> TODO (build day): on a fresh server, confirm that the first lookup succeeds, and that a name blocked in the profile stays blocked.

*FYI:*

| Entry starts with                   | How the question travels                | Which way out   |
| ----------------------------------- | --------------------------------------- | --------------- |
| a bare address, such as `"8.8.8.8"` | plain DNS over UDP                      | through routing |
| `tcp://`                            | plain DNS over TCP                      | through routing |
| `tcp+local://`                      | plain DNS over TCP                      | straight out    |
| `https://`                          | DNS over HTTPS (DoH)                    | through routing |
| `https+local://`                    | DNS over HTTPS (DoH)                    | straight out    |
| `quic+local://`                     | DNS over QUIC (DoQ)                     | straight out    |
| `"localhost"`                       | the machine's own DNS settings are used | -               |
| `"fakedns"`                         | the FakeDNS feature is used             | -               |

- **How long before the next entry is asked:** according to the manual, a server gets 4 seconds by default before it counts as failed.
- **Entries that go through routing:** the manual warns that a server given by name can then cause a lookup loop, and suggests a `hosts` entry for it (see 3.1). Jerry's entries are both `+local`.
- **An entry can also be an object** with settings of its own, such as the names it is preferred for. Jerry uses the string form only.

#### 3.4 to 3.13: fields Jerry does not write

Jerry writes none of these ten fields. The defaults apply.

| #    | Field                    | Default    | What it does                                                                                  | Note                            |
| ---- | ------------------------ | ---------- | --------------------------------------------------------------------------------------------- | ------------------------------- |
| 3.4  | `clientIp`               | none       | An address passed along to the resolver, so that it can give answers suited to that location. |                                 |
| 3.5  | `queryStrategy`          | `UseIP`    | Which kinds of address the module asks for. `UseIP` asks for IPv4 and IPv6.                   |                                 |
| 3.6  | `disableCache`           | `false`    | `true` turns the cache of answers off.                                                        |                                 |
| 3.7  | `serveStale`             | `false`    | `true` hands out an expired answer at once and refreshes it in the background.                |                                 |
| 3.8  | `serveExpiredTTL`        | `0`        | How many seconds an expired answer may still be handed out. Only used with `serveStale`.      |                                 |
| 3.9  | `disableFallback`        | `false`    | `true` stops the module from asking fallback servers.                                         | Has to stay `false`, see below. |
| 3.10 | `disableFallbackIfMatch` | `false`    | `true` skips the fallback servers when a server's own `domains` list matched.                 |                                 |
| 3.11 | `enableParallelQuery`    | `false`    | `true` asks the servers all at once. `false` asks them one after another.                     | Keeps the priority order.       |
| 3.12 | `useSystemHosts`         | not stated | `true` adds the server's own hosts file to `hosts` (3.1).                                     |                                 |
| 3.13 | `tag`                    | none       | A label for the module's own queries, so that routing rules can match them.                   | No effect on `+local` entries.  |

**Why `disableFallback` has to stay `false`:** in the manual's flow, a "fallback server" is any server that has no `domains` list of its own. Both of Jerry's entries are plain strings, so both count as fallback servers. With `true`, neither would be asked.

### `routing`

Manual: [Routing](https://xtls.github.io/en/config/routing.html)

The `routing` module decides which outbound each connection leaves through. It holds a list of rules. For every connection the rules are checked from top to bottom, and the first rule that fits decides. A connection that fits no rule goes to the first outbound in the list (see 2).

**Routing only selects the outbound. It does not change the connection's destination.**

Jerry's routing has one job: refusing destinations early, before Freedom is reached. It has two rules for that:

```text
if    the destination IP address is on the Iran list (geoip:ir)           then  Blackhole (2.2)
if    the destination IP address is private or reserved (geoip:private)   then  Blackhole (2.2)
else  no rule fits, so the connection goes to Freedom (2.1), the first outbound
```

Where routing sits on the path of a connection:

```text
inbound    sniffing reads the name and sets it as the destination (1.7)
routing    asks the dns module for the IP address when a rule needs it, then checks its rules
Freedom    looks the name up again, checks finalRules, and connects (2.1)
```

The RoutingObject has four fields:

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
4.      "routing": {
4.1       "domainStrategy": "IPOnDemand",
4.2       "rules": [ "<TWO RULES: see 4.2>" ]
// 4.3    script: not written
// 4.4    balancers: not written
        }
}
```

#### 4.1 `domainStrategy`

> `domainStrategy`: `"IPOnDemand"`. A name is looked up as soon as routing hits a rule object that needs an IP address.

Decides whether and when routing looks a name up. A rule with an `ip` condition cannot be checked against a name. When the destination is a name, routing first has to ask the `dns` module (3) for its IP addresses, and this field says when it does that.

**Jerry sets:** `"IPOnDemand"`.

- **Why:** Jerry's one rule has an `ip` condition (see 4.2), and after sniffing the destination is usually a name (see 1.7). Routing has to resolve that name before it can check the rule.
- **Why not `AsIs`, the default:** routing would do no lookup. The rule could not match a destination that is a name, and the Iran guard in routing would only work for connections that arrive as an IP address.
- **Why not `IPIfNonMatch`:** it tries every rule with the name alone first, and only looks the name up in a second pass. That order is for configs that have rules on names. Jerry has none, so the result would be the same after one pass that cannot match anything.

*FYI:*

| Value          | When routing looks a name up                                                                                                  |
| -------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `AsIs`         | Not at all. A rule with an `ip` condition cannot match a name. The default.                                                   |
| `IPIfNonMatch` | First every rule is tried with the name only. If none fits, a second pass looks the name up at a rule with an `ip` condition. |
| `IPOnDemand`   | As soon as a rule with an `ip` condition is reached.                                                                          |

- **Only for names:** a destination that already is an IP address needs no lookup. Routing checks it directly.
- **Several addresses:** when a name resolves to more than one address, the rule tries all of them. One match is enough for the rule to count as matched.
- **For the check only:** the addresses are used to match the rule and for nothing else. The destination stays the name, and Freedom looks it up again before it connects (see 2.1.5.1).
- **When the lookup fails here:** the rule cannot match on a resolved address. The connection still has to pass Freedom, which makes its own lookup with `Force` and checks `finalRules` (see 2.1.3.4 and 2.1.5.1).
- **Not Freedom's `domainStrategy`:** see the table in 2.1.6.

#### 4.2 `rules`

> `rules`: two rules. Both send a destination to Blackhole: one for the Iran list (`geoip:ir`), one for private and reserved addresses (`geoip:private`).

The list of rules. Each rule is a set of conditions, plus the outbound that takes the connection when they hold. The rules are checked from top to bottom, and the first one that fits decides. Inside one rule, all conditions have to hold together. A connection that fits no rule goes to the first outbound (see 2).

**Jerry sets:**

```jsonc
"rules": [
  {
    "ip": ["geoip:ir"],
    "outboundTag": "box-to-nowhere",
    "ruleTag": "iran-guard"
  },
  {
    "ip": ["geoip:private"],
    "outboundTag": "box-to-nowhere",
    "ruleTag": "private-guard"
  }
]
```

| Field         | What it is                                                                                         |
| ------------- | -------------------------------------------------------------------------------------------------- |
| `ip`          | The condition: the destination IP address is on the named list of the geodata file (see 5).        |
| `outboundTag` | Where a matching connection goes: the tag of Blackhole (see 2.2.3).                                |
| `ruleTag`     | A label for the rule. It has no effect on matching.                                                |

**The Iran rule:**

- **What it does:** the server refuses to open connections to Iranian IP addresses. A connection that matches goes to Blackhole, which closes it at once.
- **First guard of two:** Freedom has the same block in its `finalRules` (see 2.1.3.4). This rule is the early one. The one in Freedom also covers UDP packets later in a flow.

TODO: state the reason for this rule.

**The private rule:**

- **What it does:** a destination that is not a real public address is closed at once. That covers home and office ranges, the machine itself, and `0.0.0.0`.
- **Why it matters with NextDNS:** NextDNS answers a blocked name with `0.0.0.0` (see 3.3). With this rule, such a connection is dropped in routing and ends right away.
- **It is not the real guard:** Freedom already blocks private and reserved addresses by default (see 2.1.3.4), but it holds a blocked connection for a while before closing it. This rule only makes the block immediate.

**For both rules:**

- **How a name gets checked:** a rule with an `ip` condition needs an IP address. When the destination is a name, routing looks it up first (see 4.1).
- **Order:** the two lists do not overlap, so the order of the two rules does not matter.

TODO (build day): confirm that `0.0.0.0` is on the `private` list of the geodata file Jerry uses, and compare how a blocked name behaves with and without the private rule.

*FYI:*

Fields of a rule that Jerry does not write:

| Field         | What it matches or does                                                                                  |
| ------------- | -------------------------------------------------------------------------------------------------------- |
| `domain`      | The destination name. Same forms as in 1.7.4: a plain string, `domain:`, `full:`, `regexp:`, `geosite:`. |
| `port`        | The destination port: one port, a range, or a list.                                                      |
| `sourcePort`  | The port the connection came from.                                                                       |
| `localPort`   | The port of the inbound that received the connection.                                                    |
| `network`     | `tcp`, `udp`, or both.                                                                                   |
| `sourceIP`    | The address the connection came from.                                                                    |
| `localIP`     | The server address that received the connection.                                                         |
| `user`        | The user, by the `email` label (see 1.4.1).                                                              |
| `vlessRoute`  | A number read from two bytes of the VLESS user ID.                                                       |
| `inboundTag`  | The tag of the inbound that received the connection (see 1.6).                                           |
| `protocol`    | The traffic type found by sniffing: `http`, `tls`, `quic`, `bittorrent`.                                 |
| `attrs`       | HTTP header names and values.                                                                            |
| `process`     | The local program that opened the connection. Not for traffic from other machines.                       |
| `balancerTag` | Sends the connection to a load balancer in place of one outbound.                                        |
| `webhook`     | Sends an HTTP request to an address every time the rule matches.                                         |

- **`ruleTag` and the log:** according to the manual, a match is written to the log under this label at the `info` level. Jerry leaves the log at its default level, so nothing is logged.

#### 4.3 and 4.4: fields Jerry does not write

| #   | Field       | Default | What it does                                                                                      |
| --- | ----------- | ------- | ------------------------------------------------------------------------------------------------- |
| 4.3 | `script`    | `""`    | The path to a Lua script that takes over the choice of outbound.                                  |
| 4.4 | `balancers` | none    | A list of load balancers. A rule can point at one, and it then picks one outbound out of several. |

Jerry has two fixed rules and one way out to the internet, so neither field has a job.
