# Sprint 2 manual — API and database

**Goal:** Make a real request flow through REST, the C++ daemon and PostgreSQL.  
**Owner:** Solo student.  
**Review tag:** `v0.2`.

## Run and inspect

Start the stack from the repository root with `docker compose up -d --build --wait`. Open [interactive OpenAPI](http://localhost:8080/docs) and use `POST /api/login` with the local accounts from the main manual. The browser keeps the HTTP-only session cookie for subsequent same-origin calls. Use the date returned by `GET /api/me` to choose a future booking day.

| Operation | Endpoint |
|---|---|
| Readiness | `GET /api/health` |
| Session | `POST /api/login`, `GET /api/me`, `POST /api/logout` |
| Calendar and history | `GET /api/calendar?day=YYYY-MM-DD`, `GET /api/bookings` |
| Booking and release | `POST /api/bookings`, `POST /api/bookings/{id}/cancel` |
| Admin | `GET /api/admin/requests`, `POST /api/admin/requests/{id}` |
| Noticeboard | `GET /api/notices`, `POST /api/notices` |

For a booking body use `{"day":"YYYY-MM-DD","hour":10,"resources":[1,3],"waitlist":true}` with a real future date. Maximum claims are optional and use the order labs, projectors and equipment. In the admin review body send `{"action":"approve"}` or `{"action":"reject"}`.

## Trace the transaction

1. Validate the session, date, time, resource IDs and maximum claims.
2. Acquire the date/hour advisory lock and read current allocations inside the transaction.
3. Send the snapshot to the C++ daemon with a bounded socket timeout.
4. Create booking history and any active slot holds in the same transaction. If the booking cannot be granted, waitlist it or return HTTP 409 depending on the choice.
5. Return JSON. Invalid input yields 422, missing auth or role yields 401 or 403, and temporarily unavailable storage or core yields 503.
6. Run `python -m unittest discover -s tests -v` against the local review stack.

Inspect durable rows without leaving the running stack:

```sh
docker compose exec -T db psql -U campusbook -d campusbook -c 'SELECT id,day,hour,state FROM bookings ORDER BY id DESC LIMIT 10'
docker compose exec -T core tail -n 10 /var/log/campusbook/actions.log
```

## Review

Show a successful OpenAPI request, the returned booking, its PostgreSQL row and the C++ decision in the log. Then show a conflict or rejection plus validation. Use the actual Actions result, tag and issue links. Complete the [Sprint 2 retrospective](../retros/sprint-2.md) after the review.
