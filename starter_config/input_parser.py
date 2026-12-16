from pathlib import Path
import json

INPUT_FILE_NAME:str = "dev_inputs.json"                                  # Need a var here since the dev inputs will change. TODO: Replace this with 'FILL_ME.json'

matches: list[Path] = list(Path(__file__).parent.rglob(INPUT_FILE_NAME))
# Guard
if len(matches) != 1:
    if len(matches) == 0:
        raise ValueError(f"User input file, {INPUT_FILE_NAME} not found")

    found: str = "\n".join(f"{match}" for match in matches)
    raise ValueError(f"Multiple matches for {INPUT_FILE_NAME} found:\n{found}")

