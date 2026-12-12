$name = [char]0x010C + "istidla"; $app = Join-Path $env:LOCALAPPDATA "Cistidla"
Get-Process Cistidla -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$app*" } | Stop-Process -Force
foreach ($d in [Environment]::GetFolderPath("Programs"), [Environment]::GetFolderPath("Desktop")) { Remove-Item (Join-Path $d "$name.lnk") -ErrorAction SilentlyContinue }
Remove-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\Cistidla" -Recurse -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 500
Remove-Item $app -Recurse -Force -ErrorAction SilentlyContinue
