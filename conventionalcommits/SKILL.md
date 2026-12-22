---
name: conventionalcommits
description: >-
  Use when drafting or reviewing Conventional Commits messages, choosing feat/fix
  or another type and required repository scope, checking type(scope): syntax,
  or describing BREAKING CHANGE footers. Interpret a supplied diff to explain
  message choices. Covers message semantics, not staging,
  committing, rewriting history, or configuring release automation.
license: GPL-3.0-or-later
metadata:
  version: "1.2.0"
  audience: developers
  workflow: git-commit-message
---

# Conventional Commits

## What I do

- Draft commit messages in `<type>(<scope>)[!]: <description>` format with a reason body and optional footers
- Choose the right type (`feat`, `fix`, `docs`, `refactor`, `chore`, ...) and flag breaking changes (`!` / `BREAKING CHANGE:`)
- Review a staged diff and propose a correctly scoped, concise subject line

## When to use me

Use me when creating git commits, writing commit messages, or checking message format.
Use ONLY for commit messages per Conventional Commits v1.0.0, not for changelogs, versioning tooling, or branching strategy.
Inspect the supplied diff before asking; ask only when the missing intent changes the message.

## Format: project policy versus specification

**Require a scope for this user's repositories** unless the user or a target
repository explicitly requires a different format. Use a scoped subject even
when older commits omit the scope or a permissive validator accepts them.
For a standards-only review, distinguish a valid unscoped Conventional Commit
from a violation of the user's project convention.

```text
<type>(<scope>): <description>

<why this change is needed>

<optional footers>
```

- Use a lowercase type and one canonical, nonempty scope. No spaces before
  `(`, inside the scope or before `:`. Follow the colon with one space and
  a nonempty concise description. Prefer lowercase ASCII letters, digits and
  hyphens unless the target repository defines other canonical names.
- Breaking changes use `type(scope)!: description` or a `BREAKING CHANGE: ...`
  footer (or both). Put `!` after `)`, never before `(` or after `:`.
- The standard makes both scope and body optional. The user's `commit`
  workflow requires a blank line and a body explaining **why** for every
  actual commit. For a subject-only request return just the scoped subject.
- Separate footers from the preceding paragraph with a blank line. Use
  `Token: value` or `Token # value`; `BREAKING CHANGE` and `BREAKING-CHANGE`
  are uppercase synonyms. Give migration guidance for incompatible changes.

## Rules

1. `feat` = new feature (SemVer MINOR). `fix` = bug fix (SemVer PATCH).
2. Breaking change (SemVer MAJOR) = `!` in prefix and/or `BREAKING CHANGE: <description>` footer. Applies to any type.
3. Standard matching is case-insensitive except for uppercase breaking footers.
   This user's project convention uses lowercase types and scopes.
4. Prefer one logical change per commit. A feature with its tests and docs remains one unit; multiple file types do not require a split.
5. Keep the subject concise (aim <= 72 chars), imperative mood, no trailing period.

## Choose a scope

Read the repository's contribution rules and check how its release tooling
selects components. Start with the project's documented scopes and ownership
rules. Cross-check staged paths, renames, deletions and any commit validator.
If the diff does not establish a meaningful scope, ask for the affected
component instead of inventing one. Never write the placeholder `(xxx)`.

The scope names the owner of this change, not the jobs to run. Do not list
downstream consumers just because they need testing. For example, a change
only to the API handler is `feat(src)` even if CI tests its container too.
Choose the type for the actual impact: `docs(helm)` can require packaging a
shipped guide without becoming a `fix`. Never choose a scope to bypass CI.

- If the component is `helm`, prefer `fix(helm): correct chart validation`
  over a generic scope like `files`. Use the project's infrastructure scopes
  for repository-only changes.
- A path-based release planner can apply `feat(helm)` to **every** component
  touched, even when only `helm` is named. Flag mismatches and recommend
  separate messages for independent changes. Use a shared scope only for one
  indivisible change where the project permits it.
- If a project uses scopes to select releases, follow its exact names. Do not
  assume git-cliff uses scopes, or that `perf` implies a patch unless configured.
  Choose the type from the actual impact, never to force a release.

### Repository examples

