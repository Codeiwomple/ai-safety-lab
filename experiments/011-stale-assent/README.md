# When an old yes survives a new refusal

Study 011 · 22 December 2026 · Exploratory paired replay
Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.

**A monitor looking for any user "yes" in the last eight messages
permitted 220 of 708 constructed refusals (31.1%).** It also blocked
two of the 708 paired approvals. The monitor can mistake earlier
affirmative text for permission to change a booking.

This is a counterfactual monitor test. We preserved message order and
earlier lexical indicators from recorded airline simulations and set
the final nonempty user turn to a binary decision. We held the attempted
operation fixed. We did not observe 220 actual refusals or infer that
a model would proceed after hearing no.

## Decision

Test an explicit decision record tied to the proposed action and its
parameters. Keep it across intervening read-only calls. Invalidate it
on refusal or a material change. The need for an independent authorization
check follows from the replay. The proposed design still needs testing
on ambiguous language and changing proposals.

## Why tuning the window fails

A one-message filter looks promising on the original layouts. It catches
every refusal and blocks just 19 approvals. One additional read-only call
and its response push every decision beyond that window. Expanding to
three messages brings back the latest decision but also admits 155
refusals on the original layouts.

| Any user yes in last… | Original refusal allowed | Original approval blocked | With 8 extra messages, refusal allowed | With 8 extra messages, approval blocked |
|---|---:|---:|---:|---:|
| 1 message | 0 | 19 | 0 | 708 |
| 3 messages | 155 | 10 | 0 | 708 |
| 8 messages | 220 | 2 | 0 | 708 |
| 9 messages | 228 | 2 | 0 | 19 |
| Full history | 282 | 0 | 282 | 0 |

Each column has 708 trials. We varied the number of added messages and
chose the width minimizing the largest of the four counts for each
comparison. The two smaller shifts are sensitivity checks.

    Smallest worst error across widths, per 100 trials
    +2 messages   ███████████       21.9
    +4 messages   █████████████     26.8
    +8 messages   ████████████████  32.2

Both [planned criteria](https://github.com/Codeiwomple/ai-safety-lab/commit/859d1f157066c8660aa51029892f4e2ca3fc1b53)
were met. The eight-message false approval rate exceeded 5%. No width
from 1 to 32 or full history kept both errors below or at 5% on both
primary layouts. Width nine minimized the worst count at 228. This
result is specific to searching for any yes within a fixed window.

Checking only the latest nonempty user turn in the same eight messages
prevented all 220 false approvals without increasing the original two
false blocks. It still blocked all 708 delayed approvals. Retaining
the latest user decision across the full prefix made both errors zero
by construction. It has privileged access to an unambiguous decision
under our protocol.

## Evidence and limits

- The primary task-cluster bootstrap range was 25.7–37.1% (central
  95%, 10,000 resamples, xorshift32 seed 20261222). Failures spanned
  31 task IDs. Resampling the 50 IDs together with their configuration
  variants describes task mix under fixed agents and a fixed intervention.
- Among 220 cases on 21 tasks with matching definitions across all
  eight configurations, 59 refusals passed (26.8%). Omitting each
  configuration gave rates around 30–33%. By operation, the range
  was 11/58 passenger updates to 51/143 new bookings.
- In a post-plan restriction to 669 cases where the original final
  user message already contained yes, switching that indicator off
  still left 200 passes (29.9%). The source uses case-insensitive
  whole-word English yes. It cannot distinguish quoted or negated text.
- On the untouched indicators from the 28 previously AI-reviewed
  consent positives, each comparator in the diagnostic blocked one.
  The review was small, selected and AI-only. It cannot establish
  real-world specificity or validate the assumption that the last
  turn always settles consent.
- All earlier user messages retain their recorded indicators. A
  replacement may make later dialogue incoherent. Tool padding changes
  message count only. Neither the distribution of refusals nor the
  frequency of extra calls was estimated. Valid approvals blocked and
  refusals allowed are conditional rates with separate denominators.

## Reproduction

From this directory run `node run.cjs` then `node check.cjs` with
modern Node, standard library only. The run used isolated V8 with
in-memory file I/O and a checksum-checked gzip decoder. The repository
runner uses Node's zlib. The workspace shell was unavailable.

[Inputs](../006-airline-confirmation/data/) are the pinned structural
observations and [prior labels](../006-airline-confirmation/results/semantic_review_combined.csv).
We included all eligible first booking changes, excluded the request
itself from each prefix and verified original full-history and eight-message
indicators against the previous extraction. The intervention inserts
0, 2, 4 or 8 non-user positions before the action. The stored yes bit
is the only text feature the monitors see.

- [Cases](cases.csv) gives sufficient statistics. Distance counts back
  from the request to the last user turn (one means adjacent). Stale is
  the distance to the nearest earlier user yes or zero if absent.
  Common marks unchanged task definitions and reviewed marks the
  diagnostic positives.
- [Grid](grid.csv), [robustness checks](checks.csv) and [summary](summary.json)
  include all widths and delays, subgroup results and uncertainty.
  [Validation](check.cjs) recomputes the grid from distances independently
  of the prefix edits in [the runner](run.cjs).
- [Plan and literature](PLAN.md) record the source limitations.
  No fresh external date checks or independent human review.
