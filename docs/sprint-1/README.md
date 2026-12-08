# Sprint 1 manual — Standalone OS core

**Goal:** Build and show an independent Linux C++ booking engine before the web layer.  
**Owner:** Solo student.  
**Review tag:** `v0.1`.

## Sprint 1 submission package

| Required item | File or location |
|---|---|
| Planning minutes | [SOLO-PLANNING-MINUTES.md](SOLO-PLANNING-MINUTES.md), ready for the student’s actual notes |
| Member-by-member task assignment | [ASSIGNMENTS.md](ASSIGNMENTS.md), one owner for every task |
| GitHub link and review checklist | [GITHUB-SUBMISSION.md](GITHUB-SUBMISSION.md), add the actual repository URL after pushing |
| Proposal and backlog | [Proposal](../proposal.md) and [user stories](../BACKLOG.md) |
| Code, sample and CI | [core](../../core/README.md), [samples](../../core/samples.txt) and [core workflow](../../.github/workflows/core.yml) |

## Build and show the core

```sh
sh core/show-os.sh
make -C core
core/campusbook --check < core/samples.txt
make -C core test
core/campusbook --race unsafe
core/campusbook --race safe
```

The sample returns five lines: OK, GRANTED, BUSY, UNSAFE and GRANTED. Explain one occupied-resource case and one distinct Banker unsafe case. See the [protocol guide](PROTOCOL.md).

See the [terminal capture](../evidence/terminal.png) for a recorded local run.

To show live student threads from a Linux shell:

```sh
core/campusbook --students 10 &
project_pid=$!
ps -T -p "$project_pid"
wait "$project_pid"
```

Student threads post and read notices. A worker drains their requests and closes cleanly. To show long-lived daemon worker threads and the logger, run:

```sh
work=$(mktemp -d)
core/campusbook --serve "$work/booking.sock" "$work/booking.log" &
project_pid=$!
ps -T -p "$project_pid"
kill -TERM "$project_pid"
wait "$project_pid"
```

Send sample socket input with the Python example in the protocol guide before stopping the daemon if you want to display the resulting log.

## Suggested six-minute review

1. Introduce the double-booking problem and show Make building the command.
2. Run the five sample decisions and explain BUSY versus UNSAFE.
3. Use `ps -T` to show live Pthreads and the queue consumer.
4. Compare the unsafe and safe race output. Point to the mutex scope.
5. Open the student’s actual GitHub repository, CI run and Sprint 1 evidence.

Maintain a real GitHub issue trail for any decisions made in this review. Fill the [Sprint 1 retrospective](../retros/sprint-1.md) after the review.
