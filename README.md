# Saad Project

**CampusBook** is an Operating Systems Lab project. Its C++17 Linux booking engine uses POSIX threads, mutexes, and deadlock-avoidance checks to keep concurrent lab and equipment reservations consistent.

**Live app and demo video** · Add the verified HTTPS URL and demo video after deployment.  
**Course** · CC323L Operating Systems Lab, Fall 2026, UMT Lahore.  
**Project** · P7 CampusBook, individual implementation.

![CampusBook terminal proof showing safe and unsafe booking outcomes](docs/evidence/terminal.png)

[File-by-file manual (PDF)](FILE-BY-FILE-MANUAL.pdf) · [Editable Markdown](FILE-BY-FILE-MANUAL.md)

## Start with the OS core

On Linux with `g++` and `make`, run these commands from the project root:

```sh
sh core/show-os.sh
make -C core test
```

The terminal demo shows the Linux process and its 10 threads, the Unix socket, and two 500-request runs. The unsafe run issues 480 duplicate grants. The mutex-protected run issues zero. Start with the [OS-first main manual and folder guide](docs/PROJECT.md).

## Features

- Resource calendar, multi-resource booking, history, cancellation and waitlist promotion.
- Administrator approval for selected labs and equipment.
- Student noticeboard and authenticated student and administrator accounts.
- Independent C++ terminal program for lock, safety-sequence and producer–consumer demonstrations.

## Run it locally

Use Docker Engine with the Docker Compose plugin, or Docker Desktop with Linux containers.

```sh
docker compose up --build -d --wait
```

Open [CampusBook](http://localhost:8080) and [OpenAPI](http://localhost:8080/docs). These accounts are for the loopback demo.

| Role | Username | Local password |
|---|---|---|
| Student | `student` | `LocalStudent!42` |
| Administrator | `admin` | `LocalAdmin!42` |

Use the [deployment guide](docs/sprint-4/README.md) for HTTPS setup and credentials.

## How the OS core works

The C++17 Linux daemon has eight POSIX worker threads, a condition-variable request queue and a detached file logger with a shutdown handshake. It acquires physical-resource locks in the same order for every request. Before granting a compatible bundle it runs the Banker’s safety check using each booking’s current allocation and declared maximum resource claim.

```mermaid
flowchart LR
  B["Browser<br>Calendar, history, notices, admin"] -->|"HTTP + session cookie"| A["FastAPI"]
  A -->|"Unix domain socket"| C["C++ Pthreads daemon<br>ordered locks + Banker's safety test"]
  A -->|"Transaction + slot lock"| D[("PostgreSQL")]
  C --> L["Decision log"]
```

PostgreSQL holds durable booking state. The API locks the date and hour for the entire database read, C++ decision and commit. A uniqueness constraint on date, hour and physical resource independently prevents conflicting committed allocations.

## Results

Run the 500-request comparison on the machine used for the demonstration:

```sh
docker compose exec -T core campusbook --race unsafe
docker compose exec -T core campusbook --race safe
```

Expected under the controlled workload: 480 duplicate grants with the logical race and zero with locks. The unsafe experiment separates atomically reading availability from claiming it, which creates a reproducible interleaving without undefined C++ behavior. Actual verification results and screenshots are indexed in [evidence](docs/evidence/README.md).

## Sprints

| Sprint | Delivery | Manual |
|---|---|---|
| 1 | Terminal C++ core, race demo, solo plan and submission materials | [Sprint 1](docs/sprint-1/README.md) |
| 2 | API, database, authentication and core integration | [Sprint 2](docs/sprint-2/README.md) |
| 3 | Responsive web flows, Docker and integration checks | [Sprint 3](docs/sprint-3/README.md) |
| 4 | Release, benchmark report, demo and viva | [Sprint 4](docs/sprint-4/README.md) |

## Tech stack

Ubuntu 24.04, g++, C++17, Pthreads, Unix domain sockets, Python/FastAPI, PostgreSQL, plain HTML/CSS/JavaScript, Docker Compose and GitHub Actions.

## Team

Solo student. Add your real name, roll number, section and GitHub profile when preparing the submission. See the [task ownership and evidence record](docs/sprint-1/ASSIGNMENTS.md).

## AI usage

OpenAI Codex assisted with the initial project implementation, tests, documentation, and UI concepting. Record any later assistance accurately. The student should run each stage and be prepared to explain and modify the code in the viva.

## Licence

[MIT](LICENSE).
