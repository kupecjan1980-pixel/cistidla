#!/bin/bash
# Installs or updates Čistidla for this user:  curl -fsSL https://raw.githubusercontent.com/kupecjan1980-pixel/cistidla/main/get.sh | bash
set -euo pipefail
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
curl -fsSL https://github.com/kupecjan1980-pixel/cistidla/releases/latest/download/cistidla-linux.tar.gz | tar -xz -C "$T"
bash "$T/cistidla/linux/install.sh"
