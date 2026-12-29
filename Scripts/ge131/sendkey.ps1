
param([int]$vk = 0x74, [int]$hold = 120, [switch]$NoFocus)
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class K {
 [StructLayout(LayoutKind.Sequential)] public struct KEYBDINPUT { public ushort wVk; public ushort wScan; public uint dwFlags; public uint time; public IntPtr dwExtraInfo; }
 [StructLayout(LayoutKind.Sequential)] public struct MOUSEINPUT { public int dx; public int dy; public uint mouseData; public uint dwFlags; public uint time; public IntPtr dwExtraInfo; }
 [StructLayout(LayoutKind.Explicit)] public struct IU { [FieldOffset(0)] public MOUSEINPUT mi; [FieldOffset(0)] public KEYBDINPUT ki; }
 [StructLayout(LayoutKind.Sequential)] public struct INPUT { public uint type; public IU u; }
 [DllImport("user32.dll", SetLastError=true)] public static extern uint SendInput(uint n, INPUT[] i, int size);
 [DllImport("user32.dll")] public static extern uint MapVirtualKey(uint c, uint t);
 [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
 [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint a, uint b, bool f);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
 [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
 [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr h);
 [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
 public static void Send(ushort vk, bool up) {
   INPUT[] inp = new INPUT[1];
   inp[0].type = 1;
   inp[0].u.ki.wVk = 0;
   inp[0].u.ki.wScan = (ushort)MapVirtualKey(vk, 0);
   inp[0].u.ki.dwFlags = 0x0008u | (up ? 0x0002u : 0u); // scancode
   SendInput(1, inp, Marshal.SizeOf(typeof(INPUT)));
 }
 public static void Focus(IntPtr h) {
   IntPtr fg = GetForegroundWindow();
   uint p; uint fgT = GetWindowThreadProcessId(fg, out p);
   uint me = GetCurrentThreadId();
   AttachThreadInput(me, fgT, true);
   BringWindowToTop(h);
   SetForegroundWindow(h);
   AttachThreadInput(me, fgT, false);
 }
}
"@
$ed = (Get-Process UnrealEditor).MainWindowHandle
$prev = [K]::GetForegroundWindow()
if (-not $NoFocus) { [K]::Focus($ed); Start-Sleep -Milliseconds 400 }
"fg before: $prev  now: " + [K]::GetForegroundWindow() + "  editor: $ed"
[K]::Send([uint16]$vk, $false)
Start-Sleep -Milliseconds $hold
[K]::Send([uint16]$vk, $true)
Start-Sleep -Milliseconds 300
if (-not $NoFocus -and $prev -ne $ed) { [K]::Focus($prev) }
"sent vk=$vk"


