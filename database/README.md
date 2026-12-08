# Database manual

The application initializes `schema.sql` and `seed.sql` against PostgreSQL on startup. `users` and `sessions` implement identity, `resources` defines the fixed catalogue, `bookings` tracks the lifecycle, `booking_items` stores historical bundles, `slot_allocations` enforces active exclusivity, and `notices` stores the noticeboard. Approval-pending bookings hold their slots. Waitlisted, cancelled and rejected bookings hold no allocation.

The seeded resource IDs are part of the C++ protocol. IDs 1–2 are labs, 3–4 projectors, and 5–6 equipment. Changing the number or grouping requires changing and testing both sides. To inspect a local stack, use `docker compose exec db psql -U campusbook -d campusbook`. Compose preserves the database across ordinary stops.
