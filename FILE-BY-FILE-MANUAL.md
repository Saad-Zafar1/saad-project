# CampusBook file-by-file manual

Use this guide when opening the project for the first time or revising for the Operating Systems viva. Every file in the full archive appears in the tables below. The C++ files in `core/` are the starting point for the subject.

## Start here

Extract the ZIP. Open the `CampusBook` folder on Linux with `g++` and `make` installed. Run:

```sh
sh core/show-os.sh
make -C core test
core/campusbook --students 6
```

The first command shows a real Linux daemon, its 10 threads, its Unix socket, and the 500-request locking experiment. If Python 3 is installed, it also makes a real request through the socket and displays the daemon’s log entry. The second command checks the core. The third shows producer–consumer communication through the shared noticeboard.

## 1. Linux C++ OS core

For a viva, start with `main.cpp`, then read `demo.cpp`, `runtime.hpp`, `daemon.cpp`, `booking.hpp` and `booking.cpp` in that order.

| File | What it contains and how it works |
| --- | --- |
| [core/main.cpp](core/main.cpp) | The program entry point. It checks command-line arguments and dispatches to `--check` for stdin protocol requests, `--students` for the noticeboard, `--race` for the mutex experiment, and `--serve` for the Unix-socket daemon. Errors are printed to stderr and return a nonzero exit status. |
| [core/demo.cpp](core/demo.cpp) | The two OS simulations. `run_race` creates pthreads and releases them through a start gate to compete for 20 slots. Unsafe mode forces overlapping availability reads with a second gate, then allows competing writes. Safe mode holds a per-slot mutex across the check and write. `run_students` starts student threads that read or submit posts and a worker that consumes queued posts. It joins the students, closes the queue and joins the worker. |
| [core/runtime.hpp](core/runtime.hpp) | The shared Pthreads error helpers and bounded `Queue<T>`. The queue’s mutex guards its contents and closed flag. A condition variable puts an idle consumer to sleep until work arrives or the queue closes. The daemon uses it for client connections and log messages. The student simulation uses it for notice posts. |
| [core/daemon.cpp](core/daemon.cpp) | The Linux server and logger. `serve` binds a Unix domain socket, installs stop handlers and starts eight worker threads. The listener places accepted client descriptors in the queue. A worker receives a bounded request line, calls the booking engine, replies and closes the connection. The detached logger writes queued decisions to disk. Shutdown drains the workers and waits for the logger to finish writing. |
| [core/booking.hpp](core/booking.hpp) | The public declaration of `BookingEngine` and its fixed catalogue. The six physical resources are represented by six bits across three types. The class owns one mutex per physical resource and exposes `handle` to both the server and the terminal checker. |
| [core/booking.cpp](core/booking.cpp) | The booking decision logic. It parses the requested resources, the stated maximum per type and the current bookings. It locks involved resources in ascending ID order. An overlapping physical resource returns `BUSY`. For a free bundle, it simulates a Banker’s safe sequence by testing whether each booking can finish with the available resource counts plus resources released by earlier completions. |
| [core/Makefile](core/Makefile) | Builds `core/campusbook` from the four C++ source files with C++17 and `-pthread`. The default target builds, `test` invokes `test.sh` and `clean` removes the compiled executable. |
| [core/show-os.sh](core/show-os.sh) | The one-command Linux demonstration. It builds the executable, starts a temporary daemon, reads its kernel thread IDs from `/proc`, optionally uses Python 3 to send a `CHECK` request, and stops the daemon to show that the logger flushed. It then runs the terminal samples and compares the two 500-request modes. A cleanup handler removes the temporary socket, logs and directory. |
| [core/test.sh](core/test.sh) | The standalone core checks called by `make -C core test`. It compares the five sample replies, rejects malformed or empty input and an invalid thread count, checks smaller 40-thread race runs, and starts the student simulation. |
| [core/samples.txt](core/samples.txt) | Five input lines for `core/campusbook --check < core/samples.txt`. They exercise the health response, a grant, a physical resource conflict, an unsafe maximum claim and a safe claim. Their expected responses are `OK`, `GRANTED`, `BUSY`, `UNSAFE` and `GRANTED`. |
| [core/Dockerfile](core/Dockerfile) | Builds the C++ core with g++ and Make on Ubuntu 24.04, then copies the resulting binary into a separate Ubuntu runtime image. Its startup command runs the daemon with the container’s shared socket and action log paths. |
| [core/.dockerignore](core/.dockerignore) | Excludes a locally compiled `campusbook` executable and log files from the core image build context. The Docker image builds its own Linux executable from source. |
| [core/README.md](core/README.md) | The quick reference for this folder. It lists the build, test and demo commands and links to the protocol and Sprint 1 manual. |

