# Order identifier correction

The pre-analysis plan specifies matching whole order identifiers with
at least five digits and allowing an optional hash sign. The first
implementation in c994337 incorrectly required digits alone after the
hash. A field-coverage check after the preliminary run found a letter
prefix in the benchmark, so that implementation silently discarded the
order field. The initial run detected 9/39 conversations, all via
street lines. It could not evaluate order identifiers.

The corrected implementation preserves the full alphabetic prefix,
requires five or more digits and fails on unknown formats. It never
matches bare digits in place of a prefixed identifier. We added a
regression test and reran all matches and substitutions from scratch.
This correction was made after seeing preliminary outcomes. Treat the
expanded estimate as exploratory. We also report the planned check
excluding orders, which keeps the original street/email result visible.
