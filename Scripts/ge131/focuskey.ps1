
param([int]$vk = 0x74, [int]$hold = 150, [int]$cx = 700, [int]$cy = 420, [switch]$NoClick)
Add-Type @"
using System; using System.Runtime.InteropServices;
public class F {
 [StructLayout(LayoutKind.Explicit)] public struct INPUT { [FieldOffset(0)] public uint type; [FieldOffset(8)] public ushort wVk; [FieldOffset(10)] public ushort wScan; [FieldOffset(12)] public uint dwFlags; [FieldOffset(16)] public uint time; [FieldOffset(24)] public IntPtr extra; [FieldOffset(32)] public ulong pad; }
 [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
 [DllImport("user32.dll")] public static extern uint SendInput(uint n, INPUT[] i, int size);
 [DllImport("user32.dll")] public static extern uint MapVirtualKey(uint c, uint t);
 [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint a, uint b, bool f);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
 [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
 [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr h);
 [DllImport("user32.dll")] public static extern bool GetCursorPos(out POINT p);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
 [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint x, uint y, uint d, UIntPtr e);
 public static void Send(ushort vk, bool up) {
   INPUT[] inp = new INPUT[1];
   inp[0].type = 1; inp[0].wVk = 0;
   inp[0].wScan = (ushort)MapVirtualKey(vk, 0);
   inp[0].dwFlags = 0x0008u | (up ? 0x0002u : 0u);
   uint r = SendInput(1, inp, Marshal.SizeOf(typeof(INPUT))); Console.WriteLine("SendInput ret " + r + " size " + Marshal.SizeOf(typeof(INPUT)) + " err " + Marshal.GetLastWin32Error());
 }
 public static void Focus(IntPtr h) {
   IntPtr fg = GetForegroundWindow();
   uint p; uint fgT = GetWindowThreadProcessId(fg, out p);
   uint me = GetCurrentThreadId();
   AttachThreadInput(me, fgT, true);
   BringWindowToTop(h); SetForegroundWindow(h);
   AttachThreadInput(me, fgT, false);
 }
}
"@
$ed=(Get-Process UnrealEditor | Where-Object { $_.MainWindowTitle -like "*Unreal Editor*" }).MainWindowHandle
$prev=[F]::GetForegroundWindow()
$cp=New-Object F+POINT; [F]::GetCursorPos([ref]$cp) | Out-Null
[F]::Focus($ed); Start-Sleep -Milliseconds 500
if (-not $NoClick) {
  [F]::SetCursorPos($cx,$cy) | Out-Null
  Start-Sleep -Milliseconds 100
  [F]::mouse_event(0x0002,0,0,0,[UIntPtr]::Zero)
  Start-Sleep -Milliseconds 60
  [F]::mouse_event(0x0004,0,0,0,[UIntPtr]::Zero)
  Start-Sleep -Milliseconds 400
}
"prev fg: $prev  now: " + [F]::GetForegroundWindow()
[F]::Send([uint16]$vk, $false)
Start-Sleep -Milliseconds $hold
[F]::Send([uint16]$vk, $true)
Start-Sleep -Milliseconds 300
[F]::SetCursorPos($cp.X,$cp.Y) | Out-Null
if ($prev -ne $ed) { [F]::Focus($prev) }
"sent vk=$vk ; restored fg: " + [F]::GetForegroundWindow()






