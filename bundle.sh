#!/bin/bash
# Copies what the installers need into a folder (or, with PUBLIC=1, for a release): bundle.sh DIR
set -e; cd "$(dirname "$(readlink -f "$0")")"; D=$1/cistidla
mkdir -p "$D"/{linux,windows,img}; cp linux/{cistidla.py,install.sh} "$D/linux/"; cp img/{pozadi,jar,solvina,ikona-512}.png img/drhnuti.wav "$D/img/"
cp windows/{Cistidla.exe,cistidla.ico,install.ps1,uninstall.ps1} "$D/windows/"; for f in solvina.{mp3,wav,ogg}; do [ ! -f "$f" ] || [ -n "${PUBLIC:-}" ] || cp "$f" "$D/"; done   # (the own sound: private copies only)
cp windows/INSTALL-CISTIDLA-WINDOWS.bat "$1/"
