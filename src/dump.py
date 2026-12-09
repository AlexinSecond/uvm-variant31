"""XML view of an inclusive byte range and its signed data words."""

from xml.etree import ElementTree as xml

from .spec import MEMORY_SIZE, WORD_BYTES, ZERO


def check_dump_range(start, end):
    """Reject reversed ranges and addresses outside the shared memory."""
    if not ZERO <= start <= end < MEMORY_SIZE:
        raise ValueError(f"Dump range must satisfy 0 <= start <= end "
                         f"< {MEMORY_SIZE}")


def dump_xml(machine, start, end):
    """Include every selected byte and every complete word from start."""
    check_dump_range(start, end)
    root = xml.Element("memory", start=str(start), end=str(end),
                       address_unit="byte", word_bytes=str(WORD_BYTES),
                       byte_order="little", executed=str(machine.executed))
    byte_nodes = xml.SubElement(root, "bytes")
    for address in range(start, end + 1):
        xml.SubElement(byte_nodes, "byte", address=str(address),
                       value=str(machine.memory.data[address]))
    words = xml.SubElement(root, "words", signed="true")
    for address in range(start, end - WORD_BYTES + 2, WORD_BYTES):
        xml.SubElement(words, "word", address=str(address),
                       value=str(machine.memory.read_word(address)))
    xml.indent(root, space="  ")
    return xml.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"
