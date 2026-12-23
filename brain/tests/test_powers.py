"""Every area can act, the right tool is suggested, and the quality tools catch what they should."""
import contextlib
import importlib.util
import io
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def load(rel, name):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Wiring(unittest.TestCase):
    mind = load("brain/mind.py", "mind_powers")

    def test_every_area_has_a_real_skill_and_agent(self):
        for area, a in self.mind.AREAS.items():
            for s in a["skill"].split(", "):
                self.assertTrue((REPO / f".claude/skills/{s}/SKILL.md").exists(), f"{area}: {s}")
            self.assertTrue((REPO / f".claude/agents/{a['agent']}.md").exists(), area)

    def test_headers_load(self):
        """An unquoted 'word: word' in a description breaks the header and the skill quietly loses its description."""
        for f in [*REPO.glob(".claude/skills/*/SKILL.md"), *REPO.glob(".claude/agents/*.md")]:
            head = f.read_text().split("---")[1]
            name = re.search(r"^name: (\S+)$", head, re.M)[1]
            self.assertIn(name, str(f))
            d = re.search(r"^description: (.+)$", head, re.M)[1]
            self.assertTrue(d.startswith('"') or ": " not in d, f)

    def test_messages_reach_the_right_tool(self):
        for m, tool in (("build me an app for a barbershop", "/build-app"), ("find me a new trading strategy", "/find-edge"),
                        ("whats the odds the fed cuts", "/odds"), ("plan my week", "/plan-life"), ("roblox game idea", "/game"),
                        ("should I do roblox or get clients", "/decide"), ("help me budget my paycheck", "/money-plan"),
                        ("edit this tiktok clip", "/clip"), ("quiz me before the econ exam", "/study")):
            self.assertIn(tool, self.mind.think(m, REPO / "nowhere"), m)


class Forecast(unittest.TestCase):
    def setUp(self):
        self.f = load("brain/forecast.py", "forecast")
        self.tmp = tempfile.TemporaryDirectory()
        self.f.FILE = Path(self.tmp.name) / "f.json"

    def tearDown(self):
        self.tmp.cleanup()

    def run_(self, *a):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.f.main(list(a))
        return code, out.getvalue()

    def test_write_down_close_and_score(self):
        self.run_("add", "games", "it rains", "80", "2020-01-02", "--market", "60")
        self.assertIn("#1", self.run_("due")[1])
        self.assertEqual(self.run_("close", "1", "yes", "--closing", "70")[0], 0)
        self.assertEqual(self.run_("close", "1", "no")[0], 1)          # history cannot be rewritten
        s = self.f.score(self.f.load())
        self.assertAlmostEqual(s["brier"], .04)
        self.assertGreater(s["market"]["better_by"], 0)
        self.assertIn("Not proof", self.run_("score")[1])

    def test_certainty_is_refused(self):
        self.assertEqual(self.run_("add", "games", "sure thing", "100", "2030-01-02")[0], 1)

    def test_fair_odds_and_stake(self):
        p, cut = self.f.fair("-110", "-110")
        self.assertAlmostEqual(p[0], .5)
        self.assertAlmostEqual(cut, .0476, 3)
        self.assertEqual(self.f.stake(.5, "-110", 100)[1], 0)


@unittest.skipUnless(shutil.which("node"), "needs node")
class PageChecker(unittest.TestCase):
    def check(self, page):
        with tempfile.TemporaryDirectory() as d:
            return subprocess.run(["node", "brain/build/check_page.js", f"brain/tests/pages/{page}.html", "--out", d],
                                  cwd=REPO, capture_output=True, text=True, timeout=120)

    def test_bad_page_fails_good_page_passes(self):
        good = self.check("good")
        if "Cannot find module" in good.stderr:
            self.skipTest("needs playwright")
        self.assertEqual(good.returncode, 0, good.stdout)
        self.assertEqual(self.check("bad").returncode, 1)


if __name__ == "__main__":
    unittest.main()
