from enum import StrEnum

# The JSON keys of the server config Jerry writes. One class per JSON object.

# The number after each key is its frame in the README.

# Pattern -> kc.Section.OPTION

# ###### URI Only  ######

class URI(StrEnum):
    TYPE = "type"
    SNI = "sni"
    PBK = "pbk"
    SID = "sid"

# ###### Basic Objects ######

class Outer(StrEnum):
    INBOUNDS = "inbounds"    # 1
    OUTBOUNDS = "outbounds"  # 2
    DNS = "dns"              # 3


# ###### 1. INBOUNDS ######

# One item of "inbounds"
class Inbound(StrEnum):
    PORT = "port"                        # 1.2
    PROTOCOL = "protocol"                # 1.3
    SETTINGS = "settings"                # 1.4
    STREAM_SETTINGS = "streamSettings"   # 1.5
    SNIFFING = "sniffing"                # 1.7


# 1.4 "settings" of the vless inbound
class VlessSettings(StrEnum):
    USERS = "users"            # 1.4.1
    FLOW = "flow"              # 1.4.2
    DECRYPTION = "decryption"  # 1.4.3


# One item of "users"
class User(StrEnum):
    ID = "id"        # 1.4.1


# 1.5 and 2.1.5 "streamSettings". Same object on an inbound and on an outbound.
class StreamSettings(StrEnum):
    SECURITY = "security"                  # 1.5.3
    REALITY_SETTINGS = "realitySettings"   # 1.5.4
    SOCKOPT = "sockopt"                    # 1.5.6 and 2.1.5.1

# 1.5.4 "realitySettings"
class RealitySettings(StrEnum):
    TARGET = "target"                                  # 1.5.4.2
    SERVER_NAMES = "serverNames"                       # 1.5.4.4
    PRIVATE_KEY = "privateKey"                         # 1.5.4.5
    SHORT_IDS = "shortIds"                             # 1.5.4.9


# 1.5.6 and 2.1.5.1 "sockopt". Same object on an inbound and on an outbound.
class Sockopt(StrEnum):
    TCP_CONGESTION = "tcpcongestion"     # 1.5.6    inbound. All lowercase in Xray.
    DOMAIN_STRATEGY = "domainStrategy"   # 2.1.5.1  Freedom outbound


# 1.7 "sniffing"
class Sniffing(StrEnum):
    ENABLED = "enabled"                    # 1.7.1
    DEST_OVERRIDE = "destOverride"         # 1.7.2
    DOMAINS_EXCLUDED = "domainsExcluded"   # 1.7.4
 


# ###### 2. OUTBOUNDS ######

# One item of "outbounds". Used by Freedom (2.1) and Blackhole (2.2).
class Outbound(StrEnum):
    PROTOCOL = "protocol"                # 2.1.2 and 2.2.1
    SETTINGS = "settings"                # 2.1.3 and 2.2.2 (B? on Blackhole)
    TAG = "tag"                          # 2.2.3
    STREAM_SETTINGS = "streamSettings"   # 2.1.5  Freedom only


# 2.1.3 "settings" of the Freedom outbound
class FreedomSettings(StrEnum):
    FINAL_RULES = "finalRules"         # 2.1.3.4  upstream may rename it to "firewall"
# If the changes are applied to realese , replace FINAL_Rules with this
    FIREWALL = "firewall"
    


# One item of "fireWall" (2.1.3.4) #using new naming scheme
class FireWall(StrEnum):
    ACTION = "action"
    IP = "ip"


# ###### 3. DNS ######

class Dns(StrEnum):
    SCRIPT = "script"     # 3.2  B?
    SERVERS = "servers"   # 3.3  the items are plain strings, so no class for them