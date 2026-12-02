# Comparison Rubric (fill one column per tool)

| Criterion | Copilot | Cursor | OpenCode | Claude Code |
|---|---|---|---|---|
| Did it read AGENTS.md? (Y/N + how) | Y — read the root instructions before editing | | | |
| Modes used (inline / chat / agent / plan) | Chat + direct edits; no agent or plan mode | | | |
| MCP / integrations used | None; local workspace and shell tools only | | | |
| Output quality vs the others (1-5 + note) | N/A — no other tool runs to compare; implementation passed verification | | | |
| Friction / surprises | No setup friction; retry delays and jitter were stubbed in tests to keep them deterministic | | | |
| "Would I reach for this tool when ___" | I need a scoped code change with repository instructions, tests, lint, and type-checking | | | |
| Time to first working output | Not measured | | | |
| Context window / repo-awareness | Read AGENTS.md, README, client, tests, dependencies, and lint config; final code diff stayed in scope | | | |
| Explainability of changes (why, not just what) | Retry and failure logs include attempt count, delay, and error; tests cover behavior | | | |
| Handling of ambiguity (question vs. guess) | Requirements were specific; no clarification was needed | | | |
| Learning curve / setup friction | Low for this task; no extra setup or dependencies | | | |

## Reflection: How I'd onboard to a 5th tool

(For a 5th tool, first confirm it reads and follows AGENTS.md, then check whether it supports direct workspace edits and running the repository's tests, lint, and type-check commands. Use MCP integrations when they meaningfully help; none were needed for this local change. Keep the diff within the requested files and ask for clarification when requirements leave material choices open.)

## Completion checklist
- [ ] Rubric filled for Copilot / Cursor / OpenCode / Claude Code
- [x] Reflection written
- [x] Task passes Definition of Done (retry_with_backoff applied to fetch_json, 4 tests pass, retries logged, AGENTS.md conventions followed)
