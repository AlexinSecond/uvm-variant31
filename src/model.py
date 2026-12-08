"""Validated intermediate representation shared by all stages."""

from dataclasses import dataclass

from .spec import LAYOUTS, ZERO


@dataclass(frozen=True)
class Instruction:
    """Store the raw A, B, C and optional D instruction fields."""

    a: int
    b: int
    c: int
    d: int | None = None

    def __post_init__(self):
        """Reject unknown opcodes, missing fields and overflowing values."""
        if self.a not in LAYOUTS:
            raise ValueError(f"Unknown opcode: {self.a}")
        for name, _, width in LAYOUTS[self.a]:
            value = getattr(self, name)
            if type(value) is not int or not ZERO <= value < (1 << width):
                raise ValueError(f"Field {name.upper()} needs {width} bits")
        field_names = {name for name, _, _ in LAYOUTS[self.a]}
        if "d" not in field_names and self.d is not None:
            raise ValueError("Field D is not used by this instruction")

    def fields(self):
        """Return fields in the same order as the assignment tables."""
        return {name.upper(): getattr(self, name)
                for name, _, _ in LAYOUTS[self.a]}

    def describe(self):
        """Format the intermediate representation for test mode."""
        return ", ".join(f"{key}={value}"
                         for key, value in self.fields().items())
