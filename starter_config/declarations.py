def stub_exlist_builder(file_path:Any, manual_list:list) -> list[str]:
    return
    

# Server + Client Declared Values

# inbound

LST_PORT: int = 443
PROTOCOL: str = 'vless'
FLOW: str = 'xtls-rprx-vision'
SECURITY: str = 'reality'
TRG_PORT: int = 443
TCP_CONGESTION: str = 'bbr'
SNF_ENABLED: bool = True
SNF_DST_OV: list[str] = ["http", "tls", "quic"]

MAN_EX_LST: list[str] = ["courier.push.apple.com", "Mijia Cloud", "dlg.io.mi.com"]
INB_DOM_EX: list[str] = stub_exlist_builder(x,y)


# outbound
OUT_FIR_PROT: str = 'freedom'
FRW_ACTION: str = 'block'             #using the new name
FRW_IP: list[str] = ["geoip:ir"]      #using the new name
OUT_SOC_OPT_DS: str = 'ForceIPv4v6'


# routing

# dns



# Server Side Only Declared Values

# inbound


# outbound

# routing

# dns

# Client Side Only Declared Values

# inbound



# outbound
TYPE: str = 'tcp'

# routing

# dns