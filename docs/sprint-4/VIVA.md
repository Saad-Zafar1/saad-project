# CampusBook viva notes

1. **Where is the race?** In `core/demo.cpp`, separate availability and assignment operations allow many threads to observe the same empty slot. In safe mode one mutex covers the two operations. Atomic operations in the unsafe mode make the intentionally split workflow well-defined.
2. **Why fixed lock order?** If two requests need resources 1 and 3, both take 1 before 3. A thread cannot hold a higher ID while waiting for a lower ID. That rules out circular lock wait.
3. **Why a Banker safety check?** Availability answers whether concrete devices are free now. Maximum demand asks if all active bookings could finish with what remains. Work increases as a simulated completed request releases its allocation.
4. **Why both the daemon and database lock?** Resource mutexes protect ordered concurrent daemon processing. The transaction lock spans the durable read, C++ decision and write. The unique allocation key provides an independent database invariant.
5. **Why condition variables?** Idle workers wait for a queue predicate. Producers notify when work arrives and shutdown notifies all workers so they can drain and stop.
6. **Why detach the logger?** Its asynchronous file I/O stays separate. A completion notification prevents the log state from being destroyed while the thread uses it.
7. **What happens when the daemon fails?** A bounded socket call fails with HTTP 503 and the PostgreSQL transaction rolls back. Existing bookings remain intact.
8. **What does cancel do?** It marks the historical booking cancelled, deletes active holds and rechecks waiting requests for that slot in original creation order within the transaction.
9. **How would you demonstrate it?** Run the terminal samples, compare 500 unsafe and safe operations, show live threads and follow a web booking into PostgreSQL.

## Practice a live change

Change the number of daemon workers in `core/daemon.cpp`. Rebuild and test with `make -C core test`. Run the daemon and inspect `ps -T`. Explain which quantities change (daemon worker count) and which stay fixed (the 20-slot race workload and six physical resources). Change it back if the difference is only for practice.
