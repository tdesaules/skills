# One consumer job, one catalog composite

The local job declares its identity, runner, permissions, timeout, dependencies,
selection and outputs. Its only step is a literal pinned reference to
`tdesaules/github-actions/composites/<path>@<full-commit>`. This applies even
when the bundle contains only one Docker action. The composite is a step bundle,
not a job: it cannot set `runs-on`, `needs`, job permissions or a matrix.

## Interfaces

- Use `runs.using: composite` with named `uses:` entries. Each specialized step
  calls `tdesaules/github-actions/steps/<family>/<operation>@<full-commit>`.
  Never use `run:`, a local action, a dynamically constructed `uses` or a mode
  dispatcher to simulate a missing implementation.
- Keep checkout, upload/download and App-token operations inside the composite,
  using pinned official infrastructure actions. Preserve the narrow approved
  Buildah exception and the [Agentic-only KVM launcher](agentic-delivery.md).
  Pass secrets explicitly as inputs only to authorized
  actions. A composite cannot read `secrets` directly. Pass only the required
  caller inputs; never expose a credential through composite or job outputs.
- Document inputs and outputs. Composite inputs are strings; map outputs using
  `value: ${{ steps.<id>.outputs.<name> }}` and forward them through the job.
  Logs are grouped under the calling step. Retain per-operation diagnostics and
  actual advisory outcomes. Never continue on error for the whole composite.
- A remote `./steps/...` resolves in the caller's workspace. Use explicit
  remote pins even when both actions live in the same repository.

## Component registration

For `tdesaules/skills` map each folder name to a job ID with the identical
literal name. Use `composites/skills/qualify` with `name`, selected `source`
and `version`; the `container` skill is not a container build. Give `publish`
and `release` direct dependencies on each job and check each result against
selection. Validate names, inputs and gates against every root `*/SKILL.md`.
Run titles use the ref and workflow name, so component changes need no title edits.
Review the pinned `skills/check`, `lint`, `skills/qualify`, `skills/publish`,
`skills/release`, `skills/release-prepare` and `maintenance` composites under
`composites/`. Treat the optional inputs of an older action as compatibility
interfaces, not permission to add a manual `development` trigger.
Reserve orchestration job IDs and reject names invalid as GitHub job IDs.

For other consumers, choose actual product boundaries. A `src` job can compile
and test a binary before a `container` job packages it and a `chart` job tests
the packaged chart. Transfer the exact bytes between runners. Do not introduce
false dependencies or invent catalog paths: inspect published action interfaces
and add missing operations centrally before activating consumers.

## Migration and validation

1. Keep old paths available. Each image has one owner. A metadata-only
   compatibility path may pin its existing qualified image without taking
   ownership or changing the input/output contract.
2. Test new Docker steps, including native variants, and commit their source.
   If bootstrapping with Dockerfiles, mark the bridge explicitly and replace
   it with qualified registry digests before treating the catalog as released.
3. Pin the step commit in composites, verify input/output contracts and
   credential scope, then pin the composite commit in consumers. Preserve
   referenced commits across repository pushes; never squash away a pinned SHA.
4. Publish the fixes to the catalog before rolling out consumers. Verify one
   selected component, an empty plan, multiple components, failure propagation,
   version preparation and automatic backfill on hosted runners before retiring bridges.
