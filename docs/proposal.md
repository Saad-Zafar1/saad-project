# Proposal — CampusBook

**Course:** CC323L Operating Systems Lab, Fall 2026, UMT Lahore  
**Project:** P7 CampusBook  
**Student:** [Name], [roll number], [section], [GitHub handle]  
**Team format:** Individual

## Problem and users

Students and lab staff often request the same campus facilities or loan equipment near a deadline. CampusBook keeps labs and physical equipment exclusive within one-hour slots while giving students a clear way to request alternatives or join a waitlist.

## What makes this implementation distinct

Students may request a bundle of physical resources and optionally declare a larger maximum demand by resource type. Restricted items have an approval flow. The noticeboard and stand-alone Pthreads simulations connect the web product back to the original proposal.

## OS core

A C++17 daemon serves requests over a Unix domain socket. It uses POSIX worker threads with `pthread_create` and `pthread_join`, mutexes in fixed physical-resource order, a condition-variable queue, and a detached decision logger. The Banker algorithm simulates a safe completion sequence across resource types before an allocation is accepted. The daemon is necessary for the booking API to grant or waitlist a request.

## Architecture

```text
Browser (HTML/CSS/JS) ─HTTP─> FastAPI ─Unix socket─> C++17 Linux daemon
                                │                       │
                                └─ transaction ────────┴─ decision returned
                                               │
                                           PostgreSQL
All services start under Docker Compose on a Linux host.
```

FastAPI gives validated JSON REST and OpenAPI. PostgreSQL preserves bookings and prevents duplicate committed resource slots. Docker Compose starts the application, database and socket-sharing core. Deploy on a student-controlled Linux VM with Compose and HTTPS. The host and public URL will be recorded once verified.

## Risks

| Risk | Mitigation |
|---|---|
| Two requests read the same available slot | Serialize by slot inside the database transaction. Apply the C++ safety decision and use a unique resource-slot key. |
| Linux host or daemon unavailable during a review | Demonstrate locally with Compose. Keep a tested terminal path, capture the exception state and record any verified public demo separately. |

## Sprint 1 plan

One student owns the [Sprint 1 tasks](sprint-1/ASSIGNMENTS.md). Use the [backlog](BACKLOG.md) and create the repository’s real Sprint 1 milestone: [insert milestone URL].
