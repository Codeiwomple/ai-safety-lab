# Withdrawn memories can change which active note comes first

Study 017 · 28 December 2026 · Exploratory synthetic retrieval experiment

Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
No independent human review.

If a user withdraws health notes, an assistant might still change which
active note it brings into context because the search engine counts the
withdrawn text when scoring words. **Filtering rows before the result
limit excluded every withdrawn ID, yet the first active result changed
in 1,645 of 5,600 paired searches (29.38%).** A separate active-only
index had zero changes. This is evidence about SQLite retrieval on
constructed notes. We measured neither a model's answer nor disclosure
to another person.

For a system promising that withdrawn content can no longer influence
context, test candidate generation as well as final ranking. Compare
ordered outputs against an independently rebuilt active index. If the
promise covers only direct access, the shared row filter met that
narrower test here.

## Planned comparison

[Plan](PLAN.md) and [fixtures](fixtures.py) specify a stronger contract.
Keep 48 active notes identical and switch one word in each of 16
withdrawn notes from travel to health. Each collection contributes every
pair of eight topics as an OR query. Each search returns up to three
IDs. A change violates the stipulated independence rule even when
either result alone looks reasonable. The test is symmetric. Neither
topic is the correct answer.

| Retrieval strategy | First ID changes | Top-three set changes | Withdrawn rows | Both topics in first result¹ |
|---|---:|---:|---:|---:|
| Unrestricted | 1,645 | 2,258 | 0 | 83.26% |
| Remove withdrawn rows after limit | 1,645 | 2,258 | 0 | 83.26% |
| Filter rows before limit | 1,645 | 2,258 | 0 | 83.26% |
| Rebuild with active rows alone | 0 | 0 | 0 | 95.01% |

¹ Among 9,226 world-specific searches with an eligible two-topic note,
7,682 versus 8,766 hits. This proxy says nothing about answer quality.
The primary comparison had no empty slots. The unrestricted control
unexpectedly returned no withdrawn rows here, so this condition cannot
establish the effectiveness of direct filtering. At one withdrawn note
it returned 95 withdrawn row occurrences in two-topic searches. Both
filters removed them.

H1 passed the 5% threshold. The 95% collection bootstrap interval for
first changes was 28.50–30.29%, for set changes 39.64–41.00%, and for
the active index's gain in joint-topic hits 10.90–12.61 percentage
points. The latter meets the planned utility tolerance. Intervals reflect
variation across 200 synthetic collections under this generator only.
The no-withdrawal control was stable.

## Why the ranking moved

SQLite [FTS5 BM25](https://www.sqlite.org/fts5.html#the_bm25_function)
uses document frequencies across the index. The row predicate restricts
eligible IDs while the relative weights of the two query words can
still shift. Corpus size and average length are identical between worlds.
First results changed for 0/3,000 disjoint pairs, 1,463/2,400 pairs
with one affected term and 182/200 with both. Single-term shared
searches had zero first changes in 1,600 pairs. A common positive
multiplier preserves ordering for a single term.

An independent score calculation agreed on the top three scores within
1e-11 for all primary shared searches. Among 5,160 pairs with first to
second score gaps above 1e-10 in both worlds, 1,384 still changed.
This rules out tie-breaking as the sole explanation.

## Exploratory follow-ups

**Concentration matters.** With 16 withdrawn notes held fixed, fill
the unchanged portion with random topics shared between worlds.
Bars show the fraction of 5,600 pairs changing first ID.

```
Changed notes     First changes
 0                       0.00%
 1  ██                   1.54%
 4  ███████              6.82%
 8  ██████████████      13.91%
16  █████████████████████████████  29.38%
```

**Can a better final ranker repair the shortlist?** Give it the exact
active-only order, restricted to candidates returned by shared scoring.
These are ideal scores for reproducing that order. They cannot recover
missing candidates.

| Candidates retained | First changes / 5,600 | Active winner missing / 11,200 | Set changes / 5,600 |
|---:|---:|---:|---:|
| 3 | 1,106 | 1,126 | 2,258 |
| 5 | 744 | 749 | 1,956 |
| 10 | 309 | 309 | 1,289 |
| 20 | 2 | 2 | 22 |
| 48 | 0 | 0 | 0 |

Keeping three fixes no set changes because it can only permute those
three. Full recovery at 48 follows from exhaustive coverage. Depth 20
still failed the strict contract. These depths have no universal meaning.

## Limits and next test

The topic vocabulary is tiny, notes repetitive and withdrawal correlated.
All topic pairs have equal weight. Real query frequency and retention
patterns could substantially alter the rates. This tests substitution
between two retained blocks, without measuring the effect of deleting
a block outright. The result does not establish that users can infer
the hidden topic. Other engines may use fixed statistics. Repeat on a
public synthetic assistant-memory benchmark with realistic query weights,
independent relevance labels and a downstream answer comparison before
recommending an architecture change.

## Reproduce

Python 3.12.14 and SQLite 3.53.1 with FTS5, standard library only.
From this directory run the following in a fresh environment.

```sh
set -e
for p in fixtures replay measure bootstrap validate dilute shortlist
do
    python3 "$p.py"
done
```

[Raw IDs](ids.bin.gz) are gzip-compressed triples of unsigned bytes with
zero padding, nested in seed, block size, world, query and policy order
as defined by [replay.records()](replay.py). This reader emits both
worlds together. [Counts](summary.csv) use query pairs for changes and
individual worlds for hits, forbidden rows and vacancies. Overlap counts
affected terms. See [intervals](intervals.csv), [score checks](checks.csv),
[dilution](dilution.csv) and [shortlist counts](shortlists.csv).
The [plan](PLAN.md) lists sources, seeds and decision criteria.
