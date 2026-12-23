"""A legacy operation must never drop or expose project data."""
from pathlib import Path
import tempfile
import unittest

from agent_ssot import core, team


class GuardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.w = self.root / 'team'
        team.init(self.w, True)

    def test_extension_never_dropped(self):
        for name in ('instances.json', 'cores', 'instances'):
            path = self.w / name
            path.touch()
            with self.assertRaises(core.Refusal):
                core.backup(self.w, self.root / 'bundle.zip', True)
            with self.assertRaises(core.Refusal):
                core.render_files(self.w, 'generic')
            path.unlink()

    def test_exact_project_and_no_target_recycling(self):
        target = self.root / 'view'
        card = self.w / 'agents/program/projects/kelas-pagi.md'
        card.with_name('other.md').write_bytes(card.read_bytes() + b'OTHER-ONLY')
        def render(project):
            source, roles = team.select_view(self.w, 'pemilik', target, project=project)
            return core.reconcile(source, target, 'generic', roles, True)
        render('kelas-pagi')
        paths = list((target / 'agents/program/context').rglob('*.md'))
        self.assertEqual(sorted(p.name for p in paths), ['AGENT.md', 'kelas-pagi.md'])
        with self.assertRaises(core.Refusal):
            render('other')
        with self.assertRaises(core.Refusal):
            core.reconcile(self.w, target, 'generic', ['program'], True)
        (target / '.ssot-history').mkdir()
        with self.assertRaises(core.Refusal):
            render('kelas-pagi')
