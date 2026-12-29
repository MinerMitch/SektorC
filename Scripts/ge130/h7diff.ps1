Add-Type -AssemblyName System.Drawing
$src = "D:\SektorC\Screenshots\ge130\h7"
$out = "C:\Users\heini\ge130_shots\h7s"
New-Item -ItemType Directory -Force $out | Out-Null
function Load($p) {
  $bmp = New-Object System.Drawing.Bitmap($p)
  $small = New-Object System.Drawing.Bitmap(320,180)
  $g = [System.Drawing.Graphics]::FromImage($small); $g.DrawImage($bmp, 0, 0, 320, 180); $g.Dispose(); $bmp.Dispose()
  $rect = New-Object System.Drawing.Rectangle(0,0,320,180)
  $d = $small.LockBits($rect, [System.Drawing.Imaging.ImageLockMode]::ReadOnly, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $bytes = New-Object byte[] ($d.Stride * 180)
  [System.Runtime.InteropServices.Marshal]::Copy($d.Scan0, $bytes, 0, $bytes.Length)
  $small.UnlockBits($d); $small.Dispose()
  return $bytes
}
$codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$ep = New-Object System.Drawing.Imaging.EncoderParameters(1)
$ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality, [long]80)
foreach ($v in @('r00','r01','r14')) {
  $base = Load "$src\$($v)_none.png"
  $b = [System.Drawing.Bitmap]::FromFile("$src\$($v)_none.png"); $b.Save("$out\$($v)_none.jpg", $codec, $ep); $b.Dispose()
  Get-ChildItem "$src\$($v)_h*.png" | ForEach-Object {
    $cur = Load $_.FullName
    $diff = 0
    for ($i = 0; $i -lt $cur.Length; $i += 4) {
      $dd = [math]::Abs($cur[$i]-$base[$i]) + [math]::Abs($cur[$i+1]-$base[$i+1]) + [math]::Abs($cur[$i+2]-$base[$i+2])
      if ($dd -gt 30) { $diff++ }
    }
    if ($diff -gt 20) {
      $b = [System.Drawing.Bitmap]::FromFile($_.FullName); $b.Save("$out\" + $_.BaseName + ".jpg", $codec, $ep); $b.Dispose()
      Write-Output ("{0} {1}" -f $_.BaseName, $diff)
    }
  }
}
