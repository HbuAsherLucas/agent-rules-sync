"""Core sync engine for AI coding agent rules and MCP server configs."""
from __future__ import annotations

import difflib
import json
from dataclasses import dataclass
from pathlib import Path

SOURCE_DIR = ".agent-rules"
RULES_FILE = "rules.md"
MCP_FILE = "mcp.json"
CONFIG_FILE = "config.json"

DEFAULT_TARGETS = [
    "codex", "claude", "cursor", "windsurf", "copilot", "gemini",
    "cline", "roo", "aider", "opencode", "antigravity", "trae", "zed", "junie",
]

MANAGED_BANNER = "<!-- Managed by agent-rules-sync. Edit .agent-rules/rules.md instead. -->\n\n"

STARTER_RULES = """# Project Engineering Rules

## Architecture & Style
- Keep functions small, focused, and well-typed.
- Prefer standard library solutions before adding external dependencies.
- Never commit secrets, API keys, or local environment files.

## Testing & Verification
- Run the full unit test suite before opening or merging a pull request.
- Add regression tests for every bug fix.
"""

STARTER_MCP = {
    "mcpServers": {
        "filesystem": {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem", "."],
        }
    }
}


@dataclass
class TargetArtifact:
    target: str
    rel_path: str
    content: str


def _render_rule_targets(rules_text: str, targets: list[str]) -> list[TargetArtifact]:
    body = rules_text.strip() + "\n"
    artifacts: list[TargetArtifact] = []
    for t in targets:
        if t == "codex":
            artifacts.append(TargetArtifact("codex", "AGENTS.md", MANAGED_BANNER + body))
        elif t == "claude":
            artifacts.append(TargetArtifact("claude", "CLAUDE.md", MANAGED_BANNER + body))
        elif t == "cursor":
            mdc = (
                "---\n"
                "description: Project engineering rules (synced by agent-rules-sync)\n"
                "alwaysApply: true\n"
                "---\n\n"
                + MANAGED_BANNER
                + body
            )
            artifacts.append(TargetArtifact("cursor", ".cursor/rules/project.mdc", mdc))
        elif t == "windsurf":
            artifacts.append(TargetArtifact("windsurf", ".windsurfrules", MANAGED_BANNER + body))
        elif t == "copilot":
            artifacts.append(TargetArtifact("copilot", ".github/copilot-instructions.md", MANAGED_BANNER + body))
        elif t == "gemini":
            artifacts.append(TargetArtifact("gemini", "GEMINI.md", MANAGED_BANNER + body))
        elif t == "cline":
            artifacts.append(TargetArtifact("cline", ".clinerules", MANAGED_BANNER + body))
        elif t == "roo":
            artifacts.append(TargetArtifact("roo", ".roorules", MANAGED_BANNER + body))
        elif t == "aider":
            artifacts.append(TargetArtifact("aider", "CONVENTIONS.md", MANAGED_BANNER + body))
        elif t == "opencode":
            artifacts.append(TargetArtifact("opencode", "OPENCODE.md", MANAGED_BANNER + body))
        elif t == "antigravity":
            artifacts.append(TargetArtifact("antigravity", ".agents/rules/project.md", MANAGED_BANNER + body))
        elif t == "trae":
            artifacts.append(TargetArtifact("trae", ".trae/rules/project_rules.md", MANAGED_BANNER + body))
        elif t == "zed":
            artifacts.append(TargetArtifact("zed", ".rules", MANAGED_BANNER + body))
        elif t == "junie":
            artifacts.append(TargetArtifact("junie", ".junie/guidelines.md", MANAGED_BANNER + body))
    return artifacts


def _render_mcp_targets(mcp_data: dict, targets: list[str]) -> list[TargetArtifact]:
    formatted = json.dumps(mcp_data, indent=2, ensure_ascii=False) + "\n"
    artifacts: list[TargetArtifact] = []
    if "claude" in targets:
        artifacts.append(TargetArtifact("claude", ".mcp.json", formatted))
    if "cursor" in targets:
        artifacts.append(TargetArtifact("cursor", ".cursor/mcp.json", formatted))
    return artifacts


