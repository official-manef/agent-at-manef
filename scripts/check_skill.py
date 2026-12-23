"""Run the literal documented commands against two independently built clean archives."""
import hashlib
import json
from pathlib import Path
import re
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
            assert set(z.namelist()) == {"agent-at-manef/" + n for n in [*receipt["sha256"], "receipt.json"]}
            assert not any(part.startswith(".") for n in z.namelist() for part in n.split("/"))
            z.extractall(root)
        kit = root / "agent-at-manef"
        for name, expected in receipt["sha256"].items():
            assert hashlib.sha256((kit / name).read_bytes()).hexdigest() == expected
        for path in [*kit.rglob("*.md"), *kit.glob("examples/**/*.json")]:
            assert not re.search(rb"(?i)https?://|[\w.-]+@[\w.-]+\.[a-z]{2,}|/(?:home|users)/|\+\d{10,}", path.read_bytes())
        with zipfile.ZipFile(kit / "agent-at-manef.pyz") as engine:
            assert engine.read("LICENSE") == (kit / "LICENSE").read_bytes()
            assert all(n.startswith("agent_ssot/") or n in {"LICENSE", "source.json", "__main__.py"}
                       for n in engine.namelist())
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
