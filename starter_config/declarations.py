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


# outbound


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