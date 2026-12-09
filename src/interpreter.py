"""Run a binary program and save an XML memory dump."""

from .dump import check_dump_range, dump_xml
from .files import check_paths, save_bytes
from .machine import Machine


def interpret_file(source, destination, start, end):
    """Preserve previous output when loading or execution fails."""
    check_paths(source, destination)
    check_dump_range(start, end)
    machine = Machine(source.read_bytes()).run()
    save_bytes(destination, dump_xml(machine, start, end))
    return machine
