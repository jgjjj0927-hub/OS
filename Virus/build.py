# build.py — сборка wssvc.exe с обфускацией pyarmor

import subprocess
import sys
from pathlib import Path

MODULES = ["agent.py", "core.py", "persist.py", "tg_notify.py"]
ENTRY = "agent.py"
EXE_NAME = "wssvc"
ICON = "icon.ico"

SRC_DIR = Path("src")
OBF_DIR = Path("obf")
DIST_DIR = Path("dist")
BUILD_DIR = Path("build")


def check_files() -> None:
    missing = [m for m in MODULES if not Path(m).exists()]
    if missing:
        raise SystemExit(f"[build] missing files: {missing}")


def check_pyarmor() -> bool:
    try:
        r = subprocess.run(
            [sys.executable, "-m", "pyarmor", "--version"],
            capture_output=True, text=True, timeout=30,
        )
        if r.returncode == 0:
            print(f"[build] pyarmor: {r.stdout.strip() or r.stderr.strip()}")
            return True
    except Exception:
        pass
    print("[build] pyarmor not available")
    return False


def obfuscate() -> bool:
    """
    Копирует модули в src/, обфусцирует pyarmor gen в obf/.
    Возвращает True при успехе.
    """
    SRC_DIR.mkdir(exist_ok=True)
    for m in MODULES:
        try:
            (SRC_DIR / m).write_text(
                Path(m).read_text(encoding="utf-8"), encoding="utf-8"
            )
        except Exception as e:
            print(f"[build] copy {m} failed: {e}")
            return False

    cmd = [
        sys.executable, "-m", "pyarmor", "gen",
        "--output", str(OBF_DIR),
        "--recursive", str(SRC_DIR),
        "--enable-jit",
        "--assert-call",
    ]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    except Exception as e:
        print(f"[build] pyarmor exec failed: {e}")
        return False

    if r.returncode != 0:
        print(f"[build] pyarmor failed:\n{r.stderr}")
        return False

    print(f"[build] obfuscated -> {OBF_DIR}/")
    return True


def build_exe(use_obf: bool) -> Path:
    """
    Собирает onefile exe. Если use_obf и obf/ готов — берёт исходники оттуда.
    """
    entry = Path(ENTRY)
    paths = [str(Path(".").resolve())]

    if use_obf and (OBF_DIR / ENTRY).exists():
        entry = OBF_DIR / ENTRY
        paths = [str(OBF_DIR.resolve())]
        print(f"[build] using obfuscated entry: {entry}")
    else:
        print(f"[build] using plain entry: {entry}")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--noconsole",
        "--name", EXE_NAME,
        "--paths", ";".join(paths),
        "--clean",
        "--noconfirm",
        "--distpath", str(DIST_DIR),
        "--workpath", str(BUILD_DIR),
        str(entry),
    ]

    icon = Path(ICON)
    if icon.exists():
        cmd.extend(["--icon", str(icon)])
        print(f"[build] icon: {icon}")
    else:
        print("[build] icon.ico missing, building without icon")

    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    except Exception as e:
        raise SystemExit(f"[build] pyinstaller exec failed: {e}")

    if r.returncode != 0:
        print(f"[build] pyinstaller stderr:\n{r.stderr}")
        raise SystemExit(1)

    out = DIST_DIR / f"{EXE_NAME}.exe"
    if not out.exists():
        raise SystemExit(f"[build] expected exe not found: {out}")

    size_mb = out.stat().st_size / (1024 * 1024)
    print(f"[build] done -> {out} ({size_mb:.2f} MB)")
    return out


def copy_runtime():
    """
    Если pyarmor использует внешний runtime-пакет (obf/pyarmor_runtime_xxxxxx),
    копируем его рядом с exe, чтобы exe мог его найти.
    При --onefile PyInstaller обычно вшивает зависимости,
    но pyarmor runtime может требовать отдельной подгрузки.
    """
    for rt in OBF_DIR.glob("pyarmor_runtime_*"):
        if rt.is_dir():
            dst = DIST_DIR / rt.name
            if not dst.exists():
                import shutil
                shutil.copytree(rt, dst)
                print(f"[build] copied runtime: {rt.name}")


def main() -> None:
    check_files()

    use_obf = False
    if "--no-obf" in sys.argv:
        print("[build] obfuscation skipped (--no-obf)")
    else:
        if not check_pyarmor():
            print("[build] install pyarmor: pip install pyarmor")
            print("[build] continuing without obfuscation")
        else:
            use_obf = obfuscate()
            if not use_obf:
                print("[build] obfuscation failed, continuing with plain sources")

    out = build_exe(use_obf)
    if use_obf:
        copy_runtime()
    print(f"[build] final: {out}")


if __name__ == "__main__":
    main()
