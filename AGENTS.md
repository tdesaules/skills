# Repository instructions

This is a catalog of independently versioned Agent Skills. Start with README.md
for installation and the inventory. Follow `docs/ci.md` for this repository's
release process, even where it differs from the shared action catalog.

## Editing skills

- Skills live at root `<name>/SKILL.md`; `opencode/` is the retired layout.
  Keep resources inside each skill; document intentional companion dependencies
  without assuming client-specific tool IDs. Install commit with conventionalcommits.
- Initialize each new skill with `metadata.version: "0.1.0"` nested under
  `metadata`, `cliff.toml` from `skill/references/collection-cliff.toml`, and
  `CHANGELOG.md` with `# Changelog` and `## Unreleased`. The release workflow
  owns subsequent version and changelog changes.
- Add `<name>/evals/evals.json` with task cases and labeled trigger queries.
  Keep the template's `[git]` policy; customize changelog formatting as needed.
- For a change, examine the existing procedures and companion references and
  add a regression case for behavior changes. For removal, delete the entire
  skill, update the inventory and repair references from remaining skills.
- Register each skill as an explicit job named after the folder in
  `.github/workflows/development.yaml`. Check the selection key, name, source,
  version and both downstream needs/result gates. Use `(ref_type/ref_name): workflow`
  for every run title, independently of the registered skills.
  Remove these on retirement.
- Read `skill/SKILL.md` for authoring rules. Keep skills agent-neutral;
  `compatibility` names actual runtime requirements, not OpenCode. Fixed headings
  and frontmatter Examples blocks are not required.
- Skill Markdown links must stay inside that skill folder; the validator resolves
  them relative to the containing Markdown file. Update README's table for skill additions/removals.
- Prefer Python or `go run` for utilities; script interface guidance is in
  `skill/references/scripts.md`.
- `commit` owns Git mutation; `conventionalcommits` owns message semantics.
  Commit proactively by default, load conventionalcommits first, and include a why-body.
- Agent portability does not mean removing user conventions. Preserve the GitHub
  Actions CI/release/maintenance workflow split, Docker/Grype contract and the container allowlist.
  Prefer scratch where suitable; complete runtime environments may use other allowed bases.
- Security reporting in GitHub Actions is advisory, including tool/signature errors;
  keep functional tests and exact-artifact/publication failures blocking.

## Commit and release impact

Use `type(scope)[!]: description`, a blank line and a body explaining why.
Scopes are mandatory here. Inspect the staged paths before committing.

- One skill: use its exact directory name, including for addition or deletion.
  Related tests and root documentation may accompany it.
- Several skills: split independent work. Reserve `(skills)` for an indivisible
  change, including renaming a skill. Every touched skill receives the same
  commit impact because git-cliff filters by path, not scope.
- Repository only: use `actions`, `agents`, `ci`, `deps`, `docs`, `readme`,
  `release`, `repo` or `tests`. Example: `ci(actions): check commit scopes`.
  Reserve `chore(release): version X.Y.Z` for automation.

| Change | Individual skill | Catalog |
| --- | --- | --- |
| `fix` or `perf` | Patch | Patch |
| `feat` | Minor | Minor |
| `!` or `BREAKING CHANGE: ...` | Major | Major |
| Add / remove | First release 1.0.0 / removed | Minor / major |
| Other non-breaking changes alone | No bump | No bump |

Repository-only commits apply the same impact to the catalog alone. Take the
maximum across repository and skill impacts. A `fix(ci)` can therefore ship
without changing a skill version. Describe real behavior; do not force a release by
misclassifying an edit. For example `docs(helm)` alone will not republish Helm.

## Verification

From repository root, with Python 3.10+ and uv:

```bash
uv run skill/scripts/validate.py ./helm # focused skill check
uv run skill/scripts/validate.py --collection .
uv run --with PyYAML==6.0.3 python tests/run.py
```

- After committing, verify `origin/main..HEAD` with the catalog's pinned
  `steps/check/commit-messages` image as shown in `docs/ci.md`.
- For portable collection validation use `uv run skill/scripts/validate.py --collection .`.
  For a single validator test use `uv run --with PyYAML==6.0.3 python -m unittest discover -s skill/scripts -k test_links_missing_escape_and_valid`.
- The validator declares PyYAML via PEP 723; the unittest invocation needs its own
  `--with` dependency. First use may download packages.
- Collection validation scans only immediate `*/SKILL.md` files. It does not check
  evaluation JSON, root documentation links, external URLs, or skill behavior.
- For the official validator, use README's pinned upstream installation command;
  the PyPI `skills-ref==0.1.0` package exposed a different executable during review.
- `evals/evals.json` contains test specifications, not benchmark results. Follow
  `docs/evaluation.md` for isolated comparisons; templates in references also require
  target-environment validation before claiming they work.

## CI infrastructure

- This repository pilots the tag-first contract in docs/ci.md. Branches check,
  lint, build and test. Manual release prepares one commit/tag. `development`
  is push-only. Only tag pushes publish versioned skill archives via ORAS and
  the global GitHub Release, automatically backfilling missing packages.
  Run integration tests with Git and git-cliff 2.14.2 on PATH:
  `uv run --with PyYAML==6.0.3 python -m unittest discover -s tests/integration`.
- Each job uses exactly one pinned `tdesaules/github-actions/composites/` action.
  Prefix compound job names with the domain (`release-prepare`); preserve skill IDs.
  Implement its operations under `steps/` in the catalog. No local CI scripts.
  Keep the isolated Git histories for the collection's git-cliff policies
  in `tests/integration/`. Test action implementations in the catalog.
- Do not add consumer CI scripts. Skill-bundled scripts stay in their own
  `<skill>/scripts/` directory.
- Portable skill archives are qualified once on AMD64. The central catalog owns
  the CI images and their native qualification. See `docs/ci.md` for the
  full collection check with the catalog validator.

## Git

Use Conventional Commits and the proactive workflow in `commit/SKILL.md` unless the
request limits the task to review/proposal. **Never push to `main` or the default
branch.** You may push verified commits to the task's development branch and
start or rerun CI without additional approval. Never force-push. The `development`
workflow runs on push only; rerun the existing run for the intended SHA.
