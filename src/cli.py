"""Command-line interface for assembler and interpreter."""

import argparse
from pathlib import Path


def parse_args(argv=None):
    """Require input and output paths, with optional test output."""
    parser = argparse.ArgumentParser(description="Variant 31 assembler")
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser("assemble", help="assemble text")
    assembler.add_argument("-i", "--input", type=Path, required=True)
    assembler.add_argument("-o", "--output", type=Path, required=True)
    assembler.add_argument("--test", action="store_true")
    interpreter = commands.add_parser("run", help="execute a binary")
    interpreter.add_argument("-i", "--input", type=Path, required=True)
    interpreter.add_argument("-o", "--output", type=Path, required=True)
    interpreter.add_argument("--start", type=int, required=True)
    interpreter.add_argument("--end", type=int, required=True)
    return parser.parse_args(argv)
