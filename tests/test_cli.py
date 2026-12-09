"""Run the actual command-line entry point as a separate process."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as xml

ROOT = Path(__file__).resolve().parents[1]
TIMEOUT = 30


def cli(*args):
    """Capture process output without relying on an installed shell."""
    return subprocess.run([sys.executable, "-m", "src", *map(str, args)],
                          cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=TIMEOUT)


class CliTests(unittest.TestCase):
    """Verify exit codes, actual binaries and saved XML output."""

    def test_help(self):
        """Explain both commands and the test-mode argument."""
        result = cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("assemble", result.stdout)
        self.assertIn("run", result.stdout)
        self.assertIn("--test", cli("assemble", "--help").stdout)

    def test_missing_and_unknown_arguments(self):
        """Invalid command-line usage exits with argparse's status 2."""
        for args in ((), ("assemble",), ("run",), ("unknown",)):
            with self.subTest(args=args):
                self.assertEqual(cli(*args).returncode, 2)

    def test_official_binary(self):
        """The user-visible assembler writes all 12 reference bytes."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "spec.bin"
            result = cli("assemble", "-i", "examples/spec.asm", "-o",
                         output, "--test")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(output.read_bytes(), bytes.fromhex(
                "59 03 28 15 68 00 C0 42 06 EE 5E 00"))
            self.assertIn("Assembled instructions: 4", result.stdout)
            self.assertIn("0xEE, 0x5E, 0x00", result.stdout)

    def test_copy_pipeline(self):
        """Assemble then execute the required array-copy example."""
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "copy.bin"
            output = Path(folder) / "copy.xml"
            result = cli("assemble", "-i", "examples/copy.asm", "-o", binary)
            self.assertEqual(result.returncode, 0, result.stderr)
            result = cli("run", "-i", binary, "-o", output,
                         "--start", "1100", "--end", "1105")
            self.assertEqual(result.returncode, 0, result.stderr)
            words = xml.parse(output).getroot().find("words")
            self.assertEqual([int(word.attrib["value"]) for word in words],
                             [-7, 0, 25])

    def test_missing_file(self):
        """An inaccessible source is a concise runtime error."""
        with tempfile.TemporaryDirectory() as folder:
            result = cli("assemble", "-i", Path(folder) / "absent.asm",
                         "-o", Path(folder) / "out.bin")
            self.assertEqual(result.returncode, 1)
            self.assertIn("Error:", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_runtime_error_preserves_dump(self):
        """Do not overwrite a valid dump with a failed run's state."""
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "bad.bin"
            output = Path(folder) / "memory.xml"
            binary.write_bytes(b"\x02\x00\x00")
            output.write_bytes(b"previous result")
            result = cli("run", "-i", binary, "-o", output,
                         "--start", "0", "--end", "9")
            self.assertEqual(result.returncode, 1)
            self.assertIn("PC 0", result.stderr)
            self.assertEqual(output.read_bytes(), b"previous result")

    def test_bad_range_does_not_create_output(self):
        """Dump addresses are validated before execution and writing."""
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "program.bin"
            output = Path(folder) / "memory.xml"
            binary.write_bytes(b"\x01\x00\x00")
            result = cli("run", "-i", binary, "-o", output,
                         "--start", "10", "--end", "0")
            self.assertEqual(result.returncode, 1)
            self.assertIn("Dump range", result.stderr)
            self.assertFalse(output.exists())
