"""Check real shared memory, address calculations and interpreter faults."""

import unittest
from pathlib import Path
from xml.etree import ElementTree as xml

from src.codec import encode_program
from src.dump import dump_xml
from src.machine import Machine
from src.memory import Memory
from src.parser import parse_program
from src.spec import MEMORY_SIZE

ROOT = Path(__file__).resolve().parents[1]


def execute(source):
    """Run source through both translation and interpretation."""
    return Machine(encode_program(parse_program(source))).run()


class MachineTests(unittest.TestCase):
    """Verify program-visible behavior using independent expected results."""

    def test_signed_loads(self):
        """Load every signed boundary without losing the sign."""
        machine = execute("R0=-32768\nR1=-1\nR2=0\nR3=32767")
        self.assertEqual(machine.registers[:4], [-32768, -1, 0, 32767])
        self.assertEqual(machine.executed, 4)
        self.assertEqual(machine.pc, 12)

    def test_memory_copy(self):
        """The required stage-3 program copies three different values."""
        source = (ROOT / "examples/copy.asm").read_text(encoding="utf-8")
        machine = execute(source)
        for start in (1000, 1100):
            actual = [machine.memory.read_word(start + index * 2)
                      for index in range(3)]
            self.assertEqual(actual, [-7, 0, 25])

    def test_base_plus_offset(self):
        """Store uses register C as base and register D as the value."""
        machine = execute("R2=900\nR6=-12\nM[R2+88]=R6\nR4=M[988]")
        self.assertEqual(machine.registers[4], -12)
        self.assertEqual(machine.memory.read(988, 2), b"\xf4\xff")

    def test_shared_instruction_memory(self):
        """Reading a word at address zero reads actual instruction bytes."""
        machine = execute("R5=107\nR2=M[0]")
        self.assertEqual(machine.registers[2], 857)

    def test_self_modifying_code(self):
        """The next instruction is fetched from changed shared memory."""
        machine = execute("R0=0\nR1=25\nM[R0+9]=R1\nR0=99")
        self.assertEqual(machine.registers[0], 3)

    def test_modified_opcode_error(self):
        """A corrupted future opcode is diagnosed at its actual PC."""
        with self.assertRaisesRegex(ValueError, "PC 9: Unknown opcode"):
            execute("R0=0\nR1=2\nM[R0+9]=R1\nR0=99")

    def test_invalid_binary(self):
        """Reject empty, truncated, too-large and malformed binaries."""
        for binary in (b"", b"\x01", b"\x01\x00", b"\0" * 65538):
            with self.assertRaises(ValueError):
                Machine(binary)
        with self.assertRaisesRegex(ValueError, "PC 0:"):
            Machine(b"\x01\x00\x80").run()

    def test_negative_effective_address(self):
        """A negative register base cannot index Python's array tail."""
        with self.assertRaisesRegex(ValueError, "PC 3:.*out of range"):
            execute("R0=-1\nM[R0+0]=R1")

    def test_registers_and_memory_are_fresh(self):
        """Each new VM starts with independent zero-filled state."""
        first = execute("R0=1000\nR1=3\nM[R0+0]=R1")
        second = execute("R2=M[1000]")
        self.assertEqual(first.memory.read_word(1000), 3)
        self.assertEqual(second.registers, [0] * 8)

    def test_word_boundaries(self):
        """Read/write complete signed words and reject partial last words."""
        memory = Memory()
        memory.write_word(MEMORY_SIZE - 2, -32768)
        self.assertEqual(memory.read_word(MEMORY_SIZE - 2), -32768)
        for address in (-1, MEMORY_SIZE - 1):
            with self.assertRaises(ValueError):
                memory.read_word(address)
            with self.assertRaises(ValueError):
                memory.write_word(address, 1)
        self.assertEqual(len(memory.data), MEMORY_SIZE)

    def test_unaligned_word(self):
        """Unaligned data is explicitly supported by the memory model."""
        memory = Memory()
        memory.write_word(2047, -1)
        self.assertEqual(memory.read_word(2047), -1)

    def test_invalid_word_value(self):
        """A data write cannot silently overflow its signed word."""
        for value in (-32769, 32768, True):
            with self.assertRaises(ValueError):
                Memory().write_word(1000, value)

    def test_xml_bytes_and_words(self):
        """XML covers the exact inclusive byte range and signed words."""
        machine = execute("R0=1000\nR1=-1\nM[R0+0]=R1")
        root = xml.fromstring(dump_xml(machine, 1000, 1003))
        values = [int(node.attrib["value"]) for node in root.find("bytes")]
        self.assertEqual(values, [255, 255, 0, 0])
        words = [(int(node.attrib["address"]), int(node.attrib["value"]))
                 for node in root.find("words")]
        self.assertEqual(words, [(1000, -1), (1002, 0)])
        self.assertEqual(root.attrib["end"], "1003")

    def test_single_byte_dump(self):
        """A one-byte range has no complete word but retains its byte."""
        root = xml.fromstring(dump_xml(execute("R0=0"), 65535, 65535))
        self.assertEqual(len(root.find("bytes")), 1)
        self.assertEqual(len(root.find("words")), 0)

    def test_invalid_dump_ranges(self):
        """Reject reversed, negative and overflowing output ranges."""
        machine = execute("R0=0")
        for start, end in ((-1, 1), (5, 4), (0, MEMORY_SIZE)):
            with self.assertRaises(ValueError):
                dump_xml(machine, start, end)

    def test_sgn_not_implemented_yet(self):
        """Stage 3 recognizes the opcode but cannot execute stage 4 ALU."""
        with self.assertRaisesRegex(ValueError, "stage 4"):
            execute("R0=sgn(M[1000])")
