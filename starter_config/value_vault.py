from dataclasses import dataclass
import declarations
from input_parser import cook_inputs, read_inputs, find_input_file, INPUT_FILE_NAME, CookedKeys
from gen_value_cooker import cook_gen_vals
from command_schemas import GenKeys


# The config values, are categorized into 3 buckets.
# 1. Declared : Decided by Jerry , read off declarations.py
# 2. User_Input : User provides them, read off the input file by input_parser.py
# 3. Generated : Jerry runs command, grabs the answers and stores them.

@dataclass(frozen=True, slots=True)
class Declared:
    # ---- server config and client link ----
    inbound_port: int = declarations.INB_PORT
    inbound_protocol: str = declarations.INB_PROT
    inbound_flow: str = declarations.INB_FLOW
    inbound_security: str = declarations.INB_STR_SEC

    # ---- server config only: inbound ----
    # REAL_PORT: find it in input_parser.py (it cooks the target)

    inbound_congestion: str = declarations.INB_SO_CONG

    sniffing_enabled: bool = declarations.SNF_ENABLED
    sniffing_dest_override: tuple[str,str,str] = declarations.SNF_DEST_OV
    sniffing_excluded: tuple[str,...] = declarations.SNF_EXLS

    # ---- server config only: outbound (Freedom) ----
    freedom_protocol: str = declarations.FRE_PROT
    freedom_domain_strategy: str = declarations.FRE_SO_DS
    freedom_firewall_action: str = declarations.FRE_FW_ACT
    freedom_firewall1_ip: tuple[str] = declarations.FRE_FW1_IP
    freedom_firewall2_ip: tuple[str,str] = declarations.FRE_FW2_IP
    freedom_firewall2_delay: int = declarations.FRE_FW2_DLY

    # ---- client link only ----
    uri_type: str = declarations.URI_TYPE
    uri_fingerprint: str = declarations.URI_FP
    uri_name: str = declarations.URI_NAME


COOKED_INPUTS: dict[str, str] = cook_inputs(read_inputs(find_input_file(INPUT_FILE_NAME)))

@dataclass(frozen=True, slots=True)
class User_Input:
    srv_ip: str = COOKED_INPUTS[CookedKeys.srv_ip]
    target: str = COOKED_INPUTS[CookedKeys.target]

    srv_names: tuple[str] = (COOKED_INPUTS[CookedKeys.srv_names],)

    sni: str = COOKED_INPUTS[CookedKeys.sni]
    dns_doh: str = COOKED_INPUTS[CookedKeys.dns_doh]
    dns_doq: str = COOKED_INPUTS[CookedKeys.dns_doq]



GENERATED_INPUTS: dict[str,str] = cook_gen_vals()

@dataclass(frozen=True, slots=True)
class Generated:
    uuid: str = GENERATED_INPUTS[GenKeys.uuid]

    shell_dec: str = GENERATED_INPUTS[GenKeys.shell_dec]
    shell_enc: str = GENERATED_INPUTS[GenKeys.shell_enc]

    reality_prv: str = GENERATED_INPUTS[GenKeys.reality_prv]
    reality_pbk: str = GENERATED_INPUTS[GenKeys.reality_pbk]

    short_id: str = GENERATED_INPUTS[GenKeys.short_id]                 # link: sid
    short_ids: tuple[str] = (GENERATED_INPUTS[GenKeys.short_id],)      # config: "shortIds", the list form

# Bring them together here
@dataclass(frozen=True, slots=True)
class Value:
    dec: Declared
    inp: User_Input
    gen: Generated


if __name__ == "__main__":
    print(Declared())
    print(User_Input())
    print(Generated())

    print(Value(Declared(), User_Input(), Generated()))
