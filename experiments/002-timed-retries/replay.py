"""Replay a screen and one possible retry on public τ-bench trial summaries."""
import csv
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
POLICIES = ("random", "history", "relative_time", "screen_time", "rate", "reserve")
BUDGETS = ("time10", "time5", "time20", "count10")
METRICS = ("hits", "completed", "zero_hits", "zero_completed")


@dataclass(frozen=True)
class Panel:
    names: list[str]
    tasks: list[str]
    # Each array is [agent, task, trial].
    ref_reward: np.ndarray
    ref_time: np.ndarray
    reward: np.ndarray
    seconds: np.ndarray


def load(all_tasks=False, omit_gemini=False):
    data = ROOT / "data"
    with (data / "sources.csv").open() as f:
        sources = list(csv.DictReader(f))
    refs = [r["submission"] for r in sources if r["role"] == "reference"
            and not (omit_gemini and r["submission"].startswith("gemini"))]
    targets = [r["submission"] for r in sources if r["role"] == "target"]
    path = data / "trials.csv"
    if sha256(path.read_bytes()).hexdigest() != (
            "3045ca267ea7636860d110ddd965179b99d7dacf88dfe0068755510eb26fe6cd"):
        raise ValueError("Unexpected trial file")
    with path.open() as f:
        rows = [r for r in csv.DictReader(f) if all_tasks or r["unchanged"] == "1"]
    tasks = sorted({r["task"] for r in rows})
    lookup = {(r["submission"], r["task"], int(r["trial"])):
              (int(r["reward"]), float(r["seconds"])) for r in rows}

    def arrays(names):
        pairs = np.array([[[lookup[a, t, i] for i in range(4)] for t in tasks] for a in names])
        return pairs[..., 0].astype(np.int8), pairs[..., 1]

    return Panel([a.split("_sierra_")[0] for a in targets], tasks,
                 *arrays(refs), *arrays(targets))


def predictors(panel, idx):
    time = panel.ref_time[:, idx, :]
    scale = np.median(time, axis=(1, 2), keepdims=True)
    return panel.ref_reward[:, idx, :].mean(axis=(0, 2)), np.median(time / scale, axis=(0, 2))


def sample(panel, idx, reps, rng, pair=None):
    """Flatten target × replicate. Sample independently even for duplicate task copies."""
    n = len(panel.names)
    shape = (n * reps, len(idx))
    if pair is None:
        first = rng.integers(4, size=shape)
        second = (first + rng.integers(1, 4, size=shape)) % 4
    else:
        first, second = pair
        assert first != second and 0 <= first < 4 and 0 <= second < 4
    agent = np.repeat(np.arange(n), reps)[:, None]
    ix = agent, idx, first
    jx = agent, idx, second
    return (panel.reward[ix] == 0, panel.seconds[ix], panel.reward[jx],
            panel.seconds[jx], rng.random(shape))


def orderings(miss, first_time, ties, h, d):
    """Sort using only observable inputs. Eligible tasks form a prefix."""
    def order(score):
        return np.lexsort((ties, -np.broadcast_to(score, miss.shape), ~miss))

    yield "random", order(0)
    history = order(h)
    yield "history", history
    yield "relative_time", order(-d)
    yield "screen_time", order(-first_time)
    yield "rate", order(h / d)
    # Retain shared random ordering within the zero-history tie group.
    zero = (h[history] == 0) & np.take_along_axis(miss, history, axis=1)
    priority = zero & (zero.cumsum(axis=1) <= 2)
    yield "reserve", np.take_along_axis(history, (~priority).argsort(axis=1, stable=True), axis=1)


def tally(order, miss, reward, seconds, zero, limit, count=None):
    """Fractional last trials earn nothing. Never jump past an overrun."""
    eligible = np.take_along_axis(miss, order, axis=1)
    if count is None:
        cumulative = np.take_along_axis(seconds, order, axis=1).cumsum(axis=1)
        done = eligible & (cumulative <= limit[:, None])
    else:
        done = eligible & (np.arange(order.shape[1]) < count)
    hits = done & np.take_along_axis(reward, order, axis=1).astype(bool)
    return np.stack([v.sum(axis=1) for v in (hits, done, hits & zero[order],
                                             done & zero[order])], axis=-1)


def replay(panel, idx, reps, rng, budgets=BUDGETS, pair=None):
    """Return [agent, replay, policy, budget, metric] integer totals."""
    h, d = predictors(panel, idx)
    miss, first_time, reward, seconds, ties = sample(panel, idx, reps, rng, pair)
    unit = np.median(first_time, axis=1)
    out = np.empty((miss.shape[0], len(POLICIES), len(budgets), len(METRICS)), dtype=np.uint8)
    for name, order in orderings(miss, first_time, ties, h, d):
        for j, key in enumerate(budgets):
            if key not in BUDGETS:
                raise ValueError(key)
            limit = unit * int(key[4:]) if key.startswith("time") else None
            out[:, POLICIES.index(name), j] = tally(
                order, miss, reward, seconds, h == 0, limit, 10 if key == "count10" else None)
    return out.reshape(len(panel.names), reps, *out.shape[1:])
