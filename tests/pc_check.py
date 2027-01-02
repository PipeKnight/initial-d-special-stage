"""The finished Windows program on a real PC, without questions: the whole setup from an empty folder, a race at 1x and at 4x with the real sound device, quick save
and quick load, and several ways to end the game. Adapted from my Racing Battle port (tests/pc_check.py, 3c76fb2); pc_mute.ps1 is from WRC: Rally Evolved.

  pc_check.py fetch FOLDER --from HOST:IMAGE --sha256 SUM        copy the disc image first; over four connections
  pc_check.py check FOLDER --exe PROGRAM.exe --player FOLDER2    uses FOLDER/disc.iso or --disc; at most --minutes (40)
  pc_check.py stand-in FOLDER                                    the same check with made-up programs, to try this one; no download, no game

FOLDER2 holds the memory card, keys.ini and states of a player whose last quick save is at the start of a race. FOLDER has to be new for a stand-in and may hold only
the disc image for a check. At the end everything in it is deleted, and the note of the game's folder in %LOCALAPPDATA%. The results stay in --out. It ends early when
the drive has less than --keep-free GB left, and does not begin where the game is installed already. PowerShell's permission to run scripts is the one of this PC.
Keys go as messages to the game's own window and to no other. The game opens the real sound device and is muted in Windows' mixer. Everything ends with this program,
also when that is ended from outside. The pictures in --out have to be looked at by somebody."""
import argparse
import ctypes
from ctypes import wintypes
import hashlib
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
import zlib

HERE = Path(__file__).resolve().parent
command_line, sys.argv = sys.argv, sys.argv[:1]  # windows_folder takes its part from there
sys.path.insert(0, str(HERE))
import windows_folder as by_message  # noqa: E402
sys.argv = command_line
sys.path.insert(0, str(HERE.parent / "tools"))
import together  # noqa: E402

user, gdi, kernel = ctypes.WinDLL("user32", use_last_error=True), ctypes.WinDLL("gdi32"), ctypes.WinDLL("kernel32", use_last_error=True)
HANDLE = ctypes.c_void_p
for call in (user.GetDC, user.MonitorFromWindow, gdi.CreateCompatibleDC, gdi.CreateCompatibleBitmap, gdi.SelectObject, kernel.OpenProcess, kernel.CreateToolhelp32Snapshot):
    call.restype = HANDLE
FLAGS = 0x08000000  # no console window
TITLE, FILES, PROGRAMS = "Initial D: Special Stage", "InitialDSpecialStageRecomp", 138
KEYS = {"F1": (0x70, 0x3B, 0), "F5": (0x74, 0x3F, 0), "F8": (0x77, 0x42, 0), "Up": (0x26, 0x48, 1), "Enter": (0x0D, 0x1C, 0), "W": (0x57, 0x11, 0)}


class Stop(Exception):
    pass


# --- programs and windows -------------------------------------------------------------------------------------------------------------------------

class Entry(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("usage", wintypes.DWORD), ("pid", wintypes.DWORD), ("heap", ctypes.c_size_t), ("module", wintypes.DWORD), ("threads", wintypes.DWORD),
                ("parent", wintypes.DWORD), ("priority", wintypes.LONG), ("flags", wintypes.DWORD), ("name", wintypes.WCHAR * 260)]


def image_of(pid):
    process = kernel.OpenProcess(0x1000, False, pid)
    if not process:
        return None
    size, path = wintypes.DWORD(1000), ctypes.create_unicode_buffer(1000)
    good = kernel.QueryFullProcessImageNameW(HANDLE(process), 0, path, ctypes.byref(size))
    kernel.CloseHandle(HANDLE(process))
    return path.value if good else None


def busy(seconds=2):
    """How much of the processor is in use, in percent, and for how long nobody has touched mouse and keyboard, in seconds."""
    def times():
        idle, core, own = ctypes.c_uint64(), ctypes.c_uint64(), ctypes.c_uint64()
        kernel.GetSystemTimes(ctypes.byref(idle), ctypes.byref(core), ctypes.byref(own))
        return idle.value, core.value + own.value  # the idle time is part of the core's
    before = times()
    time.sleep(seconds)
    after, last = times(), (ctypes.c_uint32 * 2)(8)
    user.GetLastInputInfo(last)
    return 100 - 100 * (after[0] - before[0]) / max(1, after[1] - before[1]), (kernel.GetTickCount() - last[1] & 0xFFFFFFFF) / 1000


