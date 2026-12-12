"""Read the pinned METR aggregate data and construct release-ordered panels."""
import hashlib
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent
DIGEST = "4f85fbf03cbf8b43af102ff17db6bbb4963b3c98784e90f81fb71a146cf26b07"


@dataclass(frozen=True)
class Target:
    name: str
    released: date
    references: tuple[str, ...]
    successes: np.ndarray
    runs: np.ndarray
    history: np.ndarray  # newest first, columns aligned to task IDs


def load():
    raw = (ROOT / "data/task_results_1_1.yaml").read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Source differs from planned snapshot")
    agents = yaml.safe_load(raw)["agents"]
    dates = {name: a["release_date"] for name, a in agents.items()}
    ordered = sorted(dates, key=lambda a: (dates[a], a))
    targets = [a for a in ordered if dates[a] >= date(2025, 11, 1)]
    refs = {}
    for a in targets:
        older = [b for b in ordered if dates[b] < dates[a]]
        refs[a] = tuple(sorted(older, key=lambda b: (-dates[b].toordinal(), b))[:4])

    counts = {}
    durations = None
    for name in sorted(set(targets).union(*refs.values())):
        rows = sorted(agents[name]["tasks"], key=lambda row: row["task_id"])
        times = {row["task_id"]: row["human_minutes"] for row in rows}
        if len(times) != 228 or len(rows) != len(times) or min(times.values()) <= 0:
            raise ValueError(f"Bad task coverage for {name}")
        if durations is not None and durations != times:
            raise ValueError(f"Inconsistent task definitions for {name}")
        durations = times
        s = np.array([row["n_successes"] for row in rows])
        n = np.array([row["n_runs"] for row in rows])
        if (s.dtype.kind != "i" or n.dtype.kind != "i"
                or np.any((s < 0) | (s > n) | (n < 3))):
            raise ValueError(f"Invalid counts for {name}")
        counts[name] = s, n

    panel = []
    for a in targets:
        history = np.stack([counts[b][0] / counts[b][1] for b in refs[a]])
        panel.append(Target(a, dates[a], refs[a], *counts[a], history))
    return list(durations), np.array(list(durations.values())), panel


if __name__ == "__main__":
    tasks, minutes, agents = load()
    print(len(tasks), "tasks,", (minutes >= 240).sum(), "long")
    for agent in agents:
        print(agent.released, agent.name, agent.references)
