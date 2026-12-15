# Roadmap

Version 1 of Jerry is the configuration builder: it produces the Xray server configuration and the matching client link. This document records what is planned or under consideration beyond that, and what has to be done when the next Xray release arrives.

The items for version 2 are ideas collected while version 1 was designed. None of them is a commitment. Each item names the entry of the [configuration reference](config-reference.md), or the frame of the [study notes](../notes/xray-study-notes.md), in which it arose.

## Contents

- [Version 2: server automation](#version-2-server-automation)
- [Version 2: extensions to the configuration](#version-2-extensions-to-the-configuration)
- [Version 2: quality and updates](#version-2-quality-and-updates)
- [Maintenance: the next Xray release](#maintenance-the-next-xray-release)

## Version 2: server automation

In version 2, Jerry runs on the user's own machine and works on the server over SSH. It has two parts:

- **Server setup.** Jerry takes a fresh server and applies basic system administration and security hygiene.
- **The VPN.** Jerry installs Xray, places a configuration on the server, starts Xray and returns the client link.

The user chooses how much of this Jerry does:

| Mode                                  | Jerry needs                            | Jerry returns                                           |
| ------------------------------------- | -------------------------------------- | ------------------------------------------------------- |
| Server setup only                     | A fresh server                         | A set-up server.                                        |
| Setup with the user's own Xray config | The path to that configuration         | A running server. The client link is the user's to build. |
| Setup with Jerry's starter config     | A few answers, typed in or read from a file | A running server and the client link.              |

Jerry builds a client link only for its own starter configuration, whose structure it knows. Deriving a correct link from an arbitrary configuration is out of scope.

Items for the server side:

| Item                                                                                                                                                              | Origin                 |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------- |
| Install Xray on the server, and update it when it is already present.                                                                                             | Frame 1.4.1            |
| Use the public address that the user provides for both the SSH connection and the client link.                                                                   | Frame 1.1              |
| Run the commands that generate values on the server, so that Xray does not have to be installed on the user's machine.                                           | Development notes      |
| Check that TCP port 443 is reachable: inspect the server's firewall, warn when no firewall is active or SSH is unrestricted, and tell the user when the hosting provider's packet filter is the likely cause. | Frame 1.2 |
| Detect a server that holds several IP addresses, and ask the user which address to use for `listen` and for `sendThrough`.                                       | Frames 1.1 and 2.1.1   |
| Confirm that `bbr` is in effect. Find out why Linux can refuse it, have the server setup guard against that, and consider making the option configurable.        | Frame 1.5.6            |
| Confirm that `geoip.dat` is present after the installation, and decide how the file is kept current.                                                             | Frame 2.1.3.4          |

## Version 2: extensions to the configuration

| Item                                                                                                                                                                              | Origin                     |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------- |
| **Several users.** Offer a setup with several users, or add and remove users through the command line, with one short ID and one link for each user. This moves Jerry towards a management panel, which has to be weighed against its purpose, speed. | Frames 1.4.1 and 1.5.4.9 |
| **Choice of the VLESS Encryption pair.** Let the user choose the ML-KEM-768 pair, at the cost of a longer link. Make it mandatory if X25519 can no longer be trusted.            | Frame 1.4.3                |
| **Post-quantum server authentication.** Offer the ML-DSA-65 signature (`mldsa65Seed`), with a warning that the link grows by about 2,600 characters and that the decoy's certificate must exceed 3500 bytes. | Frame 1.5.4.10 |
| **A check of the decoy domain.** Assess whether the decoy plausibly belongs to the server's network, and warn when it is hosted on a CDN. The check rests on plausibility, and its design is open. | Frames 1.5.4.2 and 1.5.4.11 |
| **A current ECH cover name list.** Keep the list up to date on a running server with a scheduled job: the list stays in Jerry's repository, the server downloads it on a schedule, and Xray is restarted to load it. Open questions: whether the job rewrites `domainsExcluded` or the configuration refers to a file in the format of `geosite.dat`, the schedule, the behaviour when the download fails, and the effect of a restart on open connections. | Frame 1.7.4 |
| **Excluded IP addresses.** Let the user declare addresses for `ipsExcluded`. This is an idea only, and it is undecided whether it is a good one.                                  | Frame 1.7.5                |
| **Resolution strategy as an option.** Let the user choose between `AsIs`, `Use` and `Force` for Freedom's `domainStrategy`, with `Use` as a candidate for the default. `Force` requires that the DNS input has been validated, which version 1 does not do. | Frame 2.1.5.1 |
| **A second DNS service as a reserve.** Add a second service after the NextDNS entries, so that name resolution survives an outage of NextDNS. The condition: the first service must answer a blocked name with an address, because any other answer would make Xray ask the second service and defeat the block. | Frame 3.3 |
| **Other resolvers.** Let the user choose a resolver other than NextDNS.                                                                                                           | Frame 3.3                  |
| **A warning about DNS enforcement.** Tell the user during setup that the server resolves every name through the chosen resolver, and what follows when that resolver is unreachable. | Development notes        |
| **A hint for the client.** Recommend in the documentation that the user enables the client application's own direct rule for their region.                                        | Design review              |
| **QR code output.** Print the client link as a QR code. It was removed from the scope of version 1.                                                                               | Earlier README             |

## Version 2: quality and updates

| Item                                                                                                                                                                              | Origin            |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------- |
| **A test suite.** Check the behaviour that the reference states against a running server, automatically. In version 1 these checks are made by hand (see the [development notes](../dev_notes.md)). | Development notes |
| **Update notifications.** Notify the user about new versions of Xray on the server and the client, and possibly update the configuration when a release changes it. This is ambitious, because a release can change the configuration format. | Frame 1.5.4.6 |

## Maintenance: the next Xray release

Jerry V1 is built for Xray `v26.11.9`. The repository states which Xray version the starter configuration is known to work with. When a new version is released, the question is whether anything breaks for the starter configuration:

| Answer                              | Action                                                        |
| ----------------------------------- | ------------------------------------------------------------- |
| Nothing breaks.                     | Move the statement to the new version.                        |
| Something breaks, and there is time. | Fix the configuration, then move the statement.              |
| Something breaks, and there is no time. | Add a warning that the configuration is known to break on that version. |

For the release that follows `v26.11.9`, the following is already known from Xray's `main` branch (see [Pending upstream changes](config-reference.md#pending-upstream-changes) in the reference). First compare the release itself with this list, because `main` can still change. Then:

1. **Code.** In `starter_config/key_chain.py`, remove `FINAL_RULES` and keep `FIREWALL`. The class `FireWall` and the `FRE_FW*` constants in `declarations.py` already use the new name.
2. **Reference.** In `docs/config-reference.md`, rename `finalRules` to `firewall` in the complete configuration, in the entry's heading and in the text. Remove the note at the end of that entry and the first row of the table under "Pending upstream changes". Update the Xray version at the top and under "Verification status".
3. **README.** Rename the key in the configuration block and update the Xray version.
4. **Study notes.** No change. They are a snapshot of `v26.11.9`, and their staged block for this release remains as history.
