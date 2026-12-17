import subprocess

from command_schemas import CMDS, SCHEMAS
from schema_checker import check_lines

# Runs the generator commands and cooks their output into the six generated values.
#
# The shape of each output is declared in command_schemas.py and checked by schema_checker.py.
# So this file holds no guards: cooking starts from lines that were already checked.
# The names of the six values (GenKeys) are declared in command_schemas.py too.


# ---- the lines Jerry keeps from each output, and the name each kept line gets ----
# Both are read off the schemas: a line is kept if it has a name in command_schemas.py.
# So the position of a value is written in one place only, and these two cannot disagree.
#
# What they hold:
#   KEEP_LINES      'xray x25519': (0, 1)                             'xray vlessenc': (2, 3)
#   XRAY_TO_JERRY   'xray x25519': ('reality_prv', 'reality_pbk')     'xray vlessenc': ('shell_dec', 'shell_enc')
KEEP_LINES: dict[str, tuple[int, ...]]    = {schema.command: schema.kept_indexes() for schema in SCHEMAS}
XRAY_TO_JERRY: dict[str, tuple[str, ...]] = {schema.command: schema.kept_names()   for schema in SCHEMAS}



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