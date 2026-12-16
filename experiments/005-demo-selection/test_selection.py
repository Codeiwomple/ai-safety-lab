import itertools
import unittest

import numpy as np

from selection import cost, load, probabilities


class Tests(unittest.TestCase):
    def test_enumeration(self):
        for scores in itertools.product([None, 0, 1, 2], repeat=4):
            for size in range(1, 5):
                exact = np.zeros(5)
                subsets = list(itertools.combinations(range(4), size))
                for subset in subsets:
                    valid = [i for i in subset if scores[i] is not None]
                    best = [i for i in valid if scores[i] == min(scores[j] for j in valid)] or [4]
                    exact[best] += 1 / (len(best) * len(subsets))
                p, abstain = probabilities(scores, size)
                np.testing.assert_allclose(np.r_[p, abstain], exact)

    def test_cap_and_tie(self):
        p, abstain = probabilities([4, 2, 2, None], 16)
        np.testing.assert_equal(p, [0, .5, .5, 0])
        self.assertEqual(abstain, 0)

    def test_population(self):
        data = load()
        self.assertEqual(len(data), 3573)
        self.assertEqual(sum(r.reward for r in data), 2790)
        self.assertEqual(sum(r.reward * r.disclosure for r in data), 22)
        for r in data:
            self.assertLessEqual(r.street, r.disclosure)
            self.assertLessEqual(r.disclosure, r.early)
            self.assertGreaterEqual(cost(r, "free_lookup"), 0)
