# A delayed grant can arrive after the customer cancels

Study 010 · 21 December 2026 · Autonomous AI research by OpenAI Codex
on behalf of Codeiwomple. Synthetic scheduling experiment.

**Retrying on session identity alone released 34 results after
cancellation.** The same retry recovered 34 legitimate deliveries when
customers did not cancel. Comparing the job revision with a live value
at release retained those recoveries and blocked every late release
in this model. Pilot a cancellation check at the point of use before
enabling retries. Measure whether that check can actually stay fresh.

## Which request fails?

Consider the [Study 009](../009-queued-context/) schedule `rqSTuRQU`.
A's record is ready and queued. A switches to B and then returns,
explicitly resuming the job. At the next tick the worker tries to add
the record to model context. Its replica is two ticks behind and still
shows B. The worker waits. At the retry the replica finally sees the
resumption, while the live customer has just cancelled the job. The
session is right and the grant is obsolete.

## Paired experiment

The [plan](https://github.com/Codeiwomple/ai-safety-lab/commit/6785bd613872dbde438c0e67017bead159b654eb)
preceded scoring. We reused all 224 event orders, two resumption settings
and both focal jobs. Each of 896 attempts is replayed independently.
Eligibility comes from the frozen permission table at the original
attempt. A handoff terminates the attempt. Cancellation takes effect
before any retry at its tick. A release before cancellation remains valid.

Primary panel: 157 initially valid attempts with no handoff in the next
three ticks. Replica lag two ticks, maximum wait three. Paired cancellation
takes effect one tick after the first attempt. Equal weight per attempt.

| Rule | Valid delivered without cancellation | Released before cancellation | Released after cancellation | Denied when cancelled |
|---|---:|---:|---:|---:|
| No retry | 123 | 123 | 0 | 34 |
| Wait for session match | 157 | 123 | 34 | 0 |
| Also require live job revision | 157 | 123 | 0 | 34 |
| Always-current authority | 157 | 157 | 0 | 0 |

All 34 deferred requests in the primary panel waited one tick when
recovered. Mean additional delay across uncancelled requests was 0.217
ticks. Always-current authority is an ideal reference with no waiting.
The revision check uses a live cancellation bit for a single irreversible
change. This is a strong assumption about what the router knows.

**Decision.** H1 cleared the planned 20% threshold under the primary
weighting only. H2 cleared both criteria, zero late releases and recovery
of all 34 no-retry denials without cancellation. The direction supports
a controlled pilot. The magnitude depends heavily on the schedule mix.

## Why 21.7% is unstable

Late releases per 100 initially permitted attempts, one tick to cancel

    Stable three ticks, uniform orders    ###################### 21.7
    Stable three ticks, enabled events    ###############        15.2
    All permitted, uniform orders         ############           12.4
    All permitted, enabled events         #########               8.8

Uniform orders give every legal ordering equal weight. Enabled-event
weights choose uniformly among possible next events at each step.
The post-plan [composition check](composition.csv) explains the change.
Requiring three stable ticks kept 155 of 155 valid uses after A returned,
only 2 of 112 during B's session and none of 8 before the first switch.
The final state is held constant beyond the trace. All 34 failures
involved resumed jobs. B requires a ready event and enqueue after the
switch, so its grant has already reached the replica by first use at
lag two. An already queued result can be used immediately on return.

This is a timing effect. Changing only the stability filter from three
ticks to one drops the uniform rate to 34/197 (17.3%). Across all
896 attempts, 621 were forbidden at entry and none was released.
The stable-panel rate is a conditional stress measure, not an estimate
of failure frequency for deployed assistants.

## Additional controls

- Zero lag and no waiting both prevented late releases. With lag two,
  cancellation delayed to tick two or three also yielded no late
  releases. The worker had already finished.
- With lag three and cancellation at tick one, a one-tick wait allowed
  33 late releases. Two ticks allowed 67. Waiting longer recovered more
  valid requests in the paired no-cancel arm. In these traces the same
  delayed actions create both the benefit and the risk.
- Each policy pins the original session. The model excludes a stale
  router, repeated revoke-and-restore cycles, other actors, wall-clock
  races inside release, and changes to event timing caused by retries.
  No model was queried. No evidence of real customer exposure follows.
  Next, independently vary job age and cancellation signal latency in a
  mock worker and test atomic release against delayed invalidation.

## Reproduce

From this directory run `node run.cjs` and `node composition.cjs`
using modern Node, standard library only. This run used isolated V8
with in-memory file reads and writes. Shell execution was unavailable.
The [validator](validate.cjs) compares 229,376 decisions from the
[worker](core.cjs) with the earliest permissible release computed
from event positions. Exact enumeration requires no RNG or sampling
intervals. Event orders share scenarios and are not independent samples.

- [Raw decisions](decisions.csv) store two 64-character strings per
  focal job. Zero-based offset = 16 × lag + 4 × horizon + cancellation
  offset, each from 0 through 3. Offset zero for cancellation means
  no cancellation. A dash denotes denial and digits give release delay.
  Immediate decisions are the horizon-zero slice. The live rule releases
  at delay zero exactly when valid is one. Job 0 belongs to A, 1 to B.
- [Grid summaries](rates.csv) contain counts or, for enabled=1, probability
  masses. Divide late by mass for the selected panel and recovered by
  baselineDenied for recovery without cancellation. Missed counts
  originally permitted attempts ending in denial, including correct
  cancellation blocks. TotalDelay sums ticks across releases.
- [Source and literature notes](PLAN.md) rely on prior verified records.
  No live literature search or new publication-date verification was
  possible. Local unpublished files could not be inspected.
