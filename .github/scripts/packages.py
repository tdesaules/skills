"""Build deterministic skill archives and verify them against the checked-out Git tree."""

import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tarfile

from catalog import git, output, selection, versions


def sources(name, revision):
    for row in git("ls-tree", "-rz", revision, "--", name).split("\0"):
        if not row:
            continue
        meta, path = row.split("\t", 1)
        mode, _, oid = meta.split()
        if mode not in ("100644", "100755"):
            raise ValueError(f"Unexpected file type: {path}")
        yield path, int(mode[-3:], 8), subprocess.check_output(["git", "cat-file", "blob", oid])


def build(path, name, revision="HEAD"):
    with path.open("wb") as stream, gzip.GzipFile(filename="", fileobj=stream, mode="wb", mtime=0) as zipped:
        with tarfile.open(fileobj=zipped, mode="w") as archive:
            for filename, mode, content in sources(name, revision):
                entry = tarfile.TarInfo(filename)
                entry.mode, entry.size = mode, len(content)
                archive.addfile(entry, io.BytesIO(content))


def verify(path, name, revision="HEAD"):
    with tarfile.open(path, "r:gz") as archive:
        for item, (filename, mode, content) in zip(archive, sources(name, revision), strict=True):
            if (not item.isfile() or item.name != filename or item.mode != mode
                    or item.size != len(content) or archive.extractfile(item).read() != content):
                raise ValueError(f"Archive differs from Git: {filename}")


def main():
    if os.environ["GITHUB_REF_TYPE"] == "tag" or os.environ["GITHUB_EVENT_NAME"] == "workflow_dispatch":
        plan = json.loads(os.environ["PUBLICATION_PLAN"])
        target = plan["target"]
        selection(plan["tag"], target)
        revisions = plan["sources"]
    else:
        target = git("rev-parse", "HEAD")
        revisions = dict.fromkeys(versions(target), target)
    expected = versions(target)
    directory = Path("packages")
    testing = os.environ["GITHUB_JOB"] == "test"
    if not testing:
        directory.mkdir()
    matrix = []
    for name, revision in sorted(revisions.items()):
        value = expected[name]
        path = directory / f"{name}-{value}.tar.gz"
        if not testing:
            build(path, name, revision)
        else:
            verify(path, name, revision)
        payload = {"path": path.name, "media_type": "application/gzip",
                   "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        matrix.append({"name": name, "version": value, "source": revision, "files": [payload]})
    receipt = directory / "receipt.json"
    data = {"source": target, "include": matrix}
    if not testing:
        receipt.write_text(json.dumps(data))
    elif json.loads(receipt.read_text()) != data:
        raise ValueError("Unexpected archive set, source or checksum")
    if {p.name for p in directory.iterdir()} != {receipt.name, *(m["files"][0]["path"] for m in matrix)}:
        raise ValueError("Unexpected package files")
    output("matrix", json.dumps({"include": matrix}))
    output("changed", str(bool(matrix)).lower())


if __name__ == "__main__":
    main()
