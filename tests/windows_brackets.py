"""Windows: set up again from a folder whose name has square brackets, with the finished EXE, its own tool installer and the real tools.

An installation lies beside the program in "New place [2]", and tools/tidy.py has deleted from it what only a setup needs. The EXE has to notice that the
game needs a new build, bring the tools back, and start the build so that CMake works. The build is that of the packaged runtime with a made-up program
(tools/check_package.py), since there is no disc here. A small program in the place of python.exe hands it over to the real Python.

Under Wine, CMake finds no compiler if its own folder has "[" in its path. A project without a language does not notice that, and neither does one that is
only configured from another CMake, so this test takes the way of a player. TOOLS is used up: the folder moves into the installation. From my Racing Battle port.

Then a build is broken off twice: with brackets in the path every start of the EXE runs a copy of CMake of its own, and the build has to go on. From my
Rumble Racing port (559d0dd)."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools")]
import tidy  # noqa: E402
from test_tools import sectors  # noqa: E402

CSC = Path(os.environ.get("SystemRoot", "C:/Windows")) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
STAND_IN = r"""using System; using System.Diagnostics; using System.IO;
class StandIn {
    static int Main(string[] args) {
        if (!String.Join(" ", args).Contains("desktop.py")) { Console.WriteLine("Python, a stand-in"); return 0; }  // the installer looks whether it starts
        bool tidied = Environment.GetEnvironmentVariable("INITIAL_D_TOOLS") == "tidied";
        File.AppendAllText(Environment.GetEnvironmentVariable("TEST_CALLS"), (tidied ? "tidied" : "all") + "|" + Environment.GetEnvironmentVariable("PATH").Split(';')[0] + "\n");
        if (tidied) return 8;  // NEED_TOOLS in tools/desktop.py
        using (var run = Process.Start(new ProcessStartInfo(Environment.GetEnvironmentVariable("TEST_PYTHON"), Environment.GetEnvironmentVariable("TEST_ARGUMENTS")) {UseShellExecute = false})) {
            run.WaitForExit();
            return run.ExitCode;
        }
    }
}"""


# Compiles the translator as the setup does, and breaks off once so many objects are there (0: goes on to the end).
BUILD = """import sys, time
from pathlib import Path
tools, downloads, work, objects = *map(Path, sys.argv[1:4]), int(sys.argv[4])
sys.path.insert(0, str(tools))
import together
with together.started([sys.executable, "-I", "-X", "utf8", "-B", tools / "build.py", "--tools-only", "--work", work, "--downloads", downloads, "--jobs", "2"]) as part:
    while part.poll() is None:
        if objects and len(list((work / "build/CMakeFiles").glob("*recomp.dir/**/*.obj"))) >= objects:
            sys.exit(77)
        time.sleep(0.05)
