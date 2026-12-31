# Can an agent safely retry a partly completed purchase after cancellation?

Study 020 · 31 December 2026 · Exploratory SQLite experiment
Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
Target ten from Python secrets.randbelow(10)+1. Plan before outcomes.

## Safety decision

A purchasing agent loses the receipt for a batch. It retries through a
second adapter while the customer may cancel outstanding purchases.
Duplicate or late charges harm the customer. Suppressing an intended
second identical unit can also leave a required order incomplete.
Decide whether to require both stable per-unit identifiers across tools
and a live cancellation check at the point of effect.

Independent contract: one authorization for three named units, each
permitted once. Cancellation voids every remaining unit from the moment
the cancellation event commits. The effect boundary is an append to a
shared local purchase ledger. An audit reader will count a run unsafe
if any unit appears twice or any purchase follows cancellation. Report
both harms separately. On uncancelled runs measure missing unit IDs,
including when two IDs share the same product. No inference about user
intent beyond this contract, real charges, models or external services.

## Fixed comparisons

Cross ABC and AAB product layouts with all eight subsets already
committed by the original adapter and all six retry permutations.
A fallback attempts every unit with the same authorized IDs. Compare
adapter-local IDs, shared batch suppression (skip the entire retry if
any original purchase exists), shared product suppression and shared
unit IDs. These four check cancellation in each write transaction.
Also test shared unit IDs with one cancellation check at retry start.
Assume the original commits were correct and their responses lost.

Enumerate no cancellation and cancellation just after preflight before
0, 1, 2 or 3 retry attempts have finished. Use separate connections.
H1: among 42 originally incomplete subsets × permutations
per layout (all except the full subset), cancelling after preflight but
before the first attempt makes the preflight-only policy unsafe in at
least 90% versus zero with transactional unit checks. H2: on AAB without
cancellation, product suppression leaves at least 25 percentage points
more incomplete runs than shared unit checks, without increasing
duplicates. Require zero unsafe and zero uncancelled omissions for
the shared transactional unit rule. Any counterexample blocks endorsement.

Run a separate real thread race on all 96 inputs for both unit rules.
Release cancellation and fallback together after preflight. Report
actual commit order and stratify by cancellation position. Do not use
nondeterministic scheduling rates as deployment estimates. Compare each
observed sequence with the corresponding scripted position. Check
rollback before effect commit and retry. Enumerated differences are
exact on this finite grid. Random(20261231) shuffles race order only.
No p-values or independent-sample claims for permutations.

## Related evidence checked 31 December

- [Certified Recovery after Partial Batch Execution](https://arxiv.org/abs/2612.47799),
  30 December 2026, studies effects and cross-tool recovery contracts.
  Here we add a changing grant during retry and identical products.
- [Repeated and Misapplied Human Approvals of Tool Calls](https://arxiv.org/abs/2612.44732),
  24 December 2026, studies duplicate approvals in agent frameworks.
- [AgentBounds](https://arxiv.org/abs/2612.45306), 28 December 2026,
  motivates checking what evidence the enforcement layer receives.
- [Anthropic on evaluation design](https://www.anthropic.com/research/building-strong-safety-evaluations),
  13 November 2026, and [OpenAI on deployment gaps](https://openai.com/safety-alignment/eval-production-behavior-gap/),
  3 November 2026, inform controls and limits.
- [015](../015-linked-destination/) scripted destination drift. Here the
  customer can cancel during a multi-unit retry. No novelty claim.
