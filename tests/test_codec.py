"""Verify official byte sequences and all instruction field boundaries."""

import random
import unittest

from src.codec import decode, encode, encode_program, format_bytes
from src.model import Instruction
from src.spec import LAYOUTS, MEMORY_SIZE


class CodecTests(unittest.TestCase):
    """Check externally specified bytes independently of the parser."""

    def test_official_bytes(self):
        """Match every byte in the four assignment examples."""
        cases = (
            (Instruction(1, 107, 5), b"\x59\x03\x28"),
            (Instruction(5, 2, 416), b"\x15\x68\x00"),
            (Instruction(0, 88, 2, 6), b"\xc0\x42\x06"),
            (Instruction(6, 5, 379), b"\xee\x5e\x00"),
        )
        for instruction, expected in cases:
            with self.subTest(instruction=instruction):
                self.assertEqual(encode(instruction), expected)
                self.assertEqual(decode(expected), instruction)

    def test_maximum_fields(self):
        """Boundary fields do not overlap or enter reserved bits."""
        cases = (
            (Instruction(1, 65535, 7), b"\xf9\xff\x3f"),
            (Instruction(5, 7, 2047), b"\xfd\xff\x01"),
            (Instruction(0, 1023, 7, 7), b"\xf8\xff\x07"),
            (Instruction(6, 7, 2047), b"\xfe\xff\x01"),
        )
        for instruction, expected in cases:
            with self.subTest(instruction=instruction):
                self.assertEqual(encode(instruction), expected)

    def test_roundtrip(self):
        """Seeded samples exercise combinations of every raw field."""
        generator = random.Random(31)
        for opcode, layout in LAYOUTS.items():
            for _ in range(50):
                fields = {name: generator.randrange(1 << width)
                          for name, _, width in layout}
                fields["a"] = opcode
                instruction = Instruction(**fields)
                self.assertEqual(decode(encode(instruction)), instruction)

    def test_reserved_bits(self):
        """Nonzero unused high bits are invalid for all opcodes."""
        for opcode in LAYOUTS:
            with self.subTest(opcode=opcode):
                with self.assertRaisesRegex(ValueError, "Reserved"):
                    decode(bytes((opcode, 0, 128)))

    def test_unknown_opcodes(self):
        """Reject the four opcode values not in the specification."""
        for opcode in (2, 3, 4, 7):
            with self.assertRaisesRegex(ValueError, "Unknown"):
                decode(bytes((opcode, 0, 0)))

    def test_truncated_instruction(self):
        """A command is exactly three bytes, never shorter or longer."""
        for data in (b"", b"\x01", b"\x01\x00", b"\x01" * 4):
            with self.assertRaisesRegex(ValueError, "3 bytes"):
                decode(data)

    def test_binary_has_no_header(self):
        """The output is only consecutive three-byte instructions."""
        program = [Instruction(1, 107, 5), Instruction(5, 2, 416)]
        self.assertEqual(encode_program(program), b"\x59\x03\x28\x15h\x00")

    def test_program_size(self):
        """Reject binaries too large for shared machine memory."""
        program = [Instruction(1, 0, 0)] * MEMORY_SIZE
        with self.assertRaisesRegex(ValueError, "fit"):
            encode_program(program)

    def test_hex_display(self):
        """Test mode uses the assignment's hex byte notation."""
        self.assertEqual(format_bytes(b"\xee\x5e\x00"),
                         "0xEE, 0x5E, 0x00")
