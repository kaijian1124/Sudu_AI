# Product Catalog Research Agent

A terminal assistant for a 63-product catalog. It finds products, presents ambiguous matches,
shows specifications and maintains a per-session shortlist. The original data and service are in
`data/products.json` and `catalog/service.py`.

## Setup and run

Tested with Python 3.14.5. In PowerShell from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create a local, ignored `.env` in the repository root with `OPENAI_API_KEY=your_key`.
Optionally add `OPENAI_MODEL=gpt-6-luna`. Existing environment variables take precedence.
The default model is `gpt-6-luna`, with Chat Completions reasoning effort set to `none`.

```powershell
.\.venv\Scripts\python.exe -m cli
```

Try “Find a PG16 cable gland,” then “The brass one,” “Add three,” “Add two more,” and
“Show my shortlist.” Enter `/exit` to finish. One CLI run uses one in-memory session.
Use `--trace` to see tool results and per-call usage. Repeat `--say` to replay multiple turns
in a single session, for example:

```powershell
.\.venv\Scripts\python.exe -m cli --trace --say "Find a PG16 cable gland" --say "The brass one" --say "Add three" --say "Add two more" --say "Show my shortlist"
```

## Offline verification

```powershell
python -m eval.run_search
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe -m tests.replay_demos
```

The evaluation emits backend probes, per-query outcomes, and failure lists.

| Evaluation set | Keyword baseline | Hybrid A | Hybrid B | Hybrid C (default) |
|---|---:|---:|---:|---:|
| Supplied queries | 10/20 | 13/20 | 13/20 | 20/20 |
| Supplemental checks | — | 6/9 | — | 9/9 |

Fourteen automated tests passed with 90% statement coverage across the Agent, CLI,
tools, state and search services. The live transcripts use `gpt-6-luna`. The supplied
queries informed the search design, and the supplemental checks were written during development.
The tests use the real agent graph with a deterministic model double and need no API key.
See the verified live [clarification](demos/live-clarification.md), [shortlist](demos/live-shortlist.md), and [error recovery](demos/live-error.md) transcripts.
For offline replays, see [clarification](demos/clarification.md), [shortlist](demos/shortlist.md), and
[error recovery](demos/error.md) for generated offline transcripts. The live CLI uses OpenAI
for intent and replies. See [write-up](WRITEUP.md) for scoring and implementation evidence.

## Source layout

- `agent.py` and `cli.py` compose the agent, track model usage and run a session.
- `state.py` defines session state and the shortlist reducer.
- `tools.py` implements the four catalog tools.
- `services/search.py` implements the local ranker over the public catalog interface.
- `eval/run_search.py` runs the four ranking configurations and backend probes.
