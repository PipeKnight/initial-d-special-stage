"""Give the game the way of the triggers, or of a wheel's pedals, as its own analog pedals.

The game knows gradual pedals, but reads them from Logitech's USB wheel only; for a controller they are always 0, and accelerator and brake are switches.
IDCalcDevVol takes the value for one pedal just before it asks whether the button is held. There the translated code now asks pedal_value (patches/
game-pedals.patch), which knows the button the player has chosen for that pedal. It gives back the 0 for keys, buttons and the layout
classic, so the game then does exactly what it did."""
LOAD = "    c.r[3].sd[0] = static_cast<std::int16_t>(ld16((c.r[3].w[0])));\n"
ASK = "    c.r[3].sd[0] = pedal_value(ld32((c.r[5].w[0] + 4u)), static_cast<std::int32_t>(c.r[3].sd[0]));  // tools/pedals.py\n"
NEXT = "    set32(c.r[4], c.r[3].w[0] << 8);\n    c.r[1].d[0] = c.r[4].sd[0] < 33ll ? 1ull : 0ull;\n"


def apply(folder):
    """Change the translated code in this folder; true when the place was there. Versions 1.01 and 2.00 have it once each."""
    found = [(unit, text) for unit in sorted(folder.glob("unit_*.cpp")) if LOAD + NEXT in (text := unit.read_bytes().decode())]
    if len(found) != 1 or found[0][1].count(LOAD + NEXT) != 1:
        return False
    unit, text = found[0]
    unit.write_bytes(text.replace(LOAD + NEXT, LOAD + ASK + NEXT).encode())
    return True
