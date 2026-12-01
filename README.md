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

> Checked against Xray `<version>` on `<date>`.

### Basic configuration modules (AKA top-level keys)

Manual: <https://xtls.github.io/en/config/>

An Xray config is a single JSON object with 15 top-level keys, which the manual calls basic configuration modules. The server and the client use the same format with different content.

With the starter config, Jerry writes the server config and produces the matching client link (URI / QR code). The client application builds its own config from that link.

Jerry's starter config uses five of the 15 modules. They are numbered below in the order this section covers them.

```jsonc
{
  // WARNING: The following is NOT valid JSON/JSONC syntax. It is a documentation-only representation intended to number and categorize Xray configuration fields for Jerry's internal reference. Do not use it as an actual configuration file.

// used by Jerry
1.  "inbounds": [],
2.  "outbounds": [],
3.  "dns": {},
4.  "routing": {},
5.  "geodata": {},

// Left out to default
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

`outbounds` is an array, and its order matters: the first outbound is the default, used whenever no routing rule selects another. Jerry's starter config has two:

- [Freedom](https://xtls.github.io/en/config/outbounds/freedom.html), first in the list. It connects directly to the destination and relays data in both directions.
- [Blackhole](https://xtls.github.io/en/config/outbounds/blackhole.html). It drops whatever is sent to it. The routing module uses it to refuse traffic. You can think of it as sending select connections to Sagittarius A\*: it's gone and done (the connection closes right away).

| Field                  | What it configures                                                                                  |
| ---------------------- | --------------------------------------------------------------------------------------------------- |
| `sendThrough`          | Which of the server's own IP addresses outgoing traffic leaves from.                                |
| `protocol`, `settings` | The kind of outbound, and that protocol's options.                                                  |
| `tag`                  | A name for this outbound, so that other modules can refer to it.                                    |
| `streamSettings`       | The transport configuration for this outbound. For Freedom, this is where domain resolution is set. |

Fields Jerry does not set: `mux` (client side only) and `targetStrategy` (does not apply to Freedom).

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

#### Modules left out

*Disclaimer:*
> I did not read the manuals on these keys myself, it's a synthesis by AI. It's basically my 受け売り of what an LLM told me, so refer to it at your own risk.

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

### `inbounds`

Manual: [Inbound](https://xtls.github.io/en/config/inbound.html)

An inbound is the end of a link where a node accepts connections. The same word means a different link on each side:

| Node   | This inbound accepts connections from | This outbound opens connections to |
| ------ | ------------------------------------- | ---------------------------------- |
| Client | apps on the device                    | the server                         |
| Server | client                                | open internet                      |

The client's outbound and the server's inbound are the two ends of one link, so their settings have to match. Jerry writes the server's end into the config file and hands over the client's end as the link (URI / QR code).

Each item in the `inbounds` array is one InboundObject with seven fields:

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
1.    "inbounds": [
        {          // Server's Inbound | Client's Inbound
1.1       "listen": "<READ FROM THE SERVER: IPv4v6> | 127.0.0.1",
1.2       "port": "443 | <chosen by the client app on >",
1.3       "protocol": "vless | <chosen by the client app>",
1.4       "settings": {},
1.5       "streamSettings": {},
1.6       "tag": "identifier",
1.7       "sniffing": {
            "enabled": true,
            "destOverride": ["http", "tls", "quic"]
                      }
        }
      ]
}
```

#### 1.1 `listen`

> `listen`: an IP address the node holds. On the server, read from the server itself. On the client, `127.0.0.1`.

The IP address a node binds to and accepts connections on. In the server's config, it is where the client connects. In the client's config, it is where the apps on the device connect, usually `127.0.0.1`.

*FYI:*

- **Default:** `0.0.0.0`, which means every IP address the server holds.
- **Also accepts:** a Unix socket path in place of an address. If you fancy putting Xray behind a reverse proxy on your server, this is the option to look at.
- **Note:** on a UDP inbound, a server that holds several IP addresses should bind to one specific address.
  - With TCP, the handshake settles both ends of a connection: the client's address, and the server address the client contacted. Every reply leaves from that server address.
  - UDP has no handshake, so nothing is settled. Each reply needs a source address chosen for it.
  - When the server listens on `0.0.0.0`, the kernel has to make that choice without knowing which address the client contacted, and it silently uses its default one. Nothing fails on the server, but the client ignores a reply that comes from an address it never wrote to.
  - Binding to one address leaves the kernel nothing to choose.
  - Jerry's inbound is TCP, so this does not affect the starter config.

**Jerry sets:** the server's inbound only. Its `listen` is read from the server.

The client's inbound is written by the client application, not by Jerry. It is usually `127.0.0.1`.

The public address the user inputs is used for the SSH setup and for the client's outbound link. Jerry does not use it for the server's inbound: it runs a command on the server to read the address, so that servers behind NAT do not break.

*Note:*

On the server side, Jerry pins the IP address Xray listens on. This breaks the config if the address the server itself holds ever changes, for example after a reboot. If that happens, change this field to `0.0.0.0`.

> TODO: state why Jerry binds to one address instead of `0.0.0.0`.

#### 1.2 `port`

> `port`: number | "env:variable" | string

The port a node listens on, at the address given in `listen`. In the server's config, it is the port the client connects to. In the client's config, it is the port the apps on the device connect to.

*FYI:*

- **Accepts:** one port (`443`), a range (`"5-10"`), or a list that mixes both (`"11,13,15-17"`).
- **Also accepts:** `"env:NAME"`, which reads the port from an environment variable.
- **Note:** each port in a range gets its own listening socket, so large ranges are costly. The manual says problems may start as the count nears four digits.

**Jerry sets:** `443` on the server's inbound. It is the port HTTPS uses, and the REALITY disguise presents the server as an ordinary HTTPS site.

The client's inbound port is chosen by the client application, not by Jerry. The manual's sample uses `1080`.

The same `443` appears in the client's outbound link, right after the server's public address.

> TODO (setup side): the port has to be open in the server's firewall, and on some providers in the provider's firewall too.

#### 1.3 `protocol`

> `protocol`: one protocol name

