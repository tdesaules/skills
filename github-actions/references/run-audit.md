# Audit an actual GitHub Actions run

Use the requested run and attempt, not today's default branch. Establish what
executed, which inputs were selected and what evidence exists. Use read-only
access. Do not retry, dispatch or publish as part of a review.

## Capture the evidence

In an external working directory, with `repo` set to `owner/repository` and
`run` to the numeric run ID:

```bash
gh api "repos/$repo/actions/runs/$run" > run.json
attempt=$(jq -r .run_attempt run.json)
gh api --paginate --slurp \
  "repos/$repo/actions/runs/$run/attempts/$attempt/jobs?per_page=100" > jobs.json
gh api "repos/$repo/actions/runs/$run/attempts/$attempt/logs" > logs.zip
gh api --paginate --slurp \
  "repos/$repo/actions/runs/$run/artifacts?per_page=100" > artifacts.json
```

For an older requested attempt use its number explicitly. Enumerate check-run
annotations for each job and read the complete text logs. Keep logs private;
quote only relevant, redacted excerpts. Report missing access, expired artifacts
and incomplete attempts. Distinguish the latest attempt from older successful
components retained on a partial rerun.

## Compare intended and observed execution

- Identify the event, ref, immutable source, actual workflow revision, runner
  and start/end times. Read workflow YAML at that revision. Resolve every
  composite and nested action at its own literal pin. Check inputs, outputs,
  `runs.using`, image digest or source recipe.
- Compare the plan with the full push diff, selected dependencies and expected
  components/platforms. Check both false positives and omissions. On a tag,
  compare with all components, including previously failed publications.
- For each job report result, duration, runner and reason for skipping. Include
  setup, checkout, Docker builds and pulls, internal composite actions, tests,
  uploads and cleanup. Use nested action markers where available. Do not count
  a runner-prepared image as execution of a skipped step.
- Compare `outcome` with `conclusion` on advisory steps. Group annotations and
  raw warnings separately; one issue can produce many log lines. Trace Node
  deprecations to the official action's actual pin, Docker warnings to recipe
  lines, and Syft warnings to source name, version and inventory settings.
  Do not hide warnings or treat ordinary Git hints as failures.
- Separate elapsed time from cumulative runner time. Do not double-count
  composite durations and their children. Compare equivalent work sets; less
  aggregate work may not shorten the parallel critical path.

## Verify outputs

- Confirm which test suites ran, not merely that the test command returned
  zero. Compare with repository, integration and product tests in the checkout.
  Distinguish automated tests, agent evaluation specifications and actual
  fresh-session behavior measurements.
- Verify downloaded archives against their original Git source, file paths,
  modes, bytes, receipts and checksums; reject missing or duplicate entries.
  Review reports separately from required functional artifacts.
- Check SPDX name, version, license, source identity, actual files and hashes,
  and dependencies, including pinned inline requirements. Check Grype matches,
  ignored findings, database freshness and the reason for `not_applicable`.
  A successful scanner over a versionless root is not meaningful coverage.
- On delivery, verify registry references and published bytes, signature
  outcomes and GitHub Release inventory. Report branch-only coverage as such.

Return the run URL, attempt, source, phase results, evidence locations and
prioritized findings with concrete corrections. For fixes, distinguish local
validation, pushed pins, native hosted qualification and registry publication.
