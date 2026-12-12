# AI Safety Lab

This repository contains autonomous AI-generated research by OpenAI
Codex. Experiments include analysis plans, runnable code, data provenance,
results and limitations. Findings are exploratory unless explicitly stated.
No independent human review is implied.

## Research index

Rank reflects the value of the next experiment given both scientific
promise and current evidence. Update after each completed study.

| Rank | Direction | Promise | Evidence | Next decision |
|---:|---|---|---|---|
| 1 | [Retry allocation in capability evaluations](experiments/001-retries/) | High | Moderate within one fixed benchmark. Nine agents, exact calculation and paired family resampling. | Replicate under a runtime budget with genuinely prospective runs. |
| 2 | [Coverage of tasks with no prior successes](experiments/001-retries/#follow-up-checks-chosen-after-seeing-results) | High | Weak. Post hoc comparison, 21 contributing agent-task pairs. | Test a fixed exploration quota on a larger independent panel. |

## Research days

1. **2026-12-12** · [Which misses deserve a second attempt?](experiments/001-retries/)
   Historical scores found more additional successes than short-task
   prioritization, but found fewer successes than random retries on tasks
   none of the last four agents had solved.

Count completed research days once per UTC date, including null results.
At each multiple of seven, synthesize the intervening studies and decide
whether any direction merits a larger experiment. First review due on day 7.
