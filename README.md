# Release Note Forge

[![CI](https://github.com/niuxinhuai/release-note-forge/actions/workflows/ci.yml/badge.svg)](https://github.com/niuxinhuai/release-note-forge/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.7%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

[中文文档](README.zh-CN.md)

Generate release notes, PR summaries, and commit summaries from commits or change lists.

Release Note Forge is local-first and dependency-light. It can classify conventional commits by rule, or polish the result through any OpenAI-compatible model.

## Features

- Reads commit lists from a file or from `git log`.
- Supports `--range v1.0.0..HEAD` for release workflows.
- Supports `--since-tag latest` to use the most recent git tag.
- Groups changes into features, fixes, improvements, docs, maintenance, and other.
- Supports `opensource`, `appstore`, and `internal` styles.
- Can prepend generated notes to a changelog with `--changelog`.
- Supports Markdown and JSON output.

## Install

Install directly from GitHub while the package is not on PyPI yet:

```bash
pipx install git+https://github.com/niuxinhuai/release-note-forge.git
```

Or use pip:

```bash
python3 -m pip install git+https://github.com/niuxinhuai/release-note-forge.git
```

For local development:

```bash
python3 -m pip install -e .
```

You can also download built wheel and sdist files from the latest GitHub Release: https://github.com/niuxinhuai/release-note-forge/releases/latest

## Usage

```bash
release-note-forge --input examples/commits.txt
release-note-forge --repo . --limit 20
release-note-forge --repo . --range v1.0.0..HEAD --style internal
release-note-forge --repo . --since-tag latest
release-note-forge --repo . --since-tag latest --changelog CHANGELOG.md --version-name 0.1.1
release-note-forge --input examples/commits.txt --format json
```

`--changelog` updates an existing changelog or creates one, placing the newest version section near the top.

See generated examples in [`examples/output.md`](examples/output.md) and [`examples/output.json`](examples/output.json).

Use AI polishing:

```bash
export AI_API_KEY="your-key"
release-note-forge --repo . --range v1.0.0..HEAD --ai --output RELEASE_NOTES.md
```

## Development

```bash
python3 -m pip install -e .
python3 -m unittest discover -s tests
```

## Release

Tagged releases build Python packages and create a GitHub Release through GitHub Actions. PyPI publishing is disabled by default; to enable it, configure PyPI Trusted Publishing for this repository and set the repository variable `PUBLISH_TO_PYPI=true`, then push a tag:

```bash
git tag v0.1.0
git push origin v0.1.0
```

## License

MIT
