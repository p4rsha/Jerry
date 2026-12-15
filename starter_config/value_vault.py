from dataclasses import dataclass
import declarations

#The config values, are categorized into 3 buckets. 
# 1. Declared : Decided by Jerry , read off declarations.py
# 2. User_Input : User provides them, read off SOMEPLACE #TODO
# 3. Generated : Jerry runs command, grabs the answers and stores them.

@dataclass(frozen=True, slots=True)
class Declared:
    # ---- server config and client link ----
    inbound_port: int = declarations.INB_PORT
    inbound_protocol: str = declarations.INB_PROT
    inbound_flow: str = declarations.INB_FLOW
    inbound_security: str = declarations.INB_STR_SEC

    # ---- server config only: inbound ----
    reality_port: int = declarations.REAL_PORT
    inbound_congestion: str = declarations.INB_SO_CONG
    sniffing_enabled: bool = declarations.SNF_ENABLED
    sniffing_dest_override: tuple[str,str,str] = declarations.SNF_DEST_OV   # list, waits
    # sniffing_excluded: list[str] = declarations.SNF_EXLS           # list, waits

    # ---- server config only: outbound (Freedom) ----
    freedom_protocol: str = declarations.FRE_PROT
    freedom_domain_strategy: str = declarations.FRE_SO_DS
    freedom_firewall_action: str = declarations.FRE_FW_ACT
    freedom_firewall1_ip: tuple[str] = declarations.FRE_FW1_IP      # list, waits
    freedom_firewall2_ip: tuple[str,str] = declarations.FRE_FW2_IP      # list, waits
    freedom_firewall2_delay: int = declarations.FRE_FW2_DLY

    # ---- client link only ----
    uri_type: str = declarations.URI_TYPE



@dataclass(frozen=True, slots=True)
class User_Input:
    decoy: str


@dataclass(frozen=True, slots=True)
class Generated:
    uuid: str


# Bring them together here
@dataclass(frozen=True, slots=True)
class Value:

    dec: Declared
    inp: User_Input
    gen: Generated