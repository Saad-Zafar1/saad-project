# Verification evidence

These checks ran locally on 8 December 2026. The native core checks used Alpine Linux x86-64 and g++ 14.2.0. Docker Compose 2.36.2 built the Ubuntu 24.04 core image and started the core, FastAPI app and PostgreSQL 16 services. All three reached healthy status.

## Core

`make -C core test` passed. The sample returned OK, GRANTED, BUSY, UNSAFE and GRANTED in order. Valgrind Memcheck found zero errors and zero bytes left allocated in the sample checker and four-student terminal simulation.

| Local terminal run | Requests | Slots | Granted | Busy | Duplicate grants | Elapsed ms |
|---|---:|---:|---:|---:|---:|---:|
| Unsafe | 500 | 20 | 500 | 0 | 480 | 71 |
| Safe | 500 | 20 | 20 | 480 | 0 | 47 |

The timing includes thread creation and joining. See [captured output](core-results.txt) and the [terminal screenshot from a repeat run](terminal.png).

The same experiment ran in the Ubuntu 24.04 Compose core container. Unsafe mode produced 480 duplicate grants in 49 ms. Safe mode produced zero in 40 ms.

## API and browser

- The five integration tests passed against native Linux services and again against a fresh Compose stack. Coverage included authentication, input validation, concurrent conflict handling, waitlist promotion, approval and notices.
- With the Compose daemon stopped, a booking request returned HTTP 503 and the requester’s persisted booking history was unchanged. The daemon’s log also recorded GRANTED, BUSY and UNSAFE decisions during the API runs.
- The in-app browser was tested at 1280px and 390px. A student successfully booked a bundle, cancelled it and viewed the noticeboard. A restricted reservation reached Pending at phone width and an administrator approved it. The page had no document-wide horizontal overflow. The mobile admin table scrolled inside its own panel, and browser logs showed no errors or warnings.

## Course evidence still to record

The GitHub Actions workflows are packaged for the student’s repository. Record actual Actions runs, tags, solo review notes, public deployment, and the demo recording after completing those steps. Follow the [Sprint 4 release manual](../sprint-4/README.md) to capture separate results on the deployed host.
