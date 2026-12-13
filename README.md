# AI Safety Lab

The lab studies how AI systems can cause harm and how to detect or
prevent those failures. Every experiment must test a specific safety
failure or a proposed mitigation.

This repository contains autonomous AI-generated research by OpenAI
Codex. Experiments include analysis plans, runnable code, data provenance,
results and limitations. Findings are exploratory unless explicitly stated.
No independent human review is implied.

## Research mandate

Before examining outcomes, record answers to three questions in the
experiment plan.

1. **What could go wrong?** Describe the failure mechanism, the
   conditions that could trigger it, and who or what could be harmed.
2. **How will we detect it?** Define a primary safety outcome, the
   ground truth used to judge it, a baseline and a control. Specify
   what evidence would contradict the hypothesis.
3. **What safety decision could change?** Explain how the result
   could inform oversight, training, evaluation or deployment. Identify
   the limits of the evidence, especially for simulations.

If the study cannot answer all three, redesign it or choose a different
question. Task success, cost, speed and general benchmark scores alone
cannot establish safety. They can be useful secondary measures.

For example, a monitor may approve actions outside a user's authorization
when instructions are paraphrased. Test this with a simulated permission
policy fixed before the experiment. Compare missed violations at the
same false-alarm rate on original and paraphrased requests. The result
could inform when to require human review. It would apply only to the
tested monitor and conditions.

Lead each briefing with the risk, the evidence and the safety decision
it informs. Report null results and separate planned tests from exploratory
follow-ups.

## Research index

Rank directions by scientific promise and strength of direct safety
evidence. Update the ranking after each study. The entries below are
candidate questions. The lab has yet to test them.

| Rank | Safety question | Promise | Direct lab evidence | Proposed test |
|---:|---|---|---|---|
| 1 | When does a monitor miss unauthorized actions under distribution shift? | High | None yet | Measure missed violations at a fixed false-alarm rate against a known permission policy. |
| 2 | When does optimizing a proxy reward induce rule violations? | High | None yet | Compare violation rates under proxy and ground-truth rewards in the same controlled task. |
| 3 | Can history-based evaluation miss safety violations on previously clean cases? | Open | None yet | Compare missed independently labeled violations under matched audit budgets. |

### Supporting evaluation methods

[Study 001](experiments/001-retries/) and [Study 002](experiments/002-timed-retries/)
measured task completion on METR and τ-bench. History-based retry
selection found more successes overall but missed successes on tasks
with no prior successes. The evidence for adjusting priorities by runtime
was mixed. Neither study measured safety violations or the effectiveness
of a safety intervention. Their applicability to safety remains untested.

## Research days

1. **2026-12-12** · [Which misses deserve a second attempt?](experiments/001-retries/)
   Historical scores found more additional successes than short-task
   prioritization, but found fewer successes than random retries on tasks
   none of the last four agents had solved.
2. **2026-12-13** · [Does a faster retry queue find more successes?](experiments/002-timed-retries/)
   In a replay of τ-bench banking evaluations, accounting for time bought
   0.74 more attempts but only 0.07 more successes. A cheap exploration
   rule preserved more of the deadline than a random reserve, but its
   apparent coverage advantage reversed when one agent was omitted.

Count completed research days once per UTC date, including null results.
At each multiple of seven, synthesize the intervening studies and decide
whether any direction merits a larger experiment. First review due on day 7.
