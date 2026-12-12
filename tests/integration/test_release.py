"""Release integration cases use an isolated repository, never a remote."""

import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".github/scripts"))
from catalog import git, selection, versions  # noqa: E402
from packages import build, verify  # noqa: E402
from prepare import prepare  # noqa: E402


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)
        env = patch.dict(os.environ, GITHUB_REPOSITORY="example/skills", GIT_CONFIG_GLOBAL=os.devnull)
        env.start()
        self.addCleanup(env.stop)
        git("init", "-q", "-b", "main")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.org")
        shutil.copy(ROOT / "cliff.toml", ".")
        Path("CHANGELOG.md").write_text("# Changelog\n\n## Unreleased\n")
        for name in ("alpha", "beta"):
            Path(name).mkdir()
            shutil.copy(ROOT / "skill/references/collection-cliff.toml", f"{name}/cliff.toml")
            shutil.copy("CHANGELOG.md", name)
            Path(name, "SKILL.md").write_text(f'---\nname: {name}\nmetadata:\n  version: "0.1.0"\n---\n')
        self.commit("feat: introduce two skills")
        self.assertEqual(self.release(), "1.0.0")
        self.assertEqual(git("log", "-1", "--format=%s"), "chore(release): version 1.0.0")

    def test_detached_checkout_requires_annotated_tag(self):
        git("checkout", "--detach", "-q", git("rev-parse", "HEAD"))
        self.assertEqual(selection("1.0.0"), {"alpha": "1.0.0", "beta": "1.0.0"})
        git("tag", "1.0.1")
        with self.assertRaisesRegex(ValueError, "annotated"):
            selection("1.0.1")

    def commit(self, message):
        git("add", ".")
        git("commit", "-m", message)

    def release(self):
        tag = prepare()
        git("update-ref", "refs/remotes/origin/main", "HEAD")
        return tag

    def test_independent_bumps_and_global_maximum(self):
        Path("alpha/file with spaces").write_text("fix")
        self.commit("fix(alpha): repair input")
        self.assertEqual(self.release(), "1.0.1")
        notes = Path("alpha/CHANGELOG.md").read_text()
        self.assertIn("repair input\n\n## 1.0.0", notes)
        self.assertFalse(notes.endswith("\n\n"))
        self.assertEqual(selection("1.0.1"), {"alpha": "1.0.1"})
        Path("alpha/notes").write_text("more")
        self.commit("docs(alpha): explain usage")
        self.assertIsNone(self.release())
        Path("alpha/script").write_text("fast")
        self.commit("perf(alpha): run faster")
        Path("beta/script").write_text("new")
        self.commit("feat(beta): introduce option")
        self.assertEqual(self.release(), "1.1.0")
        self.assertEqual(versions("HEAD"), {"alpha": "1.0.2", "beta": "1.1.0"})
        Path("beta/script").write_text("incompatible")
        self.commit("refactor(beta): remove option\n\nBREAKING CHANGE: migrate to flags")
        self.assertEqual(self.release(), "2.0.0")
        self.assertIn("migrate to flags", Path("beta/CHANGELOG.md").read_text())

    def test_archive_and_deletion_only(self):
        path = Path("archive.tar.gz")
        build(path, "alpha")
        verify(path, "alpha")
        data = path.read_bytes()
        build(path, "alpha")
        self.assertEqual(path.read_bytes(), data)
        build(path, "beta")
        with self.assertRaises(ValueError):
            verify(path, "alpha")
        path.unlink()
        shutil.rmtree("alpha")
        self.commit("chore: retire alpha")
        self.assertEqual(self.release(), "2.0.0")
        self.assertEqual(selection("2.0.0"), {})
        with self.assertRaises(ValueError):
            selection("1.0.0")
