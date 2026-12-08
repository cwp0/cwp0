#!/usr/bin/env python3
"""Rewrite the active-projects section (heading to next heading)
in README.md and templates/README.md.tpl from the GitHub API.

Heading-based anchors are used because markscribe strips HTML comments
when it regenerates README.md from the template.
"""
import json
import os
import re
import urllib.parse
import urllib.request

USERNAME = os.getenv("GITHUB_USERNAME", "cwp0")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()

ACTIVE_LIMIT = 6
ACTIVE_EXCLUDE = {USERNAME}
HEADING = "### 🚀 My active projects...\n"
FILES = ["README.md", "templates/README.md.tpl"]

PROJECT_META = {
    "cwp0.github.io": ("📝", "personal blog built with Hexo"),
    "MyMiniClaw": ("🦞", "a minimal runnable Python implementation of OpenClaw's key architecture patterns"),
    "good-habits-skill": ("🧭", "an agent skill that instills good work habits into AI agents"),
    "langchain-demo": ("🔗", "a small demo for learning the LangChain framework"),
    "qoderwork-genshin-skin": ("🎨", "Genshin Impact theme skin for the QoderWork desktop app (macOS)"),
    "algo-social-recruit": ("☕", "algorithm & interview preparation in Java"),
}


def fetch_repos():
    repos = []
    page = 1
    while True:
        url = (
            f"https://api.github.com/users/{urllib.parse.quote(USERNAME)}/repos"
            f"?per_page=100&page={page}&sort=pushed&type=owner"
        )
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-readme-sync"}
        if GITHUB_TOKEN:
            headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
        if not data:
            break
        repos.extend(data)
        if len(data) < 100:
            break
        page += 1
    return repos


def select_active(repos):
    ordered = sorted(repos, key=lambda r: r.get("pushed_at") or "", reverse=True)
    selected = []
    for repo in ordered:
        if len(selected) >= ACTIVE_LIMIT:
            break
        if repo["name"] in ACTIVE_EXCLUDE or repo.get("fork") or repo.get("archived"):
            continue
        selected.append(repo)
    return selected


def render_block(repos):
    lines = []
    for repo in repos:
        name = repo["name"]
        emoji, desc = PROJECT_META.get(name, ("📦", repo.get("description") or "No description yet"))
        pushed = (repo.get("pushed_at") or "")[:7]
        lines.append(f"- {emoji} [{name}]({repo['html_url']}) — {desc} ({pushed})")
    return "\n".join(lines)


def main():
    block = render_block(select_active(fetch_repos()))
    pattern = re.compile(re.escape(HEADING) + r".*?(?=\n### )", re.S)
    replacement = HEADING + block + "\n"
    for path in FILES:
        with open(path, encoding="utf-8") as f:
            content = f.read()
        if not pattern.search(content):
            raise SystemExit(f"active projects section not found in {path}")
        updated = pattern.sub(lambda _: replacement, content)
        if updated != content:
            with open(path, "w", encoding="utf-8") as f:
                f.write(updated)
            print(f"updated {path}")
        else:
            print(f"no change in {path}")


if __name__ == "__main__":
    main()