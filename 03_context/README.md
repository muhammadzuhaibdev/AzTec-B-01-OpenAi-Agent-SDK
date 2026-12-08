# Agent SDK Context Management — Classroom Folder

Eight standalone beginner-friendly examples, written in the same file-per-example style as the class `02_tools` folder.

## File order

### Local Context — files 01 to 04
1. `01_local_context.py` — Student profile (beginner concept).
2. `02_local_context.py` — E-commerce cart state shared by tools.
3. `03_local_context.py` — Support ticket + allowed categories.
4. `04_local_context.py` — Technical example: MongoDB client/database/collection supplied through context and used by a function tool.

### LLM Context — files 05 to 08
5. `05_llm_context.py` — Put learner profile directly in the model-visible input.
6. `06_llm_context.py` — Dynamic agent instructions generated using run context; returned instructions are model-visible.
7. `07_llm_context.py` — Model requests context through a product lookup tool; tool output enters the model's conversation.
8. `08_llm_context.py` — Conversation history via `SQLiteSession`.

## Setup

Use Poetry:

```bash
poetry install
```

Copy `.env.example` to `.env` and add `GEMINI_API_KEY`.

MongoDB is only required for example 04. Add `MONGODB_URI`, database and collection values to `.env`; ensure the collection contains student documents with `name` and `course` fields.

Run from this folder:

```bash
poetry run python 01_local_context.py
```

Run any other file by changing its filename. Each script is standalone.

## The key distinction

- Local context: Python-side application data/dependencies. Pass it using `context=...`; tools access it as `ctx.context`. It is **not automatically sent to the model**.
- LLM context: information the model can see through instructions, input, tool results, or conversation history.
- `RunContextWrapper` is injected by the SDK into a context-aware function tool; the user does not manually supply it as a tool argument.
