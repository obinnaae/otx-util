"""Run a scoped Opencheque job with LangGraph or the OpenAI Agents SDK."""

import argparse
import asyncio
import json
import time
from typing import TypedDict

from openai import AsyncOpenAI, OpenAI
from opencheque_agent import AgentError, Broker, Gateway, SYSTEM, credential


def invoke(broker, name, raw):
    try:
        return broker.call(name, json.loads(raw))
    except ValueError:
        return {"ok": False, "error": "TOOL_ARGUMENTS"}
    except AgentError as exc:
        return {"ok": False, "error": str(exc)}


def completed(broker):
    if not broker.completed():
        raise AgentError("AGENT_INCOMPLETE")
    cases = list(broker.results.values())
    return {
        "status": "COMPLETED",
        "cases": cases,
        "charged_minor": sum(case["charged_minor"] for case in cases),
        "tool_calls": broker.calls,
    }


class Turn(TypedDict):
    history: list
    calls: list
    turns: int


def langgraph(client, model, broker, max_turns=48, max_seconds=900):
    from langgraph.graph import END, START, StateGraph
    from langsmith import tracing_context

    tools = [
        {
            "type": "function",
            "name": t["name"],
            "description": t["description"],
            "parameters": t["input_schema"],
            "strict": False,
        }
        for t in broker.gateway.discover()
    ]
    deadline = time.monotonic() + max_seconds

    def model_turn(state):
        if state["turns"] >= max_turns or time.monotonic() >= deadline:
            raise AgentError("AGENT_DEADLINE")
        response = client.responses.create(
            model=model,
            input=state["history"],
            instructions=SYSTEM,
            tools=tools,
            store=False,
            parallel_tool_calls=False,
            max_output_tokens=4096,
            include=["reasoning.encrypted_content"],
        )
        if response.status != "completed":
            raise AgentError("AGENT_INCOMPLETE")
        output = [
            item.model_dump(mode="json", exclude_none=True) for item in response.output
        ]
        return {
            "history": state["history"] + output,
            "turns": state["turns"] + 1,
            "calls": [item for item in output if item["type"] == "function_call"],
        }

    def tool_turn(state):
        history = list(state["history"])
        for call in state["calls"]:
            if time.monotonic() >= deadline:
                raise AgentError("AGENT_DEADLINE")
            result = invoke(broker, call["name"], call["arguments"])
            history.append(
                {
                    "type": "function_call_output",
                    "call_id": call["call_id"],
                    "output": json.dumps(result, separators=(",", ":")),
                }
            )
        return {"history": history, "calls": []}

    with tracing_context(enabled=False):
        graph = StateGraph(Turn)
        graph.add_node("model", model_turn)
        graph.add_node("tools", tool_turn)
        graph.add_edge(START, "model")
        graph.add_conditional_edges("model", lambda s: "tools" if s["calls"] else END)
        graph.add_edge("tools", "model")
        graph.compile().invoke(
            {
                "history": [
                    {"role": "user", "content": json.dumps(broker.job, sort_keys=True)}
                ],
                "turns": 0,
                "calls": [],
            },
            {"recursion_limit": 2 * max_turns + 1},
        )
    return completed(broker)


async def agents_sdk(client, model, broker, max_turns=48, max_seconds=900):
    from agents import (
        Agent,
        FunctionTool,
        ModelSettings,
        OpenAIResponsesModel,
        RunConfig,
        Runner,
    )

    gate = asyncio.Lock()

    def function(definition):
        name = definition["name"]

        async def call(_context, raw):
            async with gate:
                return json.dumps(
                    await asyncio.to_thread(invoke, broker, name, raw),
                    separators=(",", ":"),
                )

        return FunctionTool(
            name=name,
            description=definition["description"],
            params_json_schema=definition["input_schema"],
            on_invoke_tool=call,
            strict_json_schema=False,
        )

    async with asyncio.timeout(max_seconds):
        tools = [
            function(definition)
            for definition in await asyncio.to_thread(broker.gateway.discover)
        ]
        agent = Agent(
            name="Opencheque",
            instructions=SYSTEM,
            tools=tools,
            model=OpenAIResponsesModel(model, client),
            model_settings=ModelSettings(
                store=False,
                parallel_tool_calls=False,
                max_tokens=4096,
                response_include=["reasoning.encrypted_content"],
            ),
        )
        await Runner.run(
            agent,
            json.dumps(broker.job, sort_keys=True),
            max_turns=max_turns,
            run_config=RunConfig(
                tracing_disabled=True, trace_include_sensitive_data=False
            ),
        )
    return completed(broker)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("framework", choices=["langgraph", "openai-agents"])
    for name in ["gateway", "token-file", "api-key-file", "model", "job"]:
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--ca-file")
    args = parser.parse_args()
    gateway = Gateway(args.gateway, args.token_file, args.ca_file)
    try:
        with open(args.job, "rb") as stream:
            raw = stream.read(65537)
        if len(raw) > 65536:
            raise AgentError("JOB_INVALID")
        broker = Broker(gateway, json.loads(raw))
        options = {
            "api_key": credential(args.api_key_file),
            "base_url": "https://api.openai.com/v1",
            "max_retries": 0,
            "timeout": 45.0,
        }
        if args.framework == "langgraph":
            with OpenAI(**options) as client:
                result = langgraph(client, args.model, broker)
        else:

            async def run():
                async with AsyncOpenAI(**options) as client:
                    return await agents_sdk(client, args.model, broker)

            result = asyncio.run(run())
        print(json.dumps(result))
    except Exception as exc:
        raise SystemExit(
            str(exc) if isinstance(exc, AgentError) else "ADAPTER_FAILURE"
        ) from None
    finally:
        gateway.close()


if __name__ == "__main__":
    main()
