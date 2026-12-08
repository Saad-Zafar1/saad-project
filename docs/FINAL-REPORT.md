# CampusBook project report

**Course:** CC323L Operating Systems Lab, Fall 2026  
**Student:** [Name, roll number and section]  
**Project:** P7 CampusBook

## Problem and implementation

CampusBook helps students and staff book campus labs, projectors and equipment. A user can request a bundle, track it in booking history, join a waitlist, and cancel. An administrator reviews restricted resources. A noticeboard supports campus updates.

The browser uses FastAPI with password and session authentication. PostgreSQL stores bookings and resource holds. The C++ daemon receives a snapshot over a Unix domain socket, takes resource locks in ascending order and applies the Banker safety test to decide whether a new allocation is safe. A database advisory lock spans the read, daemon decision and durable write for the same time slot. An independent unique key prevents duplicate physical holds.

## Concurrency experiment

The same workload creates 500 request threads competing for 20 slots in both modes. In the unsafe mode a barrier makes every thread observe the slots before any thread can write. Multiple requests therefore grant the same slot. The safe mode puts the check and write under one slot mutex. The metric is grants minus distinct occupied slots.

See the [verification record](evidence/README.md) for actual local outcomes. Capture a fresh comparison on the deployment server using the [release manual](sprint-4/README.md) before reporting public demo timings. This controlled workload demonstrates correctness under a forced interleaving. Timing includes thread creation and joining and is not an HTTP throughput measurement.

## Analysis

Physical availability and system safety answer different questions. The first rejects a request for an occupied device. The second rejects a proposed allocation when no sequence can satisfy every remaining maximum demand and release the held resources. Fixed lock order prevents the workers themselves from circularly waiting for resource mutexes.

The number and types of resources are fixed by the course catalogue implementation. PostgreSQL is the source of truth after a restart. The web layer requires the daemon for a booking decision. The terminal noticeboard demonstrates Pthreads directly and the browser noticeboard preserves real posts through the database.

## Reproduction

Use the [main manual](PROJECT.md) for both setups. Run `make -C core test`, then the two `--race` commands. Start the Docker Compose stack and run the integration suite to verify the API and persistent booking flow.
