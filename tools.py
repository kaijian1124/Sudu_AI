"""The four model-facing catalog tools."""
import asyncio
import json
from decimal import Decimal
from typing import Annotated

from langchain_core.messages import ToolMessage
from langchain_core.tools import InjectedToolCallId, tool
from langgraph.prebuilt import InjectedState
from langgraph.types import Command

from catalog import ProductNotFound

LIMIT = 2000


def render(payload):
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def update(call_id, name, payload, **changes):
    return Command(update={**changes, "messages": [
        ToolMessage(content=render(payload), tool_call_id=call_id, name=name)
    ]})


def summary(row, description_limit):
    return {**{key: row[key] for key in ("id", "name", "code", "price", "currency", "uom", "stock")},
            "description": row["description"][:description_limit]}


def make_tools(catalog, search):
    @tool(return_direct=True)
    async def search_products(query: str, call_id: Annotated[str, InjectedToolCallId],
                              category: str | None = None) -> Command:
        """Find ranked products by free-text name, specification or SKU."""
        result = await asyncio.to_thread(search.find, query[:1000], category)
        candidates = [hit.row["id"] for hit in result.hits]
        selected = candidates[0] if result.status == "selected" else None
        question = {
            "selected": "Found a matching product.",
            "needs_clarification": "Which option did you mean? Reply with its number or distinguishing detail.",
            "no_results": "No matching items. Try the SKU, product name, or a different specification.",
        }[result.status]
        payload = {"status": result.status, "message": question, "options": [
            {"option": index, **summary(hit.row, 100), "score": round(hit.score, 4)}
            for index, hit in enumerate(result.hits, 1)
        ]}
        return update(call_id, "search_products", payload,
                      candidate_ids=candidates, selected_product=selected)

    @tool
    def get_product_details(product_id: str, state: Annotated[dict, InjectedState],
                            call_id: Annotated[str, InjectedToolCallId]) -> dict | Command:
        """Get a product's price, stock and description by catalog ID. Select only a current candidate."""
        try:
            row = catalog.get_product(product_id)
        except ProductNotFound:
            return {"status": "error", "message": "Product ID not found."}
        if product_id not in state.get("candidate_ids", []):
            return {"status": "error", "message": "Search for the product before selecting it."}
        payload = {"status": "selected", "product": summary(row, 1000)}
        return update(call_id, "get_product_details", payload,
                      candidate_ids=[product_id], selected_product=product_id)

    @tool
    def add_to_shortlist(quantity: int, state: Annotated[dict, InjectedState],
                         call_id: Annotated[str, InjectedToolCallId],
                         product_id: str | None = None) -> dict | Command:
        """Add a positive whole quantity of the currently selected product to the shortlist."""
        if type(quantity) is not int or not 1 <= quantity <= 1_000_000:
            return {"status": "error", "message": "Enter a positive whole quantity up to 1,000,000."}
        selected = state.get("selected_product")
        if not selected or (product_id is not None and product_id != selected):
            return {"status": "error", "message": "Select this product from the current search first."}
        try:
            row = catalog.get_product(selected)
        except ProductNotFound:
            return {"status": "error", "message": "Selected product no longer exists."}
        item = {key: row[key] for key in ("id", "name", "price", "uom", "currency")}
        item["quantity"] = quantity
        return update(call_id, "add_to_shortlist", {"status": "added", **item},
                      shortlist={"items": [item]})

    @tool
    def get_shortlist(state: Annotated[dict, InjectedState], offset: int = 0) -> dict:
        """Read the current shortlist and total; use next_offset for additional items."""
        items = state.get("shortlist", {}).get("items", [])
        totals = {}
        unknown = 0
        for item in items:
            if item["price"] is None:
                unknown += 1
                continue
            currency = item["currency"]
            totals[currency] = totals.get(currency, Decimal(0)) + (
                Decimal(str(item["price"])) * item["quantity"])
        offset = max(0, min(offset, len(items)))
        payload = {"status": "ok", "items": [], "total_items": len(items),
                   "known_totals": {code: f"{total:.2f}" for code, total in totals.items()},
                   "unpriced_items": unknown, "next_offset": offset if offset < len(items) else None}
        for index in range(offset, len(items)):
            previous = payload["next_offset"]
            payload["items"].append(items[index])
            payload["next_offset"] = index + 1 if index + 1 < len(items) else None
            if len(json.dumps(payload)) > LIMIT:
                payload["items"].pop()
                payload["next_offset"] = previous
                break
        return payload

    return [search_products, get_product_details, add_to_shortlist, get_shortlist]
