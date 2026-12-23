#!/usr/bin/env python3
"""Time Myogi night races 3 and 4 with every vector program prepared, and with all of them interpreted.

    measure_races.py DISC WORK CHECKPOINT3 CHECKPOINT4 CARD [--gs vulkan] [--cpus 0-3]

Each run resumes a checkpoint just before the start signal and replays the recorded buttons. The runtime's PS2_TIME switch gives the
wall time per frame of a fixed range, unpaced and without pictures. "Prepared" uses the vector programs compiled in WORK/vu and stops
if the runner had to compile another one. "Interpreted" is the worst case for a device that has none of them.
Nothing here is evidence unless the processor cores are otherwise idle; the load average is printed for that reason.
"""
import argparse
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(args, race, state, first, count, interpreted):
    left = args.deadline - time.monotonic()
    if left < 5:
        raise SystemExit("Out of time; the lines above are complete")
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        card = Path(folder) / "card.ps2"
        shutil.copyfile(args.card, card)
        command = [args.work / "build/ps2run", args.work / "game/SLPM_652.68", "--disc", args.disc, "--ntsc",
                   "--game-dir", folder, "--quick-dir", folder, "--no-record", "--memcard", card, "--load-state", state, "--frames", first + count + 5, "--misses", Path(folder) / "misses.txt"]
        for line in (ROOT / f"tests/myogi-race-{race}.inputs").read_text().splitlines():
            if line and line[0] != "#" and int(line.split(":")[0]) >= 7200:
                command += ["--press", line]
        env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
        env.update(PS2_EE_LIVE="0", PS2_VU_LIVE=str(args.work / "vu"), PS2_VU_CXX=shutil.which("clang++"), PS2_NO_LOG_COPY="1",
                   PS2_TIME=f"{first},{count}", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        env.update({"PS2_GS": "cpu"} if args.gs == "cpu" else {"PS2_GPU_BACKEND": "vulkan"})
        if interpreted:
            env["PS2_VU_INTERPRET"] = "1"
        prefix = ["taskset", "-c", args.cpus] if args.cpus else []
        try:
            text = subprocess.run([*prefix, *map(str, command)], cwd=args.work / "game", env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, timeout=min(args.limit, left)).stdout.decode(errors="replace")
        except subprocess.TimeoutExpired:
            raise SystemExit(f"race {race}: a run was stopped by the time limit; the lines above are complete") from None
    took = re.search(r"\[time\] frames .*?: ([\d.]+) ms", text)
    if not took:
        raise SystemExit(f"race {race}: no time line\n{text[-800:]}")
    if not interpreted and "new vector programs compiled" in text:
        raise SystemExit(f"race {race}: a vector program was missing; the run is not a prepared one")
    return float(took[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("disc", "work", "state3", "state4", "card"):
        parser.add_argument(name, type=lambda p: Path(p).resolve())
    parser.add_argument("--gs", choices=("cpu", "vulkan"), default="vulkan")
    parser.add_argument("--cpus", help="cores for taskset")
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--frames", type=int, default=1800, help="frames per prepared run, from 7500 on")
    parser.add_argument("--slow-frames", type=int, default=300, help="frames per interpreted run")
    parser.add_argument("--limit", type=int, default=120, help="seconds before one run is stopped")
    parser.add_argument("--total", type=int, default=540, help="seconds for everything")
    args = parser.parse_args()
    began = time.monotonic()
    args.deadline = began + args.total
    for race, state in ((3, args.state3), (4, args.state4)):
        for label, count, interpreted, repeat in (("prepared", args.frames, False, args.repeat),
                                                  ("prepared, short range", args.slow_frames, False, 1),
                                                  ("interpreted, short range", args.slow_frames, True, 1)):
            times = [run(args, race, state, 7500, count, interpreted) for _ in range(repeat)]
            print(f"race {race}, {label}, {count} frames: {' '.join(f'{t:.2f}' for t in times)} ms per frame", flush=True)
    print(f"{time.monotonic() - began:.0f} s in all, {args.gs}, load average {os.getloadavg()[0]:.1f}")


if __name__ == "__main__":
    main()
