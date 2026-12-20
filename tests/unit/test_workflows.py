"""Local registration checks before the catalog checks the pushed revision."""

from pathlib import Path
import re
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github/workflows"


class ConsumerWorkflows(unittest.TestCase):
    def test_release_routing(self):
        development = yaml.load((WORKFLOWS / "development.yaml").read_text(), Loader=yaml.BaseLoader)
        self.assertEqual(development["on"], {"push": {"branches": ["**"], "tags": ["**"]}})
        self.assertNotIn("recovery-tag", development["jobs"]["check"]["steps"][0]["with"])
        for job in ("publish", "release"):
            gate = development["jobs"][job]["if"]
            self.assertIn("github.ref_type == 'tag'", gate)
            self.assertIn("needs.check.outputs.tag == github.ref_name", gate)
            self.assertNotIn("workflow_dispatch", gate)
        # A single matching artifact is extracted directly into the requested
        # directory. The release composite needs the same names as publication.
        publication = development["jobs"]["publish"]["strategy"]["matrix"]
        release_inputs = development["jobs"]["release"]["steps"][0]["with"]
        self.assertEqual(publication, "${{ fromJSON(needs.check.outputs.matrix) }}")
        self.assertEqual(release_inputs["matrix"], "${{ needs.check.outputs.matrix }}")
        # The release consumes shared test and component artifacts from the same contract.
        jobs = development["jobs"]
        pins = {job["steps"][0]["uses"].split("@")[1] for job in jobs.values()
                if re.search(r"/skills/(check|qualify|release)@", job["steps"][0]["uses"])}
        self.assertEqual(len(pins), 1)
        self.assertEqual({name for name, job in jobs.items()
                          if job.get("permissions", {}).get("id-token") == "write"}, {"publish", "release"})
        release = yaml.load((WORKFLOWS / "release.yaml").read_text(), Loader=yaml.BaseLoader)
        self.assertEqual(release["on"], {"workflow_dispatch": ""})

    def test_explicit_jobs_and_catalog_pins(self):
        names = {path.parent.name for path in ROOT.glob("*/SKILL.md")}
        expected = {
            "development": names | {"check", "lint", "publish", "release"},
            "release": {"release-prepare"},
            "maintenance": {"maintenance"},
        }
        self.assertEqual({p.name for p in WORKFLOWS.glob("*.y*ml")}, {f"{n}.yaml" for n in expected})
        for workflow, ids in expected.items():
            spec = yaml.safe_load((WORKFLOWS / f"{workflow}.yaml").read_text())
            self.assertEqual(spec["name"], workflow)
            self.assertEqual(spec["run-name"], "(${{ github.ref_type }}/${{ github.ref_name }}): ${{ github.workflow }}")
            self.assertEqual(set(spec["jobs"]), ids)
            for name, job in spec["jobs"].items():
                with self.subTest(workflow=workflow, job=name):
                    step, = job["steps"]
                    self.assertNotIn("run", step)
                    if name == "release-prepare":
                        self.assertIn("/composites/skills/release-prepare@", step["uses"])
                    self.assertRegex(step["uses"], r"^tdesaules/github-actions/composites/[a-z0-9/-]+@[0-9a-f]{40}$")
                    if name in names:
                        self.assertNotIn("strategy", job)
                        self.assertIn("/composites/skills/qualify@", step["uses"])
                        self.assertEqual(step["with"]["name"], name)
                        for gate in ("publish", "release"):
                            downstream = spec["jobs"][gate]
                            self.assertIn(name, downstream["needs"])
                            states = re.findall(rf"needs\['{re.escape(name)}'\]\.result == '(\w+)'", downstream["if"])
                            self.assertCountEqual(states, ["success", "skipped"])
