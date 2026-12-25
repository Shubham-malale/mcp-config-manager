# AGENTS.md — MCP Config Manager

Instructions for automated coding agents (including OpenAI Codex) and contributors working on this repository.

## Project Goal
Offline, zero-dependency Python 3.10+ CLI and checkout-scoped GitHub Action to inspect and merge MCP server JSON profiles safely.

## Verification Commands
- Unit tests: `python -m unittest discover -v`
- Merge smoke check: `python mcp_config.py local.json remote.json --write-new merged.json && python mcp_config.py merged.json`
- Package install check: `python -m pip install . && mcp-config --help`

## Hard Invariants
- Never execute commands from MCP profiles, contact external servers, or print raw credential values in dry-run findings.
- Reject duplicate JSON properties and non-finite numbers (`NaN`, `Infinity`).
- Preserve exclusive creation (`O_CREAT | O_EXCL`, mode `0o600` where supported) when writing merged files.
- Keep `action.yml` free of direct `${{ inputs.* }}` shell interpolation and restrict paths to `GITHUB_WORKSPACE`.
- Use only synthetic MCP JSON fixtures in tests, issues, and PRs.
