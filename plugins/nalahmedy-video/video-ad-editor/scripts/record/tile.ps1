param([string]$Match, [int]$X = 0, [int]$Y = 0, [int]$W = 2560, [int]$H = 1392, [int]$Top = 1)
# يضع نافذة (عنوانها يحتوي Match) في مكان ومقاس محددين. Top=1 فوق الكل، Top=0 يرجعها عادية
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices; using System.Collections.Generic;
public class WT {
 public delegate bool EP(IntPtr h, IntPtr l);
 [DllImport("user32.dll")] public static extern bool EnumWindows(EP e, IntPtr l);
 [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x,int y,int w,int hh, uint f);
 public static List<string> All() { var o=new List<string>(); EnumWindows((h,l)=>{ if(IsWindowVisible(h)){ var s=new StringBuilder(300); GetWindowText(h,s,300); if(s.Length>0) o.Add(s.ToString()); } return true;},IntPtr.Zero); return o; }
 public static List<IntPtr> Find(string m) { var o=new List<IntPtr>(); EnumWindows((h,l)=>{ if(IsWindowVisible(h)){ var s=new StringBuilder(300); GetWindowText(h,s,300); if(s.ToString().Contains(m)) o.Add(h);} return true;},IntPtr.Zero); return o; }
}
"@
if ($Match -eq "?") { [WT]::All(); return }
$hs = [WT]::Find($Match)
$z = if ($Top -eq 1) { [IntPtr](-1) } else { [IntPtr](-2) }
foreach ($h in $hs) { [WT]::SetWindowPos($h, $z, $X, $Y, $W, $H, 0x0010) | Out-Null }
"windows: $($hs.Count)"
