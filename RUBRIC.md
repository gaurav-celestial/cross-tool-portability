# Comparison Rubric (fill one column per tool)

| Criterion | Copilot | Cursor | OpenCode | Claude Code |
|---|---|---|---|---|
| Did it read AGENTS.md? (Y/N + how) | | | | |
| Modes used (inline / chat / agent / plan) | | | | |
| MCP / integrations used |  |  |  | None needed; ran pytest/ruff/mypy via shell |
| Output quality vs the others (1-5 + note) | | | | |
| Friction / surprises |  |  |  | ruff E501 (88-char default) caught a long signature; fixed. Rubric/other files had to be touched only on your request |
| "Would I reach for this tool when ___" |  |  |  | (fill in your own judgment) |
| Time to first working output |  |  |  | (fill in - wall-clock not measured by me) |
| Context window / repo-awareness |  |  |  | Read all repo files (code, tests, README, ruff.toml) before editing; stayed within httpclient.py + test file |
| Explainability of changes (why, not just what) | | | | |
| Handling of ambiguity (question vs. guess) | | | | |
| Learning curve / setup friction |  |  |  | (fill in your own experience) |

## Reflection: How I'd onboard to a 5th tool

(1 paragraph: AGENTS.md support, modes, MCP support, guardrail respect.)

## Completion checklist
- [ ] Rubric filled for Copilot / Cursor / OpenCode / Claude Code
- [ ] Reflection written
- [ ] Task passes Definition of Done (retry_with_backoff applied to fetch_json, 4 new tests pass, existing tests pass, retries logged, AGENTS.md conventions followed)
