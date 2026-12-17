from dataclasses import dataclass
from enum import StrEnum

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


# ---- the names of the six generated values ----
# A line of a schema that carries one of these names is a line Jerry keeps (see LineSchema.name below).
class GenKeys(StrEnum):
    uuid        = 'uuid'           # config: "id"                 link: the user ID, same text

    shell_dec   = 'shell_dec'      # config: "decryption"         the server string
    shell_enc   = 'shell_enc'      # link:   the client string

    reality_prv = 'reality_prv'    # config: "privateKey"
    reality_pbk = 'reality_pbk'    # link:   pbk

    short_id    = 'short_id'       # config: "shortIds" (a list)  link: sid, same text


# ---- value forms ----
# Regex patterns: what a value must look like. The checker wants the whole value to match, not a part of it.
#
# How to read one:
#   [<characters>]   one character out of this set
#   {<n>}            exactly n times
#   .*               anything, any length
#   \.               a real dot

# Lines Jerry does not use (the notice, the hash, the ML-KEM-768 lines): anything passes.
FORM_ANY: str   = r".*"

# xray uuid should print the UUID: hex in groups of 8-4-4-4-12.
# Used in: the config ("id") and the link (the user ID).
FORM_UUID: str  = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"

# openssl rand -hex 8 should print the short ID: 8 random bytes, 2 hex characters each, so 16.
# Used in: the config ("shortIds") and the link (sid).
FORM_HEX16: str = r"[0-9a-f]{16}"

# xray x25519 should print REALITY's private key and public key: 32 bytes each, written as base64url without padding, so 43 characters.
# Used in: the config ("privateKey") and the link (pbk).
FORM_KEY32: str = r"[A-Za-z0-9_-]{43}"

# xray vlessenc should print the two shell strings of the X25519 pair in this form. Each ends in a key of the shape above.
# The pair of the ML-KEM-768 block ends in a longer key, so it cannot pass as this form.
# Used in: the config ("decryption", the server string) and the link (the client string).
FORM_SHELL_DEC: str = rf"mlkem768x25519plus\.native\.600s\.{FORM_KEY32}"
FORM_SHELL_ENC: str = rf"mlkem768x25519plus\.native\.0rtt\.{FORM_KEY32}"


@dataclass(frozen=True, slots=True)
class LineSchema:
    # One line of an output:  <start><value><end>
    what: str               # what the line holds, for error messages
    start: str = ""         # the line must start with this text
    value: str = FORM_ANY   # what sits between start and end must have this form
    end: str = ""           # the line must end with this text
    name: str = ""          # the GenKeys name of the value on this line. Empty = Jerry does not keep the line.


@dataclass(frozen=True, slots=True)
class CmdSchema:
    command: str                    # the command, for error messages
    lines: tuple[LineSchema, ...]   # one entry per line the command prints, in order. Empty lines are not counted.
    sample: str                     # a real output, shown in error messages. Throwaway values, never used on a server.

    def kept_indexes(self) -> tuple[int, ...]:
        # The indexes of the lines Jerry keeps: the lines that have a name.
        indexes: list[int] = []

        for index in range(len(self.lines)):
            if self.lines[index].name != "":
                indexes.append(index)

        return tuple(indexes)

    def kept_names(self) -> tuple[str, ...]:
        # The names of the lines Jerry keeps, in the same order as kept_indexes().
        names: list[str] = []

        for line in self.lines:
            if line.name != "":
                names.append(line.name)

        return tuple(names)


# The number after each line = its index in the list of lines (the output cut into lines, empty lines removed).
# The label, the form and the name of a value sit on one row, so they cannot drift apart.

UUID_SCHEMA: CmdSchema = CmdSchema(
    command=CMD_UUID,
    lines=(
        LineSchema(what="the UUID", value=FORM_UUID, name=GenKeys.uuid),                                        # 0
    ),
    sample="650fc087-058b-437d-af8a-467760f219d3",
)

SHORT_ID_SCHEMA: CmdSchema = CmdSchema(
    command=CMD_SHORT_ID,
    lines=(
        LineSchema(what="the short ID", value=FORM_HEX16, name=GenKeys.short_id),                               # 0
    ),
    sample="49d9bf04c5eb970b",
)

X25519_SCHEMA: CmdSchema = CmdSchema(
    command=CMD_X25519,
    lines=(
        LineSchema(what="REALITY private key", start=f"{LBL_X25519_PRV}: ", value=FORM_KEY32, name=GenKeys.reality_prv),   # 0
        LineSchema(what="REALITY public key",  start=f"{LBL_X25519_PBK}: ", value=FORM_KEY32, name=GenKeys.reality_pbk),   # 1
        LineSchema(what="hash, not used",      start="Hash32: "),                                                          # 2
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
        LineSchema(what="notice, not used"),                                                                                            # 0
        LineSchema(what="marker of the X25519 block", start=LBL_SHELL_AUTHMODE),                                                        # 1
        LineSchema(what="shell server string", start=f'"{LBL_SHELL_DEC}": "', value=FORM_SHELL_DEC, end='"', name=GenKeys.shell_dec),   # 2
        LineSchema(what="shell client string", start=f'"{LBL_SHELL_ENC}": "', value=FORM_SHELL_ENC, end='"', name=GenKeys.shell_enc),   # 3
        LineSchema(what="marker of the ML-KEM-768 block, not used"),                                                                    # 4
        LineSchema(what="ML-KEM-768 server string, not used"),                                                                          # 5
        LineSchema(what="ML-KEM-768 client string, not used"),                                                                          # 6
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


def check_names() -> None:
    # Guard for this file itself: every name of GenKeys must sit on exactly one line of the schemas.
    # A name on no line would leave a value out. A name on two lines would let one value overwrite the other.

    used: list[str] = []

    for schema in SCHEMAS:
        for name in schema.kept_names():
            used.append(name)

    for key in GenKeys:
        if used.count(key) != 1:
            raise ValueError(
                f"The name '{key}' sits on {used.count(key)} lines of the schemas in command_schemas.py.\n"
                "\n"
                "Every name of GenKeys must sit on exactly one line."
            )

    for name in used:
        if name not in list(GenKeys):
            raise ValueError(
                f"A line of the schemas in command_schemas.py has the name '{name}', which is not in GenKeys."
            )


check_names()   # runs once, when the file is imported
