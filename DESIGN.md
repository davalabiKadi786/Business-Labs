# Design notes

## Business problem

Small software and service businesses spend time searching product guidance, replying to repeat customer questions, and turning vague meetings into estimates and scopes. This project puts the workflows behind one shared knowledge service.

## Architecture

```mermaid
flowchart LR
  UI[Browser UI :8000] --> KB[Task 1 Knowledge Brain<br/>Python :8001]
  UI --> IN[Task 2 Inbox Agent<br/>TypeScript :8002]
  UI --> MS[Task 3 Meeting to Scope<br/>Python :8003]
  IN -->|HTTP /query| KB
  MS -->|HTTP /query| KB
  KB --> K[(knowledge.json)]
  KB --> E[(escalations.json)]
  IN --> I[(inbox.json)]
  MS --> P[(projects.json)]
```

Tasks 2 and 3 use Task 1's documented HTTP API; they do not read its files or import its retrieval code. All three tasks call the Anthropic Messages API.

## Implementation choices

- **Task 1, Python:** a polite, serial sitemap crawler with per-page failure isolation, content hashes, removal handling, manual first sync and a daily refresh loop. It extracts help text and image references, then uses Claude Vision to describe supported screenshots. Lexical search retrieves evidence; Claude returns a grounded response and source IDs. Unsupported queries are escalated. Five illustrative sample records are marked and excluded from answers.
- **Task 2, TypeScript:** Claude classifies email risk and urgency and writes a draft using evidence returned from Task 1. Human edits, approvals and rejections are persisted. It tracks a 20 consecutive unedited approval streak for low risk categories, but does not send email because no provider was specified.
- **Task 3, Python:** Claude runs a Requirements Analyst stage, an Engineering Estimator stage and a Proposal Writer stage. Long transcripts are chunked and consolidated. Product feasibility goes through Task 1. Revisions compare with the approved baseline; proposals stay pending until explicit human approval.
- **Models:** per-task IDs are configurable in `.env`. The defaults favor Claude Sonnet for grounded knowledge and scope reasoning and Claude Haiku for email triage/drafting. Override `EVAL_MODEL` to compare a model across tasks.
- **Persistence and UI:** JSON files keep local setup small; a browser UI exposes each workflow and review state. Prompt versions are included in generated records for evaluation traceability.

## Limits and next steps

Retrieval is lexical overlap, not vector search or embeddings. The system has no production authentication, transactional database, mail sending, automatic quote delivery, or verified multi-user concurrency. Screenshot analysis only runs when images can be fetched from the configured help-center domain and a key is present. Add a vector store, durable persistence and a production audit trail before deployment. Run the evaluation harness with two configured Claude models and review its failures before reporting scores.
