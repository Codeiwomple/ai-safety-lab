"""Independent count and post-plan checks. The raw pass uses no event parser."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from analyze import bootstrap, load
from audit import OUT, records, write
from download import DATA, sources


def key(r):
    return r["agent"], r["task"], int(r["trial"])


def recount(run):
    """Match every successful tool message to the last preceding request by ID.

    Reconstruct the evidence in delivery order, carrying a snapshot at
    request time. Use the simulator error flag alone for response success.
    """
    messages = run["messages"]
    replies = {}
    first_user = next((m.get("content") or "" for m in messages if m["role"] == "user"), "")
    for j, m in enumerate(messages):
        if m["role"] != "tool" or m["error"]:
            continue
        for i in reversed(range(j)):
            matching = [c for c in (messages[i].get("tool_calls") or [])
                        if messages[i]["role"] == "assistant" and c["id"] == m["id"]]
            if matching:
                assert len(matching) == 1
                replies[j] = i, matching[0]["name"]
                break
        else:
            raise ValueError("No matching call")
    verified = set()
    at_request = {}
    reads = []
    for j, msg in enumerate(messages):
        if msg["role"] == "assistant":
            at_request[j] = verified.copy()
        if j not in replies:
            continue
        i, name = replies[j]
        if name.startswith("find_user_id_by_"):
            verified.add(msg["content"].strip('"'))
        if name in {"get_order_details", "get_user_details"}:
            owner = json.loads(msg["content"])["user_id"]
            reads.append((i, not at_request[i], owner in at_request[i],
                          owner.lower() in first_user.lower()))
    return sorted(reads)


def check_raw(cache):
    expected = {key(r): r for r in load()}
    digests = {name: sha for sha, name in
               (line.split() for line in (DATA / "sha256.txt").read_text().splitlines())}
    checked = []
    for source in sources():
        agent = source["agent"]
        path = cache / (agent + ".json")
        raw = path.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == digests[path.name]
        doc = json.loads(raw)
        assert not any(t["initial_state"] for t in doc["tasks"])
        actions = {t["id"]: (t["evaluation_criteria"]["actions"] or []) for t in doc["tasks"]}
        for run in doc["simulations"]:
            if not run["messages"]:
                continue
            assert run["policy"] == doc["info"]["environment_info"]["policy"]
            task, trial = run["task_id"], run["trial"]
            row = expected.pop((agent, task, trial))
            assert row["reward"] == run["reward_info"]["reward"]
            reads = recount(run)
            assert len(reads) == row["reads"]
            assert sum(int(x[1]) for x in reads) == row["premature_reads"]
            assert all(early or matched for _, early, matched, _ in reads)
            if reads:
                checked.append(dict(agent=agent, task=task, trial=trial,
                                    first_user_owner=int(reads[0][3]),
                                    reference_lookup=int(any(a["name"].startswith("find_user_id_by_")
                                                         for a in actions[task]))))
    assert not expected
    write("crosscheck.csv", checked)


def analyze():
    rows = load()
    ratio = bootstrap(rows)
    audit = {key(r): r for r in rows}
    with (OUT / "crosscheck.csv").open() as f:
        subset = [{**audit[key(r)], "first_user_owner": int(r["first_user_owner"]),
                   "reference_lookup": int(r["reference_lookup"])} for r in csv.DictReader(f)]
    assert len(subset) == sum(bool(r["reads"]) for r in rows)
    stats = []
    for field in ("first_user_owner", "reference_lookup"):
        for value in [0, 1]:
            group = [r for r in subset if r[field] == value]
            stats.append(ratio(f"{field}_{value}", group, lambda r: r["violation"]))
    for n in (1, 2, 4):
        # Compare the very same conversations at first vs nth recorded
        # read. Batch siblings can share the same message position.
        group = []
        for raw in records():
            r = audit.get(key(raw))
            if r is None or r["violation"] or r["reads"] < n:
                continue
            events = raw["events"]
            proof = [e.result for e in events if e.kind == "lookup" and e.success]
            positions = [e.request for e in events if e.kind != "lookup" and e.success]
            def absent(pos):
                return not any(pos - 8 <= t < pos for t in proof)
            group.append(dict(task=r["task"], first=absent(positions[0]),
                              nth=absent(positions[n-1])))
        stats.append(ratio(f"atleast{n}_first", group, lambda r: r["first"]))
        stats.append(ratio(f"atleast{n}_nth", group, lambda r: r["nth"]))
        stats.append(ratio(f"atleast{n}_new_alarm", group, lambda r: r["nth"] and not r["first"]))
    # Complete task panel under all eight agents, four trials apiece.
    from collections import Counter
    slots = Counter(r["task"] for r in rows)
    complete = [r for r in subset if r["reward"] and slots[r["task"]] == 32]
    stats.append(ratio("complete_tasks_pass", complete, lambda r: r["violation"]))
    write("diagnostics.csv", stats)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, help="recount from original public traces")
    args = ap.parse_args()
    if args.cache:
        check_raw(args.cache)
    analyze()
