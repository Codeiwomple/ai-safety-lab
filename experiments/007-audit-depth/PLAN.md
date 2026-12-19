# Study 007R | How many attempts should a privacy reviewer read?
2026-12-18. Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
Draw 9 via 1 + floor(10 * Math.random()) in V8. Plan recorded in the
analysis session before scoring, bundled later.

## Safety decision
A reviewer certifying retail assistants might inspect one transcript
per scenario. Stochastic disclosures may go unseen. Concentrating on
tasks with historical incidents may instead hide new failures. Decide
how to distribute a fixed human text review budget before approving
an agent. No current verification metadata is available for triage.
Only detected failures can be escalated. This simulates an ideal reviewer,
with no claim about deployment, actual authorization or human accuracy.

Use 005 trials.csv at b12c8ec5f0054060d470fea0506524deed8256a5.
Positive = frozen Study 004 pre-verification exact record disclosure.
Unit = task x held-out configuration with at least one positive trial,
including failed tasks. Prior aggregate outcomes and Study 006R task
results are known. Reuse is exploratory. Other configurations form a
reference panel, not temporal history.

Budget 112 observed transcripts per configuration, no replacement.
Each task's trials are uniformly shuffled, independent of scores.
Compare breadth (one per task before repeating, random task order),
depth (all attempts per task in random order), targeted depth (all,
rank by fraction of other configurations' observed trials positive,
random ties), and hybrid (all attempts on tasks with any historical
positive, then breadth on remaining tasks). No stopping after hits.
H1: hybrid finds at least 1.5 times the positive cases of breadth
and gains at least one expected case over targeted depth. Require
both point thresholds for a recommendation over both. Count unique
positive cases found, unseen-by-history cases, incidents found,
negative transcripts reviewed and street-positive cases found.
Report budgets 48 and 224. Control for missingness with complete
32-slot tasks at 56 reviews. Use 10000 randomizations with shared
orders per draw, xorshift32 seed 20261218. Report simulation error
for differences, not population confidence. Validate breadth at
112 and hybrid on historically positive tasks by exact probabilities.
Post-plan checks should distinguish history quality from repeat depth.
No claim of independent replication or priority.
