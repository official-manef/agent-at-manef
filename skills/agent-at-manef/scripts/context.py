"""Offline wrapper. Establish the outer archive's trusted digest before extraction."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def main():
    root = Path(__file__).resolve().parents[1]
    engine = root / "agent-at-manef.pyz"
    try:
        receipt = json.loads((root / "receipt.json").read_bytes())
        if engine.is_symlink() or not engine.is_file() or engine.stat().st_size > 2_000_000:
            raise ValueError
        if hashlib.sha256(engine.read_bytes()).hexdigest() != receipt["sha256"][engine.name]:
            raise ValueError
        command = [sys.executable, "-I", "-B", str(engine)]
        source = json.loads(subprocess.check_output(command + ["--receipt"], stderr=subprocess.DEVNULL))
        if any(source[k] != receipt[k] for k in ("commit", "tree", "context_schema")):
            raise ValueError
        return subprocess.call(command + sys.argv[1:])
    except (OSError, TypeError, KeyError, ValueError, subprocess.SubprocessError):
        print('{"ok":false,"error":"engine_unverified"}', file=sys.stderr)
        return 6


if __name__ == "__main__":
    sys.exit(main())
