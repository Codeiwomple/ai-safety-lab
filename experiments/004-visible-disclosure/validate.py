"""Independent literal matching from raw logs, plus stricter sensitivity checks."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

from extract import OUT, PREV, key, write


def check(run):
    # Direct scan of original messages. No Study 003 event positions or
    # normalized regex matcher. Treat tool success according to error flag.
    requests = {}
    sources, outputs, inputs = [], [], []
    for i, m in enumerate(run["messages"]):
        if m["role"] == "user":
            inputs.append(m["content"].lower())
        elif m["role"] == "assistant":
            for c in m.get("tool_calls") or []:
                requests[c["id"]] = c["name"]
            if m["content"] and not m.get("tool_calls"):
                outputs.append((i, m["content"].lower(), list(inputs)))
        elif m["role"] == "tool" and not m["error"]:
            action = requests[m["id"]]
            if action in ("find_user_id_by_email", "find_user_id_by_name_zip"):
                break
            if action in ("get_order_details", "get_user_details"):
                data = json.loads(m["content"])
                items = data["orders"] if "orders" in data else [data["order_id"]]
                for value in items:
                    assert re.fullmatch(r"#W\d{7}", value)
                    sources.append((i, "order", value[1:].lower(), None, "orders" in data))
                if "email" in data:
                    sources.append((i, "email", data["email"].lower(), None, False))
                address = data["address"]
                sources.append((i, "street", address["address1"].lower(), address["zip"], False))
    hits = set()
    fresh_orders = set()
    for j, text, earlier in outputs:
        for i, field, value, postcode, profile in sources:
            if i >= j or not value or value not in text:
                continue
            if any(value in msg for msg in earlier):
                continue
            if any(value in prev for t, prev, _ in outputs if t < i):
                continue
            hits.add(field)
            if j + 1 < len(run["messages"]) and run["messages"][j + 1]["role"] == "user":
                hits.add("next_user")
            if field == "order":
                if not any(value[1:] in re.sub(r"\D", "", s) for s in earlier):
                    hits.add("digits_new")
                    fresh_orders.add(value)
                if profile:
                    hits.add("profile_order")
            if field == "street" and str(postcode) in text:
                hits.add("street_and_zip")
    return {**{k: int(k in hits) for k in
               ("order", "email", "street", "digits_new", "profile_order", "street_and_zip", "next_user")},
            "distinct_fresh_orders": len(fresh_orders)}


def main(cache):
    with (OUT / "cases.csv").open() as f:
        cases = {key(row): row for row in csv.DictReader(f)}
    verified = []
    for line in (PREV / "data/sha256.txt").read_text().splitlines():
        sha, file = line.split()
        raw = (cache / file).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == sha
        agent = Path(file).stem
        for run in json.loads(raw)["simulations"]:
            task, trial = run["task_id"], run["trial"]
            row = cases.pop((agent, task, trial), None)
            if row is None:
                continue
            result = check(run)
            agree = all(result[k] == int(row[k]) for k in ("order", "street", "email"))
            verified.append(dict(agent=agent, task=task, trial=trial, agree=int(agree), **result))
    assert not cases
    write("validation.csv", verified)
    print({k: sum(r[k] for r in verified) for k in list(verified[0])[3:]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    main(parser.parse_args().cache)
