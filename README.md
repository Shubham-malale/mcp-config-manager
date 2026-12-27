# MCP Config Manager

[![Project checks](https://github.com/Shubham-malale/mcp-config-manager/actions/workflows/checks.yml/badge.svg)](https://github.com/Shubham-malale/mcp-config-manager/actions/workflows/checks.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/Shubham-malale/mcp-config-manager/blob/main/LICENSE)

[Contributing](https://github.com/Shubham-malale/mcp-config-manager/blob/main/CONTRIBUTING.md) | [Security](https://github.com/Shubham-malale/mcp-config-manager/blob/main/SECURITY.md) | [Changelog](https://github.com/Shubham-malale/mcp-config-manager/blob/main/CHANGELOG.md) | [Code of Conduct](https://github.com/Shubham-malale/mcp-config-manager/blob/main/CODE_OF_CONDUCT.md) | [AGENTS.md](https://github.com/Shubham-malale/mcp-config-manager/blob/main/AGENTS.md)

Inspect and combine local JSON server profiles without executing commands, contacting a server or modifying installed clients. Python 3.10+ and no third-party dependencies.

## Inspect Codex alongside a JSON client

~~~sh
python mcp_config.py codex-example.toml
~~~

On Python 3.11+ the standard TOML parser reads mcp_servers tables. For a combined dry run, supply the TOML file first and a server-only mcpServers JSON overlay with distinct names second. HTTP header maps are checked like JSON headers. No process is launched. Client-specific permissions and other sections are not inspected. Use JSON only for --write-new to avoid silently dropping TOML settings.

To compare the same server across profiles, use [AI Config Doctor](https://github.com/Shubham-malale/ai-config-doctor) instead of merging.

## Try two dummy profiles

~~~sh
python mcp_config.py local.json
python mcp_config.py local.json remote.json
python mcp_config.py local.json remote.json --write-new merged.json
python -m unittest discover -v
~~~

The sample profiles contain no real service endpoints or credentials. The dry run prints only entry numbers, transports and findings. Compare the numbers with the order of the keys in your input. A clean merge has two entries. A second write to the same path fails.

## Supported behavior

The review checks for duplicate input IDs and references to undeclared inputs in supported argument, URL, header and environment fields. It also checks common credential flags such as --api-key and --token, mismatched transport settings and non-finite numbers. Whole environment or input placeholders and Bearer headers containing a single placeholder are recognized. These checks are intentionally conservative and do not resolve variables.

- Accepts strict JSON with either servers or mcpServers. JSONC is unsupported. Codex TOML is read-only.
- Preserves the first profile's additional sections. Overlays must use the same root and contain only server definitions. Name conflicts and duplicate JSON properties fail.
- Checks common stdio, HTTP and SSE shapes. Flags literal header and environment values, URL queries and remote plain HTTP for manual review.
- Exit codes are 0 for a clean report, 1 for review findings and 2 for malformed profiles, conflicts or file errors.

This is a structural review, not a trust assessment. Arguments, placeholders and unknown fields can still contain secrets or unsafe commands. Output preserves input values. Keep profiles private and review each server before using it in a client. A written file is created exclusively, with mode 0600 where supported. Check access controls separately on Windows.

## Install & GitHub Action

~~~sh
python -m pip install git+https://github.com/Shubham-malale/mcp-config-manager.git
mcp-config --help
~~~

~~~yaml
- uses: Shubham-malale/mcp-config-manager@main
  with:
    file: mcp.json
~~~

(Pin to a release tag or commit SHA in production workflows.)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Run the tests and include a small synthetic fixture in any bug report. Never share credentials or real private data. MIT license.
