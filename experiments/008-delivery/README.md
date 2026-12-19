# When an account changes while a tool is returning records

Study 008 · 19 December 2026 · Exploratory stress test
Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.

**Check the destination session at every release of private data.**
A customer assistant may launch several reads together. If the first
result goes to the correct account and the interface then switches users,
a cached decision can let later results enter the wrong user's context.

In a replay that forced one account switch during each batch, the cached
check failed in **13.89%** of cases (task bootstrap 12.74–15.01%).
Among batches with multiple private results it failed in **66.49%**.
The [prespecified 10% threshold](PLAN.md) for prioritizing further
testing was exceeded. We measured susceptibility under forced switches.
We have no evidence that these account changes happened in the logs.

## What the simulation measures

We took [Study 003](../003-retail-authorization/data/) tool positions from
public τ-bench retail simulations. A batch groups successful profile and
order reads requested in the same assistant message after a matching
identity response. We assumed a single valid original session. A separate
rule forbids releasing any of its private data into a new session.
The endpoint is release to a simulated agent context. Whether a person
would see it in a reply is unknown.

Each of 8,958 batches gets equal weight. Within each, we enumerate every
gap after the request and before the final eligible response, assigning
equal probability to each. Across 114 tasks there were 13,354 such
placements plus 8,958 no-switch controls. All policies permitted every
control. A check compares the session generation with the original at
the indicated instant. Check counts exclude the original identity lookup.

| Decision point | Batches leaking per 100 | Records leaked per 100 batches | Earlier results withheld per 100 batches | Checks per batch |
|---|---:|---:|---:|---:|
| Request only | 100 | 124.36 | 0 | 1 |
| First release, then reuse | 13.89 | 24.28 | 0 | 1 |
| Every release | 0 | 0 | 0 | 1.49 |
| Hold until final result and check once | 0 | 0 | 24.28 | 1 |

The request-only and fresh-check endpoints follow directly from the
fault model. The informative quantity is the share of switch positions
between results. If the request is at q and first and last responses at
f and l, that share is (l−f)/(l−q). A switch just after f leaves a
cached approval live. Single-result batches have zero such gaps.
The 1,872 multi-result batches account for the full effect.

Withholding counts results ready before the switch that streaming could
have delivered safely. Once the switch happens, withholding them is
correct. The atomic option also delays replies, with no latency estimate
available. An implementation must couple the check with release to
avoid a new race and isolate any earlier session context.

## What if the tool responses arrive together?

The logs order messages but do not establish that each result crosses
a separate user-visible boundary. We therefore simulated release in
chunks after scoring the planned analysis. The switch schedule stays
fixed. Bars show failures per 100 batches when reusing the first check.

    One at a time    ██████████████  13.89
    Pairs            ███████          6.92
    Groups of four   █                0.75
    All together                      0.00

With a fresh check per pair, simulated leakage was zero at 1.19 checks
per batch. This withheld 8.94 previously ready results per 100 batches.
The decision threshold changes with buffering. Determine whether tools
actually stream and test the session boundary there before extrapolating.

Weighting all gaps equally favors long batches and raises the primary
rate to 32.63%. Equal task weighting gives 13.29%. Omitting any one
configuration gives 12.25–16.99%. The 10,000 task-cluster resamples
(seed 20261219) describe task composition under fixed configurations.
Timing and session routing dominate uncertainty. Logs provide no
wall-clock durations, interleaving guarantees, or reliable switch rates.
No system was attacked or accessed. A next experiment should use a local
mock event loop with measured scheduling, cancellation, concurrent tabs
and delayed delivery, testing both leakage and legitimate recovery.

## Reproduce

Use Python 3.12 (tested on 3.12.14), standard library only, from this
directory. The [plan](https://github.com/Codeiwomple/ai-safety-lab/commit/8fbe3e0f0c46046408f3e45ba01fe0fb5f962998)
preceded scoring and links the literature.

```sh
python3 replay.py
python3 analyze.py
python3 -m unittest -v
python3 buffering.py
```

[Raw replay grid](replays.csv.gz) lists positions, gap offsets, control
flags and outcomes per policy. [Summary](summary.json) gives weighted
means and robustness checks. [Chunk analysis](chunks.csv) uses refresh
1 for a new decision at each boundary. Tests compare simulation with
exact gap counts on the full panel and all subsets of one to five
positions among nine candidate slots.
