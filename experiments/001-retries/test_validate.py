import itertools
import unittest

import numpy as np

from validate import inclusion


class ExactTest(unittest.TestCase):
    def test_partial_ties(self):
        scores = [1, 0, 0, 0, -1]
        q = np.array([.25, .6, .5, 0., 1.])
        for k in (1, 2, 4):
            expected = np.zeros(5)
            for eligible in itertools.product((False, True), repeat=5):
                prob = np.prod(np.where(eligible, q, 1 - q))
                for tie in itertools.permutations([1, 2, 3]):
                    chosen = [i for i in [0, *tie, 4] if eligible[i]][:k]
                    expected[chosen] += prob / 6
            np.testing.assert_allclose(inclusion(scores, q, k), expected)
