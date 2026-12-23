"""Entry point inside the generated zip application."""
import sys
import zipfile

from agent_ssot.context_cli import main

if sys.argv[1:] == ["--receipt"]:
    with zipfile.ZipFile(sys.argv[0]) as archive:
        sys.stdout.buffer.write(archive.read("source.json") + b"\n")
    sys.exit(0)

sys.exit(main(sys.argv[1:]))
