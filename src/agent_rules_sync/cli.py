"""CLI for agent-rules-sync: init | sync | diff | check."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .sync import DEFAULT_TARGETS, apply_sync, compute_diffs, init_workspace, plan_sync


def _parse_targets(raw: str | None) -> list[str] | None:
    if not raw:
        return None
    items = [x.strip().lower() for x in raw.split(",") if x.strip()]
    invalid = [x for x in items if x not in DEFAULT_TARGETS]
    if invalid:
        raise ValueError(f"Unknown target(s): {', '.join(invalid)}. Valid: {', '.join(DEFAULT_TARGETS)}")
    return items


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agent-rules-sync",
        description="Sync AI coding agent rules & MCP configs across Codex, Claude Code, Cursor, Windsurf, Copilot, and Gemini CLI.",
    )
    parser.add_argument("--root", default=".", help="Repository root directory.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize .agent-rules/ source of truth.")
    p_init.add_argument("--from", dest="from_file", help="Seed rules.md from an existing AGENTS.md / CLAUDE.md file.")
    p_init.add_argument("--targets", help="Comma-separated target list.")

    p_sync = sub.add_parser("sync", help="Generate/update all configured agent rule & MCP files.")
    p_sync.add_argument("--targets", help="Comma-separated target list override.")
    p_sync.add_argument("--dry-run", action="store_true", help="Show planned changes without writing files.")

    p_diff = sub.add_parser("diff", help="Show unified diff for out-of-sync agent files.")
    p_diff.add_argument("--targets", help="Comma-separated target list override.")

    p_check = sub.add_parser("check", help="CI drift gate: exit 0 if all target files match .agent-rules/, else exit 1.")
    p_check.add_argument("--targets", help="Comma-separated target list override.")

    p_status = sub.add_parser("status", help="Show sync status table for every configured target file.")
    p_status.add_argument("--targets", help="Comma-separated target list override.")
    p_status.add_argument("--json", action="store_true", dest="as_json", help="Output machine-readable JSON.")

    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    try:
        targets = _parse_targets(getattr(args, "targets", None))
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.command == "init":
        from_path = Path(args.from_file) if args.from_file else None
        created = init_workspace(root, from_file=from_path, targets=targets)
        if created:
            print("Initialized:")
            for p in created:
                print(f"  + {p}")
        else:
            print(".agent-rules/ already initialized.")
        return 0

    try:
        artifacts = plan_sync(root, targets=targets)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.command == "sync":
        if args.dry_run:
            for art, status, _ in compute_diffs(root, artifacts):
                print(f"[{status}] {art.rel_path}")
            return 0
        summary = apply_sync(root, artifacts)
        print(
            f"Synced: {len(summary['created'])} created, "
            f"{len(summary['updated'])} updated, {len(summary['unchanged'])} unchanged."
        )
        for p in summary["created"]:
            print(f"  + {p}")
        for p in summary["updated"]:
            print(f"  ~ {p}")
        return 0

    if args.command == "diff":
        diffs = compute_diffs(root, artifacts)
        any_diff = False
        for art, status, diff_text in diffs:
            if status != "unchanged":
                any_diff = True
                print(diff_text, end="")
        if not any_diff:
            print("All agent config files are in sync.")
        return 0

    if args.command == "check":
        diffs = compute_diffs(root, artifacts)
        drifted = [(art.rel_path, status) for art, status, _ in diffs if status != "unchanged"]
        if drifted:
            print("Agent config drift detected (run `agent-rules-sync sync`):")
            for path, status in drifted:
                print(f"  [{status}] {path}")
            return 1
        print("OK: all agent rule & MCP files are in sync.")
        return 0

    if args.command == "status":
        rows = []
        for art, status, _ in compute_diffs(root, artifacts):
            badge = "ok" if status == "unchanged" else ("missing" if status == "create" else "drifted")
            rows.append({"target": art.target, "path": art.rel_path, "status": badge})
        if args.as_json:
            print(json.dumps(rows, indent=2))
        else:
            for r in rows:
                print(f"[{r['status']:7}] {r['target']:9} -> {r['path']}")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
