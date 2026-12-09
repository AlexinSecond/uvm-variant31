"""Byte-addressed shared memory with signed 16-bit data words."""

from .spec import MAX_VALUE, MEMORY_SIZE, MIN_VALUE, WORD_BYTES, ZERO


class Memory:
    """Store instruction bytes and data in the same byte array."""

    def __init__(self):
        """Initialize all memory bytes to zero."""
        self.data = bytearray(MEMORY_SIZE)

    def check_range(self, address, size):
        """Require a complete nonnegative byte range inside memory."""
        if type(address) is not int or type(size) is not int:
            raise ValueError("Memory addresses and sizes must be integers")
        if address < ZERO or size < ZERO or address + size > MEMORY_SIZE:
            raise ValueError(f"Memory access out of range: {address}, {size}")

    def read(self, address, size):
        """Read an immutable byte slice for instruction fetching."""
        self.check_range(address, size)
        return bytes(self.data[address:address + size])

    def write(self, address, data):
        """Write bytes into shared memory, including the code region."""
        self.check_range(address, len(data))
        self.data[address:address + len(data)] = data

    def read_word(self, address):
        """Read a little-endian signed data word, even if unaligned."""
        return int.from_bytes(self.read(address, WORD_BYTES),
                              "little", signed=True)

    def write_word(self, address, value):
        """Write a signed word without changing the array's length."""
        if type(value) is not int or not MIN_VALUE <= value <= MAX_VALUE:
            raise ValueError(f"Data must be {MIN_VALUE}..{MAX_VALUE}")
        self.write(address, value.to_bytes(WORD_BYTES, "little", signed=True))
