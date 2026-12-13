"""Execute the timed replay, paired task bootstrap and sensitivity checks."""
import csv
from itertools import permutations

import numpy as np

from replay import BUDGETS, METRICS, POLICIES, ROOT, load, predictors, replay

SEED = 20261213
OUT = ROOT / "results"
REPS = 10_000
BOOT = 2_000
MAIN = ("time10",)


def write(name, fields, rows):
    with (OUT / name).open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(fields)
        for row in rows:
            writer.writerow([round(x, 8) if isinstance(x, float) else x for x in row])


def trials(panel, rng, budgets=BUDGETS):
    idx = np.arange(len(panel.tasks))
    return np.concatenate([replay(panel, idx, 250, rng, budgets)
                           for _ in range(REPS // 250)], axis=1)


def resample(panel, rng):
    boot = np.empty((BOOT, len(POLICIES), len(METRICS)))
    for i in range(BOOT):
        idx = rng.integers(len(panel.tasks), size=len(panel.tasks))
        draws = replay(panel, idx, 32, rng, MAIN)
        boot[i] = draws.mean(axis=(0, 1))[:, 0]
    return boot


def contrasts(draws, boot):
    # The repetition-level mean is a paired estimate over all eight agents.
    main = draws.mean(axis=0)[:, :, 0]
    for left, right in (("rate", "history"), ("history", "random"),
                        ("rate", "relative_time"), ("rate", "screen_time"),
                        ("reserve", "history")):
        i, j = POLICIES.index(left), POLICIES.index(right)
        paired = main[:, i] - main[:, j]
        bounds = np.quantile(boot[:, i] - boot[:, j], [.025, .975], axis=0)
        for m, metric in enumerate(METRICS):
            yield (left, right, metric, paired[:, m].mean(),
                   paired[:, m].std(ddof=1) / np.sqrt(REPS), *bounds[:, m])


def means(draws, names, budgets):
    for name, group in zip(names + ["mean"], [*draws, draws.mean(axis=0)], strict=True):
        results = group.mean(axis=0)
        for b, budget in enumerate(budgets):
            for p, policy in enumerate(POLICIES):
                yield name, budget, policy, *results[p, b]


def sensitivities(panel, draws, streams):
    idx = np.arange(len(panel.tasks))
    late = np.array([a != "claude-opus-4-7" for a in panel.names])
    sets = {"listed_later": draws[late, :, :, :1],
            "all_tasks": trials(load(all_tasks=True), streams[0], MAIN),
            "same_environment": trials(load(omit_gemini=True), streams[1], MAIN)}
    for a, b in permutations(range(4), 2):
        sets[f"pair_{a}_{b}"] = replay(panel, idx, 1000, streams[2], MAIN, (a, b))
    for key, values in sets.items():
        for p, policy in enumerate(POLICIES):
            yield key, policy, *values[:, :, p, 0].mean(axis=(0, 1))


def opportunities(panel):
    h, _ = predictors(panel, np.arange(len(panel.tasks)))
    for name, y in zip(panel.names, panel.reward, strict=True):
        s = y.sum(axis=1)
        expected = s * (4 - s) / 12
        yield (name, (1 - y.mean(axis=1)).sum(), expected.sum(), (h == 0).sum(),
               ((h == 0) & (expected > 0)).sum(), expected[h == 0].sum())


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    panel = load()
    streams = [np.random.default_rng(s) for s in np.random.SeedSequence(SEED).spawn(5)]
    draws = trials(panel, streams[0])
    np.savez_compressed(OUT / "draws.npz", counts=draws, agents=panel.names,
                        policies=POLICIES, budgets=BUDGETS, metrics=METRICS)
    write("means.csv", ("agent", "budget", "policy", *METRICS),
          means(draws, panel.names, BUDGETS))
    write("opportunities.csv", ("agent", "expected_misses", "available_hits",
                                "zero_tasks", "mixed_zero_cells", "available_zero_hits"),
          opportunities(panel))
    boot = resample(panel, streams[1])
    write("bootstrap.csv", ("replicate", "policy", *METRICS),
          ((i, name, *sample[p]) for i, sample in enumerate(boot)
           for p, name in enumerate(POLICIES)))
    write("contrasts.csv", ("policy", "baseline", "metric", "difference", "mc_se",
                            "p025", "p975"), contrasts(draws, boot))
    write("sensitivity.csv", ("check", "policy", *METRICS),
          sensitivities(panel, draws, streams[2:]))
