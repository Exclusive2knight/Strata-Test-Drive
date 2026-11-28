#!/bin/sh
# determinism (weights spec test 13): the same seed twice in fresh pages must give the same hash
cd "$(dirname "$0")/../.."
python3 tools/run.py tools/tests/twt3.js > /tmp/twt3a.txt 2>&1 & python3 tools/run.py tools/tests/twt3.js > /tmp/twt3b.txt 2>&1; wait
a=$(head -1 /tmp/twt3a.txt); b=$(head -1 /tmp/twt3b.txt)
if [ "$a" = "$b" ]; then echo "PASS T13 two fresh runs match: $a"; else echo "FAIL T13 runs differ:"; echo "  $a"; echo "  $b"; fi
