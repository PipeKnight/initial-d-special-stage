#!/usr/bin/env python3
"""Time arcade races frame by frame, for several builds, scales and sets of processor cores.

    measure_races.py DISC --prepare                                  # any time: compile every vector program the races ask for
    measure_races.py DISC --cores 12-19 --cores 12-13                # on an idle machine

Each run resumes a state saved just before the start signal, replays the recorded buttons and lets the runtime write the wall time of
every frame (PS2_FRAME_LOG), unpaced, through the window code but without a screen. SDL's own software drawing of the finished picture
is left out, because players get it from the graphics card. A run that had to interpret or compile a vector program stops the script.
WORK/states holds a state of frame 7200 for each race: myogi-3, myogi-4 and happogahara-1 (night, dry), akagi-2 (day, rain) and
irohazaka-1 (day, dry). They are local, like the card. Without --race it times the first three.
"Low" is the average rate of the slowest hundredth of the frames. 60 frames a second need 16.7 ms.
Nothing here is evidence unless the cores and the graphics card are otherwise idle; the load average is printed for that reason.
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
RACES = {"myogi-3": "myogi-race-3.inputs", "myogi-4": "myogi-race-4.inputs", "akagi-2": "arcade-akagi-2.inputs",
         "irohazaka-1": "arcade-irohazaka-1.inputs", "happogahara-1": "arcade-happogahara-1.inputs"}
FIRST = 7500  # the car drives, and nothing of the loading of the state is left


def run(args, race, build, scale, cores):
    left = args.deadline - time.monotonic()
    if left < 10:
        raise SystemExit("Out of time; the lines above are complete")
    state, last = args.work / "states" / f"{race}.state", FIRST + args.frames
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        folder = Path(folder)
        shutil.copyfile(args.card, folder / "card.ps2")
        command = [args.work / build / "ps2run", args.work / "game/SLPM_652.68", "--disc", args.disc, "--ntsc", "--window",
                   "--game-dir", folder, "--quick-dir", folder, "--no-record", "--memcard", folder / "card.ps2", "--load-state", state,
                   "--frames", last, "--misses", folder / "misses.txt"]
        for line in (ROOT / "tests" / RACES[race]).read_text().splitlines():
            if line and line[0] != "#" and 7200 <= int(line.split(":")[0]) <= last:
                command += ["--press", line]
        env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
        vu = args.work / build.replace("build", "vu", 1)
        vu.mkdir(exist_ok=True)
        env.update(PS2_EE_LIVE="0", PS2_VU_LIVE=str(vu), PS2_VU_CXX=shutil.which("clang++"), PS2_NO_LOG_COPY="1", PS2_NO_SDL_PICTURE="1",
                   PS2_NO_LIMIT="1", PS2_AUTO_SCALE="0", PS2_SCALE=scale, PS2_FRAME_LOG=str(folder / "frames.txt"), PS2_GPU_BACKEND="vulkan",
                   SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        if args.prepare:
            env["PS2_VU_LIVE_DRAIN"] = "1"
        prefix = ["taskset", "-c", cores] if cores != "all" else []
        try:
            done = subprocess.run([*prefix, *map(str, command)], cwd=args.work / "game", env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, timeout=min(args.limit, left))
        except subprocess.TimeoutExpired:
            raise SystemExit(f"{race}: a run was stopped by the time limit; the lines above are complete") from None
        text = done.stdout.decode(errors="replace")
        log = folder / "frames.txt"
        rows = [l.split() for l in log.read_text().splitlines()[1:]] if log.is_file() else []
        missing = (folder / "misses.txt").exists()
    rows = [r for r in rows if int(r[0]) >= FIRST]
    if done.returncode or "frame limit reached" not in text or missing or "WebGPU unavailable" in text or len(rows) < args.frames - 5:
        raise SystemExit(f"{race}: incomplete run, {len(rows)} frames logged\n{text[-800:]}")
    compiled = "new vector programs compiled" in text or any(int(r[6]) for r in rows)
    if compiled and not args.prepare:
        raise SystemExit(f"{race}: a vector program was not prepared; run --prepare first")
    return rows, compiled


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("disc", type=lambda p: Path(p).resolve(strict=True))
    parser.add_argument("--work", type=lambda p: Path(p).resolve(strict=True), default=ROOT / "local")
    parser.add_argument("--card", type=lambda p: Path(p).resolve(strict=True), help="default WORK/states/card.ps2")
    parser.add_argument("--build", action="append", help="folder of a runner under WORK; default build-avx2 and build-sse2")
    parser.add_argument("--cores", action="append", help="processor list for taskset; repeat for several, default all")
    parser.add_argument("--scales", default="1,2", help="the scales after the first are timed on the first set of cores only")
    parser.add_argument("--race", action="append", choices=RACES)
    parser.add_argument("--frames", type=int, default=900)
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--prepare", action="store_true", help="compile vector programs; no times are printed")
    parser.add_argument("--limit", type=int, default=120, help="seconds before one run is stopped")
    parser.add_argument("--total", type=int, default=600, help="seconds for everything")
    args = parser.parse_args()
    args.card = args.card or args.work / "states/card.ps2"
    began = time.monotonic()
    args.deadline = began + args.total
    builds, races, cores = args.build or ["build-avx2", "build-sse2"], args.race or list(RACES)[:3], args.cores or ["all"]
    if args.prepare:
        for build in builds:
            for race in races:
                for _ in range(4):
                    if not run(args, race, build, "1", cores[0])[1]:
                        break
                else:
                    raise SystemExit(f"{race}: vector programs are still being compiled after four runs")
                print(f"{build}, {race}: prepared", flush=True)
        return
    print(f"{args.frames} frames from frame {FIRST} on, Vulkan, load average {os.getloadavg()[0]:.1f}", flush=True)
    print(f"{'build':12} {'race':13} scale cores   mean ms  fps  low fps  worst ms (frame)  over 16.7 ms", flush=True)
    for turn in range(args.repeat):
        for n, scale in enumerate(args.scales.split(",")):
            for core in cores if n == 0 else cores[:1]:
                for race in races:
                    for build in builds:
                        rows, _ = run(args, race, build, scale, core)
                        ms = sorted((float(r[1]), int(r[0])) for r in rows)
                        slow = [m for m, _ in ms[-max(1, len(ms) // 100):]]
                        mean = sum(m for m, _ in ms) / len(ms)
                        print(f"{build:12} {race:13} {scale + 'x':5} {core:7} {mean:7.2f} {1000 / mean:5.0f} {1000 * len(slow) / sum(slow):7.0f}"
                              f"  {ms[-1][0]:8.1f} ({ms[-1][1]}) {sum(m > 16.7 for m, _ in ms):9}", flush=True)
    print(f"{time.monotonic() - began:.0f} s in all, load average {os.getloadavg()[0]:.1f}")


if __name__ == "__main__":
    main()
