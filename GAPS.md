# Gaps: what is missing and who adds it

Companion to [PLAN.md](PLAN.md). Tick an item when it is done.
Never write key values in this file; the repository is public.

## 1. For you to add

### Course material (goes in the course repo, not here)

- [ ] **Lesson 10**: agent graph, tool scoping, history distillation, homework. Needed for Phase 3; Phases 3-5 build on it.
- [ ] **Lesson 11**: Langfuse setup, tracing, scoring, judges, homework. Needed for Phase 3 (first traces) and Phase 6.
- [ ] *Optional:* Lesson 12 (improvement loop), Lesson 14 (packaging), Lesson 15 (the Renewal requirements document). Needed only if you choose those parts.

Phases 0-2 can be done without any of these. If Lesson 10 is still missing after Phase 2, we start from the Lesson 9 graph.

### Credentials (go in a local `.env`, never in git)

- [ ] **Before Phase 0 can be tested:** copy these five from the course `.env`:
  `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, `BEDROCK_MODEL_ID`, `BEDROCK_EMBEDDING_MODEL_ID`.
  Create `.gitignore` with a `.env` line first; this repo does not have one yet.
- [ ] **Before Phase 3:** create a Langfuse project (EU or US region) and save
  `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_BASE_URL`.
- [ ] **Before Phase 7:** the instructor's email for the Langfuse Admin invitation, and the private channel for sending the review keys.

### Questions for the instructor

- [ ] When will Lessons 10 and 11 be uploaded, and what is the submission deadline?
- [ ] The spec says not to commit "restricted source documents", but the supplied `manager_playbook` is already in this public repo. Is that fine, or should the repo be private?
- [ ] Langfuse access: the spec says **Admin**, `EVALUATION-INPUTS.yaml` says **Member**. Which one? (We assume Admin.)

## 2. For us to build (the spec leaves these out on purpose)

| Gap | Why it matters | Phase |
| --- | --- | --- |
| `get_employee` does not return `start_date` | Maya's start date is needed throughout onboarding | 2 |
| No tool searches contracts | The Webex seat limit is documented there | 2 |
| No tool lists access requests or approvals | Webex must find and reuse `AR001` and `AP001` | 5 |
| No tool files an approval request | `W-I-03` tests the approval path | 5 |
| No tool lists a manager's team | `W-I-02` asks about Yael's team | 5 |
| No record of who holds a Webex seat, only counts | `W-I-02` must say so; a tool should report the gap | 5 |
| No table for Maya's handoff to Webex | The request must be saved once and be traceable | 4 |
| No checks for memory across turns, replay or restart | The spec asks us to write them under `evals/` | 4-6 |

## 3. Data that conflicts on purpose (do not "fix" the source files)

| Conflict | How we treat it |
| --- | --- |
| Finance threshold: USD 5,000 in the policy, USD 7,500 in the memo | The newer memo wins |
| Webex: 42 active seats, 40 allowed | Report as blocked |
| Noam Sharon's manager is Yael in the database, but the notes say it should be E013 | Report the database value and mention the note |
| SupportDesk and Figma owners differ between database and contract | The contract wins, per the cleanup memo |
| Spec paths are `documents/` and `database/`; here they are `data/documents/` and `data/db/` | Handled once, in the config file |
