# GitHub Actions: decision history and migration guide

This is the rationale for the current conventions, not a second set of defaults.
Dates and short commit IDs refer to `tdesaules/skills` unless marked **catalog**
(`tdesaules/github-actions`). Inspect a change with `git show <id>` in its
repository. Do not copy historical pins into new consumers.

## How the design changed

| Date | Decision and reason | Evidence |
| --- | --- | --- |
| 2026-10-28 | Give each technical operation an independently testable native Docker action. Separate rescanning from rebuilding and retain complete evidence across partial retries. | `ba9f4ed`, `f693e08` |
| 2026-11-06 | Move from the client-specific layout into portable Agent Skills. Define six responsibilities: check, lint, build, test, release and maintenance. Exercise dedicated source actions in the skills repository. | `a34a38c`, `0b0d0e1`, `fb89509` |
| 2026-11-06 | Report security findings and scanner/signature failures without blocking delivery. Keep functional qualification, integrity and publication failures blocking. Prefer scratch only when the runtime fits. | `a004333`, `d8afc0f` |
| 2026-11-06–07 | Separate repository CI helpers from shipped tools. Define git-cliff bumps, Keep a Changelog notes, native distribution formats and ORAS for generic artifacts. Use separate short-lived installation tokens from one bot App. | `0b581db`, `f1bb1c4`, `3c6cf0f` |
| 2026-11-11–20 | Split development, release and maintenance entrypoints. Scope the general image allowlist to delivered runtimes; the action catalog additionally checks builders and external donors. Centralize custom actions. | `988d299`, `3f970d1`, `882fd47` |
| 2026-12-11 | Make the graph visible in consumer YAML. Use Ubuntu 26.04 hosted runners and select individual Docker steps from the whole push and their dependencies. | `8dc0d2a`, `0ccac0b` |
| 2026-12-12 | Adopt tag-first delivery for skills. Give each skill its own version, git-cliff configuration and changelog, but one manual decision, one global tag and one GitHub Release. Publish individual skill archives as generic OCI artifacts. | `e6b3402`, `36734fd`, `7451b92` |
| 2026-12-12 | Stop duplicating portable checks across architectures. Preserve annotated tags during checkout. Check commit scopes against changed directories and identify runs by `(branch/main)` or `(tag/X.Y.Z)`. | `38fa7e5`, `e62a9f7`, `5974621`, `68936ca` |
| 2026-12-12 | Recover partial releases using the current workflow and the original source for each version. A Git tag is not proof of registry publication. | `b31127a` |
| 2026-12-13 | Introduce `steps/` and `composites/` without removing the old paths. Add nested discovery, one image owner per implementation, compatibility interfaces and contract tests. | **catalog** `addc1be`, `1e97ed2`, `df88094`, `298fa12` |
| 2026-12-13 | Rename the consumer entrypoint to `development.yaml`. Declare each skill explicitly, require one composite per job, select work dynamically and check registration on additions and removals. | `8975cb8`, `0312f21`, `2d2d0fb`, `51bbbff` |

## Subsequent refinements (December 13, 2026)

- `dd81787`, `329cddd`, `21a1281`: use `release-prepare` and remove manual
  recovery from `development`. The tag run handles missing packages automatically.
- `677b587`, `9616368`, `2cb6b8c`: independent application, image and chart
  versions, scope validation and a complete comparative release inventory.
