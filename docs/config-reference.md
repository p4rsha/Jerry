# Configuration reference

This document describes every field that Jerry V1 writes into the Xray server configuration: the value, where the value comes from, and the reason for it. It also lists the parameters of the client link that correspond to those fields.

- **Xray version:** `v26.11.9`. Field names were checked against the source code of that release, and behaviour against the [Xray manual](https://xtls.github.io/en/config/). The online manual follows Xray's `main` branch, which is ahead of the release. The one difference that affects this configuration is described under [Pending upstream changes](#pending-upstream-changes).
- **Scope:** a field that is not listed here is not written, and Xray's default applies. The defaults that the design depends on are listed under [Fields left at their defaults](#fields-left-at-their-defaults). For every other field, consult the Xray manual.
- **Background:** each entry names a *frame*, a numbered section of [`notes/xray-study-notes.md`](../notes/xray-study-notes.md). Those notes hold the author's full reasoning and the material on the fields Jerry does not write. They are a dated snapshot and are not maintained. Where they disagree with this document, this document is right.

## Contents

- [Design in brief](#design-in-brief)
- [The complete configuration](#the-complete-configuration)
- [Where the values come from](#where-the-values-come-from)
- [`inbounds`](#inbounds)
- [`outbounds`](#outbounds)
- [`dns`](#dns)
- [The client link](#the-client-link)
- [Fields left at their defaults](#fields-left-at-their-defaults)
- [Troubleshooting](#troubleshooting)
- [Pending upstream changes](#pending-upstream-changes)
- [Verification status](#verification-status)

## Design in brief

```text
┌──────┐  client inbound  ┌────────┐  client outbound  ┌────────┐  server outbound  ┌───────────────┐
│ apps │ < ──────────── > │ CLIENT │ < ───────────── > │ SERVER │ < ───────────── > │ Open Internet │
└──────┘                  └────────┘   server inbound  └────────┘                   └───────────────┘
```

The client connects to the server directly, with no intermediary such as a CDN or a reverse proxy. The server configuration has three parts:

| Part        | What Jerry writes                                                                                  |
| ----------- | -------------------------------------------------------------------------------------------------- |
| `inbounds`  | One inbound: VLESS over REALITY, with the Vision flow control and VLESS Encryption.                |
| `outbounds` | One outbound: Freedom, which connects directly to the destination.                                 |
| `dns`       | Xray's built-in resolver, pointed at the user's NextDNS profile over encrypted DNS.                |

Four decisions shape the configuration:

1. **Only necessary fields are written.** A field whose required value equals Xray's default is omitted.
2. **The server resolves domain names itself.** Sniffing recovers the destination name on the inbound, Freedom resolves it through the `dns` module, and the `dns` module asks the resolver the user chose. The resolver of the client's device and the resolver of the hosting provider are not used for proxied traffic.
3. **The server does not connect to destinations in Iran.** Freedom's `finalRules` blocks them. This is the only such rule: the configuration contains no `routing` module and no second outbound.
4. **One user.** Jerry V1 is built for personal use.

## The complete configuration

The configuration below is everything Jerry V1 writes. Values in angle brackets are filled in when the configuration is built.

```jsonc
{
  "inbounds": [
    {
      "port": 443,
      "protocol": "vless",
      "settings": {
        "users": [{ "id": "<UUID>" }],
        "flow": "xtls-rprx-vision",
        "decryption": "<VLESS ENCRYPTION SERVER STRING>"
      },
      "streamSettings": {
        "security": "reality",
        "realitySettings": {
          "target": "<DECOY DOMAIN>:443",
          "serverNames": ["<DECOY DOMAIN>"],
          "privateKey": "<REALITY PRIVATE KEY>",
          "shortIds": ["<SHORT ID>"]
        },
        "sockopt": { "tcpcongestion": "bbr" }
      },
      "sniffing": {
        "enabled": true,
        "destOverride": ["http", "tls", "quic"],
        "domainsExcluded": [
          "courier.push.apple.com",
          "Mijia Cloud",
          "dlg.io.mi.com",
          "<ECH COVER NAMES>"
        ]
      }
    }
  ],
  "outbounds": [
    {
      "protocol": "freedom",
      "settings": {
        "finalRules": [
          { "action": "block", "ip": ["geoip:ir"] },
          { "action": "block", "ip": ["0.0.0.0", "::"], "delay": 0 }
        ]
      },
      "streamSettings": {
        "sockopt": { "domainStrategy": "ForceIPv4v6" }
      }
    }
  ],
  "dns": {
    "servers": [
      "https+local://dns.nextdns.io/<NEXTDNS PROFILE ID>",
      "quic+local://<NEXTDNS PROFILE ID>.dns.nextdns.io"
    ]
  }
}
```

## Where the values come from

Every value has one of three sources: it is fixed by the design, supplied by the user, or generated for each server.

| Placeholder                        | Source          | Details                                                                                           |
| ---------------------------------- | --------------- | ------------------------------------------------------------------------------------------------- |
| `<DECOY DOMAIN>`                   | User input      | The website that REALITY imitates. See [`target`](#target).                                       |
| `<NEXTDNS PROFILE ID>`             | User input      | The ID of the user's NextDNS profile. See [`servers`](#servers).                                  |
| `<UUID>`                           | Generated       | `xray uuid`. Also written into the client link.                                                   |
| `<VLESS ENCRYPTION SERVER STRING>` | Generated       | `xray vlessenc`, the server string of the X25519 pair. The client string goes into the client link. |
| `<REALITY PRIVATE KEY>`            | Generated       | `xray x25519`, the private key. The public key goes into the client link.                         |
| `<SHORT ID>`                       | Generated       | `openssl rand -hex 8`. Also written into the client link.                                         |
| `<ECH COVER NAMES>`                | Repository file | One entry for each row of `starter_config/ech_cover_names.csv`.                                   |

The server's public address is a third user input. It is not part of the server configuration and appears only in the client link.

All other values are fixed.

## `inbounds`

Manual: [Inbound](https://xtls.github.io/en/config/inbound.html), [VLESS](https://xtls.github.io/en/config/inbounds/vless.html), [REALITY](https://xtls.github.io/en/config/transports/reality.html). Frames 1.1 to 1.7.6.

An inbound is the end of a link on which a node accepts connections. The server's inbound and the client's outbound are the two ends of one link, so their settings must match. Jerry writes the server's end into the configuration and hands over the client's end as the client link.

### `port`

- **Value:** `443`
- **Source:** fixed
- **Frame:** 1.2

The port on which the server accepts connections from the client. Port 443 is the standard HTTPS port, and the REALITY disguise presents the server as an ordinary HTTPS site.

> [!IMPORTANT]
> The server's firewall and the hosting provider's packet filter must allow TCP on port 443.

### `protocol`

- **Value:** `vless`
- **Source:** fixed
- **Frame:** 1.3

The proxy protocol of the inbound. It determines the form of `settings`. VLESS is a lightweight protocol that identifies each user by a UUID. Jerry combines it with REALITY as the transport security, Vision as the flow control and VLESS Encryption. The client's outbound uses the same protocol, because it is the other end of the same link.

### `settings`

Frame 1.4. With `vless`, `settings` has four fields. Jerry writes three of them. The fourth, `fallbacks`, is covered under [Fields left at their defaults](#fields-left-at-their-defaults).

#### `users`

- **Value:** a list with one user object, which holds one field: `"id": "<UUID>"`
- **Source:** generated with `xray uuid`
- **Frame:** 1.4.1

The list of users the server accepts. The `id` identifies the user and serves as the VLESS credential. The same UUID is written into the client link. The user's `level` is not written, so the default, `0`, applies.

#### `flow`

- **Value:** `xtls-rprx-vision`
- **Source:** fixed
- **Frame:** 1.4.2

The flow control mode of the inbound, which enables Vision. The value written here is the default for every user whose own `flow` is empty, and Jerry does not set a per-user value.

REALITY establishes an outer TLS layer between the client and the server. The application's own TLS connection to its destination travels inside that layer. Vision does two things to this inner connection:

- **It avoids double encryption.** When the inner connection is TLS 1.3, Vision passes the already encrypted data through without encrypting it a second time.
- **It pads the inner TLS handshake.** Every inner TLS connection has to complete its own handshake, whose packet sizes and timing form a recognizable pattern. The padding hides that pattern.

The client link must carry the same flow.

> [!WARNING]
> **Vision and QUIC.** With this flow, a client built on Xray-core refuses to proxy UDP traffic to port 443, so QUIC does not enter the tunnel. Applications that have a fallback, such as browsers, fall back to HTTPS over TCP. There are two reasons for this behaviour: Vision's padding and pass-through apply only to TLS over TCP, and QUIC inside the tunnel would run two layers of retransmission and pacing on top of each other.
>
> The block can be lifted on the client by setting its flow to `xtls-rprx-vision-udp443`. QUIC then passes through the tunnel, but Vision does not protect those connections.

#### `decryption`

- **Value:** the server string of the X25519 pair printed by `xray vlessenc`
- **Source:** generated
- **Frame:** 1.4.3

The setting for VLESS Encryption, an additional layer of authenticated encryption inside the REALITY tunnel. It covers the VLESS header and the inner TLS handshake.

`xray vlessenc` prints two pairs of strings, one based on X25519 and one based on ML-KEM-768. Each pair has a server string, which goes into this field, and a client string, which goes into the client link.

- **Why it is enabled:** the session key of VLESS Encryption is derived from two secrets. The first comes from the pinned key of the chosen pair and authenticates the server. The second comes from an ephemeral exchange that uses both ML-KEM-768 and X25519. The second secret is post-quantum with either pair, so traffic that is recorded today remains protected on the link between client and server, whatever the destination's own TLS supports.
- **Why the X25519 pair:** the pair determines only how the first secret is made. The ML-KEM-768 pair would lengthen the client link by about 1,600 characters, for a benefit that applies only if the client string leaks and a quantum computer exists.

> [!NOTE]
> The field cannot be left empty. To disable VLESS Encryption, it must be set to `"none"`.
>
> With VLESS Encryption enabled, the client needs a version of Xray from August 2025 or later, and `fallbacks` cannot be used.

### `streamSettings`

Manual: [Transport](https://xtls.github.io/en/config/transport.html). Frame 1.5.

`streamSettings` configures the transport of the link. Both ends must be configured compatibly, so the client link carries the matching values.

| Layer              | Fields                                           | Jerry writes                                              |
| ------------------ | ------------------------------------------------ | --------------------------------------------------------- |
| Transport method   | `method` and the settings object of the method   | Nothing. The default, `raw`, applies: plain TCP.          |
| Transport security | `security` and the settings object of the security | `reality`, with `realitySettings`.                      |
| Extra settings     | `finalmask`, `sockopt`                           | `sockopt` with one field. `finalmask` is not written.     |

#### `security`

- **Value:** `reality`
- **Source:** fixed
- **Frame:** 1.5.3

The transport security of the link. REALITY is a modified form of TLS 1.3 in which the server answers a client's hello the way a real website, the *target*, would answer it. Compared with standard TLS in a direct topology, it has three advantages:

1. **No domain name and no certificate.** Standard TLS requires a domain name and a certificate issued for it. REALITY requires neither.
2. **Resistance to active probing.** A connection that fails REALITY's authentication, such as a probe sent by a censor, is forwarded to the target, and the prober receives the genuine site's response. With standard TLS, the operator has to build and maintain a decoy website for the same effect.
3. **Blending in.** The handshake presents the server name and the handshake characteristics of the target. If the target is a widely used website, the connection resembles the large volume of ordinary traffic to that site.

Traffic analysis of packet sizes and timing is outside the scope of REALITY. The Vision flow control addresses it (see [`flow`](#flow)).

The client link carries the same choice as `security=reality`. Jerry always writes the parameter, because the share link standard defaults it to `none` when it is absent.

#### `realitySettings`

Frame 1.5.4. The server examines every incoming hello: it must be TLS 1.3, its server name must be on `serverNames`, the token hidden in its session ID must open with a key derived from `privateKey`, and the short ID inside the token must be on `shortIds`. A connection that passes every check is accepted. A connection that fails any check is forwarded to `target`.

Jerry writes four of the object's server-side fields.

##### `target`

- **Value:** `<DECOY DOMAIN>:443`
- **Source:** user input, with the fixed port `443`
- **Frame:** 1.5.4.2

The website that REALITY imitates. The field is required. The server uses the target in two ways: it forwards connections that fail authentication to it, and for connections that pass, it observes how the target answers the client's hello and answers its own client with the same handshake parameters.

The same domain is written into `serverNames` and travels to the client in the link. The `target` field itself exists only on the server.

> [!WARNING]
> **Choosing the decoy domain.** The choice affects how well the server blends in, and Jerry V1 does not verify it.
>
> - **Prefer a site in the server's own network.** The manual's best practice is a site in the same [autonomous system](https://www.cloudflare.com/learning/network-layer/what-is-an-autonomous-system/) (ASN) as the server, so that the server name and the server's IP address plausibly belong together. [RIPEstat](https://stat.ripe.net/) shows the ASN of an IP address.
> - **Avoid a site behind a CDN.** Unauthenticated connections are forwarded to the target, so the server would act as a relay to that CDN for anyone, at the cost of its own bandwidth. The manual offers rate limiting for this case and states that the rate limiting is itself a fingerprint.
> - **Consider avoiding a site that publishes an ECH configuration.** Browsers that support Encrypted Client Hello no longer show such a site's name in cleartext, while REALITY's client does. `dig +short HTTPS <domain>` shows an `ech=` parameter when a site publishes one. This is not a documented detection method, and whether a censor uses it has not been verified.
>
> `xray tls ping <domain>` shows how a candidate site answers a TLS handshake.

##### `serverNames`

- **Value:** `["<DECOY DOMAIN>"]`
- **Source:** the same user input as `target`, without the port
- **Frame:** 1.5.4.4

The list of server names that the server accepts in a client's hello. The field is required. The name the client sends must match an entry exactly, and wildcards are not supported. A hello with any other name is forwarded to the target before its token is examined.

One name is sufficient: the list is not transmitted, and Jerry's client uses a single name.

The client link carries the name as `sni`. Jerry always writes the parameter. If it is absent, the share link standard falls back to the server's address, which for Jerry is an IP address, and the connection would fail the name check.

##### `privateKey`

- **Value:** the private key printed by `xray x25519`
- **Source:** generated, one key pair for each server
- **Frame:** 1.5.4.5

The server's X25519 private key. The matching public key is given to the client in advance. Each side combines its own key with the other side's key in an X25519 key exchange, and both derive the same authentication key. The client seals the token in its hello with that key, and the server places a message authentication code made with it in the temporary certificate it answers with. In this way each side authenticates the other, and the server needs no certificate of its own.

`xray x25519` prints three lines. Jerry uses two of them:

| Output line            | Destination                                  |
| ---------------------- | -------------------------------------------- |
| `PrivateKey`           | This field, on the server only.              |
| `Password (PublicKey)` | The client link, as the `pbk` parameter.     |

> [!CAUTION]
> **The client link is a credential.** A party that holds the public key, an accepted server name and a short ID can complete REALITY's authentication, and the link carries all three. Do not share the link, and do not paste it into online QR code generators or URI parsers.

##### `shortIds`

- **Value:** a list with one short ID of 16 hexadecimal characters
- **Source:** generated with `openssl rand -hex 8`
- **Frame:** 1.5.4.9

The list of short IDs that the server accepts. The field is required, and Xray refuses a configuration in which the list is empty. The client places its short ID in the sealed token of its hello. A client whose ID is not on the list is forwarded to the target.

- **Why one ID:** Jerry V1 serves one user. With several users, one ID for each user allows a single client to be removed without affecting the others.
- **Why random and of full length:** a random 8-byte value cannot be guessed.
- **Why not the empty string:** a list that contains `""` accepts a client without a short ID. Every holder of the public key would then pass, and the check would add nothing.

The client link carries the ID as `sid`. Jerry always writes the parameter, because the share link standard permits an empty `sid`, which this server would not accept.

#### `sockopt`

- **Value:** `{ "tcpcongestion": "bbr" }`
- **Source:** fixed
- **Frame:** 1.5.6

`sockopt` is Xray's interface to the kernel's socket options. Jerry writes one option on the inbound: the TCP congestion control algorithm.

- **Why `bbr`:** the congestion control algorithm determines how fast the server sends. The usual default on Linux, `cubic`, interprets packet loss as congestion and reduces its sending rate. A proxy server is typically reached over a long international path, on which packets are also lost for other reasons. `bbr` derives its rate from the bandwidth and round-trip time it measures, so it keeps its rate better on such a path. The manual marks `bbr` as recommended.
- **Why as a socket option:** it applies to Xray's own sockets on this inbound. The system-wide default is left unchanged.
- **Why on the inbound:** for a download the server is the sender, and it sends to the client over the inbound's connections.

> [!NOTE]
> `tcpcongestion` is supported on Linux only. If the kernel cannot provide `bbr`, Xray logs the failed call at the info level and continues with the system default. The failure is safe, but it is easy to miss.
>
> The manual spells the key `tcpcongestion`, and the release source declares it as `tcpCongestion`. Xray reads its configuration with Go's standard JSON decoder, which matches keys without regard to case, so both spellings are accepted.

### `sniffing`

Manual: [SniffingObject](https://xtls.github.io/en/config/inbound.html#sniffingobject). Frame 1.7.

The client states the destination of each connection in the VLESS header, as a domain name or as an IP address. When it is an IP address, the client's device has already performed the DNS lookup, with a resolver the server did not choose.

Sniffing lets the server perform the lookup itself. It reads the first bytes the client sends through the tunnel, which normally contain the destination name: the SNI of a TLS Client Hello, or the `Host` header of an HTTP request. When the destination is an IP address and a name can be read, sniffing replaces the destination with the name. Only the destination changes. The data is not modified.

| Outcome                                              | Destination after sniffing                           |
| ---------------------------------------------------- | ---------------------------------------------------- |
| A name is read, and it is not on the exclusion list. | The name. The server performs the lookup.            |
| A name is read, and it is on the exclusion list.     | Unchanged: the IP address that the client sent.      |
| No name can be read.                                 | Unchanged: the IP address that the client sent.      |

#### `enabled`

- **Value:** `true`
- **Source:** fixed
- **Frame:** 1.7.1

Enables sniffing on the inbound. The field must be written, because sniffing is off when it is absent.

#### `destOverride`

- **Value:** `["http", "tls", "quic"]`
- **Source:** fixed
- **Frame:** 1.7.2

The traffic types for which sniffing replaces the destination. Xray sniffs only the listed types, so the field must be written: with an absent or empty list, no destination is replaced.

| Value  | Where the name is read from                                        |
| ------ | ------------------------------------------------------------------ |
| `http` | The `Host` header of a plain HTTP request.                         |
| `tls`  | The SNI of a TLS Client Hello.                                     |
| `quic` | The SNI of the TLS Client Hello at the start of a QUIC connection. |

`quic` is expected to remain unused, because the Vision flow keeps QUIC out of the tunnel on a client built on Xray-core (see [`flow`](#flow)). It is listed nevertheless, because that behaviour is decided on the client, which Jerry does not control: the flow can be changed there, and a client application built on another core may treat the same flow value differently. With `quic` listed, such connections receive the same server-side lookup as the others.

#### `domainsExcluded`

- **Value:** the three names from the manual's example, followed by the ECH cover names
- **Source:** fixed names, plus the rows of `starter_config/ech_cover_names.csv`
- **Frame:** 1.7.4

A list of domain names for which sniffing does not replace the destination. Sniffing still reads the name of every connection. The name is then compared with this list, and on a match the destination remains the IP address that the client sent.

The replacement is correct only when the name that sniffing read is the real destination. The list holds the names for which that is not the case, or for which the replacement is known to cause problems:

- **ECH cover names.** With Encrypted Client Hello, the real name is encrypted inside the Client Hello, and the readable SNI is a cover name shared by many sites. For sites on Cloudflare it is `cloudflare-ech.com`. Replacing the destination would direct the connection to the cover name's address, while the IP address in the VLESS header is the only information that identifies the real site. Each cover name must therefore be listed. An entry has the form `<form>:<name>`, for example `domain:cloudflare-ech.com`.
- **The manual's three entries.** According to the manual, such entries may solve issues with iOS push notifications, Mijia smart home devices and voice chat in certain games. The manual does not explain the cause. They are included as a precaution.

An excluded connection is proxied to the IP address that the client sent, and the server performs no lookup for it. Freedom's `finalRules` still checks that address.

> [!NOTE]
> In V1 the list is static. The names are written into the configuration when it is built, and nothing updates them afterwards. When the list file changes, the configuration must be built again and replaced on the server.
>
> An entry removes the server-side lookup for every name it matches, so an incorrect entry is not harmless.

## `outbounds`

Manual: [Outbound](https://xtls.github.io/en/config/outbound.html), [Freedom](https://xtls.github.io/en/config/outbounds/freedom.html). Frames 2.1 to 2.1.6.

An outbound is the end of a link on which a node opens connections. Jerry writes one outbound, Freedom, which is the server's way out to the open internet.

> [!WARNING]
> **The order of `outbounds` matters.** The first outbound is the default, used whenever no routing rule selects another. Jerry's configuration has no routing rules, so every connection leaves through Freedom. An outbound that is added later must come after Freedom, or it becomes the default.

### `protocol`

- **Value:** `freedom`
- **Source:** fixed
- **Frame:** 2.1.2

The protocol of the outbound. Freedom connects directly to the destination and relays data in both directions. On the server this is the last link of the chain: the traffic has already passed through the tunnel, and the server forwards it to the open internet.

### `settings`

Frame 2.1.3. Jerry writes one field of Freedom's `settings`.

#### `finalRules`

- **Value:** two block rules
- **Source:** fixed
- **Frame:** 2.1.3.4

A list of allow and block rules that Freedom checks on the destination IP address at the moment it connects. It is the last checkpoint before traffic leaves the server. The list is read from the top, and the first rule that matches decides. When no rule matches, Freedom's built-in default applies.

| Field    | Rule 1         | Rule 2              | Meaning                                                                                                      |
| -------- | -------------- | ------------------- | ------------------------------------------------------------------------------------------------------------ |
| `action` | `"block"`      | `"block"`           | What happens when the rule matches: `allow` or `block`.                                                      |
| `ip`     | `["geoip:ir"]` | `["0.0.0.0", "::"]` | The destination IP addresses the rule covers.                                                                |
| `delay`  | not written    | `0`                 | The number of seconds a blocked connection is held before it is closed. The default is a random 30 to 90 seconds. |

The fields `network`, `port` and `logLevel` are not written in either rule, so each rule covers TCP and UDP on all ports, and a block is logged at the info level.

**Rule 1: destinations in Iran.**

- **Purpose:** the server does not open connections to destinations inside Iran. Such a connection would expose the server's IP address to networks inside the country.
- **Coverage:** the rule applies to TCP and UDP. According to the manual, `finalRules` is matched for every UDP packet, on sending and on receiving, so a UDP flow that starts at a destination abroad and later sends packets to a peer in Iran is still refused. The rule is not redundant for UDP: Vision blocks only UDP to port 443 on the client, and all other UDP traffic reaches Freedom.
- **`delay`:** not written. Matches are expected to be rare, and the default hold limits how quickly a refused destination can be retried.
- **Requirement:** `geoip:ir` is read from the file `geoip.dat`, which is part of every Xray release package and must be present in Xray's resource directory on the server. Nothing in this configuration refreshes the file while Xray runs.

**Rule 2: names blocked by the resolver.**

- **Purpose:** a resolver that blocks a name commonly answers with the unspecified address, `0.0.0.0` or `::`. Freedom's built-in default already refuses that address, but only after the default hold. This rule matches first and sets `delay` to `0`, so the connection is closed at once and the application does not wait.
- **Effect:** the rule does not add a block. Without it, the same connection is still refused. It only removes the wait.

Further behaviour, from the manual and the release source:

- **Resolved names:** when the destination is a name, Freedom resolves it first and checks every address it received. One blocked address blocks the request.
- **The built-in default:** for connections that arrive through a proxy inbound such as VLESS, private and reserved IP addresses are blocked and all others are allowed. It applies with or without `finalRules`.
- **Limitation:** if the outbound has `sockopt.dialerProxy` set, neither `finalRules` nor the built-in default is applied. Jerry does not set it.

> [!NOTE]
> The next Xray release renames this field to `firewall`. See [Pending upstream changes](#pending-upstream-changes).

### `streamSettings`

Frame 2.1.5. On Freedom the other end of the link is an ordinary destination on the open internet, with which nothing is agreed, so the transport method and the transport security do not apply. Jerry writes `sockopt` only.

#### `sockopt`

- **Value:** `{ "domainStrategy": "ForceIPv4v6" }`
- **Source:** fixed
- **Frame:** 2.1.5.1

`domainStrategy` determines how Freedom obtains an IP address when the destination is a domain name: who performs the lookup, which address family is requested, and what happens when the lookup fails. It does not act on a destination that is already an IP address.

- **Why `Force`:** the design is that the server resolves names through the resolver the user chose. With `Force`, a name is resolved by Xray's `dns` module or the connection is not established. With `Use`, a failed lookup would fall back to the operating system's resolver, which is whatever the hosting provider configured, and nothing would indicate that this had happened. With the default, `AsIs`, the operating system's resolver would be used for every lookup.
- **Why `IPv4v6`:** IPv4 is requested first, and IPv6 only for a name that has no IPv4 address. A server may have no working IPv6 connectivity, and refusing IPv6 altogether would break names that have only IPv6 addresses.
- **The cost:** while the `dns` module cannot obtain an answer, every connection whose destination is a name fails.

`Force` disables only the fallback to the operating system's resolver. Failover between the servers configured in the `dns` module is unaffected.

## `dns`

Manual: [DNS](https://xtls.github.io/en/config/dns.html). Frames 3.1 to 3.3.

The `dns` module is Xray's built-in resolver. It acts only when another part of the configuration asks it. In Jerry's configuration one part does: Freedom, before it connects to a destination that is a name.

```text
inbound    sniffing reads the name from the client's first bytes and sets it as the destination
Freedom    asks the dns module for the name, checks the addresses against finalRules, and connects
```

A destination that is an IP address needs no lookup. Answers are cached by default.

### `servers`

- **Value:** two entries for one NextDNS profile: DNS over HTTPS first, DNS over QUIC second
- **Source:** built from the user's NextDNS profile ID
- **Frame:** 3.3

```jsonc
"servers": [
  "https+local://dns.nextdns.io/<NEXTDNS PROFILE ID>",
  "quic+local://<NEXTDNS PROFILE ID>.dns.nextdns.io"
]
```

The list of resolvers the module may ask. They are asked in order: the second entry is asked only when the first gives no usable answer. According to the manual, a server is given 4 seconds by default before it counts as failed.

- **Why an encrypted resolver chosen by the user:** domain names are resolved on the server, over an encrypted transport, by a service the user selected and can configure, for example with block lists.
- **Why two entries for one profile:** the second entry is a reserve for when the first cannot be reached. Both lead to the same profile, so the same block lists apply whichever entry answers.
- **Why the `+local` form:** in this form the query does not pass through routing and the Freedom outbound. Xray sends it directly, which the manual describes as generally suitable for a server. The form also prevents a lookup loop. Both entries name the resolver by a domain name. Without `+local`, the query would leave through Freedom, and Freedom's `Force` strategy would hand the resolver's own name back to this module. With `+local`, according to the manual, the connection is made directly by Xray's core and that name is resolved by the operating system. The server's system resolver must therefore be able to resolve the two NextDNS host names, and it sees them, including the profile ID in the second.
- **Names that the profile blocks:** the resolver is expected to answer such a name with the unspecified address. That counts as an answer, so the second entry is not asked, and Freedom then refuses the connection (see [`finalRules`](#finalrules), rule 2).

> [!WARNING]
> **Both entries depend on one service.** When neither entry answers, no connection to a named destination is established, because Freedom is set to `Force`. Jerry V1 accepts this in exchange for the guarantee that every lookup goes through the chosen resolver. A second service as a reserve is a possible extension (see the [roadmap](v2-roadmap.md)).

## The client link

Jerry does not write a client configuration. It produces a link (URI) in the format of the [VLESS share link standard](https://github.com/XTLS/Xray-core/discussions/716), and the client application builds its own configuration from that link. The client's inbound, its routing and its tags are chosen by the client application.

The link carries the client's end of every value that must match the server:

| Link content            | Value                               | Server field it must match                       |
| ----------------------- | ----------------------------------- | ------------------------------------------------ |
| Server address and port | The user's server address, port `443` | [`port`](#port)                                |
| User ID                 | The generated UUID                  | [`users`](#users)                                |
| `flow`                  | `xtls-rprx-vision`                  | [`flow`](#flow)                                  |
| `encryption`            | The client string of the X25519 pair | [`decryption`](#decryption)                     |
| `type`                  | `tcp`                               | The transport method, `raw`, which the server leaves at its default |
| `security`              | `reality`                           | [`security`](#security)                          |
| `sni`                   | The decoy domain                    | [`serverNames`](#servernames)                    |
| `fp`                    | `chrome`                            | None. It is the TLS fingerprint that the client imitates. |
| `pbk`                   | The REALITY public key              | [`privateKey`](#privatekey)                      |
| `sid`                   | The short ID                        | [`shortIds`](#shortids)                          |

Three parameters are always written, although the standard would allow them to be omitted, because the standard's fallback would produce a link that does not match the server:

- **`type=tcp`:** `tcp` is the former name of the `raw` transport method. The share link standard was not renamed, so the link uses `tcp`. Writing it explicitly keeps the link independent of any application's fallback.
- **`security=reality`:** the standard defaults to `none`.
- **`sni`:** the standard falls back to the server's address, which is an IP address.

`fp` is written because the standard does not allow it to be omitted when `security` is `reality`. `chrome` is the standard's default value. `spx` and `pqv` may be empty according to the standard, and Jerry leaves them out. The link ends with a name for the client application to show, `#Jerry`.

## Fields left at their defaults

The design depends on the following defaults. Each of these fields must remain unwritten, or keep the value shown, for the configuration to behave as described.

| Field                                                         | Default            | Why it matters                                                                                                                         |
| ------------------------------------------------------------- | ------------------ | -------------------------------------------------------------------------------------------------------------------------------------- |
| `inbounds[].listen`                                           | `0.0.0.0`          | Xray accepts connections on every address the server holds. On a server that holds many addresses, pin `listen` to one address. Frame 1.1. |
| `settings.fallbacks`                                          | none               | Cannot be combined with VLESS Encryption. REALITY forwards failed connections to the target instead. Frame 1.4.4.                      |
| `streamSettings.method`                                       | `raw`              | The topology is a direct connection, so no additional transport layer is used. The client link names it `type=tcp`. Frame 1.5.1.       |
| `streamSettings.finalmask`                                    | `{}`               | No mask is needed: REALITY presents the connection as ordinary TLS 1.3, and Vision addresses traffic patterns. A mask that adds or re-encodes bytes would defeat REALITY's imitation. Frame 1.5.5. |
| `realitySettings.limitFallbackUpload`, `limitFallbackDownload` | no limit          | The manual states that fallback rate limiting is itself a fingerprint. Without it, a target on a CDN exposes the server to relay abuse (see [`target`](#target)). Frames 1.5.4.11 and 1.5.4.12. |
| `sniffing.metadataOnly`                                       | `false`            | With `true`, sniffing would not read the data, no name would be recovered, and the server would perform no lookup. Frame 1.7.3.        |
| `sniffing.routeOnly`                                          | `false`            | With `true`, the destination would not be replaced by the name, and the lookup made on the client's device would stand. Frame 1.7.6.   |
| `routing`                                                     | absent             | With no routing rules, every connection takes the first outbound, Freedom.                                                             |
| `dns.disableFallback`                                         | `false`            | Both `servers` entries are plain strings and therefore count as fallback servers. With `true`, neither would be asked.                 |
| `dns.queryStrategy`                                           | `UseIP`            | The setting is combined with `sockopt.domainStrategy` as an intersection. The default places no restriction on it.                     |

## Troubleshooting

Replacing the destination with the sniffed name can break some connections, because the server connects to the address that its own lookup returns, which can differ from the address the client's device had. The manual names Tor Browser as one such case.

If a service fails only when it is used through a server that runs this configuration:

1. Add `"routeOnly": true` to the `sniffing` object in the server's configuration and restart Xray.
2. If the problem disappears, the replacement was the cause. Add the service's name to `domainsExcluded` and remove the `routeOnly` line again.

To check a configuration file for errors without starting Xray, use `xray run -test -c <file>`.

## Pending upstream changes

Xray's `main` branch contains changes that are not part of `v26.11.9` (commit `7daa8e4` of 2026-11-18, pull request 7281). They take effect with the next release:

| Change on `main`                                                                 | Effect on this configuration                                                        |
| -------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| Freedom's `finalRules` is renamed `firewall`. The old name remains as a deprecated alias. | The key must be renamed. The two rules stay the same.                      |
| Freedom's `proxyProtocol` setting moves to a `proxy-protocol` mask in `finalmask`. | None. Jerry writes neither.                                                       |
| The `blackhole` outbound is deprecated.                                          | None. Jerry does not use it.                                                        |

The other differences found between `v26.11.9` and `main` in Xray's configuration code (multiplexing options of client-side outbounds, and an internal reorganisation of the code that parses the VLESS Encryption string) do not change any field that Jerry writes. This comparison was made on 2026-12-15 and must be repeated against the release itself, because `main` can still change.

The steps to take in this repository on that day are listed in the [roadmap](v2-roadmap.md#maintenance-the-next-xray-release).

## Verification status

- **Checked against the release source (2026-12-15):** every key in the complete configuration exists in `infra/conf` at `v26.11.9` (for the spelling of `tcpcongestion`, see its entry). The files that define the VLESS inbound fields, the REALITY settings, the socket options, the sniffing object and the DNS object have identical field lists at `v26.11.9` and on `main`.
- **Checked against the manual:** the behaviour described in each entry, during the review of 2026-12-03 to 2026-12-14.
- **Checked with Xray `v26.11.9` on one machine (2026-12-17):** `xray run -test` accepts the configuration that Jerry writes. In a second test, a client configuration built from the values of the link alone connected to a server that ran Jerry's configuration, with a local TLS 1.3 server in place of the decoy site. The server accepted the client's requests, which shows that the user ID, the flow, the VLESS Encryption pair, the REALITY key pair, the short ID and the server name of the two sides match. A request to a private address was refused by the built-in default of `finalRules`, and a TCP request to an address in Iran was blocked by rule 1. The test environment had no route to public addresses, so a complete exchange with a public site was not observed.
- **Not yet verified on a running server:**
  - that NextDNS answers a blocked name with `0.0.0.0`, and that the connection is then closed at once by rule 2;
  - that a UDP flow whose later packets go to an Iranian address is blocked by rule 1;
  - that the first lookup on a fresh server succeeds through the first `servers` entry, and that the second entry answers when the first is unreachable;
  - that `bbr` is in effect on the inbound's connections.

The first three tests are part of the version 1 checklist in [`dev_notes.md`](../dev_notes.md). Confirming `bbr` is planned for version 2 (see the [roadmap](v2-roadmap.md)).
