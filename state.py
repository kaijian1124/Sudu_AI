"""Per-thread state and shortlist merge semantics."""
from typing import Annotated, Any

from langchain.agents import AgentState
from typing_extensions import NotRequired, TypedDict


class ShortlistUpdate(TypedDict):
    items: list[dict[str, Any]]
    replace: NotRequired[bool]


def add_shortlist_items(current: ShortlistUpdate | None, update: ShortlistUpdate) -> ShortlistUpdate:
    items = {} if update.get("replace") else {
        row["id"]: dict(row) for row in (current or {}).get("items", [])
    }
    for row in update.get("items", []):
        product_id = row["id"]
        if product_id in items:
            items[product_id]["quantity"] += row["quantity"]
        else:
            items[product_id] = dict(row)
    return {"items": list(items.values())}


class CatalogState(AgentState):
    candidate_ids: NotRequired[list[str]]
    selected_product: NotRequired[str | None]
    shortlist: NotRequired[Annotated[ShortlistUpdate, add_shortlist_items]]
