# Jerry

Jerry takes a fresh Debian or Ubuntu server to a working Xray-core based VPN as fast as possible.

> [!NOTE]
> **Status: version 1 builds the configuration and the link.** Version 1 is the configuration builder: it produces the [Xray](https://github.com/XTLS/Xray-core) server configuration and the matching client link. Its output is accepted by Xray `v26.11.9` (`xray run -test`), and a client built from the link connected to a server running the configuration in a test on one machine. It has not yet been proven on a live server (see [Verification status](docs/config-reference.md#verification-status)). Automated server setup over SSH is planned for version 2 (see the [roadmap](docs/v2-roadmap.md)).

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

The section above describes where Jerry is headed. The rest of this document describes version 1.

## What version 1 does

From a few answers, Jerry V1 builds two things that belong together:

1. **The server configuration:** a complete Xray configuration file for a VLESS server protected by REALITY.
2. **The client link:** a URI that carries the client's side of the same settings. A client application imports it and connects.

Three parties are involved, and Jerry is two of them:

| Party                   | What it does                                                                                   |
| ----------------------- | ---------------------------------------------------------------------------------------------- |
| Jerry's config builder  | Writes the server configuration.                                                               |
| Jerry's link builder    | Writes the client link from the same set of values.                                            |
| The client application  | Builds its own configuration from the link. Jerry does not write a client configuration.      |

Version 1 does not connect to the server. Installing Xray, placing the configuration on the server and opening the firewall remain manual steps until version 2.

## What Jerry asks for and what it generates

| You provide                    | Used for                                                             |
| ------------------------------ | -------------------------------------------------------------------- |
| The server's public IP address | The client link.                                                     |
| A decoy domain                 | The website that REALITY imitates.                                   |
| Your NextDNS profile ID        | The resolver that the server uses for every domain name it looks up. |

| Jerry generates           | With                  |
| ------------------------- | --------------------- |
| A user ID (UUID)          | `xray uuid`           |
| VLESS Encryption strings  | `xray vlessenc`       |
| A REALITY key pair        | `xray x25519`         |
| A REALITY short ID        | `openssl rand -hex 8` |

Every other value is fixed by the design.

## Requirements

Jerry runs on Linux, including WSL. It needs three programs:

| Program | Version           | Used for                                                        |
| ------- | ----------------- | --------------------------------------------------------------- |
| Python  | 3.13 or newer     | Running Jerry. No Python package has to be installed.           |
| Xray    | `v26.11.9`        | Generating the user ID, the VLESS Encryption strings and the REALITY key pair. Jerry calls it by the plain name `xray`. |
| OpenSSL | any recent version | Generating the short ID.                                       |

Xray has no installer for this purpose. To install it by hand in the places the official install script uses:

1. Download `Xray-linux-64.zip` and `Xray-linux-64.zip.dgst` from the [release page of `v26.11.9`](https://github.com/XTLS/Xray-core/releases/tag/v26.11.9).
2. Compare the SHA-256 of the archive (`sha256sum Xray-linux-64.zip`) with the value in the `.dgst` file.
3. Unpack the archive and install the program and its data files:

   ```bash
   unzip Xray-linux-64.zip -d xray-release
   cd xray-release
   sudo install -m 755 xray /usr/local/bin/xray
   sudo install -d -m 755 /usr/local/share/xray
   sudo install -m 644 geoip.dat geosite.dat /usr/local/share/xray/
   ```

4. Check the result with `xray version`.

## Usage

1. Clone the repository.
2. Copy `starter_config/FILL_ME.json` to `starter_config/dev_inputs.json` and replace the three placeholders with your values. Git ignores the copy, so your values stay out of the repository.
3. Run Jerry from the root of the repository:

   ```bash
   python starter_config/main.py
   ```

4. Jerry writes the server configuration to `output/config.json` and prints the client link in the terminal. Git ignores the `output` folder, because the configuration holds the server's private key.
5. Place `config.json` on the server where Xray reads it (`/usr/local/etc/xray/config.json` with the official install script) and restart Xray. `xray run -test -c <file>` checks a configuration without starting the server.
6. Import the link into a client application.

Every run generates new values. The configuration and the link of one run belong together, and a new run replaces both.

## The configuration Jerry writes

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

What this configuration gives you:

- **Camouflage.** The server speaks VLESS over REALITY. To an observer, and to anyone who probes the server, it answers like the decoy website. The Vision flow control hides the pattern of the TLS handshakes inside the tunnel.
- **Protection of recorded traffic.** VLESS Encryption adds a layer with a post-quantum key exchange, so traffic that is recorded today stays protected on the link between client and server.
- **DNS on the server.** Domain names are resolved on the server, over an encrypted transport, by your own NextDNS profile. The resolver of the client's device and the resolver of the hosting provider are not used for proxied traffic.
- **No connections into Iran.** The server refuses to connect to destinations on the Iran address list (`geoip:ir`), so its IP address is not exposed to networks inside the country.
- **Nothing unnecessary.** A field is written only when Xray's default would not do.

The reason for every value is given in the [configuration reference](docs/config-reference.md).

The configuration is an opinionated design for a direct setup with two nodes, a client and a server. For a server that is harder to block, consider a CDN-fronted design with three nodes. Xray's XHTTP transport is the place to start, and it is outside the scope of Jerry.

## Before you use it

> [!WARNING]
> **Choose the decoy domain with care.** It decides how well the server blends in, and Jerry V1 does not check your choice. Prefer a site in the same network (ASN) as your server, and avoid a site behind a CDN. See [`target`](docs/config-reference.md#target) in the reference.

> [!CAUTION]
> **The client link is a credential.** Whoever holds it can use your server. In the author's words: it goes without saying, but, **DO NOT SELF LEAK YOUR SHIT BY USING ONLINE QR GENERATORS OR URI PARSERS**.

- The server's firewall and the hosting provider's packet filter must allow TCP on port 443.
- Version 1 supports NextDNS as the resolver. A profile ID is required.
- Resolving domain names on the server can break a small number of services. The [troubleshooting](docs/config-reference.md#troubleshooting) section of the reference describes the test and the fix.

## Xray version and sources

- Jerry V1 is built for Xray `v26.11.9`. Xray changes quickly, and a later release can rename or remove a field. The changes already known are listed under [Pending upstream changes](docs/config-reference.md#pending-upstream-changes).
- The documentation was written from the English edition of the [Xray manual](https://xtls.github.io/en/config/) and from translations of the Chinese edition, and the field names were checked against the source code of the release. The manual appears to be written in Chinese first. Where this documentation disagrees with it, trust the [Chinese manual](https://xtls.github.io/config/).
- The manual is also published as a [single text file](https://xtls.github.io/llms-full.txt), which can be given to a language model, as described under "Use AI to configure Xray more reliably" on the manual's configuration page.

## Documentation

| Document                                                 | Content                                                                                           |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| [Configuration reference](docs/config-reference.md)      | Every field Jerry writes: the value, its source and the reason. The client link. Troubleshooting. |
| [Roadmap](docs/v2-roadmap.md)                            | What is planned for version 2, and what to do when the next Xray release arrives.                 |
| [Development notes](dev_notes.md)                        | The checklist of what remains to be done for version 1.                                           |
| [Xray study notes](notes/xray-study-notes.md)            | The author's own notes on Xray, including the fields Jerry does not write. A dated snapshot, not maintained. |

## Project layout

```text
starter_config/
  key_chain.py              The JSON keys of the configuration, one class for each JSON object.
  declarations.py           The values that are fixed by the design.
  input_parser.py           Reads the values the user provides.
  command_schemas.py        Declares what each generator command prints and names the values Jerry takes from it.
  schema_checker.py         Checks the output of each generator command against its declaration.
  gen_value_cooker.py       Runs the generator commands and takes the values out of their output.
  value_vault.py            Holds all values in one place: fixed, provided and generated.
  config_cooker.py          Builds the server configuration from the vault.
  uri_cooker.py             Builds the client link from the vault.
  main.py                   Runs Jerry: writes the configuration file and prints the link.
  exclusion_list_cooker.py  Builds the sniffing exclusion list from the fixed names and the CSV file.
  ech_cover_names.csv       The ECH cover names that sniffing must not act on.
  FILL_ME.json              The template for the values the user provides.
output/                     Where Jerry writes config.json. Created on the first run and ignored by git.
docs/                       The project's documentation.
notes/                      The author's study notes.
dev_notes.md                The version 1 checklist.
```