### What happens inside the OS demo

1. `main.cpp` enters the mode requested on the command line. In daemon mode, Linux provides the listening socket and the Pthreads runtime creates the workers. The workers share the engine and queue in the same process.
2. The listener produces connection work and the workers consume it. An idle worker blocks on a condition variable. Completed booking decisions are queued for the detached logger.
3. The core applies two checks. Physical availability asks whether any requested item is already held. The Banker’s algorithm asks whether all current and proposed claims could finish in some order. This produces distinct `BUSY` and `UNSAFE` results.
4. The race experiment uses a separate in-memory model with 20 slots. Without the per-slot mutex, 500 requests can each see a free slot before a competing write, resulting in 480 duplicate grants. With the mutex, the check and claim form one protected operation. The same workload produces 20 grants and zero duplicates. Atomic reads and writes keep the unprotected demonstration well-defined in C++.
5. On shutdown, the listener stops accepting work, the worker queue closes, the main thread joins the workers, and the logger drains before the process exits.

## 2. Backend connection to the OS core

| File | What it contains and how it works |
| --- | --- |
| [backend/main.py](backend/main.py) | The FastAPI entry point and web application routes. It checks input and session cookies, handles the calendar and booking lifecycle, and calls the core for each proposed allocation inside a database transaction. It manages cancellation, waitlist promotion, administrator approval and notices, and serves the static frontend files. |
| [backend/core_client.py](backend/core_client.py) | The API’s Unix-socket client. It converts selected resource IDs into a bit mask and sends a newline-terminated `CHECK` request with maximum claims and current allocations. It waits up to 2.5 seconds for a recognized response and reports unavailable or invalid core responses to the API. |
| [backend/store.py](backend/store.py) | The PostgreSQL helper layer. It opens connections, runs the schema and seed SQL on startup, configures demo accounts, reads active bookings, and inserts holds. Its transaction lock is keyed by day and hour so another API request cannot modify the same slot between the database read, C++ decision and database write. |
| [backend/security.py](backend/security.py) | Password and session-token hashing. It uses a random salt and PBKDF2-HMAC-SHA256 for password hashes and a constant-time comparison when checking them. It hashes the session token before the API stores or looks it up. |
| [backend/requirements.txt](backend/requirements.txt) | Lists FastAPI, Uvicorn and Psycopg with its binary extension. The app’s Docker build installs the versions specified here. |
| [backend/Dockerfile](backend/Dockerfile) | Builds the Python app image. It installs the requirements, copies the backend, database scripts and frontend, then starts Uvicorn on port 8080 as the app user. |
| [backend/README.md](backend/README.md) | The folder manual for the API, configuration, files and OpenAPI interface. Use it when starting the supporting web demo or troubleshooting the API. |

### Follow one web booking

1. The browser sends the chosen date, time and resources to the API.
2. The API takes the database lock for that slot and reads existing holds. The socket client sends this snapshot to the C++ process.
3. The C++ worker checks the bundle and returns its decision. The API records the outcome in PostgreSQL and replies to the browser.
4. PostgreSQL keeps the history after the process stops. Its unique allocation key also prevents duplicate committed holds for an item, day and hour.

## 3. Database

| File | What it contains and how it works |
| --- | --- |
| [database/schema.sql](database/schema.sql) | Defines the PostgreSQL tables at startup. Users and sessions support sign-in. Resources define bookable items. Bookings track status and maximum claims. Booking items connect reservations to resources. Slot allocations represent active exclusive holds. Notices store announcements. A primary key on slot date, hour and resource blocks duplicate holds. |
| [database/seed.sql](database/seed.sql) | Inserts the initial six lab, projector and equipment records and two announcements. Resource IDs match the six bits used in C++. The inserts skip existing IDs or notice titles, so startup can rerun the script. |
| [database/README.md](database/README.md) | The folder manual for the tables, resource IDs, initialization and a command for inspecting the local database. |

## 4. Frontend

