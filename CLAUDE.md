# NovaOps

One LangGraph agent with two scopes: **Maya** (HR, read-only) and **Webex** (IT access requests).
Graded by reading this repo and its Langfuse traces; nobody runs the code.

- Required behavior: `Instructions/PROJECT-DESCRIPTION.md`. It wins over every other file.
- Roadmap and design: `PLAN.md`. Known gaps and data conflicts: `GAPS.md`.

## How we work

- Build one small step at a time, with its tests. Explain it, then stop for review.
- Never commit or push. Alon does that after understanding the step.
- Never put secrets in git; this repo is public. New settings go in `.env.example`, name only.
- Never edit `data/` or `Instructions/`. The data contradicts itself on purpose.

## Commands

- `uv sync` installs; `uv add <package>` adds a dependency, only when a step uses it.
- `uv run pytest` runs the offline tests.
- `uv run pytest -m live` calls real cloud services and costs money. Ask first.

## Code

- Python 3.12. Short functions, clear names, type hints.
- Comment the why, not the what.
- Settings and data paths come from `config.py`. No other file reads environment variables.
- Bedrock is called only from `llm.py`.
- "Today" is `NOVAOPS_TODAY`, never the system clock.

## Rules that must never break

1. **Permissions run in the search query.** Restricted text never reaches the model.
2. **The app supplies the caller's identity.** It is never a tool argument or a model guess.
3. **Only a recorded approval opens a write.** "Go ahead" in chat is not approval.
4. **Maya never writes business records.** She hands a typed request to Webex.
5. **Every write is idempotent.** A replay adds no row.
6. **Tools sit behind the MCP server.** The graph never calls them directly.
7. **Every turn ends in one status:** `completed`, `blocked`, `pending`, `needs_human` or `failed`. The answer text must agree with it.
8. **Never claim access was granted.** Report only what the data and code recorded.
9. **Newer or more specific guidance wins** when documents conflict. Cite the source used.
