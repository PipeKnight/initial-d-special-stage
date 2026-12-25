#!/usr/bin/env python3
"""Play the story from a saved race start, one stage after another.

    story.py DISC WORK FOLDER STAGE CARD [--until STAGE] [--sections]

FOLDER/STAGE/ holds checkpoint.state, ram.bin and frame.txt of that stage's race start. The test driver (tools/driver.py) runs with
PS2_DRIVE_STORY=1 and draws only around its captures. First three lines are tried over the whole race. If none wins, or with --sections,
the race is searched in sections: all lines start from one saved state, the one that gets furthest is kept, and the next section starts
on its way. Where no line goes on, it tries other lines and then goes back to the next best line of the section before. A win leaves the
next stage's folder, the buttons in FOLDER/STAGE.inputs and the vector programs that no earlier run had asked for in
FOLDER/STAGE/new-programs. A stage of several races continues in FOLDER/STAGE.2 and so on.
"""
import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
# grip, margin and brake for tools/racing_line.py, then PS2_DRIVE_CALM and PS2_DRIVE_BAND
LINES = [("0.019", "5.8", "0.0025", "0", "0"), ("0.016", "5.6", "0.004", "0", "0"), ("0.023", "5.8", "0.004", "0", "0"),
         ("0.016", "5.6", "0.0025", "0", "0"), ("0.021", "6.0", "0.003", "0", "0"), ("0.0135", "5.6", "0.0025", "0", "0")]
# The car really slows by about 0.0015 metres per frame squared. The lines above arrive too fast at a hairpin.
HAIRPINS = [("0.014", "5.6", "0.0014", "0", "0"), ("0.017", "5.8", "0.0016", "0", "0"), ("0.0115", "5.6", "0.0013", "0", "0"),
            ("0.021", "5.8", "0.0018", "0", "0"), ("0.017", "5.6", "0.0012", "0", "0"), ("0.014", "5.2", "0.0018", "0", "0")]
SIDE_BY_SIDE = 2  # the server is shared


class Run:
    def __init__(self, args, here, name, choice, state, first, save, last=None):
        last = last or save  # the state is saved at SAVE, the run goes on to LAST
        self.args, self.here, self.name, self.first, self.save, self.last, self.choice = args, here, name, first, save, last, choice
        self.out = args.work / "probes" / f"story-{name}"
        self.log, self.trace, self.ram = (here / f"{name}.{kind}" for kind in ("log", "trace", "ram"))
        shutil.rmtree(self.out, ignore_errors=True)
        settings = dict(PS2_DRIVE_BLIND=300, PS2_DRIVE_STORY=1, PS2_DRIVE_FROM=first, PS2_DRIVE_LINE=choice[0], PS2_DRIVE_CALM=choice[1], PS2_DRIVE_BAND=choice[2],
                        PS2_DRIVE_LOG=self.log,
                        PS2_DRIVE_TRACE=self.trace, PS2_DRIVE_SCREENS=here / f"{name}.screens", PS2_DUMP=self.ram,
                        PS2_VU_RECORD=here / "new-programs")
        command = ["python3", "-B", ROOT / "tools/probe.py", args.disc, f"story-{name}", "--work", args.work, "--build", args.build, "--gs", "cpu", "--runner",
                   "ps2run-drive", "--resume", state, "--card", args.card, "--frames", last + 1, "--every", "300", "--save", save]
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
        goal = re.findall(r"^# .* goal (\d+) ", self.log.read_text(), re.M) if self.log.is_file() else []
        self.goal = int(goal[-1]) if goal else None
        if any("misses: 0" not in l for l in self.said if "misses" in l):
            raise SystemExit(f"{self.name}: missing code, see {self.out}")
        return self

    def presses(self, until=None):
        kept = []
        for l in self.log.read_text().splitlines():
            if l and l[0] != "#":
                frame, button, length = l.split(":")
                if until is None or int(frame) < until:
                    kept.append(f"{frame}:{button}:{min(int(length), until - int(frame)) if until else length}")
        return kept

    def goes_on(self):
        """Not standing at the end and, where that decides the race, not passed."""
        return float(self.rows[-1][16]) > 25 and (not self.args.ahead or int(self.rows[-1][1]) > int(self.rows[-1][14]))

    def in_goal(self):
        """Standing behind the goal, as the game stops the car there, and not passed where that decides the race."""
        if not self.goal or not self.rows or float(self.rows[-1][16]) > 25 or int(self.rows[-1][1]) < self.goal:
            return False
        return not self.args.ahead or int(self.rows[-1][1]) > int(self.rows[-1][14])

    def score(self):
        """How far the car got: metres along the course, a second of its speed, and less when it is off the line. An ended race beats all
        unless it is known to be lost."""
        if self.ready:
            return 1e9 - self.ready[0]
        if self.lost:
            return -1e9
        if self.in_goal():
            return 2e8 - next(int(r[0]) for r in self.rows if int(r[1]) >= self.goal)
        if not self.rows or int(self.rows[-1][0]) < self.last - 10:
            return 1e8 - (int(self.rows[-1][0]) if self.rows else self.first)
        laps, before = 0, None
        for r in self.rows:
            div = int(r[1])
            if before is not None and before - div > 500:
                laps += before
            before = div
        speed, off = float(self.rows[-1][4]), float(self.rows[-1][13])
        lead = int(self.rows[-1][1]) - int(self.rows[-1][14]) if self.args.ahead else 0  # in divisions of 2 metres
        return 2 * (laps + before) + 60 * speed - 10 * max(0.0, off - 2.0) + (8 * min(lead, 25) if lead > 0 else -300 * self.args.ahead)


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
    return (best, best.presses()) if best.ready and best.ready[1] in (stage, stage + 1) else (None, [])


