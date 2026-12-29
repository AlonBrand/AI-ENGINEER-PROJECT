# Gaps: what is missing and who adds it

Companion to [PLAN.md](PLAN.md). Last checked: 2026-12-29.
Never write key values in this file; the repository is public.

**Nothing blocks Phases 0-2 except the five AWS values.** Phase 3 also needs Langfuse keys.

## 1. For you to add

### Course material (goes in the course repo, not here)

- [x] **Lesson 10**: agent graph, tool scoping, history distillation, homework
- [x] **Lesson 11**: Langfuse setup, tracing, scoring, judges, homework
- [x] **Lesson 12**: improvement loop (optional)
- [x] **Lesson 13**: security and guardrails (background only)
- [x] **Lessons 8 and 9**: MCP server, agent frameworks, approval gate. Merged into `main` with Lessons 10-13.
- [ ] *Optional:* Lesson 14 (packaging, +5) and Lesson 15 (the Renewal requirements document, +10). Not in the course repo yet.

### Credentials (go in a local `.env`, never in git)

- [ ] **Before Phase 0 can be tested:** copy these five from the course `.env`:
  `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, `BEDROCK_MODEL_ID`, `BEDROCK_EMBEDDING_MODEL_ID`.
  Wait until `.gitignore` exists; this repo does not have one yet.
- [ ] **Before Phase 3:** follow Lesson 11's `00-langfuse-setup.md`. Create a project just for this work on the EU host, then save
  `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_BASE_URL`.
  Also add the model price (step 6 there), or every cost shows as 0.
- [ ] **Before Phase 6:** add the Bedrock connection inside Langfuse, which the judges need (step 7 there).
- [ ] **Before Phase 7:** the instructor's email for the Langfuse Admin invitation, and the private channel for sending the review keys.

### Questions for the instructor

- [ ] What is the submission deadline?
- [ ] **May a regular employee read another person's employment documents?** The project spec says yes (no restriction); Lesson 10's homework says no. We follow the spec until answered.
- [ ] The spec says not to commit "restricted source documents", but the supplied `manager_playbook` is already in this public repo. Is that fine, or should the repo be private?
- [ ] Langfuse access: the spec says **Admin**, `EVALUATION-INPUTS.yaml` says **Member**. Which one? (We assume Admin.)
- [ ] *Only if you want the optional parts:* when will Lessons 14 and 15 be uploaded?

## 2. For us to build (the spec leaves these out on purpose)

| Gap | Why it matters | Phase |
| --- | --- | --- |
| `get_employee` does not return `start_date` | Maya's start date is needed throughout onboarding | 2 |
| No tool searches contracts | The Webex seat limit is documented there | 2 |
| No tool lists access requests or approvals | Webex must find and reuse `AR001` and `AP001` | 5 |
| No tool files an approval request | `W-I-03` tests the approval path | 5 |
| No tool lists a manager's team | `W-I-02` asks about Yael's team | 5 |
| No record of who holds a Webex seat, only counts | `W-I-02` must say so; a tool should report the gap | 5 |
| No `WebexPort` or table for Maya's handoff | The request must be saved once and be traceable | 4 |
| Lesson 10 opens writes when the model thinks the user confirmed | The spec requires a recorded approval | 3, 5 |
| Lesson 10 keeps paused state in memory only | A pending approval must survive a restart | 3 |
| Lesson 11 does not show how a resumed run stays in one trace | The spec wants one trace per turn, including the resume | 5 |
| No checks for memory across turns, replay or restart | The spec asks us to write them under `evals/` | 4-6 |

## 3. Data that conflicts on purpose (do not "fix" the source files)

| Conflict | How we treat it |
| --- | --- |
| Finance threshold: USD 5,000 in the policy, USD 7,500 in the memo | The newer memo wins |
| Webex: 42 active seats, 40 allowed | Report as blocked |
| Noam Sharon's manager is Yael in the database, but the notes say it should be E013 | Report the database value and mention the note |
| SupportDesk and Figma owners differ between database and contract | The contract wins, per the cleanup memo |
| Spec paths are `documents/` and `database/`; here they are `data/documents/` and `data/db/` | Handled once, in the config file |
