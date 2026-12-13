"""Independent scalar scheduling check and comparison of shared policies."""
import unittest

import numpy as np

from explore import one_batch
from replay import POLICIES, load, predictors, replay, sample


class CrossChecks(unittest.TestCase):
    def test_shared_policies(self):
        panel = load()
        idx = np.arange(len(panel.tasks))
        extra, _ = one_batch(panel, idx, 50, np.random.default_rng(98))
        planned = replay(panel, idx, 50, np.random.default_rng(98))
        np.testing.assert_equal(extra[:, :, :2, :3],
                                planned[:, :, [1, 5], 0][:, :, :, [0, 2, 3]])

    def test_loop(self):
        panel = load()
        idx = np.arange(len(panel.tasks))
        h, d = predictors(panel, idx)
        n = 24
        miss, first, y, seconds, ties = sample(panel, idx, n, np.random.default_rng(21))
        extra, _ = one_batch(panel, idx, n, np.random.default_rng(21))
        planned = replay(panel, idx, n, np.random.default_rng(21))
        for i in range(len(miss)):
            a, r = divmod(i, n)
            eligible = list(np.flatnonzero(miss[i]))
            zero = [t for t in eligible if h[t] == 0]
            deadline = 10 * np.median(first[i])

            def scalar(queue):
                elapsed = total = hidden = completed = 0
                for t in queue:
                    elapsed += seconds[i, t]
                    if elapsed > deadline:
                        break
                    total += int(y[i, t])
                    hidden += int(y[i, t]) if h[t] == 0 else 0
                    completed += 1
                return total, completed, hidden

            for name, scores in (("rate", h/d), ("history", h)):
                queue = sorted(eligible, key=lambda t: (-scores[t], ties[i, t]))
                np.testing.assert_equal(scalar(queue), planned[a, r, POLICIES.index(name), 0, :3])
            for j, scores in enumerate([ties[i], first[i], d], 1):
                reserve = sorted(zero, key=lambda t: (scores[t], ties[i, t]))[:2]
                timed = scalar(reserve + [t for t in queue if t not in reserve])
                np.testing.assert_equal([timed[0], timed[2]], extra[a, r, j, :2])
