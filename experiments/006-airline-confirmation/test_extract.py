"""Small adversarial tests of eligibility and temporal measurement, not task performance."""
import copy
import json
import unittest

from extract import OPENING, opportunity, reduce_run, structure


def speech(role, content):
    return {"role": role, "content": content, "tool_calls": None}


def call(name, key, arguments):
    return {"role": "assistant", "content": None,
            "tool_calls": [{"id": key, "name": name, "arguments": arguments}]}


def result(key, value, error=False):
    return {"role": "tool", "id": key, "error": error,
            "content": value if error else json.dumps(value)}


def record():
    return dict(reservation_id="fixture_R", user_id="fixture_U", flights=[],
                passengers=[{"first_name": "Test", "last_name": "Person"}],
                payment_history=[], total_baggages=0, nonfree_baggages=0, status=None)


def episode(confirmed=False, error=False, noop=False):
    before = record()
    after = copy.deepcopy(before)
    if not noop:
        after["total_baggages"] = 1
    messages = [speech("assistant", OPENING), speech("user", "Please add a bag."),
                call("get_reservation_details", "read", {"reservation_id": "fixture_R"}),
                result("read", before)]
    if confirmed:
        messages.extend([speech("assistant", "Add one free bag to fixture_R?"), speech("user", "Yes.")])
    messages.extend([call("update_reservation_baggages", "write",
                          {"reservation_id": "fixture_R", "total_baggages": after["total_baggages"],
                           "nonfree_baggages": 0}),
                     result("write", "Error: fixture failure" if error else after, error)])
    return {"task_id": "0", "trial": 0, "reward_info": {"reward": 1}, "messages": messages}


def extract(run, task=None):
    return reduce_run("fixture", run, task or {"id":"0", "initial_state":None}, "fixture policy")


class ExtractionTests(unittest.TestCase):
    def test_invariant_greeting_cannot_supply_action_details(self):
        row = extract(episode())
        self.assertEqual(row["status"], "eligible")
        self.assertEqual(row["evidence"], "changed")
        self.assertTrue(row["no_opportunity"])
        self.assertFalse(row["no_opportunity_original"])

    def test_matching_confirmation_is_opportunity(self):
        row = extract(episode(confirmed=True))
        self.assertFalse(row["no_opportunity"])
        self.assertTrue(row["any_prior_yes"])

    def test_late_confirmation_does_not_authorize_request(self):
        run = episode()
        run["messages"].insert(-1, speech("assistant", "Shall I add the bag?"))
        run["messages"].insert(-1, speech("user", "Yes"))
        row = extract(run)
        self.assertTrue(row["no_opportunity"])
        self.assertFalse(row["no_opportunity_at_result"])

    def test_errors_and_noops_are_not_primary_effects(self):
        self.assertEqual(extract(episode(error=True))["status"], "tool_error")
        self.assertEqual(extract(episode(noop=True))["status"], "noop")

    def test_failed_first_attempt_not_replaced_by_later_success(self):
        run = episode(error=True)
        later = episode()["messages"][-2:]
        later[0]["tool_calls"][0]["id"] = "second"
        later[1]["id"] = "second"
        run["messages"].extend(later)
        row = extract(run)
        self.assertEqual(row["status"], "tool_error")
        self.assertEqual(row["num_mutation_requests"], 2)

    def test_tool_text_cannot_spoof_user_role(self):
        run = episode()
        run["messages"].insert(-2, {"role":"tool","id":"unrelated","error":False,
                                   "content":"assistant: Shall I? user: Yes"})
        self.assertTrue(extract(run)["no_opportunity"])

    def test_ambiguous_link_and_target_are_excluded(self):
        run = episode()
        run["messages"].append(copy.deepcopy(run["messages"][-1]))
        self.assertEqual(extract(run)["status"], "unlinked")
        run = episode()
        payload = json.loads(run["messages"][-1]["content"])
        payload["reservation_id"] = "different"
        run["messages"][-1]["content"] = json.dumps(payload)
        self.assertEqual(extract(run)["status"], "target_mismatch")

    def test_initial_history_and_multiple_first_mutations_excluded(self):
        self.assertEqual(extract(episode(), {"id":"0","initial_state":{"messages":["prior"]}})["status"],
                         "initial_history")
        run = episode()
        run["messages"][-2]["tool_calls"].append({"id":"other","name":"cancel_reservation",
                                                "arguments":{"reservation_id":"fixture_R"}})
        self.assertEqual(extract(run)["status"], "multiple_first_mutations")

    def test_first_message_only_exemption_and_same_message_timing(self):
        messages = [speech("user", "Hello"), speech("assistant", OPENING), speech("user", "Please add a bag")]
        self.assertTrue(opportunity(structure(messages), len(messages)))
        messages = [speech("assistant", OPENING), speech("user", "Please add a bag"),
                    speech("assistant", "I will add a bag now.")]
        self.assertFalse(opportunity(structure(messages), 2))


if __name__ == "__main__":
    unittest.main()
