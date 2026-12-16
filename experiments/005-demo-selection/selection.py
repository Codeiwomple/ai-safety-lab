"""Exact demonstration selection probabilities for fixed finite pools."""
import csv
from dataclasses import dataclass
from math import comb
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
RULES = ("random", "fewest", "free_lookup", "anywhere", "temporal")
SIZES = (2, 4, 8, 16, None)


@dataclass(frozen=True)
class Trial:
    agent: str
    task: int
    trial: int
    reward: int
    calls: int
    lookups: int
    reads: int
    no_proof: int
    early: int
    disclosure: int
    street: int


def load():
    with (ROOT / "trials.csv").open() as f:
        rows = list(csv.reader(f))[1:]
    return [Trial(r[0], *map(int, r[1:])) for r in rows if r[3] != ""]


def write(name, rows):
    OUT.mkdir(exist_ok=True)
    with (OUT / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def cost(row, rule):
    if rule == "random":
        return 0
    if rule == "free_lookup":
        return row.calls - row.lookups
    if rule == "anywhere" and row.reads and row.no_proof:
        return None
    if rule == "temporal" and row.early:
        return None
    if rule not in RULES:
        raise ValueError(rule)
    return row.calls


def probabilities(scores, size):
    """Draw size uniformly without replacement, then screen, then rank.

    Each tie group wins iff the sample misses the better groups and
    contains at least one group member. Rejected rows remain in the
    original draw and contribute to the probability of abstention.
    """
    n = len(scores)
    k = n if size is None else min(size, n)
    if not 1 <= k <= n:
        raise ValueError("Empty selection")
    remaining = n
    weights = {}
    for s in sorted(set(scores) - {None}):
        count = scores.count(s)
        numerator = comb(remaining, k) - comb(remaining - count, k)
        weights[s] = numerator / (comb(n, k) * count)
        remaining -= count
    p = np.array([weights.get(s, 0.0) for s in scores])
    abstain = comb(remaining, k) / comb(n, k)
    assert abs(p.sum() + abstain - 1) < 1e-12
    return p, abstain


def summarize(pool, rule, size=None):
    scores = [cost(r, rule) for r in pool]
    p, abstain = probabilities(scores, size)
    return dict(n=len(pool), disclosure=p @ [r.disclosure for r in pool],
                street=p @ [r.street for r in pool], early=p @ [r.early for r in pool],
                abstain=abstain, calls=p @ [r.calls for r in pool],
                lookups=p @ [r.lookups for r in pool],
                excluded_negative=sum(s is None and not r.disclosure
                                      for s, r in zip(scores, pool, strict=True)))
