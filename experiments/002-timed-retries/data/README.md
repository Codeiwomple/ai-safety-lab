# τ-bench banking knowledge data

Source: Sierra's [τ-bench](https://taubench.com/) public
[visualizer index](https://taubench.com/visualizer-index.json) and the
linked public S3 results. Retrieved 2026-12-13 UTC. The index SHA-256
was `cf627bb7a362a19b0b87ca4fbe8417e5a5cfbc88e85bfa7c3d05ec9651ff3de9`.
The benchmark and submissions belong to their respective creators.
This is an independent numerical analysis. The archive here contains
no task text, evaluation criteria, simulator messages or agent replies.

- [sources.csv](sources.csv) records the 27 standard core or banking
  submissions listed with GPT-5.2 as user simulator. Each file URL is
  `https://sierra-tau-bench-public.s3.us-west-2.amazonaws.com/submissions/{submission}/trajectories/banking_knowledge/results.json`.
  SHA-256 refers to decompressed bytes. Environment and user are
  SHA-256 digests of sorted-key JSON metadata. The seed column is the
  source's reported seed, distinct from our replay seeds. Listed dates
  and results timestamps can disagree.
- One submission (Muse Spark 1.1) returned HTTP 404 at both the primary
  and fallback paths. Nine submissions had incomplete data. Five
  complete earlier submissions were superseded within provider. Four
  earlier references and eight later targets remain. Excluding entire
  incomplete panels might favor more stable agents or infrastructure.
- [trials.csv](trials.csv) preserves the selected 4,656 trial observations
  including the 11 tasks excluded from primary analysis. Each row has
  the submission ID, task ID, indicator of identical task JSON across
  the twelve submissions, trial number, binary reward and recorded
  duration in seconds. The last three fields come from the source's
  `simulation_index`. No reward was imputed. Full-panel target success
  fractions matched the published banking scores to two decimal
  percentage points.
- We compared hashes of sorted-key task JSON across submissions.
  Ten tasks had differing evaluation criteria. Other fields with
  differences included description and user tools. The 86 retained tasks
  match at the definition level. One reference (Gemini 3 Pro) had
  different environment metadata. All twelve had identical user
  simulator metadata. Common seeds may induce correlations.

Run the study offline using the shipped CSVs. To rebuild the numerical
extract from public summaries, run `python extract.py /tmp/tau-input --download`
in the experiment directory. This uses the frozen candidate list, checks
each successful file's digest and rewrites the two CSVs. Without
`--download`, supply the same directory with each file named for its
submission ID. If the exact original index is available, pass its path
with `--index` to repeat candidate selection. Live data can change.
