@echo off
rem Double-click in Windows: installs Cistidla (JAR and SOLVINA)
powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%~dp0cistidla\windows\install.ps1"
