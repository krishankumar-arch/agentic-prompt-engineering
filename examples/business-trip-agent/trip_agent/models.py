"""Reasoning layer. One interface, three providers: demo, Ollama and Amazon Bedrock.

A conversation is a list of messages:
  {"role": "user", "text": str}
  {"role": "assistant", "raw": <the provider's own message, sent back unchanged>}
  {"role": "tool", "results": [{"id", "name", "content", "error"}]}
"""

import json
import time
from dataclasses import dataclass, field

import httpx

from .config import Settings
from .sample_data import sample_meeting_date


class ModelError(Exception):
    """The model cannot be used. The message says what to do."""


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict


@dataclass
class Reply:
    text: str
    tool_calls: list[ToolCall]
    raw: dict = field(default_factory=dict)
    tokens: int = 0


class OllamaModel:
    def __init__(self, url: str, model: str, client: httpx.Client | None = None):
        self.url, self.model = url, model
        self.client = client or httpx.Client(timeout=600)

    def chat(self, system: str, messages: list[dict], tools: list) -> Reply:
        out = [{"role": "system", "content": system}]
        for message in messages:
            if message["role"] == "user":
                out.append({"role": "user", "content": message["text"]})
            elif message["role"] == "assistant":
                out.append(message["raw"])
            else:
                out += [{"role": "tool", "tool_name": r["name"], "content": r["content"]}
                        for r in message["results"]]
        body = {
            "model": self.model, "messages": out, "stream": False,
            "options": {"temperature": 0, "num_ctx": 16384},
            "tools": [{"type": "function", "function": {
                "name": t.name, "description": t.description, "parameters": t.schema}}
                for t in tools],
        }
        try:
            response = self.client.post(f"{self.url}/api/chat", json=body)
        except httpx.TimeoutException as error:
            raise ModelError("Ollama took too long. Try a smaller model.") from error
        except httpx.HTTPError as error:
            raise ModelError(f"Cannot reach Ollama at {self.url}. Is it running?") from error
        if response.status_code == 404:
            raise ModelError(f"Model not found. Run: ollama pull {self.model}")
        if response.is_error:
            raise ModelError(f"Ollama error {response.status_code}: {response.text[:300]}")
        data = response.json()
        message = data["message"]
        calls = [
            ToolCall(str(i), c["function"]["name"], c["function"].get("arguments") or {})
            for i, c in enumerate(message.get("tool_calls") or [])
        ]
        tokens = data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
        return Reply(message.get("content", ""), calls, message, tokens)


class BedrockModel:
    def __init__(self, region: str, model_id: str, client=None):
        self.model_id = model_id
        if client is None:
            import boto3
            from botocore.config import Config
            client = boto3.client(
                "bedrock-runtime", region_name=region,
                config=Config(read_timeout=300, retries={"max_attempts": 3, "mode": "standard"}))
        self.client = client

    def chat(self, system: str, messages: list[dict], tools: list) -> Reply:
        from botocore.exceptions import BotoCoreError, ClientError

        out = []
        for message in messages:
            if message["role"] == "user":
                out.append({"role": "user", "content": [{"text": message["text"]}]})
            elif message["role"] == "assistant":
                out.append(message["raw"])
            else:
                out.append({"role": "user", "content": [
                    {"toolResult": {
                        "toolUseId": r["id"], "content": [{"text": r["content"]}],
                        "status": "error" if r["error"] else "success"}}
                    for r in message["results"]]})
        try:
            response = self.client.converse(
                modelId=self.model_id, system=[{"text": system}], messages=out,
                inferenceConfig={"maxTokens": 4096},
                toolConfig={"tools": [{"toolSpec": {
                    "name": t.name, "description": t.description,
                    "inputSchema": {"json": t.schema}}} for t in tools]})
        except (BotoCoreError, ClientError) as error:
            raise ModelError(
                f"Bedrock call failed: {error}\n"
                "Check your AWS sign-in, region, model access and BEDROCK_MODEL_ID.") from error
        if response.get("stopReason") == "max_tokens":
            raise ModelError("The model's reply was cut off at the token limit.")
        raw = response["output"]["message"]
        raw = raw if raw.get("content") else {**raw, "content": [{"text": "(empty reply)"}]}
        blocks = raw["content"]
        calls = [ToolCall(b["toolUse"]["toolUseId"], b["toolUse"]["name"], b["toolUse"]["input"])
                 for b in blocks if "toolUse" in b]
        text = "".join(b["text"] for b in blocks if "text" in b)
        return Reply(text, calls, raw, response.get("usage", {}).get("totalTokens", 0))


class DemoModel:
    """Not AI. Fixed rules that act out the sample request, to check the setup for free."""

    def chat(self, system: str, messages: list[dict], tools: list) -> Reply:
        names = {tool.name for tool in tools}
        last = messages[-1]["results"][-1] if messages[-1]["role"] == "tool" else None
        data = json.loads(last["content"]) if last else {}

        if "record_request" in names:
            return self._call("record_request", destination="London",
                              meeting_date=sample_meeting_date().isoformat())
        if "choose_flight" in names:
            best = min(self._options(messages), key=lambda f: float(f["price"]))
            return self._call("choose_flight", flight_id=best["id"], reason="Lowest price")
        if "choose_hotel" in names:
            best = min(self._options(messages), key=lambda h: float(h["km_to_center"]))
            return self._call("choose_hotel", hotel_id=best["id"], reason="Closest to the center")

        # Coordinator
        if not last:
            return self._call("find_flight")
        if last["name"] == "find_flight":
            return self._call("find_hotel", flight_id=data["flight_id"])
        if last["name"] == "find_hotel":
            flight_id = next(
                json.loads(r["content"])["flight_id"] for m in messages if m["role"] == "tool"
                for r in m["results"] if r["name"] == "find_flight")
            return self._call("submit_plan", flight_id=flight_id, hotel_id=data["hotel_id"])
        if data.get("result") == "HOTEL_NOT_AVAILABLE":
            return self._call("find_hotel", flight_id=data["booked_flight"])
        return Reply("I cannot continue.", [])

    @staticmethod
    def _options(messages: list[dict]) -> list[dict]:
        return json.loads(messages[0]["text"].split("OPTIONS\n")[1])

    @staticmethod
    def _call(name: str, **args) -> Reply:
        return Reply("", [ToolCall("demo", name, args)])


class BudgetedModel:
    """Counts calls and tokens, and stops the trip when the budget is used."""

    def __init__(self, model, max_calls: int):
        self.model, self.max_calls = model, max_calls
        self.calls = self.tokens = 0
        self.seconds = 0.0               # time spent in the model, not waiting for people

    def chat(self, system: str, messages: list[dict], tools: list) -> Reply:
        if self.calls >= self.max_calls:
            raise ModelError(f"Stopped: the budget of {self.max_calls} model calls is used.")
        self.calls += 1
        started = time.monotonic()
        reply = self.model.chat(system, messages, tools)
        self.seconds += time.monotonic() - started
        self.tokens += reply.tokens
        return reply


def create_model(settings: Settings) -> BudgetedModel:
    if settings.provider == "demo":
        model = DemoModel()
    elif settings.provider == "ollama":
        model = OllamaModel(settings.ollama_url, settings.ollama_model)
    elif settings.provider == "bedrock":
        model = BedrockModel(settings.aws_region, settings.bedrock_model_id)
    else:
        raise ModelError("MODEL_PROVIDER must be demo, ollama or bedrock.")
    return BudgetedModel(model, settings.max_model_calls)
