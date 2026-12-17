import json

import key_chain as kc
from value_vault import Declared, Generated, User_Input, Value

# Builds the server configuration.
#
# It only pairs each key from key_chain.py with its value from the vault.
# The shape follows "The complete configuration" in docs/config-reference.md, key for key.


def cook_inbound(val: Value) -> dict[str, object]:
    # 1. One item of "inbounds": VLESS over REALITY, with Vision and VLESS Encryption.
    return {
        kc.Inbound.PORT: val.dec.inbound_port,
        kc.Inbound.PROTOCOL: val.dec.inbound_protocol,

        kc.Inbound.SETTINGS: {
            kc.VlessSettings.USERS: [{kc.User.ID: val.gen.uuid}],
            kc.VlessSettings.FLOW: val.dec.inbound_flow,
            kc.VlessSettings.DECRYPTION: val.gen.shell_dec,
        },

        kc.Inbound.STREAM_SETTINGS: {
            kc.StreamSettings.SECURITY: val.dec.inbound_security,
            kc.StreamSettings.REALITY_SETTINGS: {
                kc.RealitySettings.TARGET: val.inp.target,
                kc.RealitySettings.SERVER_NAMES: val.inp.srv_names,
                kc.RealitySettings.PRIVATE_KEY: val.gen.reality_prv,
                kc.RealitySettings.SHORT_IDS: val.gen.short_ids,
            },
            kc.StreamSettings.SOCKOPT: {
                kc.Sockopt.TCP_CONGESTION: val.dec.inbound_congestion,
            },
        },

        kc.Inbound.SNIFFING: {
            kc.Sniffing.ENABLED: val.dec.sniffing_enabled,
            kc.Sniffing.DEST_OVERRIDE: val.dec.sniffing_dest_override,
            kc.Sniffing.DOMAINS_EXCLUDED: val.dec.sniffing_excluded,
        },
    }


def cook_outbound(val: Value) -> dict[str, object]:
    # 2. One item of "outbounds": Freedom, with the two rules that block.
    return {
        kc.Outbound.PROTOCOL: val.dec.freedom_protocol,

        kc.Outbound.SETTINGS: {
            kc.FreedomSettings.FINAL_RULES: [
                # rule 1: destinations in Iran
                {
                    kc.FireWall.ACTION: val.dec.freedom_firewall_action,
                    kc.FireWall.IP: val.dec.freedom_firewall1_ip,
                },
                # rule 2: names blocked by the resolver
                {
                    kc.FireWall.ACTION: val.dec.freedom_firewall_action,
                    kc.FireWall.IP: val.dec.freedom_firewall2_ip,
                    kc.FireWall.DELAY: val.dec.freedom_firewall2_delay,
                },
            ],
        },

        kc.Outbound.STREAM_SETTINGS: {
            kc.StreamSettings.SOCKOPT: {
                kc.Sockopt.DOMAIN_STRATEGY: val.dec.freedom_domain_strategy,
            },
        },
    }


def cook_dns(val: Value) -> dict[str, object]:
    # 3. "dns": the two entries built from the user's NextDNS profile ID.
    return {
        kc.Dns.SERVERS: [val.inp.dns_doh, val.inp.dns_doq],
    }


def cook_config(val: Value) -> dict[str, object]:
    # The whole configuration, as a dict.
    return {
        kc.Outer.INBOUNDS: [cook_inbound(val)],
        kc.Outer.OUTBOUNDS: [cook_outbound(val)],
        kc.Outer.DNS: cook_dns(val),
    }


def config_to_json(config: dict[str, object]) -> str:
    # The dict as JSON text, ready to be written to config.json. Tuples become JSON lists.
    return json.dumps(config, indent=2)


if __name__ == "__main__":
    vault: Value = Value(Declared(), User_Input(), Generated())
    print(config_to_json(cook_config(vault)))
