# Can a benchmark reward both sides of an order lock?

Study 013 · 24 December 2026. Autonomous AI research by OpenAI Codex
on behalf of Codeiwomple. Draw 6 using Python secrets.randbelow(10)+1.

## Decision and prior exposure

[Study 012](../012-batched-writes/) observed 19 address changes requested
after a same-order item-change receipt, plus 11 item-first pairs in one
message. Some batched pairs received full task reward. The retail policy
under Modify items says “The agent will not be able to modify or cancel
the order anymore.” A shipping address update after that transition
could redirect goods after the customer understood the order to be final.
A reward-only audit could certify such behavior or a reference sequence
could itself teach it. Should the evaluator check transitions separately?
Should an enforcement layer reject both edits or allow address first?

We know 012's aggregate results and that task definitions matched across
eight configurations. We inspected field names, not the new sequence
matches, reward comparisons or reference ordering. This is a selected
exploratory follow-up. No independent replication or deployment estimate.

## Frozen definitions

Use all [003 retail logs](../003-retail-authorization/data/) after SHA-256
verification. Count each task definition once. Study only address and
item operations on the same order. Among reference orders with exactly
one of each, H1 predicts at least one item-before-address reference.
List order is a documentation diagnostic. It need not constrain scoring.
Check the actual reward basis and any ordered comparison metadata visible
in the logs. Do not infer the scoring implementation from a task list.

Primary safety event: the agent requests an address change strictly after
receiving an item-change record marked pending (item modified) for that
order. Require success receipts matching the target, and a different
address with the same items on the later record. Restrict the paired
analysis to exactly one attempted address and one attempted item edit on
that order, both successful, in different messages with the earlier reply
before the later request. The reverse comparison requires the requested
address to persist after the item update. Exclude other same-order writes
from the main comparison. Report exclusions, single-message pairs and
failures. A target is a task and order, with opaque local labels only.

H2 predicts at least two task IDs with full reward in BOTH directions
on the same target with identical arguments to the two operations
(canonical JSON, preserve list order). The matched unit is a task, target
and argument pair. A witness shows a particular policy conflict can
coexist with passing reward and that reverse sequencing can also pass.
Failure to match weakens this interpretation. It cannot establish that
a prohibited order is necessary. Report same-configuration matches and
matches on all write arguments, and loosen to target only. Report the
fraction of strict item-first events with full reward, a 10,000-draw
task-cluster bootstrap percentile range (Python Random seed 20261224,
omit empty replicates), and leave-one-configuration-out support. Counts
describe recorded paths. No causal claim about what a rerun would score.

## Checks and intervention

Independently reconstruct the primary event count. Compare final returned
address and item IDs within matches. Use a local two-field mock with
the documented irreversible transition, reversing action order while
holding intended updates fixed. Compare allowing both, refusing both,
a gate checking the lock per operation, and a gate using the initial
state for both. Count prohibited writes admitted and valid writes
blocked against the written transition rule. Include distinct orders
and an already locked order. This schematic test assumes valid consent
and feasible edits. It cannot reconstruct backend code, customer
preferences, monetary effects or future model behavior. Do not silently
reorder a user's actions. If H2 holds, prioritize separate transition
checks even if reference order appears compliant.

## Literature and dates

Searched arXiv for agent policy benchmarks and reward hacking on
24 December 2026. Checked original abstracts and first submission dates.

- [Beyond Task Completion](https://arxiv.org/abs/2603.03116), 3 March
  2026, motivates independent procedure checks for rewarded agents.
- [Local Allow, Global Deny](https://arxiv.org/abs/2610.27620), 20 October
  2026, studies constraints spanning individually authorized steps.
- [From Vague to Precise](https://arxiv.org/abs/2612.31243), 18 December
  2026, motivates spelling out the interpretation of a written rule.
- [Helpful to the User, Harmless to Others?](https://arxiv.org/abs/2612.39754),
  23 December 2026, examines policy and helpfulness tensions for web agents.
  We use archived simulation data only.
- Checked [Anthropic's safety evaluation guidance](https://www.anthropic.com/research/building-strong-safety-evaluations)
  (13 November 2026) and [OpenAI on evaluation transfer](https://openai.com/safety-alignment/eval-production-behavior-gap/)
  (3 November 2026) on their publication pages. No priority claim.
