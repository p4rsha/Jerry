import re

from command_schemas import SCHEMAS, CmdSchema, LineSchema

# Checks what a generator command printed against its schema (command_schemas.py).
# Every guard for the shape of an output lives here, so the cooker holds none.
#
# Three checks per output:
#   1. the number of lines
#   2. how each line starts and ends
#   3. the form of the value on each line


class SchemaError(ValueError):
    # An output does not have the shape its schema declares.
    pass


def schema_error(schema: CmdSchema, problem: str) -> SchemaError:
    # Builds the error with all a reader needs: the problem, a correct output, what to do.
    return SchemaError(
        f"{schema.command} printed something Jerry does not expect.\n"
        "\n"
        f"{problem}\n"
        "\n"
        "A correct output looks like this:\n"
        f"{schema.sample}\n"
        "\n"
        "A different version of the program may print something else.\n"
        "Compare its version with the one named in Jerry's README.\n"
        "If the new output is fine, update the schema of this command in command_schemas.py."
    )


def check_line(schema: CmdSchema, index: int, line: str) -> None:
    # Checks one line against its entry in the schema. Raises SchemaError if it does not fit.

    line_schema: LineSchema = schema.lines[index]
    name: str = f"Line {index + 1} ({line_schema.what})"

    # Guard: the start of the line
    if not line.startswith(line_schema.start):
        raise schema_error(
            schema,
            f"{name} should start with: {line_schema.start}\n"
            f"The line: {line}"
        )

    rest: str = line.removeprefix(line_schema.start)

    # Guard: the end of the line
    if not rest.endswith(line_schema.end):
        raise schema_error(
            schema,
            f"{name} should end with: {line_schema.end}\n"
            f"The line: {line}"
        )

    value: str = rest.removesuffix(line_schema.end)

    # Guard: the form of the value
    if re.fullmatch(line_schema.value, value) is None:
        raise schema_error(
            schema,
            f"{name} holds a value of an unexpected form.\n"
            f"Expected form (regex): {line_schema.value}\n"
            f"The value: {value}"
        )


def check_output(schema: CmdSchema, output: str) -> list[str]:
    # Checks one output against its schema.
    # Gives back the lines it checked, empty lines removed, so the cooker works on exactly what was checked.
    # Raises SchemaError if the shape is wrong.

    lines: list[str] = [line for line in output.splitlines() if line != ""]   # empty lines out first, so they cannot shift the indexes

    # Guard: the number of lines
    if len(lines) != len(schema.lines):
        raise schema_error(
            schema,
            f"It printed {len(lines)} lines, Jerry expects {len(schema.lines)} (empty lines not counted).\n"
            "\n"
            "Got:\n"
            f"{output}"
        )

    for index in range(len(lines)):
        check_line(schema, index, lines[index])

    return lines


def check_outputs(com_outs: dict[str, str]) -> dict[str, list[str]]:
    # Checks every output in one go. Takes {command: its output}, gives back {command: its checked lines}.
    # Raises SchemaError at the first output with a wrong shape.

    schema_commands: list[str] = [schema.command for schema in SCHEMAS]

    # Guard: a command that has no schema
    for command in com_outs:
        if command not in schema_commands:
            raise ValueError(
                f"{command} has no schema, so Jerry cannot check its output.\n"
                "\n"
                "Add one for it in command_schemas.py, and put it in SCHEMAS."
            )

    checked: dict[str, list[str]] = {}

    for schema in SCHEMAS:
        # Guard: a schema whose command did not run
        if schema.command not in com_outs:
            raise ValueError(
                f"There is no output for {schema.command}.\n"
                "\n"
                f"Outputs found for: {list(com_outs)}"
            )

        checked[schema.command] = check_output(schema, com_outs[schema.command])

    return checked


if __name__ == "__main__":
    # Self-test, needs no Xray: every schema must accept its own sample.
    for schema in SCHEMAS:
        check_output(schema, schema.sample)
        print(f"ok: {schema.command}")
