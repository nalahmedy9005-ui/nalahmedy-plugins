param([string]$Do = "list", [long]$Hwnd = 0, [int]$X = 0, [int]$Y = 0, [int]$W = 2560, [int]$H = 1392, [int]$Top = 1,
      [int]$Delta = -30, [int]$Steps = 100, [int]$Delay = 30, [int]$Vk = 0x20, [string]$Out = "")
# list: all visible windows (hwnd<TAB>title) into -Out as UTF-8.  place: move/size a window by hwnd.
# wheel: move cursor to X,Y and send Steps wheel events of Delta every Delay ms.  click: left click at X,Y.  key: press virtual key Vk.
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices; using System.Collections.Generic;
public class UI {
 public delegate bool EP(IntPtr h, IntPtr l);
 [DllImport("user32.dll")] public static extern bool EnumWindows(EP e, IntPtr l);
 [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x,int y,int w,int hh, uint f);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
 [DllImport("user32.dll")] public static extern void mouse_event(uint f, int dx, int dy, int data, UIntPtr e);
 [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte sc, uint f, UIntPtr e);
 public static List<string> All() { var o=new List<string>(); EnumWindows((h,l)=>{ if(IsWindowVisible(h)){ var s=new StringBuilder(300); GetWindowText(h,s,300); if(s.Length>0) o.Add(h.ToInt64()+"\t"+s.ToString()); } return true;},IntPtr.Zero); return o; }
}
"@
switch ($Do) {
 "list"  { $l = [UI]::All(); if ($Out) { [IO.File]::WriteAllLines($Out, $l, (New-Object Text.UTF8Encoding $false)) }; "n=$($l.Count)" }
 "place" { $z = if ($Top -eq 1) { [IntPtr](-1) } else { [IntPtr](-2) }; [UI]::ShowWindow([IntPtr]$Hwnd, 1) | Out-Null; [UI]::SetWindowPos([IntPtr]$Hwnd, $z, $X, $Y, $W, $H, 0x0010) | Out-Null; "placed" }
 "back"  { [UI]::SetWindowPos([IntPtr]$Hwnd, [IntPtr]1, 0, 0, 0, 0, 0x0013) | Out-Null; "back" }
 "wheel" { [UI]::SetCursorPos($X, $Y) | Out-Null; Start-Sleep -Milliseconds 150; for ($i = 0; $i -lt $Steps; $i++) { [UI]::mouse_event(0x0800, 0, 0, $Delta, [UIntPtr]::Zero); Start-Sleep -Milliseconds $Delay }; "wheel" }
 "click" { [UI]::SetCursorPos($X, $Y) | Out-Null; Start-Sleep -Milliseconds 150; [UI]::mouse_event(0x0002, 0, 0, 0, [UIntPtr]::Zero); [UI]::mouse_event(0x0004, 0, 0, 0, [UIntPtr]::Zero); "click" }
 "key"   { [UI]::keybd_event([byte]$Vk, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 60; [UI]::keybd_event([byte]$Vk, 0, 2, [UIntPtr]::Zero); "key" }
}
