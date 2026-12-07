# Error

Offline integration replay using a scripted model double. The labels are scenario inputs for readers. The model double receives the corresponding tool calls. Graph, state, and tool results are from execution.

**User scenario:** Find the brass PG16 gland.
**Tool:** `search_products`

```text
Found a matching product.
1. Cable Gland PG16 (CBL-GLD-PG16-BR) | MYR 1.55/PCS | Brass cable gland, PG16 thread, nickel plated, IP68.
```

**User scenario:** Add minus two.
**Tool:** `add_to_shortlist`

```text
{"status": "error", "message": "Enter a positive whole quantity up to 1,000,000."}
```

**User scenario:** Add one instead.
**Tool:** `add_to_shortlist`

```text
{"status":"added","id":"P-0018","name":"Cable Gland PG16","price":1.55,"uom":"PCS","currency":"MYR","quantity":1}
```

**User scenario:** Show my shortlist.
**Tool:** `get_shortlist`

```text
{"status": "ok", "items": [{"id": "P-0018", "name": "Cable Gland PG16", "price": 1.55, "uom": "PCS", "currency": "MYR", "quantity": 1}], "total_items": 1, "known_totals": {"MYR": "1.55"}, "unpriced_items": 0, "next_offset": null}
```
