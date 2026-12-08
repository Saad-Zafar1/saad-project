# CampusBook decisions

- **Individual operation with P7 technical scope.** The supplied CampusBook proposal identifies an individual project, and the student’s arrangement is solo. Use one owner for every task. Apply the handbook’s technical requirements and keep the proposal’s standalone noticeboard and race comparison. Record any formal solo process exemption separately if the instructor confirms one.
- **Unix domain socket.** Use a long-running C++ daemon and a small bounded, newline-terminated internal protocol. This keeps the operating system work independently demonstrable and avoids starting a process per web request.
- **Durable state and allocation consistency.** Serialize writes for the same date and hour in PostgreSQL. Pass a fresh snapshot to the daemon for its decisions. Keep an independent unique key for the physical resource slot. Pending approvals hold resources and cancellation/rejection rechecks waitlisted requests in original order.
- **Controlled unsafe comparison.** Use atomic fields for the demonstration to show the time-of-check/time-of-use error without a C++ data race. The gate deliberately forces overlapping observations. Only the fixed mode holds the slot lock across the full operation.
- **Frontend and deployment.** Use native browser files and FastAPI to keep setup to one Compose command. Use an operator-configured HTTPS proxy for the eventual public demonstration.
- **Course presentation.** Lead with the standalone Linux core, folder guide and terminal demonstration. Keep web layers in the package for the supporting course demonstration.
- **File-by-file documentation.** Keep the detailed file inventory at the project root so it is visible when opening the full archive. Use path links to connect entries to their source files.
- **PDF edition.** Keep the Markdown as the editable source and provide an A4, searchable PDF with section bookmarks for reading and printing.