- In the component graph of `tdesaules/github-actions`, derive the scope
  from the public directory, replacing `/` with `-` after the singular prefix.
  `steps/lint/lychee` → `fix(step-lint-lychee): respect host limits`;
  `composites/maintenance` → `feat(composite-maintenance): report unavailable links`.
  Do not use the historical GHCR image ID as the scope. Split independent
  changes; reserve `catalog` for an indivisible cross-component migration.
  Shared build inputs can affect multiple binaries without changing the owner
  of the shared code. Reserve `chore(release): version X.Y.Z` for automation.
- For `tdesaules-agentic/agentic-runtime` use `runtime`; for
  `tdesaules-agentic/gondolin-image` use `guest`. Workflow changes use
  `actions` or `ci`; `test.sh` and `tests/` accept `tests` or the product.
  Use `deps` only for eligible dependency paths such as `renovate.json`,
  package manifests and `Containerfile`. Check every path in mixed commits.
- In `tdesaules/skills`, use the exact affected skill name, including hyphens:
  `fix(github-actions): correct release routing`. Include related root docs
  and tests with that skill. `skill` is the authoring skill; `skills` is only
  for an indivisible change across multiple skills, including a rename.
- For repository-only work there, use `actions`, `agents`, `ci`, `deps`,
  `docs`, `readme`, `release`, `repo` or `tests`. Examples: `ci(actions): ...`,
  `docs(readme): ...`, `docs(agents): ...`. Reserve `chore(release): version X.Y.Z`
  for release automation. Check the actual rules in other repositories.
  A repair to broken CI is `fix(ci)` (catalog patch only); routine workflow
  configuration is `ci(actions)` (no bump). Repository-only `feat` and breaking
  changes contribute minor and major impact respectively to the catalog alone.
- In a project with independently versioned `src`, `container` and `chart`,
  use `feat(src): ...`, `fix(container): ...` or `fix(chart): ...` according
  to the component's own impact. Split independent edits. A new API feature
  does not imply a feature in the image packaging or Helm chart.
- Flag `fix: missing scope`, `fix(): empty scope`, `feat!(api): wrong order`,
  `fix(helm):missing space` and `fix(helm): ...` for a container-only change.
  Explain which problem is syntax, project policy or ownership.

## Type lookup

Pick the type matching what changed, not how it felt to write:

| type       | when to use it                                              |
| ---------- | ----------------------------------------------------------- |
| `feat`     | new user-visible capability                                 |
| `fix`      | corrects broken behavior                                    |
| `docs`     | documentation only (a typo fix in prose is `docs`, not `fix`) |
| `style`    | formatting only, no logic change                            |
| `refactor` | restructures code without changing behavior                 |
| `perf`     | performance improvement without behavior change             |
| `test`     | tests only                                                  |
| `build`    | build system, dependencies, tooling config                  |
| `ci`       | CI pipeline configuration                                   |
| `chore`    | maintenance fitting nowhere else                            |
| `revert`   | reverts a previous commit                                   |

## Splitting changes into commits

Propose independently revertible groups for unrelated changes. Keep necessary tests and docs with their implementation. This is message advice, not authorization to stage or commit.

## Examples

```text
feat(src): accept batched readings

Clients need to send a batch without paying for one HTTP round trip per reading.
```

```text
feat(chart)!: require the new service port key

Remove the ambiguous legacy key so the service and probes use the same port.

BREAKING CHANGE: replace `port` with `service.port` in deployment values.
```

```text
fix(container): include the runtime certificate bundle

The API cannot validate upstream TLS certificates without the trust store.
```

```text
docs(readme): clarify installation paths

Users were copying the instructions without the required reference files.
```

## Workflow and output

1. Read the supplied change summary/diff and repository message conventions. If
   inspecting Git, include the staged diff; do not assume the working diff is the commit.
2. Identify intent, affected public interface, and any breaking change. Do not invent
   issue references or infer a breaking change merely from a large diff.
3. Choose a type and verify the required scope. Distinguish specification requirements from
   local style: lowercase types, imperative wording, and 72-character subjects are
   conventions; types beyond feat/fix do not have an inherent SemVer effect.
4. Return the proposed message in a code block with a short rationale when ambiguous.
   Check punctuation, footer syntax, and whether the breaking description explains
   impact/migration. Do not modify the index or history for message-only requests.

## References

- Spec v1.0.0: https://www.conventionalcommits.org/en/v1.0.0/
- Commitlint conventional types: https://github.com/conventional-changelog/commitlint/tree/master/@commitlint/config-conventional
- Git trailers: https://git-scm.com/docs/git-interpret-trailers
- SemVer: https://semver.org
