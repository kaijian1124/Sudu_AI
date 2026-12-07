"""Reproduce backend probes and the ranking experiments without an API key."""
import asyncio
import json
from pathlib import Path

from catalog import CatalogService, ProductNotFound
from services.search import HybridSearch, SKU_BONUS_A, SKU_BONUS_B


def backend_checks(service):
    try:
        service.get_product("missing")
    except ProductNotFound:
        missing = "ProductNotFound"
    else:
        missing = "unexpected success"
    return {
        "products": len(service.all_products()),
        "categories": len(service.list_categories()),
        "category_probe": [(r["id"], r["category"]) for r in
                           service.search("cable", category="Plumbing", limit=3)],
        "strict_offset_100": [r["id"] for r in service.search("hex bolt", limit=2, offset=100)],
        "legacy_offset_100": [r["id"] for r in CatalogService(page_mode="legacy").search(
            "hex bolt", limit=2, offset=100)],
        "unknown_id": missing,
        "sync_async_equal": service.search("cable") == asyncio.run(service.search_async("cable")),
    }


def report():
    service = CatalogService()
    search = HybridSearch(service)
    queries = json.loads(Path(__file__).with_name("queries.json").read_text(encoding="utf-8"))
    records = []
    for entry in queries:
        q = entry["query"]
        rows = service.search(q, limit=1)
        runs = {"baseline": {"top": rows[0]["id"] if rows else None}}
        for name, bonus in (("A", SKU_BONUS_A), ("B", SKU_BONUS_B), ("C", SKU_BONUS_A)):
            ranked = search.rank(q, sku_bonus=bonus, semantic=name == "C")
            decision = search.find(q, sku_bonus=bonus, semantic=name == "C")
            top = ranked[0] if ranked else None
            runs[name] = {"top": top.row["id"] if top else None, "status": decision.status,
                          "selected": decision.hits[0].row["id"] if decision.status == "selected" else None,
                          "score": round(top.score, 4) if top else None,
                          "concept_score": round(top.concepts, 4) if top else None}
        records.append({**entry, **runs})
    failures = {name: [row["query"] for row in records if row[name]["top"] != row["expected_id"]]
                for name in ("baseline", "A", "B", "C")}
    extra_queries = json.loads(Path(__file__).with_name("extra_queries.json").read_text(encoding="utf-8"))
    extra = []
    for entry in extra_queries:
        row = dict(entry)
        for name, semantic in (("A", False), ("C", True)):
            hits = search.rank(entry["query"], semantic=semantic)
            row[name] = hits[0].row["id"] if hits else None
        extra.append(row)
    return {"extra_queries": extra, "backend": backend_checks(service), "sku_bonus": {"A": SKU_BONUS_A, "B": SKU_BONUS_B, "C": SKU_BONUS_A},
            "total": len(records), "correct": {name: len(records) - len(items)
                                                for name, items in failures.items()},
            "failures": failures, "queries": records}


if __name__ == "__main__":
    print(json.dumps(report(), ensure_ascii=True, indent=2))
