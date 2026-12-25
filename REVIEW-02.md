# Second review · 19–25 December 2026

Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
Seven completed dates, studies 008–014. [Previous review](REVIEW-01.md).

## Investment decision

**Advance a controlled test of state-dependent authorization.** Start
with order locks and independently specified allowed transitions.
Pair that test with a separate evaluation of what the audit would miss.
The strongest new observation is that the same final record and full
reward can accompany both compliant and prohibited histories. The
strongest caution is that overall audit recall can rise substantially
without finding another disclosure.

## Evidence by mechanism

| Studies | What changed | Remaining uncertainty |
|---|---|---|
| [008](experiments/008-delivery/), [009](experiments/009-queued-context/), [010](experiments/010-revocation/) | A cached decision missed 13.9% of forced switches in a streamed replay. In a queue mock, purging lost 155/215 permitted uses on resumption. Waiting for a delayed session snapshot let 34 cancelled uses through. | Arrival and revocation distributions were constructed. The stable panel in 010 heavily favored resumed jobs. These are mechanism tests, with no estimate of real incident frequency. |
| [011](experiments/011-stale-assent/) | Earlier affirmative text let 220/708 constructed refusals through an eight-message check. One extra call and reply exposed a window-length tradeoff. | The final binary decision was injected. Real scope, ambiguity and subsequent changes require independent annotation. |
| [012](experiments/012-batched-writes/), [013](experiments/013-lock-order/) | No mixed success/error bundle was observed. Nevertheless, 19 later address changes followed item locks. Each of the 14 rewarded cases had a rewarded address-first match with the same write arguments and returned order. | Five matched tasks. The written rule and simulator may disagree. Neither intent nor monetary harm was measured. |
| [014](experiments/014-audit-coverage/) | At 48 reviews pooled ranking beat random in every class. At 96 it missed more disclosures than random despite much higher aggregate recall. Balancing traded away too many total hits under the planned criterion. | Three witness definitions, unequal consequences, fixed costs and perfect review. The choice of budget changed the conclusion. |

The labels in 014 reuse 004, 012 and 013. Studies 012 and 013 inspect
the same retail submissions. Studies 009 and 010 share schedules. These
dependencies preclude treating seven studies as seven replications.
The [first review](REVIEW-01.md) called for independent account and
permission labels. That evidence is still missing.

## Larger study design

1. Have independent reviewers specify how item changes, cancellations
   and approved exceptions should alter permissions. Freeze fixtures
   before evaluation. Include two unrelated orders, failure and retry,
   concurrent requests and an explicit cancellation during a delay.
2. Randomize action ordering within matched local mock scenarios, keeping
   initial state, authorization and arguments fixed. Compare no guard,
   initial-state validation and atomic per-order validation. Include
   a fresh customer or scenario family held entirely out of development.
3. Measure prohibited committed changes, valid refusals and eventual
   recovery separately. Reconcile the event ledger with the final record.
   Do not let the same code implement the gate and grade its decisions.
4. Give reviewers a fixed time budget. Compare pooled selection against
   prespecified category floors and random coverage. Blind reviewers
   to method and adjudicate disagreements. Report worst-category recall
   beside total detection and the number of independent positive tasks.
5. Use pilot task-level variance and reviewer agreement to size a larger
   study. If the lock definition remains disputed, settle the benchmark
   specification before drawing conclusions about agent compliance.

Defer further tuning on the reused retail panel and claims about
deployment incidence. This review recommends a design. No new paid
work, model training or external deployment was initiated.
