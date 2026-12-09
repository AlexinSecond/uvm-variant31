"""Verify three ten-element vectors, in-place results and demonstrations."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.codec import encode_program
from src.machine import Machine
from src.parser import parse_program

ROOT = Path(__file__).resolve().parents[1]
INITIALIZATION_COMMANDS = 21
VECTOR_SIZE = 10
BASE_ADDRESS = 1000
WORD_BYTES = 2
TIMEOUT = 60


class VectorTests(unittest.TestCase):
    """Check fixture initialization, computation and unaffected memory."""

    def test_three_in_place_vectors(self):
        """Each program initializes ten values and replaces them by sgn."""
        manifest = ROOT / "examples/vectors/expected.json"
        cases = json.loads(manifest.read_text(encoding="utf-8"))
        for name, case in cases.items():
            with self.subTest(name=name):
                path = ROOT / "examples/vectors" / f"{name}.asm"
                program = parse_program(path.read_text(encoding="utf-8"))
                binary = encode_program(program)
                machine = Machine(binary)
                for _ in range(INITIALIZATION_COMMANDS):
                    machine.step()
                initial = [machine.memory.read_word(BASE_ADDRESS + index * 2)
                           for index in range(VECTOR_SIZE)]
                self.assertEqual(initial, case["initial"])
                before = bytes(machine.memory.data)
                machine.run()
                actual = [machine.memory.read_word(BASE_ADDRESS + index * 2)
                          for index in range(VECTOR_SIZE)]
                self.assertEqual(actual, case["expected"])
                end = BASE_ADDRESS + VECTOR_SIZE * WORD_BYTES
                self.assertEqual(machine.memory.data[:BASE_ADDRESS],
                                 before[:BASE_ADDRESS])
                self.assertEqual(machine.memory.data[end:], before[end:])
                self.assertEqual(machine.executed, 41)

    def test_end_to_end_demonstration(self):
        """Execute all examples through CLI and verify their saved XML."""
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run(
                [sys.executable, "scripts/demo.py", "--output-dir", folder],
                cwd=ROOT, capture_output=True, text=True,
                errors="replace", timeout=TIMEOUT)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("All examples passed.", result.stdout)
            for name in ("mixed", "zeros", "limits"):
                self.assertTrue((Path(folder) / "vectors" /
                                 f"{name}.xml").exists())

    def test_error_demonstration(self):
        """Every deliberate error produces the documented failure code."""
        result = subprocess.run([sys.executable, "scripts/demo_errors.py"],
                                cwd=ROOT, capture_output=True, text=True,
                                errors="replace", timeout=TIMEOUT)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("All expected errors were handled.", result.stdout)
