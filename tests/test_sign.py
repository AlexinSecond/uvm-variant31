"""Verify sgn using negative, zero, positive and boundary input data."""

import unittest
from pathlib import Path
from xml.etree import ElementTree as xml

from src.codec import encode_program
from src.dump import dump_xml
from src.machine import Machine
from src.parser import parse_program

ROOT = Path(__file__).resolve().parents[1]


class SignTests(unittest.TestCase):
    """Exercise the full assembler, VM and memory-store path for sgn."""

    def test_all_signs_and_boundaries(self):
        """Obtain correct signs for extrema and representative data."""
        cases = ((-32768, -1), (-7, -1), (-1, -1), (0, 0),
                 (1, 1), (25, 1), (32767, 1))
        for value, expected in cases:
            with self.subTest(value=value):
                source = (f"R0=1000\nR1={value}\nM[R0+0]=R1\n"
                          "R5=sgn(M[1000])\nM[R0+2]=R5")
                machine = Machine(encode_program(parse_program(source))).run()
                self.assertEqual(machine.registers[5], expected)
                self.assertEqual(machine.memory.read_word(1002), expected)
                self.assertEqual(machine.memory.read_word(1000), value)

    def test_sgn_reads_memory_not_register(self):
        """The operand is the memory word at C, not a register index."""
        source = "R0=1000\nR1=-12\nM[R0+0]=R1\nR1=99\nR1=sgn(M[1000])"
        machine = Machine(encode_program(parse_program(source))).run()
        self.assertEqual(machine.registers[1], -1)

    def test_sgn_preserves_other_registers(self):
        """Only the destination register is changed by the sign operation."""
        source = "R0=1000\nR1=8\nR7=25\nM[R0+0]=R1\nR3=sgn(M[1000])"
        machine = Machine(encode_program(parse_program(source))).run()
        self.assertEqual(machine.registers, [1000, 8, 0, 1, 0, 0, 0, 25])

    def test_example_saved_in_memory(self):
        """Stage-4 example leaves -1, 0, 1 in the original locations."""
        source = (ROOT / "examples/sign.asm").read_text(encoding="utf-8")
        machine = Machine(encode_program(parse_program(source))).run()
        root = xml.fromstring(dump_xml(machine, 1000, 1005))
        words = [int(node.attrib["value"]) for node in root.find("words")]
        self.assertEqual(words, [-1, 0, 1])

    def test_maximum_direct_address(self):
        """sgn supports the maximum 11-bit address, including unaligned data."""
        source = "R0=2047\nR1=-32768\nM[R0+0]=R1\nR7=sgn(M[2047])"
        machine = Machine(encode_program(parse_program(source))).run()
        self.assertEqual(machine.registers[7], -1)