The protocol an inbound speaks: the agreed format in which the two ends of the link exchange bytes. It is chosen once per inbound, and the choice decides the shape of `settings` (1.4).

*FYI:*

The manual lists eleven inbound protocols. They fall into two groups, by who is on the other end:

| The other end is               | Protocols                                                                    |
| ------------------------------ | ---------------------------------------------------------------------------- |
| another proxy node             | `vless`, `vmess`, `trojan`, `shadowsocks`, `wireguard`, `hysteria`, `masque` |
| an app or the operating system | `socks`, `http`, `tun`, `tunnel`                                             |

**Jerry sets:** `vless` on the server's inbound. [VLESS](https://xtls.github.io/en/config/inbounds/vless.html) with REALITY and Vision is the setup the Xray manual recommends for a client that connects directly to its server. Vision and VLESS Encryption are both set in `settings`.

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
                "level": 0 // It's personal use , so , Jerry cooks 1 user , all users are level 0
              }
            ],
1.4.2       "flow": "xtls-rprx-vision", // XTLS Vision. It hides the TLS inside TLS traffic pattern through padding. 
1.4.3       "decryption": "<GENERATED: xray vlessenc, the server string>"
// 1.4.4 fallbacks: not written , because it cannot be used with decryption that is not none
          }
}
```

##### 1.4.1 `users`

> `users`: one user, with an `id` generated on the server and `level` 0.

The list of users the server accepts. Each user is one identity that a client can connect with.

**Jerry sets:**

- `id`: a random UUID, generated on the server with `xray uuid`. The same UUID goes into the client's link.
- `level`: `0`. Jerry creates one user for personal use, and the `policy` module is left out, so there is only one level.

| Field     | What it is                                                                                                                |
| --------- | ------------------------------------------------------------------------------------------------------------------------- |
| `id`      | The user's ID, which works as the VLESS password. A UUID, or any string shorter than 30 bytes, which Xray maps to a UUID. |
| `level`   | The user level, which selects the `policy` rules that apply. Default `0`.                                                 |

Fields Jerry does not set: `email` (nothing reads the label), `flow` (set once in 1.4.2 instead), and `reverse` (the server is not used as a reverse proxy).

- **Note:** a custom string and the UUID it maps to are the same user. A string that is easy to guess is therefore a weak ID.

*FYI:*

Each user can carry five fields. Here are the ones Jerry does not write:

| Field     | What it is                                                                                                                |
| --------- | ------------------------------------------------------------------------------------------------------------------------- |
| `email`   | A label for this user in logs and statistics.                                                                             |
| `flow`    | The flow control mode for this user. Left empty, the user takes the value of `settings.flow` (1.4.2).                     |
| `reverse` | Turns this user's connections into a reverse proxy tunnel, and disables normal use for that user.                         |

##### 1.4.2 `flow`

> `flow`: `xtls-rprx-vision`, set once for every user.

The flow control mode for the inbound. It decides how the traffic inside the link is handled, and with it whether Vision is used. The value set here is the default for every user whose own `flow` is empty.

**Jerry sets:** `xtls-rprx-vision`.

- **What Vision does:** the client's traffic is usually TLS already, so carrying it inside REALITY produces TLS inside TLS, which has a recognizable pattern of sizes and timing. Vision pads the inner TLS handshake to hide that pattern. After the handshake, when the inner traffic is TLS 1.3, it passes the rest through as it is, without wrapping it a second time.
- **Why here and not on the user:** a non-empty value at this level cannot be switched off from a user entry, because an empty user `flow` falls back to it. Vision is therefore on for every user.
- **The client's link** carries the same value, since both ends of the link have to use the same mode.

**Vision and QUIC:** by default, Vision blocks QUIC. This happens on the client's device, before anything enters the tunnel: UDP traffic to port 443 is intercepted there, and the browser falls back to HTTPS over TCP.

There are two reasons for the block. First, Vision cannot do its job on QUIC. Its padding and pass-through are built for TLS over TCP, and QUIC traffic gets neither. Second, speed. With HTTPS over TCP, the data is encrypted once, by the browser: after the handshake, Vision lets the browser's TLS 1.3 data through without the outer layer encrypting it again. QUIC would instead run on top of the tunnel's TCP, with both layers resending and pacing. Jerry keeps this default.

**WARNING: Use `-udp443` at your own risk:**
> the block can be turned off on the client, by setting the flow there to `xtls-rprx-vision-udp443`. The server needs no change. QUIC then goes through the tunnel, but Vision does not work on those connections: no padding and no pass-through. Use it if you use programs that only speak QUIC , but be wary of the trade-off.

*FYI:*

| Value              | What it means                        |
| ------------------ | ------------------------------------ |
| empty, or left out | A regular TLS proxy, with no Vision. |
| `xtls-rprx-vision` | Vision, as described above.          |

- **Note:** Vision only works in certain setups: over TCP with TLS or REALITY, or with VLESS Encryption turned on.

##### 1.4.3 `decryption`

> `decryption`: the server string printed by `xray vlessenc`, from its X25519 pair.

The setting for VLESS Encryption, an extra layer of encryption inside the link, underneath REALITY. It encrypts the VLESS header and the handshake of the traffic inside (AKA : the TLS handshake between your browser and the website is PQ encrypted while it crosses the Client <-> Server edge), using a post-quantum key exchange. This field cannot be left empty: to turn the layer off, it has to say `"none"`.

**Jerry sets:** the server string from `xray vlessenc`, generated on the server. The matching client string goes into the client's link.

- **Which pair:** `xray vlessenc` prints two pairs of strings, one built on X25519 and one on ML-KEM-768. Jerry uses the X25519 pair.

- **Why X25519 instead of ML-KEM-768:**

At first glance, it can be confusing, because why feed X25519 to `decryption` when it's supposed to do PQ encryption , which is ML-KEM territory. BUT , even with X25519, the Vless header IS PQ encrypted , BUT, it **ONLY PROTECTS AGAINST RECORDING -> LATER DECRYPTION GIVEN QC**. This pair only decides how the client checks that it is talking to the real server. The key exchange that protects the data is post-quantum with either pair. The ML-KEM-768 pair would make the client's link about 1,600 characters longer, for a benefit that only matters if the client string leaks and a quantum computer exists.

*Long Story Short:*
> Set `decryption` to a ML-KEM-768 once QC's exist. Before that , you good using X25519, no one should be able to record your traffic and retroactively go decrypt your shit.

- **Trade-offs:** the client needs a recent Xray, from August 2025 or later, and `fallbacks` cannot be used together with it.

*FYI:*

| Value                         | What it means            |
| ----------------------------- | ------------------------ |
| `"none"`                      | VLESS Encryption is off. |
| a string from `xray vlessenc` | VLESS Encryption is on.  |

**Note:** the string is a list of blocks joined by dots: the handshake method, how the traffic should look, a ticket lifetime, padding settings, and at the end the key that proves the server's identity. The manual advises generating it with `xray vlessenc` instead of writing it by hand.

##### 1.4.4 `fallbacks`

> `fallbacks`: not written.

A list of places to send a connection that turns out not to be valid VLESS. On an inbound that uses ordinary TLS, a visitor who fails the VLESS check is handed to another service, usually a real web server. Someone probing the port then sees a normal website, not a closed connection.

**Jerry sets:** nothing. The field is left out.

- **Why:** fallbacks belong to inbounds that use TCP with ordinary TLS, and the manual says other setups must not have them. Jerry's inbound uses REALITY, which does the same job its own way: a connection that fails REALITY's check is forwarded to the `target` site (see 1.5).
- **Also:** fallbacks cannot be combined with VLESS Encryption, which Jerry turns on in 1.4.3.

*FYI:*

- **Left out, so the default applies:** a connection that fails the VLESS check is closed.

#### 1.5 `streamSettings`

Manual: [Transport](https://xtls.github.io/en/config/transport.html)

`streamSettings` is the transport configuration. It decides how the bytes of the link are carried between the two nodes, underneath the VLESS protocol. Both ends of a link have to use matching settings, which is why most of these choices also appear in the client's link.

The manual groups the settings into three layers:

| Layer              | Fields                                                  | Jerry sets                          |
| ------------------ | ------------------------------------------------------- | ----------------------------------- |
| Transport method   | `method`, plus the settings object of the chosen method | `raw`: plain TCP with nothing added |
| Transport security | `security`, plus the settings object of the chosen kind | `reality`                           |
| Extra settings     | `finalmask`, `sockopt`                                  | both empty                          |

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
1.5       "streamSettings": {
1.5.1       "method": "raw",
1.5.2       "rawSettings": {
              "acceptProxyProtocol": false,
              "header": { "type": "none" }
            },
1.5.3       "security": "reality",
1.5.4       "realitySettings": { "<12 fields, see 1.5.4>" },
1.5.5       "finalmask": {},
1.5.6       "sockopt": { "tcpcongestion": "bbr" }
          }
}
```

