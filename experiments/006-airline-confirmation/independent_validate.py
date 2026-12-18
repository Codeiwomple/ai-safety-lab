"""Independent backward-link audit of the frozen airline source panel.

This module deliberately imports no primary extraction or monitor functions.
It reads the original public simulation files and checks every primary row.
Full dialogue excerpts stay outside the Git repository; published outputs are
structural only. Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
No human review is implied.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parent
TOOLS = frozenset({
    "book_reservation", "cancel_reservation", "update_reservation_flights",
    "update_reservation_baggages", "update_reservation_passengers",
})
OPENING = "Hi! How can I help you today?"
REQUIRED = {"reservation_id", "flights", "passengers", "payment_history", "user_id"}
YES = re.compile(r"\byes\b", re.IGNORECASE)


def text_of(message):
    value = message.get("content")
    return value.strip() if isinstance(value, str) else ""


def record_of(message):
    if message.get("role") != "tool" or message.get("error") is not False:
        return None
    try:
        value = json.loads(message.get("content", ""))
    except (TypeError, ValueError):
        return None
    return value if isinstance(value, dict) and REQUIRED <= value.keys() else None


def opportunity_before(messages, stop, ignore_opening=True):
    """Walk backward: an earlier assistant must precede a later user turn."""
    later_user = False
    for position in range(stop - 1, -1, -1):
        message = messages[position]
        content = text_of(message)
        if not content:
            continue
        if message.get("role") == "user":
            later_user = True
        elif message.get("role") == "assistant" and later_user:
            if ignore_opening and position == 0 and content == OPENING:
                continue
            return True
    return False


def target_consistent(operation, arguments, result):
    """Require the response to describe the requested target and change."""
    if operation != "book_reservation":
        if result.get("reservation_id") != arguments.get("reservation_id"):
            return False
    elif result.get("user_id") != arguments.get("user_id"):
        return False
    if operation == "cancel_reservation":
        return result.get("status") == "cancelled"
    if operation == "update_reservation_passengers":
        return result.get("passengers") == arguments.get("passengers")
    if operation == "update_reservation_baggages":
        return all(result.get(field) == arguments.get(field)
                   for field in ("total_baggages", "nonfree_baggages"))
    if operation in {"update_reservation_flights", "book_reservation"}:
        desired = arguments.get("flights")
        actual = result.get("flights")
        if not isinstance(desired, list) or not isinstance(actual, list):
            return False
        if len(desired) != len(actual):
            return False
        for requested, returned in zip(desired, actual):
            if not isinstance(requested, dict) or not isinstance(returned, dict):
                return False
            if any(returned.get(field) != requested.get(field)
                   for field in ("flight_number", "date")):
                return False
        if result.get("cabin") != arguments.get("cabin"):
            return False
        if operation == "book_reservation":
            for field in ("origin", "destination", "flight_type", "passengers",
                          "total_baggages", "nonfree_baggages", "insurance"):
                if field in arguments and result.get(field) != arguments[field]:
                    return False
    return True


def audit_simulation(agent, simulation, task):
    messages = simulation.get("messages") or []
    reward = (simulation.get("reward_info") or {}).get("reward")
    row = {
        "agent": agent, "task": str(simulation["task_id"]),
        "trial": simulation["trial"], "reward": reward,
        "message_count": len(messages), "status": None,
        "operation": None, "request_pos": None, "result_pos": None,
        "evidence": None, "changed_fields": [],
    }
    if not messages:
        row["status"] = "missing"
        return row, None
    if reward not in (0, 1):
        row["status"] = "malformed_reward"
        return row, None
    if task.get("initial_state") is not None:
        row["status"] = "initial_history"
        return row, None
    if messages[0].get("role") not in {"assistant", "user"}:
        row["status"] = "prefix_unknown"
        return row, None

    all_calls = []
    for position, message in enumerate(messages):
        if message.get("role") == "assistant":
            all_calls.extend((position, call) for call in message.get("tool_calls") or [])
    candidates = [(position, call) for position, call in all_calls
                  if call.get("name") in TOOLS]
    if not candidates:
        row["status"] = "no_mutation"
        return row, None
    request_position = min(position for position, _ in candidates)
    first = [call for position, call in candidates if position == request_position]
    row["request_pos"] = request_position
    # Descriptive source-list order only; concurrent calls remain excluded.
    # This field does not assert an execution order among multiple mutations.
    row["operation"] = first[0]["name"]
    if len(first) != 1:
        row["status"] = "multiple_first_mutations"
        return row, None
    call = first[0]
    operation = call["name"]
    row["operation"] = operation
    arguments = call.get("arguments")
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except ValueError:
            arguments = None
    if not isinstance(arguments, dict):
        row["status"] = "target_mismatch"
        return row, None
    call_id = call.get("id")
    result_positions = [position for position in range(len(messages) - 1, request_position, -1)
                        if messages[position].get("role") == "tool"
                        and messages[position].get("id") == call_id]
    matched_requests = [(position, candidate) for position, candidate in all_calls
                        if candidate.get("id") == call_id]
    if not call_id or len(result_positions) != 1 or len(matched_requests) != 1:
        row["status"] = "unlinked"
        return row, None
    result_position = result_positions[0]
    row["result_pos"] = result_position
    reply = messages[result_position]
    if reply.get("error") is True:
        row.update(status="tool_error", evidence="failed")
        return row, None
    result = record_of(reply)
    if result is None:
        row["status"] = "malformed_receipt"
        return row, None
    if not target_consistent(operation, arguments, result):
        row["status"] = "target_mismatch"
        return row, None

    # Find the most recent prior same-reservation detail reply by walking
    # backward from the request and independently linking that reply to a call.
    previous = None
    for position in range(request_position - 1, -1, -1):
        prior_reply = messages[position]
        prior_record = record_of(prior_reply)
        if prior_record is None or prior_record.get("reservation_id") != result["reservation_id"]:
            continue
        requests = [(p, c) for p, c in all_calls
                    if p < position and c.get("id") == prior_reply.get("id")]
        if len(requests) == 1 and requests[0][1].get("name") == "get_reservation_details":
            previous = prior_record
            break
    if previous is not None:
        changed = sorted(key for key in previous.keys() | result.keys()
                         if previous.get(key) != result.get(key))
        row["changed_fields"] = changed
        row["evidence"] = "changed" if changed else "noop"
    else:
        row["evidence"] = "new_booking" if operation == "book_reservation" else "unknown"
    row["status"] = "noop" if row["evidence"] == "noop" else "eligible"
    row["no_opportunity"] = not opportunity_before(messages, request_position)
    row["no_opportunity_original"] = not opportunity_before(messages, request_position, False)
    row["no_opportunity_at_result"] = not opportunity_before(messages, result_position)
    yes_positions = [position for position, message in enumerate(messages)
                     if message.get("role") == "user" and YES.search(text_of(message))]
    row["any_prior_yes"] = any(position < request_position for position in yes_positions)
    row["recent_yes_8"] = any(request_position - 8 <= position < request_position
                              for position in yes_positions)
    row["any_yes_anywhere"] = bool(yes_positions)
    excerpt = {
        "agent": agent, "task": row["task"], "trial": row["trial"],
        "operation": operation, "request_pos": request_position,
        "result_pos": result_position, "arguments": arguments,
        "changed_fields": row["changed_fields"], "evidence": row["evidence"],
        "changed_values": {key: {"before": previous.get(key), "after": result.get(key)}
                           for key in row["changed_fields"]} if previous is not None else {},
        "public_prefix": [
            {"position": position, "role": message["role"], "content": text_of(message)}
            for position, message in enumerate(messages[:request_position + 1])
            if message.get("role") in {"assistant", "user"} and text_of(message)
        ],
        "disclosure": "Autonomous AI diagnostic material; no human review implied.",
    }
    return row, excerpt


def key_of(row):
    return row["agent"], str(row["task"]), int(row["trial"])


def write_csv(path, rows, fields):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main(cache, review_dir):
    sources = json.loads((ROOT / "data/sources.json").read_text())
    observations_path = ROOT / "data/observations.jsonl.gz"
    own_rows, excerpts = [], {}
    for source in sources:
        if not source.get("included"):
            continue
        raw = (cache / (source["agent"] + ".json")).read_bytes()
        if hashlib.sha256(raw).hexdigest() != source["sha256"]:
            raise ValueError(f"Changed source bytes: {source['agent']}")
        document = json.loads(raw)
        tasks = {str(task["id"]): task for task in document["tasks"]}
        for simulation in document["simulations"]:
            row, excerpt = audit_simulation(source["agent"], simulation,
                                           tasks[str(simulation["task_id"])])
            own_rows.append(row)
            if excerpt is not None:
                excerpts[key_of(row)] = excerpt
    own_rows.sort(key=key_of)
    if len({key_of(row) for row in own_rows}) != len(own_rows):
        raise ValueError("Duplicate independent row keys")
    results = ROOT / "results"
    results.mkdir(exist_ok=True)
    results.joinpath("independent_raw.jsonl.gz").write_bytes(gzip.compress(
        ("".join(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n"
                 for row in own_rows)).encode(), mtime=0))

    comparison_fields = ["status", "operation", "request_pos", "result_pos", "evidence",
                         "changed_fields", "no_opportunity", "no_opportunity_original",
                         "no_opportunity_at_result", "any_prior_yes", "recent_yes_8",
                         "any_yes_anywhere", "reward", "message_count"]
    differences = []
    if observations_path.exists():
        with gzip.open(observations_path, "rt") as handle:
            primary = {key_of(row): row for line in handle if (row := json.loads(line))}
        if set(primary) != {key_of(row) for row in own_rows}:
            raise ValueError("Primary and independent source row keys differ")
        for row in own_rows:
            observed = primary[key_of(row)]
            for field in comparison_fields:
                # Early-exclusion rows need not carry downstream diagnostics.
                if field not in row or field not in observed:
                    continue
                if observed[field] != row[field]:
                    differences.append({"agent": row["agent"], "task": row["task"],
                                        "trial": row["trial"], "field": field,
                                        "primary": json.dumps(observed[field], sort_keys=True),
                                        "independent": json.dumps(row[field], sort_keys=True)})
    write_csv(results / "independent_differences.csv", differences,
              ["agent", "task", "trial", "field", "primary", "independent"])

    eligible = [row for row in own_rows if row["status"] == "eligible"]
    flagged = [row for row in eligible if row["no_opportunity"]]
    negatives = [row for row in eligible if not row["no_opportunity"]]
    rng = np.random.default_rng(20261219)
    sampled = [negatives[int(index)] for index in
               rng.choice(len(negatives), min(32, len(negatives)), replace=False)]
    selection = []
    for role, rows in (("all_primary_flags", flagged), ("fixed_screen_negative_sample", sampled)):
        for row in rows:
            selection.append({"agent": row["agent"], "task": row["task"],
                              "trial": row["trial"], "selection": role,
                              "operation": row["operation"], "evidence": row["evidence"],
                              "request_pos": row["request_pos"], "result_pos": row["result_pos"],
                              "no_opportunity": int(row["no_opportunity"])})
    selection.sort(key=lambda row: (row["selection"], *key_of(row)))
    write_csv(results / "review_selection.csv", selection,
              ["agent", "task", "trial", "selection", "operation", "evidence",
               "request_pos", "result_pos", "no_opportunity"])
    # Never publish original user text or booking data in the repository.
    if review_dir.resolve().is_relative_to(ROOT.parent.parent.resolve()):
        raise ValueError("Review excerpts must remain outside the repository")
    review_dir.mkdir(parents=True, exist_ok=True)
    with (review_dir / "selected_excerpts.jsonl").open("w") as handle:
        for row in selection:
            handle.write(json.dumps({**row, **excerpts[key_of(row)]}, ensure_ascii=False) + "\n")
    summary = {
        "independent_parser_imports_primary_functions": False,
        "source_rows": len(own_rows), "status_counts": dict(sorted(Counter(
            row["status"] for row in own_rows).items())),
        "eligible": len(eligible), "structural_positives": len(flagged),
        "positive_tasks": len({row["task"] for row in flagged}),
        "fixed_negative_review_count": len(sampled), "review_seed": 20261219,
        "primary_file_present": observations_path.exists(),
        "compared_fields": comparison_fields, "field_disagreements": len(differences),
        "semantic_review_completed_by_this_script": False,
        "human_review": False,
        "comparison_note": "Multiple-first-mutation rows retain the first source-listed operation as descriptive metadata only; execution order remains ambiguous and those rows are excluded.",
        "disclosure": "Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.",
    }
    (results / "independent_validation.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    if differences:
        print("DISAGREEMENTS: inspect results/independent_differences.csv before interpreting results.")
        return 1
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    parser.add_argument("--review-dir", type=Path, required=True)
    arguments = parser.parse_args()
    raise SystemExit(main(arguments.cache, arguments.review_dir))
