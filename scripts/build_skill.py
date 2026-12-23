"""Build the offline context skill strictly from committed, allowlisted Git blobs."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "skills/agent-at-manef/"
MODULES = ("__init__", "adapters", "core", "context", "context_cli")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def archive(files):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED) as z:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data)
    return output.getvalue()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def build():
    commit = git("rev-parse", "HEAD").decode().strip()
    tree = git("rev-parse", commit + "^{tree}").decode().strip()

    def blob(name):
        return git("cat-file", "blob", commit + ":" + name)

    if blob("scripts/build_skill.py").replace(b"\r\n", b"\n") != Path(__file__).read_bytes().replace(b"\r\n", b"\n"):
        raise ValueError("Run the builder committed at HEAD")
    code = {f"agent_ssot/{m}.py": blob(f"agent_ssot/{m}.py") for m in MODULES}
    code["LICENSE"] = blob("LICENSE")
    code["__main__.py"] = blob(PREFIX + "scripts/entry.py")
    code["source.json"] = json.dumps(dict(commit=commit, tree=tree, context_schema=2),
                                     sort_keys=True).encode()
    files = {"agent-at-manef.pyz": archive(code), "LICENSE": code["LICENSE"]}
    for name in ("README.md", "SKILL.md", "scripts/context.py"):
        files[name] = blob(PREFIX + name)
    names = git("ls-tree", "--name-only", "-r", commit, "--", "examples/scoped").decode().splitlines()
    example = "examples/scoped/"
    allowed = {example + "workspace.json", example + "instances.json"}
    manifest = json.loads(blob(example + "instances.json"))
    for layer in ("cores", "instances"):
        for row in manifest[layer]:
            allowed.update(example + layer + "/" + row["id"] + "/" + r["path"] for r in row["resources"])
    if set(names) != allowed or len(names) != 15:
        raise ValueError("Review the complete demo allowlist before packaging")
    for name in names:
        files[name] = blob(name)
    receipt = dict(commit=commit, tree=tree, context_schema=2, license="MIT",
                   sha256={name: sha(data) for name, data in files.items()})
    files["receipt.json"] = (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode()
    return archive({"agent-at-manef/" + n: data for n, data in files.items()}), receipt


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    data, receipt = build()
    with args.output.open("xb") as f:
        f.write(data)
    print(json.dumps(dict(**receipt, bundle_sha256=sha(data)), sort_keys=True))


if __name__ == "__main__":
    main()
