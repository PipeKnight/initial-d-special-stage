// The Windows entry point: unpacks the support files, installs the pinned build tools on first use and starts tools/desktop.py.
// Adapted from my Tourist Trophy port. GameFolder.cs decides where the files go when nobody says it with --data-dir. StartWindow.cs asks for the disc
// image and the settings when the program is started without options.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.IO.Pipes;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;

[assembly: AssemblyTitle("Initial D: Special Stage Recomp")]
[assembly: AssemblyProduct("Initial D: Special Stage Recomp")]
[assembly: AssemblyDescription("Builds and starts Initial D: Special Stage from your own PlayStation 2 disc")]
[assembly: AssemblyCompany("PipeKnight")]
[assembly: AssemblyCopyright("Copyright (c) 2026 PipeKnight, MIT licence")]
[assembly: AssemblyVersion("@NUMBER@.0")]
[assembly: AssemblyFileVersion("@NUMBER@.0")]
[assembly: AssemblyInformationalVersion("@VERSION@")]

class Launcher {
    const string Title = "Initial D: Special Stage Recomp", Files = "InitialDSpecialStageRecomp";

    [DllImport("kernel32.dll")]
    static extern uint GetConsoleProcessList(uint[] list, uint size);

    [DllImport("kernel32.dll")]
    static extern bool FreeConsole();

    [DllImport("kernel32.dll")]
    static extern bool SetStdHandle(int which, IntPtr handle);

    static AnonymousPipeServerStream input;  // stays open as long as this program runs

    // Once FreeConsole has closed the console, the number of its input means nothing, and whoever started this program can leave such a number too.
    // Python then fails with "[WinError 50] The request is not supported". No program behind this one reads its input, so all get an empty one.
    static void EmptyInput() {
        input = new AnonymousPipeServerStream(PipeDirection.Out, HandleInheritability.Inheritable);
        if (SetStdHandle(-10, input.ClientSafePipeHandle.DangerousGetHandle())) input.SafePipeHandle.Close();
    }

    static string serial;  // of the disc that WrongDisc() accepted
    static string report = "";  // which disc it refused, for the log

