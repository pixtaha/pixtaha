"""Draws my real contribution graph rearranging itself: my year -> I'M TAHA -> محمود طه -> my year.

Reads the public contribution calendar and writes assets/graph-{dark,light}.svg.
Standard library only. Run: python3 scripts/graph.py
Idea from github.com/abdelali-01/github-profile-studio (MIT); this version adds the second
word, the two brand colours and the real GitHub greens.
"""
import re
import sys
import urllib.request
from pathlib import Path

USER = "pixtaha"
OUT = Path(__file__).resolve().parent.parent / "assets"
COLS, PITCH, CELL, LOOP = 53, 28.6, 23, 18
THEMES = {
    "dark": dict(ink="#F0F3F6", brand="#E0744C", cell="#161B22", levels=["#0E4429", "#006D32", "#26A641", "#39D353"]),
    "light": dict(ink="#17191C", brand="#C65D3B", cell="#EFF2F5", levels=["#ACEEBB", "#4AC26B", "#2DA44E", "#116329"]),
}
# "#" is ink, "o" is the brand colour.
LATIN = """
#.#.#...#....ooooo..ooo..o...o..ooo.
#.#.##.##......o...o...o.o...o.o...o
#...#.#.#......o...o...o.o...o.o...o
#...#.#.#......o...ooooo.ooooo.ooooo
#...#...#......o...o...o.o...o.o...o
#...#...#......o...o...o.o...o.o...o
#...#...#......o...o...o.o...o.o...o
"""
ARABIC = """
.....o...............................
o....o.........#.....................
ooo..o..oo......#..###.###.####...###
o..o.o.o..o.....#..#.#.#.#.....#..#.#
ooooooooooo..####..##################
.....................#...............
..................###................
"""


def cells(art):
    rows = art.strip("\n").split("\n")
    wide = max(map(len, rows))
    left = (COLS - wide) // 2
    return sorted((left + x, y, c) for y, row in enumerate(rows) for x, c in enumerate(row) if c != ".")


def fetch():
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "profile-graph"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def parse(html):
    """Active days as (column, row, level), latest 53 weeks. Stops rather than draw a wrong year."""
    days = []
    for td in re.findall(r"<td[^>]*data-date[^>]*>", html):
        pos = re.search(r"contribution-day-component-(\d+)-(\d+)", td)
        level = re.search(r'data-level="([0-4])"', td)
        if pos and level:
            days.append((int(pos[2]), int(pos[1]), int(level[1])))
    if len(days) < 350 or not any(d[2] for d in days):
        sys.exit(f"Unexpected calendar ({len(days)} days found), keeping the current graph.")
    shift = max(0, max(d[0] for d in days) - COLS + 1)
    return sorted((x - shift, r, l) for x, r, l in days if l and x >= shift)


def spread(few, many):
    """Index in `many` for each of `few` items, evenly from left to right."""
    return [round(i * (many - 1) / max(1, few - 1)) for i in range(few)]


def draw(active, t):
    a, b = cells(LATIN), cells(ARABIC)
    ink = lambda c: t["ink"] if c == "#" else t["brand"]
    X, Y = (lambda x: 2 + x * PITCH), (lambda r: 6 + r * PITCH)
    # Every letter square is one "traveller". It starts on a real active day when there are enough.
    n = max(len(a), len(b))
    home = dict(zip(spread(min(n, len(active)), n), spread(min(n, len(active)), len(active))))
    to_a = {k: i for i, k in enumerate(spread(len(a), n))}
    to_b = {k: i for i, k in enumerate(spread(len(b), n))}
    rect = lambda x, r, fill, extra="": (
        f'<rect {extra}x="{X(x):.1f}" y="{Y(r):.1f}" width="{CELL}" height="{CELL}" rx="5" fill="{fill}"/>')
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1520 212" role="img" aria-label="Taha, then Mahmoud Taha in Arabic, written with my contribution graph">',
        f"<style>.m{{animation:m {LOOP}s cubic-bezier(.65,0,.2,1) infinite both}}"
        "@keyframes m{0%,14%{transform:translate(var(--x),var(--y));fill:var(--c);opacity:var(--o)}"
        "23%,50%{transform:none;fill:var(--p);opacity:var(--q)}"
        "59%,86%{transform:translate(var(--u),var(--v));fill:var(--d);opacity:var(--w)}"
        "96%,100%{transform:translate(var(--x),var(--y));fill:var(--c);opacity:var(--o)}}"
        f".f{{opacity:0;animation:f {LOOP}s ease-in-out infinite both}}"
        "@keyframes f{0%,14%{opacity:1}19%,90%{opacity:0}98%,100%{opacity:1}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>",
    ]
    s += [rect(x, r, t["cell"]) for x in range(COLS) for r in range(7)]
    used = set(home.values())
    for i, (x, r, l) in enumerate(active):
        if i not in used:
            s.append(rect(x, r, t["levels"][l - 1], f'class="f" style="animation-delay:{x * .014:.2f}s" '))
    for k in range(n):
        near = min(to_a, key=lambda j: abs(j - k))
        ax, ar, ac = a[to_a[near]]
        near_b = min(to_b, key=lambda j: abs(j - k))
        bx, br, bc = b[to_b[near_b]]
        hx, hr, hl = active[home[k]] if k in home else (ax, ar, 1)
        v = (f"--x:{(hx - ax) * PITCH:.1f}px;--y:{(hr - ar) * PITCH:.1f}px;--c:{t['levels'][hl - 1]};--o:{int(k in home)};"
             f"--p:{ink(ac)};--q:{int(k in to_a)};--u:{(bx - ax) * PITCH:.1f}px;--v:{(br - ar) * PITCH:.1f}px;--d:{ink(bc)};--w:{int(k in to_b)}")
        s.append(rect(ax, ar, ink(ac), f'class="m" style="{v};animation-delay:{hx * .014:.2f}s" {"" if k in to_a else "opacity=\"0\" "}'))
    return "".join(s) + "</svg>\n"


if __name__ == "__main__":
    if len(sys.argv) > 1:  # a saved grid of levels, for local previews
        grid = Path(sys.argv[1]).read_text().split()
        days = sorted((x, r, int(c)) for r, row in enumerate(grid) for x, c in enumerate(row) if c in "1234")
    else:
        days = parse(fetch())
    OUT.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        (OUT / f"graph-{name}.svg").write_text(draw(days, theme), encoding="utf-8", newline="\n")
    print(f"Drew the graph from {len(days)} active days.")
