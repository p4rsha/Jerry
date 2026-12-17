from pathlib import Path

from config_cooker import config_to_json, cook_config
from uri_cooker import cook_uri
from value_vault import Declared, Generated, User_Input, Value

# Runs Jerry: fills the vault, writes the server configuration to a file and prints the client link.
#
#   python starter_config/main.py

OUTPUT_DIR: Path = Path(__file__).parent.parent / "output"   # ignored by git: the configuration holds the private key
CONFIG_FILE_NAME: str = "config.json"                        # the name Xray expects on the server


def write_config(config_json: str) -> Path:
    # Writes the configuration and gives back where it is. Only the owner may read the file.
    OUTPUT_DIR.mkdir(exist_ok=True)

    config_path: Path = OUTPUT_DIR / CONFIG_FILE_NAME
    config_path.write_text(config_json + "\n")
    config_path.chmod(0o600)

    return config_path


def main() -> None:
    vault: Value = Value(Declared(), User_Input(), Generated())

    config_path: Path = write_config(config_to_json(cook_config(vault)))
    uri: str = cook_uri(vault)

    print("Jerry built the server configuration and the client link. The two belong together.")
    print()
    print("Server configuration (goes to the server, Xray reads it):")
    print(f"  {config_path}")
    print()
    print("Client link (stays with you, import it into the client application):")
    print(f"  {uri}")
    print()
    print("WARNING: the decoy domain was not checked.")
    print(f"  You chose: {vault.inp.sni}")
    print("  Prefer a site in the same network (ASN) as your server, and avoid a site behind a CDN.")
    print()
    print("WARNING: the client link is a credential. Whoever holds it can use your server.")
    print("  Do not paste it into online QR code generators or URI parsers.")
    print()
    print("Every run generates new values. A new run needs both the new configuration and the new link.")


if __name__ == "__main__":
    main()
