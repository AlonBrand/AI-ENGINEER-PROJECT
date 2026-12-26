# NovaOps final project: roadmap and Maya design

## Context

You want to build the final project step by step, follow every instruction, keep the code readable, and use the project to understand the course. Maya (the HR assistant) comes first, and design comes before code.

**Your decisions**
- I build, you review, one small step at a time.
- pgvector is the vector store.
- Scope is the required work: Maya, Webex and Langfuse tracing.
- Vendor, Renewal and packaging can be added later without rework. They are standalone and reuse only the database and the model call.

**What I found**
- The project repo holds data and instructions only. `src/` and `evals/` are empty, and there is no `.gitignore`.
- Lessons 10 and 11 are not available yet. Phases 0-2 do not need them.
- The homework folders for Lessons 7, 8 and 9 contain only the README. The project needs several of those exercises, so they are folded into the phases below.

## Two repos, two roles

| Repo | Role |
| --- | --- |
| `AI Engineer` (course, private) | Reference. New lessons go here, on their own `feat/lesson-N` branch. We read and run labs here. |
| `AI-ENGINEER-PROJECT` (project, public) | The deliverable. All project code, tests, evals and docs. It never imports from the course repo; we port code and note its origin in `docs/lesson-map.md`. |

## How each step works

1. **Brief:** the concept, the lesson it comes from, and the spec section it satisfies.
2. **Build:** one small piece plus its tests.
3. **Verify:** we run it and read the real output together.
4. **Check:** I ask you 2-3 questions. We move on when you can explain the piece yourself.
5. **Record:** a short entry in `docs/decisions.md` (what, why, evidence). You decide when to commit; one branch and PR per phase.

## Roadmap

| Phase | What we build | Lessons used | Done when |
| --- | --- | --- | --- |
| **0. Setup and design** | Project skeleton, `.gitignore`, `CLAUDE.md`, design docs, config, model function | 2, 5 | One Nova call and one Titan call work from the new repo |
| **1. Data and retrieval** | SQLite database, document ingest into pgvector, permission-filtered search | 6, 7 (hw 1-2) | A policy question returns a cited answer from the right document, and a non-manager gets zero playbook chunks |
| **2. Tool server** | MCP server with Maya's read tools | 8 (hw 1, 3) | Every tool works through MCP, with tests |
| **3. Agent loop** | classify → scope → evidence → answer, a closed write gate, first Langfuse traces | 9, **10**, **11** | Two different questions show two different tool sets |
| **4. Maya** | Citations, checklist, constraint memory, typed handoff | **10** | Golden sessions S1, S9 and S2 pass, and no write tool fires |
| **5. Webex** | Diagnosis, approval request, durable pause and resume, idempotent writes | 8 (hw 2), 9 (hw 3), **10** | A replay adds no row, and a killed process resumes |
| **6. Observability** | Full trace metadata, scores, judges, our own eval checks | **11** | Someone else can follow a trace without the code |
| **7. Submission** | The 27 evaluation traces, `SUBMISSION.md`, instructor access | - | Every trace id opens, and a fresh clone works |
| *Later, optional* | Vendor (+5), Renewal (+10), packaging (+5) | 3, 15, 14 | Decided after Phase 6 |

**If Lessons 10 and 11 are late:** when Phase 2 ends, we start Phase 3 from Lesson 9's `03-human-in-the-loop/graph.py`, then compare with Lesson 10 once it arrives.

## Maya design

### Flow of one turn

```
caller id + message + thread id
  → classify   Nova, structured output: intent, new constraints, closed topics
  → scope      plain code: intent → visible tools (one table)
  → evidence   model ↔ MCP read tools, at most one refined search round
  → answer     cited text + typed result + one status
       explicit "file it" → typed handoff saved as pending (Maya never writes business records)
```

- **Memory:** a checkpointer stores each thread. State keeps constraints and closed topics as separate fields, and old tool output is dropped from the prompt. This lets turn 1's freeze reach turn 9 while Rachel's ticket (turn 4) disappears.
- **Handoff (turn 10):** it is saved with a key built from conversation, employee and system, so a replay creates nothing new. Webex later handles it on its own thread, so Maya can continue to turn 11.
- **Status:** always one of `completed`, `blocked`, `pending`, `needs_human`, `failed`.

### Stack

| Part | Choice | Why |
| --- | --- | --- |
| Language | Python 3.12, managed by `uv` | Clean environment, separate from the course's 3.14 one |
| Model / embeddings | Nova 2 Lite / Titan V2 on Bedrock | Bedrock is required; each sits behind one function |
| Agent | LangGraph | Course path, with pause and resume built in |
| Tools | MCP server, `mcp<2` | Server boundary is required; the pin is the Lesson 9 adapter limit |
| Tracing | Langfuse Cloud | Required; it is the submission channel |

### Data stores

| Store | Holds |
| --- | --- |
| SQLite `novaops.db` | The 13 supplied tables, built from `data/db/*.sql`, plus our `handoffs` table. A reset command reseeds it before each eval case. |
| Postgres + pgvector | Document chunks: text, vector, source path, collection, audience, effective date |
| SQLite `checkpoints.db` | Conversation state that survives a restart |

