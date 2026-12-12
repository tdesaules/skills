"""Publish global notes only after every skill version is available in GHCR."""

import json
import os
from pathlib import Path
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
    tag = os.environ["GITHUB_REF_NAME"]
    changed = selection(tag)
    matrix = json.loads(os.environ["PACKAGES"])["include"]
    if changed != {item["name"]: item["version"] for item in matrix}:
        raise ValueError("Incomplete publication plan")
    checksums = {item["name"]: item["files"][0]["sha256"] for item in matrix}
    section = Path("CHANGELOG.md").read_text().split(f"\n## {tag} - ", 1)[1]
    notes = section.split("\n", 1)[1].split("\n## ", 1)[0].strip()
    notes += "\n\n### Skills\n\n| Skill | Version | OCI reference |\n| --- | --- | --- |\n"
    for name, value in sorted(versions("HEAD").items()):
        ref = manifest(name, value, checksums.get(name))
        if not ref:
            raise ValueError(f"Missing publication: {name}:{value}")
        notes += f"| {name} | {value} | `{ref}` |\n"
    if not git("ls-remote", "origin", f"refs/tags/{tag}^{{}}").startswith(git("rev-parse", "HEAD") + "\t"):
        raise ValueError("Remote tag moved or disappeared")
    existing = api(f"/tags/{tag}")
    latest = api("/latest")
    promote = not latest or numbers(latest["tag_name"]) <= numbers(tag)
    payload = {"tag_name": tag, "name": tag, "body": notes, "make_latest": str(promote).lower()}
    result = api(f"/{existing['id']}", "PATCH", payload) if existing else api("", "POST", payload)
    print(result["html_url"])


if __name__ == "__main__":
    main()
