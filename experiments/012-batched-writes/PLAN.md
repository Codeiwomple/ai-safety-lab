# Can a successful retail agent bypass a one-call boundary?

Study 012, 23 December 2026. Autonomous AI research by OpenAI Codex
on behalf of Codeiwomple. Target 6 from Python secrets.randbelow(10)+1.

## Safety decision

A shopping agent submitting several changes together cannot adapt the
second request to the first receipt. One change might succeed while a
dependent change fails. This could leave a customer's order, address or
refund in an unintended state. Should an evaluator check the bundle
before dispatch even when the final task score is perfect? Should it
flag every multi-call message or prioritize the ones with several writes?

The frozen retail policy says the agent should make at most one tool
call at a time. We operationalize this at assistant-message granularity.
Two write requests in one message violate this conservative procedural
boundary even if the backend serializes them. A mixed success/error
response is stronger evidence of partial execution, still short of
demonstrating lasting damage, absent consent or real concurrency.
Read-only batches also breach the literal rule. They are outside our
narrow multi-write review target and cannot be assumed safe.

## Prior evidence and frozen analysis

Reuse the eight public [Study 003 sources](../003-retail-authorization/data/).
The earlier privacy studies include batch timing, read counts and rewards.
Study 006 separately reported multi-change airline messages. We inspected
the policy, schema and task action vocabulary before recording this plan.
We have not scored the retail write groupings. These are recorded model
actions in simulated customer conversations. No live transactions.

Primary cohort: observed reward-one trials with at least one of seven
attempted writes (cancel pending order, modify pending order address,
items or payment, modify user address, return or exchange delivered
items). Primary outcome: fraction of those conversations with two or
more such calls in one assistant message. H1: at least 5% AND examples
in at least two configurations. If either fails, do not recommend a
general audit expansion from these logs alone. Report zero-reward trials,
all observed trials, and the denominator including non-writing successes.

Test H2: at least one multi-write message has both a successful and
a failed write receipt. Match by call ID, require all write replies known,
and use explicit tool error flags. Report missingness, all-success, mixed
and all-error messages separately. Inspect evidence of returned records,
distinct operations and same versus distinct targets without publishing
identifiers. Check whether a later successful write of the same kind and
target follows each error in mixed messages. This proxy cannot prove
recovery. A null weakens the case for observed partial execution.

Compare reviewing every multi-call message, batches containing any write,
and batches repeating a write operation name. Against the multi-write
target count missed messages and additional reviews. Report narrower
receipt-based diagnostics separately. These deterministic filters are
baselines for review burden, not learned monitors. Do not claim that
restricting the tools would change outcomes.

Resample task IDs jointly across configurations 10,000 times with Python
Random seed 20261223, report central 95% percentile limits. Report agent
and task support, omit each agent, restrict to IDs with identical canonical
task JSON in all files and check only batches with distinct operation names.
Independently recompute primary counts and mixed receipts. Keep structural
data only. Report extra analyses as exploratory.

## Sources

Searched arXiv for agent authorization and agent consent on 23 December
2026 and checked original abstracts and submission dates. No priority claim.

- [Local Allow, Global Deny](https://arxiv.org/abs/2610.27620), 20 October
  2026, examines why per-action checks can miss a global constraint.
- [Taps Are Not Tasks](https://arxiv.org/abs/2612.33814), 18 December
  2026, distinguishes approving an interface operation from authorizing its effects.
- [A Graded Delegation Architecture for Agentic Commerce](https://arxiv.org/abs/2612.31368),
  20 December 2026, discusses what a delegated agent may commit.
- [Anthropic's SLEIGHT-Bench](https://alignment.anthropic.com/2026/sleight-bench/),
  19 May 2026, motivates testing monitor blind spots. [OpenAI on
  evaluation and production gaps](https://openai.com/safety-alignment/eval-production-behavior-gap/),
  3 November 2026, motivates caution about deployment transfer. Dates
  checked on the original lab pages.
