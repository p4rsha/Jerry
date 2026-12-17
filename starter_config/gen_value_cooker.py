import subprocess
from enum import StrEnum

from command_schemas import (
    CMDS,
    CMD_UUID,
    CMD_SHORT_ID,
    # CMD_X25519, CMD_VLESSENC,           # TODO (Parsa): take the # away once your cookers use them
    # LBL_X25519_PRV, LBL_X25519_PBK,
    # LBL_SHELL_DEC, LBL_SHELL_ENC,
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



def lines_to_dict(lines: list[str]) -> dict[str,str]:
    # The part that xray x25519 and xray vlessenc share.
    # Takes lines of the shape '<label>: <value>' and gives back {<label>: <value>}.
    # Quotes around a label or a value are removed (vlessenc prints them, x25519 does not).
    #
    # No guards here. Only hand it lines that the checker has seen start with '<label>: '.

    lines_dict: dict[str,str] = {}

    for line in lines:
        out_line_comps: list[str] = line.split(': ', 1)         # split the label and the value, at the first ': ' only
        lines_dict[out_line_comps[0].strip('"')] = out_line_comps[1].strip('"')

    return lines_dict



def cook_xray_x25519(lines: list[str]) -> dict[str,str]:
    # lines: the checked lines of xray x25519. Their order and labels: X25519_SCHEMA in command_schemas.py

    # TODO (Parsa)
    raise NotImplementedError("cook_xray_x25519 is not written yet")


def cook_xray_vlessenc(lines: list[str]) -> dict[str,str]:
    # lines: the checked lines of xray vlessenc. Their order and labels: VLESSENC_SCHEMA in command_schemas.py

    # TODO (Parsa)
    raise NotImplementedError("cook_xray_vlessenc is not written yet")


def cook_gen_vals(com_outs:dict[str,str]) -> dict[str,str]:
    checked: dict[str, list[str]] = check_outputs(com_outs)   # {command: its checked lines}. Raises SchemaError if a shape is wrong.

    cooked_gen_vals: dict[str,str] = {}

    # ---- the two that are the whole text ----
    cooked_gen_vals[GenKeys.uuid] = checked[CMD_UUID][0]
    cooked_gen_vals[GenKeys.short_id] = checked[CMD_SHORT_ID][0]

    # ---- xray x25519: REALITY's pair ----
    # TODO (Parsa): call cook_xray_x25519, then fill GenKeys.reality_prv and GenKeys.reality_pbk

    # ---- xray vlessenc: the shell's pair ----
    # TODO (Parsa): call cook_xray_vlessenc, then fill GenKeys.shell_dec and GenKeys.shell_enc

    return cooked_gen_vals


if __name__ == "__main__":
    for key, value in cook_gen_vals(run_and_capture(CMDS)).items():
        print(f"{key}: {value}")
