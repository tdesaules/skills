#!/bin/sh
set -eu
apk add --no-cache git python3 py3-yaml
git config --global --add safe.directory "$PWD"
wget -qO /tmp/cliff.tgz https://github.com/orhun/git-cliff/releases/download/v2.14.2/git-cliff-2.14.2-x86_64-unknown-linux-musl.tar.gz
echo 'fa21e2fc70046fcfd0e43e5e4613873ab799aff3d9dc8559c00d31b270e417d0  /tmp/cliff.tgz' | sha256sum -c -
tar -xzf /tmp/cliff.tgz -C /usr/local/bin --strip-components=1 git-cliff-2.14.2/git-cliff