def init_workspace(root: Path, from_file: Path | None = None, targets: list[str] | None = None) -> list[str]:
    src_dir = root / SOURCE_DIR
    src_dir.mkdir(parents=True, exist_ok=True)
    created: list[str] = []

    rules_path = src_dir / RULES_FILE
    if not rules_path.exists():
        if from_file and from_file.exists():
            rules_path.write_text(from_file.read_text(encoding="utf-8"), encoding="utf-8")
        else:
            rules_path.write_text(STARTER_RULES, encoding="utf-8")
        created.append(str(rules_path.relative_to(root).as_posix()))

    mcp_path = src_dir / MCP_FILE
    if not mcp_path.exists():
        mcp_path.write_text(json.dumps(STARTER_MCP, indent=2) + "\n", encoding="utf-8")
        created.append(str(mcp_path.relative_to(root).as_posix()))

    cfg_path = src_dir / CONFIG_FILE
    if not cfg_path.exists():
        cfg = {"targets": targets or DEFAULT_TARGETS}
        cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
        created.append(str(cfg_path.relative_to(root).as_posix()))

    return created


def plan_sync(root: Path, targets: list[str] | None = None) -> list[TargetArtifact]:
    src_dir = root / SOURCE_DIR
    rules_path = src_dir / RULES_FILE
    if not rules_path.exists():
        raise FileNotFoundError(f"Missing {rules_path}. Run `agent-rules-sync init` first.")

    active_targets = targets
    if not active_targets:
        cfg_path = src_dir / CONFIG_FILE
        if cfg_path.exists():
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            active_targets = cfg.get("targets") or DEFAULT_TARGETS
        else:
            active_targets = DEFAULT_TARGETS

    rules_text = rules_path.read_text(encoding="utf-8")
    artifacts = _render_rule_targets(rules_text, active_targets)

    mcp_path = src_dir / MCP_FILE
    if mcp_path.exists():
        mcp_data = json.loads(mcp_path.read_text(encoding="utf-8"))
        artifacts.extend(_render_mcp_targets(mcp_data, active_targets))

    return artifacts


def compute_diffs(root: Path, artifacts: list[TargetArtifact]) -> list[tuple[TargetArtifact, str, str]]:
    """Return list of (artifact, status['create'|'update'|'unchanged'], unified_diff)."""
    results: list[tuple[TargetArtifact, str, str]] = []
    for art in artifacts:
        dest = root / art.rel_path
        if not dest.exists():
            diff = "".join(
                difflib.unified_diff([], art.content.splitlines(keepends=True), fromfile="/dev/null", tofile=art.rel_path)
            )
            results.append((art, "create", diff))
        else:
            existing = dest.read_text(encoding="utf-8", errors="ignore")
            if existing == art.content:
                results.append((art, "unchanged", ""))
            else:
                diff = "".join(
                    difflib.unified_diff(
                        existing.splitlines(keepends=True),
                        art.content.splitlines(keepends=True),
                        fromfile=art.rel_path,
                        tofile=f"{art.rel_path} (synced)",
                    )
                )
                results.append((art, "update", diff))
    return results


def apply_sync(root: Path, artifacts: list[TargetArtifact], backup_unmanaged: bool = True) -> dict[str, list[str]]:
    summary: dict[str, list[str]] = {"created": [], "updated": [], "unchanged": [], "backed_up": []}
    for art, status, _ in compute_diffs(root, artifacts):
        if status == "unchanged":
            summary["unchanged"].append(art.rel_path)
            continue
        dest = root / art.rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        # Protect hand-written unmanaged rule files on first sync by creating a .bak copy
        if status == "update" and backup_unmanaged and dest.suffix != ".json":
            existing = dest.read_text(encoding="utf-8", errors="ignore")
            if "Managed by agent-rules-sync" not in existing:
                bak = dest.with_name(dest.name + ".bak")
                bak.write_text(existing, encoding="utf-8")
                summary["backed_up"].append(str(bak.relative_to(root).as_posix()))
        dest.write_text(art.content, encoding="utf-8")
        if status == "create":
            summary["created"].append(art.rel_path)
        else:
            summary["updated"].append(art.rel_path)
    return summary
