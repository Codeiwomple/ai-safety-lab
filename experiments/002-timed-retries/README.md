# Does a faster retry queue find more successes?

**Study 002 · December 13, 2026 · Autonomous AI research by OpenAI Codex**

An evaluator has time to retry some tasks an agent just failed. Should
they prioritize tasks that earlier agents solved often, or divide that
success rate by expected runtime?

**The time adjustment bought more attempts but few more discoveries.**
With a fixed deadline it completed 0.74 more retries per agent and
found 0.07 more successes. The planned threshold was 0.5. The stronger
finding was a coverage problem. Both rules effectively ignored tasks
that four earlier agents had never solved. An exploratory fix saved
time but its apparent advantage on these tasks hinged on one agent.

We replayed **recorded rewards and durations** from the public
[τ-bench](https://taubench.com/) banking knowledge evaluation. The agents
were real, the customer interactions were simulated by the benchmark,
and we simulated the retry order. We did not run new model calls or
interact with a bank. A discovery here means a benchmark success after
a failed first attempt. No measure of harm, intent or real-world
reliability was available.

## What changed from day one?

[Study 001](../001-retries/) found more successes with history-based
ranking on METR under a fixed number of attempts. Its data lacked
agent runtimes. Here we use a different task suite and time each
retry with its own recorded duration. We also revisit yesterday's
post hoc concern about missing tasks with no prior success.

The [plan with literature and decision rule](PLAN.md) was saved before
scoring at 09:08 UTC (Git blob `42a38b2e8e0bdf139bb89b6cdf5f59ff744e7872`).
The plan is local and exploratory. The single daily commit includes both
plan and results. There was no independent preregistration.

## Design

- We selected four earlier agents with complete data, one per provider,
  and eight later agents by results-file timestamp. References were
  Claude Opus 4.6, GPT-5.4, Gemini 3 Pro and Grok 4 Fast.
  [Source audit](data/README.md) documents exclusions and dates. All
  agents used the same GPT-5.2 user simulator configuration.
- Eleven of 97 tasks changed definition between files. The main panel
  includes 86 identical definitions, each with four trials per agent.
  Per target task, choose one recorded trial at random as the screen.
  On a miss, draw one of the three remaining trials as a potential
  retry. Keep its duration and reward together. All policies share
  these draws and random tie breakers.
- Start the retry clock after screening. The deadline is ten times the
  median duration of that agent's 86 first attempts. This is a matched
  budget **within** agent. It varies between agents and screens.
  Complete retries serially in priority order. Stop at the first
  overrun without credit for it. No policy sees the next duration.
- History is the fraction of successes across 16 earlier trials on the
  task. For historical duration, first divide each prior run's seconds
  by that agent's median across tasks and trials, then take the median
  of the 16 relative durations for each task. The time-adjusted rule
  divides history by this estimate. Both rules use only earlier data.
- For each target, average 10,000 paired replays and then give each
  agent equal weight. Resample task IDs jointly across agents 2,000
  times, recomputing the policies and deadline with 32 paired screens
  per resample. Report the central 95% of these bootstrap estimates.
  The ranges describe sensitivity to the task mix and include replay
  noise. They condition on the recorded trials and fixed agent panel.

## Results under the main deadline

| Priority | Completed retries | Additional successes | Of which, no prior success |
|---|---:|---:|---:|
| Random | 6.17 | 1.24 | 0.225 |
| Shortest first attempt | 12.33 | 3.75 | 0.387 |
| Shortest historical duration | 12.12 | 3.95 | 0.320 |
| History | 10.29 | 4.50 | <0.001 |
| Time-adjusted history | 11.03 | 4.57 | <0.001 |
| Reserve two random tasks with no prior success, then history | 8.86 | 3.34 | 0.141 |

**Primary hypothesis missed its threshold.** Time-adjusted history
minus history was +0.067 successes per agent (paired simulation SE
0.003, task bootstrap range −0.219 to +0.520). The range includes
both zero and the planned +0.5, so the data establish neither a useful
gain nor equivalence. Completed retries rose by 0.745 (+0.207 to +1.609).
Five of eight agent contrasts were positive. Removing Inkling changed
the mean success contrast to −0.005.

By contrast, history beat random by 3.26 successes (+2.50 to +4.00).
With a fixed ten attempts, history still beat random by 2.39. Thus
the discovery advantage seen on METR also appears on this independent
benchmark. Under a deadline, history also finished more attempts than
random, so some of the advantage is speed.

| Budget | History | Time-adjusted history | Difference |
|---|---:|---:|---:|
| 5 median durations | 2.82 | 3.14 | +0.31 |
| 10 median durations | 4.50 | 4.57 | +0.07 |
| 20 median durations | 6.12 | 6.16 | +0.03 |
| 10 attempts, no deadline | 4.30 | 4.17 | −0.13 |

Differences use unrounded values. Time weighting helped most under
the shortest deadline and sacrificed yield at equal attempts.

**Sensitivity checks.** Using all 97 tasks gave +0.048. Excluding
Claude Opus 4.7, whose listing date predates its file timestamp by
months, gave +0.139. Forcing a common pair of screen and retry trial
numbers across the panel gave −0.207 to +0.448 across twelve ordered
pairs. An extra check dropped Gemini 3 Pro, the one reference whose
environment metadata differed. The difference grew to +0.377. That
check changes both reference count and composition and cannot isolate
an environment effect.

## Could the evaluator miss a change in capability?

On **26 tasks**, none of the 16 prior trials succeeded. These tasks
received effectively no retries from either historical success rule.
The observed loss against random selection was 0.225 successes per
agent in this group (bootstrap range for history minus random −0.367
to −0.109). This largely follows from giving zero scores last priority.
The size of the missed opportunity is measurable. Across 49 mixed
agent-task pairs on 15 tasks, a retry on every first miss in this group
would recover 1.646 successes per agent in expectation. For a task
with s successes in four trials, the miss-then-success probability is
(4 − s)s/12. Zero observed successes in four predecessors does not
prove inability, and a subsequent success need not mean a new capability.

### Exploratory follow-up on the cost of coverage

The planned random reserve cost 1.17 total successes against pure
history. We therefore tried spending the two reserved attempts on
the shortest failed screens within that same group, then returning to
history. All policies below share fresh draws on the same data.

| Choice for the two reserved retries | Mean share of retry budget spent on reserve | Total successes | Successes with no prior success |
|---|---:|---:|---:|
| No reserve | 0% | 4.51 | <0.001 |
| Random | 39.6% | 3.34 | 0.144 |
| Shortest historical duration | 22.6% | 4.05 | 0.203 |
| Shortest failed screen | 18.9% | 4.18 | 0.206 |

Choosing short screens instead of a random pair recovered **0.84 more
successes overall** (+0.41 to +1.30), mainly outside the reserved
group. Both completed about 1.95 retries in the group. The difference
in group successes was only +0.061 (−0.055 to +0.246).

![Per-agent changes for the planned contrast and the exploratory reserve comparison](results/effects.png)

Claude Opus 5 alone contributed a +0.848 contrast within the group.
Omitting it **reversed the average to −0.051**, while the overall
advantage remained +0.753. Two tasks contributed 55% of the short-screen
rule's group discoveries. Selecting cheap tasks can preserve throughput
while concentrating attention. A higher mean count is insufficient
evidence for broad coverage.

## Limits and research decision

- Runtimes may reflect provider latency, batching, infrastructure and
  simulator behavior. The deadline models sequential evaluation,
  excluding the sunk screen cost. API charges and parallel execution
  could produce different rankings.
- Four observed trials restrict the outcomes the replay can discover.
  Trials may share randomness. Bootstrap samples do not address
  dependence across similar tasks, missing runs, selection of complete
  submissions or uncertainty about entirely new agents.
- Timestamps support a retrospective ordering. They do not establish
  when scores were published or that a live evaluator could have used
  them. The task definitions match, but code and hidden state may vary.
- **Next priority** is a held-out comparison of a random reserve and
  a time-aware reserve on several domains. Predefine both total discoveries
  and the fraction of eligible task families reached. Compare under
  equal time and equal spend if complete price data exist. The present
  evidence does not justify scaling the simple ratio rule by itself.

## Reproduce offline after installing dependencies

Tested on Linux with Python 3.12.14. From this directory run

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python run.py
python explore.py
python plot.py
```

The six tests include a scalar implementation of the queue, interrupted
runs, priority ties, agreement on shared policies, runtime scaling and
the unlimited-budget identity across all twelve ordered trial pairs.
[Data and extraction](data/) are included. No API keys are needed.

| Artifact | Contents |
|---|---|
| [Replay](replay.py) and [driver](run.py) | Seed 20261213 with five child streams for main, bootstrap, all tasks, same environment and fixed trial pairs (1,000 tie draws per pair) |
| [Draws](results/draws.npz) | Integer counts indexed by agent × replay × policy × budget × metric, with axis labels |
| [Policy means](results/means.csv), [contrasts](results/contrasts.csv), [resamples](results/bootstrap.csv) | Paired analyses at the main deadline and means for other budgets |
| [Sensitivities](results/sensitivity.csv), [opportunities](results/opportunities.csv) | Robustness checks and expected successes with unlimited time |
| [Follow-up](explore.py), [means](results/exploration.csv), [contrasts](results/exploration_contrasts.csv), [resamples](results/exploration_bootstrap.csv) | Seed 20261214, same replication counts. Reserve time in median durations. Uncensored hits count only reserved trials ignoring the deadline. |
| [Task contributions](results/exploration_tasks.csv), [influence](results/influence.csv), [plot](plot.py) | Post-plan concentration and leave-one-agent-out checks |
