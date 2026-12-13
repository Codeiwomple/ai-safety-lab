import itertools
import unittest

import numpy as np

from replay import load, orderings, predictors, sample, tally


class ReplayTests(unittest.TestCase):
    def test_deadline_cannot_skip_or_peek(self):
        order = np.array([[1, 2, 0, 3]])
        miss = np.array([[True, True, True, False]])
        seconds = np.array([[1., 3., 9., 1.]])
        zero = np.array([True, False, True, True])

        def run(limit, count=None):
            return tally(order, miss, miss, seconds, zero, np.array([limit]), count)[0]

        np.testing.assert_array_equal(run(2), [0, 0, 0, 0])
        np.testing.assert_array_equal(run(4), [1, 1, 0, 0])
        np.testing.assert_array_equal(run(12), [2, 2, 1, 1])
        np.testing.assert_array_equal(run(20), [3, 3, 2, 2])
        np.testing.assert_array_equal(run(0, 2), [2, 2, 1, 1])

    def test_priorities_and_reserve(self):
        miss = np.array([[False, True, True, True, True, True, False]])
        h = np.array([1, .75, .5, 0, 0, 0, 0])
        d = np.array([1, 2, 1, 1, 1, 1, 1])
        ties = np.array([[.6, .1, .2, .5, .4, .3, 0]])
        order = dict(orderings(miss, ties + 1, ties, h, d))
        np.testing.assert_array_equal(order["history"][0, :5], [1, 2, 5, 4, 3])
        np.testing.assert_array_equal(order["rate"][0, :5], [2, 1, 5, 4, 3])
        np.testing.assert_array_equal(order["reserve"][0, :5], [5, 4, 1, 2, 3])

    def test_full_budget_identity_and_trial_pairing(self):
        panel = load()
        idx = np.arange(len(panel.tasks))
        h, d = predictors(panel, idx)
        rng = np.random.default_rng(11)
        observed = []
        for pair in itertools.permutations(range(4), 2):
            miss, first, y, sec, ties = sample(panel, idx, 1, rng, pair)
            np.testing.assert_array_equal(sec, panel.seconds[:, :, pair[1]])
            for _, order in orderings(miss, first, ties, h, d):
                counts = tally(order, miss, y, sec, h == 0, np.full(len(y), np.inf))
                np.testing.assert_array_equal(counts[:, 0], (miss * y).sum(axis=1))
            observed.append(counts[:, 0])
        s = panel.reward.sum(axis=2)
        np.testing.assert_allclose(np.mean(observed, axis=0), ((4 - s) * s / 12).sum(axis=1))

    def test_scaling(self):
        panel = load()
        idx = np.arange(len(panel.tasks))
        h, d = predictors(panel, idx)
        panel.ref_time[0] *= 7
        np.testing.assert_allclose(predictors(panel, idx), (h, d))


if __name__ == "__main__":
    unittest.main()
