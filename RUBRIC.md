# Comparison Rubric (fill one column per tool)

| Criterion | Copilot | Cursor | OpenCode | Claude Code |
|---|---|---|---|---|
| Did it read AGENTS.md? (Y/N + how) | | | Y — read root AGENTS.md before editing | |
| Modes used (inline / chat / agent / plan) | | | Inline coding session | |
| MCP / integrations used | | | None | |
| Output quality vs the others (1-5 + note) | | | Pending comparison | |
| Friction / surprises | | | Existing 500 test changed to 400 to avoid unintended retry delay | |
| "Would I reach for this tool when ___" | | | Adding focused resilience changes with test and lint verification | |
| Time to first working output | | | Immediate after inspecting the two target files | |
| Context window / repo-awareness | | | Used repository instructions and stayed within requested files | |
| Explainability of changes (why, not just what) | | | Retry conditions, jitter, logging, and validation are documented in code and handoff | |
| Handling of ambiguity (question vs. guess) | | | Used the explicit transient-status requirements and existing project style | |
| Learning curve / setup friction | | | Low; standard-library implementation with existing requests tests | |

## Reflection: How I'd onboard to a 5th tool

For this task, the tool was onboarded by reading `AGENTS.md` first, inspecting the
small target surface, and using an inline implementation rather than introducing
new dependencies or unrelated changes. It respected the repository guardrails by
adding standard-library retry logic, tests, logging, and running the requested
pytest, Ruff, and mypy checks. No MCP integrations were needed.

## Completion checklist
- [ ] Rubric filled for Copilot / Cursor / OpenCode / Claude Code
- [ ] Reflection written
- [x] OpenCode entry and reflection updated for this task
- [x] Task passes Definition of Done (retry_with_backoff applied to fetch_json, 4 new tests pass, existing tests pass, retries logged, AGENTS.md conventions followed)