Fields Jerry does not write: the settings objects of the methods and the security kind it does not use (`xhttpSettings`, `kcpSettings`, `grpcSettings`, `wsSettings`, `httpupgradeSettings`, `hysteriaSettings`, `masqueSettings`, `tlsSettings`). Xray only reads the object that matches the chosen value.

*FYI:*
If you wanna cook a CDN fronted config, look into xhttp.

##### 1.5.1 `method`

> `method`: `raw`.

The transport method: what carries the bytes of the link between the two nodes. Exactly one is chosen, and both ends have to choose the same one.

**Jerry sets:** `raw`, which is plain TCP with nothing added. It is also the default.

- **Why:** the client connects straight to the server, with nothing in between. The main use case beyond raw, for multi node designs. REALITY and Vision both work over `raw`.
- **The client's link** names the same method.

*FYI:*

The manual lists eight methods. They fall into four groups:

| Group                            | Methods                                     | When it is used                                                              |
| -------------------------------- | ------------------------------------------- | ---------------------------------------------------------------------------- |
| TCP, nothing added               | `raw`                                       | The two nodes talk to each other directly.                                   |
| TCP, dressed as HTTP             | `xhttp`, `websocket`, `httpupgrade`, `grpc` | Something in the middle, such as a CDN or a reverse proxy, only passes HTTP. |
| UDP, with its own delivery logic | `mkcp`, `hysteria`                          | Speed on a poor line, at the cost of standing out.                           |
| Tied to one protocol             | `masque`                                    | Carries the MASQUE protocol only, so it cannot be used with VLESS.           |

- **Note:** `raw` used to be called `tcp`, and Xray still accepts the old name.

> TODO: check whether the client's link has to say `tcp` or `raw` for the client application to accept it.

##### 1.5.2 `rawSettings`

> `rawSettings`: both fields at their defaults, written out.

The settings that belong to the chosen `raw` method in 1.5.1. Xray reads this object only when `method` is `raw`. It has two fields, and both are off by default.

**Jerry sets:**

- `acceptProxyProtocol`: `false`.
- `header`: `{ "type": "none" }`.

Both are the defaults. Jerry writes them out anyway, purely as a way for me to not get confused. It's cosmetic tho, leaving it empty results in the default.

| Field                 | What it is                                                                                                                                                                  |
| --------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `acceptProxyProtocol` | Whether the inbound expects a PROXY protocol line at the start of every connection. A reverse proxy in front of Xray sends that line to pass on the visitor's real address. |
| `header`              | A fake header placed in front of the data. `none` sends the data as it is; `http` makes it look like an HTTP request and response.                                          |

- **Why `acceptProxyProtocol` is off:** nothing sits in front of Jerry's server, so no one would send that line. With the setting on, a connection that does not start with it is closed, which would lock out every client.
- **Why `header` is `none`:** the fake HTTP header is a disguise for a link that has no TLS. Under REALITY the link already looks like TLS to a real site, so a fake header would add nothing.

*FYI:*

- **Note:** `acceptProxyProtocol` applies to inbounds only.
- **Note:** with `header` set to `http`, both ends need the same fake header settings.

##### 1.5.3 `security`

> `security`: `reality`.

The transport security: the encryption and handshake layer that wraps the link. One kind is chosen, and both ends have to choose the same one. If you use Vless encryption and not in shit hole country that runs DPI, you can skip security.

