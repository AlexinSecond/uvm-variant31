"""Demonstrate expected user errors using disposable files."""

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME_ERROR = 1
USAGE_ERROR = 2
TIMEOUT = 30


def expect_error(arguments, expected):
    """Require the documented exit code and a concise diagnostic."""
    result = subprocess.run([sys.executable, "-m", "src", *map(str, arguments)],
                            cwd=ROOT, capture_output=True, text=True,
                            errors="replace", timeout=TIMEOUT)
    print(result.stderr.strip())
    if result.returncode != expected or "Traceback" in result.stderr:
        raise RuntimeError(f"Unexpected error result: {result.returncode}")


def main():
    """Exercise syntax, range, binary and required-argument errors."""
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "bad.asm"
        binary = Path(folder) / "bad.bin"
        output = Path(folder) / "dump.xml"
        for content in ("R8=1", "R0=1+2", "R0=32768"):
            source.write_text(content, encoding="utf-8")
            expect_error(["assemble", "-i", source, "-o", binary],
                         RUNTIME_ERROR)
        binary.write_bytes(b"\x02\x00\x00")
        base = ["run", "-i", binary, "-o", output]
        expect_error([*base, "--start", "0", "--end", "9"], RUNTIME_ERROR)
        expect_error([*base, "--start", "9", "--end", "0"], RUNTIME_ERROR)
        expect_error(["assemble"], USAGE_ERROR)
    print("All expected errors were handled.")


if __name__ == "__main__":
    main()
