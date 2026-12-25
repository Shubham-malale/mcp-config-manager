# Contributing to MCP Config Manager

Contributions, bug reports, and documentation improvements are welcome.

## Development Setup

1. Fork and clone the repository.
2. Ensure Python 3.10+ is installed (no third-party dependencies required).
3. Run the verification suite:

~~~sh
python -m unittest discover -v
python mcp_config.py local.json remote.json --write-new merged.json
python mcp_config.py merged.json
~~~

## Pull Request Guidelines

- Use only synthetic MCP JSON profiles in issues and tests — never attach real tokens, endpoints, or client configs.
- Ensure dry-run reports never print raw credential values.
- Keep the CLI standard-library-only unless discussed in an issue first.
- Ensure Windows and Linux CI checks pass before requesting a review.