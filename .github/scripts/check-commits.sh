#!/bin/sh
set -eu
apk add --no-cache git python3 py3-yaml
git config --global --add safe.directory "$PWD"
if [ "$GITHUB_REF_TYPE" = tag ] || [ "$GITHUB_EVENT_NAME" = workflow_dispatch ]; then
    # selection() validates the preparation subject on the actual tagged commit.
    exec python3 -B .github/scripts/publication_plan.py
fi
exec python3 -B .github/scripts/check_commits.py --before "$BEFORE"
