# Skriver ljudtoppen (0-1) för en process var 100:e ms: niva.ps1 <pid> <utfil> <sekunder>. Spelar inte in något.
param([int]$Id, [string]$Ut, [int]$Sek)
Add-Type -TypeDefinition @"
using System; using System.Runtime.InteropServices; using System.Collections.Generic;
[ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class Enumr {}
[Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IEnumr { int a(); int GetDefault(int f, int r, out IDev d); }
[Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IDev { int Activate(ref Guid g, int c, IntPtr p, [MarshalAs(UnmanagedType.IUnknown)] out object o); }
[Guid("77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IMgr { int a(); int b(); int GetEnum(out ISes s); }
[Guid("E2F5BB11-0570-40CA-ACDD-3AA01277DEE8"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface ISes { int Count(out int n); int Get(int i, [MarshalAs(UnmanagedType.IUnknown)] out object c); }
[Guid("bfb7ff88-7239-4fc9-8fa2-07c950be9c6d"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface ICtl { int a(); int b(); int c(); int d(); int e(); int f(); int g(); int h(); int i(); int j(); int k(); int Pid(out int p); }
[Guid("C02216F6-8C67-4B5B-9D00-D008E73E0064"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IMet { int Peak(out float p); }
public class Niva {
  public static float Topp(int pid) {
    IDev d; ((IEnumr)new Enumr()).GetDefault(0, 1, out d); object o; Guid g = typeof(IMgr).GUID; d.Activate(ref g, 23, IntPtr.Zero, out o);
    ISes s; ((IMgr)o).GetEnum(out s); int n; s.Count(out n); float m = -1;
    for (int i = 0; i < n; i++) { object c; s.Get(i, out c); int p; ((ICtl)c).Pid(out p); if (pid != 0 && p != pid) continue; float v; ((IMet)c).Peak(out v); if (v > m) m = v; }
    return m; } }
"@
$slut = (Get-Date).AddSeconds($Sek); $w = New-Object IO.StreamWriter $Ut
while ((Get-Date) -lt $slut) { $w.WriteLine((Get-Date).ToString("HH:mm:ss.fff") + " " + [Niva]::Topp($Id).ToString("0.00000", [Globalization.CultureInfo]::InvariantCulture)); $w.Flush(); Start-Sleep -Milliseconds 100; if ($Id -and -not (Get-Process -Id $Id -ErrorAction SilentlyContinue)) { break } }
$w.Close()
