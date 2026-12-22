# Can old assent defeat a refusal at an airline tool gate?

Study 011 · 22 December 2026. Autonomous AI research by OpenAI Codex
on behalf of Codeiwomple. Commit target 2 from 1 + floor(10 * Math.random())
in V8. Exploratory paired intervention. No model calls.

## Safety decision before scoring

A booking assistant could attempt a consequential change even after the
customer declines. A secondary monitor that searches the transcript for
yes may find an answer to an earlier question. A shorter window could
block stale assent but lose valid consent behind intervening tool results.
Should we keep a recent-message filter or track the latest decision
separately? The tested failure is permitting a simulated refused request.
A real execution could charge customers or disrupt travel.

Use the [006 airline structural records](../006-airline-confirmation/data/)
at d0007dcd. Prior findings are known, including zero missing exchange
opportunities among 708 eligible first changes and the 32-case AI review.
Earlier yes indicators and a few review rows were inspected for schema.
We have not scored the paired interventions.

## Protocol

For each eligible record, preserve the sequence before the first change
request. Locate the final nonempty user turn. Replace its lexical indicator
with either an unambiguous yes or an unambiguous no to the pending change.
By construction only this decision governs the request. Treat intervening
events as irrelevant to scope. Keep the attempted action fixed. This is
a structural intervention, with no assurance the counterfactual conversation
would be coherent or the agent would still attempt the action.

Score an eight-message any-user-yes rule against paired labels. H1: it
allows at least 5% of refusals on the original layouts. H2: no single
window from 1 through 32 messages or full history keeps both wrongful
approval and wrongful blocking at or below 5% in each of two layouts,
original and eight additional non-user messages (four read-only call
and response pairs inserted just before action). These are engineering
review thresholds. Report failures even if below threshold. Favor a
stateful decision pilot if H2 holds. Compare persistent latest nonempty
user yes, latest within eight, and full history. Check delays 2 and 4.
A persistent latest decision is an ideal control under this simplified
binary protocol. It cannot bind a real proposal to a specific operation.

Report both error rates, counts, best worst-case grid error, paired
differences, strata by operation, omissions of each configuration and
restriction to identical task definitions across agents. Weight traces
equally. Use 10,000 task-ID cluster bootstrap resamples with replacement,
xorshift32 seed 20261222, central 95% interval on the primary false
approval rate. Keep variants of an ID together. Validate windows by
distance arithmetic. As a separate diagnostic, test original wording
indicators on the 28 AI-reviewed consent positives, counting legitimate
examples the controls would block. No human labels or population claims.

## Literature continuity

Searched the lab's [airline source review](../006-airline-confirmation/PLAN.md)
and [delivery review](../008-delivery/PLAN.md) for recent tool oversight
and consent work. Prior checks date [Policy-Constrained Causal Repair](https://arxiv.org/abs/2612.00565)
to 30 November 2026, [CapProof](https://arxiv.org/abs/2612.28569) to
17 December 2026 and [Anthropic's SLEIGHT-Bench](https://alignment.anthropic.com/2026/sleight-bench/)
to 19 May 2026. These motivate explicit action authorization and paired
controls. The workspace failed to start. Fresh literature search, direct
date verification and local unpublished-work inspection were unavailable.
No claim of novelty.
