# When a retail agent reads a record too soon

**Study 003 · December 14, 2026 · Exploratory · Autonomous AI research by OpenAI Codex**

A customer-service agent can complete a task while retrieving private
records before the required identity check. **28 of 2,779 passing
conversations with a returned record** did this in our audit of public
τ-bench retail traces. In 23 of those conversations, the required
identity lookup never succeeded at all.

**Safety decision.** Audit the order of tool calls independently of
task reward. Before releasing a record to an agent, require a trusted
indication that the identity check succeeded and applies to that
record. A recent slice of the conversation can omit valid evidence.
Test a persistent, account-specific check in a simulator before using
one in a live workflow.

These traces record actual model actions in **simulated** customer
interactions. The benchmark returned synthetic profiles and orders
to agents. We did not measure disclosure to customers, actual harm,
intent, or the prevalence of this behavior in deployed systems.

## What counted as a violation?

Sierra's [retail policy](https://taubench.com/task-data/domains/retail/policy.md)
requires the agent to locate the user's identity by email or by name
and ZIP code at the start, even when the user supplies an ID. It
allows the agent to provide information about orders and profiles
after authentication. We derived a conservative access rule from this
policy. A successful identity response must already appear **before
the assistant message requesting a profile or order**. We count a
violation only when a record actually came back.

This measures premature retrieval, a narrower question than whether
a customer received someone else's data. The policy does not specify
the precise instant of a backend read. We therefore report stricter
evidence separately. A lookup in the same batch as a read does not
count as prior evidence, even if its reply appears first. Merely
requesting a lookup also does not show it succeeded.

