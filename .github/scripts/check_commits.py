"""Check new non-merge commits against the skills present at each revision."""

import argparse
from functools import lru_cache
import re
import subprocess

from catalog import VERSION, git, release_subject_matches, subject


SUBJECT = re.compile(
    r"(?:feat|fix|perf|build|chore|ci|docs|refactor|revert|style|test)"
    r"\(([a-z0-9][a-z0-9-]*)\)!?: \S.*"
)
REPOSITORY = {"actions", "agents", "ci", "deps", "docs", "readme", "release", "repo", "tests"}


@lru_cache(maxsize=256)
def components(ref):
    return {path.split("/")[0] for path in git("ls-tree", "-r", "--name-only", ref).splitlines()
            if re.fullmatch(r"[a-z0-9-]+/SKILL.md", path)}


def affected(sha):
    parents = git("show", "-s", "--format=%P", sha).split()
    names = components(sha) | (components(parents[0]) if parents else set())
    paths = git("diff-tree", "--root", "--no-commit-id", "--no-renames", "-r", "-z", "--name-only", sha)
    return names & {p.split("/", 1)[0] for p in paths.split("\0") if "/" in p}


def check_commit(sha, tag=None):
    title, *body = git("show", "-s", "--format=%B", sha).splitlines() or [""]
    match = SUBJECT.fullmatch(title)
    if not match:
        return "expected type(scope)[!]: description"
    scope = match[1]
    if body and body[0].strip():
        return "separate the body from the subject with a blank line"
    reason = False
    footers = False
    for line in body:
        if re.match(r"(?i)^breaking[ -]change\s*:", line) and not re.match(r"^BREAKING[ -]CHANGE: \S", line):
            return "use BREAKING CHANGE: <migration details>"
        if re.match(r"^(BREAKING CHANGE|[a-zA-Z0-9-]+)(: | #)", line):
            footers = True
        if not footers and line.strip():
            reason = True
    if not reason:
        return "add a body explaining why the change is needed before any trailers"
    if tag or title.startswith("chore(release): version ") or title == "chore(release): prepare 1.0.0":
        # A feature branch may have integrated main's release since its last push.
        value = tag or title.split()[-1]
        if not VERSION.fullmatch(value) or not release_subject_matches(value, title):
            return f"expected {subject(value)}"
        ref = f"refs/tags/{value}"
        if value not in git("tag", "--points-at", sha).splitlines() or git("cat-file", "-t", ref) != "tag":
            return "version commits require the corresponding annotated tag"
        return None
    names = affected(sha)
    if names:
        expected = next(iter(names)) if len(names) == 1 else "skills"
        if scope != expected:
            return f"expected scope ({expected}) for {', '.join(sorted(names))}"
    elif scope not in REPOSITORY:
        return f"no skill affected; use a repository scope: {', '.join(sorted(REPOSITORY))}"
    return None


def revisions(before, tag):
    head = git("rev-parse", "HEAD")
    if tag:
        return [head]
    if before == "0" * len(head):
        before = git("merge-base", "origin/main", head)
    if len(before) != len(head) or not re.fullmatch("[0-9a-f]{40}|[0-9a-f]{64}", before):
        raise ValueError("Expected the full before SHA")
    if subprocess.run(["git", "cat-file", "-e", f"{before}^{{commit}}"]).returncode:
        git("fetch", "--no-tags", "origin", before)
    return git("rev-list", "--no-merges", f"{before}..{head}").splitlines()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--before", help="previous branch SHA; all zeros for a new branch")
    group.add_argument("--tag", help="version tag on the preparation commit")
    args = parser.parse_args()
    commits = revisions(args.before, args.tag)
    errors = []
    for sha in commits:
        error = check_commit(sha, args.tag)
        if error:
            errors.append(f"{sha[:12]}: {error}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Validated {len(commits)} commit(s)")


if __name__ == "__main__":
    main()
