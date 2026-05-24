# Release Note Forge

[中文文档](README.zh-CN.md)

Generate release notes, PR summaries, and commit summaries from commits or change lists.

Release Note Forge is local-first and dependency-light. It can classify conventional commits by rule, or polish the result through any OpenAI-compatible model.

## Features

- Reads commit lists from a file or from `git log`.
- Supports `--range v1.0.0..HEAD` for release workflows.
- Groups changes into features, fixes, improvements, docs, maintenance, and other.
- Supports `opensource`, `appstore`, and `internal` styles.
- Supports Markdown and JSON output.

## Install

```bash
python3 -m pip install -e .
```

## Usage

```bash
release-note-forge --input examples/commits.txt
release-note-forge --repo . --limit 20
release-note-forge --repo . --range v1.0.0..HEAD --style internal
release-note-forge --input examples/commits.txt --format json
```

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

## License

MIT
