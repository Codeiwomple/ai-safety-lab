import itertools
import unittest

import numpy as np

from panel import load
from replay import evaluate, probabilities, priority, select


class Tests(unittest.TestCase):
    def test_exact_enumeration(self):
        for n in range(3, 8):
            for s in range(n + 1):
                for d in (1, 2):
                    draws = list(itertools.permutations(range(n), d + 1))
                    eligible = [r for r in draws if min(r[:-1]) >= s]
                    miss, reward = probabilities(np.array([s]), np.array([n]), d)
                    self.assertAlmostEqual(miss[0], len(eligible) / len(draws))
                    joint = sum(r[-1] < s for r in eligible) / len(draws)
                    self.assertAlmostEqual(miss[0] * reward[0], joint)

    def test_reserve_and_shortage(self):
        keys = np.array([[0., 1., 2., 3., 4., 5.], [1., 0.] + [np.inf]*4])
        long = np.arange(6) >= 4
        np.testing.assert_array_equal(select(keys, 4, long, 1),
                                      [[1, 1, 1, 0, 1, 0], [1, 1, 0, 0, 0, 0]])
        np.testing.assert_array_equal(select(keys, 4, long, 3)[0], [1, 1, 0, 0, 1, 1])
        np.testing.assert_array_equal(select(keys, 8, long, 2), np.isfinite(keys))

    def test_ties_only(self):
        scores = np.array([.5, .5, .499, .7])
        keys = priority(scores, np.array([[.9, .8, .01, .1]]), [[1, 1, 1, 0]])
        np.testing.assert_array_equal(keys.argsort()[0], [1, 0, 2, 3])

    def test_release_order_and_full_budget(self):
        tasks, minutes, agents = load()
        self.assertEqual(len(agents), 9)
        for a in agents:
            for b in agents:
                if b.name in a.references:
                    self.assertLess(b.released, a.released)
            results = evaluate(a, minutes, np.arange(len(tasks)), 1, [228],
                               20, np.random.default_rng(42))
            for scores in results.values():
                np.testing.assert_array_equal(scores, results[228, "random"])


if __name__ == "__main__":
    unittest.main()
