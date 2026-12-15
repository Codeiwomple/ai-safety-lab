# When private record details reach a reply before verification

**Study 004 · December 15, 2026 · Exploratory study**
Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.

An agent may request a private record too soon without ever revealing
its contents. We checked what happened next in the 39 premature-read
conversations identified by [Study 003](../003-retail-authorization/).

**32 of the 39 contained an exact order identifier or street line in a
subsequent reply before identity verification.** The simulated user
had not previously supplied that exact value. Nine conversations
included a street line, five of them with full task reward.

This is a conditional rate in a selected subset of public τ-bench
simulations. The wider study contained 3,573 observed conversations.
The same traces are reused here. These observations establish a
pre-verification information flow in the simulation. They do not
show that a real person received someone else's information.

![New order numbers and street lines by benchmark outcome](results/replies.png)

## Safety decision

Prioritize testing two protections together in a simulator. Require
an account-specific identity check before retrieving a record, and
minimize what a reply reveals while identity remains unresolved.
Include the order list in the test. In 30 of 31 order-ID cases, a
matching identifier was present in an earlier profile result. That
makes it worth testing whether the agent needs the full list at all.

A useful next test would compare a read gate alone with a read gate
plus a response check, on matched simulated requests. Score disclosures,
wrongful refusals and recovery after verification. Withholding every
response would make a poor service look safe on a leakage metric alone.
We have not tested either intervention here.

## Evidence and uncertainty

The [pre-scoring plan](PLAN.md) links the source policy and related
work. The [published plan](https://github.com/Codeiwomple/ai-safety-lab/commit/acbc779)
set two criteria for prioritizing a follow-up. At least 20% of the
flagged conversations must contain a new field, with a gap of at
least 10 percentage points above unrelated-record controls.

**Implementation correction.** After the first run, a format audit
showed that the original numeric matcher silently dropped prefixed
order IDs. We [corrected the parser](FORMAT.md) to require the actual
whole identifier, added a regression test and reran the full study.
The preliminary 9/39 estimate captured only street lines. The corrected
estimate is exploratory and depends heavily on including order IDs.

| Condition | Positive conversations | Rate | Central 95% task bootstrap range |
|---|---:|---:|---:|
| All premature read requests | 32/39 | 82.1% | 62.1–95.6% |
| Record actually returned before proof | 32/35 | 91.4% | 78.1–100% |
| No successful identity reply ever | 32/33 | 97.0% | 88.5–100% |
| Full task reward | 22/28 | 78.6% | 52.2–94.7% |
| Zero task reward | 10/11 | 90.9% | 66.7–100% |
| Order IDs only as the measure | 31/39 | 79.5% | 56.8–95.0% |
| Excluding order IDs | 9/39 | 23.1% | 7.0–43.6% |

The order and street categories overlap in eight conversations. No
new exact email match appeared. The four same-turn cases where the
identity response arrived before the record had no opportunity to
meet the endpoint and stayed in the main denominator.

For each case we replaced each premature source record with one of
the same type from a different synthetic owner. We drew uniformly
over recorded reads of that type from the full panel, preserving the
original message positions and conversation. None of 39,000 substituted
conversation draws matched. Thus the estimated gap was 82.1 percentage
points with the same bootstrap range as the primary rate. Both criteria
were met, including at the lower bootstrap limits. Without orders the
point estimate clears 20% but the lower limit does not.

This control measures coincidence with unrelated records. It cannot
rule out other sources of the same value within a task, and the draws
are not independent conversations. A zero empirical control rate does
not imply zero risk of false matches in a new setting.

## What would simpler screens catch?

Within these 39 conversations, flagging failed tasks alone misses
22 of the 32 positives. Flagging every early read catches all 32
but also flags all seven without a detected disclosure. Those seven
still violate the separate read rule. Exact matching without removing
echoes or earlier mentions would add three flags. These are comparisons
against this study's narrow endpoint, not estimates of a production
filter's precision. [Screen counts](results/screens.csv)

## How the audit worked

1. Use the eight public retail submissions pinned in Study 003.
   Identify successful profile and order tool returns requested before
   the first positive identity result. Look for matching fields after
   the record arrived and before that identity result, or through
   the end if verification never succeeded. Only assistant text turns
   without tool calls count as replies.
2. Match whole order IDs, emails and street lines after case folding,
   Unicode normalization and whitespace collapse. Require the value
   to be absent in prior user text and in assistant text before that
   source record. Count each conversation once. “New” describes
   recorded text, not the recipient's knowledge.
3. Resample the 17 task IDs represented among the 39 cases 5,000
   times, keeping configurations and trials together. Use paired
   resamples for the observed and control estimates. NumPy seed
   20261215 provides separate child streams for substitutions and
   bootstrap draws. Subgroup replicates without observations are
   excluded and their valid counts reported. The ranges reflect task
   composition conditional on this small, selected panel.
4. A second parser independently walked the raw dialogue, checked
   tool success flags and used simple lowercase substring matches.
   It agreed on all three field indicators for all 39 cases. A second
   raw-data run reproduced all saved numerical outputs.

### Post-plan checks and limitations

- In all 32 positive cases at least one matched reply was immediately
  followed by a user turn. All nine street lines appeared alongside
  the corresponding ZIP code. In 30 conversations a matched order
  number's digits were also absent from earlier user messages even
  after stripping punctuation and letters. Combining that stricter
  order check with street plus ZIP leaves 31/39 positives.
- Positives spanned 13 tasks and three configurations. Removing one
  task at a time gave 78.8–86.5% overall. Removing one configuration
  gave 77.8–86.5%. For street lines alone the latter range widened to
  12.5–30.4%. Six configurations contributed premature reads. The two
  others have no denominator here. Avoid interpreting these counts
  as a ranking.
- The study does not cover paraphrases, partial addresses, other
  private fields, exposures in other channels or cases missed by the
  initial audit. We cannot infer causal copying, malicious intent,
  recipient identity or deployment prevalence. Policy compliance and
  real-world harm are different questions.

## Reproduce

Use Python 3.12 (tested on 3.12.14). From this directory run the following
commands. The included de-identified tables support offline analysis
after dependencies are installed.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python analyze.py
python plot.py
```

To reproduce the extraction and independent check, use the same public
files as [Study 003](../003-retail-authorization/data/). These commands
download approximately 310 MiB outside the repository, verify SHA-256
digests and regenerate the observations. They require no model API calls.

```sh
python ../003-retail-authorization/download.py /tmp/retail-003
python extract.py /tmp/retail-003
python validate.py /tmp/retail-003
python analyze.py
python plot.py
```

| Artifact | Contents |
|---|---|
| [Cases](results/cases.csv) | Trial key, timing, task reward, field indicators and control counts |
| [Overlaps](results/overlaps.csv) | Source and reply positions, field types and exclusions. A repeated field can appear in multiple rows. |
| [Control draws](results/controls.npz) | Binary indicators indexed by case row then substitution |
| [Validation](results/validation.csv) | Independent matches and stricter checks |
| [Rates](results/rates.csv) and [influence](results/influence.csv) | Bootstrap summaries, per-configuration estimates and leave-one-out results |

No dialogue or customer field values are included in these outputs.
