"""Checks of the disc reader and the player's options with made-up images. No game data."""
import argparse
import ast
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import desktop
import disc
import disc_report
import entries
import pedals
import tidy


def record(name, lba, size, flags=0):
    data = bytearray(33 + len(name) + (len(name) + 1) % 2)
    data[0], data[25], data[32] = len(data), flags, len(name)
    struct.pack_into("<I4xI", data, 2, lba, size)
    data[33:33 + len(name)] = name
    return bytes(data)


def sectors(serial=b"SLPM_652.68", elf=b"\x7fELF" + bytes(100), gap=0):
    """gap: sectors in front of SYSTEM.CNF. On some discs large files lie there, and the directory gives its size in bytes, not in whole sectors."""
    cnf = b"BOOT2 = cdrom0:\\" + serial + b";1\r\nVER = 1.01\r\nVMODE = NTSC\r\n"
    volume = bytearray(2048)
    volume[:6] = b"\x01CD001"
    struct.pack_into("<I", volume, 80, 21 + gap)
    folder = record(b"\0", 18, 2048, 2) + record(b"\1", 18, 2048, 2) + record(b"SYSTEM.CNF;1", 19 + gap, len(cnf)) + record(serial + b";1", 20 + gap, len(elf))
    volume[156:156 + 34] = record(b"\0", 18, len(folder) if gap else 2048, 2)
    return [*[bytes(2048)] * 16, bytes(volume), bytes(2048), folder.ljust(2048, b"\0"), *[bytes(2048)] * gap, cnf.ljust(2048, b"\0"), elf.ljust(2048, b"\0")]


class Discs(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="images [test] ")
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def image(self, name, data):
        path = self.folder / name
        path.write_bytes(b"".join(data))
        return disc.Iso(path)

    def test_the_disc_is_identified_and_its_program_written(self):
        source = self.image("plain.iso", sectors())
        self.assertEqual(disc.identify(source)[:2], ("SLPM-65268", "SLPM_652.68"))
        far = self.image("far.iso", sectors(gap=3000))
        self.assertEqual(disc.identify(far)[0], "SLPM-65268")
        far.stream.close()
        info = disc.prepare(source, self.folder / "game")
        self.assertEqual(json.loads((self.folder / "game/disc.json").read_text())["program"], info["program"])
        self.assertEqual((self.folder / "game/SLPM_652.68").read_bytes()[:4], b"\x7fELF")
        source.stream.close()

    def test_other_and_damaged_images_are_refused(self):
        other = self.image("other.iso", sectors(b"SLES_000.01"))
        with self.assertRaisesRegex(ValueError, "found SLES-00001"):
            disc.identify(other)
        other.stream.close()
        with self.assertRaisesRegex(ValueError, "not a plain .iso disc image"):
            self.image("empty.iso", [bytes(2048)] * 20)
        short = self.image("short.iso", sectors()[:20])
        with self.assertRaisesRegex(ValueError, "Truncated"):
            disc.identify(short)
        short.stream.close()


    def test_a_cut_image_is_refused_and_a_trimmed_one_is_not(self):
        whole = sectors()
        whole[18] = (whole[18].rstrip(b"\0") + record(b"FILM.DAT;1", 21, 5000)).ljust(2048, b"\0")
        whole += [b"\x01" * 2048] * 3
        for name, data in (("whole.iso", whole), ("padded.iso", whole + [bytes(2048)] * 9)):
            source = self.image(name, data)
            self.assertEqual(disc.identify(source)[0], "SLPM-65268")
            source.stream.close()
        source = self.image("cut.iso", whole[:-1])
        with self.assertRaisesRegex(ValueError, "incomplete.*FILM.DAT"):
            disc.identify(source)
        source.stream.close()


@contextlib.contextmanager
def unusable_input():
    """Windows: the standard input is a number that cannot be copied, as a launcher without a console can leave it. Error 50 if this process
    has a handle of a kind that Windows refuses to copy, otherwise error 6 with a number that belongs to nothing."""
    import _winapi
    import ctypes
    from ctypes import wintypes
    kernel, me, name = ctypes.WinDLL("kernel32"), _winapi.GetCurrentProcess(), wintypes.DWORD(-10)
    kernel.SetStdHandle.argtypes = [wintypes.DWORD, wintypes.HANDLE]
    kernel.GetStdHandle.argtypes = [wintypes.DWORD]
    kernel.GetStdHandle.restype = wintypes.HANDLE

    def refusal(handle):
        try:
            _winapi.CloseHandle(_winapi.DuplicateHandle(me, handle, me, 0, True, _winapi.DUPLICATE_SAME_ACCESS))
        except OSError as error:
            return error.winerror
    handle = next((h for h in range(4, 4000, 4) if refusal(h) == 50), 0x7FFFFFF0)
    before = kernel.GetStdHandle(name)
    kernel.SetStdHandle(name, handle)
    try:
        yield refusal(handle)
    finally:
        kernel.SetStdHandle(name, before)


class Input(unittest.TestCase):
    @unittest.skipUnless(os.name == "nt", "only Windows copies the input for a new program")
    def test_an_unusable_input_stops_neither_the_setup_nor_the_game(self):
        import build
        with tempfile.TemporaryDirectory() as temp:
            slot = Path(temp)
            (slot / "game").mkdir()
            (slot / "game/TEST.ELF").write_bytes(b"made up")
            args = argparse.Namespace(data_dir=slot / "data", api="auto", controls="classic", size=None, presentation="standard", vsync=None, skip_intro=None,
                                      scale=None, fullscreen=False, no_card=True, frames=None)
            game = [sys.executable, "-I", "-c", "print('the game runs')"]

            def play():
                with mock.patch.object(desktop, "runner_command", return_value=game):
                    desktop.play(args, slot, {"program": "TEST.ELF", "quick": "."}, "disc.iso", sys.executable)
                self.assertIn("the game runs", next((args.data_dir / "logs").iterdir()).read_text())

            def part():
                with (slot / "part.log").open("wb") as log:
                    desktop.watch(game, None, log, lambda: None)

            def card():  # a failure here is no reason to stop the setup, so only the log tells
                desktop.warm_card(slot, game, sys.executable)
                self.assertIn("the game runs", (slot / "warm-card.log").read_text())
            for name, start in (("version of the compiler", lambda: desktop.slot_for(slot, b"made up")), ("start of the game", play),
                                ("vector programs", part), ("graphics card", card), ("choice of the processor", lambda: build.best_cpu(sys.executable))):
                with self.subTest(name), mock.patch.dict(os.environ, CXX=sys.executable), contextlib.redirect_stdout(io.StringIO()):
                    with unusable_input() as code:
                        self.assertIn(code, (6, 50))
                        start()

    def test_every_start_with_its_output_elsewhere_names_its_input(self):
        import package
        for name in package.TOOLS:
            if not name.endswith(".py"):
                continue
            for call in ast.walk(ast.parse((ROOT / name).read_text(encoding="utf-8"))):
                if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and getattr(call.func.value, "id", "") == "subprocess":
                    options = {option.arg for option in call.keywords}
                    if call.func.attr == "check_output" or options & {"stdout", "stderr", "capture_output"}:
                        self.assertTrue(options & {"stdin", "input"}, f"{name}, line {call.lineno}")


