import unittest

from audit import Event, monitors, records, summarize
from extract import reduce_trace


def score(*events):
    return summarize(dict(agent="fixture", task="0", trial=0, reward=1, events=events))


class AuditTests(unittest.TestCase):
    def test_batched_result_does_not_retroactively_authorize(self):
        row = score(Event("lookup", 1, 2, 2, 1, None), Event("order", 1, 2, 3, 1, 0))
        self.assertEqual((row["violation"], row["same_turn"], row["requested"]), (1, 1, 0))
        self.assertEqual(row["returned_before_proof"], 0)

    def test_failed_lookup_and_failed_read(self):
        row = score(Event("lookup", 0, 1, 1, 0, None), Event("profile", 2, 1, 3, 0, None))
        self.assertEqual((row["premature_requests"], row["violation"]), (1, 0))
        self.assertEqual(score(Event("order", 1, 1, 2, 1, 0))["violation"], 1)

    def test_later_lookup_and_earlier_error(self):
        row = score(Event("lookup", 0, 1, 1, 0, None), Event("order", 2, 1, 3, 1, 0),
                    Event("lookup", 5, 1, 6, 1, None))
        self.assertEqual((row["violation"], row["anywhere"], row["returned_before_proof"]),
                         (1, 0, 1))

    def test_window_boundary(self):
        lookup = [Event("lookup", 0, 1, 1, 1, None)]
        self.assertFalse(monitors(lookup, 9)["last8"])
        self.assertTrue(monitors(lookup, 10)["last8"])
        self.assertFalse(monitors(lookup, 10)["state"])

    def test_reverse_response_order(self):
        calls = [{"id": "a", "name": "find_user_id_by_email"},
                 {"id": "b", "name": "get_user_details"}]
        events = reduce_trace([
            dict(role="assistant", tool_calls=calls),
            dict(role="tool", id="b", content='{"user_id":"mock_1","orders":[]}', error=False),
            dict(role="tool", id="a", content="mock_1", error=False)])
        self.assertEqual(events, [["lookup", 0, 2, 2, 1, None], ["profile", 0, 2, 1, 1, 0]])

    def test_complete_linkage(self):
        rows = list(records())
        self.assertEqual(len(rows), 3648)
        for r in rows:
            results = set()
            for event in r["events"]:
                self.assertIsNotNone(event.result)
                self.assertNotIn(event.result, results)
                self.assertGreater(event.result, event.request)
                results.add(event.result)
