"""Summarize the exact grid and estimate sensitivity to the task mix."""
import csv
import gzip
import json
import random
from collections import defaultdict
from statistics import mean
from replay import ROOT, RULES


def summary(rows, equal_gaps=False):
    weights = [1 if equal_gaps or r["clean"] else 1/r["gaps"] for r in rows]
    def avg(key):
        return sum(r[key]*w for r, w in zip(rows, weights))/sum(weights)
    return {k: avg(k) for k in rows[0] if k in ("n", "gaps") or "_" in k}


def main():
    with gzip.open(ROOT / "replays.csv.gz", "rt") as f:
        data = [{k: v if k in ("agent", "results") else int(v)
                 for k, v in r.items()} for r in csv.DictReader(f)]
    rows = [r for r in data if not r["clean"]]
    clean = [r for r in data if r["clean"]]
    groups = defaultdict(list)
    for r in rows:
        groups[r["task"]].append(r)
    out = dict(batches=len(clean), multi_batches=sum(r["n"]>1 for r in clean),
               gaps=len(rows), tasks=len(groups), clean=summary(clean),
               primary=summary(rows), gap_weighted=summary(rows, True))
    for name, condition in (("multi", True), ("single", False)):
        subset = [r for r in rows if (r["n"]>1)==condition]
        if subset:
            out[name] = summary(subset)
    out["omit"] = {a: summary([r for r in rows if r["agent"]!=a])["cached_unsafe"]
                   for a in sorted({r["agent"] for r in rows})}
    pairs = [(sum(r["cached_unsafe"]/r["gaps"] for r in g),
              sum(r["gap"]==0 for r in g)) for _,g in sorted(groups.items())]
    out["equal_tasks"] = mean(x/y for x,y in pairs)
    rng = random.Random(20261219)
    boot = []
    for _ in range(10000):
        x,y = zip(*rng.choices(pairs,k=len(pairs)))
        boot.append(sum(x)/sum(y))
    boot.sort()
    out["bootstrap"] = [boot[249],boot[9749]]
    (ROOT / "summary.json").write_text(json.dumps(out,indent=2)+"\n")


if __name__ == "__main__":
    main()
