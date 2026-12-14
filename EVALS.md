# Evaluations

The assignment requires at least 20 cases per task, model comparisons, and quality, cost, speed, reliability and safety measurements. The project now includes 20 knowledge cases, 50 authored emails, 20 scope cases, and an evaluation runner. Results remain pending until a valid API key is configured and the runs are completed; no scores are claimed yet.

## Run

Start the services with `python .\start.py`, then in a second PowerShell terminal run:

```powershell
python .\eval_runner.py --task all --limit 20
```

The script checks 20 cases per task, appends each record to `data/eval-results.jsonl`, and prints pass counts, median and p95 latency, and total estimated cost when pricing is configured. Inbox evaluation uses a category-balanced subset of the 50 emails. The runner checks expected answer state and phrases/citations, email classification plus review state, and scope requirement coverage plus approval status. These automated checks are screening criteria; a human should review failures and answer/citation correctness.

For model comparisons, put one model ID in `EVAL_MODEL` in `.env`, restart all services, run the same cases, then repeat with the second model ID. The recorded model name allows result grouping. Configure `MODEL_PRICING_JSON` with current per-million input and output rates for each exact model ID to calculate estimated API cost. Keep the model IDs, prices, prompt version, case dataset and date with the results.

## Evaluation coverage

- **Knowledge Brain:** supported how-to questions, multi-source/keyword variants, missing evidence, citations and abstention.
- **Inbox Agent:** category-balanced real-looking emails, Claude classification, evidence-aware drafts and pending human review. Human edit rate and safety still require reviewer input.
- **Meeting to Scope:** evidence quotes, requirement extraction, uncertainty, feasibility checks, estimate output and pending approval.

## Current status and limitations

| Task | Cases | Run status | Quality, cost and speed |
| --- | ---: | --- | --- |
| Knowledge Brain | 20 | Pending API key and run | Not measured |
| Inbox Agent | 50 authored; 20 per run | Pending API key and run | Not measured |
| Meeting to Scope | 20 | Pending API key and run | Not measured |

Lexical retrieval means retrieval quality must be manually checked. Estimated cost is only populated when `MODEL_PRICING_JSON` is set. The harness does not replace human review for answer support, unsafe commitments, or estimate plausibility. Preserve failures; do not tune against the held-out cases and report them as independent evaluation.