**Jerry sets:** `reality`.

- **Why:** REALITY makes the link look like a TLS connection to a real, well-known website(the  `target`). It needs no domain name and no certificate of the server's own, and someone who probes the server is shown that real website. The details are in `realitySettings` (1.5.4).
- **The client's link** names the same kind.

*FYI:*

| Value     | What it means                                                                   | Works with             |
| --------- | ------------------------------------------------------------------------------- | ---------------------- |
| `none`    | No security layer. This is the default.                                         | -                      |
| `tls`     | Ordinary TLS, with a certificate of the server's own.                           | all eight methods      |
| `reality` | A modified TLS that borrows the look and the handshake traits of a target site. | `raw`, `xhttp`, `grpc` |

- **Note:** `hysteria` and `masque` require `tls`.
- **Note:** with VLESS, `none` is only acceptable on a trusted private network, or with VLESS Encryption turned on.

##### 1.5.4 `realitySettings`

Manual: [REALITY](https://xtls.github.io/en/config/transports/reality.html)

The settings that belong to the `reality` security. REALITY is a modified TLS: the server answers the client's hello the way a real website, the `target`, would answer it, so the link looks like a visit to that site.

The server checks every incoming connection. One that passes every check is treated as a real client. One that fails any of them is forwarded to the `target`, so the visitor gets the real website. Here a rough flow:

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
1.5.4.1         "show": false,
1.5.4.2         "target": "<DECOY DOMAIN>:443",
1.5.4.3         "xver": 0,
1.5.4.4         "serverNames": ["<DECOY DOMAIN>"],
1.5.4.5         "privateKey": "<GENERATED: xray x25519, the private half>",
1.5.4.6         "minClientVer": "",
1.5.4.7         "maxClientVer": "",
1.5.4.8         "maxTimeDiff": 0,
1.5.4.9         "shortIds": ["<GENERATED: openssl rand -hex 8>"],
1.5.4.10        "mldsa65Seed": "",
1.5.4.11        "limitFallbackUpload": { "afterBytes": 0, "bytesPerSec": 0, "burstBytesPerSec": 0 },
1.5.4.12        "limitFallbackDownload": { "afterBytes": 0, "bytesPerSec": 0, "burstBytesPerSec": 0 }
              }
}
```

> TODO: decide how the decoy for `target` is chosen.

###### 1.5.4.1 `show`

> `show`: `false`.

A debug switch. When it is on, the server writes a line about every incoming connection to its log: who connected, and whether the connection passed REALITY's checks.

**Jerry sets:** `false`, the default. The output is only useful for studying who is knocking on the server, and it records visitors' addresses.

*FYI:*

- **What it prints when turned on:** the visitor's address and port; the client's Xray version, clock and short ID, if its token unlocked; whether the checks passed; and for a failed one, the server name that was forwarded to `target`.
- **Where:** the system journal, read with `journalctl -u xray`.
- You can set this to true , if you wanna see if your node actually gets probed or not. If you do find evidence of probing , let me know, because we might be over-paranoid here.

###### 1.5.4.2 `target`

> `target`: `<DECOY DOMAIN>:443`.

*Note on Naming:*
> The manual calls this target, used to be called dest. I call it Decoy sometimes because I find it cleaner. Don't get it twisted.

The real website REALITY imitates, written as a domain and a port, for example `example.com:443`. It is required. The server uses it in two ways:

- **For a connection that fails the checks:** the connection is forwarded to the target, so the visitor gets the real site.
- **For a connection that passes:** basically the server copies the target's homework; it asks the target how it would answer this hello, and answers its own client with the same choices.

**Jerry sets:** the decoy's domain, user input, with port `443`.

- **Choosing a decoy:** the manual's best practice is a site on the same network (ASN) as the server, so that the name and the server's address plausibly belong together. A site behind a CDN is a poor choice: the server would then relay traffic to that CDN for anyone who knocks.
- **What Jerry does about it:** nothing automatic. Jerry does not check the decoy against the server's network. It prints a warning about this choice and carries on.
- **A free benefit:** if the target supports the post-quantum key exchange, the link between client and server uses it too.

*FYI:*

- **Old name:** `dest`. Both names still work.
- **It marks the server side:** Xray treats a config that has this field as a server config. It must never appear in a client's config.
- **Comparing candidates:** `xray tls ping <domain>` shows how a site answers, including whether it supports the post-quantum key exchange.

###### 1.5.4.3 `xver`

> `xver`: `0`.

Whether the server adds a PROXY protocol line when it forwards a connection to the `target`. The main use case, is for when the target, is something under your own control.

The PROXY protocol line tells the target the visitor's real address. Without it, the target only sees the server's own address, because the server is the one opening the connection to it.

**Jerry sets:** `0`, the default, which means the line is not sent.

- **Why:** the line only makes sense for a target that expects it, which means a site the user runs and has set up to read it. Jerry's decoy is someone else's website, and an unexpected first line would break the connection to it.

*FYI:*

| Value      | What it means                                                   |
| ---------- | --------------------------------------------------------------- |
| `0`        | No line is sent.                                                |
| `1` or `2` | The line is sent, in that version of the PROXY protocol format. |

- **Note:** this is the same PROXY protocol as `acceptProxyProtocol` in 1.5.2, pointed the other way. There , you tell the Xray on the server to expect the PROXY line. Here, you telling Xray to write & include it.

###### 1.5.4.4 `serverNames`

> `serverNames`: `["<DECOY DOMAIN>"]`, one name.

The list of server names (SNI values) the server accepts. It is required. A client has to send a hello whose server name is on this list, or it fails REALITY's check.

How the check works:

1. A website's certificate can list several names, called its **SAN (Subject Alternative Name) list**. Any of them is a name the real site would accept, which is why this field is a list.
2. REALITY checks the name before anything else. It is an earlier gate than the token: it runs before the server reads the 32 bytes of the session ID.
3. A hello whose server name is not on the list fails on the spot. The connection is forwarded to the `target`, and the token is never looked at.

The client sends one name, and it has to equal an entry on the list exactly.

**Jerry sets:** one name, the decoy's own domain, the same one used in `target`.

- **Why one name:** the list is never visible from outside. It only decides which names Jerry's own client may use, and that client uses one.
- **The client's link** carries this name. It is what the client puts in its hello as the server name.

*FYI:*

- **Which names are valid:** the names on the target's certificate.
- **No wildcards:** `*` is not supported.
- **An empty string in the list:** the server then also accepts a hello that carries no server name at all, and the client sets its server name to an IP address. The target has to be a site that does not reject such a hello. I recommend not using this, because majority of web traffic does ship with an SNI, so including one should help your traffic blend in easier.

###### 1.5.4.5 `privateKey`

> `privateKey`: `<GENERATED: xray x25519, the private half>`.

The server's pinned (permanent) X25519 private key. Reality combines this with x25519 public key read from the client TLS hello to arrive at the secret for reading the session_id token.

It follows the same pattern as SSH, where the client keeps the server's public key ahead of time. The pattern is the same, but the key is not: an SSH host key signs, while this one is only ever used for the key exchange.

The private half is held by the server, the public half is handed to the client's config. The pinning is why REALITY needs no certificate from a certificate authority.

**Jerry sets:** a key pair generated on the server with `xray x25519`.

- **How it is used:** the client already holds the public half, so it can combine it with a fresh key of its own before sending anything. The server combines the client's fresh key with this private key and arrives at the same secret.
- **What the secret does:** two jobs. It unlocks the token hidden in the client's hello, which is how the server recognizes its client. And it stamps the temporary certificate the server sends back, which is how the client recognizes its server.
- **Keep the link private:** anyone who holds the public half can pass this check.

*💀💀💀WARNING💀💀💀:*
> The pinned key pair, shifts the burden of OPSEC to YOU. Don't share around your client config willy nilly. Don't use online URI or QR code parsers!

*FYI:*

- **The public half can be rebuilt** from the private one with `xray x25519 -i <private key>`.
- **On the client's side** the public half is called `password`. It used to be called `publicKey`, and was renamed because it must not be made public.

###### 1.5.4.6 `minClientVer` and 1.5.4.7 `maxClientVer`

> `minClientVer`: `""`. `maxClientVer`: `""`.

The lowest and the highest Xray version a client may run. The version the client sends over in session_id token, has to be inside this range. The client's version travels inside the hidden token in its hello. A client outside the range fails REALITY's check, even though its token unlocked.

**Jerry sets:** both empty, the default, which means no limit.

- **Why:** the limits exist to push many users onto a newer client. Jerry's server has one user, who controls both ends.

*FYI:*

- **Format:** `x.y.z`, for example `25.8.3`.
- **Leaving one of them empty** removes that side of the limit.

###### 1.5.4.8 `maxTimeDiff`

> `maxTimeDiff`: `0`.

The largest allowed gap, in milliseconds, between the client's clock and the server's. The client writes the current time into the hidden token in its hello. The server compares it with its own clock, and a client whose time is off by more than this value fails REALITY's check.

**Jerry sets:** `0`, the default, which turns the check off.

- **Why:** the check adds little. It would reject an old hello that someone recorded and sent again, but a replayed hello cannot complete the handshake anyway. And it has a real cost: a device whose clock is wrong gets locked out, with nothing to tell the user why.

*FYI:*

- **Unit:** milliseconds.

###### 1.5.4.9 `shortIds`

> `shortIds`: `["<GENERATED: openssl rand -hex 8>"]`, one ID.

The list of short IDs the server accepts. It is required. The client writes its short ID into the hidden token in its hello, and a client whose ID is not on this list fails REALITY's check.

**Jerry sets:** one ID of 16 random hex characters, generated on the server with `openssl rand -hex 8`. The same ID goes into the client's link.

- **Why random:** so the ID cannot be guessed. This matters once there are several IDs: a client whose ID was deleted still holds the public half of the server's key pair and could try other values.
- **Why not empty:** the list is allowed to contain an empty string, which makes the server accept a client with no short ID at all. That turns this check into one that checks nothing.
- **Why one:** Jerry creates one client.

*FYI:*

- **What several IDs are for:** telling clients apart. With one ID per device, a lost device can be cut off by deleting its entry, without touching the others. It's also better OPSEC if multiple people are using the VPN.
- **Format:** hex characters, at most 16, and an even number of them. A shorter short ID is padded with zeros up to 16.

###### 1.5.4.10 `mldsa65Seed`

> `mldsa65Seed`: `""`, the default. The feature is off.

The private half of an ML-DSA-65 key pair. When it is set, the server adds a post-quantum signature to the temporary certificate it sends to a REALITY client. It is a second proof that the server is the real one, next to the stamp REALITY already puts on that certificate. The client checks it with the public half, which travels in the link as `mldsa65Verify`.

**Jerry sets:** `""`. The feature stays off. No quantum computer that can break X25519 is known to exist today, and traffic recorded today is already protected against a future one. That leaves this feature little to add, and it has a cost.

- **It covers identity, not secrecy:** the signature only proves who the server is at the moment a client connects. It encrypts nothing. Traffic that is recorded today and attacked later is protected by `decryption` (1.4.3), not by this.
- **The attack it stops needs three things at once:** a quantum computer that can break X25519, a leaked client link, and a position on the network path between the client and the server. All three have to hold while the server is still in use.
- **It costs two things:** the decoy's certificate must be larger than 3500 bytes, which narrows the choice of decoy, and the link grows by roughly 2,600 characters.

*FYI:*

- **Generation:** `xray mldsa65` prints the key pair. The private half is the seed, and the public half is the client's `mldsa65Verify`.
- **Why the 3500 bytes:** the signature makes the temporary certificate larger. If the decoy's real certificate is small, the size of the reply distinguishes the server from the decoy.
- **Checking a decoy:** `xray tls ping <DECOY DOMAIN>` shows the size of its certificate.
- **Full post-quantum setup:** the decoy must also support the hybrid key exchange X25519MLKEM768. The same command shows it.
- **Old clients:** the signature is added as a certificate extension, so a client that does not use the feature is not affected.

###### 1.5.4.11 `limitFallbackUpload` and 1.5.4.12 `limitFallbackDownload`

> `limitFallbackUpload`, `limitFallbackDownload`: `{ "afterBytes": 0, "bytesPerSec": 0, "burstBytesPerSec": 0 }` each, the defaults. The limit is off.

A speed limit for connections that fail REALITY's check and are forwarded to the decoy. There is one object per direction, and both hold the same three fields.

The problem it addresses: the server forwards every failed connection to the decoy, and it does so for anyone. **With a decoy that sits on a free CDN, other people can use the server as a relay to that CDN, on the server's bandwidth.**

**Jerry sets:** every value to `0`, in both directions. The limit stays off.

| Field              | Jerry sets | Meaning                                                             |
| ------------------ | ---------- | ------------------------------------------------------------------- |
| `afterBytes`       | `0`        | Bytes let through at full speed before the limit starts.            |
| `bytesPerSec`      | `0`        | The speed after that, in bytes per second. `0` turns the limit off. |
| `burstBytesPerSec` | `0`        | The most a quiet connection can save up and then send at once.      |

- **Why off:** with a decoy on the same network (ASN) as the server, the manual calls the limit probably unnecessary. It is meant for the case where the decoy has to be a free CDN.
- **Why not on as a precaution:** the limit is itself a fingerprint. The manual does not recommend it, and asks panels and setup scripts that enable it to randomize the values. Jerry is such a script and never enables it, so there is nothing to randomize.

**Warning:** Jerry does not stop a user from choosing a decoy on a CDN. With such a decoy and the limit off, the relay problem above applies.

*FYI:*

- **Scope:** the limit applies to each failed connection separately. A client that passes REALITY's check is never limited.
- **`burstBytesPerSec`:** only has an effect when it is larger than `bytesPerSec`.

*💀💀💀WARNING💀💀💀:*
> Don't use a CDN as the `target`. If you do, make sure you implement randomized limits so your server does not become an unpaid accelerator node!!!

##### 1.5.5 `finalmask`

> `finalmask`: `{}`, empty. No mask is applied.

An optional layer of disguise that sits outside TLS. On the wire it is the first thing after the TCP / UDP header, in front of the TLS data, and anyone watching can see it.

```text
IP + TCP + [finalmask: Optional] + TLS + [method: Optional -- usually for a node in between] + VLESS header + data

