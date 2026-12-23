"""Read the compiler debug data (DWARF 1) that SLPM-65268 version 1.01 still carries: functions, variables, structures.
Names come from the disc: write the output under local/, not into Git."""
import argparse
from pathlib import Path
import struct

BASIC = {1: "char", 2: "s8", 3: "u8", 4: "short", 5: "s16", 6: "u16", 7: "int", 8: "s32", 9: "u32", 10: "long", 11: "s64",
         12: "u64", 13: "ptr", 14: "float", 15: "double", 0x14: "void", 0x15: "bool"}
MEMBER, ARRAY, FUNCTIONS, VARIABLES = 0x0D, 0x01, (0x06, 0x14), (0x07, 0x0C)
SIBLING, LOCATION, NAME, FUNDAMENTAL, MODIFIED, USER, MODIFIED_USER, SUBSCRIPTS, SIZE, LOW, HIGH = 1, 2, 3, 5, 6, 7, 8, 0xA, 0xB, 0x11, 0x12


def debug_section(data):
    table, = struct.unpack_from("<I", data, 32)
    count, names = struct.unpack_from("<2H", data, 48)
    sections = [struct.unpack_from("<10I", data, table + 40 * i) for i in range(count)]
    for s in sections:
        at = sections[names][4] + s[0]
        if data[at:data.index(b"\0", at)] == b".debug":
            return data[s[4]:s[4] + s[5]]
    raise SystemExit("This program has no .debug section")


class Debug:
    def __init__(self, data):
        b, at, self.entries, self.index = debug_section(data), 0, [], {}
        while at + 4 <= len(b):
            length, = struct.unpack_from("<I", b, at)
            if length < 4:
                raise SystemExit(f"Broken debug entry at {at:#x}")
            tag, values = 0, {}
            if length >= 8:
                tag, = struct.unpack_from("<H", b, at + 4)
                p, end = at + 6, at + length
                while p + 2 <= end:
                    attribute, = struct.unpack_from("<H", b, p)
                    p, form = p + 2, attribute & 15
                    if form in (1, 2, 5, 6, 7):
                        size = {5: 2, 7: 8}.get(form, 4)
                        value, p = int.from_bytes(b[p:p + size], "little"), p + size
                    elif form in (3, 4):
                        width = 2 if form == 3 else 4
                        size = int.from_bytes(b[p:p + width], "little")
                        value, p = b[p + width:p + width + size], p + width + size
                    elif form == 8:
                        stop = b.index(b"\0", p)
                        value, p = b[p:stop].decode("latin1"), stop + 1
                    else:
                        raise SystemExit(f"Unknown attribute form {form} at {at:#x}")
                    values[attribute >> 4] = value
            self.index[at] = len(self.entries)
            self.entries.append((at, tag, values))
            at += length

    def type(self, v):
        if FUNDAMENTAL in v:
            return BASIC.get(v[FUNDAMENTAL], hex(v[FUNDAMENTAL]))
        if MODIFIED in v:
            return BASIC.get(int.from_bytes(v[MODIFIED][-2:], "little"), "?") + "*" * (len(v[MODIFIED]) - 2)
        if USER in v:
            return self.user(v[USER])
        if MODIFIED_USER in v:
            return self.user(int.from_bytes(v[MODIFIED_USER][-4:], "little")) + "*" * (len(v[MODIFIED_USER]) - 4)
        return "void"

    def user(self, at):
        if at not in self.index:
            return f"@{at:x}"
        _, tag, v = self.entries[self.index[at]]
        if tag != ARRAY:
            return f"{v.get(NAME, 'anon')}@{at:x}"
        s, p, sizes = v[SUBSCRIPTS], 0, ""
        while p < len(s) and s[p] == 0:
            last, = struct.unpack_from("<I", s, p + 7)
            sizes += f"[{(last + 1) & 0xFFFFFFFF}]"
            p += 11
        if p >= len(s) or s[p] != 8:
            return "array" + sizes
        attribute, = struct.unpack_from("<H", s, p + 1)
        q, form = p + 3, attribute & 15
        if form in (2, 5):
            value = int.from_bytes(s[q:q + (2 if form == 5 else 4)], "little")
        else:
            value = s[q + 2:q + 2 + int.from_bytes(s[q:q + 2], "little")]
        return self.type({attribute >> 4: value}) + sizes

    def functions(self):
        return sorted((v[LOW], v.get(HIGH, 0), v.get(NAME, "?")) for _, t, v in self.entries if t in FUNCTIONS and LOW in v)

    def variables(self):
        return sorted({(int.from_bytes(v[LOCATION][1:], "little"), v.get(NAME, "?"), self.type(v)) for _, t, v in self.entries
                       if t in VARIABLES and len(v.get(LOCATION, b"")) == 5 and v[LOCATION][0] == 3})

    def members(self, at):
        _, _, v = self.entries[self.index[at]]
        for start, tag, m in self.entries[self.index[at] + 1:]:
            if start >= v.get(SIBLING, 0):
                return
            if tag == MEMBER:
                yield int.from_bytes(m[LOCATION][1:5], "little"), m.get(NAME, "?"), self.type(m)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program", type=Path)
    parser.add_argument("what", choices=("functions", "variables", "struct"))
    parser.add_argument("reference", nargs="*", help="for struct: the hexadecimal number after @ in a type")
    args = parser.parse_args()
    debug = Debug(args.program.read_bytes())
    if args.what == "functions":
        for low, high, name in debug.functions():
            print(f"{low:08x} {high:08x} {name}")
    elif args.what == "variables":
        for at, name, kind in debug.variables():
            print(f"{at:08x} {name} {kind}")
    else:
        for reference in args.reference:
            at = int(reference, 16)
            print(debug.user(at), "size", debug.entries[debug.index[at]][2].get(SIZE))
            for offset, name, kind in debug.members(at):
                print(f"  {offset:5x} {name} {kind}")


if __name__ == "__main__":
    main()
