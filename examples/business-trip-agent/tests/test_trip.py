"""Behavior of the whole system, with real PostgreSQL and no AI model."""

from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest

from trip_agent.coordinator import People, TripCoordinator, understand
from trip_agent.db import NotAvailable, Store, connect
from trip_agent.models import BudgetedModel, DemoModel, Reply, ToolCall
from trip_agent.sample_data import SAMPLE_REQUEST, sample_meeting_date


class Script:
    """A model that makes exactly the tool calls it is given."""

    def __init__(self, *calls):
        self.calls = list(calls)

    def chat(self, system, messages, tools):
        if not self.calls:
            return Reply("nothing left", [])
        name, args = self.calls.pop(0)
        return Reply("", [ToolCall("1", name, args)])


def people(approve=True, seen=None):
    def decide(plan, manager):
        if seen is not None:
            seen.append((plan.total, manager))
        return approve
    return People(ask=lambda q: "", confirm=lambda goal: True, approve=decide)


def new_trip(store):
    return store.create_trip("asha", "London", sample_meeting_date())


def coordinator(store, model=None, **kwargs):
    return TripCoordinator(model or DemoModel(), store, people(**kwargs), new_trip(store))


def count(store, table):
    return store.conn.execute(f"SELECT count(*) AS n FROM {table}").fetchone()["n"]


def test_full_trip_recovers_when_the_hotel_is_sold_out(store):
    asked = []
    work = coordinator(store, BudgetedModel(DemoModel(), max_calls=40), seen=asked)
    result = work.run()

    assert result["status"] == "BOOKED"
    assert work.model.calls == 8                         # the fewest possible
    assert result["bookings"]["FLIGHT"]["item_id"] == "FL-200"
    assert result["bookings"]["HOTEL"]["item_id"] == "HT-30"
    assert asked == [(Decimal("2400.00"), "maria")]      # asked once, not again for 2350
    expense = store.conn.execute("SELECT * FROM expenses").fetchone()
    assert expense["amount"] == Decimal("2350.00")
    assert count(store, "calendar_events") == 1
    actions = [row["action"] for row in store.audit_trail(result["trip_id"])]
    assert "hotel_not_available" in actions and actions[-2] == "expense_and_calendar_saved"


def test_request_becomes_a_confirmed_goal(store):
    employee = store.employee("asha")
    goal = understand(DemoModel(), store, employee, SAMPLE_REQUEST, people())
    assert goal == {"destination": "London", "meeting_date": sample_meeting_date()}

    refuse = People(ask=lambda q: "", confirm=lambda g: False, approve=lambda p, m: True)
    assert understand(DemoModel(), store, employee, SAMPLE_REQUEST, refuse) is None


def test_rejected_cost_books_nothing(store):
    result = coordinator(store, approve=False).run()
    assert result["status"] == "REJECTED"
    assert result["bookings"] == {}
    assert store.flight("FL-200")["seats_left"] == 4
    assert count(store, "expenses") == 0


@pytest.mark.parametrize("flight_id, hotel_id, problem", [
    ("FL-100", "HT-30", "arrives too late"),
    ("FL-400", "HT-30", "more than 1 stop"),
    ("FL-200", "HT-10", "more than 475"),
])
def test_policy_blocks_a_plan_even_if_the_model_insists(store, flight_id, hotel_id, problem):
    work = coordinator(store)
    answer = work.submit_plan(flight_id, hotel_id)
    assert answer["result"] == "NOT_ALLOWED"
    assert problem in answer["problems"][0]
    assert store.bookings(work.trip["id"]) == {}


def test_agent_cannot_choose_an_option_it_did_not_find(store):
    model = Script(("choose_flight", {"flight_id": "FL-999", "reason": "x"}),
                   ("choose_flight", {"flight_id": "FL-200", "reason": "ok"}))
    assert coordinator(store, model).find_flight()["flight_id"] == "FL-200"


def test_stops_after_three_errors(store):
    bad = ("submit_plan", {"flight_id": "X", "hotel_id": "Y"})
    model = Script(*[bad] * 10)
    result = coordinator(store, model).run()
    assert result["status"] == "INCOMPLETE"
    assert len(model.calls) == 7


def test_model_call_budget_stops_the_trip(store):
    result = coordinator(store, BudgetedModel(DemoModel(), max_calls=3)).run()
    assert result["status"] == "INCOMPLETE"
    assert "budget" in result["problem"]


def test_incomplete_trip_keeps_and_reports_the_booked_flight(store):
    plan = ("submit_plan", {"flight_id": "FL-200", "hotel_id": "HT-20"})
    result = coordinator(store, Script(plan)).run()
    assert result["status"] == "INCOMPLETE"
    assert list(result["bookings"]) == ["FLIGHT"]


def test_booked_flight_cannot_be_swapped_or_booked_twice(store):
    work = coordinator(store)
    assert work.submit_plan("FL-200", "HT-20")["result"] == "HOTEL_NOT_AVAILABLE"
    with pytest.raises(Exception, match="already booked"):
        work.submit_plan("FL-300", "HT-30")
    work.submit_plan("FL-200", "HT-30")
    assert store.flight("FL-200")["seats_left"] == 3


def test_changed_price_is_not_booked(store):
    trip_id = new_trip(store)
    with pytest.raises(NotAvailable):
        store.book_flight(trip_id, "FL-200", Decimal("1400"))
    assert store.bookings(trip_id) == {}


def test_last_seat_is_sold_only_once(store, test_url):
    store.conn.execute("UPDATE flights SET seats_left = 1 WHERE id = 'FL-200'")
    trips = [new_trip(store) for _ in range(8)]

    def book(trip_id):
        with connect(test_url) as conn:
            try:
                Store(conn).book_flight(trip_id, "FL-200", Decimal("1500"))
                return True
            except NotAvailable:
                return False

    with ThreadPoolExecutor(8) as pool:
        assert sum(pool.map(book, trips)) == 1
    assert count(store, "bookings") == 1


def test_no_options_needs_no_model_call(store):
    store.conn.execute("UPDATE hotels SET listed = false")
    assert coordinator(store, Script()).find_hotel("FL-200")["result"] == "NO_OPTIONS"


def test_find_flight_keeps_a_flight_that_is_already_booked(store):
    work = coordinator(store, Script())
    work.submit_plan("FL-200", "HT-20")
    assert work.find_flight()["flight_id"] == "FL-200"