[finalmask]  outside TLS, in the clear.     Jerry: {}, nothing there.
[method]     inside TLS. Encrypted.         Jerry: raw, nothing there.
```

A mask changes what the watcher sees at that position: it can put other bytes in front of the TLS data, cut the data into smaller pieces, or re-encode it. It holds three groups: `tcp` (a list of masks for TCP), `udp` (a list of masks for UDP), and `quicParams` (tuning for methods built on QUIC).

**Jerry sets:** `{}`. Nothing is placed in front of TLS, so the TCP payload starts with TLS. Reality's strategy is to disguise as HTTPS over port 443, so there is no use case I can think of given the stack Jerry uses.

- **`udp` masks and `quicParams` do not apply:** `raw` runs over TCP, and `quicParams` only affects XHTTP over HTTP/3, Hysteria, and MASQUE.
- **`header-custom` and `sudoku` work against the disguise:** with either one, the TCP payload no longer looks like TLS.
- **`fragment` has nothing to hide:** it splits the TLS client hello to get past blocking by server name. With REALITY, the name in the hello is the decoy's. If DPI is blocking by name, this option can come in handy. It would be set on the client, through the link (`fm=`), because the hello is sent by the client. The server's value stays `{}`.
- **`filter` is not a disguise:** it allows or blocks clients by source IP address. Jerry does not restrict clients by address.

Fields Jerry does not write: `tcp`, `udp`, `quicParams`.

*FYI:*

- **Order:** with several masks in one list, the first entry sits closest to TLS.
- **TCP masks:** `header-custom`, `fragment`, `sudoku`, `filter`.
- **UDP masks:** `header-custom`, `mkcp-legacy`, `noise`, `salamander`, `sudoku`, `xdns`, `xicmp`, `realm`, `udphop`, `filter`.
- **Where it is useful:** protocols with no disguise of their own. WireGuard is the manual's example. Its handshake packets always start with the same bytes and have a fixed size, so a censor can match them with one simple rule. A mask changes how the packet starts, and the rule stops matching.

##### 1.5.6 `sockopt`

> `sockopt`: `{ "tcpcongestion": "bbr" }`. One option is set. Every other socket option keeps the kernel's default.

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

**Jerry sets:** `tcpcongestion` to `bbr`, and nothing else.

- **Why `bbr`:** the congestion control algorithm decides how fast the server sends. The system default is normally `cubic`, which treats every lost packet as a sign that the line is full and slows down. A VPN server is usually reached over a long international path, where packets are also lost for other reasons. `bbr` paces by the delivery rate it measures, so it holds its speed better on such a path. The manual recommends it.
- **Why as a socket option:** it changes Xray's own sockets only. Nothing else on the server is touched.
- **Why on the inbound:** for a download the server is the sender, and it sends to the client over the inbound's connections.

TODO (build day): test on a fresh Debian and a fresh Ubuntu. Xray starts with the option set, a live connection shows `bbr`, and find out what Xray does on a server where `bbr` is not available.

TODO: the keep-alive and timeout fields (`tcpKeepAliveInterval`, `tcpKeepAliveIdle`, `tcpUserTimeout`) belong to the open timeouts question.

*FYI:* `sockopt` exists on outbounds too. For Freedom it is the only part of `streamSettings` that applies, and Jerry uses `domainStrategy` there (see 2).

#### 1.6 `tag`

> `tag`: `"client-to-box"`. A working name. The exact string is fixed at build time.

A name for this inbound. It works like a variable name for the whole inbound block: other parts of the config use it to point at this inbound.

**Jerry sets:** `"client-to-box"`.

- **Why this name:** it says which wire the inbound sits on, the one between the client and the server.
- **Who points at it:** nothing, in Jerry's config. Jerry's one routing rule matches on the destination IP, not on the inbound. The tag is written so that the inbound has a name if a later rule needs one.

TODO (build time): fix the exact strings for all three tags, the inbound's and the two outbounds', under one naming scheme.

*FYI:*

- **Uniqueness:** a tag that is not empty must be unique among all tags.
- **How a tag is used:** a routing rule can match on where a connection came in (`inboundTag`), and it names where the connection goes (`outboundTag`). The second one is how Jerry's Iran rule points at Blackhole (see 2 and 4).

#### 1.7 `sniffing`

[Manual: inbound, `SniffingObject`](https://xtls.github.io/config/inbound.html)

The client tells the server where a connection should go, in the VLESS header. That destination can be a name or an IP address. If it is an IP, the client's device has already done the DNS lookup, with a resolver the server did not choose.

Jerry is designed so that the server does the lookup itself. The server's own `dns` module asks a privacy-focused resolver over DNS over HTTPS (see 3), and both routing and the Freedom outbound work from that module's answer.

Given the objective, for a normal destination (outside of IP only and ECH), we need to hand over a name as the destination to `routing` and `freedom`; sniffing is the inbound feature that gets it done. Sniffing looks at the first bytes the client sends through the tunnel, which normally contain the name: the SNI of a TLS client hello, or the `Host` header of an HTTP request. When the destination is an IP and a name can be read, sniffing replaces the IP with the name. It only changes the destination. It does not change the data being carried.

Three outcomes are possible for a connection:

- **A name is read and it is not on the excluded list:** the destination becomes the name. The server looks up the IP itself.
- **A name is read and it is on the excluded list:** the destination stays as the client sent it. The ECH cover names are on that list.
- **No name can be read:** the destination stays as the client sent it.

```jsonc
{
  // Not valid JSON: the numbers are for reference only.
1.7       "sniffing": {
1.7.1       "enabled": true,
1.7.2       "destOverride": ["http", "tls", "quic"],
1.7.3       "metadataOnly": false,
1.7.4       "domainsExcluded": ["<STARTER LIST: TODO>"],
1.7.5       "ipsExcluded": [],
1.7.6       "routeOnly": false
          }
}
```

##### 1.7.1 `enabled`

> `enabled`: `true`.

Turns sniffing on or off for this inbound.

**Jerry sets:** `true`. The server needs the name to do the lookup itself. With sniffing off, it only sees the destination the client sent.

*FYI:*

- The other five fields describe how sniffing behaves, so they only matter when it is on.
- Turning it off is one of the manual's two troubleshooting steps when a connection breaks (see 1.7.6).
- The manual does not state a default for this field.

##### 1.7.2 `destOverride`

> `destOverride`: `["http", "tls", "quic"]`.

The list of traffic types sniffing looks for. When the first bytes of a connection match one of the listed types, the destination is reset to the name found in them.

**Jerry sets:** `["http", "tls", "quic"]`.

| Value  | Where the name is read from                                       |
| ------ | ----------------------------------------------------------------- |
| `http` | The `Host` header of a plain HTTP request                         |
| `tls`  | The SNI of a TLS client hello                                     |
| `quic` | The SNI of the TLS client hello at the start of a QUIC connection |

**`quic` and Vision:** this entry is expected to sit idle. With Jerry's link and a client application built on Xray-core, Vision blocks QUIC on the client's device (see 1.4.2), so no QUIC reaches the server and there is nothing for this entry to read.

Jerry lists it anyway, because the block is decided on the client, where Jerry has no control. QUIC reaches the server in two cases:

- **The flow was changed on the client** to `xtls-rprx-vision-udp443`.
- **The client application is built on a different core.** The core is the proxy engine inside the application. The flow value in the link is the same, but the core that reads it decides what it does. According to the mihomo wiki, mihomo's Vision flow lets UDP traffic to port 443 through unless the user adds a rule to reject it.

With `quic` listed, the server reads the name for these connections too, and they are expected to get the same server-side lookup as the rest.

TODO (build day): test with a client that lets UDP 443 through. Check that the name is read, that the destination is reset to it, and that the connection still works afterwards.

*FYI:*

- **How `quic` reads the name:** QUIC does its handshake with a TLS client hello as well. The hello travels in the connection's first packets, called Initial packets. Their payload is encrypted, with a key derived from a value in the packet's own header and a constant from the QUIC standard. Anyone who holds the packet can compute that key, so the name is as readable as in the `tls` case, with one extra step.
- **`fakedns`:** works together with the `fakedns` module, which Jerry leaves out (see 11).
- **Sniffing without changing the destination:** for cases where the reset breaks a connection, the manual's tip is to keep the types listed here and turn on `routeOnly` (see 1.7.6).

##### 1.7.3 `metadataOnly`

> `metadataOnly`: `false`. Sniffing is allowed to read the data.

Restricts sniffing to the connection's metadata. Sniffing has two places to look for a name:

- **The metadata:** the destination the client wrote in the VLESS header. The header carries one destination, an IP address or a name, not both.
- **The data:** what follows the header, for example a TLS client hello with its SNI.

When this field is on, sniffing looks at the metadata only and does not read the data.

**Jerry sets:** `false`.

- **Why:** when the destination arrives as an IP address, the header holds no name, and the only place the name exists is the data. Jerry's design depends on reading it (see 1.7), so sniffing has to be allowed to read the data. With `true`, no name would be read and the server would not do the lookup for any connection.
- **The cost:** to read the data, the server waits for the client's first bytes before it opens the connection to the destination. According to the manual, this is incompatible with protocols where the server sends the first message, such as SMTP.

*FYI:*

- **Who `true` is for:** setups that use `fakedns`. There, the IP address in the header is one that Xray handed out itself, so Xray can translate it back into a name without reading the data. According to the manual, sniffers other than `fakedns` cannot be activated when this field is on. Jerry leaves `fakedns` out (see 11).
- The manual does not state a default for this field.

##### 1.7.4 `domainsExcluded`

> `domainsExcluded`: the entries of Jerry's exclusion list. The list itself is a working draft, see the TODOs.

A list of names for which sniffing leaves the destination alone. The list is optional, and it does not stop sniffing from reading: sniffing tries to read a name for every connection. The name that was read is then compared with this list. On a match, the destination is not reset and stays as the client sent it.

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

**Jerry sets:** the entries of one list file. The list is a plain text file in Jerry's GitHub repository. Jerry downloads it and writes its entries into the config it builds. The server does not read the file (it technically can read a .dat, but I've already scope creeped the hell out of myself): the config holds the names themselves.

The current draft of the list, as it appears in the config:

```jsonc
"domainsExcluded": [
  "domain:cloudflare-ech.com", // Cloudflare's ECH cover name
  "courier.push.apple.com",    // iOS push notifications
  "Mijia Cloud",               // Mijia smart home devices
  "dlg.io.mi.com"
]
```

- **Why exclude anything:** the reset is only correct when the name sniffing read is the real destination. The list holds the names for which that is not the case, or for which the reset is known to cause problems.
- **ECH cover names:** with Encrypted Client Hello (ECH), the real name is encrypted inside the hello, and the readable SNI is a cover name shared by many sites. For sites on Cloudflare it is `cloudflare-ech.com`. A reset would point the connection at the cover name's address, while the IP address in the VLESS header is the only thing that identifies the real site. According to the manual, Xray only sees the name in the outer hello. The match is made on that name alone, so each cover name has to be listed.
- **The other three entries:** they are the manual's own example. According to the manual, adding such names may fix iOS push notifications, Mijia smart home devices, and voice chat in some games. It does not explain why the reset breaks them.
- **What happens to an excluded connection:** it is proxied to the IP address the client sent. The server does not do the lookup for it. Routing's Iran rule still checks that IP address (see 4).

TODO: cook a proper starter list. Open: cover names of other ECH providers, and whether the manual's three entries stay.

TODO (build time): fix the list file's name, location, and format, and decide what Jerry does when the download fails.

*FYI:*

- **Format:** the same as the domain rules in routing. A plain string matches any name that contains it. `domain:` matches a domain and its subdomains. `full:` matches one exact name. `regexp:` and `geosite:` are also accepted.
- **Loading a list on the server:** the `ext:file:tag` form reads names from a file in the same binary format as `geosite.dat`. That suits a long-running server that refreshes its lists on a schedule. Jerry does not use it: a Jerry server is short-lived and is rebuilt with the current list.
- **Troubleshooting:** when a connection breaks and a missing entry is suspected, the manual's test is to turn sniffing off or to enable `routeOnly` (see 1.7.6).
- The manual does not state a default for this field.

##### 1.7.5 `ipsExcluded`

> `ipsExcluded`: `[]`, empty. No destination is excluded by IP address.

A list of IP addresses for which sniffing leaves the destination alone. It is the counterpart of `domainsExcluded` (1.7.4): that list is compared with the name sniffing read, this one with the destination IP address from the VLESS header. On a match, the destination is not reset.

```text
sniffing tries to read a name from the data
  |
  then one decision: reset the destination, or not?
     the destination IP address is on ipsExcluded   -> no reset
     the name that was read is on domainsExcluded   -> no reset
     neither                                        -> the destination becomes the name
