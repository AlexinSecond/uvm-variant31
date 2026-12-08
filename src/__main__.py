"""Stage 2 entry point: create a binary file and show test bytes."""

import sys

from .cli import parse_args
from .assembler import assemble_file
from .codec import encode, format_bytes
from .spec import FAILURE, SUCCESS


def main(argv=None):
    """Assemble text and report errors without a Python traceback."""
    args = parse_args(argv)
    try:
        program = assemble_file(args.input, args.output)
        print(f"Assembled instructions: {len(program)}")
        if args.test:
            for instruction in program:
                print(format_bytes(encode(instruction)))
        return SUCCESS
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return FAILURE


if __name__ == "__main__":
    raise SystemExit(main())