- `aaac352`, `852d2b1`: restore the shared test suites, adopt Node 24 actions,
  verify SPDX file coverage, and distinguish file-only inventories from scans.
  Compare [the baseline](https://github.com/tdesaules/skills/actions/runs/49159564082)
  with [the corrected branch run](https://github.com/tdesaules/skills/actions/runs/49175365261).
  These branch results do not prove publication or maintenance.
- `a7ae633`, `a49b5e7`: use compact display-only titles without the commit body.
- **Catalog** `f49960b`: a verification and promotion helper addresses old
  controls missing nested owners. The helper's existence is not activation.

## Why preparation and publication are separate

The original flow qualified artifacts during manual preparation. The version
commit and annotated tag then triggered two push events for the same commit.
In `niri-tonic-viewer` this meant another native branch build alongside tag
verification. The chart and web release families in `llm-performance-hub`
demonstrated a simpler handoff: the manual operation versions the sources and
the tag pipeline produces the official deliverables.

For consumers, a normal branch push (including the result of a PR merge)
qualifies changes. A parameterless dispatch of `release.yaml` on `main`
updates versions and notes, writes `chore(release): version X.Y.Z`, annotates
that commit and pushes both refs atomically. The generated branch run may be
visible as skipped. The tag enters `development.yaml` for qualification,
registry distribution (`publish`) and the GitHub Release (`release`).
`maintenance.yaml` never prepares a release. Never use `[skip ci]` on the
tagged commit. Do not route ordinary development through publication.

**Exception:** a catalog whose `action.yml` embeds an immutable image digest
must obtain that digest before tagging its final metadata. Preserve its
[artifact-first qualification](catalog-qualification.md). This exception is
not a reason to run the full product pipeline during every manual dispatch.

## Two failure cases to retain as regression tests

1. **Skills 1.0.0 — annotated tag lost locally.** [The tag run](https://github.com/tdesaules/skills/actions/runs/48989365889)
   fetched the tag and then replaced its local ref with the peeled commit.
   Check out the event SHA with full history, verify the tag object separately,
   and compare its peeled commit with the immutable target. Never move a remote
   tag to fix a checkout problem.
2. **Skills 1.1.0 — incomplete registry.** [The later run](https://github.com/tdesaules/skills/actions/runs/48991416029)
   published `commit` and `conventionalcommits` but could not find
   `chezmoi:1.0.0`. Checking only the version diff missed earlier failed
   deliveries. Resolve the whole catalog. Reuse verified digests, recover
   missing versions from their original commits and block conflicting bytes.
   A manifest 404 after authentication is distinct from a failed token request,
   401, 403 or outage. The initial manual recovery input was retired in favor
   of automatic reconciliation on each new tag. `development` is push-only;
   rerunning a previous run still uses the original workflow.

## What belongs where

| Local consumer | Central composite | Central Docker step |
| --- | --- | --- |
| Events, named jobs, `needs`, job conditions, permissions, runners, timeouts and matrices | Checkout, ordering, step selection, transfers, input/output mapping and advisory reporting | One fixed Go entrypoint with its tools, tests, recipe and runtime |

GitHub has no GitLab-style YAML `include` for jobs. Reusable workflows must
live directly in `.github/workflows/` and a calling job cannot append steps.
Composites can live in nested folders and leave the graph local. Their tradeoff
is grouped logging. Use a central composite even for a single operation.
Never replace literal action references with dynamically interpolated paths.

Keep application jobs explicit. For `src → container → chart`, one matrix
cannot express `needs` between rows. For named skills, use the same qualify
composite in distinct jobs. Matrices still suit native variants and independent
publication fan-out. A component name is not its implementation family:
the `helm` skill is a portable archive, not a Helm chart.

## Migrating an existing repository

- Inventory existing events, delivery formats, Git object format and downstream
  consumers first. Preserve SHA-256 support in `niri-tonic-viewer`; its release
  notes tooling may need a temporary compatible history while source receipts
  keep the original object IDs. Do not change unrelated consumers.
- Map each component to an explicit job and each job to one catalog composite.
  Update both `needs` and result gates. Choose static job identities, dynamic
  selection, and independently gated linters. Validate the required scope against
  the changed paths before applying each component’s highest release impact.
- Introduce new interfaces alongside existing ones. Push the step revision
  before the composite revision and the catalog before consumers. Check every
  nested pin. A source Dockerfile is a bootstrap, not a published digest.
- Record local validation, native hosted qualification, image publication,
  consumer activation and hosted results separately. Do not infer completion
  from local commits or an earlier consumer run. Keep `CHANGELOG.md` for
  generated release notes; add new architectural decisions here.
