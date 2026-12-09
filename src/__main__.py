"""Assembler and interpreter entry point."""

import sys

from .cli import parse_args
from .assembler import assemble_file
from .codec import encode, format_bytes
from .interpreter import interpret_file
from .spec import FAILURE, SUCCESS


def dispatch(args):
    """Run the selected command and report its observable result."""
    if args.command == "assemble":
        program = assemble_file(args.input, args.output)
        print(f"Assembled instructions: {len(program)}")
        if args.test:
            for instruction in program:
                print(format_bytes(encode(instruction)))
    else:
        machine = interpret_file(args.input, args.output, args.start, args.end)
        print(f"Executed instructions: {machine.executed}")
        print(f"XML saved: {args.output.resolve()}")


def main(argv=None):
    """Run one operation and report errors without a Python traceback."""
    args = parse_args(argv)
    try:
        dispatch(args)
        return SUCCESS
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return FAILURE


if __name__ == "__main__":
    raise SystemExit(main())
