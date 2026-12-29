"""Identify an Initial D: Special Stage disc by its contents and extract its boot program."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct

# Serial of each edition of this game -> video option for the runner. SLPM-65268 exists as version 1.01 and 2.00. No disc with one of the other
# serials was at hand; tools/entries.py finds out which program it holds.
EDITIONS = {"SLPM-65268": "--ntsc", "SLPM-74420": "--ntsc", "SLPM-68509": "--ntsc", "SCAJ-25008": "--ntsc"}
ORIGINAL = "af2ae3185348cd6824f4f18e1c292f7a7cd51419e9ca897a2796799bb100f2c9"  # the boot program of version 1.01


class Iso:
    def __init__(self, path):
        self.stream = open(path, "rb")
        self.stream.seek(0, 2)
        self.length = self.stream.tell()
        volume = self.at(16 * 2048, 2048) if self.length >= 17 * 2048 else b""
        if volume[1:6] != b"CD001":
            self.stream.close()
            raise ValueError("This file is not a plain .iso disc image. Images in other forms, such as .chd, .cso or .bin, have to be converted to .iso first")
        self.label = volume[40:72].decode("ascii", "replace").strip()
        self.created = volume[813:829].decode("ascii", "replace")
        self.volume_bytes = struct.unpack_from("<I", volume, 80)[0] * 2048
        self.files = {}
        self.walk("/", *struct.unpack_from("<I4xI", volume, 158), depth=0)

    def at(self, offset, size):
        self.stream.seek(offset)
        data = self.stream.read(size)
        if len(data) != size:
            raise ValueError(f"Truncated image: {size} bytes at {offset:#x}")
        return data

    def walk(self, prefix, sector, size, depth):
        if depth > 8 or size > 4 << 20:
            raise ValueError("Unreasonable directory")
        data = self.at(sector * 2048, size)
        at = 0
        while at < size:
            length = data[at]
            if not length:
                at = (at // 2048 + 1) * 2048
                continue
            entry = data[at:at + length]
            at += length
            name = entry[33:33 + entry[32]]
            if name in (b"\0", b"\1"):
                continue
            extent, bytes_ = struct.unpack_from("<I4xI", entry, 2)
            path = prefix + name.decode("ascii", "replace")
            if entry[25] & 2:
                self.walk(path + "/", extent, bytes_, depth + 1)
            else:
                self.files[path.upper()] = (extent, bytes_)

    def read(self, path, limit=16 << 20):
        extent, size = self.files[path.upper()]
        if size > limit:
            raise ValueError(f"{path} is too large")
        return self.at(extent * 2048, size)


def check_program(data):
    if len(data) < 52 or data[:7] != b"\x7fELF\1\1\1" or data[16:20] != b"\2\0\10\0":
        raise ValueError("The boot program is not a 32-bit MIPS executable")
    entry, start = struct.unpack_from("<II", data, 24)
    count = struct.unpack_from("<H", data, 44)[0]
    segments = []
    for i in range(count):
        kind, offset, base, _, size, memory, flags = struct.unpack_from("<7I", data, start + 32 * i)
        if kind == 1:
            if offset + size > len(data) or size > memory or base + memory > 32 << 20:
                raise ValueError("Invalid EE load segment")
            segments.append((base, size, memory, flags))
    if not any(base <= entry < base + size for base, size, _, _ in segments):
        raise ValueError("EE entry is outside the loaded program")
    return entry, segments


def inspect(iso):
    config = dict(re.findall(r"^\s*(\w+)\s*=\s*(\S+)", iso.read("/SYSTEM.CNF;1", 4096).decode("ascii", "replace"), re.M))
    boot = re.fullmatch(r"cdrom0:\\+([A-Za-z0-9_.\\]+;1)", config.get("BOOT2", ""))
    if not boot:
        raise ValueError("Unsupported boot path: " + str(config.get("BOOT2")))
    path = "/" + boot[1].replace("\\", "/")
    program = iso.read(path)
    entry, segments = check_program(program)
    return {
        "program": path.rsplit("/", 1)[1].split(";")[0], "version": config.get("VER"), "video": config.get("VMODE"),
        "label": iso.label, "created": iso.created, "image_bytes": iso.length, "volume_bytes": iso.volume_bytes,
        "elf_bytes": len(program), "elf_sha256": hashlib.sha256(program).hexdigest(), "entry": hex(entry),
        "segments": [[hex(a), hex(b), hex(c), d] for a, b, c, d in segments], "files": len(iso.files),
    }, program


def identify(iso):
    """The serial, the name and bytes of the boot program and the fields of SYSTEM.CNF; refuses other games."""
    if "/SYSTEM.CNF;1" not in iso.files:
        raise ValueError("No SYSTEM.CNF: not a PlayStation 2 game disc")
    fields = dict(re.findall(r"^\s*(\w+)\s*=\s*(\S+)", iso.read("/SYSTEM.CNF;1", 4096).decode("ascii", "replace"), re.M))
    boot = re.fullmatch(r"cdrom0:\\?([^;\s]+)(?:;1)?", fields.get("BOOT2", ""), re.I)
    if not boot:
        raise ValueError("SYSTEM.CNF names no boot program")
    program = boot[1].upper()
    serial = re.fullmatch(r"([A-Z]{4})_(\d{3})\.(\d{2})", program)
    serial = f"{serial[1]}-{serial[2]}{serial[3]}" if serial else program
    if serial not in EDITIONS:
        raise ValueError(f"Expected Initial D: Special Stage {', '.join(EDITIONS)}; found {serial}")
    data = iso.read(f"/{program};1")
    if data[:4] != b"\x7fELF":
        raise ValueError(f"{program} is not a program")
    complete(iso)
    return serial, program, data, fields


def complete(iso):
    """A copy that was cut off still starts, and the game waits for ever for the first file behind its end. The size that the disc states is no
    measure: a good copy may leave out the empty sectors at its end."""
    needed, name = max((start + (size + 2047) // 2048, name) for name, (start, size) in iso.files.items() if size)
    if needed > iso.length // 2048:
        raise ValueError(f"This disc image is incomplete: it ends after {iso.length / 1e6:.0f} MB, but {name} reaches to {needed * 2048 / 1e6:.0f} MB. "
                         "Copy the disc or the image again")


def quick_folder(iso, elf):
    """Where the quick saves lie, below the player's folder. A quick save holds the whole memory with the game's code, and the places of the disc's
    files, so one of another version or of a translated disc must not be loaded. The original version 1.01 keeps the place it always had."""
    key = hashlib.sha256(elf)
    if key.hexdigest() == ORIGINAL:
        return "."
    key.update(repr(sorted(iso.files.items())).encode())
    return f"quick-{key.hexdigest()[:8]}"


def prepare(iso, game):
    """Write the boot program and a short description of the disc for tools/build.py."""
    serial, program, data, fields = identify(iso)
    game.mkdir(parents=True, exist_ok=True)
    (game / program).write_bytes(data)
    info = {"serial": serial, "program": program, "video": EDITIONS[serial], "system_cnf": fields,
            "elf_sha256": hashlib.sha256(data).hexdigest(), "files": len(iso.files)}
    (game / "disc.json").write_text(json.dumps(info, indent=2) + "\n")
    return info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("output", type=Path, nargs="?", help="write the boot program and dependency list here")
    parser.add_argument("--list", action="store_true", help="hash every file on the disc")
    args = parser.parse_args()
    iso = Iso(args.image)
    info, program = inspect(iso)
    print(json.dumps(info, indent=1))
    if args.list:
        for path, (sector, size) in sorted(iso.files.items()):
            digest = hashlib.sha256()
            for at in range(0, size, 1 << 24):
                digest.update(iso.at(sector * 2048 + at, min(size - at, 1 << 24)))
            print(f"{digest.hexdigest()}  {sector:8} {size:11} {path}")
    if info["program"] != "SLPM_652.68":
        raise SystemExit("Not Initial D: Special Stage: expected SLPM_652.68, found " + info["program"])
    if iso.length < iso.volume_bytes:
        print(f"Warning: image is {iso.volume_bytes - iso.length} bytes shorter than its volume")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        target = args.output / info["program"]
        if target.exists() and target.read_bytes() != program:
            raise SystemExit("A different program is already there; use a new directory")
        target.write_bytes(program)
        (args.output / "disc.json").write_text(json.dumps(info, indent=1) + "\n")


if __name__ == "__main__":
    main()
