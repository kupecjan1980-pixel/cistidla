# Cistidla for Windows: copied for this user, shortcuts on the desktop and in Start, an entry in Settings > Apps. No admin needed.
$ErrorActionPreference = "Stop"
$name = [char]0x010C + "istidla"     # (by code: the file stays plain ASCII)
$app = Join-Path $env:LOCALAPPDATA "Cistidla"
Add-Type -AssemblyName System.Windows.Forms
try {
    Get-Process Cistidla -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$app*" } | Stop-Process -Force
    New-Item -ItemType Directory -Force $app | Out-Null
    Start-Sleep -Milliseconds 400
    foreach ($f in "Cistidla.exe", "cistidla.ico", "uninstall.ps1") { Copy-Item (Join-Path $PSScriptRoot $f) $app -Force }
    foreach ($e in "mp3", "wav") { Copy-Item (Join-Path (Split-Path $PSScriptRoot) "solvina.$e") $app -Force -ErrorAction SilentlyContinue }
    Get-ChildItem $app | Unblock-File
    $sh = New-Object -ComObject WScript.Shell
    foreach ($d in [Environment]::GetFolderPath("Programs"), [Environment]::GetFolderPath("Desktop")) {
        # (saved under a plain name first: WScript.Shell writes the Czech letter only on a Czech Windows)
        $tmp = Join-Path $d "Cistidla-new.lnk"
        $l = $sh.CreateShortcut($tmp); $l.TargetPath = "$app\Cistidla.exe"; $l.WorkingDirectory = $app; $l.IconLocation = "$app\cistidla.ico"; $l.Save()
        Move-Item $tmp (Join-Path $d "$name.lnk") -Force
    }
    $u = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\Cistidla"
    New-Item -Force $u | Out-Null
    Set-ItemProperty $u DisplayName $name; Set-ItemProperty $u DisplayVersion "1.1"; Set-ItemProperty $u DisplayIcon "$app\cistidla.ico"
    Set-ItemProperty $u UninstallString "powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$app\uninstall.ps1`""
    Set-ItemProperty $u NoModify 1 -Type DWord; Set-ItemProperty $u NoRepair 1 -Type DWord
    if ($args -notcontains "-quiet") { Start-Process "$app\Cistidla.exe" }
} catch { [Windows.Forms.MessageBox]::Show("Instalace se nepovedla: $($_.Exception.Message)", "Cistidla") | Out-Null; exit 1 }
