"""Translate algebraic source into an executable binary file."""

from .codec import encode_program
from .files import check_paths, save_bytes
from .parser import parse_program


def assemble_file(source, destination):
    """Validate complete source before creating or replacing output."""
    check_paths(source, destination)
    program = parse_program(source.read_text(encoding="utf-8-sig"))
    binary = encode_program(program)
    save_bytes(destination, binary)
    return program
