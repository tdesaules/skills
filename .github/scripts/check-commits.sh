#!/bin/sh
set -eu
apk add --no-cache git python3 py3-yaml
git config --global --add safe.directory "$PWD"
if [ "$GITHUB_REF_TYPE" = tag ]; then
    exec python3 -B .github/scripts/check_commits.py --tag "$GITHUB_REF_NAME"
fi
exec python3 -B .github/scripts/check_commits.py --before "$BEFORE"
