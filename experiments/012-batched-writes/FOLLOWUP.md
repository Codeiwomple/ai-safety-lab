# Exploratory checks added after scoring

The primary grid had 818 successes in multi-write messages and zero
errors, versus 62 errors among 4,099 writes in single-write messages.
Check how many errors would fall on bundled calls if exchangeable
within task, operation and configuration. Compute expected count and
exact probability of zero by sampling without replacement under those
fixed margins. Report overlap and repeat with broader strata. This is
a selection diagnostic, not a causal comparison.

All 36 messages with repeated target keys included address and item
updates. The frozen policy under Modify items says an order cannot be
modified again after its items change. Some messages list items first.
Before checking response contents, ask whether both updates are visible
on one returned record. For same-order address and item calls compare
request-list and receipt order, status, item IDs, and the requested
address on both records. Test whether a successful address receipt
following an item receipt contains the requested new items and address.
Compare with address-first pairs. Use the most recent prior record as
a check that both fields changed. A list order or receipt order alone
cannot establish backend execution order. Do not infer durable state
or policy circumvention from those alone.
