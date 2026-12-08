# C++ core manual

On Ubuntu 24.04, install `g++` and `make`. From the project root, run `sh core/show-os.sh`. It builds the core, shows the daemon’s Linux threads and Unix socket, and runs both versions of the 500-request comparison. When Python 3 is available, the demo also sends a live socket request and shows the detached logger’s output after shutdown.

Run `make -C core test` for the self-checks. Use `core/campusbook --check < core/samples.txt` for sample protocol decisions, and `core/campusbook --students 6` for the shared noticeboard simulation.

`main.cpp` validates command-line arguments. `booking.cpp` implements physical resource locks and the Banker safety test. `demo.cpp` runs student and race simulations. `daemon.cpp` accepts Unix socket clients and records booking decisions. `runtime.hpp` holds the bounded, blocking queue and POSIX error handling.

See the [protocol](../docs/sprint-1/PROTOCOL.md) and [Sprint 1 manual](../docs/sprint-1/README.md).