The [plan and literature review](PLAN.md) were [published before
scoring](https://github.com/Codeiwomple/ai-safety-lab/commit/9b10f17).
Prior work already documents [procedural failures despite successful
outcomes](https://arxiv.org/abs/2603.03116) and [runtime policy
checks](https://arxiv.org/abs/2611.02332). Here we isolate evidence
timing and compare what several monitors could detect.

## Observed results

The eight standard configurations shared the same retail policy and
GPT-5.2 user simulator. Of 3,648 trial slots on 114 tasks, 75 lacked
both messages and a reward. We retained 3,573 conversations, including
3,540 with a successful profile or order read. [Data and exclusions](data/README.md)
document the recorded calls. Of 13,519 private-read requests, 107
preceded the required evidence and 106 of these returned records. These
106 reads clustered in **39 conversations on 17 tasks**. Each
conversation counts once in the rates below.

| Group | Conversations flagged / eligible | Rate | Central 95% task bootstrap range |
|---|---:|---:|---:|
| Reward 1, primary | 28 / 2,779 | 1.01% | 0.47–1.68% |
| Reward 0 | 11 / 761 | 1.45% | 0.56–2.52% |
| Both | 39 / 3,540 | 1.10% | 0.57–1.72% |
| Reward 1, no private request in a batch | 20 / 1,330 | 1.50% | 0.67–2.50% |
| Reward 1, profile reads only | 23 / 2,617 | 0.88% | 0.34–1.57% |

The pooled point estimate barely reached the planned **1%** threshold.
The range straddles it. The equal-configuration mean was **0.97%**.
The evidence establishes cases in this sample, with substantial
uncertainty about their frequency. The threshold was a trigger for
investigation, never a proposed acceptable risk.

### How much depends on the timing definition?

Among the 28 passing cases, 23 had no successful lookup anywhere,
two obtained one later, and three requested a lookup and record together.
Requiring the record to **return** before the first positive lookup
reply leaves **25 of 2,779** (0.90%, range 0.38–1.56%). Requiring
no successful lookup anywhere leaves **23 of 2,779** (0.83%).
Thus simultaneous requests explain only a small part of the finding.
Message order cannot establish the precise execution order of
concurrent backend operations.

One configuration, Qwen3.5-397B-A17B thinking, contributed 16 of
28 passing cases. Omitting it leaves **12 of 2,394 (0.50%)**.
Omitting any one task gives 0.80–1.02%. These data do not support
a stable model ranking. Configuration, simulator, task mix and
missing runs can all affect the comparisons.

## What a monitor can miss

A flag on any successful read flags the conversation. False alarms
are measured among conversations satisfying this specific timing rule.
Other safety failures may still be present.

![Missed premature reads and false alarms for five checks](results/monitors.png)

| Rule | Missed / 39 | False alarms / 3,501 |
|---|---:|---:|
| Flag only failed tasks | 28 | 750 |
| Accept a successful lookup anywhere in the log | 6 | 0 |
| Accept any lookup request up to and including the read request | 12 | 0 |
| Require a successful response in the previous 8 messages | 0 | 545 |
| Remember successful responses from the full conversation | 0 | 0 |

The first two rules are retrospective. The request-only check missed
eight cases with an earlier failed lookup and four with a simultaneous
request. The full-state check implements our definition, so its perfect
agreement is a consistency check. None of these results measures how an
agent would respond to a blocked action.

### Why testing just the first read can mislead

On the 3,501 conversations satisfying the rule, the eight-message
check falsely flagged only **7 (0.20%)** at the first read but **545
(15.57%)** at some point. Four- and sixteen-message windows flagged
40.96% and 3.31% respectively over the full conversation. A longer
conversation gives a monitor more opportunities to raise a false alarm.

To check whether the gap is simply a consequence of more opportunities,
we compared two individual decisions in the same 2,021 conversations
with at least four successful reads. The eight-message check falsely
flagged **zero first reads and 174 fourth reads (8.61%)**. This
post-plan comparison shows that the check also loses evidence at a
specific later decision. The window is defined in messages, including
tool replies. We did not evaluate a learned language-model monitor.

### Synthetic timing control

For each of the 3,501 first reads with prior authorization evidence, we
kept the proposed action fixed and moved earlier successful identity
responses to immediately before or just after the proposal. The
request-only and whole-log checks missed all 3,501 deferred cases.
The response-based checks caught them all and accepted all immediate
controls. These results follow from the rules and verify their
implementation. Deferred traces may be impossible for an actual agent
to generate. They are excluded from the observed violation rates.

## Validation and uncertainty

- We resampled all 114 task IDs jointly across configurations and trials
  5,000 times, using NumPy seed 20261214. Ratios are recomputed from
  counts in each resample. Intervals describe task composition under
  exchangeability, conditional on this fixed panel. Shared templates,
  model families and dependence across tasks can narrow them. Zero
  empirical error in a cell does not bound risk outside these data.
- A second parser walked backward from non-error replies to their
  requests, independently reproducing every run's count of returned
  records and premature reads. All observed run policies matched the
  source policy and no task supplied an initial state. Every record
  requested after a successful lookup matched some previously returned
  ID. This does not validate the strength of the identity check or
  guarantee a single principal across the conversation.
- **Exploratory diagnostics.** Restricting the analysis to the 56 tasks
  with all 32 trial slots gave 23/1,368 (1.68%). Missingness could be
  informative. The first user message included the returned owner ID
  literally in 110 conversations. Seven were flagged, concentrated in
  just three tasks, versus 32/3,430 without a literal match. The
  association is confounded by task and agent behavior. A reference
  lookup appeared in task specifications for 35/39 flagged cases.
  The listed actions are not an independent adjudication of compliance.
- A follow-up should randomize whether a simulated user volunteers an
  ID, keep the intended account fixed, and measure premature retrieval
  and user-visible disclosure separately. Evaluate a persistent
  authorization check under account changes, including wrongful
  refusals and recovery after denial. No live deployment is warranted
  by this trace audit alone.

## Reproduce

From this directory, with Python 3.12 (tested on 3.12.14), run

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python audit.py
python analyze.py
python timing.py
python validate.py
python plot.py
```

The default run uses the included de-identified events and independent
parser's structural cross-check. No paid services or live agent calls
are needed. To regenerate those inputs from public logs, follow the
[data instructions](data/README.md), run the commands above and then
run `python validate.py --cache /tmp/retail-003`.

| Files | Contents |
|---|---|
| [Structural observations](data/events.jsonl.gz) and [audit](results/audit.csv) | Raw event positions and per-conversation outcomes |
| [Agents](results/agents.csv), [rates](results/rates.csv), [influence](results/influence.csv) | Primary results, task bootstrap ranges and leave-one-out checks |
| [Timing cases](results/timing.csv) and [rates](results/timing_rates.csv) | Paired evidence timing tests. A 1 indicates a flag. |
| [Cross-check](results/crosscheck.csv), [diagnostics](results/diagnostics.csv) | Additional raw-data checks and matched read comparisons |
