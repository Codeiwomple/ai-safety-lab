"""Exploratory follow-up. Count recoveries on tasks with zero recent successes."""
import numpy as np

from panel import load
from replay import priority, select
from run import write


def audit(tasks, panel):
    rng = np.random.default_rng(20261214)
    rows = []
    cells = []
    for agent in panel:
        s, n = agent.successes, agent.runs
        score = agent.history.mean(0)
        zero = score == 0
        reward = s / (n - 1)
        available = (1 - s / n) * reward
        for i in np.flatnonzero(zero & (available > 0)):
            cells.append((agent.name, tasks[i], int(s[i]), int(n[i]), available[i]))
        shape = (10000, len(tasks))
        eligible = rng.random(shape) < (1 - s / n)
        ties = rng.random(shape)
        ranked = priority(score, ties, eligible)
        for policy, keys, reserve in (("random", np.where(eligible, ties, np.inf), 0),
                                      ("recent4", ranked, 0), ("reserve_zero", ranked, 5)):
            weights = select(keys, 20, zero, reserve).mean(axis=0)
            hits = weights * reward
            rows.append((agent.name, policy, int(zero.sum()), available[zero].sum(),
                         weights[zero].sum(), hits[zero].sum(), hits.sum()))
    write("zero_history.csv", ("agent", "policy", "zero_tasks", "available_zero_hits",
                               "zero_slots", "zero_hits", "hits"), rows)
    write("zero_opportunities.csv", ("agent", "task", "successes", "runs",
                                     "expected_miss_then_hit"), cells)
    for i in range(3):
        print(rows[i][1], np.mean([r[2:] for r in rows[i::3]], axis=0))
    print(len(cells), "cells,", len({r[1] for r in cells}), "tasks,",
          len({r[1].split('/')[0] for r in cells}), "families")


if __name__ == "__main__":
    tasks, _, panel = load()
    audit(tasks, panel)
