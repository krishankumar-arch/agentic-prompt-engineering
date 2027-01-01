"""Invented data. Dates move forward each year, so the example keeps working."""

from datetime import date, timedelta

SAMPLE_REQUEST = (
    "I have a customer meeting in London on 12 May. Arrange the trip within company policy."
)


def sample_meeting_date(today: date | None = None) -> date:
    """The next 12 May that is at least two weeks away."""
    today = today or date.today()
    meeting = date(today.year, 5, 12)
    return meeting if meeting >= today + timedelta(days=14) else date(today.year + 1, 5, 12)


def load(conn) -> None:
    meeting = sample_meeting_date()

    def day(offset: int) -> date:
        return meeting + timedelta(days=offset)

    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO employees VALUES (%s, %s, %s, %s)",
            [("maria", "Maria Example", "Chicago", None), ("asha", "Asha Example", "Chicago", "maria")],
        )
        cur.execute(
            "INSERT INTO policy (max_hotel_per_night, max_stops, approval_limit, arrive_days_before)"
            " VALUES (475, 1, 2000, 1)"
        )
        cur.executemany(
            "INSERT INTO flights VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            [
                # Cheapest, but it lands on the meeting day
                ("FL-100", "Chicago", "London", day(-1), day(0), day(1), 0, 980, 9),
                ("FL-200", "Chicago", "London", day(-2), day(-1), day(1), 0, 1500, 4),
                ("FL-300", "Chicago", "London", day(-2), day(-1), day(1), 1, 1640, 7),
                # Cheap, but it has too many stops
                ("FL-400", "Chicago", "London", day(-3), day(-1), day(1), 2, 1100, 5),
            ],
        )
        cur.executemany(
            "INSERT INTO hotels VALUES (%s, %s, %s, %s, %s, %s, %s)",
            [
                # Closest, but above the nightly limit
                ("HT-10", "London", "Palace View", 0.2, 720, True, 3),
                # Search still shows this hotel, but it is really full
                ("HT-20", "London", "City Square", 0.5, 450, True, 0),
                ("HT-30", "London", "Riverside Inn", 1.2, 425, True, 6),
                ("HT-40", "London", "Airport Rest", 21.0, 190, True, 12),
            ],
        )