| File | What it contains and how it works |
| --- | --- |
| [frontend/index.html](frontend/index.html) | The browser’s starting document. It supplies the page title, main navigation, sign-out control and page content area, and loads the CSS and JavaScript module. |
| [frontend/app.js](frontend/app.js) | The browser behavior. It uses `fetch` to call the API, checks the session and draws the current screen. It handles date and resource selection, booking and cancellation, notices, and admin decisions. The URL fragment selects the screen, and the script renders loading, empty and error states. |
| [frontend/styles.css](frontend/styles.css) | The visual rules for the shell, forms, resource cards, buttons, links and tables. At smaller widths the panels stack, and wide tables can scroll inside their section. |
| [frontend/README.md](frontend/README.md) | The folder manual for running and navigating the browser interface. It connects the screens to the Sprint 3 walkthrough. |

## 5. Tests and GitHub automation

| File | What it contains and how it works |
| --- | --- |
| [tests/test_api.py](tests/test_api.py) | Five integration tests that call a running app through HTTP. They check authentication, validation, concurrent booking and waitlist promotion, Banker rejection and administrator approval, and notice creation. The test client keeps cookies and uses a separate session for each role. |
| [tests/README.md](tests/README.md) | Explains how to run the suite against a local test stack and what activity it creates in the test database. |
| [.github/workflows/core.yml](.github/workflows/core.yml) | A GitHub Actions workflow triggered on pushes and pull requests. It builds and tests the C++ core on Ubuntu and checks that the 500-request comparison yields 480 duplicates in unsafe mode and zero in safe mode. |
| [.github/workflows/stack.yml](.github/workflows/stack.yml) | A second workflow that builds and starts the Compose services, runs the integration tests, prints service logs on failure and removes the workflow’s test containers and volumes afterward. |
| [.github/README.md](.github/README.md) | Explains where the workflows live, what each checks and where to find the real CI result after pushing. |

## 6. Files at the project root

| File | What it contains and how it works |
| --- | --- |
| [README.md](README.md) | The quick start. It opens with the Linux OS demo, explains the project, lists the sprints and provides the steps for running the supporting app locally. |
| [FILE-BY-FILE-MANUAL.md](FILE-BY-FILE-MANUAL.md) | The editable Markdown guide. It explains every file in the full archive and traces how the C++ demo and a web booking work. |
| [FILE-BY-FILE-MANUAL.pdf](FILE-BY-FILE-MANUAL.pdf) | The printable edition of the file-by-file guide. Open it in a PDF viewer to read, search or print the manual. |
| [compose.yaml](compose.yaml) | Starts the `db`, `core` and `app` services. The app waits for healthy database and core services. The app shares the core’s Unix-socket directory and connects to the database over the Compose network. Named volumes hold database state and logs. The web port binds to localhost by default. |
| [.dockerignore](.dockerignore) | Excludes Git metadata, course documents, tests, local dependencies, compiled output and environment files from the root Docker build context. It applies to the backend image build. |
| [.gitattributes](.gitattributes) | Tells Git to use LF line endings for text so Linux shell scripts work after checkout. It marks PNG images and Word files as binary. |
| [.gitignore](.gitignore) | Tells Git to ignore generated executables, logs, Python caches, virtual environments, local environment files and common desktop metadata. |
| [AGENTS.md](AGENTS.md) | Project instructions for coding assistants and repository collaborators. It points to the canonical project notes and explains where to run OS tests and how to handle course evidence. |
| [LICENSE](LICENSE) | The MIT licence for this project. It records the permissions, redistribution conditions and warranty terms. |

## 7. Project manuals and reports

| File | What it contains and how to use it |
| --- | --- |
| [docs/README.md](docs/README.md) | The index for the documentation folder. Start here if you need the proposal, main manual, report, retrospectives or test evidence. |
| [docs/PROJECT.md](docs/PROJECT.md) | The main project manual. Follow its OS-first walkthrough for the semester demo. Its folder map points to the sprint and supporting service manuals. |
| [docs/proposal.md](docs/proposal.md) | The course proposal. It states the problem, solo scope, chosen OS concepts, architecture, risks and Sprint 1 plan. Add the actual student and GitHub details when preparing the submission. |
| [docs/BACKLOG.md](docs/BACKLOG.md) | Sixteen stories assigned across four sprints. Each has acceptance criteria and estimated points for the student’s project board. |
| [docs/FINAL-REPORT.md](docs/FINAL-REPORT.md) | The short project report. It describes the system, explains the controlled race experiment and points to the results and reproduction steps. |
| [docs/PROGRESS.md](docs/PROGRESS.md) | The current status record. It lists what has been implemented and verified, and which student-specific submission steps still need evidence. |
| [docs/DECISIONS.md](docs/DECISIONS.md) | The design rationale. Read it to answer why the project uses a Unix socket, fixed lock ordering, a database transaction and a separate controlled race experiment. |
| [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md) | The small reference for the web interface’s colors, layout, navigation and responsive rules. Use it if editing the frontend. |

