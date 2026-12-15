from pathlib import Path


def stub_exlist_builder(file_path: Path, manual_list: list[str]) -> list[str]:
    # Stub: returns the manual's names only. The names from the CSV come later.
    return manual_list
    

# Server + Client Declared Values

# inbound

LST_PORT: int = 443
S_IN_PROT: str = 'vless'
FLOW: str = 'xtls-rprx-vision'
SECURITY: str = 'reality'
TRG_PORT: int = 443
TCP_CONGESTION: str = 'bbr'
SNF_ENABLED: bool = True
SNF_DST_OV: list[str] = ["http", "tls", "quic"]

DEF_EX_LST: list[str] = ["courier.push.apple.com", "Mijia Cloud", "dlg.io.mi.com"]
INB_DOM_EX_LST: list[str] = stub_exlist_builder(x,y)


# outbound
OUT_PROT: str = 'freedom'

##Freedom FireWall (Freedom finalRules)
FRW_ACTION: str = 'block'                        # both rules, using the new name
FRW_IP: list[str] = ["geoip:ir"]                 # rule 1, the Iran guard
FRW_IP_BLOCKED: list[str] = ["0.0.0.0", "::"]    # rule 2, names blocked by the resolver
FRW_DELAY_BLOCKED: int = 0                       # rule 2, close at once

OUT_SOC_OPT_DS: str = 'ForceIPv4v6'



# dns



# Server Side Only Declared Values

# inbound


# outbound


# dns

# Client Side Only Declared Values

# inbound



# outbound
TYPE: str = 'tcp'

# routing

# dns