def programs(folder):
    """{process id: program} of everything that runs out of this folder."""
    snapshot, entry, found = kernel.CreateToolhelp32Snapshot(2, 0), Entry(), {}
    entry.size = ctypes.sizeof(Entry)
    more = kernel.Process32FirstW(HANDLE(snapshot), ctypes.byref(entry))
    while more:
        path = image_of(entry.pid)
        if path and Path(path).is_relative_to(folder):
            found[entry.pid] = Path(path)
        more = kernel.Process32NextW(HANDLE(snapshot), ctypes.byref(entry))
    kernel.CloseHandle(HANDLE(snapshot))
    return found


def owner(window):
    pid = wintypes.DWORD()
    user.GetWindowThreadProcessId(wintypes.HWND(window), ctypes.byref(pid))
    return pid.value


def game_window(folder):
    """The visible window of the ps2run.exe that runs out of this folder."""
    mine, found = {pid for pid, path in programs(folder).items() if path.name == "ps2run.exe"}, []

    def each(window, _):
        if owner(window) in mine and user.IsWindowVisible(wintypes.HWND(window)) and inside(window)[0] > 16:
            found.append(window)
        return True
    user.EnumWindows(by_message.EACH(each), 0)
    return found[0] if found else None


def inside(window):
    rect = wintypes.RECT()
    user.GetClientRect(wintypes.HWND(window), ctypes.byref(rect))
    return rect.right, rect.bottom


def screen_of(window):
    info = (ctypes.c_long * 10)(40)
    user.GetMonitorInfoW(HANDLE(user.MonitorFromWindow(wintypes.HWND(window), 2)), info)
    return info[3] - info[1], info[4] - info[2]


def picture(window, path, client=True):
    """What this window shows, also when something lies over it. A PNG at half size."""
    if not user.SendMessageTimeoutW(window, 0, 0, None, 2, 5000, None):  # WM_NULL; PrintWindow would wait for ever for a window that does not answer
        return False
    rect = wintypes.RECT()
    (user.GetClientRect if client else user.GetWindowRect)(wintypes.HWND(window), ctypes.byref(rect))
    width, height = rect.right - rect.left, rect.bottom - rect.top
    screen = user.GetDC(None)
    paper, bitmap = gdi.CreateCompatibleDC(HANDLE(screen)), gdi.CreateCompatibleBitmap(HANDLE(screen), width, height)
    before = gdi.SelectObject(HANDLE(paper), HANDLE(bitmap))
    user.PrintWindow(wintypes.HWND(window), HANDLE(paper), 3 if client else 2)
    gdi.SelectObject(HANDLE(paper), HANDLE(before))
    data, head = ctypes.create_string_buffer(width * height * 4), struct.pack("<IiiHHIIiiII", 40, width, -height, 1, 32, 0, 0, 0, 0, 0, 0)
    gdi.GetDIBits(HANDLE(paper), HANDLE(bitmap), 0, height, data, ctypes.create_string_buffer(head, len(head) + 16), 0)
    gdi.DeleteObject(HANDLE(bitmap))
    gdi.DeleteDC(HANDLE(paper))
    user.ReleaseDC(None, HANDLE(screen))
    by, data = 2 if width > 1000 else 1, memoryview(data).cast("B")
    w, h, rows = width // by, height // by, []
    for y in range(h):
        line, out = bytes(data[y * by * width * 4:(y * by + 1) * width * 4]), bytearray(w * 3)
        for c in range(3):
            out[c::3] = line[2 - c::4 * by][:w]
        rows.append(b"\0" + bytes(out))

    def part(name, body):
        return struct.pack(">I", len(body)) + name + body + struct.pack(">I", zlib.crc32(name + body))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(b"".join(rows), 6)) + part(b"IEND", b""))
    return len({bytes(row) for row in rows}) > 20  # more than an empty window


class Program(by_message.Program):
    """The finished program, started as by a double-click, but without a console window."""
    def __init__(self, program, out):
        together.windows_job()
        end = time.monotonic() + 30
        while time.monotonic() < end and any(user.GetAsyncKeyState(key) & 0x8000 for key in (0x10, 0x11)):
            time.sleep(0.05)  # somebody types: with Shift the program would ask about moving its files
        self.options, self.out, self.report = (), out, out.with_suffix(".none")
        with out.open("wb") as stream:
            self.process = subprocess.Popen([str(program)], cwd=program.parent, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT, creationflags=FLAGS, env=plain())

    def said(self):
        return self.out.read_text(encoding="utf-8", errors="replace")


