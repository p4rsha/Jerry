import subprocess
from enum import StrEnum

# ---- generator commands ----
CMD_UUID: str     = "xray uuid"
CMD_VLESSENC: str = "xray vlessenc"
CMD_X25519: str   = "xray x25519"
CMD_SHORT_ID: str = "openssl rand -hex 8"

CMDS: tuple[str, ...] = (CMD_UUID, CMD_VLESSENC, CMD_X25519, CMD_SHORT_ID)


class GenKeys(StrEnum):
    uuid        = 'uuid'           # config: "id"                 link: the user ID, same text

    vless_dec   = 'vless_dec'      # config: "decryption"         the server string
    vless_enc   = 'vless_enc'      # link:   the client string

    reality_prv = 'reality_prv'    # config: "privateKey"
    reality_pbk = 'reality_pbk'    # link:   pbk

    short_id    = 'short_id'       # config: "shortIds" (a list)  link: sid, same text



def run_subprocess(command: str) -> str:
    words: list[str] = command.split()   # the list that subprocess expects; also drops stray spaces and \n

    try:
        com_output: subprocess.CompletedProcess[str] = subprocess.run(
            words,
            capture_output=True,   # return the output instead of printing it
            text=True,             # give the output as str, not bytes
            check=True,            # raise subprocess.CalledProcessError if it fails
        )

    except subprocess.CalledProcessError as e:
        print(f"Command failed: {command}")
        print(e.stdout)            # what the program itself said
        print(e.stderr)
        raise                      # same error again, so Jerry stops

    return com_output.stdout.strip()


def run_and_capture(commands: tuple[str, ...]) ->dict[str,str]:
    com_outs: dict[str,str] = {}

    for command in commands:
        com_outs[command] = run_subprocess(command)

    return com_outs


def cook_gen_vals(com_outs:dict[str,str]) -> dict[str,str]:
    cooked_gen_vals: dict[str,str] = {}

    cooked_gen_vals[GenKeys.uuid] = com_outs[CMD_UUID]
    cooked_gen_vals[GenKeys.short_id] = com_outs[CMD_SHORT_ID]

    x25519_split: list[str] = com_outs[CMD_X25519].splitlines()

    if len(x25519_split) != 3:
        raise ValueError(
            f"{CMD_X25519} produced an unexpected output format.\n"
            "\n"
            "Expected 3 lines:\n"
            "  PrivateKey: <value>\n"
            "  Password (PublicKey): <value>\n"
            "  Hash32: <value>\n"
            "\n"
            f"Got {len(x25519_split)}:\n"
            f"{com_outs[CMD_X25519]}"
        )

    x25519_dict: dict[str,str] = {}

    for line in x25519_split:
        key_val: list[str] = line.split(": ")

        x25519_dict[key_val[0]] = key_val[1]


    cooked_gen_vals[GenKeys.reality_prv] = x25519_dict['PrivateKey']
    cooked_gen_vals[GenKeys.reality_pbk] = x25519_dict['Password (PublicKey)']



    return cooked_gen_vals



    

if __name__ == "__main__":
    print(run_and_capture(CMDS))