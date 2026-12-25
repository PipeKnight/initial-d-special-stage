#!/usr/bin/env python3
"""Time arcade races frame by frame, for several builds, scales and sets of processor cores.

    measure_races.py DISC --prepare                                  # any time: compile every vector program the races ask for
    measure_races.py DISC --cores 12-19 --cores 12-13                # on an idle machine

Each run resumes a state saved just before the start signal, replays the recorded buttons and lets the runtime write the wall time of
every frame (PS2_FRAME_LOG), unpaced, through the window code. Without --window there is no screen, and every finished picture is copied
back from the graphics card, which players do not have: that lowers the rates from 2x on. With --window the card draws straight into a
window, as for players. It is shrunk to 64x48 on a virtual screen (needs Xvfb and xdotool), because Xvfb copies slowly what a real screen
does not copy at all; the final scaling to a full-size window is therefore not in the figures. A run that had to interpret or compile a
vector program stops the script.
WORK/states holds a state of frame 7200 for each race: myogi-3, myogi-4 and happogahara-1 (night, dry), akagi-2 (day, rain) and
irohazaka-1 (day, dry). They are local, like the card. Without --race it times the first three.
"5%" and "1%" are the average rates of the slowest twentieth and hundredth of the frames. 60 frames a second need 16.7 ms.
With --card-time two figures for the graphics card follow (NVIDIA only): its load during the timed frames, turned into milliseconds a
picture, and the renderer's own timers, summed over every command of five more pictures after the timed ones. The renderer waits for
each command there, so these five are left out of the frame times. The clock of the card belongs to both.
"CPU ms" is the processor time all threads together use for a frame. It suffers less from other work on the computer than the rates.
Nothing here is evidence unless the cores and the graphics card are otherwise idle; the load average is printed for that reason.
"""
import argparse
import atexit
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RACES = {"myogi-3": "myogi-race-3.inputs", "myogi-4": "myogi-race-4.inputs", "akagi-2": "arcade-akagi-2.inputs",
         "irohazaka-1": "arcade-irohazaka-1.inputs", "happogahara-1": "arcade-happogahara-1.inputs"}
FIRST = 7500  # the car drives, and nothing of the loading of the state is left


def shrink(process, env):
    """The program takes no window below 320x240, so it is made smaller from outside."""
    call = lambda *words: subprocess.run(["xdotool", *words], env=env, capture_output=True, text=True).stdout
    for _ in range(100):
        window = call("search", "--onlyvisible", "--name", ".").split()
        if process.poll() is not None:
            break
        if window:
            call("windowsize", window[-1], "64", "48")
            time.sleep(0.1)
            if "64x48" in call("getwindowgeometry", window[-1]):
                return True
        time.sleep(0.05)
    return False


