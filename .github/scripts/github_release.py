"""Publish global notes only after every skill version is available in GHCR."""

import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from catalog import git, numbers, selection, versions
from registry import manifest


def api(path, method="GET", body=None):
    url = f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/releases{path}"
    headers = {"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "Content-Type": "application/json"}
    data = json.dumps(body).encode() if body else None
    try:
        with urlopen(Request(url, data, headers, method=method), timeout=30) as response:
            return json.load(response)
    except HTTPError as exc:
        if method == "GET" and exc.code == 404:
            return None
        raise


def main():
    plan = json.loads(os.environ["PUBLICATION_PLAN"])
    tag, target = plan["tag"], plan["target"]
    changed = selection(tag, target)
    current = versions(target)
    matrix = json.loads(os.environ["PACKAGES"])["include"]
    sources = plan["sources"]
    if (len(matrix) != len(sources) or not changed.keys() <= sources.keys()
            or sources.keys() | plan["reused"].keys() != current.keys()
            or sources != {item["name"]: item["source"] for item in matrix}
            or any(current[item["name"]] != item["version"] for item in matrix)):
        raise ValueError("Incomplete publication plan")
    checksums = {item["name"]: item["files"][0]["sha256"] for item in matrix}
    section = git("show", f"{target}:CHANGELOG.md").split(f"\n## {tag} - ", 1)[1]
    notes = section.split("\n", 1)[1].split("\n## ", 1)[0].strip()
    notes += "\n\n### Skills\n\n| Skill | Version | OCI reference |\n| --- | --- | --- |\n"
    for name, value in sorted(current.items()):
        ref = manifest(name, value, checksums.get(name))
        if not ref:
            raise ValueError(f"Missing publication: {name}:{value}")
        if name in plan["reused"] and ref != plan["reused"][name]:
            raise ValueError(f"OCI reference changed after planning: {name}:{value}")
        notes += f"| {name} | {value} | `{ref}` |\n"
    if not git("ls-remote", "origin", f"refs/tags/{tag}^{{}}").startswith(target + "\t"):
        raise ValueError("Remote tag moved or disappeared")
    existing = api(f"/tags/{tag}")
    latest = api("/latest")
    promote = not latest or numbers(latest["tag_name"]) <= numbers(tag)
    payload = {"tag_name": tag, "name": tag, "body": notes, "make_latest": str(promote).lower()}
    result = api(f"/{existing['id']}", "PATCH", payload) if existing else api("", "POST", payload)
    print(result["html_url"])


if __name__ == "__main__":
    main()
