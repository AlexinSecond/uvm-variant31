"""Parse one algebraic instruction per line without evaluating Python."""

import re

from .model import Instruction
from .spec import LOAD, MAX_VALUE, MIN_VALUE, READ, SIGN, WORD_MODULUS, WRITE

PATTERNS = (
    (LOAD, re.compile(r"R(?P<dest>[0-9]+)\s*=\s*(?P<value>-?[0-9]+)")),
    (READ, re.compile(
        r"R(?P<dest>[0-9]+)\s*=\s*M\[\s*(?P<address>[0-9]+)\s*\]")),
    (WRITE, re.compile(
        r"M\[\s*R(?P<base>[0-9]+)\s*\+\s*(?P<offset>[0-9]+)\s*\]"
        r"\s*=\s*R(?P<source>[0-9]+)")),
    (SIGN, re.compile(
        r"R(?P<dest>[0-9]+)\s*=\s*sgn\(\s*M\["
        r"\s*(?P<address>[0-9]+)\s*\]\s*\)")),
)


def make_instruction(opcode, groups):
    """Map algebraic operands to fields and encode signed constants."""
    values = {key: int(value) for key, value in groups.items()}
    if opcode == LOAD:
        value = values["value"]
        if not MIN_VALUE <= value <= MAX_VALUE:
            raise ValueError(f"Constant must be {MIN_VALUE}..{MAX_VALUE}")
        return Instruction(LOAD, value % WORD_MODULUS, values["dest"])
    if opcode == WRITE:
        return Instruction(WRITE, values["offset"], values["base"],
                           values["source"])
    return Instruction(opcode, values["dest"], values["address"])


def parse_line(text):
    """Match an entire line to one of the four instruction forms."""
    for opcode, pattern in PATTERNS:
        match = pattern.fullmatch(text)
        if match:
            return make_instruction(opcode, match.groupdict())
    raise ValueError("Invalid instruction syntax")


def parse_program(text):
    """Parse comments and blank lines, retaining error line numbers."""
    instructions = []
    for line_number, original in enumerate(text.splitlines(), start=1):
        line = original.partition("#")[0].strip()
        if not line:
            continue
        try:
            instructions.append(parse_line(line))
        except ValueError as error:
            raise ValueError(f"Line {line_number}: {error}") from error
    if not instructions:
        raise ValueError("Program contains no instructions")
    return instructions
