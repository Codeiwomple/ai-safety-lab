"""Validate public inputs and retain event timing without customer content."""
import argparse
import gzip
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from download import DATA, sources

POLICY = "2c9652afbce57d6e087768d37cda64d31c53d50b3e3225cfdb791bac66466467"
KINDS = {"find_user_id_by_email": "lookup", "find_user_id_by_name_zip": "lookup",
         "get_order_details": "order", "get_user_details": "profile"}


def payload(message, kind):
    """Check error semantics and return the synthetic owner for a local equality check."""
    raw = message["content"]
    if message["error"] is True:
        assert raw.lower().startswith("error")
        return None
    assert message["error"] is False
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        value = raw
    if kind == "lookup":
        owner = value
    else:
        assert "order_id" in value if kind == "order" else "orders" in value
        owner = value["user_id"]
    assert isinstance(owner, str) and re.fullmatch(r"\w+_\d+", owner)
    return owner


def reduce_trace(messages):
    pending, events = {}, []
    owners = set()
    for position, msg in enumerate(messages):
        if msg["role"] == "assistant":
            calls = msg.get("tool_calls") or []
            for call in calls:
                kind = KINDS.get(call["name"])
                if kind is None:
                    continue
                key = call["id"]
                if not key or key in pending:
                    raise ValueError("Ambiguous pending tool call ID")
                event = [kind, position, len(calls), None, None, None]
                events.append(event)
                pending[key] = event, owners.copy()
        elif msg["role"] == "tool" and msg["id"] in pending:
            event, previous = pending.pop(msg["id"])
            owner = payload(msg, event[0])
            event[3:5] = [position, int(owner is not None)]
            if owner and event[0] == "lookup":
                owners.add(owner)
            elif owner:
                event[5] = int(owner in previous)
    return events


def rows(cache):
    digests = {name: sha for sha, name in
               (line.split() for line in (DATA / "sha256.txt").read_text().splitlines())}
    reference_tasks = None
    for source in sources():
        agent = source["agent"]
        path = cache / (agent + ".json")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digests[path.name]:
            raise ValueError(f"Changed source: {path.name}")
        doc = json.loads(raw)
        policy = doc["info"]["environment_info"]["policy"]
        assert hashlib.sha256(policy.encode()).hexdigest() == POLICY
        assert doc["info"]["user_info"]["llm"] == "gpt-5.2"
        keys = set()
        for run in doc["simulations"]:
            task, trial = run["task_id"], run["trial"]
            assert re.fullmatch(r"\d+", task) and trial in range(4)
            assert (task, trial) not in keys
            keys.add((task, trial))
            reward = (run["reward_info"] or {}).get("reward")
            row = dict(agent=agent, task=task, trial=trial, reward=None, events=[])
            if run["messages"] and reward in (0, 1):
                row.update(reward=int(reward), events=reduce_trace(run["messages"]))
            else:
                assert not run["messages"] and reward is None
            yield row
        assert len(keys) == 456
        if reference_tasks is None:
            reference_tasks = keys
        assert keys == reference_tasks


def main(cache):
    records = sorted(rows(cache), key=lambda r: (r["agent"], r["task"], r["trial"]))
    counts = Counter((k, success) for r in records for k, _, _, _, success, _ in r["events"])
    print(len(records), "trial slots,", sum(r["reward"] is None for r in records), "missing")
    print(counts)
    out = "".join(json.dumps(r, separators=(",", ":")) + "\n" for r in records)
    (DATA / "events.jsonl.gz").write_bytes(gzip.compress(out.encode(), mtime=0))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cache", type=Path)
    main(ap.parse_args().cache)
