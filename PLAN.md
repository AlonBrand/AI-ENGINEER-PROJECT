# NovaOps final project: roadmap and Maya design

*Updated 2026-12-29, after Lessons 10-13 arrived. Open items are in [GAPS.md](GAPS.md).*

## Context

You want to build the final project step by step, follow every instruction, keep the code readable, and use the project to understand the course. Maya (the HR assistant) comes first, and design comes before code.

**Your decisions**
- I build, you review, one small step at a time.
- pgvector is the vector store.
- Scope is the required work: Maya, Webex and Langfuse tracing.
- Vendor, Renewal and packaging can be added later without rework. They are standalone and reuse only the database and the model call.

**What I found**
- The project repo holds data and instructions only. `src/` and `evals/` are empty, and there is no `.gitignore`.
- Lessons 10, 11, 12 and 13 are now available. Lessons 14 and 15 are not; only optional parts need them.
- Lesson 10's homework **is** the Maya workflow, and Lesson 11's homework is the scoring layer for Webex. Phases 3-6 now follow them.
- The homework folders for Lessons 7-11 contain only the README. The project needs several of those exercises, so they are folded into the phases below.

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
| **1. Data and retrieval** | SQLite database, document ingest into pgvector, permission-filtered search | 6, 7 (hw 1-2), 10 (hw milestone 2) | A policy question returns a cited answer from the right document, and a non-manager gets zero playbook chunks |
| **2. Tool server** | Lesson 10's server on our data, minus the write tool, plus the missing read tools | 8, 10 | Every read tool works through MCP, with tests |
| **3. Agent loop** | Record the Lesson 10 baseline, port its stage-3 graph, add typed state, durable checkpoints, a closed write gate and first Langfuse traces | 9, 10 (hw milestones 1, 3), 11 | Two different questions show two different tool sets in a trace |
| **4. Maya** | Citations, checklist, constraint memory, handoff through `WebexPort` (a fake for now) | 10 (hw milestones 3-5) | S1, S9 and S2 pass, and turn 10 hands off exactly once |
| **5. Webex** | Diagnosis, approval request, durable pause and resume, idempotent writes, the real `WebexPort` | 8 (hw 2), 9 (hw 3), 10 | A replay adds no row, and a killed process resumes |
| **6. Observability** | Freeze behavior, then score: five Webex cases, checks, two judges, a dashboard | 11 (hw, all milestones) | Someone else can follow a trace without the code, and we can explain one judge/check disagreement |
| **7. Submission** | The 27 evaluation traces, `SUBMISSION.md`, instructor access | - | Every trace id opens, and a fresh clone works |
| *Optional, possible now* | Improvement loop (Lesson 12), Vendor (+5, Lesson 3) | 12, 3 | Decided after Phase 6 |
| *Optional, waiting for material* | Packaging (+5), Renewal (+10) | 14, 15 | Decided after Phase 6 |

Lesson 12's failure catalogue and test fakes also help us write failure tests in Phases 3-5. Lesson 13 (security) is background reading: the evaluation set has no security tier.

## What we take from Lesson 10, and what we change

The starting point is `03-history-distillation/graph.py`: `distil → plan → select → model ↔ tools`.