    // A quick look before anything is downloaded; tools/disc.py does the full check. Returns null for the right disc.
    static string WrongDisc(string path) {
        int[,] layouts = {{2048, 0}};
        using (var file = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite)) {
            var sector = new byte[2048];
            for (int i = 0; i < layouts.GetLength(0); ++i) {
                Func<int, string> read = lba => {
                    file.Position = (long)lba * layouts[i, 0] + layouts[i, 1];
                    int got = 0, n;
                    while (got < sector.Length && (n = file.Read(sector, got, sector.Length - got)) > 0) got += n;
                    return got == sector.Length ? Encoding.ASCII.GetString(sector) : "";
                };
                string volume = read(16);
                if (volume.Length < 6 || volume.Substring(1, 5) != "CD001") continue;
                // The root directory says where a file is. The directory's size need not be whole sectors. From the Battle Gear 3 port, df2c7df.
                int root = BitConverter.ToInt32(sector, 158), size = BitConverter.ToInt32(sector, 166);
                Func<string, int[]> find = name => {
                    for (int part = 0; part < Math.Min((size + 2047) / 2048, 64); ++part) {
                        read(root + part);
                        for (int at = 0; at + 33 < sector.Length && sector[at] > 33 && at + sector[at] <= sector.Length; at += sector[at])
                            if (sector[at + 32] >= name.Length && at + 33 + name.Length <= sector.Length &&
                                Encoding.ASCII.GetString(sector, at + 33, name.Length).ToUpperInvariant() == name)
                                return new[] {BitConverter.ToInt32(sector, at + 2), BitConverter.ToInt32(sector, at + 10)};
                    }
                    return new[] {-1, 0};
                };
                int config = find("SYSTEM.CNF")[0];
                if (config <= 0) return "This image has no SYSTEM.CNF, so it is not a complete PlayStation 2 game disc.";
                string start = read(config);
                Match game = Regex.Match(start, @"BOOT2\s*=\s*cdrom0:\\?(SLPM_652\.68|SLPM_744\.20|SLPM_685\.09|SCAJ_250\.08)", RegexOptions.IgnoreCase);
                if (game.Success) {
                    serial = game.Groups[1].Value.ToUpperInvariant().Replace("_", "-").Replace(".", "");
                    return null;
                }
                // Name what is there: a report with this line tells which disc it was.
                Match boot = Regex.Match(start, @"BOOT2\s*=\s*([\x21-\x7e]{1,60})"), version = Regex.Match(start, @"VER\s*=\s*([\x21-\x7e]{1,20})");
                report = "Disc report: " + file.Length + " bytes, volume " + Encoding.ASCII.GetString(Encoding.ASCII.GetBytes(volume.Substring(40, 32))).Trim();
                int[] program = boot.Success ? find(Regex.Replace(boot.Groups[1].Value, @"^cdrom0:[\\/]*|;.*$", "", RegexOptions.IgnoreCase).ToUpperInvariant()) : new[] {-1, 0};
                if (program[0] > 0 && program[1] > 0 && program[1] < 64 << 20) {
                    var data = new byte[program[1]];
                    for (int done = 0; done < data.Length; done += 2048) {
                        if (read(program[0] + done / 2048) == "") break;
                        Array.Copy(sector, 0, data, done, Math.Min(2048, data.Length - done));
                    }
                    using (var sha = System.Security.Cryptography.SHA256.Create())
                        report += ", program " + data.Length + " bytes, SHA-256 " + BitConverter.ToString(sha.ComputeHash(data)).Replace("-", "").ToLowerInvariant();
                }
                return "This disc starts " + (boot.Success ? boot.Groups[1].Value : "no PlayStation 2 program") + ", version " +
                    (version.Success ? version.Groups[1].Value : "not named") + ". Expected Initial D: Special Stage, Japan, SLPM-65268, version 1.01 or 2.00.";
            }
        }
        return "This file is not a PlayStation 2 disc image (.iso).";
    }

    // CMake reads its own folder as a pattern, so with square brackets in the path it does not find its list of compilers. The short name of the folder
    // helps on Windows but not under Wine, where CMake gets the long one again. A copy, without the manual, helps on both.
    static string CMakeBin(string portable, string tmp) {
        string root = Path.Combine(portable, "cmake"), copy = Path.Combine(tmp, "cmake");
        if (root.Contains("[")) {
            if (copy.Contains("[")) throw new IOException("CMake needs a temporary folder without square brackets.");
            foreach (string file in Directory.EnumerateFiles(root, "*", SearchOption.AllDirectories)) {
                string name = file.Substring(root.Length + 1), target = Path.Combine(copy, name);
                if (Regex.IsMatch(name, @"^(doc|man)\\|\\Help\\") || File.Exists(target)) continue;
                Directory.CreateDirectory(Path.GetDirectoryName(target));
                File.Copy(file, target);
            }
            root = copy;
        }
        return Path.Combine(root, "bin");
    }

    static string Quote(string value) {
        return "\"" + Regex.Replace(value, "(\\\\*)(\"|$)", m =>
            m.Groups[1].Value + m.Groups[1].Value + (m.Groups[2].Length == 0 ? "" : "\\\"")) + "\"";
    }

    static int Run(string file, List<string> args, bool quiet = false) {
        var start = new ProcessStartInfo(file, String.Join(" ", args.ConvertAll(Quote)));
        start.UseShellExecute = false;
        start.CreateNoWindow = start.RedirectStandardOutput = start.RedirectStandardError = quiet;
        using (var child = Process.Start(start)) {
            if (quiet) {  // without a console the messages have to be passed on to whoever started this program
                var said = new[] {child.StandardOutput.BaseStream.CopyToAsync(Console.OpenStandardOutput()),
                    child.StandardError.BaseStream.CopyToAsync(Console.OpenStandardError())};
                try { Task.WaitAll(said); } catch (AggregateException) {}
            }
            child.WaitForExit();
            return child.ExitCode;
        }
    }

    static int InstallTools(string powershell, string tmp, string portable, bool play) {
        string key;
        using (var hash = SHA256.Create())
            key = BitConverter.ToString(hash.ComputeHash(Encoding.UTF8.GetBytes(Path.GetFullPath(portable).ToUpperInvariant())));
        // Two first starts at once must not unpack into the same folder.
        using (var gate = new Mutex(false, @"Local\InitialDSpecialStage.Tools." + key)) {
            try {
                if (!gate.WaitOne(TimeSpan.FromMinutes(30))) throw new TimeoutException("Another tool installation is still running.");
            } catch (AbandonedMutexException) {}
            try {
                var options = new List<string> {"-NoProfile", "-NonInteractive", "-ExecutionPolicy", "RemoteSigned",
                    "-File", Path.Combine(tmp, "portable.ps1"), "-Dir", portable};
                if (play) options.Add("-Play");
                return Run(powershell, options);
            } finally {
                gate.ReleaseMutex();
            }
        }
    }

    const string Settings = "start.txt";
    static readonly StartWindow window = new StartWindow(Title, "Your Initial D: Special Stage disc image (Japan, SLPM-65268), .iso",
        "The picture is 4:3, as on the PS2.\r\nEverything else is in the menu under F1 while you play, such as the keys, the window size and the look of the picture.", WrongDisc,
        new StartWindow.Setting("display", "Display", "Window", "Full screen|--fullscreen"),
        new StartWindow.Setting("resolution", "Resolution", "As set in the F1 menu", "Auto: 2x, and 1x if that is too slow|--scale auto", "1x, as on the PS2: the fastest|--scale 1",
            "2x|--scale 2", "3x|--scale 3", "4x, for strong graphics cards|--scale 4", "1x with fewer threads, for weak processors|--scale low-spec"),
        new StartWindow.Setting("vsync", "VSync", "As set in the F1 menu", "On: no tearing|--vsync on", "Off: less delay|--vsync off"),
        new StartWindow.Setting("controls", "Controls", "Controller or keyboard", "Controller with the triggers as pedals|--controls racing-triggers", "Steering wheel and pedals|--controls wheel"),
        new StartWindow.Setting("graphics", "Graphics", "Automatic", "Direct3D 12|--api dx12", "Vulkan|--api vulkan"),
        new StartWindow.Setting("intro", "Logos and film", "As set in the F1 menu", "Skip them: straight to the title|--skip-intro on", "Show them|--skip-intro off"));

    static string Option(List<string> args, string name) {
        int i = args.IndexOf(name);
        return i >= 0 && i + 1 < args.Count ? args[i + 1] : null;
    }

    [STAThread]
    static int Main(string[] command) {
        var args = new List<string>(command);
        if (args.Contains("--version")) {
            Console.WriteLine(Title + " " + Assembly.GetExecutingAssembly()
                .GetCustomAttribute<AssemblyInformationalVersionAttribute>().InformationalVersion);
            return 0;
        }
        if (args.Contains("--help") || args.Contains("-h")) {
            Console.WriteLine(Title + " --disc IMAGE [--inspect-disc | --prepare | --direct]");
            Console.WriteLine("  IMAGE is your own Initial D: Special Stage disc (Japan, SLPM-65268): .iso");
            Console.WriteLine("  --settings shows the start window, also when it is switched off");
            Console.WriteLine("  --move [DIR] moves the game's files to another folder; without DIR a window asks for it");
            Console.WriteLine("  --where lists where the game's files are");
            Console.WriteLine("  [--data-dir DIR] [--setup-dir DIR] [--jobs N] [--cpu auto|avx2|sse4.1|sse2] [--frames N] [--no-card]");
            Console.WriteLine("  [--controls classic|racing-triggers|wheel]");
            Console.WriteLine("  [--fullscreen] [--size WIDTHxHEIGHT] [--scale auto|1|2|3|4|low-spec] [--vsync on|off] [--skip-intro on|off]");
            Console.WriteLine("  [--api auto|dx12|vulkan|software] [--presentation standard|sdl]");
            return 0;
        }
        bool asked = args.Remove("--settings"), interactive = args.Count == 0;
        // A launcher starts the finished game: no empty console window of our own beside it. One that somebody else uses, such as a terminal, stays.
        bool quiet = args.Contains("--direct") && GetConsoleProcessList(new uint[2], 2) < 2;
        if (quiet) FreeConsole();
        EmptyInput();
        string plain = Path.Combine(Path.GetTempPath(), "ids-" + Guid.NewGuid().ToString("N")), tmp = plain;
        IDisposable held = null;
        try {
            var folder = new GameFolder(Title, Files, 2560L << 20, 512L << 20, "cache", "InitialD.ps2", "keys.ini", "disc.txt") {Card = "InitialD.ps2"};
            string data = Option(args, "--data-dir");
            bool told = data != null;  // RecompLauncher and whoever else says where; then nothing here changes
            data = told ? Path.GetFullPath(data) : folder.Find(interactive);
            if (args.Contains("--where")) {
                string at = data ?? folder.Usual, temp = told ? Path.GetTempPath() : Path.Combine(at, @"cache\temp");
                foreach (string line in new[] {"Everything|" + at, "Memory card|" + Path.Combine(at, "InitialD.ps2"), "Keys|" + Path.Combine(at, "keys.ini"),
                    "Quick saves|" + Path.Combine(at, "states"), "Logs|" + Path.Combine(at, "logs"), "Build tools|" + Path.Combine(at, @"cache\portable"),
                    "Compiled game|" + (Option(args, "--setup-dir") ?? Path.Combine(at, @"cache\setup")), "Temporary files|" + temp})
                    Console.WriteLine(line.Split('|')[0].PadRight(17) + line.Split('|')[1]);
                if (data == null) Console.WriteLine("Nothing is there yet. The first start asks for the folder.");
                return 0;
            }
            if (args.Contains("--move") || (interactive && data != null && Control.ModifierKeys == Keys.Shift)) return Move(folder, data, Option(args, "--move"));
            if (data == null && !interactive) data = folder.Usual;
            if (interactive) {  // the disc image and the settings of the last time, or ask
                string remembered = data == null ? null : Path.Combine(data, "disc.txt");
                string image = File.Exists(remembered) ? File.ReadAllText(remembered).Trim() : "";
                if (data != null) window.Load(Path.Combine(data, Settings));
                if ((window.Always || asked || Control.ModifierKeys == Keys.Control || !File.Exists(image)) && !window.Show(ref image)) return 0;
                args.AddRange(new[] {"--disc", image});
                args.AddRange(window.Arguments());
            }
            string disc = Option(args, "--disc");
            if (disc == null) throw new ArgumentException("Expected --disc IMAGE");
            string wrong = WrongDisc(disc);
            if (wrong != null) {
                if (report != "") Console.WriteLine(report);
                if (args.Contains("--prepare")) {
                    Console.WriteLine("wrong-input game " + wrong);  // RecompLauncher asks again
                    string logs = Path.Combine(data, "logs");
                    Directory.CreateDirectory(logs);
                    File.WriteAllText(Path.Combine(logs, DateTime.Now.ToString("'setup-'yyyyMMdd-HHmmss'.log'")), report + "\r\n" + wrong + "\r\n");
                }
                throw new InvalidDataException(wrong);
            }
            if (args.Contains("--inspect-disc")) {
                Console.WriteLine(serial);
                return 0;
            }
            if (interactive) {
                if (data == null) {  // the first start: where do the files go?
                    data = folder.Ask(null);
                    if (data == null) return 0;
                    folder.Remember(data);
                }
                Directory.CreateDirectory(data);
                File.WriteAllText(Path.Combine(data, "disc.txt"), disc);
                window.Save(Path.Combine(data, Settings));
                File.WriteAllText(Path.Combine(data, "About this folder.txt"), About);
            }
            if (!told) {  // temporary files, those of the build tools and of the game included, stay in the one folder as well
                Console.WriteLine("The game's files are in " + data);
                if (interactive) Console.WriteLine("To move them, hold Shift while you start this program, or start it with --move.");
                if (interactive && !window.Always) Console.WriteLine("To see the start window again, hold Ctrl while you start this program, or start it with --settings.");
                tmp = GameFolder.Temporary(data, out held);
                Environment.SetEnvironmentVariable("TEMP", tmp);
                Environment.SetEnvironmentVariable("TMP", tmp);
                Environment.SetEnvironmentVariable("PSModuleAnalysisCachePath", Path.Combine(tmp, "modules"));
            }
            Directory.CreateDirectory(tmp);
            using (var resource = Assembly.GetExecutingAssembly().GetManifestResourceStream("Support"))
            using (var archive = new ZipArchive(resource)) archive.ExtractToDirectory(tmp);
            Environment.SetEnvironmentVariable("INITIAL_D_DATA", data);
            string portable = Path.Combine(data, "cache", "portable");
            // After a finished setup tools/tidy.py deletes the tools that only a setup needs, and says so in this file.
            string tidied = Path.Combine(portable, "tidied.txt");
            bool direct = args.Contains("--direct"), play = File.Exists(tidied);
            // UTF-8 for all that Python reads and prints. In the old code page of Windows some letters of a folder's name stop the setup.
            args.InsertRange(0, new[] {"-I", "-X", "utf8", "-B", Path.Combine(tmp, @"tools\desktop.py")});
        start:
            if (!direct) {
                string powershell = Path.Combine(Environment.SystemDirectory, @"WindowsPowerShell\v1.0\powershell.exe");
                // Modules of PowerShell 7 do not load in Windows PowerShell.
                Environment.SetEnvironmentVariable("PSModulePath", Path.Combine(Path.GetDirectoryName(powershell), "Modules"));
                int status = InstallTools(powershell, tmp, portable, play);
                if (status != 0) throw new InvalidOperationException("The build tools could not be installed; see the messages above.");
                if (!play && File.Exists(tidied)) File.Delete(tidied);  // only now, so that a finished game still starts when the tools could not be fetched
            }
            string python = Path.Combine(portable, @"python\python.exe");
            if (!File.Exists(python)) throw new InvalidOperationException("The game is not prepared yet; run --prepare");
            var path = new List<string>();
            if (!direct && !play) path.Add(CMakeBin(portable, tmp.Contains("[") ? plain : tmp));
            foreach (string sub in new[] {@"llvm-mingw\bin", "ninja", "python"}) path.Add(Path.Combine(portable, sub));
            path.Add(Environment.SystemDirectory);
            Environment.SetEnvironmentVariable("PATH", String.Join(";", path));
            Environment.SetEnvironmentVariable("CXX", "clang++");
            Environment.SetEnvironmentVariable("INITIAL_D_TOOLS", play ? "tidied" : null);
            int code = Run(python, args, quiet);
            if (code == 8 && play && !direct) {  // NEED_TOOLS in tools/desktop.py, after an update for example
                const string again = "The game has to be compiled again, because of an update or because its files changed. That needs about 115 MB of build tools from the internet.";
                Console.WriteLine(again);
                Console.WriteLine("progress 0.01 Downloading about 115 MB of build tools");
                if (interactive && MessageBox.Show(again + "\n\nMemory card, keys and quick saves stay as they are.", Title, MessageBoxButtons.OKCancel) != DialogResult.OK) return 0;
                play = false;
                goto start;
            }
            if (code == 3 && interactive) MessageBox.Show("The game is already running. Close it before you start it again.", Title);
            else if (code != 0 && interactive) MessageBox.Show("Initial D: Special Stage stopped with an error. The console window and the logs folder in\n" +
                data + "\nsay why.", Title);
            return code;
        } catch (Exception e) {
            Console.Error.WriteLine("Error: " + e.Message);
            if (interactive || (args.Count == 1 && args[0] == "--move")) MessageBox.Show(e.Message, Title);
            return 1;
        } finally {
            if (held != null) held.Dispose();
            foreach (string made in new[] {tmp, plain})
                try { if (Directory.Exists(made)) Directory.Delete(made, true); } catch (IOException) {} catch (UnauthorizedAccessException) {}
        }
    }

    const string About = Title + "\r\n\r\nEverything of the game is in this folder: memory card, keys, quick saves, logs, the build tools and the compiled game.\r\n" +
        "To remove the game, delete this folder. " + Files + ".txt beside it, or in %LOCALAPPDATA%, only says where the folder is.\r\n" +
        "To move it, hold Shift while you start the program, or start the program with --move.\r\n" +
        "To see the start window again after switching it off, hold Ctrl while you start the program, or start the program with --settings.\r\n";

    static int Move(GameFolder folder, string from, string to) {
        if (from == null || !Directory.Exists(from)) throw new IOException("There are no files of the game to move yet.");
        GameFolder.CheckNotRunning(from);
        bool ask = to == null;
        if (ask && (to = folder.Ask(from)) == null) return 0;
        to = folder.Move(from, to, Console.WriteLine);
        Console.WriteLine("The game's files are in " + to);
        if (ask) MessageBox.Show("The game's files are now in\n" + to + (Directory.Exists(from) ? "\n\nSome files could not be deleted and are still in\n" + from : ""), Title);
        return 0;
    }
}
