from pathlib import Path
import csv


def exlist_builder(manual_ex_list: list[str] , ech_cov_names_path: Path) -> tuple[str, ...]:
    #init
    parsed_ech_list: list[str] = []

    with open(ech_cov_names_path, newline="", encoding="utf-8") as f:
        rows: csv.DictReader[str] = csv.DictReader(f)

        for row in rows:

            form: str = row['form']
            name: str = row['name']

            parsed_ech_list.append(f"{form}:{name}")

    return tuple(manual_ex_list + parsed_ech_list)