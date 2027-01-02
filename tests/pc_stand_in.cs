// Made-up programs for "pc_check.py stand-in": python.exe with the setup, and ps2run.exe with a window, the quick menu, a silent sound and the lines of the
// log that the check reads. From my Racing Battle port. No game, no download.
using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;

class Game : Form {
    static readonly int[][] Sizes = {new[] {640, 480}, new[] {800, 600}, new[] {960, 720}, new[] {1280, 960}};
    readonly string keys, limit;
    int menu = -1, row = -1;  // the line of the menu, and that of the page; -1: not there
    bool full, vsync = true, lag, speed;
    Size size = new Size(960, 720);
    int quit, saved = 7300, frames = 7300;
    readonly System.Windows.Forms.Timer second = new System.Windows.Forms.Timer {Interval = 1000};

    static void Say(string line) { Console.Error.WriteLine(line); Console.Error.Flush(); }

    public Game(string[] args) {
        keys = Environment.GetEnvironmentVariable("PS2_KEYS");
        limit = Environment.GetEnvironmentVariable("PS2_PRESENT_MODE");
        foreach (string line in File.Exists(keys) ? File.ReadAllLines(keys) : new string[0]) {
            if (line == "vsync = off") vsync = false;
            if (line == "less_lag = on") lag = true;
            if (line == "show_speed = on") speed = true;
            Match m = Regex.Match(line, @"^window_size = (\d+)x(\d+)$");
            if (m.Success) size = new Size(Int32.Parse(m.Groups[1].Value), Int32.Parse(m.Groups[2].Value));
        }
        Text = "Initial D: Special Stage (stand-in)";
        BackColor = Color.DarkSlateBlue;
        StartPosition = FormStartPosition.CenterScreen;
        ClientSize = size;
        if (args.Contains("--fullscreen")) Shown += (s, e) => Full(true);
        if (limit != null) vsync = limit != "immediate";
        Say("[gpu] Stand-in (none) on " + (Environment.GetEnvironmentVariable("PS2_GPU_BACKEND") == "vulkan" ? "Vulkan" : "Direct3D 12"));
        Say("[gpu] presenting with " + (limit == "fifo" ? "Fifo" : vsync ? "Mailbox" : "Immediate") + " (the surface offers Immediate, Mailbox, Fifo), frame latency 1");
        string scale = Environment.GetEnvironmentVariable("PS2_SCALE") ?? "1";
        second.Tick += (s, e) => { frames += 60; Say("[video] cadence 60Hz " + scale + "x " + (scale == "4" ? "2048x1792" : "512x448") + " 59.9"); };
        second.Start();
        var wave = new MemoryStream();  // four seconds of silence, again and again: the mixer shows the program only while it has the sound device
        var sound = new BinaryWriter(wave);
        const int bytes = 4 * 48000 * 4;
        sound.Write(System.Text.Encoding.ASCII.GetBytes("RIFF")); sound.Write(36 + bytes); sound.Write(System.Text.Encoding.ASCII.GetBytes("WAVEfmt "));
        sound.Write(16); sound.Write((short)1); sound.Write((short)2); sound.Write(48000); sound.Write(48000 * 4); sound.Write((short)4); sound.Write((short)16);
        sound.Write(System.Text.Encoding.ASCII.GetBytes("data")); sound.Write(bytes); sound.Write(new byte[bytes]);
        wave.Position = 0;
        new System.Media.SoundPlayer(wave).PlayLooping();
        Say("[audio] sound device stand-in (silence): 48000 Hz, 2 channels; the game's sound is 48000 Hz stereo");
        FormClosed += (s, e) => Say("[ee] stopped after " + frames + " frames, 1 cycles: window closed");
    }

    void Full(bool on) {
        full = on;
        FormBorderStyle = on ? FormBorderStyle.None : FormBorderStyle.Sizable;
        if (on) Bounds = Screen.FromControl(this).Bounds;
        else ClientSize = size;
    }

    void Save(string name, string value) {
        var lines = (File.Exists(keys) ? File.ReadAllLines(keys) : new string[0]).Where(l => !l.StartsWith(name + " =")).Concat(new[] {name + " = " + value});
        File.WriteAllLines(keys, lines);
        Say("[menu] " + name + " = " + value);
    }

    void Side() {
        if (row == 0) Full(!full);
        if (row == 1 && !full) {
            int at = Array.FindIndex(Sizes, s => s[1] == size.Height);
            int[] next = Sizes[(at + 1) % Sizes.Length];
            ClientSize = size = new Size(next[0], next[1]);
            Save("window_size", next[0] + "x" + next[1]);
        }
        if (row == 2 && limit == null) {
            vsync = !vsync;
            Say("[gpu] presenting with " + (vsync ? "Mailbox" : "Immediate") + " from now on");
            Save("vsync", vsync ? "on" : "off");
        }
        if (row == 3) Save("less_lag", (lag = !lag) ? "on" : "off");
        if (row == 4) Save("show_speed", (speed = !speed) ? "on" : "off");
    }

