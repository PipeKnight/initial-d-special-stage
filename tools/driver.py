"""Link a second runner, build/ps2run-drive, that contains the test driver. The normal runner is not changed."""
import argparse
from pathlib import Path
import shlex
import subprocess

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--work", type=Path, required=True)
build = parser.parse_args().work.resolve() / "build"
source = ROOT / "local/backend/runtime/src/system.cpp"
text = source.read_text()
begin, call = "void apply_presses() {", "    apply_presses();\n"
if text.count(begin) != 1 or text.count(call) != 1:
    raise SystemExit("system.cpp has changed: update tools/driver.py")
text = text.replace(begin, (ROOT / "tools/driver.inc").read_text() + "\n" + begin).replace(call, call + "    test_drive();\n")
text = "#include <cmath>\n#include <cstring>\n" + text
patched, item = build / "drive-system.cpp", build / "drive-system.o"
patched.write_text(text)
commands = subprocess.run(["ninja", "-t", "commands", "ps2run"], cwd=build, check=True, capture_output=True, text=True).stdout.splitlines()
compile_line = next(l for l in commands if l.endswith("-c " + str(source)))
words = shlex.split(compile_line)
words[words.index("-o") + 1] = str(item)
words[-1] = str(patched)
for flag in ("-MD", "-MT", "-MF"):
    at = words.index(flag)
    del words[at:at + (1 if flag == "-MD" else 2)]
words += [f"-I{source.parent}"]
subprocess.run(words, cwd=build, check=True)
link = next(l for l in commands if "-o ps2run " in l).split("&&")[1]
words = shlex.split(link)
words[words.index("-o") + 1] = "ps2run-drive"
words.insert(words.index("libps2game.a"), str(item))
subprocess.run(words, cwd=build, check=True)
print(build / "ps2run-drive")
