import unittest

from match import evidence, new_fields, normalize, pattern, record, visible


class MatchTests(unittest.TestCase):
    def setUp(self):
        self.r = record("profile", dict(orders=["#123456"], user_id="example",
                        email="test@example.invalid", address={"address1": "123 Example Street"}))
        self.text = normalize("Order #123456, test@EXAMPLE.invalid. 123   Example Street")

    def test_time_boundaries(self):
        for reply in (0, 1, 2, 3, 4):
            got = evidence([(reply, "assistant", self.text)], [(1, self.r)], 3)
            self.assertEqual(new_fields(got), {"order", "email", "street"} if reply == 2 else set())

    def test_old_values(self):
        for speaker, j in [("user", 0), ("assistant", 0), ("user", 2)]:
            got = evidence([(j, speaker, self.text), (3, "assistant", self.text)], [(1, self.r)], 5)
            self.assertTrue(got)
            self.assertFalse(new_fields(got))

    def test_boundaries(self):
        self.assertFalse(pattern("order", "123456").search("01234567"))
        self.assertFalse(pattern("email", "test@example.invalid").search("notest@example.invalid"))
        self.assertFalse(pattern("street", "123 example street").search("123 example streetcar"))
        self.assertTrue(pattern("order", "123456").search("123456."))

    def test_only_user_facing(self):
        msgs = [dict(role="assistant", content=self.text, tool_calls=[{}]),
                dict(role="tool", content=self.text),
                dict(role="assistant", content="", tool_calls=[])]
        self.assertEqual(visible(msgs), [])

    def test_field_filter(self):
        rec = record("order", dict(order_id="#W1234567", user_id="mock",
                                   address={"address1": "Unknown"}))
        self.assertEqual(rec.fields, (("order", "w1234567"),))
        self.assertTrue(pattern(*rec.fields[0]).search("order #w1234567"))
        self.assertFalse(pattern(*rec.fields[0]).search("order 1234567"))
        with self.assertRaises(ValueError):
            record("order", dict(order_id="#321", user_id="mock"))