    protected override void WndProc(ref Message m) {
        if (m.Msg == 0x100) {
            int key = m.WParam.ToInt32();
            if (key == 0x77 && menu < 0) Say("[state] loaded frame " + saved);
            if (key == 0x74 && menu < 0) {
                Say("[state] saved frame " + (saved = frames += 60) + " to quick.state (1 KB)");
                File.WriteAllText(Path.Combine(Path.GetDirectoryName(keys), @"states\quick_new.state"), "made up");
            }
            if (key == 0x70) {
                menu = menu < 0 ? 0 : -1;
                row = -1;
                Say(menu < 0 ? "[menu] the quick menu closes (its key) after 1.0 s; the game goes on" : "[menu] the quick menu opens (key F1) at frame " + frames + "; the game waits");
            } else if (menu >= 0) {
                if (key == 0x28 || key == 0x26) {
                    int by = key == 0x28 ? 1 : -1;
                    if (row < 0) menu = (menu + by + 12) % 12; else row = (row + by + 6) % 6;
                }
                if (key == 0x0D && row < 0 && menu == 7) row = 0;
                if (key == 0x0D && menu == 11 && ++quit == 2) { Say("[menu] the quick menu closes (Quit the game) after 1.0 s; the game goes on"); Close(); }
                if (key == 0x27 && row >= 0) Side();
                if (key == 0x1B) {
                    if (row >= 0) row = -1;
                    else { menu = -1; Say("[menu] the quick menu closes (Esc) after 1.0 s; the game goes on"); }
                }
            }
            Invalidate();
        }
        base.WndProc(ref m);
    }

    protected override void OnPaint(PaintEventArgs e) {
        for (int y = 0; y < ClientSize.Height; y += 8) e.Graphics.DrawLine(Pens.Orange, 0, y, y, ClientSize.Height);
        using (var font = new Font(FontFamily.GenericMonospace, 14))
            e.Graphics.DrawString("menu " + menu + ", line " + row + "\nVSync " + vsync + ", less lag " + lag + ", speed " + speed + "\n" + ClientSize, font, Brushes.White, 20, 20);
    }
}

class StandIn {
    [STAThread]
    static int Main(string[] args) {
        string me = System.Reflection.Assembly.GetExecutingAssembly().Location, data = Environment.GetEnvironmentVariable("INITIAL_D_DATA");
        if (Path.GetFileName(me) == "ps2run.exe") {
            Application.Run(new Game(args));
            return 0;
        }
        string setup = Path.Combine(data, @"cache\setup"), slot = Path.Combine(setup, "0123456789abcdef0123"), game = Path.Combine(slot, @"build\ps2run.exe");
        if (!File.Exists(game)) {
            if (Environment.GetEnvironmentVariable("INITIAL_D_TOOLS") == "tidied") return 8;  // NEED_TOOLS in tools/desktop.py
            foreach (string line in new[] {"progress 0.05 Compiling the game, 1 of 3", "progress 0.50 Compiling the game, 2 of 3", "138 vector programs ready", "Graphics card ready"}) {
                Console.WriteLine(line);
                Thread.Sleep(400);
            }
            Directory.CreateDirectory(Path.GetDirectoryName(game));
            File.Copy(me, game);
            File.WriteAllText(Path.Combine(slot, "ready.json"), "{}");
            foreach (string other in Directory.GetDirectories(setup)) if (other != slot) Directory.Delete(other, true);
            File.WriteAllText(Path.Combine(data, @"cache\portable\tidied.txt"), "");
        }
        string log = Path.Combine(Directory.CreateDirectory(Path.Combine(data, "logs")).FullName, DateTime.Now.ToString("yyyyMMdd-HHmmss") + ".log");
        Func<string, string> option = name => { int i = Array.IndexOf(args, name); return i < 0 ? null : args[i + 1]; };
        var start = new ProcessStartInfo(game, args.Contains("--fullscreen") ? "--fullscreen" : "--window") {UseShellExecute = false, RedirectStandardError = true, WorkingDirectory = data};
        start.EnvironmentVariables["PS2_KEYS"] = Path.Combine(data, "keys.ini");
        if (option("--vsync") != null) start.EnvironmentVariables["PS2_PRESENT_MODE"] = option("--vsync") == "on" ? "fifo" : "immediate";
        if (option("--scale") != null) start.EnvironmentVariables["PS2_SCALE"] = option("--scale");
        if (option("--api") != null) start.EnvironmentVariables["PS2_GPU_BACKEND"] = option("--api");
        using (var writer = new StreamWriter(new FileStream(log, FileMode.Create, FileAccess.Write, FileShare.ReadWrite)) {AutoFlush = true})
        using (var run = Process.Start(start)) {
            Console.WriteLine("Session log: " + log);
            string line;
            while ((line = run.StandardError.ReadLine()) != null) writer.WriteLine(line);
            run.WaitForExit();
            return run.ExitCode;
        }
    }
}
