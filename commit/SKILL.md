---
name: commit
description: >-
  Use when staging or committing Git changes, completing implementation work with
  proactive commits, splitting mixed diffs, amending/fixing up unpublished local
  history, or pushing development commits and running or rerunning their CI.
  Commit one logical unit at a time with a subject and why-body. Load
  conventionalcommits first; message-only requests remain its scope.
license: GPL-3.0-or-later
compatibility: Requires Git, the conventionalcommits companion skill, and the repository's configured checks and hooks.
metadata:
  version: "1.4.0"
---

# Commit workflow

## Scope

Proactive by default: after implementation work, inspect, group, stage and commit
the task's changes without asking for routine approval. Include one logical unit
per commit and a meaningful subject plus a body explaining why. Respect explicit
review-only, proposal-only, or no-commit requests and repository restrictions.
Stop on empty groups, secrets, unresolved hook/check failures, genuinely ambiguous
ownership/splits, or a rewrite of published history.

## Development pushes and CI

Never push to `main` or the repository's default branch. Check the actual remote
destination, including any refspec, even when working on a development branch.
Unless repository or task instructions are stricter, you may push verified
commits to the task's development branch without additional approval. Review
outgoing commits and push only that branch, creating it or updating it by
fast-forward. A local commit alone does not require a push.

You may start or rerun CI without additional approval. Check the workflow,
ref and commit SHA first; reuse a run already triggered by the push. Report
the run link and observed status. This permission does not cover releases
or deployments.

For a Sortie ticket, publish only if the repository explicitly opts in and its
workflow delegates publication. Use its configured publisher in the managed
checkout, for the current issue's exact `sortie/<issue>` branch only. Reuse
the same draft PR and publish fast-forward commits. A branch prefix by itself
is not authorization. Never force-push, push tags or push the target branch.

## Required companion

Load and read `conventionalcommits` before drafting or creating commits; it is the
single source of truth for message format. Use the client's skill-loading mechanism
or read the installed companion's SKILL.md directly, without assuming a specific
tool name or installation path. If unavailable, report the missing prerequisite
instead of silently skipping it. Install both skills together.

## Workflow

1. Inspect `git status --short`, `git diff`, `git diff --cached`, and
   `git log --oneline -10`. Read repository instructions. Account for pre-existing
   staged changes, untracked files, and partially staged files before touching the index.
2. Group changes by independently revertible intent. Identify separately versioned
   components and check whether releases select paths, scopes or both. Split
   unrelated component changes, especially when their release impacts differ.
   Keep a feature with its necessary tests/docs. For an indivisible cross-component
   change, follow the repository's shared-scope convention. Explain genuinely
   ambiguous groups before staging rather than guessing ownership.
3. Stage explicit paths per group; stage only the intended hunks in mixed files.
   Use an index-only patch when no interactive terminal is available. Do not reset,
   overwrite, or include unrelated staged work. If the current index cannot be
   safely separated with the available tools, report the conflict. Leave automated
   version bumps, changelog updates and release tags to the release workflow
   unless explicitly requested or required for component initialization.
   In `tdesaules/skills`, keep a repository-only repair separate from skill
   edits. After a failed tag, commit the fix on main and let normal release
   preparation advance the catalog. Never move the tag or edit skill versions
   to trigger recovery.
   For `tdesaules/github-actions`, verify the step's published digest and
   platforms before committing a composite pin. Commit the public interface,
   the composite and the calling workflow in dependency order. Keep the
   referenced commits reachable; never squash an active pin. A step change
   and an independent composite change are separate units, even if one
   workflow will qualify both.
   For Agentic updates, commit each affected published bundle separately.
   Verify catalog publication before changing consumer pins. Preserve those
   commits when merging concurrent release history.
4. Follow the loaded conventionalcommits skill. Draft a concise imperative subject
   and **always include a body explaining why** the change is needed, not a narration
   of changed lines. Do not invent rationale; resolve missing consequential intent.
5. Select checks from staged inputs, affected dependants and required prerequisites.
   Never narrow them to the proposed scope or skip packaging solely for `docs`.
   Check each staged unit independently, even if a later commit will undo it.
   Re-read `git diff --cached` before committing.
   Verify that the proposed scope matches the staged components, including
   deleted and renamed paths. Stop on empty groups, credentials or check failures. Do not
   bypass hooks. If a hook modifies files, inspect and stage only intended fixes.
6. Commit each unit, then inspect `git show --stat HEAD` and `git status --short`.
   Confirm the committed content and that unrelated work remains intact.

## Amend and fixup

Only rewrite history when the request/policy authorizes it and the commits are
known to be unpublished. Inspect upstream configuration and
`git branch -r --contains <commit>`; absence from cached remote refs is not proof
of non-publication when refs are stale or another remote exists. If uncertain,
ask or create a new commit when that satisfies the request.

Use `git commit --amend` for the last local commit or a fixup plus autosquash for
older local commits. Use a noninteractive sequence editor only with an inspected,
explicit rebase plan. Never infer unpublished status from `git status -sb` alone.

## Output

Report commit hashes and subjects, checks run, and remaining changes/blockers.
For a proposal-only request, return groups and draft messages without changing Git.
