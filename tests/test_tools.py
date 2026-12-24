"""Checks of the disc reader and the player's options with made-up images. No game data."""
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import disc


def record(name, lba, size, flags=0):
    data = bytearray(33 + len(name) + (len(name) + 1) % 2)
    data[0], data[25], data[32] = len(data), flags, len(name)
    struct.pack_into("<I4xI", data, 2, lba, size)
    data[33:33 + len(name)] = name
    return bytes(data)


def sectors(serial=b"SLPM_652.68", elf=b"\x7fELF" + bytes(100)):
    cnf = b"BOOT2 = cdrom0:\\" + serial + b";1\r\nVER = 1.01\r\nVMODE = NTSC\r\n"
    volume = bytearray(2048)
    volume[:6] = b"\x01CD001"
    struct.pack_into("<I", volume, 80, 21)
    volume[156:156 + 34] = record(b"\0", 18, 2048, 2)
    folder = record(b"\0", 18, 2048, 2) + record(b"\1", 18, 2048, 2) + record(b"SYSTEM.CNF;1", 19, len(cnf)) + record(serial + b";1", 20, len(elf))
    return [*[bytes(2048)] * 16, bytes(volume), bytes(2048), *(d.ljust(2048, b"\0") for d in (folder, cnf, elf))]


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
        info = disc.prepare(source, self.folder / "game")
        self.assertEqual(json.loads((self.folder / "game/disc.json").read_text())["program"], info["program"])
        self.assertEqual((self.folder / "game/SLPM_652.68").read_bytes()[:4], b"\x7fELF")
        source.stream.close()

    def test_other_and_damaged_images_are_refused(self):
        other = self.image("other.iso", sectors(b"SLES_000.01"))
        with self.assertRaisesRegex(ValueError, "found SLES-00001"):
            disc.identify(other)
        other.stream.close()
        with self.assertRaisesRegex(ValueError, "Not an ISO 9660"):
            self.image("empty.iso", [bytes(2048)] * 20)
        short = self.image("short.iso", sectors()[:20])
        with self.assertRaisesRegex(ValueError, "Truncated"):
            disc.identify(short)
        short.stream.close()


class Program(unittest.TestCase):
    def test_only_the_known_program_is_accepted(self):
        with self.assertRaisesRegex(ValueError, "another version"):
            disc.known(b"\x7fELF" + bytes(100))


class Player(unittest.TestCase):
    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_icons_are_complete(self):
        import icons
        ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("ico", "icns"))
        self.assertEqual([size for size, _ in icons.read_ico(ico)], list(icons.ICO))
        self.assertEqual(icons.read_icns(icns), icons.ICNS)
        self.assertLess(len(ico), icons.ICO_LIMIT, "Python could not open the Windows program as an archive; see tools/icons.py")
        for damaged in (icns[:-1], icns.replace(b"ic07", b"ic08")):
            with self.assertRaises(ValueError):
                icons.read_icns(damaged)

    def test_packaged_scripts_start_with_the_portable_python(self):
        """The Python that Windows players get does not look for modules beside a script; -I does the same here.
        --help must work without other programs and change nothing."""
        icons = [(ROOT / f"packaging/icon.{kind}").stat().st_mtime_ns for kind in ("ico", "icns")]
        import package
        scripts = [name for name in package.TOOLS if name.endswith(".py")]
        self.assertIn("tools/build.py", scripts)
        for name in (*scripts, "tools/icons.py"):
            with self.subTest(name):
                result = subprocess.run([sys.executable, "-I", "-B", ROOT / name, "--help"], capture_output=True, text=True, env=dict(os.environ, PATH=""))
                self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(icons, [(ROOT / f"packaging/icon.{kind}").stat().st_mtime_ns for kind in ("ico", "icns")])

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


if __name__ == "__main__":
    unittest.main()
