# AI coding assistant log

This prototype was developed with Codex, using the assignment PDF as the product source of truth. The following are user prompts from this chat (minor punctuation normalization only):

1. “I have added a spec sheet for a project that i want to build take this file as the singgle source of truth and built the project . create a read me file for me with all the steps that is required the run the project locally” — established the scope and README requirement.
2. “r u used same api as i mentioned” — prompted clarification that Tasks 2 and 3 use Task 1's HTTP API.
3. “in assignment they mention about to use clude api” — caught that the first version had API wiring but only heuristic/mock generation.
4. “please do and complete my project” — directed adding real Anthropic Messages API calls throughout the tasks.
5. “run my project in vs code” — requested a local run and VS Code workspace setup.

## Rejected AI work

The first version used a static sample answer and heuristic email/scope generation. The user pointed out that the assignment requires Claude. That implementation was rejected as incomplete and replaced with configurable Claude API calls, structured JSON outputs, and clearer credential/error handling. Sample knowledge was also relabeled and excluded from answers so it cannot be mistaken for verified help-center content.

This log records Codex interactions honestly. It does not claim the prompts were entered into Claude Code or Cursor, or that evaluation results have already been run.
