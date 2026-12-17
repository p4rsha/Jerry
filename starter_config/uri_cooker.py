from urllib.parse import quote, urlencode

import key_chain as kc
from value_vault import Declared, Generated, User_Input, Value

# Builds the client link (URI), in the format of the VLESS share link standard:
# https://github.com/XTLS/Xray-core/discussions/716
#
#   vless://<user ID>@<server address>:<port>?<parameters>#<name>
#
# It only pairs each parameter name with its value from the vault.
# A name that the server configuration uses too comes from the same key in key_chain.py.


def cook_host(srv_ip: str) -> str:
    # The standard wants an IPv6 address in square brackets. Anything else stays as it is.
    if ":" in srv_ip and not srv_ip.startswith("["):
        return f"[{srv_ip}]"

    return srv_ip


def cook_params(val: Value) -> dict[str, str]:
    # The parameters after the "?". Each one has to match the server configuration.
    return {
        kc.URI.ENCRYPTION: val.gen.shell_enc,                  # pairs with "decryption"
        kc.VlessSettings.FLOW: val.dec.inbound_flow,
        kc.URI.TYPE: val.dec.uri_type,                         # always written
        kc.StreamSettings.SECURITY: val.dec.inbound_security,  # always written, the standard's default is none
        kc.URI.SNI: val.inp.sni,                               # always written, the standard's default is the address
        kc.URI.FP: val.dec.uri_fingerprint,                    # the standard demands it with REALITY
        kc.URI.PBK: val.gen.reality_pbk,                       # pairs with "privateKey"
        kc.URI.SID: val.gen.short_id,                          # one of "shortIds"
    }


def cook_uri(val: Value) -> str:
    # The whole link. Every value is escaped the way the standard asks (encodeURIComponent).
    user_id: str = quote(val.gen.uuid, safe="")
    host: str = cook_host(val.inp.srv_ip)
    params: str = urlencode(cook_params(val), quote_via=quote, safe="")
    name: str = quote(val.dec.uri_name, safe="")

    return f"{val.dec.inbound_protocol}://{user_id}@{host}:{val.dec.inbound_port}?{params}#{name}"


if __name__ == "__main__":
    vault: Value = Value(Declared(), User_Input(), Generated())
    print(cook_uri(vault))
