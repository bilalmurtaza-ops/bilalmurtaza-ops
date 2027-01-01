"""Sync live repository activity and upstream PR status into README.md.

Uses only the Python standard library. Updates only the block bounded by
<!-- LIVE-PULSE:START --> and <!-- LIVE-PULSE:END -->, and skips writing when
the substantive content (ignoring the timestamp footer) has not changed.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import re
import urllib.error
import urllib.request

USERNAME = "bilalmurtaza-ops"
UPSTREAM_PRS = [
    ("rokartur/rscode", 1969),
    ("rokartur/rscode", 1915),
]
START_MARKER = "<!-- LIVE-PULSE:START -->"
END_MARKER = "<!-- LIVE-PULSE:END -->"
TIMESTAMP_RE = re.compile(r"^<sub>Auto-synced daily via GitHub Actions.*</sub>$", re.MULTILINE)


def gh_get(url: str) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-profile-sync",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_latest_release_tag(owner: str, repo: str) -> str | None:
    try:
        data = gh_get(f"https://api.github.com/repos/{owner}/{repo}/releases/latest")
        if isinstance(data, dict) and data.get("tag_name"):
            return str(data["tag_name"])
    except urllib.error.HTTPError as err:
        if err.code == 404:
            return None
        raise
    return None


def build_pulse_body() -> tuple[str, str]:
    repos_raw = gh_get(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=pushed&direction=desc"
    )
    if not isinstance(repos_raw, list):
        raise RuntimeError("Unexpected GitHub repos response")

    repos = [
        r
        for r in repos_raw
        if not r.get("fork")
        and not r.get("private")
        and str(r.get("name", "")).lower() != USERNAME.lower()
    ][:5]

    repo_rows: list[str] = []
    for repo in repos:
        name = str(repo["name"])
        url = str(repo["html_url"])
        lang = str(repo.get("language") or "—")
        pushed = str(repo.get("pushed_at") or "")[:10] or "—"
        release = get_latest_release_tag(USERNAME, name)
        topics_count = len(repo.get("topics") or [])
        meta = f"`{release}`" if release else f"{topics_count} topics"
        repo_rows.append(f"| [`{name}`]({url}) | `{lang}` | {meta} | `{pushed}` |")

    pr_lines: list[str] = []
    for full_repo, number in UPSTREAM_PRS:
        pr = gh_get(f"https://api.github.com/repos/{full_repo}/pulls/{number}")
        if not isinstance(pr, dict):
            continue
        title = str(pr.get("title") or "").replace("|", "\\|")
        html_url = str(pr.get("html_url") or "")
        if pr.get("merged_at"):
            status = "`MERGED`"
        elif str(pr.get("state", "")).lower() == "closed":
            status = "`CLOSED`"
        else:
            status = "`OPEN`"
        pr_lines.append(f"- {status} [`{full_repo}#{number}`]({html_url}) — {title}")

    parts = [
        "#### Recently Updated Repositories",
        "",
        "| Repository | Language | Release / Topics | Last Push |",
        "|---|---|---|---|",
        *repo_rows,
        "",
        "#### Upstream Open Source PRs",
        "",
        *pr_lines,
    ]
    core_body = "\n".join(parts)
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    footer = f"<sub>Auto-synced daily via GitHub Actions · Last updated {today} UTC</sub>"
    return core_body, footer


def strip_timestamp(text: str) -> str:
    return TIMESTAMP_RE.sub("", text).strip()


def main() -> int:
    readme_path = pathlib.Path(__file__).resolve().parent.parent / "README.md"
    original = readme_path.read_text(encoding="utf-8")

    start_idx = original.find(START_MARKER)
    end_idx = original.find(END_MARKER)
    if start_idx == -1 or end_idx == -1 or end_idx < start_idx:
        raise RuntimeError(f"Markers {START_MARKER} / {END_MARKER} not found in {readme_path}")

    inner_start = start_idx + len(START_MARKER)
    current_inner = original[inner_start:end_idx].strip()

    core_body, footer = build_pulse_body()
    if strip_timestamp(current_inner) == strip_timestamp(core_body):
        print("Live pulse unchanged (ignoring timestamp); skipping write.")
        return 0

    new_inner = f"\n{core_body}\n\n{footer}\n"
    updated = original[:inner_start] + new_inner + original[end_idx:]
    readme_path.write_text(updated, encoding="utf-8", newline="\n")
    print(f"Updated live pulse in {readme_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
