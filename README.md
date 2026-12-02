# Cross-Tool Portability Capstone

One task, one unchanged `AGENTS.md`, four tools (Copilot, Cursor, OpenCode, Claude Code).

Starting state: `httpclient.py` (`fetch_json`, no retries) + thin `test_httpclient.py`.
Task: add `retry_with_backoff` (default 3 attempts, 0.5s base, jitter; retry only on
timeouts/429/502/503/504; stdlib only), apply it to `fetch_json`, add 4 tests, log retries.

Do NOT edit `AGENTS.md`. For each tool, copy this folder fresh (e.g. `git stash`/new branch),
run the task, then fill `RUBRIC.md`.

    pip install -r requirements.txt
    pytest -q && ruff check . && mypy .
