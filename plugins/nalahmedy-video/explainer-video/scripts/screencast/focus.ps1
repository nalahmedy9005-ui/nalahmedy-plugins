# Windows only.
Add-Type 'using System;using System.Runtime.InteropServices;public class W{[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);}'
$p = Get-Process Resolve | ? MainWindowHandle -ne 0 | select -First 1
(New-Object -ComObject WScript.Shell).SendKeys('%')
[W]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
