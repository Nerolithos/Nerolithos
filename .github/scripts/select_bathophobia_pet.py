"""Update the profile's two theme-specific GIF links for Beijing local time."""

import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
BEIJING = ZoneInfo("Asia/Shanghai")
SEASONS = ("winter", "spring", "summer", "autumn")
SCENE_LINK = re.compile(
    r'(?P<attr>srcset|src)="\./assets/bathophobia/'
    r'(?:winter|spring|summer|autumn)-(?:day|night)(?:-dark)?\.gif"'
)


def scene_at(instant: datetime) -> str:
    local = instant.astimezone(BEIJING)
    season = SEASONS[(local.month - 1) // 3]
    period = "day" if 7 <= local.hour < 22 else "night"
    return f"{season}-{period}"


def update_readme(root: Path, instant: datetime) -> None:
    scene = scene_at(instant)
    readme = root / "README.md"
    original = readme.read_text(encoding="utf-8")
    matches = list(SCENE_LINK.finditer(original))
    if [match["attr"] for match in matches] != ["srcset", "src"]:
        raise ValueError("Expected exactly one dark and one light Bathophobia link in README.md")

    def replace(match: re.Match[str]) -> str:
        attr = match["attr"]
        suffix = "-dark" if attr == "srcset" else ""
        path = f"assets/bathophobia/{scene}{suffix}.gif"
        if not (root / path).is_file():
            raise FileNotFoundError(path)
        return f'{attr}="./{path}"'

    updated = SCENE_LINK.sub(replace, original)
    if updated != original:
        readme.write_text(updated, encoding="utf-8")
    print(f"Bathophobia: {scene}")


if __name__ == "__main__":
    update_readme(ROOT, datetime.now(BEIJING))
