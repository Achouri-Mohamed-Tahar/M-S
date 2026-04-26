from __future__ import annotations

import importlib
import os
from pathlib import Path
import subprocess
import sys


def _workspace_root() -> Path:
    return Path(__file__).resolve().parent


def _workspace_venv_python() -> Path:
    root = _workspace_root()
    if os.name == "nt":
        return root / ".venv" / "Scripts" / "python.exe"
    return root / ".venv" / "bin" / "python"


def _is_same_python(path_a: Path, path_b: Path) -> bool:
    try:
        return path_a.resolve().samefile(path_b.resolve())
    except OSError:
        return str(path_a.resolve()).lower() == str(path_b.resolve()).lower()


def _reexec_in_workspace_venv_if_needed() -> None:
    target_python = _workspace_venv_python()
    if not target_python.exists():
        return

    current_python = Path(sys.executable)
    if _is_same_python(current_python, target_python):
        return

    os.execv(str(target_python), [str(target_python), *sys.argv])


def _ensure_runtime_dependencies() -> None:
    required_modules = ["numpy", "rasterio", "matplotlib", "folium"]
    missing = []

    for module_name in required_modules:
        try:
            importlib.import_module(module_name)
        except ModuleNotFoundError:
            missing.append(module_name)

    if not missing:
        return

    requirements_path = _workspace_root() / "requirements.txt"
    if requirements_path.exists():
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", str(requirements_path)]
        )
    else:
        subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])


def main() -> None:
    _reexec_in_workspace_venv_if_needed()
    _ensure_runtime_dependencies()

    from src.gui import launch_gui

    launch_gui()


if __name__ == "__main__":
    main()