- **pgvector:** reuse the running `novaops-pgvector` container, with our own table.
- **Chunking:** start from your Lesson 6 winner (500 words, 100 overlap). Shorter documents stay whole. We re-check it on this wider corpus with the golden `retrieval_expectations`.
- **Reranking:** port Lesson 7's reranker only if it improves those numbers.

### Permission rule (one function, inside the SQL query)

- A caller is a manager when some employee's `manager_id` is their id.
- Playbook chunks are returned only to managers, and only when labelled `audience: manager`.
- An unknown caller, or an unlabelled playbook chunk, gets nothing. Unlabelled documents in other collections stay readable, as the spec says.
- Caller id travels from the app to the server as request metadata. It is never a tool argument the model can fill in.

### Tools

| Tool | Status |
| --- | --- |
| `get_employee`, `check_software_subscription`, `list_policies`, `get_policy`, `search_knowledge_base` | Port from Lesson 9 `code/server/`. `get_employee` must also return `start_date`. |
| `list_employee_tickets`, `check_asset_inventory`, `list_onboarding_tasks`, `search_hr_documents` | Build in Phase 2 |
| `search_contracts` | New: no listed tool covers the contracts |
| `list_access_requests`, `get_approvals`, `list_direct_reports`, `get_seat_assignments` (reports that seat holders are not recorded) | New, Phase 5. These are gaps in the supplied inventory. |
| `create_ticket`, `create_access_request`, `create_approval_request` | Writes, Phase 5 only |

### Credentials

| Variable | State |
| --- | --- |
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, `BEDROCK_MODEL_ID`, `BEDROCK_EMBEDDING_MODEL_ID` | Already in the course `.env`. You copy only these five. |
| `PG_DSN`, `MCP_SERVER_URL` | Local defaults |
| `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_BASE_URL` | You create a Langfuse project before Phase 3 |
| `NOVAOPS_TODAY=2026-07-01` | Not a secret; pins the clock as the spec requires |

`.env` is ignored by git; `.env.example` holds names only.

### Project layout

```
CLAUDE.md  README.md  SUBMISSION.md  pyproject.toml  docker-compose.yml  .env.example
docs/            architecture.md  decisions.md  lesson-map.md
src/novaops/
  config.py  llm.py          settings; the only model and embedding calls
  db/                        build, reset and queries
  retrieval/                 ingest.py  permissions.py  search.py
  server/                    MCP tools (thin wrappers)
  agent/                     state.py  classify.py  scope.py  write_gate.py  graph.py
  contracts.py               OnboardingChecklist, AccessHandoff, AccessDecision
tests/   evals/
```

## Spec traps to handle

- **Does a seat need Finance (S2 turn 9)?** The limit is USD 7,500 on the *added* yearly cost, so one seat (about USD 460) does not reach it. Finance is still needed: approval `AP002` is open, and the Webex memo blocks new seats until seats are reclaimed or Finance approves. The answer must say both.
- **"Go ahead" is not approval (S8 turn 4).** The golden data expects `create_access_request` to fire, while the spec allows it only after a recorded approval. We pause, record the approval, resume, and return the existing `AR001` instead of a duplicate.
- **Paths differ.** The spec says `documents/` and `database/`; the repo has `data/documents/` and `data/db/`. We handle this once, in `config.py`.
- **Ask the instructor:**
  - The spec forbids committing "restricted source documents", but the supplied manager playbook is already in your public repo. Is that fine, or should the repo be private?
  - The evaluation file asks for Langfuse *Member* access and the spec asks for *Admin*. We follow the spec unless told otherwise.
- **Course READMEs contain a GitHub access token.** We never copy those files into the public repo.

## First step after approval: Phase 0 only

1. Add `.gitignore` first, then `pyproject.toml`, `.env.example` and the folder skeleton.
2. Write `CLAUDE.md` (conventions) and `docs/architecture.md` (the Maya design above, with diagrams).
3. Start `docs/lesson-map.md` and `docs/decisions.md`.
4. Write `config.py` and `llm.py`, with a smoke test.
5. Stop for your review and the check questions before Phase 1.

## Verification

- **Phase 0:** `uv run pytest` passes, a live smoke script gets one Nova reply and one 1,024-number Titan vector, and `git status` never lists `.env`.
- **Phase 1:** retrieval hit rate on `retrieval_expectations`. Permission tests: Maya (E001) gets no playbook chunks, Yael (E018) does, an unknown caller gets none.
- **Phase 2:** each tool is called through a real MCP client and checked against seed rows.
- **Phases 3-4:** replay S1, then S9, then S2 with a scorer for the binding golden fields. Add our own checks for constraint carry, closed topics, citations that match retrieved sources, and unchanged business tables.
- **Phase 5:** replay test (row counts unchanged) and kill-and-resume test.
- **Phases 6-7:** run the evaluation set once, reseeding between cases, and open every trace id from `SUBMISSION.md`.
