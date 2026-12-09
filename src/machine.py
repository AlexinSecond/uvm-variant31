"""Sequential fetch-decode-execute loop over shared machine memory."""

from .codec import decode
from .memory import Memory
from .spec import COMMAND_BYTES, LOAD, READ, REGISTER_COUNT, WRITE
from .spec import SIGN, ZERO, signed_word


class Machine:
    """Execute a headerless binary until its original byte length is reached."""

    def __init__(self, binary):
        """Load code at address zero and clear all registers and data."""
        if not binary or len(binary) % COMMAND_BYTES:
            raise ValueError("Binary must contain complete 3-byte commands")
        self.memory = Memory()
        self.memory.write(0, binary)
        self.program_end = len(binary)
        self.registers = [0] * REGISTER_COUNT
        self.pc = 0
        self.executed = 0

    def load(self, instruction):
        """Load a sign-extended immediate into register C."""
        self.registers[instruction.c] = signed_word(instruction.b)

    def read(self, instruction):
        """Read a data word at direct address C into register B."""
        self.registers[instruction.b] = self.memory.read_word(instruction.c)

    def write(self, instruction):
        """Store register D at the sum of register C and offset B."""
        address = self.registers[instruction.c] + instruction.b
        self.memory.write_word(address, self.registers[instruction.d])

    def sign(self, instruction):
        """Store -1, 0 or 1 for the signed word at direct address C."""
        value = self.memory.read_word(instruction.c)
        self.registers[instruction.b] = int(value > ZERO) - int(value < ZERO)

    def step(self):
        """Fetch current memory bytes afresh, allowing self-modifying code."""
        handlers = {LOAD: self.load, READ: self.read,
                    WRITE: self.write, SIGN: self.sign}
        try:
            instruction = decode(self.memory.read(self.pc, COMMAND_BYTES))
            handlers[instruction.a](instruction)
        except ValueError as error:
            raise ValueError(f"PC {self.pc}: {error}") from error
        self.pc += COMMAND_BYTES
        self.executed += 1

    def run(self):
        """Execute exactly the loaded program region in address order."""
        while self.pc < self.program_end:
            self.step()
        return self
