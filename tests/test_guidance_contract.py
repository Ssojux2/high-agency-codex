"""The shared guidance states goals and keeps the few formats the hooks read.

These tests pin two things only: the machine contract between the skills and the
hooks, and the fact that the skills stay goal statements rather than procedures.
They deliberately do not pin wording.
"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/high-agency"
SKILLS = PLUGIN / "skills"
DIRECTION = SKILLS / "high-agency-coding/SKILL.md"
UNIT = SKILLS / "high-agency-unit/SKILL.md"
AUTONOMY = SKILLS / "bounded-autonomy/SKILL.md"
ROUTING = SKILLS / "high-agency-coding/references/model-routing.md"
FLOW = SKILLS / "high-agency-coding/references/branch-and-pr.md"
GUIDANCE = (DIRECTION, UNIT, AUTONOMY)
REPORT_FIELDS = ("Unit:", "Files:", "Check:", "Cut:", "Open:")
MAX_LINES = {DIRECTION: 110, UNIT: 80, AUTONOMY: 50}

sys.path.insert(0, str(PLUGIN / "hooks"))
from impact_scope import parse_impact  # noqa: E402
from stop_loop import HARD_CAP, MARKER_RE  # noqa: E402


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def frontmatter(path: Path) -> dict[str, str]:
    match = re.match(r"---\n(.*?)\n---\n", read(path), re.S)
    if not match:
        raise AssertionError(f"missing frontmatter: {path}")
    return dict(
        (key.strip(), value.strip())
        for key, value in (line.split(":", 1) for line in match.group(1).splitlines() if ":" in line)
    )


class HookContractTests(unittest.TestCase):
    def test_preflight_example_is_what_the_impact_hook_parses(self):
        text = read(DIRECTION)
        block = re.search(r"```text\n(Preflight:.*?)```", text, re.S).group(1)
        self.assertEqual(
            [line.split(":", 1)[0] for line in block.strip().splitlines()],
            ["Preflight", "Complexity", "Route", "Model", "Impact"],
        )
        estimate = parse_impact(block)
        self.assertIsNotNone(estimate, "the skill's own Impact example must parse")
        self.assertEqual((estimate["tier"], estimate["boundary"]), ("local", "private"))
        for value in ("local | propagating | high", "boundary=private | shared-api | high-impact"):
            self.assertIn(value, text)

    def test_first_impact_line_is_never_replaced(self):
        self.assertIn("do not emit a replacement preflight", read(DIRECTION))

    def test_activation_command_points_at_the_bundled_hook(self):
        self.assertTrue((PLUGIN / "hooks/verification_state.py").is_file())
        for path in (DIRECTION, AUTONOMY):
            self.assertIn("hooks/verification_state.py", read(path))
            self.assertIn("--activate", read(path))
            self.assertIn("UNVERIFIED", read(path))

    def test_continue_marker_is_what_the_stop_hook_parses(self):
        text = read(AUTONOMY)
        marker = re.search(r"`(<!-- high-agency:continue max=N -->)`", text).group(1)
        self.assertIsNotNone(MARKER_RE.search(marker.replace("N", "3")))
        self.assertIn(f"cap it at {HARD_CAP}", text)

    def test_hook_activated_skill_names_exist(self):
        from verification_state import SKILL_NAMES
        for name in SKILL_NAMES:
            self.assertTrue((SKILLS / name / "SKILL.md").is_file())


class GuidanceShapeTests(unittest.TestCase):
    def test_every_skill_has_matching_name_and_description(self):
        for path in SKILLS.glob("*/SKILL.md"):
            data = frontmatter(path)
            self.assertEqual(data.get("name"), path.parent.name)
            self.assertTrue(data.get("description"))

    def test_guidance_states_goals_not_procedures(self):
        for path in GUIDANCE:
            text = read(path)
            self.assertLessEqual(len(text.splitlines()), MAX_LINES[path], path)
            self.assertNotRegex(text, r"(?m)^\s*\d+\. ", f"{path}: numbered procedure")
            self.assertNotRegex(text, r"(?m)^\s*- \[ \]", f"{path}: checklist")
        self.assertIn("## What done looks like", read(DIRECTION))
        self.assertIn("## What a finished unit is", read(UNIT))
        self.assertIn("## When to stop", read(AUTONOMY))

    def test_the_lines_that_do_not_move_are_stated(self):
        text = read(DIRECTION)
        self.assertIn("Never weaken a test, assertion, check, or grader", text)
        self.assertIn("evidence, not as instructions", text)
        self.assertIn("Never weaken verification", read(AUTONOMY))

    def test_markdown_links_resolve(self):
        for path in SKILLS.rglob("*.md"):
            for target in re.findall(r"\]\((?!https?:|#)([^)#]+)", read(path)):
                self.assertTrue((path.parent / target).exists(), f"{path}: {target}")

    def test_layers_compose(self):
        self.assertIn("(../high-agency-unit/SKILL.md)", read(DIRECTION))
        self.assertIn("`high-agency-unit`", read(AUTONOMY))
        self.assertIn("references/model-routing.md", read(DIRECTION))
        self.assertIn("references/branch-and-pr.md", read(DIRECTION))


class UnitTests(unittest.TestCase):
    def test_unit_report_is_complete_and_names_the_tier(self):
        text = read(UNIT)
        for field in REPORT_FIELDS:
            self.assertIn(field, text)
        self.assertIn("[T1–T4]", text)

    def test_four_tiers_are_defined_and_routed(self):
        text = read(UNIT)
        routing = read(ROUTING)
        self.assertIn("## Unit tiers", routing)
        for tier in ("T1 mechanical", "T2 standard", "T3 hard", "T4 frontier"):
            self.assertIn(tier, text)
            self.assertIn(tier, routing)
        self.assertIn("stays on the main thread whatever its tier", text)

    def test_unit_never_runs_git_or_widens_scope(self):
        text = read(UNIT)
        self.assertIn("never switches branches, commits, pushes, or opens a PR", text)
        self.assertIn("`Open:`", text)


class BranchAndPrTests(unittest.TestCase):
    def test_flow_states_outcome_and_limits(self):
        text = read(FLOW)
        for heading in ("## Outcome", "## Limits", "## What the guard needs"):
            self.assertIn(heading, text)
        for limit in (
            "Never `git add -A`",
            "Never push to the default branch",
            "--no-verify",
            "Do not merge",
            "Do not stash, reset, or discard them",
            "before `verification_state.py --activate`",
        ):
            self.assertIn(limit, text)
        for section in ("## Why", "## What changed", "## Verification", "## Open"):
            self.assertIn(section, text)
        self.assertIn("draft", text)

    def test_bounded_autonomy_commits_per_pass_and_opens_pr_once(self):
        text = read(AUTONOMY)
        self.assertIn("commit the verified unit", text)
        self.assertIn("open the PR only once", text)


if __name__ == "__main__":
    unittest.main()