class QuickSaves(unittest.TestCase):
    def test_every_other_disc_has_its_own_folder(self):
        one, moved = mock.Mock(files={"/A;1": (300, 5)}), mock.Mock(files={"/A;1": (301, 5)})
        names = [disc.quick_folder(*x) for x in ((one, b"1"), (one, b"2"), (moved, b"1"))]
        self.assertEqual(len(set(names)), 3)
        self.assertTrue(all(re.fullmatch("quick-[0-9a-f]{8}", name) for name in names))
        with mock.patch.object(disc, "ORIGINAL", hashlib.sha256(b"1").hexdigest()):
            self.assertEqual(disc.quick_folder(moved, b"1"), ".")

    def test_a_refused_disc_is_described(self):
        with tempfile.TemporaryDirectory() as temp:
            image = Path(temp) / "other.iso"
            image.write_bytes(b"".join(sectors(b"SLES_000.01")))
            text = "\n".join(disc_report.lines(image))
        self.assertIn("SLES_000.01", text)
        self.assertIn("SHA-256 " + hashlib.sha256(b"\x7fELF" + bytes(100)).hexdigest(), text)
        self.assertNotIn(temp, text)


class Program(unittest.TestCase):
    @staticmethod
    def program(words, data=b"text"):
        size = len(words) * 4 + 0x14000
        header = b"\x7fELF" + struct.pack("<12xHHIII20x", 2, 8, 1, 0x100008, 52) + struct.pack("<8I", 1, 84, 0x100000, 0x100000, size, size, 7, 16)
        return header + (struct.pack(f"<{len(words)}I", *words) + bytes(0x12000) + data).ljust(size, b"\0")

    def test_a_version_is_known_by_its_code_and_other_code_is_searched(self):
        code = [0x24020000 + i if i % 9 else 0x0C040000 + i for i in range(200)] + [i * 0x01010101 & 0xFFFFFF for i in range(1, 99)] + [entries.RETURN, 0]
        place = 0x100000 + 210 * 4
        elf = self.program(code)
        self.assertEqual(entries.code(elf), (0x100000, tuple(code)))
        mark = entries.sums(code)[210]
        with tempfile.TemporaryDirectory() as temp:
            listed, marks = Path(temp) / f"{hashlib.sha256(elf).hexdigest()[:12]}.entries.txt", Path(temp) / "marks"
            listed.write_text(f"{place:x}\n")
            marks.write_text(f"{place:x} {mark}\n{place:x} 000000000000\n")
            with mock.patch.object(entries, "KNOWN", {entries.digest(code): ("1.01", listed, True)}), mock.patch.object(entries, "MARKS", marks):
                self.assertEqual(entries.find(elf)[:2], ([place], True))
                self.assertNotIn("translation", entries.find(elf)[2])
                places, complete, note = entries.find(self.program(code, b"TEXT"))  # the same code with other texts
                self.assertEqual((places, complete), ([place], True))
                self.assertIn("as by a translation", note)
                places, complete, note = entries.find(self.program([0, 0, 0, *code]))  # everything moved
                self.assertEqual((places, complete), ([place + 12], False))
                self.assertIn("1 of 2 places", note)
                self.assertEqual(entries.find(b"\x7fELF" + bytes(100))[:2], ([], False))

    def test_the_lists_belong_together(self):
        marks = [line.split() for line in entries.MARKS.read_text().splitlines()]
        self.assertTrue(all(re.fullmatch("[0-9a-f]{12}", mark) for _, mark in marks))
        places = {place for place, _ in marks}
        for version, listed, _ in entries.KNOWN.values():
            lines = listed.read_text().split()
            self.assertEqual(lines, [f"{x:x}" for x in sorted({int(line, 16) for line in lines})])
            if version == "1.01":
                self.assertLessEqual(set(lines), places)

    def test_the_question_for_the_pedals_goes_to_one_place_only(self):
        place = pedals.LOAD + pedals.NEXT
        with tempfile.TemporaryDirectory() as temp:
            folder, first, second = Path(temp), Path(temp) / "unit_0000.cpp", Path(temp) / "unit_0001.cpp"
            first.write_bytes(b"L_1:\n" + pedals.LOAD.encode())
            second.write_bytes(("L_2:\n" + place + "L_3:\n").encode())
            self.assertTrue(pedals.apply(folder))
            self.assertEqual(second.read_bytes().decode(), "L_2:\n" + pedals.LOAD + pedals.ASK + pedals.NEXT + "L_3:\n")
            self.assertEqual(first.read_bytes().decode(), "L_1:\n" + pedals.LOAD)
            for texts in (("L_1:\n", "L_2:\n"), (place, place), (place + place, "")):  # not there, or not certain which: nothing changes
                for unit, text in zip((first, second), texts):
                    unit.write_bytes(text.encode())
                self.assertFalse(pedals.apply(folder))
                self.assertEqual((first.read_bytes().decode(), second.read_bytes().decode()), texts)

    def test_only_a_build_of_little_played_code_translates_while_the_game_runs(self):
        with tempfile.TemporaryDirectory() as temp:
            slot = Path(temp)
            self.assertEqual(desktop.environment(slot, "clang++")["PS2_EE_LIVE"], "0")
            (slot / "game").mkdir()
            (slot / desktop.LIVE).write_text("")
            self.assertEqual(desktop.environment(slot, "clang++")["PS2_EE_LIVE"], str(slot / "ee"))


