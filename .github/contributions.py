"""Draws contributions.svg: the last year on GitHub, one square for each day, over the sea from the end of
purvarasania.tech. The numbers are the ones GitHub shows on the profile; the sea, the hands and the
lettering are in contributions-art.svg. A GitHub Action (workflows/contributions.yml) runs it every day.

Usage: python .github/contributions.py     (needs only Python)
"""
import datetime
import os
import re
import urllib.request

USER = "purva-rasania"
HERE = os.path.dirname(os.path.abspath(__file__))
COLOURS = ["#e6edf7", "#a9c3ec", "#5084d3", "#104ca6", "#03193a"]  # none, then more and more: the sea's blues
CELL, STEP, LEFT, TOP = 17, 21, 86, 232


def fetch():
    ask = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(ask, timeout=30) as answer:
        page = answer.read().decode("utf-8")
    days = {}
    for cell in re.findall(r"<td[^>]*data-date=[^>]*>", page):
        date = re.search(r'data-date="([\d-]+)"', cell)
        level = re.search(r'data-level="([0-4])"', cell)
        if date and level:
            days[datetime.date.fromisoformat(date[1])] = int(level[1])
    total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)
    # (if GitHub changes its page, stop here: the last good picture stays up)
    if len(days) < 360 or not total:
        raise SystemExit(f"contributions: GitHub's page wasn't as expected ({len(days)} days)")
    return days, int(total[1].replace(",", ""))


def draw(days, total):
    first = min(days)
    first -= datetime.timedelta(days=(first.weekday() + 1) % 7)  # (weeks start on Sunday, as GitHub's do)
    squares, months, last = [], [], -9
    for date, level in sorted(days.items()):
        week, day = divmod((date - first).days, 7)
        x = LEFT + week * STEP
        squares.append(f'<rect x="{x}" y="{TOP + day * STEP}" width="{CELL}" height="{CELL}" rx="3" fill="{COLOURS[level]}"/>')
        if date.day == 1 and week - last > 2 and week < 52:
            months.append(f'<use href="#{date:%b}" x="{x}" y="{TOP - 12}"/>')
            last = week
    with open(os.path.join(HERE, "contributions-art.svg"), encoding="utf-8") as f:
        art = f.read()
    title, x, letters = f"{total:,} contribution{'' if total == 1 else 's'}", 0, []
    for c in title:  # (the lettering is drawn shapes, one per letter, set side by side)
        letters.append(f'<use href="#c{ord(c)}" x="{x:.1f}"/>')
        x += float(re.search(rf'id="c{ord(c)}" data-w="([\d.]+)"', art)[1])
    return (art.replace("{{title}}", title).replace("{{letters}}", "".join(letters))
            .replace("{{days}}", f'<g class="g">{"".join(months)}</g>{"".join(squares)}'))


if __name__ == "__main__":
    svg = draw(*fetch())
    with open(os.path.join(HERE, "..", "contributions.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    print(f"contributions.svg: {len(svg) // 1024} KB")
