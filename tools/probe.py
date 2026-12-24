"""Run the local build without a window, player card or real-time pacing, and save hashed captures."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import disc as disc_image

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("name", help="output folder under local/probes")
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--every", type=int, default=60)
    parser.add_argument("--press", action="append", default=[], metavar="FRAME:BUTTON:DURATION")
    parser.add_argument("--route", type=Path, help="file with one press per line; # starts a comment")
    parser.add_argument("--gs", choices=("cpu", "vulkan"), default="cpu")
    parser.add_argument("--resume", type=Path)
    parser.add_argument("--save", type=int, help="write checkpoint.state at this frame")
    parser.add_argument("--card", type=Path, help="memory card to copy and use, or \"new\" for a blank one")
    parser.add_argument("--reference", type=Path, help="expected SHA256SUMS")
    parser.add_argument("--timeout", type=int, default=3000)
    parser.add_argument("--env", action="append", default=[], metavar="PS2_NAME=VALUE")
    parser.add_argument("--build", default="build-avx2", help="folder of the runner under --work; its vector programs are kept apart")
    parser.add_argument("--runner", default="ps2run", help="ps2run-drive for the test driver (tools/driver.py)")
    parser.add_argument("--patches", type=Path, help="memory patches for an altered test; such a run says nothing about the original game")
    args = parser.parse_args()
    work = args.work.resolve()
    out = work / "probes" / args.name
    out.mkdir(parents=True)
    game = work / "game"
    info, elf = disc_image.inspect(disc_image.Iso(args.disc))
    program = info["program"]
    if (game / program).read_bytes() != elf:
        raise SystemExit("This build was made from a different boot program")
    presses = list(args.press)
    if args.route:
        presses += [line.split("#")[0].strip() for line in args.route.read_text().splitlines()
                    if line.split("#")[0].strip()]
    command = [work / args.build / args.runner, program, "--disc", args.disc.resolve(strict=True), "--pal" if info["video"] == "PAL" else "--ntsc",
               "--game-dir", out, "--quick-dir", out, "--no-record", "--frames", str(args.frames),
               "--frame-every", str(args.every), "--frames-dir", out, "--misses", out / "misses.txt"]
    for press in presses:
        command += ["--press", press]
    if args.resume:
        command += ["--load-state", args.resume.resolve(strict=True)]
    if args.save:
        command += ["--save-state", str(args.save) + ":" + str(out / "checkpoint.state")]
    if args.card:
        if str(args.card) != "new":
            shutil.copyfile(args.card, out / "card.ps2")
        command += ["--memcard", out / "card.ps2"]
    env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
    vu = work / args.build.replace("build", "vu", 1)
    vu.mkdir(exist_ok=True)
    env.update(PS2_EE_LIVE="0", PS2_VU_LIVE=str(vu), PS2_VU_CXX=shutil.which("clang++"), PS2_VU_LIVE_DRAIN="1",
               PS2_VU_LIVE_JOBS="2", PS2_NO_LOG_COPY="1", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    if args.gs == "cpu":
        env["PS2_GS"] = "cpu"
    else:
        env["PS2_GPU_BACKEND"] = "vulkan"
    env.update(item.split("=", 1) for item in args.env)
    with (out / "boot.log").open("wb") as log:
        try:
            code = subprocess.run([*map(str, command), *(["--patches", str(args.patches.resolve(strict=True))] if args.patches else [])], cwd=game, env=env, stdout=log,
                                  stderr=subprocess.STDOUT, timeout=args.timeout).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    text = (out / "boot.log").read_text(errors="replace")
    stop = re.search(r"\[ee\] stopped after .*", text)
    print("exit", code, "|", stop[0] if stop else "no stop report: " + text[-600:])
    misses = out / "misses.txt"
    print("dispatch misses:", len(misses.read_text().split()) if misses.exists() else 0)
    sums = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob("*.ppm"))}
    (out / "SHA256SUMS").write_text("".join(f"{h}  {n}\n" for n, h in sums.items()))
    print(f"{len(sums)} captures, {len(set(sums.values()))} distinct")
    if args.reference:
        expected = dict(reversed(line.split()) for line in args.reference.read_text().splitlines())
        bad = [n for n in sorted(expected.keys() | sums.keys()) if expected.get(n) != sums.get(n)]
        if bad:
            raise SystemExit(f"{len(bad)} captures differ from the reference, first {bad[0]}")
        print("All captures match the reference")
    if code or not stop or "frame limit reached" not in stop[0]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
