import argparse
import datetime
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request


CATEGORIES = [
    ("Features", ["feat", "feature", "新增", "add"]),
    ("Fixes", ["fix", "bug", "修复", "prevent"]),
    ("Improvements", ["refactor", "perf", "optimize", "优化", "simplify"]),
    ("Docs", ["docs", "doc", "文档"]),
    ("Maintenance", ["chore", "build", "ci", "test", "bump"]),
]


def read_file(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def git_log(repo, limit):
    command = ["git", "-C", repo, "log", "--oneline", "--no-merges", "-n", str(limit)]
    try:
        return subprocess.check_output(command, stderr=subprocess.DEVNULL).decode("utf-8", "replace")
    except subprocess.CalledProcessError:
        return ""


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


def user_sentence(item):
    item = item.strip()
    prefixes = ["feat:", "fix:", "docs:", "refactor:", "chore:", "perf:", "test:", "build:"]
    lowered = item.lower()
    for prefix in prefixes:
        if lowered.startswith(prefix):
            return item[len(prefix):].strip()
    return item


def render(source):
    lines = [line for line in source.splitlines() if line.strip()]
    buckets = categorize(lines)
    today = datetime.date.today().isoformat()
    output = ["# Release Notes", "", "Date: %s" % today, ""]
    for name in ["Features", "Fixes", "Improvements", "Docs", "Maintenance", "Other"]:
        items = buckets.get(name, [])
        if not items:
            continue
        output.append("## %s" % name)
        for item in items:
            output.append("- %s" % user_sentence(item))
        output.append("")
    output.extend([
        "## PR Summary",
        "",
        "- Scope: %d change item(s)" % len(lines),
        "- User impact: review the release note categories above",
        "- Verification: add manual or automated checks before merging",
        "",
        "## Suggested Commit Title",
        "",
        "chore: 整理本次变更发布说明",
        "",
    ])
    return "\n".join(output)


def call_ai(source, draft):
    api_key = os.getenv("AI_API_KEY")
    if not api_key:
        raise RuntimeError("AI_API_KEY is not set")
    base_url = os.getenv("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("AI_MODEL", "gpt-4o-mini")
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
    parser.add_argument("--ai", action="store_true", help="Use an OpenAI-compatible model")
    parser.add_argument("--output", help="Write result to a file")
    args = parser.parse_args(argv)

    source = read_file(args.input) if args.input else git_log(args.repo, args.limit)
    draft = render(source)
    result = call_ai(source, draft) if args.ai else draft
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(result)
    else:
        sys.stdout.write(result)


if __name__ == "__main__":
    main()