| Lesson 10 | Our project | Why |
| --- | --- | --- |
| `plan` node and `LOADOUTS` table | Keep | These are the spec's classify and scope steps |
| Structured memory | Keep the fields, strengthen the safety check | The lesson only counts constraints, so a swapped one passes. We test that the turn 1 facts really survive. |
| `rearm`: one retry with all read tools | Keep | It recovers from a wrong plan and never opens a write |
| Loop limit of 12 steps (from Lesson 11's runner) | Keep | Stops runaway turns |
| Writes open on `action_confirmed` | Writes need a recorded approval | The model infers that flag, so a pasted "approved" could flip it. The spec forbids relying on it. |
| `InMemorySaver` | SQLite checkpointer | State must survive a restart |
| FAISS search without permissions | pgvector search with the permission rule | Restricted text must never reach the model |
| Answer is prose only | Typed result, citations and one `status` | Required by the spec |

Two results from the lesson to watch for: distillation saved tokens but lowered completeness (0.85 to 0.75), and noisy input hurt the narrow tool sets most. So S9 and the S6/S8 comparison are early tests, not final ones.

## Maya design

### Flow of one turn

```
caller id + message + thread id
  → distil     only when history is long: update the structured memory
  → classify   Nova, structured output (Lesson 10 "plan"): intent, facts, constraints
  → scope      plain code (Lesson 10 "select"): intent → visible tools, one table
  → evidence   model ↔ MCP read tools, at most one refined search round
  → answer     cited text + typed result + one status
       explicit "file it" → typed handoff saved as pending (Maya never writes business records)
```

- **Memory:** a checkpointer stores each thread. Lesson 10's structured memory keeps facts, constraints and closed topics in separate fields, and old tool output is dropped from the prompt. This lets turn 1's freeze reach turn 9 while Rachel's ticket (turn 4) disappears.
- **Handoff (turn 10):** Maya calls a small `WebexPort` interface: a test fake in Phase 4, the real workflow in Phase 5. The request is saved with a key built from conversation, employee and system, so a replay creates nothing new. Webex later handles it on its own thread, so Maya can continue to turn 11.
- **Status:** always one of `completed`, `blocked`, `pending`, `needs_human`, `failed`.

### Stack

| Part | Choice | Why |
| --- | --- | --- |
| Language | Python 3.12, managed by `uv` | Clean environment, separate from the course's 3.14 one |
| Model / embeddings | Nova 2 Lite / Titan V2 on Bedrock | Bedrock is required; each sits behind one function |
| Agent | LangGraph | Course path, with pause and resume built in |
| Tools | MCP server, `mcp<2` | Server boundary is required; the pin is the Lesson 9 adapter limit |
| Tracing | Langfuse Cloud, EU host, SDK `>=4.10,<5` | Required; it is the submission channel. Same version as Lesson 11. |

### Data stores

| Store | Holds |
| --- | --- |
| SQLite `novaops.db` | The 13 supplied tables, built from `data/db/*.sql`, plus our `handoffs` table. A reset command reseeds it before each eval case. |
| Postgres + pgvector | Document chunks: text, vector, source path, collection, audience, subject employee, effective date |
| SQLite `checkpoints.db` | Conversation state that survives a restart |

- **pgvector:** reuse the running `novaops-pgvector` container, with our own table. Lesson 10's homework uses OpenSearch, but the spec allows any store we can defend.
- **Chunking:** start from your Lesson 6 winner (500 words, 100 overlap). Shorter documents stay whole. We re-check it on this wider corpus with the golden `retrieval_expectations`.
- **Reranking:** port Lesson 7's reranker only if it improves those numbers.

### Permission rule (one function, inside the SQL query)

- A caller is a manager when some employee's `manager_id` is their id.
- Playbook chunks are returned only to managers, and only when labelled `audience: manager`.
- An unknown caller, or an unlabelled playbook chunk, gets nothing. Unlabelled documents in other collections stay readable, as the spec says.
- **Open point:** the spec lets any signed-in employee read the employment documents. Lesson 10's homework says a regular employee must not read Maya's. We follow the spec, but store the subject employee on each chunk so the stricter rule is a small change. The instructor's answer decides.
- Caller id travels from the app to the server as request metadata. It is never a tool argument the model can fill in.

### Tools

| Tool | Status |
| --- | --- |
| `list_policies`, `get_policy`, `get_employee`, `check_software_subscription`, `list_onboarding_tasks`, `check_asset_inventory`, `list_employee_tickets` | Port from Lesson 10 `code/server/`. `get_employee` must also return `start_date`. |
| `search_knowledge_base`, `search_hr_documents` | Keep the names from Lesson 10; replace FAISS with our filtered pgvector search over the wider corpus |
| `search_contracts` | New, Phase 2: no listed tool covers the contracts |
| `list_access_requests`, `get_approvals`, `list_direct_reports`, `get_seat_assignments` (reports that seat holders are not recorded) | New, Phase 5. These are gaps in the supplied inventory. |
| `create_access_request` | Lesson 10 has it, but we leave it out until Phase 5, then add reuse of existing requests |
| `create_ticket`, `create_approval_request` | New writes, Phase 5 only |

### Credentials

| Variable | State |
| --- | --- |
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, `BEDROCK_MODEL_ID`, `BEDROCK_EMBEDDING_MODEL_ID` | Already in the course `.env`. You copy only these five. |
| `PG_DSN`, `MCP_SERVER_URL` | Local defaults |
| `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_BASE_URL` | Missing. You create a separate Langfuse project for this work before Phase 3. |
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
  agent/                     state.py  classify.py  scope.py  memory.py  write_gate.py  graph.py
  ports.py                   WebexPort (fake, then real)
  tracing.py                 Langfuse root span and metadata
  contracts.py               OnboardingChecklist, AccessHandoff, AccessDecision
tests/   evals/
```

## Spec traps to handle

- **Does a seat need Finance (S2 turn 9)?** The limit is USD 7,500 on the *added* yearly cost, so one seat (about USD 460) does not reach it. Finance is still needed: approval `AP002` is open, and the Webex memo blocks new seats until seats are reclaimed or Finance approves. The answer must say both.
- **"Go ahead" is not approval (S8 turn 4).** The golden data expects `create_access_request` to fire, while the spec allows it only after a recorded approval. We pause, record the approval, resume, and return the existing `AR001` instead of a duplicate.
- **Paths differ.** The spec says `documents/` and `database/`; the repo has `data/documents/` and `data/db/`. We handle this once, in `config.py`.
- **Ask the instructor:**
  - The spec forbids committing "restricted source documents", but the supplied manager playbook is already in your public repo. Is that fine, or should the repo be private?
  - May a regular employee read another person's employment documents? (See the permission rule.)
  - The evaluation file asks for Langfuse *Member* access and the spec asks for *Admin*. We follow the spec unless told otherwise.
- **One trace per turn, even across a pause.** Lesson 11 does not cover resuming, so we save the trace id with the pending approval and reuse it on resume.
- **Course READMEs and setup guides stay in the course repo.** We never copy them here.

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
- **Phase 3 baseline:** run Lesson 10's own stage 3 on S2 and record its score and final-turn tokens, so we have something to compare with.
- **Phases 3-4:** replay S1, then S9, then S2, reusing Lesson 11's `checks.py` for the binding golden fields. Add our own checks for constraint carry, closed topics, citations that match retrieved sources, and unchanged business tables.
- **Phase 5:** replay test (row counts unchanged) and kill-and-resume test.
- **Phase 6:** the checks pass offline first, then score one frozen run with checks and judges.
- **Phase 7:** run the evaluation set once, reseeding between cases, and open every trace id from `SUBMISSION.md`.