def plain():
    """The environment of a double-click. A shell that was started with a permission of its own hands that on, and a player has none."""
    return {k: v for k, v in os.environ.items() if not k.upper().startswith(("PS2_", "SDL_")) and k.upper() not in ("PSEXECUTIONPOLICYPREFERENCE", "PSMODULEPATH")}


class Check:
    def __init__(self, args):
        self.args, self.good, self.began, self.why, self.muting = args, True, time.monotonic(), None, None
        args.out.mkdir(parents=True)
        self.result = (args.out / "result.txt").open("w", encoding="utf-8")
        self.data, self.exe = args.folder / "game", args.folder / "program" / args.exe.name
        self.note = Path(os.environ["LOCALAPPDATA"]) / f"{args.files}.txt"
        self.session = self.window = None

    def say(self, line):
        line = f"{time.monotonic() - self.began:5.0f} s  {line}"
        print(line, flush=True)
        print(line, file=self.result, flush=True)

    def check(self, name, good, seen=""):
        self.good &= bool(good)
        self.say(("ok      " if good else "FAILED  ") + name + (f": {seen}" if seen else ""))
        return good

    def guard(self):
        """Beside everything else: space on the drive and the time. Ends our programs, and with them whatever waits for them."""
        while self.why is None:
            free = shutil.disk_usage(self.args.folder).free / 1e9
            if free < self.args.keep_free:
                self.why = f"only {free:.1f} GB free"
            elif time.monotonic() - self.began > 60 * self.args.minutes or self.args.until and time.time() > self.args.until:
                self.why = "the time is over"
            else:
                time.sleep(1)
                continue
            self.end_programs()

    def end_programs(self):
        for _ in range(20):
            left = programs(self.args.folder)
            if not left:
                return True
            for pid in sorted(left, key=lambda p: left[p] != self.exe):  # the start program first: its end takes the others along
                process = kernel.OpenProcess(1, False, pid)
                if process:
                    kernel.TerminateProcess(HANDLE(process), 9)
                    kernel.CloseHandle(HANDLE(process))
            time.sleep(0.5)
        return False

    def until(self, what, seconds, look):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if self.why:
                raise Stop(self.why)
            if got := look():
                return got
            time.sleep(0.1)
        raise Stop(f"{what}: nothing after {seconds} s")

    def log(self):
        return self.session.read_text(encoding="utf-8", errors="replace")

    def press(self, key, down=True, up=True):
        code, scan, extended = KEYS[key]
        if Path(image_of(owner(self.window)) or "").name != "ps2run.exe":
            raise Stop("the game's window is gone")
        bits = 1 | scan << 16 | extended << 24
        if down:
            user.PostMessageW(wintypes.HWND(self.window), 0x100, code, bits)
        if up:
            time.sleep(0.06)
            user.PostMessageW(wintypes.HWND(self.window), 0x101, code, bits | 3 << 30)
            time.sleep(0.25)

    def answer(self, key, pattern, name, seconds=20):
        """Press a key; the log has to say this afterwards."""
        before = len(self.log())
        self.press(key)
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if got := re.search(pattern, self.log()[before:]):
                self.check(name, True, got[0])
                return got
            time.sleep(0.02)
        raise Stop(f"{name}: " + (self.log()[before:].strip()[-300:] or "the log says nothing"))

    def shot(self, name, window=None, client=True):
        self.check(f"picture {name}.png", picture(window or self.window, self.args.out / f"{name}.png", client))

    def begin(self, run, seconds):
        """After the start button: until the game shows a window. Says what the setup says."""
        said = 0

        def look():
            nonlocal said
            text = run.said()
            while "\n" in text[said:]:
                line, said = text[said:text.index("\n", said)].strip(), text.index("\n", said) + 1
                if re.match(r"progress 0\.\d[05] |\d+ vector programs|Graphics card|The graphics card|No graphics|Warning|Error", line):
                    self.say(f"          {line}")
            if got := re.search(r"^Session log: (.*?)\r?$", text, re.M):
                return Path(got[1])
            for window in by_message.windows(run.process.pid):
                if by_message.kind(window) == "#32770":
                    raise Stop("a message: " + " ".join(map(by_message.text, by_message.parts(window))))
            if run.process.poll() is not None:
                raise Stop(f"the program ended with {run.process.returncode}: {text.strip()[-600:]}")
            return None
        self.session = self.until("the game", seconds, look)
        self.window = self.until("the game's window", 60, lambda: game_window(self.args.folder))

    def shown(self):
        """The game draws with the card and has the real sound device."""
        self.until("the card's way of showing pictures", 60, lambda: re.search(r"\[gpu\] presenting with .*\n", self.log()))
        for line in re.findall(r"^\[gpu\] (?:.* on (?:Vulkan|Direct3D 12)|presenting with .*)$", self.log(), re.M):
            self.say(f"          {line}")
        device = self.until("the sound device", 20, lambda: re.search(r"^\[audio\] (?:sound device|no sound device).*$", self.log(), re.M))[0]
        self.check("the real sound device is open", "no sound device" not in device and "dummy" not in device and "disk" not in device, device)

    def ended(self, run, name):
        """Nothing may be left a few seconds after the start program is gone."""
        since = time.monotonic()
        try:
            code = run.process.wait(60)
        except subprocess.TimeoutExpired:
            code = "none after a minute"
        self.check(f"{name}: the game ends well", code == 0, f"exit {code} after {time.monotonic() - since:.1f} s" + ("" if code == 0 else ": " + run.said().strip()[-300:]))
        time.sleep(1)
        left = programs(self.args.folder)
        self.check(f"{name}: no program is left", not left, ", ".join(p.name for p in left.values()))
        text = self.log()
        self.check(f"{name}: no crash in the log", "[crash" not in text, (re.findall(r"^\[ee\] stopped .*$", text, re.M) or ["the log does not say how it stopped"])[-1])
        shutil.copy(self.session, self.args.out / f"{name}.log")

    def close(self, run, name):
        user.PostMessageW(wintypes.HWND(self.window), 0x10, 0, 0)  # WM_CLOSE, the cross of the window
        self.ended(run, name)

    def policy(self):
        """What a player's PC says about scripts. Nothing is changed here."""
        shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        got = subprocess.run([shell, "-NoProfile", "-Command", "Get-ExecutionPolicy; (Get-ExecutionPolicy -List | ForEach-Object { \"$($_.Scope) $($_.ExecutionPolicy)\" }) -join ', '"],
                             env=plain(), stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60, creationflags=FLAGS).stdout.split("\n")
        self.say(f"          this PC's own permission for PowerShell scripts: {got[0].strip()} ({got[1].strip()})")

    def mute(self):
        """Windows' mixer, only for the programs out of this folder."""
        self.mixer, self.stop = self.args.out / "mixer.txt", self.args.folder / "mixer.stop"
        with self.mixer.open("wb") as stream:
            self.muting = subprocess.Popen(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "RemoteSigned", "-File", HERE / "pc_mute.ps1", "-Folder", self.args.folder, "-Stop", self.stop],
                                           stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT, creationflags=FLAGS, env=plain())
        self.until("the helper that mutes the game", 60, lambda: b"ready" in self.mixer.read_bytes())

    def first(self):
        run = Program(self.exe, self.args.out / "setup.txt")
        run.choose_disc(self.args.disc)
        field, buttons, _ = run.folder()
        self.check("the folder is empty", not self.data.exists())
        run.write(field, self.data)
        run.press(buttons["Use this folder"])
        since = time.monotonic()
        self.begin(run, 60 * self.args.minutes)
        self.check("the setup is done and the game starts by itself", True, f"{(time.monotonic() - since) / 60:.1f} minutes")
        self.check("all vector programs are ready", f"{PROGRAMS} vector programs ready" in run.said())
        self.shown()
        time.sleep(self.args.film)
        self.shot("1-first-start")
        self.close(run, "first")

    def start(self, name, scale=0):
        run = Program(self.exe, self.args.out / f"{name}.txt")
        _, field, boxes, buttons, _ = run.controls()
        if by_message.text(field) != str(self.args.disc):
            self.check("the next start knows the disc", False, by_message.text(field))
        user.SendMessageTimeoutW(boxes[1], 0x14E, {0: 0, 1: 2, 4: 5}[scale], None, 2, 5000, None)  # CB_SETCURSEL, the resolution
        run.press(buttons["Start the game"])
        self.begin(run, 120)
        return run

    def race(self, scale):
        name = f"race-{scale}x"
        run = self.start(name, scale)
        self.check(f"{name}: nothing is built", "Compiling the game" not in run.said())
        self.shown()
        time.sleep(self.args.film / 3)
        user.SetForegroundWindow(wintypes.HWND(self.window))
        loaded = int(self.answer("F8", r"\[state\] loaded frame (\d+)", f"{name}: the older version's quick save is loaded")[1])
        begun = time.monotonic()
        time.sleep(2)  # what the loading itself costs is not the race
        self.press("W", up=False)  # full throttle, and into the first bend
        before, since = len(self.log()), time.monotonic()
        third = self.args.seconds / 3
        for part in range(3):
            time.sleep(max(0, since + third * (part + 1) - time.monotonic()))
            if part < 2:
                self.shot(f"{name}-{part + 1}")
        took, said = time.monotonic() - since, self.log()[before:]
        self.press("W", down=False)
        rates = [float(x) for x in re.findall(r"^\[video\] cadence \d+Hz \dx \d+x\d+ ([\d.]+)", said, re.M)]
        size = re.findall(r"^\[video\] (?:cadence \d+Hz|render) (\dx \d+x\d+)", self.log(), re.M)
        self.check(f"{name}: {scale}x is drawn", size and size[-1].startswith(f"{scale}x "), size[-1] if size else "no line")
        average = sum(rates) / len(rates) if rates else 0
        self.check(f"{name}: full speed for {took:.0f} s", len(rates) >= self.args.seconds * 0.8 and average > 59,
                   f"{average:.1f} refreshes a second, slowest second {min(rates, default=0):.1f}, {len(rates)} seconds counted, {said.count('slow second at')} slow seconds, the sound ran dry {said.count('the sound ran dry')} times")
        states = self.data / "states"
        old = {f.name for f in states.iterdir()}
        saved = int(self.answer("F5", r"\[state\] saved frame (\d+)", f"{name}: quick save")[1])
        self.say(f"          counted another way: {(saved - loaded) / (time.monotonic() - begun):.1f} refreshes a second from the loading to the saving")
        time.sleep(3)
        again = int(self.answer("F8", r"\[state\] loaded frame (\d+)", f"{name}: quick load")[1])
        self.check(f"{name}: it loads what was saved", saved == again > loaded, f"saved {saved}, loaded {again}, begun at {loaded}")
        time.sleep(1)
        self.shot(f"{name}-loaded")
        if scale == 1:
            self.close(run, name)
        else:
            self.answer("F1", r"the quick menu opens .*", f"{name}: F1 opens the menu")
            self.press("Up")  # from the first line to the last one: Quit the game
            self.shot("menu-quit")
            self.press("Enter")
            self.press("Enter")  # really
            self.ended(run, name)
        if pace := re.findall(r"^\[pace\] \d+ new pictures.*?;", self.log(), re.M):
            self.say(f"          the whole run: {pace[-1]}")
        for file in states.iterdir():
            if file.name not in old:
                file.unlink()  # the next race begins at the same place

    def exits(self):
        """Closed while it still starts."""
        for number, wait in enumerate((0, 1.5), 1):
            run = self.start(f"early-{number}")
            time.sleep(wait)
            self.close(run, f"early-{number}")
        run = self.start("after")
        self.shown()
        time.sleep(self.args.film / 3)
        self.shot("after-early-ends")
        self.close(run, "after")
        unchanged = [name for name, digest in by_message.tree(self.args.player).items() if name != "keys.ini" and hashlib.sha256((self.data / name).read_bytes()).hexdigest() != digest]
        self.check("the player's card and quick save are the same", not unchanged, unchanged)

    def clean(self):
        """Nothing stays but --out."""
        self.why = self.why or "the end"
        gone = self.end_programs()
        if self.muting:
            if self.args.folder.exists():
                self.stop.touch()
            try:
                self.muting.wait(10)
            except subprocess.TimeoutExpired:
                self.muting.kill()
            self.check("the game was muted in the mixer", b"muted True" in self.mixer.read_bytes())
        for _ in range(10):
            shutil.rmtree(self.args.folder, ignore_errors=True)
            if not self.args.folder.exists():
                break
            time.sleep(1)
        if self.note.is_file() and Path(self.note.read_text(encoding="utf-8").strip()) == self.data:
            self.note.unlink()
        self.check("no program is left, the folder and the note are deleted", gone and not self.args.folder.exists() and not self.note.exists(), f"{shutil.disk_usage(self.args.out).free / 1e9:.1f} GB free")
        new = sorted({f.name for f in Path(os.environ["TEMP"]).iterdir()} - self.temp)
        self.say(f"          new in the folder for temporary files, whoever made it: {', '.join(new) or 'nothing'}")

    def run(self):
        free = shutil.disk_usage(self.args.folder).free / 1e9
        self.say(f"{free:.1f} GB free; {self.args.exe.name}, SHA-256 {hashlib.sha256(self.args.exe.read_bytes()).hexdigest()}")
        self.say("the processor is {:.0f} % busy, nobody has touched the computer for {:.0f} s".format(*busy()))
        usual = self.note.with_suffix("")
        if self.note.exists() or usual.exists():
            raise SystemExit(f"The game is installed here already ({self.note} or {usual}); nothing was started")
        if free < self.args.keep_free + 3:
            raise SystemExit(f"{free:.1f} GB free are too little; nothing was started")
        self.temp = {f.name for f in Path(os.environ["TEMP"]).iterdir()}
        threading.Thread(target=self.guard, daemon=True).start()
        try:
            self.exe.parent.mkdir()
            shutil.copy(self.args.exe, self.exe)
            self.policy()
            self.mute()
            self.first()
            shutil.copytree(self.args.player, self.data, dirs_exist_ok=True)
            for scale in (1, 4):
                try:
                    self.race(scale)
                except Stop as error:  # the other race and the exits are worth a look all the same
                    if self.why:
                        raise
                    self.check(f"race-{scale}x went through", False, error)
                    if self.session and self.session.is_file():
                        shutil.copy(self.session, self.args.out / f"race-{scale}x-failed.log")
                    self.end_programs()
            self.exits()
        except (Stop, SystemExit, OSError, subprocess.SubprocessError, ValueError, StopIteration) as error:
            self.check("the check went through", False, self.why or f"{type(error).__name__}: {error}")
            if self.session and self.session.is_file():
                shutil.copy(self.session, self.args.out / "last.log")
            for log in (self.data / "logs").glob("setup-*.log"):
                shutil.copy(log, self.args.out)
        finally:
            self.clean()
        self.say("ALL THAT A PROGRAM CAN SEE IS RIGHT; now look at the pictures" if self.good else "SOMETHING FAILED, see above")
        return self.good


