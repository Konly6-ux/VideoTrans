#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
PyInstaller runtime hook to ensure Torch/CUDA DLLs are discoverable at runtime on Windows.

- Adds torch lib directory to PATH and os.add_dll_directory
- Adds common CUDA toolkit locations to PATH (if present)
- Sets CUDA-related environment variables for more robust loading
"""

import os
import sys
from pathlib import Path


def _add_dir(path: Path):
    try:
        if not path or not path.exists():
            return False
        path_str = str(path)
        if hasattr(os, "add_dll_directory"):
            try:
                os.add_dll_directory(path_str)  # Windows 10 1903+
            except Exception:
                pass
        if path_str not in os.environ.get("PATH", ""):
            os.environ["PATH"] = path_str + os.pathsep + os.environ.get("PATH", "")
        return True
    except Exception:
        return False


def _maybe_add_cuda_toolkit_paths():
    candidates = []
    program_files = os.environ.get("ProgramFiles", r"C:\\Program Files")
    program_files_x86 = os.environ.get("ProgramFiles(x86)", r"C:\\Program Files (x86)")
    local_toolkit = Path("C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA")

    # Typical CUDA Toolkit layouts
    for base in [Path(program_files), Path(program_files_x86), local_toolkit]:
        if base.exists():
            for ver_dir in sorted(base.glob("CUDA/*")):
                bin_dir = ver_dir / "bin"
                lib_dir = ver_dir / "lib" / "x64"
                _add_dir(bin_dir)
                _add_dir(lib_dir)


def _configure_env():
    # Allow lazy module loading to avoid eager failures
    os.environ.setdefault("CUDA_MODULE_LOADING", "LAZY")
    # Prevent spawning windows for subprocess
    os.environ.setdefault("FFMPEG_NO_WINDOW", "1")


def _main():
    _configure_env()

    # Torch lib directory
    try:
        import torch  # noqa: F401
        torch_lib_dir = Path(sys.modules["torch"].__file__).parent / "lib"
        _add_dir(torch_lib_dir)
    except Exception:
        pass

    # Torchaudio may bring additional backend DLLs
    try:
        import torchaudio  # noqa: F401
        ta_lib = Path(sys.modules["torchaudio"].__file__).parent
        _add_dir(ta_lib)
    except Exception:
        pass

    # Try to add CUDA toolkit dirs if present (optional in target machine)
    _maybe_add_cuda_toolkit_paths()


_main()


