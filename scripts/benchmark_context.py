"""Local synthetic comparison. Cold means fresh interpreter, not a flushed disk cache."""
import argparse
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agent_ssot import context, core


def fixture(root, count):
    def make(folder, n, anchor):
        rows = []
        folder.mkdir(parents=True)
        for i in range(n):
            name = f"note-{i}.md"
            (folder / name).write_bytes((f"{folder.name}-{i}\n".encode() + b"sample text\n" * 350)[:4096])
            rows.append({"id": f"item-{i}" if i else anchor, "path": name})
        return rows
    shared = make(root / "cores/frontend", 4, "charter")
    instances = []
    for i in range(count):
        key = f"demo-{i}"
        instances.append(dict(id=key, core_agent_id="frontend", project_id=f"project-{i}",
                              resources=make(root / "instances" / key, 12, "context")))
    (root / "workspace.json").write_bytes(core.json_bytes(dict(schema_version=1, kind="agent-ssot-workspace")))
    (root / "instances.json").write_bytes(json.dumps(dict(schema_version=2, workspace_id="sample",
        cores=[dict(id="frontend", resources=shared)], instances=instances), separators=(",", ":")).encode())


def sample(root, mode, instrument=False):
    stats = dict(bytes_read=0, bytes_hashed=0, unrelated_opens=0, opens=0)
    old_read, old_hash = context._read, core.digest

    def counted_read(path, *args):
        data = old_read(path, *args)
        stats["opens"] += 1
        stats["bytes_read"] += len(data)
        parts = path.relative_to(root).parts
        if parts[0] == "instances" and parts[1] != "demo-0":
            stats["unrelated_opens"] += 1
        return data

    def counted_hash(data):
        stats["bytes_hashed"] += len(data)
        return old_hash(data)

    if instrument:
        context._read, core.digest = counted_read, counted_hash
    try:
        if mode == "scoped":
            result = context.request("resolve", root, instance="demo-0")
            records = result["resources"]
            stats["duplicates"] = len(records) - len({r["id"] for r in records})
            stats["emitted_bytes"] = len(core.json_bytes(result))
            stats["revision"] = result["effective_revision"]
        else:
            # Naive one-pass full in-memory copy and hash. No disk writes in either mode.
            files = {p.relative_to(root).as_posix(): context._read(p)
                     for p in sorted(root.rglob("*")) if p.is_file()}
            stats["revision"] = core.digest(core.json_bytes({k: core.digest(v) for k, v in files.items()}))
            stats["emitted_bytes"] = sum(map(len, files.values()))
    finally:
        context._read, core.digest = old_read, old_hash
    if instrument and mode == "scoped":
        delta = context.request("resolve", root, instance="demo-0", known_revision=stats["revision"])
        stats["unchanged_bytes"] = len(core.json_bytes(delta))
        assert delta["not_modified"] and not stats["duplicates"] and not stats["unrelated_opens"]
    return stats


def peak_kib():
    try:
        import resource
    except ImportError:
        return None
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(peak // 1024 if sys.platform == "darwin" else peak)


def timings(values):
    return {"p50_ms": round(statistics.median(values), 3),
            "p95_ms": round(sorted(values)[(95 * len(values) - 1) // 100], 3)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=20)
    parser.add_argument("--child", nargs=2)
    args = parser.parse_args()
    if args.child:
        root, mode = args.child
        result = sample(Path(root), mode)
        print(json.dumps([result["revision"], peak_kib()]))
        return
    for count in (1, 10, 100):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            fixture(root, count)
            for mode in ("scoped", "full"):
                stats = sample(root, mode, True)
                cold, warm, rss = [], [], []
                for _ in range(args.repeats):
                    start = time.perf_counter()
                    revision, peak = json.loads(subprocess.check_output(
                        [sys.executable, "-I", __file__, "--child", root, mode]))
                    cold.append(1000 * (time.perf_counter() - start))
                    if peak is not None:
                        rss.append(peak)
                    start = time.perf_counter()
                    repeat = sample(root, mode)
                    warm.append(1000 * (time.perf_counter() - start))
                    assert stats["revision"] == revision == repeat["revision"]
                print(json.dumps(dict(instances=count, mode=mode, repeats=args.repeats, **stats,
                                      cold=timings(cold), warm=timings(warm), max_rss_kib=max(rss, default=None)),
                                 sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
