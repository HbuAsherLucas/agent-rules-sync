from pathlib import Path

from agent_rules_sync.cli import main


def test_init_sync_check_and_drift_detection(tmp_path: Path):
    root = str(tmp_path)
    assert main(["--root", root, "init"]) == 0
    assert (tmp_path / ".agent-rules" / "rules.md").exists()
    assert (tmp_path / ".agent-rules" / "mcp.json").exists()

    # Before sync, check must fail with exit 1
    assert main(["--root", root, "check"]) == 1

    # Sync all targets
    assert main(["--root", root, "sync"]) == 0
    for expected in [
        "AGENTS.md",
        "CLAUDE.md",
        ".cursor/rules/project.mdc",
        ".windsurfrules",
        ".github/copilot-instructions.md",
        "GEMINI.md",
        ".clinerules",
        ".roorules",
        "CONVENTIONS.md",
        ".mcp.json",
        ".cursor/mcp.json",
    ]:
        assert (tmp_path / expected).exists(), f"missing {expected}"

    # After sync, check passes and status (--json) runs cleanly
    assert main(["--root", root, "check"]) == 0
    assert main(["--root", root, "status", "--json"]) == 0

    # Unmanaged hand-written edit causes drift -> sync backs it up as .bak before overwriting
    (tmp_path / "AGENTS.md").write_text("# hand-written rules\n", encoding="utf-8")
    assert main(["--root", root, "check"]) == 1
    assert main(["--root", root, "sync"]) == 0
    assert (tmp_path / "AGENTS.md.bak").exists()
    assert main(["--root", root, "check"]) == 0


def test_init_from_existing_file(tmp_path: Path):
    seed = tmp_path / "AGENTS.md"
    seed.write_text("# Custom Team Rules\n- Use pytest.\n", encoding="utf-8")
    assert main(["--root", str(tmp_path), "init", "--from", str(seed), "--targets", "codex,claude"]) == 0
    assert main(["--root", str(tmp_path), "sync"]) == 0
    assert "Custom Team Rules" in (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    assert not (tmp_path / "GEMINI.md").exists()
