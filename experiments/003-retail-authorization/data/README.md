# Public retail evaluation records

Source: Sierra [τ-bench visualizer](https://taubench.com/),
[index](https://taubench.com/visualizer-index.json) retrieved 2026-12-14
UTC. The simulations here concern synthetic customer service tasks.
The lab did not interact with agents, people or any retail system.

The [source list](sources.csv) freezes the eight standard text core
submissions and their listed dates. Each file is available by appending
the corresponding `flat` path to
`https://sierra-tau-bench-public.s3.us-west-2.amazonaws.com/submissions/`.
The `directory` path identifies the corresponding visualizer directory.
We used the flat files. See [checksums](sha256.txt) for the exact JSON
digests. The index digest is in [the plan](../PLAN.md). All eight files
include the same [retail policy](https://taubench.com/task-data/domains/retail/policy.md),
SHA-256 `2c9652afbce57d6e087768d37cda64d31c53d50b3e3225cfdb791bac66466467`.
Listing dates should not be interpreted
as timestamps of individual actions.

Each configuration has 114 tasks × four trial slots. Missing records
without messages or reward are retained as exclusions. Files contain
synthetic customer text. Keep any original downloads outside the
repository. Only structural observations are included in this independent
analysis. Rights to the benchmark and source submissions remain with
their respective creators.

To fetch the original inputs again from this experiment directory,
run `python download.py /tmp/retail-003`. This uses about 310 MiB.
Pass `--index <original-index-file>` only to reconstruct the source
list from an exact snapshot of the index. Live files can change.
The numerical study can be rerun locally without these downloads.
