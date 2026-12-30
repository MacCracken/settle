#!/usr/bin/env bash
# release-build.sh — the binaries of a release, for scripts/gates.sh and for .github/workflows/release.yml alike, so that
# what is released is what was checked.
#
#   bash scripts/release-build.sh <directory>        # settle-<version>-{linux-amd64,linux-arm64,agnos-amd64}
#
# Without CYRIUS_DCE=1: cyrius 6.7.24 refuses its own output for linux-amd64 with it. To be tried again from 6.8.6 on;
# it makes the binary for AGNOS half as large.
set -eu
cd "$(dirname "$0")/.."
OUT=$1
VERSION=$(tr -d '[:space:]' < VERSION)
unset CYRIUS_DCE
mkdir -p "$OUT" build
one() { # one <name> [flag]
    local to="$OUT/settle-$VERSION-$1"
    rm -f "$to"
    # shellcheck disable=SC2086
    cyrius build ${2:-} src/main.cyr "$to" 2>&1 | tee "$OUT/build-$1.log"
    [ -s "$to" ] || { echo "error: there is no $to"; exit 1; }
}
set -o pipefail
one linux-amd64
one linux-arm64 --aarch64
one agnos-amd64 --agnos
rm -f "$OUT"/build-*.log
