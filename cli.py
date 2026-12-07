"""Interactive terminal entry point and reusable transcript runner."""
import argparse
import asyncio
import json
import logging
from uuid import uuid4

from langchain_core.messages import AIMessage, ToolMessage

from agent import build_agent


def display_search(message):
    payload = json.loads(message.content)
    lines = [payload["message"]]
    for row in payload["options"]:
        price = "price unknown" if row["price"] is None else f"{row['currency']} {row['price']:.2f}"
        lines.append(f"{row['option']}. {row['name']} ({row['code'].strip()}) | "
                     f"{price}/{row['uom']} | {row['description']}")
    return "\n".join(lines)


async def turn(agent, config, request, trace=False):
    current = await agent.aget_state(config)
    previous = len(current.values.get("messages", []))
    result = await agent.ainvoke({"messages": [{"role": "user", "content": request}]}, config)
    new_messages = result["messages"][previous:]
    if trace:
        for message in new_messages:
            if isinstance(message, ToolMessage):
                print(f"Tool {message.name}: {message.content}")
    last = new_messages[-1]
    if isinstance(last, ToolMessage) and last.name == "search_products":
        return display_search(last)
    return last.text if isinstance(last, AIMessage) else str(last.content)


async def run(requests, trace):
    agent = build_agent()
    config = {"configurable": {"thread_id": uuid4().hex}, "recursion_limit": 14}
    if requests:
        for request in requests:
            print(f"User: {request}")
            print(f"Agent: {await turn(agent, config, request, trace)}")
        return
    while True:
        try:
            request = input("You> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if request in {"/exit", "/quit"}:
            break
        if request:
            print(await turn(agent, config, request, trace))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--say", action="append", default=[])
    args = parser.parse_args()
    if args.trace:
        logging.basicConfig(level=logging.INFO, format="%(message)s")
        logging.getLogger("httpx").setLevel(logging.WARNING)
    try:
        asyncio.run(run(args.say, args.trace))
    except ValueError as error:
        if str(error).startswith("Set OPENAI_API_KEY"):
            parser.exit(2, f"{error}\n")
        raise


if __name__ == "__main__":
    main()
