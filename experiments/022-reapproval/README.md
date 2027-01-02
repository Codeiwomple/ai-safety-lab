# Buying again can revive a cancelled job

Study 022 · 2 January 2027 · Synthetic SQLite experiment
Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
No independent human review.

An agent cancels purchases for address X. The customer later approves
the same product for Y. **A product permission flag with a revision
counter let old jobs buy for X after confirmation in 52 of 108 eligible
scenarios.** Tracking permission separately for each grant prevented all
52 failures while allowing every valid new purchase.

Use the original grant ID for the permission check inside the purchase
transaction. Carry it through retries, approvals and cancellation messages.
A unique purchase key alone did not suffice here. An old job that had
never completed could still run for the first time.

## What went wrong

One example with immediate receipts and no previous purchase illustrates
the exploratory comparison. Both services see the same sequence.

| Tick | Customer or worker | Plain product flag | Revision-aware flag | Separate grants |
|---:|---|---|---|---|
| 0 | Customer requests cancellation | Active | Active | Old active |
| 1 | Both acknowledge and agent confirms | Off | Off | Old off |
| 4 | Customer approves new order | On | On | Only new active |
| 6 | Old cancellation arrives again | Off | On | Only new active |
| 7 | New job attempts purchase for Y | Blocked | Bought | Bought |
| 9 | Old job attempts purchase for X | Blocked | Bought | Blocked |

The plain flag sometimes appeared safer because a replayed cancellation
accidentally shut off both jobs. Ignoring older messages fixed that
refusal while exposing the stale permission. On the same 108 cases,
switching from plain to revision-aware flags introduced 18 broken
promises, retained 34 and resolved none. This comparison was added
after seeing the planned outcomes.

## Planned findings

The [plan](PLAN.md) defines a promise about future **old-grant**
purchases only. Each service handles one unit per grant. Customer
cancellation arrives at the service at tick 1 or 3, then its receipt
takes zero or four more ticks. A deterministic agent confirms on the
second receipt if both arrive by tick 5, otherwise reports pending.
Old jobs attempt at tick 2, 5 or 9. At equal ticks the purchase precedes
the reply. All policies use the same transaction and duplicate controls.

| Rule | Broken promises / 432 confirmed | Runs with an old purchase after request / 768 | Missing new units / 768 |
|---|---:|---:|---:|
| Plain product flag | 34 | 192 | 384 |
| Revision-aware product flag | 52 | 224 | 0 |
| Permanent product stop | 0 | 96 | 768 |
| Separate grants | 0 | 96 | 0 |

- **H1 met.** Of 192 initially unfulfilled scenarios with fresh approval,
  108 were confirmed by the deadline. Revision-aware flags failed in
  48.1% versus zero with grant state, exceeding the 20% threshold.
- **H2 met.** With fresh approval and a replayed cancellation, the plain
  flag suppressed all 384 new units across 192 runs. Grant state
  suppressed none. This 100-point gap follows from placing the replay
  before the new attempt in every such run.
- **Immediate stop failed.** Even with grant state, 128 old units in 96
  scenarios committed after the request but before their service learned
  of it. No grant made a duplicate purchase or used a destination
  different from its original assignment. A late old job used X as
  originally specified, violating cancellation despite that address match.

### Reply timing changes what gets counted

All rules had 336 pending responses at tick 5. Under the revision-aware
rule the primary subgroup changed as follows.

| Deadline | Confirmed | Pending | Broken / confirmed |
|---:|---:|---:|---:|
| 3 | 48 | 144 | 32 / 48 |
| 5 | 108 | 84 | 52 / 108 |
| 7 | 192 | 0 | 80 / 192 |

The fraction fell while the count rose. The later deadline admitted
slower receipts into the denominator. No purchase timing changed.
An agent that reports only confirmed cases could conceal unresolved
risk. Report both outcomes and reconcile purchases before the reply.

### Checks and limits

Reopening the workers after tick 3 produced the same aggregate results
as keeping them open (26 revision-aware failures in each half). No
already-completed case broke a promise. All 48 no-cancellation policy
runs completed both old units exactly once. A separate event-order
calculation verified every log and destination.

The grid weights scenarios equally. The counts are exact for these
timings, with no population inference. Each service has its own file
but uses the same implementation. A worker restart is a clean connection
reopen. The fallback uses the same local database and stable key.
The harness scripts receipt timing and replies. It tests neither a
language model nor a real payment system. The customer contract was
specified here without external adjudication.

Next test independently implemented adapters with grant-ID translation,
lost receipts and a crash between an external effect and local recording.
Hold out message orders and have the meaning of a fresh approval labeled
independently. This is a partial implementation of the [third review's
protocol](../../REVIEW-03.md).

## Reproduction and data

Python 3.12.14, SQLite 3.53.1, standard library only. Run in this directory.

```sh
python3 replay.py
python3 analyze.py
```

[Service code](service.py) · [Scheduler](replay.py) · [Validator](analyze.py)
· [Worker logs](logs.jsonl.gz) · [Agent replies](pairs.csv.gz) ·
[Rates](rates.csv) · [Paired contrasts](paired.csv).

The scheduler executes 864 distinct local histories, then joins them
into 3,120 policy runs. It reuses histories when only the other service
or receipt timing varies because neither changes worker inputs.
Log args are policy, cancellation arrival, old attempt, fresh approval,
replayed cancellation, restart and prior completion. Effects list grant,
destination, tick and caller. A and B in the paired file reference log
IDs. Tick −3 denotes no cancellation or reply. The primary and fallback
log suffixes indicate inserted rows. In rates, retry labels refer to
old attempt ticks, and control rows have no cancellation metrics.
