"""The messages sent to Ollama and Bedrock have the right shape. No network is used."""

import json

import boto3
import httpx
import pytest
from botocore.stub import Stubber

from trip_agent.agent import Tool
from trip_agent.models import BedrockModel, ModelError, OllamaModel

TOOL = Tool("search_flights", "List flights.", {"city": {"type": "string"}}, lambda: {}, ("city",))
RESULT = {"id": "call-1", "name": "search_flights", "content": '{"flights": []}', "error": False}


def test_ollama_request_and_reply():
    sent = []
    answer = {"role": "assistant", "content": "", "tool_calls": [
        {"function": {"name": "search_flights", "arguments": {"city": "London"}}}]}

    def server(request):
        sent.append(json.loads(request.content))
        return httpx.Response(200, json={"message": answer, "prompt_eval_count": 10, "eval_count": 5})

    model = OllamaModel("http://ollama", "qwen3:8b", httpx.Client(transport=httpx.MockTransport(server)))
    start = [{"role": "user", "text": "Go"}]
    reply = model.chat("Rules", start, [TOOL])
    assert (reply.tool_calls[0].name, reply.tool_calls[0].args) == ("search_flights", {"city": "London"})
    assert reply.tokens == 15

    model.chat("Rules", start + [{"role": "assistant", "raw": reply.raw},
                                 {"role": "tool", "results": [RESULT]}], [TOOL])
    assert sent[1]["messages"][2] == answer
    assert sent[1]["messages"][3] == {
        "role": "tool", "tool_name": "search_flights", "content": '{"flights": []}'}
    assert sent[1]["tools"][0]["function"]["parameters"]["required"] == ["city"]


def test_ollama_missing_model_gives_a_useful_message():
    client = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(404)))
    with pytest.raises(ModelError, match="ollama pull qwen3:8b"):
        OllamaModel("http://ollama", "qwen3:8b", client).chat("x", [], [])


def test_bedrock_request_and_reply():
    client = boto3.client("bedrock-runtime", region_name="us-east-1",
                          aws_access_key_id="test", aws_secret_access_key="test")
    answer = {"role": "assistant", "content": [
        {"text": "Searching."},
        {"toolUse": {"toolUseId": "call-1", "name": "search_flights", "input": {"city": "London"}}}]}
    response = {"output": {"message": answer}, "stopReason": "tool_use", "metrics": {"latencyMs": 1},
                "usage": {"inputTokens": 10, "outputTokens": 5, "totalTokens": 15}}
    start = [{"role": "user", "text": "Go"}]

    def expected(messages):
        return {"modelId": "test-model", "system": [{"text": "Rules"}], "messages": messages,
                "inferenceConfig": {"maxTokens": 4096},
                "toolConfig": {"tools": [{"toolSpec": {
                    "name": "search_flights", "description": "List flights.",
                    "inputSchema": {"json": TOOL.schema}}}]}}

    first = [{"role": "user", "content": [{"text": "Go"}]}]
    second = first + [answer, {"role": "user", "content": [{"toolResult": {
        "toolUseId": "call-1", "content": [{"text": '{"flights": []}'}], "status": "success"}}]}]
    with Stubber(client) as stub:                # also checks requests against the AWS API model
        stub.add_response("converse", response, expected(first))
        stub.add_response("converse", response, expected(second))
        stub.add_client_error("converse", "AccessDeniedException", "No access")
        model = BedrockModel("us-east-1", "test-model", client)
        reply = model.chat("Rules", start, [TOOL])
        assert reply.tool_calls[0].args == {"city": "London"} and reply.tokens == 15
        model.chat("Rules", start + [{"role": "assistant", "raw": reply.raw},
                                     {"role": "tool", "results": [RESULT]}], [TOOL])
        with pytest.raises(ModelError, match="model access"):
            model.chat("Rules", start, [TOOL])
