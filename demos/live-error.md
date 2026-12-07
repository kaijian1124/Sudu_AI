# Live OpenAI demo · error

Model: `gpt-6-luna`

```text
User: Find CBL-GLD-PG16-BR
Tool search_products: {"status":"selected","message":"Found a matching product.","options":[{"option":1,"id":"P-0018","name":"Cable Gland PG16","code":"CBL-GLD-PG16-BR","price":1.55,"currency":"MYR","uom":"PCS","stock":350,"description":"Brass cable gland, PG16 thread, nickel plated, IP68.","score":0.8348}]}
Agent: Found a matching product.
1. Cable Gland PG16 (CBL-GLD-PG16-BR) | MYR 1.55/PCS | Brass cable gland, PG16 thread, nickel plated, IP68.
User: Add minus two
Tool add_to_shortlist: {"status": "error", "message": "Enter a positive whole quantity up to 1,000,000."}
Agent: I couldn’t add it: quantities must be a positive whole number. The shortlist was not changed.
User: Add one instead
Tool add_to_shortlist: {"status":"added","id":"P-0018","name":"Cable Gland PG16","price":1.55,"uom":"PCS","currency":"MYR","quantity":1}
Agent: Added 1 × Cable Gland PG16 to your shortlist.
User: Show my shortlist
Tool get_shortlist: {"status": "ok", "items": [{"id": "P-0018", "name": "Cable Gland PG16", "price": 1.55, "uom": "PCS", "currency": "MYR", "quantity": 1}], "total_items": 1, "known_totals": {"MYR": "1.55"}, "unpriced_items": 0, "next_offset": null}
Agent: Your shortlist contains:

- 1 × Cable Gland PG16 — MYR 1.55

**Total:** MYR 1.55
```
