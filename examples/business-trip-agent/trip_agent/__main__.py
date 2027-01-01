"""Command line: python -m trip_agent {check,reset,run,show}"""

import argparse
import dataclasses
import json
import sys

import psycopg

from .agent import AgentStopped, Tool
from .config import load_settings
from .coordinator import People, TripCoordinator, total_booked, understand
from .db import Store, connect, reset
from .models import ModelError, create_model
from .sample_data import SAMPLE_REQUEST


def yes(question: str) -> bool:
    return input(f"{question} [y/N] ").strip().lower() in ("y", "yes")


def confirm(goal: dict) -> bool:
    print(f"\nI understood: {goal['destination']}, meeting on {goal['meeting_date']:%d %B %Y}.")
    return yes("Is that correct?")


def approve(plan, manager: str) -> bool:
    print(f"\nMANAGER APPROVAL ({manager})\n"
          f"  Flight {plan.flight['id']}: ${plan.flight['price']:,.2f}\n"
          f"  {plan.hotel['name']}, {plan.nights} nights: ${plan.hotel_cost:,.2f}\n"
          f"  Total: ${plan.total:,.2f}")
    return yes("Approve this cost?")


def command_check(settings) -> None:
    with connect(settings.database_url) as conn:
        ready = conn.execute("SELECT to_regclass('trip_agent.policy') AS t").fetchone()["t"]
    print("Database: OK" if ready else "Database: connected, but empty. Run: python -m trip_agent reset")
    if settings.provider == "demo":
        print("Model: demo (no AI)")
        return
    ping = Tool("say_ready", "Say that you are ready.", {}, lambda: {})
    reply = create_model(settings).chat("Call the say_ready tool.", [{"role": "user", "text": "Start"}], [ping])
    works = any(call.name == "say_ready" for call in reply.tool_calls)
    print(f"Model: {settings.provider} " + ("OK, it can call tools" if works else
          "replied, but did not call the tool. Try a different model."))


def command_run(settings, request: str, employee_id: str) -> int:
    model = create_model(settings)
    people = People(ask=lambda q: input(f"\n{q}\n> "), confirm=confirm, approve=approve)
    with connect(settings.database_url) as conn:
        store = Store(conn)
        employee = store.employee(employee_id)
        if not employee:
            print(f"Unknown employee: {employee_id}")
            return 1
        print(f"Model: {settings.provider}\nRequest: {request}")
        goal = understand(model, store, employee, request, people)
        if not goal:
            print("Nothing was booked. Please run it again with a clearer request.")
            return 1
        trip_id = store.create_trip(employee_id, goal["destination"], goal["meeting_date"])
        print(f"\nTrip {trip_id}: working")
        result = TripCoordinator(model, store, people, trip_id, report=print).run()

    print(f"\nTrip {trip_id}: {result['status']}")
    for kind, booking in sorted(result["bookings"].items()):
        print(f"  {kind:<7} {booking['item_id']}  ${booking['amount']:,.2f}")
    print(f"  TOTAL   ${total_booked(result['bookings']):,.2f}")
    if result["problem"]:
        print(f"  Problem: {result['problem']}")
    if result["status"] == "INCOMPLETE" and result["bookings"]:
        print("  A person must decide what to do with the bookings above.")
    print(f"  Model calls: {model.calls}, tokens: {model.tokens}, "
          f"model time: {model.seconds:.0f} s")
    print(f"See every step: python -m trip_agent show {trip_id}")
    return 0 if result["status"] == "BOOKED" else 1


def command_show(settings, trip_id: int) -> None:
    with connect(settings.database_url) as conn:
        for row in Store(conn).audit_trail(trip_id):
            print(f"{row['logged_at']:%H:%M:%S}  {row['actor']:<12} {row['action']:<28} "
                  f"{json.dumps(row['detail'])}")


def main() -> int:
    parser = argparse.ArgumentParser(prog="trip_agent", description=__doc__)
    parser.add_argument("--model", choices=["demo", "ollama", "bedrock"],
                        help="use this model instead of MODEL_PROVIDER")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="test the database and the model")
    commands.add_parser("reset", help="delete all trips and load the sample data")
    run = commands.add_parser("run", help="arrange a trip")
    run.add_argument("request", nargs="?", default=SAMPLE_REQUEST)
    run.add_argument("--employee", default="asha")
    show = commands.add_parser("show", help="print the audit log of a trip")
    show.add_argument("trip_id", type=int)
    args = parser.parse_args()

    settings = load_settings()
    if args.model:
        settings = dataclasses.replace(settings, provider=args.model)
    try:
        if args.command == "reset":
            with connect(settings.database_url) as conn:
                reset(conn)
            print("Sample data loaded.")
        elif args.command == "check":
            command_check(settings)
        elif args.command == "show":
            command_show(settings, args.trip_id)
        else:
            return command_run(settings, args.request, args.employee)
    except psycopg.errors.UndefinedTable:
        print("The tables do not exist yet. Run: python -m trip_agent reset", file=sys.stderr)
        return 1
    except psycopg.OperationalError as error:
        print(f"Cannot use the database: {error}\nIs it running? Try: docker compose up -d --wait",
              file=sys.stderr)
        return 1
    except (ModelError, AgentStopped) as error:
        print(error, file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
