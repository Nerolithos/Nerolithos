"""Render GitHub social-style badges from the account's public repositories."""

import argparse
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

ASSETS = Path(__file__).resolve().parents[2] / "assets" / "github-stats"
API = "https://api.github.com"
STAR = "M8 1.5 10 5.6l4.5.7-3.2 3.1.7 4.5L8 11.8 4 13.9l.7-4.5-3.2-3.1L6 5.6 8 1.5Z"
BRANCH = "M4.5 5.5v5m0-2h4.2a3 3 0 0 0 3-3m-7.2-3a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3Zm0 8a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3Zm7.2-8a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3Z"


def pages(endpoint: str, headers: dict[str, str], query: str = ""):
    for page in range(1, 10001):
        request = Request(f"{API}{endpoint}?per_page=100&page={page}{query}", headers=headers)
        with urlopen(request, timeout=20) as response:
            items = json.load(response)
            has_next = 'rel="next"' in response.headers.get("Link", "")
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

    repositories = list(pages(f"/users/{quote(owner, safe='')}/repos", headers, "&type=owner"))
    stars = sum(repo["stargazers_count"] for repo in repositories)
    branches = 0
    for repo in repositories:
        path = "/repos/" + "/".join(quote(part, safe="") for part in repo["full_name"].split("/")) + "/branches"
        try:
            branches += sum(1 for _ in pages(path, headers))
        except HTTPError as error:
            if error.code != 409 or "empty" not in json.load(error).get("message", "").lower():
                raise
    return len(repositories), stars, branches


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
    repositories, stars, branches = totals(args.owner)
    images = {
        "stars.svg": badge("Stars", stars, 58, STAR),
        "branches.svg": badge("Branches", branches, 83, BRANCH),
    }
    ASSETS.mkdir(parents=True, exist_ok=True)
    for filename, image in images.items():
        (ASSETS / filename).write_text(image, encoding="utf-8")
    print(f"{repositories} public repositories, {stars} stars, {branches} branches")


if __name__ == "__main__":
    main()
