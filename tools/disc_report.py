"""What a refused disc image is: sizes and sums of the image and of its boot program, the volume's name and dates.

The setup writes these lines into its log, so that a player's report says which disc it was. They hold no path and no game data."""
import argparse
import hashlib
from pathlib import Path
import re
import struct

# (bytes from one sector to the next, where its 2048 bytes of data begin)
LAYOUTS = ((2048, 0), (2352, 24), (2352, 16), (2336, 8), (2448, 24))


def text(data):
    return re.sub(r"[^\x20-\x7e]", ".", data.split(b"\0")[0].decode("latin-1")).strip() or "-"


def crc(program):
    """The sum by which PCSX2 names a program: all its 32-bit words, exclusive or."""
    words, value = struct.unpack(f"<{len(program) // 4}I", program[:len(program) // 4 * 4]), 0
    for word in words:
        value ^= word
    return f"{value:08X}"


def volume(file, size):
    """Lines about the volume and the boot program."""
    def sector(lba):
        file.seek(lba * stride + start)
        return file.read(2048)

    def read(lba, length):
        return b"".join(sector(lba + i) for i in range((min(length, 1 << 26) + 2047) // 2048))[:length]

    def find(folder, name):
        data = read(*folder)
        for base in range(0, len(data), 2048):
            pos = base
            while pos + 33 < min(base + 2048, len(data)) and data[pos]:
                if data[pos + 33:pos + 33 + data[pos + 32]].split(b";")[0].upper() == name:
                    return struct.unpack_from("<I4xI", data, pos + 2)
                pos += data[pos]
        return None

    for stride, start in LAYOUTS:
        head = sector(16)
        if head[:6] == b"\x01CD001":
            break
    else:
        file.seek(0)
        yield f"no ISO 9660 volume; the file begins with {file.read(16).hex()}"
        return
    yield f"{size / stride:.2f} sectors of {stride} bytes, data at {start}; the volume has {struct.unpack_from('<I', head, 80)[0]}"
    yield (f"volume {text(head[40:72])}, publisher {text(head[318:446])}, prepared by {text(head[446:574])}, "
           f"created {text(head[813:829])}")
    root = struct.unpack_from("<I4xI", head, 158)
    config = find(root, b"SYSTEM.CNF")
    if not config:
        yield "no SYSTEM.CNF"
        return
    config = read(*config)
    boot, version = (re.search(rb"(?im)^\s*" + key + rb"\s*=\s*([\x21-\x7e]+)", config) for key in (b"BOOT2", b"VER"))
    yield f"boots {text(boot[1]) if boot else '-'}, version {text(version[1]) if version else '-'}"
    place = root
    for name in re.split(rb"[\\/]+", re.sub(rb"(?i)^cdrom0:[\\/]*|;.*$", b"", boot[1]).upper()) if boot else ():
        place = place and find(place, name)
    if boot and place:
        program = read(*place)
        yield (f"program {len(program)} bytes, CRC {crc(program)}, SHA-1 {hashlib.sha1(program).hexdigest()}, "
               f"SHA-256 {hashlib.sha256(program).hexdigest()}")


def lines(path):
    """The report, line by line. A damaged image ends it early; it never raises for one."""
    path = Path(path)
    size = path.stat().st_size
    with path.open("rb") as file:
        found = [f"{size} bytes"]
        try:
            found.extend(volume(file, size))
        except (struct.error, ValueError, OverflowError, MemoryError) as error:
            found.append(f"unreadable: {type(error).__name__}")
        md5, sha1 = hashlib.md5(), hashlib.sha1()
        file.seek(0)
        while block := file.read(1 << 22):
            md5.update(block)
            sha1.update(block)
        found.append(f"image MD5 {md5.hexdigest()}, SHA-1 {sha1.hexdigest()}")
    return ["Disc report: " + line for line in found]


def show(path):
    """Print the report; a refusal must not fail because of it."""
    try:
        print("\n".join(lines(path)), flush=True)
    except OSError as error:
        print(f"Disc report: the image cannot be read: {error.strerror}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    show(parser.parse_args().image)
