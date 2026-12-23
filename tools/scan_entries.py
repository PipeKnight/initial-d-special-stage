"""Add function pointers found in the boot program, and addresses a probe reported missing, to the entry list."""
import argparse
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]


def code_end(program):
    """End of the code: the last "jr ra" before a stretch of 64 KB without any. Data follows the code in one segment."""
    data = program.read_bytes()
    offset, base, _, size = struct.unpack_from("<4I", data, struct.unpack_from("<I", data, 28)[0] + 4)
    last = 0
    for at in range(0, size, 4):
        if data[offset + at:offset + at + 4] == b"\x08\0\xe0\3":
            if last and at - last > 0x10000:
                break
            last = at
    return base + last + 8


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scripts", type=Path, help="scripts/ of AlexWooz/gt4-staticrecomp at fa4ce44e")
    parser.add_argument("program", type=Path)
    parser.add_argument("generated", type=Path)
    parser.add_argument("entries", type=Path, help="list to extend")
    parser.add_argument("--misses", type=Path, nargs="*", default=[])
    args = parser.parse_args()
    sys.path.insert(0, str(args.scripts.resolve()))
    import spec2_entry_seeds as seeds
    known = {int(t, 16) for t in args.entries.read_text().split()} if args.entries.exists() else set()
    end = code_end(args.program)
    candidates = set(seeds.collect(args.program, args.generated)["candidates"])
    found = {pc for pc in candidates if pc < end}
    print(f"code ends at {end:#x}, {len(candidates) - len(found)} candidates beyond it left out")
    missed = {int(t, 16) for path in args.misses if path.exists() for t in path.read_text().split()}
    result = known | found | missed
    args.entries.parent.mkdir(exist_ok=True)
    args.entries.write_text("".join(f"{pc:x}\n" for pc in sorted(result)))
    print(f"{len(found)} from the scan, {len(missed)} from probes ({len(missed - found)} the scan lacks), "
          f"{len(result - known)} new, {len(result)} in all")


if __name__ == "__main__":
    main()