def plan(here, name, values):
    """A line for the test driver with these limits, and how it follows it."""
    grip, margin, brake, calm, band = values
    line = here / f"{name}.txt"
    subprocess.run(["python3", "-B", ROOT / "tools/racing_line.py", here / "ram.bin", line, "--grip", grip, "--margin", margin, "--brake", brake,
                    "--top", "1.15"], check=True, stdout=subprocess.DEVNULL)
    return line, calm, band


def other(random, values):
    """A planned line with its limits moved a little."""
    return tuple(f"{float(v) * random.uniform(low, high):.5f}" for v, (low, high) in zip(values, ((.8, 1.15), (.75, 1.3), (.55, 1.3), (.7, 1.4), (.7, 1.4))))


def sections(args, here, stage, lines, first, tables):
    """Each line is judged after --horizon frames, but only the first --section frames of the best one are kept. If no line goes on, the same
    section is tried with other lines, and after that the next best line of the section before."""
    random = Random(args.seed)
    way = []  # for each section so far: the lines that went on and were not taken yet, best first
    node = (here / "checkpoint.state", first, [])
    turn, memory = 0, here / "search.json"
    if args.resume and memory.is_file():
        way, node, turn = json.loads(memory.read_text())
    for _ in range(args.rounds):
        memory.write_text(json.dumps((way, node, turn), default=str))
        state, start, presses = node
        depth, mark = len(way), f"{here.name}-s{len(way)}" + (f"r{turn}" if turn else "")
        if turn:
            lines = [plan(here, f"other-{i}", other(random, tables[i])) for i in range(len(tables))]
        runs = side_by_side([lambda i=i: Run(args, here, f"{mark}-{i}", lines[i], state, start, start + args.section,
                                             start + args.horizon) for i in range(len(lines))])
        print(f"  section {depth}{f', turn {turn}' if turn else ''}: scores", " ".join(f"{r.score():.0f}" for r in runs), end="; ", flush=True)
        alive, checked = [], False
        for run in sorted(runs, key=Run.score, reverse=True):
            if run.lost:
                continue
            if run.score() < 1e7:
                if run.goes_on():
                    alive.append(run)
                continue
            if not run.ready and not checked:  # the race is over: the menus show who won
                checked = True
                run = Run(args, here, f"{mark}-end", run.choice, state, start, start + args.horizon + 5000).finish()
            if run.ready and run.ready[1] in (stage, stage + 1):
                print("won", flush=True)
                return run, presses + run.presses()
        way.append([])
        for run in alive:
            kept = [r for r in run.rows if int(r[0]) < run.save]
            row = kept[-1] if kept else run.rows[0]
            way[-1].append((f"{run.name}: division {row[1]}, rival {row[14]}, walls {row[12]}", run.out / "checkpoint.state", run.save,
                            presses + run.presses(run.save)))
        if not alive:
            way.pop()
            if turn < args.turns:
                turn += 1
                print("no line goes on, other lines", flush=True)
                continue
            while way and not way[-1]:
                way.pop()
            if not way:
                print("no line goes on", flush=True)
                return None, []
            print(f"back to section {len(way) - 1}", flush=True)
        best, *node = way[-1].pop(0)
        del way[-1][args.width - 1:]
        turn = 0
        print(f"    {best}", flush=True)
    return None, []


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("disc", "work", "folder"):
        parser.add_argument(name, type=lambda p: Path(p).resolve())
    parser.add_argument("stage", help="a stage, or stage.leg")
    parser.add_argument("card", type=lambda p: Path(p).resolve())
    parser.add_argument("--build", default="build", help="folder of the runner under WORK")
    parser.add_argument("--until", type=int, default=31)
    parser.add_argument("--limit", type=int, default=26000, help="frames for a whole race with its menus")
    parser.add_argument("--section", type=int, default=900, help="frames kept per section")
    parser.add_argument("--horizon", type=int, default=1500, help="frames after which the lines of a section are compared")
    parser.add_argument("--hairpins", action="store_true", help="also try lines with early braking")
    parser.add_argument("--ahead", action="store_true", help="the rival must not get past: the lead counts too")
    parser.add_argument("--turns", type=int, default=1, help="how often a section without a good line is tried with other lines")
    parser.add_argument("--width", type=int, default=3, help="lines of a section that may be continued, one after another")
    parser.add_argument("--rounds", type=int, default=80, help="sections in all, with repeats")
    parser.add_argument("--seed", type=int, default=1, help="for the other lines")
    parser.add_argument("--resume", action="store_true", help="go on with a search that was stopped (FOLDER/STAGE/search.json)")
    parser.add_argument("--sections", action="store_true", help="skip the whole-race attempts for the first stage")
    args = parser.parse_args()
    name = args.stage
    while (stage := int(name.split(".")[0])) < args.until:
        here = args.folder / name
        first = int((here / "frame.txt").read_text())
        tables = HAIRPINS + LINES if args.hairpins else LINES
        lines = [plan(here, f"line-{i}", values) for i, values in enumerate(tables)]
        best, presses = (None, []) if args.sections and name == args.stage else whole(args, here, stage, lines, first)
        if not best:
            best, presses = sections(args, here, stage, lines, first, tables)
        if not best:
            raise SystemExit(f"Stage {name} was not won")
        leg = int((name + ".1").split(".")[1])
        following = str(stage + 1) if best.ready[1] == stage + 1 else f"{stage}.{leg + 1}"
        after = args.folder / following
        after.mkdir(exist_ok=True)
        shutil.copyfile(best.out / "checkpoint.state", after / "checkpoint.state")
        shutil.copyfile(best.ram, after / "ram.bin")
        (after / "frame.txt").write_text(str(best.ready[0] + 5))
        (args.folder / f"{name}.inputs").write_text("\n".join(presses) + "\n")
        programs = here / "new-programs"
        print(f"Stage {name} won by {best.name}; next race at frame {best.ready[0]}; new vector programs:",
              sorted(p.name for p in programs.iterdir()) if programs.is_dir() else 0, flush=True)
        name = following


if __name__ == "__main__":
    main()
