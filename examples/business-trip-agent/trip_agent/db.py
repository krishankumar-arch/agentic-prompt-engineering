"""All database access. Agents never write SQL."""

import json
from contextlib import contextmanager
from datetime import date
from decimal import Decimal

import psycopg
from psycopg.rows import dict_row

from . import sample_data
from .config import PROJECT_DIR


class NotAvailable(Exception):
    """The item is sold out, or its price changed since it was approved."""


@contextmanager
def connect(url: str):
    with psycopg.connect(
        url, autocommit=True, row_factory=dict_row, connect_timeout=5,
        options="-c search_path=trip_agent",
    ) as conn:
        yield conn


def reset(conn) -> None:
    """Delete and recreate the trip_agent schema with sample data."""
    with conn.transaction():
        conn.execute((PROJECT_DIR / "db" / "schema.sql").read_text())
        sample_data.load(conn)


class Store:
    def __init__(self, conn):
        self.conn = conn

    def _one(self, sql, *args):
        return self.conn.execute(sql, args).fetchone()

    def _all(self, sql, *args):
        return self.conn.execute(sql, args).fetchall()

    # Read ---------------------------------------------------------------------

    def employee(self, employee_id: str):
        return self._one("SELECT * FROM employees WHERE id = %s", employee_id)

    def policy(self):
        return self._one("SELECT * FROM policy")

    def destinations(self, origin: str) -> list[str]:
        rows = self._all(
            "SELECT DISTINCT destination FROM flights WHERE origin = %s ORDER BY 1", origin)
        return [row["destination"] for row in rows]

    def flight(self, flight_id: str):
        return self._one("SELECT * FROM flights WHERE id = %s", flight_id)

    def hotel(self, hotel_id: str):
        return self._one("SELECT * FROM hotels WHERE id = %s", hotel_id)

    def search_flights(self, origin: str, destination: str, latest_arrival: date, max_stops: int):
        return self._all(
            "SELECT id, departs_on, arrives_on, returns_on, stops, price FROM flights"
            " WHERE origin = %s AND destination = %s AND arrives_on <= %s AND stops <= %s"
            " AND seats_left > 0 ORDER BY id",
            origin, destination, latest_arrival, max_stops)

    def search_hotels(self, city: str, max_price: Decimal):
        return self._all(
            "SELECT id, name, km_to_center, price_per_night FROM hotels"
            " WHERE city = %s AND price_per_night <= %s AND listed ORDER BY id",
            city, max_price)

    # Trip state ---------------------------------------------------------------

    def create_trip(self, employee_id: str, destination: str, meeting_date: date) -> int:
        return self._one(
            "INSERT INTO trips (employee_id, destination, meeting_date) VALUES (%s, %s, %s)"
            " RETURNING id", employee_id, destination, meeting_date)["id"]

    def trip(self, trip_id: int):
        return self._one("SELECT * FROM trips WHERE id = %s", trip_id)

    def set_status(self, trip_id: int, status: str) -> None:
        self.conn.execute("UPDATE trips SET status = %s WHERE id = %s", (status, trip_id))

    def bookings(self, trip_id: int) -> dict:
        rows = self._all("SELECT * FROM bookings WHERE trip_id = %s", trip_id)
        return {row["kind"]: row for row in rows}

    def approved_amount(self, trip_id: int) -> Decimal:
        return self._one(
            "SELECT COALESCE(MAX(amount), 0) AS amount FROM approvals"
            " WHERE trip_id = %s AND approved", trip_id)["amount"]

    def record_approval(self, trip_id: int, amount: Decimal, approved: bool, who: str) -> None:
        self.conn.execute(
            "INSERT INTO approvals (trip_id, amount, approved, decided_by) VALUES (%s, %s, %s, %s)",
            (trip_id, amount, approved, who))

    # Actions ------------------------------------------------------------------

    def book_flight(self, trip_id: int, flight_id: str, price: Decimal) -> None:
        """Take one seat and save the booking together, or do neither."""
        with self.conn.transaction():
            taken = self._one(
                "UPDATE flights SET seats_left = seats_left - 1"
                " WHERE id = %s AND seats_left > 0 AND price = %s RETURNING id", flight_id, price)
            if not taken:
                raise NotAvailable(f"Flight {flight_id} is sold out or its price changed")
            self._add_booking(trip_id, "FLIGHT", flight_id, price)

    def book_hotel(self, trip_id: int, hotel_id: str, nights: int, price: Decimal) -> None:
        try:
            with self.conn.transaction():
                taken = self._one(
                    "UPDATE hotels SET rooms_left = rooms_left - 1"
                    " WHERE id = %s AND rooms_left > 0 AND price_per_night = %s RETURNING id",
                    hotel_id, price)
                if not taken:
                    raise NotAvailable(f"Hotel {hotel_id} is sold out or its price changed")
                self._add_booking(trip_id, "HOTEL", hotel_id, price * nights)
        except NotAvailable:
            self.conn.execute(
                "UPDATE hotels SET listed = false WHERE id = %s AND rooms_left = 0", (hotel_id,))
            raise

    def _add_booking(self, trip_id: int, kind: str, item_id: str, amount: Decimal) -> None:
        self.conn.execute(
            "INSERT INTO bookings (trip_id, kind, item_id, amount) VALUES (%s, %s, %s, %s)",
            (trip_id, kind, item_id, amount))

    def complete_trip(self, trip: dict, amount: Decimal, starts_on: date, ends_on: date) -> None:
        """Expense, calendar and status are fixed steps, so plain code does them."""
        with self.conn.transaction():
            self.conn.execute(
                "INSERT INTO expenses (trip_id, employee_id, amount) VALUES (%s, %s, %s)",
                (trip["id"], trip["employee_id"], amount))
            self.conn.execute(
                "INSERT INTO calendar_events VALUES (%s, %s, %s, %s, %s)",
                (trip["id"], trip["employee_id"], f"Business trip: {trip['destination']}",
                 starts_on, ends_on))
            self.set_status(trip["id"], "BOOKED")

    # Audit --------------------------------------------------------------------

    def audit(self, trip_id: int, actor: str, action: str, detail: dict) -> None:
        self.conn.execute(
            "INSERT INTO audit_log (trip_id, actor, action, detail) VALUES (%s, %s, %s, %s)",
            (trip_id, actor, action, json.dumps(detail, default=str)))

    def audit_trail(self, trip_id: int):
        return self._all("SELECT * FROM audit_log WHERE trip_id = %s ORDER BY id", trip_id)
