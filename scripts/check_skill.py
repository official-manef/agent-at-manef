"""Run the literal documented commands against two independently built clean archives."""
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td).resolve()
        paths = [root / "one.zip", root / "two.zip"]
        for p in paths:
            receipt = json.loads(subprocess.check_output(
                [sys.executable, "-I", ROOT / "scripts/build_skill.py", "--output", p], cwd=root))
            assert hashlib.sha256(p.read_bytes()).hexdigest() == receipt["bundle_sha256"]
        assert paths[0].read_bytes() == paths[1].read_bytes()
        with zipfile.ZipFile(paths[0]) as z:
            z.extractall(root)
        kit = root / "agent-at-manef"
        for name, expected in receipt["sha256"].items():
            assert hashlib.sha256((kit / name).read_bytes()).hexdigest() == expected
        readme = (kit / "README.md").read_text(encoding="utf-8")
        commands = [shlex.split(line)[1:] for line in readme.splitlines() if line.startswith("python ")]
        assert len(commands) == 10
        results = []
        for args in commands:
            raw = subprocess.check_output([sys.executable, *args], cwd=kit)
            results.append(json.loads(raw) if raw else None)
        assert results[0]["commit"] == receipt["commit"] and results[0]["tree"] == receipt["tree"]
        assert not results[5]["written"] and results[6]["written"]
        assert results[2]["effective_revision"] != results[7]["effective_revision"]
        assert (kit / "booking-view/overlay/design.md").read_bytes() == b"Booking review"
        (kit / "agent-at-manef.pyz").write_bytes(b"changed")
        refusal = subprocess.run([sys.executable, *commands[1]], cwd=kit, capture_output=True)
        assert refusal.returncode == 6 and not refusal.stdout
        print(json.dumps(dict(ok=True, commands=len(commands), reproducible=True, tamper_refused=True,
                              commit=receipt["commit"], sha256=receipt["bundle_sha256"])))


if __name__ == "__main__":
    main()
