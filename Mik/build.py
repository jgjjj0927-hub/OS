#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Сборка mailer.exe через PyInstaller

import os
import sys
import subprocess


def собрать():
    os.makedirs("dist", exist_ok=True)
    os.makedirs("build_mailer", exist_ok=True)

    аргументы = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--noconsole",
        "--name", "mailer",
        "--distpath", "dist",
        "--workpath", "build_mailer",
        "--specpath", "build_mailer",
        "--collect-all", "tkinter",
        "mailer.py",
    ]
    print("[*] " + " ".join(аргументы))
    subprocess.run(аргументы, check=True)
    print()
    print("✅ Готово: dist/mailer.exe")


if __name__ == "__main__":
    собрать()
