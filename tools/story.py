#!/usr/bin/env python3
"""Play the story from a saved race start, one stage after another.

    story.py DISC WORK FOLDER STAGE CARD [--until STAGE] [--sections]

FOLDER/STAGE/ holds checkpoint.state, ram.bin and frame.txt of that stage's race start. The test driver (tools/driver.py) runs with
PS2_DRIVE_STORY=1 and draws only around its captures. First three lines are tried over the whole race. If none wins, or with --sections,
the race is searched in sections: all lines start from one saved state, the one that gets furthest is kept, and the next section starts
on its way. A win leaves the next stage's folder, the buttons in FOLDER/STAGE.inputs and the vector programs that no earlier run had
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

    def score(self):
        """How far the car got: metres along the course, a second of its speed, and less when it is off the line. An ended race beats all
        unless it is known to be lost."""
        if self.ready:
            return 1e9 - self.ready[0]
        if self.lost:
            return -1e9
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


def sections(args, here, stage, lines, first):
    """Each line is judged after --horizon frames, but only the first --section frames of the best one are kept."""
    state, presses, start = here / "checkpoint.state", [], first
    for n in range(80):
        runs = side_by_side([lambda i=i: Run(args, here, f"{here.name}-s{n}-{i}", lines[i], state, start, start + args.section,
                                             start + args.horizon) for i in range(len(lines))])
        print(f"  section {n}: scores", " ".join(f"{r.score():.0f}" for r in runs), end="; ", flush=True)
        for best in sorted(runs, key=Run.score, reverse=True):
            if best.lost:
                print("every line loses here", flush=True)
                return None, []
            if best.score() < 1e7:
                break
            if not best.ready:  # the race is over: the menus show who won
                best = Run(args, here, f"{here.name}-s{n}-end", best.choice, state, start, start + args.horizon + 5000).finish()
            if best.ready and best.ready[1] in (stage, stage + 1):
                print("won", flush=True)
                return best, presses + best.presses()
        else:
            print("no line goes on", flush=True)
            return None, []
        kept = [r for r in best.rows if int(r[0]) < best.save]
        row = kept[-1] if kept else best.rows[0]
        print(f"line {runs.index(best)}: division {row[1]}, rival {row[14]}, walls {row[12]}", flush=True)
        presses += best.presses(best.save)
        state, start = best.out / "checkpoint.state", best.save
    return None, []


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("disc", "work", "folder"):
        parser.add_argument(name, type=lambda p: Path(p).resolve())
    parser.add_argument("stage", help="a stage, or stage.leg")
    parser.add_argument("card", type=lambda p: Path(p).resolve())
    parser.add_argument("--build", default="build-avx2", help="folder of the runner under WORK")
    parser.add_argument("--until", type=int, default=31)
    parser.add_argument("--limit", type=int, default=26000, help="frames for a whole race with its menus")
    parser.add_argument("--section", type=int, default=900, help="frames kept per section")
    parser.add_argument("--horizon", type=int, default=1500, help="frames after which the lines of a section are compared")
    parser.add_argument("--hairpins", action="store_true", help="also try lines with early braking")
    parser.add_argument("--ahead", action="store_true", help="the rival must not get past: the lead counts too")
    parser.add_argument("--sections", action="store_true", help="skip the whole-race attempts for the first stage")
    args = parser.parse_args()
    name = args.stage
    while (stage := int(name.split(".")[0])) < args.until:
        here = args.folder / name
        first = int((here / "frame.txt").read_text())
        lines = []
        for i, (grip, margin, brake, calm, band) in enumerate(HAIRPINS + LINES if args.hairpins else LINES):
            lines.append((here / f"line-{i}.txt", calm, band))
            subprocess.run(["python3", "-B", ROOT / "tools/racing_line.py", here / "ram.bin", lines[-1][0], "--grip", grip, "--margin", margin, "--brake", brake,
                            "--top", "1.15"], check=True, stdout=subprocess.DEVNULL)
        best, presses = (None, []) if args.sections and name == args.stage else whole(args, here, stage, lines, first)
        if not best:
            best, presses = sections(args, here, stage, lines, first)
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
