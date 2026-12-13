"""Post-plan test: can cheap exploration protect a two-attempt reserve?"""
import numpy as np

from replay import load, predictors, sample
from run import write

POLICIES = ("history", "lottery", "short_screen", "short_prior")
METRICS = ("hits", "zero_hits", "zero_completed", "reserve_time", "reserved_hits_uncensored")


def one_batch(panel, idx, reps, rng, contributions=False):
    h, d = predictors(panel, idx)
    miss, first, y, seconds, ties = sample(panel, idx, reps, rng)
    unit = np.median(first, axis=1)
    zero_miss = miss & (h == 0)
    outputs, by_task = [], []
    for name in POLICIES:
        reserve = np.zeros_like(miss)
        if name != "history":
            score = {"lottery": ties, "short_screen": first, "short_prior": d}[name]
            selected = np.lexsort((ties, np.broadcast_to(score, miss.shape), ~zero_miss))[:, :2]
            np.put_along_axis(reserve, selected, True, axis=1)
            reserve &= zero_miss
        # Give each reserved task priority, keeping the exploration order.
        # Only the reserve can be interrupted before the first regular task.
        key = -np.broadcast_to(h, miss.shape).copy()
        if name != "history":
            # Sort the reserved tasks separately by their own measure.
            key = np.where(reserve, score, key)
        order = np.lexsort((ties, key, ~reserve, ~miss))

        def sorted_rows(x):
            return np.take_along_axis(x, order, axis=1)

        elapsed = sorted_rows(seconds).cumsum(axis=1)
        done = sorted_rows(miss) & (elapsed <= (10 * unit[:, None]))
        hits = done & sorted_rows(y).astype(bool)
        zero = h[order] == 0
        used = np.minimum((reserve * seconds).sum(axis=1) / unit, 10)
        # The final diagnostic removes time censoring of the reserved pair.
        metrics = np.stack((hits.sum(1), (hits & zero).sum(1), (done & zero).sum(1),
                            used, (reserve * y).sum(1)), axis=-1)
        outputs.append(metrics.reshape(len(panel.names), reps, -1))
        if contributions:
            original = np.zeros_like(miss)
            np.put_along_axis(original, order, hits & zero, axis=1)
            by_task.append(original.mean(axis=0))
    return np.stack(outputs, axis=2), np.array(by_task)


def main():
    panel = load()
    idx = np.arange(len(panel.tasks))
    point, resample = [np.random.default_rng(s) for s in np.random.SeedSequence(20261214).spawn(2)]
    batches = [one_batch(panel, idx, 250, point, True) for _ in range(40)]
    scores = np.concatenate([b[0] for b in batches], axis=1)
    by_task = np.mean([b[1] for b in batches], axis=0)
    boot = np.empty((2000, len(POLICIES), len(METRICS)))
    for i in range(len(boot)):
        tasks = resample.integers(len(idx), size=len(idx))
        boot[i] = one_batch(panel, tasks, 32, resample)[0].mean(axis=(0, 1))
    write("exploration.csv", ("agent", "policy", *METRICS),
          ((name, p, *values[j]) for name, values in
           zip(panel.names + ["mean"], [*scores.mean(1), scores.mean(axis=(0, 1))], strict=True)
           for j, p in enumerate(POLICIES)))
    write("exploration_tasks.csv", ("task", *POLICIES),
          ((panel.tasks[i], *by_task[:, i]) for i in idx if by_task[:, i].any()))
    write("exploration_bootstrap.csv", ("replicate", "policy", *METRICS),
          ((i, p, *b[j]) for i, b in enumerate(boot) for j, p in enumerate(POLICIES)))
    rows = []
    for left, right in ((2, 1), (2, 0), (3, 1), (2, 3)):
        paired = (scores[:, :, left] - scores[:, :, right]).mean(axis=0)
        bounds = np.quantile(boot[:, left] - boot[:, right], [.025, .975], axis=0)
        for m, metric in enumerate(METRICS):
            rows.append((POLICIES[left], POLICIES[right], metric, paired[:, m].mean(),
                         paired[:, m].std(ddof=1) / np.sqrt(len(paired)), *bounds[:, m]))
    write("exploration_contrasts.csv", ("policy", "baseline", "metric", "difference",
                                        "mc_se", "p025", "p975"), rows)


if __name__ == "__main__":
    main()
