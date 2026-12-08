"""Protect source files and replace results only after successful work."""

import os
import tempfile
from pathlib import Path


def check_paths(source, destination):
    """Reject identical paths and hard links to the source file."""
    source, destination = Path(source), Path(destination)
    same = source.resolve() == destination.resolve()
    if source.exists() and destination.exists():
        same = same or source.samefile(destination)
    if same:
        raise ValueError("Input and output must be different files")
    if destination.is_dir():
        raise ValueError("Output must be a file, not a directory")


def save_bytes(destination, content):
    """Atomically replace output, cleaning temporary files on failure."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(dir=destination.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(content)
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
