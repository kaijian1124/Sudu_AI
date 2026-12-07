# Product Catalog Research Agent

**Scoring.** A combines 0.45 × local TF-IDF cosine, 0.35 × keyword score, 0.15 × exact normalized SKU, and 0.05 for agreement between retrieval paths. B changes only the SKU bonus to 0.25. C starts with A, adds 0.50 × sparse concept cosine and adjusts up to ±0.10 for explicit dimensions. Concepts group general aliases and product uses without referencing catalog IDs. Feature-only matches cannot earn the concept bonus. C retains the unique exact-SKU route. Other automatic selections require strong lexical evidence, a score of at least 0.75 and a 0.15 lead. Duplicate names and colliding SKUs still require clarification. An exact but mistyped SKU can still identify the wrong item.

**Backend verification.** The probe uses public methods. Searching cable with category Plumbing returns three Cables & Wiring rows (P-0017–P-0019). For hex bolt at offset 100 and limit 2, strict returns an empty list and legacy returns P-0007 again. Missing IDs raise ProductNotFound, and sync/async cable results agree. The starter async wrapper still computes synchronously after yielding. The hybrid ranker uses copies from all_products, filters before ranking and avoids backend paging. P-0061 has a long description, so tool summaries retain key facts while shortening free text.

**Evaluation.** On the 20 supplied queries, the keyword starter scored 10/20, A and B scored 13/20, and C scored 20/20. A and B changed scores for three exact-SKU queries but produced identical top IDs and failures: `elcb`, `hard hat with vents`, `rust loosener can`, `disposable hand protection`, `fluorescent worker jacket`, `spike arrestor for switchboard`, and `dynabolt`. C recovered all seven with no regressions and made five automatic selections, all correct on this set. Nine additional checks written during development scored 6/9 for A and 9/9 for C, including a no-hit control. The supplied set informed the design and the additional checks cover some of the same concepts. Run `python -m eval.run_search` for all records.

**Invented IDs.** Search replaces the conversation's candidates and clears stale selections. Details can select only a returned candidate. Adding requires the selected ID from injected state and rechecks the catalog. Graph tests reject an unknown ID and an existing ID outside the current selection. The model still interprets a user's natural-language choice, so it can pick the wrong valid candidate if the wording is unclear.

**Next improvement.** Build an independent set of ambiguous and synonymous queries and measure wrong auto-selections while comparing pretrained local embeddings against the concept-enhanced ranker.

| Requirement | Implementation and why | Status |
|---|---|---|
| Starter data and service | Preserved and probed | Implemented and verified offline |
| Agent, pinned versions, prompt | Single create_agent with LangChain 1.0.4 and LangGraph 1.0.3. Tool selection and reply rules in the prompt. | Implemented and verified offline |
| search_products | Hybrid ranking, auto-selection, up to five choices, or alternative suggestions. CLI displays the tool's own question. | Implemented and verified offline |
| get_product_details | Candidate validation, price, stock and shortened description. Updates selection. | Implemented and verified offline |
| add_to_shortlist / get_shortlist | Validate selected ID and quantity, merge increments, read state and calculate decimal totals. Unknown prices counted separately. | Implemented and verified offline |
| State and contracts | InjectedState reads, dict or Command returns. Reducer appends, sums or replaces. In-memory checkpoint isolates threads. | Implemented and verified offline |
| 2,000 characters | Short candidate and detail descriptions, paginated shortlist. Keep IDs, specs, availability and price. | Implemented and verified offline |
| Middleware and async | Async wrapper logs latency and token usage. Search awaits a worker thread; event-loop progress tested. | Implemented and verified offline |
| Errors and ID provenance | Missing ID, mismatched selection and invalid quantity checked in graph tests. | Implemented and verified offline |
| Evaluations | 20 supplied queries, four configurations plus nine supplemental checks, per-query results and changed/missed query lists. | Implemented and verified offline |
| Delivery | README, requirements, English write-up and three live GPT-6 Luna transcripts and offline replays. 14 automated tests passed with 90% statement coverage. Zero bonus items chosen. | Offline and live verified |
