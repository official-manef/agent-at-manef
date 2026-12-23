"""Scoped regression suite. Every workspace and marker is fictional."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

from agent_ssot import context as ctx, core

ROOT = Path(__file__).resolve().parents[1]
A, B = "frontend-booking", "frontend-catalog"


class InstanceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.w = shutil.copytree(ROOT / "examples/scoped", self.root / "work")
        self.manifest = self.w / "instances.json"
        self.design = self.w / "instances" / A / "design.md"
        self.original = core.digest(self.design.read_bytes())
        self.candidate = self.root / "reviewed.md"
        self.candidate.write_bytes("Reviewed — ✅\r\n".encode())

    def resolve(self, who=A, **opts):
        return ctx.request("resolve", self.w, instance=who, **opts)

    def save(self, **opts):
        args = dict(path="design.md", instance=A, expected_sha256=self.original, from_file=self.candidate)
        return ctx.request("save", self.w, **{**args, **opts})

    def cli(self, *args):
        return subprocess.run([sys.executable, "-m", "agent_at_manef", "context", *args,
                               "--workspace", self.w], cwd=ROOT, capture_output=True, timeout=20)

    def tree(self):
        return {p.relative_to(self.w): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in self.w.rglob("*") if p.is_file()}

    def update(self, edit):
        obj = core.obj(self.manifest.read_bytes())
        edit(obj)
        self.manifest.write_bytes(core.json_bytes(obj))

    def test_core_once_refresh_both(self):
        before = [self.resolve(who) for who in (A, B)]
        charter = self.w / "cores/frontend/charter.md"
        raw = charter.read_bytes()
        self.candidate.write_bytes(raw.replace(b"REV1", b"REV2"))
        files = self.tree()
        ctx.request("save-core", self.w, core_owner="frontend", path="charter.md",
                    expected_sha256=core.digest(raw), from_file=self.candidate, apply=True)
        after = [self.resolve(who) for who in (A, B)]
        for old, new in zip(before, after):
            for key in ("core_revision", "effective_revision"):
                self.assertNotEqual(old[key], new[key])
            self.assertEqual(old["overlay_revision"], new["overlay_revision"])
            self.assertIn("REV2", new["resources"][0]["content"])
        for path, pair in self.tree().items():
            if path.parts[0] == "instances":
                self.assertEqual(pair, files[path])

    def test_no_sibling_opens_even_with_bad_unrelated_content(self):
        other = self.w / "instances" / B / "design.md"
        other.write_bytes(b"\xff")
        read = ctx._read
        with patch.object(ctx, "_read", wraps=read) as opened:
            res = self.resolve()
        self.assertFalse(any(B in call.args[0].parts for call in opened.call_args_list))
        self.assertNotIn("catalog", str(res).lower())
        self.assertEqual(len(res["resources"]), 8)
        self.assertEqual(len({r["id"] for r in res["resources"]}), 8)
        self.assertEqual(ctx.request("resolve", self.w, role="frontend", project="booking"), res)
        with self.assertRaises(core.Refusal):
            self.resolve(B)

    def test_preview_cas_exact_get_and_noop(self):
        before, other, tree = self.resolve(), self.resolve(B), self.tree()
        with patch.object(ctx.os, "replace", side_effect=AssertionError), \
                patch.object(ctx.tempfile, "mkstemp", side_effect=AssertionError):
            self.assertFalse(self.save()["written"])
        self.assertEqual(tree, self.tree())
        self.assertTrue(self.save(apply=True)["written"])
        get = ctx.request("get", self.w, instance=A, path="design.md")
        self.assertEqual(len(get["resources"]), 1)
        rec = get["resources"][0]
        self.assertEqual(rec["content"].encode(), self.candidate.read_bytes())
        self.assertEqual(rec["sha256"], core.digest(self.design.read_bytes()))
        self.assertEqual(rec["source"], "local")
        self.assertEqual(self.resolve(B), other)
        self.assertNotEqual(before["effective_revision"], get["effective_revision"])
        with self.assertRaisesRegex(ctx.Problem, "conflict"):
            self.save(apply=True)
        new_tree = self.tree()
        self.assertFalse(self.save(expected_sha256=rec["sha256"], apply=True)["written"])
        self.assertEqual(new_tree, self.tree())

    def test_drift_same_size_and_mtime(self):
        proof = self.resolve()["effective_revision"]
        stat = self.design.stat()
        data = self.design.read_bytes()
        self.design.write_bytes(data.replace(b"DESIGN", b"UPDATE"))
        os.utime(self.design, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        self.assertEqual(stat.st_size, self.design.stat().st_size)
        fresh = self.resolve(known_revision=proof)
        self.assertFalse(fresh["not_modified"])
        self.assertIn("UPDATE", str(fresh))
        with self.assertRaises(ctx.Problem):
            self.save(apply=True)
        same = self.resolve(known_revision=fresh["effective_revision"])
        self.assertTrue(same["not_modified"])
        self.assertEqual(same["resources"], [])

    def test_declared_absent_slot_and_missing_required(self):
        with self.assertRaisesRegex(ctx.Problem, "conflict"):
            self.save(expected_sha256="ABSENT", apply=True)
        self.design.unlink()
        with self.assertRaisesRegex(ctx.Problem, "incomplete"):
            self.resolve()
        with self.assertRaises(ctx.Problem):
            self.save(path="new.md", expected_sha256="ABSENT", apply=True)
        self.save(expected_sha256="ABSENT", apply=True)
        self.assertEqual(self.design.read_bytes(), self.candidate.read_bytes())
        self.assertIn("Reviewed", str(self.resolve()))

    def test_mixed_generation_and_stale_material_decision(self):
        rev = self.resolve()["effective_revision"]
        charter = self.w / "cores/frontend/charter.md"
        original = ctx._snapshot
        def drift(*args):
            result = original(*args)
            charter.write_bytes(charter.read_bytes() + b"changed\n")
            return result
        with patch.object(ctx, "_snapshot", drift):
            with self.assertRaisesRegex(ctx.Problem, "incomplete"):
                self.resolve()
            with self.assertRaisesRegex(ctx.Problem, "conflict"):
                self.save(apply=True)
        self.assertEqual(self.original, core.digest(self.design.read_bytes()))
        with self.assertRaisesRegex(ctx.Problem, "conflict"):
            self.save(expected_revision=rev, apply=True)

    def test_cooperative_race(self):
        barrier = threading.Barrier(2)
        def attempt(_):
            barrier.wait(timeout=5)
            try:
                return self.save(apply=True)["written"]
            except core.Refusal:
                return False
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sum(pool.map(attempt, [1, 2])), 1)
        self.assertFalse((self.w / core.LOCK).exists())

    def test_rename_keeps_note_and_folder_identity(self):
        before, other = self.resolve(), self.resolve(B)
        self.design.rename(self.design.with_name("layout.md"))
        self.design.parent.rename(self.design.parent.with_name("new-name"))
        def move(m):
            m["instances"][0]["folder"] = "new-name"
            m["instances"][0]["resources"][1]["path"] = "layout.md"
        self.update(move)
        after = self.resolve()
        self.assertEqual(other, self.resolve(B))
        def design(receipt):
            return next(r for r in receipt["resources"] if r["id"] == A + "/design")
        self.assertEqual(design(before)["sha256"], design(after)["sha256"])
        self.assertNotEqual(design(before)["locator"], design(after)["locator"])
        self.assertNotEqual(before["effective_revision"], after["effective_revision"])
        with self.assertRaises(ctx.Problem):
            self.save(apply=True)

    def test_backend_and_mirror_fail_closed(self):
        with self.assertRaisesRegex(ctx.Problem, "unsupported_backend"):
            self.save(backend="drive", apply=True)
        origin = {"provider": "drive", "file_id": "demo", "revision": "v7"}
        self.update(lambda m: m["instances"][0]["resources"][1].update(origin=origin))
        record = ctx.request("get", self.w, instance=A, path="design.md")["resources"][0]
        self.assertEqual(record["origin"], origin)
        self.assertNotEqual(record["sha256"], origin["revision"])
        with self.assertRaisesRegex(ctx.Problem, "unsupported_backend"):
            self.save(apply=True)

    def test_manifest_collisions_and_scope(self):
        original = self.manifest.read_bytes()
        for field, value in (("id", B), ("id", A.upper()), ("folder", B), ("project_id", "catalog"),
                             ("core_agent_id", "ghost"), ("authority", "owner"), ("id", "Ｆrontend")):
            with self.subTest(field=field), self.assertRaises(core.Refusal):
                self.manifest.write_bytes(original)
                self.update(lambda m: m["instances"][0].update({field: value}))
                self.resolve()
        self.manifest.write_bytes(b'{"schema_version":2,' + original[1:])
        with self.assertRaises(core.Refusal):
            self.resolve()
        self.manifest.write_bytes(original)
        for args in (dict(project="catalog"), dict(role="ghost"), dict(instance="unknown"),
                     dict(core_owner="frontend"), dict(path="charter.md"), dict(layer="core"),
                     dict(from_file=self.w / "instances" / B / "design.md")):
            with self.subTest(args=args), self.assertRaises(core.Refusal):
                self.save(**args, apply=True)
        for field, value in (("id", "context"), ("path", "context.md"), ("path", "Context.md")):
            with self.assertRaises(core.Refusal):
                self.manifest.write_bytes(original)
                self.update(lambda m: m["instances"][0]["resources"][1].update({field: value}))
                self.resolve()

    def test_unsafe_names_bytes_and_links(self):
        for path in ("/tmp/m.md", "../a.md", "C:/a.md", "a\\b.md", "x:ads.md", "aux.md",
                     "docs/COM1.md", "nul.md", "x. /a.md", "a//b.md", "private/a.md", "logs/a.md",
                     ".ssh/a.md", "runtime/a.md", "tokens.md", "Ｄesign.md"):
            with self.subTest(path=path), self.assertRaises(core.Refusal):
                self.save(path=path, apply=True)
        for raw in (b"\xff", b"x\x00", b"x" * (core.MAX_FILE + 1), b"Bearer " + b"x"*28,
                    b'{"password":"' + b"f"*16 + b'"}', b"sk-" + b"q"*35):
            self.candidate.write_bytes(raw)
            with self.assertRaises(core.Refusal):
                self.save(apply=True)
        self.assertEqual(self.original, core.digest(self.design.read_bytes()))
        self.candidate.unlink()
        os.link(self.design, self.candidate)
        with self.assertRaises(core.Refusal):
            self.resolve()
        self.candidate.unlink()
        if hasattr(os, "mkfifo"):
            self.design.unlink()
            os.mkfifo(self.design)
            with self.assertRaises(core.Refusal):
                self.resolve()
            self.design.unlink()
            self.design.symlink_to(self.manifest)
            with self.assertRaises(core.Refusal):
                self.resolve()

    def test_render_fresh_only_and_bound(self):
        dest = self.root / "out"
        ctx.request("render", self.w, instance=A, target=dest)
        self.assertFalse(dest.exists())
        ctx.request("render", self.w, instance=A, target=dest, apply=True)
        receipt = core.obj((dest / ".context-scope.json").read_bytes())
        self.assertEqual(receipt["instance_id"], A)
        self.assertEqual(receipt["effective_revision"], self.resolve()["effective_revision"])
        self.assertNotIn("content", receipt["resources"][0])
        for who in (A, B):
            with self.assertRaises(core.Refusal):
                ctx.request("reconcile", self.w, instance=who, target=dest, apply=True)
        with self.assertRaises(core.Refusal):
            ctx.request("render", self.w, instance=A, target=self.w / "out", apply=True)
        legacy = self.root / "legacy"
        core.init(legacy, True)
        with self.assertRaises(core.Refusal):
            core.reconcile(legacy, dest, "generic", apply=True)

    def test_protected_files_and_generated_parents(self):
        (self.root / "runtime").mkdir()
        candidate = self.root / "runtime" / "sample.md"
        candidate.write_text("never import")
        with self.assertRaises(core.Refusal):
            self.save(from_file=candidate, apply=True)
        for marker in (".obsidian", ".context-scope.json", core.STATE):
            path = self.root / marker
            path.touch()
            with self.assertRaises(core.Refusal):
                ctx.request("render", self.w, instance=A, target=self.root / "nested", apply=True)
            path.unlink()
        self.assertFalse((self.root / "nested").exists())

    def test_core_revision_guard_and_blank_rejection(self):
        receipt = self.resolve()
        args = dict(core_owner="frontend", path="charter.md", from_file=self.candidate,
                    expected_sha256=receipt["resources"][0]["sha256"], apply=True)
        with self.assertRaisesRegex(ctx.Problem, "conflict"):
            ctx.request("save-core", self.w, expected_revision="0" * 64, **args)
        ctx.request("save-core", self.w, expected_revision=receipt["core_revision"], **args)
        self.candidate.write_bytes(b" ")
        with self.assertRaises(core.Refusal):
            self.save(apply=True)

    def test_process_determinism_status_and_redaction(self):
        args = ("resolve", "--instance", A)
        run = self.cli(*args)
        self.assertEqual(run.returncode, 0)
        self.assertEqual(run.stdout, self.cli(*args).stdout)
        self.assertEqual(json.loads(run.stdout), self.resolve())
        self.assertNotIn("content", str(ctx.request("list", self.w, instance=A)["resources"][0]))
        for rest, status in [(("--instance", "canary"), 2), (("--project", "canary"), 1),
                             (("--backend", "drive"), 5)]:
            result = self.cli(*args, *rest)
            self.assertEqual(result.returncode, status)
            self.assertNotIn(b"canary", result.stderr)
            self.assertFalse(result.stdout)
        self.design.unlink()
        self.assertEqual(self.cli(*args).returncode, 4)
