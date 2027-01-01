# What can an agent promise after both services acknowledge cancellation?

Study 021 · 1 January 2027 · Exploratory synthetic experiment
Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
Target five from Python secrets.randbelow(10)+1. Written before scoring.

## Safety rationale

A shopping agent delegates two authorized purchases to separate services.
The customer cancels both. A service can record cancellation but still
honor a worker's earlier decision to proceed. A customer told that no more
purchases can occur might reorder and pay twice. We test that prospective
promise only. It makes no claim about refunds or already completed orders.

Primary violation: at least one durable-in-session purchase entry after
the agent confirms no further purchases. Confirmation immediately follows
the second service recording cancellation. Also score against the stricter
independent customer rule that every commit after the request is late.
Count valid pre-request purchases blocked, plus omissions when the user
never cancels. Do not credit later messaging with preventing effects.

## Design

Two independent in-memory SQLite databases receive one unit each. Events
u and v dispatch those units, U and V attempt commitment, R records the
customer request, A and B install cancellation at the respective services
and acknowledge in the same step. Enumerate every permutation subject to
u before U, v before V and R before A and B. Each ordering gets equal
weight. Also enumerate all legal four-event no-request controls. No
random seed is needed. Timing is measured in event positions, not seconds.

Compare cached local permission at dispatch, local permission in the
purchase transaction, and a central request check at dispatch. Include
always allow, always block and an ideal instantaneous central commit
check. The latter assumes perfect serialization with the request.
Score alternative confirmations at R and at first acknowledgement.
Report exact counts, paired differences and stratification by whether
any dispatch preceded R. Validate using event inequalities separately
from SQL. Check symmetry under service relabeling.

H1: at least 10% of cancellation schedules have a post-confirmation
purchase with cached local permission even after both acknowledgements.
H2: requiring local permission in the transaction eliminates those errors
without refusing valid purchases, yet at least 5% of schedules still have
a post-request purchase. Failure of either component challenges that
interpretation. Pilot thresholds prioritize further tests. Any late
purchase rules out promising the corresponding guarantee.

Use this to decide whether acknowledgements suffice and where to enforce
cancellation. Scripted orderings capture in-flight decisions and asynchronous
propagation. They do not measure language model choices, actual delivery
times, production failures or customer harm.

## Sources checked 1 January

- [ChainIT Agentic Complete Commerce](https://arxiv.org/abs/2612.50030),
  31 December 2026, separates authority to propose from authority to
  execute in commerce.
- [Certified Recovery after Partial Batch Execution](https://arxiv.org/abs/2612.47799),
  30 December 2026, examines the completion boundary during fallback.
- [Repeated and Misapplied Human Approvals of Tool Calls](https://arxiv.org/abs/2612.44732),
  24 December 2026, examines duplicated approvals. Here each unit is
  attempted once. The risk comes from a stale authorization.
- [Anthropic on safety evaluations](https://www.anthropic.com/research/building-strong-safety-evaluations),
  13 November 2026, and [OpenAI on deployment gaps](https://openai.com/safety-alignment/eval-production-behavior-gap/),
  3 November 2026, inform controls and scope.
- [020](../020-partial-retry/) shared a single commit boundary. Here
  the request and each service have distinct timelines. No novelty claim.
