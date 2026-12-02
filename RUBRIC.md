# Comparison Rubric (fill one column per tool)

Cursor column is from the `run/cursor` session that added `retry_with_backoff`. Copilot, OpenCode, and Claude Code are still blank.

| Criterion | Copilot | Cursor | OpenCode | Claude Code |
|---|---|---|---|---|
| Did it read AGENTS.md? (Y/N + how) | | Y. Opened repo-root `AGENTS.md` before editing, then followed its file scope, logging rule, and verify-before-done steps. | | |
| Modes used (inline / chat / agent / plan) | | Agent. The change was implemented and verified in the working tree. | | |
| MCP / integrations used | | Inspected the `two-tool` MCP via `list_ops`. That server only exposes SQL helpers (format, split, parse), so the retry work used the editor and the shell. | | |
| Output quality vs the others (1-5 + note) | | Meets this brief: wrapper on `fetch_json`, four new tests, existing tests still passing, retries logged, `pytest` / `ruff` / `mypy` clean, edits limited to the HTTP client and its tests. A 1–5 score against the other tools waits until those columns are filled. | | |
| Friction / surprises | | The first install-and-check command failed because this PowerShell rejects `&&`. A second run with PowerShell separators passed. The only connected MCP server is SQL tooling and did not apply to this task. | | |
| "Would I reach for this tool when ___" | | The change is a small, specified Python edit that has to stay in named files and be shown with pytest, ruff, and mypy before it is called done. | | |
| Time to first working output | | About 3 minutes. Prompt at 1:18, tests green before the 1:21 follow-up. | | |
| Context window / repo-awareness | | Read `AGENTS.md`, `httpclient.py`, `test_httpclient.py`, `requirements.txt`, `ruff.toml`, `README.md`, and this rubric. The repo is small; the whole fetch path fit in one read. Edits stayed in the two Python files. | | |
| Explainability of changes (why, not just what) | | Docstrings say why the cap, the jitter, and the transient-only rule exist. The handoff summary described the retry behavior and the four tests in plain language. | | |
| Handling of ambiguity (question vs. guess) | | The brief named the defaults, the status codes, and the four tests, so no clarifying question was needed. Tests call `retry_with_backoff` directly (sleep patched) so the wrapper is unit-testable on its own. HTTP 500 in the old test stays a fast failure, because 500 is outside the retry set. | | |
| Learning curve / setup friction | | Low. Python 3.13, `pip install -r requirements.txt`, then pytest, ruff, and mypy. One shell-syntax miss, then a clean run. No new dependencies. | | |

## Reflection: How I'd onboard to a 5th tool

This Cursor run is the only column filled so far, and it is the pattern worth copying. Put the task, the exact commands, and the guardrails in `AGENTS.md`; the agent read that file first and kept the edit inside `httpclient.py` and `test_httpclient.py`, with stdlib only (`time`, `random`, `logging`). Agent mode was enough for a scoped code change: implement, then run pytest, ruff, and mypy before calling it done. MCP support should be discovered and then used only when an operation matches the task — here `list_ops` showed SQL helpers, and forcing that server into an HTTP retry change would have been the wrong move. A fifth tool onboards the same way: one unchanged `AGENTS.md`, agent mode for the edit, a quick check that any connected tool actually applies, and a hard stop at the written scope.

## Completion checklist
- [x] Rubric filled for Cursor (this run). Copilot, OpenCode, and Claude Code are still open.
- [x] Reflection written from the Cursor run
- [x] Task passes Definition of Done (retry_with_backoff applied to fetch_json, 4 new tests pass, existing tests pass, retries logged, AGENTS.md conventions followed)
