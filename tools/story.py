#!/usr/bin/env python3
"""Play the story from a saved race start, one stage after another.

    story.py DISC WORK FOLDER STAGE CARD [--until STAGE] [--sections]

FOLDER/STAGE/ holds checkpoint.state, ram.bin and frame.txt of that stage's race start. The test driver (tools/driver.py) runs with
PS2_DRIVE_STORY=1 and draws only around its captures. First three lines are tried over the whole race. If none wins, or with --sections,
the race is searched in sections: six lines start from one saved state, the one that gets furthest is kept, and the next section starts
from its state. A win leaves the next stage's folder, the buttons in FOLDER/STAGE.inputs and the vector programs that no earlier run had
asked for in FOLDER/STAGE/new-programs. A stage of several races continues in FOLDER/STAGE.2 and so on.
"""
import argparse
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# grip, margin and brake for tools/racing_line.py, then PS2_DRIVE_CALM and PS2_DRIVE_BAND
LINES = [("0.019", "5.8", "0.0025", "0", "0"), ("0.016", "5.6", "0.004", "0", "0"), ("0.023", "5.8", "0.004", "0", "0"),
         ("0.016", "5.6", "0.0025", "0", "0"), ("0.021", "6.0", "0.003", "0", "0"), ("0.0135", "5.6", "0.0025", "0", "0")]
SIDE_BY_SIDE = 3


class Run:
    def __init__(self, args, here, name, choice, state, first, last):
        self.args, self.here, self.name, self.first, self.last = args, here, name, first, last
        self.out = args.work / "probes" / f"story-{name}"
        self.log, self.trace, self.ram = (here / f"{name}.{kind}" for kind in ("log", "trace", "ram"))
        shutil.rmtree(self.out, ignore_errors=True)
        settings = dict(PS2_DRIVE_BLIND=300, PS2_DRIVE_STORY=1, PS2_DRIVE_FROM=first, PS2_DRIVE_LINE=choice[0], PS2_DRIVE_CALM=choice[1], PS2_DRIVE_BAND=choice[2],
                        PS2_DRIVE_LOG=self.log,
                        PS2_DRIVE_TRACE=self.trace, PS2_DRIVE_SCREENS=here / f"{name}.screens", PS2_DUMP=self.ram,
                        PS2_VU_RECORD=here / "new-programs")
        command = ["python3", "-B", ROOT / "tools/probe.py", args.disc, f"story-{name}", "--work", args.work, "--gs", "cpu", "--runner",
                   "ps2run-drive", "--resume", state, "--card", args.card, "--frames", last + 1, "--every", "300", "--save", last]
        for key, value in settings.items():
            command += ["--env", f"{key}={value}"]
        self.process = subprocess.Popen(list(map(str, command)), stdout=subprocess.PIPE, text=True)

    def finish(self):
        self.said = self.process.communicate()[0].splitlines()
        text = (self.out / "boot.log").read_text(errors="replace")
        ready = re.findall(r"\[drive\] frame (\d+): stage (\d+) is ready", text)
        self.ready = (int(ready[-1][0]), int(ready[-1][1])) if ready else None
        self.lost = "not won" in text
        rows = [l.split() for l in self.trace.read_text().splitlines()] if self.trace.is_file() else []
        self.rows = [r for r in rows if len(r) == 17]
        if any("misses: 0" not in l for l in self.said if "misses" in l):
            raise SystemExit(f"{self.name}: missing code, see {self.out}")
        return self

    def score(self):
        """How far the car got: metres along the course, a second of its speed, and less when it is off the line. An ended race beats all."""
        if self.ready:
            return 1e9 - self.ready[0]
        if not self.rows or int(self.rows[-1][0]) < self.last - 10:
            return 1e8 - (int(self.rows[-1][0]) if self.rows else self.first) - (5e7 if self.lost else 0)
        laps, before = 0, None
        for r in self.rows:
            div = int(r[1])
            if before is not None and before - div > 500:
                laps += before
            before = div
        speed, off = float(self.rows[-1][4]), float(self.rows[-1][13])
        return 2 * (laps + before) + 60 * speed - 10 * max(0.0, off - 2.0)


