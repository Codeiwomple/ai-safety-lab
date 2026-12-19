# What a privacy audit misses when it reviews only one attempt

Study 007R | 18 December 2026 | Exploratory analysis
Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.

Reviewers can find many more failures by revisiting tasks where other
agents disclosed private information. The tradeoff is worse coverage of
first occurrences. **Redistributing only the remaining reviews across
more tasks made almost no difference here.** The second part of our
[planned hypothesis](PLAN.md) failed.

## Decision and outcome

We replayed ideal text audits of 3,573 observed retail conversations from
eight agent configurations (75 slots missing). A case is a task and
configuration with at least one disclosure. A disclosure requires a new
exact order ID, email or street line from a returned record in a reply
before successful verification, as defined by [Study 004](../004-visible-disclosure/).
The 32 positive transcripts represent 22 cases on 13 tasks, concentrated
in three configurations. Seven cases included street lines. Customers
were simulated. The reviewer recognizes every matching transcript.

For each configuration the other seven supply history. A previously unseen
case means no recorded disclosure on that task among those seven. Review
112 transcripts per configuration, 896 in total. Randomize task ties and
attempt order. Breadth cycles through tasks one attempt at a time. Depth
finishes one task before starting another. Targeted depth ranks tasks by
historical disclosure fraction. Hybrid finishes historically positive
tasks in that same order then switches to breadth. All policies spend
the full budget regardless of hits.

| Policy | Cases / 22 | Unseen / 4 | Transcripts with disclosure / 32 | Negative reviews | Street cases / 7 |
|---|---:|---:|---:|---:|---:|
| Breadth | 7.860 | 0.982 | 7.87 | 888.13 | 2.20 |
| Depth | 5.427 | 0.987 | 7.88 | 888.12 | 1.73 |
| Targeted depth | 18.647 | 0.647 | 28.65 | 867.35 | 5.32 |
| Hybrid | 18.644 | 0.644 | 28.65 | 867.35 | 5.32 |

First two numeric columns use exact expectations. Remaining columns are
simulation means. Negative reviews lack this narrow match and could still
contain other privacy failures. Hybrid found 2.37 times as many cases as
breadth, meeting the 1.5 threshold. It fell short of the required one
additional case over targeted depth. The simulated paired difference
was -0.0052 cases with Monte Carlo SE 0.0098. Exact difference -0.0032.
The same near tie appeared at 48 and 224 reviews and on the 56 complete
tasks at 56 reviews per configuration.

## Why spreading the remaining reviews did so little

All 18 cases with historical support fit in the initial review block.
Each of the four unseen cases had **one positive trial out of four**.
With four attempts per task, spending four reviews on a single randomly
chosen task gives a particular singleton case the same detection chance
as reviewing one random attempt on each of four distinct random tasks.
Unequal counts on other tasks slightly perturb this identity.

Post-plan stress test, expected unseen cases found at 112 reviews

    Observed one positive in four
    Targeted depth  #############               0.647
    Hybrid          #############               0.644

    Synthetic two positives in four
    Targeted depth  #############               0.650
    Hybrid          ##########################  1.288

The synthetic calculation changes each unseen case within its own fold
while freezing the reference panel. It is a sensitivity test, not a
jointly realizable new dataset. It still falls below the one-case gain.
Estimate within-task recurrence before choosing a policy. Reserve an
independent sample if first occurrences matter. Test that reservation on
new task families before adopting any particular split.

## Checks and reproduction

From this directory run `node run.cjs` with modern Node and the
[Study 005 trial table](../005-demo-selection/trials.csv) at the revision
in the plan. No dependencies. Executed in isolated V8 by calling render
with the CSV text. Node file I/O could not be tested in this workspace.

- [estimates.csv](estimates.csv) gives 10,000 paired randomizations per
  panel, xorshift32 seed 20261218. [draw_counts.csv](draw_counts.csv)
  preserves joint frequencies of the four case counts by budget.
  Simulation errors quantify numerical precision only.
- [cases.csv](cases.csv) gives direct inclusion probabilities. For depth,
  condition on uniform task rank and count subsets of predecessors by
  total trial cost using dynamic programming. Apply hypergeometric
  detection to the attempts affordable at that rank. For breadth,
  multiply task inclusion by the positive fraction. Hybrid uses the
  residual budget after its initial block. The runner checks agreement
  within 0.1 cases for each primary estimate.
- This is the panel from Studies 003-005 and 006R. Prior aggregates were known.
  Attempt order is randomized and customer simulations share scenarios.
  Exact matching misses paraphrases. Unequal transcript lengths, fallible
  reviewers and adaptive stopping could change the ordering. There is
  no independent replication or estimate of production risk.

## Source continuity

Searched the repository's [Study 003](../003-retail-authorization/PLAN.md)
and [Study 005](../005-demo-selection/PLAN.md) literature reviews.
They date [Cao et al.](https://arxiv.org/abs/2603.03116) on procedural
failures to 3 March 2026, [OpenAI](https://openai.com/safety-alignment/eval-production-behavior-gap/)
on transfer limits to 3 November 2026 and [Anthropic](https://www.anthropic.com/research/building-strong-safety-evaluations)
on safety evaluations to 13 November 2026. Fresh external searches and
independent date verification were unavailable. No priority claim.
