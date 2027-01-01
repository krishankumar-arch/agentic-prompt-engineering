"""The agent loop: reason, act, observe, and repeat. Every agent uses this one function."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

PROMPTS = Path(__file__).parent / "prompts"


class AgentStopped(Exception):
    """The agent could not finish its task within its limits."""


class ToolError(Exception):
    """A problem the model can fix, such as a wrong argument."""


@dataclass
class Done:
    """A tool returns this to end the agent's work."""
    value: dict


@dataclass
class Tool:
    name: str
    description: str
    properties: dict
    handler: Callable[..., dict | Done]
    required: tuple[str, ...] = ()

    @property
    def schema(self) -> dict:
        return {"type": "object", "properties": self.properties, "required": list(self.required)}

    def run(self, args: dict) -> dict | Done:
        if not isinstance(args, dict):
            raise ToolError("Arguments must be an object")
        missing = [name for name in self.required if args.get(name) in (None, "")]
        if missing:
            raise ToolError(f"Missing arguments: {missing}")
        args = {name: value for name, value in args.items() if name in self.properties}
        not_text = [name for name, value in args.items() if not isinstance(value, str)]
        if not_text:                       # every argument in this example is text
            raise ToolError(f"These arguments must be text: {not_text}")
        return self.handler(**args)


def run_agent(model, name: str, task: str, tools: list[Tool],
              audit: Callable[[str, str, dict], None], max_steps: int = 10) -> dict:
    system = (PROMPTS / f"{name}.pmt").read_text()
    by_name = {tool.name: tool for tool in tools}
    messages = [{"role": "user", "text": task}]
    errors = 0

    for _ in range(max_steps):
        reply = model.chat(system, messages, tools)                         # Reason
        messages.append({"role": "assistant", "raw": reply.raw})
        if not reply.tool_calls:
            errors += 1
            if errors >= 3:
                break
            messages.append({"role": "user", "text": "Continue by calling one of your tools."})
            continue

        results = []
        for call in reply.tool_calls:
            try:
                if call.name not in by_name:
                    raise ToolError(f"No tool named {call.name}. Use: {sorted(by_name)}")
                result = by_name[call.name].run(call.args)                  # Act
            except ToolError as error:
                errors += 1
                result = {"error": str(error)}
            if isinstance(result, Done):
                audit(name, call.name, {"args": call.args, "result": result.value})
                return result.value
            audit(name, call.name, {"args": call.args, "result": result})
            results.append({"id": call.id, "name": call.name, "error": "error" in result,
                            "content": json.dumps(result, default=str)})
        messages.append({"role": "tool", "results": results})               # Observe
        if errors >= 3:
            break

    audit(name, "stopped", {"errors": errors})
    raise AgentStopped(f"The {name} agent stopped after {errors} errors or {max_steps} steps")
