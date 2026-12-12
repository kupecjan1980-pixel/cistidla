# Builds Cistidla.exe with the C# compiler that comes with Windows
$ErrorActionPreference = "Stop"
$f = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319"
Set-Location $PSScriptRoot
& "$f\csc.exe" /nologo /codepage:65001 /optimize /target:winexe /platform:anycpu /out:Cistidla.exe /win32icon:cistidla.ico /win32manifest:app.manifest `
  "/lib:$f\WPF" /r:PresentationFramework.dll /r:PresentationCore.dll /r:WindowsBase.dll /r:UIAutomationTypes.dll "/r:$f\System.Xaml.dll" `
  /resource:pozadi-win.png,pozadi.png /resource:jar.png,jar.png /resource:solvina.png,solvina.png /resource:ikona-512.png,ikona.png /resource:drhnuti.wav,drhnuti.wav Cistidla.cs
if ($LASTEXITCODE) { exit 1 }