def side_by_side(starts):
    runs = []
    for i in range(0, len(starts), SIDE_BY_SIDE):
        runs += [r.finish() for r in [start() for start in starts[i:i + SIDE_BY_SIDE]]]
    return runs


def whole(args, here, stage, lines, first):
    state = here / "checkpoint.state"
    runs = side_by_side([lambda i=i: Run(args, here, f"{here.name}-{i}", lines[i], state, first, first + args.limit) for i in range(3)])
    for r in runs:
        print(f"  {r.name}: {'ready at %d' % r.ready[0] if r.ready else 'lost' if r.lost else 'no end'}", flush=True)
    best = max(runs, key=Run.score)
    return (best, [best.log]) if best.ready and best.ready[1] in (stage, stage + 1) else (None, [])


def sections(args, here, stage, lines, first):
    ended = False
    state, logs, start = here / "checkpoint.state", [], first
    for n in range(40):
        runs = side_by_side([lambda i=i: Run(args, here, f"{here.name}-s{n}-{i}", lines[i], state, start, start + args.section)
                             for i in range(1 if ended else len(lines))])
        best = max(runs, key=Run.score)
        ended = best.score() > 1e7  # only menus are left
        logs.append(best.log)
        rows = best.rows
        print(f"  section {n}: line {runs.index(best)}", f"division {rows[-1][1]}, rival {rows[-1][14]}, walls {rows[-1][12]}" if rows else "",
              "scores", " ".join(f"{r.score():.0f}" for r in runs), flush=True)
        if best.ready:
            return (best, logs) if best.ready[1] in (stage, stage + 1) else (None, [])
        if best.lost:
            return None, []
        state, start = best.out / "checkpoint.state", best.last
    return None, []


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("disc", "work", "folder"):
        parser.add_argument(name, type=lambda p: Path(p).resolve())
    parser.add_argument("stage", help="a stage, or stage.leg")
    parser.add_argument("card", type=lambda p: Path(p).resolve())
    parser.add_argument("--until", type=int, default=31)
    parser.add_argument("--limit", type=int, default=26000, help="frames for a whole race with its menus")
    parser.add_argument("--section", type=int, default=1500, help="frames per section")
    parser.add_argument("--sections", action="store_true", help="skip the whole-race attempts for the first stage")
    args = parser.parse_args()
    name = args.stage
    while (stage := int(name.split(".")[0])) < args.until:
        here = args.folder / name
        first = int((here / "frame.txt").read_text())
        lines = []
        for i, (grip, margin, brake, calm, band) in enumerate(LINES):
            lines.append((here / f"line-{i}.txt", calm, band))
            subprocess.run(["python3", "-B", ROOT / "tools/racing_line.py", here / "ram.bin", lines[-1][0], "--grip", grip, "--margin", margin, "--brake", brake,
                            "--top", "1.15"], check=True, stdout=subprocess.DEVNULL)
        best, logs = (None, []) if args.sections and name == args.stage else whole(args, here, stage, lines, first)
        if not best:
            best, logs = sections(args, here, stage, lines, first)
        if not best:
            raise SystemExit(f"Stage {name} was not won")
        leg = int((name + ".1").split(".")[1])
        following = str(stage + 1) if best.ready[1] == stage + 1 else f"{stage}.{leg + 1}"
        after = args.folder / following
        after.mkdir(exist_ok=True)
        shutil.copyfile(best.out / "checkpoint.state", after / "checkpoint.state")
        shutil.copyfile(best.ram, after / "ram.bin")
        (after / "frame.txt").write_text(str(best.ready[0] + 5))
        presses = [l for log in logs for l in log.read_text().splitlines() if not l.startswith("#")]
        (args.folder / f"{name}.inputs").write_text("\n".join(presses) + "\n")
        programs = here / "new-programs"
        print(f"Stage {name} won by {best.name}; next race at frame {best.ready[0]}; new vector programs:",
              sorted(p.name for p in programs.iterdir()) if programs.is_dir() else 0, flush=True)
        name = following


if __name__ == "__main__":
    main()
