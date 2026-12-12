#!/bin/bash
# Čistidla for Linux: copied into the home folder, into the app menu and on the desktop. Can be run again.
set -e
cd "$(dirname "$(readlink -f "$0")")"
I=img; [ -d img ] || I=../img
D="$HOME/.local/share/cistidla"; A="$HOME/.local/share/applications"; C="$HOME/.local/share/icons/hicolor/512x512/apps"
python3 -c 'import gi; gi.require_version("Gtk","4.0"); from gi.repository import Gtk' || { echo "GTK 4 for Python is missing."; exit 1; }
mkdir -p "$D/img" "$A" "$C"
cp cistidla.py "$D/"; cp $I/{pozadi,jar,solvina}.png $I/drhnuti.wav "$D/img/"; cp ../solvina.{mp3,wav,ogg} "$D/" 2>/dev/null || true; cp $I/ikona-512.png "$C/cz.sedivec.cistidla.png"
cat > "$A/cz.sedivec.cistidla.desktop" <<X
[Desktop Entry]
Type=Application
Name=Čistidla
Comment=Vyčistí počítač: JAR lehce, SOLVINA důkladně
Exec=/usr/bin/python3 "$D/cistidla.py"
Icon=cz.sedivec.cistidla
Categories=System;
StartupWMClass=cz.sedivec.cistidla
X
P=$(xdg-user-dir DESKTOP 2>/dev/null || true)
if [ -n "$P" ] && [ "$P" != "$HOME" ] && [ -d "$P" ]; then install -m 755 "$A/cz.sedivec.cistidla.desktop" "$P/cistidla.desktop"; fi
update-desktop-database "$A" 2>/dev/null || true
echo "Čistidla are installed."
