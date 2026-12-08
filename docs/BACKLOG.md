# CampusBook backlog

All stories are proposed for one student. Import them into the student’s own GitHub Projects board. Adjust estimates and check acceptance criteria against real evidence. The handbook uses 1, 2, 3, 5 and 8 story points.

| ID | Sprint | Story | Acceptance criteria | Points |
|---|---|---|---|---:|
| CB-01 | 1 | As a student, I want to build the C++ core so I can demo it on an Ubuntu lab machine. | A clean build succeeds with Make; sample commands return the expected decisions; malformed and empty input exit cleanly. | 3 |
| CB-02 | 1 | As a resource user, I want one winner per slot so that a competing user cannot double-book it. | A 500-worker run covers 20 slots; the unsafe and safe grant counts are printed separately; safe mode has zero duplicates. | 5 |
| CB-03 | 1 | As a student needing a bundle, I want multiple resources checked together so I can rely on the full plan. | Physical lock order is fixed; valid safe bundle passes; a free physical bundle with an unsafe maximum is denied. | 5 |
| CB-04 | 1 | As a lab reviewer, I want observable worker and logger behavior so I can inspect actual thread use. | Worker threads start and terminate; queue wait is predicate-based; decisions drain to disk; Ubuntu CI builds and tests core. | 3 |
| CB-05 | 2 | As a student I want login so my history stays private. | Invalid credentials return 401; valid login gets a session; admin routes reject student sessions. | 3 |
| CB-06 | 2 | As a lab staff member I want resources and bookings persisted so data survives restarts. | Schema and seed apply to a fresh DB; related tables use foreign keys; confirmed and pending slot holds have a unique key. | 5 |
| CB-07 | 2 | As a student I want a booking API so I can request rooms and equipment. | Valid requests reach C++; invalid inputs return 422; core timeout yields JSON 503; a confirmed booking is committed before the 201 response. | 5 |
| CB-08 | 2 | As a student I want cancellation and a waitlist so released reservations can be reused. | Waiting requests do not hold slots; a valid cancellation promotes eligible requests in order; other users cannot cancel my requests. | 5 |
| CB-09 | 3 | As a student I want a resource calendar so I can choose a date and time on my phone. | Date selection reloads hourly reservations; controls work at 390px; daytime and empty states are readable. | 3 |
| CB-10 | 3 | As a student I want a history screen so I can track and manage reservations. | Confirmed, pending, waitlisted, cancelled and rejected entries display with status; cancellation and withdrawal update the list. | 3 |
| CB-11 | 3 | As an administrator I want an approvals screen so I can manage restricted equipment. | Approval confirms a held slot; rejection releases it; student navigation omits the admin view. | 3 |
| CB-12 | 3 | As a campus user I want to post and read notices so I can share relevant updates. | A signed-in user can post and read notices; blank messages are rejected; repeated titles return 409. | 2 |
| CB-13 | 3 | As a reviewer I want one local setup and automated tests so I can reproduce the result. | Compose starts all layers cleanly; health passes; API and core checks run in Actions on PRs. | 5 |
| CB-14 | 4 | As a reviewer I want a live HTTPS link so I can try the product outside the lab. | Live app, certificate and demo account work on the chosen Linux host; URL appears in README. | 5 |
| CB-15 | 4 | As a reviewer I want a measured concurrency demonstration so I can compare unsafe and safe behavior. | 500 workers share 20 slots on the deployment server; report captures grants, duplicates and elapsed time for both runs. | 3 |
| CB-16 | 4 | As a viva examiner I want documentation so I can inspect and reproduce the student’s work. | README, architecture, screenshots, release tag, short recording, retro and AI usage are linked from the repo; student can explain and change the core. | 3 |