## 8. Sprint files

| File | What it contains and how to use it |
| --- | --- |
| [docs/sprint-1/README.md](docs/sprint-1/README.md) | The operating systems sprint manual. It lists the first submission files, demonstrates the core and explains how to present threads, sample input and the race results. |
| [docs/sprint-1/ASSIGNMENTS.md](docs/sprint-1/ASSIGNMENTS.md) | The single-student task allocation and evidence sheet. It assigns the core build, race demo, resource safety checks, daemon and CI work to the solo student. Add actual issue and commit links. |
| [docs/sprint-1/SOLO-PLANNING-MINUTES.md](docs/sprint-1/SOLO-PLANNING-MINUTES.md) | The planning minutes draft. It supplies an agenda and action items. Fill the date, decisions and next check-in from the student’s actual planning session. |
| [docs/sprint-1/GITHUB-SUBMISSION.md](docs/sprint-1/GITHUB-SUBMISSION.md) | The Sprint 1 repository, milestone, CI, tag and submission checklist. It also includes example commands for pushing to the student’s own repository. |
| [docs/sprint-1/PROTOCOL.md](docs/sprint-1/PROTOCOL.md) | The exact `PING` and `CHECK` wire format, resource bit positions, response definitions, an unsafe claim example and a live socket example. Use it with `core/samples.txt`. |
| [docs/sprint-2/README.md](docs/sprint-2/README.md) | The API and database review manual. It lists endpoints, walks through a reservation transaction and shows how to inspect the database and C++ log. |
| [docs/sprint-3/README.md](docs/sprint-3/README.md) | The application review manual. It describes student and administrator walkthroughs and the desktop, mobile and integration checks. |
| [docs/sprint-4/README.md](docs/sprint-4/README.md) | The release manual. It covers Linux hosting, HTTPS, measurement on the deployment host, the final demo schedule and the release evidence to record. |
| [docs/sprint-4/VIVA.md](docs/sprint-4/VIVA.md) | Viva questions, answers and a practice change. Start with threads, deadlock avoidance, the Banker’s check, condition variables and the logger. |

## 9. Evidence and sprint retrospectives

| File | What it contains and how to use it |
| --- | --- |
| [docs/evidence/README.md](docs/evidence/README.md) | The verification summary. It records the local Linux, Compose, API and browser checks, the race counts and the course evidence still to collect. |
| [docs/evidence/core-results.txt](docs/evidence/core-results.txt) | Captured command-line output from a local Linux run. It includes the build and tests, the five sample decisions and the measured 500-thread results. |
| [docs/evidence/terminal.png](docs/evidence/terminal.png) | A terminal screenshot showing a real repeat run of the standalone core, with sample responses and both unsafe and safe results. |
| [docs/retros/README.md](docs/retros/README.md) | Explains how to complete a retrospective based on an actual review and links to the four worksheets. |
| [docs/retros/sprint-1.md](docs/retros/sprint-1.md) | The worksheet for the C++ core and concurrency demo review. Fill it after Sprint 1 to record points, outcomes and a change for Sprint 2. |
| [docs/retros/sprint-2.md](docs/retros/sprint-2.md) | The worksheet for the API, daemon and database handoff. Record what worked, what failed and whether Sprint 1’s improvement was applied. |
| [docs/retros/sprint-3.md](docs/retros/sprint-3.md) | The worksheet for the browser workflows and clean Compose setup. Capture what the review revealed and the adjustment for Sprint 4. |
| [docs/retros/sprint-4.md](docs/retros/sprint-4.md) | The worksheet for deployment, benchmarking and viva. Record the final review outcomes and a concrete improvement for future work. |

## Quick reference

| If you need to… | Open this |
| --- | --- |
| Run the Linux-only demo | [core/show-os.sh](core/show-os.sh) |
| Show where the mutex changes the result | [core/demo.cpp](core/demo.cpp) |
| Explain the daemon and its Pthreads | [core/daemon.cpp](core/daemon.cpp) and [core/runtime.hpp](core/runtime.hpp) |
| Explain why a booking is unsafe | [core/booking.cpp](core/booking.cpp) and [the protocol examples](docs/sprint-1/PROTOCOL.md) |
| Prepare the first submission | [docs/sprint-1/README.md](docs/sprint-1/README.md) |
| Prepare for viva | [docs/sprint-4/VIVA.md](docs/sprint-4/VIVA.md) |
