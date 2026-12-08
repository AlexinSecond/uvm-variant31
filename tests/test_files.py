"""Exercise real UTF-8 files and failure-safe output replacement."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.assembler import assemble_file
from src.files import save_bytes


class FileTests(unittest.TestCase):
    """Keep generated fixtures confined to temporary directories."""

    def test_unicode_bom_and_nested_output(self):
        """Read BOM and Unicode comments, creating missing output parents."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "пример с пробелами.asm"
            output = Path(folder) / "new" / "result.bin"
            content = "# Привет\nR5=107\n"
            source.write_text(content, encoding="utf-8-sig")
            assemble_file(source, output)
            self.assertEqual(output.read_bytes(), b"\x59\x03\x28")
            self.assertEqual(source.read_text(encoding="utf-8-sig"), content)

    def test_invalid_source_preserves_output(self):
        """Do not destroy an earlier result when parsing fails."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.asm"
            output = Path(folder) / "output.bin"
            source.write_text("wrong", encoding="utf-8")
            output.write_bytes(b"previous result")
            with self.assertRaises(ValueError):
                assemble_file(source, output)
            self.assertEqual(output.read_bytes(), b"previous result")

    def test_same_file(self):
        """Prevent replacing the assembly source with its binary output."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.asm"
            source.write_text("R0=1", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "different"):
                assemble_file(source, source)

    def test_hardlink(self):
        """Alias paths to the same file are also rejected."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.asm"
            output = Path(folder) / "alias.asm"
            source.write_text("R0=1", encoding="utf-8")
            os.link(source, output)
            with self.assertRaisesRegex(ValueError, "different"):
                assemble_file(source, output)

    def test_bad_encoding(self):
        """Reject invalid UTF-8 without creating an output file."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.asm"
            output = Path(folder) / "result.bin"
            source.write_bytes(b"\xff\xfe")
            with self.assertRaises(UnicodeError):
                assemble_file(source, output)
            self.assertFalse(output.exists())

    def test_replace_failure(self):
        """Clean the temporary file and preserve old output on failure."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "result.bin"
            output.write_bytes(b"old")
            with patch.object(Path, "replace", side_effect=OSError("busy")):
                with self.assertRaises(OSError):
                    save_bytes(output, b"new")
            self.assertEqual(output.read_bytes(), b"old")
            self.assertEqual(list(Path(folder).iterdir()), [output])

    def test_missing_source(self):
        """A missing input cannot create a misleading result."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "missing.asm"
            output = Path(folder) / "result.bin"
            with self.assertRaises(OSError):
                assemble_file(source, output)
            self.assertFalse(output.exists())
