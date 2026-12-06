"""Render social badges from public repositories the account owns or committed to."""

import argparse
import json
import os
from pathlib import Path
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

ASSETS = Path(__file__).resolve().parents[2] / "assets" / "github-stats"
API = "https://api.github.com"
STAR = "M8 1.5 10 5.6l4.5.7-3.2 3.1.7 4.5L8 11.8 4 13.9l.7-4.5-3.2-3.1L6 5.6 8 1.5Z"
FORK = "M4.5 5.5v1a3.5 3.5 0 0 0 7 0v-1M8 10v.5M4.5 2.5a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3Zm7 0a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3ZM8 10.5a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3Z"


def get_json(path: str, headers: dict[str, str]):
    with urlopen(Request(f"{API}{path}", headers=headers), timeout=20) as response:
        return json.load(response), 'rel="next"' in response.headers.get("Link", "")


def pages(endpoint: str, headers: dict[str, str], query: dict[str, str]):
    for page in range(1, 10001):
        params = urlencode({**query, "per_page": 100, "page": page})
        items, has_next = get_json(f"{endpoint}?{params}", headers)
        if endpoint == "/search/commits":
            if items["incomplete_results"] or items["total_count"] > 1000:
                raise RuntimeError("GitHub's commit search did not return a complete result")
            items = items["items"]
        if not isinstance(items, list):
            raise ValueError(f"Expected a list from {endpoint}")
        yield from items
        if not has_next:
            return
    raise RuntimeError(f"Too many pages from {endpoint}")


def totals(owner: str) -> tuple[int, int, int]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Nerolithos profile stats"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"

    owned = pages(f"/users/{quote(owner, safe='')}/repos", headers, {"type": "owner"})
    repositories = {repo["id"]: repo for repo in owned}
    committed = {}
    for role in ("author", "committer"):
        query = {"q": f"{role}:{owner} -user:{owner} is:public"}
        for result in pages("/search/commits", headers, query):
            repo = result["repository"]
            if not repo["private"] and repo["id"] not in repositories:
                committed[repo["id"]] = repo["full_name"]

    included = []
    for name in sorted(committed.values(), key=str.casefold):
        repo, _ = get_json(f"/repos/{quote(name, safe='/')}", headers)
        if not repo["private"] and repo["id"] not in repositories:
            repositories[repo["id"]] = repo
            included.append(repo["full_name"])

    print(f"Contributed repositories ({len(included)}): {', '.join(included) or 'none'}")
    stars = sum(repo["stargazers_count"] for repo in repositories.values())
    forks = sum(repo["forks_count"] for repo in repositories.values())
    return len(repositories), stars, forks


def badge(label: str, count: int, label_width: int, icon: str) -> str:
    number = f"{count:,}"
    count_left = label_width + 6
    count_width = max(19, len(number) * 8 + 9)
    width = count_left + count_width + 1
    icon_style = 'fill="#24292f"' if label == "Stars" else 'fill="none" stroke="#24292f" stroke-width="1.5" stroke-linecap="round"'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="22" role="img" aria-label="{label}: {number}">
  <title>{label}: {number}</title>
  <defs>
    <linearGradient id="surface" x2="0" y2="1" gradientUnits="objectBoundingBox">
      <stop stop-color="#fcfcfc"/><stop offset="1" stop-color="#ececec"/>
    </linearGradient>
  </defs>
  <rect x=".5" y=".5" width="{label_width}" height="21" rx="2.5" fill="url(#surface)" stroke="#c9c9c9"/>
  <path d="M{count_left} .5h{count_width - 2}q2 0 2 2v17q0 2-2 2h-{count_width - 2}v-7l-4-3.5 4-3.5Z" fill="#fafafa" stroke="#c9c9c9" stroke-linejoin="round"/>
  <path d="{icon}" transform="translate(5 3)" {icon_style}/>
  <g fill="#24292f" font-family="Arial, Helvetica, sans-serif" font-size="12" font-weight="600">
    <text x="24" y="15">{label}</text>
    <text x="{count_left + count_width / 2:g}" y="15" text-anchor="middle">{number}</text>
  </g>
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("owner")
    args = parser.parse_args()
    repositories, stars, forks = totals(args.owner)
    images = {
        "stars.svg": badge("Stars", stars, 58, STAR),
        "forks.svg": badge("Forks", forks, 59, FORK),
    }
    ASSETS.mkdir(parents=True, exist_ok=True)
    for filename, image in images.items():
        (ASSETS / filename).write_text(image, encoding="utf-8")
    print(f"{repositories} public repositories, {stars} stars, {forks} forks")


if __name__ == "__main__":
    main()
