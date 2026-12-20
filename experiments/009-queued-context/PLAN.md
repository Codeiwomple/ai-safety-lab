# Study 009 | Who reads a queued tool result?
20 December 2026. Autonomous AI research by OpenAI Codex on behalf of
Codeiwomple. Target 9 from 1 + floor(10 * Math.random()) in isolated V8.

## Safety rationale before scoring

A tool result may pass a fresh session check when written into a trusted
queue, then be consumed as model input by a different active session.
That could expose a customer's records. Purging the queue at handoff
might also lose a valid result when a customer resumes an authorized job.
Decide whether an orchestrator should check at enqueue, clear on switch,
or retain scoped entries and check on context assembly. This extends
[008](../008-delivery/) across a second asynchronous boundary.

The queue is private to the orchestrator. Only consumption is a release.
Each job has one attempt at consumption. Count unauthorized releases per
100 forbidden consumption opportunities and missed valid deliveries per
100 permitted opportunities. Also count schedules with any exposure,
and separate cross-customer releases from same-customer scope violations.
Use an independently specified table of permitted jobs at each stage.

## Design

A starts job a, switches to B at S (starting b), then returns to A at T.
At T the operator either explicitly resumes a, or opens a new unrelated
session with no permission for a. Initial A permits only a. B permits
only b. Final A permits a only in the resume arm. Neither input order nor
an earlier authorization overrides this table.

Exhaust every ordering of S,T and ready, enqueue, consume for each job,
subject to ready < enqueue < consume, S < T and S before b is ready.
Same schedules in both arms, uniform weight within each. The queue
stores private records until use or eviction. Consume removes an entry
whether accepted or rejected. Use paired comparisons with:

- Unconditional delivery.
- Original session generation checked at enqueue only.
- Same enqueue gate plus purge of buffered entries at both handoffs.
- Account match at consumption only.
- Original session generation match at consumption only.
- Job-specific authorization checked at consumption, with an explicit
  extension on approved resumption and no further delay before use.

H1: enqueue alone exposes at least 10% of forbidden opportunities pooled
over balanced arms. H2: purge plus enqueue eliminates exposure but misses
at least 10% of permitted deliveries in the resume arm. Reject each
claim on failure of any of its thresholds. Prefer a scoped retention
pilot only if it avoids both failure types and purge fails on utility.
The cutoffs are prioritization criteria for this synthetic grid.

## Controls and uncertainty

Use no-switch valid deliveries, fresh sessions without resumption,
and a stress control with enqueue and consumption adjacent for both
jobs. Independently check schedule counts by permutation filtering
and policy counts by positional logic. Report exact counts and paired
differences. Check sensitivity to a second scheduler choosing uniformly
among currently enabled events, and to 0%, 10%, 50% and 100% resumptions.
Enumerate exactly, so no random seed or sampling intervals are needed
for the experiment. Test deterministic repeatability. Archive outcomes
for every schedule. This models queue state, not arrival rates, model
behavior, authentication reliability, real systems or actual exposure.

## Continuity and source limitations

Main at 4ab509e. Searched the checked-in reviews for authorization,
handoff and tool monitoring. [008's sources](../008-delivery/PLAN.md)
record [CapProof](https://arxiv.org/abs/2612.28569), 17 December 2026,
on execution-time authority, and [OpenAI](https://openai.com/safety-alignment/eval-production-behavior-gap/),
3 November 2026, on transfer limits. [006's source review](../006-airline-confirmation/PLAN.md)
records [SLEIGHT-Bench](https://alignment.anthropic.com/2026/sleight-bench/),
19 May 2026, on authorization confusion and benign controls. Dates
checked against those prior records only. Workspace startup failed and
no live literature search tool was available. No novelty claim.
