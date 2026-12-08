"""Independent checks of syntax, field mapping and numeric boundaries."""

import unittest

from src.model import Instruction
from src.parser import parse_program


class ParserTests(unittest.TestCase):
    """Exercise every instruction form and reject malformed programs."""

    def test_official_fields(self):
        """Match all field values stated in the assignment."""
        cases = (
            ("R5 = 107", {"A": 1, "B": 107, "C": 5}),
            ("R2 = M[416]", {"A": 5, "B": 2, "C": 416}),
            ("M[R2 + 88] = R6", {"A": 0, "B": 88, "C": 2, "D": 6}),
            ("R5 = sgn(M[379])", {"A": 6, "B": 5, "C": 379}),
        )
        for source, expected in cases:
            with self.subTest(source=source):
                self.assertEqual(parse_program(source)[0].fields(), expected)

    def test_comments_and_spacing(self):
        """Skip blank and comment lines and accept spacing around tokens."""
        source = "# comment\n\n R2=sgn( M[ 4 ] ) # tail\nR0=-1\n"
        self.assertEqual(len(parse_program(source)), 2)

    def test_signed_constants(self):
        """Preserve all bits of signed immediate boundary values."""
        cases = ((-32768, 32768), (-1, 65535), (0, 0), (32767, 32767))
        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(parse_program(f"R0={value}")[0].b, expected)

    def test_field_boundaries(self):
        """Accept maximum representable register, address and offset."""
        source = "R7=M[2047]\nM[R7+1023]=R7\nR7=sgn(M[2047])"
        self.assertEqual(len(parse_program(source)), 3)

    def test_reject_out_of_range(self):
        """Reject overflow instead of silently truncating instruction bits."""
        cases = ("R8=1", "R0=32768", "R0=-32769", "R0=M[2048]",
                 "M[R0+1024]=R1", "M[R0+0]=R8", "R0=sgn(M[2048])")
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    parse_program(source)

    def test_invalid_syntax(self):
        """Reject trailing tokens, expressions and unsupported commands."""
        cases = ("r0=1", "R0=1+2", "R0=1 extra", "R0=1.5",
                 "M[4]=R1", "M[R0+-1]=R2", "R0=M[-1]", "halt")
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    parse_program(source)

    def test_line_number(self):
        """Report original line numbers including comments and blank lines."""
        with self.assertRaisesRegex(ValueError, "Line 4:"):
            parse_program("# hello\n\nR0=2\nwrong")

    def test_empty_program(self):
        """An empty or comment-only file is not a program."""
        for source in ("", "\n# comment\n"):
            with self.assertRaisesRegex(ValueError, "no instructions"):
                parse_program(source)

    def test_model_validation(self):
        """Reject unknown opcodes and invalid raw field shapes."""
        cases = ((2, 0, 0), (0, 0, 0), (1, 65536, 0),
                 (1, -1, 0), (1, 0, 0, 1), (1, True, 0))
        for args in cases:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    Instruction(*args)

    def test_display(self):
        """Use the field labels of the official testing examples."""
        actual = parse_program("M[R2+88]=R6")[0].describe()
        self.assertEqual(actual, "A=0, B=88, C=2, D=6")
