"""Rules in code. The model cannot change, skip or argue with them."""

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal


@dataclass(frozen=True)
class Plan:
    flight: dict
    hotel: dict

    @property
    def nights(self) -> int:
        return (self.flight["returns_on"] - self.flight["arrives_on"]).days

    @property
    def hotel_cost(self) -> Decimal:
        return self.hotel["price_per_night"] * self.nights

    @property
    def total(self) -> Decimal:
        return self.flight["price"] + self.hotel_cost


def latest_arrival(meeting_date: date, policy: dict) -> date:
    return meeting_date - timedelta(days=policy["arrive_days_before"])


def find_violations(plan: Plan, trip: dict, origin: str, policy: dict) -> list[str]:
    """Check the plan against the trip and the policy, using data from the database."""
    flight, hotel, problems = plan.flight, plan.hotel, []
    if (flight["origin"], flight["destination"]) != (origin, trip["destination"]):
        problems.append("The flight is for a different route")
    if flight["arrives_on"] > latest_arrival(trip["meeting_date"], policy):
        problems.append("The flight arrives too late for the meeting")
    if flight["returns_on"] < trip["meeting_date"]:
        problems.append("The flight returns before the meeting")
    if flight["stops"] > policy["max_stops"]:
        problems.append(f"The flight has more than {policy['max_stops']} stop(s)")
    if hotel["city"] != trip["destination"]:
        problems.append("The hotel is in a different city")
    if hotel["price_per_night"] > policy["max_hotel_per_night"]:
        problems.append(f"The hotel costs more than {policy['max_hotel_per_night']} per night")
    return problems


def needs_approval(total: Decimal, policy: dict, already_approved: Decimal) -> bool:
    """A manager's approval covers later plans that cost the same or less."""
    return total > policy["approval_limit"] and total > already_approved
