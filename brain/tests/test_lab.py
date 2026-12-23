"""The lab must catch cheats and luck, and must still be able to see a real edge."""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "investing"))
import lab  # noqa: E402
from ideas import IDEAS, Idea  # noqa: E402


def prices(edge=0.0, n=6000, seed=1):
    """A random market; with edge, the day after next earns more whenever a visible flag (asset FLAG rising) is on."""
    rng = np.random.default_rng(seed)
    ix = pd.bdate_range("2000-01-03", periods=n)
    flag = rng.normal(0, .01, n)
    spy = rng.normal(.0003, .011, n)
    spy[2:] += np.where(flag[:-2] > 0, edge, -edge)
    return pd.DataFrame({"SPY": 100 * np.cumprod(1 + spy), "FLAG": 100 * np.cumprod(1 + flag)}, index=ix)


def follow(P, cal, bar=0.0):
    return (P["FLAG"].pct_change() > bar).astype(float).to_frame("SPY")


def cheat(P, cal, bar=0.0):
    return (P["SPY"].pct_change().shift(-2) > bar).astype(float).to_frame("SPY")


def idea(rule):
    return Idea(name="t", why="t", rule=rule, params=dict(bar=0.0), market={"m": "SPY"},
                neighbours=[dict(bar=b) for b in (-.002, -.001, .001, .002)])


class Lab(unittest.TestCase):
    def test_real_edge_passes(self):
        o = lab.trial(idea(follow), prices(edge=.0025), shuffles=60)
        self.assertEqual(o["verdict"], "Ready for paper test", o)

    def test_luck_is_noise(self):
        for s in range(5):
            self.assertEqual(lab.trial(idea(follow), prices(seed=s), shuffles=40)["verdict"], "Noise")

    def test_future_peek_is_caught(self):
        self.assertIn("saw the future", lab.trial(idea(cheat), prices(), shuffles=20)["verdict"])

    def test_more_tries_lower_the_odds(self):
        e = np.random.default_rng(3).normal(.0004, .01, 5000)
        self.assertGreater(lab.deflated(e, 1), lab.deflated(e, 100))
        self.assertGreater(lab.deflated(e, 100), lab.deflated(e, 1000))

    def test_ideas_do_not_peek_and_trade(self):
        P = lab.load()
        cal = lab.calendar(P.index)
        for i in IDEAS.values():
            W = i.rule(P, cal, **i.params).fillna(0)
            self.assertTrue((W.sum(axis=1) > 0).any(), i.name)
            self.assertLessEqual(W.sum(axis=1).max(), 1.0001, i.name)
            self.assertFalse(lab.peeks(i, P, cal, i.params), i.name)


if __name__ == "__main__":
    unittest.main()
