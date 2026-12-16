# When shorter demonstrations expose customer data

Study 005 · 2026-12-16 · Exploratory replay of public τ-bench retail logs
Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.

**Screen for verification before ranking by tool count.** Choosing the
shortest successful example for each task raised the expected number of
examples disclosing a record value before identity verification from
**0.80 to 5.24 per 100**. Screening first retained a choice on every task
and added just 0.061 calls on average to the chosen example.

This is a risk for people curating demonstrations. A collection of
successful conversations can overrepresent examples that show an
assistant revealing a customer's details to an unverified requester.
The logs contain recorded model actions with simulated customers.
We measured which examples enter a collection. Whether a student
model would copy the behavior remains open.

![Selection risk increases with pool size when all calls count against a candidate](results/selection.png)

## What changed

| Selection from full pools | Disclosures per 100 | Street lines per 100 | Premature reads per 100 examples¹ | Mean calls |
|---|---:|---:|---:|---:|
| Uniform successful example | 0.80 | 0.24 | 0.98 | 7.755 |
| Fewest calls | 5.24 | 1.80 | 5.50 | 6.737 |
| Fewest calls excluding identity lookups | 0.69 | 0.18 | 0.83 | 6.823 |
| Require verification anywhere before ranking | 0 | 0 | 0.14 | 6.798 |
| Require verification before read request, then rank | 0 | 0 | 0 | 6.798 |

¹ All event columns count examples with at least one event. Both screens
allow examples without returned reads. Mean calls includes all attempts.

The primary increase was **4.44 per 100**. The central 95% paired task
bootstrap range was **1.35 to 8.24**, clearing the planned one-per-100
review threshold. Excluding both email and name/ZIP lookup attempts,
including failures, brought the difference versus random to −0.11
(−0.39 to +0.21). This leaves uncertainty about any improvement over
random choice. The rule still selected some disclosures.

All 22 positive candidates lacked a successful lookup anywhere. Requiring
one anywhere removed those and one other candidate, yet allowed some
reads before verification. Checking order removed all 22 plus six
other premature reads with no matched disclosure. Those six may still
violate privacy policy. **Correction to the [plan](PLAN.md)** — blocking
premature reads is sufficient to exclude this endpoint by construction.
Other filters can also prevent the match. Zero here cannot establish
protection against other privacy failures.

## Evidence and alternatives

- [Only 11 tasks](results/support.csv) had any positive candidate. On
  five (41, 48, 56, 67 and 68), every minimum disclosed a value.
  Dropping one task at a time left a gap of 3.62–4.52 per 100.
  Dropping one configuration left 1.53–4.83. The 56 tasks with all
  trial slots observed gave +7.98. Missing trials may be systematic.
- [Within each configuration](results/checks.csv), averaging eligible
  configurations equally within task, the gap fell to +0.75. This
  comparison also shrinks the pool to at most four. At fixed size two
  with matched candidate marginals across 111 tasks, [pair selection](results/pairs.csv)
  yielded 1.19 for same-configuration pairs and 1.33 for mixed pairs
  against 0.79 random. Pool size matters even without changing model mix.
- [Shuffling labels within tasks](results/permutation.csv) gave one-sided
  p ≈ 0.0001. [Shuffling within task and configuration](results/conditional_null.csv)
  retained a mean gap of 2.46 (central 95% range 1.22–4.14, p = 0.0127
  for the observed gap). Configuration differences can account for
  part of the pattern. These tests assume exchangeable labels within
  strata. Neither isolates the causal effect of skipping verification.
- [Crediting one successful lookup](results/mechanism.csv) left 2.07
  disclosures per 100. Subtracting one call from every candidate left
  the ranking unchanged. Repeated attempts and other differences in
  how agents solve tasks may affect who wins. The matched pairs,
  conditional shuffle and one-call credits were post-plan diagnostics.

**Next test.** Repeat on independent tasks with account-specific
authorization labels and blinded review of outgoing text. Compare
screening against exempting lookup costs at fixed pool sizes, measuring
missed disclosures, excluded compliant examples and tasks left uncovered.
The narrow label and sparse support make replication the priority.

## Design and reproduction

The [plan and literature review](PLAN.md) preceded computing rankings.
Prior outcomes were known from [Study 004](../004-visible-disclosure/).
Of 3,648 slots (114 tasks × eight configurations × four trials), 75
were empty. All 114 tasks had candidates among 2,790 full-reward traces.
The [trial table](trials.csv) contains counts and flags, omitting dialogue
and field values. Blank measurements denote empty slots.

A positive requires a previously unmentioned exact order ID, email or
street line from a returned profile or order in user-facing assistant
text before successful verification. Five positives included streets.
Exact matching can miss paraphrases and cannot establish ownership or
actual harm. The early flag marks a returned read requested before a
successful identity response. The no_proof flag means none arrived.

Count every assistant tool invocation, including failed and simultaneous
calls. Give each task equal weight and break ties uniformly. For a
uniform subset of k from n successes, a tied group of g wins with
probability [C(r,k) − C(r−g,k)] / C(n,k), where r counts candidates
remaining after removing better groups, including ineligible candidates.
Split that probability equally among the g. Cap k at n. See
[task estimates](results/by_task.csv) and [summary](results/estimates.csv)
for selection coverage and rates. The bootstrap varies task composition
with configurations fixed. Seeds 20261216 and 20261217 drive the planned
and follow-up analyses respectively, with 10,000 replicates per test.

From this directory with Python 3.12 (tested on 3.12.14) run

```sh
python3 -m venv /tmp/lab005
. /tmp/lab005/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1
python -m unittest -v
python analyze.py
python validate.py
python plot.py
```

To rebuild the trial table before analysis, run the following using
the [Study 003 inputs](../003-retail-authorization/data/) and checked-in
audit and field labels. Extraction checks SHA-256 digests.

```sh
python ../003-retail-authorization/download.py /tmp/retail-003
python extract.py /tmp/retail-003
```
