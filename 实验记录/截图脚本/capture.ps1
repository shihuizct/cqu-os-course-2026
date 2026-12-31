param(
  [Parameter(Mandatory=$true)][string]$BashScript,
  [Parameter(Mandatory=$true)][string]$Out,
  [string]$Title = "shot",
  [string]$ReadyFile = "",
  [int]$Cols = 150,
  [int]$Rows = 42
)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public class Win32Cap {
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hwnd, IntPtr hdcBlt, uint nFlags);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr hWnd, uint msg, IntPtr wParam, IntPtr lParam);
  public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr lParam);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, StringBuilder sb, int max);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
  public struct RECT { public int Left, Top, Right, Bottom; }
  public static IntPtr FindByTitle(string part) {
    IntPtr found = IntPtr.Zero;
    EnumWindows((h, l) => {
      if (!IsWindowVisible(h)) return true;
      var sb = new StringBuilder(512);
      GetWindowText(h, sb, 512);
      if (sb.ToString().Contains(part)) { found = h; return false; }
      return true;
    }, IntPtr.Zero);
    return found;
  }
}
"@
$wslPath = "/mnt/c" + $BashScript.Substring(2).Replace("\", "/")
$wtArgs = @('-w', 'new', '--size', "$Cols,$Rows", '--title', "`"$Title`"", 'wsl.exe', '-d', 'Ubuntu-24.04', '--', 'bash', $wslPath)
Start-Process wt.exe -ArgumentList $wtArgs | Out-Null
$h = [IntPtr]::Zero
for ($i = 0; $i -lt 20 -and $h -eq [IntPtr]::Zero; $i++) {
  Start-Sleep -Milliseconds 300
  $h = [Win32Cap]::FindByTitle($Title)
}
if ($h -eq [IntPtr]::Zero) { throw "window not found for title $Title" }
if ($ReadyFile) {
  $deadline = (Get-Date).AddSeconds(180)
  while (-not (Test-Path $ReadyFile)) {
    if ((Get-Date) -gt $deadline) { [Win32Cap]::PostMessage($h, 0x0010, [IntPtr]::Zero, [IntPtr]::Zero) | Out-Null; throw "timeout waiting for $ReadyFile" }
    Start-Sleep -Milliseconds 300
  }
  Start-Sleep -Milliseconds 500
  Remove-Item $ReadyFile -Force -ErrorAction SilentlyContinue
} else {
  Start-Sleep -Seconds 3
}
$r = New-Object Win32Cap+RECT
[Win32Cap]::GetWindowRect($h, [ref]$r) | Out-Null
$width = $r.Right - $r.Left; $height = $r.Bottom - $r.Top
$bmp = New-Object System.Drawing.Bitmap $width, $height
$g = [System.Drawing.Graphics]::FromImage($bmp)
$hdc = $g.GetHdc()
$ok = [Win32Cap]::PrintWindow($h, $hdc, 2)
$g.ReleaseHdc($hdc); $g.Dispose()
$OutDir = Split-Path -Parent $Out
if ($OutDir -and -not (Test-Path $OutDir)) { New-Item -ItemType Directory -Path $OutDir -Force | Out-Null }
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
# 只关闭本次创建的窗口
[Win32Cap]::PostMessage($h, 0x0010, [IntPtr]::Zero, [IntPtr]::Zero) | Out-Null
"captured=$ok size=${width}x${height} -> $Out"
