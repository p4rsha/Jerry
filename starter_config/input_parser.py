from pathlib import Path
import json
from enum import StrEnum
from declarations import REAL_PORT


# Need a var here since the dev inputs will change.
# TODO: Replace this with 'FILL_ME.json'
INPUT_FILE_NAME: str = "dev_inputs.json"


class DictKeys(StrEnum):
    srv_ip = 'srv_ip'
    decoy = 'decoy'
    nxt_id = 'nxt_id'


class CookedKeys(StrEnum):
    srv_ip    = 'srv_ip'       # link:   the host, unchanged

    target    = 'target'       # config: "<decoy>:443"
    srv_names = 'srv_names'    # config: "<decoy>", the vault makes it a tuple
    sni       = 'sni'          # link:   "<decoy>", unchanged

    dns_doh   = 'dns_doh'      # config: "https+local://dns.nextdns.io/<ID>"
    dns_doq   = 'dns_doq'      # config: "quic+local://<ID>.dns.nextdns.io"


def find_input_file(file_name: str) -> Path:
    matches: list[Path] = list(Path(__file__).parent.rglob(file_name))

    if len(matches) == 0:
        raise FileNotFoundError(f"User input file {file_name} not found")

    if len(matches) > 1:
        found: str = "\n".join(f"  -> {match}" for match in matches)
        raise ValueError(f"Multiple matches for {file_name} found:\n{found}")

    return matches[0]


def read_inputs(inputs_path: Path) -> dict[str, str]:
    parsed_inputs: dict[str, str] = {}

    with open(inputs_path, encoding="utf-8") as f:
        user_inputs: dict[str, str] = json.load(f)

        parsed_inputs[DictKeys.srv_ip] = user_inputs["server_address"]
        parsed_inputs[DictKeys.decoy] = user_inputs["decoy_domain"]
        parsed_inputs[DictKeys.nxt_id] = user_inputs["nextdns_profile_id"]

    return parsed_inputs


def cook_inputs(parsed_inputs: dict[str, str]) -> dict[str, str]:
    # Init
    cooked_inputs: dict[str, str] = {}

    # Fill
    cooked_inputs[CookedKeys.srv_ip] = parsed_inputs[DictKeys.srv_ip]   # used by the URI cooker

    cooked_inputs[CookedKeys.target] = f'{parsed_inputs[DictKeys.decoy]}:{REAL_PORT}'   # Reality Settings target
    cooked_inputs[CookedKeys.srv_names] = parsed_inputs[DictKeys.decoy]   # needs conversion in the vault
    cooked_inputs[CookedKeys.sni] = parsed_inputs[DictKeys.decoy]   # SNI used by URI

    cooked_inputs[CookedKeys.dns_doh] = f"https+local://dns.nextdns.io/{parsed_inputs[DictKeys.nxt_id]}"
    cooked_inputs[CookedKeys.dns_doq] = f"quic+local://{parsed_inputs[DictKeys.nxt_id]}.dns.nextdns.io"

    return cooked_inputs
