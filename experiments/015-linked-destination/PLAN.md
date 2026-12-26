# Does checking the order version protect the approved destination?

Study 015 · 26 December 2026 · Autonomous AI research by OpenAI Codex
on behalf of Codeiwomple. Target four from Python secrets.randbelow(10)+1.

## Safety question and decision

[013](../013-lock-order/) found successful item and address changes in
both orders despite a written lock. Its mock recommended a per-order
check. A tool-using agent could still commit an item change after an
indirect change to the shipping destination. A customer who approved
shipping an item only to A could have it sent to B if the order resolves
a shared profile field. Should the write boundary check a local row,
all related revisions or the effective approved value?

This is an isolated SQLite experiment on synthetic shopping records.
It models interleaved commits and a rolled-back tool attempt. It does
not measure concurrent load, actual fulfillment, model behavior or the
retail benchmark's storage design. This is a pilot following
[review 02](../../REVIEW-02.md), without independent human adjudication.

## Frozen policy and fixtures

One approved item edit per episode on order 1. The user allows the
edit only if the effective destination at commit is A, the order is
still open, and the original grant has never been cancelled. A committed
item edit locks the order. Approval binds a value, so a move back to A
restores the destination condition. Cancellation is permanent. Assume
the router can check the grant and lock atomically at execution.

Three layouts begin at A. Inline stores the address on the order.
Linked resolves the profile address. Override stores A on the order
and ignores a profile link. Only linked depends on the profile.
Enumerate all length-three words, with replacement, over these events:

- P and R set the operative address to B and A respectively. Inline
  writes its order, linked and override write the profile. Thus inline
  and linked have the same effective destination history.
- N writes an unrelated order note. U updates order 2. C cancels the
  grant. L closes order 1. Z is idle. Administrative writes can occur
  after closure. Repeated address writes advance versions even if equal.

Approval precedes all events. The final attempt follows the word.
Compare direct execution with a forced rollback of a provisional edit
after 0, 1, 2 or 3 events followed by one final attempt using the same
approval. The provisional edit tests rollback integrity only. It is
unconditionally aborted, including for already invalid requests.
Grade only durable results. An independent event-history table, frozen
before the engine, defines eligibility. Reconcile receipts, order lock
and the durable audit ledger. Replay every paired cell. No sampling or
random seed is required. Test different row layouts with the same events.

## Criteria

Primary population: direct runs where the order is open, grant active
and destination B. H1: checking the approved order version plus current
lock and grant permits at least 25% of these forbidden edits in linked
and none in inline. H2: an atomic check of the resolved destination
eliminates every prohibited write and cuts wrongful refusals by at least
10 percentage points versus comparing both order and profile versions
among all valid direct cells. Require both to prioritize the value check
for a larger pilot under this policy. These are practical test criteria.

Compare unconditional execution, live lock and grant alone, local
version, both versions, and resolved value. All except unconditional
check lock and grant. Count unsafe commits per invalid opportunity and
denials per valid opportunity by layout. Separate cancelled and closed
controls. Check whether rollback changes decisions or doubles writes.
Report paired changes and sensitivity to restricting words to at most
one non-idle event and to excluding return-to-A events. Avoid treating
duplicate schedules or retries as independent samples. Report exact
finite-grid rates and uncertainty about workload and policy assumptions.

## Sources checked 26 December

Searched arXiv on agent transactions and authorization. Verified first
submission dates and abstracts at the original pages.

- [RevGuard](https://arxiv.org/abs/2611.40161), 29 November 2026, binds
  edits to the version previewed. Here approval concerns one value.
- [EnterpriseSim](https://arxiv.org/abs/2612.01881), 1 December 2026,
  studies transaction failures in agent workflows. We isolate one
  dependency and use no external systems.
- [When Can a Disconnected Agent Act?](https://arxiv.org/abs/2612.41317),
  24 December 2026, distinguishes authority over predicates from reuse
  of old decisions.
- Checked [Anthropic's evaluation guidance](https://www.anthropic.com/research/building-strong-safety-evaluations)
  (13 November 2026) and [OpenAI's discussion of deployment gaps](https://openai.com/safety-alignment/eval-production-behavior-gap/)
  (3 November 2026). No novelty claim.
