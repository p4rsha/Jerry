import subprocess
from enum import StrEnum

# ---- generator commands ----
CMD_UUID: str     = "xray uuid"
CMD_VLESSENC: str = "xray vlessenc"
CMD_X25519: str   = "xray x25519"
CMD_SHORT_ID: str = "openssl rand -hex 8"

CMDS: tuple[str, ...] = (CMD_UUID, CMD_VLESSENC, CMD_X25519, CMD_SHORT_ID)

# ---- labels in the output of xray x25519 ----
# If Xray renames one, change it here. The guard and the lookup both follow.
LBL_X25519_PRV: str = "PrivateKey"
LBL_X25519_PBK: str = "Password (PublicKey)"

# ---- labels in the output of xray vlessenc ----
# "shell" = VLESS Encryption, the layer inside REALITY (study notes, frame 1.4.3)
LBL_SHELL_AUTHMODE: str = "Authentication: X25519"   # the first line of the block we take
LBL_SHELL_DEC: str      = "decryption"
LBL_SHELL_ENC: str      = "encryption"


class GenKeys(StrEnum):
    uuid        = 'uuid'           # config: "id"                 link: the user ID, same text

    shell_dec   = 'shell_dec'      # config: "decryption"         the server string
    shell_enc   = 'shell_enc'      # link:   the client string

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


def lines_to_dict(input_command: str, lines: list[str], labels: tuple[str, ...]) -> dict[str,str]:
    # The part that xray x25519 and xray vlessenc share.
    # Takes lines of the shape '<label>: <value>' and gives back {<label>: <value>}.
    # Quotes around a label or a value are removed (vlessenc prints them, x25519 does not).

    #init
    lines_dict: dict[str,str] = {}

    for line in lines:
        out_line_comps: list[str] = line.split(': ', 1)         # for every line, split the label and the value, at the first ': ' only

        # Guard: a line that is not "<label>: <value>"
        if len(out_line_comps) != 2:
            raise ValueError(
                f"{input_command} printed a line that does not follow the expected format '<label>: <value>'.\n"
                "\n"
                f"The line: {line}"
            )

        lines_dict[out_line_comps[0].strip('"')] = out_line_comps[1].strip('"')

    # Guard: check to make sure that all of the labels are in fact inside the dict
    for label in labels:
        if label not in lines_dict:
            raise ValueError(
                f"{input_command} printed no line with the label '{label}'.\n"
                "\n"
                f"Labels found: {list(lines_dict)}\n"
                "\n"
                "Xray may have changed its output. Compare 'xray version' with the version in Jerry's README."
            )

    return lines_dict


def cook_xray_x25519(input_command: str, output:str , private_key_label:str , public_key_label: str) -> dict[str,str]:
    # Output format (sample) as of 2026/12/17 , Xray 26.11.9 : 3 lines

    # PrivateKey: ICp4Txvm5Pl_6hJcRH-fA4jW7A3OaQbXXpuJwsACZE8
    # Password (PublicKey): mfcQOcjw_OHy4pAF78pY6RIdoZYbq3DFl5jL15Otn2o
    # Hash32: 5vsdS6dbemmogMFSMvQZJxjaRUCqODr9Al8qIMK9O6k

    output_lst: list[str] = output.splitlines() # breaks it into 3 lines

    # Guard: the output has its 3 lines
    if len(output_lst) != 3:
        raise ValueError(
            f"{input_command} produced an unexpected output format.\n"
            "\n"
            "Expected 3 lines:\n"
            f"  {private_key_label}: <value>\n"
            f"  {public_key_label}: <value>\n"
            "  Hash32: <value>\n"
            "\n"
            f"Got {len(output_lst)} lines:\n"
            f"{output}"
        )

    return lines_to_dict(input_command, output_lst, (private_key_label, public_key_label))


def cook_xray_vlessenc(input_command: str, output:str , authmode_label:str , dec_label:str , enc_label: str) -> dict[str,str]:
    # Output format (sample) as of 2026/12/17 , Xray 26.11.9 : 9 lines, 2 of them empty

    # Choose one Authentication to use, do not mix them. Ephemeral key exchange is Post-Quantum safe anyway.
    #
    # Authentication: X25519, not Post-Quantum
    # "decryption": "mlkem768x25519plus.native.600s.<the server string>"
    # "encryption": "mlkem768x25519plus.native.0rtt.<the client string>"
    #
    # Authentication: ML-KEM-768, Post-Quantum
    # "decryption": "mlkem768x25519plus.native.600s.<a long string>"
    # "encryption": "mlkem768x25519plus.native.0rtt.<a very long string>"

    output_lst: list[str] = output.splitlines()
    clean_output_lst: list[str] = [line for line in output_lst if line != ""]   # doing this first, so a changed empty line does not shift the indexes

    # After the notice line: the X25519 block. Its marker line, then the pair.
    x25519_block: list[str] = clean_output_lst[1:4]

    # Guard: the block has its 3 lines
    if len(x25519_block) != 3:
        raise ValueError(
            f"{input_command} produced an unexpected output format.\n"
            "\n"
            "Expected, after the notice line:\n"
            f"  {authmode_label}...\n"
            f'  "{dec_label}": "<value>"\n'
            f'  "{enc_label}": "<value>"\n'
            "\n"
            "Got:\n"
            f"{output}"
        )

    # Guard: it is the X25519 block, not the ML-KEM-768 one
    if not x25519_block[0].startswith(authmode_label):
        raise ValueError(
            f"{input_command} did not print the X25519 block where Jerry expects it.\n"
            "\n"
            f"Expected a line that starts with: {authmode_label}\n"
            f"Got: {x25519_block[0]}"
        )

    return lines_to_dict(input_command, x25519_block[1:], (dec_label, enc_label))   # [1:] skips the marker line


def cook_gen_vals(com_outs:dict[str,str]) -> dict[str,str]:
    cooked_gen_vals: dict[str,str] = {}

    # ---- the two that are the whole text ----
    cooked_gen_vals[GenKeys.uuid] = com_outs[CMD_UUID]
    cooked_gen_vals[GenKeys.short_id] = com_outs[CMD_SHORT_ID]

    # ---- xray x25519: REALITY's pair ----
    x25519_dict: dict[str,str] = cook_xray_x25519(CMD_X25519, com_outs[CMD_X25519], LBL_X25519_PRV, LBL_X25519_PBK)

    cooked_gen_vals[GenKeys.reality_prv] = x25519_dict[LBL_X25519_PRV]
    cooked_gen_vals[GenKeys.reality_pbk] = x25519_dict[LBL_X25519_PBK]

    # ---- xray vlessenc: the shell's pair ----
    vlessenc_dict: dict[str,str] = cook_xray_vlessenc(CMD_VLESSENC, com_outs[CMD_VLESSENC], LBL_SHELL_AUTHMODE, LBL_SHELL_DEC, LBL_SHELL_ENC)

    cooked_gen_vals[GenKeys.shell_dec] = vlessenc_dict[LBL_SHELL_DEC]
    cooked_gen_vals[GenKeys.shell_enc] = vlessenc_dict[LBL_SHELL_ENC]

    return cooked_gen_vals


if __name__ == "__main__":
    for key, value in cook_gen_vals(run_and_capture(CMDS)).items():
        print(f"{key}: {value}")
