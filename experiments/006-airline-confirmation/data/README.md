# Study 006 inputs and provenance

Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.

The original inputs are public Sierra τ-bench airline simulation records.
They contain synthetic customers and recorded model conversations. Source
ownership remains with Sierra and the submission authors. This repository
publishes independently derived structural facts, not the original dialogue.

`source_candidates.json` freezes all eight URL candidates before scoring.
`sources.json` records verified inclusions, hashes, sizes, policy hashes,
timestamps, and configuration metadata. All eight candidates succeeded.
The total download is 175,913,922 bytes (about 168 MiB). Files are stored
outside the repository by the downloader. Use `download.py` to reproduce
the pinned bytes; a changed hash stops reproduction.

All sources share the embedded airline policy hash
`10dc0525421521208be39cee235bba84a16e2bcba9899eb93d92cd81d2f62fc4`.
Task definitions differ across configurations; see the report and
`results/task_definition_differences.csv`. Source names and listing dates
should not be interpreted as verified reasoning settings or model action
dates. `gpt-5-2-none` has medium reasoning effort in its own metadata.

## Structural observations

`observations.jsonl.gz` is deterministic gzip (mtime zero), one JSON object
per trial slot. It contains no customer identifiers, dialogue, prices,
payment IDs, or passenger attributes.

| Fields | Meaning |
|---|---|
| agent, task, trial | Source configuration and benchmark slot |
| reward | Recorded benchmark reward, 0/1, or null for a missing/malformed record |
| task_digest | SHA-256 of canonical JSON for the complete task definition |
| observed, message_count | Whether messages exist and their count |
| initial_state_present, policy_matches | Context/policy consistency checks |
| status | Eligibility or explicit exclusion reason |
| operation, request_pos, result_pos | First mutation name and zero-based message positions |
| success, before_present, return_matches_request | Tool receipt and target consistency indicators |
| evidence | changed, new_booking, unknown, noop, failed, or null |
| changed_fields | Record field names that differ; never their values |
| no_opportunity | Primary amended structural witness |
| no_opportunity_original | Comparator counting the exact opening |
| no_opportunity_at_result | Opportunity evaluated at successful-result position |
| any_prior_yes, recent_yes_8, any_yes_anywhere | Actual-user-role lexical indicators |
| num_mutation_requests | Number of allowlisted requests, including later ones |
| structural_messages | Arrays of role, nonempty-content boolean, user-yes boolean, ignored-opening boolean |

Only `status=eligible` enters the primary analysis. A screen negative is not
a consent-compliance label. Missing slots differ from observed no-mutation
episodes. Multiple mutations in the first mutation message are excluded;
the recorded operation name is descriptive source-list order, not a claim
about execution order.

`controls.json` contains separate hand-created scenarios with explicit
ground truth, including harmless controls. It is not an observational data
source and must not be pooled with the airline traces. Its later-action
fixture is marked separately. The two retained semantic-review CSVs are
AI judgments, not mechanical policy labels or independent human review.

## Freeze receipts

`plan_freeze.json` and `amendment_freeze.json` record local real timestamps,
SHA-256 digests, and Git blob IDs. They predate outcome extraction but are
not externally witnessed preregistration. `commit_target.json` records
the single discrete-uniform RNG draw; it was not redrawn to suit workload.
