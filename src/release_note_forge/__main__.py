import argparse
import datetime
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

from . import __version__

CATEGORIES = [
    ("Features", ["feat", "feature", "新增", "add"]),
    ("Fixes", ["fix", "bug", "修复", "prevent"]),
    ("Improvements", ["refactor", "perf", "optimize", "优化", "simplify"]),
    ("Docs", ["docs", "doc", "文档"]),
    ("Maintenance", ["chore", "build", "ci", "test", "bump"]),
]
STYLE_NOTES = {
    "opensource": "Contributor-facing notes with grouped changes and a PR summary.",
    "appstore": "User-facing notes with concise benefits and minimal technical wording.",
    "internal": "Team-facing notes with verification and operational risk reminders.",
}


def read_file(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def write_file(path, text):
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def git_log(repo, limit, revision_range=None):
    command = ["git", "-C", repo, "log", "--oneline", "--no-merges"]
    if revision_range:
        command.append(revision_range)
    else:
        command.extend(["-n", str(limit)])
    try:
        return subprocess.check_output(command, stderr=subprocess.DEVNULL).decode("utf-8", "replace")
    except subprocess.CalledProcessError:
        return ""


def latest_tag(repo):
    try:
        return subprocess.check_output(["git", "-C", repo, "describe", "--tags", "--abbrev=0"], stderr=subprocess.DEVNULL).decode("utf-8", "replace").strip()
    except subprocess.CalledProcessError:
        return ""


def resolve_revision_range(since_tag, revision_range):
    if revision_range:
        return revision_range
    if since_tag:
        return "%s..HEAD" % since_tag
    return None


def clean_line(line):
    parts = line.strip().split(" ", 1)
    if len(parts) == 2 and len(parts[0]) >= 6 and all(ch in "0123456789abcdef" for ch in parts[0].lower()):
        return parts[1]
    return line.strip()


def categorize(lines):
    buckets = dict((name, []) for name, _ in CATEGORIES)
    buckets["Other"] = []
    for raw in lines:
        line = clean_line(raw)
        if not line:
            continue
        lowered = line.lower()
        placed = False
        for name, keys in CATEGORIES:
            if any(key in lowered for key in keys):
                buckets[name].append(line)
                placed = True
                break
        if not placed:
            buckets["Other"].append(line)
    return buckets


def release_data(source, style):
    lines = [line for line in source.splitlines() if line.strip()]
    buckets = categorize(lines)
    return {
        "date": datetime.date.today().isoformat(),
        "style": style,
        "style_note": STYLE_NOTES[style],
        "changes": dict((name, [user_sentence(item) for item in buckets.get(name, [])]) for name in ["Features", "Fixes", "Improvements", "Docs", "Maintenance", "Other"]),
        "count": len(lines),
        "suggested_commit_title": "chore: 整理本次变更发布说明",
    }


def user_sentence(item):
    item = item.strip()
    prefixes = ["feat:", "fix:", "docs:", "refactor:", "chore:", "perf:", "test:", "build:"]
    lowered = item.lower()
    for prefix in prefixes:
        if lowered.startswith(prefix):
            return item[len(prefix):].strip()
    return item


def render(source, style):
    data = release_data(source, style)
    output = ["# Release Notes", "", "Date: %s" % data["date"], "", "Style: %s" % style, ""]
    for name in ["Features", "Fixes", "Improvements", "Docs", "Maintenance", "Other"]:
        items = data["changes"].get(name, [])
        if not items:
            continue
        output.append("## %s" % name)
        for item in items:
            output.append("- %s" % item)
        output.append("")
    output.extend([
        "## PR Summary",
        "",
        "- Scope: %d change item(s)" % data["count"],
        "- User impact: review the release note categories above",
        "- Verification: add manual or automated checks before merging",
        "",
        "## Suggested Commit Title",
        "",
        "chore: 整理本次变更发布说明",
        "",
    ])
    return "\n".join(output)


def prepend_changelog(existing, version, notes):
    header = "# Changelog"
    section = "## %s\n\n%s\n" % (version, notes.strip())
    if existing.startswith(header):
        rest = existing[len(header):].lstrip("\n")
        return header + "\n\n" + section + "\n" + rest
    return header + "\n\n" + section + "\n" + existing


def call_ai(source, draft, model=None, base_url=None):
    api_key = os.getenv("AI_API_KEY")
    if not api_key:
        raise RuntimeError("AI_API_KEY is not set")
    base_url = (base_url or os.getenv("AI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
    model = model or os.getenv("AI_MODEL", "gpt-4o-mini")
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "Return only Markdown release notes. Keep it user-facing and concise."},
            {"role": "user", "content": "Rewrite these changes as release notes and a PR summary.\n\nSOURCE:\n%s\n\nDRAFT:\n%s" % (source[:12000], draft[:8000])},
        ],
        "temperature": 0.25,
    }
    request = urllib.request.Request(
        base_url + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": "Bearer " + api_key, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError("AI request failed: %s" % exc)
    return body["choices"][0]["message"]["content"].strip() + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate release notes from commit text.")
    parser.add_argument("--input", help="File containing commits, PR titles, or change lines")
    parser.add_argument("--repo", default=".", help="Git repo path used when --input is omitted")
    parser.add_argument("--limit", type=int, default=20, help="Number of commits to read from git log")
    parser.add_argument("--range", dest="revision_range", help="Git revision range, for example v1.0.0..HEAD")
    parser.add_argument("--since-tag", help="Use TAG..HEAD, or 'latest' to detect the latest git tag")
    parser.add_argument("--style", choices=sorted(STYLE_NOTES), default="opensource", help="Release note style")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format")
    parser.add_argument("--ai", action="store_true", help="Use an OpenAI-compatible model")
    parser.add_argument("--model", help="Override AI_MODEL for --ai")
    parser.add_argument("--base-url", help="Override AI_BASE_URL for --ai")
    parser.add_argument("--output", help="Write result to a file")
    parser.add_argument("--changelog", help="Prepend the generated notes to a CHANGELOG file")
    parser.add_argument("--version-name", help="Version heading used with --changelog, for example 0.1.1")
    parser.add_argument("--version", action="version", version="release-note-forge %s" % __version__)
    args = parser.parse_args(argv)

    since_tag = latest_tag(args.repo) if args.since_tag == "latest" else args.since_tag
    revision_range = resolve_revision_range(since_tag, args.revision_range)
    source = read_file(args.input) if args.input else git_log(args.repo, args.limit, revision_range)
    if args.format == "json":
        draft = json.dumps(release_data(source, args.style), ensure_ascii=False, indent=2) + "\n"
    else:
        draft = render(source, args.style)
    result = call_ai(source, draft, args.model, args.base_url) if args.ai else draft
    if args.changelog:
        version_name = args.version_name or datetime.date.today().isoformat()
        existing = read_file(args.changelog) if os.path.exists(args.changelog) else "# Changelog\n"
        write_file(args.changelog, prepend_changelog(existing, version_name, result))
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(result)
    else:
        sys.stdout.write(result)


if __name__ == "__main__":
    main()
