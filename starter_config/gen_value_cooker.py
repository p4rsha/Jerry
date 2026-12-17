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



def cook_xray_x25519(input_command: str, output:str , private_key_label:str , public_key_label: str) -> dict[str,str]:
    # Output format (sample) as of 2026/12/17 , version XXXX : 3 lines 

    # PrivateKey: ICp4Txvm5Pl_6hJcRH-fA4jW7A3OaQbXXpuJwsACZE8
    # Password (PublicKey): mfcQOcjw_OHy4pAF78pY6RIdoZYbq3DFl5jL15Otn2o
    # Hash32: 5vsdS6dbemmogMFSMvQZJxjaRUCqODr9Al8qIMK9O6k

    #init
    xray_25519_dict: dict[str,str] = {}

    output_lst: list[str] = output.splitlines() # breaks it into 3 lines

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

    # Guard: a line that is not "<label>: <value>"
    for line in output_lst:
        out_line_comps: list[str] = line.split(': ', 1)         # for every line, split the titles and value

        if len(out_line_comps) != 2:

            raise ValueError(
                f"{input_command} printed a line that does not follow the expected format '<label>: <value>'.\n"
                "\n"
                f"The line: {line}"
            )

    # Guard : Check to make sure that both of the labels are in fact inside the dict 

    for label in (private_key_label, public_key_label):
        if label not in output_lst:
            
            raise ValueError(
                f"{input_command} printed no line with the label '{label}'.\n"
                "\n"
                f"Labels found: {list(x25519_dict)}\n"
                "\n"
                "Xray may have changed its output. Compare 'xray version' with the version in Jerry's README."
            )


    





    return xray_25519_dict
    


    


    #print(out_put_lst)




def cook_gen_vals(com_outs:dict[str,str]) -> dict[str,str]:
    cooked_gen_vals: dict[str,str] = {}

    cooked_gen_vals[GenKeys.uuid] = com_outs[CMD_UUID]
    cooked_gen_vals[GenKeys.short_id] = com_outs[CMD_SHORT_ID]

    x25519_split: list[str] = com_outs[CMD_X25519].splitlines() #


    x25519_dict: dict[str,str] = {}

    for line in x25519_split:
        key_val: list[str] = line.split(": ", 1)   # cut at the first ": " only

        


    # Guard: both labels must be there before we ask for them
    for label in (LBL_X25519_PRV, LBL_X25519_PBK):
        if label not in x25519_dict:

    cooked_gen_vals[GenKeys.reality_prv] = x25519_dict[LBL_X25519_PRV]
    cooked_gen_vals[GenKeys.reality_pbk] = x25519_dict[LBL_X25519_PBK]

    # ---- xray vlessenc: the shell's pair ----
    vlessenc_split: list[str] = com_outs[CMD_VLESSENC].splitlines()
    clean_vlessenc_split: list[str] = [line for line in vlessenc_split if line != ""]   # doing this first, so a changed empty line does not shift the indexes

    # After the notice line: the X25519 block. Its marker line, then the pair.
    vlessenc_x25519: list[str] = clean_vlessenc_split[1:4]

    # Guard: the block has its 3 lines
    if len(vlessenc_x25519) != 3:
        raise ValueError(
            f"{CMD_VLESSENC} produced an unexpected output format.\n"
            "\n"
            "Expected, after the notice line:\n"
            f"  {LBL_SHELL_AUTHMODE}...\n"
            f'  "{LBL_SHELL_DEC}": "<value>"\n'
            f'  "{LBL_SHELL_ENC}": "<value>"\n'
            "\n"
            "Got:\n"
            f"{com_outs[CMD_VLESSENC]}"
        )

    # Guard: it is the X25519 block, not the ML-KEM-768 one
    if not vlessenc_x25519[0].startswith(LBL_SHELL_AUTHMODE):
        raise ValueError(
            f"{CMD_VLESSENC} did not print the X25519 block where Jerry expects it.\n"
            "\n"
            f"Expected a line that starts with: {LBL_SHELL_AUTHMODE}\n"
            f"Got: {vlessenc_x25519[0]}"
        )

    vlessenc_x25519_dict: dict[str,str] = {}

    for line in vlessenc_x25519[1:]:   # skip the marker line
        key_val: list[str] = line.split(": ", 1)   # cut at the first ": " only

        # Guard: a line that is not "<label>": "<value>"
        if len(key_val) != 2:
            raise ValueError(
                f"{CMD_VLESSENC} printed a line that is not '\"<label>\": \"<value>\"'.\n"
                "\n"
                f"The line: {line}"
            )

        vlessenc_x25519_dict[key_val[0].strip('"')] = key_val[1].strip('"')   # label and value without their quotes

    # Guard: both labels must be there before we ask for them
    for label in (LBL_SHELL_DEC, LBL_SHELL_ENC):
        if label not in vlessenc_x25519_dict:
            raise ValueError(
                f"{CMD_VLESSENC} printed no line with the label '{label}' in the X25519 block.\n"
                "\n"
                f"Labels found: {list(vlessenc_x25519_dict)}\n"
                "\n"
                "Xray may have changed its output. Compare 'xray version' with the version in Jerry's README."
            )

    cooked_gen_vals[GenKeys.shell_dec] = vlessenc_x25519_dict[LBL_SHELL_DEC]
    cooked_gen_vals[GenKeys.shell_enc] = vlessenc_x25519_dict[LBL_SHELL_ENC]

    return cooked_gen_vals


if __name__ == "__main__":
    print(cook_xray_x25519(run_subprocess(CMD_X25519),LBL_X25519_PRV,LBL_X25519_PBK))