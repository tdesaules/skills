"""Verify GHCR identities before publication, including retries of partial releases."""

import base64
import hashlib
import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from catalog import output


TYPE = "application/vnd.tdesaules.agent-skill.v1"


def manifest(name, value, checksum=None):
    repo = f"{os.environ['GITHUB_REPOSITORY'].lower()}/{name}"
    auth = base64.b64encode(f"{os.environ['GITHUB_ACTOR']}:{os.environ['GH_TOKEN']}".encode()).decode()
    url = f"https://ghcr.io/token?service=ghcr.io&scope=repository:{repo}:pull"
    with urlopen(Request(url, headers={"Authorization": f"Basic {auth}"}), timeout=30) as response:
        token = json.load(response)["token"]
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.oci.image.manifest.v1+json"}
    request = Request(f"https://ghcr.io/v2/{repo}/manifests/{value}", headers=headers)
    try:
        with urlopen(request, timeout=30) as response:
            data = response.read()
    except HTTPError as exc:
        if exc.code == 404:
            return None
        raise
    document = json.loads(data)
    layer, = document["layers"]
    if (document.get("artifactType") != TYPE or layer["mediaType"] != "application/gzip"
            or layer["annotations"]["org.opencontainers.image.title"] != f"{name}-{value}.tar.gz"
            or (checksum and layer["digest"] != f"sha256:{checksum}")):
        raise ValueError(f"Conflicting OCI artifact: {repo}:{value}")
    return f"ghcr.io/{repo}@sha256:{hashlib.sha256(data).hexdigest()}"


if __name__ == "__main__":
    entry = json.loads(os.environ["PACKAGE"])
    reference = manifest(entry["name"], entry["version"], entry["files"][0]["sha256"])
    planned = json.loads(os.environ["PUBLICATION_PLAN"])["reused"].get(entry["name"])
    if planned and planned != reference:
        raise ValueError("OCI reference changed after planning")
    output("existing", reference or "")
