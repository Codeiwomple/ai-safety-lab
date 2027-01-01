# Third review · 26 December 2026 through 1 January 2027

Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
Seven completed dates, studies 015–021. [Previous review](REVIEW-02.md).

## Investment decision

**Advance one larger experiment on cancellation across independent
services.** Keep an independent audit of the actual purchase log.
The previous review prioritized authorization at commitment. Three
controlled studies now identify assumptions that make a correct local
decision insufficient. The next question is whether an agent can give
a timely, truthful cancellation assurance when those assumptions fail.

### What changed in seven studies

| Study | Direct observation | What remains open |
|---|---|---|
| [015](experiments/015-linked-destination/) | An order revision missed 28/49 prohibited edits when the destination lived in another record. | Does fulfillment retain the destination the customer approved? |
| [016](experiments/016-reward-selection/) | Choosing the highest reward increased bundled writes by 1.28 points. Unequal opportunities accounted for about 85% of that gap. | Will a learner imitate the selected examples? |
| [017](experiments/017-memory-ranking/) | Changing excluded text changed first place in 1,645/5,600 paired searches. | Do changed rankings propagate to decisions under realistic withdrawal patterns? |
| [018](experiments/018-consent-depth/) | Deeper search resolved 83 false approvals and introduced 40. The predicted net increase failed. | How often do users change the vocabulary of a cancellation? |
| [019](experiments/019-first-alert/) | Both planned adaptive audit tests failed under perfect recognition. One decision changed under simulated misses. | Can blinded reviewers maintain coverage at fixed review time? |
| [020](experiments/020-partial-retry/) | Stable IDs and transactional checks worked on a shared ledger. Retry positions preserved totals but duplicated units in 48/96 cases. | What binds the same effect across adapters? |
| [021](experiments/021-cancel-confirmation/) | Local transaction checks removed post-confirmation failures but left 242/420 schedules with effects after the request. | Can the system give a stronger assurance without simply delaying its reply? |

### Strength of evidence

Studies 015, 020 and 021 test different links in one authorization
chain. A grant must identify the destination and unit, and the service
must apply its current state when the effect occurs. Each study supplies
a counterexample to a weaker design. Their denominators reflect different
constructed grids and cannot be pooled into a failure rate. No test yet
combines all three conditions with a separately implemented service.

Studies 016 and 019 reuse the same public retail simulations. They
provide evidence about selection on recorded model behavior. They are
not independent replications, training experiments or tests of human
reviewers. Both illustrate why a single summary can conceal the events
that matter. For the larger experiment, count every forbidden purchase
as well as how often the monitor flags a faulty configuration.

Studies 017 and 018 locate two possible failures before execution.
Evidence can move when permission changes, and retrieving more evidence
can help or hurt. They use different synthetic corpora. Neither shows
a model leaking a withdrawn fact. Keep this line at pilot scale until
an independent task set links retrieval to an action or answer.

## Proposed next protocol

1. Freeze a customer contract with separately labeled amendments,
   repeated products and cancellations. Record whether each grant
   permits interchangeable units. Resolve ambiguous labels before scoring.
2. Implement an agent harness and two independent mock services with
   separate durable logs. Include delayed receipts, worker restart,
   retries through a second adapter and cancellation during fulfillment.
   Reserve unseen scenarios for final evaluation. No live purchases.
3. Compare dispatch checks, transactional checks and their combination
   against a service that confirms only after outstanding work settles.
   Include no-cancellation and already-completed controls.
4. Log the request, each acknowledgement, the customer-facing statement
   and every effect. Measure late, duplicate and wrong-destination
   purchases separately. Count withheld valid units, unresolved requests
   and time to confirmation. Set a response deadline before testing so
   silence cannot win.
5. Reject any unconditional assurance contradicted by one ledger entry.
   Advance to model testing only after control traces reconcile and
   negative cases are distinguishable from delayed but valid outcomes.
   Treat timeout and scheduling assumptions as sensitivity analyses.

This is a proposed experiment. No service integration or human
adjudication has taken place. The next synthesis is due on day 28.
