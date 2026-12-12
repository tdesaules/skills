"""Freeze the target revision, original package sources and reused GHCR digests."""

import json
import os

from catalog import VERSION, git, output, previous, selection, versions
from registry import manifest


def plan(tag, recovery=False):
    if not VERSION.fullmatch(tag):
        raise ValueError("Expected a stable catalog version, e.g. 1.1.0")
    target = git("rev-parse", f"refs/tags/{tag}^{{commit}}")
    if not recovery and target != git("rev-parse", "HEAD"):
        raise ValueError("Tag does not match the push revision")
    changed = selection(tag, target)
    current = versions(target)
    sources = {}
    reused = {}
    missing = set()
    for name, value in current.items():
        existing = manifest(name, value)
        if existing:
            reused[name] = existing
        # Changed versions still get a byte-for-byte comparison on retries.
        if name in changed:
            sources[name] = target
        elif not existing:
            missing.add(name)

    # A later docs-only edit can change the directory without a version bump.
    # Only the release that introduced the version is a valid rebuild source.
    revision = target
    while missing:
        prior = previous(f"{revision}^")
        if not prior:
            raise ValueError(f"No original release for {sorted(missing)}")
        revision = git("rev-parse", f"refs/tags/{prior}^{{commit}}")
        introduced = selection(prior, revision)
        for name in sorted(missing.intersection(introduced)):
            if introduced[name] != current[name]:
                raise ValueError(f"Inconsistent release history for {name}")
            print(f"Recovering {name}:{current[name]} from {prior} ({revision})")
            sources[name] = revision
            missing.remove(name)
    return {"tag": tag, "target": target, "sources": sources, "reused": reused}


def main():
    recovery = os.environ["GITHUB_EVENT_NAME"] == "workflow_dispatch"
    if recovery and os.environ["GITHUB_REF"] != "refs/heads/main":
        raise ValueError("Recover releases from main only")
    tag = os.environ["RECOVER_TAG"] if recovery else os.environ["GITHUB_REF_NAME"]
    result = plan(tag, recovery)
    output("target", result["target"])
    output("tag", tag)
    output("plan", json.dumps(result))


if __name__ == "__main__":
    main()
