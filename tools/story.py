#!/usr/bin/env python3
"""Play the story from a saved race start: try several lines per stage, carry the first winner on to the next race.

    story.py DISC WORK FOLDER STAGE CARD [--until STAGE]

FOLDER/STAGE/ holds checkpoint.state and ram.bin of that stage's race start. For every attempt the test driver (tools/driver.py) runs with
PS2_DRIVE_STORY=1 and draws only around its captures. A win leaves the next stage's folder, the buttons in FOLDER/STAGE.inputs and the
vector programs that no earlier run had asked for in FOLDER/STAGE/new-programs.
"""
import argparse
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ATTEMPTS = [("0.012", "5.4"), ("0.013", "5.6"), ("0.0115", "5.2"), ("0.014", "5.4"), ("0.0125", "5.8"), ("0.013", "5.0"),
            ("0.010", "5.6"), ("0.015", "5.6"), ("0.0135", "5.2")]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("disc", "work", "folder"):
        parser.add_argument(name, type=lambda p: Path(p).resolve())
    parser.add_argument("stage", type=int)
    parser.add_argument("card", type=lambda p: Path(p).resolve())
    parser.add_argument("--until", type=int, default=31)
    parser.add_argument("--limit", type=int, default=26000, help="frames per attempt")
    args = parser.parse_args()
    stage = args.stage
    while stage < args.until:
        here = args.folder / str(stage)
        first = int((here / "frame.txt").read_text())
        won = None
        for batch in range(0, len(ATTEMPTS), 3):
            runs = []
            for i, (grip, margin) in enumerate(ATTEMPTS[batch:batch + 3], batch):
                line = here / f"line-{i}.txt"
                subprocess.run(["python3", "-B", ROOT / "tools/racing_line.py", here / "ram.bin", line, "--grip", grip, "--margin", margin,
                                "--top", "1.15"], check=True, stdout=subprocess.DEVNULL)
                name = f"story-{stage}-{i}"
                shutil.rmtree(args.work / "probes" / name, ignore_errors=True)
                settings = dict(PS2_DRIVE_BLIND=300, PS2_DRIVE_STORY=1, PS2_DRIVE_FROM=first, PS2_DRIVE_LINE=line,
                                PS2_DRIVE_LOG=here / f"drive-{i}.log", PS2_DRIVE_TRACE=here / f"drive-{i}.trace",
                                PS2_DRIVE_SCREENS=here / f"drive-{i}.screens", PS2_DUMP=here / f"ram-{i}.bin",
                                PS2_VU_RECORD=here / "new-programs")
                command = ["python3", "-B", ROOT / "tools/probe.py", args.disc, name, "--work", args.work, "--gs", "cpu", "--runner", "ps2run-drive",
                           "--resume", here / "checkpoint.state", "--card", args.card, "--frames", str(first + args.limit), "--every", "300",
                           "--save", str(first + args.limit - 1)]
                for key, value in settings.items():
                    command += ["--env", f"{key}={value}"]
                runs.append((i, args.work / "probes" / name, subprocess.Popen(list(map(str, command)), stdout=subprocess.PIPE, text=True)))
            for i, out, process in runs:
                print(f"stage {stage}, attempt {i}:", process.communicate()[0].splitlines()[1:2], end=" ")
                text = (out / "boot.log").read_text(errors="replace")
                said = re.findall(r"\[drive\] frame (\d+): (.*)", text)
                print(said or "no end reached", flush=True)
                ready = [(int(f), int(m[1])) for f, t in said if (m := re.match(r"stage (\d+) is ready", t))]
                if ready and ready[-1][1] == stage + 1 and (won is None or ready[-1][0] < won[0]):
                    won = (ready[-1][0], i, out)
            if won:
                break
        if not won:
            raise SystemExit(f"Stage {stage} was not won")
        frame, i, out = won
        after = args.folder / str(stage + 1)
        after.mkdir(exist_ok=True)
        shutil.copyfile(out / "checkpoint.state", after / "checkpoint.state")
        shutil.copyfile(here / f"ram-{i}.bin", after / "ram.bin")
        (after / "frame.txt").write_text(str(frame + 5))
        presses = [l for l in (here / f"drive-{i}.log").read_text().splitlines() if not l.startswith("#")]
        (args.folder / f"{stage}.inputs").write_text("\n".join(presses) + "\n")
        programs = here / "new-programs"
        print(f"Stage {stage} won by attempt {i}; next race at frame {frame}; new vector programs:",
              sorted(p.name for p in programs.iterdir()) if programs.is_dir() else 0, flush=True)
        stage += 1


if __name__ == "__main__":
    main()
