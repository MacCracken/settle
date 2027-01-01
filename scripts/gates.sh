#!/usr/bin/env bash
# gates.sh — every check of settle that needs no desktop: format, lint, the version, the builds for Linux, aarch64 and AGNOS,
# and the suites, with the font of the system and once more with the bitmap one.
# scripts/desktop-test.py runs it on the real desktop, in QEMU.
set -u
cd "$(dirname "$0")/.." || exit 2
OUT=build/gates
rm -rf "$OUT" build/release
mkdir -p "$OUT"
FAILED=0
fail() { echo "FAILED: $1"; FAILED=1; }

[ -n "${CYRIUS_LOCAL:-}" ] || cyrius deps --verify > "$OUT/deps.log" 2>&1 || fail "deps --verify"
cyrius fmt --check src/*.cyr programs/*.cyr tests/*.tcyr tests/*.cyr > "$OUT/fmt.log" 2>&1 || fail "fmt: $(tail -3 "$OUT/fmt.log")"
cyrius lint src/*.cyr programs/*.cyr tests/*.tcyr tests/*.cyr > "$OUT/lint.log" 2>&1
grep -q "warn line" "$OUT/lint.log" && fail "lint: $(grep -c 'warn line' "$OUT/lint.log") warnings"
grep -q "\"settle $(cat VERSION)" src/version_str.cyr || fail "src/version_str.cyr is not of VERSION: scripts/version-bump.sh"

# One after another: they share lib/ and build/.
bash scripts/release-build.sh build/release > "$OUT/release.log" 2>&1 || fail "release-build.sh: $(tail -3 "$OUT/release.log")"
grep -E "^(compile .* )?(warning|error)" "$OUT/release.log" && fail "warnings in the release"
for s in tests/settle.tcyr tests/shell.tcyr programs/shot.cyr; do
    b=build/t-$(basename "${s%.*}")
    rm -f "$b"
    cyrius build "$s" "$b" > "$OUT/build.log" 2>&1 || fail "build $b"
    grep -E "^(warning|error)" "$OUT/build.log" && fail "warnings in $b"
done
[ "$(build/release/settle-"$(cat VERSION)"-linux-amd64 --version)" = "settle $(cat VERSION)" ] || fail "--version"
if command -v qemu-aarch64 > /dev/null; then
    [ "$(qemu-aarch64 build/release/settle-"$(cat VERSION)"-linux-arm64 --version)" = "settle $(cat VERSION)" ] || fail "--version on aarch64"
else echo "SKIP: aarch64 (no qemu-aarch64)"; fi

run() { # run <name> <binary> [argument]
    ( ulimit -S -v 8000000; timeout 100 $2 ${3:-} > "$OUT/$1.log" 2>&1; echo $? > "$OUT/$1.rc" )
}
run settle build/t-settle & run bitmap build/t-settle bitmap & run shell build/t-shell &
wait
for s in settle bitmap shell; do
    echo "$s: $(grep -a passed "$OUT/$s.log")"
    [ "$(cat "$OUT/$s.rc")" = 0 ] || { fail "$s"; grep -a FAIL "$OUT/$s.log" | head -5; }
done
[ $FAILED = 0 ] && echo "all gates passed"
exit $FAILED
