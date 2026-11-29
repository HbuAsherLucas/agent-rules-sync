# agent-rules-sync（中文说明）

[English README](README.md)

**别再手动维护 6 份一模一样的 AI 编程规则文件。**

`agent-rules-sync` 是一个零外部依赖的 CLI 工具：只需维护 `.agent-rules/` 一份单一真相源，就能一键同步生成 **OpenAI Codex（`AGENTS.md`）、Claude Code（`CLAUDE.md` + `.mcp.json`）、Cursor（`.cursor/rules/project.mdc` + `.cursor/mcp.json`）、Windsurf（`.windsurfrules`）、GitHub Copilot、Gemini CLI（`GEMINI.md`）**，并自带 `agent-rules-sync check` CI 漂移检测门禁。

## 快速上手

```bash
git clone https://github.com/HbuAsherLucas/agent-rules-sync.git
cd agent-rules-sync
pip install -e .

agent-rules-sync init --from AGENTS.md   # 初始化（支持从现有规则导入）
agent-rules-sync status                  # 查看各工具同步状态
agent-rules-sync sync                    # 一键同步所有目标
agent-rules-sync diff                    # 预览差异
agent-rules-sync check                   # CI 门禁（有漂移返回 exit 1）
```

## 开源协议
MIT — 详见 [LICENSE](LICENSE)。
