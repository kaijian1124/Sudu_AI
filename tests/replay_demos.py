"""Generate offline transcripts through the real graph and a scripted model."""
import asyncio
import json
from pathlib import Path

from agent import build_agent
from cli import turn
from tests.test_dialogue import ScriptedModel

SCENARIOS = {
    "clarification": [
        ("Find a PG16 cable gland.", "search_products", {"query": "Cable Gland PG16"}),
        ("The brass one.", "get_product_details", {"product_id": "P-0018"}),
    ],
    "shortlist": [
        ("Find the brass PG16 gland.", "search_products", {"query": "CBL-GLD-PG16-BR"}),
        ("Add three.", "add_to_shortlist", {"quantity": 3}),
        ("Add two more.", "add_to_shortlist", {"quantity": 2}),
        ("Show my shortlist.", "get_shortlist", {}),
    ],
    "error": [
        ("Find the brass PG16 gland.", "search_products", {"query": "CBL-GLD-PG16-BR"}),
        ("Add minus two.", "add_to_shortlist", {"quantity": -2}),
        ("Add one instead.", "add_to_shortlist", {"quantity": 1}),
        ("Show my shortlist.", "get_shortlist", {}),
    ],
}


async def main():
    for name, steps in SCENARIOS.items():
        graph = build_agent(ScriptedModel())
        config = {"configurable": {"thread_id": name}}
        lines = [f"# {name.title()}", "",
                 "Offline integration replay using a scripted model double. The labels are scenario "
                 "inputs for readers. The model double receives the corresponding tool calls. "
                 "Graph, state, and tool results are from execution.", ""]
        for label, tool_name, args in steps:
            result = await turn(graph, config, json.dumps([tool_name, args]))
            lines.extend([f"**User scenario:** {label}", f"**Tool:** `{tool_name}`", "", "```text",
                          result, "```", ""])
        Path("demos", f"{name}.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
