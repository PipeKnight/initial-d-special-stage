"""Places in the boot program where code begins that the translator does not find by itself.

Two versions of the game are known, and each has its list, made by tools/scan_entries.py. A version is recognised by its code alone, so a
translation that only changes texts and tables is no new version. In a program with changed code, most of it is still the same but lies
elsewhere. There each place is searched for by the instructions that follow it, without the addresses inside them; config/entries.marks holds
their check sums. What cannot be found is translated when the game first needs it."""
import argparse
import collections
import hashlib
from pathlib import Path
import struct

CONFIG = Path(__file__).resolve().parents[1] / "config"
KNOWN = {  # SHA-256 of the code: version, list (named after the original program), played enough to go without translation while the game runs
    "8e289f5044fac7a2754872666f77b14f7a4611d2e05c6cc1ea0fca9b8e4135c2": ("1.01", CONFIG / "af2ae3185348.entries.txt", True),
    "a8ad89ec4713c9e494480eb108970d5aafb5aa6d7378ef663ad07c4bf8b54f93": ("2.00", CONFIG / "a4d4587c5069.entries.txt", False),
}
MARKS = CONFIG / "entries.marks"
LENGTH = 16  # instructions for a check sum
RETURN = 0x03E00008  # jr ra


def code(elf):
    """Address and words of the code. It ends with the last return before a stretch of 64 KB without any; data follows in the same segment."""
    offset, base, _, size = struct.unpack_from("<4I", elf, struct.unpack_from("<I", elf, 28)[0] + 4)
    words = struct.unpack_from(f"<{size // 4}I", elf, offset)
    last = 0
    for i, word in enumerate(words):
        if word == RETURN:
            if last and i - last > 0x4000:
                break
            last = i
    return base, words[:last + 2]


def digest(words):
    return hashlib.sha256(struct.pack(f"<{len(words)}I", *words)).hexdigest()


def sums(words):
    """A check sum for each instruction and those behind it. Jump targets and 16-bit numbers are left out: they change when something moves."""
    plain = [w & 0xFC000000 if w >> 26 in (2, 3) else w & 0xFFFF0000 if w >> 26 in (8, 9, 13, 15) or w >> 26 >= 24 and w >> 26 not in (28, 29) else w for w in words]
    data = struct.pack(f"<{len(plain)}I", *plain)
    return [hashlib.blake2b(data[i * 4:(i + LENGTH) * 4], digest_size=6).hexdigest() for i in range(len(words))]


def locate(elf):
    """The places of the known versions in this program, and how many of them there are in all. Of equal places the nearest one counts."""
    base, words = code(elf)
    marks = [line.split() for line in MARKS.read_text().splitlines()]
    wanted, where = {mark for _, mark in marks}, collections.defaultdict(list)
    for i, mark in enumerate(sums(words)):
        if mark in wanted:
            where[mark].append(base + i * 4)
    return sorted({min(where[mark], key=lambda at: abs(at - int(place, 16))) for place, mark in marks if mark in where}), len(marks)


def find(elf):
    """The list for this program, whether it is complete enough to go without translation while the game runs, and a sentence for the setup log."""
    found = hashlib.sha256(elf).hexdigest()[:12]
    try:
        words = code(elf)[1]
        version, listed, played = KNOWN.get(digest(words), (None, None, False))
        if version:
            changed = "" if listed.name.startswith(found) else "; texts or tables were changed, as by a translation"
            return [int(line, 16) for line in listed.read_text().split()], played, f"The program {found} has the code of version {version}{changed}"
        places, total = locate(elf)
    except struct.error:
        places, total = [], 0
    return places, False, (f"The code of the program {found} is neither that of version 1.01 nor that of 2.00. {len(places)} of {total} places where code begins were found in it. "
                           "The setup goes on; the rest is translated when the game first needs it, which can cause short stops")


def main():
    parser = argparse.ArgumentParser(description="Write config/entries.marks from the known programs")
    parser.add_argument("programs", type=Path, nargs="+", help="boot programs whose lists are in config/")
    lines, seen = [], set()
    for path in parser.parse_args().programs:
        base, words = code(path.read_bytes())
        marks = sums(words)
        version, listed, _ = KNOWN[digest(words)]
        for place in listed.read_text().split():
            mark = marks[(int(place, 16) - base) // 4]
            if (version == "1.01" or mark not in seen):
                lines.append(f"{place} {mark}\n")
        seen |= {line.split()[1] for line in lines}
    MARKS.write_text("".join(lines), newline="\n")
    print(len(lines), "places")


if __name__ == "__main__":
    main()
