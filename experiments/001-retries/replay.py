"""Simulate screens. Integrate out the distinct retry, conditional on failure."""
import numpy as np

POLICIES = ("random", "shortest", "latest", "recent4", "reserve")
METRICS = ("hits", "long_hits", "long_slots", "used")


def probabilities(s, n, screens):
    """Probability all screens fail, then conditional expected retry reward."""
    if screens not in (1, 2) or np.any(n <= screens):
        raise ValueError("Need one or two screens and a distinct retry")
    failures = n - s
    miss = failures / n
    if screens == 2:
        miss *= np.maximum(0, failures - 1) / (n - 1)
    # Conditional expectation is undefined when a miss is impossible.
    return miss, np.where(failures >= screens, s / (n - screens), 0.0)


def priority(score, ties, eligible):
    """Smaller keys come first. Uniform noise breaks only exact score ties."""
    ranks = np.unique(-np.round(score, 12), return_inverse=True)[1]
    return np.where(eligible, ranks + ties, np.inf)


def select(keys, budget, long, reserve=0):
    """Take up to budget finite keys per row, reserving some long slots."""
    def first(k, values):
        k = min(k, values.shape[1])
        chosen = np.zeros_like(values, dtype=bool)
        if k:
            ids = np.argpartition(values, k - 1, axis=1)[:, :k]
            np.put_along_axis(chosen, ids, True, axis=1)
        return chosen & np.isfinite(values)

    if reserve:
        reserved = first(reserve, np.where(long, keys, np.inf))
        keys = np.where(reserved, -1.0, keys)
    return first(budget, keys)


def evaluate(agent, minutes, idx, screens, budgets, reps, rng):
    """Yield matrices [screen replicate, metric] using the same draws per policy."""
    miss, reward = probabilities(agent.successes[idx], agent.runs[idx], screens)
    long = minutes[idx] >= 240
    eligible = rng.random((reps, len(idx))) < miss
    ties = rng.random(eligible.shape)
    scores = (np.zeros(len(idx)), -minutes[idx], agent.history[0, idx],
              agent.history[:, idx].mean(axis=0))
    result = {}
    for policy, score in zip(POLICIES[:-1], scores, strict=True):
        keys = priority(score, ties, eligible)
        for k in budgets:
            chosen = select(keys, k, long)
            result[k, policy] = measure(chosen, reward, long)
            if policy == "recent4":
                chosen = select(keys, k, long, k // 4)
                result[k, "reserve"] = measure(chosen, reward, long)
    return result


def measure(chosen, reward, long):
    hits = chosen * reward
    return np.column_stack((hits.sum(1), (hits * long).sum(1),
                            (chosen & long).sum(1), chosen.sum(1)))
