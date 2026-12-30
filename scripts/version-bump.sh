#!/usr/bin/env bash
# version-bump.sh X.Y.Z — VERSION, and the string that `settle --version` prints.
set -eu
cd "$(dirname "$0")/.."
V=${1:?usage: version-bump.sh X.Y.Z}
echo "$V" | grep -qE '^[0-9]+\.[0-9]+\.[0-9]+$' || { echo "not a version: $V"; exit 1; }
echo "$V" > VERSION
cat > src/version_str.cyr <<END
# version_str.cyr — written by scripts/version-bump.sh, from VERSION.
var SETTLE_VERSION = "settle $V\\n";
END
echo "settle $V"
