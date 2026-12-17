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

# ---- the lines Jerry keeps from each output (index in the list of lines, empty lines removed) ----
KEEP_LINES: dict[str, tuple[int, ...]] = {
    CMD_UUID:     (0,),      # the UUID
    CMD_SHORT_ID: (0,),      # the short ID
    CMD_X25519:   (0, 1),    # private key line, public key line
    CMD_VLESSENC: (2, 3),    # "decryption" line, "encryption" line
}




from schema_checker import check_lines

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


# ---- the name each kept line gets (same order as KEEP_LINES) ----
XRAY_TO_JERRY: dict[str, tuple[str, ...]] = {
    CMD_UUID:     (GenKeys.uuid,),
    CMD_SHORT_ID: (GenKeys.short_id,),
    CMD_X25519:   (GenKeys.reality_prv, GenKeys.reality_pbk),
    CMD_VLESSENC: (GenKeys.shell_dec, GenKeys.shell_enc),
}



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


def blob_cutter(cmd: str, checked_blob: list[str]) -> list[str]:
    kept: list[str] = []

    for index in KEEP_LINES[cmd]:
        kept.append(checked_blob[index])

    return kept

def output_blob_proc(blobs: dict[str,str]) -> dict[str,list[str]]:

    
    xray_blobs: dict[str, list[str]] = {}
    
    for cmd_key in blobs:

        blob: str = blobs[cmd_key]

        # Cut
        lines_lst: list[str] = blob.splitlines()
        # remove empty
        lines_lst = [line for line in lines_lst if line != ""]
        # check
        check_lines(cmd_key, lines_lst)

        # Keep the clea

        xray_blobs[cmd_key] = blob_cutter(cmd_key, lines_lst)

    return xray_blobs




def xray_to_jerry(xray_blobs: dict[str, list[str]]) -> dict[str,str]:
    # Takes {<command>: <its kept lines>} and gives back the six values: {<GenKeys name>: <value>}

    jerry_format_dict: dict[str,str] = {}

    for cmd_key in xray_blobs:
        staged_lines: list[str] = xray_blobs[cmd_key]
        names: tuple[str, ...] = XRAY_TO_JERRY[cmd_key]           # the name of each kept line, same order

        for index in range(len(staged_lines)):
            line: str = staged_lines[index]

            # The value is what comes after the label.
            # A line without a label (UUID, short ID) does not split, so it is the value itself.
            line_comp: list[str] = line.split(': ', 1)
            value: str = line_comp[-1].strip('"')             # [-1] = the last item. The quotes are from xray vlessenc.

            jerry_format_dict[names[index]] = value

    return jerry_format_dict



def cook_gen_vals(commands_tuple: tuple[str, ...] = CMDS) -> dict[str,str]:

    command_outputs: dict[str,str] = run_and_capture(commands_tuple)

    xray_blobs: dict[str,list[str]] = output_blob_proc(command_outputs)

    return xray_to_jerry(xray_blobs)