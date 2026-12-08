"""Encode and decode the exact three-byte instruction layout."""

from .model import Instruction
from .spec import COMMAND_BYTES, LAYOUTS, MEMORY_SIZE

OPCODE_MASK = 0b111


def encode(instruction):
    """Pack fields into little-endian bytes with zero reserved bits."""
    value = sum(getattr(instruction, name) << shift
                for name, shift, _ in LAYOUTS[instruction.a])
    return value.to_bytes(COMMAND_BYTES, "little")


def decode(data):
    """Decode one instruction and reject unknown or noncanonical bits."""
    if len(data) != COMMAND_BYTES:
        raise ValueError(f"Instruction needs {COMMAND_BYTES} bytes")
    value = int.from_bytes(data, "little")
    opcode = value & OPCODE_MASK
    if opcode not in LAYOUTS:
        raise ValueError(f"Unknown opcode: {opcode}")
    fields = {name: (value >> shift) & ((1 << width) - 1)
              for name, shift, width in LAYOUTS[opcode]}
    instruction = Instruction(**fields)
    if encode(instruction) != bytes(data):
        raise ValueError("Reserved instruction bits must be zero")
    return instruction


def encode_program(program):
    """Join commands without headers, trailers or an invented halt opcode."""
    result = b"".join(encode(instruction) for instruction in program)
    if len(result) > MEMORY_SIZE:
        raise ValueError("Program does not fit in VM memory")
    return result


def format_bytes(data):
    """Print bytes in the same hexadecimal form as the assignment."""
    return ", ".join(f"0x{value:02X}" for value in data)
