# Release Note Forge

[English](README.md)

从 commit 列表、PR 标题或变更文本生成发布说明、PR 摘要和提交摘要。

Release Note Forge 本地优先、依赖少。它可以用规则分类 conventional commits，也可以通过 OpenAI-compatible 模型做润色。

## 功能

- 从文件或 `git log` 读取变更
- 支持 `--range v1.0.0..HEAD`，适合发版流程
- 自动分类新增、修复、优化、文档、维护和其他变更
- 支持 `opensource`、`appstore`、`internal` 三种风格
- 支持 Markdown 和 JSON 输出

## 安装

```bash
python3 -m pip install -e .
```

## 使用

```bash
release-note-forge --input examples/commits.txt
release-note-forge --repo . --limit 20
release-note-forge --repo . --range v1.0.0..HEAD --style internal
release-note-forge --input examples/commits.txt --format json
```

启用 AI 润色：

```bash
export AI_API_KEY="your-key"
release-note-forge --repo . --range v1.0.0..HEAD --ai --output RELEASE_NOTES.md
```

## 开发

```bash
python3 -m pip install -e .
python3 -m unittest discover -s tests
```

## License

MIT
