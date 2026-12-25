# MCP Config Manager

Inspect and combine local JSON server profiles without executing commands, contacting a server or modifying installed clients. Python 3.10+ and no third-party dependencies.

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

- Accepts strict JSON with either servers or mcpServers. JSONC and other formats are unsupported.
- Preserves the first profile's additional sections. Overlays must use the same root and contain only server definitions. Name conflicts and duplicate JSON properties fail.
- Checks common stdio, HTTP and SSE shapes. Flags literal header and environment values, URL queries and remote plain HTTP for manual review.
- Exit codes are 0 for a clean report, 1 for review findings and 2 for malformed profiles, conflicts or file errors.

This is a structural review, not a trust assessment. Arguments, placeholders and unknown fields can still contain secrets or unsafe commands. Output preserves input values. Keep profiles private and review each server before using it in a client. A written file is created exclusively, with mode 0600 where supported. Check access controls separately on Windows.

## Contributing

Run the tests and include a small synthetic fixture in any bug report. Never share credentials or real private data. MIT license.
