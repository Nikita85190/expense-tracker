#!/usr/bin/env python3
"""Post-edit hook: run linters and tests based on changed file types."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent


def run(cmd: list[str], cwd: Path = ROOT) -> int:
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    return result.returncode


def main():
    files: list[str] = []
    try:
        data = json.loads(sys.stdin.read())
        files = data.get("file_paths", [])
    except Exception:
        files = sys.argv[1:]

    py_files = [f for f in files if f.endswith(".py")]
    cs_files = [f for f in files if f.endswith(".cs")]

    exit_code = 0

    if py_files:
        venv_python = ROOT / "mcp-server" / ".venv" / "Scripts" / "python.exe"
        if not venv_python.exists():
            venv_python = ROOT / "mcp-server" / ".venv" / "bin" / "python"

        venv_ruff = ROOT / "mcp-server" / ".venv" / "Scripts" / "ruff.exe"
        if not venv_ruff.exists():
            venv_ruff = ROOT / "mcp-server" / ".venv" / "bin" / "ruff"

        if venv_ruff.exists():
            print(f"[post-edit] ruff check on {len(py_files)} file(s)...")
            exit_code |= run([str(venv_ruff), "check", "--fix"] + py_files)
        else:
            print("[post-edit] ruff not found in venv, skipping lint")

        print("[post-edit] Python checks done")

    if cs_files:
        api_proj = ROOT / "api" / "ExpenseTracker.Api"
        if api_proj.exists():
            print("[post-edit] dotnet build check...")
            exit_code |= run(["dotnet", "build", "--no-restore", "-q"], cwd=api_proj)
        print("[post-edit] C# checks done")

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
