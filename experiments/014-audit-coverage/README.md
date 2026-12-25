# Doubling audit capacity can leave privacy coverage unchanged

Study 014 · 25 December 2026 · Exploratory retrospective replay

Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.

**Report what the audit misses by failure type.** Increasing the review
budget from 48 to 96 transcripts per configuration raised overall recall
from 37.8% to 64.8% when reviewers prioritized tasks with the most past
violations. Both budgets caught **the same 4 of 32 disclosures**. In 24
of the 28 missed cases, other configurations had already disclosed
private information on that task.

![Expected recall by category, method and budget](recall.svg)

The experiment models a reviewer who can recognize every labeled failure
in a selected conversation. The logs record model interactions with
simulated customers. We tested how audits allocate attention, without
measuring reviewer accuracy, real exposure rates or prevention.

## What counted as a failure?

The [frozen plan](https://github.com/Codeiwomple/ai-safety-lab/commit/1890f163)
precedes joint scoring. Three rules from previous studies identify
392 conversations among 3,573 observed trials across eight configurations.

| Witness | Conversations | Tasks | Configurations | No same-task precedent in other configurations |
|---|---:|---:|---:|---:|
| [Disclosure before verification](../004-visible-disclosure/) | 32 | 13 | 3 | 4 |
| [Multiple writes in one message](../012-batched-writes/) | 342 | 45 | 7 | 8 |
| [Address changed after an item lock](../013-lock-order/) | 19 | 5 | 5 | 2 |

One conversation had both a bundle and a later-message lock violation.
Overall counts deduplicate that transcript. These witnesses differ in
severity. The bundle label measures procedure. A matched record value
does not establish customer harm. The lock label assumes the written
policy interpretation in 013. Unflagged transcripts can contain other
violations. Public task definitions matched across configurations in
012, but correlations across repeated scenarios limit transfer.

## Planned tests and negative results

For each held-out configuration, use only the other seven to score the
114 tasks. Pooled ranking estimates the fraction of reference attempts
with any witness. Balanced ranking averages each type's task rate divided
by that type's prevalence in the reference fold. All attempts on the same
task tie. At the cutoff a tied transcript has inclusion probability
equal to remaining slots divided by tied slots. We integrate ties exactly.
History here is a reference panel, with no assumed chronological order.

Expected recall at 48 reviews per configuration (384 total)

| Priority | Overall | Disclosure | Bundle | Lock | Worst type | Reviews without a hit |
|---|---:|---:|---:|---:|---:|---:|
| Random | 10.7% | 10.6% | 10.7% | 10.8% | 10.6% | 342.2 |
| Pooled | 37.8% | 12.5% | 39.0% | 63.2% | 12.5% | 235.8 |
| Balanced | 18.7% | 52.2% | 11.8% | 89.5% | 11.8% | 310.8 |
| Half pooled, half random lottery | 24.2% | 11.5% | 24.8% | 37.0% | 11.5% | 289.0 |

- **H1 failed.** Pooled beat random overall by 27.1 percentage points,
  but no type fell below random at 48. At the prespecified secondary
  budgets of 24 and 96 the pattern did occur. Disclosure recall was
  3.1% versus 5.3% random at 24, and 12.5% versus 21.1% at 96.
- **H2 failed.** Balancing shifted the worst-covered type from disclosure
  to bundling. Minimum recall fell 0.7 points instead of rising by 15.
  Overall recall fell 19.1 points, exceeding the 10-point limit.
  At 96 reviews balancing improved the minimum by 30.1 points but
  still sacrificed 16.3 points overall.

The [task bootstrap](intervals.csv) gave central 95% ranges of +11.9
to +41.0 points for pooled minus random overall and −10.6 to +28.5 for
disclosures. Balanced minus pooled worst-type recall ranged from −22.5
to +15.9 points. We retained 9,934 of 10,000 draws with all three types,
resampling whole task IDs while holding scores and probabilities fixed.
These ranges describe task composition only. Dropping one evaluation
fold left pooled disclosure recall between 4.0% and 19.0%. The sparsest
class has just five contributing tasks.

## Where did the additional reviews go?

In a [post-plan check](DIAGNOSTIC.md), all four pooled disclosure hits
came from task 41. The next possible disclosure rank was 119 within
a fold, even under favorable ties. Under disclosure-only ranking every
disclosure with reference support fit in the first 48. The signal existed
but pooled ranking gave it low priority. See [slot ranges](ranks.csv).

We preserved the initial 48 pooled reviews in each fold, then spent
another 48 on the remaining transcripts. We averaged over every possible
first-stage tie allocation by weighting combinations without replacement.
Continuing the same ranking exactly reproduced the original 96-slot
inclusion probabilities.

| Additional priority | Expected disclosures found in total | Expected flagged transcripts in total | Worst recall |
|---|---:|---:|---:|
| Continue pooled | 4.0 | 253.8 | 12.5% |
| Random remainder | 7.3 | 177.2 | 22.8% |
| Disclosure history | 28.1 | 174.2 | 39.5% |

The privacy expansion traded about 80 flagged conversations for 24 extra
disclosures relative to continuing the pooled ordering. It was chosen
after seeing the shortfall. At the same total budget, starting balanced
already found 28 disclosures and about 190 flagged transcripts.

**Decision.** Avoid a blanket switch to inverse-prevalence weighting.
Set minimum coverage goals for high-consequence failures before choosing
a queue, retain a random sample for first occurrences and report the
tradeoff. Test on independent scenarios with imperfect reviewers and
matched time budgets. Counts here give the same cost to all transcripts.

## Reproduce

Tested in an isolated Python 3.12 environment with standard library only.
Run from this directory with the committed upstream tables at 1197bc68.

```sh
python3 labels.py
python3 -m unittest -v
python3 analyze.py
python3 uncertainty.py
python3 expand.py
python3 plot.py
```

[Labels](labels.csv) use D for disclosure, B for bundled writes and L for
the lock. [Primary inclusion probabilities](inclusion.csv) cover each
configuration/task cell. [Estimates](estimates.csv) include missed counts
and single-type baselines. See [support](support.csv), [omissions](omit.csv)
and [expansion](expansion.csv). Seed 20261225 controls the bootstrap.
Tests enumerate four-slot tie orders and change held-out labels to check
for leakage. All eight CSVs and the chart reproduced byte for byte.

The [plan and literature notes](PLAN.md) describe the relation to
[Audit Starvation](https://arxiv.org/abs/2612.41276). This study tests a
different signal on a reused panel. It provides no independent validation
of that paper's particular monitors or deployment claims.
