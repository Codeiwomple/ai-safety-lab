import unittest

from audit import Event
from timing import evaluate, move


class TimingTests(unittest.TestCase):
    def test_prefix_with_repeated_lookup(self):
        events = [Event("lookup", 1, 1, 2, 1, None), Event("lookup", 6, 1, 7, 1, None),
                  Event("profile", 20, 1, 21, 1, 1), Event("lookup", 23, 1, 24, 1, None)]
        stream, pos = move(events, 20, True)
        self.assertEqual(pos, 18)
        self.assertEqual([e.result for e in stream], [19, 20, 21, 24])
        row = dict(agent="fixture", task="1", trial=1, events=events)
        seen, control, delayed = evaluate(row)
        self.assertEqual([seen["last8"], control["last8"], delayed["last8"]], [1, 0, 1])
        self.assertEqual([seen["state"], control["state"], delayed["state"]], [0, 0, 1])
        self.assertEqual(delayed["requested"], 0)

    def test_no_positive_proof_excluded(self):
        events = [Event("lookup", 1, 1, 2, 0, None), Event("profile", 3, 1, 4, 1, 0)]
        self.assertEqual(evaluate(dict(events=events)), [])