class Player(unittest.TestCase):
    def test_the_builds_own_files_go_only_if_the_game_runs_without_them(self):
        with tempfile.TemporaryDirectory() as temp:
            slot, revision = Path(temp), "0123456789abcdef"
            built = [slot / n for n in ("generated/a.cpp", "src/runtime/a.cpp", "src-0123456789ab/a.cpp", "build/CMakeFiles/a.o", "build/libps2game.a", "build/.ninja_deps")]
            stay = [slot / n for n in (desktop.RUNNER, "build/SDL2.dll", "build/shaders-dx12/a.bin", "build/mine.cpp", "src-ffff/mine.txt", "vu/a.dll", "game/SLPM_652.68")]
            for file in (*built, *stay):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(file.name)

            def cut():
                raise KeyboardInterrupt  # ended by force in the middle

            def full():
                raise OSError("no space")
            for runs, after in ((lambda: False, built), (full, built), (cut, []), (lambda: not any(f.exists() for f in built), [])):
                with contextlib.suppress(KeyboardInterrupt):
                    self.assertEqual(tidy.build_files(slot, revision, runs), not after)
                self.assertEqual([f for f in built if f.exists()], after)
                self.assertEqual([f for f in stay if not f.exists() or f.read_text() != f.name], [])
            self.assertFalse((slot / "spare").exists() or (slot / "spent").exists())

    def test_only_downloaded_parts_of_the_tools_go(self):
        lines = [line.split("\t") for line in tidy.LIST.read_text().splitlines()]
        names = [line[1] for line in lines if line[0] == "part"]
        self.assertTrue({"cmake", "ninja", "llvm-mingw/bin/clangd.exe", "llvm-mingw/i686-w64-mingw32"} <= set(names))
        for needed in ("clang++.exe", "clang-23.exe", "ld.lld.exe", "libLLVM-23.dll", "libclang-cpp.dll", "x86_64-w64-mingw32-clang++.exe"):
            self.assertNotIn("llvm-mingw/bin/" + needed, names)
        self.assertFalse([n for n in names if "x86_64" in n or "*" in n or ".." in n or n.startswith("/")])

        def tree(root):
            files = {"llvm-mingw/bin/clang++.exe": "keep", "llvm-mingw/bin/clangd.exe": "tool", "llvm-mingw/bin/mine.exe": "keep", "llvm-mingw/python/a.py": "tool", "cmake/bin/cmake.exe": "tool",
                     "cmake/share/a.txt": "tool", "ninja/ninja.exe": "tool", "python/python.exe": "keep"}
            for name, text in files.items():
                (root / "portable" / name).parent.mkdir(parents=True, exist_ok=True)
                (root / "portable" / name).write_text(text)
            for name in ("llvm-mingw", "cmake", "ninja"):
                (root / "portable" / name / ".installed").write_text(name[0] * 64 + "\r\n")
            (root / "downloads").mkdir()
            (root / "downloads/a.zip").write_text("tool")
            return files
        with tempfile.TemporaryDirectory() as temp:
            made = Path(temp) / "list.txt"
            made.write_text("\n".join(["tool\tllvm-mingw\t" + "l" * 64, "part\tllvm-mingw/bin/clangd.exe\t4", "part\tllvm-mingw/python\t1\t" + tidy.listing([("a.py", 4)]),
                                       "tool\tcmake\t" + "c" * 64, "part\tcmake\t2\t" + tidy.listing([("bin/cmake.exe", 4), ("share/a.txt", 4)]),
                                       "tool\tninja\t" + "n" * 64, "part\tninja\t1\t" + tidy.listing([("ninja.exe", 4)]), "download\ta.zip\t4"]) + "\n")

            def go(name, change):
                root = Path(temp) / name
                files = tree(root)
                change(root)
                with mock.patch.object(tidy, "LIST", made):
                    tidy.tools(root / "portable", root / "downloads")
                self.assertFalse((root / "portable/.tidy").exists())
                self.assertEqual([n for n, t in files.items() if t == "keep" and not (root / "portable" / n).exists()], [])
                return root, {n for n, t in files.items() if t == "tool" and (root / "portable" / n).exists()}
            root, left = go("plain", lambda root: None)
            self.assertEqual(left, set())
            self.assertTrue((root / "portable/tidied.txt").is_file() and not (root / "downloads").exists())
            # one file of the player in a folder keeps the folder; another version of a tool is left alone; so is a download of another size
            root, left = go("mine", lambda root: ((root / "portable/cmake/share/mine.txt").write_text("x"), (root / "portable/llvm-mingw/python/mine.py").write_text("x"),
                                                  (root / "portable/ninja/.installed").write_text("other"), (root / "downloads/a.zip").write_text("longer")))
            self.assertEqual(left, {"llvm-mingw/python/a.py", "cmake/bin/cmake.exe", "cmake/share/a.txt", "ninja/ninja.exe"})
            self.assertTrue((root / "downloads/a.zip").exists() and (root / "portable/cmake/share/mine.txt").exists() and not (root / "portable/tidied.txt").exists())

    def test_a_package_is_compared_with_what_it_was_made_from(self):
        import package
        with tempfile.TemporaryDirectory() as temp:
            one, two = Path(temp) / "one", Path(temp) / "two"
            for folder in (one, two):
                (folder / "usr/share").mkdir(parents=True)
                for name in ("AppRun", "usr/share/a.txt", "usr/share/b.txt"):
                    (folder / name).write_text(name)
                if os.name != "nt":  # Windows asks for a special right to make a link
                    (folder / "link").symlink_to("usr/share/a.txt")
            self.assertEqual(package.different(one, two), [])
            (one / "usr/share/b.txt").write_text("other")
            (two / "usr/more").write_text("")
            expected = ["usr/more", "usr/share/b.txt"]
            if os.name != "nt":
                (one / "link").unlink()
                (one / "link").write_text("AppRun")  # a file in the place of a link
                (two / "AppRun").chmod(0o755)
                expected = ["AppRun", "link", *expected]
            self.assertEqual(package.different(one, two), expected)

    def test_a_clean_up_that_was_closed_leaves_no_temporary_folder(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            slot = Path(temp) / "slot"
            (slot / "tmplz5xp7ww").mkdir(parents=True)  # of a clean-up that was ended by force
            (slot / "tmplz5xp7ww/misses.txt").write_text("")
            (slot / "keep.txt").write_text("")
            args = argparse.Namespace(data_dir=Path(temp), setup_dir=Path(temp) / "setup")
            with mock.patch.object(desktop.tidy, "build_files", return_value=True) as done:
                desktop.clean(args, slot, [], sys.executable)
                desktop.clean(args, slot, [], sys.executable)
            self.assertEqual(done.call_count, 1)
            self.assertEqual(sorted(f.name for f in slot.iterdir()), ["keep.txt", "tidied.txt"])

    def test_patches_say_which_files_are_new(self):
        """git apply, as the build uses it, refuses a new file that a section with a git header calls an old one. The program "patch" does not, so a try with it proves nothing."""
        for name in (ROOT / "patches/order.txt").read_text().splitlines():
            old, git = "", False
            for line in (ROOT / "patches" / name).read_text(encoding="utf-8").splitlines():
                if line.startswith("diff "):
                    git = line.startswith("diff --git ")
                elif line.startswith("--- "):
                    old = line.split()[1]
                elif git and line.startswith("@@ -0,0 "):
                    self.assertEqual(old, "/dev/null", name)

    def test_every_file_that_the_workflow_names_is_in_git(self):
        named = set()
        for file in (ROOT / ".github/workflows").glob("*.yml"):
            named |= set(re.findall(r"(?<![\w./\\-])(?:(?:tests|tools|packaging|patches|docs)/[\w./-]*\.\w+|recomplauncher\.json|LICENSE)\b", file.read_text(encoding="utf-8")))
        self.assertTrue({"tools/package.py", "recomplauncher.json"} <= named)
        try:
            known = subprocess.run(["git", "-C", ROOT, "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines()
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("not a checkout")
        self.assertEqual(sorted(named - set(known)), [])

    def test_the_tests_for_windows_find_every_name_they_use(self):
        """They run on Windows only, so a missing name would show there first. Each is loaded here, and what it takes from this project's modules has to be there."""
        files = sorted((ROOT / "tests").glob("windows_*.py"))
        self.assertGreater(len(files), 2)
        code = "import runpy,sys"
        if os.name != "nt":  # stand-ins for what only Windows has; subprocess has to be loaded before them
            code += ",ctypes,subprocess;from unittest import mock;ctypes.WinDLL=ctypes.windll=mock.MagicMock();ctypes.WINFUNCTYPE=ctypes.CFUNCTYPE;sys.modules['msvcrt']=mock.MagicMock()"
        code += ";runpy.run_path(sys.argv[1],run_name='loaded')"
        own = {path.stem for folder in ("tests", "tools") for path in (ROOT / folder).glob("*.py")}
        for path in files:
            with self.subTest(path.name), mock.patch.object(sys, "path", [str(ROOT / "tests"), str(ROOT / "tools"), *sys.path]):
                done = subprocess.run([sys.executable, "-B", "-c", code, path], env=dict(os.environ, SystemRoot=os.environ.get("SystemRoot", "C:/Windows")), stdin=subprocess.DEVNULL, capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr[-600:])
                tree = ast.parse(path.read_text(encoding="utf-8"))
                taken = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names} & own
                for node in ast.walk(tree):
                    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in taken:
                        self.assertTrue(hasattr(__import__(node.value.id), node.attr), f"line {node.lineno}: {node.value.id}.{node.attr}")
                    if isinstance(node, ast.ImportFrom) and node.module in own:
                        for alias in node.names:
                            self.assertTrue(hasattr(__import__(node.module), alias.name), f"line {node.lineno}: {node.module}.{alias.name}")

    def test_an_interrupted_build_goes_on_with_another_cmake(self):
        import build
        with tempfile.TemporaryDirectory(prefix="build [2] ") as temp:
            temp = Path(temp).resolve()
            folder, source, old, now = temp / "build", temp / "src", temp / "old/cmake", temp / "now/cmake"
            for file in (old, now):
                file.parent.mkdir()
                file.write_text("")

            def left(used, made_from=source, names=("CMakeCache.txt", "a.obj", "build.ninja"), compiler=now):
                shutil.rmtree(folder, ignore_errors=True)
                folder.mkdir()
                for name in names:
                    (folder / name).write_text(f"CMAKE_COMMAND:INTERNAL={used.as_posix()}\nCMAKE_CXX_COMPILER:STRING={compiler.as_posix()}\nCMAKE_HOME_DIRECTORY:INTERNAL={made_from.as_posix()}\n")
                with mock.patch.object(build.shutil, "which", return_value=str(now)):
                    build.forget_old_places(folder, source)
                return sorted(f.name for f in folder.iterdir()) if folder.exists() else None
            whole = ["CMakeCache.txt", "a.obj", "build.ninja"]
            self.assertEqual(left(now), whole)
            self.assertEqual(left(now.parent / "../now/cmake"), whole)  # another name for the same file
            self.assertEqual(left(old), ["a.obj"])  # still there, but not the one that runs now
            self.assertEqual(left(now, compiler=old), ["a.obj"])  # the same CMake, but the compiler lay elsewhere
            old.unlink()
            self.assertEqual(left(old), ["a.obj"])
            self.assertEqual(left(now, names=whole[:2]), ["a.obj"])  # a compiler check that failed
            self.assertEqual(left(now, names=whole[1:]), ["a.obj", "build.ninja"])
            self.assertIsNone(left(now, temp / "another"))
            build.forget_old_places(folder, source)  # nothing there yet

    def test_a_finished_build_moves_with_its_compiler(self):
        said = "clang version {}\nTarget: x86_64-w64-windows-gnu\nInstalledDir: {}/bin\nConfiguration file: {}/bin/x86_64-w64-windows-gnu.cfg\n"

        def slot(number, folder):
            with mock.patch.object(desktop.shutil, "which", return_value=folder + "/bin/clang++"), \
                    mock.patch.object(desktop.subprocess, "check_output", return_value=said.format(number, folder, folder).replace("\n", "\r\n").encode()):
                return desktop.slot_for(Path("base"), b"made up")[0]
        self.assertEqual(slot("23.1.1", "C:/old place"), slot("23.1.1", "D:/new place"))
        self.assertNotEqual(slot("23.1.1", "C:/old place"), slot("23.1.2", "C:/old place"))

    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_every_choice_of_the_start_window_is_an_option(self):
        import shlex
        lists = re.findall(r"new StartWindow\.Setting\((.*?)\)[,)]", (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8"), re.S)
        self.assertEqual(len(lists), 6)
        for setting in lists:
            choices = [(c + "|").split("|")[:2] for c in re.findall(r'"([^"]*)"', setting)[2:]]
            self.assertEqual([options for _, options in choices].count(""), 1, setting)
            self.assertEqual(choices[0][1], "", "the first choice is the one of a new player")
            for name, options in choices:
                with mock.patch.object(sys, "argv", ["desktop.py", "--inspect-disc", "--disc", "nothing.iso", *shlex.split(options)]), contextlib.redirect_stderr(io.StringIO()) as said:
                    try:  # a wrong option ends with 2, a missing image does not
                        code = desktop.main()
                    except SystemExit as end:
                        code = end.code
                    except OSError:
                        code = 1
                self.assertNotEqual(code, 2, f"{name}: {said.getvalue()}")

    def test_icons_are_whole_and_alike(self):
        import icons
        png, ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("png", "ico", "icns"))
        self.assertEqual(icons.check(png, ico, icns)["png"], [512])
        self.assertIn("MIT", (ROOT / "packaging/ICON.md").read_text(encoding="utf-8"))
        other = icns.replace(icons.read_icns(icns)[0][1], icons.read_icns(icns)[0][1][:-1] + b"\0")
        for damaged in (icns[:-1], icns.replace(b"ic07", b"ic08"), other):
            with self.assertRaises(ValueError):
                icons.check(png, ico, damaged)

        def plain(size):  # a grey picture instead of the real one
            chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
            return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) +
                    chunk(b"IDAT", zlib.compress((b"\0" + b"\x80" * 3 * size) * size)) + chunk(b"IEND", b""))
        with self.assertRaisesRegex(ValueError, "another picture"):
            icons.check(plain(512), ico, icns)

    def test_support_files_are_found_before_a_large_icon(self):
        import launcher_zip
        inner, outer = io.BytesIO(), io.BytesIO()
        with zipfile.ZipFile(inner, "w") as archive:
            archive.writestr("CMakeLists.txt", "inner")
        with zipfile.ZipFile(outer, "w") as archive:
            archive.writestr("VERSION", "1")
            archive.writestr("runtime.zip", inner.getvalue())
        with tempfile.TemporaryDirectory() as temp:
            program = Path(temp) / "program.exe"
            program.write_bytes(b"MZ" + bytes(5000) + outer.getvalue() + (ROOT / "packaging/icon.ico").read_bytes() + bytes(500))
            with launcher_zip.open_zip(program) as archive:
                self.assertEqual(archive.namelist(), ["VERSION", "runtime.zip"])
                self.assertEqual(archive.read("runtime.zip"), inner.getvalue())

    def test_packaged_scripts_start_with_the_portable_python(self):
        """The Python that Windows players get does not look for modules beside a script; -I does the same here.
        --help must work without other programs."""
        import package
        scripts = [name for name in package.TOOLS if name.endswith(".py")]
        self.assertIn("tools/build.py", scripts)
        for name in (*scripts, "tools/icons.py"):
            with self.subTest(name):
                result = subprocess.run([sys.executable, "-I", "-B", ROOT / name, "--help"], capture_output=True, text=True, env=dict(os.environ, PATH=""))
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_packaged_scripts_work_with_the_python_of_a_mac(self):
        """Apple's Python is 3.9. Its parts of the library are known by a list; tools/check_package.py runs the scripts with it on GitHub's Mac."""
        result = subprocess.run([sys.executable, "-B", ROOT / "tests/player_python.py"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_the_tool_installer_loads_its_modules_before_its_first_command(self):
        """Otherwise a start on a Windows computer with many PowerShell modules takes up to 40 seconds longer."""
        import package
        source = (ROOT / "tools/package.py").read_text(encoding="utf-8")
        self.assertIn("Import-Module Microsoft.PowerShell.Management, Microsoft.PowerShell.Utility", source)
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp) / "scripts").mkdir()
            (Path(temp) / "scripts/portable.ps1").write_text("param(\n    [switch]$Check\n)\n$first = Get-Date\n$ProgressPreference = 'SilentlyContinue'\n", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "before its modules are loaded"):
                package.portable_installer(Path(temp))

    def test_a_disk_image_gets_three_tries(self):
        import package
        error = subprocess.CalledProcessError(1, "hdiutil")
        for results, good in (([None], True), ([error, None], True), ([error, error, None], True), ([error] * 3, False)):
            with mock.patch.object(package, "run", side_effect=results) as run, mock.patch.object(package.time, "sleep") as sleep, contextlib.redirect_stdout(io.StringIO()):
                if good:
                    package.hdiutil("attach", "image")
                else:
                    with self.assertRaises(subprocess.CalledProcessError):
                        package.hdiutil("attach", "image")
            self.assertEqual((run.call_count, sleep.call_count), (len(results), len(results) - 1))
            run.assert_called_with("hdiutil", "attach", "image")

    def test_the_version_stands_in_one_place(self):
        import package
        for name in ("Launcher.cs", "appdata.xml"):
            source, result = (ROOT / "packaging" / name).read_text(encoding="utf-8"), package.stamped(name).decode()
            self.assertTrue("@NUMBER@" in source and package.NEXT not in source, f"{name} has a version of its own")
            self.assertFalse(re.findall("@[A-Z]+@", result), name)
        self.assertTrue((ROOT / f"docs/RELEASE-{package.NEXT}.md").is_file())

        def version(wanted):
            code = "import sys; sys.path.insert(0, 'tools'); import package; print(package.VERSION)"
            return subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=dict(os.environ, RELEASE_VERSION=wanted), capture_output=True, text=True)
        self.assertEqual(version("").stdout.strip(), package.NEXT + "-dev")
        self.assertEqual(version(package.NEXT).stdout.strip(), package.NEXT)
        self.assertNotEqual(version("9.9.9").returncode, 0)

    def test_little_memory_means_fewer_compile_jobs(self):
        real = desktop.available_memory, desktop.os.cpu_count
        try:
            desktop.os.cpu_count = lambda: 16
            for free, jobs in ((None, 6), (12 << 30, 6), (2 << 30, 4), (100 << 20, 1)):
                desktop.available_memory = lambda: free
                self.assertEqual(desktop.compile_jobs(), jobs)
        finally:
            desktop.available_memory, desktop.os.cpu_count = real

    def test_a_failed_setup_leaves_a_log(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "logs/setup.log"
            with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(RuntimeError):
                with desktop.Log(path):
                    print("a step")
                    raise RuntimeError("a reason")
            text = path.read_text(encoding="utf-8")
            self.assertTrue("a step" in text and "Error: a reason" in text and str(path) in out.getvalue(), text)
            self.assertNotIn(str(Path.home()), text)

    def test_programs_that_cannot_be_prepared_do_not_stop_the_setup(self):
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"]):
                (Path(temp) / "vu").mkdir(exist_ok=True)
                (Path(temp) / "vu/finished.so").write_text("finished")
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertFalse(desktop.prepare_programs(Path(temp), command, "clang++", b""))
                self.assertIn("The setup goes on", out.getvalue())
                self.assertEqual([f.name for f in (Path(temp) / "vu").iterdir()], ["finished.so"])

    def test_every_part_of_the_build_shows_progress(self):
        """Also the small translator, and a build that has only a few steps left after an interruption."""
        with contextlib.redirect_stdout(io.StringIO()) as said:
            desktop.follow(["[1/2] Building CXX object a.o\n", "[2/2] Linking eerecomp\n", "80 units, 5 unsupported-instruction stops\n", "[1/300] b\n", "[3/300] b\n", "[300/300] b\n"])
            desktop.follow(["[1/1] Linking eerecomp\n", "80 units, 5 unsupported-instruction stops\n", "[1/4] b\n", "a warning\n", "[4/4] b\n"])
        self.assertEqual(said.getvalue().splitlines(), [
            "progress 0.04 Building the translator, 1 of 2", "progress 0.05 Building the translator, 2 of 2", "80 units, 5 unsupported-instruction stops",
            "progress 0.06 Compiling the game, 3 of 300", "progress 0.73 Compiling the game, 300 of 300",
            "progress 0.05 Building the translator, 1 of 1", "80 units, 5 unsupported-instruction stops", "progress 0.22 Compiling the game, 1 of 4", "a warning",
            "progress 0.73 Compiling the game, 4 of 4"])

        self.assertIn("unsupported-instruction stops\", flush=True)", (ROOT / "tools/build.py").read_text())  # held back, it would come after the last step

    def test_the_setup_shows_how_many_vector_programs_are_done(self):
        """A stand-in for the runner compiles two files, makes a library of them and goes on with the next one."""
        runner = """if True:
            import pathlib, shutil, sys, time
            work = pathlib.Path(sys.argv[1]) / "vu/work-1/src"
            if sys.argv[sys.argv.index("--frames") + 1] == "1":
                print("[vu-live +0.0s] loaded 5 compiled vector programs from 2 files in vu")
                print("[ee] stopped after 1 frames, 5 cycles: frame limit reached")
                raise SystemExit
            def make(name, programs):
                (work / f"vu1_{name}.cpp").write_text("void vu1_x(Vu0Regs &r, std::uint8_t *mem) {\\n}\\n" * programs)
                (work / f"vu1_{name}.o").write_text("")
                time.sleep(2.2)
            work.mkdir(parents=True)
            make("000", 2)
            make("001", 1)
            shutil.rmtree(work.parent)
            print("[vu-live +9.1s] 4 new vector programs compiled in 9.0 s (3 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in", flush=True)
            work.mkdir(parents=True)
            make("000", 2)
            shutil.rmtree(work.parent)  # for a moment nothing says that these two are done
            pictures = pathlib.Path(sys.argv[sys.argv.index("--frames-dir") + 1])
            (pictures / "frame_00050.ppm").write_text("")
            time.sleep(2.2)
            print("[vu-live +12.1s] 2 new vector programs compiled in 3.0 s (2 with jump targets; generate 0.1, compile 2.4, link 0.5), switched in", flush=True)
            for number in (100, 200, 7800):
                (pictures / f"frame_{number:06d}.ppm").write_text("")
                if number != 100:
                    time.sleep(2.2)
            print(f"[ee] stopped after {sys.argv[sys.argv.index('--frames') + 1]} frames, 5 cycles: frame limit reached")
            """
        images = [(f"0_{n:04X}.bin", b"") for n in range(6)]
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said, mock.patch("vectors.images", return_value=images), mock.patch.object(desktop, "QUIET", 0):
            desktop.warm(Path(temp), [sys.executable, "-c", runner, temp], "clang++", b"")
        self.assertEqual(re.findall(r"progress ([\d.]+) Preparing the vector programs, (\d of \d)", said.getvalue()), [("0.79", "2 of 6"), ("0.81", "3 of 6"), ("0.84", "5 of 6")])
        self.assertEqual(re.findall(r"progress ([\d.]+) Playing the start of a race unseen, picture (\d+ of \d+)", said.getvalue()), [("0.84", "50 of 7900"), ("0.84", "200 of 7900"), ("0.95", "7800 of 7900")])
        self.assertIn("5 vector programs ready; 1 places left out", said.getvalue())

    def test_no_part_of_the_setup_outlives_it(self):
        part = "import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True);print('up',flush=True);time.sleep(60)"
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together;together.run([sys.executable,'-c',{part!r}])"
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()  # nothing in the setup can answer to this
            start = time.monotonic()
            process.stdout.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\nwith together.started([sys.executable,'-c','raise SystemExit(5)']) as p: p.wait()\nsys.exit(p.returncode+2)"
        self.assertEqual(subprocess.run([sys.executable, "-c", setup]).returncode, 7)

    def test_a_part_that_ends_by_the_broken_pipe_leaves_nothing_either(self):
        part = ("import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True,stdout=subprocess.DEVNULL)\n"
                "while True: print('line',flush=True);time.sleep(0.01)")  # as Ninja with a compiler of its own process group
        setup = (f"import subprocess,sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\n"
                 f"with together.started([sys.executable,'-c',{part!r}],stdout=subprocess.PIPE) as p:\n for line in p.stdout: print('up',flush=True)")
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()
            start = time.monotonic()
            process.stderr.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)

    def test_a_second_start_is_refused_while_the_game_runs(self):
        hold = (f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import desktop,pathlib\nfolder=pathlib.Path(sys.argv[1])\n"
                "with desktop.locked(folder):\n if sys.argv[2]=='plays': (folder/desktop.PLAYING).touch()\n print('up',flush=True);sys.stdin.read()")
        with tempfile.TemporaryDirectory() as temp:
            disc, folder = Path(temp) / "disc.iso", Path(temp) / "cache/setup"
            disc.write_bytes(b"".join(sectors()))
            start = [sys.executable, "-B", ROOT / "tools/desktop.py", "--disc", disc, "--data-dir", temp]
            for mode in ("--direct", "--prepare"):
                with self.subTest(mode), subprocess.Popen([sys.executable, "-B", "-c", hold, folder, "plays"], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as game:
                    self.assertEqual(game.stdout.readline().strip(), b"up")
                    second = subprocess.run([*start, mode], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
                    self.assertEqual((second.returncode, second.stderr.strip()), (3, f"{desktop.TITLE}: {desktop.ALREADY}"))
                    game.stdin.close()
            (folder / desktop.PLAYING).touch()  # a start that was ended by force leaves it behind
            second = subprocess.run([*start, "--direct"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
            self.assertIn("The game is not prepared yet", second.stderr)
            with subprocess.Popen([sys.executable, "-B", "-c", hold, folder, "sets up"], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as other:
                self.assertEqual(other.stdout.readline().strip(), b"up")
                waits = subprocess.Popen([*start, "--direct"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                self.assertEqual(waits.stdout.readline().strip(), "progress 0.00 Another setup is still running; waiting for it")
                other.stdin.close()
                self.assertIn("The game is not prepared yet", waits.communicate(timeout=60)[1])

    def test_a_game_without_its_start_program_keeps_its_card(self):
        with tempfile.TemporaryDirectory() as temp:
            card = Path(temp) / desktop.CARD
            self.assertFalse(desktop.card_in_use(card))
            Path(f"{card}.lock").touch()  # a crash left it behind
            self.assertFalse(desktop.card_in_use(card))
            if os.name == "nt":  # what Windows says while the game holds the file
                with mock.patch("builtins.open", side_effect=PermissionError(13, "Permission denied")):
                    self.assertTrue(desktop.card_in_use(card))
            else:
                import fcntl
                with open(f"{card}.lock", "w") as game:
                    fcntl.flock(game, fcntl.LOCK_EX)
                    self.assertTrue(desktop.card_in_use(card))
                self.assertFalse(desktop.card_in_use(card))

    def test_a_slow_build_says_every_step(self):
        with contextlib.redirect_stdout(io.StringIO()) as said, mock.patch.object(desktop, "QUIET", 0):
            desktop.follow(["80 units, 5 unsupported-instruction stops\n", *(f"[{n}/900] b\n" for n in (1, 2, 3))])
        self.assertEqual(re.findall(r"game, (\d) of 900", said.getvalue()), ["1", "2", "3"])

    def test_a_program_that_never_ends_is_stopped(self):
        with tempfile.TemporaryFile() as log, self.assertRaises(subprocess.TimeoutExpired):
            desktop.watch([sys.executable, "-c", "import time; time.sleep(60)"], None, log, lambda: None, timeout=1)

    def test_only_a_standstill_ends_a_long_step(self):
        """A made-up program that takes more than two hours, with a made-up clock. Every sign of life counts, the time in all never does."""
        clock = [0]

        class Part:
            def wait(self, seconds):
                clock[0] += seconds
                if clock[0] < 7300:
                    raise subprocess.TimeoutExpired("made up", seconds)
                return 0

        def run(look):
            clock[0] = 0
            with mock.patch.object(desktop.together, "started", lambda *a, **k: contextlib.nullcontext(Part())), mock.patch.object(desktop.time, "monotonic", lambda: clock[0]):
                desktop.watch(["made up"], None, log, look)

        def line():
            if clock[0] % 100 == 0:
                log.write(b"a line\n")
                log.flush()
        with tempfile.TemporaryFile() as log:
            with self.subTest("a picture every 100 seconds"):
                run(lambda: clock[0] // 100)
            with self.subTest("a line in the log every 100 seconds"):
                run(line)
            with self.subTest("stands still after 500 seconds"), self.assertRaises(subprocess.TimeoutExpired):
                run(lambda: min(clock[0] // 100, 5))
            self.assertEqual(clock[0], 500 + 3600)

    def test_every_picture_and_program_counts_as_a_sign_of_life(self):
        """Also within the seconds in which the setup says nothing new."""
        seen = []

        def watch(command, env, stream, look):
            temp = Path(command[command.index("--game-dir") + 1])
            work = slot / "vu/work-1/src"
            work.mkdir(parents=True)
            (work / "vu1_a.cpp").write_text("void vu1_a(Vu0Regs &r, std::uint8_t *mem) {\n")
            for step in (lambda: None, lambda: (temp / "frame_000100.ppm").touch(), (work / "vu1_a.o").touch, lambda: (temp / "frame_000200.ppm").touch(), lambda: None):
                step()
                seen.append(look())
            raise InterruptedError
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            slot = Path(temp)
            with mock.patch.object(desktop, "watch", watch), mock.patch.object(desktop.vectors, "images", lambda program: [("a", b""), ("b", b"")]), self.assertRaises(InterruptedError):
                desktop.warm(slot, ["made up"], "clang++", b"")
        self.assertEqual(seen, [(0, 0), (0, 100), (1, 100), (1, 200), (1, 200)])

    def test_the_setup_counts_the_vector_programs_that_were_made(self):
        """The runner names the places it was asked for and, in brackets, the programs made: the generator leaves some places to the interpreter."""
        runner = ("import sys; n = sys.argv[sys.argv.index('--frames') + 1]; "
                  "print('[vu-live +0.0s] loaded %d compiled vector programs from 2 files in vu' if n == '1' else "
                  "'[vu-live +9.1s] 24 new vector programs compiled in 9.0 s (22 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in\\n"
                  "[vu-live +12.1s] 2 new vector programs compiled in 3.0 s (2 with jump targets; generate 0.1, compile 2.4, link 0.5), switched in'); "
                  "print(f'[ee] stopped after {n} frames, 5 cycles: frame limit reached')")
        for loaded, right in ((24, True), (26, False), (22, False)):
            with self.subTest(loaded), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
                self.assertEqual(desktop.prepare_programs(Path(temp), [sys.executable, "-c", runner % loaded], "clang++", b""), right)
                self.assertIn("24 vector programs ready; 2 places left out" if right else
                              f"24 vector programs were compiled, but the next start loaded {loaded}", said.getvalue())

    def test_the_package_holds_every_tool_that_the_setup_loads(self):
        import package
        with tempfile.TemporaryDirectory() as temp:
            for name in package.TOOLS:
                (Path(temp) / name).parent.mkdir(parents=True, exist_ok=True)
                (Path(temp) / name).write_bytes((ROOT / name).read_bytes())
            tools = str(Path(temp) / "tools")
            subprocess.run([sys.executable, "-B", "-c", "import desktop, build"], cwd=tools, env={**os.environ, "PYTHONPATH": tools}, check=True)

    def test_vector_programs_are_found_in_the_boot_program(self):
        import vectors
        idle, end, jump, call, back, branch = (struct.pack("<II", low, 0x2FF | up) for low, up in (
            (0x8000033C, 0), (0x8000033C, 1 << 30), (0x20 << 25, 0), (0x21 << 25, 0), (0x24 << 25, 0), (0x28 << 25, 0)))
        number = struct.pack("<II", 0x21 << 25, 0x2FF | 1 << 31)  # the lower half is a number, not a call
        code = bytearray(idle * 300)
        for place, one in ((2, end), (10, jump), (20, call), (30, back), (40, branch), (50, number), (299, end)):
            code[place * 8:place * 8 + 8] = one
        first = struct.pack("<I", 0x4A000000) + code[:2048] + bytes(4)  # 256 instructions at most in one command
        second = struct.pack("<I", 0x4A000000 | 44 << 16 | 256) + code[2048:]
        noise = struct.pack("<I", 0x4A000000 | 4 << 16) + bytes(range(1, 33))  # looks like a command, but holds no code
        program = bytes(4) + first + second + bytes(4) + noise + bytes(64)
        self.assertEqual(list(vectors.modules(program)), [(0, bytes(code))])
        found = dict(vectors.images(program))
        self.assertEqual(sorted(found), ["0_0000.bin", "0_0020.bin", "0_0060.bin", "0_00B0.bin", "0_0100.bin"])
        self.assertEqual(set(found.values()), {bytes(code).ljust(16384, b"\0")})
        self.assertEqual(list(vectors.images(b"")), [])

    def test_choices_keep_their_places(self):
        # RecompLauncher remembers the position of a choice, not its name. Names may change; the order may not, and new choices go to the end.
        settings = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))["settings"]
        choices = {s["id"]: [c["args"] for c in s["choices"]] for s in settings}
        self.assertEqual(choices["display"][:2], [[], ["--fullscreen"]])
        self.assertEqual(choices["render-scale"][:3], [[], ["--scale", "1"], ["--scale", "2"]])
        self.assertEqual(choices["controller-layout"][:2], [["--controls", "classic"], ["--controls", "racing-triggers"]])

    def test_a_card_that_cannot_be_prepared_does_not_stop_the_setup(self):
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"], [sys.executable, "-c", "print('no card')"]):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    desktop.warm_card(Path(temp), command, "clang++")
                self.assertIn("was not prepared", out.getvalue())

    def test_the_setup_says_whether_a_graphics_card_can_be_used(self):
        adapter, end = "[gpu] A card (driver 1) on Vulkan", "[ps2run] stopped after 2 frames"
        cases = (([adapter, end], "Graphics card ready"), ([adapter], "was not prepared"), ([adapter, "[gpu] a draw program FAILED", end], "was not prepared"),
                 (["[gs] WebGPU unavailable, using the software renderer", end], "too slow to play"))
        for lines, answer in cases:
            with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as out:
                desktop.warm_card(Path(temp), [sys.executable, "-c", f"print({chr(10).join(lines)!r})"], "clang++")
            self.assertIn(answer, out.getvalue())

    def test_the_package_takes_sources_and_misses_no_include(self):
        import package
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)
            (source / "runtime").mkdir()
            (source / "tests").mkdir()
            for name, content in (("CMakeLists.txt", ""), ("LICENSE", ""), ("README.md", ""), ("runtime/a.cpp", '#include "b.h"\n#include "far.h"\n'), ("runtime/b.h", ""),
                                  ("runtime/NOTICE", ""), ("runtime/notes.txt", ""), ("tests/check.py", "")):
                (source / name).write_text(content)
            names = [f.relative_to(source).as_posix() for f in package.runtime_files(source)]
            self.assertEqual(names, ["CMakeLists.txt", "LICENSE", "runtime/NOTICE", "runtime/a.cpp", "runtime/b.h"])
            self.assertFalse(any(map(package.wanted, ("tests/check.py", "runtime/../a.cpp", "other/a.cpp", "a.cpp"))))
            (source / "runtime/c.hpp").write_text('#include "table.tab"\n')
            (source / "runtime/table.tab").write_text("")
            with self.assertRaisesRegex(RuntimeError, "runtime/table.tab"):
                package.runtime_files(source)


if __name__ == "__main__":
    unittest.main()
