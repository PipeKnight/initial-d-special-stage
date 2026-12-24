"""Translate and build the runner locally from a disc image. Nothing here belongs in Git."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

import backend
import disc


ROOT = Path(__file__).resolve().parents[1]
# Never without -ffp-contract=off: fused operations round differently from the console. The runner compiles vector programs with
# the instructions it was built for itself (runtime/src/live_build.cpp).
FLAGS = {"sse2": "-ffp-contract=off", "sse4.1": "-msse4.1 -ffp-contract=off", "avx2": "-mavx2 -ffp-contract=off"}


def best_cpu(compiler):
    """What the compiler reports for this computer; sse2 also stands for other processors."""
    macros = subprocess.run([compiler, "-march=native", "-dM", "-E", "-x", "c++", "/dev/null"], capture_output=True, text=True).stdout
    return next((name for name, macro in (("avx2", "__AVX2__"), ("sse4.1", "__SSE4_1__"))
                 if re.search(rf"^#define {macro} 1$", macros, re.M)), "sse2")


def translate(tool, elf, entries, output):
    fresh = output.with_name(output.name + ".new")
    shutil.rmtree(fresh, ignore_errors=True)
    command = [tool, elf, "--out", fresh, "--stats"]
    if entries.is_file() and entries.stat().st_size:
        command += ["--entries", entries]
    report = subprocess.check_output(command, text=True)
    (output.parent / "translation.txt").write_text(report)
    print(report[:3000], flush=True)
    stops = sum(p.read_bytes().count(b"stop(") for p in fresh.glob("unit_*.cpp"))
    print(f"units {len(list(fresh.glob('unit_*.cpp')))}, unsupported-instruction stops {stops}")
    if not re.search(r"rejected seeds 0\b", report):
        print("WARNING: some entry seeds were rejected")
    # Keep the modification time of unchanged units so that Ninja reuses their objects.
    output.mkdir(exist_ok=True)
    names = {p.name for p in fresh.iterdir()}
    for old in output.iterdir():
        if old.name not in names:
            old.unlink()
    for item in fresh.iterdir():
        target = output / item.name
        if not target.is_file() or target.read_bytes() != item.read_bytes():
            item.replace(target)
    shutil.rmtree(fresh)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--disc", type=Path, required=True)
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--downloads", type=Path, default=ROOT / "local/downloads")
    parser.add_argument("--cxx", default="clang++")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--cpu", choices=[*FLAGS, "auto"], default="auto",
                        help="instructions the runner may use; every kind has its own folder, build-CPU")
    args = parser.parse_args()
    if args.cpu == "auto":
        args.cpu = best_cpu(args.cxx)
    print("Processor instructions:", args.cpu, flush=True)
    work = args.work.resolve()
    game = work / "game"
    subprocess.run([sys.executable, "-B", ROOT / "tools/disc.py", args.disc, game], check=True)
    program = disc.inspect(disc.Iso(args.disc))[0]["program"]
    source = work / "backend"
    backend.prepare(source, args.downloads)
    build = work / f"build-{args.cpu}"
    configure = ["cmake", "-S", source, "-B", build, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
                 f"-DCMAKE_CXX_COMPILER={args.cxx}", f"-DCMAKE_CXX_FLAGS={FLAGS[args.cpu]}",
                 "-DCMAKE_REQUIRE_FIND_PACKAGE_SDL2=ON"]
    make = ["cmake", "--build", build, "-j", str(args.jobs), "--target"]
    subprocess.run([*configure, "-DPS2_GENERATED="], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([*make, "eerecomp"], check=True)
    # Entries that only running the game reveals (found by tools/probe.py) are addresses, not game code.
    seeds = ROOT / "config" / (hashlib.sha256((game / program).read_bytes()).hexdigest()[:12] + ".entries.txt")
    translate(build / "eerecomp", game / program, seeds, game / "generated")
    subprocess.run([*configure, f"-DPS2_GENERATED={game / 'generated'}"], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([*make, "ps2run"], check=True)
    runner = build / "ps2run"
    print(f"{runner}: SHA-256 {hashlib.sha256(runner.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
