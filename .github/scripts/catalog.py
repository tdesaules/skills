"""Shared release identities. All paths are relative to a clean checkout."""

import os
import re
import subprocess

import yaml


VERSION = re.compile(r"(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}", re.ASCII)
INITIAL = "0.1.0"
FIRST = "1.0.0"


def git(*args):
    return subprocess.check_output(["git", *args], text=True).rstrip("\n")


def previous(ref):
    tags = git("tag", "--merged", ref, "--sort=-version:refname").splitlines()
    return next((tag for tag in tags if VERSION.fullmatch(tag)), None)


def version(text):
    metadata = yaml.safe_load(text.split("\n---", 1)[0])["metadata"]
    value = metadata["version"]
    if not VERSION.fullmatch(value):
        raise ValueError(f"Invalid skill version: {value}")
    return value


def versions(ref):
    if not ref:
        return {}
    paths = git("ls-tree", "-r", "--name-only", ref).splitlines()
    return {path.split("/")[0]: version(git("show", f"{ref}:{path}"))
            for path in paths if re.fullmatch(r"[a-z0-9-]+/SKILL.md", path)}


def output(key, value):
    with open(os.environ["GITHUB_OUTPUT"], "a") as stream:
        print(f"{key}={value}", file=stream)


def subject(tag):
    return f"chore(release): version {tag}"


def release_subject_matches(tag, message):
    legacy = tag == FIRST and message == "chore(release): prepare 1.0.0"
    return message == subject(tag) or legacy


def selection(tag, revision="HEAD"):
    current = versions(revision)
    if not tag:
        return current
    if not VERSION.fullmatch(tag) or git("cat-file", "-t", f"refs/tags/{tag}") != "tag":
        raise ValueError("Expected an annotated stable SemVer tag")
    if git("rev-parse", f"refs/tags/{tag}^{{commit}}") != git("rev-parse", revision):
        raise ValueError("Tag does not identify this checkout")
    git("merge-base", "--is-ancestor", revision, "origin/main")
    message = git("log", "-1", "--format=%s", revision)
    if not release_subject_matches(tag, message):
        raise ValueError("Expected the preparation commit")
    base = previous(f"{revision}^")
    old = versions(base)
    if not base and tag != FIRST:
        raise ValueError("Initial release must be 1.0.0")
    if base and numbers(tag) <= numbers(base):
        raise ValueError("Catalog version must increase")
    changed = {name: v for name, v in current.items() if old.get(name) != v}
    for folder, value in [(".", tag), *changed.items()]:
        path = "CHANGELOG.md" if folder == "." else f"{folder}/CHANGELOG.md"
        notes = git("show", f"{revision}:{path}") + "\n"
        if not notes.startswith(f"# Changelog\n\n## Unreleased\n\n## {value} - "):
            raise ValueError(f"Missing release notes for {folder} {value}")
    for name, v in changed.items():
        if (name not in old and v != FIRST) or (name in old and numbers(v) <= numbers(old[name])):
            raise ValueError(f"Invalid release version for {name}")
    if not changed and not old.keys() - current.keys():
        parent = f"{revision}^"
        if (not base or git("diff", "--name-only", parent, revision, "--") != "CHANGELOG.md"
                or git("rev-parse", parent) == git("rev-parse", f"refs/tags/{base}^{{commit}}")):
            raise ValueError("Expected changelog-only preparation after repository changes")
    return changed


def numbers(value):
    return tuple(map(int, value.split(".")))
