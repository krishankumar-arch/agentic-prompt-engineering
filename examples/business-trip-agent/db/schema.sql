-- All tables live in their own schema, so a reset cannot touch anything else.
DROP SCHEMA IF EXISTS trip_agent CASCADE;
CREATE SCHEMA trip_agent;
SET search_path TO trip_agent;

-- Business data the agents read ------------------------------------------------

CREATE TABLE employees (
    id          text PRIMARY KEY,
    name        text NOT NULL,
    home_city   text NOT NULL,
    manager_id  text REFERENCES employees (id)
);

CREATE TABLE policy (
    id                  int PRIMARY KEY DEFAULT 1 CHECK (id = 1),   -- one row only
    max_hotel_per_night numeric(10,2) NOT NULL CHECK (max_hotel_per_night > 0),
    max_stops           int NOT NULL CHECK (max_stops >= 0),
    approval_limit      numeric(10,2) NOT NULL CHECK (approval_limit >= 0),
    arrive_days_before  int NOT NULL CHECK (arrive_days_before >= 0)
);

CREATE TABLE flights (                                              -- return tickets
    id          text PRIMARY KEY,
    origin      text NOT NULL,
    destination text NOT NULL,
    departs_on  date NOT NULL,
    arrives_on  date NOT NULL,
    returns_on  date NOT NULL,
    stops       int NOT NULL CHECK (stops >= 0),
    price       numeric(10,2) NOT NULL CHECK (price > 0),
    seats_left  int NOT NULL CHECK (seats_left >= 0),
    CHECK (departs_on <= arrives_on AND arrives_on < returns_on)
);

CREATE TABLE hotels (
    id              text PRIMARY KEY,
    city            text NOT NULL,
    name            text NOT NULL,
    km_to_center    numeric(4,1) NOT NULL,
    price_per_night numeric(10,2) NOT NULL CHECK (price_per_night > 0),
    listed          boolean NOT NULL DEFAULT true,                  -- what search shows
    rooms_left      int NOT NULL CHECK (rooms_left >= 0)            -- what is really free
);

-- Trip state (memory) ----------------------------------------------------------

CREATE TABLE trips (
    id              int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    employee_id     text NOT NULL REFERENCES employees (id),
    destination     text NOT NULL,
    meeting_date    date NOT NULL,
    status          text NOT NULL DEFAULT 'PLANNING'
                    CHECK (status IN ('PLANNING', 'BOOKED', 'REJECTED', 'INCOMPLETE')),
    created_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE approvals (
    id          int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    trip_id     int NOT NULL REFERENCES trips (id),
    amount      numeric(10,2) NOT NULL,
    approved    boolean NOT NULL,
    decided_by  text NOT NULL REFERENCES employees (id),
    decided_at  timestamptz NOT NULL DEFAULT now()
);

-- Results ----------------------------------------------------------------------

CREATE TABLE bookings (
    id          int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    trip_id     int NOT NULL REFERENCES trips (id),
    kind        text NOT NULL CHECK (kind IN ('FLIGHT', 'HOTEL')),
    item_id     text NOT NULL,
    amount      numeric(10,2) NOT NULL CHECK (amount > 0),
    booked_at   timestamptz NOT NULL DEFAULT now(),
    UNIQUE (trip_id, kind)                                          -- never book twice
);

CREATE TABLE expenses (                                             -- stands in for the ERP
    trip_id     int PRIMARY KEY REFERENCES trips (id),
    employee_id text NOT NULL REFERENCES employees (id),
    amount      numeric(10,2) NOT NULL,
    recorded_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE calendar_events (                                      -- stands in for a calendar
    trip_id     int PRIMARY KEY REFERENCES trips (id),
    employee_id text NOT NULL REFERENCES employees (id),
    title       text NOT NULL,
    starts_on   date NOT NULL,
    ends_on     date NOT NULL
);

-- Governance -------------------------------------------------------------------

CREATE TABLE audit_log (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    trip_id     int NOT NULL REFERENCES trips (id),
    actor       text NOT NULL,
    action      text NOT NULL,
    detail      jsonb NOT NULL,
    logged_at   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX audit_log_trip_idx ON audit_log (trip_id, id);
