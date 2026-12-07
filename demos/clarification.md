# Clarification

Offline integration replay using a scripted model double. The labels are scenario inputs for readers. The model double receives the corresponding tool calls. Graph, state, and tool results are from execution.

**User scenario:** Find a PG16 cable gland.
**Tool:** `search_products`

```text
Which option did you mean? Reply with its number or distinguishing detail.
1. Cable Gland PG16 (CBL-GLD-PG16-BR) | MYR 1.55/PCS | Brass cable gland, PG16 thread, nickel plated, IP68.
2. Cable Gland PG16 (CBL-GLD-PG16) | MYR 1.30/PCS | Nylon cable gland, PG16 thread, IP68 when correctly torqued.
3. PVC Cable 2.5mm (CBL-PVC-25) | MYR 1.75/MTR | Single core PVC insulated copper cable, 2.5 sq mm, 450/750V.
4. Armoured Cable 4.0mm (CBL-ARM-40) | MYR 6.80/MTR | Steel wire armoured XLPE cable, 4.0 sq mm, direct burial rated.
5. Flexible Cable 0.75mm (CBL-FLX-075) | MYR 0.90/MTR | Multi-strand flexible PVC cable for appliance and panel wiring.
```

**User scenario:** The brass one.
**Tool:** `get_product_details`

```text
{"status":"selected","product":{"id":"P-0018","name":"Cable Gland PG16","code":"CBL-GLD-PG16-BR","price":1.55,"currency":"MYR","uom":"PCS","stock":350,"description":"Brass cable gland, PG16 thread, nickel plated, IP68."}}
```
