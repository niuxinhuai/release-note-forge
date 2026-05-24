# Release Note Forge

[![CI](https://github.com/niuxinhuai/release-note-forge/actions/workflows/ci.yml/badge.svg)](https://github.com/niuxinhuai/release-note-forge/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.7%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

[English](README.md)

从 commit 列表、PR 标题或变更文本生成发布说明、PR 摘要和提交摘要。

Release Note Forge 本地优先、依赖少。它可以用规则分类 conventional commits，也可以通过 OpenAI-compatible 模型做润色。

## 功能

- 从文件或 `git log` 读取变更
- 支持 `--range v1.0.0..HEAD`，适合发版流程
- 支持 `--since-tag latest` 自动使用最近的 git tag
- 自动分类新增、修复、优化、文档、维护和其他变更
- 支持 `opensource`、`appstore`、`internal` 三种风格
- 支持 `--changelog` 将生成结果追加到 CHANGELOG 顶部
- 支持 Markdown 和 JSON 输出

## 安装

在包发布到 PyPI 之前，可以直接从 GitHub 安装：

```bash
pipx install git+https://github.com/niuxinhuai/release-note-forge.git
```

也可以使用 pip：

```bash
python3 -m pip install git+https://github.com/niuxinhuai/release-note-forge.git
```

本地开发安装：

```bash
python3 -m pip install -e .
```

也可以从最新 GitHub Release 下载 wheel 和 sdist： https://github.com/niuxinhuai/release-note-forge/releases/latest

## 使用

```bash
release-note-forge --input examples/commits.txt
release-note-forge --repo . --limit 20
release-note-forge --repo . --range v1.0.0..HEAD --style internal
release-note-forge --repo . --since-tag latest
release-note-forge --repo . --since-tag latest --changelog CHANGELOG.md --version-name 0.1.1
release-note-forge --input examples/commits.txt --format json
```

`--changelog` 会更新已有 changelog 或创建新文件，并把最新版本段落放在靠前位置。

可以直接查看生成示例：[`examples/output.md`](examples/output.md) 和 [`examples/output.json`](examples/output.json)。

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

## 发布

推送 tag 后，GitHub Actions 会构建 Python 包并创建 GitHub Release。PyPI 发布默认关闭；若要发布到 PyPI，请先配置 Trusted Publishing，并设置仓库变量 `PUBLISH_TO_PYPI=true`，然后推送 tag：

```bash
git tag v0.1.0
git push origin v0.1.0
```

## License

MIT
