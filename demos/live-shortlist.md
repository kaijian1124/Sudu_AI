# Live OpenAI demo · shortlist

Model: `gpt-6-luna`

```text
User: Find CBL-GLD-PG16-BR
Tool search_products: {"status":"selected","message":"Found a matching product.","options":[{"option":1,"id":"P-0018","name":"Cable Gland PG16","code":"CBL-GLD-PG16-BR","price":1.55,"currency":"MYR","uom":"PCS","stock":350,"description":"Brass cable gland, PG16 thread, nickel plated, IP68.","score":0.8348}]}
Agent: Found a matching product.
1. Cable Gland PG16 (CBL-GLD-PG16-BR) | MYR 1.55/PCS | Brass cable gland, PG16 thread, nickel plated, IP68.
User: Add three
Tool get_product_details: {"status":"selected","product":{"id":"P-0018","name":"Cable Gland PG16","code":"CBL-GLD-PG16-BR","price":1.55,"currency":"MYR","uom":"PCS","stock":350,"description":"Brass cable gland, PG16 thread, nickel plated, IP68."}}
Tool add_to_shortlist: {"status":"added","id":"P-0018","name":"Cable Gland PG16","price":1.55,"uom":"PCS","currency":"MYR","quantity":3}
Agent: Added 3 × Cable Gland PG16 (CBL-GLD-PG16-BR) to your shortlist.
User: Add two more
Tool add_to_shortlist: {"status":"added","id":"P-0018","name":"Cable Gland PG16","price":1.55,"uom":"PCS","currency":"MYR","quantity":2}
Agent: Added 2 more Cable Gland PG16 units to your shortlist.
User: Show my shortlist
Tool get_shortlist: {"status": "ok", "items": [{"id": "P-0018", "name": "Cable Gland PG16", "price": 1.55, "uom": "PCS", "currency": "MYR", "quantity": 5}], "total_items": 1, "known_totals": {"MYR": "7.75"}, "unpriced_items": 0, "next_offset": null}
Agent: Your shortlist contains:

- **Cable Gland PG16 (CBL-GLD-PG16-BR)** — 5 PCS at MYR 1.55 each
- **Total: MYR 7.75**
```
