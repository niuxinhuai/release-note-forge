# Release Note Forge

把 commit 列表、PR 摘要或任意变更文本整理成面向用户的 Release Notes、PR 描述和提交摘要。

默认本地分类：新增、修复、优化、文档、杂项。配置 `AI_API_KEY` 后可调用模型改写成更自然的发布说明。

## 快速开始

```bash
python3 -m release_note_forge --input examples/commits.txt
```

从 git 读取最近 20 条 commit：

```bash
python3 -m release_note_forge --repo . --limit 20
```

启用 AI 增强：

```bash
export AI_API_KEY="your-key"
python3 -m release_note_forge --repo . --ai --output RELEASE_NOTES.md
```

## License

MIT