sys.exit(part.returncode)
"""


def check(what, right, seen=""):
    print(("ok      " if right else "WRONG   ") + what + ("" if right else f": {seen}"), flush=True)
    if not right:
        sys.exit(1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("program", type=Path, help="the finished EXE")
    p.add_argument("tools", type=Path, help="the build tools as its installer left them")
    p.add_argument("support", type=Path, help="the unpacked support files of the EXE")
    p.add_argument("place", type=Path, help="a folder on the same drive as TOOLS for the test's own folder")
    args = p.parse_args()
    home = args.place.resolve() / "New place [2]"
    home.mkdir()
    data = home / "InitialDSpecialStageRecomp"
    portable, downloads, support = data / "cache/portable", data / "cache/setup/downloads", data / "cache/support"
    portable.parent.mkdir(parents=True)
    args.tools.resolve().rename(portable)
    program = Path(shutil.copy(args.program, home))
    shutil.copytree(args.support, support)
    shutil.copytree(args.support.parent / "downloads", downloads)  # those of tools/check_package.py, which ran before
    tidy.tools(portable, downloads)
    left = [n for n in ("cmake", "ninja", "llvm-mingw/bin/clangd.exe", "llvm-mingw/i686-w64-mingw32") if (portable / n).exists()]
    check("the clean-up knows the real tools and downloads", not left and not downloads.exists() and (portable / "tidied.txt").is_file(), (left, downloads.exists()))
    shutil.copytree(portable / "python", home / "python")
    (home / "StandIn.cs").write_text(STAND_IN)
    subprocess.run([CSC, "/nologo", f"/out:{portable / 'python/python.exe'}", home / "StandIn.cs"], check=True)
    disc, calls = home / "made up.iso", home / "calls.txt"
    disc.write_bytes(b"".join(sectors(gap=3000)))
    arguments = subprocess.list2cmdline(["-X", "utf8", "-B", str(ROOT / "tools/check_package.py"), str(support)])
    code = subprocess.run([program, "--prepare", "--disc", disc], stdin=subprocess.DEVNULL, timeout=1500,
                          env=dict(os.environ, TEST_CALLS=str(calls), TEST_PYTHON=str(home / "python/python.exe"), TEST_ARGUMENTS=arguments)).returncode
    seen = [line.split("|") for line in calls.read_text(encoding="utf-8-sig").splitlines()] if calls.is_file() else []
    print(f"exit {code}, {seen}", flush=True)
    check("the EXE looks after the tools for playing first, then brings all of them back", [s[0] for s in seen] == ["tidied", "all"], seen)
    check("CMake runs from a folder without brackets", "[" not in seen[1][1], seen[1][1])
    check("the game's own CMake project builds from the folder with brackets, and the program runs", code == 0, code)
    check("the tools are back", all((portable / n).is_file() for n in ("cmake/bin/cmake.exe", "ninja/ninja.exe")) and not (portable / "tidied.txt").exists())
    check("no temporary files are left", not (data / "cache/temp").exists() or not os.listdir(data / "cache/temp"))

    script, work, build, finished, half = home / "broken off.py", home / "broken off", home / "broken off/build", {}, None
    script.write_text(BUILD)
    (work / "game").mkdir(parents=True)
    for what, objects, expected in (("a build can be broken off", 2, 77), ("it goes on when its CMake is gone", 5, 77), ("and when its CMake is only half there", 0, 0)):
        arguments = subprocess.list2cmdline(["-I", "-X", "utf8", "-B", *map(str, (script, support / "tools", support.parent / "downloads", work, objects))])
        code = subprocess.run([program, "--prepare", "--disc", disc], stdin=subprocess.DEVNULL, timeout=900,
                              env=dict(os.environ, TEST_CALLS=str(calls), TEST_PYTHON=str(home / "python/python.exe"), TEST_ARGUMENTS=arguments)).returncode
        used = Path(re.search(r"^CMAKE_COMMAND:INTERNAL=(.+)$", (build / "CMakeCache.txt").read_text(encoding="utf-8"), re.M)[1])
        check(what, code == expected, f"exit {code} instead of {expected}")
        kept = [f for f, when in finished.items() if f.is_file() and f.stat().st_mtime_ns == when]
        check(f"the {len(finished)} objects finished before stay", len(kept) == len(finished), len(kept))
        check("the CMake of this start was a copy and is gone", "[" not in str(used) and not used.exists(), used)
        log = (build / ".ninja_log").read_text(encoding="utf-8").splitlines()[1:]  # only what Ninja has finished
        finished = {f: f.stat().st_mtime_ns for f in (build / line.split("\t")[3] for line in log) if f.suffix == ".obj" and f.is_file()}
        if objects == 5:  # as after a start that was closed by force, when something has cleared up the temporary files since
            used.parent.mkdir(parents=True)
            shutil.copyfile(portable / "cmake/bin/cmake.exe", used)
            half = used.parents[2]
    shutil.rmtree(half)


if __name__ == "__main__":
    main()
