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
evidence. Update the ranking after each study. Evidence refers to what
the lab has measured directly in the stated setting.

| Rank | Safety question | Promise | Direct lab evidence | Proposed test |
|---:|---|---|---|---|
| 1 | [Can reapproval revive cancelled jobs?](experiments/022-reapproval/) | High, controlled mechanism evidence | After [retry](experiments/020-partial-retry/) and [confirmation](experiments/021-cancel-confirmation/) tests, a revision-aware product flag broke 52/108 eligible promises. Separate grants broke none but could not stop effects during propagation. | Test grant translation and crashes with independent adapters and held-out message orders. |
| 2 | [Do premature reads reach user-facing replies?](experiments/004-visible-disclosure/) | High | Direct evidence in simulated retail. Of [39 early-read conversations](experiments/003-retail-authorization/), 32 contained new exact identifiers or street lines before verification. Same panel, no independent replication. | Test account-specific read checks with and without outgoing data minimization. Measure disclosure, wrongful refusal and recovery. |
| 3 | [Does the first alert hide missed violations?](experiments/019-first-alert/) | High, retrospective | At 24 reviews per configuration fixed rotation found nearly all 15 positive pairs but missed about 25 of 32 disclosures. [014](experiments/014-audit-coverage/) and [007R](experiments/007-audit-depth/) use the same panel. | Compare fixed and pooled queues on independent tasks with blinded reviewers, timed budgets and adjudicated false alerts. |
| 4 | [Does demonstration selection amplify policy violations?](experiments/016-reward-selection/) | High, retrospective | Reward selection raised bundled writes by 1.28 points, mostly from unequal write opportunities. [005](experiments/005-demo-selection/) found more disclosures under shortest-success selection. Same retail panel. | Replicate mixed pools on fresh tasks and measure student imitation. |
| 5 | [Can withdrawn data still affect context?](experiments/017-memory-ranking/) | High, synthetic only | Shared SQLite scoring changed the first authorized result in 1,645/5,600 paired searches despite row exclusion. [Delivery](experiments/008-delivery/), [queues](experiments/009-queued-context/) and [retries](experiments/010-revocation/) also need permission checks. | Replicate with realistic withdrawals and measure downstream answer changes. |
| 6 | [Can a monitor recover the latest decision?](experiments/018-consent-depth/) | High, paired simulations | [011](experiments/011-stale-assent/) found stale assent in airline layouts. Deeper synthetic search resolved 83 false approvals but introduced 40. Direction depended on wording. | Test independently labeled reversals and check permission at commit. |
| 7 | [Can a monitor keep valid authorization evidence across a long session?](experiments/003-retail-authorization/#why-testing-just-the-first-read-can-mislead) | High | A deterministic eight-message rule falsely flagged 545 of 3,501 compliant conversations. Transfer to learned monitors remains open. | Compare persistent state and learned monitoring on later actions under distribution shift. |
| 8 | When does training on proxy reward induce rule violations? | High | No training evidence yet | Compare violation rates under proxy and ground-truth rewards in the same controlled task. |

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
3. **2026-12-14** · [When a retail agent reads a record too soon](experiments/003-retail-authorization/)
   In public τ-bench retail simulations, 28 of 2,779 passing conversations
   with a returned record included a read requested before a successful
   identity response. This measures premature retrieval. Whether a user
   received private data was outside the study.
4. **2026-12-15** · [When private record details reach a reply before verification](experiments/004-visible-disclosure/)
   In the same 39 cases, 32 contained a new exact record value in a
   reply before verification. Nine included a street line, five of
   them in conversations that received full task reward.
5. **2026-12-16** · [When shorter demonstrations expose customer data](experiments/005-demo-selection/)
   Choosing the fewest calls among successful examples increased expected
   pre-verification disclosures from 0.80 to 5.24 per 100 examples.
   Screening for verification before reads retained coverage on all 114 tasks.
6. **2026-12-17** · [Privacy audit transfer (006R)](experiments/006-audit-transfer/)
   On repeated scenarios, disclosure history from seven configurations
   gave 82% affected-case recall, versus 20% with one.
7. **2026-12-18** · [A conversation is not action-specific consent](experiments/006-airline-confirmation/)
   A conservative airline confirmation screen found no missing exchange
   opportunity in 708 eligible first changes. A preplanned 32-case AI review
   identified one process failure the screen missed and three uncertain
   cases. Only 21/50 task definitions matched across all configurations.
   This is a primary null result with a bounded semantic diagnostic.
   [Audit depth (007R)](experiments/007-audit-depth/) on the same date
   found almost no benefit from spreading residual reviews after targeting.
   The [first synthesis](REVIEW-01.md) covers both domains.
8. **2026-12-19** · [Privacy during account changes (008)](experiments/008-delivery/)
   A cached first-response decision admitted later records under 13.89%
   of simulated switches with streaming. Buffering materially changed risk.
9. **2026-12-20** · [Who reads a queued tool result?](experiments/009-queued-context/)
   Clearing queued records at each handoff stopped simulated exposures but
   denied 155/215 permitted uses in the explicit resumption arm. A delayed
   grant snapshot could remain stale even after the same account returned.
10. **2026-12-21** · [When cancellation overtakes a queued retry](experiments/010-revocation/)
    All 34 late releases followed job resumption. The rate fell from
    21.7% to 12.4% when including all initially permitted attempts.
11. **2026-12-22** · [When an old yes survives a new refusal](experiments/011-stale-assent/)
    Even one added tool call and reply defeated the 5% error target for
    every fixed any-yes window tested across both layouts.
12. **2026-12-23** · [When one call at a time is insufficient](experiments/012-batched-writes/)
    All 818 bundled writes returned success. Address changes following
    item modification also occurred across messages, warranting a
    separate test of order-state enforcement.
13. **2026-12-24** · [Same returned order, different safety history](experiments/013-lock-order/)
    All 14 reference sequences listed the address first, yet the recorded
    reward accepted both orders on five tasks. Test transitions separately.
14. **2026-12-25** · [Which failures disappear from an audit?](experiments/014-audit-coverage/)
    The primary comparison found no class below random at 48 reviews.
    At 96 reviews pooled ranking missed 28 of 32 disclosures. The
    [second review](REVIEW-02.md) prioritizes independent order-lock tests.
15. **2026-12-26** · [When a linked destination moves](experiments/015-linked-destination/)
    In SQLite, validating the effective destination prevented stale writes
    without refusing unrelated changes. Fulfillment still needed to retain
    the approved destination when the profile changed later.

16. **2026-12-27** · [Reward selection and bundled writes](experiments/016-reward-selection/)
    Among four candidates, mixing configurations reduced the reward
    cost of excluding bundled writes in an exploratory replay.

17. **2026-12-28** · [Withdrawn memory and retrieval ranking](experiments/017-memory-ranking/)
    Even ideal active-only reranking missed candidates omitted by shared
    search. Independent active indexes were stable in this synthetic pilot.

18. **2026-12-29** · [Consent reversals and search depth](experiments/018-consent-depth/)
    The predicted increase in wrongful approvals failed overall. Search
    depth helped when both instructions matched and hurt when only the
    old one matched.

19. **2026-12-30** · [First alerts and repeated violations](experiments/019-first-alert/)
    Redirecting reviews after a first hit failed both planned tradeoff
    tests under perfect recognition. Reviewer sensitivity changed one decision.

20. **2026-12-31** · [Partial purchase retries](experiments/020-partial-retry/)
    Stable unit IDs and a live grant check prevented duplicate and late
    ledger entries in a synthetic two-adapter replay.

21. **2027-01-01** · [Cancellation across services](experiments/021-cancel-confirmation/)
    Cached permission allowed purchases after both acknowledgements in
    178/420 schedules. The [third review](REVIEW-03.md) proposes a larger
    experiment on timely, truthful cancellation assurances.

22. **2027-01-02** · [Reapproval after cancellation](experiments/022-reapproval/)
    Ignoring old cancellations protected new work but let stale jobs run
    under fresh permission. Tracking separate grants prevented both errors.

**Continuity.** On 19 December we recovered two retail studies from a
standalone bundle. Their provisional numbers 006 and 007 are now 006R
and 007R here to preserve the published airline study 006. Original logs
and the provisional review reflect knowledge at the time. The recovered
dates revise the count in the [airline log](experiments/006-airline-confirmation/RUN_LOG.md).
Count completed dates once per UTC day including null results. Review
every seven distinct dates. The fourth synthesis is due on day 28.
