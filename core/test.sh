#!/bin/sh
set -eu
result=$(./campusbook --check <<'REQUESTS'
PING
CHECK 1 1 0 0 0
CHECK 1 1 0 0 1 1 1 0 0
CHECK 4 2 1 0 1 1 1 2 0
CHECK 4 1 1 0 1 1 1 1 0
REQUESTS
)
test "$result" = "$(printf 'OK\nGRANTED\nBUSY\nUNSAFE\nGRANTED')"
if printf '%s\n' 'CHECK -1 1 0 0 0' | ./campusbook --check; then exit 1; fi
if ./campusbook --check </dev/null; then exit 1; fi
if ./campusbook --students 4junk; then exit 1; fi
./campusbook --race unsafe 40 | grep 'duplicate_grants=20 '
./campusbook --race safe 40 | grep 'duplicate_grants=0 '
./campusbook --students 4 | grep 'students=4 notices='
