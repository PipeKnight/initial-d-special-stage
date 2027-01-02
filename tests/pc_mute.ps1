# mute.ps1 FOLDER STOPFILE: Windows' volume mixer, only for programs whose file lies in FOLDER: muted as soon as they open a sound device. Ends when STOPFILE exists
param([string]$Folder, [string]$Stop, [switch]$List)
Add-Type -TypeDefinition @'
using System; using System.Collections.Generic; using System.Diagnostics; using System.Runtime.InteropServices;
[ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class Devices {}
[Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IDevices { int EnumAudioEndpoints(int flow, int states, out ICollection c); }
[Guid("0BD7A1BE-7A1A-44DB-8397-CC5392387B5E"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface ICollection { int GetCount(out int n); int Item(int i, out IDevice d); }
[Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IDevice { int Activate(ref Guid id, int context, IntPtr p, [MarshalAs(UnmanagedType.IUnknown)] out object o); }
[Guid("77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IManager { int A(); int B(); int GetSessionEnumerator(out ISessions s); }
[Guid("E2F5BB11-0570-40CA-ACDD-3AA01277DEE8"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface ISessions { int GetCount(out int n); int GetSession(int i, [MarshalAs(UnmanagedType.IUnknown)] out object o); }
[Guid("BFB7FF88-7239-4FC9-8FA2-07C950BE9C6D"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface ISession { int A(); int B(); int C(); int D(); int E(); int F(); int G(); int H(); int I(); int J(); int K(); int GetProcessId(out uint pid); }
[Guid("87CE5498-68D6-44E5-9215-6DA47EF883D8"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IVolume { int SetMasterVolume(float v, ref Guid c); int GetMasterVolume(out float v); int SetMute(bool m, ref Guid c); int GetMute(out bool m); }
public static class Mixer {
  public static List<string> Pass(string folder, bool change) {
    var said = new List<string>(); ICollection all; ((IDevices)new Devices()).EnumAudioEndpoints(0, 1, out all); int n; all.GetCount(out n);
    for (int i = 0; i < n; i++) { IDevice d; all.Item(i, out d); var id = typeof(IManager).GUID; object o; if (d.Activate(ref id, 23, IntPtr.Zero, out o) != 0) continue;
      ISessions s; ((IManager)o).GetSessionEnumerator(out s); int m; s.GetCount(out m);
      for (int k = 0; k < m; k++) { object q; s.GetSession(k, out q); uint pid; ((ISession)q).GetProcessId(out pid); string path = ""; try { path = Process.GetProcessById((int)pid).MainModule.FileName; } catch { }
        if (!path.StartsWith(folder, StringComparison.OrdinalIgnoreCase)) { if (!change) said.Add("another program"); continue; }
        bool was; var v = (IVolume)q; v.GetMute(out was); if (change && !was) { var none = Guid.Empty; v.SetMute(true, ref none); v.GetMute(out was); said.Add("muted " + was + ": " + System.IO.Path.GetFileName(path)); } } }
    return said; } }
'@
$Folder = $Folder.Replace('/', '\').TrimEnd('\') + '\'
if ($List) { "sessions of other programs, left alone: $([Mixer]::Pass($Folder, $false).Count)"; exit }
"ready"; while (-not (Test-Path $Stop)) { [Mixer]::Pass($Folder, $true); Start-Sleep -Milliseconds 40 }
