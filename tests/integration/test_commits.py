"""Verify push ranges and component boundaries using a disposable history."""

import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".github/scripts"))
from check_commits import check_commit, git, revisions  # noqa: E402


class CommitPolicyTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)
        env = patch.dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull)
        env.start()
        self.addCleanup(env.stop)
        git("init", "-q", "-b", "main")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.org")
        for name in ("alpha", "beta"):
            Path(name).mkdir()
            Path(name, "SKILL.md").touch()
        self.base = self.commit("feat(skills): introduce a coupled pair")
        git("update-ref", "refs/remotes/origin/main", self.base)

    def commit(self, title):
        git("add", ".")
        git("commit", "-qm", title, "-m", "Exercise component ownership in a temporary history.")
        return git("rev-parse", "HEAD")

    def test_entire_push_and_new_branch(self):
        self.assertIsNone(check_commit(self.base))
        Path("alpha/a b").touch()
        bad = self.commit("fix(beta): wrong scope")
        Path("README.md").touch()
        good = self.commit("docs(readme): document installation")
        for before in (self.base, "0" * len(self.base)):
            self.assertEqual(revisions(before, None), [good, bad])
        self.assertIn("(alpha)", check_commit(bad))
        self.assertIsNone(check_commit(good))

    def test_rename_and_deletion(self):
        Path("alpha").rename("gamma")
        self.assertIn("(skills)", check_commit(self.commit("refactor(gamma): rename alpha")))
        Path("beta/SKILL.md").unlink()
        self.assertIsNone(check_commit(self.commit("chore(beta)!: retire beta")))

    def test_messages_and_release(self):
        for title in ("fix: missing scope", "fix(unknown): wrong component",
                      "fix(ci): invalid footer\n\nBREAKING CHANGE:"):
            Path("config").write_text(title)
            self.assertIsNotNone(check_commit(self.commit(title)))
        Path("config").write_text("1")
        sha = self.commit("chore(release): version 1.1.0")
        self.assertIsNotNone(check_commit(sha, "1.1.0"))
        self.assertIsNotNone(check_commit(sha, "1.1.1"))
        self.assertIsNotNone(check_commit(sha))
        git("tag", "-a", "1.1.0", "-m", "1.1.0")
        self.assertIsNone(check_commit(sha, "1.1.0"))
        self.assertIsNone(check_commit(sha))

    def test_require_body_before_trailers(self):
        for suffix in ("", "\n\nRefs: #1", "\n\nBREAKING CHANGE: remove support"):
            git("commit", "--allow-empty", "-qm", "fix(ci): repair check" + suffix)
            self.assertIn("body", check_commit(git("rev-parse", "HEAD")))
