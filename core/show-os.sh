#!/bin/sh
set -eu

core_dir=$(CDPATH= cd "$(dirname "$0")" && pwd)
binary=$core_dir/campusbook
make -C "$core_dir"

demo_dir=$(mktemp -d)
daemon_pid=

cleanup() {
    if [ -n "$daemon_pid" ]; then
        kill -TERM "$daemon_pid" 2>/dev/null || true
        wait "$daemon_pid" 2>/dev/null || true
    fi
    rm -f "$demo_dir/booking.sock" "$demo_dir/actions.log" "$demo_dir/daemon.log"
    rmdir "$demo_dir"
}

trap cleanup 0
trap 'exit 1' HUP INT TERM

printf '\nLinux kernel\n'
uname -srm

printf '\nLive POSIX booking daemon\n'
"$binary" --serve "$demo_dir/booking.sock" "$demo_dir/actions.log" >"$demo_dir/daemon.log" 2>&1 &
daemon_pid=$!
attempts=0
until grep -q 'CampusBook listening at' "$demo_dir/daemon.log"; do
    if ! kill -0 "$daemon_pid" 2>/dev/null || [ "$attempts" -ge 50 ]; then
        cat "$demo_dir/daemon.log" >&2
        exit 1
    fi
    attempts=$((attempts + 1))
    sleep 0.1
done

set -- /proc/"$daemon_pid"/task/*
printf 'PID %s has %s Linux threads\n' "$daemon_pid" "$#"
printf 'Main listener, eight workers and one detached logger\n'
printf 'Thread IDs:'
for task in "$@"; do
    printf ' %s' "${task##*/}"
done
printf '\nUnix socket: %s\n' "$demo_dir/booking.sock"

if command -v python3 >/dev/null 2>&1; then
    python3 - "$demo_dir/booking.sock" <<'PY'
import socket
import sys

with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
    client.settimeout(2)
    client.connect(sys.argv[1])
    client.sendall(b"CHECK 1 1 0 0 0\n")
    with client.makefile("rb") as response:
        answer = response.readline()
    if answer != b"GRANTED\n":
        raise SystemExit(f"Unexpected socket response: {answer!r}")
    print("Live Unix socket response: GRANTED")
PY
fi
kill -TERM "$daemon_pid"
wait "$daemon_pid"
daemon_pid=
if [ -s "$demo_dir/actions.log" ]; then
    printf 'Detached logger after shutdown: '
    cat "$demo_dir/actions.log"
fi

printf '\nSample input decisions\n'
"$binary" --check <"$core_dir/samples.txt"

printf '\n500 concurrent requests for 20 slots\n'
"$binary" --race unsafe
"$binary" --race safe
