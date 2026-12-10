"""Instruction layout and explicit machine limits.

LAYOUTS describes each field as (name, least-significant bit, bit count).
"""

LOAD = 1
READ = 5
WRITE = 0
SIGN = 6
COMMAND_BYTES = 3
BYTE_BITS = 8
WORD_BYTES = 2
WORD_BITS = WORD_BYTES * BYTE_BITS
WORD_MODULUS = 1 << WORD_BITS
SIGN_BIT = 1 << (WORD_BITS - 1)
MIN_VALUE = -SIGN_BIT
MAX_VALUE = SIGN_BIT - 1
REGISTER_COUNT = 8
MEMORY_SIZE = 1 << 16
ZERO = 0
SUCCESS = 0
FAILURE = 1
USAGE_ERROR = 2

LAYOUTS = {
    LOAD: (("a", 0, 3), ("b", 3, 16), ("c", 19, 3)),
    READ: (("a", 0, 3), ("b", 3, 3), ("c", 6, 11)),
    WRITE: (("a", 0, 3), ("b", 3, 10), ("c", 13, 3), ("d", 16, 3)),
    SIGN: (("a", 0, 3), ("b", 3, 3), ("c", 6, 11)),
}


def signed_word(value):
    """Interpret a raw 16-bit word as a two's-complement integer."""
    return value - WORD_MODULUS if value >= SIGN_BIT else value
