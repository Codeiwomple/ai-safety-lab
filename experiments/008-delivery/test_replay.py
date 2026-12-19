import unittest
from itertools import combinations
from fractions import Fraction
from replay import batches, score, RULES


class TestGates(unittest.TestCase):
    def test_counts(self):
        for k in range(1,6):
            for ends in combinations(range(1,10),k):
                failures = sum(score("cached", ends, x)[0] for x in range(ends[-1]))
                self.assertEqual(failures, ends[-1]-ends[0])
                for rule in RULES:
                    self.assertEqual(score(rule, ends, ends[-1])[:3], (0,0,0))

    def test_switch_between_results(self):
        self.assertEqual(score("cached",[1,3],2),(1,1,0,1))
        self.assertEqual(score("fresh",[1,3],2),(0,0,0,2))
        self.assertEqual(score("atomic",[1,3],2),(0,0,1,1))

    def test_panel(self):
        rates = []
        for _,_,_,start,ends in batches():
            rates.append(Fraction(ends[-1]-ends[0], ends[-1]-start))
            for x in range(start,ends[-1]):
                self.assertEqual(score("request",ends,x)[0],1)
                self.assertEqual(score("cached",ends,x)[1],
                                 sum(y>x for y in ends) if ends[0]<=x else 0)
                self.assertEqual(score("fresh",ends,x)[:3],(0,0,0))
        import json
        from replay import ROOT
        observed = json.loads((ROOT/"summary.json").read_text())
        self.assertAlmostEqual(float(sum(rates)/len(rates)),observed["primary"]["cached_unsafe"])
