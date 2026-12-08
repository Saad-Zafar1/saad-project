# CampusBook main manual

CampusBook is the CC323L P7 individual operating systems project. The core is a C++17 Linux daemon that accepts concurrent booking requests, manages worker threads and uses locks and the Banker’s algorithm to check each allocation. The terminal demonstration exercises the operating system concepts independently. A web interface and database provide a second way to see the same core make decisions.

## 1. Run and present the OS core

On Ubuntu 24.04 or another Linux system with `g++` and `make`, open the extracted project folder in a terminal. Run:

```sh
sh core/show-os.sh
make -C core test
core/campusbook --students 6
```

1. **Show the Linux process.** The demo starts a C++ daemon and reads the kernel’s `/proc/<PID>/task` directory. It shows 10 threads: the main listener, eight request workers and a detached logger. The listener accepts connections through a Unix domain socket. With Python 3 available, the script sends a real booking request through the socket and shows the log entry.
2. **Show the booking decisions.** The sample input produces OK, GRANTED, BUSY, UNSAFE and GRANTED. BUSY indicates a requested physical resource is already held. UNSAFE indicates that, given the stated maximum resource claims, the Banker’s check found no completion order.
3. **Show the race.** 500 threads compete for 20 slots. In the unsafe run, every thread observes availability before any writes occur, resulting in 500 grants for 20 occupied slots. With the mutex covering both check and claim, 20 requests succeed, 480 receive busy outcomes and zero receive duplicate grants.
4. **Show shared memory and the queue.** In the student simulation, Pthreads post and read a shared noticeboard. A worker waits on a condition variable for incoming posts. The main thread joins the students, closes the queue and joins the worker.

The [core manual](../core/README.md) maps each C++ file to its role. The [protocol manual](sprint-1/PROTOCOL.md) shows how to write sample requests. [Verified output and screenshots](evidence/README.md) are included for the review.

## 2. Folder guide

For the purpose and behavior of each individual file, open the [file-by-file PDF manual](../FILE-BY-FILE-MANUAL.pdf) or its [editable Markdown edition](../FILE-BY-FILE-MANUAL.md).

| Folder | Contents | Folder manual |
|---|---|---|
| `core/` | Linux C++ source, Pthreads workers, locks, socket daemon, sample input, Makefile and OS demo | [Core](../core/README.md) |
| `docs/` | Main manual, proposal, 16-story backlog, report and project notes | [Documentation](README.md) |
| `docs/sprint-1/` | OS review walkthrough, protocol, solo assignment sheet, minutes draft and GitHub checklist | [Sprint 1](sprint-1/README.md) |
| `docs/sprint-2/` | API-to-daemon integration and persistent booking setup | [Sprint 2](sprint-2/README.md) |
| `docs/sprint-3/` | Browser workflows and whole-stack tests | [Sprint 3](sprint-3/README.md) |
| `docs/sprint-4/` | Release steps, benchmark, demo plan and viva notes | [Sprint 4](sprint-4/README.md) |
| `docs/evidence/` | Real test output, measured concurrency results and terminal screenshot | [Evidence](evidence/README.md) |
| `docs/retros/` | Four worksheets to complete after actual sprint reviews | [Retrospectives](retros/README.md) |
| `backend/` | REST API connecting the website and the C++ socket | [Backend](../backend/README.md) |
| `database/` | PostgreSQL schema and initial resource catalogue | [Database](../database/README.md) |
| `frontend/` | Interface for booking, notices and approvals | [Frontend](../frontend/README.md) |
| `tests/` | Automated API and database integration tests | [Tests](../tests/README.md) |
| `.github/workflows/` | Ubuntu C++ build and automated checks for the supporting app | [GitHub Actions](../.github/README.md) |

The root [README](../README.md) is the quick start. The root `compose.yaml` starts the web demo, database and OS core together.

## 3. Run the supporting web demo

Install Docker with the Docker Compose plugin or Docker Desktop with Linux containers. From the repository root:

```sh
docker compose up -d --build --wait
docker compose ps
```

Open [the local web demo](http://localhost:8080) and use the [demo accounts](../README.md#run-it-locally). Use a second browser profile for administrator approval. To stop the app, run `docker compose down`. Database state survives this command.

1. Sign in and choose a date within 90 days. Calendar times use Asia/Karachi.
2. Select one or more resources and an hourly slot starting from 9 am through 4 pm. The availability table shows reservations by hour.
3. Submit a request. CampusBook confirms an available safe bundle, holds it pending review when it includes restricted equipment, or waitlists it when the relevant checkbox is on.
4. Open **My bookings** to view status and cancel or withdraw a request. Cancelling an active booking releases its resources and promotes eligible waiting bookings in order.
5. Sign in as administrator and review pending requests from **Admin**. Approval preserves the hold. Rejection frees it.
6. Use **Notices** to post or read announcements. Notices are stored in PostgreSQL. The standalone terminal noticeboard separately demonstrates concurrent shared-memory access.

## 4. Architecture and data

| Layer | Implementation | Responsibility |
|---|---|---|
| Browser | HTML, CSS, JavaScript | Calendar, booking, history, notices and admin |
| API | FastAPI, JSON REST, OpenAPI | Validation, password/session auth, orchestration |
| OS core | C++17 on Linux and Pthreads | Ordered locks, Banker check, worker queue and logger |
| Database | PostgreSQL | Users, sessions, resources, bookings, item history, exclusive slot holds and notices |
| Deployment | Docker Compose and HTTPS reverse proxy | Starts the full stack on a Linux host |

The request travels browser → API → C++ daemon → API → database commit → browser. The API obtains a PostgreSQL transaction lock keyed by date and hour before it reads the active allocations. It passes a snapshot and proposed bundle to the core. A granted bundle is inserted atomically and the unique slot key defends against duplicate database writes. The API may hold the slot pending approval, promote waiting requests after release, or return an error with no partial reservation.

## 5. OS concepts for the viva

- **POSIX workers.** The daemon uses `pthread_create` for eight reusable workers and `pthread_join` when shutting down. The terminal simulations create separate student or request threads and join the ones that start. Student routines use `pthread_exit` after their last action.
- **Deadlock avoidance.** The engine acquires resource mutexes in ascending ID order. For a bundle with a compatible set of physical resources, the Banker check computes each outstanding need as maximum minus allocated. It simulates each feasible completion releasing its allocated units. It grants only when there is an order in which all bookings can finish.
- **Producer and consumer.** The accept loop enqueues client descriptors and the workers dequeue them. A condition variable parks idle workers. The wait predicate checks both available work and closed state because wake-ups can be spurious.
- **Detached logger.** A separate thread drains decision messages. Shutdown closes its queue and waits for a completion notification before destroying shared state. Logging stays outside the booking lock path.
- **Controlled race.** In unsafe mode every thread reads before any write is permitted. Multiple threads then decide the same slot was empty. In safe mode the mutex covers the complete check-and-claim operation.

## 6. Test and demonstrate

```sh
python -m unittest discover -s tests -v
docker compose logs core
docker compose exec -T core tail -n 15 /var/log/campusbook/actions.log
docker compose exec -T core campusbook --race unsafe
docker compose exec -T core campusbook --race safe
```

Run the test suite against a dedicated local database. The sample terminal output, measured results and screenshots are indexed under [evidence](evidence/README.md). Use [Sprint 4](sprint-4/README.md) for the Linux public deployment and the eight-minute final demo.

Read the [proposal](proposal.md), [backlog](BACKLOG.md), and [progress](PROGRESS.md) when reviewing work against the handbook.
