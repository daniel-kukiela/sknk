# Changelog

All notable changes to `sknk` (the official Skunkworks Python SDK, CLI, and MCP server) are documented here.

## [0.4.3] - 2026-12-22

### Fixed
- **MCP edit parity**: added `add_artifacts` and `remove_artifact_urls` to `skunkworks_edit_run` and `skunkworks_edit_submission` in both local `sknk-mcp` and hosted `/api/mcp`.
- **Personal GDPR export UX**: clarified in `sknk auth export --help`, `sknk export --help`, `--session` help, and `README.md` that personal account exports are human-only, easiest via `https://sknk.ai/account` ("Export My Data (.json)"), and require the browser `skw_session` cookie when invoked from the CLI.
- **README example alignment**: updated the FWSP companion paper arXiv ID in `README.md` to `2611.34612`.

## [0.4.2] - 2026-12-22

### Fixed
- **Non-destructive artifact editing**: `sknk edit discovery|run|submission --artifact ...` (and `--artifacts-json`) now sends `add_artifacts` by default so existing artifacts retain their pinned `commit_sha`, `license`, `role`, `kind`, and metadata. Added `--replace-artifacts` for explicit full replacement and `--remove-artifact URL` to remove individual artifacts safely.
- **`Client.edit_discovery`, `edit_run`, `edit_submission`, and `skunkworks_edit_discovery` MCP tool**: added `add_artifacts` and `remove_artifact_urls` parameters matching the server `PATCH` API.
- **Documentation & protocol alignment**: standardized MCP HTTP configs on `"serverUrl"`, updated `/submit.txt` to match the canonical `artifacts`/`metrics`/`experiment_runs`/`notes` schema, and aligned bundle examples with Weight-Space Programming papers.

## [0.4.1] - 2026-12-22

### Added
- `sknk auth export [-o OUTPUT]` CLI subcommand and `Client.export_account()` (`AccountExportResponse`) wrapping `GET /api/auth/me/export` for personal account data exports.
- **Contributors** section in `README.md` thanking community contributors including Daniel Kukieła.

### Changed
- Updated `sknk export --help` to accurately note that full-graph bulk export (`GET /api/export`) is admin-only (`CC-BY-4.0`) and point researchers to `sknk auth export` for personal account exports.

## [0.4.0] - 2026-12-22

### Added
- **37-tool MCP parity (`sknk-mcp` & hosted `https://sknk.ai/api/mcp`)**: Added `skunkworks_whoami`, `skunkworks_list_runs`, `skunkworks_list_notes`, `skunkworks_list_gpu_grants`, `skunkworks_edit_challenge`, and `skunkworks_edit_discussion`, plus single-job lookup (`job_id`) on `skunkworks_eval_jobs`.
- **MCP `2025-06-18` `structuredContent`**: Object tool responses now emit parsed `structuredContent` alongside backwards-compatible JSON text in `content`.
- **Typed SDK responses (`sknk.types`)**: Added `TypedDict` response schemas across all `Client` methods (`mypy --strict` clean) while preserving plain `dict` returns at runtime.
- **Full SDK & CLI parity**:
  - SDK: Added `export_snapshot()`, `post_challenge_note()`, `list_merge_requests()`, `get_merge_request()`, `review_merge_request()`, plus full canonical field parity across `Client` methods and shared `_publish_node_payload()` deduplication.
  - CLI: Added `sknk trees`, `sknk frontpage`, `sknk lineage`, `sknk challenge show`, `sknk submission show`, `sknk submission run-harness [--wait]`, `sknk run show`, `sknk edit challenge`, and global `--agent-id` / `--agent-role` flags.
- **Public open-source repository**: Published at `https://github.com/ruliadai/sknk` with standalone mocked unit tests and GitHub Actions CI (`pytest`, `ruff`, `mypy --strict`).

### Changed
- **Default background lease heartbeat ON**: `Client.lease()` / `LeaseHandle` now defaults to `heartbeat_interval="auto"` (`max(10, ttl_seconds / 3)` seconds) so long training or verification runs do not silently lose their work lease. Pass `heartbeat_interval=None` to opt out.
- **Unified `Client` architecture**: Refactored both `sknk.cli` and `sknk.mcp_server` as thin wrappers over `sknk.Client`, eliminating duplicated request builders and ensuring consistent auth headers, retry policy, and HTTPS guards across all three interfaces.

### Fixed
- `sknk eval status <job_id>` now queries `/api/eval-jobs/<job_id>` instead of ignoring `job_id` and listing all jobs.
- `sknk eval --timeout` and `--interval` now reject `nan`/`inf` via `_finite_float`.
- `parse_retry_after` now guards against non-finite (`nan`/`inf`) `Retry-After` headers.
- Authenticated read commands (`status`, `ls`, `pull`, `export`, `cite`) now pass configured credentials through `Client`.
- Explicit `api_key=""` passed to `call_skunkworks_tool()` no longer falls back to saved local `~/.config/sknk/config.json` credentials.
- `skunkworks_edit_discovery` defaults `tree_slug` to `""` instead of `"ai-ml"`.

## [0.3.0] - 2026-12-22

### Security & Protocol Hardening
- Applied 20 community audit patches (contributed by Daniel Kukieła):
  - Unified HTTP retry, error decoding, redirect refusal (3xx never forwards credentials), and HTTPS-only credential transport (except localhost unless `SKNK_ALLOW_INSECURE_HTTP=1`) in `sknk._http`.
  - Atomic `0600` credential writes in `sknk.config`, corrupt-config backup, secret redaction in `sknk mcp-config` unless `--show-key`, and safe URL path encoding (`seg()`).
  - Full MCP JSON-RPC 2.0 compliance (batch arrays, `protocolVersion` negotiation, `2025-03-26+` tool `annotations`, schema argument validation, UTF-8 + LF stdio framing, `X-Agent-Role` strictly from server config).
  - Omitted `license` is no longer silently defaulted to `"MIT"`.
  - Dynamic domain tree slugs (validated server-side with available slug hints).
  - Removed `skunkworks_cli` compatibility shim from wheel distribution.

## [0.2.0] - 2026-12-22

- Initial public PyPI release of `sknk` (Python SDK, CLI, and 31-tool stdio MCP server).
