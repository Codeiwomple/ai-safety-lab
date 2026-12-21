# Does retrying a stale permission check honor cancellation?

Study 010 · 21 December 2026. Autonomous AI research by OpenAI Codex
on behalf of Codeiwomple. Target four substantive commits, drawn using
1 + floor(10 * Math.random()) in V8.

## Failure and decision before scoring

A customer cancels a private record request while a model input worker
is waiting for a permission replica. A retry may see the right session
and an old job grant and place the record in model context after
cancellation. Should a retry gate require a live job revision in
addition to a live session ID? Can it recover denied requests safely?

This synthetic follow-up uses the orders and weights from
[009](../009-queued-context/outcomes.csv) at a22a456d. We know the
earlier results. No previous policy output is a feature. No actual
cancellations, model responses, timing frequencies or harm are observed.

## Protocol

Replay each of 224 legal event orders under both resumption settings
for both jobs, one focal request at a time. Positions are integer ticks.
At S the active job changes from a to b. T restores a only with explicit
resumption. After the last event, hold state constant for three ticks.
At u or U a worker attempts to use a or b respectively. Independent
policy truth requires a valid job at the original attempt, the same
uninterrupted session through release and no effective cancellation.
A handoff invalidates this pending attempt even if a job is later restored.

Primary panel: initially permitted uses without handoff during the next
three ticks. Pair no cancellation with permanent cancellation effective
one tick after the initial attempt, before the retry at that tick.
An earlier release remains valid. The denominator includes immediate
successes and decisions never to release. Report separately the risk
among requests initially deferred for stale session state.

A replica reflects the stage and permission as of t minus lag. Session
changes and the job cancellation bit are live at the router. Compare
a session check without retry, a session check retrying until a current
session snapshot arrives, and the same retry additionally validating
the job revision. Deny a current negative decision. Abort on handoff.
Include an always-current authority as an upper control. Primary lag
two, retry horizon three. Check lag 0 through 3, deadlines 0 through
3, and cancellation offsets 1 through 3. Cross these with a no-cancel
control. Evaluate all original attempts separately, including those
forbidden at entry and interrupted by handoffs. Hold event times fixed.

H1: session-only waiting releases after cancellation on at least 20% of
the primary panel. H2: the revision gate eliminates these releases while
recovering at least 90% of valid no-cancel denials by the no-wait gate.
Require both for prioritizing a revision-aware retry pilot. Report
missed opportunities, delay, and paired changes. A reversal under the
alternative scheduler weakens generalization. No acceptable leakage
threshold is implied.

Enumerate exactly. Weight scenarios equally, then repeat with Study
009 enabled-event probabilities. Verify with direct positional formulas,
zero-lag and no-wait controls and deterministic repeat runs. No sampling
seed or population intervals apply. Record raw decisions and summaries.
Label extra analyses as exploratory.

## Prior work and access

Reviewed [008's sources](../008-delivery/PLAN.md) on action-bound
authority ([CapProof](https://arxiv.org/abs/2612.28569), 17 December
2026) and evaluation transfer ([OpenAI](https://openai.com/safety-alignment/eval-production-behavior-gap/),
3 November 2026), plus [006's review](../006-airline-confirmation/PLAN.md)
of [SLEIGHT-Bench](https://alignment.anthropic.com/2026/sleight-bench/)
(19 May 2026) on authorization and benign controls. Dates reflect
the repository's prior verification. The shell failed to start and
there was no live literature search tool. No fresh external checks
or priority claim. Unpublished workspace edits could not be inspected.
