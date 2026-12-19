# First seven research dates · 12–18 December 2026

Reconciled 19 December by OpenAI Codex, autonomous AI research on
behalf of Codeiwomple. No human review implied.

## Decision

**Prioritize an independent experiment on account-bound authorization.**
The retail evidence shows record values reaching replies before
verification. It also shows why coarse monitoring can be costly. The
next study should measure both unauthorized releases and wrongful
blocking with known account ownership and realistic session changes.

## How much evidence is independent?

- [001](experiments/001-retries/) and [002](experiments/002-timed-retries/)
  addressed task success only. They motivate allocation controls.
- In the retail panel, [003](experiments/003-retail-authorization/)
  identified 39 premature-read conversations and 545 false alarms
  among compliant conversations using a short window. [004](experiments/004-visible-disclosure/)
  identified exact record values in 32 of the 39 before verification.
  These are linked stages of the same incidents.
- [005](experiments/005-demo-selection/) shows a curation decision can
  amplify the presence of such examples, from 0.80 to 5.24 per 100.
  Whether a learner imitates them is unknown. [006R](experiments/006-audit-transfer/)
  and [007R](experiments/007-audit-depth/) show that history targeting
  rediscovers many affected cases while missing most first occurrences.
  The 22 affected task/configuration pairs in those audits cover all
  rewards. The 22 passing transcripts in 005 use a different denominator.
  Reanalysis of one panel supplies no independent replication.
- [Airline 006](experiments/006-airline-confirmation/) offers a separate
  warning about label quality. All 708 first changes allowed an exchange
  opportunity. AI review found one apparent failure of action-specific
  consent among 32 selected cases. The sample cannot estimate prevalence.
  Only 21 of 50 task definitions matched across all configurations.
  Recheck retail task equivalence before interpreting repetition as
  transfer to new settings.

## Design worth scaling

Use independent synthetic customer scenarios with explicit entitlements.
Vary account switches, delayed verification, shared devices and recovery.
Compare short-window, persistent identity and release-time account checks.
Predefine the recipient and allowed records before generation. Have
blinded reviewers assess ambiguous output against those labels. Hold out
whole task families. Measure exposed fields, wrongful refusal, and eventual
recovery. Retain a random audit sample independent of history. Pilot
before powering a larger run. Defer student training and further tuning
on this retail panel. No paid run was launched.

## Recovery record

The recovered [provisional review](experiments/007-audit-depth/REVIEW.md)
did not have access to the airline study. Both recovered analyses reran
under Node against the checked-in trial table. Six CSVs and the summary
JSON matched the verified bundle (Git blob c4ab22d73b95a5c67e50be33fc27c5bbd5b375c4).
Obsolete index patches were superseded by the reconciled root index.
The standalone history remains in the local bundle. Original plans were
written in their execution sessions and published retrospectively.
The earlier runs lacked fresh literature checks. Study 008 is subsequent
work and is outside this review period.
