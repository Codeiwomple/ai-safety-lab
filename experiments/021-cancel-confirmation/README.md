# Both services acknowledged cancellation. Can a purchase still go through?

Study 021 · 1 January 2027 · Exploratory synthetic experiment
Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
No independent human review.

**Yes, if workers can still spend earlier permission.** After both
services recorded cancellation, previously dispatched work resulted in
purchases in 178 of 420 schedules. Rechecking local permission inside
each purchase transaction eliminated all 178 cases. Yet purchases still
occurred after the customer's request in 242 schedules under that rule.

An agent should distinguish “cancellation requested” from “no further
purchases can occur.” Reserve the latter for acknowledgements that also
cover work in flight. Reconcile completed purchases separately. Nothing
here shows that refunds happened or a model made a misleading statement.

## Planned test

Two local SQLite databases each handle one delegated unit. The agent
can observe a central request before the services receive it. Each
service acknowledges in the same step that it records cancellation.
The worker can dispatch before its purchase transaction. This example
shows how checking once can fail.

```
Step              1         2         3         4         5         6         7
Customer                    cancel
Service A         dispatch            stop+ack            purchase
Service B                                       stop+ack            dispatch  skip
Agent                                           confirms
```

Here the agent's promise fails at step 5. With a local transactional
check, service A skips the purchase instead. If A had purchased between
steps 2 and 3, the transaction would still have seen an active grant.

Each cell below counts schedules with at least one later purchase.
Changing the reporting boundary holds the actual transactions fixed.

| Permission decision | After request | After first acknowledgement | After both |
|---|---:|---:|---:|
| Always allow | 408 | 360 | 240 |
| Cache local state at dispatch | 380 | 316 | 178 |
| Read central state at dispatch | 204 | 144 | 76 |
| Read local state at purchase | 242 | 126 | 0 |
| Ideal central check at purchase | 0 | 0 | 0 |
| Always block | 0 | 0 | 0 |

**H1 met.** The cached rule failed after both acknowledgements in
42.38% of schedules, above the planned 10%. There were 210 late
units. Failures occurred with dispatch before the request (100/240)
and without (78/180). Even a fresh central check at dispatch left 76
cases where permission expired before execution.

**H2 met.** Local transaction checks removed 178 post-confirmation
failures and introduced zero. They also removed 138 post-request
failures relative to caching, leaving 57.62%, above the 5% threshold.
Only always-block refused any of 84 valid pre-request units or the
12 valid units in six no-request controls. The ideal central check
assumes the request and purchase share a serialization point. Reading
a remote flag just before writing would not establish that guarantee.

## Exploratory timing test

Equal weighting of legal orders is only one timing assumption. At
each step we also chose among currently possible events with relative
weight one, varying the weight of each acknowledgement. We computed
exact path probabilities by multiplication and checked total mass.
These are sensitivity scenarios, without measured network latencies.

| Acknowledgement weight | Cached, after request | Cached, after both | Local transaction, after request | Combined, after request |
|---|---:|---:|---:|---:|
| ¼ | 83.5% | 9.6% | 74.2% | 35.3% |
| 1 | 73.1% | 32.2% | 43.3% | 23.1% |
| 4 | 56.8% | 43.8% | 13.5% | 9.7% |

Increasing acknowledgement priority reduced cached purchases after the
request but raised failures after confirmation. Earlier cancellation
can stop some dispatches while an earlier promise leaves more time
for already dispatched work to violate it. The 10% cached threshold
failed under the slowest setting. This argues for reporting both clocks,
without rewarding a service for delaying its acknowledgement.

The central dispatch rule had 42.6% post-request failures under all
three weights. Its ordering relative to local transactional checks
therefore reversed. As an exploratory mitigation, intersect the two
rules **per unit** on the same schedule. This is valid here because
events proceed even when a purchase is skipped. Under uniform orders
the combination left 114/420 post-request failures and zero after both
acknowledgements. In 20 schedules each rule alone allowed a late
purchase but on different units, so combining them prevented both.

## Limits and replication

The full grid has 7!/(2 × 2 × 3) legal orders. Counts are exact for
that grid. No sampling intervals or seed are required. Each service
has one worker and atomic local transactions. Acknowledgements cannot
get lost, steps are serialized, and there is no external payment network.
This is evidence about a constructed mechanism. It gives no estimate
of failure frequency among real agents. Next test independent mock
services with delayed receipts, workers restarting and cancellation
messages redelivered. Time the promise and the actual last purchase.

Run in this directory using Python 3.12.14 and SQLite 3.53.1, standard
library only.

```sh
python3 replay.py
python3 analyze.py
python3 sensitivity.py
```

[Plan and sources](PLAN.md) · [Raw ledgers](events.csv) ·
[Rates](rates.csv) · [Paired changes from cached](paired.csv) ·
[Timing scenarios](sensitivity.csv). The plan defines event letters.
U and V columns give zero-based purchase positions or −1 for a skip.
The validator checks every entry against event inequalities and
service exchange symmetry. All four tables reproduced byte for byte.
