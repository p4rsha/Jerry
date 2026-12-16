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

inputs_json:Path = matches[0]

with open(inputs_json, encoding="utf-8") as f:
    user_inputs: dict[str,str] = json.load(f)

    serv_ip: str = user_inputs["server_address"]
    decoy: str = user_inputs["decoy_domain"]
    nxt_dns_id: str = user_inputs["nextdns_profile_id"]