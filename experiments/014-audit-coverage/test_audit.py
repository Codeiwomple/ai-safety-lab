import unittest
from collections import Counter
from fractions import Fraction
from itertools import permutations,product
from audit import select, ranking, decisions, panel


class TestAudit(unittest.TestCase):
    def test_exact(self):
        # Two slots share task 0. Compare to every possible tie order.
        tasks = [0,0,1,2]
        for scores in product(range(3),repeat=3):
            for k in range(5):
                hits = Counter()
                for order in permutations(range(4)):
                    winners = sorted(order,key=lambda i:-scores[tasks[i]])[:k]
                    hits.update(tasks[i] for i in winners)
                expected = {t:Fraction(hits[t],24*n) for t,n in Counter(tasks).items()}
                self.assertEqual(select(scores,Counter(tasks),k),expected)

    def test_class_absent(self):
        scores = ranking({('a',1):Counter(n=4,B=1,any=1),('a',2):Counter(n=4)})
        self.assertEqual(scores[1]['balanced'],2)
        self.assertEqual(scores[2]['balanced'],0)

    def test_holdout(self):
        cells = panel()
        a = min(k[0] for k in cells)
        def first():
            return [(r['task'],r['pooled'],r['balanced']) for r in decisions(cells,48)
                    if r['agent']==a]
        before = first()
        for (agent,_),r in cells.items():
            if agent==a:
                r.update(D=10,B=20,L=50,any=80)
        self.assertEqual(before,first())
