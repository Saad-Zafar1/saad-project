# CampusBook progress

## Implementation

- Sprint 1 terminal core, resource locks, safety-sequence logic, POSIX workers, request queue, logger and repeatable race experiment have source and test coverage.
- Sprint 2 FastAPI, persistent PostgreSQL storage, login, booking operations and Unix socket bridge are implemented.
- Sprint 3 browser screens, admin workflow, Docker Compose and GitHub Actions workflows are included.
- Sprint 4 deployment guide, release checklist, final demonstration outline and viva guide are included.

## Verified locally

- Linux core tests and the controlled 500-request comparison passed. Unsafe mode produced 480 duplicate grants and safe mode produced zero.
- Valgrind reported zero errors and leaks in the sample checker and four-student terminal simulation.
- Docker Compose built the Ubuntu 24.04 core image and all three services reached healthy status. All five integration tests passed against the stack.
- Browser checks passed at 1280px and 390px, including a bundle booking, cancellation, a noticeboard check and administrator approval at phone width.
- The packaged `sh core/show-os.sh` walkthrough ran on Linux. It showed 10 daemon threads, a granted Unix-socket request, the flushed logger entry, and zero duplicate grants in the protected 500-thread run.

See [evidence](evidence/README.md) for results and scope.

## Submission and release

- The full archive includes the [editable file-by-file manual](../FILE-BY-FILE-MANUAL.md) and a [nine-page PDF edition](../FILE-BY-FILE-MANUAL.pdf). Verified all 66 filenames against the archive and reviewed every rendered PDF page.

- Add the student’s identifying course details and GitHub URL.
- Record the student’s actual planning session, personal activity and sprint reviews.
- Push from the student’s repository, configure the handbook’s GitHub requirements that apply to the solo arrangement, check Actions, and tag actual milestones.
- Choose a Linux host, verify live HTTPS, record the demo and record benchmark numbers on that host.
