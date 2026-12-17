from dataclasses import dataclass

# What each generator command prints, declared in one place.
#
# If a new version of Xray or OpenSSL prints something else, this is the only file to change.
# The checker (schema_checker.py) and the cooker (gen_value_cooker.py) follow.
#
# Checked against: Xray 26.11.9 , 2026/12/17


# ---- generator commands ----
CMD_UUID: str     = "xray uuid"
CMD_VLESSENC: str = "xray vlessenc"
CMD_X25519: str   = "xray x25519"
CMD_SHORT_ID: str = "openssl rand -hex 8"

CMDS: tuple[str, ...] = (CMD_UUID, CMD_VLESSENC, CMD_X25519, CMD_SHORT_ID)


# ---- labels in the output of xray x25519 ----
LBL_X25519_PRV: str = "PrivateKey"
LBL_X25519_PBK: str = "Password (PublicKey)"

# ---- labels in the output of xray vlessenc ----
# "shell" = VLESS Encryption, the layer inside REALITY (study notes, frame 1.4.3)
LBL_SHELL_AUTHMODE: str = "Authentication: X25519"   # the first line of the block we take
LBL_SHELL_DEC: str      = "decryption"
LBL_SHELL_ENC: str      = "encryption"


# ---- value forms ----
# Regex patterns. The checker wants the whole value to match, not a part of it.
FORM_ANY: str   = r".*"
FORM_UUID: str  = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"   # hex in groups of 8-4-4-4-12
FORM_HEX16: str = r"[0-9a-f]{16}"                                                    # 8 bytes written as hex
FORM_KEY32: str = r"[A-Za-z0-9_-]{43}"                                               # 32 bytes written as base64url, no padding

# The shell strings, as xray vlessenc prints them for the X25519 pair.
# The pair of the ML-KEM-768 block ends in a longer key, so it cannot pass as this form.
FORM_SHELL_DEC: str = rf"mlkem768x25519plus\.native\.600s\.{FORM_KEY32}"
FORM_SHELL_ENC: str = rf"mlkem768x25519plus\.native\.0rtt\.{FORM_KEY32}"


@dataclass(frozen=True, slots=True)
class LineSchema:
    # One line of an output:  <start><value><end>
    what: str               # what the line holds, for error messages
    start: str = ""         # the line must start with this text
    value: str = FORM_ANY   # what sits between start and end must have this form
    end: str = ""           # the line must end with this text


@dataclass(frozen=True, slots=True)
class CmdSchema:
    command: str                    # the command, for error messages
    lines: tuple[LineSchema, ...]   # one entry per line the command prints, in order. Empty lines are not counted.
    sample: str                     # a real output, shown in error messages. Throwaway values, never used on a server.


# The number after each line = its index in the list the checker gives back.

UUID_SCHEMA: CmdSchema = CmdSchema(
    command=CMD_UUID,
    lines=(
        LineSchema(what="the UUID", value=FORM_UUID),                                                           # 0
    ),
    sample="650fc087-058b-437d-af8a-467760f219d3",
)

SHORT_ID_SCHEMA: CmdSchema = CmdSchema(
    command=CMD_SHORT_ID,
    lines=(
        LineSchema(what="the short ID", value=FORM_HEX16),                                                      # 0
    ),
    sample="49d9bf04c5eb970b",
)

X25519_SCHEMA: CmdSchema = CmdSchema(
    command=CMD_X25519,
    lines=(
        LineSchema(what="REALITY private key", start=f"{LBL_X25519_PRV}: ", value=FORM_KEY32),                  # 0
        LineSchema(what="REALITY public key",  start=f"{LBL_X25519_PBK}: ", value=FORM_KEY32),                  # 1
        LineSchema(what="hash, not used",      start="Hash32: "),                                               # 2
    ),
    sample=(
        "PrivateKey: sLme5-YOe8w8cHD3e7CWoblsJ891-5kaBMhjGnxvTHk\n"
        "Password (PublicKey): GvlHfjTGSeeF8y2T2AvrUXNh5Li-2mcFdZBHdTNgPmg\n"
        "Hash32: zpwnVoB2HKiDAJmqcYTvA2y-SVqJSYiF6FsKN9Z3ElI"
    ),
)

VLESSENC_SCHEMA: CmdSchema = CmdSchema(
    command=CMD_VLESSENC,
    lines=(
        LineSchema(what="notice, not used"),                                                                    # 0
        LineSchema(what="marker of the X25519 block", start=LBL_SHELL_AUTHMODE),                                # 1
        LineSchema(what="shell server string", start=f'"{LBL_SHELL_DEC}": "', value=FORM_SHELL_DEC, end='"'),   # 2
        LineSchema(what="shell client string", start=f'"{LBL_SHELL_ENC}": "', value=FORM_SHELL_ENC, end='"'),   # 3
        LineSchema(what="marker of the ML-KEM-768 block, not used"),                                            # 4
        LineSchema(what="ML-KEM-768 server string, not used"),                                                  # 5
        LineSchema(what="ML-KEM-768 client string, not used"),                                                  # 6
    ),
    sample=(
        "Choose one Authentication to use, do not mix them. Ephemeral key exchange is Post-Quantum safe anyway.\n"
        "\n"
        "Authentication: X25519, not Post-Quantum\n"
        '"decryption": "mlkem768x25519plus.native.600s.mKdspvis77KNmHYlu_JjBqd9UjVZIyvU3K9RJQC2aW4"\n'
        '"encryption": "mlkem768x25519plus.native.0rtt.1W5Xb7Jp8p2v_tKTTAXetBJblrsx_QS_3cXM_wtjmz4"\n'
        "\n"
        "Authentication: ML-KEM-768, Post-Quantum\n"
        '"decryption": "mlkem768x25519plus.native.600s.pgWjY-sKQFreb-6zFZtGK9TWephJn...(shortened)"\n'
        '"encryption": "mlkem768x25519plus.native.0rtt.N4OGwxmQoNyy7AI3eLpeebmhrPeZH...(shortened)"'
    ),
)


SCHEMAS: tuple[CmdSchema, ...] = (UUID_SCHEMA, SHORT_ID_SCHEMA, X25519_SCHEMA, VLESSENC_SCHEMA)
