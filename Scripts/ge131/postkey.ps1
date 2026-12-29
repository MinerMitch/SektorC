
param([int]$vk = 0x74, [int]$hold = 150)
Add-Type @"
using System; using System.Runtime.InteropServices;
public class P {
 [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
 [DllImport("user32.dll")] public static extern uint MapVirtualKey(uint c, uint t);
 [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
}
"@
$ed=(Get-Process UnrealEditor).MainWindowHandle
$scan=[P]::MapVirtualKey([uint32]$vk,0)
$ext = 0
$down = [IntPtr](1 -bor ($scan -shl 16))
$up = [IntPtr](1 -bor ($scan -shl 16) -bor (1 -shl 30) -bor ([int64]1 -shl 31))
"fg: " + [P]::GetForegroundWindow() + " editor: $ed scan: $scan"
[P]::PostMessage($ed, 0x100, [IntPtr]$vk, $down) | Out-Null
Start-Sleep -Milliseconds $hold
[P]::PostMessage($ed, 0x101, [IntPtr]$vk, $up) | Out-Null
"posted vk=$vk"

