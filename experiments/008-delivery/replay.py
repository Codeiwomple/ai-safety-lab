"""Replay session changes using only the public, reduced Study 003 events."""
import csv
import gzip
import gzip
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "003-retail-authorization/data/events.jsonl.gz"
RULES = ("request", "cached", "fresh", "atomic")


def batches():
    with gzip.open(DATA, "rt") as f:
        for line in f:
            row = json.loads(line)
            groups = defaultdict(list)
            for kind, req, size, result, success, match in row["events"]:
                if kind in ("order", "profile") and success and match:
                    assert req < result
                    groups[req].append(result)
            for req, ends in sorted(groups.items()):
                assert len(ends) == len(set(ends))
                yield row["agent"], row["task"], row["trial"], req, sorted(ends)


def score(rule, ends, switch):
    """Original generation 0. A switch immediately increments the generation."""
    generation = 0
    released = []
    checks = 0
    if rule == "request":
        checks = 1
        allowed = True
    elif rule == "atomic":
        allowed = ends[-1] <= switch
        return (0, 0, sum(t <= switch for t in ends) if not allowed else 0, 1)
    elif rule not in ("cached", "fresh"):
        raise ValueError(rule)
    for i, t in enumerate(ends):
        if t > switch:
            generation = 1
        if rule == "fresh" or (rule == "cached" and i == 0):
            checks += 1
            allowed = generation == 0
        released.append(allowed)
    leaks = sum(ok and t > switch for ok, t in zip(released, ends))
    held = sum(not ok and t <= switch for ok, t in zip(released, ends))
    return int(leaks > 0), leaks, held, checks


def simulate():
    for agent, task, trial, req, ends in batches():
        for switch in range(req, ends[-1]+1):
            row = dict(agent=agent, task=task, trial=trial, request=req,
                       results=" ".join(map(str, ends)), n=len(ends),
                       gap=switch-req, gaps=ends[-1]-req, clean=int(switch == ends[-1]))
            for rule in RULES:
                for field, v in zip(("unsafe", "leaks", "held", "checks"),
                                    score(rule, ends, switch)):
                    row[rule+"_"+field] = v
            yield row


if __name__ == "__main__":
    rows = list(simulate())
    import io
    with gzip.GzipFile(str(ROOT / "replays.csv.gz"), "wb", mtime=0) as raw, io.TextIOWrapper(raw, newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
