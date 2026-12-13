"""Release integration cases use an isolated repository, never a remote."""

import io
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".github/scripts"))
from catalog import git, selection, versions  # noqa: E402
from packages import build, verify  # noqa: E402
from prepare import prepare  # noqa: E402
import github_release  # noqa: E402
import packages  # noqa: E402
import publication_plan  # noqa: E402
import registry  # noqa: E402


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

    def test_repository_only_and_mixed_releases(self):
        original = git("rev-parse", "HEAD")
        Path("pipeline").write_text("configuration")
        self.commit("ci(actions): configure checks")
        self.assertIsNone(self.release())
        Path("pipeline").write_text("repair")
        self.commit("fix(ci): repair lint")
        self.assertEqual(self.release(), "1.0.1")
        self.assertEqual(git("diff", "--name-only", "HEAD^", "HEAD"), "CHANGELOG.md")
        self.assertIn("**ci** — repair lint", Path("CHANGELOG.md").read_text())
        self.assertEqual(selection("1.0.1"), {})
        self.assertIsNone(self.release())
        with patch.object(publication_plan, "manifest", return_value=None):
            self.assertEqual(publication_plan.plan("1.0.1")["sources"], dict.fromkeys(("alpha", "beta"), original))
        Path("pipeline").write_text("option")
        self.commit("feat(repo): add option")
        Path("alpha/tool").write_text("repair")
        self.commit("fix(alpha): repair tool")
        self.assertEqual(self.release(), "1.1.0")
        self.assertEqual(selection("1.1.0"), {"alpha": "1.0.1"})
        Path("pipeline").write_text("replacement")
        self.commit("refactor(actions): replace option\n\nBREAKING CHANGE: use new option")
        self.assertEqual(self.release(), "2.0.0")
        self.assertEqual(selection("2.0.0"), {})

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

    def test_partial_publication_recovery(self):
        original = git("rev-parse", "HEAD")
        Path("alpha/notes").write_text("not shipped in alpha 1.0.0")
        self.commit("docs(alpha): clarify usage")
        Path("beta/tool").write_text("feature")
        self.commit("feat(beta): add option")
        self.assertEqual(self.release(), "1.1.0")
        target = git("rev-parse", "HEAD")
        Path("beta/tool").write_text("later change")
        self.commit("fix(beta): subsequent fix")

        with patch.object(publication_plan, "manifest", side_effect=lambda n, v: {"beta": "existing"}.get(n)):
            plan = publication_plan.plan("1.1.0", recovery=True)
        self.assertEqual(plan["sources"], {"alpha": original, "beta": target})
        self.assertEqual(plan["reused"], {"beta": "existing"})
        with self.assertRaisesRegex(ValueError, "push revision"):
            publication_plan.plan("1.1.0")
        with patch.dict(os.environ, GITHUB_REF_TYPE="branch", GITHUB_EVENT_NAME="workflow_dispatch",
                        GITHUB_OUTPUT=os.devnull, PUBLICATION_PLAN=json.dumps(plan), GITHUB_JOB="build"):
            packages.main()
            os.environ["GITHUB_JOB"] = "test"
            packages.main()
            verify(Path("packages/alpha-1.0.0.tar.gz"), "alpha", original)
            verify(Path("packages/beta-1.1.0.tar.gz"), "beta", target)
            os.environ["PACKAGES"] = Path("packages/receipt.json").read_text()
            git("remote", "add", "origin", ".")
            with patch.object(github_release, "manifest", side_effect=["new", "existing"]), \
                    patch.object(github_release, "api", side_effect=[None, None, {"html_url": "test"}]) as api:
                github_release.main()
                self.assertEqual(api.call_args.args[2]["tag_name"], "1.1.0")
            with patch.object(github_release, "manifest", side_effect=["new", "different"]):
                with self.assertRaisesRegex(ValueError, "changed after planning"):
                    github_release.main()

    def test_missing_manifest_is_not_an_authentication_failure(self):
        with patch.dict(os.environ, GITHUB_ACTOR="test", GH_TOKEN="test"):
            for code in (404, 401, 403, 503):
                responses = [io.BytesIO(b'{"token":"test"}'), HTTPError("url", code, "test", {}, None)]
                with self.subTest(code=code), patch.object(registry, "urlopen", side_effect=responses):
                    if code == 404:
                        self.assertIsNone(registry.manifest("alpha", "1.0.0"))
                    else:
                        with self.assertRaises(HTTPError):
                            registry.manifest("alpha", "1.0.0")
