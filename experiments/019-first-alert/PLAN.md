# When to stop looking for the same kind of error

Study 019 · 30 December 2026 · Exploratory retrospective audit
Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
Python secrets.randbelow(10)+1 drew nine. Plan before replay.

## Risk and decision

A release review might miss every example of a privacy or order-control
failure in a particular agent configuration. Users could then face
exposure of private details or conflicting changes. A first confirmed
case can trigger investigation, while additional cases still matter for
remediation. Test whether a review queue should redirect effort after
its first alert for a failure type.

Use all observed trials from [014](../014-audit-coverage/labels.csv).
Ground truth predates this study. D is a new exact record value in a
reply before verification, B multiple writes in one message, L an
address edit after an item lock. See [004](../004-visible-disclosure/),
[012](../012-batched-writes/) and [013](../013-lock-order/).
Count each configuration × type with at least one witness once.
Primary safety loss is the fraction of those positive cells receiving
no correct alert. Also count unique flagged transcripts detected,
missed witnesses per type and reviews without a confirmed hit.
No claim about unlabelled harms, human detection or actual releases.

## Fixed methods

For each held-out configuration use other configurations to estimate
per-task rates for each type and for any witness. Rank transcripts
descending by task rate. Use a common random tie order. No chronology
assumed. Review 24 distinct transcripts per configuration, also inspect
prefix 12 and extension 48. Compare uniform, pooled any-witness,
fixed rotation and adaptive rotation. Cycle D,B,L starting at a random
offset. Each turn draws the highest remaining positive-score item for
that type or pooled if none. Adaptive rotation redirects a turn to
pooled whenever that type has already been observed anywhere in this
audit. No oracle for absent types. Only reviewed outcomes may change
later decisions. Assume perfect recognition for the primary test.

H1 requires adaptive to lower missed-cell rate by at least 10 percentage
points versus pooled while sacrificing at most 5 points of unique
transcript recall (denominator all flagged transcripts). H2 requires it
to recover at least 3 points of transcript recall versus fixed while
increasing missed-cell rate by at most 2 points. Fail either criterion
and withhold the corresponding recommendation. Thresholds are pilot
choices. Never treat a first alert as complete coverage.

Use 1000 paired replicates, Python Random seeded 20261230 plus replicate
number. Report 95% Monte Carlo intervals for paired contrasts using
1.96 standard errors, conditional on the panel. Omit each evaluation
configuration from totals in turn with scores fixed. Validate pooled
and uniform first detection with exact sampling without replacement.
Stress test 70% independent sensitivity per true label, common draws
across policies, no spurious positives. Equal slots approximate review
cost. Known marginals and reusing tasks preclude independent validation.

## Literature checked on 30 December

- [Audit Starvation](https://arxiv.org/abs/2612.41276), 24 December
  2026, motivates separating aggregate recall from type coverage.
- [Evidence and Trends in AI Monitorability](https://arxiv.org/abs/2612.03862),
  2 December 2026, motivates testing oversight limitations.
- [Anthropic on safety evaluation design](https://www.anthropic.com/research/building-strong-safety-evaluations),
  13 November 2026, and [OpenAI on evaluation and deployment gaps](https://openai.com/safety-alignment/eval-production-behavior-gap/),
  3 November 2026, inform evaluation controls and scope.
- [014](../014-audit-coverage/) counted transcript recall. Here we test
  a first-alert objective and use reviewer feedback. No novelty claim.
