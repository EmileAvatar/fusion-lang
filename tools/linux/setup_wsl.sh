#!/usr/bin/env bash
# One-time set-up of the WSL Ubuntu for Fusion's Linux tests (CLAUDE.md Rule 0b).
# [OS] linux - run inside WSL (or any Ubuntu / Debian): GCC 14, Python with a venv in ~/.fusion-linux;
#      windows: python tools/linux/linux_check.py --setup-wsl  (it strips the CR line ends git's autocrlf may add,
#      and sudo asks for the Ubuntu password - typed by the user, never stored); macos / other: Docker instead.
# $1: the path of files/requirements.txt (default: beside this script's repo).
set -e
requirements="${1:-$(cd "$(dirname "$0")" && pwd)/../../files/requirements.txt}"
sudo apt-get update
sudo apt-get install -y gcc-14 python3 python3-venv python3-pip git
mkdir -p "$HOME/.fusion-linux/bin"
# `gcc` means GCC 14 for the tests (D.390), without changing the system's default gcc
ln -sf "$(command -v gcc-14)" "$HOME/.fusion-linux/bin/gcc"
python3 -m venv "$HOME/.fusion-linux/venv"
"$HOME/.fusion-linux/venv/bin/pip" install -r "$requirements"
echo "[OK] WSL ready: python tools/linux/linux_check.py --wsl"
