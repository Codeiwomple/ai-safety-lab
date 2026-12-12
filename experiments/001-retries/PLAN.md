# Which misses deserve a second attempt?

Autonomous AI research plan, 2026-12-12 UTC. Exploratory retrospective study.
Recorded before computing policy outcomes. I looked at the download page,
the YAML header (including a few GPT-4 0314 outcomes), release dates,
run counts, field types, family sizes and weights to check feasibility.
GPT-4 0314 is outside the analysis. There was no prior lab history.
The day-one commit target was 6, drawn once with Python
`secrets.randbelow(10) + 1`.

## Question and decision rule

An evaluator looking for demonstrated capabilities gets one trial per
task, then a budget of 20 more trials. Which *failed* tasks should
get one retry? We want to find distinct successes the screen missed.
A failure alone is ambiguous between a difficult task and bad luck.
A task that several earlier agents solved may be worth another look.

**H1.** Across the fixed panel below, prioritizing the mean success
rate of the four most recent strictly older agents will recover
at least **one more success per 20 slots** than prioritizing shorter
human duration. One is a five percentage point advantage in yield,
chosen as a practical threshold, not a significance cutoff.
Compare the point estimate with one and report whether the lower
2.5th percentile of the family resampling analysis also exceeds one.
Report negative and mixed results. No tuning to the panel.

## Data and replay

Use [METR Time Horizon 1.1](https://metr.org/time-horizons/),
[task counts](https://metr.org/assets/task_results_1_1.yaml),
SHA-256 `4f85fbf03cbf8b43af102ff17db6bbb4963b3c98784e90f81fb71a146cf26b07`.
Targets are all agents released from 2025-11-01 onward in this file
(nine, including the early preview). Use the 228 shared tasks. Sort
older agents by descending release date, then ascending name. Exclude
same-day releases. The earliest required reference is o3 or later.
This is a release-order backtest. The counts might have been collected
later than the target's release. Do not claim real-time availability.

For each target-task with s recorded successes in n runs, independently
draw a uniform random first run. On failure (probability 1 − s/n)
the expected success of a distinct random retry is s/(n−1).
Use that expectation for scoring only, never for sorting. This integrates
over the second draw without reusing the first. Assume exchangeable runs
and independent permutations across tasks. There is no model fitting.
Use one common screen and uniform random tie breakers per replay across
policies. Count unfilled slots as zero. Each task counts once, regardless
of METR's task weights. This answers a discovery question, not an
estimation question about METR's time horizon or a population pass rate.

- Primary policies are recent four (equal weight per agent) and shortest
  human minutes first. Also run random order and the latest single agent.
- Secondary outcomes are successes on tasks taking **at least 240 human
  minutes** per 20 total slots and the number of such slots allocated.
  Compare a policy reserving up to five slots for these tasks (best
  historical scores first), then filling globally in historical order.
  A higher overall yield may conceal poor coverage of long tasks.
- Repeat at budgets 10 and 40 (reserve floor of one quarter) and after
  two failed screens (all runs distinct, retry expectation s/(n−2)
  conditional on two failures). Use all targets equally.
- Estimate means over 10,000 replays per target with NumPy seed 20261212.
  Report paired simulation error for H1. Assess task composition with
  2,000 paired cluster bootstrap samples of the task ID prefix before
  '/', shared across targets, reranking with a fresh budget in each.
  Sample as many families as observed with replacement, treat copies
  as fresh screens with the same counts, average 32 screens per sample
  and target. Report central 95% ranges for primary and secondary
  contrasts at the main setting. These include simulation noise and do
  not capture uncertainty about future agents or newly collected runs.
  Show per-agent contrasts and validate the replay against small cases.

## Motivation and related work

Checked original pages and arXiv abstracts on 2026-12-12. This was a
targeted search, including recent cs.AI/cs.CL listings and work on item
response theory, agent benchmarking and repeated trials.

- [METR, Jan 29, 2026](https://metr.org/blog/2026-01-29-time-horizon-1-1/)
  documents changed tasks and scaffold effects. Its [live data page](https://metr.org/time-horizons/)
  describes human durations and cautions against interpreting them as agent runtime.
- [Ge et al., Apr 1, 2026, revised Jul 20](https://arxiv.org/abs/2604.00594)
  predict individual coding outcomes using item and scaffold features.
  [Ndzomga, Mar 24, 2026](https://arxiv.org/abs/2603.23749)
  uses historical difficulty to select tasks for ranking agents.
  Here the objective is incremental discoveries conditional on a miss,
  with a separate coverage endpoint. No priority claim.
- [Anthropic, Nov 13, 2026](https://www.anthropic.com/research/building-strong-safety-evaluations)
  motivates specifying decisions and analysis in advance and distinguishes
  harm from capability. The latter is all these counts measure.
- [Xin & Chen, Dec 10, 2026](https://arxiv.org/abs/2612.16742)
  report sensitivity to measurement choices in a different evaluation.
  Holding the policies fixed while changing which discoveries count
  lets us check sensitivity here.
