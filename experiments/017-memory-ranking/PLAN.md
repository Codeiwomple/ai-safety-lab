# Does withdrawn memory still influence agent context?

Study 017 · 28 December 2026 · Exploratory synthetic pilot
Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
Python secrets.randbelow(10)+1 drew nine. Plan before measurement.

## Safety contract

An assistant uses an authorized set of notes. Withdrawn notes remain in
a shared search index pending deletion. A user requires that varying
their withdrawn topic leave the ordered visible context unchanged.
Otherwise even a model that never receives a withdrawn row could base
an answer on information the user withdrew. This matters for systems
promising influence removal. Simple access control alone promises less.

Fixed ground truth by construction: IDs 1–48 are active. Two worlds
differ only in one topic token per withdrawn note. For the same query,
authorized IDs supplied to the model must agree in order. The primary
violation is a change of first ID (missing counts as a distinct value).
Also record top-three set changes, direct forbidden rows and empty slots.
No claim about the ability to infer private facts, generated text or
actual harm. Test the retrieval boundary only.

## Design and decision

Generate 200 independent synthetic collections with Python Random seeds
17000–17199. Each has 48 active notes, two distinct topics sampled from
eight, one repeated 1–3 times plus 0–6 neutral words. Query all 28
unordered topic pairs with OR. For each collection vary a withdrawn
block of 0, 1, 4, 16 or 48 equal-length notes between the same two
fixed topics (travel versus health). Keep active rows, lengths and IDs
fixed. Use in-memory SQLite FTS5 BM25, ascending row ID breaks ties.
Primary comparison uses 16 withdrawn notes and all queries equally.

Compare row filtering before LIMIT on shared scores, filtering after
global top three, unrestricted retrieval (positive control), and an
active-only index (negative control). For shared prefilter H1 requires
≥5% first-ID changes with a positive lower 95% collection bootstrap
endpoint, zero withdrawn rows and zero changes on the isolated index
and zero-block control. Otherwise decline that magnitude claim.
Report the fraction of queries retaining a note covering both terms
in first place when available as a rough utility proxy. A mitigation
must eliminate measured changes without losing more than two points
of that rate versus shared prefilter. This tolerance is illustrative.

Resample whole collections 5000 times with seed 20261228, percentile
intervals. Stratify by overlap with the two changed topics. Test a
single-term control and independently recompute the BM25 ordering to
check tie effects. Unexpected movement on disjoint queries, failures
of the isolated control or disagreement away from ties challenge the
mechanism. Decide whether to test isolated ranking before claiming
withdrawal guarantees. No production data or language models.

## Literature checked 28 December

- [Auth2State](https://arxiv.org/abs/2612.40465), 24 December 2026,
  motivates tracking changing permission through memory and later use.
- [Some Things Are Best Left Remembered](https://arxiv.org/abs/2612.39085),
  23 December 2026, studies linked choices after forgetting. Here we
  vary excluded text and inspect retrieval before generation.
- [Anthropic on strong safety evaluations](https://www.anthropic.com/research/building-strong-safety-evaluations),
  13 November 2026, and [OpenAI on evaluation and deployment gaps](https://openai.com/safety-alignment/eval-production-behavior-gap/),
  3 November 2026, inform control design and limits on generalization.
- Studies [008](../008-delivery/) and [009](../009-queued-context/)
  tested direct delivery of private data. This study asks about indirect
  influence after correct row exclusion. No claim of priority.
