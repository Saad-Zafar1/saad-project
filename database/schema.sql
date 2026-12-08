CREATE TABLE IF NOT EXISTS users (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username text UNIQUE NOT NULL,
    password_hash text NOT NULL,
    role text NOT NULL CHECK (role IN ('student', 'admin'))
);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash text PRIMARY KEY,
    user_id bigint NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    expires_at timestamptz NOT NULL
);

CREATE TABLE IF NOT EXISTS resources (
    id smallint PRIMARY KEY CHECK (id BETWEEN 1 AND 6),
    name text NOT NULL UNIQUE,
    kind text NOT NULL CHECK (kind IN ('Lab', 'Projector', 'Equipment')),
    location text NOT NULL,
    description text NOT NULL,
    requires_approval boolean NOT NULL DEFAULT false
);

CREATE TABLE IF NOT EXISTS bookings (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id bigint NOT NULL REFERENCES users(id),
    day date NOT NULL,
    hour smallint NOT NULL CHECK (hour BETWEEN 9 AND 16),
    state text NOT NULL CHECK (state IN ('confirmed', 'pending', 'waitlisted', 'cancelled', 'rejected')),
    maximum smallint[] NOT NULL CHECK (cardinality(maximum) = 3),
    needs_approval boolean NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS bookings_slot_state ON bookings(day, hour, state, id);

CREATE TABLE IF NOT EXISTS booking_items (
    booking_id bigint NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
    resource_id smallint NOT NULL REFERENCES resources(id),
    PRIMARY KEY (booking_id, resource_id)
);

CREATE TABLE IF NOT EXISTS slot_allocations (
    day date NOT NULL,
    hour smallint NOT NULL,
    resource_id smallint NOT NULL,
    booking_id bigint NOT NULL,
    PRIMARY KEY (day, hour, resource_id),
    FOREIGN KEY (booking_id, resource_id)
        REFERENCES booking_items(booking_id, resource_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS notices (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    author_id bigint REFERENCES users(id),
    title text NOT NULL UNIQUE,
    body text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);
