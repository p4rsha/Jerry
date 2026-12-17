from pathlib import Path
from exclusion_list_cooker import exlist_builder

# The values fixed by Jerry's design. The number after a value is its frame in notes/xray-study-notes.md.

# ==================== Server config and client link ====================
# The two ends have to agree on these, so each one is declared once.

INB_PORT: int = 443                  # 1.2    also the port in the link
INB_PROT: str = "vless"              # 1.3    the client's outbound uses the same
INB_FLOW: str = "xtls-rprx-vision"   # 1.4.2
INB_STR_SEC: str = "reality"         # 1.5.3


# ==================== Server config only ====================

# ---- inbound ----
REAL_PORT: int = 443                                        # 1.5.4.2  appended to the decoy domain
INB_SO_CONG: str = "bbr"                                    # 1.5.6
SNF_ENABLED: bool = True                                    # 1.7.1
SNF_DEST_OV: tuple[str,str,str] = ("http", "tls", "quic")   # 1.7.2

# 1.7.4 "domainsExcluded": the manual's three names, then the names from the CSV.
ECH_COVER_NAMES_PATH: Path = Path(__file__).parent / "ech_cover_names.csv"

SNF_EXLS_MAN: list[str] = ["courier.push.apple.com", "Mijia Cloud", "dlg.io.mi.com"]

SNF_EXLS: tuple[str, ...] = exlist_builder(SNF_EXLS_MAN,ECH_COVER_NAMES_PATH)


# ---- outbound (Freedom) ----
FRE_PROT: str = "freedom"        # 2.1.2
FRE_SO_DS: str = "ForceIPv4v6"   # 2.1.5.1

# 2.1.3.4 "finalRules" (Xray's new name: firewall)
FRE_FW_ACT: str = "block"                            # both rules
FRE_FW1_IP: tuple[str] =     ("geoip:ir",)           # rule 1, destinations in Iran
FRE_FW2_IP: tuple[str,str] = ("0.0.0.0", "::")       # rule 2, names blocked by the resolver
FRE_FW2_DLY: int = 0                                 # rule 2, close at once

# ---- dns ----
# Nothing is declared. The two "servers" entries are built from the user's ID.


# ==================== Client link only ====================

URI_TYPE: str = "tcp"     # 1.5.1  the link's name for the raw transport method
URI_FP: str = "chrome"    # the TLS fingerprint the client imitates. The share link standard demands fp with REALITY; chrome is its default.
URI_NAME: str = "Jerry"   # the name the client application shows for the link