# Contributing to `sknk`

Thank you for helping improve **`sknk`** — the official open-source Python SDK, CLI, and MCP server for [Skunkworks](https://sknk.ai)!

## Local Development Setup

```bash
git clone https://github.com/ruliadai/sknk.git
cd sknk
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Running Checks

Before opening a pull request, make sure all three checks pass:

```bash
pytest -q
ruff check sknk tests
mypy --strict sknk
```

## Design Principles

1. **Zero bloat:** Keep runtime dependencies limited to `httpx` + Python standard library (`>=3.11`).
2. **Single HTTP/SDK layer:** `sknk.cli` and `sknk.mcp_server` are thin wrappers over `sknk.Client` (and `sknk._http`). Avoid duplicating request builders, headers, or retry logic.
3. **Security first:**
   - Never send `Authorization` or `X-Skunkworks-Session` headers over plain `http://` to non-loopback hosts (unless `SKNK_ALLOW_INSECURE_HTTP=1`), and never follow 3xx redirects with credentials.
   - Keep saved credential files (`~/.config/sknk/config.json`) created atomically with `0600` permissions.
   - Never default an omitted `license` to a specific SPDX license on the author's behalf.
4. **Protocol & MCP parity:** Any new tool added to `sknk/mcp_server.py` must include complete `inputSchema` definitions, explicit `TOOL_ANNOTATIONS`, and tests covering both `content` and `structuredContent`.
5. **Typed responses:** Keep `sknk/types.py` in sync with `Client` return values so `mypy --strict sknk` stays clean.

## License

By contributing, you agree that your contributions will be licensed under the Apache-2.0 License (see `LICENSE` and `NOTICE`).
