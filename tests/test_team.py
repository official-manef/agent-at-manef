"""Synthetic hierarchy, context boundaries and handoff contracts."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import re
import tempfile
import unittest

from agent_ssot import capabilities, core, team
from agent_ssot.__main__ import main

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples" / "handoff"
TEMPLATE = ROOT / "agent_ssot" / "templates" / "team"


class TeamTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.home = self.base / "team"
        team.init(self.home, True)
        self.draft = self.base / "draft.json"
        self.draft.write_bytes((EXAMPLES / "ready.json").read_bytes())

    def cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main([str(a) for a in args])
        return code, json.loads(out.getvalue() or err.getvalue())

    def change(self, relative, old, new):
        path = self.home / relative
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_preview_fresh_target_and_capabilities(self):
        dest = self.base / "preview"
        args = ("init", "--template", "team", "--target", dest)
        self.assertEqual(self.cli(*args)[1]["mode"], "preview")
        self.assertFalse(dest.exists())
        self.assertEqual(self.cli(*args, "--apply")[0], 0)
        self.assertEqual(self.cli(*args, "--apply")[0], 1)
        self.assertEqual(core.load_workspace(self.home)[1], core.load_workspace(dest)[1])
        self.assertIn("team", capabilities.describe()["workspace_templates"])
        for name in ("team", "handoff"):
            self.assertFalse(capabilities.describe()["commands"][name]["mutating"])
        with self.assertRaises(core.Refusal):
            team.init(self.base / "unused", "false")

    def test_coordinator_reports_to_owner_and_routes_through_two_leads(self):
        report = team.inspect(self.home, "pemilik")
        self.assertEqual(report["reports_to"], {
            "asisten": "pemilik", "produk": "asisten", "komersial": "asisten",
            "teknis": "produk", "program": "komersial"})
        self.assertEqual(report["projects"]["pendaftaran"], "produk")
        self.assertFalse(report["permissions_verified"])
        code, result = self.cli("team", "--workspace", self.home, "--root", "pemilik",
                                "--project", "kelas-pagi")
        self.assertEqual(code, 0)
        self.assertEqual(result["reporting_line"], ["program", "komersial", "asisten", "pemilik"])
        self.assertNotIn("produk", json.dumps(result))
        with self.assertRaises(core.Refusal):
            team.inspect(self.home, "pemilik", "unknown-project")

    def test_operational_reports_do_not_inherit_private_role_folders(self):
        root = self.home / "agents"
        self.assertEqual({p.name for p in root.iterdir() if p.is_dir()},
                         {"asisten", "produk", "komersial", "teknis", "program"})
        self.assertEqual(team.inspect(self.home, "pemilik", "alat-uji")["reporting_line"],
                         ["teknis", "produk", "asisten", "pemilik"])
        snapshot, roles = team.select_view(self.home, "pemilik", self.base / "view", ["asisten"])
        output = core.render_files(snapshot, "generic", roles)[1]
        self.assertFalse(any(p.startswith(("agents/produk/", "agents/komersial/"))
                             or p.endswith("/uji-kuota.md") for p in output))
        self.assertTrue(any(p.startswith("agents/asisten/") for p in output))

    def test_reporting_parent_can_change_without_moving_knowledge(self):
        self.change("agents/produk/agent.json", '"owner": "asisten"', '"owner": "pemilik"')
        self.assertEqual(team.inspect(self.home, "pemilik", "alat-uji")["reporting_line"],
                         ["teknis", "produk", "pemilik"])
        self.assertTrue((self.home / "agents/produk/projects/pendaftaran.md").is_file())

    def test_unresolved_parent_self_and_long_cycle_refused(self):
        path = "agents/produk/agent.json"
        for target in ("missing", "produk", "teknis"):
            with self.subTest(owner=target):
                self.change(path, '"owner": "asisten"', '"owner": ' + json.dumps(target))
                with self.assertRaises(core.Refusal):
                    team.inspect(self.home, "pemilik")
                self.change(path, '"owner": ' + json.dumps(target), '"owner": "asisten"')
        with self.assertRaises(core.Refusal):
            team.inspect(self.home, "produk")

    def test_duplicate_project_slug_and_wrong_owner_refused(self):
        src = self.home / "agents/produk/projects/pendaftaran.md"
        dst = self.home / "agents/asisten/projects/pendaftaran.md"
        dst.write_text(src.read_text(encoding="utf-8").replace("owner: produk", "owner: asisten"),
                       encoding="utf-8")
        with self.assertRaises(core.Refusal):
            team.inspect(self.home, "pemilik")
        dst.unlink()
        self.change(src, "owner: produk", "owner: asisten")
        with self.assertRaises(core.Refusal):
            team.inspect(self.home, "pemilik")

    def test_note_header_and_orientation_are_checked(self):
        path = self.home / "agents/asisten/context.md"
        original = path.read_text(encoding="utf-8")
        for old, new in (("updated: 2026-12-23", "updated: 2026-01-01"),
                         ("updated: 2026-12-23", "updated: 2026-02-30"),
                         ("ai-first: true", "ai-first: false"),
                         ("owner: asisten", "owner: asisten\nowner: asisten"),
                         ("type: context", "type: project"),
                         ("## Untuk agent berikutnya", "## Other")):
            with self.subTest(key=old):
                path.write_text(original.replace(old, new), encoding="utf-8")
                with self.assertRaises(ValueError):
                    team.inspect(self.home, "pemilik")
        path.write_text(original.replace("## Untuk agent berikutnya", "## For the next agent"),
                        encoding="utf-8")
        self.assertTrue(team.inspect(self.home, "pemilik")["ok"])

    def test_restricted_note_only_in_role_scope(self):
        self.change("agents/teknis/uji-kuota.md", "sensitivity: public", "sensitivity: restricted")
        self.assertTrue(team.inspect(self.home, "pemilik")["ok"])
        self.change("decisions/kuota-r2.md", "sensitivity: public", "sensitivity: restricted")
        with self.assertRaises(core.Refusal):
            team.inspect(self.home, "pemilik")
        with self.assertRaises(core.Refusal):
            team.handoff(self.home, "pemilik", self.draft)

    def test_context_separation_for_every_role_and_adapter(self):
        snapshot = core.snapshot(self.home)
        for adapter in core.PLATFORMS:
            for role in snapshot.agents:
                with self.subTest(adapter=adapter, role=role):
                    _, output, _ = core.render_files(snapshot, adapter, [role])
                    prefix = f"agents/{role}/context/"
                    paths = {p[len(prefix):] for p in output if p.startswith(prefix)}
                    self.assertEqual(paths, {p for p in snapshot.files if p.startswith(
                        ("decisions/", "skills/", "policies/", f"agents/{role}/"))})
                    self.assertEqual(any(p.endswith("/uji-kuota.md") for p in output), role == "teknis")
                    for path in paths:
                        if path.endswith(".md"):
                            for link in re.findall(r"\]\(([^)]+)\)", output[prefix + path].decode()):
                                target = (self.home / path).parent.joinpath(link).resolve()
                                self.assertIn(target.relative_to(self.home).as_posix(), paths)

    def test_validated_project_render_is_scoped_and_rejects_mixed_destinations(self):
        dest = self.base / "view"
        args = ("--workspace", self.home, "--target", dest, "--platform", "codex")
        for invalid in (("--project", "kelas-pagi"), ("--team-root", "pemilik"),
                        ("--team-root", "pemilik", "--project", "kelas-pagi", "--agent", "asisten")):
            self.assertEqual(self.cli("render", *args, *invalid, "--apply")[0], 1)
            self.assertFalse(dest.exists())
        args += ("--team-root", "pemilik")
        selected = ("--project", "kelas-pagi")
        self.assertEqual(self.cli("render", *args, *selected)[1]["agents"], ["program"])
        self.assertFalse(dest.exists())
        self.assertEqual(self.cli("render", *args, *selected, "--apply")[0], 0)
        self.assertEqual(set(self.cli("reconcile", *args, *selected, "--apply")[1]["actions"].values()),
                         {"unchanged"})
        self.assertEqual(self.cli("render", *args, "--agent", "produk", "--apply")[0], 1)
        self.assertEqual([p.name for p in (dest / "agents").iterdir()], ["program"])
        self.change("policies/peta.md", "sensitivity: public", "sensitivity: restricted")
        self.assertEqual(self.cli("reconcile", *args, *selected, "--apply")[0], 1)
        self.assertTrue(core.verify(dest)["ok"])

    def test_team_view_uses_checked_snapshot_and_preserves_unmanaged_files(self):
        dest = self.base / "view"
        dest.mkdir()
        personal = dest / "untouched.md"
        personal.write_text("local", encoding="utf-8")
        with self.assertRaises(core.Refusal):
            team.select_view(self.home, "pemilik", dest, ["teknis"])
        self.assertEqual(personal.read_text(encoding="utf-8"), "local")
        dest = self.base / "other"
        source, roles = team.select_view(self.home, "pemilik", dest, ["teknis"])
        self.change("policies/peta.md", "sensitivity: public", "sensitivity: restricted")
        output = core.render_files(source, "generic", roles)[1]
        self.assertIn(b"sensitivity: public", output["agents/teknis/context/policies/peta.md"])

    def test_team_survives_existing_v1_backup_and_restore(self):
        archive = self.base / "backup.zip"
        dest = self.base / "other"
        core.backup(self.home, archive, True)
        core.restore(archive, dest, True)
        self.assertEqual(team.inspect(self.home, "pemilik"), team.inspect(dest, "pemilik"))
        self.assertEqual(team.handoff(self.home, "pemilik", self.draft),
                         team.handoff(dest, "pemilik", self.draft))

    def test_public_fixtures_have_no_external_references_or_contact_details(self):
        for root in (TEMPLATE, EXAMPLES):
            for path in root.rglob("*"):
                if path.is_dir():
                    continue
                self.assertIn(path.suffix, (".json", ".md"))
                text = core.checked(path.read_bytes())
                self.assertFalse(re.search(r"(?i)https?://|@|(?:/home/|/Users/|[a-z]:\\)|\d{9,}", text))
                if path.name == "agent.json":
                    self.assertEqual(json.loads(text)["credential_names"], [])
                elif path.suffix == ".md" and path.name != "AGENT.md":
                    self.assertIn("sensitivity: public", text.splitlines())

    def test_handoff_outcomes_and_ack(self):
        base = ("handoff", "--workspace", self.home, "--root", "pemilik", "--file")
        for scenario, decision in (("ready", "safe"), ("changed", "file-changed"), ("conflict", "conflict")):
            args = (*base, EXAMPLES / (scenario + ".json"))
            code, report = self.cli(*args)
            self.assertEqual(code, 0 if decision == "safe" else 1)
            self.assertEqual(report["decision"], decision)
            self.assertFalse(report["acknowledged"])
            self.assertFalse(report["release_authorized"])
            self.assertFalse(report["evidence_verified"])
            self.assertEqual(report["owner"], "produk")
            code, receipt = self.cli(*args, "--ack", report["inspection"])
            self.assertEqual(code, 0 if decision == "safe" else 1)
            self.assertEqual(receipt.get("acknowledged", False), decision == "safe")

    def test_stale_receipt_rejected_after_context_or_draft_change(self):
        args = (self.home, "pemilik", self.draft)
        first = team.handoff(*args)["inspection"]
        self.change(self.draft, "Periksa dua", "Periksa lagi dua")
        with self.assertRaises(core.Refusal):
            team.handoff(*args, first)
        second = team.handoff(*args)["inspection"]
        self.change("decisions/kuota-r2.md", "16 kursi", "14 kursi")
        with self.assertRaises(core.Refusal):
            team.handoff(*args, second)

    def test_invalid_values_never_acknowledged(self):
        for field, value in (("to", "produk"), ("from", "ghost"), ("task", " "),
                             ("schema_version", True), ("project", "ghost"), ("unexpected", "extra"),
                             ("next_step", "x" * 201), ("observed", None)):
            with self.subTest(field=field):
                obj = json.loads((EXAMPLES / "ready.json").read_bytes())
                obj[field] = value
                self.draft.write_bytes(core.json_bytes(obj))
                with self.assertRaises(ValueError):
                    team.handoff(self.home, "pemilik", self.draft)
        for count in (True, -1, 1.25, "2", 2**53):
            obj = json.loads((EXAMPLES / "ready.json").read_bytes())
            obj["observed"]["passed"] = count
            self.draft.write_bytes(core.json_bytes(obj))
            with self.assertRaises(ValueError):
                team.handoff(self.home, "pemilik", self.draft)

    def test_different_revision_environment_and_empty_results_block(self):
        for field, value, reason in (("revision", "older", "file-changed"),
                                     ("environment", "elsewhere", "conflict"),
                                     ("passed", 0, "conflict"), ("passed", 3, "conflict"),
                                     ("failed", 1, "conflict")):
            obj = json.loads((EXAMPLES / "ready.json").read_bytes())
            obj["observed"][field] = value
            self.draft.write_bytes(core.json_bytes(obj))
            self.assertEqual(team.handoff(self.home, "pemilik", self.draft)["decision"], reason)

    def test_no_writes_no_message_echo_even_on_errors(self):
        marker = "synthetic-private-marker"
        self.change(self.draft, "Periksa dua", marker)
        args = ("handoff", "--workspace", self.home, "--root", "pemilik", "--file", self.draft)
        before = {p: p.read_bytes() for p in self.base.rglob("*") if p.is_file()}
        code, report = self.cli(*args)
        self.assertEqual(code, 0)
        self.assertNotIn(marker, json.dumps(report))
        self.assertEqual(before, {p: p.read_bytes() for p in self.base.rglob("*") if p.is_file()})
        self.change(self.draft, marker, "password=" + marker)
        code, report = self.cli(*args)
        self.assertEqual(code, 1)
        self.assertNotIn(marker, json.dumps(report))
        self.assertNotIn(str(self.home), json.dumps(report))
