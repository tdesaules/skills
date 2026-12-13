"""Prepare one catalog commit; only a main-branch dispatch may push it."""

import base64
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess

from catalog import FIRST, INITIAL, git, numbers, previous, subject, version, versions
from check_commits import REPOSITORY


def bump(value, level):
    major, minor, patch = numbers(value)
    return {1: f"{major}.{minor}.{patch+1}", 2: f"{major}.{minor+1}.0",
            3: f"{major+1}.0.0"}[level]


def cliff(config, *args):
    return subprocess.check_output(["git-cliff", "--config", config, *args], text=True).strip()


def changelog(directory, value, body):
    path = directory / "CHANGELOG.md"
    marker = "# Changelog\n\n## Unreleased"
    text = path.read_text()
    if not text.startswith(marker) or not body:
        raise ValueError(f"Missing Unreleased section or notes: {path}")
    history = text.removeprefix(marker)
    day = datetime.now(timezone.utc).date()
    prior = f"\n\n{history.strip()}" if history.strip() else ""
    path.write_text(f"{marker}\n\n## {value} - {day}\n\n{body}{prior}\n")
    return path


def entries(config, *args):
    context = json.loads(cliff(config, "--context", *args))
    return [c for release in context for c in release["commits"] if not c["merge_commit"]]


def impact(c):
    return 3 if c["breaking"] else 2 if c["group"] == "Added" else 1


def prepare():
    base = previous("HEAD")
    old = versions(base)
    current = versions("HEAD")
    changes = []
    files = []
    if base:
        for c in entries("cliff.toml", f"{base}..HEAD"):
            if c["scope"] not in REPOSITORY:
                continue
            kind = {"Fixed": "fix", "Added": "feat", "Changed": "change"}[c["group"]]
            prefix = "**Breaking:** " if c["breaking"] else ""
            changes.append((impact(c), f"{kind}: **{c['scope']}** — {prefix}{c['message']}"))
    for name, value in sorted(current.items()):
        directory = Path(name)
        config = directory / "cliff.toml"
        if value != old.get(name, INITIAL):
            raise ValueError(f"{name}: metadata.version is managed by release")
        if name not in old:
            target, level = FIRST, 2
            notes = cliff(config, "HEAD..HEAD", "--with-commit", f"feat: introduce {name}")
        else:
            args = ["--include-path", f"{name}/**", f"{base}..HEAD"]
            commits = entries(config, *args)
            if not commits:
                continue
            if any(c["scope"] not in (name, "skills") for c in commits):
                raise ValueError(f"Scope does not match {name}")
            level = max(map(impact, commits))
            target = bump(value, level)
            notes = cliff(config, *args)
        source = directory / "SKILL.md"
        text, count = re.subn(r'^  version: "[^"]+"$', f'  version: "{target}"',
                              source.read_text(), count=1, flags=re.MULTILINE)
        if count != 1 or version(text) != target:
            raise ValueError(f"Cannot update metadata.version in {source}")
        source.write_text(text)
        files.extend([source, changelog(directory, target, notes)])
        kind = {1: "fix", 2: "feat", 3: "change"}[level]
        changes.append((level, f"{kind}: **{name}** {old.get(name, 'new')} → {target}"))
    for name in sorted(old.keys() - current.keys()):
        changes.append((3, f"remove: **{name}** (previously {old[name]})"))
    if not changes:
        print("No releasable changes.")
        return None
    tag = bump(base, max(level for level, _ in changes)) if base else FIRST
    args = [arg for _, msg in changes for arg in ("--with-commit", msg)]
    body = cliff("cliff.toml", "HEAD..HEAD", *args)
    if base:
        body += f"\n\n[Full changelog](https://github.com/{os.environ['GITHUB_REPOSITORY']}/compare/{base}...{tag})"
    files.append(changelog(Path("."), tag, body))
    git("add", "--", *files)
    git("commit", "-m", subject(tag), "-m",
        "Bind the distributed skill versions and release notes to one reproducible source revision.")
    git("tag", "-a", tag, "-m", f"Skills {tag}")
    print(body)
    return tag


def main():
    if os.environ["GITHUB_REF"] != "refs/heads/main" or os.environ["GITHUB_EVENT_NAME"] != "workflow_dispatch":
        raise ValueError("Dispatch release on main only")
    token = os.environ.pop("APP_TOKEN")
    sha = os.environ["GITHUB_SHA"]
    if git("status", "--porcelain") or git("rev-parse", "HEAD") != sha:
        raise ValueError("Expected clean dispatch revision")
    git("config", "user.name", "skills-release[bot]")
    git("config", "user.email", "skills-release[bot]@users.noreply.github.com")
    tag = prepare()
    if not tag:
        return
    auth = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    os.environ.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
                      GIT_CONFIG_VALUE_0=f"AUTHORIZATION: basic {auth}")
    if git("ls-remote", "origin", "refs/heads/main").split()[0] != sha:
        raise ValueError("main advanced; dispatch again")
    if git("ls-remote", "origin", f"refs/tags/{tag}"):
        raise ValueError("Tag already exists")
    git("push", "--atomic", "origin", "HEAD:refs/heads/main", f"refs/tags/{tag}")


if __name__ == "__main__":
    main()
