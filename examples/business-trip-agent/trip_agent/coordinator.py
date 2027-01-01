"""Orchestration. The coordinator agent decides the order. Code enforces the rules."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .agent import AgentStopped, Done, Tool, ToolError, run_agent
from .db import NotAvailable, Store
from .governance import Plan, find_violations, latest_arrival, needs_approval
from .models import ModelError

TEXT = {"type": "string"}


@dataclass
class People:
    """How the system talks to people. The command line and the tests each supply one."""
    ask: Callable[[str], str]                     # a question for the employee
    confirm: Callable[[dict], bool]               # employee: did I understand you?
    approve: Callable[[Plan, str], bool]          # manager: is this cost approved?


def understand(model, store: Store, employee: dict, request: str, people: People) -> dict | None:
    """Turn free text into an exact goal, and have the employee confirm it."""
    cities = store.destinations(employee["home_city"])

    def record_request(destination: str, meeting_date: str):
        if destination not in cities:
            raise ToolError(f"Unknown destination. Available: {cities}")
        try:
            day = date.fromisoformat(meeting_date)
        except ValueError:
            raise ToolError("meeting_date must look like 2030-01-31") from None
        if day <= date.today():
            raise ToolError("meeting_date must be in the future")
        return Done({"destination": destination, "meeting_date": day})

    goal = run_agent(
        model, "intake",
        f"Today is {date.today():%A %d %B %Y}.\nAvailable destinations: {cities}\n"
        f"<request>\n{request}\n</request>",
        [
            Tool("record_request", "Save the destination and meeting date.",
                 {"destination": TEXT, "meeting_date": {**TEXT, "description": "YYYY-MM-DD"}},
                 record_request, ("destination", "meeting_date")),
            Tool("ask_employee", "Ask the employee one short question if a detail is missing.",
                 {"question": TEXT}, lambda question: {"answer": people.ask(question)},
                 ("question",)),
        ],
        audit=lambda *_: None)                    # no trip exists yet, so nothing to log
    return goal if people.confirm(goal) else None


class TripCoordinator:
    def __init__(self, model, store: Store, people: People, trip_id: int,
                 report: Callable[[str], None] = lambda line: None):
        self.model, self.store, self.people, self.report = model, store, people, report
        self.trip = store.trip(trip_id)
        self.employee = store.employee(self.trip["employee_id"])
        self.policy = store.policy()

    def run(self) -> dict:
        trip = self.trip
        task = (f"Arrange a trip from {self.employee['home_city']} to {trip['destination']} "
                f"for a meeting on {trip['meeting_date']}.")
        problem = None
        try:
            status = run_agent(self.model, "coordinator", task, self._tools(), self._audit,
                               max_steps=15)["status"]
        except (AgentStopped, ModelError) as error:
            status, problem = "INCOMPLETE", str(error)
        if status != "BOOKED":                    # complete_trip() already saved BOOKED
            self.store.set_status(trip["id"], status)
        return {"trip_id": trip["id"], "status": status, "problem": problem,
                "bookings": self.store.bookings(trip["id"])}

    def _audit(self, actor: str, action: str, detail: dict) -> None:
        self.store.audit(self.trip["id"], actor, action, detail)
        self.report(f"  {actor:<12} {action}")

    def _tools(self) -> list[Tool]:
        return [
            Tool("find_flight", "Ask the flight agent for the best flight.", {}, self.find_flight),
            Tool("find_hotel", "Ask the hotel agent for the best hotel for this flight's dates.",
                 {"flight_id": TEXT}, self.find_hotel, ("flight_id",)),
            Tool("submit_plan", "Send the plan for policy checks, approval and booking.",
                 {"flight_id": TEXT, "hotel_id": TEXT}, self.submit_plan,
                 ("flight_id", "hotel_id")),
        ]

    # Specialized agents -------------------------------------------------------

    def find_flight(self) -> dict:
        booked = self.store.bookings(self.trip["id"]).get("FLIGHT")
        if booked:
            return {"flight_id": booked["item_id"], "reason": "Already booked. Keep this flight."}
        arrive_by = latest_arrival(self.trip["meeting_date"], self.policy)
        options = self.store.search_flights(
            self.employee["home_city"], self.trip["destination"], arrive_by,
            self.policy["max_stops"])
        return self._choose("flight", options)

    def find_hotel(self, flight_id: str) -> dict:
        if not self.store.flight(flight_id):
            raise ToolError(f"Unknown flight {flight_id}")
        options = self.store.search_hotels(
            self.trip["destination"], self.policy["max_hotel_per_night"])
        return self._choose("hotel", options)

    def _choose(self, name: str, options: list[dict]) -> dict:
        """Searching is always the same step, so code does it. The agent only chooses."""
        self._audit(name, "options_found", {"ids": [option["id"] for option in options]})
        if not options:
            return {"result": "NO_OPTIONS", "message": f"No {name} meets the dates and policy"}
        id_name = f"{name}_id"

        def choose(reason: str, **choice):
            if choice[id_name] not in [option["id"] for option in options]:
                raise ToolError(f"Choose an id from: {[option['id'] for option in options]}")
            return Done({id_name: choice[id_name], "reason": reason})

        task = (f"Every option below is available and meets the company policy. Choose one.\n"
                f"OPTIONS\n{json.dumps(options, default=str)}")
        tool = Tool(f"choose_{name}", f"Choose one {name} from the options.",
                    {id_name: TEXT, "reason": TEXT}, choose, (id_name, "reason"))
        try:
            return run_agent(self.model, name, task, [tool], self._audit)
        except AgentStopped as error:
            raise ToolError(str(error)) from error

    # Governance, then action --------------------------------------------------

    def submit_plan(self, flight_id: str, hotel_id: str) -> dict | Done:
        trip_id = self.trip["id"]
        flight, hotel = self.store.flight(flight_id), self.store.hotel(hotel_id)
        if not flight or not hotel:
            raise ToolError("Unknown flight_id or hotel_id")
        booked = self.store.bookings(trip_id).get("FLIGHT")
        if booked and booked["item_id"] != flight_id:
            raise ToolError(f"Flight {booked['item_id']} is already booked. Keep it.")

        plan = Plan(flight, hotel)
        problems = find_violations(plan, self.trip, self.employee["home_city"], self.policy)
        self._audit("governance", "policy_check", {"total": plan.total, "problems": problems})
        if problems:
            return {"result": "NOT_ALLOWED", "problems": problems}

        if needs_approval(plan.total, self.policy, self.store.approved_amount(trip_id)):
            manager = self.employee["manager_id"]
            if not manager:
                return Done(self._end("No manager can approve this cost"))
            approved = self.people.approve(plan, manager)
            self.store.record_approval(trip_id, plan.total, approved, manager)
            self._audit("governance", "approved" if approved else "rejected",
                        {"by": manager, "amount": plan.total})
            if not approved:
                return Done(self._end("The manager did not approve the cost"))

        if not booked:
            try:
                self.store.book_flight(trip_id, flight_id, flight["price"])
            except NotAvailable as error:
                return {"result": "FLIGHT_NOT_AVAILABLE", "message": str(error)}
            self._audit("booking", "flight_booked", {"id": flight_id, "amount": flight["price"]})
        try:
            self.store.book_hotel(trip_id, hotel_id, plan.nights, hotel["price_per_night"])
        except NotAvailable as error:
            self._audit("booking", "hotel_not_available", {"id": hotel_id})
            return {"result": "HOTEL_NOT_AVAILABLE", "message": str(error),
                    "booked_flight": flight_id, "next": "Find another hotel for this flight"}
        self._audit("booking", "hotel_booked", {"id": hotel_id, "amount": plan.hotel_cost})

        self.store.complete_trip(
            self.trip, plan.total, flight["departs_on"], flight["returns_on"])
        self._audit("records", "expense_and_calendar_saved", {"amount": plan.total})
        return Done({"status": "BOOKED", "total": plan.total})

    def _end(self, reason: str) -> dict:
        """If the flight is already booked, a person must decide what to do with it."""
        booked = self.store.bookings(self.trip["id"])
        return {"status": "INCOMPLETE" if booked else "REJECTED", "reason": reason}


def total_booked(bookings: dict) -> Decimal:
    return sum((b["amount"] for b in bookings.values()), Decimal(0))
