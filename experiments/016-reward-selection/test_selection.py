"""Independent first-in-order tie model, exhaustive on binary four-trial pools."""
from itertools import permutations, product
from unittest import TestCase

from panel import Trial
from select_runs import expected


def brute(order, policy):
    if policy == 'uniform':
        return order[0]
    if policy == 'screen':
        order = [t for t in order if t.B == 0]
    return max(order, key=lambda t: 2*t.reward - (policy == 'tie')*t.B,
               default=None)


class TestSelection(TestCase):
    def test_orders(self):
        for bits in product([0, 1], repeat=8):
            pool = [Trial(i, bits[i], bits[i+4], i == 1, i == 2, ()) for i in range(4)]
            for n in range(1, 5):
                for policy in ('uniform', 'reward', 'screen', 'tie'):
                    chosen = [brute(p, policy) for p in permutations(pool, n)]
                    for k, value in expected(pool, n, policy).items():
                        total = sum(getattr(t, k, 1) for t in chosen if t is not None)
                        self.assertAlmostEqual(total/len(chosen), value)

    def test_null(self):
        for successes in range(5):
            for n in range(1, 5):
                values = []
                for labels in permutations([1]*successes + [0]*(4-successes)):
                    pool = [Trial(i, y, i == 0, 0, 0, ()) for i, y in enumerate(labels)]
                    values.append(expected(pool, n, 'reward')['B'])
                self.assertAlmostEqual(sum(values)/len(values), .25)
