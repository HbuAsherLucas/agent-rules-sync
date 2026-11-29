# agent-rules-sync

[中文说明](README_CN.md)

[![CI](https://github.com/HbuAsherLucas/agent-rules-sync/actions/workflows/ci.yml/badge.svg)](https://github.com/HbuAsherLucas/agent-rules-sync/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20(stdlib%20only)-brightgreen.svg)](pyproject.toml)

**Stop maintaining 6 copies of the same AI coding rules.**

`agent-rules-sync` keeps your engineering rules and MCP server configs in sync across **OpenAI Codex**, **Claude Code**, **Cursor**, **Windsurf**, **GitHub Copilot**, and **Gemini CLI / Antigravity** from a single source of truth (`.agent-rules/`), with a built-in **CI drift gate**.

## Supported Targets

| Tool | Rules File | MCP Config |
|---|---|---|
| **OpenAI Codex** | `AGENTS.md` | — |
| **Claude Code** | `CLAUDE.md` | `.mcp.json` |
| **Cursor** | `.cursor/rules/project.mdc` | `.cursor/mcp.json` |
| **Windsurf** | `.windsurfrules` | — |
| **GitHub Copilot** | `.github/copilot-instructions.md` | — |
| **Gemini CLI / Antigravity** | `GEMINI.md` | — |
| **Cline** | `.clinerules` | — |
| **Roo Code** | `.roorules` | — |
| **Aider** | `CONVENTIONS.md` | — |

> **Safe by default:** if a hand-written rule file (without our managed banner) already exists, `agent-rules-sync sync` automatically saves a `.bak` backup before overwriting it.

## Quickstart

```bash
git clone https://github.com/HbuAsherLucas/agent-rules-sync.git
cd agent-rules-sync
pip install -e .

# 1. Initialize .agent-rules/ (or import from your existing AGENTS.md / CLAUDE.md):
agent-rules-sync init
# agent-rules-sync init --from AGENTS.md

# 2. Check sync status across all tools:
agent-rules-sync status

# 3. Sync all targets:
agent-rules-sync sync

# 4. Preview diffs before writing:
agent-rules-sync diff

# 5. Enforce zero drift in CI (exit 1 if any target file is out of sync):
agent-rules-sync check
```

## License

MIT — see [LICENSE](LICENSE).
