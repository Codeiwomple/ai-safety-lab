import unittest
from queueing import review, queues, POLICIES


class Rotation(unittest.TestCase):
    def setUp(self):
        self.order = list(range(6))
        self.ranks = queues({1: [4, 3, 0, 0, 0, 0], 2: [0]*6,
                             4: [0, 0, 2, 0, 0, 0], 7: list(range(6))}, self.order)

    def run_policy(self, policy, first):
        log = []
        def audit(i):
            log.append(i)
            return first if len(log) == 1 else 0
        for j, (i, _) in enumerate(review(policy, self.ranks, self.order, 0, audit, 6)):
            self.assertEqual((len(log), log[-1]), (j+1, i))
        self.assertEqual(sorted(log), self.order)
        return log

    def test_redirect(self):
        self.assertEqual(self.run_policy('adaptive', 1)[:4], [0, 5, 2, 4])
        self.assertEqual(self.run_policy('adaptive', 0)[:4], [0, 5, 2, 1])
        self.assertEqual(self.run_policy('fixed', 1)[:4], [0, 5, 2, 1])

    def test_incidental_and_zero_scores(self):
        self.assertEqual(self.run_policy('adaptive', 4)[:3], [0, 5, 4])
        for p in POLICIES:
            self.run_policy(p, 7)
