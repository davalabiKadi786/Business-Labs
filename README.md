# AI Tech Consultant

Three connected local services: the Python Knowledge Brain (Task 1), TypeScript Inbox Agent (Task 2), and Python Meeting-to-Scope (Task 3). Tasks 2 and 3 call Task 1 through its HTTP API. The demo starts all services and a small browser UI with one command.

## Prerequisites

- Python 3.10+
- Node.js 22.6+ (built-in TypeScript type stripping)
- No package installs or separate database server required
- Anthropic Console API key required for Claude features

## Run on Windows

Open this project folder in VS Code. In PowerShell, go to the project folder and create the local API-key file once:

```powershell
cd "C:\Users\user\OneDrive\Documents\ChatGPT\Tech Consultant"
code .
Copy-Item .env.example .env
code .env
```

In the Anthropic Console, create an API key and paste it into `.env` in place of `your-anthropic-api-key`. Save the file. Keep `.env` private; Git ignores it. In the VS Code terminal, confirm the prerequisites:

```powershell
python --version
node --version
```

After saving `.env`, press **Ctrl+Shift+B** in VS Code and choose **Run AI Tech Consultant** if prompted. This starts all services in the integrated terminal. Open **http://127.0.0.1:8000**. Use the Knowledge Brain tab to ask a question and see citations/escalation, Inbox Agent to review/edit/approve/reject a draft, or Meeting to Scope to extract requirements, view estimates and approve a draft scope. Press **Ctrl+C** in the VS Code terminal to stop all services. You can also start them with `python .\start.py` from the project folder. No database setup is needed; runtime JSON files are stored under `data/`.

## Optional settings and API

Defaults: UI `:8000`, Knowledge Brain `:8001`, Inbox Agent `:8002`, Meeting-to-Scope `:8003`. Configure model IDs and crawler settings in `.env`; see `.env.example`. Task 1 uses Claude for grounded answers and image descriptions, Task 2 uses Claude for classification and drafts and calls Task 1 for product evidence, and Task 3 uses separate Claude analysis, estimation and proposal stages while calling Task 1 for feasibility. The first sitemap crawl is manual: `POST http://127.0.0.1:8001/ingestion/run`; then the Knowledge Brain checks daily while running.

Main endpoints: Task 1 `POST /query`, `GET /articles`, `GET /escalations`; Task 2 `POST /draft`, `GET /drafts`, `POST /drafts/{id}/approve|edit|reject`; Task 3 `POST /generate`, `GET /projects`, `POST /projects/{id}/approve`. For example:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8001/query -ContentType 'application/json' -Body '{"question":"How do I update my website logo?"}'
```

`data/emails.json` contains 50 practice emails; `data/transcripts/` has three role-play samples, with meeting-a and meeting-b as a follow-up pair. Runtime state uses local JSON files.

With services running, `python .\eval_runner.py --task all --limit 20` runs the included checks. Compare models by setting `EVAL_MODEL` in `.env`, restarting, and rerunning. Per-model prices in `MODEL_PRICING_JSON` enable estimated costs; keep results in `data/eval-results.jsonl`.

## Implementation status

The assignment PDF is the source of truth; pasted prep notes are supplementary. Claude calls are implemented, but credentials, a real sitemap ingestion run, and measured evaluations are required for live results. Retrieval uses lexical matching rather than a vector database, generated proposals always need human approval, and this app does not send email or commercial offers. Sample knowledge entries are explicitly labeled illustrative and are excluded from answers. See [DESIGN.md](DESIGN.md), [EVALS.md](EVALS.md), and [AI_LOG.md](AI_LOG.md).