def run(args, race, build, scale, cores):
    left = args.deadline - time.monotonic()
    if left < 10:
        raise SystemExit("Out of time; the lines above are complete")
    state, timed = args.work / "states" / f"{race}.state", FIRST + args.frames
    last = timed + (10 if args.card_time else 0)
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
        if args.window:
            del env["PS2_NO_SDL_PICTURE"]
            env.update(SDL_VIDEODRIVER="x11", DISPLAY=args.display, PS2_WINDOW_SIZE="320x240")
        env.update(e.split("=", 1) for e in args.env or [])
        if args.card_time:
            env["PS2_GPU_PROFILE"] = f"{timed + 2},{timed + 7},{folder / 'card.txt'}"
        if args.prepare:
            env["PS2_VU_LIVE_DRAIN"] = "1"
        prefix = ["taskset", "-c", cores] if cores != "all" else []
        if prefix and subprocess.run([*prefix, "true"], stderr=subprocess.DEVNULL).returncode:
            print(f"WRONG CORES: {cores} are not available, the next line does not count", flush=True)
            prefix = []
        watch = None
        if args.card_time:
            watch = subprocess.Popen(["nvidia-smi", "--query-gpu=utilization.gpu,clocks.gr", "--format=csv,noheader,nounits", "-lms", "250"],
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        game, small = None, True
        try:
            with (folder / "log.txt").open("wb") as out:
                game = subprocess.Popen([*prefix, *map(str, command)], cwd=args.work / "game", env=env, stdout=out, stderr=subprocess.STDOUT)
            small = not args.window or shrink(game, env)
            game.wait(min(args.limit, left))
        except subprocess.TimeoutExpired:
            raise SystemExit(f"{race}: a run was stopped by the time limit; the lines above are complete") from None
        finally:
            if game and game.poll() is None:
                game.kill()
                game.wait()
            if watch:
                watch.terminate()
                seen = [tuple(map(float, l.split(","))) for l in watch.communicate()[0].splitlines() if re.fullmatch(r"\d+, \d+", l.strip())]
        text = (folder / "log.txt").read_text(errors="replace")
        log = folder / "frames.txt"
        rows = [l.split() for l in log.read_text().splitlines()[1:]] if log.is_file() else []
        missing = (folder / "misses.txt").exists()
        card = ""
        if args.card_time and rows:
            seen = seen[len(seen) // 2:-2] or [(0.0, 0.0)]  # the second half: the state is loaded by then
            busy, clock = (sum(x[i] for x in seen) / len(seen) for i in (0, 1))
            pictures = {}
            for l in (folder / "card.txt").read_text().splitlines():
                frame, _, name, ns = l.split()[:4]
                pictures[frame] = pictures.get(frame, 0) + int(ns) / 1e6
            wall = [float(r[1]) for r in rows if FIRST <= int(r[0]) < timed]
            card = (f"  card: {busy:.0f}% busy = {busy / 100 * sum(wall) / len(wall):.1f} ms at {clock:.0f} MHz; "
                    f"timers {' '.join(f'{ms:.1f}' for ms in pictures.values()) or 'none'} ms")
    rows = [r for r in rows if FIRST <= int(r[0]) < timed]
    if not small or args.window and "presenting through WebGPU" not in text:
        raise SystemExit(f"{race}: not drawn straight into a 64x48 window\n{text[-800:]}")
    if game.returncode or "frame limit reached" not in text or missing or "WebGPU unavailable" in text or len(rows) < args.frames - 5:
        raise SystemExit(f"{race}: incomplete run, {len(rows)} frames logged\n{text[-800:]}")
    compiled = "new vector programs compiled" in text or any(int(r[6]) for r in rows)
    if compiled and not args.prepare:
        raise SystemExit(f"{race}: a vector program was not prepared; run --prepare first")
    return rows, compiled, card


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("disc", type=lambda p: Path(p).resolve(strict=True))
    parser.add_argument("--work", type=lambda p: Path(p).resolve(strict=True), default=ROOT / "local")
    parser.add_argument("--card", type=lambda p: Path(p).resolve(strict=True), help="default WORK/states/card.ps2")
    parser.add_argument("--build", action="append", help="folder of a runner under WORK; default build-avx2 and build-sse2")
    parser.add_argument("--cores", action="append", help="processor list for taskset; repeat for several, default all")
    parser.add_argument("--scales", default="1,2", help="the scales after the first are timed on the first set of cores only")
    parser.add_argument("--run", action="append", metavar="SCALE:CORES", help="exactly these runs in this order, instead of --scales and --cores")
    parser.add_argument("--card-time", action="store_true", help="also print the graphics card's time a picture (needs nvidia-smi)")
    parser.add_argument("--env", action="append", metavar="NAME=VALUE", help="a setting of the runtime for every run, to compare two ways")
    parser.add_argument("--window", action="store_true", help="draw straight into a tiny window on a virtual screen, as for players")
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
    scales = args.scales.split(",")
    plan = [tuple(r.split(":")) for r in args.run or []] or [(s, c) for n, s in enumerate(scales) for c in (cores if n == 0 else cores[:1])]
    if args.window:
        ready, tell = os.pipe()
        aside = ["taskset", "-c", ",".join(map(str, sorted(os.sched_getaffinity(0))[-2:]))]  # a real screen takes no time of the game's cores
        screen = subprocess.Popen([*aside, "Xvfb", "-displayfd", str(tell), "-screen", "0", "640x480x24", "-nolisten", "tcp"], pass_fds=[tell],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        atexit.register(lambda: (screen.terminate(), screen.wait()))
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(3))
        os.close(tell)
        args.display = ":" + os.read(ready, 16).decode().strip()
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
    print(f"{args.frames} frames from frame {FIRST} on, Vulkan, {'window 64x48, direct' if args.window else 'no window, picture copied back'}, load average {os.getloadavg()[0]:.1f}", flush=True)
    print(f"{'build':12} {'race':13} scale cores   mean ms  fps  5% fps  1% fps  worst ms (frame)  over 16.7 ms  CPU ms", flush=True)
    for turn in range(args.repeat):
        for scale, core in plan:
            for race in races:
                for build in builds:
                    rows, _, card = run(args, race, build, scale, core)
                    ms = sorted((float(r[1]), int(r[0])) for r in rows)
                    slowest = lambda part: 1000 / (sum(m for m, _ in ms[-max(1, len(ms) // part):]) / max(1, len(ms) // part))
                    mean = sum(m for m, _ in ms) / len(ms)
                    print(f"{build:12} {race:13} {scale + 'x':5} {core:7} {mean:7.2f} {1000 / mean:5.0f} {slowest(20):7.0f} {slowest(100):7.0f}"
                          f"  {ms[-1][0]:8.1f} ({ms[-1][1]}) {sum(m > 16.7 for m, _ in ms):9} {sum(float(r[2]) for r in rows) / len(rows):13.2f}{card}", flush=True)
    print(f"{time.monotonic() - began:.0f} s in all, load average {os.getloadavg()[0]:.1f}")


if __name__ == "__main__":
    main()
