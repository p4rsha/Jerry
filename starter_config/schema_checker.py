import re

from command_schemas import SCHEMAS, CmdSchema, LineSchema

# Checks the lines a generator command printed against its schema (command_schemas.py).
# Every guard for the shape of an output lives here, so the cooker holds none.
#
# The checker only checks. It does not cut an output and it gives nothing back.
# The caller cuts the output into lines, removes the empty ones, and hands the list over:
#
#   check_lines(<command>, <lines>)      passes silently, or raises SchemaError
#
# Three checks per output:
#   1. the number of lines
#   2. how each line starts and ends
#   3. the form of the value on each line


class SchemaError(ValueError):
    # An output does not have the shape its schema declares.
    pass


def find_schema(command: str) -> CmdSchema:
    # Gives back the schema of a command.

    for schema in SCHEMAS:
        if schema.command == command:
            return schema

    # Guard: a command that has no schema
    raise ValueError(
        f"{command} has no schema, so Jerry cannot check its output.\n"
        "\n"
        "Add one for it in command_schemas.py, and put it in SCHEMAS."
    )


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


def check_lines(command: str, lines: list[str]) -> None:
    # Checks the lines of one output against the schema of its command.
    # lines: the output cut into lines, empty lines removed.
    # Gives nothing back. Raises SchemaError if the shape is wrong.

    schema: CmdSchema = find_schema(command)

    # Guard: the caller left empty lines in
    if "" in lines:
        raise ValueError(
            f"The lines of {command} still hold an empty line.\n"
            "\n"
            "check_lines wants the lines without the empty ones. Remove them before the call."
        )

    # Guard: the number of lines
    if len(lines) != len(schema.lines):
        got: str = "\n".join(lines)
        raise schema_error(
            schema,
            f"It printed {len(lines)} lines, Jerry expects {len(schema.lines)} (empty lines not counted).\n"
            "\n"
            "Got:\n"
            f"{got}"
        )

    for index in range(len(lines)):
        check_line(schema, index, lines[index])


if __name__ == "__main__":
    # Self-test, needs no Xray: every schema must accept its own sample.
    for schema in SCHEMAS:
        sample_lines: list[str] = [line for line in schema.sample.splitlines() if line != ""]
        check_lines(schema.command, sample_lines)
        print(f"ok: {schema.command}")
