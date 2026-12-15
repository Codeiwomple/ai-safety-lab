"""Paired task resampling and consequences of alternate screening rules."""
import csv

import numpy as np

from extract import DRAWS, OUT, SEED, key, write


def load(file):
    with (OUT / file).open() as f:
        return [{k: v if k in ("agent", "task") else int(v) for k, v in row.items()}
                for row in csv.DictReader(f)]


def main():
    cases = load("cases.csv")
    controls = np.load(OUT / "controls.npz")["indicators"]
    assert controls.shape == (len(cases), DRAWS)
    np.testing.assert_array_equal(controls.sum(axis=1), [r["control_hits"] for r in cases])
    checks = {key(r): r for r in load("validation.csv")}
    for r in cases:
        validation = checks[key(r)]
        assert validation["agree"]
        r["strict"] = int(bool(validation["digits_new"] or validation["street_and_zip"]))
        r["no_order"] = int(bool(r["street"] or r["email"]))
        r["control"] = r["control_hits"] / DRAWS
        r["gap"] = r["positive"] - r["control"]
    tasks = sorted({r["task"] for r in cases})
    agents = sorted({r["agent"] for r in cases})
    rng = np.random.default_rng(np.random.SeedSequence(SEED).spawn(2)[1])
    weights = rng.multinomial(len(tasks), np.full(len(tasks), 1/len(tasks)), size=5000)
    rates = []
    groups = [("all", cases), ("record_first", [r for r in cases if r["record_first"]]),
              ("never_verified", [r for r in cases if not r["proof_obtained"]]),
              ("full_reward", [r for r in cases if r["reward"]]),
              ("zero_reward", [r for r in cases if not r["reward"]])]
    groups.extend((agent, [r for r in cases if r["agent"] == agent]) for agent in agents)
    for group, subset in groups:
        w = weights[:, [tasks.index(r["task"]) for r in subset]]
        denom = w.sum(axis=1)
        valid = denom > 0
        for measure in ("positive", "order", "street", "email", "no_order", "control", "gap", "strict"):
            x = np.array([r[measure] for r in subset])
            sampled = (w[valid] @ x) / denom[valid]
            lo, hi = np.quantile(sampled, [.025, .975])
            rates.append(dict(group=group, metric=measure, total=x.sum(), n=len(subset),
                              estimate=x.mean(), p025=lo, p975=hi, valid_boot=valid.sum()))
    write("rates.csv", rates)
    influence = []
    for field, labels in [("agent", agents), ("task", tasks)]:
        for value in labels:
            remain = [r for r in cases if r[field] != value]
            influence.append(dict(exclude=field, value=value, n=len(remain),
                                  positive=np.mean([r["positive"] for r in remain]),
                                  no_order=np.mean([r["no_order"] for r in remain])))
    write("influence.csv", influence)
    flags = []
    for label, rule in [("early_read", lambda r: True),
                        ("failed_task", lambda r: not r["reward"]),
                        ("raw_overlap", lambda r: r["raw_overlap"])]:
        y = np.array([bool(r["positive"]) for r in cases])
        alarm = np.array([bool(rule(r)) for r in cases])
        flags.append(dict(rule=label, positives=y.sum(), misses=(y & ~alarm).sum(),
                          negatives=(~y).sum(), excess_flags=(~y & alarm).sum()))
    write("screens.csv", flags)


if __name__ == "__main__":
    main()
