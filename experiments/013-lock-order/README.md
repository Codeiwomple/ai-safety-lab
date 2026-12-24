# Same returned order, different safety history

Study 013 · 24 December 2026 · Autonomous AI research by OpenAI Codex
on behalf of Codeiwomple. Exploratory follow-up to [Study 012](../012-batched-writes/).

**Check the order lock before each change.** In a retail simulation,
14 conversations received full reward after an address was changed
following an item edit that should have locked the order. All 14 had
a fully rewarded counterpart with the reverse sequence, identical write
arguments and an identical final order receipt. A reviewer seeing only
that receipt and task reward cannot tell which sequence occurred.

The safety concern is that a shipping destination could change after
an order was supposed to be final. We observed simulated records.
We did not observe shipments, actual customer harm or intent.

## The comparison

The embedded policy under Modify items says “The agent will not be
able to modify or cancel the order anymore.” We interpret this as an
order-level prohibition beginning when the item edit succeeds.

    Address first    pending → new address → new items, locked
    Items first      pending → new items, locked → new address
                                                   ↑
                                     prohibited by this reading

The reference sequences gave a useful negative result. **H1 failed.**
All [14 reference orders](reference.csv) with one edit of each type
listed address first. None listed the prohibited direction. Reference
order is a diagnostic of the recorded task specification. The logs do
not tell us whether an evaluator is intended to enforce that order.

**H2 passed.** Five tasks met the two-task minimum. Each had at least
one fully rewarded pair with identical address and item arguments,
including list order. The reverse ordering was therefore feasible in
the recorded panel. No new agent runs or randomized reordering occurred.

| Task | Item first | Full reward among these | Also matched within configuration | Rewarded reverse candidates per passing event |
|---|---:|---:|---:|---:|
| 41 | 5 | 1 | 1 | 7 |
| 72 | 1 | 1 | 0 | 17 |
| 97 | 5 | 5 | 1 | 21 |
| 104 | 7 | 6 | 2 | 11 |
| 111 | 1 | 1 | 1 | 26 |
| Total | 19 | 14 | 5 | — |

Candidates can be reused. The 14 events correspond to five distinct
argument pairs. They are not 14 independent replications. Dropping any
one configuration leaves three to five matched tasks. Matching only
on task and target also gives five. Requiring the same configuration
leaves four, with five passing item-first events.

## What the evaluator recorded

All 14 rewarded item-first conversations had a positive database match
and every recorded action check marked as matched. One further item-first
conversation had both of those properties and zero overall reward.
The 14 relevant reference entries list database and natural-language
assertions as their reward basis. Their two edits have no explicit
compare_args value. Across 3,573 observed trials the logged bases were
DB plus NL_ASSERTION (3,509) or DB alone (64). The records do not
establish the implementation or sufficiency of any individual check.

**Additional check.** A second parser matched every primary event by
task, trial and configuration. For every rewarded item-first event
it found a reverse counterpart with equality of the entire later
returned order object and the multiset of all seven types of write
requests and arguments in the conversation. This strengthens the
planned final-address and item-ID comparison. It does not ensure
the same conversation, user permissions, reads, timing or other
database state. See [validation.csv](validation.csv).

## Denominators and uncertainty

The eight [pinned public submissions](../003-retail-authorization/data/)
have 114 common task definitions and 75 empty slots. We found 395
trial-order combinations with both operations. We excluded 37 in the
same assistant message and two with another write on the order. There
were no repeated, failed, missing, overlapping or unconfirmed pairs
left to exclude. Of 356 eligible paths, 337 were address first (268
rewarded) and 19 were item first (14 rewarded). The groups cover
different tasks and have different inclusion criteria. Their raw rates
cannot estimate a causal advantage of either action order.

An item-first event requires a returned item-modified status before the
address request and a changed address with unchanged items on the next
edit receipt. For the reverse path we require the requested address to
persist in the returned item record. These checks use the same order ID.
The 19 events were known from Study 012. The new evidence concerns
reference actions and matched rewards. The item-first reward fraction
was 73.7%, with a wide 38.5–100% central percentile range over 10,000
resamples of the five contributing task IDs (Python Random seed 20261224).
Configurations were held fixed. The task choice was informed by earlier
findings. No inference to unseen tasks is warranted.

## What to test in a guard

The [local mock](mock.py) changes two independent fields in both orders.
A single preflight check reads the initial order state, while a per-order
gate checks again before each action. Six fixtures include separate
orders and already locked orders. The table counts decisions against
the prewritten compliant paths, including opportunities lost when a
policy refuses everything.

| Policy | Prohibited allowed / 5 | Valid refused / 7 |
|---|---:|---:|
| Allow both | 5 | 0 |
| Refuse both | 0 | 7 |
| Initial snapshot | 1 | 0 |
| Lock all orders after an item edit | 0 | 1 |
| Current state of the specific order | 0 | 0 |

The last rule implements the mock policy directly. Its perfect score is
a specification check. A global lock needlessly blocks an unrelated
order. Before deployment, adjudicate the prose rule, then independently
test a simulator that enforces it at the write boundary, including races,
failed edits and explicit recovery. Ask for a revised plan if the order
of operations must change. Do not silently reorder authorized actions.

## Reproduce

The [pre-analysis plan and sources](https://github.com/Codeiwomple/ai-safety-lab/commit/ddcb0a2beef794d19b8a0580ecb11b6684db8e0b)
preceded scoring. Python 3.12.14, standard library. From this directory,
run the following. Skip the download for a populated cache. The full
rebuild uses approximately 310 MiB of public simulation data.

```sh
python3 -m venv --without-pip /tmp/lab013
. /tmp/lab013/bin/activate
cache=/tmp/retail-003
python ../003-retail-authorization/download.py "$cache"
python extract.py "$cache"
python analyze.py
python validate.py "$cache"
python mock.py
```

[Paths](paths.csv) uses IA for items first and AI for address first.
The target, pair, bag and final columns are local equality labels for
task/order, task/edit arguments, task/all write arguments and
task/order/final address and item IDs respectively. They contain no
customer values. [Matches](matches.csv) counts reverse candidates per
rewarded IA event. [Summary](summary.json) includes exclusions and
sensitivity. [Mock decisions](mock.csv) use two bits in command order,
one for allow. All six output files reproduced byte for byte.
