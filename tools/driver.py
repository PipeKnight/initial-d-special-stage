"""Link a second runner, ps2run-drive, that contains the test driver. The normal runner is not changed.
With PS2_DRIVE_BLIND=1 the second runner draws nothing (use the software renderer): quick runs for tuning, no pictures."""
import argparse
from pathlib import Path
import shlex
import subprocess

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--work", type=Path, required=True)
parser.add_argument("--build", default="build-avx2", help="folder of the runner under --work")
args = parser.parse_args()
build = args.work.resolve() / args.build
runtime = Path(next(l for l in (build / "CMakeCache.txt").read_text().splitlines()
                    if l.startswith("CMAKE_HOME_DIRECTORY:")).split("=", 1)[1]) / "runtime/src"
begin, call, draw = "void apply_presses() {", "    apply_presses();\n", "        if (!trace::any() || trace::draw(s, needed)) {"
CHANGES = {
    "system.cpp": ("#include <cmath>\n#include <cstring>\n#include <vector>\n",
                   {begin: (ROOT / "tools/driver.inc").read_text() + "\n" + begin, call: call + "    test_drive();\n"}),
    "gs/gs.cpp": ("#include <algorithm>\n#include <cstdlib>\n",
                  {draw: '        static const unsigned long long every = std::getenv("PS2_DRIVE_BLIND") ? std::max(1ull, std::strtoull(std::getenv("PS2_DRIVE_BLIND"), nullptr, 10)) : 0;\n'
                         '        const bool blind = every && (every == 1 || (ps2::frame_count() + 3) % every >= 5);  // n > 1: draw around each n-th frame\n'
                         "        if (!blind && (!trace::any() || trace::draw(s, needed))) {"}),
}
commands = subprocess.run(["ninja", "-t", "commands", "ps2run"], cwd=build, check=True, capture_output=True, text=True).stdout.splitlines()
objects = []
for name, (includes, changes) in CHANGES.items():
    source = runtime / name
    text = source.read_text()
    for old, new in changes.items():
        if text.count(old) != 1:
            raise SystemExit(f"{name} has changed: update tools/driver.py")
        text = text.replace(old, new)
    text = includes + text
    patched = build / ("drive-" + source.name)
    item = patched.with_suffix(".o")
    objects.append(str(item))
    if item.is_file() and patched.is_file() and patched.read_text() == text:
        continue
    item.unlink(missing_ok=True)
    patched.write_text(text)
    words = shlex.split(next(l for l in commands if l.endswith("-c " + str(source))))
    words[words.index("-o") + 1] = str(item)
    words[-1] = str(patched)
    for flag in ("-MD", "-MT", "-MF"):
        at = words.index(flag)
        del words[at:at + (1 if flag == "-MD" else 2)]
    subprocess.run([*words, "-w", f"-I{source.parent}", f"-I{runtime}"], cwd=build, check=True)
words = shlex.split(next(l for l in commands if "-o ps2run " in l).split("&&")[1])
words[words.index("-o") + 1] = "ps2run-drive"
at = words.index("libps2game.a")
words[at:at] = objects
subprocess.run(words, cwd=build, check=True)
print(build / "ps2run-drive")
