"""The JSON keys of the Xray server config that Jerry writes, and the parameter names of the client link.

One class for each JSON object. Usage: kc.<Class>.<KEY>, for example kc.Inbound.PORT.

The number after a key is its frame in notes/xray-study-notes.md.
"""

from enum import StrEnum


# ==================== Top level ====================

class Outer(StrEnum):
    INBOUNDS = "inbounds"     # 1
    OUTBOUNDS = "outbounds"   # 2
    DNS = "dns"               # 3


# ==================== 1. inbounds ====================

# One item of "inbounds"
class Inbound(StrEnum):
    PORT = "port"                        # 1.2
    PROTOCOL = "protocol"                # 1.3
    SETTINGS = "settings"                # 1.4
    STREAM_SETTINGS = "streamSettings"   # 1.5
    SNIFFING = "sniffing"                # 1.7


# 1.4 "settings" of the VLESS inbound
class VlessSettings(StrEnum):
    USERS = "users"             # 1.4.1
    FLOW = "flow"               # 1.4.2
    DECRYPTION = "decryption"   # 1.4.3


# One item of "users"
class User(StrEnum):
    ID = "id"   # 1.4.1


# 1.5 and 2.1.5 "streamSettings". The same object on an inbound and on an outbound.
class StreamSettings(StrEnum):
    SECURITY = "security"                  # 1.5.3
    REALITY_SETTINGS = "realitySettings"   # 1.5.4
    SOCKOPT = "sockopt"                    # 1.5.6 and 2.1.5.1


# 1.5.4 "realitySettings"
class RealitySettings(StrEnum):
    TARGET = "target"               # 1.5.4.2
    SERVER_NAMES = "serverNames"    # 1.5.4.4
    PRIVATE_KEY = "privateKey"      # 1.5.4.5
    SHORT_IDS = "shortIds"          # 1.5.4.9


# 1.5.6 and 2.1.5.1 "sockopt". The same object on an inbound and on an outbound.
class Sockopt(StrEnum):
    TCP_CONGESTION = "tcpcongestion"     # 1.5.6    inbound. All lowercase, as in the manual.
    DOMAIN_STRATEGY = "domainStrategy"   # 2.1.5.1  Freedom outbound


# 1.7 "sniffing"
class Sniffing(StrEnum):
    ENABLED = "enabled"                    # 1.7.1
    DEST_OVERRIDE = "destOverride"         # 1.7.2
    DOMAINS_EXCLUDED = "domainsExcluded"   # 1.7.4


# ==================== 2. outbounds ====================

# One item of "outbounds". Jerry writes one: Freedom (2.1).
class Outbound(StrEnum):
    PROTOCOL = "protocol"                # 2.1.2
    SETTINGS = "settings"                # 2.1.3
    STREAM_SETTINGS = "streamSettings"   # 2.1.5


# 2.1.3 "settings" of the Freedom outbound
class FreedomSettings(StrEnum):
    FINAL_RULES = "finalRules"   # 2.1.3.4  the name in Xray v26.11.9
    FIREWALL = "firewall"        # 2.1.3.4  the name from the next Xray release on.
                                 #          When that release is out, delete FINAL_RULES.


# One rule of "finalRules" (2.1.3.4). The class already uses the new name.
class FireWall(StrEnum):
    ACTION = "action"
    IP = "ip"
    DELAY = "delay"


# ==================== 3. dns ====================

class Dns(StrEnum):
    SERVERS = "servers"   # 3.3


# ==================== Client link (URI) ====================

# Only the parameters whose name differs from the server's key, or that the server does not have.
# "flow" and "security" have the server's names, so the link builder takes them from the classes above.
class URI(StrEnum):
    ENCRYPTION = "encryption"   # the VLESS Encryption client string. The server's key is "decryption" (1.4.3).
    TYPE = "type"               # the transport method. The server leaves "method" out (1.5.1).
    SNI = "sni"                 # the server name, from "serverNames" (1.5.4.4)
    FP = "fp"                   # the TLS fingerprint the client imitates. Client only.
    PBK = "pbk"                 # the public key that belongs to "privateKey" (1.5.4.5)
    SID = "sid"                 # the short ID, from "shortIds" (1.5.4.9)