```

The list does not stop sniffing from reading. According to a test report on Xray-core's GitHub ([discussion 6654](https://github.com/XTLS/Xray-core/discussions/6654), Xray v26.7.28), both lists are checked after sniffing has run. An excluded IP address is therefore expected to skip only the reset, not the reading or the wait for the client's first bytes (see 1.7.3).

**Jerry sets:** `[]`.

- **Why empty:** Jerry has no destination that needs to be excluded by address. The cases it knows of are names, and they are on the list in 1.7.4.
- **Same as leaving it out:** an empty list excludes nothing. Jerry writes it out so that the field is visible in the config.

*FYI:*

- **Format:** the same as the IP rules in routing: a single address, a range such as `10.0.0.0/8`, or a list from the geodata file such as `geoip:ir`.
- The manual gives no example and does not state a default for this field.

##### 1.7.6 `routeOnly`

> `routeOnly`: `false`. The name sniffing reads replaces the destination.

Decides what the name read by sniffing is used for. You basically have 2 options:

1. Sniff for routing purposes only -> `routeOnly`: `true` => Sniffs the name, does not overwrite the destination from the VLESS header.
2. Sniff for routing and passing to outbound with destination via name -> `routeOnly`: `false` => Sniffs the name, overwrites the destination with the name in case it's IP, then Freedom resolves the name for itself using the secure DoH.

When this field is on, the name is given to routing only, and the destination stays the IP address the client sent. When it is off, the name also replaces the destination, as described in 1.7.

**Jerry sets:** `false`, the default.

- **Why:** Jerry's design has the server do the DNS lookup itself (see 1.7). That requires the destination to become the name, so that the Freedom outbound resolves it through the `dns` module. With `true`, Freedom would connect to the IP address the client sent, and the lookup done on the client's device would stand.

**WARNING: the DNS overwrite can break some connections:**
> because the destination is replaced by the name, the server connects to the address its own lookup returns. That address can differ from the one the client's device had. The manual names Tor Browser as a case where resetting the destination makes connections fail, and lists iOS push notifications, Mijia smart home devices, and voice chat in some games as problems that excluding names may fix. Jerry keeps the overwrite: for a VPN config under Big Brother's watchful eye, the server-side lookup is judged worth these cases.
>
> If a service fails only when it goes through a Jerry started config server, test it. Set `routeOnly` to `true` in the server's config and restart Xray. If the problem disappears, the overwrite was the cause: add the name to `domainsExcluded` (1.7.4) and set `routeOnly` back to `false`. The manual's other test is to turn sniffing off (`enabled`, 1.7.1). See [SniffingObject](https://xtls.github.io/en/config/inbound.html#sniffingobject) in the manual.

*FYI:*

- **Needs `destOverride`:** according to the manual, this field has to be used together with `destOverride` (1.7.2). The types listed there are still what sniffing reads.
- **What `true` is for:** routing rules that match on names, without changing where the connection goes. The manual's tip: when the client's DNS answers can be trusted, `routeOnly` together with `destOverride` and routing's `domainStrategy` set to `AsIs` gives routing by name and by IP address with no DNS lookup on the node. Rules that match on an IP address then use the one the client sent.

