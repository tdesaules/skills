"""Exercise the collection's git-cliff policies against an isolated Git history."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]


class ReleasePolicy(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.org")
        shutil.copy(ROOT / "cliff.toml", self.repo)
        for name in ("alpha", "beta"):
            (self.repo / name).mkdir()
            shutil.copy(ROOT / "skill/references/collection-cliff.toml", self.repo / name / "cliff.toml")
            (self.repo / name / "SKILL.md").touch()
        self.commit("feat(skills): introduce a coupled pair")
        self.git("tag", "-a", "1.0.0", "-m", "Initial release")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, check=True,
                       env={**os.environ, "GIT_CONFIG_GLOBAL": os.devnull})

    def commit(self, message):
        self.git("add", ".")
        self.git("commit", "-qm", message)

    def cliff(self, name=None, *options):
        args = ["git-cliff", "--config", f"{name}/cliff.toml" if name else "cliff.toml"]
        if name:
            args.extend(["--include-path", f"{name}/**"])
        return subprocess.check_output([*args, "1.0.0..HEAD", *options], cwd=self.repo, text=True)

    def entries(self, name=None):
        return [(c["scope"], c["group"], c["breaking"])
                for release in json.loads(self.cliff(name, "--context")) for c in release["commits"]]

    def test_independent_paths_and_groups(self):
        (self.repo / "alpha/file with spaces").touch()
        self.commit("fix(alpha): repair input")
        (self.repo / "alpha/script").touch()
        self.commit("perf(alpha): run faster")
        (self.repo / "beta/tool").touch()
        self.commit("feat(beta): add option")
        self.assertCountEqual(self.entries("alpha"), [("alpha", "Fixed", False), ("alpha", "Changed", False)])
        self.assertEqual(self.entries("beta"), [("beta", "Added", False)])

    def test_repository_only_repair(self):
        (self.repo / "pipeline").write_text("configuration")
        self.commit("ci(actions): configure checks")
        (self.repo / "alpha/notes").touch()
        self.commit("docs(alpha): clarify usage")
        self.assertEqual(self.entries(), [])
        (self.repo / "pipeline").write_text("repair")
        self.commit("fix(ci): repair lint")
        self.assertEqual(self.entries(), [("ci", "Fixed", False)])
        self.assertEqual(self.entries("alpha"), [])

    def test_breaking_footer_and_subject(self):
        (self.repo / "beta/tool").touch()
        self.commit("refactor(beta): remove option\n\nBREAKING CHANGE: migrate to flags")
        self.assertEqual(self.entries("beta"), [("beta", "Changed", True)])
        self.assertIn("migrate to flags", self.cliff("beta"))
        (self.repo / "pipeline").touch()
        self.commit("ci(actions)!: replace configuration")
        self.assertIn(("actions", "Changed", True), self.entries())

    def test_catalog_notes_for_component_deltas(self):
        notes = self.cliff(None, "--with-commit", "remove: **alpha** (previously 1.0.0)",
                           "--with-commit", "feat: **beta** 1.0.0 → 1.1.0")
        self.assertIn("### Removed\n\n- **alpha** (previously 1.0.0)", notes)
        self.assertIn("### Added\n\n- **beta** 1.0.0 → 1.1.0", notes)
