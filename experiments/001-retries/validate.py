"""Post-plan checks: exact marginal selection and matched duration quotas."""
import numpy as np
from numpy.polynomial.legendre import leggauss

from panel import load
from replay import priority, select
from run import OUT, write

K = 20


def advance(pmf, q):
    """Add a Bernoulli event with probability q, dropping totals >= K."""
    shifted = np.zeros_like(pmf)
    shifted[..., 1:] = pmf[..., :-1]
    return (1 - q) * pmf + q * shifted


def inclusion(score, miss, k=K):
    """Exact (up to floating point) inclusion probability with random ties.

    For a focal task with tie key u, each of its tied competitors j beats
    it independently with probability u * miss[j]. The probability of
    fewer than k competitors beating it is polynomial of degree at most
    group size minus one. Gauss-Legendre integrates it over uniform u.
    """
    score = np.round(score, 12)
    out = np.zeros(len(score))
    better = np.zeros(k)
    better[0] = 1
    for value in np.unique(score)[::-1]:
        group = np.flatnonzero(score == value)
        u, w = leggauss((len(group) + 1) // 2)
        for i in group:
            pmf = np.broadcast_to(better, (len(u), k))
            for j in group:
                if i != j:
                    pmf = advance(pmf, (u[:, None] + 1) * miss[j] / 2)
            out[i] = miss[i] * (w @ pmf.sum(axis=1)) / 2
        for i in group:
            better = advance(better, miss[i])
    return out


def exact(panel, minutes):
    draws = np.load(OUT / "main.npz")
    rows = []
    for a, agent in enumerate(panel):
        s, n = agent.successes, agent.runs
        miss = (n - s) / n
        for name, score in (("shortest", -minutes), ("recent4", agent.history.mean(0))):
            selected = inclusion(score, miss)
            expected = selected * s / (n - 1)
            p = list(draws["policies"]).index(name)
            scores = draws["scores"][a, p, :, 0].astype(float)
            error = scores.mean() - expected.sum()
            se = scores.std(ddof=1) / np.sqrt(len(scores))
            rows.append((agent.name, name, expected.sum(), expected[minutes >= 240].sum(),
                         selected.sum(), error, se))
            if abs(error) > 5 * se + 1e-6:
                raise ArithmeticError(rows[-1])
    write("exact.csv", ("agent", "policy", "hits", "long_hits", "used",
                        "simulation_minus_exact", "mc_se"), rows)


def match(keys, original, long):
    """Retain the original number of selections in each stratum, rerank within."""
    chosen = np.zeros_like(original)
    for mask in (long, ~long):
        take = original[:, mask].sum(axis=1, keepdims=True)
        order = keys[:, mask].argsort(axis=1)
        rank = order.argsort(axis=1)
        chosen[:, mask] = rank < take
        assert np.all(np.isfinite(keys[chosen]))
    return chosen


def crossover(panel, minutes):
    rng = np.random.default_rng(20261213)
    long = minutes >= 240
    rows = []
    for agent in panel:
        s, n = agent.successes, agent.runs
        reward = s / (n - 1)
        history = agent.history.mean(0)
        unseen = history == 0
        shape = (10000, len(minutes))
        eligible = rng.random(shape) < (n - s) / n
        ties = rng.random(shape)
        keys = {p: priority(score, ties, eligible)
                for p, score in (("shortest", -minutes), ("recent4", history))}
        for quota, key in keys.items():
            original = select(key, K, long)
            for rank, ranking in keys.items():
                selected = match(ranking, original, long)
                if quota == rank:
                    np.testing.assert_array_equal(selected, original)
                weights = selected.mean(axis=0)
                hits = weights * reward
                rows.append((agent.name, quota, rank, weights[long].sum(), hits.sum(),
                             hits[long].sum(), hits[unseen].sum(),
                             (eligible.mean(0) * reward)[unseen].sum()))
    write("crossover.csv", ("agent", "quota_from", "rank_by", "long_slots", "hits",
                            "long_hits", "no_prior_hits", "available_no_prior_hits"), rows)
    for i in range(4):
        print(*rows[i][1:3], np.mean([r[3:] for r in rows[i::4]], axis=0))


if __name__ == "__main__":
    tasks, minutes, panel = load()
    exact(panel, minutes)
    crossover(panel, minutes)