# --- before it ------------------------------------------------------------------------------------------------------------------------------------

def fetch(args):
    host, image = args.source.split(":", 1)
    args.folder.mkdir(parents=True, exist_ok=True)
    target, quoted = args.folder / "disc.iso", "'" + image.replace("'", "'\\''") + "'"
    size = int(subprocess.check_output(["ssh", host, f"stat -c %s {quoted}"], stdin=subprocess.DEVNULL, text=True))
    if args.limit:
        size = min(size, args.limit)
    if (shutil.disk_usage(args.folder).free - size) / 1e9 < args.keep_free:
        raise SystemExit("Too little space for the disc image")
    block, step, since, bad = 1 << 20, (size + 4 * (1 << 20) - 1) // (4 * (1 << 20)), time.monotonic(), []
    with target.open("wb") as file:
        file.truncate(size)

    def part(number):
        first, left = number * step * block, max(0, min(step * block, size - number * step * block))
        if not left:
            return
        with target.open("r+b") as file, subprocess.Popen(["ssh", host, f"tail -c +{first + 1} {quoted} | head -c {left}"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE) as source:
            file.seek(first)
            while data := source.stdout.read(block):
                file.write(data)
                left -= len(data)
        if left:
            bad.append(number)
    threads = [threading.Thread(target=part, args=(n,)) for n in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    with target.open("rb") as file:
        found = hashlib.file_digest(file, "sha256").hexdigest()
    print(f"{size / 1e9:.2f} GB in {(time.monotonic() - since) / 60:.1f} minutes, SHA-256 {found}", flush=True)
    if bad or (args.sha256 and found != args.sha256):
        target.unlink()
        raise SystemExit("The copy is not right and was deleted")


def stand_in(args):
    """Made-up programs in the place of the setup, Python and the game; the start program is the real one with another name for its files."""
    import zipfile
    made = args.folder.with_name(args.folder.name + "-made")
    made.mkdir(parents=True)
    compiler = str(Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe")
    references = ["/r:System.Windows.Forms.dll", "/r:System.Drawing.dll", "/r:System.IO.Compression.dll", "/r:System.IO.Compression.FileSystem.dll"]
    args.files = "PcCheckStandInRecomp"
    subprocess.run([compiler, "/nologo", "/platform:x64", *references, f"/out:{made / 'python.exe'}", HERE / "pc_stand_in.cs"], check=True, stdin=subprocess.DEVNULL)
    sources = []
    for name in ("Launcher.cs", "GameFolder.cs", "StartWindow.cs"):
        text = (HERE.parent / "packaging" / name).read_text(encoding="utf-8").replace("@NUMBER@", "1.0.5").replace("@VERSION@", "1.0.5").replace(f'"{FILES}"', f'"{args.files}"')
        sources.append(made / name)
        sources[-1].write_text(text, encoding="utf-8")
    with zipfile.ZipFile(made / "support.zip", "w") as archive:
        archive.writestr("portable.ps1", by_message.INSTALLER)
    args.exe = made / "StandIn.exe"
    subprocess.run([compiler, "/nologo", "/platform:x64", *references, f"/resource:{made / 'support.zip'},Support", f"/out:{args.exe}", *sources], check=True, stdin=subprocess.DEVNULL)
    os.environ["TEST_PYTHON"] = str(made / "python.exe")
    args.folder.mkdir()
    args.disc = by_message.made_up_disc(args.folder / "disc.iso")
    args.film, args.seconds, args.player = 1, 6, made / "player"
    for name, size in (("InitialD.ps2", 300000), ("keys.ini", 900), ("states/quick_2026-12-26_19-21-24_f007300.state", 200000), ("states/quick_2026-12-26_19-21-24_f007300.state.ps2", 300000)):
        (args.player / name).parent.mkdir(parents=True, exist_ok=True)
        (args.player / name).write_bytes(os.urandom(size))
    return made


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=("fetch", "check", "stand-in"))
    p.add_argument("folder", type=Path)
    p.add_argument("--from", dest="source", help="fetch: HOST:IMAGE, read with ssh")
    p.add_argument("--sha256", help="what the image (fetch) or the program (check) has to have")
    p.add_argument("--limit", type=int, help="fetch: only so many bytes, for a try")
    p.add_argument("--exe", type=Path)
    p.add_argument("--disc", type=Path)
    p.add_argument("--player", type=Path)
    p.add_argument("--out", type=Path, help="a new folder for the results; default: FOLDER-results")
    p.add_argument("--minutes", type=float, default=40)
    p.add_argument("--until", help="end at this time at the latest, such as 12:00")
    p.add_argument("--keep-free", type=float, default=35, help="GB")
    p.add_argument("--film", type=float, default=12, help="seconds before a picture of the running game")
    p.add_argument("--seconds", type=float, default=30, help="how long each race is measured")
    args = p.parse_args()
    if args.until:
        args.until = time.mktime(time.strptime(time.strftime("%Y-%m-%d ") + args.until, "%Y-%m-%d %H:%M"))
    args.folder, args.files, made = args.folder.resolve(), FILES, None
    args.out = (args.out or args.folder.with_name(args.folder.name + "-results")).resolve()
    user.SetProcessDpiAwarenessContext(HANDLE(-4))  # sizes in real pixels
    if args.what == "fetch":
        return fetch(args)
    if args.out.exists():
        p.error(f"{args.out} exists already")
    if args.what == "stand-in":
        if args.folder.exists():
            p.error(f"{args.folder} exists already")
        made = stand_in(args)
    else:
        args.disc = (args.disc or args.folder / "disc.iso").resolve()
        for needed in (args.exe, args.disc, args.player and args.player / "InitialD.ps2"):
            if not needed or not needed.is_file():
                p.error(f"no such file: {needed}")
        args.exe, args.player = args.exe.resolve(), args.player.resolve()
        if args.sha256 and hashlib.sha256(args.exe.read_bytes()).hexdigest() != args.sha256.lower():
            p.error(f"{args.exe} is another program than the one to be checked")
        if set(args.folder.iterdir()) - {args.folder / "disc.iso"}:
            p.error(f"{args.folder} holds other files, and everything in it would be deleted")
    try:
        sys.exit(0 if Check(args).run() else 1)
    finally:
        if made:
            shutil.rmtree(made, ignore_errors=True)


if __name__ == "__main__":
    main()
