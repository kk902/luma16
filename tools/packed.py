"""Version 1 index frames. Widths 6, 11, 12. ID zero is the first entry."""
import struct


def pack(values, width):
    if width not in (6, 11, 12):
        raise ValueError("invalid width")
    output = bytearray(struct.pack(">BBI", 1, width, len(values)))
    buffer = bits = 0
    limit = 60 if width == 6 else 1 << width
    for value in values:
        if not 0 <= value < limit:
            raise ValueError("reserved or out of range")
        buffer = buffer << width | value
        bits += width
        while bits >= 8:
            bits -= 8
            output.append(buffer >> bits)
            buffer &= (1 << bits) - 1
    if bits:
        output.append(buffer << (8 - bits))
    return bytes(output)


def unpack(data):
    if len(data) < 6:
        raise ValueError("short header")
    version, width, count = struct.unpack(">BBI", data[:6])
    if version != 1 or width not in (6, 11, 12) or len(data) != 6 + (width*count+7)//8:
        raise ValueError("invalid frame")
    indices = []
    buffer = bits = 0
    for byte in data[6:]:
        buffer = buffer << 8 | byte
        bits += 8
        while bits >= width and len(indices) < count:
            bits -= width
            indices.append(buffer >> bits)
            buffer &= (1 << bits) - 1
    if buffer or (width == 6 and any(i >= 60 for i in indices)):
        raise ValueError("padding or reserved code")
    return width, indices
