"""Run the official byte test, copy example, ALU and three vector tasks."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as xml

ROOT = Path(__file__).resolve().parents[1]
TIMEOUT = 30
EXPECTED_BYTES = bytes.fromhex("59 03 28 15 68 00 C0 42 06 EE 5E 00")


def command(*args):
    """Use the same interpreter for every command in the demonstration."""
    subprocess.run([sys.executable, "-m", "src", *map(str, args)],
                   cwd=ROOT, check=True, timeout=TIMEOUT)


def check_case(output_dir, name, start, end, expected):
    """Assemble, execute and compare saved XML words with known answers."""
    binary = output_dir / f"{name}.bin"
    result = output_dir / f"{name}.xml"
    command("assemble", "-i", ROOT / "examples" / f"{name}.asm",
            "-o", binary)
    command("run", "-i", binary, "-o", result,
            "--start", start, "--end", end)
    words = xml.parse(result).getroot().find("words")
    actual = [int(word.attrib["value"]) for word in words]
    if actual != expected:
        raise ValueError(f"{name}: expected {expected}, got {actual}")
    print(f"PASS {name}: {actual}", flush=True)


def demonstrate(output_dir):
    """Check every required example, leaving results for inspection."""
    binary = output_dir / "spec.bin"
    command("assemble", "-i", "examples/spec.asm", "-o", binary, "--test")
    if binary.read_bytes() != EXPECTED_BYTES:
        raise ValueError("Official byte sequences do not match")
    print("PASS official bytes", flush=True)
    check_case(output_dir, "copy", 1100, 1105, [-7, 0, 25])
    check_case(output_dir, "sign", 1000, 1005, [-1, 0, 1])
    manifest = ROOT / "examples/vectors/expected.json"
    for name, case in json.loads(manifest.read_text()).items():
        check_case(output_dir, f"vectors/{name}", case["start"],
                   case["end"], case["expected"])
    print("All examples passed.", flush=True)


def main():
    """Accept an optional folder for all generated demonstration files."""
    parser = argparse.ArgumentParser(description="Verify all VM examples")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "output")
    args = parser.parse_args()
    demonstrate(args.output_dir.resolve())


if __name__ == "__main__":
    main()
