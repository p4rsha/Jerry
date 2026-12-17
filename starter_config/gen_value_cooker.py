import subprocess
from enum import StrEnum

from command_schemas import (
    CMDS,
    CMD_UUID,
    CMD_SHORT_ID,
    CMD_X25519, CMD_VLESSENC,
    LBL_X25519_PRV, LBL_X25519_PBK,
    LBL_SHELL_DEC, LBL_SHELL_ENC,
)
from schema_checker import check_outputs

# Runs the generator commands and cooks their output into the six generated values.
#
# The shape of each output is declared in command_schemas.py and checked by schema_checker.py.
# So this file holds no guards: cooking starts from lines that were already checked.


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


def output_blob_proc(blobs: dict[str,str]) -> dict[str,list[str]]:

    checked_raw_lines: dict[str, list[str]] = {}
    
    for cmd_key in blobs:
        blob: str = blobs[cmd_key]

        # Cut
        lines_lst: list[str] = blob.splitlines()
        # remove empty
        lines_lst = [line for line in lines_lst if line != ""]
        # check
        




def line_cooker(lines: list[str]) -> dict[str,str]:
        





def cook_xray_x25519(lines: list[str]) -> dict[str,str]:


def cook_xray_vlessenc(lines: list[str]) -> dict[str,str]:


def cook_gen_vals(com_outs:dict[str,str]) -> dict[str,str]:


    return cooked_gen_vals
