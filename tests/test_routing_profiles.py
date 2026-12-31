"""Codex routes, model families, and routing reference stay consistent."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/high-agency"
SKILL = PLUGIN / "skills/high-agency-coding/SKILL.md"
ROUTING = PLUGIN / "skills/high-agency-coding/references/model-routing.md"

sys.path.insert(0, str(PLUGIN / "scripts"))
import model_catalog  # noqa: E402


class CodexRoutingReferenceTests(unittest.TestCase):
    def setUp(self):
        self.text = ROUTING.read_text(encoding="utf-8")

    def test_routes_match_the_catalog_helper(self):
        self.assertIn("`DIRECT`", self.text)
        for route, (families, _effort) in model_catalog.ROLES.items():
            row = next(line for line in self.text.splitlines() if line.startswith(f"| `{route}`"))
            self.assertIn(families[0].capitalize(), row, route)
        self.assertIn("references/model-routing.md", SKILL.read_text(encoding="utf-8"))

    def test_current_generation_is_named_without_pinning_ids(self):
        for release in ("GPT-6 Luna", "GPT-6.1 Terra", "GPT-6.2 Sol", "GPT-6.3 Astra"):
            self.assertIn(release, self.text)
            # Every release named here is one the catalog helper can resolve.
            identifier = release.lower().replace(" ", "-")
            self.assertIsNotNone(model_catalog.MODEL.match(identifier), identifier)
        self.assertIn("snapshot, not a catalog", self.text)
        for path in (SKILL, ROUTING):
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"gpt-\d+(?:\.\d+)*-(?:astra|sol|terra|luna)")

    def test_models_and_efforts_come_from_the_running_catalog(self):
        self.assertIn("model/list", self.text)
        self.assertIn("model_catalog.py", self.text)
        self.assertIn("supportedReasoningEfforts", self.text)
        for effort in ("low", "medium", "high", "xhigh", "max", "ultra", "persistent"):
            self.assertRegex(self.text, rf"\b{re.escape(effort)}\b")
        self.assertIn("no fabricated IDs", self.text)
        self.assertIn("no user or admin pin rewritten", self.text)

    def test_unit_tiers_map_to_luna_sol_astra(self):
        section = self.text[self.text.index("## Unit tiers"):self.text.index("## A good handoff")]
        for needle in ("Luna / low", "Sol / medium", "Astra / high", "Astra / xhigh"):
            self.assertIn(needle, section)

    def test_writing_child_gets_the_unit_contract(self):
        self.assertIn("high-agency-unit/SKILL.md", self.text)
        self.assertIn("Unit / Files / Check / Cut / Open", self.text)
        self.assertIn("Do not switch branches, commit, push, or run gh", self.text)

    def test_fallbacks_end_on_the_current_main_model(self):
        section = self.text[self.text.index("## When a model is unavailable"):self.text.index("## Evidence")]
        chains = [line for line in section.splitlines() if line.startswith("- ")]
        self.assertEqual(len(chains), 4)
        for chain in chains:
            self.assertTrue(chain.endswith("current main model"), chain)
        self.assertIn("Fall back once", section)

    def test_routing_is_not_claimed_without_evidence(self):
        self.assertIn("counts as executed only when the child was actually spawned", self.text)
        self.assertIn("UNVERIFIED", self.text)
        self.assertIn("Never claim a model, role, check, or guard ran", SKILL.read_text(encoding="utf-8"))

    def test_delegation_stays_native_and_shallow(self):
        self.assertIn("Never launch a nested `codex exec`", self.text)
        self.assertIn("Two concurrent children is the normal ceiling", self.text)
        self.assertIn("Children do not delegate further", self.text)


class ManifestTests(unittest.TestCase):
    def test_both_manifests_agree(self):
        codex = json.loads((PLUGIN / ".codex-plugin/plugin.json").read_text())
        generic = json.loads((PLUGIN / "plugin.json").read_text())
        self.assertEqual(codex["version"], generic["version"])
        self.assertEqual(codex["description"], generic["description"])


if __name__ == "__main__":
    unittest.main()
