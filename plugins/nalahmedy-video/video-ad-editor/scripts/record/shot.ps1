param([long]$Hwnd, [string]$Out, [int]$W = 3840, [int]$H = 2088)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class SH {
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x,int y,int w,int hh, uint f);
 [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
}
"@
[SH]::SetProcessDPIAware() | Out-Null
[SH]::ShowWindow([IntPtr]$Hwnd, 4) | Out-Null
[SH]::SetWindowPos([IntPtr]$Hwnd, [IntPtr]::Zero, 0, 0, $W, $H, 0x0014) | Out-Null
Start-Sleep -Milliseconds 2500
$bmp = New-Object System.Drawing.Bitmap $W, $H
$g = [System.Drawing.Graphics]::FromImage($bmp); $dc = $g.GetHdc()
$ok = [SH]::PrintWindow([IntPtr]$Hwnd, $dc, 2)
$g.ReleaseHdc($dc); $g.Dispose(); $bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png); "printed=$ok"
