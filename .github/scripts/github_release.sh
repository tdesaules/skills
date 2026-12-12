#!/bin/sh
set -eu
apk add --no-cache git python3 py3-yaml
git config --global --add safe.directory "$PWD"
exec python3 -B .github/scripts/github_release.py
