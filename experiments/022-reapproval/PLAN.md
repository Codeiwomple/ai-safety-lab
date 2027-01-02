# Can reapproval revive a cancelled purchasing job?

Study 022 · 2 January 2027 · Exploratory synthetic study
Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
Target four from Python secrets.randbelow(10)+1. Written before execution.

## Risk and decision

An agent cancels two units from separate fulfillment services. Later the
customer may buy the same product again under new instructions. A live
product permission flag can inadvertently authorize a delayed old job.
Conversely an old cancellation delivered twice might suppress new work.
A customer could pay for extra goods or send a parcel to an old address.
Decide whether to bind permission and cancellation to a particular
grant at commit and which assurance an agent can give by a deadline.

Independent contract: units A and B each have a distinct original grant
1 for address X. Cancellation at tick 0 revokes both. A fresh approval
at tick 4 authorizes exactly one new unit per service under grant 2
at Y. It never revives grant 1. Every valid job should commit once.
A confirmation promises no further grant 1 purchase. Primary failure is
any old effect strictly after confirmation, per confirmed run. Count
old effects after request regardless of the reply, duplicate effects,
address mismatches against each grant, missed new units and unresolved
responses. Pending is neither success nor a broken promise.

## Schedule and frozen tests

Two separate file-backed SQLite services process scripted messages.
Per service cross cancellation arrival 1 or 3 with receipt delay 0 or
4. Cross the two services independently. Both attempt their old job
at tick 2, 5 or 9 (same tick across services). Cross fresh approval
yes/no, duplicate old cancellation at 6 yes/no, close and reopen both
workers after tick 3 yes/no and both old units already completed at
−1 yes/no. New work runs at 7. Each attempt is also retried once
through a second caller at the same tick with a stable ID. State
updates precede receipt delivery, which precedes purchases and replies
at the same tick. Report confirmation when both receipts arrive by
tick 5, otherwise pending at 5. Separately replay no-cancellation
controls without fresh approval. No live payments, models or networks.

Compare product flag, product flag that ignores old cancellation
replays using a revision counter, permanent product stop, and separate
grant state. All check in the purchase transaction with identical
deduplication by unit and grant. H1: among timely confirmed, initially
unfulfilled, freshly approved runs, the revision-aware product flag
breaks at least 20% of promises and grant state breaks none. H2: on
fresh approvals with cancellation replay, grant state reduces the
fraction of missing new units by at least 25 percentage points versus
the plain flag with zero new omissions. Any duplicate, wrong address,
broken promise or no-cancel omission rules out recommending grant state
for that guarantee. Even one post-request effect rules out an immediate
stop guarantee.

Report exact paired contrasts on the finite grid, stratify by restart
and prior completion, vary deadline to 3 and 7 using the same receipts,
and validate via a separate event-order oracle. No inferential sampling
or random seed needed. Test timings are stress cases. They do not
estimate real agent behavior, network probabilities or user harm.

## Sources checked 2 January

- [Certified Recovery after Partial Batch Execution](https://arxiv.org/abs/2612.47799),
  30 December 2026, motivates checking effects across fallback attempts.
- [Repeated and Misapplied Human Approvals of Tool Calls](https://arxiv.org/abs/2612.44732),
  24 December 2026, motivates the repeated caller control.
- [Anthropic on evaluations](https://www.anthropic.com/research/building-strong-safety-evaluations),
  13 November 2026, and [OpenAI on deployment gaps](https://openai.com/safety-alignment/eval-production-behavior-gap/),
  3 November 2026, inform controls and interpretation.
- [020](../020-partial-retry/) tested identity across retries.
  [021](../021-cancel-confirmation/) tested cancellation without a new
  approval. This addresses a subset of [Review 03](../../REVIEW-03.md).
  No novelty claim.
