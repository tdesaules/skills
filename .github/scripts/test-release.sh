#!/bin/sh
set -eu
sh .github/scripts/install-cliff.sh
exec python3 -B -m unittest discover -s tests/integration
