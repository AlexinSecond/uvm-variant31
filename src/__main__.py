"""Stage 1 entry point: print the intermediate representation."""

import sys

from .cli import parse_args
from .parser import parse_program
from .spec import FAILURE, SUCCESS


def main(argv=None):
    """Parse source text; binary output will be added in stage 2."""
    args = parse_args(argv)
    try:
        program = parse_program(args.input.read_text(encoding="utf-8-sig"))
        print(f"Parsed instructions: {len(program)}")
        if args.test:
            for instruction in program:
                print(instruction.describe())
        return SUCCESS
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return FAILURE


if __name__ == "__main__":
    raise SystemExit(main())
