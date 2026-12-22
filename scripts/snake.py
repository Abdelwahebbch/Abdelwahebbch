"""Draw a snake eating the GitHub contribution calendar (no dependencies, no token)."""
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

USER = sys.argv[1] if len(sys.argv) > 1 else "Abdelwahebbch"
OUT = Path(__file__).resolve().parent.parent / "assets"
CELL, GAP, STEP, LENGTH = 12, 4, 0.09, 6
PITCH = CELL + GAP
THEMES = {
    "light": ("#1b2a4e", ["#ebedf0", "#ffdcae", "#ffb95e", "#f7901e", "#c8640a"]),
    "dark": ("#f0f3fa", ["#1c222b", "#5c3508", "#9a570c", "#d97a12", "#ffa63d"]),
}


def fetch():
    request = urllib.request.Request(
        f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "Mozilla/5.0"}
    )
    page = urllib.request.urlopen(request, timeout=30).read().decode()
    days = {}
    for tag in re.findall(r"<td[^>]*data-date[^>]*>", page):
        day = date.fromisoformat(re.search(r'data-date="([^"]+)"', tag)[1])
        days[day] = int(re.search(r'data-level="(\d)"', tag)[1])
    if len(days) < 300:
        sys.exit(f"Only {len(days)} days found: GitHub's page may have changed.")
    return days


def draw(days, snake, colors):
    first = min(days)
    start = first.toordinal() - first.isoweekday() % 7  # Sunday of the first week
    level = {divmod(d.toordinal() - start, 7): n for d, n in days.items()}
    weeks = max(x for x, _ in level) + 1
    # Down one week, up the next, entering and leaving outside the calendar.
    route = [(-1 - i, 0) for i in range(LENGTH, -1, -1)]
    route += [(x, y if x % 2 == 0 else 6 - y) for x in range(weeks) for y in range(7)]
    last = route[-1][1]
    route += [(weeks + i, last) for i in range(LENGTH + 2)]
    total = len(route) - 1
    seconds = total * STEP
    when = {cell: i / total for i, cell in enumerate(route)}
    width, height = weeks * PITCH + GAP, 7 * PITCH + GAP

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img"><title>Contribution snake</title>'
    ]
    for (x, y), n in sorted(level.items()):
        box = f'<rect x="{x * PITCH + GAP}" y="{y * PITCH + GAP}" width="{CELL}" height="{CELL}" rx="3" fill="{colors[n]}"'
        svg.append(
            f'{box}><animate attributeName="fill" calcMode="discrete" dur="{seconds:.2f}s" repeatCount="indefinite" '
            f'values="{colors[n]};{colors[0]}" keyTimes="0;{when[x, y]:.4f}"/></rect>' if n else f"{box}/>"
        )
    path = "M" + "L".join(f"{x * PITCH + GAP} {y * PITCH + GAP}" for x, y in route)
    svg.append(f'<path id="r" d="{path}" fill="none"/>')
    for i in reversed(range(LENGTH)):
        inset = i * 0.6
        size = CELL + 2 - 2 * inset
        svg.append(
            f'<rect x="{inset - 1:.1f}" y="{inset - 1:.1f}" width="{size:.1f}" height="{size:.1f}" rx="4" fill="{snake}">'
            f'<animateMotion dur="{seconds:.2f}s" begin="{i * STEP - seconds:.2f}s" repeatCount="indefinite">'
            f'<mpath href="#r"/></animateMotion></rect>'
        )
    return "\n".join(svg) + "\n</svg>\n"


if __name__ == "__main__":
    calendar = fetch()
    OUT.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (OUT / f"snake-{name}.svg").write_text(draw(calendar, *theme), encoding="utf-8", newline="\n")
    print(f"{len(calendar)} days, {sum(n > 0 for n in calendar.values())} active")
