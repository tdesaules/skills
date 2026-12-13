#!/bin/sh
set -eu
test "$GITHUB_REF" = refs/heads/main || { echo "Dispatch release on main only" >&2; exit 1; }
sh .github/scripts/install-cliff.sh
exec python3 -B .github/scripts/prepare.py
