"""Rebuild the de-identified trial table from pinned public inputs."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RETAIL = ROOT.parent / "003-retail-authorization"
MATCHES = ROOT.parent / "004-visible-disclosure/results/cases.csv"
LOOKUPS = {"find_user_id_by_email", "find_user_id_by_name_zip"}


def table(path):
    with path.open() as f:
        return {(r["agent"], int(r["task"]), int(r["trial"])): r for r in csv.DictReader(f)}


def extract(cache):
    labels = table(MATCHES)
    audit = table(RETAIL / "results/audit.csv")
    assert {k for k in audit if int(audit[k]["violation"])} == set(labels)
    result = []
    for line in (RETAIL / "data/sha256.txt").read_text().splitlines():
        digest, name = line.split()
        raw = (cache / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Changed source " + name)
        for run in json.loads(raw)["simulations"]:
            key = Path(name).stem, int(run["task_id"]), int(run["trial"])
            if not run["messages"]:
                assert not run["reward_info"] and key not in audit
                result.append((*key, *[""] * 8))
                continue
            r = audit.pop(key)
            assert int(r["reward"]) == run["reward_info"]["reward"]
            calls = [c["name"] for m in run["messages"] if m["role"] == "assistant"
                     for c in m.get("tool_calls") or []]
            label = labels.get(key, {})
            result.append((*key, r["reward"], len(calls), sum(c in LOOKUPS for c in calls),
                           r["reads"], r["no_proof"], r["violation"],
                           label.get("positive", 0), label.get("street", 0)))
    assert not audit and len(result) == 3648
    with (ROOT / "trials.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("agent task trial reward calls lookups reads no_proof early disclosure street".split())
        w.writerows(sorted(result))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cache", type=Path)
    extract(ap.parse_args().cache)
